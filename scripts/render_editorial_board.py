#!/usr/bin/env python3
"""
Cartel City — v10 TRUE M4 Luis Barragán Modernist Courtyard Atlas Board (300 DPI + Web Backdrop)
Directly realizes Concept M4 (M4_map_m4_barragan_plaza_atlas.jpg) as a razor-sharp,
playable 8x6 collector tabletop board (5400x3780px @ 300 DPI) + 1:1 Web App backdrop:
  - Pure architectural linework (1.2px Espresso Ink #1E1715 on warm Archival Limestone #EFE7D8) — ZERO chunky web boxes or drop shadows!
  - 4 bespoke 30° isometric axonometric Barragán Corner Haciendas (pink towers, sandstone terraces, arched porticos, Azul pools & palm groves)
  - 4 sculptural 3D mitered-perspective Oxblood Recessed Courtyard Banks (#8E1E29 / #5E1119 depth bevels)
  - Seamless unified 2x2 PLAZA CENTRAL (Deep Mineral Slate #324A54 stitched by interlocking Bougainvillea Pink #E2528F courtyard bands + dark corner triangles)
  - Authentic M4 mitered 3D recessed architectural courtyards across selected open lots (Sandstone, Apricot, Soft Peach & Bougainvillea Pink) + Azul pools + palm stars
  - Sweeping diagonal plank-hatched Wooden Coastal Promenade + 2 piers over Deep Coastal Navy bay
  - Ultra-clean M4 architectural ladder tracks along top & bottom margins (Weapons -> Oxblood Banks, Drugs -> Plaza Casinos) + minimal 5-Symbol bar
"""

import base64
import math
import os
from PIL import Image
from playwright.sync_api import sync_playwright

BASE = "/home/antigravity/cartel-city"
OUT_ROOT = os.path.join(BASE, "print-kit")
ART_RISO = os.path.join(BASE, "assets/art_riso")
PUBLIC_ART = os.path.join(BASE, "public/art")
ICONS = os.path.join(BASE, "assets/icons_riso")
FONTS = os.path.join(BASE, "public/fonts")


def b64(path: str, mime="image/png") -> str:
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode("ascii")


def palm_star(cx: float, cy: float, r: float = 7.0, col: str = "#1E1715") -> str:
    """Delicate architectural botanical palm frond icon matching Concept M4."""
    lines = [
        # Short subtle curved trunk stub
        f'<path d="M {cx:.1f},{cy+1:.1f} Q {cx-1.2:.1f},{cy+r*0.7:.1f} {cx-0.4:.1f},{cy+r*1.15:.1f}" fill="none" stroke="{col}" stroke-width="1.05" stroke-linecap="round"/>'
    ]
    for deg in (-155, -120, -85, -45, -10, 28, 165):
        ang = math.radians(deg)
        mx = cx + math.cos(ang) * (r * 0.55)
        my = cy + math.sin(ang) * (r * 0.55) - 1.1
        x2 = cx + math.cos(ang) * r
        y2 = cy + math.sin(ang) * r + 0.9
        lines.append(f'<path d="M {cx:.1f},{cy:.1f} Q {mx:.1f},{my:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{col}" stroke-width="1.05" stroke-linecap="round"/>')
    lines.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.2" fill="{col}"/>')
    return "".join(lines)


def recessed_courtyard_svg(x: float, y: float, w: float, h: float, c_top: str, c_left: str, c_floor: str, c_rim: str, c_inner_top: str, c_inner_left: str, pad: float = 15.0) -> str:
    """True M4 Luis Barragán 3D mitered-perspective recessed courtyard square!"""
    ox, oy, ow, oh = x + pad, y + pad, w - pad * 2, h - pad * 2
    rim = min(ow, oh) * 0.17
    ix, iy, iw, ih = ox + rim, oy + rim, ow - rim * 2, oh - rim * 2
    depth = min(iw, ih) * 0.24
    fx, fy, fw, fh = ix + depth, iy + depth, iw - depth, ih - depth
    return f'''
      <!-- Outer flat stucco terrace rim -->
      <rect x="{ox:.1f}" y="{oy:.1f}" width="{ow:.1f}" height="{oh:.1f}" fill="{c_rim}" stroke="#1E1715" stroke-width="1.2"/>
      <!-- Deep sunken courtyard interior -->
      <rect x="{ix:.1f}" y="{iy:.1f}" width="{iw:.1f}" height="{ih:.1f}" fill="{c_floor}" stroke="#1E1715" stroke-width="1.1"/>
      <!-- Perspective shadow wall: TOP inner bevel -->
      <polygon points="{ix:.1f},{iy:.1f} {ix+iw:.1f},{iy:.1f} {ix+iw:.1f},{fy:.1f} {fx:.1f},{fy:.1f}" fill="{c_inner_top}" stroke="#1E1715" stroke-width="0.9"/>
      <!-- Perspective shadow wall: LEFT inner bevel -->
      <polygon points="{ix:.1f},{iy:.1f} {fx:.1f},{fy:.1f} {fx:.1f},{iy+ih:.1f} {ix:.1f},{iy+ih:.1f}" fill="{c_inner_left}" stroke="#1E1715" stroke-width="0.9"/>
      <!-- Courtyard floor subtle line -->
      <rect x="{fx:.1f}" y="{fy:.1f}" width="{fw:.1f}" height="{fh:.1f}" fill="{c_floor}" stroke="#1E1715" stroke-width="0.7" opacity="0.95"/>
    '''


