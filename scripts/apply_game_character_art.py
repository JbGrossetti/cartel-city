#!/usr/bin/env python3
"""
Cartel City — Apply Saved v6 Lighting, Colorimetry & Mixed-Media Overpaint to ALL Game Character Artworks
Generates & updates:
  1. assets/art_riso/riso_cover_art.png          (+ public/art/riso_cover_art.webp)
  2. assets/art_riso/riso_role_mayor.png         (+ obj_B_01.png + public/art/*.webp)
  3. assets/art_riso/riso_role_commissioner.png  (+ obj_B_02.png + public/art/*.webp)
  4. assets/art_riso/riso_role_godfather.png     (+ obj_B_03.png + public/art/*.webp)
Plus comparison showcase sheets:
  - docs/brand-final/21_relight_color_overpaint_d1_d6.png
  - docs/brand-final/22_final_game_characters_v6.png
"""

import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, binary_dilation, binary_erosion

from overpaint_indie_art import (
    overpaint_image,
    apply_cinema_relighting_and_colorimetry,
    build_paper_texture,
    M4_CREAM,
    M4_MARIGOLD,
    M4_PINK,
    M4_TEAL,
    M4_SLATE,
)

ROOT = "/home/antigravity/cartel-city"
RAW_DIR = os.path.join(ROOT, "docs/brand-final/char-studies-nb2")
OV_DIR = os.path.join(ROOT, "docs/brand-final/char-studies-nb2-overpainted")
ART_RISO = os.path.join(ROOT, "assets/art_riso")
ART_OBJ = os.path.join(ROOT, "assets/art_objectives")
PUB_ART = os.path.join(ROOT, "public/art")
PUB_OBJ = os.path.join(ROOT, "public/art/objectives")


def extract_character_rgba(img_path, feather_sigma=1.2):
    """Extract painted character from warm travertine cream paper with clean soft alpha."""
    arr = np.asarray(Image.open(img_path).convert("RGB"), dtype=np.float32)
    corners = np.concatenate([
        arr[:45, :45].reshape(-1, 3),
        arr[:45, -45:].reshape(-1, 3),
    ], axis=0)
    bg = np.median(corners, axis=0)
    dist = np.linalg.norm(arr - bg[None, None, :], axis=2)
    # Smooth alpha ramp: pure background (<18) -> 0, painted character/brushwork (>32) -> 1
    alpha = np.clip((dist - 16.0) / 18.0, 0.0, 1.0)
    # Remove tiny isolated paper grain specks in the upper pure negative space
    solid = alpha > 0.35
    solid = binary_dilation(binary_erosion(solid, iterations=1), iterations=2)
    alpha = np.where(binary_dilation(solid, iterations=3), alpha, 0.0)
    alpha = gaussian_filter(alpha, sigma=feather_sigma)
    rgba = np.dstack([np.clip(arr, 0, 255).astype(np.uint8), np.clip(alpha * 255.0, 0, 255).astype(np.uint8)])
    return Image.fromarray(rgba, mode="RGBA")


