#!/usr/bin/env python3
"""
Cartel City — Saved Fine-Art Lighting, Colorimetry & Mixed-Media Overpainting Pipeline (v6)
===========================================================================================
Repeatable, zero-API-cost studio finishing pipeline for all Cartel City character illustrations.

Pipeline Stages:
  1. 2.5D Golden-Hour Cinema Relighting (on character foreground):
     - Upper-left warm sunlit key light + crisp backlit rim-light halo along sunlit hair/shoulders
     - Lower-right cool Coastal-Teal shadow sculpting & bounce light for dramatic chiaroscuro depth
  2. Unified M4 Luis Barragán Film Colorimetry:
     - Kodak/A24 filmic S-curve with lifted velvety Plaza-Slate shadows (#162A36, never muddy black)
     - Selective M4 palette harmony (Bougainvillea Pink #E2528F, Coastal Bay Teal #1B6A7D,
       Sunburst Marigold #E9A63B, Oxblood #8E1E29)
     - Unified Warm Travertine Cream (#F3EBDA) paper tone with subtle golden-hour radial luminance
  3. Master Painter Procedural Overpainting (v5):
     - Sculptural Kuwahara planar skin & clothing simplification
     - Wide-diffused anatomical flow field (sigma=24) for cohesive brow/cheek/jaw gouache planes
     - Chromatic temperature alchemy (marigold/coral sunlit planes, rose blush, teal shadow glazes)
     - Leyendecker/Mielgo impasto palette-knife slabs + tactile oil-pastel tooth + studio backdrop swipes
     - Selective ink-line lock preserving eyes, lashes, lips, sunglasses & 1-star cap emblem
     - Impasto raking studio light + 35mm warm specular halation + 300gsm Arches cotton paper tooth

CLI Usage:
  python3 scripts/overpaint_indie_art.py --input in.png --output out.png --seed 105 --head-frac 0.42
  python3 scripts/overpaint_indie_art.py --batch-d1-d6
"""

import argparse
import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import (
    gaussian_filter,
    sobel,
    binary_dilation,
    binary_erosion,
    uniform_filter,
    distance_transform_edt,
)

# M4 Luis Barragán + Fine-Art Chromatic Alchemy Palette (RGB 0..255)
M4_CREAM = np.array([243.0, 235.0, 218.0])      # Unified Warm Travertine Cream #F3EBDA
M4_HIGHLIGHT = np.array([254.0, 248.0, 232.0])
M4_PINK = np.array([226.0, 82.0, 143.0])        # Bougainvillea Pink #E2528F
M4_CORAL = np.array([244.0, 118.0, 110.0])
M4_BLUSH = np.array([234.0, 122.0, 144.0])
M4_MARIGOLD = np.array([233.0, 166.0, 59.0])    # Sunburst Marigold #E9A63B
M4_SUN = np.array([254.0, 210.0, 108.0])
M4_TEAL = np.array([27.0, 106.0, 125.0])        # Coastal Bay Teal #1B6A7D
M4_TURQUOISE = np.array([78.0, 178.0, 190.0])
M4_SEAFOAM = np.array([104.0, 182.0, 184.0])
M4_OXBLOOD = np.array([142.0, 30.0, 41.0])      # Oxblood Crimson #8E1E29
M4_PLUM = np.array([92.0, 48.0, 86.0])
M4_SLATE = np.array([43.0, 64.0, 73.0])         # Plaza Slate #2B4049
M4_DEEP_SLATE = np.array([22.0, 42.0, 54.0])    # Velvety Coastal Midnight Shadow #162A36
M4_INK = np.array([18.0, 27.0, 34.0])

M4_RICH = np.array([M4_PINK, M4_CORAL, M4_MARIGOLD, M4_SUN, M4_TEAL, M4_SEAFOAM, M4_OXBLOOD, M4_SLATE])


def rgb_to_hsv_np(rgb):
    """Vectorized RGB (0..255 float32) to HSV (H in 0..360, S in 0..1, V in 0..1)."""
    r = rgb[:, :, 0] / 255.0
    g = rgb[:, :, 1] / 255.0
    b = rgb[:, :, 2] / 255.0
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin

    h = np.zeros_like(cmax)
    mask = delta > 1e-6
    r_m = mask & (cmax == r)
    g_m = mask & (cmax == g)
    b_m = mask & (cmax == b)
    h[r_m] = (60.0 * ((g[r_m] - b[r_m]) / delta[r_m])) % 360.0
    h[g_m] = (60.0 * ((b[g_m] - r[g_m]) / delta[g_m]) + 120.0) % 360.0
    h[b_m] = (60.0 * ((r[b_m] - g[b_m]) / delta[b_m]) + 240.0) % 360.0

    s = np.where(cmax > 1e-6, delta / (cmax + 1e-6), 0.0)
    return h, s, cmax


def hsv_to_rgb_np(h, s, v):
    """Vectorized HSV (H 0..360, S 0..1, V 0..1) to RGB (0..255 float32)."""
    h60 = (h % 360.0) / 60.0
    hi = np.floor(h60).astype(np.int32) % 6
    f = h60 - np.floor(h60)
    p = v * (1.0 - s)
    q = v * (1.0 - f * s)
    t = v * (1.0 - (1.0 - f) * s)

    r = np.select([hi == 0, hi == 1, hi == 2, hi == 3, hi == 4, hi == 5], [v, q, p, p, t, v])
    g = np.select([hi == 0, hi == 1, hi == 2, hi == 3, hi == 4, hi == 5], [t, v, v, q, p, p])
    b = np.select([hi == 0, hi == 1, hi == 2, hi == 3, hi == 4, hi == 5], [p, p, t, v, v, q])
    return np.stack([r, g, b], axis=2) * 255.0


