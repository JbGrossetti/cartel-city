#!/usr/bin/env python3
"""
Cartel City — Procedural Indie Gouache & Mixed-Media Overpainting Engine (v3 Master Studio Pass)
Adds unmistakable, museum-grade physical paint touches in code ($0.00 API cost):
  1. Auto-detected per-character head/face protection (zero stray strokes over eyes, mouths, beards, or badges)
  2. Ink-preserving broken-color gouache brushwork (visible painterly strokes inside color planes while crisp hand-inked contours sing on top!)
  3. Coherent artist wrist-angle dry-brush sweeps strictly anchored to shoulders, jackets & lower edges (never floating near heads)
  4. Crisp palette-knife impasto rim-lights & warm sunlit highlights with physical paint-ridge relief
  5. Restrained, purposeful gouache spatter & dip-pen contour overshoots on clothing seams
  6. Impasto raking studio light + subtle risograph micro-register + 300gsm cold-press cotton paper tooth
"""

import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, sobel, binary_dilation, binary_erosion

# M4 Luis Barragán palette (RGB 0..255)
M4_CREAM = np.array([242.0, 234.0, 217.0])
M4_HIGHLIGHT = np.array([253.0, 247.0, 234.0])
M4_PINK = np.array([226.0, 82.0, 143.0])
M4_CORAL = np.array([240.0, 118.0, 128.0])
M4_MARIGOLD = np.array([233.0, 166.0, 59.0])
M4_SUN = np.array([250.0, 206.0, 110.0])
M4_TEAL = np.array([27.0, 106.0, 125.0])
M4_SEAFOAM = np.array([96.0, 174.0, 178.0])
M4_OXBLOOD = np.array([142.0, 30.0, 41.0])
M4_SLATE = np.array([43.0, 64.0, 73.0])
M4_INK = np.array([20.0, 27.0, 32.0])

M4_RICH = np.array([M4_PINK, M4_CORAL, M4_MARIGOLD, M4_SUN, M4_TEAL, M4_SEAFOAM, M4_OXBLOOD, M4_SLATE])