def iso_hacienda_svg(x: float, y: float, w: float, h: float, variant: int = 0) -> str:
    """True M4 30° isometric axonometric line-drawn Luis Barragán Hacienda Estate with Azul pool & palm grove!"""
    vx, vy, vw, vh = x + 6, y + 4, w - 12, h - 24
    if variant == 0:
        # Top-Left: Casa Norte (Pink tower + sandstone wing + rectangular azul pool + palms)
        body = '''
          <polygon points="88,82 146,52 174,68 116,98" fill="#56A3B0" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="94,82 145,56 167,68 116,94" fill="#77BDC9" opacity="0.55"/>
          <polygon points="154,48 176,36 194,46 172,58" fill="#56A3B0" stroke="#1E1715" stroke-width="1.3"/>
          <polygon points="56,36 98,14 134,34 92,56" fill="#DEC49E" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="92,56 134,34 134,58 92,80" fill="#BA976B" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="56,36 92,56 92,80 56,60" fill="#CCA97C" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="18,46 58,24 94,44 54,66" fill="#EB649C" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="18,46 54,66 54,102 18,82" fill="#E2528F" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="54,66 94,44 94,80 54,102" fill="#B8366D" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="62,74 72,69 72,88 62,93" fill="#2A1C19"/>
          <polygon points="78,66 86,62 86,74 78,78" fill="#2A1C19"/>
          <polygon points="54,102 94,80 112,90 72,112" fill="#DEC49E" stroke="#1E1715" stroke-width="1.3"/>
        ''' + palm_star(148, 22, 6.2) + palm_star(165, 28, 6.2) + palm_star(182, 34, 5.8) + palm_star(34, 102, 6.0) + palm_star(148, 96, 5.8)
    elif variant == 1:
        # Top-Right: Casa Sol (Long arched pink portico + L-shaped turquoise pool + palm grove)
        body = '''
          <polygon points="18,74 78,44 104,58 66,78 88,90 62,104" fill="#56A3B0" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="26,74 78,48 96,58 58,78 78,89 60,98" fill="#77BDC9" opacity="0.5"/>
          <polygon points="78,16 146,52 178,36 110,0" fill="#DEC49E" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="78,16 146,52 146,88 78,52" fill="#E2528F" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="146,52 178,36 178,72 146,88" fill="#B5346A" stroke="#1E1715" stroke-width="1.4"/>
          <path d="M 88,57 L 88,42 Q 94,37 100,47 L 100,63 Z" fill="#2A1C19"/>
          <path d="M 108,68 L 108,53 Q 114,48 120,58 L 120,74 Z" fill="#2A1C19"/>
          <path d="M 128,78 L 128,63 Q 134,58 140,68 L 140,84 Z" fill="#2A1C19"/>
          <polygon points="154,78 184,62 198,70 168,86" fill="#E9A63B" stroke="#1E1715" stroke-width="1.3"/>
        ''' + palm_star(122, 96, 6.2) + palm_star(138, 102, 6.0) + palm_star(155, 94, 5.8) + palm_star(34, 34, 6.0) + palm_star(52, 24, 5.6)
    elif variant == 2:
        # Bottom-Left: Casa Palma (30° Isometric stepped pink & apricot Barragán tower + reflecting pool)
        body = '''
          <!-- Isometric Azul reflecting pool -->
          <polygon points="104,56 154,30 184,46 134,72" fill="#56A3B0" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="112,56 153,35 175,46 134,67" fill="#77BDC9" opacity="0.55"/>
          <!-- Isometric Terracotta side pavilion -->
          <polygon points="94,76 130,58 158,74 122,92" fill="#E9A63B" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="94,76 122,92 122,108 94,92" fill="#C9872A" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="122,92 158,74 158,90 122,108" fill="#A66A1D" stroke="#1E1715" stroke-width="1.4"/>
          <!-- Isometric Tall Bougainvillea Pink Monolith Tower -->
          <polygon points="22,36 62,16 98,34 58,54" fill="#EB649C" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="22,36 58,54 58,98 22,80" fill="#E2528F" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="58,54 98,34 98,78 58,98" fill="#B5346A" stroke="#1E1715" stroke-width="1.4"/>
          <!-- Apricot Roof Lantern -->
          <polygon points="38,24 62,12 82,22 58,34" fill="#F2B852" stroke="#1E1715" stroke-width="1.3"/>
          <polygon points="38,24 58,34 58,46 38,36" fill="#E9A63B" stroke="#1E1715" stroke-width="1.3"/>
          <polygon points="58,34 82,22 82,34 58,46" fill="#C48224" stroke="#1E1715" stroke-width="1.3"/>
          <!-- Minimalist architectural doorway -->
          <polygon points="68,68 78,63 78,86 68,91" fill="#2A1C19"/>
        ''' + palm_star(178, 26, 6.0) + palm_star(172, 84, 6.0) + palm_star(18, 96, 5.8) + palm_star(106, 22, 5.8)
    else:
        # Bottom-Right: Casa Mar (30° Isometric L-shaped waterfront villa on sunlit limestone bluff!)
        body = '''
          <!-- Private sea-bluff infinity pool -->
          <polygon points="22,64 68,40 94,54 48,78" fill="#56A3B0" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="29,64 67,44 86,54 48,74" fill="#77BDC9" opacity="0.55"/>
          <!-- Sandstone isometric L-wing -->
          <polygon points="62,24 102,4 136,22 96,42" fill="#DEC49E" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="62,24 96,42 96,74 62,56" fill="#CCA97C" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="96,42 136,22 136,54 96,74" fill="#B28E62" stroke="#1E1715" stroke-width="1.4"/>
          <!-- Iconic Bougainvillea Pink Coastal Wing -->
          <polygon points="96,42 138,20 176,40 134,62" fill="#EB649C" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="96,42 134,62 134,98 96,78" fill="#E2528F" stroke="#1E1715" stroke-width="1.4"/>
          <polygon points="134,62 176,40 176,76 134,98" fill="#B5346A" stroke="#1E1715" stroke-width="1.4"/>
          <!-- Apricot Sun Terrace -->
          <polygon points="68,78 96,64 126,80 98,94" fill="#E9A63B" stroke="#1E1715" stroke-width="1.3"/>
          <!-- Arched sea-view windows -->
          <path d="M 144,86 L 144,70 Q 150,64 156,68 L 156,80 Z" fill="#2A1C19"/>
          <path d="M 161,77 L 161,61 Q 166,56 171,60 L 171,72 Z" fill="#2A1C19"/>
        ''' + palm_star(30, 32, 6.0) + palm_star(48, 22, 5.8) + palm_star(184, 24, 5.8) + palm_star(34, 96, 5.8)
    return f'<svg x="{vx:.1f}" y="{vy:.1f}" width="{vw:.1f}" height="{vh:.1f}" viewBox="0 0 204 120" preserveAspectRatio="xMidYMid meet">{body}</svg>'


