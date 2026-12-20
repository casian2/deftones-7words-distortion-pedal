#!/usr/bin/env python3
"""
Exact 1:1 Scale Vector PDF Drilling Template Generator for Hammond 125B (1590N1)
Project: 7-WORDS / ADRENALINE '95 DRIVE
Usage:   python3 scripts/generate_drill_template.py
Output:  seven_words_drive_125B_drill_template.pdf (ISO A4, exact 72/25.4 pt/mm)
"""

import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MFG_DIR = os.path.join(REPO_ROOT, "manufacturing")
os.makedirs(MFG_DIR, exist_ok=True)
OUT_PDF = os.path.join(MFG_DIR, "seven_words_drive_125B_drill_template.pdf")
PT_PER_MM = 72.0 / 25.4
PAGE_W_MM = 210.0
PAGE_H_MM = 297.0


class VectorPDF:
    """Zero-dependency exact PDF 1.4 vector writer (mm coordinates, origin = top-left of A4)."""

    def __init__(self, w_mm=PAGE_W_MM, h_mm=PAGE_H_MM):
        self.w_mm = w_mm
        self.h_mm = h_mm
        self.ops = []

    def x(self, xmm: float) -> float:
        return xmm * PT_PER_MM

    def y(self, ymm: float) -> float:
        return (self.h_mm - ymm) * PT_PER_MM

    def rgb_stroke(self, r, g, b):
        self.ops.append(f"{r:.3f} {g:.3f} {b:.3f} RG")

    def rgb_fill(self, r, g, b):
        self.ops.append(f"{r:.3f} {g:.3f} {b:.3f} rg")

    def line_width(self, w_mm: float):
        self.ops.append(f"{w_mm * PT_PER_MM:.3f} w")

    def dash(self, on_mm=0.0, off_mm=0.0):
        if on_mm <= 0:
            self.ops.append("[] 0 d")
        else:
            self.ops.append(f"[{on_mm * PT_PER_MM:.2f} {off_mm * PT_PER_MM:.2f}] 0 d")

    def line(self, x1, y1, x2, y2):
        self.ops.append(f"{self.x(x1):.3f} {self.y(y1):.3f} m {self.x(x2):.3f} {self.y(y2):.3f} l S")

    def rect(self, x, y, w, h, fill=False, stroke=True):
        px = self.x(x)
        py = self.y(y + h)
        pw = w * PT_PER_MM
        ph = h * PT_PER_MM
        op = "B" if (fill and stroke) else ("f" if fill else "S")
        self.ops.append(f"{px:.3f} {py:.3f} {pw:.3f} {ph:.3f} re {op}")

    def rounded_rect(self, x, y, w, h, r, stroke=True, fill=False):
        k = 0.55228475 * r
        x0, y0 = x, y
        x1, y1 = x + w, y + h
        p = [f"{self.x(x0 + r):.3f} {self.y(y0):.3f} m"]
        p.append(f"{self.x(x1 - r):.3f} {self.y(y0):.3f} l")
        p.append(f"{self.x(x1 - r + k):.3f} {self.y(y0):.3f} {self.x(x1):.3f} {self.y(y0 + r - k):.3f} {self.x(x1):.3f} {self.y(y0 + r):.3f} c")
        p.append(f"{self.x(x1):.3f} {self.y(y1 - r):.3f} l")
        p.append(f"{self.x(x1):.3f} {self.y(y1 - r + k):.3f} {self.x(x1 - r + k):.3f} {self.y(y1):.3f} {self.x(x1 - r):.3f} {self.y(y1):.3f} c")
        p.append(f"{self.x(x0 + r):.3f} {self.y(y1):.3f} l")
        p.append(f"{self.x(x0 + r - k):.3f} {self.y(y1):.3f} {self.x(x0):.3f} {self.y(y1 - r + k):.3f} {self.x(x0):.3f} {self.y(y1 - r):.3f} c")
        p.append(f"{self.x(x0):.3f} {self.y(y0 + r):.3f} l")
        p.append(f"{self.x(x0):.3f} {self.y(y0 + r - k):.3f} {self.x(x0 + r - k):.3f} {self.y(y0):.3f} {self.x(x0 + r):.3f} {self.y(y0):.3f} c")
        op = "B" if (fill and stroke) else ("f" if fill else "S")
        p.append(op)
        self.ops.append(" ".join(p))

    def circle(self, cx, cy, r_mm, fill=False, stroke=True):
        k = 0.55228475 * r_mm
        p = [f"{self.x(cx + r_mm):.3f} {self.y(cy):.3f} m"]
        p.append(f"{self.x(cx + r_mm):.3f} {self.y(cy + k):.3f} {self.x(cx + k):.3f} {self.y(cy + r_mm):.3f} {self.x(cx):.3f} {self.y(cy + r_mm):.3f} c")
        p.append(f"{self.x(cx - k):.3f} {self.y(cy + r_mm):.3f} {self.x(cx - r_mm):.3f} {self.y(cy + k):.3f} {self.x(cx - r_mm):.3f} {self.y(cy):.3f} c")
        p.append(f"{self.x(cx - r_mm):.3f} {self.y(cy - k):.3f} {self.x(cx - k):.3f} {self.y(cy - r_mm):.3f} {self.x(cx):.3f} {self.y(cy - r_mm):.3f} c")
        p.append(f"{self.x(cx + k):.3f} {self.y(cy - r_mm):.3f} {self.x(cx + r_mm):.3f} {self.y(cy - k):.3f} {self.x(cx + r_mm):.3f} {self.y(cy):.3f} c")
        op = "B" if (fill and stroke) else ("f" if fill else "S")
        p.append(op)
        self.ops.append(" ".join(p))

    def text(self, s: str, xmm: float, ymm: float, size_pt: float = 9.0, bold: bool = False, align: str = "left"):
        esc = s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        font = "F2" if bold else "F1"
        w_pt = len(s) * size_pt * (0.54 if bold else 0.50)
        tx = self.x(xmm)
        if align == "center":
            tx -= w_pt / 2.0
        elif align == "right":
            tx -= w_pt
        ty = self.y(ymm)
        self.ops.append(f"BT /{font} {size_pt:.2f} Tf 1 0 0 1 {tx:.3f} {ty:.3f} Tm ({esc}) Tj ET")

    def save(self, path: str):
        stream = ("\n".join(self.ops) + "\n").encode("latin-1", errors="replace")
        objs = [
            b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
            b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
            (
                f"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {self.w_mm * PT_PER_MM:.4f} {self.h_mm * PT_PER_MM:.4f}] "
                f"/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>\nendobj\n"
            ).encode("ascii"),
            b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>\nendobj\n",
            b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>\nendobj\n",
            f"6 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"endstream\nendobj\n",
        ]
        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = [0]
        for obj in objs:
            offsets.append(len(out))
            out.extend(obj)
        xref_pos = len(out)
        out.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
        out.extend(b"0000000000 65535 f \n")
        for off in offsets[1:]:
            out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
        out.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii"))
        with open(path, "wb") as f:
            f.write(out)


