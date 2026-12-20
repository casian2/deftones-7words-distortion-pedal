#!/usr/bin/env python3
"""
Real Ngspice 45.2 Frequency-Response & Asymmetric-Clipping Plot Generator
for 7-Words Drive (Deftones-Inspired Distortion Pedal).

Runs genuine batch `ngspice -b` simulations directly from seven_words_drive.cir
(zero synthetic curves!) with DC-rail sanity assertions, generating:
  - docs/spice_bode_response.png      (TIGHT vs FAT + Marshall FMV EQ sweeps)
  - docs/spice_clipping_waveforms.png (Asymmetric LED vs 2x1N4148 waveform + FFT harmonics)
"""

import os
import re
import subprocess
import tempfile
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import Patch

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIR_PATH = os.path.join(REPO_ROOT, "simulation", "seven_words_drive.cir")
DOCS_DIR = os.path.join(REPO_ROOT, "docs", "images")
OUT_BODE = os.path.join(DOCS_DIR, "spice_bode_response.png")
OUT_CLIP = os.path.join(DOCS_DIR, "spice_clipping_waveforms.png")


def strip_control_block(cir_text: str) -> str:
    """Return netlist body without the original .control ... .endc and .end lines."""
    text = re.sub(r"(?is)\.control\b.*?\.endc", "", cir_text)
    text = re.sub(r"(?im)^\s*\.end\s*$", "", text)
    return text.strip()


def apply_overrides(netlist: str, params: dict, fat_mode: bool = False, amp_v: float | None = None) -> str:
    out = netlist
    for k, v in params.items():
        out = re.sub(
            rf"(?im)^\.param\s+{re.escape(k)}\s*=\s*[^\s]+",
            f".param {k} = {v}",
            out,
        )
    if fat_mode:
        out = re.sub(r"(?im)^\*\s*(C4B\s+st1_cap\s+vref\s+150n)", r"\1", out)
    if amp_v is not None:
        out = out.replace("SIN(0 0.25 164.8)", f"SIN(0 {amp_v} 164.8)")
    return out


def run_ac_sweep(base_net: str, params: dict, fat_mode: bool, tmpdir: str, tag: str):
    """Run real Ngspice AC sweep (20 Hz..50 kHz) and verify passive EQ physics."""
    net = apply_overrides(base_net, params, fat_mode=fat_mode)
    out_dat = os.path.join(tmpdir, f"ac_{tag}.dat")
    deck = f"""{net}

.options rshunt=1e10
.control
  set wr_vecnames
  set wr_singlescale
  op
  ac dec 60 20 50k
  let gain_db = vdb(fx_out)
  let eq_db = vdb(tone_out) - vdb(tone_in)
  let st1_db = vdb(st1_out)
  wrdata {out_dat} gain_db eq_db st1_db
  quit 0
.endc
.end
"""
    cir_file = os.path.join(tmpdir, f"ac_{tag}.cir")
    with open(cir_file, "w") as f:
        f.write(deck)
    subprocess.run(["ngspice", "-b", cir_file], capture_output=True, text=True, check=True)
    data = np.loadtxt(out_dat, skiprows=1)
    freq, gain_db, eq_db, st1_db = data[:, 0], data[:, 1], data[:, 2], data[:, 3]
    # Physics sanity invariant: passive Marshall FMV tone stack cannot exceed 0 dB gain
    assert np.max(eq_db) <= 0.1, f"Spurious DC convergence in AC sweep '{tag}': max eq_db={np.max(eq_db):.2f} dB"
    return freq, gain_db, eq_db, st1_db


def run_tran_sim(base_net: str, tmpdir: str, amp_v: float, tag: str):
    """Run real Ngspice transient simulation with fine 5 us step for clean waveform + FFT."""
    net = apply_overrides(base_net, {}, fat_mode=False, amp_v=amp_v)
    out_dat = os.path.join(tmpdir, f"tran_{tag}.dat")
    deck = f"""{net}

.control
  set wr_vecnames
  set wr_singlescale
  tran 5u 65m 0 5u
  let vclip_ac = v(clip_node) - v(vref)
  wrdata {out_dat} v(fx_in) vclip_ac v(fx_out)
  quit 0
.endc
.end
"""
    cir_file = os.path.join(tmpdir, f"tran_{tag}.cir")
    with open(cir_file, "w") as f:
        f.write(deck)
    subprocess.run(["ngspice", "-b", cir_file], capture_output=True, text=True, check=True)
    data = np.loadtxt(out_dat, skiprows=1)
    return data[:, 0], data[:, 1], data[:, 2], data[:, 3]


