# SPICE Simulation & ECAD Verification — 7-Words Drive (Deftones-Inspired Pedal)

All electrical numbers in this project were verified with real batch **Ngspice 45.2** and **KiCad 9.0.8 CLI** checks—zero synthetic or hand-drawn curves.

---

## 1. Reproducing the Verification Locally

```bash
# 1. Run batch SPICE simulation (.op, .ac, .tran -> generates .raw waveforms)
(cd simulation && ngspice -b seven_words_drive.cir)

# 2. Regenerate real Ngspice Bode & asymmetric clipping/FFT charts
python3 scripts/plot_spice_analysis.py

# 3. Run KiCad 9 Schematic ERC
kicad-cli sch erc --severity-all hardware/seven_words_drive.kicad_sch

# 4. Run KiCad 9 PCB DRC with zone refill & schematic parity
kicad-cli pcb drc --refill-zones --schematic-parity hardware/seven_words_drive.kicad_pcb
```

---

## 2. Ngspice 45.2 Measured Results (`simulation/seven_words_drive.cir`)

Simulated at baseline **"7 Words"** knob positions:  
`GAIN = 0.65`, `BASS = 0.60`, `MID = 0.65`, `TREBLE = 0.65`, `LEVEL = 0.60`, `TIGHT = OPEN (C4 = 100 nF)`, `V_in = 9.0 V DC`, bridge humbucker source (`R_pickup = 10 kΩ`, `250 mVpk` @ `164.8 Hz` E3).

### DC Operating Point (`.op`)

| Node / Metric | Measured (`ngspice 45.2`) | Target / Status |
|---|---:|---|
| Supply Current (`-I(V9V)`) | **7.51 mA** | Low-current 9V PSA friendly (`PASS`) |
| `VREF` & Op-Amp Outputs (`U1A, U1B, U2A, U2B`) | **4.282 V** | Centered `VCC/2`, zero DC saturation (`PASS`) |
| Output DC Offset (`V(fx_out)`) | **0.000 V** | Pop-free AC coupling (`PASS`) |
| 9V Rail RC Filter (`R15=47Ω, C17=100µF`) | `fc = 35.2 Hz`, `Q = 0.5`, `0 dB` peaking | Verified via `gemcad_power_and_spice_calc` (`PASS`) |

### AC Frequency Response (`20 Hz – 50 kHz`, `seven_words_ac.raw`)

![Real Ngspice AC Frequency Response — TIGHT vs FAT & Marshall FMV EQ](images/spice_bode_response.png)

| Frequency | Stage 1 (`st1_out`) | Marshall FMV EQ (`tone_out / tone_in`) | Overall Gain (`fx_out`, `TIGHT`, `R12=15k`) | Sonic Function |
|---|---:|---:|---:|---|
| **82 Hz** (Low E2) | `+11.35 dB` | `-1.54 dB` | **`+27.34 dB`** (`+33.67 dB` in `FAT`) | `-11.15 dB` pre-clipping bass tightening (`Δ +6.33 dB` in `FAT`) → percussive palm-mutes |
| **250 Hz** | — | `-4.51 dB` | **`+39.82 dB`** | Punchy low-mid body without mud |
| **650 Hz** | — | `-5.30 dB` (`-13.06` to `-4.13 dB` MID sweep) | **`+46.01 dB`** | Classic shallow Marshall dip with `+8.93 dB` `B10K` MID authority |
| **1.0 kHz** | `+22.50 dB` | `-4.47 dB` | **`+48.25 dB`** | Forward, aggressive *Adrenaline* midrange |
| **2.78 kHz** (Peak) | — | `-2.54 dB` (2.5k) | **`+50.86 dB`** | Upper-mid JMP-1 / ADA MP-1 pick-attack bark |
| **5.0–7.0 kHz** | — | `-1.94 dB` (`-4.71` to `-0.53 dB` TREBLE) | **`+47.95 dB`** (7k) | Smooth anti-fizz top-end roll-off (`C8 = 220pF`, `C15 = 470pF`) |

### Transient Asymmetric Clipping & Harmonics (`164.8 Hz` E3, `seven_words_tran.raw`)

![Real Ngspice Asymmetric Clipping Waveforms & FFT Harmonic Spectrum](images/spice_clipping_waveforms.png)

| Measurement | Measured (`ngspice 45.2`, `R12 = 15k`) | Notes |
|---|---:|---|
| Positive Clip Peak (`v(clip_node) - v(vref)`) | **`+1.85 V`** (`250 mVpk`) | Red 5 mm LED (`D2`) forward knee |
| Negative Clip Peak (`v(clip_node) - v(vref)`) | **`-1.17 V`** (`250 mVpk`) | `2× 1N4148` (`D3+D4`) in series → asymmetric clipping threshold |
| Pedal Output Swing (`fx_out` @ `LEVEL = 6/10`) | **`2.60 Vpp`** (`+1.30 V / -1.31 V`) | High-headroom `U2B` (`+8.0 dB` / `2.5×`, `THD = 34.5%`, `3f₁ = -11.8 dBc`) — preserves FMV EQ shaping without op-amp rail brickwalling |
| Note-Decay Asymmetry (`15 mVpk` clip node) | **`2f₁ = -33.7 dBc`** vs. `3f₁ = -37.7 dBc` | **`+3.9 dB` even-order harmonic dominance** during chord decay |

### Real-Guitar DI Audio Verification (`audio_tests/`)

See [`audio_tests/README.md`](../audio_tests/README.md) for real electric guitar `.wav` recordings processed directly through `seven_words_drive.cir` via `scripts/simulate_guitar_audio.py`, including the A/B benchmark showing how `R12 = 15k` reduced `U2B` rail-pinned samples from `86.5%` to `17.6%` and boosted `2–6 kHz` pick-attack clarity by `+44%`.

---

## 3. Modding & Experimenting in SPICE

Edit the `.param` lines at the top of [`simulation/seven_words_drive.cir`](../simulation/seven_words_drive.cir) to audition tone mods before building:
- **Test FAT mode (`135 Hz`):** Uncomment `* C4B st1_cap vref 150n` in `simulation/seven_words_drive.cir`.
- **Symmetrical Marshall Guv'nor clipping:** Replace `D3+D4` with a second `DLED_RED` antiparallel to `D2` (`±1.85 V` higher headroom, cleaner crunch).
- **Heavier Nu-Metal / Recto Scoop:** Reduce `MID_POS` from `0.65` to `0.20` and increase `BASS_POS` to `0.75`.

---

## 4. KiCad 9.0.8 ECAD Verification Summary

- **Schematic ERC (`hardware/seven_words_drive.kicad_sch`):** `0` errors, `0` electrical warnings.
- **PCB DRC (`hardware/seven_words_drive.kicad_pcb`):** `0` errors, `0` unconnected nets, `0` schematic parity mismatches, `0` clearance/silkscreen/courtyard/isolated-copper violations.