def draw_drill_hole(pdf: VectorPDF, cx, cy, dia_mm, label, sublabel, knob_dia=0.0, bezel_dia=0.0, lbl_dy=-6.0, sub_dy=9.6):
    r = dia_mm / 2.0
    if knob_dia > 0:
        pdf.rgb_stroke(0.72, 0.72, 0.75)
        pdf.line_width(0.18)
        pdf.dash(1.2, 1.2)
        pdf.circle(cx, cy, knob_dia / 2.0)
        pdf.dash()
    if bezel_dia > 0:
        pdf.rgb_stroke(0.25, 0.45, 0.80)
        pdf.line_width(0.20)
        pdf.dash(1.0, 1.0)
        pdf.circle(cx, cy, bezel_dia / 2.0)
        pdf.dash()
    pdf.rgb_stroke(0.05, 0.05, 0.05)
    pdf.line_width(0.35)
    pdf.circle(cx, cy, r)
    ext = r + 2.0
    pdf.rgb_stroke(0.82, 0.12, 0.12)
    pdf.line_width(0.20)
    pdf.line(cx - ext, cy, cx + ext, cy)
    pdf.line(cx, cy - ext, cx, cy + ext)
    pdf.rgb_fill(0.82, 0.12, 0.12)
    pdf.circle(cx, cy, 0.55, fill=True, stroke=False)
    pdf.rgb_fill(0.08, 0.08, 0.10)
    pdf.text(label, cx, cy + lbl_dy, size_pt=7.2, bold=True, align="center")
    pdf.rgb_fill(0.35, 0.35, 0.40)
    pdf.text(sublabel, cx, cy + sub_dy, size_pt=5.8, align="center")