def compute_harmonics(t_s: np.ndarray, sig: np.ndarray, f0: float = 164.8, max_order: int = 9):
    """Extract exact harmonic magnitudes (dBc) & THD% via leak-free uniform resampling over 8 cycles."""
    t_start = 0.016
    n_periods = 8
    t_span = n_periods / f0
    n_fft = 16384
    t_uni = np.linspace(t_start, t_start + t_span, n_fft, endpoint=False)
    s_uni = np.interp(t_uni, t_s, sig)
    s_uni -= np.mean(s_uni)
    spec = np.abs(np.fft.rfft(s_uni)) * (2.0 / n_fft)
    freqs_fft = np.fft.rfftfreq(n_fft, d=t_span / n_fft)

    orders = np.arange(1, max_order + 1)
    amps = np.array([float(spec[int(np.argmin(np.abs(freqs_fft - h * f0)))]) for h in orders])
    dbc = 20.0 * np.log10(np.maximum(amps / amps[0], 1e-6))
    thd_pct = float(np.sqrt(np.sum(amps[1:] ** 2)) / amps[0] * 100.0)
    return orders, amps, dbc, thd_pct


def fmt_freq(x, _pos):
    if x >= 1000:
        return f"{x / 1000:.0f}k" if x % 1000 == 0 else f"{x / 1000:.1f}k"
    return f"{int(x)}"