def apply_cinema_relighting_and_colorimetry(img_rgb, fg_mask, bg_rgb, relight_strength=1.0, unify_paper=True):
    """
    Rework lighting & colorimetry into a unified Golden-Hour A24 / Luis Barragán film grade:
      1. 2.5D Directional Golden-Hour Key Light (upper-left sun) + Cool Coastal Shadow Fill (lower-right)
      2. Backlit Warm Rim-Light Halo along sunlit outer silhouette edges
      3. Filmic S-Curve + Split-Toning (velvety Coastal-Slate shadows, warm marigold-coral highlights)
      4. Selective M4 Palette Vibrance & Hue Cohesion (Bougainvillea, Coastal Teal, Sunburst Marigold)
      5. Unified Travertine Cream (#F3EBDA) paper with soft golden-hour atmospheric radiance
    """
    H, W, _ = img_rgb.shape
    out = img_rgb.copy()
    fg_f = gaussian_filter(fg_mask.astype(np.float32), sigma=2.5)

    # 1. Harmonize background paper tone to exact M4 Warm Travertine Cream (#F3EBDA) + sunlit radiance
    if unify_paper:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ny_c = (yy / H - 0.24) / 0.85
        nx_c = (xx / W - 0.34) / 0.85
        rad = np.hypot(nx_c, ny_c)
        # Warm golden-hour sunlit glow upper-left -> gently grounded travertine lower-right
        sun_paper = M4_CREAM[None, None, :] + np.stack([
            (1.0 - rad) * 8.0 - rad * 5.0,
            (1.0 - rad) * 5.5 - rad * 6.0,
            (1.0 - rad) * 0.5 - rad * 7.5,
        ], axis=2)
        bg_delta = sun_paper - bg_rgb[None, None, :]
        bg_only = np.clip(1.0 - fg_f, 0.0, 1.0)[:, :, None]
        out = out + bg_delta * bg_only * 0.88

    # 2. 2.5D Directional Golden-Hour Cinema Relighting (Upper-Left Sun -> Lower-Right Cool Shadow)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Spatial key-light gradient across character (-1 lower-right to +1 upper-left)
    spatial_sun = ((0.55 - xx / W) * 0.78 + (0.48 - yy / H) * 0.62) * 1.45
    spatial_sun = np.clip(spatial_sun, -1.0, 1.0)

    # Silhouette 2.5D outward normal from blurred foreground mask (captures rim-light edges!)
    fg_blur = gaussian_filter(fg_mask.astype(np.float32), sigma=10.0)
    snx = -sobel(fg_blur, axis=1)
    sny = -sobel(fg_blur, axis=0)
    sn_norm = np.hypot(snx, sny) + 1e-5
    snx /= sn_norm
    sny /= sn_norm
    # Sun vector from upper-left (-0.74, -0.67)
    sun_dot = snx * (-0.74) + sny * (-0.67)

    # Distance from silhouette edge to isolate crisp rim-light band (inner 0..14px of fg)
    dist_in = distance_transform_edt(fg_mask)
    rim_band = np.exp(-((dist_in - 2.0) / 6.5) ** 2) * fg_mask
    sun_rim = np.clip(sun_dot, 0.0, 1.0) * rim_band
    cool_rim = np.clip(-sun_dot, 0.0, 1.0) * rim_band

    lum = 0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2]
    mid_weight = np.clip(1.0 - np.abs(lum / 255.0 - 0.5) * 1.6, 0.22, 1.0)

    # Key light lift on sunlit upper-left planes (golden hour warmth!)
    key_pos = np.clip(spatial_sun, 0.0, 1.0) * fg_f * relight_strength
    key_neg = np.clip(-spatial_sun, 0.0, 1.0) * fg_f * relight_strength

    # Multiply warm golden key lift & cool slate shadow sculpting
    out[:, :, 0] = out[:, :, 0] * (1.0 + key_pos * 0.09 - key_neg * 0.10) + key_pos * mid_weight * 12.0 - key_neg * 4.0
    out[:, :, 1] = out[:, :, 1] * (1.0 + key_pos * 0.04 - key_neg * 0.06) + key_pos * mid_weight * 5.0 + key_neg * 1.5
    out[:, :, 2] = out[:, :, 2] * (1.0 - key_pos * 0.04 - key_neg * 0.01) - key_pos * mid_weight * 5.0 + key_neg * 10.5

    # Crisp golden-hour backlit rim halo on sunlit upper-left silhouette + subtle turquoise shadow rim
    sun_rim_s = gaussian_filter(sun_rim, sigma=1.6) * relight_strength
    cool_rim_s = gaussian_filter(cool_rim, sigma=2.2) * relight_strength
    out[:, :, 0] += sun_rim_s * 34.0 - cool_rim_s * 4.0
    out[:, :, 1] += sun_rim_s * 20.0 + cool_rim_s * 12.0
    out[:, :, 2] += sun_rim_s * 4.0 + cool_rim_s * 18.0
    out = np.clip(out, 0.0, 255.0)

    # 3. Filmic S-Curve + Split-Toning (on character foreground)
    norm = out / 255.0
    # Smooth photographic S-curve (crisper midtone separation, lush shadow rolloff)
    s_curve = norm - 0.042 * np.sin(2.0 * math.pi * norm)
    # Apply S-curve strongly to foreground, gently to paper
    curve_w = (0.18 + 0.82 * fg_f)[:, :, None]
    out = (norm * (1.0 - curve_w) + s_curve * curve_w) * 255.0

    # Split-toning:
    # - Deep shadows (lum < 85): lift pure black gently into velvety Coastal Midnight Slate (#162A36)
    # - Mid-highlights (lum > 145): kiss with warm Sunburst Marigold-Cream cinema glow
    lum2 = 0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2]
    shad_w = np.clip((92.0 - lum2) / 92.0, 0.0, 1.0) ** 1.6 * fg_f * relight_strength
    hi_w = np.clip((lum2 - 148.0) / 107.0, 0.0, 1.0) ** 1.4 * fg_f * relight_strength

    # Velvety cool teal-slate shadow floor lift (replaces dead muddy black!)
    out = out * (1.0 - shad_w[:, :, None] * 0.28) + M4_DEEP_SLATE[None, None, :] * (shad_w[:, :, None] * 0.28)
    # Golden-hour highlight glow
    out[:, :, 0] += hi_w * 10.0
    out[:, :, 1] += hi_w * 5.0
    out[:, :, 2] -= hi_w * 5.0
    out = np.clip(out, 0.0, 255.0)

    # 4. Selective M4 Luis Barragán Hue & Vibrance Cohesion (Foreground Only!)
    h, s, v = rgb_to_hsv_np(out)
    # Gentle saturation vibrance boost on muted midtones (protects already-vivid regions from clipping)
    vibrance = (1.0 - s) * 0.18 * fg_f * relight_strength
    s_new = np.clip(s * (1.0 + vibrance), 0.0, 0.96)

    # Pull teals/cyans/blues slightly toward rich M4 Coastal Bay Teal (H ~ 192 deg)
    teal_mask = ((h >= 165.0) & (h <= 230.0)) & (s > 0.14) & fg_mask
    h = np.where(teal_mask, h * 0.72 + 193.0 * 0.28, h)
    s_new = np.where(teal_mask, np.clip(s_new * 1.12, 0.0, 0.94), s_new)

    # Pull pinks/magentas toward vivid M4 Bougainvillea Pink (H ~ 335 deg)
    pink_mask = ((h >= 305.0) | (h <= 6.0)) & (s > 0.22) & (v > 0.28) & fg_mask
    # Circular pull toward 335 deg
    h_pink_dist = ((335.0 - h + 180.0) % 360.0) - 180.0
    h = np.where(pink_mask, (h + h_pink_dist * 0.25) % 360.0, h)
    s_new = np.where(pink_mask, np.clip(s_new * 1.10, 0.0, 0.95), s_new)

    # Enrich warm golds/yellows toward M4 Sunburst Marigold (H ~ 37 deg)
    gold_mask = ((h >= 24.0) & (h <= 55.0)) & (s > 0.30) & (v > 0.45) & fg_mask
    h = np.where(gold_mask, h * 0.78 + 37.0 * 0.22, h)
    s_new = np.where(gold_mask, np.clip(s_new * 1.08, 0.0, 0.96), s_new)

    graded = hsv_to_rgb_np(h, s_new, v)
    out = out * (1.0 - fg_f[:, :, None]) + graded * fg_f[:, :, None]

    # 5. Subtle 35mm Warm Specular Halation (Cinema Film Print Bloom on Sunlit Highlights!)
    spec_mask = np.clip((lum2 - 200.0) / 55.0, 0.0, 1.0) * fg_f
    halo_r = gaussian_filter(out[:, :, 0] * spec_mask, sigma=7.5)
    halo_g = gaussian_filter(out[:, :, 1] * spec_mask, sigma=7.5)
    halo_b = gaussian_filter(out[:, :, 2] * spec_mask, sigma=7.5)
    out[:, :, 0] += halo_r * 0.14 * relight_strength
    out[:, :, 1] += halo_g * 0.09 * relight_strength
    out[:, :, 2] += halo_b * 0.04 * relight_strength

    return np.clip(out, 0.0, 255.0)


