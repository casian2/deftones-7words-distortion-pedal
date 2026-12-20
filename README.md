# 7-Words Drive — Deftones-Inspired Analog Guitar Distortion Pedal

> **Open-Source Hardware (OSHW) High-Gain Guitar Distortion Pedal — "7 Words" Tone (KiCad 9 + Ngspice + Build123d 125B CAD)**  
> Engineered to capture Stephen Carpenter's raw, tight, upper-mid-forward rhythm tone from **Deftones — *"7 Words"*** (*Adrenaline*, 1995: Marshall JMP-1 / JCM800 + ADA MP-1 preamp crunch into Marshall 1960 4×12).  
> *Independent community DIY project inspired by the 1995 Adrenaline guitar sound; not affiliated with or endorsed by Deftones, Marshall, or ADA.*

![7-Words Drive 125B Pedal 3D Studio Multi-View](docs/images/seven_words_drive_pedal_assembly_views.png)

---

## Highlights

- **Authentic '95 *Adrenaline* Voicing:** Cascaded dual-op-amp gain structure (`2× TL072`) with tight pre-clipping bass filtering (`339 Hz` / `135 Hz` switchable) so fast E-standard palm-mutes stay dry and percussive instead of flubby.
- **Asymmetric LED + Silicon Clipping:** `+1.86 V` Red LED (`D2`) vs. `-1.18 V` dual series `1N4148` (`D3+D4`) generates even-order harmonics for gritty 12AX7-style bark without manual JFET biasing.
- **5× Scaled Marshall JCM800 FMV 3-Band EQ:** Driven by a dedicated unity-gain cathode-follower buffer (`U2A`), with an expanded `B10K` **MID** control for forward 90s alt-metal midrange punch (no dead modern mid-scoop).
- **100% Real-Solver Verified (ECAD + SPICE + MCAD):**
  - **KiCad 9.0.8 ERC:** `0` errors, `0` electrical warnings
  - **KiCad 9.0.8 PCB DRC (`--refill-zones --schematic-parity`):** `0` errors, `0` unconnected nets, `0` schematic parity errors
  - **Ngspice 45.2 SPICE + Real Guitar Audio Verified:** `.op`, `.ac` (20 Hz–50 kHz), `.tran` asymmetric clipping + FFT harmonics, and real electric guitar DI `.wav` audio simulations in [`audio_tests/`](audio_tests/README.md) (upgraded `R12 = 15k` Rev 1.1 high-headroom `U2B` stage for `+44%` crisper pick-attack bite)
  - **Build123d / OpenCASCADE 3D Mechanical Audit:** `109/109` valid B-Rep solids, `0` collisions, `0` floating parts, `0` near-miss gaps — verified `+3.40 mm` PCB-to-3PDT wire clearance, `+1.50 mm` jack-to-PCB & `+1.60 mm` jack-to-corner-boss clearance, and flush `90°` countersunk M3 bottom-lid screws (`Z = 0.00 mm`)
- **Ultra-Budget DIY Build:** **~\$16.16 (~74 RON)** in parts + 125B enclosure, or **~\$16.56 (~76 RON)** including 1 PCB share (see [`docs/BOM.md`](docs/BOM.md)).

---

## Controls & Signal Path

| Control | Taper / Value | Function | "7 Words" Baseline |
|---|---|---|---|
| **GAIN** (`RV1`) | `A100K` (Log) | Interstage drive with `220 pF` treble-bleed bright cap | `6.5 / 10` |
| **BASS** (`RV3`) | `A250K` (Log) | Marshall FMV low-frequency shelf | `6.0 / 10` |
| **MID** (`RV4`) | `B10K` (Lin) | Expanded Marshall midrange authority | `6.5 / 10` |
| **TREBLE** (`RV2`) | `B50K` (Lin) | Upper-mid & treble bite | `6.5 / 10` |
| **LEVEL** (`RV5`) | `A100K` (Log) | Master output volume (`2.60 Vpp` @ 6/10) | `6.0 / 10` |
| **TIGHT / FAT** (`SW2`) | SPST Toggle | `OPEN`: `339 Hz` (*Adrenaline* Tight) · `CLOSED`: `135 Hz` (Fat) | `OPEN (TIGHT)` |

