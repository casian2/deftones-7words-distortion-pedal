#!/usr/bin/env python3
"""
Exact 1:1 Scale Hammond 125B Faceplate Artwork Generator (SVG + Vector PDF)
Project: 7-WORDS / ADRENALINE '95 DRIVE (Rev 2 Exact Hole Coordinates)

Generates:
  - seven_words_drive_125B_faceplate_artwork.svg  (1:1 mm ISO A4, layered for Tayda UV Print / Waterslide Decal)
  - seven_words_drive_125B_faceplate_artwork.pdf  (1:1 native vector A4 PDF, 72/25.4 pt/mm, zero dependencies)

Includes TWO side-by-side 1:1 variants on A4:
  1. Left  (UV Print / Gunmetal Stealth): Satin charcoal background, ivory silkscreen, crimson '95 accent.
  2. Right (Clear Waterslide Decal):      Transparent/light background, black ink + crimson accent (for raw aluminum / light boxes).

All hole centers match scripts/build_pedal_cad.py & seven_words_drive_125B_drill_template.pdf (Rev 2):
  - POTS:   GAIN (15.28, 28.16), TREBLE (33.06, 28.16), LEVEL (50.84, 28.16),
            BASS (16.55, 47.21), MID (49.57, 47.21)
  - TOGGLE: TIGHT/FAT (33.06, 47.21)
  - LED:    STATUS (32.425, 82.77)
  - STOMP:  3PDT (33.00, 106.00)
  - NORTH:  OUT (16.5, 17.5), 9V DC (33.0, 17.5), IN (49.5, 17.5)
"""

import math
import os
import sys

# Reuse zero-dependency exact VectorPDF engine from generate_drill_template.py
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_drill_template import VectorPDF  # noqa: E402

MFG_DIR = os.path.join(REPO_ROOT, "manufacturing")
os.makedirs(MFG_DIR, exist_ok=True)
OUT_SVG = os.path.join(MFG_DIR, "seven_words_drive_125B_faceplate_artwork.svg")
OUT_PDF = os.path.join(MFG_DIR, "seven_words_drive_125B_faceplate_artwork.pdf")

EW, EH, CORNER_R, FLAP_H = 66.0, 122.0, 4.0, 35.0

# Exact Rev 2 top-face control coordinates (origin = top-left of 66 x 122 mm lid)
# (name, x_mm, y_mm, drill_dia, preset_0_to_10, label_above)
POT_CONTROLS = [
    ("GAIN",   15.28, 28.16, 7.5, 6.5, True),
    ("TREBLE", 33.06, 28.16, 7.5, 6.5, True),
    ("LEVEL",  50.84, 28.16, 7.5, 6.0, True),
    ("BASS",   16.55, 47.21, 7.5, 6.0, False),
    ("MID",    49.57, 47.21, 7.5, 6.5, False),
]
TOGGLE_XY = (33.06, 47.21, 6.5)
LED_XY = (32.425, 82.77, 5.2)
STOMP_XY = (33.00, 106.00, 12.2)
NORTH_JACKS = [
    ("OUT",   16.5, 17.5, 9.5),
    ("9V DC", 33.0, 17.5, 12.2),
    ("IN",    49.5, 17.5, 9.5),
]


def hex_to_rgb01(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))


def dial_angle_rad(pos_0_to_10: float) -> float:
    """Standard guitar pot sweep: 0 -> -135 deg (7:30), 5 -> 0 deg (12:00), 10 -> +135 deg (4:30)."""
    deg = -135.0 + (pos_0_to_10 / 10.0) * 270.0
    # Convert clockwise-from-top angle to screen coordinates (+X right, +Y down)
    return math.radians(deg - 90.0)