def kuwahara_planar_paint(img_rgb, radius=5):
    """Fast vectorized 4-quadrant Kuwahara filter: turns smooth digital shading into sculptural painted planes."""
    H, W, _ = img_rgb.shape
    size = radius + 1
    lum = 0.299 * img_rgb[:, :, 0] + 0.587 * img_rgb[:, :, 1] + 0.114 * img_rgb[:, :, 2]

    mean_lum = uniform_filter(lum, size=size, mode="nearest")
    mean_lum2 = uniform_filter(lum * lum, size=size, mode="nearest")
    var_lum = np.maximum(0.0, mean_lum2 - mean_lum * mean_lum)
    mean_rgb = np.stack([uniform_filter(img_rgb[:, :, c], size=size, mode="nearest") for c in range(3)], axis=2)

    half = radius // 2
    offsets = [(-half, -half), (-half, half), (half, -half), (half, half)]
    best_var = np.full((H, W), 1e12, dtype=np.float32)
    out = img_rgb.copy()

    for dy, dx in offsets:
        v_shift = np.roll(var_lum, shift=(dy, dx), axis=(0, 1))
        m_shift = np.roll(mean_rgb, shift=(dy, dx), axis=(0, 1))
        better = v_shift < best_var
        best_var = np.where(better, v_shift, best_var)
        out = np.where(better[:, :, None], m_shift, out)

    return out


def make_brush_stamp(length, width, rng, mode="flat_gouache"):
    """Generate organic physical brush, palette-knife, oil-pastel, and dry-brush stamps."""
    L = max(12, int(length))
    W = max(6, int(width))
    y, x = np.mgrid[0:W, 0:L].astype(np.float32)
    u = x / max(1.0, L - 1.0)
    v = (y / max(1.0, W - 1.0)) * 2.0 - 1.0

    curve = rng.uniform(-0.18, 0.18)
    v_bent = v - curve * ((u - 0.5) ** 2 - 0.12) * 2.6

    if mode == "skin_plane":
        n_hairs = max(9, int(W * 0.85))
        hp = np.zeros(W, dtype=np.float32)
        for _ in range(n_hairs):
            pos = rng.uniform(0, W - 1)
            hp += rng.uniform(0.45, 1.0) * np.exp(-0.5 * ((np.arange(W) - pos) / rng.uniform(0.8, 1.6)) ** 2)
        hp = 0.55 + 0.45 * (hp / (hp.max() + 1e-6))
        u_env = np.maximum(0.0, np.sin(np.clip(u, 0.0, 1.0) * math.pi)) ** 0.55
        v_env = np.clip(1.0 - (np.abs(v_bent) ** 3.2), 0.0, 1.0)
        tex = gaussian_filter(rng.random((W, L)).astype(np.float32), sigma=(0.7, 2.6))
        alpha = np.clip(u_env * v_env * hp[:, None] * (0.78 + 0.25 * tex), 0.0, 1.0)
        height = alpha * (0.45 + 0.55 * hp[:, None])
        return alpha, height

    elif mode == "pastel":
        u_env = np.maximum(0.0, np.sin(np.clip(u, 0.0, 1.0) * math.pi)) ** 0.40
        v_env = np.clip(1.0 - (np.abs(v_bent) ** 2.6), 0.0, 1.0)
        tooth_fine = rng.random((W, L)).astype(np.float32)
        tooth_mid = gaussian_filter(rng.random((W, L)).astype(np.float32), sigma=(0.6, 1.6))
        grain = np.clip((tooth_mid * 0.78 + tooth_fine * 0.42 - 0.34) * 2.4, 0.0, 1.0)
        alpha = np.clip(u_env * v_env * grain, 0.0, 1.0)
        height = alpha * (0.55 + 0.45 * tooth_fine)
        return alpha, height

    elif mode == "knife":
        taper = np.maximum(0.0, np.sin(np.clip(u, 0.0, 1.0) * math.pi)) ** 0.42
        edge_v = 1.0 - np.clip((np.abs(v_bent) - 0.74) / 0.26, 0.0, 1.0)
        skip = gaussian_filter(rng.random((W, L)).astype(np.float32), sigma=(0.65, 2.2))
        body = taper * edge_v * np.where(u > 0.62, np.clip((skip - 0.16) * 2.5, 0.0, 1.0), 0.90 + 0.10 * skip)
        ridge = 0.40 + 0.60 * np.exp(-((np.abs(v_bent) - 0.70) ** 2) / 0.038)
        alpha = np.clip(body, 0.0, 1.0)
        height = alpha * ridge
        return alpha, height

    elif mode == "drybrush":
        n_hairs = max(11, int(W * 0.85))
        hair_profile = np.zeros(W, dtype=np.float32)
        for _ in range(n_hairs):
            pos = rng.uniform(0.5, W - 1.5)
            amp = rng.uniform(0.42, 1.0)
            sig = rng.uniform(0.7, 1.5)
            hair_profile += amp * np.exp(-0.5 * ((np.arange(W) - pos) / sig) ** 2)
        hair_profile /= (hair_profile.max() + 1e-6)
        hair_2d = hair_profile[:, None] * np.ones((1, L), dtype=np.float32)

        lead = np.clip(u / 0.12, 0.0, 1.0) ** 0.55
        fade = np.clip(1.0 - (u ** 1.12), 0.0, 1.0)
        w_taper = 1.0 - 0.40 * (u ** 1.2)
        v_env = np.clip(1.0 - (np.abs(v_bent) / np.maximum(0.35, w_taper)) ** 2.4, 0.0, 1.0)
        grain = gaussian_filter(rng.random((W, L)).astype(np.float32), sigma=(0.55, 3.6))
        mask = np.clip((hair_2d * lead * fade - (0.12 + 0.40 * u) + grain * 0.44) * 2.5, 0.0, 1.0)
        alpha = np.clip(mask * v_env, 0.0, 1.0)
        height = alpha * (0.35 + 0.65 * hair_2d)
        return alpha, height

    else:
        n_hairs = max(8, int(W * 0.9))
        hair_profile = np.zeros(W, dtype=np.float32)
        for _ in range(n_hairs):
            pos = rng.uniform(0, W - 1)
            amp = rng.uniform(0.45, 1.0)
            sig = rng.uniform(0.65, 1.3)
            hair_profile += amp * np.exp(-0.5 * ((np.arange(W) - pos) / sig) ** 2)
        hair_profile = 0.42 + 0.58 * (hair_profile / (hair_profile.max() + 1e-6))

        start = np.clip(u / 0.10, 0.0, 1.0) ** 0.48
        end = np.clip((1.0 - u) / 0.24, 0.0, 1.0) ** 0.78
        v_env = np.clip(1.0 - (np.abs(v_bent) ** 4.0), 0.0, 1.0)
        tex = gaussian_filter(rng.random((W, L)).astype(np.float32), sigma=(0.55, 2.2))
        dry_exit = np.where(u > 0.70, np.clip((hair_profile[:, None] * 0.82 + tex * 0.45 - 0.34) * 2.2, 0.0, 1.0), 1.0)
        alpha = start * end * v_env * (0.72 + 0.28 * hair_profile[:, None]) * dry_exit
        alpha = np.clip(alpha, 0.0, 1.0)
        height = alpha * (0.50 + 0.50 * hair_profile[:, None])
        return alpha, height