def build_true_m4_svg(w: int, h: int, cols=8, rows=6) -> str:
    """True M4 Luis Barragán Modernist Courtyard Atlas SVG aligned 1:1 with the 8x6 block grid!"""
    pad_x, pad_y = 20, 14
    gw = w - pad_x * 2
    gh = h - pad_y * 2
    cw = gw / cols
    ch = gh / rows

    def x_at(c):
        return pad_x + c * cw

    def y_at(r):
        return pad_y + r * ch

    px, py, pw, ph = x_at(3), y_at(2), cw * 2, ch * 2
    pcx, pcy = px + pw / 2, py + ph / 2

    # Diagonal Coastal Promenade geometry (bottom-right waterfront)
    bx1, by1 = x_at(3.25), h + 6
    bx2, by2 = w + 6, y_at(4.18)
    dx_b, dy_b = bx2 - bx1, by2 - by1
    blen = math.hypot(dx_b, dy_b)
    nx, ny = -dy_b / blen, dx_b / blen
    if ny < 0:
        nx, ny = -nx, -ny
    boardwalk_w = 24.0

    p1 = (bx1, by1)
    p2 = (bx2, by2)
    p3 = (bx2 + nx * boardwalk_w, by2 + ny * boardwalk_w)
    p4 = (bx1 + nx * boardwalk_w, by1 + ny * boardwalk_w)

    planks = []
    for i in range(58):
        t = i / 57
        sx = p1[0] + (p2[0] - p1[0]) * t
        sy = p1[1] + (p2[1] - p1[1]) * t
        planks.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{sx+nx*boardwalk_w:.1f}" y2="{sy+ny*boardwalk_w:.1f}" stroke="#1E1715" stroke-width="1.0" opacity="0.65"/>')

    piers = []
    for t_pier, plen in [(0.42, 50), (0.68, 56)]:
        mx = p4[0] + (p3[0] - p4[0]) * t_pier
        my = p4[1] + (p3[1] - p4[1]) * t_pier
        tx, ty = dx_b / blen, dy_b / blen
        q1 = (mx - tx * 8, my - ty * 8)
        q2 = (mx + tx * 8, my + ty * 8)
        q3 = (q2[0] + nx * plen, q2[1] + ny * plen)
        q4 = (q1[0] + nx * plen, q1[1] + ny * plen)
        piers.append(f'<polygon points="{q1[0]:.1f},{q1[1]:.1f} {q2[0]:.1f},{q2[1]:.1f} {q3[0]:.1f},{q3[1]:.1f} {q4[0]:.1f},{q4[1]:.1f}" fill="#C7966B" stroke="#1E1715" stroke-width="1.2"/>')
        for k in range(1, 6):
            kt = k / 6
            piers.append(f'<line x1="{q1[0]+(q4[0]-q1[0])*kt:.1f}" y1="{q1[1]+(q4[1]-q1[1])*kt:.1f}" x2="{q2[0]+(q3[0]-q2[0])*kt:.1f}" y2="{q2[1]+(q3[1]-q2[1])*kt:.1f}" stroke="#1E1715" stroke-width="0.85" opacity="0.55"/>')

    sea_poly = f"{p4[0]:.1f},{p4[1]:.1f} {p3[0]:.1f},{p3[1]:.1f} {w+10},{h+10} {p4[0]:.1f},{h+10}"
    deep_poly = f"{p4[0]+nx*26:.1f},{p4[1]+ny*26:.1f} {p3[0]+nx*26:.1f},{p3[1]+ny*26:.1f} {w+10},{h+10} {p4[0]:.1f},{h+10}"

    # M4 Sculptural 3D Mitered Recessed Courtyards across the city (exact M4 proposition magic!)
    # Banks (4 Oxblood deep recessed courtyards): (1,2), (1,5), (4,2), (4,5)
    banks = {(1, 2), (1, 5), (4, 2), (4, 5)}
    # Subtle curated open-lot M4 architectural courtyards (giving the board M4's unmistakable sculptural warmth while keeping 100% calm readability!)
    pink_lots = {(0, 2), (1, 1)}
    peach_lots = {(0, 3), (3, 5)}
    apricot_lots = {(1, 3), (2, 1), (2, 2), (4, 3)}
    sand_lots = {(0, 4), (1, 4), (3, 1), (4, 4)}
    pool_lots = {(3, 0), (4, 0), (4, 1), (2, 6)}

    courtyards_svg = []
    for r in range(rows):
        for c in range(cols):
            cx, cy = x_at(c), y_at(r)
            if (r, c) in banks:
                # Iconic M4 deep Oxblood recessed bank courtyard!
                courtyards_svg.append(recessed_courtyard_svg(
                    cx, cy, cw, ch,
                    c_top="#9E222E", c_left="#7A1721", c_floor="#7D1924",
                    c_rim="#96202C", c_inner_top="#4E0D14", c_inner_left="#66121B", pad=10.0
                ))
            elif (r, c) in pink_lots:
                courtyards_svg.append(recessed_courtyard_svg(
                    cx, cy, cw, ch,
                    c_top="#E86B9F", c_left="#C94A80", c_floor="#E57CA8",
                    c_rim="#EE8BB4", c_inner_top="#A83A6A", c_inner_left="#C44E82", pad=16.0
                ))
            elif (r, c) in peach_lots:
                courtyards_svg.append(recessed_courtyard_svg(
                    cx, cy, cw, ch,
                    c_top="#F5A685", c_left="#DC8665", c_floor="#F5B296",
                    c_rim="#F7BCA3", c_inner_top="#C46E4E", c_inner_left="#DA8262", pad=16.0
                ))
            elif (r, c) in apricot_lots:
                courtyards_svg.append(recessed_courtyard_svg(
                    cx, cy, cw, ch,
                    c_top="#F0B14B", c_left="#D1912E", c_floor="#F1BC63",
                    c_rim="#F4C572", c_inner_top="#B57A20", c_inner_left="#CC8D2C", pad=16.0
                ))
            elif (r, c) in sand_lots:
                courtyards_svg.append(recessed_courtyard_svg(
                    cx, cy, cw, ch,
                    c_top="#D6BE9B", c_left="#B89E7A", c_floor="#D8C4A5",
                    c_rim="#DFCEB4", c_inner_top="#9E8462", c_inner_left="#B59B78", pad=16.0
                ))
            elif (r, c) in pool_lots:
                # Minimalist Barragán Azul geometric reflecting pool motif (exact M4 bottom-left detail!)
                courtyards_svg.append(f'''
                  <path d="M {cx+24:.1f},{cy+22:.1f} L {cx+cw-28:.1f},{cy+22:.1f} L {cx+cw-28:.1f},{cy+ch-24:.1f} L {cx+cw-52:.1f},{cy+ch-24:.1f} L {cx+cw-52:.1f},{cy+44:.1f} L {cx+24:.1f},{cy+44:.1f} Z" fill="#5CA6B3" opacity="0.62" stroke="#1E1715" stroke-width="1.05"/>
                ''')

    # 4 Bespoke Isometric Corner Haciendas!
    haciendas_svg = (
        iso_hacienda_svg(x_at(0), y_at(0), cw, ch, 0) +
        iso_hacienda_svg(x_at(7), y_at(0), cw, ch, 1) +
        iso_hacienda_svg(x_at(0), y_at(5), cw, ch, 2) +
        iso_hacienda_svg(x_at(7), y_at(5), cw, ch, 3)
    )

    # Crisp scattered palm stars along the boardwalk & courtyards
    palms_svg = "".join(
        palm_star(px_, py_, 5.8, "#1E1715")
        for px_, py_ in [
            (x_at(3.9), y_at(5.22)), (x_at(4.12), y_at(5.12)), (x_at(4.58), y_at(4.92)),
            (x_at(5.15), y_at(4.78)), (x_at(5.88), y_at(4.58)), (x_at(6.55), y_at(4.36)),
            (x_at(6.88), y_at(4.22)), (x_at(0.86), y_at(3.85)), (x_at(1.16), y_at(4.18)),
            (x_at(6.18), y_at(1.82)), (x_at(6.82), y_at(2.18)),
        ]
    )

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        '<defs>',
        '  <pattern id="cotton-grain" width="16" height="16" patternUnits="userSpaceOnUse">',
        '    <circle cx="3" cy="4" r="0.6" fill="#1E1715" opacity="0.036"/>',
        '    <circle cx="11" cy="12" r="0.5" fill="#8E1E29" opacity="0.022"/>',
        '  </pattern>',
        '</defs>',
        # Warm Archival Limestone cotton board paper
        f'<rect width="{w}" height="{h}" fill="#EFE7D8"/>',
        f'<rect width="{w}" height="{h}" fill="url(#cotton-grain)"/>',

        # M4 Signature Sandstone Cross-Avenues meeting cleanly at Plaza Central
        f'<rect x="{x_at(4) - 13:.1f}" y="{pad_y}" width="26" height="{gh}" fill="#D6BE9B" opacity="0.82"/>',
        f'<rect x="{pad_x}" y="{y_at(3) - 13:.1f}" width="{gw}" height="26" fill="#D6BE9B" opacity="0.82"/>',

        # Diagonal Coastal Sea & Plank-Hatched Wooden Promenade (bottom-right)
        f'<polygon points="{sea_poly}" fill="#3C8B9C"/>',
        f'<polygon points="{deep_poly}" fill="#0F3D61"/>',
        "".join(piers),
        f'<polygon points="{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f} {p4[0]:.1f},{p4[1]:.1f}" fill="#BE8A5D" stroke="#1E1715" stroke-width="1.4"/>',
        "".join(planks),
        # Sunlit Limestone Bluff Terrace for SE Corner Hacienda (r=5, c=7) overlooking the Coastal Promenade (matches M4 concept!)
        f'<rect x="{x_at(7):.1f}" y="{y_at(5):.1f}" width="{cw:.1f}" height="{ch:.1f}" fill="#EFE7D8" stroke="#1E1715" stroke-width="1.3"/>',
        f'<rect x="{x_at(7):.1f}" y="{y_at(5):.1f}" width="{cw:.1f}" height="{ch:.1f}" fill="url(#cotton-grain)"/>',

        # Sculptural M4 3D Recessed Courtyards (Oxblood Banks + curated Sand/Apricot/Peach/Pink open courtyards!)
        "".join(courtyards_svg),

        # 4 Isometric Axonometric Corner Haciendas
        haciendas_svg,

        # Minimalist Palm Stars
        palms_svg,

        # UNIFIED SEAMLESS M4 PLAZA CENTRAL (Deep Mineral Slate + Iconic Bougainvillea Pink geometric interlocking cross & frame!)
        f'<rect x="{px + 10:.1f}" y="{py + 10:.1f}" width="{pw - 20:.1f}" height="{ph - 20:.1f}" fill="#324A54" stroke="#1E1715" stroke-width="1.6"/>',
        # 4 Dark Slate Geometric Corner Triangles (exact M4 detail!)
        f'<polygon points="{px+20:.1f},{py+20:.1f} {px+88:.1f},{py+20:.1f} {px+20:.1f},{py+88:.1f}" fill="#23343D" stroke="#1E1715" stroke-width="0.9"/>',
        f'<polygon points="{px+pw-20:.1f},{py+20:.1f} {px+pw-88:.1f},{py+20:.1f} {px+pw-20:.1f},{py+88:.1f}" fill="#23343D" stroke="#1E1715" stroke-width="0.9"/>',
        f'<polygon points="{px+20:.1f},{py+ph-20:.1f} {px+88:.1f},{py+ph-20:.1f} {px+20:.1f},{py+ph-88:.1f}" fill="#23343D" stroke="#1E1715" stroke-width="0.9"/>',
        f'<polygon points="{px+pw-20:.1f},{py+ph-20:.1f} {px+pw-88:.1f},{py+ph-20:.1f} {px+pw-20:.1f},{py+ph-88:.1f}" fill="#23343D" stroke="#1E1715" stroke-width="0.9"/>',
        # Iconic Bougainvillea Pink Interlocking Architectural Frame & Cross
        f'<rect x="{pcx - 14:.1f}" y="{py + 10:.1f}" width="28" height="{ph - 20:.1f}" fill="#E2528F" stroke="#1E1715" stroke-width="1.1"/>',
        f'<rect x="{px + 10:.1f}" y="{pcy - 14:.1f}" width="{pw - 20:.1f}" height="28" fill="#E2528F" stroke="#1E1715" stroke-width="1.1"/>',
        f'<rect x="{px + pw*0.21:.1f}" y="{py + ph*0.21:.1f}" width="{pw*0.58:.1f}" height="{ph*0.58:.1f}" fill="none" stroke="#E2528F" stroke-width="22"/>',
        f'<rect x="{px + pw*0.21 - 11:.1f}" y="{py + ph*0.21 - 11:.1f}" width="{pw*0.58 + 22:.1f}" height="{ph*0.58 + 22:.1f}" fill="none" stroke="#1E1715" stroke-width="1.1"/>',
        f'<rect x="{px + pw*0.21 + 11:.1f}" y="{py + ph*0.21 + 11:.1f}" width="{pw*0.58 - 22:.1f}" height="{ph*0.58 - 22:.1f}" fill="#324A54" stroke="#1E1715" stroke-width="1.1"/>',

        # CRISP M4 ARCHITECTURAL DRAFTING GRID LINES (ultra-clean 1.2px architectural hairline grid!)
    ]

    for c in range(1, cols):
        cx = x_at(c)
        parts.append(f'<line x1="{cx:.1f}" y1="{pad_y}" x2="{cx:.1f}" y2="{h - pad_y}" stroke="#1E1715" stroke-width="1.15" opacity="0.62"/>')
    for r in range(1, rows):
        ry = y_at(r)
        parts.append(f'<line x1="{pad_x}" y1="{ry:.1f}" x2="{w - pad_x}" y2="{ry:.1f}" stroke="#1E1715" stroke-width="1.15" opacity="0.62"/>')

    # Outer architectural drafting border
    parts.append(f'<rect x="{pad_x}" y="{pad_y}" width="{gw}" height="{gh}" fill="none" stroke="#1E1715" stroke-width="1.8"/>')

    # Subtle architectural margin coordinates (A-H, 1-6)
    for c in range(cols):
        parts.append(f'<text x="{x_at(c) + cw/2:.1f}" y="{pad_y - 4:.1f}" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-weight="700" font-size="9" fill="#5E5049" letter-spacing="1">{chr(65+c)}</text>')
    for r in range(rows):
        parts.append(f'<text x="{pad_x - 8:.1f}" y="{y_at(r) + ch/2 + 3:.1f}" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-weight="700" font-size="9" fill="#5E5049">{r+1}</text>')

    parts.append("</svg>")
    return "\n".join(parts)


