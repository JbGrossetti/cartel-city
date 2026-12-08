#!/usr/bin/env python3
"""
Cartel City — Apply Saved v7 Gritty Atmospheric Lighting, M4 Colorimetry & Overpaint
to ALL Game Character Artworks with Dominant Negative-Space Framing!
  1. Box Cover (1024x1024): Soaring tilted M4 crown monolith + 4-character gritty ensemble (E1)
  2. The Mayor (900x1050): Pulled-back v7 gritty D5 + ~40% soaring negative space + floating crown
  3. 1-Star Commissioner (900x1050): Pulled-back v7 gritty D4 + ~38% headroom + coastal beam
  4. The Godfather (900x1050): Pulled-back v7 gritty D6 + ~40% soaring negative space (zero fedora)
Plus syncs Objectives B_01..B_03, WebP web assets, and showcase sheet 23_final_game_characters_v7.png.
"""

import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, binary_dilation, binary_erosion

from overpaint_indie_art import (
    overpaint_image,
    apply_gritty_cinema_relighting,
    build_paper_texture,
    build_smoke_field,
    M4_CREAM,
)

ROOT = "/home/antigravity/cartel-city"
RAW_DIR = os.path.join(ROOT, "docs/brand-final/char-studies-nb2")
ENS_DIR = os.path.join(ROOT, "docs/brand-final/cover-ensemble-nb2")
V7_DIR = os.path.join(ROOT, "docs/brand-final/char-v7-gritty")
ART_RISO = os.path.join(ROOT, "assets/art_riso")
ART_OBJ = os.path.join(ROOT, "assets/art_objectives")
PUB_ART = os.path.join(ROOT, "public/art")
PUB_OBJ = os.path.join(ROOT, "public/art/objectives")


def extract_character_rgba(img_path, feather_sigma=1.1, bg_thresh=16.0):
    """Extract painted character from exact #F3EBDA cream paper with clean soft alpha."""
    arr = np.asarray(Image.open(img_path).convert("RGB"), dtype=np.float32)
    corners = np.concatenate([
        arr[:45, :45].reshape(-1, 3),
        arr[:45, -45:].reshape(-1, 3),
    ], axis=0)
    bg = np.median(corners, axis=0)
    dist = np.linalg.norm(arr - bg[None, None, :], axis=2)
    alpha = np.clip((dist - bg_thresh) / 20.0, 0.0, 1.0)
    solid = alpha > 0.30
    solid = binary_dilation(binary_erosion(solid, iterations=1), iterations=2)
    alpha = np.where(binary_dilation(solid, iterations=4), alpha, 0.0)
    alpha = gaussian_filter(alpha, sigma=feather_sigma)
    rgba = np.dstack([np.clip(arr, 0, 255).astype(np.uint8), np.clip(alpha * 255.0, 0, 255).astype(np.uint8)])
    return Image.fromarray(rgba, mode="RGBA")