def rotate_stamp(alpha, height, angle_deg):
    a_im = Image.fromarray((np.clip(alpha, 0, 1) * 255).astype(np.uint8))
    h_im = Image.fromarray((np.clip(height, 0, 1) * 255).astype(np.uint8))
    a_rot = a_im.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    h_rot = h_im.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    return np.asarray(a_rot, dtype=np.float32) / 255.0, np.asarray(h_rot, dtype=np.float32) / 255.0


def composite_stamp(canvas, hmap, cx, cy, a_stamp, h_stamp, color, opacity, relief_scale=1.0, mask=None):
    H, W, _ = canvas.shape
    sh, sw = a_stamp.shape
    y0 = int(round(cy - sh / 2))
    x0 = int(round(cx - sw / 2))
    y1 = y0 + sh
    x1 = x0 + sw

    sy0 = max(0, -y0)
    sx0 = max(0, -x0)
    sy1 = sh - max(0, y1 - H)
    sx1 = sw - max(0, x1 - W)

    ty0 = max(0, y0)
    tx0 = max(0, x0)
    ty1 = min(H, y1)
    tx1 = min(W, x1)

    if ty0 >= ty1 or tx0 >= tx1:
        return

    a = a_stamp[sy0:sy1, sx0:sx1] * opacity
    if mask is not None:
        a = a * mask[ty0:ty1, tx0:tx1]
    h_add = h_stamp[sy0:sy1, sx0:sx1] * opacity * relief_scale
    if mask is not None:
        h_add = h_add * mask[ty0:ty1, tx0:tx1]

    a3 = a[:, :, None]
    region = canvas[ty0:ty1, tx0:tx1]
    canvas[ty0:ty1, tx0:tx1] = region * (1.0 - a3) + color[None, None, :] * a3
    hmap[ty0:ty1, tx0:tx1] = np.maximum(hmap[ty0:ty1, tx0:tx1], h_add) + h_add * 0.25


def build_paper_texture(H, W, rng):
    """Authentic 300gsm cold-press Arches cotton watercolor paper tooth."""
    fine = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=0.75)
    mid = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=2.5)
    coarse = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=7.0)
    h_fiber = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=(0.6, 5.5))
    v_fiber = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=(5.5, 0.6))
    paper = 0.35 * fine + 0.36 * mid + 0.15 * coarse + 0.08 * h_fiber + 0.06 * v_fiber
    paper /= (np.std(paper) + 1e-6)
    return paper


def draw_expressive_ink_overshoots(canvas, fg_mask, head_y_end, gx, gy, grad_mag, rng, n_lines=38):
    H, W, _ = canvas.shape
    body_band = fg_mask.copy()
    body_band[:max(0, head_y_end - 25), :] = False
    edge_zone = binary_dilation(body_band, iterations=3) & (~binary_erosion(body_band, iterations=14))
    strong = edge_zone & (grad_mag > np.percentile(grad_mag[fg_mask], 74))
    ys, xs = np.where(strong)
    if len(ys) < 20:
        return

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    tx = -gy
    ty = gx
    tnorm = np.hypot(tx, ty) + 1e-6
    tx /= tnorm
    ty /= tnorm

    for _ in range(n_lines):
        idx = rng.integers(0, len(ys))
        y, x = float(ys[idx]), float(xs[idx])
        steps = int(rng.integers(14, 32))
        step_len = rng.uniform(2.4, 4.0)
        sign = 1.0 if rng.random() > 0.5 else -1.0

        pts = [(x, y)]
        cur_dx, cur_dy = 0.0, 0.0
        for s in range(steps):
            iy = int(np.clip(round(y), 0, H - 1))
            ix = int(np.clip(round(x), 0, W - 1))
            dx = tx[iy, ix] * sign
            dy = ty[iy, ix] * sign
            if s == 0:
                cur_dx, cur_dy = dx, dy
            else:
                if dx * cur_dx + dy * cur_dy < 0:
                    dx, dy = -dx, -dy
                blend = 0.38 if s < steps * 0.72 else 0.05
                cur_dx = (1.0 - blend) * cur_dx + blend * dx
                cur_dy = (1.0 - blend) * cur_dy + blend * dy
                nrm = math.hypot(cur_dx, cur_dy) + 1e-6
                cur_dx /= nrm
                cur_dy /= nrm
            x += cur_dx * step_len
            y += cur_dy * step_len
            if x < 2 or x >= W - 2 or y < max(2, head_y_end - 25) or y >= H - 2:
                break
            pts.append((x, y))

        if len(pts) < 5:
            continue

        col = (20, 32, 42) if rng.random() < 0.80 else (120, 28, 42)
        max_w = rng.uniform(1.7, 3.4)
        base_alpha = rng.uniform(115, 190)
        for j in range(len(pts) - 1):
            t = j / max(1, len(pts) - 2)
            taper = math.sin(t * math.pi) ** 0.65
            w = max(1, int(round(max_w * taper)))
            a = int(np.clip(base_alpha * taper * rng.uniform(0.8, 1.0), 15, 215))
            draw.line([pts[j], pts[j + 1]], fill=(col[0], col[1], col[2], a), width=w)

    ov = np.asarray(overlay, dtype=np.float32)
    a = ov[:, :, 3:4] / 255.0
    canvas[:] = canvas * (1.0 - a) + ov[:, :, :3] * a