- **Power:** Standard **9V DC Center-Negative** (Boss PSA), `7.51 mA` total current draw, Schottky reverse-polarity protection (`1N5817`), `35.2 Hz` RC rail filter, stiff `VREF` (`4.28 V`).
- **Bypass:** Mechanical **3PDT True Bypass** with anti-pop input pulldown (`R0 = 1M`) and status LED (`D5`).

---

## Visual Previews

### Internal 125B Mechanical Cutaway (`X = 0.0 mm` — 0 Collisions)

![Internal Longitudinal Cutaway](docs/images/seven_words_drive_pedal_assembly_cutaway.png)

### PCB 3D & Schematic

| PCB Component Side (`F.Cu`) | PCB Controls Side (`B.Cu` — Hammond 125B) |
|---|---|
| ![PCB 3D Top View](docs/images/seven_words_drive_3d_top_iso.png) | ![PCB 3D Bottom View](docs/images/seven_words_drive_3d_bottom_iso.png) |

### SPICE Verification & 1:1 Faceplate Artwork

| Real Ngspice 45.2 Bode (`TIGHT` vs. `FAT` + FMV EQ) | Asymmetric Clipping & FFT Harmonics |
|---|---|
| ![SPICE Bode Response](docs/images/spice_bode_response.png) | ![SPICE Clipping & FFT](docs/images/spice_clipping_waveforms.png) |

| 1:1 Hammond 125B Faceplate Artwork (UV Print & Clear Decal) | Schematic (KiCad 9 A3 — 0 ERC Errors) |
|---|---|
| ![Faceplate Artwork](docs/images/faceplate_artwork_preview.png) | ![Schematic](docs/images/schematic_preview.png) |

---

## Repository Structure

```text
deftones-7words-distortion-pedal/
├── README.md                                        # Project overview & quickstart
├── LICENSE                                          # MIT Open-Source License
├── CONTRIBUTING.md                                  # How to modify, verify, and submit tone mods
├── docs/                                            # Guides, BOM, verification & imagery
│   ├── BOM.md                                       # Full priced Bill of Materials (USD / RON) & cheapest suppliers
│   ├── BOM_seven_words_drive.csv                    # Machine-readable priced BOM
│   ├── BUILD_GUIDE.md                               # Assembly order, 125B drill coordinates, 3PDT wiring & tests
│   ├── SIMULATION.md                                # Ngspice 45.2 & KiCad 9 ERC/DRC verification results
│   └── images/                                      # Studio CAD renders, PCB previews, schematic & SPICE plots
├── hardware/                                        # Native KiCad 9 ECAD project
│   ├── seven_words_drive.kicad_pro                  # KiCad 9 project file
│   ├── seven_words_drive.kicad_sch                  # Standalone schematic (embedded symbols, 0 ERC errors)
│   ├── seven_words_drive.kicad_pcb                  # 2-layer PCB (56.0 x 76.0 mm, Hammond 125B, 0 DRC errors)
│   ├── seven_words_drive.pdf                        # Print-ready A3 schematic PDF
│   └── 3d_models/                                   # Custom VRML models (${KIPRJMOD}/3d_models/)
├── manufacturing/                                   # Ready-to-order fabrication, drill & print assets
│   ├── seven_words_drive_gerbers.zip                # Ready-to-upload Gerbers + Excellon drill (JLCPCB / PCBWay)
│   ├── gerbers/                                     # Uncompressed Gerber & drill layers
│   ├── seven_words_drive_125B_drill_template.pdf    # Exact 1:1 A4 Hammond 125B drilling template (vector PDF)
│   ├── seven_words_drive_125B_drill_template.svg    # Exact 1:1 A4 Hammond 125B drilling template (SVG)
│   ├── seven_words_drive_125B_faceplate_artwork.pdf # Exact 1:1 A4 faceplate artwork (UV print + clear decal PDF)
│   └── seven_words_drive_125B_faceplate_artwork.svg # Exact 1:1 layered SVG for Tayda UV print / waterslide decal
├── cad/                                             # 3D mechanical & PCB CAD models
│   ├── seven_words_drive_pedal_assembly.step        # Complete 125B pedal 3D B-Rep STEP assembly (109 solids)
│   ├── seven_words_drive_pedal_assembly.glb         # Complete 125B pedal interactive 3D GLB model
│   ├── seven_words_drive_pedal_assembly.stl         # Complete 125B pedal 3D STL mesh
│   ├── seven_words_drive.step                       # Populated PCB ISO-10303 3D STEP assembly
│   └── seven_words_drive_3d.glb                     # Populated PCB interactive 3D GLB model
├── simulation/                                      # Analog SPICE simulation deck & raw outputs
│   ├── seven_words_drive.cir                        # Complete Ngspice deck (.op / .ac / .tran, Rev 1.1 R12=15k)
│   ├── seven_words_ac.raw                           # Ngspice AC sweep raw dataset
│   └── seven_words_tran.raw                         # Ngspice transient clipping raw dataset
├── audio_tests/                                     # Real electric guitar DI -> Ngspice WAV verification suite
│   ├── README.md                                    # R12=15k vs 33k A/B audio metrics & usage guide
│   ├── input_di/                                    # Clean dry guitar DI .wav test inputs
│   ├── r12_15k_rev11/                               # Official Rev 1.1 TIGHT/FAT simulated .wavs (raw + 4x12 cab)
│   └── r12_33k_legacy_ab/                           # Legacy R12=33k A/B reference audio
└── scripts/                                         # Reproducible CAD, render, audio & template generators
    ├── build_pedal_cad.py                           # Parametric Build123d 125B enclosure + hardware + PCB assembly
    ├── render_pedal_studio.py                       # Z-buffered 3-point studio lighting & cutaway renderer
    ├── generate_drill_template.py                   # Zero-dependency 1:1 A4 PDF drill template generator
    ├── generate_faceplate_artwork.py                # Exact 1:1 A4 SVG + PDF faceplate artwork generator
    ├── plot_spice_analysis.py                       # Real Ngspice 45.2 Bode & clipping/FFT chart generator
    └── simulate_guitar_audio.py                     # Real Ngspice 45.2 guitar DI .wav processor (raw + 4x12 cab)
```

