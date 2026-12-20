#!/usr/bin/env python3
"""
Real Ngspice 45.2 Audio Simulator for 7-Words Drive (Deftones-Inspired Guitar Pedal)
====================================================================================
Passes any real guitar DI `.wav` recording directly through the exact SPICE netlist
in `simulation/seven_words_drive.cir` (2x TL072, asymmetric Red LED + 2x 1N4148
clipping, Marshall FMV 3-band EQ, switchable TIGHT/FAT voicing) using Ngspice's
high-speed XSPICE `filesource` engine.

Outputs (saved inside `audio_tests/r12_15k_rev11/` by default):
  - <stem>_7words_<MODE>_raw.wav       : Direct pedal output jack (for DAW IR loaders)
  - <stem>_7words_<MODE>_cab4x12.wav   : Passed through Marshall 4x12 cab filter (or custom --ir)
  - <stem>_7words_comparison.png       : Input DI vs. TIGHT/FAT waveform & spectrum chart

Usage:
  # Auto-detect the guitar .wav inside "audio_tests/input_di/"
  python3 scripts/simulate_guitar_audio.py

  # Or specify an explicit WAV, knob settings, mode, and optional 4x12 cab IR:
  python3 scripts/simulate_guitar_audio.py \
      --input audio_tests/input_di/studio_humbucker_riff_di.wav \
      --mode both --gain 0.65 --bass 0.60 --mid 0.65 --treble 0.65 --level 0.60 \
      --pickup-mv 280
"""

import argparse
import os
import re
import struct
import subprocess
import tempfile
import time
import wave
import numpy as np
from scipy import signal

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIR_PATH = os.path.join(REPO_ROOT, "simulation", "seven_words_drive.cir")
DEFAULT_INPUT_DIR = os.path.join(REPO_ROOT, "audio_tests", "input_di")
DEFAULT_OUT_DIR = os.path.join(REPO_ROOT, "audio_tests", "r12_15k_rev11")


