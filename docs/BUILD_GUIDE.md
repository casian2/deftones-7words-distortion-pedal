# Build Guide — 7-Words Drive (Deftones-Inspired 125B Guitar Pedal)

Step-by-step instructions to solder, wire, drill, and test your pedal cleanly on the first try.

---

## 1. Recommended Soldering Order (Shortest → Tallest)

Solder all components on the **top (`F.Cu`) component side** first, leaving potentiometers, toggle switch, and Status LED (`D5`) for last (those mount on the **bottom (`B.Cu`) solder side** facing the 125B enclosure lid!):

1. **Resistors (`R0–R18`, `R8B`)** — double-check values with a multimeter before soldering.
2. **Diodes (`D1` `1N5817`, `D3`, `D4` `1N4148`)** — align cathode stripe with the **square pad (`Pin 1`)**.
3. **DIP-8 IC Sockets (`U1`, `U2`)** — align Pin-1 notch with the **square pad (`Pin 1`)**. *(Do NOT insert `TL072CP` chips until after the initial voltage test!)*
4. **Ceramic Capacitors (`C2, C3, C6, C8, C15`)** — non-polarized.
5. **Box Film Capacitors (`C1, C4, C4B, C5, C7, C9, C10, C11, C12, C13, C14, C18, C19, C21`)** — non-polarized.
6. **Clipping LED (`D2`, Red 5 mm)** — mounts on **top (`F.Cu`)**! Short leg / flat side = Cathode (**square pad `Pin 1`**).
7. **Electrolytic Capacitors (`C16, C17, C20`)** — **polarized!** Long leg (`+`) goes into the **square pad (`Pin 1`)**; white stripe (`-`) goes into the round pad (`Pin 2`).
8. **9-Pin 3PDT Header (`SW1` on PCB)** — optional; you can also solder stranded 22–24 AWG hookup wire directly to the pads.
9. **Flip board to Bottom (`B.Cu`) — Panel Controls:**
   - **Status LED (`D5`, Red 5 mm):** Insert from **`B.Cu`** side (long leg `+` into round pad `2`, short leg / flat side `-` into square pad `1`), leave legs slightly long so it seats flush into your 125B lid hole/bezel!
   - **Mini SPST Toggle (`SW2`)** & **5× Alpha 16 mm Right-Angle Pots (`RV1–RV5`)**: Insert from **`B.Cu`** side. *Tip: place dust covers (or electrical tape) on the backs of the Alpha pots so their metal cans never short against `B.Cu` solder joints! Dry-fit all 5 pots + `SW2` into your drilled 125B lid BEFORE soldering their legs so everything aligns with zero mechanical stress.*

---

## 2. Hammond 125B (`66 × 122 mm`) Enclosure Drilling Template

> **Print-ready 1:1 A4 template included:** Open [`manufacturing/seven_words_drive_125B_drill_template.svg`](../manufacturing/seven_words_drive_125B_drill_template.svg) or [`manufacturing/seven_words_drive_125B_drill_template.pdf`](../manufacturing/seven_words_drive_125B_drill_template.pdf) at 100% scale (reproducible via `python3 scripts/generate_drill_template.py`). Always verify both **100.0 mm** calibration rulers with a physical ruler before center-punching!

When looking at the **outside top face** of the `66 × 122 mm` lid (top edge = North/jacks, bottom edge = South/footswitch), with the `56 × 76 mm` PCB centered horizontally (`5 mm` side margin) and `18 mm` below the top edge:

| Control / Feature | X (from Left Edge) | Y (from Top Edge) | Drill Diameter |
|---|---:|---:|---:|
| **GAIN** (`RV1`) | `15.3 mm` | `28.2 mm` | `Ø 7.5 mm` |
| **TREBLE** (`RV2`) | `33.1 mm` | `28.2 mm` | `Ø 7.5 mm` |
| **LEVEL** (`RV5`) | `50.8 mm` | `28.2 mm` | `Ø 7.5 mm` |
| **BASS** (`RV3`) | `16.6 mm` | `47.2 mm` | `Ø 7.5 mm` |
| **TIGHT / FAT** (`SW2`) | `33.1 mm` | `47.2 mm` | `Ø 6.5 mm` |
| **MID** (`RV4`) | `49.6 mm` | `47.2 mm` | `Ø 7.5 mm` |
| **STATUS LED** (`D5`) | `32.4 mm` | `82.8 mm` | `Ø 5.2 mm` *(or `Ø 8.0 mm` bezel)* |
| **3PDT Footswitch** (`SW1`) | `33.0 mm` | `106.0 mm` | `Ø 12.2 mm` |