---

## Quick Start (Fabricate, Build & Reproduce)

1. **Order the PCB:** Upload [`manufacturing/seven_words_drive_gerbers.zip`](manufacturing/seven_words_drive_gerbers.zip) to **JLCPCB** or **PCBWay** (`2 Layers`, `1.6 mm` FR4, `1 oz` Cu, `HASL Lead-Free`, `56 × 76 mm`).
2. **Order Parts:** Follow [`docs/BOM.md`](docs/BOM.md) (**~\$16.16** / **~74 RON** parts + enclosure; **~\$16.56** / **~76 RON** with 1 PCB share).
3. **Drill & Assemble 125B Enclosure:** Print [`manufacturing/seven_words_drive_125B_drill_template.pdf`](manufacturing/seven_words_drive_125B_drill_template.pdf) at **100% / Actual Size**, verify both `100.0 mm` rulers, and follow [`docs/BUILD_GUIDE.md`](docs/BUILD_GUIDE.md) for soldering order, 3PDT wiring, and first power-up multimeter checks.
4. **Apply Faceplate Artwork:** Use [`manufacturing/seven_words_drive_125B_faceplate_artwork.svg`](manufacturing/seven_words_drive_125B_faceplate_artwork.svg) (Tayda UV print) or [`manufacturing/seven_words_drive_125B_faceplate_artwork.pdf`](manufacturing/seven_words_drive_125B_faceplate_artwork.pdf) (clear/white waterslide decal).
5. **Simulate & Rebuild Assets:**
   ```bash
   # Run Ngspice verification (.op / .ac / .tran) & regenerate Bode/clipping plots
   (cd simulation && ngspice -b seven_words_drive.cir)
   python3 scripts/plot_spice_analysis.py

   # Audition the real circuit on any clean guitar DI .wav file (outputs raw + 4x12 cab .wav)
   python3 scripts/simulate_guitar_audio.py --input audio_tests/input_di/studio_humbucker_riff_di.wav --mode both

   # Regenerate exact 1:1 A4 Hammond 125B drill template & faceplate artwork
   python3 scripts/generate_drill_template.py
   python3 scripts/generate_faceplate_artwork.py

   # Rebuild full 3D 125B CAD assembly (.step/.stl/.glb) & studio renders
   python3 scripts/build_pedal_cad.py
   python3 scripts/render_pedal_studio.py
   ```

---

## License

Released under the **MIT License** — see [`LICENSE`](LICENSE). Free to build, modify, share, and jam!