def main():
    pdf = VectorPDF()

    pdf.rgb_fill(0.10, 0.12, 0.18)
    pdf.text("7-WORDS / ADRENALINE '95 DRIVE  --  HAMMOND 125B (1590N1) 1:1 DRILLING TEMPLATE", 105.0, 16.0, size_pt=12.0, bold=True, align="center")
    pdf.rgb_fill(0.35, 0.35, 0.40)
    pdf.text("Deftones '7 Words' Open-Source Guitar Pedal  |  PCB: 56.0 x 76.0 mm  |  Scale: EXACT 1:1 (A4)", 105.0, 21.5, size_pt=8.2, align="center")

    pdf.rgb_fill(0.99, 0.94, 0.94)
    pdf.rgb_stroke(0.82, 0.14, 0.14)
    pdf.line_width(0.45)
    pdf.rect(18.0, 25.0, 174.0, 10.5, fill=True, stroke=True)
    pdf.rgb_fill(0.75, 0.08, 0.08)
    pdf.text("IMPORTANT: PRINT AT 100% / ACTUAL SIZE (DISABLE 'FIT TO PAGE')!", 105.0, 29.8, size_pt=8.4, bold=True, align="center")
    pdf.rgb_fill(0.25, 0.10, 0.10)
    pdf.text("Measure BOTH 100.0 mm calibration rulers below with a real ruler BEFORE center-punching your enclosure.", 105.0, 33.6, size_pt=7.0, align="center")

    # Horizontal 100.0 mm Calibration Ruler
    rx0, ry0 = 55.0, 44.0
    pdf.rgb_stroke(0.05, 0.05, 0.05)
    pdf.rgb_fill(0.05, 0.05, 0.05)
    pdf.line_width(0.35)
    pdf.line(rx0, ry0, rx0 + 100.0, ry0)
    for mm in range(0, 101, 5):
        th = 3.5 if mm % 10 == 0 else 2.0
        pdf.line(rx0 + mm, ry0, rx0 + mm, ry0 - th)
        if mm % 20 == 0:
            pdf.text(f"{mm}", rx0 + mm, ry0 - 4.3, size_pt=6.4, bold=(mm in (0, 100)), align="center")
    pdf.text("HORIZONTAL SCALE CHECK: 100.0 mm EXACT", rx0 + 50.0, ry0 + 3.4, size_pt=6.4, bold=True, align="center")

    # Vertical 100.0 mm Calibration Ruler
    vx0, vy0 = 178.0, 96.0
    pdf.line(vx0, vy0, vx0, vy0 + 100.0)
    for mm in range(0, 101, 5):
        tw = 3.5 if mm % 10 == 0 else 2.0
        pdf.line(vx0, vy0 + mm, vx0 + tw, vy0 + mm)
        if mm % 20 == 0:
            pdf.text(f"{mm} mm", vx0 + 4.5, vy0 + mm + 1.0, size_pt=6.4, bold=(mm in (0, 100)))
    pdf.text("VERT CHECK:", vx0 + 2.0, vy0 - 4.5, size_pt=6.2, bold=True)
    pdf.text("100.0 mm", vx0 + 2.0, vy0 - 1.5, size_pt=6.2, bold=True)

    # Hammond 125B Top Lid + North Flap
    EX, EY, EW, EH, FLAP_H = 72.0, 92.0, 66.0, 122.0, 35.0
    pdf.rgb_fill(0.96, 0.97, 0.99)
    pdf.rgb_stroke(0.15, 0.15, 0.20)
    pdf.line_width(0.45)
    pdf.rect(EX, EY - FLAP_H, EW, FLAP_H, fill=True, stroke=True)

    pdf.rgb_stroke(0.10, 0.35, 0.78)
    pdf.line_width(0.40)
    pdf.dash(2.0, 1.5)
    pdf.line(EX - 5.0, EY, EX + EW + 5.0, EY)
    pdf.dash()
    pdf.rgb_fill(0.10, 0.35, 0.78)
    pdf.text("FOLD 90 DEG ->", EX - 6.5, EY + 1.0, size_pt=6.2, bold=True, align="right")
    pdf.text("<- TOP EDGE OF 125B LID", EX + EW + 6.5, EY + 1.0, size_pt=6.2, bold=True)
    pdf.rgb_fill(0.25, 0.30, 0.45)
    pdf.text("NORTH JACK WALL (66.0 x 35.0 mm)", EX + EW / 2.0, EY - FLAP_H + 4.0, size_pt=6.5, bold=True, align="center")

    ny = EY - 17.5
    draw_drill_hole(pdf, EX + 16.5, ny, 9.5, "OUT (J2)", "9.5 mm", lbl_dy=-8.0, sub_dy=10.0)
    draw_drill_hole(pdf, EX + 33.0, ny, 12.2, "9V DC (J3)", "12.2 mm", lbl_dy=-9.0, sub_dy=11.3)
    draw_drill_hole(pdf, EX + 49.5, ny, 9.5, "IN (J1)", "9.5 mm", lbl_dy=-8.0, sub_dy=10.0)

    pdf.rgb_fill(1.0, 1.0, 1.0)
    pdf.rgb_stroke(0.05, 0.05, 0.05)
    pdf.line_width(0.55)
    pdf.rounded_rect(EX, EY, EW, EH, 4.0, stroke=True, fill=True)

    pdf.rgb_stroke(0.72, 0.72, 0.76)
    pdf.line_width(0.20)
    pdf.dash(1.5, 1.5)
    pdf.rect(EX + 3.0, EY + 3.0, 60.0, 116.0)
    pdf.rgb_stroke(0.15, 0.58, 0.25)
    pdf.line_width(0.25)
    pdf.dash(2.5, 1.5)
    pdf.rect(EX + 5.0, EY + 18.0, 56.0, 76.0)
    pdf.dash()
    pdf.rgb_fill(0.15, 0.52, 0.22)
    pdf.text("PCB OUTLINE (56.0 x 76.0 mm)", EX + 33.0, EY + 16.5, size_pt=5.8, bold=True, align="center")

    pdf.rgb_stroke(0.84, 0.84, 0.88)
    pdf.line_width(0.15)
    pdf.dash(3.0, 2.0)
    pdf.line(EX + EW / 2.0, EY, EX + EW / 2.0, EY + EH)
    pdf.dash()

    top_holes = [
        ("GAIN",       15.28,  28.16,  7.5, "7.5 mm",         15.0, 0.0, -6.7,  9.6),
        ("TREBLE",     33.06,  28.16,  7.5, "7.5 mm",         15.0, 0.0, -6.7,  9.6),
        ("LEVEL",      50.84,  28.16,  7.5, "7.5 mm",         15.0, 0.0, -6.7,  9.6),
        ("BASS",       16.55,  47.21,  7.5, "7.5 mm",         15.0, 0.0, 10.0, 12.8),
        ("TIGHT/FAT",  33.06,  47.21,  6.5, "6.5 mm",          0.0, 0.0,  8.6, 11.4),
        ("MID",        49.57,  47.21,  7.5, "7.5 mm",         15.0, 0.0, 10.0, 12.8),
        ("STATUS LED", 32.425, 82.77,  5.2, "5.2 (8.0 bezel)", 0.0, 8.0, -6.2,  7.4),
        ("3PDT STOMP", 33.00, 106.00, 12.2, "12.2 mm",         0.0, 0.0, 11.5, 14.3),
    ]
    for name, xl, yl, dia, sub, kd, bd, ldy, sdy in top_holes:
        draw_drill_hole(pdf, EX + xl, EY + yl, dia, name, sub, knob_dia=kd, bezel_dia=bd, lbl_dy=ldy, sub_dy=sdy)

    pdf.rgb_stroke(0.35, 0.35, 0.40)
    pdf.rgb_fill(0.25, 0.25, 0.30)
    pdf.line_width(0.22)
    pdf.line(EX, EY + EH + 4.5, EX + EW, EY + EH + 4.5)
    pdf.line(EX, EY + EH + 2.5, EX, EY + EH + 6.5)
    pdf.line(EX + EW, EY + EH + 2.5, EX + EW, EY + EH + 6.5)
    pdf.text("66.0 mm (125B WIDTH)", EX + EW / 2.0, EY + EH + 8.5, size_pt=7.0, bold=True, align="center")
    pdf.line(EX - 8.0, EY, EX - 8.0, EY + EH)
    pdf.line(EX - 10.0, EY, EX - 6.0, EY)
    pdf.line(EX - 10.0, EY + EH, EX - 6.0, EY + EH)
    pdf.text("122.0 mm", EX - 11.5, EY + EH / 2.0 - 1.5, size_pt=7.0, bold=True, align="right")
    pdf.text("(125B H)", EX - 11.5, EY + EH / 2.0 + 2.0, size_pt=6.2, align="right")

    ty = 233.0
    pdf.rgb_stroke(0.20, 0.20, 0.25)
    pdf.rgb_fill(0.10, 0.12, 0.18)
    pdf.line_width(0.35)
    pdf.line(18.0, ty - 4.0, 192.0, ty - 4.0)
    pdf.text("EXACT DRILL COORDINATES (ORIGIN = TOP-LEFT CORNER OF 66 x 122 mm 125B LID)", 18.0, ty, size_pt=7.8, bold=True)
    cols = [18.0, 54.0, 76.0, 100.0, 126.0]
    for cx, h in zip(cols, ["Control / Feature", "X (mm)", "Y (mm)", "Drill Dia.", "Hardware / Notes"]):
        pdf.text(h, cx, ty + 4.8, size_pt=6.8, bold=True)
    pdf.line_width(0.20)
    pdf.line(18.0, ty + 6.2, 192.0, ty + 6.2)

    table_rows = [
        ("GAIN (RV1)", "15.28", "28.16", "7.5 mm", "Alpha 16 mm pot (M7 bushing; 15 mm knob)"),
        ("TREBLE (RV2)", "33.06", "28.16", "7.5 mm", "Alpha 16 mm pot (M7 bushing; 15 mm knob)"),
        ("LEVEL (RV5)", "50.84", "28.16", "7.5 mm", "Alpha 16 mm pot (M7 bushing; 15 mm knob)"),
        ("BASS (RV3)", "16.55", "47.21", "7.5 mm", "Alpha 16 mm pot (M7 bushing; 15 mm knob)"),
        ("TIGHT / FAT (SW2)", "33.06", "47.21", "6.5 mm", "Mini SPST toggle switch (1/4 in bushing)"),
        ("MID (RV4)", "49.57", "47.21", "7.5 mm", "Alpha 16 mm pot (M7 bushing; 15 mm knob)"),
        ("STATUS LED (D5)", "32.43", "82.77", "5.2 / 8.0 mm", "5.2 mm bare LED, or 8.0 mm for bezel"),
        ("3PDT STOMP (SW1)", "33.00", "106.00", "12.2 mm", "Standard 3PDT latching footswitch (M12)"),
        ("North Wall: OUT / 9V / IN", "16.5 / 33 / 49.5", "17.5 from top", "9.5 / 12.2 / 9.5", "1/4 in TS jacks + isolated 2.1 mm DC jack"),
    ]
    pdf.rgb_fill(0.12, 0.12, 0.15)
    for idx, row in enumerate(table_rows):
        ry = ty + 10.2 + idx * 4.2
        for cx, val in zip(cols, row):
            pdf.text(val, cx, ry, size_pt=6.6)

    pdf.rgb_fill(0.45, 0.45, 0.50)
    pdf.text("7-WORDS / ADRENALINE '95 DRIVE (MIT Open-Source Hardware) -- Cut on outer line, fold on blue dashed line, tape to 125B.", 105.0, 286.0, size_pt=6.4, align="center")

    pdf.save(OUT_PDF)
    print(f"OK! Created exact 1:1 drilling template PDF: {OUT_PDF} ({os.path.getsize(OUT_PDF)} bytes)")


if __name__ == "__main__":
    main()