**Top (North) Side Wall (centered vertically on the enclosure wall, clear of the lid lip):**
- **OUT Jack (`J2`):** `16.5 mm` from left wall · `Ø 9.5 mm`
- **9V DC Jack (`J3`, isolated plastic):** `33.0 mm` (center) · `Ø 12.2 mm`
- **IN Jack (`J1`):** `49.5 mm` from left wall · `Ø 9.5 mm`

---

## 3. Off-Board Wiring (Jacks & 3PDT True Bypass)

### Top Edge PCB Pads
- **`J3` (`9V DC -/+`):** Square pad `2` = `+9V` (outer sleeve of center-negative DC jack); Round pad `1` = `GND` (center pin of DC jack).
- **`J1` (`IN`):** Square pad `T` = Input Jack Tip; Round pad `S` = Input Jack Sleeve (`GND`).
- **`J2` (`OUT`):** Square pad `T` = Output Jack Tip; Round pad `S` = Output Jack Sleeve (`GND`).

### Bottom Edge 9-Pin 3PDT Breakout (`SW1`)
Wire each PCB pad `1..9` straight to the corresponding lug of a standard 3PDT footswitch (lugs oriented horizontally, 3 columns × 3 rows):

```text
   Col 1 (Input)      Col 2 (Output)     Col 3 (LED)
  [1: BP1]           [4: BP2]           [7: NC (unused)]
  [2: IN  (COM1)]    [5: OUT (COM2)]    [8: GND (COM3)]
  [3: FX_IN]         [6: FX_OUT]        [9: LED_K]
```

*(The bypass jumper between `1:BP1` and `4:BP2` is ALREADY routed on the PCB — no extra wire jumper needed on the switch!)*

---

## 4. First Power-Up & Multimeter Checklist

1. **Before inserting `U1` and `U2`:** Plug in a regulated **9V DC center-negative** power supply (no guitar/amp connected).
2. Measure DC voltages referenced to `GND` (`J3` pin 1):
   - `U1` Pin 8 & `U2` Pin 8 (`VCC`): **`8.3 V – 8.6 V`**
   - `U1` Pin 4 & `U2` Pin 4 (`GND`): **`0.00 V`**
   - Junction of `R17/R18` (`VREF`): **`4.15 V – 4.35 V`** (`≈ VCC / 2`)
   - Stomp `SW1` engaged → Status LED `D5` lights up crisply.
3. **Unplug power**, insert `U1` and `U2` (`TL072CP`) observing Pin-1 notches, reconnect 9V DC, and verify:
   - Total supply current: **`~7.5 mA`** (with LED on)
   - `U1` pins 1, 7 and `U2` pins 1, 7: **`~4.28 V DC`**
   - `J2` Output Tip (`FX_OUT`): **`0.00 V DC`** (zero DC leak!)

---

## 5. Dialing in the "7 Words" Tone & Troubleshooting

- **"7 Words" (*Adrenaline*, 1995):** Standard E tuning, bridge humbucker, `TIGHT` = **OPEN**, `GAIN` = **6.5**, `BASS` = **6**, `MID` = **6.5**, `TREBLE` = **6.5**, `LEVEL` = **6**.
- **Thicker *Around the Fur* / Drop-D Chug:** Flip `SW2` to **FAT (CLOSED)** (`135 Hz` knee) and bump `GAIN` to **7.5**.
- **Troubleshooting:**
  - *No bypass signal:* Check `J1`/`J2` tip vs. sleeve polarity and `SW1` lugs `1, 2, 4, 5`.
  - *Weak/gated fuzz sound:* Re-check `VREF` (`~4.28 V`), `U1`/`U2` orientation, and `D2/D3/D4` solder joints.
  - *Hum on high gain:* Ensure `J1` and `J2` sleeves tie cleanly to PCB `GND` pads (which bond the grounded 125B aluminum box as a Faraday shield).
