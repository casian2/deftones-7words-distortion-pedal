# Real-Guitar Ngspice Audio Verification Suite (`audio_tests/`)

Real electric guitar Direct Input (DI) `.wav` recordings processed directly through the complete **Ngspice 45.2** SPICE netlist ([`simulation/seven_words_drive.cir`](../simulation/seven_words_drive.cir)) via XSPICE `filesource` — zero synthetic DSP approximations.

---

## Folder Structure

- **`input_di/`** — Clean dry guitar DI recordings (`44.1 kHz`, 16-bit mono):
  - [`studio_humbucker_riff_di.wav`](input_di/studio_humbucker_riff_di.wav) — 12.0 s dry studio heavy riff clip extracted from the open-source [GuitarML/GuitarLSTM](https://github.com/GuitarML/GuitarLSTM) DI dataset (`ts9_test1_in_FP32.wav`).
  - [`pentatonic_melody_A_major_di.wav`](input_di/pentatonic_melody_A_major_di.wav) — 11.1 s clean electric guitar melody (A major, 120 BPM).
- **`r12_15k_rev11/`** — **Official Rev 1.1 High-Headroom Circuit (`R12 = 15k`, `U2B` `+8.0 dB` / `2.5×`)**:
  - `*_cab4x12.wav` — Ready to listen on headphones/speakers (passed through Marshall 1960 4×12 Celestion speaker voicing).
  - `*_raw.wav` — Direct pedal `OUT` jack signal (for loading into any DAW with your own 4×12 Impulse Response).
  - `*_comparison.png` — Input DI vs. `TIGHT` / `FAT` waveform & Power Spectral Density plots.
- **`r12_33k_legacy_ab/`** — Legacy Rev 1.0 (`R12 = 33k`, `U2B` `+12.7 dB`) A/B reference on the studio riff.

---

## Why Real-Guitar Testing Led to the `R12 = 15k` Rev 1.1 Upgrade

Running the real studio dry humbucker riff (`GAIN = 6.5`, `BASS = 6.0`, `MID = 6.5`, `TREBLE = 6.5`, `LEVEL = 6.5`, `280 mVpk`) exposed post-EQ rail clipping in `U2B` with the legacy `R12 = 33k` value — fixed cleanly by changing a single `1/4W` resistor (`R12: 33k → 15k`, zero PCB/Gerber changes required):

| Circuit Variant (`studio_humbucker_riff_di.wav`) | `U2B` Rail-Pinned Samples (`raw >95%`) | Crest Factor (`raw` / `cab`) | Low (`60–250 Hz`, `cab`) | Mid (`250–2k`, `cab`) | Pick-Attack Bite (`2–6 kHz`, `cab`) | Fizz (`>6 kHz`) |
|---|---:|---:|---:|---:|---:|---:|
| **`TIGHT` — `R12 = 33k` (Legacy)** | `86.5%` | `0.5 dB` / `10.8 dB` | `55.2%` | `37.6%` | `7.2%` | `0.01%` |
| **`TIGHT` — `R12 = 15k` (Rev 1.1 Official)** | **`17.6%`** *(~5× cleaner)* | **`2.4 dB` / `11.4 dB`** | **`51.3%`** *(tighter)* | `38.3%` | **`10.4%`** *(+44% bite)* | `0.01%` |
| **`FAT` — `R12 = 33k` (Legacy)** | `89.5%` | `0.4 dB` / `10.6 dB` | `70.4%` | `24.9%` | `4.6%` | `0.00%` |
| **`FAT` — `R12 = 15k` (Rev 1.1 Official)** | **`27.9%`** | **`1.9 dB` / `11.1 dB`** | **`68.1%`** | `25.4%` | **`6.5%`** | `0.01%` |

![Real Guitar Studio Riff Comparison — Rev 1.1 R12=15k](r12_15k_rev11/studio_riff_comparison.png)

---

## Re-Running on Your Own Guitar DI Recording

Drop any mono or stereo `.wav` recording into `audio_tests/input_di/` and run:

```bash
python3 scripts/simulate_guitar_audio.py \
  --input audio_tests/input_di/your_riff_di.wav \
  --mode both \
  --gain 0.65 --bass 0.60 --mid 0.65 --treble 0.65 --level 0.65 \
  --pickup-mv 280
```

Pass `--ir path/to/your_4x12_ir.wav` to convolve with any external Marshall 1960 / V30 Impulse Response.