def make_brush_stamp(length, width, rng, mode="flat_gouache"):
    """Generate organic, tapered procedural physical brush/knife alpha & impasto height stamps."""
    L = max(12, int(length))
    W = max(6, int(width))
    y, x = np.mgrid[0:W, 0:L].astype(np.float32)
    u = x / max(1.0, L - 1.0)                 # 0..1 along stroke
    v = (y / max(1.0, W - 1.0)) * 2.0 - 1.0   # -1..1 across stroke

    # Slight organic hand-arc curvature along v so no stroke looks like a stiff ruler!
    curve = rng.uniform(-0.22, 0.22)
    v_bent = v - curve * ((u - 0.5) ** 2 - 0.12) * 3.0

    if mode == "knife":
        # Chisel-edge palette knife with tapered ends & thick paint ridge along edge
        taper = np.clip(np.sin(np.clip(u, 0.0, 1.0) * math.pi), 0.0, 1.0) ** 0.45
        edge_v = 1.0 - np.clip((np.abs(v_bent) - 0.72) / 0.28, 0.0, 1.0)
        skip = gaussian_filter(rng.random((W, L)).astype(np.float32), sigma=(0.7, 2.2))
        body = taper * edge_v * np.where(u > 0.65, np.clip((skip - 0.18) * 2.5, 0.0, 1.0), 0.90 + 0.10 * skip)
        ridge = 0.42 + 0.58 * np.exp(-((np.abs(v_bent) - 0.68) ** 2) / 0.04)
        alpha = np.clip(body, 0.0, 1.0)
        height = alpha * ridge
        return alpha, height

    elif mode == "drybrush":
        # Wide, tapering hog-bristle sweep (never a thin straight stick!)
        n_hairs = max(10, int(W * 0.85))
        hair_profile = np.zeros(W, dtype=np.float32)
        for _ in range(n_hairs):
            pos = rng.uniform(0.5, W - 1.5)
            amp = rng.uniform(0.42, 1.0)
            sig = rng.uniform(0.65, 1.45)
            hair_profile += amp * np.exp(-0.5 * ((np.arange(W) - pos) / sig) ** 2)
        hair_profile /= (hair_profile.max() + 1e-6)
        hair_2d = hair_profile[:, None] * np.ones((1, L), dtype=np.float32)

        # Expressive teardrop taper: full loaded start -> wispy feathered dry-brush tail
        lead = np.clip(u / 0.12, 0.0, 1.0) ** 0.55
        fade = np.clip(1.0 - (u ** 1.15), 0.0, 1.0)
        w_taper = 1.0 - 0.45 * (u ** 1.2)
        v_env = np.clip(1.0 - (np.abs(v_bent) / np.maximum(0.35, w_taper)) ** 2.4, 0.0, 1.0)
        grain = gaussian_filter(rng.random((W, L)).astype(np.float32), sigma=(0.55, 3.4))
        mask = np.clip((hair_2d * lead * fade - (0.12 + 0.42 * u) + grain * 0.44) * 2.4, 0.0, 1.0)
        alpha = np.clip(mask * v_env, 0.0, 1.0)
        height = alpha * (0.35 + 0.65 * hair_2d)
        return alpha, height

    elif mode == "slash":
        taper_u = np.maximum(0.0, np.sin(np.clip(u, 0.0, 1.0) * math.pi)) ** 0.65
        width_profile = np.exp(-((v_bent / (taper_u + 0.10)) ** 2) * 2.8)
        alpha = np.clip(width_profile * taper_u, 0.0, 1.0)
        height = alpha * 1.15
        return alpha, height

    else:
        # Expressive flat-brush gouache stroke with visible bristle grooves & organic ends
        n_hairs = max(8, int(W * 0.9))
        hair_profile = np.zeros(W, dtype=np.float32)
        for _ in range(n_hairs):
            pos = rng.uniform(0, W - 1)
            amp = rng.uniform(0.45, 1.0)
            sig = rng.uniform(0.6, 1.25)
            hair_profile += amp * np.exp(-0.5 * ((np.arange(W) - pos) / sig) ** 2)
        hair_profile = 0.40 + 0.60 * (hair_profile / (hair_profile.max() + 1e-6))

        start = np.clip(u / 0.12, 0.0, 1.0) ** 0.5
        end = np.clip((1.0 - u) / 0.25, 0.0, 1.0) ** 0.8
        v_env = np.clip(1.0 - (np.abs(v_bent) ** 3.8), 0.0, 1.0)
        tex = gaussian_filter(rng.random((W, L)).astype(np.float32), sigma=(0.55, 2.3))
        dry_exit = np.where(u > 0.70, np.clip((hair_profile[:, None] * 0.82 + tex * 0.45 - 0.34) * 2.2, 0.0, 1.0), 1.0)
        alpha = start * end * v_env * (0.70 + 0.30 * hair_profile[:, None]) * dry_exit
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
    """Authentic 300gsm cold-press cotton watercolor paper tooth."""
    fine = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=0.75)
    mid = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=2.4)
    coarse = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=6.5)
    h_fiber = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=(0.6, 5.5))
    v_fiber = gaussian_filter(rng.normal(0.0, 1.0, (H, W)).astype(np.float32), sigma=(5.5, 0.6))
    paper = 0.36 * fine + 0.36 * mid + 0.14 * coarse + 0.08 * h_fiber + 0.06 * v_fiber
    paper /= (np.std(paper) + 1e-6)
    return paper