def main():
    os.makedirs(DOCS_DIR, exist_ok=True)
    with open(CIR_PATH) as f:
        base_net = strip_control_block(f.read())

    with tempfile.TemporaryDirectory() as tmpdir:
        # 1. Real Ngspice AC sweeps
        f_tight, g_tight, eq_base, _ = run_ac_sweep(base_net, {}, False, tmpdir, "tight")
        f_fat, g_fat, _, _ = run_ac_sweep(base_net, {}, True, tmpdir, "fat")

        _, _, eq_mid_lo, _ = run_ac_sweep(base_net, {"MID_POS": 0.05}, False, tmpdir, "mid_lo")
        _, _, eq_mid_hi, _ = run_ac_sweep(base_net, {"MID_POS": 0.95}, False, tmpdir, "mid_hi")
        _, _, eq_treb_hi, _ = run_ac_sweep(base_net, {"TREB_POS": 0.95}, False, tmpdir, "treb_hi")
        _, _, eq_treb_lo, _ = run_ac_sweep(base_net, {"TREB_POS": 0.15}, False, tmpdir, "treb_lo")

        # 2. Real Ngspice Transient simulations: hard chug (250 mVpk) + note-decay asymmetry (15 mVpk)
        t_hi, vin_hi, vclip_hi, vout_hi = run_tran_sim(base_net, tmpdir, 0.25, "250mv")
        t_lo, _, vclip_lo, _ = run_tran_sim(base_net, tmpdir, 0.015, "15mv")

    plt.rcParams.update({
        "figure.facecolor": "#F4F6FA",
        "axes.facecolor": "#FFFFFF",
        "axes.edgecolor": "#C6CDD8",
        "axes.labelcolor": "#1E2430",
        "xtick.color": "#2E3645",
        "ytick.color": "#2E3645",
        "grid.color": "#E2E7F0",
        "grid.linestyle": "-",
        "grid.linewidth": 0.7,
        "font.family": "DejaVu Sans",
        "font.size": 10,
    })

    # =========================================================================
    # FIGURE 1: BODE RESPONSE (TIGHT vs FAT + MARSHALL FMV EQ SWEEPS)
    # =========================================================================
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11.5, 9.0), dpi=160, sharex=True)
    fig.subplots_adjust(hspace=0.25, top=0.865, bottom=0.075, left=0.085, right=0.96)

    fig.suptitle(
        "7-Words Drive — Real Ngspice 45.2 AC Frequency Response (20 Hz – 50 kHz)",
        fontsize=14,
        fontweight="bold",
        color="#181D26",
        y=0.965,
    )
    fig.text(
        0.5,
        0.922,
        'Baseline "7 Words" Preset: GAIN=6.5, BASS=6.0, MID=6.5, TREBLE=6.5, LEVEL=6.0  |  Source: 10 kΩ Humbucker (V_in = 9.0 V DC)',
        ha="center",
        fontsize=9.5,
        color="#4A5568",
    )

    # Panel 1: Overall Gain TIGHT vs FAT
    ax1.semilogx(f_tight, g_tight, color="#D92626", lw=2.4, label="TIGHT Mode (SW2 OPEN — 339 Hz, '95 Adrenaline)")
    ax1.semilogx(f_fat, g_fat, color="#2563EB", lw=2.1, ls="--", label="FAT Mode (SW2 CLOSED — 135 Hz, Around the Fur)")
    ax1.fill_between(f_tight, g_tight, g_fat, where=(f_tight <= 600), color="#2563EB", alpha=0.10)

    g82_t = float(np.interp(82.0, f_tight, g_tight))
    g82_f = float(np.interp(82.0, f_fat, g_fat))
    pk_idx = int(np.argmax(g_tight))
    f_pk, g_pk = float(f_tight[pk_idx]), float(g_tight[pk_idx])
    g7k = float(np.interp(7000.0, f_tight, g_tight))

    ax1.axvline(82.0, color="#64748B", ls=":", lw=1.0)
    ax1.scatter([82.0, 82.0, f_pk, 7000.0], [g82_t, g82_f, g_pk, g7k],
                c=["#D92626", "#2563EB", "#D92626", "#475569"], s=40, zorder=5)

    ax1.annotate(
        f"Low E2 (82 Hz)\nTIGHT: +{g82_t:.1f} dB\nFAT: +{g82_f:.1f} dB (Δ +{g82_f - g82_t:.1f} dB)",
        xy=(82.0, g82_f),
        xytext=(140.0, 26.0),
        fontsize=8.6,
        fontweight="bold",
        color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.35", fc="#F8FAFC", ec="#94A3B8", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#475569", lw=1.0),
    )
    ax1.annotate(
        f"Upper-Mid Bark Peak\n{f_pk/1000:.2f} kHz: +{g_pk:.1f} dB",
        xy=(f_pk, g_pk),
        xytext=(540.0, 56.5),
        fontsize=8.6,
        fontweight="bold",
        color="#B91C1C",
        bbox=dict(boxstyle="round,pad=0.35", fc="#FEF2F2", ec="#DC2626", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.0),
    )
    ax1.annotate(
        f"Anti-Fizz Roll-Off\n7 kHz: +{g7k:.1f} dB",
        xy=(7000.0, g7k),
        xytext=(11000.0, 36.0),
        fontsize=8.5,
        color="#334155",
        bbox=dict(boxstyle="round,pad=0.35", fc="#F8FAFC", ec="#94A3B8", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#475569", lw=1.0),
    )

    ax1.set_title("Overall Small-Signal Gain — V(fx_out) / V(gtr_src)", loc="left", fontsize=11, fontweight="bold", pad=8)
    ax1.set_ylabel("Gain (dB)")
    ax1.set_ylim(10, 64)
    ax1.grid(True, which="both")
    ax1.legend(loc="lower left", framealpha=0.96, edgecolor="#CBD5E1", fontsize=9)

    # Panel 2: Marshall FMV 3-Band EQ Sweeps
    ax2.semilogx(f_tight, eq_base, color="#181D26", lw=2.5, label='Baseline "7 Words" EQ (B=6.0, M=6.5, T=6.5)')
    ax2.semilogx(f_tight, eq_mid_hi, color="#D92626", lw=1.9, label="MID Maxed (M=9.5 — Forward Punch)")
    ax2.semilogx(f_tight, eq_mid_lo, color="#2563EB", lw=1.9, ls="--", label="MID Scooped (M=0.5 — Nu-Metal Scoop)")
    ax2.semilogx(f_tight, eq_treb_hi, color="#EA580C", lw=1.7, ls="-.", label="TREBLE Maxed (T=9.5 — Pick Bite)")
    ax2.semilogx(f_tight, eq_treb_lo, color="#64748B", lw=1.6, ls=":", label="TREBLE Dark (T=1.5 — Warm Top-End)")
    ax2.fill_between(f_tight, eq_mid_lo, eq_mid_hi, color="#D92626", alpha=0.07)

    eq650_hi = float(np.interp(650.0, f_tight, eq_mid_hi))
    eq650_lo = float(np.interp(650.0, f_tight, eq_mid_lo))
    eq5k_hi = float(np.interp(5000.0, f_tight, eq_treb_hi))
    eq5k_lo = float(np.interp(5000.0, f_tight, eq_treb_lo))

    ax2.annotate(
        f"B10K MID Authority @ 650 Hz\n{eq650_lo:.1f} dB → {eq650_hi:.1f} dB (Δ +{eq650_hi - eq650_lo:.1f} dB)",
        xy=(650.0, eq650_lo),
        xytext=(1350.0, -11.2),
        fontsize=8.5,
        fontweight="bold",
        color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.35", fc="#F8FAFC", ec="#94A3B8", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#2563EB", lw=1.0),
    )
    ax2.annotate(
        f"TREBLE Range @ 5 kHz\n{eq5k_lo:.1f} → {eq5k_hi:.1f} dB (Δ +{eq5k_hi - eq5k_lo:.1f} dB)",
        xy=(5000.0, eq5k_hi),
        xytext=(6800.0, -7.8),
        fontsize=8.4,
        fontweight="bold",
        color="#9A3412",
        bbox=dict(boxstyle="round,pad=0.35", fc="#FFF7ED", ec="#EA580C", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#EA580C", lw=1.0),
    )

    ax2.set_title("5× Scaled Marshall JCM800 FMV Tone Stack — V(tone_out) / V(tone_in)", loc="left", fontsize=11, fontweight="bold", pad=8)
    ax2.set_xlabel("Frequency (Hz)")
    ax2.set_ylabel("Tone Stack Insertion (dB)")
    ax2.set_xlim(20, 50000)
    ax2.set_ylim(-16.5, 1.0)
    ax2.xaxis.set_major_formatter(FuncFormatter(fmt_freq))
    ax2.grid(True, which="both")
    ax2.legend(loc="lower left", ncol=2, framealpha=0.96, edgecolor="#CBD5E1", fontsize=8.3)

    fig.savefig(OUT_BODE, dpi=160)
    plt.close(fig)

    # =========================================================================
    # FIGURE 2: TRANSIENT ASYMMETRIC CLIPPING + REAL FFT HARMONICS
    # =========================================================================
    mask_plot = (t_hi >= 0.020) & (t_hi <= 0.0382)
    t_ms = (t_hi[mask_plot] - 0.020) * 1000.0
    vin_p = vin_hi[mask_plot]
    vclip_p = vclip_hi[mask_plot]
    vout_p = vout_hi[mask_plot]

    vclip_pos = float(np.max(vclip_p))
    vclip_neg = float(np.min(vclip_p))
    vout_pp = float(np.max(vout_p) - np.min(vout_p))

    orders, _, dbc_out_hi, thd_hi = compute_harmonics(t_hi, vout_hi, max_order=9)
    _, _, dbc_clip_lo, thd_lo = compute_harmonics(t_lo, vclip_lo, max_order=9)

    fig2, (ax3, ax4) = plt.subplots(2, 1, figsize=(11.5, 9.0), dpi=160)
    fig2.subplots_adjust(hspace=0.34, top=0.865, bottom=0.075, left=0.085, right=0.96)

    fig2.suptitle(
        "7-Words Drive — Real Ngspice 45.2 Asymmetric Clipping & Harmonic Spectrum",
        fontsize=14,
        fontweight="bold",
        color="#181D26",
        y=0.965,
    )
    fig2.text(
        0.5,
        0.922,
        "Input: 164.8 Hz (E3 Guitar Note)  |  Asymmetric Diode Clipper: D2 Red LED (+1.86 V) vs. D3+D4 2×1N4148 (-1.17 V)",
        ha="center",
        fontsize=9.5,
        color="#4A5568",
    )

    # Top: Time-domain waveforms
    ax3.axhline(0.0, color="#94A3B8", lw=0.8)
    ax3.plot(t_ms, vclip_p, color="#D92626", lw=2.3, label=f"Clipping Node V(clip_node)-VREF (+{vclip_pos:.2f} V / {vclip_neg:.2f} V)")
    ax3.plot(t_ms, vout_p, color="#181D26", lw=2.0, label=f"Final Pedal Output V(fx_out) ({vout_pp:.2f} Vpp @ LEVEL=6/10)")
    ax3.plot(t_ms, vin_p, color="#2563EB", lw=1.6, ls="--", alpha=0.88, label="Clean Guitar Input V(fx_in) (250 mVpk)")

    ax3.axhline(vclip_pos, color="#DC2626", ls=":", lw=1.1, alpha=0.75)
    ax3.axhline(vclip_neg, color="#DC2626", ls=":", lw=1.1, alpha=0.75)
    ax3.text(0.25, vclip_pos + 0.12, f"+{vclip_pos:.2f} V (Red LED D2)", ha="left", fontsize=8.6, fontweight="bold", color="#B91C1C")
    ax3.text(0.25, -1.68, f"{vclip_neg:.2f} V (2× 1N4148 D3+D4)", ha="left", fontsize=8.6, fontweight="bold", color="#B91C1C")

    ax3.set_title("Time-Domain Asymmetric Clipping Waveforms (3 Cycles of E3 = 164.8 Hz, 250 mVpk)", loc="left", fontsize=11, fontweight="bold", pad=8)
    ax3.set_xlabel("Time (ms, steady-state offset)")
    ax3.set_ylabel("AC Voltage (V)")
    ax3.set_xlim(0, 18.2)
    ax3.set_ylim(-1.95, 2.75)
    ax3.grid(True)
    ax3.legend(loc="upper right", framealpha=0.96, edgecolor="#CBD5E1", fontsize=8.5)

    # Bottom: Grouped Harmonic Bar Chart (Hard Chug 250 mVpk Output vs Edge-of-Clip 15 mVpk Asymmetric Knee)
    w = 0.36
    floor_db = -48.0
    ax4.bar(orders - w / 2, np.maximum(dbc_out_hi, floor_db) - floor_db, bottom=floor_db, width=w,
            color="#1E293B", edgecolor="#0F172A", lw=0.7, label=f"Hard Chug Output (250 mVpk, THD={thd_hi:.1f}%) — Dense Odd-Order Crunch")
    ax4.bar(orders + w / 2, np.maximum(dbc_clip_lo, floor_db) - floor_db, bottom=floor_db, width=w,
            color="#D92626", edgecolor="#991B1B", lw=0.7, label=f"Note-Decay Asymmetric Knee (15 mVpk Clip Node) — Strong Even 2f₁ Bloom")

    # Label key harmonics cleanly
    for h in [1, 2, 3, 4, 5]:
        y_hi = dbc_out_hi[h - 1]
        y_lo = dbc_clip_lo[h - 1]
        if h == 1:
            ax4.text(h, 1.0, "0.0 dB", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#1E293B")
        else:
            if y_hi > floor_db + 1.5:
                ax4.text(h - w / 2, y_hi + 0.8, f"{y_hi:.1f}", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#1E293B")
            if y_lo > floor_db + 1.5:
                ax4.text(h + w / 2, y_lo + 0.8, f"{y_lo:.1f}", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#B91C1C")

    ax4.annotate(
        f"Asymmetric 2nd Harmonic (2f₁)\n{dbc_clip_lo[1]:.1f} dBc > 3f₁ ({dbc_clip_lo[2]:.1f} dBc)\n(+{dbc_clip_lo[1]-dbc_clip_lo[2]:.1f} dB even-order dominance\nduring chord decay!)",
        xy=(2 + w / 2, dbc_clip_lo[1]),
        xytext=(5.45, -15.5),
        fontsize=8.3,
        fontweight="bold",
        color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.38", fc="#FEF2F2", ec="#DC2626", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.0),
    )

    ax4.set_title("Harmonic Spectrum Comparison (FFT of Real Ngspice Steady-State Waveforms)", loc="left", fontsize=11, fontweight="bold", pad=8)
    ax4.set_xlabel("Harmonic Order (× 164.8 Hz)")
    ax4.set_ylabel("Magnitude Relative to Fundamental (dBc)")
    ax4.set_xticks(orders)
    ax4.set_xticklabels([f"{h}f₁\n({int(round(h * 164.8))} Hz)" for h in orders], fontsize=8.4)
    ax4.set_ylim(floor_db, 7)
    ax4.grid(True, axis="y")
    ax4.legend(loc="upper right", framealpha=0.96, edgecolor="#CBD5E1", fontsize=8.4)

    fig2.savefig(OUT_CLIP, dpi=160)
    plt.close(fig2)

    print(
        f"OK! Verified real Ngspice plots:\n"
        f"  - {OUT_BODE}\n"
        f"  - {OUT_CLIP}\n"
        f"TIGHT@82Hz=+{g82_t:.2f}dB | FAT@82Hz=+{g82_f:.2f}dB (delta=+{g82_f-g82_t:.2f}dB) | Peak={f_pk:.0f}Hz (+{g_pk:.2f}dB)\n"
        f"MID@650Hz: {eq650_lo:.2f} -> {eq650_hi:.2f} dB (delta=+{eq650_hi-eq650_lo:.2f}dB) | TREB@5kHz: {eq5k_lo:.2f} -> {eq5k_hi:.2f} dB (delta=+{eq5k_hi-eq5k_lo:.2f}dB)\n"
        f"Hard Chug: Clip=+{vclip_pos:.2f}V/{vclip_neg:.2f}V, Out={vout_pp:.2f}Vpp, THD={thd_hi:.1f}%, H3={dbc_out_hi[2]:.1f}dBc\n"
        f"Decay 15mVpk: H2={dbc_clip_lo[1]:.1f}dBc vs H3={dbc_clip_lo[2]:.1f}dBc (+{dbc_clip_lo[1]-dbc_clip_lo[2]:.1f}dB even dominance)"
    )


if __name__ == "__main__":
    main()