def add_bold_spatter(canvas, hmap, fg_mask, head_y_end, rng, n_clusters=14):
    H, W, _ = canvas.shape
    body_fg = fg_mask.copy()
    body_fg[:head_y_end, :] = False
    outer_ring = binary_dilation(body_fg, iterations=54) & (~binary_erosion(body_fg, iterations=6))
    outer_ring[:head_y_end, :] = False
    ys, xs = np.where(outer_ring)
    if len(ys) < 40:
        return

    palette = [M4_SLATE, M4_PINK, M4_MARIGOLD, M4_TURQUOISE, M4_OXBLOOD, M4_HIGHLIGHT]
    probs = [0.22, 0.25, 0.22, 0.13, 0.10, 0.08]

    for _ in range(n_clusters):
        idx = rng.integers(0, len(ys))
        cy, cx = float(ys[idx]), float(xs[idx])
        col = palette[rng.choice(len(palette), p=probs)]
        ang = rng.uniform(-0.68, -0.12) if cx > W * 0.5 else rng.uniform(math.pi + 0.12, math.pi + 0.68)
        n_dots = int(rng.integers(5, 12))
        for _ in range(n_dots):
            dist = rng.exponential(22.0)
            spread = rng.normal(0.0, 10.0)
            px = cx + math.cos(ang) * dist - math.sin(ang) * spread
            py = cy + math.sin(ang) * dist + math.cos(ang) * spread
            if py < head_y_end - 25:
                continue
            rad = rng.uniform(1.4, 4.8)
            if rad > 3.4 and rng.random() < 0.55:
                rad *= 0.6
            r_int = int(math.ceil(rad + 2))
            y0, y1 = max(0, int(py - r_int)), min(H, int(py + r_int + 1))
            x0, x1 = max(0, int(px - r_int)), min(W, int(px + r_int + 1))
            if y0 >= y1 or x0 >= x1:
                continue
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            dx = xx - px
            dy = yy - py
            u = dx * math.cos(ang) + dy * math.sin(ang)
            v = -dx * math.sin(ang) + dy * math.cos(ang)
            elong = rng.uniform(1.15, 2.4)
            d = np.hypot(u / elong, v)
            alpha = np.clip(1.0 - (d / rad) ** 2.3, 0.0, 1.0) * rng.uniform(0.68, 0.94)
            a3 = alpha[:, :, None]
            canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1.0 - a3) + col[None, None, :] * a3
            hmap[y0:y1, x0:x1] = np.maximum(hmap[y0:y1, x0:x1], alpha * 0.85)