def draw_expressive_ink_overshoots(canvas, fg_mask, head_y_end, gx, gy, grad_mag, rng, n_lines=32):
    """Confident hand-drawn dip-pen / charcoal overshoots strictly on clothing/shoulder contours."""
    H, W, _ = canvas.shape
    body_band = fg_mask.copy()
    body_band[:head_y_end, :] = False
    edge_zone = binary_dilation(body_band, iterations=3) & (~binary_erosion(body_band, iterations=14))
    strong = edge_zone & (grad_mag > np.percentile(grad_mag[fg_mask], 76))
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
        steps = int(rng.integers(12, 28))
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
                blend = 0.40 if s < steps * 0.72 else 0.05
                cur_dx = (1.0 - blend) * cur_dx + blend * dx
                cur_dy = (1.0 - blend) * cur_dy + blend * dy
                nrm = math.hypot(cur_dx, cur_dy) + 1e-6
                cur_dx /= nrm
                cur_dy /= nrm
            x += cur_dx * step_len
            y += cur_dy * step_len
            if x < 2 or x >= W - 2 or y < head_y_end or y >= H - 2:
                break
            pts.append((x, y))

        if len(pts) < 5:
            continue

        col = (20, 27, 33) if rng.random() < 0.84 else (105, 25, 36)
        max_w = rng.uniform(1.6, 3.2)
        base_alpha = rng.uniform(115, 185)
        for j in range(len(pts) - 1):
            t = j / max(1, len(pts) - 2)
            taper = math.sin(t * math.pi) ** 0.65
            w = max(1, int(round(max_w * taper)))
            a = int(np.clip(base_alpha * taper * rng.uniform(0.8, 1.0), 15, 210))
            draw.line([pts[j], pts[j + 1]], fill=(col[0], col[1], col[2], a), width=w)

    ov = np.asarray(overlay, dtype=np.float32)
    a = ov[:, :, 3:4] / 255.0
    canvas[:] = canvas * (1.0 - a) + ov[:, :, :3] * a


def add_bold_spatter(canvas, hmap, fg_mask, head_y_end, rng, n_clusters=12):
    """Artisanal hand-flicked gouache droplets strictly near shoulder/jacket energy zones."""
    H, W, _ = canvas.shape
    body_fg = fg_mask.copy()
    body_fg[:head_y_end, :] = False
    outer_ring = binary_dilation(body_fg, iterations=48) & (~binary_erosion(body_fg, iterations=6))
    outer_ring[:head_y_end, :] = False
    ys, xs = np.where(outer_ring)
    if len(ys) < 40:
        return

    palette = [M4_SLATE, M4_PINK, M4_MARIGOLD, M4_TEAL, M4_OXBLOOD]
    probs = [0.28, 0.27, 0.23, 0.12, 0.10]

    for _ in range(n_clusters):
        idx = rng.integers(0, len(ys))
        cy, cx = float(ys[idx]), float(xs[idx])
        col = palette[rng.choice(len(palette), p=probs)]
        # Coherent flick angle outward-upward (~30-45 deg)
        ang = rng.uniform(-0.65, -0.15) if cx > W * 0.5 else rng.uniform(math.pi + 0.15, math.pi + 0.65)
        n_dots = int(rng.integers(4, 11))
        for _ in range(n_dots):
            dist = rng.exponential(20.0)
            spread = rng.normal(0.0, 9.0)
            px = cx + math.cos(ang) * dist - math.sin(ang) * spread
            py = cy + math.sin(ang) * dist + math.cos(ang) * spread
            if py < head_y_end - 20:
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
            alpha = np.clip(1.0 - (d / rad) ** 2.4, 0.0, 1.0) * rng.uniform(0.65, 0.92)
            a3 = alpha[:, :, None]
            canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1.0 - a3) + col[None, None, :] * a3
            hmap[y0:y1, x0:x1] = np.maximum(hmap[y0:y1, x0:x1], alpha * 0.8)