# =============================================================================
# WAV I/O (Supports 8/16/24/32-bit PCM & 32-bit Float, Mono or Stereo)
# =============================================================================
def read_wav_mono(path: str):
    """Read any standard WAV file (PCM 8/16/24/32 or IEEE float32) -> (fs, float64 mono in [-1, 1])."""
    with open(path, "rb") as f:
        header = f.read(12)
        if header[:4] != b"RIFF" or header[8:12] != b"WAVE":
            raise ValueError(f"Not a valid RIFF WAVE file: {path}")
        audio_fmt = None
        n_channels = None
        fs = None
        bits = None
        data_bytes = None
        while True:
            chunk_hdr = f.read(8)
            if len(chunk_hdr) < 8:
                break
            cid, csize = struct.unpack("<4sI", chunk_hdr)
            if cid == b"fmt ":
                fmt_data = f.read(csize)
                audio_fmt, n_channels, fs, _, _, bits = struct.unpack("<HHIIHH", fmt_data[:16])
                if audio_fmt == 0xFFFE and len(fmt_data) >= 40:  # WAVE_FORMAT_EXTENSIBLE
                    subfmt = struct.unpack("<H", fmt_data[24:26])[0]
                    audio_fmt = subfmt
            elif cid == b"data":
                data_bytes = f.read(csize)
            else:
                f.seek(csize, os.SEEK_CUR)
            if csize % 2 == 1:
                f.seek(1, os.SEEK_CUR)

    if data_bytes is None or fs is None:
        raise ValueError(f"Missing fmt/data chunk in WAV: {path}")

    if audio_fmt == 3 and bits == 32:
        arr = np.frombuffer(data_bytes, dtype="<f4").astype(np.float64)
    elif audio_fmt == 3 and bits == 64:
        arr = np.frombuffer(data_bytes, dtype="<f8").astype(np.float64)
    elif audio_fmt == 1 and bits == 16:
        arr = np.frombuffer(data_bytes, dtype="<i2").astype(np.float64) / 32768.0
    elif audio_fmt == 1 and bits == 24:
        raw = np.frombuffer(data_bytes, dtype=np.uint8).reshape(-1, 3)
        signed = (raw[:, 0].astype(np.int32)
                  | (raw[:, 1].astype(np.int32) << 8)
                  | (raw[:, 2].astype(np.int32) << 16))
        signed = np.where(signed >= 0x800000, signed - 0x1000000, signed)
        arr = signed.astype(np.float64) / 8388608.0
    elif audio_fmt == 1 and bits == 32:
        arr = np.frombuffer(data_bytes, dtype="<i4").astype(np.float64) / 2147483648.0
    elif audio_fmt == 1 and bits == 8:
        arr = (np.frombuffer(data_bytes, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
    else:
        raise ValueError(f"Unsupported WAV encoding: format={audio_fmt}, bits={bits}")

    if n_channels > 1:
        n_frames = len(arr) // n_channels
        arr = arr[: n_frames * n_channels].reshape(n_frames, n_channels).mean(axis=1)
    return int(fs), arr


def write_wav_pcm16(path: str, fs: int, samples: np.ndarray, peak_target: float = 0.89):
    """Normalize safely (prevent clipping) and write clean 16-bit mono WAV."""
    x = np.asarray(samples, dtype=np.float64)
    x = x - np.mean(x)
    pk = float(np.max(np.abs(x))) if len(x) else 0.0
    if pk > 1e-12:
        x = x * (peak_target / pk)
    pcm = np.clip(np.round(x * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(fs)
        wf.writeframes(pcm.tobytes())


# =============================================================================
# BUILT-IN MARSHALL 1960 4x12 CABINET FILTER (OR CUSTOM IR CONVOLUTION)
# =============================================================================
def apply_cab_4x12(samples: np.ndarray, fs: int, ir_path: str | None = None) -> np.ndarray:
    """Apply either a real user-supplied 4x12 IR WAV or a Celestion G12T-75/V30 4x12 speaker curve."""
    x = samples - np.mean(samples)
    if ir_path:
        ir_fs, ir = read_wav_mono(ir_path)
        if ir_fs != fs:
            g = np.gcd(fs, ir_fs)
            ir = signal.resample_poly(ir, fs // g, ir_fs // g)
        ir = ir / (np.sqrt(np.sum(ir ** 2)) + 1e-12)
        y = signal.fftconvolve(x, ir, mode="full")[: len(x)]
        return y

    # Physically modeled Marshall 1960A 4x12 Celestion speaker voicing (close-miked SM57):
    # - Closed-back cabinet low resonance (~95 Hz, +3.5 dB) + steep sub-bass roll-off (<75 Hz)
    # - Subtle box mid-dip (~420 Hz, -2.5 dB)
    # - Classic Celestion upper-mid presence peak (~2.6 kHz, +4.0 dB)
    # - Realistic 12" guitar speaker cone roll-off (>4.8 kHz, 4th-order LPF + 6.5 kHz notch)
    nyq = fs * 0.5
    sos_hp = signal.butter(3, 78.0 / nyq, btype="highpass", output="sos")
    sos_lp = signal.butter(4, min(4800.0, nyq * 0.92) / nyq, btype="lowpass", output="sos")
    y = signal.sosfilt(sos_hp, x)
    y = signal.sosfilt(sos_lp, y)

    def peaking_eq(sig, f0, q, gain_db):
        if f0 >= nyq * 0.95:
            return sig
        a = 10.0 ** (gain_db / 40.0)
        w0 = 2.0 * np.pi * f0 / fs
        alpha = np.sin(w0) / (2.0 * q)
        b0 = 1.0 + alpha * a
        b1 = -2.0 * np.cos(w0)
        b2 = 1.0 - alpha * a
        a0 = 1.0 + alpha / a
        a1 = -2.0 * np.cos(w0)
        a2 = 1.0 - alpha / a
        return signal.lfilter([b0 / a0, b1 / a0, b2 / a0], [1.0, a1 / a0, a2 / a0], sig)

    y = peaking_eq(y, 105.0, 1.4, +3.5)   # 4x12 closed-back thump
    y = peaking_eq(y, 420.0, 1.1, -2.5)   # Cab body scoop
    y = peaking_eq(y, 2650.0, 1.6, +4.0)  # SM57 + Celestion bite
    y = peaking_eq(y, 6200.0, 2.5, -8.0)  # Cone breakup fizz notch
    return y


# =============================================================================
# NGSPICE 45.2 REAL CIRCUIT EXECUTION (XSPICE FILESOURCE + BINARY RAW READER)
# =============================================================================
def parse_ngspice_binary_raw(raw_path: str):
    """Fast parser for Ngspice real binary `.raw` files -> dict[var_name, np.ndarray]."""
    with open(raw_path, "rb") as f:
        blob = f.read()
    marker = b"Binary:\n"
    pos = blob.find(marker)
    if pos < 0:
        raise ValueError(f"Ngspice binary marker not found in {raw_path}")
    header = blob[:pos].decode("latin-1")
    bin_data = blob[pos + len(marker) :]

    n_vars = int(re.search(r"No\.\s*Variables:\s*(\d+)", header).group(1))
    n_pts = int(re.search(r"No\.\s*Points:\s*(\d+)", header).group(1))
    var_block = re.search(r"Variables:\s*\n(.*)", header, re.S).group(1)
    var_names = []
    for line in var_block.strip().splitlines():
        parts = line.strip().split()
        if len(parts) >= 2:
            var_names.append(parts[1].lower())

    arr = np.frombuffer(bin_data, dtype="<f8", count=n_pts * n_vars).reshape(n_pts, n_vars)
    return {var_names[i]: arr[:, i] for i in range(n_vars)}


def prepare_circuit_netlist(params: dict, fat_mode: bool, pwl_file: str, t_step: float, t_stop: float, raw_out: str, r12_val: str | None = None) -> str:
    with open(CIR_PATH, "r", encoding="utf-8") as f:
        net = f.read()

    # Remove original .control ... .endc and .end
    net = re.sub(r"(?is)\.control\b.*?\.endc", "", net)
    net = re.sub(r"(?im)^\s*\.end\s*$", "", net)

    # Apply knob overrides
    for k, v in params.items():
        net = re.sub(rf"(?im)^\.param\s+{re.escape(k)}\s*=\s*[^\s]+", f".param {k} = {v}", net)

    if r12_val:
        net = re.sub(r"(?im)^(R12\s+u2b_out\s+u2b_inn\s+)[^\s]+", rf"\g<1>{r12_val}", net)

    if fat_mode:
        net = re.sub(r"(?im)^\*\s*(C4B\s+st1_cap\s+vref\s+150n)", r"\1", net)

    # Replace sinusoidal Vguitar with real guitar WAV XSPICE filesource!
    filesrc_block = (
        f'Aguitar %v([gtr_src]) fsrc_guitar\n'
        f'.model fsrc_guitar filesource (file="{pwl_file}" amploffset=[0] amplscale=[1] '
        f'timeoffset=0 timescale=1 timerelative=false amplstep=false)'
    )
    net, n_sub = re.subn(r"(?im)^Vguitar\s+gtr_src\s+0\s+.*$", filesrc_block, net)
    if n_sub != 1:
        raise RuntimeError("Could not locate Vguitar source line in seven_words_drive.cir")

    # Add tight transient control block (binary output for speed)
    deck = f"""{net.strip()}

.options reltol=2e-3 abstol=1e-9 vntol=1e-5 method=trap
.control
  set filetype=binary
  tran {t_step:.9f} {t_stop:.6f} 0 {t_step:.9f}
  let vclip_ac = v(clip_node) - v(vref)
  write {raw_out} v(fx_in) vclip_ac v(fx_out)
  quit 0
.endc
.end
"""
    return deck


def run_pedal_spice(samples: np.ndarray, fs: int, pickup_mv: float, params: dict, fat_mode: bool, r12_val: str | None = None):
    """Run real Ngspice 45.2 transient simulation on mono guitar samples."""
    # Normalize input peak to target bridge humbucker voltage (e.g., 280 mVpk)
    x = samples - np.mean(samples)
    pk = float(np.max(np.abs(x)))
    if pk < 1e-12:
        raise ValueError("Input WAV file is silent!")
    v_in = x * ((pickup_mv * 1e-3) / pk)

    # Prepend 30 ms of silence so power rail & coupling caps reach steady-state DC bias with zero pop
    settle_s = 0.030
    n_settle = int(round(settle_s * fs))
    v_padded = np.concatenate([np.zeros(n_settle, dtype=np.float64), v_in])
    t_grid = np.arange(len(v_padded), dtype=np.float64) / fs
    t_stop = float(t_grid[-1])
    t_step = 1.0 / fs

    # Execute inside a space-free temporary directory so Ngspice paths never split on spaces!
    with tempfile.TemporaryDirectory(prefix="seven_words_sim_") as tmpdir:
        pwl_path = os.path.join(tmpdir, "guitar_di.txt")
        cir_path = os.path.join(tmpdir, "pedal_audio.cir")
        raw_path = os.path.join(tmpdir, "pedal_audio.raw")

        # Fast write of time-voltage table
        np.savetxt(pwl_path, np.column_stack([t_grid, v_padded]), fmt="%.8f %.6f")
        deck = prepare_circuit_netlist(params, fat_mode, pwl_path, t_step, t_stop, raw_path, r12_val=r12_val)
        with open(cir_path, "w", encoding="utf-8") as f:
            f.write(deck)

        t0 = time.time()
        res = subprocess.run(["ngspice", "-b", cir_path], capture_output=True, text=True)
        elapsed = time.time() - t0
        if res.returncode != 0 or not os.path.exists(raw_path):
            raise RuntimeError(f"Ngspice failed (rc={res.returncode}):\n{res.stderr[-1000:]}\n{res.stdout[-500:]}")

        raw = parse_ngspice_binary_raw(raw_path)

    t_sim = raw["time"]
    v_out_sim = raw["v(fx_out)"]
    v_clip_sim = raw["vclip_ac"]

    # Resample non-uniform SPICE timesteps cleanly onto exact audio sample grid (stripping settle pad)
    t_audio = settle_s + np.arange(len(samples), dtype=np.float64) / fs
    v_out = np.interp(t_audio, t_sim, v_out_sim)
    v_clip = np.interp(t_audio, t_sim, v_clip_sim)
    return v_out, v_clip, elapsed


def save_comparison_plot(out_png: str, fs: int, di_sig: np.ndarray, results: dict, title_stem: str):
    """Generate clean waveform & frequency-spectrum comparison chart of DI vs simulated pedal modes."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t = np.arange(len(di_sig)) / fs
    n_panels = 1 + len(results) + 1
    fig, axes = plt.subplots(n_panels, 1, figsize=(11.5, 2.4 * n_panels + 0.9), dpi=150)
    fig.subplots_adjust(hspace=0.45, top=0.90, bottom=0.07, left=0.08, right=0.96)
    fig.suptitle(f"7-Words Drive — Real Ngspice Guitar Audio Simulation ({title_stem})", fontsize=13, fontweight="bold")

    # 1. Input DI waveform
    di_norm = di_sig / (np.max(np.abs(di_sig)) + 1e-12)
    axes[0].plot(t, di_norm, color="#2563EB", lw=0.7)
    axes[0].set_title("Input Clean Guitar DI (Normalized)", loc="left", fontsize=10, fontweight="bold")
    axes[0].set_ylabel("Amp")
    axes[0].set_ylim(-1.1, 1.1)
    axes[0].grid(True, alpha=0.35)

    # 2. Simulated Pedal Outputs
    mode_colors = {"TIGHT": "#D92626", "FAT": "#0F766E"}
    for idx, (mname, data) in enumerate(results.items(), start=1):
        ax = axes[idx]
        sig = data["cab"]
        sig_n = sig / (np.max(np.abs(sig)) + 1e-12)
        ax.plot(t, sig_n, color=mode_colors.get(mname, "#181D26"), lw=0.7)
        ax.set_title(
            f"7-Words Drive — {mname} Mode (4x12 Cab)  |  Raw Peak: {data['raw_vpp']:.2f} Vpp  |  Clip: +{data['clip_pos']:.2f} V / {data['clip_neg']:.2f} V",
            loc="left",
            fontsize=10,
            fontweight="bold",
        )
        ax.set_ylabel("Amp")
        ax.set_ylim(-1.1, 1.1)
        ax.grid(True, alpha=0.35)

    # 3. Welch PSD Frequency Comparison (50 Hz .. 12 kHz)
    ax_psd = axes[-1]
    f_di, p_di = signal.welch(di_norm, fs=fs, nperseg=min(4096, len(di_norm)))
    ax_psd.semilogx(f_di[1:], 10 * np.log10(p_di[1:] + 1e-14), color="#2563EB", lw=1.4, ls="--", alpha=0.8, label="Clean Guitar DI")
    for mname, data in results.items():
        sig = data["cab"] / (np.max(np.abs(data["cab"])) + 1e-12)
        f_m, p_m = signal.welch(sig, fs=fs, nperseg=min(4096, len(sig)))
        ax_psd.semilogx(f_m[1:], 10 * np.log10(p_m[1:] + 1e-14), color=mode_colors.get(mname, "#181D26"), lw=1.8, label=f"7-Words {mname} (4x12 Cab)")
    ax_psd.set_title("Power Spectral Density (50 Hz – 12 kHz)", loc="left", fontsize=10, fontweight="bold")
    ax_psd.set_xlabel("Frequency (Hz)")
    ax_psd.set_ylabel("PSD (dB/Hz)")
    ax_psd.set_xlim(50, 12000)
    ax_psd.grid(True, which="both", alpha=0.35)
    ax_psd.legend(loc="lower left", fontsize=8.8)

    fig.savefig(out_png, dpi=150)
    plt.close(fig)


def find_input_wav(folder: str) -> str:
    """Find the user's input .wav in `simulation on real guitar playing/` (skipping generated outputs)."""
    if not os.path.isdir(folder):
        raise FileNotFoundError(f"Folder not found: {folder}")
    candidates = sorted(
        f for f in os.listdir(folder)
        if f.lower().endswith(".wav") and "_7words_" not in f.lower()
    )
    if not candidates:
        raise FileNotFoundError(
            f"No input .wav file found in '{folder}'.\n"
            f"Drop your clean guitar DI .wav file into '{folder}' and run this script again!"
        )
    return os.path.join(folder, candidates[0])


def main():
    ap = argparse.ArgumentParser(description="Simulate 7-Words Drive pedal on a real guitar DI WAV via Ngspice 45.2")
    ap.add_argument("--input", "-i", default="", help="Path to input guitar DI .wav (defaults to first .wav in 'audio_tests/input_di/')")
    ap.add_argument("--out-dir", "-o", default=DEFAULT_OUT_DIR, help="Output directory (default: audio_tests/r12_15k_rev11/)")
    ap.add_argument("--mode", choices=["tight", "fat", "both"], default="both", help="SW2 voicing mode (default: both)")
    ap.add_argument("--gain", type=float, default=0.65, help="GAIN knob (0.01..0.99, default 0.65)")
    ap.add_argument("--bass", type=float, default=0.60, help="BASS knob (0.01..0.99, default 0.60)")
    ap.add_argument("--mid", type=float, default=0.65, help="MID knob (0.01..0.99, default 0.65)")
    ap.add_argument("--treble", type=float, default=0.65, help="TREBLE knob (0.01..0.99, default 0.65)")
    ap.add_argument("--level", type=float, default=0.60, help="LEVEL knob (0.01..0.99, default 0.60)")
    ap.add_argument("--pickup-mv", type=float, default=280.0, help="Peak input voltage simulating pickup output in mVpk (default 280)")
    ap.add_argument("--start-seconds", type=float, default=0.0, help="Optional start offset in seconds")
    ap.add_argument("--max-seconds", type=float, default=0.0, help="Optional max duration to simulate in seconds (0 = full clip)")
    ap.add_argument("--ir", default="", help="Optional path to external Marshall 4x12 Impulse Response .wav")
    ap.add_argument("--r12", default="", help="Optional R12 feedback resistor override (e.g. '12k', '15k') to test U2B headroom mods")
    ap.add_argument("--tag", default="", help="Optional filename tag suffix (e.g. 'mod_R12_12k')")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    in_path = args.input if args.input else find_input_wav(DEFAULT_INPUT_DIR)
    fs, samples = read_wav_mono(in_path)

    if args.start_seconds > 0:
        samples = samples[int(round(args.start_seconds * fs)) :]
    if args.max_seconds > 0:
        samples = samples[: int(round(args.max_seconds * fs))]

    dur_s = len(samples) / fs
    stem = os.path.splitext(os.path.basename(in_path))[0]
    params = {
        "GAIN_POS": args.gain,
        "BASS_POS": args.bass,
        "MID_POS": args.mid,
        "TREB_POS": args.treble,
        "LVL_POS": args.level,
    }
    modes = [("TIGHT", False), ("FAT", True)] if args.mode == "both" else ([("TIGHT", False)] if args.mode == "tight" else [("FAT", True)])

    print(f"Input Guitar DI : {in_path} ({fs} Hz, {dur_s:.2f} s, scaled to {args.pickup_mv:.0f} mVpk)")
    print(f"Knob Settings   : GAIN={args.gain} BASS={args.bass} MID={args.mid} TREBLE={args.treble} LEVEL={args.level}")

    tag_suffix = f"_{args.tag}" if args.tag else ""
    results = {}
    for mname, is_fat in modes:
        print(f"Running real Ngspice 45.2 transient simulation [{mname}{tag_suffix}]...")
        v_raw, v_clip, dt = run_pedal_spice(samples, fs, args.pickup_mv, params, fat_mode=is_fat, r12_val=args.r12 or None)
        v_cab = apply_cab_4x12(v_raw, fs, ir_path=args.ir if args.ir else None)

        raw_wav = os.path.join(args.out_dir, f"{stem}_7words_{mname}{tag_suffix}_raw.wav")
        cab_wav = os.path.join(args.out_dir, f"{stem}_7words_{mname}{tag_suffix}_cab4x12.wav")
        write_wav_pcm16(raw_wav, fs, v_raw)
        write_wav_pcm16(cab_wav, fs, v_cab)

        raw_vpp = float(np.max(v_raw) - np.min(v_raw))
        clip_pos = float(np.max(v_clip))
        clip_neg = float(np.min(v_clip))
        results[mname] = {"raw": v_raw, "cab": v_cab, "raw_vpp": raw_vpp, "clip_pos": clip_pos, "clip_neg": clip_neg}
        print(
            f"  [{mname}{tag_suffix}] Done in {dt:.2f}s | Output: {raw_vpp:.2f} Vpp | Clip: +{clip_pos:.2f} V / {clip_neg:.2f} V\n"
            f"    -> {raw_wav}\n"
            f"    -> {cab_wav}"
        )

    out_png = os.path.join(args.out_dir, f"{stem}_7words{tag_suffix}_comparison.png")
    save_comparison_plot(out_png, fs, samples, results, f"{stem}{tag_suffix}")
    print(f"  -> {out_png}\nAll done!")


if __name__ == "__main__":
    main()