def make_seamless_paper_canvas(W, H, seed=707):
    """Create exact #F3EBDA Travertine Cream canvas with subtle center paper tooth and 100% seamless #F3EBDA outer borders."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    paper = build_paper_texture(H, W, rng)
    border_fade = np.clip(
        np.minimum(
            np.minimum(xx / 42.0, (W - 1.0 - xx) / 42.0),
            np.minimum(yy / 42.0, (H - 1.0 - yy) / 42.0),
        ),
        0.0,
        1.0,
    )
    arr = np.broadcast_to(M4_CREAM[None, None, :], (H, W, 3)).copy()
    arr[:, :, 0] += paper * 2.4 * border_fade * 1.05
    arr[:, :, 1] += paper * 2.4 * border_fade * 0.98
    arr[:, :, 2] += paper * 2.4 * border_fade * 0.88
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")


def build_four_char_cover(e1_v7_path, out_path):
    """
    Composite the soaring tilted M4 Barragán crown monolith + 4-Character Gritty Atmospheric Ensemble (E1)
    on an exact seamless #F3EBDA 1024x1024 poster canvas with ~55-60% dominant soaring negative space!
    """
    crown_src = "/tmp/crown_only_ref.png"
    crown_im = Image.open(crown_src).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    c_arr = np.asarray(crown_im, dtype=np.float32)
    c_bg = np.median(c_arr[:60, :60].reshape(-1, 3), axis=0)
    dist_c = np.linalg.norm(c_arr - c_bg[None, None, :], axis=2)
    c_fg = dist_c > 24.0
    yy, xx = np.mgrid[0:1024, 0:1024]
    ghost_zone = (yy >= 720) & (yy <= 920) & (xx >= 380) & (xx <= 620) & (dist_c < 45.0)
    c_arr[ghost_zone] = c_bg
    c_fg[ghost_zone] = False

    # Deepen crown slightly to harmonize with gritty v7 atmospheric lighting!
    rng_c = np.random.default_rng(717)
    c_relit = apply_gritty_cinema_relighting(c_arr, c_fg, c_bg, rng_c, relight_strength=0.55, unify_paper=True, add_smoke=False)
    crown_above = c_fg & (yy < 916)
    crown_alpha = gaussian_filter(crown_above.astype(np.float32), sigma=0.8)
    crown_rgba = Image.fromarray(
        np.dstack([np.clip(c_relit, 0, 255).astype(np.uint8), np.clip(crown_alpha * 255.0, 0, 255).astype(np.uint8)]),
        mode="RGBA",
    )

    comp = make_seamless_paper_canvas(1024, 1024, seed=707)

    # Place the soaring tilted crown monolith rising grandly behind the 4-character ensemble
    cw, ch = int(1024 * 0.94), int(1024 * 0.94)
    crown_scaled = crown_rgba.resize((cw, ch), Image.LANCZOS)
    crown_x = 58
    crown_y = 934 - int(916 * 0.94)
    comp.alpha_composite(crown_scaled, (crown_x, crown_y))

    # Extract & feather the 4-character v7 gritty ensemble (E1) cleanly!
    # Trim out the faint dark corner smoke vignettes from the far outer left/right margins of E1
    raw_e1 = Image.open(e1_v7_path).convert("RGB")
    rw, rh = raw_e1.size
    e1_trim = raw_e1.crop((int(rw * 0.065), 0, int(rw * 0.945), rh))
    e1_trim_path = "/tmp/e1_v7_trimmed.png"
    e1_trim.save(e1_trim_path)
    ens_rgba = extract_character_rgba(e1_trim_path, feather_sigma=1.2, bg_thresh=26.0)
    bbox = ens_rgba.getbbox()
    ens_crop = ens_rgba.crop(bbox)

    # Fit cleanly across ~820px width (leaving generous breathing margins on left/right + ~56% open negative space above!)
    target_w = 820
    scale = target_w / ens_crop.width
    target_h = int(round(ens_crop.height * scale))
    if target_h > 495:
        target_h = 495
        scale = target_h / ens_crop.height
        target_w = int(round(ens_crop.width * scale))
    ens_resized = ens_crop.resize((target_w, target_h), Image.LANCZOS)

    # Soft organic atmospheric taper on outer 22px left/right edges so no hard border ever appears
    e_np = np.asarray(ens_resized, dtype=np.float32)
    eh, ew, _ = e_np.shape
    xx_e = np.arange(ew, dtype=np.float32)[None, :]
    lr_fade = np.clip(np.minimum(xx_e / 22.0, (ew - 1.0 - xx_e) / 22.0), 0.0, 1.0)
    e_np[:, :, 3] = np.clip(e_np[:, :, 3] * lr_fade, 0.0, 255.0)
    ens_feathered = Image.fromarray(e_np.astype(np.uint8), mode="RGBA")

    ens_x = (1024 - target_w) // 2
    ens_y = 934 - target_h

    # Subtle sunlit travertine atmospheric halo behind heads/shoulders so the 4 gritty silhouettes pop off the crown!
    ens_a = e_np[:, :, 3] / 255.0
    halo_a = gaussian_filter(ens_a, sigma=10.0) * 0.45
    halo_rgba = np.zeros((eh, ew, 4), dtype=np.uint8)
    halo_rgba[:, :, 0] = 243
    halo_rgba[:, :, 1] = 235
    halo_rgba[:, :, 2] = 218
    halo_rgba[:, :, 3] = np.clip(halo_a * 255.0, 0, 255).astype(np.uint8)
    comp.alpha_composite(Image.fromarray(halo_rgba, mode="RGBA"), (ens_x, ens_y))
    comp.alpha_composite(ens_feathered, (ens_x, ens_y))

    # Crisp dark Plaza-Slate architectural ground baseline anchoring ensemble & soaring crown
    draw = ImageDraw.Draw(comp)
    draw.rectangle([52, 932, 972, 941], fill=(14, 24, 34, 255))

    final_rgb = comp.convert("RGB")
    final_rgb = final_rgb.filter(ImageFilter.UnsharpMask(radius=1.0, percent=36, threshold=2))
    final_rgb.save(out_path, optimize=True)
    print(f"[COVER v7 4-CHAR SAVED] {out_path} ({final_rgb.size})")


def draw_textured_poly(canvas_rgba, pts, color_rgb, rng, stipple_strength=0.0):
    """Draw a crisp opaque risograph-textured polygon matching the exact screenprint ink look of the Cover monolith."""
    W, H = canvas_rgba.size
    mask_im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask_im).polygon(pts, fill=255)
    mask = np.asarray(mask_im, dtype=np.float32) / 255.0
    if not np.any(mask > 0.01):
        return

    # Subtle risograph ink tooth + optional rich emerald-teal overprint stipple (just like the Cover crown triangles!)
    grain = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=0.75)
    fine = rng.normal(0.0, 1.0, (H, W)).astype(np.float32)
    tooth = grain * 5.0 + fine * (9.5 if stipple_strength > 0 else 3.2)

    dst = np.asarray(canvas_rgba, dtype=np.float32)
    r, g, b = [float(c) for c in color_rgb]
    if stipple_strength > 0:
        # Organic mottled riso overprint depth (darker mottled speckles inside overlapping facets)
        mottle = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=2.2)
        tooth += mottle * 16.0 * stipple_strength

    a = mask[:, :, None]
    fill = np.stack([
        np.clip(r + tooth * 0.9, 0, 255),
        np.clip(g + tooth * 1.0, 0, 255),
        np.clip(b + tooth * 1.05, 0, 255),
    ], axis=2)
    dst[:, :, :3] = dst[:, :, :3] * (1.0 - a) + fill * a
    dst[:, :, 3] = np.clip(np.maximum(dst[:, :, 3], mask * 255.0), 0, 255)
    canvas_rgba.paste(Image.fromarray(dst.astype(np.uint8), mode="RGBA"))


def draw_cover_style_monolith(comp_rgba, role_kind, W, H, baseline_y):
    """
    Draw bespoke, interlocking multi-faceted risograph monoliths in the EXACT visual DNA of the Box Cover monolith:
      - Opaque Bougainvillea Pink (#E24E8C), Sunburst Marigold (#EE9B36), Deep Plaza Slate (#24434E),
        and mottled riso-overprint Coastal Teal (#135D69)
      - Stepped modernist setbacks, intersecting triangular overprints, and crisp #F3EBDA cream architectural slits!
    """
    rng = np.random.default_rng({"mayor": 551, "commissioner": 441, "godfather": 661}[role_kind])
    PINK = (228, 76, 140)
    MARIGOLD = (238, 156, 54)
    SLATE = (38, 67, 78)
    OVERPRINT_TEAL = (18, 94, 102)
    DEEP_TEAL = (16, 78, 88)
    OXBLOOD = (146, 32, 46)
    CREAM = (243, 235, 218)

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    if role_kind == "mayor":
        # Soaring tilted City Hall Crown-Tower rising cleanly behind & above the Mayor (exact Cover crown DNA!)
        # 1. Right leaning Sunburst Marigold architectural pillar
        draw_textured_poly(layer, [(520, baseline_y), (445, 420), (542, 438), (622, baseline_y)], MARIGOLD, rng)
        # 2. Left tall Bougainvillea Pink stepped tower
        draw_textured_poly(layer, [(275, baseline_y), (392, 265), (504, 294), (355, baseline_y)], PINK, rng)
        # 3. Inner left setback Bougainvillea slab
        draw_textured_poly(layer, [(232, baseline_y), (318, 430), (396, 448), (300, baseline_y)], PINK, rng)
        # 4. Left stepping Deep Plaza Slate buttress
        draw_textured_poly(layer, [(302, baseline_y), (382, 368), (446, 386), (344, baseline_y)], SLATE, rng)
        # 5. Central monumental Deep Plaza Slate monolith core
        draw_textured_poly(layer, [(320, baseline_y), (468, 286), (595, 324), (388, baseline_y)], SLATE, rng)
        # 6. Lower-right accent Pink buttress
        draw_textured_poly(layer, [(546, baseline_y), (484, 668), (542, 650), (604, baseline_y)], PINK, rng)
        # 7. Signature mottled riso-overprint Emerald/Coastal Teal intersecting facet!
        draw_textured_poly(layer, [(444, 468), (562, 444), (492, 594)], OVERPRINT_TEAL, rng, stipple_strength=1.0)
        # 8. Crisp cream architectural gap slit separating tower body from soaring 3-point faceted crown!
        draw_textured_poly(layer, [(380, 250), (618, 312), (612, 328), (374, 266)], CREAM, rng)
        # 9. Soaring 3-point faceted Cover-style Crown floating just above the cream architectural cut!
        #    Left Pink peak
        draw_textured_poly(layer, [(396, 252), (466, 86), (512, 282)], PINK, rng)
        #    Center Marigold peak
        draw_textured_poly(layer, [(484, 274), (562, 114), (602, 304)], MARIGOLD, rng)
        #    Right Marigold wing peak
        draw_textured_poly(layer, [(570, 296), (654, 152), (620, 310)], MARIGOLD, rng)
        #    Intersecting Slate & stippled Teal overprint triangles inside the crown!
        draw_textured_poly(layer, [(474, 272), (486, 146), (516, 282)], SLATE, rng)
        draw_textured_poly(layer, [(520, 284), (574, 186), (586, 300)], OVERPRINT_TEAL, rng, stipple_strength=1.0)
        draw_textured_poly(layer, [(574, 298), (602, 198), (616, 308)], SLATE, rng)

    elif role_kind == "commissioner":
        # Monumental, faceted M4 Shield-Chevron & Watchtower Monolith (exact Cover riso-monolith style!)
        # 1. Sweeping upper-left-to-right Deep Plaza Slate angular beam
        draw_textured_poly(layer, [(82, 156), (726, 344), (694, 434), (54, 248)], SLATE, rng)
        # 2. Intersecting Sunburst Marigold shard cutting through the upper chevron
        draw_textured_poly(layer, [(468, 254), (758, 340), (722, 444), (420, 354)], MARIGOLD, rng)
        # 3. Bold vertical-leaning Coastal Teal watchtower pillar rising behind the Commissioner
        draw_textured_poly(layer, [(276, baseline_y), (356, 244), (492, 276), (402, baseline_y)], OVERPRINT_TEAL, rng, stipple_strength=0.7)
        # 4. Lower returning Deep Plaza Slate chevron leg anchoring the diagonal geometry
        draw_textured_poly(layer, [(722, 356), (118, 622), (144, 710), (750, 442)], SLATE, rng)
        # 5. Vibrant Bougainvillea Pink architectural accent shard slicing the left flank
        draw_textured_poly(layer, [(146, 242), (344, 298), (308, 412), (118, 356)], PINK, rng)
        # 6. Lower-right Bougainvillea Pink structural counter-beam
        draw_textured_poly(layer, [(560, baseline_y), (612, 540), (682, 558), (636, baseline_y)], PINK, rng)
        # 7. Rich stippled Emerald-Teal overprint facet at the chevron apex intersection!
        draw_textured_poly(layer, [(462, 314), (620, 362), (518, 492)], DEEP_TEAL, rng, stipple_strength=1.0)
        draw_textured_poly(layer, [(262, 276), (346, 300), (314, 398)], OVERPRINT_TEAL, rng, stipple_strength=1.0)
        # 8. Signature crisp cream architectural gap slits slicing the monolith cleanly!
        draw_textured_poly(layer, [(444, 232), (464, 236), (398, 462), (378, 456)], CREAM, rng)
        draw_textured_poly(layer, [(520, 440), (748, 338), (754, 352), (526, 454)], CREAM, rng)

    elif role_kind == "godfather":
        # Soaring, stepped Syndicate Monolith & Tilted Crown-Spire (exact Cover monolith DNA with Oxblood power!)
        # 1. Right soaring Sunburst Marigold leaning obelisk
        draw_textured_poly(layer, [(532, baseline_y), (668, 226), (758, 256), (628, baseline_y)], MARIGOLD, rng)
        # 2. Central tall Bougainvillea Pink / Oxblood stepped monolith
        draw_textured_poly(layer, [(342, baseline_y), (534, 152), (662, 194), (442, baseline_y)], PINK, rng)
        # 3. Left stepped Oxblood Crimson power-slab
        draw_textured_poly(layer, [(268, baseline_y), (402, 396), (484, 422), (358, baseline_y)], OXBLOOD, rng)
        # 4. Dominant intersecting Deep Plaza Slate architectural shaft
        draw_textured_poly(layer, [(386, baseline_y), (586, 266), (702, 306), (486, baseline_y)], SLATE, rng)
        # 5. Lower-right stepped Pink architectural block
        draw_textured_poly(layer, [(606, baseline_y), (558, 634), (622, 616), (674, baseline_y)], PINK, rng)
        # 6. Mottled riso-overprint Emerald-Teal intersecting diamond & peak facets!
        draw_textured_poly(layer, [(518, 434), (642, 408), (566, 566)], OVERPRINT_TEAL, rng, stipple_strength=1.0)
        draw_textured_poly(layer, [(562, 162), (618, 92), (646, 190)], MARIGOLD, rng)
        draw_textured_poly(layer, [(546, 158), (588, 76), (602, 174)], PINK, rng)
        draw_textured_poly(layer, [(622, 182), (694, 118), (668, 196)], MARIGOLD, rng)
        draw_textured_poly(layer, [(582, 168), (598, 112), (614, 178)], SLATE, rng)
        draw_textured_poly(layer, [(618, 180), (654, 128), (660, 194)], OVERPRINT_TEAL, rng, stipple_strength=1.0)
        # 7. Crisp cream architectural gap slit separating the tilted spire cap from the monolith body!
        draw_textured_poly(layer, [(514, 152), (712, 214), (706, 230), (508, 168)], CREAM, rng)

    comp_rgba.alpha_composite(layer)


def compose_negative_space_role(v7_char_path, out_path, role_kind="mayor", char_height_frac=0.62):
    """
    Compose a 900x1050 (exact Role card art-window aspect ratio 0.857!) Role poster with:
      - Generous 36-40% soaring negative space ABOVE the character's head
      - Bespoke Cover-style multi-faceted risograph monolith behind each Role (zero plain flat bands!)
      - Crisp Plaza-Slate ground baseline matching the Box Cover
      - Seamless #F3EBDA outer borders so both Role cards & Objectives B_01..B_03 breathe!
    """
    W, H = 900, 1050
    baseline_y = H - 36
    comp = make_seamless_paper_canvas(W, H, seed={"mayor": 507, "commissioner": 407, "godfather": 607}[role_kind])

    # 1. Draw the Cover-style multi-faceted risograph monolith cleanly in the background!
    draw_cover_style_monolith(comp, role_kind, W, H, baseline_y)

    # 2. Extract & scale v7 gritty character cleanly
    char_rgba = extract_character_rgba(v7_char_path, feather_sigma=1.1, bg_thresh=17.0)
    bbox = char_rgba.getbbox()
    char_crop = char_rgba.crop(bbox)

    max_h = int(H * char_height_frac)
    max_w = int(W * 0.68)
    scale = min(max_h / char_crop.height, max_w / char_crop.width)
    nw = int(round(char_crop.width * scale))
    nh = int(round(char_crop.height * scale))
    char_resized = char_crop.resize((nw, nh), Image.LANCZOS)

    c_np = np.asarray(char_resized, dtype=np.float32)
    xx_c = np.arange(nw, dtype=np.float32)[None, :]
    yy_c = np.arange(nh, dtype=np.float32)[:, None]
    lower = np.clip((yy_c - nh * 0.42) / (nh * 0.16), 0.0, 1.0)
    lr = np.clip(np.minimum(xx_c / 22.0, (nw - 1.0 - xx_c) / 22.0), 0.0, 1.0)
    c_np[:, :, 3] = np.clip(c_np[:, :, 3] * (1.0 - lower * (1.0 - lr)), 0.0, 255.0)
    char_clean = Image.fromarray(c_np.astype(np.uint8), mode="RGBA")

    # Slight editorial horizontal offset so character & soaring monolith play off each other dynamically!
    x_offset = {"mayor": -36, "commissioner": 0, "godfather": -42}[role_kind]
    cx = (W - nw) // 2 + x_offset
    cy = baseline_y - nh

    # Soft warm sunlit travertine separation halo behind head/shoulders where character overlaps the monolith
    char_a = c_np[:, :, 3] / 255.0
    halo_a = gaussian_filter(char_a, sigma=10.0) * 0.45
    halo_rgba = np.zeros((nh, nw, 4), dtype=np.uint8)
    halo_rgba[:, :, 0] = 243
    halo_rgba[:, :, 1] = 235
    halo_rgba[:, :, 2] = 218
    halo_rgba[:, :, 3] = np.clip(halo_a * 255.0, 0, 255).astype(np.uint8)
    comp.alpha_composite(Image.fromarray(halo_rgba, mode="RGBA"), (cx, cy))
    comp.alpha_composite(char_clean, (cx, cy))

    # Crisp dark Plaza-Slate ground baseline matching the Box Cover!
    ImageDraw.Draw(comp).rectangle([46, baseline_y - 2, W - 46, baseline_y + 6], fill=(14, 24, 34, 255))

    comp.convert("RGB").save(out_path, optimize=True)
    print(f"[ROLE v7 COVER-MONOLITH SAVED] {out_path} ({W}x{H}, headroom={cy}px / {cy*100//H}%)")


def save_webp(png_path, webp_path, max_dim=1024, quality=88):
    os.makedirs(os.path.dirname(webp_path), exist_ok=True)
    im = Image.open(png_path).convert("RGB")
    im.thumbnail((max_dim, max_dim), Image.LANCZOS)
    im.save(webp_path, "WEBP", quality=quality, method=6)


def build_v7_showcase():
    bold_font = os.path.join(ROOT, "assets/fonts/Anton-Regular.ttf")
    sans_bold = os.path.join(ROOT, "assets/fonts/SpaceGrotesk-Bold.ttf")
    sans_reg = os.path.join(ROOT, "assets/fonts/SpaceGrotesk-Regular.ttf")
    if not os.path.exists(bold_font):
        bold_font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if not os.path.exists(sans_bold):
        sans_bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if not os.path.exists(sans_reg):
        sans_reg = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

    f_header = ImageFont.truetype(bold_font, 41)
    f_subhdr = ImageFont.truetype(sans_reg, 22)
    f_badge_sm = ImageFont.truetype(bold_font, 22)
    f_title = ImageFont.truetype(sans_bold, 21)
    f_sub = ImageFont.truetype(sans_reg, 17)

    BG = (243, 235, 218)
    SLATE = (34, 54, 64)
    PINK = (226, 82, 143)
    MARIGOLD = (233, 166, 59)
    TEAL = (24, 98, 118)
    INK = (14, 21, 28)

    game_items = [
        ("COVER", "BOX COVER · 4-CHAR ENSEMBLE", "4 gritty characters + soaring M4 crown · ~58% sky", os.path.join(ART_RISO, "riso_cover_art.png")),
        ("MAYOR", "THE MAYOR · COVER-STYLE MONOLITH", "Gritty noir chiaroscuro · Faceted crown tower", os.path.join(ART_RISO, "riso_role_mayor.png")),
        ("COMM", "1-STAR COMMISSIONER · MONOLITH", "Dark atmospheric lighting · 1 star · Faceted chevron", os.path.join(ART_RISO, "riso_role_commissioner.png")),
        ("BOSS", "THE GODFATHER · SYNDICATE OBELISK", "Gritty chiaroscuro · Zero fedora · Faceted spire", os.path.join(ART_RISO, "riso_role_godfather.png")),
    ]
    cw4, ch4, cap4 = 640, 748, 100
    pad_x, pad_y, header_h, footer_h = 44, 44, 136, 54
    w4 = pad_x * 5 + cw4 * 4
    h4 = header_h + pad_y * 2 + ch4 + cap4 + footer_h
    c23 = Image.new("RGB", (w4, h4), BG)
    d23 = ImageDraw.Draw(c23)
    d23.rectangle([0, 0, w4, 12], fill=PINK)
    d23.text((pad_x, 34), "CARTEL CITY — v7 GRITTY ATMOSPHERIC LIGHTING, 4-CHAR COVER & DOMINANT NEGATIVE SPACE", font=f_header, fill=SLATE)
    d23.text((pad_x, 96), "Darker Noir Chiaroscuro · Blazing Rim Light · Atmospheric Smoke · Pulled-Back Card Framing · Saved Pipeline v7", font=f_subhdr, fill=TEAL)

    for idx, (code, title, sub, pth) in enumerate(game_items):
        x = pad_x + idx * (cw4 + pad_x)
        y = header_h + pad_y
        im = Image.open(pth).convert("RGB")
        d23.rectangle([x + 6, y + 6, x + cw4 + 6, y + ch4 + cap4 + 6], fill=(212, 202, 184))
        d23.rectangle([x - 2, y - 2, x + cw4 + 2, y + ch4 + cap4 + 2], fill=SLATE)
        frame = Image.new("RGB", (cw4, ch4), BG)
        im_fit = im.copy()
        im_fit.thumbnail((cw4, ch4), Image.LANCZOS)
        frame.paste(im_fit, ((cw4 - im_fit.width) // 2, (ch4 - im_fit.height) // 2))
        c23.paste(frame, (x, y))
        cy = y + ch4
        d23.rectangle([x, cy, x + cw4, cy + cap4], fill=SLATE)
        d23.rectangle([x + 14, cy + 18, x + 100, cy + 80], fill=MARIGOLD)
        bb = d23.textbbox((0, 0), code, font=f_badge_sm)
        d23.text((x + 14 + (86 - (bb[2]-bb[0])) // 2, cy + 18 + (62 - (bb[3]-bb[1])) // 2 - 3), code, font=f_badge_sm, fill=INK)
        d23.text((x + 114, cy + 20), title, font=f_title, fill=(246, 240, 228))
        d23.text((x + 114, cy + 56), sub, font=f_sub, fill=(208, 220, 222))

    d23.text((pad_x, h4 - 38), "Saved Pipeline v7: scripts/overpaint_indie_art.py + scripts/apply_game_character_art.py · Skill: cartel-city-art-pipeline", font=f_sub, fill=SLATE)
    out_23 = os.path.join(ROOT, "docs/brand-final/23_final_game_characters_v7.png")
    c23.save(out_23, optimize=True)
    print("Saved", out_23)


def main():
    os.makedirs(V7_DIR, exist_ok=True)

    # 1. Run v7 Gritty Atmospheric Relighting + Overpaint on the 4-char cover ensemble (E1) + 3 Roles (D5, D4, D6)
    e1_v7 = os.path.join(V7_DIR, "E1_ensemble_v7.png")
    d5_v7 = os.path.join(V7_DIR, "D5_mayor_v7.png")
    d4_v7 = os.path.join(V7_DIR, "D4_commissioner_v7.png")
    d6_v7 = os.path.join(V7_DIR, "D6_godfather_v7.png")

    overpaint_image(os.path.join(ENS_DIR, "E1_four_character_ensemble.png"), e1_v7, seed=107, head_frac=0.44, relight_strength=1.05, backdrop_swipes=3, add_smoke=True)
    overpaint_image(os.path.join(RAW_DIR, "D5_mayor_velvet_menace.png"), d5_v7, seed=507, head_frac=0.34, relight_strength=1.12, backdrop_swipes=3, add_smoke=True)
    overpaint_image(os.path.join(RAW_DIR, "D4_commissioner_one_star.png"), d4_v7, seed=407, head_frac=0.36, relight_strength=1.12, backdrop_swipes=3, add_smoke=True)
    overpaint_image(os.path.join(RAW_DIR, "D6_godfather_modern_power.png"), d6_v7, seed=607, head_frac=0.50, relight_strength=1.12, backdrop_swipes=3, add_smoke=True)

    # 2. Compose final game character artworks with DOMINANT NEGATIVE SPACE!
    cover_png = os.path.join(ART_RISO, "riso_cover_art.png")
    mayor_png = os.path.join(ART_RISO, "riso_role_mayor.png")
    comm_png = os.path.join(ART_RISO, "riso_role_commissioner.png")
    godf_png = os.path.join(ART_RISO, "riso_role_godfather.png")

    build_four_char_cover(e1_v7, cover_png)
    compose_negative_space_role(d5_v7, mayor_png, role_kind="mayor", char_height_frac=0.61)
    compose_negative_space_role(d4_v7, comm_png, role_kind="commissioner", char_height_frac=0.64)
    compose_negative_space_role(d6_v7, godf_png, role_kind="godfather", char_height_frac=0.62)

    # 3. Sync Role art -> Objectives B_01..B_03 & WebP web app assets
    for src, obj_name in [(mayor_png, "obj_B_01"), (comm_png, "obj_B_02"), (godf_png, "obj_B_03")]:
        dst_png = os.path.join(ART_OBJ, f"{obj_name}.png")
        Image.open(src).convert("RGB").save(dst_png, optimize=True)
        save_webp(dst_png, os.path.join(PUB_ART, f"{obj_name}.webp"), max_dim=900)
        save_webp(dst_png, os.path.join(PUB_OBJ, f"{obj_name}.webp"), max_dim=900)

    save_webp(cover_png, os.path.join(PUB_ART, "riso_cover_art.webp"), max_dim=1024)
    save_webp(mayor_png, os.path.join(PUB_ART, "riso_role_mayor.webp"), max_dim=900)
    save_webp(comm_png, os.path.join(PUB_ART, "riso_role_commissioner.webp"), max_dim=900)
    save_webp(godf_png, os.path.join(PUB_ART, "riso_role_godfather.webp"), max_dim=900)

    # 4. Build v7 showcase sheet
    build_v7_showcase()
    print("ALL v7 GRITTY ATMOSPHERIC GAME CHARACTERS + NEGATIVE-SPACE FRAMING COMPLETE!")


if __name__ == "__main__":
    main()
