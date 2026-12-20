# Contributing to `deftones-7words-distortion-pedal` (7-Words Drive)

Contributions, tone mods, enclosure artwork, and PCB revisions are welcome!

## Before Opening a Pull Request

1. **Schematic edits (`hardware/seven_words_drive.kicad_sch`):**
   - Keep orthogonal routing (no disconnected net-label soup).
   - Run `kicad-cli sch erc --severity-all hardware/seven_words_drive.kicad_sch` and confirm **0 errors**.
2. **SPICE verification (`simulation/seven_words_drive.cir`):**
   - Keep `simulation/seven_words_drive.cir` synchronized with any component value or topology changes.
   - Run `(cd simulation && ngspice -b seven_words_drive.cir)` and `python3 scripts/plot_spice_analysis.py`, and include before/after `.meas` numbers in your PR description.
3. **PCB edits (`hardware/seven_words_drive.kicad_pcb`):**
   - Maintain **Hammond 125B** mechanical compatibility (`≤ 56 × 76 mm`, clear of top jacks and bottom 3PDT).
   - Run `kicad-cli pcb drc --refill-zones --schematic-parity hardware/seven_words_drive.kicad_pcb` and confirm **0 errors**, **0 unconnected**, and **0 parity mismatches**.
   - Re-export `manufacturing/seven_words_drive_gerbers.zip` if copper/drill layers changed.
4. **Update [`docs/BOM.md`](docs/BOM.md) and [`docs/BOM_seven_words_drive.csv`](docs/BOM_seven_words_drive.csv)** whenever parts are added, removed, or changed.