def build_unified_box_cover(d1_overpainted_path, out_path):
    """
    Composite the iconic soaring tilted M4 Barragán crown monolith + v6 relit/overpainted D1 duo
    into a unified 1024x1024 cinema-poster cover with dominant warm sunlit cream negative space!
    """
    crown_src = "/tmp/crown_only_ref.png"
    if not os.path.exists(crown_src):
        raise FileNotFoundError("Missing /tmp/crown_only_ref.png")

    crown_im = Image.open(crown_src).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    c_arr = np.asarray(crown_im, dtype=np.float32)

    # 1. Sample crown paper color and erase the faint old bottom-triangle ghost outlines completely
    c_bg = np.median(c_arr[:60, :60].reshape(-1, 3), axis=0)
    # Any near-paper pixel inside the bottom middle triangle (x=370..620, y=730..920) -> pure cream!
    dist_c = np.linalg.norm(c_arr - c_bg[None, None, :], axis=2)
    c_fg = dist_c > 24.0
    # Clean faint white ghost pixels inside bottom center arch
    yy, xx = np.mgrid[0:1024, 0:1024]
    ghost_zone = (yy >= 720) & (yy <= 920) & (xx >= 380) & (xx <= 620) & (dist_c < 45.0)
    c_arr[ghost_zone] = c_bg
    c_fg[ghost_zone] = False

    # Harmonize crown paper to exact M4 Warm Travertine Cream (#F3EBDA) + golden-hour radiance
    c_relit = apply_cinema_relighting_and_colorimetry(c_arr, c_fg, c_bg, relight_strength=0.72, unify_paper=True)

    # Create clean 1024x1024 sunlit M4 paper canvas matching the relit crown
    base_canvas = Image.fromarray(np.clip(c_relit, 0, 255).astype(np.uint8), mode="RGB")

    # 2. Shift the soaring crown monolith slightly right (+58px) to give the cover dynamic editorial balance
    #    while preserving the clean full-width ground baseline!
    # Extract crown pixels (above the black ground line at y ~ 920)
    crown_above = c_fg & (yy < 916)
    crown_alpha = gaussian_filter(crown_above.astype(np.float32), sigma=0.8)
    crown_rgba = Image.fromarray(
        np.dstack([np.clip(c_relit, 0, 255).astype(np.uint8), np.clip(crown_alpha * 255.0, 0, 255).astype(np.uint8)]),
        mode="RGBA",
    )

    # Fresh pure sunlit travertine paper canvas with matching golden-hour radial luminance
    ny_c = (yy / 1024.0 - 0.24) / 0.85
    nx_c = (xx / 1024.0 - 0.34) / 0.85
    rad = np.hypot(nx_c, ny_c)
    paper_bg = M4_CREAM[None, None, :] + np.stack([
        (1.0 - rad) * 8.0 - rad * 5.0,
        (1.0 - rad) * 5.5 - rad * 6.0,
        (1.0 - rad) * 0.5 - rad * 7.5,
    ], axis=2)
    # Add tactile 300gsm paper tooth to background
    rng = np.random.default_rng(777)
    paper = build_paper_texture(1024, 1024, rng)
    paper_bg[:, :, 0] += paper * 2.8 * 1.06
    paper_bg[:, :, 1] += paper * 2.8 * 0.98
    paper_bg[:, :, 2] += paper * 2.8 * 0.86

    comp = Image.fromarray(np.clip(paper_bg, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    # Place the soaring crown monolith slightly right-of-center for monumental cinematic composition
    # Scale slightly (94%) so generous sunlit sky breathes above the crown tips!
    cw, ch = int(1024 * 0.96), int(1024 * 0.96)
    crown_scaled = crown_rgba.resize((cw, ch), Image.LANCZOS)
    # Align crown bottom with ground baseline y = 932
    crown_x = 92
    crown_y = 932 - int(916 * 0.96)
    comp.alpha_composite(crown_scaled, (crown_x, crown_y))

    # 3. Composite our v6 Relit + Overpainted D1 Duo boldly in the lower-left/center foreground!
    #    Apply an organic jagged dry-brush taper on the left & right vertical borders of D1
    #    so ZERO straight crop edge appears anywhere on the cover!
    duo_rgba = extract_character_rgba(d1_overpainted_path, feather_sigma=1.1)
    bbox = duo_rgba.getbbox()
    duo_crop = duo_rgba.crop(bbox)
    target_h = 548
    scale = target_h / duo_crop.height
    target_w = int(round(duo_crop.width * scale))
    duo_resized = duo_crop.resize((target_w, target_h), Image.LANCZOS)

    # Organic painterly dry-brush mask on left/right edges of duo_resized (no hard vertical rectangle!)
    d_np = np.asarray(duo_resized, dtype=np.float32)
    dh, dw, _ = d_np.shape
    rng_edge = np.random.default_rng(808)
    edge_noise = gaussian_filter(rng_edge.random((dh, dw)).astype(np.float32), sigma=(4.5, 1.8))
    xx_d = np.arange(dw, dtype=np.float32)[None, :]
    # Taper outer 52px on left & right with organic bristle-like wavy edge
    left_ramp = np.clip((xx_d - 6.0 + (edge_noise - 0.5) * 34.0) / 42.0, 0.0, 1.0)
    right_ramp = np.clip(((dw - 1.0 - xx_d) - 6.0 + (edge_noise - 0.5) * 34.0) / 42.0, 0.0, 1.0)
    # Keep upper heads/shoulders 100% intact (only taper lower jacket edges where original canvas clipped)
    yy_d = np.arange(dh, dtype=np.float32)[:, None]
    lower_only = np.clip((yy_d - dh * 0.30) / (dh * 0.14), 0.0, 1.0)
    edge_fade = 1.0 - lower_only * (1.0 - left_ramp * right_ramp)
    d_np[:, :, 3] = np.clip(d_np[:, :, 3] * edge_fade, 0.0, 255.0)
    duo_feathered = Image.fromarray(d_np.astype(np.uint8), mode="RGBA")

    duo_x = 96
    duo_y = 934 - target_h

    # Soft sunlit travertine paper rim separation where duo overlaps the crown base
    duo_alpha_np = d_np[:, :, 3] / 255.0
    halo_a = gaussian_filter(duo_alpha_np, sigma=9.0) * 0.44
    halo_rgb = np.zeros((dh, dw, 4), dtype=np.uint8)
    halo_rgb[:, :, 0] = 246
    halo_rgb[:, :, 1] = 238
    halo_rgb[:, :, 2] = 222
    halo_rgb[:, :, 3] = np.clip(halo_a * 255.0, 0, 255).astype(np.uint8)
    comp.alpha_composite(Image.fromarray(halo_rgb, mode="RGBA"), (duo_x, duo_y))
    comp.alpha_composite(duo_feathered, (duo_x, duo_y))

    # 4. Crisp architectural Plaza-Slate ground baseline across the bottom
    draw = ImageDraw.Draw(comp)
    draw.rectangle([48, 932, 976, 940], fill=(24, 38, 46, 255))

    final_rgb = comp.convert("RGB")
    final_rgb = final_rgb.filter(ImageFilter.UnsharpMask(radius=1.0, percent=35, threshold=2))
    final_rgb.save(out_path, optimize=True)
    print(f"[COVER SAVED] {out_path} ({final_rgb.size})")


def build_role_mayor(d5_overpainted_path, out_path):
    """Add the iconic subtle M4 Sunburst Marigold crown emblem floating cleanly above the Mayor's hair."""
    im = Image.open(d5_overpainted_path).convert("RGBA")
    W, H = im.size
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Airy placement cleanly above her hair in the sunlit upper negative space
    cx = int(W * 0.49)
    cy = int(H * 0.088)
    cw = 98
    ch = 54
    pts = [
        (cx - cw // 2, cy + ch // 2),
        (cx - cw // 2 - 10, cy - ch // 2 + 10),
        (cx - cw // 5, cy + 4),
        (cx, cy - ch // 2 - 4),
        (cx + cw // 5, cy + 4),
        (cx + cw // 2 + 10, cy - ch // 2 + 10),
        (cx + cw // 2, cy + ch // 2),
    ]
    pts_sh = [(x + 4, y + 4) for x, y in pts]
    draw.polygon(pts_sh, fill=(226, 82, 143, 125))
    draw.polygon(pts, fill=(236, 168, 56, 240))

    # Add subtle paper tooth onto the crown so it sits natively on the 300gsm paper
    ov_np = np.asarray(overlay, dtype=np.float32)
    rng = np.random.default_rng(515)
    p = build_paper_texture(H, W, rng)
    mask = ov_np[:, :, 3] > 20
    ov_np[:, :, 0] = np.clip(ov_np[:, :, 0] + np.where(mask, p * 6.0, 0), 0, 255)
    ov_np[:, :, 1] = np.clip(ov_np[:, :, 1] + np.where(mask, p * 5.0, 0), 0, 255)
    ov_np[:, :, 2] = np.clip(ov_np[:, :, 2] + np.where(mask, p * 4.0, 0), 0, 255)

    im.alpha_composite(Image.fromarray(ov_np.astype(np.uint8), mode="RGBA"))
    im.convert("RGB").save(out_path, optimize=True)
    print(f"[ROLE MAYOR SAVED] {out_path}")


def build_role_commissioner(d4_overpainted_path, out_path):
    """Place a subtle iconic M4 Coastal-Teal geometric diagonal beam behind the v6 painted 1-Star Commissioner."""
    im = Image.open(d4_overpainted_path).convert("RGB")
    W, H = im.size
    char_rgba = extract_character_rgba(d4_overpainted_path, feather_sigma=1.0)

    # Start from the unified golden-hour travertine cream paper of the image
    arr = np.asarray(im, dtype=np.float32)
    bg_layer = im.copy().convert("RGBA")

    # Paint a subtle, graphic M4 Coastal Bay Teal translucent spotlight chevron behind the Commissioner
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    # Crisp angular coastal-teal beam sweeping from upper-left to mid-right (pure M4 poster geometry)
    bd.polygon([
        (0, int(H * 0.05)),
        (int(W * 0.92), int(H * 0.28)),
        (int(W * 0.92), int(H * 0.44)),
        (0, int(H * 0.22)),
    ], fill=(27, 106, 125, 165))
    bd.polygon([
        (int(W * 0.92), int(H * 0.28)),
        (0, int(H * 0.56)),
        (0, int(H * 0.67)),
        (int(W * 0.92), int(H * 0.44)),
    ], fill=(43, 94, 112, 115))

    # Add paper grain to beam
    b_np = np.asarray(beam, dtype=np.float32)
    rng = np.random.default_rng(414)
    p = build_paper_texture(H, W, rng)
    bm = b_np[:, :, 3] > 10
    for c in range(3):
        b_np[:, :, c] = np.clip(b_np[:, :, c] + np.where(bm, p * 5.5, 0), 0, 255)

    # Composite beam ONLY on background (behind the extracted painted Commissioner!)
    bg_layer.alpha_composite(Image.fromarray(b_np.astype(np.uint8), mode="RGBA"))
    bg_layer.alpha_composite(char_rgba)
    bg_layer.convert("RGB").save(out_path, optimize=True)
    print(f"[ROLE COMMISSIONER SAVED] {out_path}")


def build_role_godfather(d6_overpainted_path, out_path):
    """Save the v6 relit + overpainted Modern Godfather cleanly (his bold Bougainvillea/Marigold halo already sings!)."""
    im = Image.open(d6_overpainted_path).convert("RGB")
    im.save(out_path, optimize=True)
    print(f"[ROLE GODFATHER SAVED] {out_path}")


def save_webp(png_path, webp_path, max_dim=1024, quality=88):
    os.makedirs(os.path.dirname(webp_path), exist_ok=True)
    im = Image.open(png_path).convert("RGB")
    im.thumbnail((max_dim, max_dim), Image.LANCZOS)
    im.save(webp_path, "WEBP", quality=quality, method=6)


def build_galleries():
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
    f_badge = ImageFont.truetype(bold_font, 30)
    f_title = ImageFont.truetype(sans_bold, 21)
    f_sub = ImageFont.truetype(sans_reg, 17)

    BG = (243, 235, 218)
    SLATE = (43, 64, 73)
    PINK = (226, 82, 143)
    MARIGOLD = (233, 166, 59)
    TEAL = (27, 106, 125)
    INK = (24, 34, 42)

    # 1. Gallery 21: Relit + Color-Graded + Overpainted D1-D6
    items_21 = [
        ("D1", "LOW-ANGLE DUO · v6 RELIT + PAINTED", "Golden-hour key + rim light · Velvety coastal shadows · M4 grade", "D1_low_angle_duo_swagger.png"),
        ("D2", "STREET KINGPIN · v6 RELIT + PAINTED", "Sunlit amber rim · Painted skin planes · Unified travertine paper", "D2_sunlit_street_kingpin.png"),
        ("D3", "GRAPHIC BLOCK · v6 RELIT + PAINTED", "35mm warm halation · Sculptural brow gouache · Coastal teal pull", "D3_graphic_block_shades.png"),
        ("D4", "1-STAR COMMISSIONER · v6 RELIT", "Chiaroscuro golden key · 1 gold star · Cool shadow bounce", "D4_commissioner_one_star.png"),
        ("D5", "VELVET MAYOR · v6 RELIT + PAINTED", "Bougainvillea & marigold boost · Painted cheek & jaw planes", "D5_mayor_velvet_menace.png"),
        ("D6", "MODERN GODFATHER · v6 RELIT", "Cinema S-curve · Lifted slate blacks · Expressive brushwork", "D6_godfather_modern_power.png"),
    ]
    card_w, card_h, cap_h = 720, 960, 100
    pad_x, pad_y, header_h, footer_h = 44, 44, 136, 54
    total_w = pad_x * 4 + card_w * 3
    total_h = header_h + pad_y * 3 + (card_h + cap_h) * 2 + footer_h
    c21 = Image.new("RGB", (total_w, total_h), BG)
    d21 = ImageDraw.Draw(c21)
    d21.rectangle([0, 0, total_w, 12], fill=PINK)
    d21.text((pad_x, 34), "CARTEL CITY — v6 CINEMA LIGHTING, M4 COLORIMETRY & OVERPAINT (D1–D6)", font=f_header, fill=SLATE)
    d21.text((pad_x, 96), "2.5D Golden-Hour Relighting · Velvety Coastal-Slate Shadows · M4 Hue Cohesion · 35mm Halation · Painted Facial Planes ($0.00)", font=f_subhdr, fill=TEAL)

    for idx, (code, title, sub, fname) in enumerate(items_21):
        col, row = idx % 3, idx // 3
        x = pad_x + col * (card_w + pad_x)
        y = header_h + pad_y + row * (card_h + cap_h + pad_y)
        im = Image.open(os.path.join(OV_DIR, fname)).convert("RGB")
        d21.rectangle([x + 6, y + 6, x + card_w + 6, y + card_h + cap_h + 6], fill=(214, 203, 184))
        d21.rectangle([x - 2, y - 2, x + card_w + 2, y + card_h + cap_h + 2], fill=SLATE)
        scale = max(card_w / im.width, card_h / im.height)
        im_r = im.resize((int(round(im.width * scale)), int(round(im.height * scale))), Image.LANCZOS)
        left, top = (im_r.width - card_w) // 2, (im_r.height - card_h) // 2
        c21.paste(im_r.crop((left, top, left + card_w, top + card_h)), (x, y))
        cy = y + card_h
        d21.rectangle([x, cy, x + card_w, cy + cap_h], fill=SLATE)
        d21.rectangle([x + 16, cy + 18, x + 88, cy + 80], fill=MARIGOLD)
        bb = d21.textbbox((0, 0), code, font=f_badge)
        d21.text((x + 16 + (72 - (bb[2]-bb[0])) // 2, cy + 18 + (62 - (bb[3]-bb[1])) // 2 - 4), code, font=f_badge, fill=INK)
        d21.text((x + 104, cy + 20), title, font=f_title, fill=(246, 240, 228))
        d21.text((x + 104, cy + 56), sub, font=f_sub, fill=(208, 220, 222))

    d21.text((pad_x, total_h - 38), "Saved Pipeline: scripts/overpaint_indie_art.py (v6) · Skill: cartel-city-art-pipeline · $0.00 added API cost", font=f_sub, fill=SLATE)
    out_21 = os.path.join(ROOT, "docs/brand-final/21_relight_color_overpaint_d1_d6.png")
    c21.save(out_21, optimize=True)
    print("Saved", out_21)

    # 2. Gallery 22: ALL 4 Final Game Character Artworks (Cover + 3 City Hall Roles)
    game_items = [
        ("COVER", "BOX COVER · SOARING CROWN + DUO", "Iconic tilted M4 crown + relit painted D1 duo", os.path.join(ART_RISO, "riso_cover_art.png")),
        ("MAYOR", "THE MAYOR · ROLE & OBJ B_01", "Relit painted D5 + floating marigold crown", os.path.join(ART_RISO, "riso_role_mayor.png")),
        ("COMM", "1-STAR COMMISSIONER · ROLE & B_02", "Relit painted D4 + 1 star + coastal beam", os.path.join(ART_RISO, "riso_role_commissioner.png")),
        ("BOSS", "THE GODFATHER · ROLE & OBJ B_03", "Relit painted D6 · Zero fedora · Dry-brush halo", os.path.join(ART_RISO, "riso_role_godfather.png")),
    ]
    cw4, ch4, cap4 = 640, 820, 100
    w4 = pad_x * 5 + cw4 * 4
    h4 = header_h + pad_y * 2 + ch4 + cap4 + footer_h
    c22 = Image.new("RGB", (w4, h4), BG)
    d22 = ImageDraw.Draw(c22)
    d22.rectangle([0, 0, w4, 12], fill=PINK)
    d22.text((pad_x, 34), "CARTEL CITY — ALL GAME CHARACTER ILLUSTRATIONS (v6 SAVED PIPELINE APPLIED)", font=f_header, fill=SLATE)
    d22.text((pad_x, 96), "Unified Golden-Hour Cinema Lighting · M4 Luis Barragán Colorimetry · Hand-Overpainted Facial Planes & Gouache · Live Across Print Kit & Web App", font=f_subhdr, fill=TEAL)

    f_badge_sm = ImageFont.truetype(bold_font, 22)
    for idx, (code, title, sub, pth) in enumerate(game_items):
        x = pad_x + idx * (cw4 + pad_x)
        y = header_h + pad_y
        im = Image.open(pth).convert("RGB")
        d22.rectangle([x + 6, y + 6, x + cw4 + 6, y + ch4 + cap4 + 6], fill=(214, 203, 184))
        d22.rectangle([x - 2, y - 2, x + cw4 + 2, y + ch4 + cap4 + 2], fill=SLATE)
        # Fit cleanly inside frame on unified cream (contain for square cover, cover for 3:4 roles)
        frame = Image.new("RGB", (cw4, ch4), BG)
        if abs(im.width - im.height) < 40:
            im_fit = im.copy()
            im_fit.thumbnail((cw4, ch4), Image.LANCZOS)
            frame.paste(im_fit, ((cw4 - im_fit.width) // 2, (ch4 - im_fit.height) // 2))
        else:
            scale = max(cw4 / im.width, ch4 / im.height)
            im_r = im.resize((int(round(im.width * scale)), int(round(im.height * scale))), Image.LANCZOS)
            left, top = (im_r.width - cw4) // 2, (im_r.height - ch4) // 2
            frame.paste(im_r.crop((left, top, left + cw4, top + ch4)), (0, 0))
        c22.paste(frame, (x, y))
        cy = y + ch4
        d22.rectangle([x, cy, x + cw4, cy + cap4], fill=SLATE)
        d22.rectangle([x + 14, cy + 18, x + 98, cy + 80], fill=MARIGOLD)
        bb = d22.textbbox((0, 0), code, font=f_badge_sm)
        d22.text((x + 14 + (84 - (bb[2]-bb[0])) // 2, cy + 18 + (62 - (bb[3]-bb[1])) // 2 - 3), code, font=f_badge_sm, fill=INK)
        d22.text((x + 112, cy + 20), title, font=f_title, fill=(246, 240, 228))
        d22.text((x + 112, cy + 56), sub, font=f_sub, fill=(208, 220, 222))

    d22.text((pad_x, h4 - 38), "Applied to: riso_cover_art · riso_role_mayor / obj_B_01 · riso_role_commissioner / obj_B_02 · riso_role_godfather / obj_B_03", font=f_sub, fill=SLATE)
    out_22 = os.path.join(ROOT, "docs/brand-final/22_final_game_characters_v6.png")
    c22.save(out_22, optimize=True)
    print("Saved", out_22)


def main():
    # Step 1: Run v6 relighting + colorimetry + overpainting across all D1-D6
    os.makedirs(OV_DIR, exist_ok=True)
    batch = [
        ("D1_low_angle_duo_swagger.png", 106, 0.46),
        ("D2_sunlit_street_kingpin.png", 206, 0.30),
        ("D3_graphic_block_shades.png", 306, 0.64),
        ("D4_commissioner_one_star.png", 406, 0.36),
        ("D5_mayor_velvet_menace.png", 506, 0.34),
        ("D6_godfather_modern_power.png", 606, 0.50),
    ]
    for fn, sd, hf in batch:
        overpaint_image(
            os.path.join(RAW_DIR, fn),
            os.path.join(OV_DIR, fn),
            seed=sd,
            intensity=1.0,
            head_frac=hf,
            relight_strength=1.0,
            backdrop_swipes=5,
            unify_paper=True,
        )

    # Step 2: Apply to ALL 4 game character illustrations (Box Cover + 3 City Hall Roles + Objectives B_01..B_03)
    cover_png = os.path.join(ART_RISO, "riso_cover_art.png")
    mayor_png = os.path.join(ART_RISO, "riso_role_mayor.png")
    comm_png = os.path.join(ART_RISO, "riso_role_commissioner.png")
    godf_png = os.path.join(ART_RISO, "riso_role_godfather.png")

    build_unified_box_cover(os.path.join(OV_DIR, "D1_low_angle_duo_swagger.png"), cover_png)
    build_role_mayor(os.path.join(OV_DIR, "D5_mayor_velvet_menace.png"), mayor_png)
    build_role_commissioner(os.path.join(OV_DIR, "D4_commissioner_one_star.png"), comm_png)
    build_role_godfather(os.path.join(OV_DIR, "D6_godfather_modern_power.png"), godf_png)

    # Sync Role art into Objective cards B_01 (Mayor), B_02 (Commissioner), B_03 (Godfather)
    for src, obj_name in [
        (mayor_png, "obj_B_01"),
        (comm_png, "obj_B_02"),
        (godf_png, "obj_B_03"),
    ]:
        dst_png = os.path.join(ART_OBJ, f"{obj_name}.png")
        Image.open(src).convert("RGB").save(dst_png, optimize=True)
        save_webp(dst_png, os.path.join(PUB_ART, f"{obj_name}.webp"), max_dim=900)
        save_webp(dst_png, os.path.join(PUB_OBJ, f"{obj_name}.webp"), max_dim=900)

    # Sync WebP assets for Web App
    save_webp(cover_png, os.path.join(PUB_ART, "riso_cover_art.webp"), max_dim=1024)
    save_webp(mayor_png, os.path.join(PUB_ART, "riso_role_mayor.webp"), max_dim=900)
    save_webp(comm_png, os.path.join(PUB_ART, "riso_role_commissioner.webp"), max_dim=900)
    save_webp(godf_png, os.path.join(PUB_ART, "riso_role_godfather.webp"), max_dim=900)

    # Step 3: Build comparison showcase sheets
    build_galleries()
    print("ALL GAME CHARACTER ILLUSTRATIONS UPDATED WITH v6 SAVED PIPELINE!")


if __name__ == "__main__":
    main()
