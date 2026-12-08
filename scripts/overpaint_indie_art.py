#!/usr/bin/env python3
"""
Cartel City — Saved Fine-Art Gritty Atmospheric Lighting, M4 Colorimetry & Overpainting Pipeline (v7)
=====================================================================================================
Repeatable, zero-API-cost cinema-noir studio finishing pipeline for all Cartel City character art.

Pipeline Stages:
  1. Gritty Atmospheric Noir-Cinema Relighting (on character foreground):
     - Harsh directional side-key chiaroscuro (left sunlit key -> right deep velvety midnight-slate shadow)
     - Dramatic 3.5:1 light-to-shadow ratio plunging the shadow half into moody #0C1821 / oxblood gloom
     - Burning golden-amber & bougainvillea backlit rim-light slicing across sunlit hair, shades & shoulders
     - Procedural wispy atmospheric smoke / dusk haze drifting across the lower third for cinema depth
  2. Unified M4 Luis Barragán Film Colorimetry:
     - Punchy Neo-Noir / A24 filmic S-curve with deep velvety Coastal-Midnight shadow floor (#0D1922)
     - Selective M4 palette harmony (Bougainvillea #E2528F, Coastal Teal #1B6A7D, Sunburst Marigold #E9A63B)
     - Exact seamless Warm Travertine Cream (#F3EBDA) outer borders so art blends invisibly onto box & cards
     - Subtle 35mm warm specular halation + gritty CineStill / Tri-X cinema film grain
  3. Master Painter Procedural Mixed-Media Overpainting:
     - Sculptural Kuwahara planar skin & clothing simplification
     - Wide-diffused anatomical flow field (sigma=24) for cohesive brow/cheek/jaw gouache planes
     - Chromatic temperature alchemy (marigold sunlit slabs, rose blush, cool coastal-teal shadow glazes)
     - Leyendecker/Mielgo impasto palette-knife highlights + oil-pastel tooth + studio dry-brush sweeps
     - Selective ink-line lock preserving eyes, lashes, lips, sunglasses & 1-star cap emblem
     - Impasto raking studio light + 300gsm Arches cold-press cotton paper tooth

CLI Usage:
  python3 scripts/overpaint_indie_art.py --input in.png --output out.png --seed 107 --head-frac 0.42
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

# M4 Luis Barragán + Gritty Noir-Cinema Chromatic Palette (RGB 0..255)
M4_CREAM = np.array([243.0, 235.0, 218.0])      # Exact Warm Travertine Cream #F3EBDA
M4_HIGHLIGHT = np.array([254.0, 246.0, 228.0])
M4_PINK = np.array([226.0, 82.0, 143.0])        # Bougainvillea Pink #E2528F
M4_CORAL = np.array([244.0, 114.0, 104.0])
M4_BLUSH = np.array([228.0, 112.0, 136.0])
M4_MARIGOLD = np.array([233.0, 166.0, 59.0])    # Sunburst Marigold #E9A63B
M4_SUN = np.array([254.0, 206.0, 96.0])
M4_TEAL = np.array([24.0, 98.0, 118.0])         # Deep Coastal Bay Teal #186276
M4_TURQUOISE = np.array([72.0, 168.0, 182.0])
M4_SEAFOAM = np.array([96.0, 172.0, 176.0])
M4_OXBLOOD = np.array([138.0, 26.0, 38.0])      # Oxblood Crimson #8A1A26
M4_PLUM = np.array([76.0, 36.0, 74.0])
M4_SLATE = np.array([34.0, 54.0, 64.0])         # Dark Plaza Slate
M4_NOIR_SHADOW = np.array([13.0, 25.0, 34.0])   # Deep Moody Atmospheric Shadow #0D1922
M4_SMOKE = np.array([28.0, 42.0, 52.0])         # Atmospheric Smoke Mist
M4_INK = np.array([14.0, 21.0, 28.0])

M4_RICH = np.array([M4_PINK, M4_CORAL, M4_MARIGOLD, M4_SUN, M4_TEAL, M4_SEAFOAM, M4_OXBLOOD, M4_SLATE])


def rgb_to_hsv_np(rgb):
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


def build_smoke_field(H, W, rng):
    """Multi-octave wispy atmospheric smoke / dusk haze field (0..1)."""
    s1 = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=(26.0, 48.0))
    s2 = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=(12.0, 22.0))
    s3 = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=(5.0, 9.0))
    smoke = 0.55 * s1 + 0.30 * s2 + 0.15 * s3
    smoke = (smoke - smoke.min()) / (smoke.max() - smoke.min() + 1e-6)
    return np.clip((smoke - 0.32) * 1.9, 0.0, 1.0)


def apply_gritty_cinema_relighting(img_rgb, fg_mask, bg_rgb, rng, relight_strength=1.0, unify_paper=True, add_smoke=True):
    """
    v7 Gritty Atmospheric Neo-Noir / Sicario Cinema Relighting + M4 Luis Barragán Colorimetry:
      1. Harsh directional side-key chiaroscuro (upper-left blazing key -> deep moody right/lower shadow)
      2. Razor-sharp backlit golden-amber & bougainvillea rim-light halo along sunlit silhouette edges
      3. Dramatic lower-body shadow grounding & moody atmospheric smoke/dusk mist
      4. Punchy Neo-Noir film S-curve (0.085) + deep velvety Coastal-Midnight shadow floor (#0D1922)
      5. Selective M4 palette cohesion + exact seamless #F3EBDA outer borders + 35mm gritty grain & halation
    """
    H, W, _ = img_rgb.shape
    out = img_rgb.copy()
    fg_f = gaussian_filter(fg_mask.astype(np.float32), sigma=2.5)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # 1. Exact Seamless Travertine Cream (#F3EBDA) Background (zero rectangular border seams on box/cards!)
    if unify_paper:
        bg_only = np.clip(1.0 - fg_f, 0.0, 1.0)[:, :, None]
        out = out + (M4_CREAM[None, None, :] - bg_rgb[None, None, :]) * bg_only * 0.94

    # 2. Dramatic Chiaroscuro Side-Key Lighting Field (Harsh raking light from left-upper-left!)
    #    Center the terminator right across the subject's horizontal center of mass so half of face/body
    #    catches blazing sunlit rim/key while the opposite side plunges into gritty moody noir shadow!
    fg_xs = np.where(fg_mask)[1]
    fg_ys = np.where(fg_mask)[0]
    cx_fg = float(np.median(fg_xs)) if len(fg_xs) else W * 0.5
    fg_x_span = max(140.0, float(np.percentile(fg_xs, 95) - np.percentile(fg_xs, 5))) if len(fg_xs) else W * 0.6
    fg_y_min = float(np.percentile(fg_ys, 2)) if len(fg_ys) else H * 0.15
    fg_y_max = float(np.percentile(fg_ys, 98)) if len(fg_ys) else H * 0.95
    fg_h = max(140.0, fg_y_max - fg_y_min)

    # Raking side-light coordinate (-1 on shadow right side, +1 on sunlit left side)
    u_x = (cx_fg - xx) / (fg_x_span * 0.46)
    u_y = ((fg_y_min + fg_h * 0.32) - yy) / (fg_h * 0.68)
    chiaro = np.clip(u_x * 0.82 + u_y * 0.45, -1.25, 1.15)

    # Lower-body atmospheric shadow falloff (darker, heavier cinematic weight near waist/bottom)
    lower_falloff = np.clip((yy - (fg_y_min + fg_h * 0.48)) / (fg_h * 0.55), 0.0, 1.0) ** 1.35

    # Silhouette 2.5D outward normal for razor-sharp backlit rim-light!
    fg_blur = gaussian_filter(fg_mask.astype(np.float32), sigma=8.5)
    snx = -sobel(fg_blur, axis=1)
    sny = -sobel(fg_blur, axis=0)
    sn_norm = np.hypot(snx, sny) + 1e-5
    snx /= sn_norm
    sny /= sn_norm
    sun_dot = snx * (-0.82) + sny * (-0.57)

    dist_in = distance_transform_edt(fg_mask)
    rim_band = np.exp(-((dist_in - 2.0) / 6.0) ** 2) * fg_mask
    sun_rim = gaussian_filter(np.clip(sun_dot, 0.0, 1.0) * rim_band, sigma=1.4) * relight_strength
    cool_rim = gaussian_filter(np.clip(-sun_dot, 0.0, 1.0) * rim_band, sigma=2.2) * relight_strength

    # Apply dramatic chiaroscuro:
    # - Overall subject exposure pulled slightly darker (-12%) for gritty moody weight
    # - Shadow side plunges dramatically deeper (-34%) into cool midnight-slate/oxblood gloom
    # - Sunlit side gets warm directional amber-gold key lift
    lit_w = np.clip(chiaro, 0.0, 1.0) * fg_f * relight_strength
    shad_w = np.clip(-chiaro, 0.0, 1.2) * fg_f * relight_strength
    low_w = lower_falloff * fg_f * relight_strength

    # Base moody darkening on subject + strong directional shadow sculpting
    darken_r = 1.0 - 0.10 * fg_f * relight_strength - 0.34 * shad_w - 0.20 * low_w + 0.14 * lit_w
    darken_g = 1.0 - 0.13 * fg_f * relight_strength - 0.30 * shad_w - 0.18 * low_w + 0.07 * lit_w
    darken_b = 1.0 - 0.11 * fg_f * relight_strength - 0.20 * shad_w - 0.13 * low_w - 0.04 * lit_w

    out[:, :, 0] = out[:, :, 0] * np.clip(darken_r, 0.35, 1.24) + lit_w * 11.0
    out[:, :, 1] = out[:, :, 1] * np.clip(darken_g, 0.38, 1.15) + lit_w * 4.5 + shad_w * 3.0
    out[:, :, 2] = out[:, :, 2] * np.clip(darken_b, 0.44, 1.08) - lit_w * 5.0 + shad_w * 11.5

    # Razor-sharp blazing golden-amber sunlit rim-light + subtle moody coastal-teal rim on shadow edge!
    out[:, :, 0] += sun_rim * 52.0 - cool_rim * 6.0
    out[:, :, 1] += sun_rim * 30.0 + cool_rim * 14.0
    out[:, :, 2] += sun_rim * 5.0 + cool_rim * 24.0
    out = np.clip(out, 0.0, 255.0)

    # 3. Punchy Neo-Noir Filmic S-Curve + Deep Atmospheric Shadow Floor (#0D1922)
    norm = out / 255.0
    s_curve = norm - 0.082 * np.sin(2.0 * math.pi * norm)
    curve_w = (0.06 + 0.94 * fg_f)[:, :, None]
    out = (norm * (1.0 - curve_w) + s_curve * curve_w) * 255.0

    lum2 = 0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2]
    deep_shad = np.clip((98.0 - lum2) / 98.0, 0.0, 1.0) ** 1.55 * fg_f * relight_strength
    bright_hi = np.clip((lum2 - 150.0) / 105.0, 0.0, 1.0) ** 1.35 * fg_f * relight_strength

    # Infuse deep moody Coastal-Midnight shadow tone (#0D1922)
    out = out * (1.0 - deep_shad[:, :, None] * 0.36) + M4_NOIR_SHADOW[None, None, :] * (deep_shad[:, :, None] * 0.36)
    # Warm golden-hour highlight kiss on sunlit peaks
    out[:, :, 0] += bright_hi * 14.0
    out[:, :, 1] += bright_hi * 6.5
    out[:, :, 2] -= bright_hi * 6.0
    out = np.clip(out, 0.0, 255.0)

    # 4. Selective M4 Luis Barragán Hue & Gritty Contrast Cohesion (Foreground Only)
    h, s, v = rgb_to_hsv_np(out)
    # Keep gritty cinematic richness: slight vibrance on key accents without looking candy-bright
    vibrance = (1.0 - s) * 0.14 * fg_f * relight_strength
    s_new = np.clip(s * (1.0 + vibrance), 0.0, 0.94)

    teal_mask = ((h >= 165.0) & (h <= 232.0)) & (s > 0.14) & fg_mask
    h = np.where(teal_mask, h * 0.70 + 194.0 * 0.30, h)
    s_new = np.where(teal_mask, np.clip(s_new * 1.12, 0.0, 0.92), s_new)

    pink_mask = ((h >= 305.0) | (h <= 6.0)) & (s > 0.22) & (v > 0.22) & fg_mask
    h_pink_dist = ((336.0 - h + 180.0) % 360.0) - 180.0
    h = np.where(pink_mask, (h + h_pink_dist * 0.26) % 360.0, h)
    s_new = np.where(pink_mask, np.clip(s_new * 1.08, 0.0, 0.94), s_new)

    gold_mask = ((h >= 22.0) & (h <= 55.0)) & (s > 0.28) & (v > 0.40) & fg_mask
    h = np.where(gold_mask, h * 0.76 + 36.0 * 0.24, h)
    s_new = np.where(gold_mask, np.clip(s_new * 1.10, 0.0, 0.95), s_new)

    graded = hsv_to_rgb_np(h, s_new, v)
    out = out * (1.0 - fg_f[:, :, None]) + graded * fg_f[:, :, None]

    # 5. Subtle 35mm Warm Specular Halation (Backlit Cinema Lens Bloom on Sunlit Peaks)
    spec_mask = np.clip((lum2 - 190.0) / 65.0, 0.0, 1.0) * fg_f
    halo_r = gaussian_filter(out[:, :, 0] * spec_mask, sigma=8.0)
    halo_g = gaussian_filter(out[:, :, 1] * spec_mask, sigma=8.0)
    halo_b = gaussian_filter(out[:, :, 2] * spec_mask, sigma=8.0)
    out[:, :, 0] += halo_r * 0.16 * relight_strength
    out[:, :, 1] += halo_g * 0.09 * relight_strength
    out[:, :, 2] += halo_b * 0.03 * relight_strength

    # 6. Atmospheric Dusk Smoke / Mist Grounding (Softly drifting across lower 32% of subject!)
    if add_smoke:
        smoke = build_smoke_field(H, W, rng)
        smoke_zone = np.clip((yy - (fg_y_min + fg_h * 0.56)) / (fg_h * 0.44), 0.0, 1.0) ** 1.3
        # Keep outer 24px edges pure cream so cards never show harsh horizontal cuts
        edge_safe = np.clip(np.minimum(xx / 28.0, (W - 1.0 - xx) / 28.0), 0.0, 1.0)
        near_fg = gaussian_filter(binary_dilation(fg_mask, iterations=22).astype(np.float32), sigma=18.0)
        smoke_a = smoke * smoke_zone * near_fg * edge_safe * 0.34 * relight_strength
        # Moody twilight mist color (warm sunlit haze on left, cool slate mist on right)
        mist_col = np.where(
            (chiaro > 0.1)[:, :, None],
            np.array([158.0, 134.0, 118.0])[None, None, :],
            M4_SMOKE[None, None, :],
        )
        out = out * (1.0 - smoke_a[:, :, None]) + mist_col * smoke_a[:, :, None]

    return np.clip(out, 0.0, 255.0)


def kuwahara_planar_paint(img_rgb, radius=5):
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
    fine = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=0.75)
    mid = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=2.5)
    coarse = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=7.0)
    h_fiber = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=(0.6, 5.5))
    v_fiber = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=(5.5, 0.6))
    paper = 0.35 * fine + 0.36 * mid + 0.15 * coarse + 0.08 * h_fiber + 0.06 * v_fiber
    paper /= (np.std(paper) + 1e-6)
    return paper


def draw_expressive_ink_overshoots(canvas, fg_mask, head_y_end, gx, gy, grad_mag, rng, n_lines=36):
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
        steps = int(rng.integers(14, 30))
        step_len = rng.uniform(2.4, 3.8)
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

        col = (14, 24, 34) if rng.random() < 0.80 else (112, 24, 36)
        max_w = rng.uniform(1.8, 3.5)
        base_alpha = rng.uniform(125, 195)
        for j in range(len(pts) - 1):
            t = j / max(1, len(pts) - 2)
            taper = math.sin(t * math.pi) ** 0.65
            w = max(1, int(round(max_w * taper)))
            a = int(np.clip(base_alpha * taper * rng.uniform(0.8, 1.0), 15, 220))
            draw.line([pts[j], pts[j + 1]], fill=(col[0], col[1], col[2], a), width=w)

    ov = np.asarray(overlay, dtype=np.float32)
    a = ov[:, :, 3:4] / 255.0
    canvas[:] = canvas * (1.0 - a) + ov[:, :, :3] * a


def add_bold_spatter(canvas, hmap, fg_mask, head_y_end, rng, n_clusters=14):
    H, W, _ = canvas.shape
    body_fg = fg_mask.copy()
    body_fg[:head_y_end, :] = False
    outer_ring = binary_dilation(body_fg, iterations=52) & (~binary_erosion(body_fg, iterations=6))
    outer_ring[:head_y_end, :] = False
    ys, xs = np.where(outer_ring)
    if len(ys) < 40:
        return

    palette = [M4_NOIR_SHADOW, M4_PINK, M4_MARIGOLD, M4_TEAL, M4_OXBLOOD]
    probs = [0.30, 0.24, 0.20, 0.14, 0.12]

    for _ in range(n_clusters):
        idx = rng.integers(0, len(ys))
        cy, cx = float(ys[idx]), float(xs[idx])
        col = palette[rng.choice(len(palette), p=probs)]
        ang = rng.uniform(-0.68, -0.12) if cx > W * 0.5 else rng.uniform(math.pi + 0.12, math.pi + 0.68)
        n_dots = int(rng.integers(5, 11))
        for _ in range(n_dots):
            dist = rng.exponential(20.0)
            spread = rng.normal(0.0, 9.0)
            px = cx + math.cos(ang) * dist - math.sin(ang) * spread
            py = cy + math.sin(ang) * dist + math.cos(ang) * spread
            if py < head_y_end - 25:
                continue
            rad = rng.uniform(1.3, 4.4)
            if rad > 3.2 and rng.random() < 0.55:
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
            elong = rng.uniform(1.15, 2.3)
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
    backdrop_swipes=4,
    unify_paper=True,
    add_smoke=True,
):
    """Run the saved Cartel City v7 Gritty Atmospheric Relighting, M4 Colorimetry & Mixed-Media Overpainting Engine."""
    rng = np.random.default_rng(seed)
    raw = np.asarray(Image.open(in_path).convert("RGB"), dtype=np.float32)
    H, W, _ = raw.shape
    hmap = np.zeros((H, W), dtype=np.float32)

    corners = np.concatenate([
        raw[:40, :40].reshape(-1, 3),
        raw[:40, -40:].reshape(-1, 3),
    ], axis=0)
    bg_rgb = np.median(corners, axis=0)

    bg_dist = np.linalg.norm(raw - bg_rgb[None, None, :], axis=2)
    fg_mask = bg_dist > 20.0
    fg_mask = binary_dilation(fg_mask, iterations=2)
    fg_mask = binary_erosion(fg_mask, iterations=2)

    # STAGE A — GRITTY ATMOSPHERIC CINEMA RELIGHTING & M4 COLORIMETRY
    orig = apply_gritty_cinema_relighting(
        raw, fg_mask, bg_rgb, rng, relight_strength=relight_strength, unify_paper=unify_paper, add_smoke=add_smoke
    )
    canvas = orig.copy()

    fg_ys = np.where(fg_mask)[0]
    fg_y_min = int(np.percentile(fg_ys, 1)) if len(fg_ys) else int(H * 0.1)
    fg_y_max = int(np.percentile(fg_ys, 99)) if len(fg_ys) else H
    fg_h = max(100, fg_y_max - fg_y_min)
    head_y_end = int(min(H - 1, fg_y_min + fg_h * head_frac))

    # Two-Scale Structure Tensor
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

    ink_strength = np.clip((58.0 - lum) / 42.0, 0.0, 1.0) * fg_mask
    ink_line_mask = gaussian_filter(ink_strength, sigma=0.55)

    yy_grid, xx_grid = np.mgrid[0:H, 0:W]
    head_region = (yy_grid >= fg_y_min) & (yy_grid <= head_y_end)

    hi_grad = grad_mag > np.percentile(grad_mag[fg_mask], 76)
    micro_feature_lock = head_region & binary_dilation(hi_grad, iterations=3)
    dark_near = binary_dilation(lum < 48, iterations=6)
    bright_in_dark = head_region & (lum > 175) & dark_near
    micro_feature_lock = micro_feature_lock | binary_dilation(bright_in_dark, iterations=3)

    R, G, B = orig[:, :, 0], orig[:, :, 1], orig[:, :, 2]
    cmax = np.max(orig, axis=2)
    cmin = np.min(orig, axis=2)
    sat = (cmax - cmin) / (cmax + 1e-5)
    skin_like = (R > B + 8.0) & (R > 42.0) & (lum > 38.0) & (lum < 235.0) & (sat < 0.74)
    smooth_grad = grad_mag < np.percentile(grad_mag[fg_mask], 64)
    smooth_face_planes = head_region & fg_mask & skin_like & smooth_grad & (~micro_feature_lock)

    micro_safe = gaussian_filter((~micro_feature_lock).astype(np.float32), sigma=2.2)
    fg_soft = gaussian_filter(binary_dilation(fg_mask, iterations=3).astype(np.float32), sigma=2.0)
    ink_avoid = np.clip(1.0 - ink_line_mask * 0.80, 0.16, 1.0)
    face_plane_mask = gaussian_filter(smooth_face_planes.astype(np.float32), sigma=3.0) * micro_safe * ink_avoid
    body_only_mask = gaussian_filter((yy_grid > head_y_end - 18).astype(np.float32), sigma=10.0)
    body_internal_mask = micro_safe * fg_soft * ink_avoid

    # PASS 0A — Kuwahara Planar Simplification
    planar = kuwahara_planar_paint(orig, radius=5)
    smooth_blend = np.where(head_region, face_plane_mask * 0.72, body_internal_mask * 0.58)
    canvas = canvas * (1.0 - smooth_blend[:, :, None]) + planar * smooth_blend[:, :, None]

    # PASS 0B–0D — Sculptural Master-Painter Facial Planes + Gritty Chromatic Glazes
    ys_f, xs_f = np.where(smooth_face_planes)
    if len(ys_f) > 30:
        n_skin_sweeps = int(np.clip(len(ys_f) / 170.0, 48, 175) * intensity)
        scale_f = 1.35 if len(ys_f) > 60000 else 1.0
        for _ in range(n_skin_sweeps):
            idx = rng.integers(0, len(ys_f))
            cy, cx = int(ys_f[idx]), int(xs_f[idx])
            ang = -float(theta_face_deg[cy, cx]) + rng.uniform(-7.0, 7.0)
            length = rng.uniform(26, 58) * scale_f
            width = rng.uniform(13, 26) * scale_f

            y0, y1 = max(0, cy - 5), min(H, cy + 6)
            x0, x1 = max(0, cx - 5), min(W, cx + 6)
            base_col = np.mean(planar[y0:y1, x0:x1], axis=(0, 1))
            l_val = lum[cy, cx]

            r_pick = rng.random()
            if l_val > 152:
                target = M4_SUN if r_pick < 0.58 else (M4_HIGHLIGHT if r_pick < 0.85 else M4_CORAL)
                col = base_col * 0.68 + target * 0.32
            elif l_val < 96:
                target = M4_NOIR_SHADOW if r_pick < 0.35 else (M4_TEAL if r_pick < 0.70 else M4_PLUM)
                col = base_col * 0.66 + target * 0.34
            else:
                if r_pick < 0.40:
                    col = base_col * 0.74 + M4_BLUSH * 0.26
                elif r_pick < 0.74:
                    col = base_col * 0.74 + M4_MARIGOLD * 0.26
                else:
                    col = base_col * 0.74 + M4_OXBLOOD * 0.26

            col = np.clip(col + rng.uniform(-6, 8, size=3), 0, 255)
            a_s, h_s = make_brush_stamp(length, width, rng, mode="skin_plane")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.38, 0.66), relief_scale=1.5, mask=face_plane_mask)

        # Sunlit Impasto Palette-Knife Slabs on Lit Brows & Cheekbones
        lit_skin = smooth_face_planes & (lum > np.percentile(lum[smooth_face_planes], 74))
        ys_ls, xs_ls = np.where(lit_skin)
        if len(ys_ls) > 15:
            n_impasto_face = int(np.clip(len(ys_ls) / 680.0, 10, 26) * intensity)
            for _ in range(n_impasto_face):
                idx = rng.integers(0, len(ys_ls))
                cy, cx = int(ys_ls[idx]), int(xs_ls[idx])
                ang = -float(theta_face_deg[cy, cx]) + rng.uniform(-5.0, 5.0)
                base_col = planar[cy, cx]
                col = base_col * 0.45 + (M4_SUN if rng.random() < 0.65 else M4_HIGHLIGHT) * 0.55
                a_s, h_s = make_brush_stamp(rng.uniform(20, 42) * scale_f, rng.uniform(7, 13) * scale_f, rng, mode="knife")
                a_r, h_r = rotate_stamp(a_s, h_s, ang)
                composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.52, 0.82), relief_scale=2.2, mask=face_plane_mask)

        # Deep Coastal-Teal Shadow Glaze on Dark Side of Jaw/Temple
        shad_skin = smooth_face_planes & (lum < np.percentile(lum[smooth_face_planes], 36))
        ys_ss, xs_ss = np.where(shad_skin)
        if len(ys_ss) > 15:
            n_cool_glaze = int(np.clip(len(ys_ss) / 560.0, 8, 22) * intensity)
            for _ in range(n_cool_glaze):
                idx = rng.integers(0, len(ys_ss))
                cy, cx = int(ys_ss[idx]), int(xs_ss[idx])
                ang = -float(theta_face_deg[cy, cx]) + rng.uniform(-6.0, 6.0)
                base_col = planar[cy, cx]
                col = base_col * 0.52 + (M4_TEAL if rng.random() < 0.62 else M4_NOIR_SHADOW) * 0.48
                a_s, h_s = make_brush_stamp(rng.uniform(22, 46) * scale_f, rng.uniform(10, 20) * scale_f, rng, mode="skin_plane")
                a_r, h_r = rotate_stamp(a_s, h_s, ang)
                composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.32, 0.54), relief_scale=1.2, mask=face_plane_mask)

    # PASS 1 — Restrained Studio Backdrop Swipes (Behind Lower Shoulders)
    if backdrop_swipes > 0:
        bg_only_mask = gaussian_filter((~fg_mask).astype(np.float32), sigma=2.5) * body_only_mask
        bg_band = (~fg_mask) & binary_dilation(fg_mask, iterations=85)
        bg_band[:head_y_end + 15, :] = False
        ys_bg, xs_bg = np.where(bg_band)
        if len(ys_bg) > 100:
            backdrop_colors = [M4_PINK, M4_MARIGOLD, M4_TEAL, M4_OXBLOOD]
            for k in range(backdrop_swipes):
                idx = rng.integers(0, len(ys_bg))
                cy, cx = int(ys_bg[idx]), int(xs_bg[idx])
                col = backdrop_colors[k % len(backdrop_colors)]
                ang = rng.uniform(24.0, 38.0) if cx > W * 0.5 else rng.uniform(-38.0, -24.0)
                a_s, h_s = make_brush_stamp(rng.uniform(120, 220), rng.uniform(32, 58), rng, mode="drybrush")
                a_r, h_r = rotate_stamp(a_s, h_s, ang)
                composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.30, 0.50), relief_scale=1.1, mask=bg_only_mask)

    # PASS 2 — Bold Broken-Color Flat-Brush Gouache Planes (Jackets, Hair, Hats)
    body_ok = fg_mask & (~micro_feature_lock) & (~smooth_face_planes)
    ys_b, xs_b = np.where(body_ok)
    if len(ys_b) > 0:
        for _ in range(int(420 * intensity)):
            idx = rng.integers(0, len(ys_b))
            cy, cx = int(ys_b[idx]), int(xs_b[idx])
            in_head = bool(head_region[cy, cx])
            ang = -float(theta_fine_deg[cy, cx]) + rng.uniform(-12.0, 12.0)
            length = rng.uniform(24, 48) if in_head else rng.uniform(46, 106)
            width = rng.uniform(9, 17) if in_head else rng.uniform(15, 30)

            y0, y1 = max(0, cy - 4), min(H, cy + 5)
            x0, x1 = max(0, cx - 4), min(W, cx + 5)
            base_col = np.mean(planar[y0:y1, x0:x1], axis=(0, 1))
            l_val = lum[cy, cx]

            if l_val > 148:
                target = M4_SUN if rng.random() < 0.58 else M4_HIGHLIGHT
                col = base_col * 0.62 + target * 0.38 + rng.uniform(-8, 12, size=3)
            elif l_val < 68:
                target = [M4_NOIR_SHADOW, M4_SLATE, M4_TEAL, M4_OXBLOOD][rng.integers(0, 4)]
                col = base_col * 0.56 + target * 0.44 + rng.uniform(-10, 6, size=3)
            else:
                v_shift = rng.choice([-1.0, 1.0]) * rng.uniform(14.0, 26.0)
                c_jitter = np.array([rng.uniform(-14, 18), rng.uniform(-12, 12), rng.uniform(-14, 18)])
                col = base_col + v_shift + c_jitter
            col = np.clip(col, 0, 255)

            a_s, h_s = make_brush_stamp(length, width, rng, mode="flat_gouache")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            op = rng.uniform(0.36, 0.58) if in_head else rng.uniform(0.52, 0.80)
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, op, relief_scale=1.35, mask=body_internal_mask)

    clothing_ok = fg_mask & (~head_region) & (sat > 0.12)
    ys_c, xs_c = np.where(clothing_ok)
    if len(ys_c) > 0:
        for _ in range(int(130 * intensity)):
            idx = rng.integers(0, len(ys_c))
            cy, cx = int(ys_c[idx]), int(xs_c[idx])
            pix = planar[cy, cx]
            dists = np.linalg.norm(M4_RICH - pix[None, :], axis=1)
            order = np.argsort(dists)
            pick_i = order[0] if rng.random() < 0.68 else order[1]
            if dists[pick_i] > 175:
                continue
            m4_col = M4_RICH[pick_i]
            # Preserve moody dark lighting on shadowed clothing!
            l_ratio = np.clip(lum[cy, cx] / 130.0, 0.45, 1.15)
            col = np.clip((pix * 0.25 + m4_col * 0.75) * l_ratio, 0, 255)
            ang = -float(theta_fine_deg[cy, cx]) + rng.uniform(-12.0, 12.0)
            length = rng.uniform(38, 88)
            width = rng.uniform(12, 24)
            r_m = rng.random()
            mode = "flat_gouache" if r_m < 0.45 else ("knife" if r_m < 0.75 else "pastel")
            a_s, h_s = make_brush_stamp(length, width, rng, mode=mode)
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.50, 0.80), relief_scale=1.6, mask=body_internal_mask)

    # Expressive oil-pastel tooth accents on hair & lapels
    hair_and_body_edges = fg_mask & (~micro_feature_lock) & (~smooth_face_planes) & (grad_mag > np.percentile(grad_mag[fg_mask], 54))
    ys_p, xs_p = np.where(hair_and_body_edges)
    if len(ys_p) > 0:
        for _ in range(int(80 * intensity)):
            idx = rng.integers(0, len(ys_p))
            cy, cx = int(ys_p[idx]), int(xs_p[idx])
            in_head = bool(head_region[cy, cx])
            l_val = lum[cy, cx]
            col = (M4_SUN if rng.random() < 0.60 else M4_PINK) if l_val > 125 else (M4_TEAL if rng.random() < 0.55 else M4_OXBLOOD)
            ang = -float(theta_fine_deg[cy, cx]) + rng.uniform(-8.0, 8.0)
            length = rng.uniform(18, 36) if in_head else rng.uniform(28, 64)
            width = rng.uniform(5.0, 9.0) if in_head else rng.uniform(7.5, 14.0)
            a_s, h_s = make_brush_stamp(length, width, rng, mode="pastel")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.36, 0.64), relief_scale=1.35, mask=body_internal_mask)

    # PASS 3 — Selective Ink-Line Re-Assertion (Crisp Deep Noir Backbone!)
    ink_weight = np.where(head_region, 0.86, 0.74)
    ink_restore = (ink_line_mask * ink_weight)[:, :, None]
    canvas = canvas * (1.0 - ink_restore) + orig * ink_restore

    # PASS 4 — Razor-Sharp Impasto Palette-Knife Rim-Lights (Only on High-Luminance Lit Peaks!)
    rim_candidates = fg_mask & (~micro_feature_lock) & (~smooth_face_planes) & (lum > 142) & (grad_mag > np.percentile(grad_mag[fg_mask], 60))
    ys_h, xs_h = np.where(rim_candidates)
    if len(ys_h) > 0:
        for _ in range(int(110 * intensity)):
            idx = rng.integers(0, len(ys_h))
            cy, cx = int(ys_h[idx]), int(xs_h[idx])
            in_head = bool(head_region[cy, cx])
            pix = orig[cy, cx]
            ang = -float(theta_fine_deg[cy, cx]) + rng.uniform(-7.0, 7.0)
            length = rng.uniform(16, 30) if in_head else rng.uniform(26, 60)
            width = rng.uniform(5.0, 9.0) if in_head else rng.uniform(7.5, 15.0)
            r = rng.random()
            if r < 0.50:
                hi_col = pix * 0.18 + M4_SUN * 0.82
            elif r < 0.80:
                hi_col = pix * 0.18 + M4_HIGHLIGHT * 0.82
            else:
                hi_col = pix * 0.22 + M4_PINK * 0.78
            hi_col = np.clip(hi_col + 10.0, 0, 255)
            a_s, h_s = make_brush_stamp(length, width, rng, mode="knife")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            op = rng.uniform(0.55, 0.82) if in_head else rng.uniform(0.68, 0.94)
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, hi_col, op, relief_scale=2.2, mask=micro_safe)

    # PASS 5 — Coherent Artist Wrist-Angle Dry-Brush Sweeps (Shoulders/Lower Body)
    outer_contour = binary_dilation(fg_mask, iterations=4) & (~binary_erosion(fg_mask, iterations=6))
    outer_contour[:head_y_end, :] = False
    ys_e, xs_e = np.where(outer_contour)
    if len(ys_e) > 0:
        for _ in range(int(52 * intensity)):
            idx = rng.integers(0, len(ys_e))
            cy, cx = int(ys_e[idx]), int(xs_e[idx])
            y0, y1 = max(0, cy - 10), min(H, cy + 11)
            x0, x1 = max(0, cx - 10), min(W, cx + 11)
            patch = orig[y0:y1, x0:x1]
            pmask = fg_mask[y0:y1, x0:x1]
            col = np.median(patch[pmask], axis=0) if np.any(pmask) else M4_NOIR_SHADOW

            if rng.random() < 0.50:
                m4_pick = [M4_PINK, M4_MARIGOLD, M4_TEAL, M4_OXBLOOD, M4_NOIR_SHADOW][rng.integers(0, 5)]
                col = col * 0.25 + m4_pick * 0.75

            ang = rng.uniform(26.0, 42.0) if cx > W * 0.5 else rng.uniform(-42.0, -26.0)
            length = rng.uniform(68, 155)
            width = rng.uniform(22, 42)
            a_s, h_s = make_brush_stamp(length, width, rng, mode="drybrush")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            ox = cx + (10 if cx > W * 0.5 else -10) * rng.uniform(0.2, 1.0)
            oy = cy + rng.uniform(-6, 8)
            composite_stamp(canvas, hmap, ox, oy, a_r, h_r, col, rng.uniform(0.52, 0.80), relief_scale=1.45, mask=body_only_mask)

    # PASS 6 — Dip-Pen Overshoots + Hand-Flicked Spatter
    draw_expressive_ink_overshoots(canvas, fg_mask, head_y_end, gx, gy, grad_mag, rng, n_lines=int(34 * intensity))
    add_bold_spatter(canvas, hmap, fg_mask, head_y_end, rng, n_clusters=int(12 * intensity))

    # PASS 7 — Impasto Raking Light + Gritty 35mm Film Grain + 300gsm Arches Paper Tooth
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
    canvas[:, :, 2] += pink_shift * 5.0 + teal_shift * 7.0
    canvas[:, :, 1] += teal_shift * 4.5

    # Gritty 35mm cinema film grain (stronger in shadows & subject, gentle on clean paper)
    film_grain = rng.normal(0.0, 1.0, (H, W)).astype(np.float32)
    grain_w = np.where(fg_mask, 6.2, 1.6)
    canvas += (film_grain * grain_w)[:, :, None]

    # Tactile 300gsm cold-press Arches paper tooth (kept light on outer 28px border so seam blends invisibly!)
    paper = build_paper_texture(H, W, rng)
    border_fade = np.clip(
        np.minimum(
            np.minimum(xx_grid / 28.0, (W - 1.0 - xx_grid) / 28.0),
            np.minimum(yy_grid / 28.0, (H - 1.0 - yy_grid) / 28.0),
        ),
        0.0,
        1.0,
    )
    paper_strength = np.where(fg_mask, 4.8, 2.2 * border_fade)
    canvas[:, :, 0] += paper * paper_strength * 1.05
    canvas[:, :, 1] += paper * paper_strength * 0.98
    canvas[:, :, 2] += paper * paper_strength * 0.88

    out_img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
    out_img = out_img.filter(ImageFilter.UnsharpMask(radius=1.15, percent=52, threshold=2))
    out_img.save(out_path, optimize=True)
    print(f"[v7 GRITTY ATMOSPHERIC] {os.path.basename(out_path)} ({W}x{H}, face_px={len(ys_f)})")


def main():
    parser = argparse.ArgumentParser(description="Cartel City v7 Gritty Atmospheric Cinema Lighting & Mixed-Media Overpaint Engine")
    parser.add_argument("--input", type=str, help="Input PNG/JPG path")
    parser.add_argument("--output", type=str, help="Output PNG path")
    parser.add_argument("--seed", type=int, default=107)
    parser.add_argument("--intensity", type=float, default=1.0)
    parser.add_argument("--head-frac", type=float, default=0.40)
    parser.add_argument("--relight", type=float, default=1.0)
    parser.add_argument("--backdrop-swipes", type=int, default=4)
    parser.add_argument("--no-unify-paper", action="store_true")
    parser.add_argument("--no-smoke", action="store_true")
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
            add_smoke=not args.no_smoke,
        )


if __name__ == "__main__":
    main()
