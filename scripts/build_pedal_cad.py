"""
Parametric 3D B-Rep CAD Assembly: 7-WORDS / ADRENALINE '95 DRIVE (Hammond 125B Guitar Pedal)
Engine: Build123d (OpenCASCADE)

Rev 2 Mechanical Refinement:
- Shifted 3PDT footswitch south by 4.0 mm (Y_lid = 106.0 mm, Y_cad = -45.0 mm) to eliminate
  the 0.60 mm / 16.5 mm^3 collision with the PCB south edge -> 3.40 mm wire clearance!
- Shifted North-wall OUT/IN 1/4" jacks inward by 1.5 mm (X = +/-16.5 mm) to increase
  Hammond 125B corner screw-boss clearance from 0.10 mm to 1.60 mm (5.05 mm clear of DC jack).
- Replaced protruding pan-head bottom screws with flush 90-deg countersunk M3 flat-head screws
  seated in matching countersunk lid holes (0.00 mm protrusion below Z=0) with 2.0 mm blind-hole
  bottoming clearance.
- Eliminated all 50-70 um near-miss gaps (pot nuts, LED bezel, screw bosses).
- Upgraded finish contrast (satin gunmetal 125B body, raw aluminum lid, obsidian Davies 1900H
  knobs) and added raised 3D faceplate silkscreen labels & Adrenaline '95 graphic badge.
"""

import math
from build123d import *

# =============================================================================
# PARAMETRIC DIMENSIONS (Hammond 125B / 1590N1 & Exact Drill Template Rev 2)
# =============================================================================
ENC_W = 66.0             # X: -33 .. +33 mm
ENC_L = 122.0            # Y: -61 .. +61 mm (+Y = North jack wall)
ENC_H = 39.5             # Z: 0 .. 39.5 mm
LID_T = 3.0              # Removable bottom lid thickness (Z = 0 .. 3.0)
WALL_T = 2.5             # Die-cast side & top wall thickness
TOP_Z = ENC_H            # 39.5 mm outer top face
CEIL_Z = ENC_H - WALL_T  # 37.0 mm inner ceiling face
CORNER_R = 4.0           # Outer vertical corner fillet

# Fastener geometry (flush 90-deg countersunk M3 flat-head machine screws)
BOSS_LOCS = [(-27.5, -55.5), (27.5, -55.5), (-27.5, 55.5), (27.5, 55.5)]
BOSS_R = 3.2
SCREW_SHANK_R = 1.50     # Nominal M3 thread pitch seat in tapped boss (0 gap, 0 overlap)
SCREW_HEAD_R = 2.90      # ISO 10642 / DIN 7991 M3 CSK head radius (dia 5.8 mm)
SCREW_CSK_H = SCREW_HEAD_R - SCREW_SHANK_R  # 1.40 mm exact 90-deg countersink cone
LID_CLEAR_R = 1.65       # ISO M3 close-fit clearance hole below countersink
BOSS_HOLE_DEPTH = 9.0    # Blind tapped hole depth from Z=3.0 -> Z=12.0 mm
SCREW_TOTAL_L = 10.0     # Z=0.0 .. 10.0 mm (7.0 mm thread engagement, 2.0 mm bottoming margin)

# PCB (56 x 76 x 1.6 mm) mounted cleanly beneath the 5 Alpha 16mm pot bodies (Z = 28.5)
PCB_W = 56.0
PCB_L = 76.0
PCB_T = 1.6
POT_BODY_H = 8.5
PCB_TOP_Z = CEIL_Z - POT_BODY_H           # 28.5 mm (touches pot bases!)
PCB_BOT_Z = PCB_TOP_Z - PCB_T             # 26.9 mm
PCB_CY = 61.0 - (18.0 + PCB_L / 2.0)      # +5.0 mm (Y = -33.0 .. +43.0 mm)