def build_board_html(lang: str) -> str:
    logo_uri = b64(os.path.join(BASE, "public/art/logo_2a_riso.png"))
    ic = {
        nm: b64(os.path.join(ICONS, f"{nm}.png"))
        for nm in [
            "tok_weapon", "tok_drug", "action_heist", "action_casino",
            "symbol_dynamite", "symbol_vehicle", "symbol_war", "symbol_elections", "symbol_reroll",
        ]
    }
    font_disp = b64(os.path.join(FONTS, "ArchivoBlack-Regular.woff2"), "font/woff2")
    font_reg = b64(os.path.join(FONTS, "SpaceGrotesk-Regular.woff2"), "font/woff2")
    font_bold = b64(os.path.join(FONTS, "SpaceGrotesk-Bold.woff2"), "font/woff2")

    city_svg = build_true_m4_svg(1716, 946)

    en = lang == "en"
    wpn_lbl = "WEAPONS" if en else "ARMES"
    wpn_link = "OXBLOOD BANKS" if en else "BANQUES BORDEAUX"
    drg_lbl = "DRUGS" if en else "DROGUE"
    drg_link = "PLAZA CASINOS" if en else "CASINOS PLAZA"
    start_lbl = "START" if en else "DÉPART"
    res_lbl = "HACIENDA · SELL / KIDNAP" if en else "HACIENDA · VENTE / ENLÈV."
    bnk_lbl = "BANK" if en else "BANQUE"
    bnk_sub = "WEAPONS" if en else "ARMES"
    cas_lbl = "CASINO"
    cas_sub = "DRUGS" if en else "DROGUE"
    sym_hdr = "EVENT SYMBOLS — TRIGGER AT 3 (4P) · 4 (5P) · 5 (6P)" if en else "SYMBOLES — SEUIL : 3 (4J) · 4 (5J) · 5 (6J)"
    sym_items = [
        ("symbol_dynamite", "DESTROY" if en else "DÉTRUIRE", "#8E1E29"),
        ("symbol_vehicle", "MOVE ALL" if en else "BOUGER", "#E9A63B"),
        ("symbol_war", "-2 CORR." if en else "-2 CORR.", "#8E1E29"),
        ("symbol_elections", "ELECT" if en else "ÉLECTION", "#E2528F"),
        ("symbol_reroll", "REDRAW" if en else "REPIOCHE", "#4E9AA8"),
    ]
    plaza_lbl = "PLAZA CENTRAL"
    promenade_lbl = "COASTAL PROMENADE" if en else "PROMENADE CÔTIÈRE"
    zone_key = (
        [("#E9A63B", "HACIENDA", "Sell / Kidnap"), ("#8E1E29", "BANK", "Weapons"), ("#E2528F", "PLAZA CASINO", "Drugs"), ("#EFE7D8", "OPEN LOT", "Build")]
        if en else
        [("#E9A63B", "HACIENDA", "Vente / Enlèv."), ("#8E1E29", "BANQUE", "Armes"), ("#E2528F", "CASINO", "Drogue"), ("#EFE7D8", "TERRAIN", "Construire")]
    )

    residences = {(0, 0), (0, 7), (5, 0), (5, 7)}
    banks = {(1, 2), (1, 5), (4, 2), (4, 5)}
    casinos = {(2, 3), (2, 4), (3, 3), (3, 4)}

    # Sleek M4 architectural ladder track (clean thin lines, zero chunky shadows!)
    def ladder_track(accent):
        out = []
        for n in range(11):
            cls = "lt-cell lt-max" if n == 10 else ("lt-cell lt-start" if n == 1 else "lt-cell")
            tag = f'<span class="lt-tag">{start_lbl}</span>' if n == 1 else ('<span class="lt-tag lt-obj">OBJ</span>' if n == 10 else '')
            style = f'background:{accent};color:#FAF6EE;' if n == 10 else ''
            out.append(f'<div class="{cls}" style="{style};--acc:{accent}">{tag}<span>{n}</span></div>')
        return "".join(out)

    # Pure minimal architectural micro-labels overlaid cleanly onto the M4 SVG (ZERO boxes covering the art!)
    cells_html = []
    for r in range(6):
        for c in range(8):
            if (r, c) in residences:
                cells_html.append(f'<div class="ov ov-res"><span class="micro-stamp">{res_lbl}</span></div>')
            elif (r, c) in banks:
                cells_html.append(f'''
                <div class="ov ov-bank">
                  <div class="ov-medal"><img src="{ic['action_heist']}"/></div>
                  <div class="ov-name">{bnk_lbl}</div>
                  <div class="ov-sub">{bnk_sub}</div>
                </div>''')
            elif (r, c) in casinos:
                cells_html.append(f'''
                <div class="ov ov-casino">
                  <div class="ov-medal"><img src="{ic['action_casino']}"/></div>
                  <div class="ov-name">{cas_lbl}</div>
                  <div class="ov-sub pink">{cas_sub}</div>
                </div>''')
            else:
                cells_html.append('<div class="ov"></div>')

    syms_html = "".join(
        f'<div class="sym-item"><div class="sym-dot" style="--sc:{col}"><img src="{ic[nm]}"/></div><span>{lbl}</span></div>'
        for nm, lbl, col in sym_items
    )
    key_html = "".join(
        f'<div class="zk-item"><span class="zk-dot" style="background:{col}"></span><b>{nm}</b><span class="zk-sub">{sub}</span></div>'
        for col, nm, sub in zone_key
    )

    return f'''<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<style>
@font-face {{ font-family: 'Archivo Black'; src: url('{font_disp}') format('woff2'); font-weight: 400; }}
@font-face {{ font-family: 'Space Grotesk'; src: url('{font_reg}') format('woff2'); font-weight: 400; }}
@font-face {{ font-family: 'Space Grotesk'; src: url('{font_bold}') format('woff2'); font-weight: 700; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1800px; height: 1260px; overflow: hidden; background: #EFE7D8; font-family: 'Space Grotesk', sans-serif; color: #1E1715; }}

.board {{ width: 1800px; height: 1260px; display: flex; flex-direction: column; background: #EFE7D8; }}

/* MINIMAL M4 ARCHITECTURAL TOP & BOTTOM MARGIN RAILS (NO HEAVY BOXES) */
.rail {{ height: 138px; padding: 0 42px; display: flex; align-items: center; justify-content: space-between; background: #EFE7D8; position: relative; z-index: 5; }}
.rail.top {{ border-bottom: 1.5px solid #1E1715; }}
.rail.bottom {{ border-top: 1.5px solid #1E1715; }}

.brand-lockup {{ display: flex; align-items: center; gap: 18px; }}
.brand-lockup img.logo {{ height: 86px; width: auto; }}

.zone-key {{ display: flex; flex-direction: column; gap: 3px; border-left: 1.2px solid rgba(30,23,21,0.3); padding-left: 14px; }}
.zk-item {{ display: flex; align-items: center; gap: 6px; font-size: 10.5px; line-height: 1.1; }}
.zk-dot {{ width: 10px; height: 10px; border: 1.2px solid #1E1715; flex-shrink: 0; }}
.zk-item b {{ font-family: 'Archivo Black', sans-serif; font-size: 9.5px; letter-spacing: 0.05em; }}
.zk-sub {{ color: #5E5049; font-weight: 700; font-size: 9.5px; }}

/* SLEEK M4 ARCHITECTURAL LADDER TRACK (contiguous hairline scale, inspired directly by M4's right margin scale!) */
.track-group {{ display: flex; align-items: center; gap: 16px; }}
.track-badge {{ display: flex; align-items: center; gap: 10px; }}
.track-ic {{ width: 46px; height: 46px; background: #FAF6EE; border: 1.4px solid #1E1715; display: flex; align-items: center; justify-content: center; }}
.track-ic img {{ width: 32px; height: 32px; object-fit: contain; }}
.track-meta .t-name {{ font-family: 'Archivo Black', sans-serif; font-size: 18px; letter-spacing: 0.04em; line-height: 1.05; }}
.track-meta .t-link {{ font-size: 9.5px; font-weight: 700; letter-spacing: 0.1em; color: #5E5049; margin-top: 2px; }}

.ladder {{ display: flex; border: 1.6px solid #1E1715; background: #FAF6EE; }}
.lt-cell {{ width: 82px; height: 68px; border-right: 1.2px solid rgba(30,23,21,0.45); border-bottom: 4px solid var(--acc); display: flex; align-items: center; justify-content: center; font-family: 'Archivo Black', sans-serif; font-size: 24px; position: relative; }}
.lt-cell:last-child {{ border-right: none; }}
.lt-cell.lt-start {{ background: #F5E6C8; }}
.lt-cell.lt-max {{ border-bottom: 4px solid #1E1715; }}
.lt-tag {{ position: absolute; top: -11px; left: 50%; transform: translateX(-50%); background: #1E1715; color: #FAF6EE; font-family: 'Space Grotesk', sans-serif; font-size: 8.5px; font-weight: 700; letter-spacing: 0.09em; padding: 1px 6px; white-space: nowrap; }}
.lt-tag.lt-obj {{ background: #E9A63B; color: #1E1715; border: 1px solid #1E1715; }}

/* MINIMAL 5-SYMBOL BAR */
.sym-strip {{ border: 1.4px solid #1E1715; background: #FAF6EE; padding: 6px 14px 5px; display: flex; flex-direction: column; gap: 4px; }}
.sym-hdr {{ font-size: 8.5px; font-weight: 700; letter-spacing: 0.09em; color: #8E1E29; text-align: center; }}
.sym-row {{ display: flex; align-items: center; gap: 10px; }}
.sym-item {{ display: flex; flex-direction: column; align-items: center; gap: 2px; width: 62px; }}
.sym-dot {{ width: 34px; height: 34px; border-radius: 999px; background: #FAF6EE; border: 1.5px solid #1E1715; border-bottom: 3px solid var(--sc); display: flex; align-items: center; justify-content: center; }}
.sym-dot img {{ width: 22px; height: 22px; object-fit: contain; }}
.sym-item span {{ font-size: 8px; font-weight: 700; letter-spacing: 0.04em; color: #1E1715; }}

/* CENTER TRUE M4 ATLAS VIEWPORT */
.city-stage {{ flex: 1; position: relative; padding: 14px 42px; background: #EFE7D8; overflow: hidden; }}
.city-svg-wrap {{ position: absolute; inset: 14px 42px; overflow: hidden; }}

.atlas-cap {{ position: absolute; z-index: 6; font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 9.5px; letter-spacing: 0.16em; text-transform: uppercase; padding: 2px 9px; background: #EFE7D8; border: 1.2px solid #1E1715; color: #1E1715; }}
.cap-plaza {{ top: 320px; left: 50%; transform: translateX(-50%); }}
.cap-prom {{ bottom: 20px; right: 274px; }}

/* 8x6 TRANSPARENT MICRO-OVERLAY ALIGNED 1:1 TO THE M4 DRAFTING GRID */
.grid {{ position: relative; z-index: 4; width: 100%; height: 100%; padding: 14px 20px; display: grid; grid-template-columns: repeat(8, 1fr); grid-template-rows: repeat(6, 1fr); }}

.ov {{ position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
.ov-res {{ justify-content: flex-end; padding-bottom: 6px; }}
.micro-stamp {{ font-family: 'Space Grotesk', sans-serif; font-size: 8.5px; font-weight: 700; letter-spacing: 0.1em; color: #1E1715; background: rgba(239,231,216,0.88); padding: 1.5px 7px; border-top: 1px solid rgba(30,23,21,0.35); }}

.ov-bank, .ov-casino {{ gap: 2px; }}
.ov-medal {{ width: 38px; height: 38px; border-radius: 999px; background: #FAF6EE; border: 1.6px solid #1E1715; display: flex; align-items: center; justify-content: center; }}
.ov-medal.sq {{ border-radius: 6px; }}
.ov-medal img {{ width: 25px; height: 25px; object-fit: contain; }}
.ov-name {{ font-family: 'Archivo Black', sans-serif; font-size: 12px; letter-spacing: 0.06em; color: #FAF6EE; text-shadow: 0 1px 0 rgba(30,23,21,0.5); }}
.ov-sub {{ font-size: 8px; font-weight: 700; letter-spacing: 0.1em; color: #F7D89C; background: rgba(30,23,21,0.38); padding: 1px 6px; }}
.ov-sub.pink {{ color: #FAF6EE; background: #E2528F; }}
</style>
</head>
<body>
  <div class="board">
    <div class="rail top">
      <div class="brand-lockup">
        <img src="{logo_uri}" class="logo"/>
        <div class="zone-key">{key_html}</div>
      </div>
      <div class="track-group">
        <div class="track-badge">
          <div class="track-ic"><img src="{ic['tok_weapon']}"/></div>
          <div class="track-meta">
            <div class="t-name" style="color:#8E1E29">{wpn_lbl}</div>
            <div class="t-link">{wpn_link}</div>
          </div>
        </div>
        <div class="ladder">{ladder_track('#8E1E29')}</div>
      </div>
    </div>

    <div class="city-stage">
      <div class="city-svg-wrap">{city_svg}</div>
      <div class="atlas-cap cap-plaza">✦ {plaza_lbl} ✦</div>
      <div class="atlas-cap cap-prom">✦ {promenade_lbl}</div>
      <div class="grid">
        {''.join(cells_html)}
      </div>
    </div>

    <div class="rail bottom">
      <div class="sym-strip">
        <div class="sym-hdr">{sym_hdr}</div>
        <div class="sym-row">{syms_html}</div>
      </div>
      <div class="track-group">
        <div class="track-badge">
          <div class="track-ic"><img src="{ic['tok_drug']}"/></div>
          <div class="track-meta">
            <div class="t-name" style="color:#324A54">{drg_lbl}</div>
            <div class="t-link" style="color:#E2528F">{drg_link}</div>
          </div>
        </div>
        <div class="ladder">{ladder_track('#E2528F')}</div>
      </div>
    </div>
  </div>
</body>
</html>'''


