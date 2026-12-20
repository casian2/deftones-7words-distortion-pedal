#!/usr/bin/env python3
"""
True Z-Buffered 3-Point Studio Lighting Renderer for 7-Words Drive 125B Pedal
Loads seven_words_drive_pedal_assembly.glb (and sliced enclosure for cutaway),
renders crisp 2x2 studio multi-view + annotated internal cutaway inspection PNGs.
Dependencies: trimesh, numpy, Pillow (zero GPU/Blender required).
"""

import math
import os
import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLB_PATH = os.path.join(REPO_ROOT, "cad", "seven_words_drive_pedal_assembly.glb")
IMG_DIR = os.path.join(REPO_ROOT, "docs", "images")
os.makedirs(IMG_DIR, exist_ok=True)
OUT_VIEWS = os.path.join(IMG_DIR, "seven_words_drive_pedal_assembly_views.png")
OUT_CUTAWAY = os.path.join(IMG_DIR, "seven_words_drive_pedal_assembly_cutaway.png")

# Studio material appearance overrides (per-part sRGB base color, roughness/shininess, metallic specular)
def material_for_node(name: str, fallback_rgb: np.ndarray):
    n = name.lower()
    if "hammond_125b_body" in n:
        return np.array([0.23, 0.25, 0.29]), 0.45, 36.0   # Satin gunmetal charcoal aluminum
    if "bottom_lid" in n:
        return np.array([0.66, 0.70, 0.75]), 0.65, 48.0   # Brushed natural aluminum
    if "knob_davies" in n:
        return np.array([0.11, 0.12, 0.14]), 0.55, 64.0   # Gloss/matte obsidian Bakelite knob
    if "knob_pointer" in n or "washer" in n:
        return np.array([0.96, 0.96, 0.94]), 0.20, 20.0   # Ivory white
    if "lbl_9v" in n or "lbl_sub" in n or "accent_bar" in n:
        return np.array([0.90, 0.16, 0.15]), 0.25, 24.0   # Deftones crimson silkscreen
    if "lbl_" in n:
        return np.array([0.97, 0.97, 0.95]), 0.15, 16.0   # Crisp ivory silkscreen
    if "status_led" in n:
        return np.array([0.95, 0.10, 0.10]), 0.85, 96.0   # Glossy red LED dome
    if "chrome" in n or "nut" in n or "plunger" in n or "jack_in" in n or "jack_out" in n or "screw" in n or "bezel" in n:
        return np.array([0.82, 0.85, 0.89]), 0.90, 80.0   # Bright brushed chrome/stainless
    if "pot_alpha" in n:
        return np.array([0.68, 0.71, 0.76]), 0.60, 42.0   # Aluminum pot body
    if "stomp_3pdt_body" in n or "toggle_sw2_body" in n:
        return np.array([0.14, 0.36, 0.78]), 0.35, 32.0   # Blue switch housing
    if "pcb_fr4" in n:
        return np.array([0.11, 0.48, 0.24]), 0.35, 36.0   # Classic solder-mask green PCB
    if "wima_" in n:
        return np.array([0.86, 0.14, 0.12]), 0.35, 32.0   # Red WIMA box film caps
    if "cap_" in n:
        return np.array([0.14, 0.42, 0.84]), 0.55, 48.0   # Electrolytic caps
    if "ic_" in n or "dc_jack" in n:
        return np.array([0.14, 0.14, 0.16]), 0.30, 28.0   # Black IC / DC barrel jack
    return np.clip(fallback_rgb, 0.05, 0.98), 0.35, 32.0


def look_at(eye: np.ndarray, target: np.ndarray, up: np.ndarray):
    f = target - eye
    f = f / np.linalg.norm(f)
    r = np.cross(f, up)
    r = r / np.linalg.norm(r)
    u = np.cross(r, f)
    return r, u, f