# Exact Top-Face Coordinates: (X_cad = X_lid - 33.0, Y_cad = 61.0 - Y_lid)
POTS = [
    ("GAIN",   -17.72, +32.84, 35.0),   # 6.5/10 preset angle
    ("TREBLE",  +0.06, +32.84, 35.0),   # 6.5/10
    ("LEVEL",  +17.84, +32.84, 25.0),   # 6.0/10
    ("BASS",   -16.45, +13.79, 25.0),   # 6.0/10
    ("MID",    +16.57, +13.79, 35.0),   # 6.5/10
]
SW_TOGGLE_XY = (+0.06, +13.79)
LED_XY = (-0.575, -21.77)
STOMP_XY = (0.00, -45.00)               # Rev 2: Y_lid = 106.0 mm (3.40 mm clear of PCB!)

# North Wall Jacks (Y = +61.0 outer, +58.5 inner, Z = 39.5 - 17.5 = 22.0)
JACK_Z = TOP_Z - 17.5
JACK_OUT_X = -16.5                      # Rev 2: 16.5 mm from left edge (1.60 mm clear of boss!)
JACK_DC_X = 0.0
JACK_IN_X = +16.5                       # Rev 2: 49.5 mm from left edge (1.60 mm clear of boss!)

# Silkscreen relief thickness on TOP_Z (zero overlap, seated cleanly at Z = 39.50 mm)
SILK_H = 0.18

# Colors (XCAF STEP linear-compensated RGB so STEP/WebGL/GLB render with crisp studio contrast)
COL_BODY = Color(0.50, 0.52, 0.56)      # Satin gunmetal charcoal anodized 125B (~RGB 60,65,75)
COL_LID = Color(0.80, 0.83, 0.86)       # Brushed raw die-cast aluminum bottom lid
COL_CHROME = Color(0.92, 0.94, 0.96)    # Brushed chrome / stainless hardware
COL_ALU = Color(0.82, 0.84, 0.87)       # Aluminum Alpha pot housings
COL_KNOB = Color(0.32, 0.34, 0.37)      # Matte obsidian Davies 1900H knobs (clearly darker than body)
COL_WHITE = Color(0.98, 0.98, 0.97)     # Crisp ivory silkscreen, knob pointers & nylon washer
COL_ACCENT_RED = Color(0.92, 0.24, 0.22)  # Adrenaline '95 crimson graphic accent
COL_RED_LED = Color(0.96, 0.16, 0.16)   # Glowing 5mm red status LED
COL_SW_BLUE = Color(0.28, 0.52, 0.88)   # 3PDT & mini toggle switch bodies
COL_PCB = Color(0.24, 0.62, 0.34)       # Solder-mask green FR4 PCB
COL_IC = Color(0.28, 0.28, 0.31)        # TL072 DIP-8 chips
COL_WIMA = Color(0.90, 0.22, 0.18)      # Red WIMA MKS2 film caps
COL_CAP_BLU = Color(0.28, 0.56, 0.90)   # Radial electrolytic caps
COL_DC_BLK = Color(0.28, 0.29, 0.32)    # Isolated dark plastic DC barrel jack


def hex_prism(af: float, height: float):
    """Regular hexagon prism with across-flats = af, Z = 0..height."""
    r_circum = af / math.sqrt(3.0)
    with BuildPart() as bp:
        with BuildSketch(Plane.XY):
            RegularPolygon(radius=r_circum, side_count=6)
        extrude(amount=height)
    return bp.part


def make_silkscreen_text(
    text_str: str,
    cx: float,
    cy: float,
    font_size: float,
    color: Color,
    prefix: str,
    bold: bool = True,
):
    """Create crisp raised B-Rep silkscreen glyphs seated flush on TOP_Z."""
    style = FontStyle.BOLD if bold else FontStyle.REGULAR
    with BuildPart() as txt_bp:
        with BuildSketch(Plane.XY.offset(TOP_Z)):
            with Locations((cx, cy)):
                Text(
                    text_str,
                    font_size=font_size,
                    font="DejaVu Sans",
                    font_style=style,
                    align=(Align.CENTER, Align.CENTER),
                )
        extrude(amount=SILK_H)
    solids = []
    for idx, sol in enumerate(txt_bp.part.solids(), start=1):
        sol.label = f"{prefix}_{idx}"
        sol.color = color
        solids.append(sol)
    return solids


