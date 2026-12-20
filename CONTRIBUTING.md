# Contributing to `deftones-7words-distortion-pedal` (7-Words Drive)

Contributions, tone mods, enclosure artwork, and PCB revisions are welcome!

## Before Opening a Pull Request

1. **Schematic edits (`seven_words_drive.kicad_sch`):**
   - Keep orthogonal routing (no disconnected net-label soup).
   - Run `kicad-cli sch erc --severity-all seven_words_drive.kicad_sch` and confirm **0 errors**.
2. **SPICE verification (`seven_words_drive.cir`):**
   - Keep `seven_words_drive.cir` synchronized with any component value or topology changes.
   - Run `ngspice -b seven_words_drive.cir` and include before/after `.meas` numbers in your PR description.
3. **PCB edits (`seven_words_drive.kicad_pcb`):**
   - Maintain **Hammond 125B** mechanical compatibility (`≤ 56 × 76 mm`, clear of top jacks and bottom 3PDT).
   - Run `kicad-cli pcb drc --refill-zones --schematic-parity seven_words_drive.kicad_pcb` and confirm **0 errors**, **0 unconnected**, and **0 parity mismatches**.
   - Re-export `seven_words_drive_gerbers.zip` if copper/drill layers changed.
4. **Update [`BOM.md`](BOM.md) and [`BOM_seven_words_drive.csv`](BOM_seven_words_drive.csv)** whenever parts are added, removed, or changed.