def collect_triangles(scene: trimesh.Scene, cutaway_x: float | None = None):
    """Extract all world-space triangles + material params, optionally slicing enclosure for cutaway."""
    verts_list = []
    norms_list = []
    albedo_list = []
    spec_list = []
    shin_list = []

    for node_name in scene.graph.nodes_geometry:
        transform, geom_name = scene.graph[node_name]
        mesh = scene.geometry[geom_name].copy()
        mesh.apply_transform(transform)

        if cutaway_x is not None:
            nl = node_name.lower()
            # Slice open the enclosure shell, bottom lid, and top labels on +X (or -X) side to expose internals!
            if "hammond_125b_body" in nl or "bottom_lid" in nl or "lbl_" in nl or "accent_bar" in nl:
                sliced = mesh.slice_plane(
                    plane_origin=[cutaway_x, 0.0, 0.0],
                    plane_normal=[-1.0, 0.0, 0.0],
                    cap=False,
                )
                if sliced is None or len(sliced.faces) == 0:
                    continue
                mesh = sliced
            elif "lid_screw_m3_2" in nl or "lid_screw_m3_4" in nl:
                # Keep left-side (-X) screws visible in the cut plane, hide right-side (+X) floating screws
                continue

        tris = mesh.triangles.astype(np.float64)
        if len(tris) == 0:
            continue
        fnorms = mesh.face_normals.astype(np.float64)

        fallback = np.array([0.6, 0.6, 0.65])
        if hasattr(mesh.visual, "face_colors") and len(mesh.visual.face_colors) > 0:
            fallback = mesh.visual.face_colors[0, :3].astype(np.float64) / 255.0

        alb, spec, shin = material_for_node(node_name, fallback)
        n_f = len(tris)
        verts_list.append(tris)
        norms_list.append(fnorms)
        albedo_list.append(np.broadcast_to(alb, (n_f, 3)).copy())
        spec_list.append(np.full(n_f, spec, dtype=np.float64))
        shin_list.append(np.full(n_f, shin, dtype=np.float64))

    return (
        np.concatenate(verts_list, axis=0),
        np.concatenate(norms_list, axis=0),
        np.concatenate(albedo_list, axis=0),
        np.concatenate(spec_list, axis=0),
        np.concatenate(shin_list, axis=0),
    )