def build_svg():
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">',
        "  <defs>",
        "    <style>",
        "      .h1 { font: bold 4.3px 'DejaVu Sans', Helvetica, Arial, sans-serif; fill: #161A22; text-anchor: middle; }",
        "      .h2 { font: 2.6px 'DejaVu Sans', Helvetica, Arial, sans-serif; fill: #4A5568; text-anchor: middle; }",
        "      .v-title { font: bold 2.7px 'DejaVu Sans', Helvetica, Arial, sans-serif; fill: #1E2430; text-anchor: middle; }",
        "      .v-sub { font: 2.1px 'DejaVu Sans', Helvetica, Arial, sans-serif; fill: #5A6577; text-anchor: middle; }",
        "      .ruler { font: 2.2px 'DejaVu Sans', Helvetica, Arial, sans-serif; fill: #1A1A1A; text-anchor: middle; }",
        "      .knob-lbl { font: bold 3.3px 'DejaVu Sans', Helvetica, Arial, sans-serif; text-anchor: middle; letter-spacing: 0.25px; }",
        "      .mini-lbl { font: bold 2.35px 'DejaVu Sans', Helvetica, Arial, sans-serif; text-anchor: middle; letter-spacing: 0.15px; }",
        "      .jack-lbl { font: bold 2.75px 'DejaVu Sans', Helvetica, Arial, sans-serif; text-anchor: middle; letter-spacing: 0.2px; }",
        "      .wordmark { font: 900 8.2px 'DejaVu Sans', Helvetica, Arial, sans-serif; text-anchor: middle; letter-spacing: 0.65px; }",
        "      .submark { font: bold 2.9px 'DejaVu Sans', Helvetica, Arial, sans-serif; text-anchor: middle; letter-spacing: 0.75px; }",
        "      .micro { font: bold 1.85px 'DejaVu Sans', Helvetica, Arial, sans-serif; text-anchor: middle; letter-spacing: 0.35px; }",
        "    </style>",
        "  </defs>",
        "",
        '  <!-- Pure White A4 Page -->',
        '  <rect x="0" y="0" width="210" height="297" fill="#FFFFFF"/>',
        "",
        '  <!-- Header -->',
        '  <text x="105" y="14.5" class="h1">7-WORDS / ADRENALINE \'95 DRIVE — 1:1 HAMMOND 125B FACEPLATE ARTWORK</text>',
        '  <text x="105" y="19.5" class="h2">Exact 1:1 mm Scale (ISO A4)  |  Aligned to Rev 2 Drill Template &amp; 3D CAD  |  Hide layer "drill-guides" before Tayda UV print</text>',
        "",
        '  <!-- 100.0 mm Horizontal Calibration Ruler -->',
        '  <g id="calibration-ruler" stroke="#111111" stroke-width="0.30">',
        '    <line x1="55" y1="30" x2="155" y2="30"/>',
    ]
    for mm in range(0, 101, 5):
        th = 3.2 if mm % 10 == 0 else 1.8
        lines.append(f'    <line x1="{55 + mm}" y1="30" x2="{55 + mm}" y2="{30 - th:.1f}"/>')
        if mm % 20 == 0:
            lines.append(f'    <text x="{55 + mm}" y="25.8" class="ruler" stroke="none">{mm}</text>')
    lines.append('    <text x="105" y="33.5" class="ruler" stroke="none" font-weight="bold">SCALE VERIFICATION RULER: 100.0 mm EXACT (PRINT AT 100% / ACTUAL SIZE)</text>')
    lines.append("  </g>")

    variants = [
        {
            "id": "artwork-uv-gunmetal",
            "title": "VARIANT A — TAYDA UV PRINT / DARK FACEPLATE",
            "sub": "Gunmetal Charcoal (#272B33) · Ivory Ink · Crimson Accent",
            "x0": 24.0,
            "y0": 88.0,
            "bg": "#272B33",
            "frame": "#5E6778",
            "ink": "#F5F5F0",
            "muted": "#A9B4C6",
            "accent": "#E02826",
            "outline": "#111111",
            "guide": "#38BDF8",
        },
        {
            "id": "artwork-clear-decal",
            "title": "VARIANT B — CLEAR WATERSLIDE DECAL (RAW / LIGHT BOX)",
            "sub": "Transparent Background · Deep Black Ink · Crimson Accent",
            "x0": 120.0,
            "y0": 88.0,
            "bg": "none",
            "frame": "#333A46",
            "ink": "#12151C",
            "muted": "#4A5568",
            "accent": "#C81E1E",
            "outline": "#111111",
            "guide": "#0284C7",
        },
    ]

    for v in variants:
        x0, y0 = v["x0"], v["y0"]
        lines.append("")
        lines.append(f'  <text x="{x0 + EW / 2:.2f}" y="44.0" class="v-title">{v["title"]}</text>')
        lines.append(f'  <text x="{x0 + EW / 2:.2f}" y="47.8" class="v-sub">{v["sub"]}</text>')

        lines.append(f'  <g id="{v["id"]}">')
        # North Jack Wall Flap (66 x 35 mm, Y = y0 - 35 .. y0)
        fy0 = y0 - FLAP_H
        lines.append(f'    <rect x="{x0:.2f}" y="{fy0:.2f}" width="{EW:.2f}" height="{FLAP_H:.2f}" fill="{v["bg"]}" stroke="{v["outline"]}" stroke-width="0.35"/>')
        lines.append(f'    <rect x="{x0 + 2.5:.2f}" y="{fy0 + 2.5:.2f}" width="{EW - 5.0:.2f}" height="{FLAP_H - 5.0:.2f}" rx="1.5" fill="none" stroke="{v["frame"]}" stroke-width="0.30"/>')

        # North wall labels & center-negative polarity icon
        for jname, jx, jy_from_top, jdia in NORTH_JACKS:
            cx = x0 + jx
            cy = y0 - jy_from_top
            col = v["accent"] if "9V" in jname else v["ink"]
            lines.append(f'    <text x="{cx:.2f}" y="{cy - 8.2:.2f}" class="jack-lbl" fill="{col}">{jname}</text>')
            if "9V" in jname:
                # Standard Boss PSA center-negative symbol below DC jack
                py = cy + 9.8
                lines.append(f'    <g stroke="{v["accent"]}" fill="none" stroke-width="0.32">')
                lines.append(f'      <line x1="{cx - 4.2:.2f}" y1="{py:.2f}" x2="{cx - 1.5:.2f}" y2="{py:.2f}"/>')
                lines.append(f'      <path d="M {cx + 0.9:.2f} {py - 1.3:.2f} A 1.5 1.5 0 1 0 {cx + 0.9:.2f} {py + 1.3:.2f}"/>')
                lines.append(f'      <circle cx="{cx:.2f}" cy="{py:.2f}" r="0.55" fill="{v["accent"]}" stroke="none"/>')
                lines.append(f'      <line x1="{cx + 0.55:.2f}" y1="{py:.2f}" x2="{cx + 4.2:.2f}" y2="{py:.2f}"/>')
                lines.append("    </g>")
                lines.append(f'    <text x="{cx - 5.6:.2f}" y="{py + 0.8:.2f}" class="micro" fill="{v["accent"]}">+</text>')
                lines.append(f'    <text x="{cx + 5.6:.2f}" y="{py + 0.8:.2f}" class="micro" fill="{v["accent"]}">-</text>')

        # Main 66 x 122 mm Rounded Faceplate Body
        lines.append(f'    <rect x="{x0:.2f}" y="{y0:.2f}" width="{EW:.2f}" height="{EH:.2f}" rx="{CORNER_R:.2f}" ry="{CORNER_R:.2f}" fill="{v["bg"]}" stroke="{v["outline"]}" stroke-width="0.40"/>')
        # Outer industrial pinstripe border (inset 2.8 mm)
        lines.append(f'    <rect x="{x0 + 2.8:.2f}" y="{y0 + 2.8:.2f}" width="{EW - 5.6:.2f}" height="{EH - 5.6:.2f}" rx="2.2" ry="2.2" fill="none" stroke="{v["frame"]}" stroke-width="0.35"/>')
        # Subtle corner accent notches
        for cx_c, cy_c, dx, dy in [
            (x0 + 4.5, y0 + 4.5, 2.5, 2.5),
            (x0 + EW - 4.5, y0 + 4.5, -2.5, 2.5),
            (x0 + 4.5, y0 + EH - 4.5, 2.5, -2.5),
            (x0 + EW - 4.5, y0 + EH - 4.5, -2.5, -2.5),
        ]:
            lines.append(f'    <path d="M {cx_c + dx:.2f} {cy_c:.2f} L {cx_c:.2f} {cy_c:.2f} L {cx_c:.2f} {cy_c + dy:.2f}" fill="none" stroke="{v["accent"]}" stroke-width="0.45"/>')

        # Top-edge jack direction pointers (OUT / 9V / IN)
        for jname, jx, _, _ in NORTH_JACKS:
            cx = x0 + jx
            short = "9V" if "9V" in jname else jname
            col = v["accent"] if short == "9V" else v["ink"]
            lines.append(f'    <text x="{cx:.2f}" y="{y0 + 7.2:.2f}" class="jack-lbl" fill="{col}">{short}</text>')
            # Tiny arrow toward North edge
            lines.append(f'    <path d="M {cx - 1.1:.2f} {y0 + 4.4:.2f} L {cx:.2f} {y0 + 3.4:.2f} L {cx + 1.1:.2f} {y0 + 4.4:.2f}" fill="none" stroke="{col}" stroke-width="0.32"/>')

        # 5 Potentiometer Dials (11 radial ticks + highlighted "7 Words" preset tick!)
        for pname, px, py, pdia, preset, lbl_above in POT_CONTROLS:
            cx, cy = x0 + px, y0 + py
            # Subtle base arc
            r_in, r_out, r_maj = 7.9, 9.1, 9.5
            for step in range(11):
                ang = dial_angle_rad(float(step))
                is_major = step in (0, 5, 10)
                r2 = r_maj if is_major else r_out
                sw = 0.42 if is_major else 0.24
                col = v["ink"] if is_major else v["muted"]
                x1 = cx + r_in * math.cos(ang)
                y1 = cy + r_in * math.sin(ang)
                x2 = cx + r2 * math.cos(ang)
                y2 = cy + r2 * math.sin(ang)
                lines.append(f'    <line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{col}" stroke-width="{sw:.2f}" stroke-linecap="round"/>')
            # Highlighted Crimson "7 Words" Baseline Preset Dot
            pang = dial_angle_rad(preset)
            px_dot = cx + 9.4 * math.cos(pang)
            py_dot = cy + 9.4 * math.sin(pang)
            lines.append(f'    <circle cx="{px_dot:.2f}" cy="{py_dot:.2f}" r="0.65" fill="{v["accent"]}"/>')

            ly = (cy - 10.7) if lbl_above else (cy + 12.6)
            lines.append(f'    <text x="{cx:.2f}" y="{ly:.2f}" class="knob-lbl" fill="{v["ink"]}">{pname}</text>')

        # TIGHT / FAT Toggle labels + directional chevrons
        tcx, tcy, _ = x0 + TOGGLE_XY[0], y0 + TOGGLE_XY[1], TOGGLE_XY[2]
        lines.append(f'    <text x="{tcx:.2f}" y="{tcy - 6.8:.2f}" class="mini-lbl" fill="{v["ink"]}">TIGHT</text>')
        lines.append(f'    <text x="{tcx:.2f}" y="{tcy + 9.2:.2f}" class="mini-lbl" fill="{v["muted"]}">FAT</text>')
        lines.append(f'    <circle cx="{tcx:.2f}" cy="{tcy:.2f}" r="5.3" fill="none" stroke="{v["frame"]}" stroke-width="0.28"/>')

        # Center Adrenaline '95 Wordmark Badge (Y_lid = 60..76.5 mm, clean 2 mm margin above LED halo)
        bx = x0 + EW / 2.0
        lines.append(f'    <text x="{bx:.2f}" y="{y0 + 67.0:.2f}" class="wordmark" fill="{v["ink"]}">7-WORDS</text>')
        lines.append(f'    <rect x="{x0 + 8.5:.2f}" y="{y0 + 69.1:.2f}" width="{EW - 17.0:.2f}" height="1.05" fill="{v["accent"]}"/>')
        lines.append(f'    <text x="{bx:.2f}" y="{y0 + 73.5:.2f}" class="submark" fill="{v["accent"]}">ADRENALINE \'95</text>')
        lines.append(f'    <text x="{bx:.2f}" y="{y0 + 76.2:.2f}" class="micro" fill="{v["muted"]}">HIGH-GAIN ANALOG DISTORTION</text>')

        # Status LED Crimson Halo
        lcx, lcy, _ = x0 + LED_XY[0], y0 + LED_XY[1], LED_XY[2]
        lines.append(f'    <circle cx="{lcx:.2f}" cy="{lcy:.2f}" r="4.6" fill="none" stroke="{v["accent"]}" stroke-width="0.50"/>')

        # 3PDT Stomp Footswitch Ring & Bottom Micro-Tag (Rev 2: Y = 106.0 mm!)
        scx, scy, _ = x0 + STOMP_XY[0], y0 + STOMP_XY[1], STOMP_XY[2]
        lines.append(f'    <circle cx="{scx:.2f}" cy="{scy:.2f}" r="9.8" fill="none" stroke="{v["frame"]}" stroke-width="0.35" stroke-dasharray="2.0,1.2"/>')
        lines.append(f'    <text x="{bx:.2f}" y="{y0 + 118.2:.2f}" class="micro" fill="{v["muted"]}">TRUE BYPASS  ·  9V DC</text>')

        lines.append("  </g>")

        # Separate Non-Printing Drill / Cutout Guide Layer (easy to toggle off in Inkscape/Illustrator!)
        lines.append(f'  <g id="drill-guides-{v["id"]}" stroke="{v["guide"]}" fill="none" stroke-width="0.22" stroke-dasharray="1.0,0.8">')
        for _, px, py, pdia, _, _ in POT_CONTROLS:
            lines.append(f'    <circle cx="{x0 + px:.2f}" cy="{y0 + py:.2f}" r="{pdia / 2:.2f}"/>')
        lines.append(f'    <circle cx="{tcx:.2f}" cy="{tcy:.2f}" r="{TOGGLE_XY[2] / 2:.2f}"/>')
        lines.append(f'    <circle cx="{lcx:.2f}" cy="{lcy:.2f}" r="{LED_XY[2] / 2:.2f}"/>')
        lines.append(f'    <circle cx="{scx:.2f}" cy="{scy:.2f}" r="{STOMP_XY[2] / 2:.2f}"/>')
        for _, jx, jy, jdia in NORTH_JACKS:
            lines.append(f'    <circle cx="{x0 + jx:.2f}" cy="{y0 - jy:.2f}" r="{jdia / 2:.2f}"/>')
        # Fold line indicator
        lines.append(f'    <line x1="{x0 - 3:.2f}" y1="{y0:.2f}" x2="{x0 + EW + 3:.2f}" y2="{y0:.2f}"/>')
        lines.append("  </g>")

    # Footer Legend & Print Guide
    lines += [
        "",
        '  <g id="footer-notes">',
        '    <rect x="24" y="222" width="162" height="58" rx="2.5" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="0.35"/>',
        '    <text x="30" y="230" style="font: bold 3.0px \'DejaVu Sans\', Helvetica, sans-serif; fill: #181D26;">PRINTING &amp; APPLICATION NOTES (HAMMOND 125B / 1590N1 — REV 2 EXACT)</text>',
        '    <text x="30" y="236.5" style="font: 2.45px \'DejaVu Sans\', Helvetica, sans-serif; fill: #334155;">1. Scale Check: Print at 100% / Actual Size and verify the 100.0 mm ruler above with a physical ruler.</text>',
        '    <text x="30" y="242.5" style="font: 2.45px \'DejaVu Sans\', Helvetica, sans-serif; fill: #334155;">2. Tayda UV Print: Open this SVG in Inkscape/Illustrator, delete/hide the cyan "drill-guides" groups, and export PDF.</text>',
        '    <text x="30" y="248.5" style="font: 2.45px \'DejaVu Sans\', Helvetica, sans-serif; fill: #334155;">3. DIY Waterslide Decal: Print Variant B on clear decal paper (for raw/light box) or Variant A on white decal paper.</text>',
        '    <text x="30" y="254.5" style="font: 2.45px \'DejaVu Sans\', Helvetica, sans-serif; fill: #334155;">4. Crimson Dots on Knobs: Mark the authentic "7 Words" baseline settings (GAIN 6.5, TREBLE 6.5, LEVEL 6, BASS 6, MID 6.5).</text>',
        '    <text x="30" y="260.5" style="font: 2.45px \'DejaVu Sans\', Helvetica, sans-serif; fill: #334155;">5. Rev 2 Clearances: 3PDT Stomp at Y=106.0 mm (+3.40 mm from PCB); North OUT/IN jacks at X=16.5/49.5 mm (+1.60 mm from bosses).</text>',
        '    <text x="30" y="272.5" style="font: bold 2.3px \'DejaVu Sans\', Helvetica, sans-serif; fill: #64748B;">7-Words Drive Open-Source Hardware (MIT License)  ·  github.com/casian2/deftones-7words-distortion-pedal</text>',
        "  </g>",
        "</svg>",
        "",
    ]
    with open(OUT_SVG, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return variants


def build_pdf(variants):
    pdf = VectorPDF()

    # Header
    pdf.rgb_fill(0.09, 0.10, 0.13)
    pdf.text("7-WORDS / ADRENALINE '95 DRIVE -- 1:1 HAMMOND 125B FACEPLATE ARTWORK", 105.0, 14.5, size_pt=11.5, bold=True, align="center")
    pdf.rgb_fill(0.30, 0.34, 0.41)
    pdf.text("Exact 1:1 mm Scale (ISO A4)  |  Aligned to Rev 2 Drill Template & 3D CAD  |  Print at 100% / Actual Size", 105.0, 19.5, size_pt=7.5, align="center")

    # 100.0 mm Ruler
    pdf.rgb_stroke(0.08, 0.08, 0.08)
    pdf.rgb_fill(0.08, 0.08, 0.08)
    pdf.line_width(0.30)
    pdf.line(55.0, 30.0, 155.0, 30.0)
    for mm in range(0, 101, 5):
        th = 3.2 if mm % 10 == 0 else 1.8
        pdf.line(55.0 + mm, 30.0, 55.0 + mm, 30.0 - th)
        if mm % 20 == 0:
            pdf.text(f"{mm}", 55.0 + mm, 25.8, size_pt=6.2, bold=(mm in (0, 100)), align="center")
    pdf.text("SCALE VERIFICATION RULER: 100.0 mm EXACT", 105.0, 33.8, size_pt=6.2, bold=True, align="center")

    for v in variants:
        x0, y0 = v["x0"], v["y0"]
        is_dark = v["bg"] != "none"
        bg_rgb = hex_to_rgb01(v["bg"]) if is_dark else (1.0, 1.0, 1.0)
        fr_rgb = hex_to_rgb01(v["frame"])
        ink_rgb = hex_to_rgb01(v["ink"])
        mut_rgb = hex_to_rgb01(v["muted"])
        acc_rgb = hex_to_rgb01(v["accent"])
        gd_rgb = hex_to_rgb01(v["guide"])

        pdf.rgb_fill(0.12, 0.14, 0.19)
        pdf.text(v["title"].replace("—", "--"), x0 + EW / 2.0, 44.0, size_pt=7.2, bold=True, align="center")
        pdf.rgb_fill(0.36, 0.40, 0.47)
        pdf.text(v["sub"].replace("·", "|"), x0 + EW / 2.0, 47.8, size_pt=5.8, align="center")

        # North flap
        fy0 = y0 - FLAP_H
        pdf.rgb_fill(*bg_rgb)
        pdf.rgb_stroke(0.07, 0.07, 0.07)
        pdf.line_width(0.35)
        pdf.rect(x0, fy0, EW, FLAP_H, fill=is_dark, stroke=True)
        pdf.rgb_stroke(*fr_rgb)
        pdf.line_width(0.28)
        pdf.rounded_rect(x0 + 2.5, fy0 + 2.5, EW - 5.0, FLAP_H - 5.0, 1.5, stroke=True, fill=False)

        for jname, jx, jy, _ in NORTH_JACKS:
            cx, cy = x0 + jx, y0 - jy
            col = acc_rgb if "9V" in jname else ink_rgb
            pdf.rgb_fill(*col)
            pdf.text(jname, cx, cy - 8.2, size_pt=7.5, bold=True, align="center")
            if "9V" in jname:
                pdf.text("+  (o)  -", cx, cy + 10.6, size_pt=6.0, bold=True, align="center")

        # Main faceplate rounded rect
        pdf.rgb_fill(*bg_rgb)
        pdf.rgb_stroke(0.07, 0.07, 0.07)
        pdf.line_width(0.40)
        pdf.rounded_rect(x0, y0, EW, EH, CORNER_R, stroke=True, fill=is_dark)

        # Pinstripe border
        pdf.rgb_stroke(*fr_rgb)
        pdf.line_width(0.32)
        pdf.rounded_rect(x0 + 2.8, y0 + 2.8, EW - 5.6, EH - 5.6, 2.2, stroke=True, fill=False)

        # Top edge jack indicators
        for jname, jx, _, _ in NORTH_JACKS:
            cx = x0 + jx
            short = "9V" if "9V" in jname else jname
            col = acc_rgb if short == "9V" else ink_rgb
            pdf.rgb_fill(*col)
            pdf.text(short, cx, y0 + 7.2, size_pt=7.2, bold=True, align="center")

        # 5 Pot dials & labels
        for pname, px, py, _, preset, lbl_above in POT_CONTROLS:
            cx, cy = x0 + px, y0 + py
            for step in range(11):
                ang = dial_angle_rad(float(step))
                is_major = step in (0, 5, 10)
                r2 = 9.5 if is_major else 9.1
                pdf.rgb_stroke(*(ink_rgb if is_major else mut_rgb))
                pdf.line_width(0.40 if is_major else 0.22)
                pdf.line(cx + 7.9 * math.cos(ang), cy + 7.9 * math.sin(ang), cx + r2 * math.cos(ang), cy + r2 * math.sin(ang))
            pang = dial_angle_rad(preset)
            pdf.rgb_fill(*acc_rgb)
            pdf.circle(cx + 9.4 * math.cos(pang), cy + 9.4 * math.sin(pang), 0.65, fill=True, stroke=False)
            pdf.rgb_fill(*ink_rgb)
            ly = (cy - 10.7) if lbl_above else (cy + 12.6)
            pdf.text(pname, cx, ly, size_pt=8.8, bold=True, align="center")

        # Toggle
        tcx, tcy, _ = x0 + TOGGLE_XY[0], y0 + TOGGLE_XY[1], TOGGLE_XY[2]
        pdf.rgb_fill(*ink_rgb)
        pdf.text("TIGHT", tcx, tcy - 6.8, size_pt=6.4, bold=True, align="center")
        pdf.rgb_fill(*mut_rgb)
        pdf.text("FAT", tcx, tcy + 9.2, size_pt=6.4, bold=True, align="center")
        pdf.rgb_stroke(*fr_rgb)
        pdf.line_width(0.28)
        pdf.circle(tcx, tcy, 5.3, fill=False, stroke=True)

        # Center wordmark (clean 2 mm margin above LED halo)
        bx = x0 + EW / 2.0
        pdf.rgb_fill(*ink_rgb)
        pdf.text("7-WORDS", bx, y0 + 67.0, size_pt=21.0, bold=True, align="center")
        pdf.rgb_fill(*acc_rgb)
        pdf.rect(x0 + 8.5, y0 + 69.1, EW - 17.0, 1.05, fill=True, stroke=False)
        pdf.text("ADRENALINE '95", bx, y0 + 73.5, size_pt=8.2, bold=True, align="center")
        pdf.rgb_fill(*mut_rgb)
        pdf.text("HIGH-GAIN ANALOG DISTORTION", bx, y0 + 76.2, size_pt=5.2, bold=True, align="center")

        # LED halo & 3PDT ring
        lcx, lcy, _ = x0 + LED_XY[0], y0 + LED_XY[1], LED_XY[2]
        pdf.rgb_stroke(*acc_rgb)
        pdf.line_width(0.50)
        pdf.circle(lcx, lcy, 4.6, fill=False, stroke=True)

        scx, scy, _ = x0 + STOMP_XY[0], y0 + STOMP_XY[1], STOMP_XY[2]
        pdf.rgb_stroke(*fr_rgb)
        pdf.line_width(0.32)
        pdf.dash(2.0, 1.2)
        pdf.circle(scx, scy, 9.8, fill=False, stroke=True)
        pdf.dash()
        pdf.rgb_fill(*mut_rgb)
        pdf.text("TRUE BYPASS  -  9V DC", bx, y0 + 118.2, size_pt=5.2, bold=True, align="center")

        # Dashed cyan drill/cutout guides
        pdf.rgb_stroke(*gd_rgb)
        pdf.line_width(0.22)
        pdf.dash(1.0, 0.8)
        for _, px, py, pdia, _, _ in POT_CONTROLS:
            pdf.circle(x0 + px, y0 + py, pdia / 2.0, fill=False, stroke=True)
        pdf.circle(tcx, tcy, TOGGLE_XY[2] / 2.0, fill=False, stroke=True)
        pdf.circle(lcx, lcy, LED_XY[2] / 2.0, fill=False, stroke=True)
        pdf.circle(scx, scy, STOMP_XY[2] / 2.0, fill=False, stroke=True)
        for _, jx, jy, jdia in NORTH_JACKS:
            pdf.circle(x0 + jx, y0 - jy, jdia / 2.0, fill=False, stroke=True)
        pdf.line(x0 - 3.0, y0, x0 + EW + 3.0, y0)
        pdf.dash()

    # Notes box
    pdf.rgb_fill(0.97, 0.98, 0.99)
    pdf.rgb_stroke(0.80, 0.84, 0.88)
    pdf.line_width(0.35)
    pdf.rounded_rect(24.0, 222.0, 162.0, 56.0, 2.5, stroke=True, fill=True)
    pdf.rgb_fill(0.09, 0.11, 0.15)
    pdf.text("PRINTING & APPLICATION NOTES (HAMMOND 125B / 1590N1 -- REV 2 EXACT)", 30.0, 230.0, size_pt=8.0, bold=True)
    pdf.rgb_fill(0.20, 0.25, 0.33)
    notes = [
        "1. Scale Check: Print at 100% / Actual Size and verify the 100.0 mm ruler above with a real ruler.",
        "2. Tayda UV Print: Open the companion SVG in Inkscape/Illustrator, hide 'drill-guides', and export.",
        "3. DIY Waterslide Decal: Variant B for clear decal (raw/light box); Variant A for white decal paper.",
        "4. Crimson Knob Dots: Mark the authentic '7 Words' baseline (GAIN 6.5, TREBLE 6.5, LEVEL 6, BASS 6, MID 6.5).",
        "5. Rev 2 Clearances: 3PDT at Y=106.0 mm (+3.40 mm from PCB); North OUT/IN at X=16.5/49.5 mm (+1.60 mm from bosses).",
    ]
    for idx, line in enumerate(notes):
        pdf.text(line, 30.0, 236.8 + idx * 5.8, size_pt=6.7)
    pdf.rgb_fill(0.40, 0.45, 0.54)
    pdf.text("7-Words Drive Open-Source Hardware (MIT License) -- github.com/casian2/deftones-7words-distortion-pedal", 30.0, 271.5, size_pt=6.3, bold=True)

    pdf.save(OUT_PDF)


def main():
    variants = build_svg()
    build_pdf(variants)
    print(
        f"OK! Generated 1:1 125B faceplate artwork:\n"
        f"  - {OUT_SVG} ({os.path.getsize(OUT_SVG)} bytes)\n"
        f"  - {OUT_PDF} ({os.path.getsize(OUT_PDF)} bytes)"
    )


if __name__ == "__main__":
    main()