def build_backdrop_only_html() -> str:
    """Clean 1600x900 True M4 Barragán Modernist Atlas backdrop aligned 1:1 with the web app's 8x6 grid."""
    svg = build_true_m4_svg(1600, 900)
    return f'<!DOCTYPE html><html><body style="margin:0;padding:0;width:1600px;height:900px;overflow:hidden;">{svg}</body></html>'


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])

        pg_bg = browser.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=1)
        pg_bg.set_content(build_backdrop_only_html(), wait_until="load")
        bg_png = os.path.join(ART_RISO, "riso_board_map.png")
        pg_bg.screenshot(path=bg_png)
        Image.open(bg_png).convert("RGB").save(os.path.join(PUBLIC_ART, "riso_board_map.webp"), "WEBP", quality=92)
        pg_bg.close()
        print(f"  [v10 TRUE M4 BACKDROP OK] {bg_png}")

        pg = browser.new_page(viewport={"width": 1800, "height": 1260}, device_scale_factor=3)
        for lang in ("en", "fr"):
            out_dir = os.path.join(OUT_ROOT, lang, "board")
            os.makedirs(out_dir, exist_ok=True)
            out_path = os.path.join(out_dir, f"cartel_city_board_{lang}_300dpi.png")
            pg.set_content(build_board_html(lang), wait_until="load")
            pg.wait_for_timeout(150)
            pg.screenshot(path=out_path)
            im = Image.open(out_path).convert("RGB")
            im.save(out_path, dpi=(300, 300), optimize=True)
            print(f"  [v10 TRUE M4 300 DPI BOARD OK] {out_path} ({im.size})")
        browser.close()


if __name__ == "__main__":
    main()