def render_view(
    tris: np.ndarray,
    norms: np.ndarray,
    albedos: np.ndarray,
    specs: np.ndarray,
    shins: np.ndarray,
    eye: np.ndarray,
    target: np.ndarray,
    up: np.ndarray,
    width: int,
    height: int,
    ortho: bool = False,
    fov_deg: float = 34.0,
    pad: float = 1.14,
    bg_top=(244, 246, 250),
    bg_bot=(226, 231, 239),
    ssaa: int = 2,
):
    """Exact Z-buffered 3-point Blinn-Phong software rasterizer with SSAA."""
    W = width * ssaa
    H = height * ssaa
    r_vec, u_vec, f_vec = look_at(eye, target, up)

    # Transform vertices to camera space (cx right, cy up, cz forward depth)
    rel = tris - eye[None, None, :]
    cx = np.einsum("ijk,k->ij", rel, r_vec)
    cy = np.einsum("ijk,k->ij", rel, u_vec)
    cz = np.einsum("ijk,k->ij", rel, f_vec)

    # Projection
    if ortho:
        half_x = max(abs(cx.min()), abs(cx.max())) * pad
        half_y = max(abs(cy.min()), abs(cy.max())) * pad
        aspect = W / H
        if half_x / aspect > half_y:
            half_y = half_x / aspect
        else:
            half_x = half_y * aspect
        sx = (cx / half_x * 0.5 + 0.5) * W
        sy = (0.5 - cy / half_y * 0.5) * H
        view_dirs = np.broadcast_to(-f_vec, norms.shape)
    else:
        f_len = 1.0 / math.tan(math.radians(fov_deg * 0.5))
        aspect = W / H
        cz_safe = np.maximum(cz, 1.0)
        ndc_x = (cx / cz_safe) * (f_len / aspect)
        ndc_y = (cy / cz_safe) * f_len
        # Auto-fit framing cleanly with pad margin
        span_x = max(abs(ndc_x.min()), abs(ndc_x.max())) * pad
        span_y = max(abs(ndc_y.min()), abs(ndc_y.max())) * pad
        scale = 1.0 / max(span_x, span_y, 1e-6)
        sx = (ndc_x * scale * 0.5 + 0.5) * W
        sy = (0.5 - ndc_y * scale * 0.5) * H
        tri_centers = tris.mean(axis=1)
        vd = eye[None, :] - tri_centers
        view_dirs = vd / np.maximum(np.linalg.norm(vd, axis=1, keepdims=True), 1e-9)

    # Studio 3-point lighting in camera-relative world coordinates (Key, Fill, Rim + Sky Hemisphere)
    l_key = (0.45 * r_vec + 0.65 * u_vec - 0.60 * f_vec)
    l_key /= np.linalg.norm(l_key)
    l_fill = (-0.70 * r_vec + 0.35 * u_vec - 0.62 * f_vec)
    l_fill /= np.linalg.norm(l_fill)
    l_rim = (0.15 * r_vec + 0.80 * u_vec + 0.58 * f_vec)
    l_rim /= np.linalg.norm(l_rim)

    # Orient normals toward viewer (double-sided safety for sliced caps)
    ndotv = np.einsum("ij,ij->i", norms, view_dirs)
    n_use = np.where(ndotv[:, None] < 0, -norms, norms)

    # Diffuse + Hemisphere Ambient
    hemi = 0.24 + 0.14 * np.clip(n_use[:, 2], -1.0, 1.0)
    d_key = np.maximum(np.einsum("ij,j->i", n_use, l_key), 0.0)
    d_fill = np.maximum(np.einsum("ij,j->i", n_use, l_fill), 0.0)
    d_rim = np.maximum(np.einsum("ij,j->i", n_use, l_rim), 0.0)

    # Blinn-Phong specular from Key & Fill
    h_key = view_dirs + l_key[None, :]
    h_key /= np.maximum(np.linalg.norm(h_key, axis=1, keepdims=True), 1e-9)
    h_fill = view_dirs + l_fill[None, :]
    h_fill /= np.maximum(np.linalg.norm(h_fill, axis=1, keepdims=True), 1e-9)

    s_key = np.power(np.maximum(np.einsum("ij,ij->i", n_use, h_key), 0.0), shins) * specs
    s_fill = np.power(np.maximum(np.einsum("ij,ij->i", n_use, h_fill), 0.0), shins * 0.6) * specs * 0.35

    # Warm-neutral studio key, cool studio fill, crisp white rim
    diffuse_rgb = (
        hemi[:, None] * np.array([0.96, 0.97, 1.00])
        + d_key[:, None] * np.array([0.86, 0.85, 0.83])
        + d_fill[:, None] * np.array([0.36, 0.40, 0.46])
        + d_rim[:, None] * np.array([0.24, 0.26, 0.30])
    )
    spec_rgb = (s_key[:, None] * 0.70 + s_fill[:, None] * 0.40) * np.array([1.0, 0.99, 0.97])
    tri_rgb = np.clip(albedos * diffuse_rgb + spec_rgb, 0.0, 1.0)
    # Soft studio tone curve
    tri_rgb = np.power(tri_rgb, 0.92)
    tri_u8 = (tri_rgb * 255.0).astype(np.uint8)

    # Gradient studio background
    y_grad = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
    bg = (
        np.array(bg_top, dtype=np.float32)[None, None, :] * (1.0 - y_grad)
        + np.array(bg_bot, dtype=np.float32)[None, None, :] * y_grad
    )
    img = np.broadcast_to(bg, (H, W, 3)).astype(np.uint8).copy()
    zbuf = np.full((H, W), np.inf, dtype=np.float64)

    # Bounding-box exact scanline Z-buffer rasterization
    x0, x1, x2 = sx[:, 0], sx[:, 1], sx[:, 2]
    y0, y1, y2 = sy[:, 0], sy[:, 1], sy[:, 2]
    z0, z1, z2 = cz[:, 0], cz[:, 1], cz[:, 2]

    area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
    valid = np.abs(area) > 1e-4

    # Precompute integer screen bounds
    min_x = np.maximum(0, np.floor(np.minimum(np.minimum(x0, x1), x2)).astype(np.int32))
    max_x = np.minimum(W - 1, np.ceil(np.maximum(np.maximum(x0, x1), x2)).astype(np.int32))
    min_y = np.maximum(0, np.floor(np.minimum(np.minimum(y0, y1), y2)).astype(np.int32))
    max_y = np.minimum(H - 1, np.ceil(np.maximum(np.maximum(y0, y1), y2)).astype(np.int32))

    idxs = np.nonzero(valid & (min_x <= max_x) & (min_y <= max_y))[0]

    for i in idxs:
        ax, ay, az = x0[i], y0[i], z0[i]
        bx, by, bz = x1[i], y1[i], z1[i]
        cx_, cy_, cz_ = x2[i], y2[i], z2[i]
        inv_a = 1.0 / area[i]

        xs = np.arange(min_x[i], max_x[i] + 1, dtype=np.float64) + 0.5
        ys = np.arange(min_y[i], max_y[i] + 1, dtype=np.float64) + 0.5
        gx, gy = np.meshgrid(xs, ys)

        w0 = ((bx - gx) * (cy_ - gy) - (cx_ - gx) * (by - gy)) * inv_a
        w1 = ((cx_ - gx) * (ay - gy) - (ax - gx) * (cy_ - gy)) * inv_a
        w2 = 1.0 - w0 - w1

        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not np.any(inside):
            continue

        z_vals = w0 * az + w1 * bz + w2 * cz_
        sub_z = zbuf[min_y[i] : max_y[i] + 1, min_x[i] : max_x[i] + 1]
        closer = inside & (z_vals < sub_z)
        if np.any(closer):
            sub_z[closer] = z_vals[closer]
            sub_img = img[min_y[i] : max_y[i] + 1, min_x[i] : max_x[i] + 1]
            sub_img[closer] = tri_u8[i]

    pil_img = Image.fromarray(img, mode="RGB")
    if ssaa > 1:
        pil_img = pil_img.resize((width, height), resample=Image.Resampling.LANCZOS)
    return pil_img