def overpaint_image(in_path, out_path, seed=42, intensity=1.0, head_frac=0.40):
    rng = np.random.default_rng(seed)
    orig = np.asarray(Image.open(in_path).convert("RGB"), dtype=np.float32)
    H, W, _ = orig.shape
    canvas = orig.copy()
    hmap = np.zeros((H, W), dtype=np.float32)

    # 1. Sample exact travertine cream background from upper corners
    corners = np.concatenate([
        orig[:40, :40].reshape(-1, 3),
        orig[:40, -40:].reshape(-1, 3),
    ], axis=0)
    bg_rgb = np.median(corners, axis=0)

    bg_dist = np.linalg.norm(orig - bg_rgb[None, None, :], axis=2)
    fg_mask = bg_dist > 20.0
    fg_mask = binary_dilation(fg_mask, iterations=2)
    fg_mask = binary_erosion(fg_mask, iterations=2)

    # Auto-detect exact character vertical span so head/face protection works for EVERY framing!
    fg_ys = np.where(fg_mask)[0]
    fg_y_min = int(np.percentile(fg_ys, 1)) if len(fg_ys) else int(H * 0.1)
    fg_y_max = int(np.percentile(fg_ys, 99)) if len(fg_ys) else H
    fg_h = max(100, fg_y_max - fg_y_min)
    head_y_end = int(min(H - 1, fg_y_min + fg_h * head_frac))

    # 2. Luminance, gradient, and structure tensor orientation field
    lum = 0.299 * orig[:, :, 0] + 0.587 * orig[:, :, 1] + 0.114 * orig[:, :, 2]
    lum_s = gaussian_filter(lum, sigma=1.4)
    gx = sobel(lum_s, axis=1)
    gy = sobel(lum_s, axis=0)
    grad_mag = np.hypot(gx, gy)

    Jxx = gaussian_filter(gx * gx, sigma=5.5)
    Jxy = gaussian_filter(gx * gy, sigma=5.5)
    Jyy = gaussian_filter(gy * gy, sigma=5.5)
    theta_rad = 0.5 * np.arctan2(2.0 * Jxy, Jxx - Jyy) + (math.pi / 2.0)
    theta_deg = np.degrees(theta_rad)

    # Extract crisp dark comic ink linework so gouache fills sit UNDER/AROUND the ink like a real artist!
    ink_strength = np.clip((58.0 - lum) / 42.0, 0.0, 1.0) * fg_mask
    ink_line_mask = gaussian_filter(ink_strength, sigma=0.55)

    # Smart head/face protection mask:
    # - Above head_y_end: strongly protect facial features (eyes/mouth/nose/beard/cap star)
    # - Below head_y_end: full painterly freedom on jackets, collars, arms, sash, shoulders!
    yy_grid, xx_grid = np.mgrid[0:H, 0:W]
    head_region = (yy_grid >= fg_y_min) & (yy_grid <= head_y_end)
    edge_density = gaussian_filter((grad_mag > np.percentile(grad_mag[fg_mask], 64)).astype(np.float32), sigma=9.0)
    # Strictly lock almost all of the face interior; allow only subtle painterly texture on outer hair/hat/neck
    strict_face_lock = head_region & (edge_density > 0.14)
    strict_face_lock = binary_dilation(strict_face_lock, iterations=6)

    # Smooth float masks
    face_safe_mask = gaussian_filter((~strict_face_lock).astype(np.float32), sigma=5.0)
    body_only_mask = gaussian_filter((yy_grid > head_y_end - 18).astype(np.float32), sigma=10.0)
    fg_soft = gaussian_filter(binary_dilation(fg_mask, iterations=3).astype(np.float32), sigma=2.0)
    # Internal paint mask: inside subject, outside eyes/mouth/face core, gently reduced over dark ink lines
    ink_avoid = np.clip(1.0 - ink_line_mask * 0.72, 0.22, 1.0)
    internal_mask = face_safe_mask * fg_soft * ink_avoid

    cmax = np.max(orig, axis=2)
    cmin = np.min(orig, axis=2)
    sat = (cmax - cmin) / (cmax + 1e-5)

    # ------------------------------------------------------------------
    # PASS 1: Bold Broken-Color Flat-Brush Gouache Planes (Body, Jackets, Hair, Backdrop Blocks)
    # ------------------------------------------------------------------
    body_ok = fg_mask & (~strict_face_lock)
    ys_b, xs_b = np.where(body_ok)
    n_planes = int(420 * intensity)
    if len(ys_b) > 0:
        for _ in range(n_planes):
            idx = rng.integers(0, len(ys_b))
            cy, cx = int(ys_b[idx]), int(xs_b[idx])
            in_head = bool(head_region[cy, cx])
            ang = -float(theta_deg[cy, cx]) + rng.uniform(-14.0, 14.0)
            length = rng.uniform(22, 40) if in_head else rng.uniform(44, 96)
            width = rng.uniform(8, 14) if in_head else rng.uniform(14, 29)

            y0, y1 = max(0, cy - 4), min(H, cy + 5)
            x0, x1 = max(0, cx - 4), min(W, cx + 5)
            base_col = np.mean(orig[y0:y1, x0:x1], axis=(0, 1))
            l_val = lum[cy, cx]

            # Painterly broken-color temperature & value vibration
            if l_val > 155:
                target = M4_SUN if rng.random() < 0.55 else M4_HIGHLIGHT
                col = base_col * 0.66 + target * 0.34 + rng.uniform(-8, 12, size=3)
            elif l_val < 72:
                target = M4_SLATE if rng.random() < 0.68 else M4_OXBLOOD
                col = base_col * 0.60 + target * 0.40 + rng.uniform(-10, 8, size=3)
            else:
                v_shift = rng.choice([-1.0, 1.0]) * rng.uniform(12.0, 24.0)
                c_jitter = np.array([rng.uniform(-14, 18), rng.uniform(-12, 12), rng.uniform(-14, 16)])
                col = base_col + v_shift + c_jitter
            col = np.clip(col, 0, 255)

            a_s, h_s = make_brush_stamp(length, width, rng, mode="flat_gouache")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            op = rng.uniform(0.28, 0.48) if in_head else rng.uniform(0.50, 0.78)
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, op, relief_scale=1.25, mask=internal_mask)

    # ------------------------------------------------------------------
    # PASS 2: Vibrant M4 Barragán Color-Accent Gouache Slashes (Clothing & Color Blocks)
    # ------------------------------------------------------------------
    clothing_ok = fg_mask & (~head_region) & (sat > 0.14)
    ys_c, xs_c = np.where(clothing_ok)
    if len(ys_c) > 0:
        for _ in range(int(115 * intensity)):
            idx = rng.integers(0, len(ys_c))
            cy, cx = int(ys_c[idx]), int(xs_c[idx])
            pix = orig[cy, cx]
            dists = np.linalg.norm(M4_RICH - pix[None, :], axis=1)
            order = np.argsort(dists)
            pick_i = order[0] if rng.random() < 0.75 else order[1]
            if dists[pick_i] > 160:
                continue
            m4_col = M4_RICH[pick_i]
            col = pix * 0.28 + m4_col * 0.72
            ang = -float(theta_deg[cy, cx]) + rng.uniform(-12.0, 12.0)
            length = rng.uniform(36, 82)
            width = rng.uniform(12, 24)
            mode = "flat_gouache" if rng.random() < 0.65 else "knife"
            a_s, h_s = make_brush_stamp(length, width, rng, mode=mode)
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.50, 0.78), relief_scale=1.5, mask=internal_mask)

    # ------------------------------------------------------------------
    # PASS 3: Re-assert Crisp Original Indie Ink Linework Over Gouache Fills!
    # ------------------------------------------------------------------
    # Keeps faces, jackets, folds, and graphic-novel silhouettes razor-sharp while painted brushwork sings inside!
    ink_restore = (ink_line_mask * 0.78)[:, :, None]
    canvas = canvas * (1.0 - ink_restore) + orig * ink_restore

    # ------------------------------------------------------------------
    # PASS 4: Palette-Knife Impasto Rim-Lights & Sunlit Speculars (Over Ink!)
    # ------------------------------------------------------------------
    bright_edges = fg_mask & (~strict_face_lock) & (lum > 148) & (grad_mag > np.percentile(grad_mag[fg_mask], 58))
    ys_h, xs_h = np.where(bright_edges)
    if len(ys_h) > 0:
        for _ in range(int(120 * intensity)):
            idx = rng.integers(0, len(ys_h))
            cy, cx = int(ys_h[idx]), int(xs_h[idx])
            in_head = bool(head_region[cy, cx])
            pix = orig[cy, cx]
            ang = -float(theta_deg[cy, cx]) + rng.uniform(-8.0, 8.0)
            length = rng.uniform(14, 28) if in_head else rng.uniform(26, 60)
            width = rng.uniform(4.5, 8.5) if in_head else rng.uniform(7.5, 15.0)

            r = rng.random()
            if r < 0.45:
                hi_col = pix * 0.25 + M4_SUN * 0.75
            elif r < 0.82:
                hi_col = pix * 0.22 + M4_HIGHLIGHT * 0.78
            else:
                hi_col = pix * 0.30 + M4_CORAL * 0.70
            hi_col = np.clip(hi_col + 10.0, 0, 255)

            a_s, h_s = make_brush_stamp(length, width, rng, mode="knife")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            op = rng.uniform(0.48, 0.76) if in_head else rng.uniform(0.65, 0.90)
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, hi_col, op, relief_scale=2.0, mask=face_safe_mask)

    # Opaque gouache finishing specular slashes on sunlit lapels/hair/sunglasses rims (strictly avoiding eyes/mouth)
    hot_spots = fg_mask & (~strict_face_lock) & (lum > 188) & (grad_mag > np.percentile(grad_mag[fg_mask], 74))
    ys_s, xs_s = np.where(hot_spots)
    if len(ys_s) > 0:
        for _ in range(int(48 * intensity)):
            idx = rng.integers(0, len(ys_s))
            cy, cx = int(ys_s[idx]), int(xs_s[idx])
            ang = -float(theta_deg[cy, cx]) + rng.uniform(-6.0, 6.0)
            a_s, h_s = make_brush_stamp(rng.uniform(14, 34), rng.uniform(3.5, 6.8), rng, mode="slash")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            col = M4_HIGHLIGHT if rng.random() < 0.65 else M4_SUN
            composite_stamp(canvas, hmap, cx, cy, a_r, h_r, col, rng.uniform(0.68, 0.92), relief_scale=2.1, mask=face_safe_mask)

    # ------------------------------------------------------------------
    # PASS 5: Coherent Artist Wrist-Angle Dry-Brush Sweeps (Anchored to Shoulders/Body ONLY!)
    # ------------------------------------------------------------------
    outer_contour = binary_dilation(fg_mask, iterations=4) & (~binary_erosion(fg_mask, iterations=6))
    outer_contour[:head_y_end, :] = False  # NEVER next to head/ears/cheeks!
    ys_e, xs_e = np.where(outer_contour)
    if len(ys_e) > 0:
        for _ in range(int(56 * intensity)):
            idx = rng.integers(0, len(ys_e))
            cy, cx = int(ys_e[idx]), int(xs_e[idx])
            y0, y1 = max(0, cy - 10), min(H, cy + 11)
            x0, x1 = max(0, cx - 10), min(W, cx + 11)
            patch = orig[y0:y1, x0:x1]
            pmask = fg_mask[y0:y1, x0:x1]
            col = np.median(patch[pmask], axis=0) if np.any(pmask) else M4_SLATE

            if rng.random() < 0.52:
                m4_pick = [M4_PINK, M4_MARIGOLD, M4_TEAL, M4_OXBLOOD, M4_CORAL][rng.integers(0, 5)]
                col = col * 0.25 + m4_pick * 0.75

            # Unified expressive studio diagonal wrist flow (~32-44 deg upward sweep!)
            ang = rng.uniform(26.0, 44.0) if cx > W * 0.5 else rng.uniform(-44.0, -26.0)
            length = rng.uniform(68, 155)
            width = rng.uniform(22, 44)  # wide, painterly, zero skinny sticks!
            a_s, h_s = make_brush_stamp(length, width, rng, mode="drybrush")
            a_r, h_r = rotate_stamp(a_s, h_s, ang)
            # Keep anchored cleanly right on the silhouette edge (minimal outward offset)
            ox = cx + (10 if cx > W * 0.5 else -10) * rng.uniform(0.2, 1.0)
            oy = cy + rng.uniform(-6, 8)
            composite_stamp(canvas, hmap, ox, oy, a_r, h_r, col, rng.uniform(0.52, 0.80), relief_scale=1.35, mask=body_only_mask)

    # ------------------------------------------------------------------
    # PASS 6: Confident Dip-Pen Overshoots + Hand-Flicked Spatter (Body/Shoulders Only)
    # ------------------------------------------------------------------
    draw_expressive_ink_overshoots(canvas, fg_mask, head_y_end, gx, gy, grad_mag, rng, n_lines=int(34 * intensity))
    add_bold_spatter(canvas, hmap, fg_mask, head_y_end, rng, n_clusters=int(12 * intensity))

    # ------------------------------------------------------------------
    # PASS 7: Physical Impasto Raking Light + Subtle Riso Micro-Edge + 300gsm Cold-Press Paper
    # ------------------------------------------------------------------
    h_smooth = gaussian_filter(hmap, sigma=0.75)
    dhx = sobel(h_smooth, axis=1)
    dhy = sobel(h_smooth, axis=0)
    relief = (-0.72 * dhx - 0.72 * dhy)
    relief = np.clip(relief * 18.0, -22.0, 26.0)
    canvas += relief[:, :, None]

    # Subtle risograph off-register warmth along crisp ink lines
    edge_soft = np.clip(grad_mag / (np.percentile(grad_mag, 97) + 1e-5), 0.0, 1.0)
    pink_shift = np.roll(edge_soft, shift=(1, -2), axis=(0, 1)) * fg_mask
    teal_shift = np.roll(edge_soft, shift=(-1, 2), axis=(0, 1)) * fg_mask
    canvas[:, :, 0] += pink_shift * 9.0
    canvas[:, :, 2] += pink_shift * 4.5 + teal_shift * 5.0
    canvas[:, :, 1] += teal_shift * 3.5

    # 300gsm cold-press cotton watercolor paper tooth
    paper = build_paper_texture(H, W, rng)
    paper_strength = np.where(fg_mask, 5.0, 3.0)
    canvas[:, :, 0] += paper * paper_strength * 1.06
    canvas[:, :, 1] += paper * paper_strength * 0.98
    canvas[:, :, 2] += paper * paper_strength * 0.86

    out_img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
    out_img = out_img.filter(ImageFilter.UnsharpMask(radius=1.1, percent=52, threshold=2))
    out_img.save(out_path, optimize=True)
    print(f"[OVERPAINTED v3] {os.path.basename(out_path)} ({W}x{H}, head_y_end={head_y_end})")


if __name__ == "__main__":
    in_dir = "/home/antigravity/cartel-city/docs/brand-final/char-studies-nb2"
    out_dir = "/home/antigravity/cartel-city/docs/brand-final/char-studies-nb2-overpainted"
    os.makedirs(out_dir, exist_ok=True)

    # Tuned head_frac per composition (e.g. D3 is a macro portrait, D1 is a 2-height duo)
    files = [
        ("D1_low_angle_duo_swagger.png", 111, 0.46),
        ("D2_sunlit_street_kingpin.png", 222, 0.30),
        ("D3_graphic_block_shades.png", 333, 0.64),
        ("D4_commissioner_one_star.png", 404, 0.36),
        ("D5_mayor_velvet_menace.png", 555, 0.34),
        ("D6_godfather_modern_power.png", 666, 0.50),
    ]
    for fn, sd, hf in files:
        overpaint_image(os.path.join(in_dir, fn), os.path.join(out_dir, fn), seed=sd, intensity=1.0, head_frac=hf)
