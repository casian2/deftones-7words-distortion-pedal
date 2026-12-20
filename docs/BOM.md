# Bill of Materials (BOM) — 7-Words Drive (Deftones-Inspired Guitar Pedal)

Complete parts list optimized for the **lowest reliable DIY cost** (verified against [Tayda Electronics](https://www.taydaelectronics.com/), [TME.eu](https://www.tme.eu/), and [JLCPCB](https://jlcpcb.com/)).
Machine-readable CSV version: [`BOM_seven_words_drive.csv`](BOM_seven_words_drive.csv).

> **Currency reference:** Estimates use `1 USD ≈ €0.93 ≈ 4.60 RON` (excluding shipping & local VAT/IOSS). Prices fluctuate slightly with stock and bulk quantity breaks (Tayda frequently runs 10–15% discount codes).

---

## Cost Summary (1 Complete Pedal Build)

| Category | Qty | Budget Build (USD) | Budget Build (RON) | Notes |
|---|---:|---:|---:|---|
| **Resistors** (`1/4W 1% Metal Film`) | 20 | \$0.30 | ~1.38 RON | Tayda sells in packs of 10 (~$0.015/pc) |
| **Capacitors** (`Film + Ceramic + Electro`) | 21 | \$0.88 | ~4.03 RON | Generic 5 mm box film (WIMA upgrade: +\$2.40) |
| **Semiconductors & IC Sockets** | 9 | \$1.04 | ~4.78 RON | TI `TL072CP` @ ~€0.40 on TME (Tayda ~\$1.49/ea) |
| **Potentiometers** (`Alpha 16 mm PCB`) | 5 | \$2.75 | ~12.65 RON | Right-angle PCB-mount (`B.Cu` side) |
| **Switches, Jacks, Header & Knobs** | 11 | \$5.91 | ~27.19 RON | 3PDT stomp, SPST toggle, TS/DC jacks, 5× knobs |
| **125B Aluminum Enclosure** (bare) | 1 | \$5.29 | ~24.33 RON | Powder-coated black/color: ~\$6.99 |
| **Parts + Enclosure Subtotal** | **67** | **\$16.16** | **~74.36 RON** | |
| **PCB Fabrication** (JLCPCB 2-layer, `56×76 mm`) | 5 pcs | \$2.00 *( \$0.40/ea )* | ~9.20 RON *(~1.84 RON/ea)* | Base promo price; shipping to RO/EU ~\$10–\$18 |
| **Total per Pedal (Parts + 1 PCB share)** | — | **~\$16.56** | **~76.20 RON** | *(Excl. shipping; ~€25 / ~125 RON all-EU TME + WIMA)* |

---

## Detailed Component Breakdown

### 1. Resistors (`1/4W Metal Film, 1% Tolerance`, 7.62 mm pitch)

| RefDes | Value | Qty | Unit (USD) | Line (USD) | Line (RON) | Supplier / Search Keyword | Role |
|---|---|---:|---:|---:|---:|---|---|
| `R0, R1, R10` | `1M` | 3 | \$0.015 | \$0.05 | 0.21 | Tayda / TME (`1M 1/4W 1%`) | Anti-pop pulldown & high-Z `VREF` bias |
| `R2, R6, R8` | `2.2k` | 3 | \$0.015 | \$0.05 | 0.21 | Tayda / TME (`2.2K 1/4W 1%`) | RF stopper, Stage 2 shunt, clipping series R |
| `R3` | `68k` | 1 | \$0.015 | \$0.02 | 0.07 | Tayda / TME (`68K 1/4W 1%`) | Stage 1 feedback (`Av1 = 15.5×`) |
| `R4` | `4.7k` | 1 | \$0.015 | \$0.02 | 0.07 | Tayda / TME (`4.7K 1/4W 1%`) | Stage 1 tight HPF shunt (`339 / 135 Hz`) |
| `R5, R11, R17, R18` | `10k` | 4 | \$0.015 | \$0.06 | 0.28 | Tayda / TME (`10K 1/4W 1%`) | Stage 2 stopper, Stage 3 shunt, `VREF` divider |
| `R7, R8B, R14` | `100k` | 3 | \$0.015 | \$0.05 | 0.21 | Tayda / TME (`100K 1/4W 1%`) | Stage 2 feedback, clip DC bias, output pulldown |
| `R9` | `6.8k` | 1 | \$0.015 | \$0.02 | 0.07 | Tayda / TME (`6.8K 1/4W 1%`) | Marshall FMV tone-stack slope resistor |
| `R12` | `15k` | 1 | \$0.015 | \$0.02 | 0.07 | Tayda / TME (`15K 1/4W 1%`) | Stage 3 EQ recovery feedback (`+8.0 dB` high-headroom) |
| `R13` | `1k` | 1 | \$0.015 | \$0.02 | 0.07 | Tayda / TME (`1K 1/4W 1%`) | Output series protection |
| `R15` | `47Ω` | 1 | \$0.015 | \$0.02 | 0.07 | Tayda / TME (`47R 1/4W 1%`) | Power rail RC filter (`fc = 35.2 Hz`) |
| `R16` | `4.7k` | 1 | \$0.015 | \$0.02 | 0.07 | Tayda / TME (`4.7K 1/4W 1%`) | Status LED current limiter (`~1.4 mA`) |

### 2. Capacitors (`5.0 mm` Box Film / `2.5–5 mm` Ceramic / `2.5 mm` Electrolytic)

| RefDes | Value | Spec / Package | Qty | Unit (USD) | Line (USD) | Line (RON) | Role |
|---|---|---|---:|---:|---:|---:|---|
| `C2, C3` | `100pF` | Ceramic Disc 50V (NP0/C0G pref.) | 2 | \$0.015 | \$0.03 | 0.14 | Input RF filter & Stage 1 HF stability |
| `C6, C8` | `220pF` | Ceramic Disc 50V (NP0/C0G pref.) | 2 | \$0.015 | \$0.03 | 0.14 | GAIN bright cap & Stage 2 `7.2 kHz` LPF |
| `C15` | `470pF` | Ceramic Disc 50V (NP0/C0G pref.) | 1 | \$0.015 | \$0.02 | 0.07 | Stage 3 `10.3 kHz` cab-like top-end polish |
| `C11` | `2.2nF` | Box Film 5 mm (Polyester / WIMA MKS2) | 1 | \$0.040 | \$0.04 | 0.18 | Marshall FMV Treble cap |
| `C10` | `4.7nF` | Box Film 5 mm (Polyester / WIMA MKS2) | 1 | \$0.040 | \$0.04 | 0.18 | Post-clipping ultrasonic diode fizz filter |
| `C1` | `22nF` | Box Film 5 mm (Polyester / WIMA MKS2) | 1 | \$0.040 | \$0.04 | 0.18 | Input DC-blocking coupling cap |
| `C5` | `47nF` | Box Film 5 mm (Polyester / WIMA MKS2) | 1 | \$0.040 | \$0.04 | 0.18 | Interstage coupling cap into GAIN pot |
| `C4, C12, C13, C18, C19, C21` | `100nF` | Box Film 5 mm (or X7R for `C18,C19,C21`) | 6 | \$0.040 | \$0.24 | 1.10 | Stage 1 tight cap, FMV Bass/Mid, decoupling |
| `C4B` | `150nF` | Box Film 5 mm (Polyester / WIMA MKS2) | 1 | \$0.050 | \$0.05 | 0.23 | `TIGHT/FAT` voicing cap (`135 Hz` FAT mode) |
| `C7` | `220nF` | Box Film 5 mm (Polyester / WIMA MKS2) | 1 | \$0.050 | \$0.05 | 0.23 | Stage 2 tight gain-shaping cap (`fc = 329 Hz`) |
| `C9, C14` | `1µF` | Box Film 5 mm 63V (or MLCC 5 mm) | 2 | \$0.080 | \$0.16 | 0.74 | Clipping AC coupler & Stage 3 gain shunt |
| `C16` | `10µF / 16V+` | Radial Electrolytic `Ø5–6.3 mm` | 1 | \$0.040 | \$0.04 | 0.18 | Output DC-blocking coupling cap |
| `C17, C20` | `100µF / 25V` | Radial Electrolytic `Ø6.3 mm` | 2 | \$0.050 | \$0.10 | 0.46 | 9V `VCC` rail bulk filter & `VREF` bypass |

> **Audio-Grade Upgrade:** Replacing the 13 box-film caps with **WIMA MKS2 / FKP2** (`~€0.18–€0.28` each on TME.eu) adds ~\$2.40 (~11 RON) and gives tighter 5% capacitance tolerance for the FMV tone stack.

### 3. Semiconductors & IC Sockets

| RefDes | Value | Spec / Package | Qty | Unit (USD) | Line (USD) | Line (RON) | Cheapest Supplier | Role |
|---|---|---|---:|---:|---:|---:|---|---|
| `U1, U2` | `TL072CP` | DIP-8 Dual JFET Op-Amp | 2 | \$0.42 | \$0.84 | 3.86 | **TME.eu** (`TL072CP`, ~€0.38) / LCSC | 4× low-noise JFET audio gain/buffer stages |
| `U1, U2` | `DIP-8 Socket` | 8-Pin Solder Tail IC Socket | 2 | \$0.03 | \$0.06 | 0.28 | Tayda | Protects ICs from soldering heat; easy op-amp rolling |
| `D1` | `1N5817` | DO-41 Schottky Diode `1A 20V` | 1 | \$0.06 | \$0.06 | 0.28 | Tayda / TME | Low-drop reverse polarity protection (`~0.25 V`) |
| `D2, D5` | `Red 5mm LED` | Standard Diffused Red LED (`Vf ≈ 1.85 V`) | 2 | \$0.03 | \$0.06 | 0.28 | Tayda | `D2`: positive asymmetric clipper; `D5`: bypass indicator |
| `D3, D4` | `1N4148` | DO-35 Fast Switching Silicon Diode | 2 | \$0.01 | \$0.02 | 0.09 | Tayda / TME | Negative asymmetric clipping in series (`-1.17 V`) |

### 4. Potentiometers, Hardware & Enclosure

| RefDes | Value | Spec / Package | Qty | Unit (USD) | Line (USD) | Line (RON) | Cheapest Supplier | Role |
|---|---|---|---:|---:|---:|---:|---|---|
| `RV1, RV5` | `A100K` (Log) | Alpha 16 mm Right-Angle PCB Pot | 2 | \$0.55 | \$1.10 | 5.06 | Tayda | `GAIN` & `LEVEL` |
| `RV2` | `B50K` (Lin) | Alpha 16 mm Right-Angle PCB Pot | 1 | \$0.55 | \$0.55 | 2.53 | Tayda | `TREBLE` |
| `RV3` | `A250K` (Log) | Alpha 16 mm Right-Angle PCB Pot | 1 | \$0.55 | \$0.55 | 2.53 | Tayda | `BASS` |
| `RV4` | `B10K` (Lin) | Alpha 16 mm Right-Angle PCB Pot | 1 | \$0.55 | \$0.55 | 2.53 | Tayda | `MID` |
| `SW1` | `3PDT Stomp` | Latching Metal Guitar Footswitch | 1 | \$2.49 | \$2.49 | 11.45 | Tayda | True Bypass + Status LED |
| `SW2` | `Mini SPST` | SPST On-Off Panel Toggle Switch | 1 | \$0.89 | \$0.89 | 4.09 | Tayda | `TIGHT` (339 Hz) / `FAT` (135 Hz) |
| `J1, J2` | `6.35mm TS` | 1/4" Open-Frame Mono Audio Jack | 2 | \$0.49 | \$0.98 | 4.51 | Tayda | Guitar Input & Amp Output |
| `J3` | `2.1mm DC` | Isolated Plastic Center-Negative Jack | 1 | \$0.25 | \$0.25 | 1.15 | Tayda | 9V DC Boss PSA Power Input |
| `HDR1` | `1×9 Header` | 2.54 mm Breakaway Male Header *(optional)* | 1 | \$0.05 | \$0.05 | 0.23 | Tayda | Clean `SW1` 3PDT wire interconnect |
| `KNOB1–5` | `15mm Knobs` | Davies 1900H Clone (`6.35 mm` shaft) | 5 | \$0.25 | \$1.25 | 5.75 | Tayda | Fits 16.5 mm knob spacing cleanly |
| `ENC1` | `125B Box` | Die-Cast Aluminum (`122×66×39.5 mm`) | 1 | \$5.29 | \$5.29 | 24.33 | Tayda *(or Hammond `1590N1` ~€8 on TME)* | Standard boutique pedal enclosure |

---

## Cheapest Ordering Strategy (Romania / EU)

1. **One-Stop Ultra-Budget (Best overall price):**
   - **PCB:** Upload [`manufacturing/seven_words_drive_gerbers.zip`](../manufacturing/seven_words_drive_gerbers.zip) to **JLCPCB** (`5 pcs`, 2-layer, `1.6 mm`, 1 oz Cu, HASL — **\$2.00** + economical shipping ~\$10–\$15). You get **5 boards** (build spares or split with bandmates!).
   - **All Parts + Enclosure:** Order the full cart from **Tayda Electronics** (use their recurring 10–15% coupon code). *Tip: buy `TL072CP` from TME.eu (~€0.38) instead of Tayda (\$1.49) if you're already ordering from TME.*
2. **Fast EU-Only / Zero Customs Hassle:**
   - Order semiconductors, WIMA MKS2 caps, metal-film resistors, and **Hammond 1590N1** from **TME.eu** (2–3 day courier to Romania, prices in RON/EUR) and Alpha pots / 3PDT / knobs from **Musikding.de** or **BanzaiMusic.com** (Germany).