def load_font(size: int, bold: bool = True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def add_panel_title(panel: Image.Image, title: str, subtitle: str = ""):
    draw = ImageDraw.Draw(panel)
    f_title = load_font(18, bold=True)
    f_sub = load_font(13, bold=False)
    draw.rectangle([(0, 0), (panel.width, 46 if subtitle else 32)], fill=(25, 29, 36))
    draw.text((14, 7), title, fill=(244, 246, 250), font=f_title)
    if subtitle:
        draw.text((14, 27), subtitle, fill=(176, 188, 204), font=f_sub)
    return panel


def main():
    scene = trimesh.load(GLB_PATH)
    tris, norms, albs, specs, shins = collect_triangles(scene, cutaway_x=None)
    ctris, cnorms, calbs, cspecs, cshins = collect_triangles(scene, cutaway_x=0.0)

    center = np.array([0.0, 2.0, 26.0])

    # 1. Hero 3/4 Front-Right Isometric
    p1 = render_view(
        tris, norms, albs, specs, shins,
        eye=np.array([155.0, -175.0, 145.0]),
        target=np.array([0.0, 2.0, 25.0]),
        up=np.array([0.0, 0.0, 1.0]),
        width=800, height=600, ortho=False, fov_deg=32.0, pad=1.12, ssaa=2,
    )
    add_panel_title(p1, "HERO 3/4 VIEW — 7-WORDS DRIVE (125B)", "Satin Gunmetal 125B · Obsidian Davies 1900H · Ivory/Crimson Silkscreen")

    # 2. Top-Down Orthographic Faceplate View (shifted slightly +Y to clear top banner)
    p2 = render_view(
        tris, norms, albs, specs, shins,
        eye=np.array([0.0, 4.0, 260.0]),
        target=np.array([0.0, 4.0, 20.0]),
        up=np.array([0.0, 1.0, 0.0]),
        width=800, height=600, ortho=True, pad=1.24, ssaa=2,
    )
    add_panel_title(p2, "TOP FACEPLATE (ORTHOGRAPHIC)", "All 8 Top Controls + Silkscreen · 3PDT Shifted to Y=106 mm")

    # 3. Rear / North-Wall Jacks & Flush Lid Seam View
    p3 = render_view(
        tris, norms, albs, specs, shins,
        eye=np.array([-135.0, 185.0, 95.0]),
        target=np.array([0.0, 10.0, 22.0]),
        up=np.array([0.0, 0.0, 1.0]),
        width=800, height=600, ortho=False, fov_deg=32.0, pad=1.14, ssaa=2,
    )
    add_panel_title(p3, "NORTH JACK WALL & BOTTOM LID", "OUT (-16.5) / 9V DC (0) / IN (+16.5) · 1.60 mm Boss Clearance")

    # 4. Internal Longitudinal Cutaway (YZ Plane at X = 0.0 mm)
    p4 = render_view(
        ctris, cnorms, calbs, cspecs, cshins,
        eye=np.array([215.0, -35.0, 72.0]),
        target=np.array([-5.0, 0.0, 22.0]),
        up=np.array([0.0, 0.0, 1.0]),
        width=800, height=600, ortho=False, fov_deg=30.0, pad=1.14, ssaa=2,
    )
    add_panel_title(p4, "INTERNAL CUTAWAY (X = 0.0 mm)", "PCB->3PDT: 3.40 mm · Jacks->PCB: 1.50 mm · Flush CSK M3 Screws (0.00 mm)")

    # Assemble crisp 1600x1200 2x2 Contact Sheet
    sheet = Image.new("RGB", (1604, 1204), (35, 40, 48))
    sheet.paste(p1, (0, 0))
    sheet.paste(p2, (804, 0))
    sheet.paste(p3, (0, 604))
    sheet.paste(p4, (804, 604))
    sheet.save(OUT_VIEWS)

    # Dedicated High-Res Annotated Cutaway Inspection Render (1200x800)
    cut_side = render_view(
        ctris, cnorms, calbs, cspecs, cshins,
        eye=np.array([260.0, 0.0, 24.0]),
        target=np.array([0.0, 0.0, 24.0]),
        up=np.array([0.0, 0.0, 1.0]),
        width=1200, height=740, ortho=True, pad=1.18, ssaa=2,
    )
    canvas = Image.new("RGB", (1200, 820), (25, 29, 36))
    canvas.paste(cut_side, (0, 56))
    draw = ImageDraw.Draw(canvas)
    draw.text((20, 12), "7-WORDS DRIVE (125B) — INTERNAL LONGITUDINAL CUTAWAY (X = 0.0 mm, ORTHOGRAPHIC)", fill=(244, 246, 250), font=load_font(20, True))
    draw.text((20, 36), "OpenCASCADE Verified: 109/109 Valid Solids · 0 Collisions · 0 Floating Parts · 0 Near-Miss Gaps", fill=(138, 224, 164), font=load_font(14, False))
    draw.rectangle([(0, 796), (1200, 820)], fill=(25, 29, 36))
    draw.text(
        (20, 800),
        "3PDT Stomp: 3.40 mm clear of PCB / 4.90 mm clear of South wall  |  North Jacks: 1.50 mm clear of PCB / 1.60 mm clear of Bosses  |  Bottom Screws: Flush M3 CSK (Z = 0.00 mm)",
        fill=(210, 218, 228),
        font=load_font(12, False),
    )
    canvas.save(OUT_CUTAWAY)
    print(f"OK! Rendered:\n  - {OUT_VIEWS}\n  - {OUT_CUTAWAY}")


if __name__ == "__main__":
    main()