def overpaint_image(
    in_path,
    out_path,
    seed=42,
    intensity=1.0,
    head_frac=0.40,
    relight_strength=1.0,
    backdrop_swipes=5,
    unify_paper=True,
):
    """Run the full saved Cartel City v6 Lighting + Colorimetry + Master Painter Overpainting Pipeline."""
    rng = np.random.default_rng(seed)
    raw = np.asarray(Image.open(in_path).convert("RGB"), dtype=np.float32)
    H, W, _ = raw.shape
    hmap = np.zeros((H, W), dtype=np.float32)

    # 1. Sample background paper color from upper corners & build foreground mask
    corners = np.concatenate([
        raw[:40, :40].reshape(-1, 3),
        raw[:40, -40:].reshape(-1, 3),
    ], axis=0)
    bg_rgb = np.median(corners, axis=0)

    bg_dist = np.linalg.norm(raw - bg_rgb[None, None, :], axis=2)
    fg_mask = bg_dist > 20.0
    fg_mask = binary_dilation(fg_mask, iterations=2)
    fg_mask = binary_erosion(fg_mask, iterations=2)

    # 2. STAGE A — PRE-PAINT CINEMA RELIGHTING & M4 COLORIMETRY GRADE
    #    Relighting BEFORE brushwork ensures every sampled gouache stroke inherits golden-hour key & cool shadow!
    orig = apply_cinema_relighting_and_colorimetry(
        raw, fg_mask, bg_rgb, relight_strength=relight_strength, unify_paper=unify_paper
    )
    canvas = orig.copy()

    fg_ys = np.where(fg_mask)[0]
    fg_y_min = int(np.percentile(fg_ys, 1)) if len(fg_ys) else int(H * 0.1)
    fg_y_max = int(np.percentile(fg_ys, 99)) if len(fg_ys) else H
    fg_h = max(100, fg_y_max - fg_y_min)
    head_y_end = int(min(H - 1, fg_y_min + fg_h * head_frac))

    # 3. Two-Scale Structure Tensor (fine for folds, wide sigma=24 for smooth anatomical facial flow)
    lum = 0.299 * orig[:, :, 0] + 0.587 * orig[:, :, 1] + 0.114 * orig[:, :, 2]
    lum_s = gaussian_filter(lum, sigma=1.2)
    gx = sobel(lum_s, axis=1)
    gy = sobel(lum_s, axis=0)
    grad_mag = np.hypot(gx, gy)

    Jxx_f = gaussian_filter(gx * gx, sigma=5.0)
    Jxy_f = gaussian_filter(gx * gy, sigma=5.0)
    Jyy_f = gaussian_filter(gy * gy, sigma=5.0)
    theta_fine_deg = np.degrees(0.5 * np.arctan2(2.0 * Jxy_f, Jxx_f - Jyy_f) + (math.pi / 2.0))

    Jxx_w = gaussian_filter(gx * gx, sigma=24.0)
    Jxy_w = gaussian_filter(gx * gy, sigma=24.0)
    Jyy_w = gaussian_filter(gy * gy, sigma=24.0)
    theta_face_deg = np.degrees(0.5 * np.arctan2(2.0 * Jxy_w, Jxx_w - Jyy_w) + (math.pi / 2.0))

    ink_strength = np.clip((60.0 - lum) / 42.0, 0.0, 1.0) * fg_mask
    ink_line_mask = gaussian_filter(ink_strength, sigma=0.55)

    # 4. Surgical Masks: Smooth Facial Planes vs. Tiny Micro-Features
    yy_grid, xx_grid = np.mgrid[0:H, 0:W]
    head_region = (yy_grid >= fg_y_min) & (yy_grid <= head_y_end)

    hi_grad = grad_mag > np.percentile(grad_mag[fg_mask], 76)
    micro_feature_lock = head_region & binary_dilation(hi_grad, iterations=3)
    dark_near = binary_dilation(lum < 52, iterations=6)
    bright_in_dark = head_region & (lum > 180) & dark_near
    micro_feature_lock = micro_feature_lock | binary_dilation(bright_in_dark, iterations=3)

    R, G, B = orig[:, :, 0], orig[:, :, 1], orig[:, :, 2]
    cmax = np.max(orig, axis=2)
    cmin = np.min(orig, axis=2)
    sat = (cmax - cmin) / (cmax + 1e-5)
    skin_like = (R > B + 10.0) & (R > 55.0) & (lum > 48.0) & (lum < 238.0) & (sat < 0.72)
    smooth_grad = grad_mag < np.percentile(grad_mag[fg_mask], 64)
    smooth_face_planes = head_region & fg_mask & skin_like & smooth_grad & (~micro_feature_lock)

    micro_safe = gaussian_filter((~micro_feature_lock).astype(np.float32), sigma=2.2)
    fg_soft = gaussian_filter(binary_dilation(fg_mask, iterations=3).astype(np.float32), sigma=2.0)
    ink_avoid = np.clip(1.0 - ink_line_mask * 0.78, 0.18, 1.0)
    face_plane_mask = gaussian_filter(smooth_face_planes.astype(np.float32), sigma=3.0) * micro_safe * ink_avoid
    body_only_mask = gaussian_filter((yy_grid > head_y_end - 18).astype(np.float32), sigma=10.0)
    body_internal_mask = micro_safe * fg_soft * ink_avoid

    # 5. PASS 0A — Kuwahara Sculptural Planar Base
    planar = kuwahara_planar_paint(orig, radius=5)
    smooth_blend = np.where(head_region, face_plane_mask * 0.72, body_internal_mask * 0.58)
    canvas = canvas * (1.0 - smooth_blend[:, :, None]) + planar * smooth_blend[:, :, None]

    # 6. PASS 0B–0D — Cohesive Master-Painter Facial Plane Brushwork & Chromatic Glazes
    ys_f, xs_f = np.where(smooth_face_planes)
    if len(ys_f) > 30:
        n_skin_sweeps = int(np.clip(len(ys_f) / 170.0, 48, 175) * intensity)
        scale_f = 1.35 if len(ys_f) > 60000 else 1.0
        for _ in range(n_skin_sweeps):
            idx = rng.integers(0, len(ys_f))
            cy, cx = int(ys_f[idx]), int(xs_f[idx])
            ang = -float(theta_face_deg[cy, cx]) + rng.uniform(-7.0, 7.0)
            length = rng.uniform(28, 62) * scale_f
            width = rng.uniform(14, 28) * scale_f

            y0, y1 = max(0, cy - 5), min(H, cy + 6)
            x0, x1 = max(0, cx - 5), min(W, cx + 6)
            base_col = np.mean(planar[y0:y1, x0:x1], axis=(0, 1))
            l_val = lum[cy, cx]

            r_pick = rng.random()
            if l_val > 162:
                target = M4_SUN if r_pick < 0.55 else (M4_HIGHLIGHT if r_pick < 0.85 else M4_CORAL)
                col = base_col * 0.70 + target * 0.30
            elif l_val < 110:
                target = M4_TEAL if r_pick < 0.48 else (M4_PLUM if r_pick < 0.78 else M4_OXBLOOD)
                col = base_col * 0.68 + target * 0.32
            else:
                if r_pick < 0.42:
                    col = base_col * 0.74 + M4_BLUSH * 0.26
                elif r_pick < 0.76:
                    col = base_col * 0.74 + M4_MARIGOLD * 0.26
                else:
                    col = base_col * 0.76 + M4_CORAL * 0.24

            col = np.clip(col + rng.uniform(-6, 8, size=3), 0, 255)
            a_s, h_s = make_brush_stamp(length, width, rng, mode="skin_plane")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.38, 0.66), relief_scale=1.45, mask=face_plane_mask)

        # Leyendecker / Mielgo Impasto Palette-Knife Planes on Lit Cheekbones & Brows
        lit_skin = smooth_face_planes & (lum > np.percentile(lum[smooth_face_planes], 72))
        ys_ls, xs_ls = np.where(lit_skin)
        if len(ys_ls) > 15:
            n_impasto_face = int(np.clip(len(ys_ls) / 700.0, 10, 26) * intensity)
            for _ in range(n_impasto_face):
                idx = rng.integers(0, len(ys_ls))
                cy, cx = int(ys_ls[idx]), int(xs_ls[idx])
                ang = -float(theta_face_deg[cy, cx]) + rng.uniform(-5.0, 5.0)
                base_col = planar[cy, cx]
                col = base_col * 0.48 + (M4_SUN if rng.random() < 0.58 else M4_HIGHLIGHT) * 0.52
                a_s, h_s = make_brush_stamp(rng.uniform(20, 44) * scale_f, rng.uniform(7, 14) * scale_f, rng, mode="knife")
                a_r, h_r = rotate_stamp(a_s, h_s, ang)
                composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.52, 0.80), relief_scale=2.2, mask=face_plane_mask)

        # Cool Coastal-Teal Reflected Shadow Glaze on Shadow Side of Jaw/Temple
        shad_skin = smooth_face_planes & (lum < np.percentile(lum[smooth_face_planes], 34))
        ys_ss, xs_ss = np.where(shad_skin)
        if len(ys_ss) > 15:
            n_cool_glaze = int(np.clip(len(ys_ss) / 560.0, 8, 22) * intensity)
            for _ in range(n_cool_glaze):
                idx = rng.integers(0, len(ys_ss))
                cy, cx = int(ys_ss[idx]), int(xs_ss[idx])
                ang = -float(theta_face_deg[cy, cx]) + rng.uniform(-6.0, 6.0)
                base_col = planar[cy, cx]
                col = base_col * 0.52 + (M4_TURQUOISE if rng.random() < 0.62 else M4_TEAL) * 0.48
                a_s, h_s = make_brush_stamp(rng.uniform(22, 46) * scale_f, rng.uniform(10, 20) * scale_f, rng, mode="skin_plane")
                a_r, h_r = rotate_stamp(a_s, h_s, ang)
                composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.30, 0.52), relief_scale=1.2, mask=face_plane_mask)

    # 7. PASS 1 — Hand-Painted M4 Barragán Studio Backdrop Swipes (Behind Lower Shoulders)
    if backdrop_swipes > 0:
        bg_only_mask = gaussian_filter((~fg_mask).astype(np.float32), sigma=2.5) * body_only_mask
        bg_band = (~fg_mask) & binary_dilation(fg_mask, iterations=95)
        bg_band[:head_y_end + 10, :] = False
        ys_bg, xs_bg = np.where(bg_band)
        if len(ys_bg) > 100:
            backdrop_colors = [M4_PINK, M4_MARIGOLD, M4_TURQUOISE, M4_CORAL]
            for k in range(backdrop_swipes):
                idx = rng.integers(0, len(ys_bg))
                cy, cx = int(ys_bg[idx]), int(xs_bg[idx])
                col = backdrop_colors[k % len(backdrop_colors)]
                ang = rng.uniform(24.0, 38.0) if cx > W * 0.5 else rng.uniform(-38.0, -24.0)
                a_s, h_s = make_brush_stamp(rng.uniform(130, 240), rng.uniform(34, 64), rng, mode="drybrush")
                a_r, h_r = rotate_stamp(a_s, h_s, ang)
                composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.32, 0.54), relief_scale=1.1, mask=bg_only_mask)

    # 8. PASS 2 — Bold Broken-Color Flat-Brush Gouache Planes (Jackets, Hair, Hats, Blocks)
    body_ok = fg_mask & (~micro_feature_lock) & (~smooth_face_planes)
    ys_b, xs_b = np.where(body_ok)
    if len(ys_b) > 0:
        for _ in range(int(420 * intensity)):
            idx = rng.integers(0, len(ys_b))
            cy, cx = int(ys_b[idx]), int(xs_b[idx])
            in_head = bool(head_region[cy, cx])
            ang = -float(theta_fine_deg[cy, cx]) + rng.uniform(-12.0, 12.0)
            length = rng.uniform(24, 48) if in_head else rng.uniform(46, 108)
            width = rng.uniform(9, 17) if in_head else rng.uniform(15, 32)

            y0, y1 = max(0, cy - 4), min(H, cy + 5)
            x0, x1 = max(0, cx - 4), min(W, cx + 5)
            base_col = np.mean(planar[y0:y1, x0:x1], axis=(0, 1))
            l_val = lum[cy, cx]

            if l_val > 155:
                target = M4_SUN if rng.random() < 0.55 else M4_HIGHLIGHT
                col = base_col * 0.62 + target * 0.38 + rng.uniform(-8, 12, size=3)
            elif l_val < 74:
                target = [M4_SLATE, M4_TEAL, M4_PLUM, M4_OXBLOOD][rng.integers(0, 4)]
                col = base_col * 0.58 + target * 0.42 + rng.uniform(-10, 8, size=3)
            else:
                v_shift = rng.choice([-1.0, 1.0]) * rng.uniform(14.0, 26.0)
                c_jitter = np.array([rng.uniform(-15, 18), rng.uniform(-12, 12), rng.uniform(-15, 18)])
                col = base_col + v_shift + c_jitter
            col = np.clip(col, 0, 255)

            a_s, h_s = make_brush_stamp(length, width, rng, mode="flat_gouache")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            op = rng.uniform(0.36, 0.60) if in_head else rng.uniform(0.52, 0.80)
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, op, relief_scale=1.35, mask=body_internal_mask)

    clothing_ok = fg_mask & (~head_region) & (sat > 0.12)
    ys_c, xs_c = np.where(clothing_ok)
    if len(ys_c) > 0:
        for _ in range(int(135 * intensity)):
            idx = rng.integers(0, len(ys_c))
            cy, cx = int(ys_c[idx]), int(xs_c[idx])
            pix = planar[cy, cx]
            dists = np.linalg.norm(M4_RICH - pix[None, :], axis=1)
            order = np.argsort(dists)
            pick_i = order[0] if rng.random() < 0.65 else order[1]
            if dists[pick_i] > 175:
                continue
            m4_col = M4_RICH[pick_i]
            col = pix * 0.22 + m4_col * 0.78
            ang = -float(theta_fine_deg[cy, cx]) + rng.uniform(-12.0, 12.0)
            length = rng.uniform(38, 90)
            width = rng.uniform(12, 26)
            r_m = rng.random()
            mode = "flat_gouache" if r_m < 0.45 else ("knife" if r_m < 0.75 else "pastel")
            a_s, h_s = make_brush_stamp(length, width, rng, mode=mode)
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.52, 0.84), relief_scale=1.6, mask=body_internal_mask)

    # Expressive oil-pastel tooth accents on hair strands, lapels & shoulder highlights
    hair_and_body_edges = fg_mask & (~micro_feature_lock) & (~smooth_face_planes) & (grad_mag > np.percentile(grad_mag[fg_mask], 52))
    ys_p, xs_p = np.where(hair_and_body_edges)
    if len(ys_p) > 0:
        for _ in range(int(85 * intensity)):
            idx = rng.integers(0, len(ys_p))
            cy, cx = int(ys_p[idx]), int(xs_p[idx])
            in_head = bool(head_region[cy, cx])
            l_val = lum[cy, cx]
            col = (M4_SUN if rng.random() < 0.55 else M4_PINK) if l_val > 140 else (M4_TURQUOISE if rng.random() < 0.55 else M4_CORAL)
            ang = -float(theta_fine_deg[cy, cx]) + rng.uniform(-8.0, 8.0)
            length = rng.uniform(18, 38) if in_head else rng.uniform(30, 68)
            width = rng.uniform(5.0, 9.5) if in_head else rng.uniform(7.5, 14.5)
            a_s, h_s = make_brush_stamp(length, width, rng, mode="pastel")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.38, 0.68), relief_scale=1.35, mask=body_internal_mask)

    # 9. PASS 3 — Selective Ink-Line Re-Assertion (Crisp Graphic-Novel Backbone!)
    ink_weight = np.where(head_region, 0.84, 0.70)
    ink_restore = (ink_line_mask * ink_weight)[:, :, None]
    canvas = canvas * (1.0 - ink_restore) + orig * ink_restore

    # 10. PASS 4 — Bold Impasto Palette-Knife Rim-Lights & Sunlit Highlights
    rim_candidates = fg_mask & (~micro_feature_lock) & (~smooth_face_planes) & (lum > 142) & (grad_mag > np.percentile(grad_mag[fg_mask], 58))
    ys_h, xs_h = np.where(rim_candidates)
    if len(ys_h) > 0:
        for _ in range(int(120 * intensity)):
            idx = rng.integers(0, len(ys_h))
            cy, cx = int(ys_h[idx]), int(xs_h[idx])
            in_head = bool(head_region[cy, cx])
            pix = orig[cy, cx]
            ang = -float(theta_fine_deg[cy, cx]) + rng.uniform(-7.0, 7.0)
            length = rng.uniform(16, 32) if in_head else rng.uniform(28, 66)
            width = rng.uniform(5.0, 9.5) if in_head else rng.uniform(8.0, 16.0)

            r = rng.random()
            if r < 0.44:
                hi_col = pix * 0.20 + M4_SUN * 0.80
            elif r < 0.76:
                hi_col = pix * 0.18 + M4_HIGHLIGHT * 0.82
            elif r < 0.89:
                hi_col = pix * 0.25 + M4_PINK * 0.75
            else:
                hi_col = pix * 0.25 + M4_TURQUOISE * 0.75
            hi_col = np.clip(hi_col + 10.0, 0, 255)

            a_s, h_s = make_brush_stamp(length, width, rng, mode="knife")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            op = rng.uniform(0.52, 0.80) if in_head else rng.uniform(0.68, 0.94)
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, hi_col, op, relief_scale=2.2, mask=micro_safe)

    # 11. PASS 5 — Coherent Artist Wrist-Angle Dry-Brush Sweeps (Shoulders/Lower Body)
    outer_contour = binary_dilation(fg_mask, iterations=4) & (~binary_erosion(fg_mask, iterations=6))
    outer_contour[:head_y_end, :] = False
    ys_e, xs_e = np.where(outer_contour)
    if len(ys_e) > 0:
        for _ in range(int(58 * intensity)):
            idx = rng.integers(0, len(ys_e))
            cy, cx = int(ys_e[idx]), int(xs_e[idx])
            y0, y1 = max(0, cy - 10), min(H, cy + 11)
            x0, x1 = max(0, cx - 10), min(W, cx + 11)
            patch = orig[y0:y1, x0:x1]
            pmask = fg_mask[y0:y1, x0:x1]
            col = np.median(patch[pmask], axis=0) if np.any(pmask) else M4_SLATE

            if rng.random() < 0.58:
                m4_pick = [M4_PINK, M4_MARIGOLD, M4_TURQUOISE, M4_OXBLOOD, M4_CORAL][rng.integers(0, 5)]
                col = col * 0.20 + m4_pick * 0.80

            ang = rng.uniform(26.0, 42.0) if cx > W * 0.5 else rng.uniform(-42.0, -26.0)
            length = rng.uniform(74, 170)
            width = rng.uniform(24, 46)
            a_s, h_s = make_brush_stamp(length, width, rng, mode="drybrush")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            ox = cx + (12 if cx > W * 0.5 else -12) * rng.uniform(0.2, 1.1)
            oy = cy + rng.uniform(-6, 8)
            composite_stamp(canvas, hmap, ox, oy, a_r, h_r, col, rng.uniform(0.55, 0.84), relief_scale=1.45, mask=body_only_mask)

    # 12. PASS 6 — Dip-Pen Overshoots + Hand-Flicked Spatter
    draw_expressive_ink_overshoots(canvas, fg_mask, head_y_end, gx, gy, grad_mag, rng, n_lines=int(36 * intensity))
    add_bold_spatter(canvas, hmap, fg_mask, head_y_end, rng, n_clusters=int(14 * intensity))

    # 13. PASS 7 — Physical Impasto Raking Light + Final Micro-Color Polish + 300gsm Paper Tooth
    h_smooth = gaussian_filter(hmap, sigma=0.72)
    dhx = sobel(h_smooth, axis=1)
    dhy = sobel(h_smooth, axis=0)
    relief = (-0.72 * dhx - 0.72 * dhy)
    relief = np.clip(relief * 21.0, -24.0, 30.0)
    canvas += relief[:, :, None]

    # Subtle risograph off-register chromatic split along crisp ink contours
    edge_soft = np.clip(grad_mag / (np.percentile(grad_mag, 97) + 1e-5), 0.0, 1.0)
    pink_shift = np.roll(edge_soft, shift=(1, -2), axis=(0, 1)) * fg_mask
    teal_shift = np.roll(edge_soft, shift=(-1, 2), axis=(0, 1)) * fg_mask
    canvas[:, :, 0] += pink_shift * 11.0
    canvas[:, :, 2] += pink_shift * 5.0 + teal_shift * 6.5
    canvas[:, :, 1] += teal_shift * 4.5

    # Tactile 300gsm cold-press Arches cotton watercolor paper tooth
    paper = build_paper_texture(H, W, rng)
    paper_strength = np.where(fg_mask, 5.0, 2.8)
    canvas[:, :, 0] += paper * paper_strength * 1.06
    canvas[:, :, 1] += paper * paper_strength * 0.98
    canvas[:, :, 2] += paper * paper_strength * 0.86

    out_img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
    out_img = out_img.filter(ImageFilter.UnsharpMask(radius=1.15, percent=52, threshold=2))
    out_img.save(out_path, optimize=True)
    print(f"[v6 RELIT+OVERPAINTED] {os.path.basename(out_path)} ({W}x{H}, face_px={len(ys_f)})")