# =============================================================================
# 1. HAMMOND 125B DIE-CAST ENCLOSURE BODY (Z = 3.0 .. 39.5 mm)
# =============================================================================
with BuildPart() as enc_bp:
    # Outer shell block
    with BuildSketch(Plane.XY.offset(LID_T)):
        RectangleRounded(ENC_W, ENC_L, CORNER_R)
    extrude(amount=ENC_H - LID_T)
    # Subtle 1.0 mm top edge bevel (signature Hammond 125B die-cast profile)
    chamfer(enc_bp.edges().filter_by(lambda e: abs(e.center().Z - TOP_Z) < 0.05), length=1.0)

    # Hollow inner cavity (Z = 3.0 .. 37.0 mm, wall thickness = 2.5 mm)
    with BuildSketch(Plane.XY.offset(LID_T)):
        RectangleRounded(ENC_W - 2 * WALL_T, ENC_L - 2 * WALL_T, max(CORNER_R - WALL_T, 1.2))
    extrude(amount=CEIL_Z - LID_T, mode=Mode.SUBTRACT)

    # 4 internal corner screw bosses (Z = 3.0 .. 37.0) with M3 blind tapped holes
    with Locations([(bx, by, LID_T) for bx, by in BOSS_LOCS]):
        Cylinder(radius=BOSS_R, height=CEIL_Z - LID_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations([(bx, by, LID_T) for bx, by in BOSS_LOCS]):
        Cylinder(
            radius=SCREW_SHANK_R,
            height=BOSS_HOLE_DEPTH,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )

    # Cut all 8 exact top-face holes through top ceiling (Z = 37.0 .. 39.5)
    top_cuts = (
        [(px, py, 7.5) for _, px, py, _ in POTS]
        + [(SW_TOGGLE_XY[0], SW_TOGGLE_XY[1], 6.5)]
        + [(LED_XY[0], LED_XY[1], 5.2)]
        + [(STOMP_XY[0], STOMP_XY[1], 12.2)]
    )
    for hx, hy, dia in top_cuts:
        with Locations((hx, hy, CEIL_Z - 0.5)):
            Cylinder(
                radius=dia / 2.0,
                height=WALL_T + 1.0,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )

    # Cut 3 exact North-wall jack holes (Y = 58.5 .. 61.0, Z = 22.0)
    for jx, jdia in [(JACK_OUT_X, 9.5), (JACK_DC_X, 12.2), (JACK_IN_X, 9.5)]:
        with Locations(Pos(jx, ENC_L / 2.0 - WALL_T - 0.5, JACK_Z) * Rot(-90, 0, 0)):
            Cylinder(
                radius=jdia / 2.0,
                height=WALL_T + 1.0,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )

enclosure_body = enc_bp.part
enclosure_body.label = "Hammond_125B_Body"
enclosure_body.color = COL_BODY

# =============================================================================
# 2. BOTTOM LID PLATE (Z = 0.0 .. 3.0 mm) + 4x FLUSH COUNTERSUNK M3 SCREWS
# =============================================================================
with BuildPart() as lid_bp:
    with BuildSketch(Plane.XY):
        RectangleRounded(ENC_W, ENC_L, CORNER_R)
    extrude(amount=LID_T)
    for bx, by in BOSS_LOCS:
        # Through-clearance hole (Ø 3.3 mm)
        with Locations((bx, by, 0.0)):
            Cylinder(
                radius=LID_CLEAR_R,
                height=LID_T + 0.1,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )
        # Matching 90-deg countersink seat at bottom face (Z = 0.0 .. 1.40 mm)
        with Locations((bx, by, 0.0)):
            Cone(
                bottom_radius=SCREW_HEAD_R,
                top_radius=SCREW_SHANK_R,
                height=SCREW_CSK_H,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )

bottom_lid = lid_bp.part
bottom_lid.label = "Hammond_125B_Bottom_Lid"
bottom_lid.color = COL_LID

screws = []
for idx, (bx, by) in enumerate(BOSS_LOCS, start=1):
    with BuildPart() as sc_bp:
        # Flush 90-deg flat countersunk head (Z = 0.0 .. 1.40 mm)
        with Locations((bx, by, 0.0)):
            Cone(
                bottom_radius=SCREW_HEAD_R,
                top_radius=SCREW_SHANK_R,
                height=SCREW_CSK_H,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
        # M3 threaded shank (Z = 1.40 .. 10.0 mm -> 7.0 mm thread engagement in boss)
        with Locations((bx, by, SCREW_CSK_H)):
            Cylinder(
                radius=SCREW_SHANK_R,
                height=SCREW_TOTAL_L - SCREW_CSK_H,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
        # 2.0 mm hex socket drive recess at Z = 0.0 (realistic DIN 7991 M3 flat-head)
        hex_drive = hex_prism(2.0, 1.0).locate(Pos(bx, by, 0.0))
        add(hex_drive, mode=Mode.SUBTRACT)
    sc = sc_bp.part
    sc.label = f"Lid_Screw_M3_{idx}"
    sc.color = COL_CHROME
    screws.append(sc)

# =============================================================================
# 3. 5x ALPHA 16mm POTENTIOMETERS + CHROME HARDWARE + DAVIES 1900H KNOBS
# =============================================================================
pot_solids = []
for pname, px, py, rot_deg in POTS:
    # Internal Alpha 16mm housing + M7 bushing (Z = 28.5 .. 43.0)
    with BuildPart() as ph_bp:
        with Locations((px, py, PCB_TOP_Z)):
            Cylinder(radius=8.0, height=POT_BODY_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((px, py, CEIL_Z)):
            Cylinder(radius=3.5, height=WALL_T + 3.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    ph = ph_bp.part
    ph.label = f"Pot_Alpha_{pname}"
    ph.color = COL_ALU
    pot_solids.append(ph)

    # External washer + hex nut (Z = 39.5 .. 42.8; bore = 3.50 mm exact thread seat)
    with BuildPart() as hw_bp:
        with Locations((px, py, TOP_Z)):
            Cylinder(radius=5.8, height=0.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
        nut = hex_prism(10.5, 2.5).locate(Pos(px, py, TOP_Z + 0.8))
        add(nut)
        with Locations((px, py, TOP_Z)):
            Cylinder(radius=3.50, height=3.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    hw = hw_bp.part
    hw.label = f"Pot_Nut_{pname}"
    hw.color = COL_CHROME
    pot_solids.append(hw)

    # Davies 1900H skirted fluted guitar knob (Z = 43.0 .. 57.0)
    with BuildPart() as kn_bp:
        with Locations((px, py, TOP_Z + 3.5)):
            # Base skirt (Ø 15.0 mm) + tapered crown
            Cylinder(radius=7.5, height=3.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((px, py, TOP_Z + 6.5)):
            Cone(bottom_radius=6.8, top_radius=5.8, height=11.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # 6 classic Davies radial flutes cut cleanly around the crown
        for k in range(6):
            ang = math.radians(k * 60.0 + rot_deg)
            fx = px + 6.9 * math.cos(ang)
            fy = py + 6.9 * math.sin(ang)
            with Locations((fx, fy, TOP_Z + 6.8)):
                Cylinder(radius=1.55, height=10.8, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    kn = kn_bp.part
    kn.label = f"Knob_Davies_{pname}"
    kn.color = COL_KNOB
    pot_solids.append(kn)

    # High-contrast ivory pointer bar inlaid on top of knob (rotated to '7 Words' preset)
    with BuildPart() as ind_bp:
        with Locations(Pos(px, py, TOP_Z + 17.5) * Rot(0, 0, -rot_deg)):
            with Locations((0.0, 2.5, 0.0)):
                Box(1.3, 4.8, 0.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    ind = ind_bp.part
    ind.label = f"Knob_Pointer_{pname}"
    ind.color = COL_WHITE
    pot_solids.append(ind)

# =============================================================================
# 4. MINI SPST TOGGLE SWITCH (TIGHT / FAT)
# =============================================================================
tx, ty = SW_TOGGLE_XY
with BuildPart() as tgb_bp:
    with Locations((tx, ty, PCB_TOP_Z)):
        Box(6.6, 12.4, POT_BODY_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
tgb = tgb_bp.part
tgb.label = "Toggle_SW2_Body"
tgb.color = COL_SW_BLUE

with BuildPart() as tgm_bp:
    with Locations((tx, ty, CEIL_Z)):
        Cylinder(radius=3.0, height=WALL_T + 4.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((tx, ty, TOP_Z)):
        Cylinder(radius=4.8, height=0.7, align=(Align.CENTER, Align.CENTER, Align.MIN))
    add(hex_prism(8.5, 2.2).locate(Pos(tx, ty, TOP_Z + 0.7)))
    # Chrome toggle bat tilted upward (+Y = TIGHT mode!)
    with Locations(Pos(tx, ty, TOP_Z + 4.2) * Rot(-14, 0, 0)):
        Cylinder(radius=1.35, height=10.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((0, 0, 10.5)):
            Sphere(radius=1.35)
tgm = tgm_bp.part
tgm.label = "Toggle_SW2_Chrome"
tgm.color = COL_CHROME

# =============================================================================
# 5. STATUS LED (D5) + CHROME BEZEL (Zero near-miss gap: r=2.48 mm exact seat)
# =============================================================================
lx, ly = LED_XY
LED_R = 2.48
with BuildPart() as bez_bp:
    with Locations((lx, ly, TOP_Z)):
        Cone(bottom_radius=4.2, top_radius=3.6, height=2.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        Cylinder(radius=LED_R, height=2.4, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
bezel = bez_bp.part
bezel.label = "LED_Bezel_Chrome"
bezel.color = COL_CHROME

with BuildPart() as led_bp:
    with Locations((lx, ly, PCB_TOP_Z)):
        Cylinder(radius=LED_R, height=(TOP_Z + 2.8) - PCB_TOP_Z, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((lx, ly, TOP_Z + 2.8)):
        Sphere(radius=LED_R)
status_led = led_bp.part
status_led.label = "Status_LED_D5_Red"
status_led.color = COL_RED_LED

# =============================================================================
# 6. HEAVY-DUTY 3PDT STOMP FOOTSWITCH (SW1 — Rev 2: Y = -45.0 mm, 3.4 mm clear!)
# =============================================================================
sx, sy = STOMP_XY
with BuildPart() as st_body_bp:
    with Locations((sx, sy, CEIL_Z - 17.5)):
        Box(17.2, 17.2, 17.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
stomp_body = st_body_bp.part
stomp_body.label = "Stomp_3PDT_Body"
stomp_body.color = COL_SW_BLUE

with BuildPart() as st_wash_bp:
    with Locations((sx, sy, TOP_Z)):
        Cylinder(radius=9.0, height=1.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        Cylinder(radius=5.90, height=1.2, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
stomp_washer = st_wash_bp.part
stomp_washer.label = "Stomp_3PDT_Washer"
stomp_washer.color = COL_WHITE

with BuildPart() as st_chr_bp:
    with Locations((sx, sy, CEIL_Z)):
        Cylinder(radius=5.90, height=WALL_T + 6.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    add(hex_prism(15.2, 3.0).locate(Pos(sx, sy, TOP_Z + 1.0)))
    # Stepped metal stomp plunger cap (Z = 46.0 .. 56.7)
    with Locations((sx, sy, TOP_Z + 6.5)):
        Cylinder(radius=4.8, height=9.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((sx, sy, TOP_Z + 16.0)):
        Cone(bottom_radius=4.8, top_radius=4.2, height=1.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
stomp_chrome = st_chr_bp.part
stomp_chrome.label = "Stomp_3PDT_Plunger"
stomp_chrome.color = COL_CHROME

# =============================================================================
# 7. NORTH-WALL JACKS (OUT J2 @ -16.5, 9V DC J3 @ 0.0, IN J1 @ +16.5)
# =============================================================================
jack_solids = []
for jname, jx in [("Jack_OUT_J2", JACK_OUT_X), ("Jack_IN_J1", JACK_IN_X)]:
    with BuildPart() as jk_bp:
        # Internal open-frame sleeve body (Y = 44.5 .. 58.5)
        with Locations(Pos(jx, ENC_L / 2.0 - WALL_T, JACK_Z) * Rot(90, 0, 0)):
            Cylinder(radius=6.2, height=14.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Threaded bushing + external washer & hex nut (Y = 58.5 .. 65.0)
        with Locations(Pos(jx, ENC_L / 2.0 - WALL_T, JACK_Z) * Rot(-90, 0, 0)):
            Cylinder(radius=4.5, height=WALL_T + 4.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
            with Locations((0, 0, WALL_T)):
                Cylinder(radius=6.8, height=0.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
            add(hex_prism(12.2, 2.6).locate(Pos(0, 0, WALL_T + 0.8)))
            # Center 6.35mm plug bore
            Cylinder(radius=3.2, height=WALL_T + 4.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    jk = jk_bp.part
    jk.label = jname
    jk.color = COL_CHROME
    jack_solids.append(jk)

# Isolated black 2.1mm DC Barrel Jack (J3)
with BuildPart() as dc_bp:
    with Locations((JACK_DC_X, ENC_L / 2.0 - WALL_T - 7.0, JACK_Z)):
        Box(10.5, 14.0, 10.5)
    with Locations(Pos(JACK_DC_X, ENC_L / 2.0 - WALL_T, JACK_Z) * Rot(-90, 0, 0)):
        Cylinder(radius=5.9, height=WALL_T + 2.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Barrel recess (Ø 5.5 mm)
        with Locations((0, 0, WALL_T - 2.0)):
            Cylinder(radius=2.75, height=4.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
        # Center 2.1mm pin
        with Locations((0, 0, WALL_T - 2.0)):
            Cylinder(radius=1.05, height=3.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
dc_jack = dc_bp.part
dc_jack.label = "DC_Jack_9V_J3"
dc_jack.color = COL_DC_BLK

# =============================================================================
# 8. INTERNAL POPULATED 56 x 76 mm PCB (Z = 26.9 .. 28.5, Components Downward)
# =============================================================================
with BuildPart() as pcb_bp:
    with Locations((0.0, PCB_CY, PCB_BOT_Z)):
        Box(PCB_W, PCB_L, PCB_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
pcb_board = pcb_bp.part
pcb_board.label = "SevenWords_PCB_FR4"
pcb_board.color = COL_PCB

# Key internal PCB components (seated cleanly on bottom face PCB_BOT_Z = 26.9 mm pointing downward)
# Mapping PCB coords -> CAD coords: X_cad = 28.0 - X_pcb, Y_cad = 43.0 - Y_pcb
pcb_comps = []

# 2x TL072 DIP-8 ICs (U2 at X_pcb=15.875, U1 at X_pcb=40.64, Y_pcb=42.545)
for ic_name, x_pcb in [("IC_U1_TL072", 40.64), ("IC_U2_TL072", 15.875)]:
    with BuildPart() as ic_bp:
        with Locations((28.0 - x_pcb, 43.0 - 42.545, PCB_BOT_Z)):
            Box(7.6, 10.0, 5.5, align=(Align.CENTER, Align.CENTER, Align.MAX))
    ic = ic_bp.part
    ic.label = ic_name
    ic.color = COL_IC
    pcb_comps.append(ic)

# 3x Radial Electrolytic Caps (C16, C20, C17 at Y_pcb=42.545)
for cap_name, x_pcb in [("Cap_C16_10uF", 5.715), ("Cap_C20_100uF", 27.94), ("Cap_C17_100uF", 50.165)]:
    with BuildPart() as cp_bp:
        with Locations((28.0 - x_pcb, 43.0 - 42.545, PCB_BOT_Z)):
            Cylinder(radius=3.15, height=10.5, align=(Align.CENTER, Align.CENTER, Align.MAX))
    cp = cp_bp.part
    cp.label = cap_name
    cp.color = COL_CAP_BLU
    pcb_comps.append(cp)

# Representative WIMA Red Box Film Caps (mounted cleanly on PCB bottom face)
wima_locs = [
    ("C13", 14.605, 19.05), ("C11", 22.225, 19.05), ("C12", 41.275, 19.05),
    ("C5",  45.085, 19.05), ("C14", 10.795, 53.975), ("C10", 22.225, 53.975),
    ("C9",  41.275, 53.975), ("C7",  48.895, 53.975), ("C4",  10.795, 64.77),
]
for wname, xp, yp in wima_locs:
    with BuildPart() as wb_bp:
        with Locations((28.0 - xp, 43.0 - yp, PCB_BOT_Z)):
            Box(2.5, 7.2, 6.4, align=(Align.CENTER, Align.CENTER, Align.MAX))
    wb = wb_bp.part
    wb.label = f"WIMA_{wname}"
    wb.color = COL_WIMA
    pcb_comps.append(wb)

# =============================================================================
# 9. FACEPLATE SILKSCREEN LABELS & ADRENALINE '95 BADGE (Z = 39.50 .. 39.68 mm)
# =============================================================================
label_solids = []

# Top-row knob labels (Y = +44.8 mm, 4.5 mm above knob skirts)
label_solids += make_silkscreen_text("GAIN",   -17.72, +44.8, 3.6, COL_WHITE, "Lbl_GAIN")
label_solids += make_silkscreen_text("TREBLE",  +0.06, +44.8, 3.6, COL_WHITE, "Lbl_TREBLE")
label_solids += make_silkscreen_text("LEVEL",  +17.84, +44.8, 3.6, COL_WHITE, "Lbl_LEVEL")

# Middle-row knob & toggle labels
label_solids += make_silkscreen_text("BASS",   -16.45,  +2.6, 3.6, COL_WHITE, "Lbl_BASS")
label_solids += make_silkscreen_text("MID",    +16.57,  +2.6, 3.6, COL_WHITE, "Lbl_MID")
label_solids += make_silkscreen_text("TIGHT",   +0.06, +22.0, 2.5, COL_WHITE, "Lbl_TIGHT")
label_solids += make_silkscreen_text("FAT",     +0.06,  +5.4, 2.5, COL_WHITE, "Lbl_FAT")

# North-edge jack indicators (Y = +55.2 mm, safely inside 1 mm top chamfer)
label_solids += make_silkscreen_text("OUT",    JACK_OUT_X, +55.2, 2.9, COL_WHITE, "Lbl_OUT")
label_solids += make_silkscreen_text("9V",     JACK_DC_X,  +55.2, 2.9, COL_ACCENT_RED, "Lbl_9V")
label_solids += make_silkscreen_text("IN",     JACK_IN_X,  +55.2, 2.9, COL_WHITE, "Lbl_IN")

# Center Pedal Title & Crimson Accent Bar (between BASS/MID and Status LED)
label_solids += make_silkscreen_text("7-WORDS", 0.0, -5.2, 7.2, COL_WHITE, "Lbl_Title")
with BuildPart() as bar_bp:
    with Locations((0.0, -10.5, TOP_Z)):
        Box(46.0, 0.85, SILK_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
accent_bar = bar_bp.part
accent_bar.label = "Faceplate_Accent_Bar"
accent_bar.color = COL_ACCENT_RED
label_solids.append(accent_bar)
label_solids += make_silkscreen_text("ADRENALINE '95", 0.0, -14.2, 2.9, COL_ACCENT_RED, "Lbl_Sub")

# =============================================================================
# 10. REAL B-REP CLEARANCE ASSERTIONS (FAIL-FAST INVARIANTS)
# =============================================================================
pcb_bb = pcb_board.bounding_box()
stomp_bb = stomp_body.bounding_box()
pcb_to_stomp_y = pcb_bb.min.Y - stomp_bb.max.Y
assert pcb_to_stomp_y >= 3.0, f"3PDT too close to PCB: {pcb_to_stomp_y:.2f} mm"

stomp_to_south_wall = stomp_bb.min.Y - (-ENC_L / 2.0 + WALL_T)
assert stomp_to_south_wall >= 4.0, f"3PDT too close to south wall: {stomp_to_south_wall:.2f} mm"

for jk in jack_solids:
    jbb = jk.bounding_box()
    jack_to_pcb_y = jbb.min.Y - pcb_bb.max.Y
    assert jack_to_pcb_y >= 1.2, f"{jk.label} too close to PCB: {jack_to_pcb_y:.2f} mm"
    # Internal sleeve outer X vs corner screw boss inner X (27.5 - 3.2 = 24.3 mm)
    boss_inner_x = 27.5 - BOSS_R
    sleeve_outer_x = abs(JACK_IN_X) + 6.2
    boss_clear = boss_inner_x - sleeve_outer_x
    assert boss_clear >= 1.4, f"{jk.label} too close to corner boss: {boss_clear:.2f} mm"

for sc in screws:
    sbb = sc.bounding_box()
    assert sbb.min.Z >= -1e-6, f"{sc.label} protrudes below bottom lid: min_Z={sbb.min.Z:.3f}"

# Assemble complete pedal Compound (preserving per-part XCAF STEP colors!)
all_parts = (
    [enclosure_body, bottom_lid]
    + screws
    + pot_solids
    + [tgb, tgm, bezel, status_led, stomp_body, stomp_washer, stomp_chrome]
    + jack_solids
    + [dc_jack, pcb_board]
    + pcb_comps
    + label_solids
)
result = Compound(label="Seven_Words_Drive_125B_Pedal", children=all_parts)

if __name__ == "__main__":
    import os
    import tempfile
    import trimesh

    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cad_dir = os.path.join(repo_root, "cad")
    os.makedirs(cad_dir, exist_ok=True)
    step_out = os.path.join(cad_dir, "seven_words_drive_pedal_assembly.step")
    stl_out = os.path.join(cad_dir, "seven_words_drive_pedal_assembly.stl")
    glb_out = os.path.join(cad_dir, "seven_words_drive_pedal_assembly.glb")

    export_step(result, step_out)
    export_stl(result, stl_out, tolerance=0.05)

    # Export multi-color GLB scene preserving per-part RGB materials
    scene = trimesh.Scene()
    with tempfile.TemporaryDirectory() as tmpdir:
        for i, solid in enumerate(all_parts):
            tmp_stl = os.path.join(tmpdir, f"part_{i}.stl")
            export_stl(solid, tmp_stl, tolerance=0.06)
            mesh = trimesh.load(tmp_stl, force="mesh")
            col = getattr(solid, "color", None)
            if col is not None:
                rgba = [int(round(c * 255)) for c in tuple(col)[:4]]
            else:
                rgba = [180, 180, 185, 255]
            mesh.visual.face_colors = rgba
            scene.add_geometry(mesh, node_name=getattr(solid, "label", f"part_{i}"))
    scene.export(glb_out)
    print(
        f"OK! Exported {len(all_parts)} solids:\n"
        f"  - {step_out}\n"
        f"  - {stl_out}\n"
        f"  - {glb_out}\n"
        f"Clearances: PCB->3PDT={pcb_to_stomp_y:.2f} mm, 3PDT->SouthWall={stomp_to_south_wall:.2f} mm"
    )
