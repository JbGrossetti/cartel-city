#!/usr/bin/env python3
"""
Cartel City — v12 Grand 10×7 M4 Luis Barragán Modernist Atlas Board (True Vector PDF + 300 DPI PNG + Web Backdrop)
Matches original plateauv2.jpg's spacious 10×7 = 70-cell metropolis scale in Concept M4's luxury Barragán craft:
  - 10 Columns (A–J) × 7 Rows (1–7) = 70 city cells:
      * 3 Bespoke Transparent-RGBA Isometric Corner Haciendas on DRY LAND: A1 (NW), J1 (NE), A7 (SW) — ZERO residential in the sea!
      * 3 Scenic Coastal Sea / Bay cells in bottom-right (J6, I7, J7) framed by diagonal plank-hatched Wooden Coastal Promenade + piers
      * 4 Sculptural 3D Mitered-Perspective Oxblood Banks framing downtown: D2, G2, D6, G6
      * 4 Unified Seamless 2×2 PLAZA CENTRAL Casinos (Deep Mineral Slate + Bougainvillea Pink geometric cross): E3, F3, E4, F4
      * 56 UNMISTAKABLY EMPTY BUILDABLE CASES: crisp, airy Archival Limestone lots with whisper-thin 1.1px drafting lines & subtle corner crosshairs!
  - Outputs BOTH:
      1. True Print-Ready Vector Board PDF (21" × 14.7" / 533.4 × 373.4mm): Cartel_City_Board_{EN,FR}.pdf
      2. 300 DPI PNG (6300 × 4410px) + 1:1 Web App Backdrop (1600 × 1050px webp)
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

COLS, ROWS = 10, 7
RESIDENCES = {(0, 0), (0, 9), (6, 0)}  # NW, NE, SW — ALL on dry land (ZERO residential in bottom-right sea!)
WATER_CELLS = {(5, 9), (6, 8), (6, 9)}  # Bottom-right Coastal Bay / Promenade water!
BANKS = {(1, 3), (1, 6), (5, 3), (5, 6)}
CASINOS = {(2, 4), (2, 5), (3, 4), (3, 5)}


def b64(path: str, mime="image/png") -> str:
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode("ascii")


def palm_star(cx: float, cy: float, r: float = 6.8, col: str = "#1E1715") -> str:
    """Delicate architectural botanical palm frond icon matching Concept M4."""
    lines = [
        f'<path d="M {cx:.1f},{cy+1:.1f} Q {cx-1.2:.1f},{cy+r*0.7:.1f} {cx-0.4:.1f},{cy+r*1.15:.1f}" fill="none" stroke="{col}" stroke-width="1.05" stroke-linecap="round"/>'
    ]
    for deg in (-155, -120, -85, -45, -10, 28, 165):
        ang = math.radians(deg)
        mx = cx + math.cos(ang) * (r * 0.55)
        my = cy + math.sin(ang) * (r * 0.55) - 1.0
        x2 = cx + math.cos(ang) * r
        y2 = cy + math.sin(ang) * r + 0.9
        lines.append(f'<path d="M {cx:.1f},{cy:.1f} Q {mx:.1f},{my:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{col}" stroke-width="1.0" stroke-linecap="round"/>')
    lines.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.15" fill="{col}"/>')
    return "".join(lines)


def recessed_courtyard_svg(x: float, y: float, w: float, h: float, c_floor: str, c_rim: str, c_inner_top: str, c_inner_left: str, pad: float = 9.0) -> str:
    """True M4 Luis Barragán 3D mitered-perspective recessed courtyard square (used for the 4 Oxblood Banks!)."""
    ox, oy, ow, oh = x + pad, y + pad, w - pad * 2, h - pad * 2
    rim = min(ow, oh) * 0.16
    ix, iy, iw, ih = ox + rim, oy + rim, ow - rim * 2, oh - rim * 2
    depth = min(iw, ih) * 0.23
    fx, fy, fw, fh = ix + depth, iy + depth, iw - depth, ih - depth
    return f'''
      <rect x="{ox:.1f}" y="{oy:.1f}" width="{ow:.1f}" height="{oh:.1f}" fill="{c_rim}" stroke="#1E1715" stroke-width="1.2"/>
      <rect x="{ix:.1f}" y="{iy:.1f}" width="{iw:.1f}" height="{ih:.1f}" fill="{c_floor}" stroke="#1E1715" stroke-width="1.1"/>
      <polygon points="{ix:.1f},{iy:.1f} {ix+iw:.1f},{iy:.1f} {ix+iw:.1f},{fy:.1f} {fx:.1f},{fy:.1f}" fill="{c_inner_top}" stroke="#1E1715" stroke-width="0.9"/>
      <polygon points="{ix:.1f},{iy:.1f} {fx:.1f},{fy:.1f} {fx:.1f},{iy+ih:.1f} {ix:.1f},{iy+ih:.1f}" fill="{c_inner_left}" stroke="#1E1715" stroke-width="0.9"/>
      <rect x="{fx:.1f}" y="{fy:.1f}" width="{fw:.1f}" height="{fh:.1f}" fill="{c_floor}" stroke="#1E1715" stroke-width="0.7" opacity="0.95"/>
    '''


def iso_hacienda_svg(x: float, y: float, w: float, h: float, variant: int = 0) -> str:
    """Embeds one of the bespoke M4 isometric illustrated Corner Haciendas (transparent RGBA — zero box seam!)."""
    hac_path = os.path.join(BASE, "assets/art_haciendas", f"hacienda_{variant}.png")
    uri = b64(hac_path)
    pad_x = 10.0
    pad_top = 5.0
    pad_bot = 18.0
    iw = w - pad_x * 2
    ih = h - pad_top - pad_bot
    return (
        f'<image href="{uri}" x="{x + pad_x:.1f}" y="{y + pad_top:.1f}" '
        f'width="{iw:.1f}" height="{ih:.1f}" preserveAspectRatio="xMidYMid meet"/>'
    )


def build_true_m4_svg(w: int, h: int, cols=COLS, rows=ROWS) -> str:
    """Spacious 10×7 True M4 Barragán Atlas SVG: 56 unmistakably empty lots, 3 dry-land Haciendas, bottom-right Coastal Sea!"""
    pad_x, pad_y = 22, 16
    gw = w - pad_x * 2
    gh = h - pad_y * 2
    cw = gw / cols
    ch = gh / rows

    def x_at(c):
        return pad_x + c * cw

    def y_at(r):
        return pad_y + r * ch

    # Unified 2x2 Plaza Central: cols 4..6, rows 2..4
    px, py, pw, ph = x_at(4), y_at(2), cw * 2, ch * 2
    pcx, pcy = px + pw / 2, py + ph / 2

    # Sweeping Diagonal Wooden Coastal Promenade separating dry buildable lots from the 3 bottom-right Sea cells (J6, I7, J7)!
    # Runs cleanly from bottom edge around col 7.35 up-right to right edge around row 4.45
    bx1, by1 = x_at(7.35), h - pad_y + 2
    bx2, by2 = w - pad_x + 2, y_at(4.45)
    dx_b, dy_b = bx2 - bx1, by2 - by1
    blen = math.hypot(dx_b, dy_b)
    nx, ny = -dy_b / blen, dx_b / blen
    if ny < 0:
        nx, ny = -nx, -ny
    boardwalk_w = 22.0

    p1 = (bx1, by1)
    p2 = (bx2, by2)
    p3 = (bx2 + nx * boardwalk_w, by2 + ny * boardwalk_w)
    p4 = (bx1 + nx * boardwalk_w, by1 + ny * boardwalk_w)

    planks = []
    for i in range(44):
        t = i / 43
        sx = p1[0] + (p2[0] - p1[0]) * t
        sy = p1[1] + (p2[1] - p1[1]) * t
        planks.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{sx+nx*boardwalk_w:.1f}" y2="{sy+ny*boardwalk_w:.1f}" stroke="#1E1715" stroke-width="0.95" opacity="0.65"/>')

    # 2 Wooden Yacht Piers extending out into the Coastal Bay
    piers = []
    for t_pier, plen in [(0.34, 56), (0.68, 62)]:
        mx = p4[0] + (p3[0] - p4[0]) * t_pier
        my = p4[1] + (p3[1] - p4[1]) * t_pier
        tx, ty = dx_b / blen, dy_b / blen
        q1 = (mx - tx * 7.5, my - ty * 7.5)
        q2 = (mx + tx * 7.5, my + ty * 7.5)
        q3 = (q2[0] + nx * plen, q2[1] + ny * plen)
        q4 = (q1[0] + nx * plen, q1[1] + ny * plen)
        piers.append(f'<polygon points="{q1[0]:.1f},{q1[1]:.1f} {q2[0]:.1f},{q2[1]:.1f} {q3[0]:.1f},{q3[1]:.1f} {q4[0]:.1f},{q4[1]:.1f}" fill="#C7966B" stroke="#1E1715" stroke-width="1.2"/>')
        for k in range(1, 6):
            kt = k / 6
            piers.append(f'<line x1="{q1[0]+(q4[0]-q1[0])*kt:.1f}" y1="{q1[1]+(q4[1]-q1[1])*kt:.1f}" x2="{q2[0]+(q3[0]-q2[0])*kt:.1f}" y2="{q2[1]+(q3[1]-q2[1])*kt:.1f}" stroke="#1E1715" stroke-width="0.8" opacity="0.55"/>')

    sea_poly = f"{p4[0]:.1f},{p4[1]:.1f} {p3[0]:.1f},{p3[1]:.1f} {w - pad_x:.1f},{h - pad_y:.1f} {p4[0]:.1f},{h - pad_y:.1f}"
    deep_poly = f"{p4[0]+nx*28:.1f},{p4[1]+ny*28:.1f} {p3[0]+nx*28:.1f},{p3[1]+ny*28:.1f} {w - pad_x:.1f},{h - pad_y:.1f} {p4[0]:.1f},{h - pad_y:.1f}"

    # Minimalist crisp architectural yacht silhouette bobbing in the deep navy bay!
    yx, yy = x_at(9.18), y_at(6.48)
    yacht_svg = f'''
      <g transform="translate({yx:.1f},{yy:.1f}) rotate(-28)">
        <path d="M -22,0 Q -14,-8 22,-5 L 28,0 L 22,5 Q -14,8 -22,0 Z" fill="#FAF6EE" stroke="#1E1715" stroke-width="1.2"/>
        <rect x="-10" y="-3.2" width="16" height="6.4" rx="2" fill="#56A3B0" stroke="#1E1715" stroke-width="0.9"/>
        <line x1="-26" y1="-2" x2="-42" y2="-6" stroke="#FAF6EE" stroke-width="1.1" opacity="0.55"/>
        <line x1="-26" y1="2" x2="-42" y2="6" stroke="#FAF6EE" stroke-width="1.1" opacity="0.55"/>
      </g>
    '''

    # 4 Oxblood Recessed Banks + ULTRA-SUBTLE empty buildable plot styling across all 56 empty cases!
    # Every empty case stays unmistakably EMPTY, bright warm Archival Limestone with subtle architectural corner ticks!
    banks_svg = []
    empty_lots_svg = []
    # Delicate whisper-tint architectural zone warmth (12% opacity only!) so the city feels alive while every empty lot is 100% open & buildable!
    whisper_tints = {
        (0, 3): "#E2528F", (0, 6): "#E9A63B",
        (2, 2): "#E9A63B", (3, 2): "#D6BE9B",
        (2, 7): "#E9A63B", (3, 7): "#F5A685",
        (4, 4): "#D6BE9B", (4, 5): "#D6BE9B",
    }
    for r in range(rows):
        for c in range(cols):
            cx, cy = x_at(c), y_at(r)
            if (r, c) in BANKS:
                banks_svg.append(recessed_courtyard_svg(
                    cx, cy, cw, ch,
                    c_floor="#7D1924", c_rim="#96202C",
                    c_inner_top="#4E0D14", c_inner_left="#66121B", pad=8.0
                ))
            elif (r, c) not in RESIDENCES and (r, c) not in CASINOS and (r, c) not in WATER_CELLS:
                if (r, c) in whisper_tints:
                    empty_lots_svg.append(
                        f'<rect x="{cx+8:.1f}" y="{cy+8:.1f}" width="{cw-16:.1f}" height="{ch-16:.1f}" fill="{whisper_tints[(r,c)]}" opacity="0.14" stroke="#1E1715" stroke-width="0.55" stroke-opacity="0.22"/>'
                    )
                # Crisp minimalist empty-lot corner registration ticks (signals "OPEN BUILDABLE CASE" cleanly!)
                tk = 7.0
                m = 9.5
                empty_lots_svg.append(
                    f'<path d="M {cx+m:.1f},{cy+m+tk:.1f} L {cx+m:.1f},{cy+m:.1f} L {cx+m+tk:.1f},{cy+m:.1f} '
                    f'M {cx+cw-m-tk:.1f},{cy+m:.1f} L {cx+cw-m:.1f},{cy+m:.1f} L {cx+cw-m:.1f},{cy+m+tk:.1f} '
                    f'M {cx+m:.1f},{cy+ch-m-tk:.1f} L {cx+m:.1f},{cy+ch-m:.1f} L {cx+m+tk:.1f},{cy+ch-m:.1f} '
                    f'M {cx+cw-m-tk:.1f},{cy+ch-m:.1f} L {cx+cw-m:.1f},{cy+ch-m:.1f} L {cx+cw-m:.1f},{cy+ch-m-tk:.1f}" '
                    f'fill="none" stroke="#1E1715" stroke-width="0.75" opacity="0.28"/>'
                )

    # 3 Bespoke Isometric Dry-Land Corner Haciendas (NW, NE, SW — ZERO residential in the sea!)
    haciendas_svg = (
        iso_hacienda_svg(x_at(0), y_at(0), cw, ch, 0) +
        iso_hacienda_svg(x_at(9), y_at(0), cw, ch, 1) +
        iso_hacienda_svg(x_at(0), y_at(6), cw, ch, 2)
    )

    # Delicate botanical palm trees lining the Coastal Promenade dry edge!
    palms_svg = "".join(
        palm_star(px_, py_, 5.8, "#1E1715")
        for px_, py_ in [
            (x_at(7.15), y_at(6.72)), (x_at(7.68), y_at(6.18)), (x_at(8.18), y_at(5.68)),
            (x_at(8.72), y_at(5.18)), (x_at(9.35), y_at(4.62)), (x_at(9.72), y_at(4.28)),
        ]
    )

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        '<defs>',
        '  <pattern id="cotton-grain" width="16" height="16" patternUnits="userSpaceOnUse">',
        '    <circle cx="3" cy="4" r="0.55" fill="#1E1715" opacity="0.032"/>',
        '    <circle cx="11" cy="12" r="0.45" fill="#8E1E29" opacity="0.02"/>',
        '  </pattern>',
        f'  <clipPath id="board-clip"><rect x="{pad_x}" y="{pad_y}" width="{gw}" height="{gh}"/></clipPath>',
        '</defs>',
        f'<rect width="{w}" height="{h}" fill="#EFE7D8"/>',
        f'<rect width="{w}" height="{h}" fill="url(#cotton-grain)"/>',

        '<g clip-path="url(#board-clip)">',
        # M4 Signature Sandstone Grand Boulevards intersecting cleanly at Plaza Central (col 5 & row 3)
        f'<rect x="{x_at(5) - 11:.1f}" y="{pad_y}" width="22" height="{gh}" fill="#D6BE9B" opacity="0.72"/>',
        f'<rect x="{pad_x}" y="{y_at(3) - 11:.1f}" width="{gw}" height="22" fill="#D6BE9B" opacity="0.72"/>',

        # 56 Crisp Empty Buildable Lots (subtle architectural framing, 100% unmistakably empty!)
        "".join(empty_lots_svg),

        # 4 Deep Oxblood Recessed Bank Courtyards
        "".join(banks_svg),

        # 3 Bespoke Isometric Dry-Land Corner Haciendas (NW, NE, SW)
        haciendas_svg,

        # UNIFIED SEAMLESS M4 PLAZA CENTRAL (Deep Mineral Slate + Iconic Bougainvillea Pink geometric cross & frame!)
        f'<rect x="{px + 8:.1f}" y="{py + 8:.1f}" width="{pw - 16:.1f}" height="{ph - 16:.1f}" fill="#324A54" stroke="#1E1715" stroke-width="1.6"/>',
        f'<polygon points="{px+17:.1f},{py+17:.1f} {px+76:.1f},{py+17:.1f} {px+17:.1f},{py+76:.1f}" fill="#23343D" stroke="#1E1715" stroke-width="0.9"/>',
        f'<polygon points="{px+pw-17:.1f},{py+17:.1f} {px+pw-76:.1f},{py+17:.1f} {px+pw-17:.1f},{py+76:.1f}" fill="#23343D" stroke="#1E1715" stroke-width="0.9"/>',
        f'<polygon points="{px+17:.1f},{py+ph-17:.1f} {px+76:.1f},{py+ph-17:.1f} {px+17:.1f},{py+ph-76:.1f}" fill="#23343D" stroke="#1E1715" stroke-width="0.9"/>',
        f'<polygon points="{px+pw-17:.1f},{py+ph-17:.1f} {px+pw-76:.1f},{py+ph-17:.1f} {px+pw-17:.1f},{py+ph-76:.1f}" fill="#23343D" stroke="#1E1715" stroke-width="0.9"/>',
        f'<rect x="{pcx - 12:.1f}" y="{py + 8:.1f}" width="24" height="{ph - 16:.1f}" fill="#E2528F" stroke="#1E1715" stroke-width="1.1"/>',
        f'<rect x="{px + 8:.1f}" y="{pcy - 12:.1f}" width="{pw - 16:.1f}" height="24" fill="#E2528F" stroke="#1E1715" stroke-width="1.1"/>',
        f'<rect x="{px + pw*0.21:.1f}" y="{py + ph*0.21:.1f}" width="{pw*0.58:.1f}" height="{ph*0.58:.1f}" fill="none" stroke="#E2528F" stroke-width="19"/>',
        f'<rect x="{px + pw*0.21 - 9.5:.1f}" y="{py + ph*0.21 - 9.5:.1f}" width="{pw*0.58 + 19:.1f}" height="{ph*0.58 + 19:.1f}" fill="none" stroke="#1E1715" stroke-width="1.05"/>',
        f'<rect x="{px + pw*0.21 + 9.5:.1f}" y="{py + ph*0.21 + 9.5:.1f}" width="{pw*0.58 - 19:.1f}" height="{ph*0.58 - 19:.1f}" fill="#324A54" stroke="#1E1715" stroke-width="1.05"/>',

        # CRISP M4 ARCHITECTURAL DRAFTING GRID LINES (drawn BEFORE sea so sea covers the 3 water cells cleanly!)
    ]

    for c in range(1, cols):
        cx = x_at(c)
        parts.append(f'<line x1="{cx:.1f}" y1="{pad_y}" x2="{cx:.1f}" y2="{h - pad_y}" stroke="#1E1715" stroke-width="1.05" opacity="0.58"/>')
    for r in range(1, rows):
        ry = y_at(r)
        parts.append(f'<line x1="{pad_x}" y1="{ry:.1f}" x2="{w - pad_x}" y2="{ry:.1f}" stroke="#1E1715" stroke-width="1.05" opacity="0.58"/>')

    # Diagonal Coastal Sea, Piers, Yacht & Plank-Hatched Wooden Promenade cleanly crowning the bottom-right bay (ZERO grid cells inside sea!)
    parts.extend([
        f'<polygon points="{sea_poly}" fill="#3C8B9C"/>',
        f'<polygon points="{deep_poly}" fill="#0F3D61"/>',
        "".join(piers),
        yacht_svg,
        f'<polygon points="{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f} {p4[0]:.1f},{p4[1]:.1f}" fill="#BE8A5D" stroke="#1E1715" stroke-width="1.35"/>',
        "".join(planks),
        palms_svg,
        '</g>',
        # Crisp outer architectural drafting border
        f'<rect x="{pad_x}" y="{pad_y}" width="{gw}" height="{gh}" fill="none" stroke="#1E1715" stroke-width="1.8"/>',
    ])

    # Subtle architectural margin coordinates (A-J, 1-7)
    for c in range(cols):
        parts.append(f'<text x="{x_at(c) + cw/2:.1f}" y="{pad_y - 4.5:.1f}" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-weight="700" font-size="9.5" fill="#5E5049" letter-spacing="1">{chr(65+c)}</text>')
    for r in range(rows):
        parts.append(f'<text x="{pad_x - 9:.1f}" y="{y_at(r) + ch/2 + 3.2:.1f}" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-weight="700" font-size="9.5" fill="#5E5049">{r+1}</text>')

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

    # Board viewport: 2100 x 1470 (exact 10:7 aspect ratio -> 21in x 14.7in Vector PDF!)
    city_svg = build_true_m4_svg(2016, 1146, COLS, ROWS)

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
    promenade_lbl = "COASTAL BAY · PROMENADE" if en else "BAIE CÔTIÈRE · PROMENADE"
    zone_key = (
        [("#E9A63B", "HACIENDA (3)", "Sell / Kidnap"), ("#8E1E29", "BANK (4)", "Weapons"), ("#E2528F", "PLAZA CASINO (4)", "Drugs"), ("#EFE7D8", "56 OPEN LOTS", "Build")]
        if en else
        [("#E9A63B", "HACIENDA (3)", "Vente / Enlèv."), ("#8E1E29", "BANQUE (4)", "Armes"), ("#E2528F", "CASINO (4)", "Drogue"), ("#EFE7D8", "56 TERRAINS", "Construire")]
    )

    def ladder_track(accent):
        out = []
        for n in range(11):
            cls = "lt-cell lt-max" if n == 10 else ("lt-cell lt-start" if n == 1 else "lt-cell")
            tag = f'<span class="lt-tag">{start_lbl}</span>' if n == 1 else ('<span class="lt-tag lt-obj">OBJ</span>' if n == 10 else '')
            style = f'background:{accent};color:#FAF6EE;' if n == 10 else ''
            out.append(f'<div class="{cls}" style="{style};--acc:{accent}">{tag}<span>{n}</span></div>')
        return "".join(out)

    cells_html = []
    for r in range(ROWS):
        for c in range(COLS):
            if (r, c) in RESIDENCES:
                cells_html.append(f'<div class="ov ov-res"><span class="micro-stamp">{res_lbl}</span></div>')
            elif (r, c) in BANKS:
                cells_html.append(f'''
                <div class="ov ov-bank">
                  <div class="ov-medal"><img src="{ic['action_heist']}"/></div>
                  <div class="ov-name">{bnk_lbl}</div>
                  <div class="ov-sub">{bnk_sub}</div>
                </div>''')
            elif (r, c) in CASINOS:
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
* {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
html, body {{ width: 2100px; height: 1470px; overflow: hidden; background: #EFE7D8; font-family: 'Space Grotesk', sans-serif; color: #1E1715; }}

.board {{ width: 2100px; height: 1470px; display: flex; flex-direction: column; background: #EFE7D8; }}

.rail {{ height: 148px; padding: 0 42px; display: flex; align-items: center; justify-content: space-between; background: #EFE7D8; position: relative; z-index: 5; }}
.rail.top {{ border-bottom: 1.5px solid #1E1715; }}
.rail.bottom {{ border-top: 1.5px solid #1E1715; }}

.brand-lockup {{ display: flex; align-items: center; gap: 22px; }}
.brand-lockup img.logo {{ height: 94px; width: auto; }}

.zone-key {{ display: flex; flex-direction: column; gap: 4px; border-left: 1.2px solid rgba(30,23,21,0.3); padding-left: 16px; }}
.zk-item {{ display: flex; align-items: center; gap: 7px; font-size: 11.5px; line-height: 1.1; }}
.zk-dot {{ width: 11px; height: 11px; border: 1.2px solid #1E1715; flex-shrink: 0; }}
.zk-item b {{ font-family: 'Archivo Black', sans-serif; font-size: 10.5px; letter-spacing: 0.05em; }}
.zk-sub {{ color: #5E5049; font-weight: 700; font-size: 10.5px; }}

.track-group {{ display: flex; align-items: center; gap: 18px; }}
.track-badge {{ display: flex; align-items: center; gap: 11px; }}
.track-ic {{ width: 50px; height: 50px; background: #FAF6EE; border: 1.4px solid #1E1715; display: flex; align-items: center; justify-content: center; }}
.track-ic img {{ width: 35px; height: 35px; object-fit: contain; }}
.track-meta .t-name {{ font-family: 'Archivo Black', sans-serif; font-size: 20px; letter-spacing: 0.04em; line-height: 1.05; }}
.track-meta .t-link {{ font-size: 10px; font-weight: 700; letter-spacing: 0.1em; color: #5E5049; margin-top: 2px; }}

.ladder {{ display: flex; border: 1.6px solid #1E1715; background: #FAF6EE; }}
.lt-cell {{ width: 92px; height: 74px; border-right: 1.2px solid rgba(30,23,21,0.45); border-bottom: 4.5px solid var(--acc); display: flex; align-items: center; justify-content: center; font-family: 'Archivo Black', sans-serif; font-size: 26px; position: relative; }}
.lt-cell:last-child {{ border-right: none; }}
.lt-cell.lt-start {{ background: #F5E6C8; }}
.lt-cell.lt-max {{ border-bottom: 4.5px solid #1E1715; }}
.lt-tag {{ position: absolute; top: -11px; left: 50%; transform: translateX(-50%); background: #1E1715; color: #FAF6EE; font-family: 'Space Grotesk', sans-serif; font-size: 9px; font-weight: 700; letter-spacing: 0.09em; padding: 1px 7px; white-space: nowrap; }}
.lt-tag.lt-obj {{ background: #E9A63B; color: #1E1715; border: 1px solid #1E1715; }}

.sym-strip {{ border: 1.4px solid #1E1715; background: #FAF6EE; padding: 7px 16px 6px; display: flex; flex-direction: column; gap: 5px; }}
.sym-hdr {{ font-size: 9.5px; font-weight: 700; letter-spacing: 0.09em; color: #8E1E29; text-align: center; }}
.sym-row {{ display: flex; align-items: center; gap: 14px; }}
.sym-item {{ display: flex; flex-direction: column; align-items: center; gap: 2px; width: 68px; }}
.sym-dot {{ width: 38px; height: 38px; border-radius: 999px; background: #FAF6EE; border: 1.5px solid #1E1715; border-bottom: 3px solid var(--sc); display: flex; align-items: center; justify-content: center; }}
.sym-dot img {{ width: 24px; height: 24px; object-fit: contain; }}
.sym-item span {{ font-size: 8.5px; font-weight: 700; letter-spacing: 0.04em; color: #1E1715; }}

.city-stage {{ flex: 1; position: relative; padding: 14px 42px; background: #EFE7D8; overflow: hidden; }}
.city-svg-wrap {{ position: absolute; inset: 14px 42px; overflow: hidden; }}

.atlas-cap {{ position: absolute; z-index: 6; font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 10px; letter-spacing: 0.16em; text-transform: uppercase; padding: 2px 10px; background: #EFE7D8; border: 1.2px solid #1E1715; color: #1E1715; }}
.cap-plaza {{ top: 344px; left: 50%; transform: translateX(-50%); }}
.cap-prom {{ bottom: 38px; right: 76px; background: rgba(239,231,216,0.94); }}

.grid {{ position: relative; z-index: 4; width: 100%; height: 100%; padding: 16px 22px; display: grid; grid-template-columns: repeat(10, 1fr); grid-template-rows: repeat(7, 1fr); }}

.ov {{ position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
.ov-res {{ justify-content: flex-end; padding-bottom: 5px; }}
.micro-stamp {{ font-family: 'Space Grotesk', sans-serif; font-size: 8px; font-weight: 700; letter-spacing: 0.09em; color: #1E1715; background: rgba(239,231,216,0.9); padding: 1.5px 6px; border-top: 1px solid rgba(30,23,21,0.35); white-space: nowrap; }}

.ov-bank, .ov-casino {{ gap: 2px; }}
.ov-medal {{ width: 38px; height: 38px; border-radius: 999px; background: #FAF6EE; border: 1.6px solid #1E1715; display: flex; align-items: center; justify-content: center; }}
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
    """Clean 1600x1050 10×7 True M4 Barragán Modernist Atlas backdrop aligned 1:1 with the web app's 10×7 grid."""
    svg = build_true_m4_svg(1600, 1050, COLS, ROWS)
    return f'<!DOCTYPE html><html><body style="margin:0;padding:0;width:1600px;height:1050px;overflow:hidden;">{svg}</body></html>'


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])

        pg_bg = browser.new_page(viewport={"width": 1600, "height": 1050}, device_scale_factor=1)
        pg_bg.set_content(build_backdrop_only_html(), wait_until="load")
        bg_png = os.path.join(ART_RISO, "riso_board_map.png")
        pg_bg.screenshot(path=bg_png)
        Image.open(bg_png).convert("RGB").save(os.path.join(PUBLIC_ART, "riso_board_map.webp"), "WEBP", quality=92)
        pg_bg.close()
        print(f"  [v12 10x7 TRUE M4 BACKDROP OK] {bg_png}")

        # 2100x1470 @ dpr=3 -> 6300x4410px @ 300 DPI (exact 21" x 14.7" / 533.4 x 373.4mm folding board!)
        pg = browser.new_page(viewport={"width": 2100, "height": 1470}, device_scale_factor=3)
        for lang in ("en", "fr"):
            out_dir = os.path.join(OUT_ROOT, lang, "board")
            os.makedirs(out_dir, exist_ok=True)
            out_png = os.path.join(out_dir, f"cartel_city_board_{lang}_300dpi.png")
            out_pdf = os.path.join(out_dir, f"Cartel_City_Board_{lang.upper()}.pdf")
            pg.set_content(build_board_html(lang), wait_until="load")
            pg.wait_for_timeout(150)
            pg.screenshot(path=out_png)
            im = Image.open(out_png).convert("RGB")
            im.save(out_png, dpi=(300, 300), optimize=True)
            # 21in * 96px/in = 2016px -> scale = 2016/2100 = 0.96
            pg.pdf(
                path=out_pdf,
                width="21in",
                height="14.7in",
                scale=0.96,
                print_background=True,
                margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            )
            print(f"  [v12 10x7 VECTOR BOARD PDF + 300 DPI PNG OK] {out_pdf} | {out_png} ({im.size})")
        browser.close()


if __name__ == "__main__":
    main()
