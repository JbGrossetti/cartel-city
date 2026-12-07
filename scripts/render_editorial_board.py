#!/usr/bin/env python3
"""
Cartel City — v9 M4 Luis Barragán Modernist Atlas City Board Renderer (300 DPI + Web Backdrop)
Faithfully translates Concept M4 (Luis Barragán Modernist Courtyard Atlas) into a razor-sharp,
playable 8x6 tabletop board (5400x3780px @ 300 DPI) + 1:1 grid-aligned Web App backdrop:
  - Archival Limestone Paper (#EFE7D8) & Espresso Ink (#1E1715)
  - Warm Sandstone Cross-Avenues (#D6BE9B) intersecting at PLAZA CENTRAL
  - 4 Corner Hacienda Estates (Residences): Bougainvillea Pink + Sandstone modernist architecture + Azul swimming pool + palms
  - 4 Oxblood Recessed Courtyard Banks (#8E1E29 / #66131C depth bevels) -> bridged to Top Oxblood Weapons Track
  - Central 2x2 PLAZA CENTRAL Casinos: Deep Mineral Slate (#324A54) stitched with iconic Bougainvillea Pink (#E2528F) architectural cross & plaza ring -> bridged to Bottom Drugs Track
  - Diagonal Wooden Coastal Promenade (#B8845A with plank hatching) + Deep Coastal Navy (#12486B) & Azul Pool (#4E9AA8) bay + piers + palms
  - 36 calm, whisper-quiet architectural Open City Lots with minimalist Barragán courtyard frame ticks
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


def palm_star(cx: float, cy: float, r: float = 7.5, col: str = "#1E1715") -> str:
    """Minimalist M4 Barragán geometric 7-frond palm star."""
    lines = []
    for k in range(7):
        ang = math.radians(k * (360 / 7) - 90)
        x2 = cx + math.cos(ang) * r
        y2 = cy + math.sin(ang) * r
        lines.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="1.35" stroke-linecap="round"/>')
    lines.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.4" fill="{col}"/>')
    return "".join(lines)


def build_m4_city_svg(w: int, h: int, cols=8, rows=6) -> str:
    """Pure vector M4 Luis Barragán Modernist Courtyard Atlas aligned 1:1 with the 8x6 grid."""
    pad_x, pad_y = 22, 16
    gw = w - pad_x * 2
    gh = h - pad_y * 2
    cw = gw / cols
    ch = gh / rows

    def x_at(c):
        return pad_x + c * cw

    def y_at(r):
        return pad_y + r * ch

    # Plaza Central 2x2 exact box (cols 3..5, rows 2..4)
    px, py, pw, ph = x_at(3), y_at(2), cw * 2, ch * 2
    pcx, pcy = px + pw / 2, py + ph / 2

    # Diagonal Coastal Promenade geometry sweeping across bottom-right waterfront
    # From bottom edge around col 3.65 to right edge around row 4.35
    bx1, by1 = x_at(3.45), h + 6
    bx2, by2 = w + 6, y_at(4.32)
    dx_b, dy_b = bx2 - bx1, by2 - by1
    blen = math.hypot(dx_b, dy_b)
    # Normal pointing toward bottom-right sea
    nx, ny = -dy_b / blen, dx_b / blen
    if ny < 0:
        nx, ny = -nx, -ny
    boardwalk_w = 24.0

    # Boardwalk polygon
    p1 = (bx1, by1)
    p2 = (bx2, by2)
    p3 = (bx2 + nx * boardwalk_w, by2 + ny * boardwalk_w)
    p4 = (bx1 + nx * boardwalk_w, by1 + ny * boardwalk_w)

    # Plank hatching lines along the diagonal boardwalk
    planks = []
    n_planks = 54
    for i in range(n_planks + 1):
        t = i / n_planks
        sx = p1[0] + (p2[0] - p1[0]) * t
        sy = p1[1] + (p2[1] - p1[1]) * t
        ex = sx + nx * boardwalk_w
        ey = sy + ny * boardwalk_w
        planks.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="#1E1715" stroke-width="1.05" opacity="0.62"/>')

    # Two minimalist wooden piers jutting perpendicularly into Deep Coastal Navy bay
    piers = []
    for t_pier, plen in [(0.42, 48), (0.68, 56)]:
        mx = p4[0] + (p3[0] - p4[0]) * t_pier
        my = p4[1] + (p3[1] - p4[1]) * t_pier
        tx, ty = dx_b / blen, dy_b / blen
        pw_half = 8.0
        q1 = (mx - tx * pw_half, my - ty * pw_half)
        q2 = (mx + tx * pw_half, my + ty * pw_half)
        q3 = (q2[0] + nx * plen, q2[1] + ny * plen)
        q4 = (q1[0] + nx * plen, q1[1] + ny * plen)
        piers.append(f'<polygon points="{q1[0]:.1f},{q1[1]:.1f} {q2[0]:.1f},{q2[1]:.1f} {q3[0]:.1f},{q3[1]:.1f} {q4[0]:.1f},{q4[1]:.1f}" fill="#C7966B" stroke="#1E1715" stroke-width="1.3"/>')
        for k in range(1, 6):
            kt = k / 6
            lx1 = q1[0] + (q4[0] - q1[0]) * kt
            ly1 = q1[1] + (q4[1] - q1[1]) * kt
            lx2 = q2[0] + (q3[0] - q2[0]) * kt
            ly2 = q2[1] + (q3[1] - q2[1]) * kt
            piers.append(f'<line x1="{lx1:.1f}" y1="{ly1:.1f}" x2="{lx2:.1f}" y2="{ly2:.1f}" stroke="#1E1715" stroke-width="0.9" opacity="0.55"/>')

    # Sea polygon below boardwalk
    sea_poly = f"{p4[0]:.1f},{p4[1]:.1f} {p3[0]:.1f},{p3[1]:.1f} {w+10},{h+10} {p4[0]:.1f},{h+10}"
    deep_poly = f"{p4[0]+nx*28:.1f},{p4[1]+ny*28:.1f} {p3[0]+nx*28:.1f},{p3[1]+ny*28:.1f} {w+10},{h+10} {p4[0]:.1f},{h+10}"

    # Minimalist Barragán architectural pool plazas in quiet empty lots (top-left, west, east) for subtle rhythm
    decor_plazas = [
        # Subtle turquoise reflecting pool accents on selected quiet parcels (very soft so buildings pop!)
        f'<rect x="{x_at(1)+18:.1f}" y="{y_at(0)+16:.1f}" width="{cw*0.36:.1f}" height="{ch*0.24:.1f}" fill="#56A3B0" opacity="0.22" stroke="#1E1715" stroke-width="0.9" stroke-opacity="0.28"/>',
        f'<rect x="{x_at(0)+16:.1f}" y="{y_at(3)+ch*0.58:.1f}" width="{cw*0.38:.1f}" height="{ch*0.24:.1f}" fill="#56A3B0" opacity="0.22" stroke="#1E1715" stroke-width="0.9" stroke-opacity="0.28"/>',
        f'<rect x="{x_at(6)+cw*0.48:.1f}" y="{y_at(1)+16:.1f}" width="{cw*0.36:.1f}" height="{ch*0.24:.1f}" fill="#E2528F" opacity="0.14" stroke="#1E1715" stroke-width="0.9" stroke-opacity="0.22"/>',
        f'<rect x="{x_at(1)+cw*0.48:.1f}" y="{y_at(4)+ch*0.58:.1f}" width="{cw*0.36:.1f}" height="{ch*0.24:.1f}" fill="#E9A63B" opacity="0.16" stroke="#1E1715" stroke-width="0.9" stroke-opacity="0.22"/>',
    ]

    # Scattered minimalist M4 palm stars along boulevards & coastal promenade
    palm_coords = [
        (x_at(1.18), y_at(0.76)), (x_at(1.30), y_at(0.84)),
        (x_at(6.82), y_at(0.76)), (x_at(6.70), y_at(0.84)),
        (x_at(4.15), y_at(5.26)), (x_at(4.32), y_at(5.16)), (x_at(4.82), y_at(4.92)),
        (x_at(5.45), y_at(4.78)), (x_at(6.25), y_at(4.56)), (x_at(6.82), y_at(4.34)),
        (x_at(0.82), y_at(4.84)), (x_at(0.18), y_at(1.22)),
    ]
    palms_svg = "".join(palm_star(px_, py_, 6.8, "#2A221F") for px_, py_ in palm_coords)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        '<defs>',
        '  <pattern id="limestone" width="18" height="18" patternUnits="userSpaceOnUse">',
        '    <circle cx="4" cy="5" r="0.65" fill="#1E1715" opacity="0.038"/>',
        '    <circle cx="13" cy="14" r="0.55" fill="#8E1E29" opacity="0.024"/>',
        '  </pattern>',
        '</defs>',
        # Archival Limestone Paper Base
        f'<rect width="{w}" height="{h}" fill="#EFE7D8"/>',
        f'<rect width="{w}" height="{h}" fill="url(#limestone)"/>',

        # M4 SIGNATURE SANDSTONE CROSS-AVENUES intersecting cleanly through Plaza Central!
        f'<rect x="{x_at(4) - 14:.1f}" y="{pad_y}" width="28" height="{gh}" fill="#D6BE9B" opacity="0.72"/>',
        f'<rect x="{pad_x}" y="{y_at(3) - 14:.1f}" width="{gw}" height="28" fill="#D6BE9B" opacity="0.72"/>',

        # Subtle Oxblood Architectural Corridor linking the 4 Banks around Plaza Central
        f'<rect x="{x_at(2.5):.1f}" y="{y_at(1.5):.1f}" width="{cw*3:.1f}" height="{ch*3:.1f}" rx="18" fill="none" stroke="#8E1E29" stroke-width="2.5" stroke-dasharray="10 8" opacity="0.26"/>',

        # Subtle M4 pool/terrace decorative architectural motifs on quiet blocks
        "".join(decor_plazas),

        # M4 SIGNATURE DIAGONAL COASTAL BAY & WOODEN BOARDWALK PROMENADE (bottom-right)
        f'<polygon points="{sea_poly}" fill="#3E8A9B"/>',
        f'<polygon points="{deep_poly}" fill="#12486B"/>',
        "".join(piers),
        f'<polygon points="{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f} {p4[0]:.1f},{p4[1]:.1f}" fill="#C18F62" stroke="#1E1715" stroke-width="1.6"/>',
        "".join(planks),

        # Minimalist Barragán Palm Stars
        palms_svg,

        # M4 ICONIC PLAZA CENTRAL (Deep Mineral Slate + Bougainvillea Pink geometric courtyard cross!)
        f'<rect x="{px - 4:.1f}" y="{py - 4:.1f}" width="{pw + 8:.1f}" height="{ph + 8:.1f}" rx="8" fill="#324A54" stroke="#1E1715" stroke-width="2.6"/>',
        # Corner slate shadow triangles inside Plaza Central (exact M4 architectural detail!)
        f'<polygon points="{px+8:.1f},{py+8:.1f} {px+56:.1f},{py+8:.1f} {px+8:.1f},{py+56:.1f}" fill="#22343D"/>',
        f'<polygon points="{px+pw-8:.1f},{py+8:.1f} {px+pw-56:.1f},{py+8:.1f} {px+pw-8:.1f},{py+56:.1f}" fill="#22343D"/>',
        f'<polygon points="{px+8:.1f},{py+ph-8:.1f} {px+56:.1f},{py+ph-8:.1f} {px+8:.1f},{py+ph-56:.1f}" fill="#22343D"/>',
        f'<polygon points="{px+pw-8:.1f},{py+ph-8:.1f} {px+pw-56:.1f},{py+ph-8:.1f} {px+pw-8:.1f},{py+ph-56:.1f}" fill="#22343D"/>',
        # Iconic Bougainvillea Pink architectural cross & plaza ring stitching the 4 Casinos together!
        f'<rect x="{pcx - 11:.1f}" y="{py - 2:.1f}" width="22" height="{ph + 4:.1f}" fill="#E2528F"/>',
        f'<rect x="{px - 2:.1f}" y="{pcy - 11:.1f}" width="{pw + 4:.1f}" height="22" fill="#E2528F"/>',
        f'<rect x="{px + pw*0.18:.1f}" y="{py + ph*0.18:.1f}" width="{pw*0.64:.1f}" height="{ph*0.64:.1f}" fill="none" stroke="#E2528F" stroke-width="14"/>',

        # CRISP M4 ARCHITECTURAL HAIRLINE CITY GRID (clean 1.4px architectural lines, NOT heavy dark bars!)
    ]

    for c in range(1, cols):
        cx = x_at(c)
        is_plaza_edge = c in (3, 5)
        parts.append(f'<line x1="{cx:.1f}" y1="{pad_y}" x2="{cx:.1f}" y2="{h - pad_y}" stroke="#1E1715" stroke-width="{2.2 if is_plaza_edge else 1.25}" opacity="{0.82 if is_plaza_edge else 0.36}"/>')

    for r in range(1, rows):
        ry = y_at(r)
        is_plaza_edge = r in (2, 4)
        parts.append(f'<line x1="{pad_x}" y1="{ry:.1f}" x2="{w - pad_x}" y2="{ry:.1f}" stroke="#1E1715" stroke-width="{2.2 if is_plaza_edge else 1.25}" opacity="{0.82 if is_plaza_edge else 0.36}"/>')

    # Crisp architectural outer drafting frame
    parts.append(f'<rect x="{pad_x}" y="{pad_y}" width="{gw}" height="{gh}" rx="6" fill="none" stroke="#1E1715" stroke-width="2.4"/>')

    # 4 Subtle Plaza Central Corner Medallions
    for nc, nr in [(3, 2), (5, 2), (3, 4), (5, 4)]:
        ix, iy = x_at(nc), y_at(nr)
        parts.append(f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="6.5" fill="#FAF6EE" stroke="#1E1715" stroke-width="2"/>')
        parts.append(f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="2.8" fill="#E2528F"/>')

    parts.append("</svg>")
    return "\n".join(parts)


def hacienda_corner_svg() -> str:
    """Mini architectural M4 Luis Barragán Hacienda Estate icon (Pink + Sandstone villa + Azul pool + palms)."""
    return '''<svg viewBox="0 0 110 66" class="hacienda-svg">
      <!-- Azul Swimming Pool -->
      <rect x="64" y="28" width="38" height="26" rx="2" fill="#56A3B0" stroke="#1E1715" stroke-width="1.6"/>
      <rect x="69" y="33" width="28" height="16" fill="#77BCC7" opacity="0.65"/>
      <!-- Sandstone Terrace Base -->
      <rect x="10" y="22" width="52" height="34" fill="#D5B58B" stroke="#1E1715" stroke-width="1.6"/>
      <!-- Iconic Barragán Bougainvillea Pink Main Volume -->
      <rect x="14" y="10" width="32" height="26" fill="#E2528F" stroke="#1E1715" stroke-width="1.6"/>
      <!-- Recessed Courtyard Shadow -->
      <rect x="34" y="26" width="22" height="22" fill="#B89468" stroke="#1E1715" stroke-width="1.3"/>
      <rect x="38" y="30" width="14" height="14" fill="#8E6C47" opacity="0.5"/>
      <!-- Sunburst Apricot Rooftop Accent -->
      <rect x="46" y="14" width="16" height="14" fill="#E9A63B" stroke="#1E1715" stroke-width="1.5"/>
      <!-- Two Crisp M4 Palm Stars -->
      <g stroke="#1E1715" stroke-width="1.2" stroke-linecap="round">
        <line x1="82" y1="10" x2="82" y2="22"/><line x1="76" y1="16" x2="88" y2="16"/><line x1="78" y1="12" x2="86" y2="20"/><line x1="86" y1="12" x2="78" y2="20"/>
        <line x1="97" y1="12" x2="97" y2="22"/><line x1="92" y1="17" x2="102" y2="17"/><line x1="94" y1="14" x2="100" y2="20"/><line x1="100" y1="14" x2="94" y2="20"/>
      </g>
    </svg>'''


def build_board_html(lang: str) -> str:
    logo_uri = b64(os.path.join(BASE, "public/art/logo_2a_riso.png"))
    ic = {
        nm: b64(os.path.join(ICONS, f"{nm}.png"))
        for nm in [
            "tok_weapon", "tok_drug", "bld_residence", "action_heist", "action_casino",
            "symbol_dynamite", "symbol_vehicle", "symbol_war", "symbol_elections", "symbol_reroll",
        ]
    }
    font_disp = b64(os.path.join(FONTS, "ArchivoBlack-Regular.woff2"), "font/woff2")
    font_reg = b64(os.path.join(FONTS, "SpaceGrotesk-Regular.woff2"), "font/woff2")
    font_bold = b64(os.path.join(FONTS, "SpaceGrotesk-Bold.woff2"), "font/woff2")

    city_svg = build_m4_city_svg(1716, 924)

    en = lang == "en"
    wpn_lbl = "WEAPONS" if en else "ARMES"
    wpn_link = "PAY FOR OXBLOOD BANKS" if en else "POUR LES BANQUES"
    drg_lbl = "DRUGS" if en else "DROGUE"
    drg_link = "PAY FOR PLAZA CASINOS" if en else "POUR LES CASINOS"
    start_lbl = "START" if en else "DÉPART"
    res_lbl = "HACIENDA" if en else "HACIENDA"
    res_sub = "SELL · KIDNAP" if en else "VENTE · ENLÈV."
    bnk_lbl = "BANK" if en else "BANQUE"
    bnk_sub = "USE WEAPONS" if en else "PISTE ARMES"
    cas_lbl = "CASINO"
    cas_sub = "USE DRUGS" if en else "PISTE DROGUE"
    sym_hdr = "EVENT SYMBOLS — TRIGGER AT 3 (4P) · 4 (5P) · 5 (6P)" if en else "SYMBOLES — SEUIL : 3 (4J) · 4 (5J) · 5 (6J)"
    sym_items = [
        ("symbol_dynamite", "DESTROY BLDG" if en else "DÉTRUIRE BÂT.", "#8E1E29"),
        ("symbol_vehicle", "MOVE ALL" if en else "TOUS BOUGENT", "#E9A63B"),
        ("symbol_war", "-2 CORRUPT" if en else "-2 CORRUPT.", "#8E1E29"),
        ("symbol_elections", "ELECTIONS" if en else "ÉLECTIONS", "#E2528F"),
        ("symbol_reroll", "REDRAW HAND" if en else "REPIOCHER", "#4E9AA8"),
    ]
    strip_lbl = "PLAZA CENTRAL · CASINOS" if en else "PLAZA CENTRAL · CASINOS"
    harbor_lbl = "COASTAL PROMENADE" if en else "PROMENADE CÔTIÈRE"
    zone_key = (
        [("#E9A63B", "HACIENDA", "Sell / Kidnap"), ("#8E1E29", "BANK", "Weapons"), ("#E2528F", "PLAZA CASINO", "Drugs"), ("#FAF6EE", "OPEN LOT", "Build")]
        if en else
        [("#E9A63B", "HACIENDA", "Vente / Enlèv."), ("#8E1E29", "BANQUE", "Armes"), ("#E2528F", "CASINO", "Drogue"), ("#FAF6EE", "TERRAIN", "Construire")]
    )

    residences = {(0, 0), (0, 7), (5, 0), (5, 7)}
    banks = {(1, 2), (1, 5), (4, 2), (4, 5)}
    casinos = {(2, 3), (2, 4), (3, 3), (3, 4)}

    def track_cells(accent):
        out = []
        for n in range(11):
            cls = "t-cell t-max" if n == 10 else ("t-cell t-start" if n == 1 else "t-cell")
            tag = f'<span class="t-tag">{start_lbl}</span>' if n == 1 else ('<span class="t-tag t-obj">OBJ</span>' if n == 10 else '')
            style = f'background:{accent};color:#FAF6EE;border-color:#1E1715;' if n == 10 else ''
            out.append(f'<div class="{cls}" style="{style};--acc:{accent}">{tag}<span>{n}</span></div>')
            if n < 10:
                out.append('<span class="t-sep">›</span>')
        return "".join(out)

    # Subtle M4 stepped courtyard accents on 4 quiet interior open lots around Plaza Central (like M4's apricot & sand recessed plazas!)
    sand_lots = {(0, 3), (0, 4), (1, 3), (1, 4), (4, 3), (4, 4)}
    apricot_lots = {(2, 1), (2, 2), (3, 5), (4, 1)}

    cells_html = []
    for r in range(6):
        for c in range(8):
            if (r, c) in residences:
                cells_html.append(f'''
                <div class="cell cell-res">
                  {hacienda_corner_svg()}
                  <div class="res-bar">
                    <span class="cell-title ink">{res_lbl}</span>
                    <span class="cell-pill ink-pill">{res_sub}</span>
                  </div>
                </div>''')
            elif (r, c) in banks:
                # Iconic M4 recessed architectural Oxblood courtyard frame!
                cells_html.append(f'''
                <div class="cell cell-bank">
                  <div class="bank-inner">
                    <div class="ic-badge sq"><img src="{ic['action_heist']}"/></div>
                    <div class="cell-title white">{bnk_lbl}</div>
                    <div class="cell-pill gold-pill">{bnk_sub}</div>
                  </div>
                </div>''')
            elif (r, c) in casinos:
                # Iconic M4 Plaza Central Mineral Slate + Bougainvillea Pink inset!
                cells_html.append(f'''
                <div class="cell cell-casino">
                  <div class="ic-badge"><img src="{ic['action_casino']}"/></div>
                  <div class="cell-title white">{cas_lbl}</div>
                  <div class="cell-pill pink-pill">{cas_sub}</div>
                </div>''')
            else:
                extra_cls = " lot-sand" if (r, c) in sand_lots else (" lot-apricot" if (r, c) in apricot_lots else "")
                cells_html.append(f'''
                <div class="cell cell-lot{extra_cls}">
                  <div class="lot-recess"></div>
                </div>''')

    syms_html = "".join(
        f'<div class="sym-item"><div class="sym-ring" style="--sc:{col}"><img src="{ic[nm]}"/></div><span>{lbl}</span></div>'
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

/* BARRAGAN EDITORIAL RAILS */
.rail {{ height: 150px; padding: 0 42px; display: flex; align-items: center; justify-content: space-between; background: #EFE7D8; position: relative; z-index: 5; }}
.rail.top {{ border-bottom: 2.5px solid #1E1715; }}
.rail.bottom {{ border-top: 2.5px solid #1E1715; }}

.brand-lockup {{ display: flex; align-items: center; gap: 20px; }}
.brand-lockup img.logo {{ height: 94px; width: auto; }}

.zone-key {{ display: flex; flex-direction: column; gap: 4px; border-left: 2px solid rgba(30,23,21,0.22); padding-left: 16px; }}
.zk-item {{ display: flex; align-items: center; gap: 7px; font-size: 11px; line-height: 1.1; }}
.zk-dot {{ width: 11px; height: 11px; border-radius: 2px; border: 1.5px solid #1E1715; flex-shrink: 0; }}
.zk-item b {{ font-family: 'Archivo Black', sans-serif; font-size: 10px; letter-spacing: 0.04em; }}
.zk-sub {{ color: #5E5049; font-weight: 700; font-size: 10px; }}

.track-group {{ display: flex; align-items: center; gap: 16px; }}
.track-badge {{ display: flex; align-items: center; gap: 12px; }}
.track-icon {{ width: 60px; height: 60px; border-radius: 8px; background: #FAF6EE; border: 2.2px solid #1E1715; box-shadow: 3px 3px 0 var(--acc); display: flex; align-items: center; justify-content: center; }}
.track-icon img {{ width: 42px; height: 42px; object-fit: contain; }}
.track-meta .t-name {{ font-family: 'Archivo Black', sans-serif; font-size: 20px; letter-spacing: 0.02em; line-height: 1.05; }}
.track-meta .t-link {{ display: inline-block; margin-top: 4px; font-size: 9.5px; font-weight: 700; letter-spacing: 0.07em; padding: 2px 7px; border-radius: 3px; color: #FAF6EE; background: var(--acc); }}

.track-row {{ display: flex; align-items: center; gap: 5px; }}
.t-cell {{ width: 76px; height: 76px; border-radius: 6px; background: #FAF6EE; border: 2px solid #1E1715; border-bottom: 5px solid var(--acc); display: flex; align-items: center; justify-content: center; font-family: 'Archivo Black', sans-serif; font-size: 29px; position: relative; }}
.t-cell.t-start {{ background: #F7E8C9; }}
.t-cell.t-max {{ border-bottom: 5px solid #1E1715; }}
.t-tag {{ position: absolute; top: -11px; left: 50%; transform: translateX(-50%); background: #1E1715; color: #FAF6EE; font-family: 'Space Grotesk', sans-serif; font-size: 9px; font-weight: 700; letter-spacing: 0.08em; padding: 1.5px 6px; border-radius: 3px; white-space: nowrap; }}
.t-tag.t-obj {{ background: #E9A63B; color: #1E1715; border: 1.4px solid #1E1715; }}
.t-sep {{ font-weight: 700; font-size: 18px; color: #9C8B79; }}

/* 5-SYMBOL STRIP */
.sym-strip {{ background: #FAF6EE; border: 2px solid #1E1715; border-radius: 8px; padding: 7px 14px 6px; display: flex; flex-direction: column; gap: 5px; }}
.sym-hdr {{ font-size: 9px; font-weight: 700; letter-spacing: 0.08em; color: #8E1E29; text-align: center; }}
.sym-row {{ display: flex; align-items: center; gap: 10px; }}
.sym-item {{ display: flex; flex-direction: column; align-items: center; gap: 3px; width: 66px; }}
.sym-ring {{ width: 38px; height: 38px; border-radius: 999px; background: #FAF6EE; border: 2px solid #1E1715; box-shadow: 2px 2px 0 var(--sc); display: flex; align-items: center; justify-content: center; }}
.sym-ring img {{ width: 25px; height: 25px; object-fit: contain; }}
.sym-item span {{ font-size: 8px; font-weight: 700; letter-spacing: 0.03em; color: #1E1715; text-align: center; white-space: nowrap; }}

/* CENTER M4 BARRAGAN COURTYARD ATLAS */
.city-stage {{ flex: 1; position: relative; padding: 16px 42px; background: #E6DAC6; overflow: hidden; }}
.city-svg-wrap {{ position: absolute; inset: 16px 42px; border-radius: 6px; overflow: hidden; border: 2.5px solid #1E1715; }}

.district-tag {{ position: absolute; z-index: 6; font-family: 'Archivo Black', sans-serif; font-size: 10.5px; letter-spacing: 0.14em; padding: 3px 12px; border-radius: 3px; border: 1.8px solid #1E1715; background: #FAF6EE; }}
.tag-strip {{ top: 318px; left: 50%; transform: translateX(-50%); color: #324A54; box-shadow: 2.5px 2.5px 0 #E2528F; }}
.tag-harbor {{ bottom: 4px; right: 274px; color: #12486B; box-shadow: 2.5px 2.5px 0 #C18F62; }}

/* 8x6 ARCHITECTURAL GRID */
.grid {{ position: relative; z-index: 4; width: 100%; height: 100%; padding: 16px 22px; display: grid; grid-template-columns: repeat(8, 1fr); grid-template-rows: repeat(6, 1fr); gap: 12px; }}

.cell {{ border-radius: 4px; position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 6px; }}

/* WHISPER-QUIET M4 STEPPED COURTYARD OPEN LOTS */
.cell-lot {{
  background: rgba(250, 246, 238, 0.42);
  border: 1px solid rgba(30, 23, 21, 0.12);
}}
.cell-lot .lot-recess {{
  width: 66%; height: 64%; border-radius: 2px;
  border: 1.1px solid rgba(30, 23, 21, 0.16);
  background: rgba(214, 190, 155, 0.12);
  box-shadow: inset 5px 5px 0 rgba(30, 23, 21, 0.04);
}}
.cell-lot.lot-sand .lot-recess {{
  background: rgba(214, 190, 155, 0.34);
  border-color: rgba(30, 23, 21, 0.24);
  box-shadow: inset 7px 7px 0 rgba(160, 132, 96, 0.24);
}}
.cell-lot.lot-apricot .lot-recess {{
  background: rgba(233, 166, 59, 0.24);
  border-color: rgba(30, 23, 21, 0.24);
  box-shadow: inset 7px 7px 0 rgba(196, 128, 36, 0.2);
}}

/* 4 CORNER M4 HACIENDA ESTATES (RESIDENCES) */
.cell-res {{
  background: #F4E6CE;
  border: 2.5px solid #1E1715;
  box-shadow: 4px 4px 0 #E9A63B;
  justify-content: space-between;
  padding: 6px 8px 7px;
}}
.hacienda-svg {{ width: 122px; height: 74px; display: block; }}
.res-bar {{ width: 100%; display: flex; align-items: center; justify-content: space-between; gap: 4px; border-top: 1.4px solid rgba(30,23,21,0.22); padding-top: 4px; }}

/* 4 OXBLOOD RECESSED COURTYARD BANKS */
.cell-bank {{
  background: #8E1E29;
  border: 2.5px solid #1E1715;
  box-shadow: inset 12px 12px 0 #5C1119, inset -6px -6px 0 #A82835, 4px 4px 0 #1E1715;
  padding: 10px;
}}
.bank-inner {{ display: flex; flex-direction: column; align-items: center; gap: 4px; }}

/* 4 PLAZA CENTRAL CASINOS (DEEP MINERAL SLATE + BOUGAINVILLEA PINK) */
.cell-casino {{
  background: rgba(50, 74, 84, 0.90);
  border: 2.5px solid #E2528F;
  box-shadow: inset 0 0 0 2px #1E1715, 3px 3px 0 #1E1715;
  gap: 4px;
}}

.ic-badge {{ width: 46px; height: 46px; border-radius: 999px; background: #FAF6EE; border: 2px solid #1E1715; display: flex; align-items: center; justify-content: center; }}
.ic-badge.sq {{ border-radius: 8px; }}
.ic-badge img {{ width: 30px; height: 30px; object-fit: contain; }}

.cell-title {{ font-family: 'Archivo Black', sans-serif; font-size: 13.5px; letter-spacing: 0.04em; line-height: 1.05; }}
.cell-title.ink {{ color: #1E1715; font-size: 11.5px; }}
.cell-title.white {{ color: #FAF6EE; }}
.cell-pill {{ font-size: 8.5px; font-weight: 700; letter-spacing: 0.07em; padding: 2px 7px; border-radius: 3px; }}
.cell-pill.ink-pill {{ background: #1E1715; color: #E9A63B; font-size: 8px; }}
.cell-pill.gold-pill {{ background: rgba(30, 23, 21, 0.35); color: #F7D89C; border: 1px solid rgba(247, 216, 156, 0.4); }}
.cell-pill.pink-pill {{ background: #E2528F; color: #FAF6EE; }}
</style>
</head>
<body>
  <div class="board">
    <!-- TOP RAIL: LOGO + 4-ZONE KEY + OXBLOOD WEAPONS TRACK -->
    <div class="rail top">
      <div class="brand-lockup">
        <img src="{logo_uri}" class="logo"/>
        <div class="zone-key">{key_html}</div>
      </div>
      <div class="track-group">
        <div class="track-badge" style="--acc:#8E1E29">
          <div class="track-icon"><img src="{ic['tok_weapon']}"/></div>
          <div class="track-meta">
            <div class="t-name" style="color:#8E1E29">{wpn_lbl}</div>
            <div class="t-link">{wpn_link}</div>
          </div>
        </div>
        <div class="track-row">{track_cells('#8E1E29')}</div>
      </div>
    </div>

    <!-- CENTER M4 LUIS BARRAGAN COURTYARD ATLAS -->
    <div class="city-stage">
      <div class="city-svg-wrap">{city_svg}</div>
      <div class="district-tag tag-strip">{strip_lbl}</div>
      <div class="district-tag tag-harbor">{harbor_lbl}</div>
      <div class="grid">
        {''.join(cells_html)}
      </div>
    </div>

    <!-- BOTTOM RAIL: 5-SYMBOL BAR + BOUGAINVILLEA/SLATE DRUGS TRACK -->
    <div class="rail bottom">
      <div class="sym-strip">
        <div class="sym-hdr">{sym_hdr}</div>
        <div class="sym-row">{syms_html}</div>
      </div>
      <div class="track-group">
        <div class="track-badge" style="--acc:#E2528F">
          <div class="track-icon"><img src="{ic['tok_drug']}"/></div>
          <div class="track-meta">
            <div class="t-name" style="color:#324A54">{drg_lbl}</div>
            <div class="t-link" style="background:#324A54;border-bottom:2px solid #E2528F;">{drg_link}</div>
          </div>
        </div>
        <div class="track-row">{track_cells('#E2528F')}</div>
      </div>
    </div>
  </div>
</body>
</html>'''


def build_backdrop_only_html() -> str:
    """Clean 1600x900 M4 Barragán Modernist Atlas backdrop aligned 1:1 with the web app's 8x6 grid."""
    svg = build_m4_city_svg(1600, 900)
    return f'<!DOCTYPE html><html><body style="margin:0;padding:0;width:1600px;height:900px;overflow:hidden;">{svg}</body></html>'


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])

        # 1. Export clean M4 architectural city backdrop for the Web App (1600x900)
        pg_bg = browser.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=1)
        pg_bg.set_content(build_backdrop_only_html(), wait_until="load")
        bg_png = os.path.join(ART_RISO, "riso_board_map.png")
        pg_bg.screenshot(path=bg_png)
        Image.open(bg_png).convert("RGB").save(os.path.join(PUBLIC_ART, "riso_board_map.webp"), "WEBP", quality=92)
        pg_bg.close()
        print(f"  [v9 M4 BOARD BACKDROP OK] {bg_png}")

        # 2. Render EN & FR 300 DPI M4 Barragán Folding City Boards (1800x1260 x3 = exact 5400x3780px!)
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
            print(f"  [v9 M4 300 DPI BOARD OK] {out_path} ({im.size})")
        browser.close()


if __name__ == "__main__":
    main()