def main():
    parser = argparse.ArgumentParser(description="Cartel City v6 Cinema Lighting, Colorimetry & Mixed-Media Overpaint Engine")
    parser.add_argument("--input", type=str, help="Input PNG/JPG path")
    parser.add_argument("--output", type=str, help="Output PNG path")
    parser.add_argument("--seed", type=int, default=105)
    parser.add_argument("--intensity", type=float, default=1.0)
    parser.add_argument("--head-frac", type=float, default=0.40)
    parser.add_argument("--relight", type=float, default=1.0)
    parser.add_argument("--backdrop-swipes", type=int, default=5)
    parser.add_argument("--no-unify-paper", action="store_true")
    parser.add_argument("--batch-d1-d6", action="store_true", help="Run saved pipeline across D1-D6 showcase studies")
    args = parser.parse_args()

    if args.input and args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        overpaint_image(
            args.input,
            args.output,
            seed=args.seed,
            intensity=args.intensity,
            head_frac=args.head_frac,
            relight_strength=args.relight,
            backdrop_swipes=args.backdrop_swipes,
            unify_paper=not args.no_unify_paper,
        )
    else:
        in_dir = "/home/antigravity/cartel-city/docs/brand-final/char-studies-nb2"
        out_dir = "/home/antigravity/cartel-city/docs/brand-final/char-studies-nb2-overpainted"
        os.makedirs(out_dir, exist_ok=True)
        files = [
            ("D1_low_angle_duo_swagger.png", 106, 0.46),
            ("D2_sunlit_street_kingpin.png", 206, 0.30),
            ("D3_graphic_block_shades.png", 306, 0.64),
            ("D4_commissioner_one_star.png", 406, 0.36),
            ("D5_mayor_velvet_menace.png", 506, 0.34),
            ("D6_godfather_modern_power.png", 606, 0.50),
        ]
        for fn, sd, hf in files:
            overpaint_image(
                os.path.join(in_dir, fn),
                os.path.join(out_dir, fn),
                seed=sd,
                intensity=args.intensity,
                head_frac=hf,
                relight_strength=args.relight,
                backdrop_swipes=args.backdrop_swipes,
                unify_paper=not args.no_unify_paper,
            )


if __name__ == "__main__":
    main()
