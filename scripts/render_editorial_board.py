#!/usr/bin/env python3
"""
Cartel City — v8 Vignelli × Mucho Graphic Architectural City Board Renderer
Renders razor-sharp vector urban cartography at exact 300 DPI (5400x3780px):
  - ZERO spreadsheet noise: removes all 48 unused A1..H6 coordinates, 36 repeated "BUILD PLOT" labels, and 36 '+' crosshairs.
  - Instant 3-Second Figure-Ground Zoning:
      * 4 Mustard Corner Estates (RESIDENCE · SELL & KIDNAP)
      * 4 Coral Financial Ring Banks (BANK · WEAPONS) linked by a subtle Coral transit loop
      * 4 Cobalt Neon Strip Casinos (CASINO · DRUGS) framed by a Cobalt downtown plaza ring
      * 36 calm, whisper-quiet architectural Open City Lots with minimalist corner tile-alignment ticks
  - Direct Visual Color Bridges on the Rails:
      * Top Coral Rail: WEAPONS TRACK -> PAY FOR BANKS
      * Bottom Cobalt Rail: DRUGS TRACK -> PAY FOR CASINOS
      * Bottom-Left Actionable 5-Symbol Trigger Legend
  - Subtle graphic coastal metropolis geography: Cartel Harbor (yacht, pier, lighthouse), Palm Parks & Boulevards.
  - Also exports a matching 1600x900 1:1 grid-aligned backdrop for the live Web App.
"""

import base64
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


def build_city_svg(w: int, h: int, cols=8, rows=6) -> str:
    """Calm Vignelli × Mucho architectural coastal city map aligned 1:1 to the 8x6 block grid."""
    pad_x, pad_y = 24, 18
    gw = w - pad_x * 2
    gh = h - pad_y * 2
    cw = gw / cols
    ch = gh / rows

    def x_at(c):
        return pad_x + c * cw

    def y_at(r):
        return pad_y + r * ch

    # Downtown (Casinos D3..E4 -> cols 3..5, rows 2..4)
    dx, dy, dw, dh = x_at(3), y_at(2), cw * 2, ch * 2
    # Financial Ring connecting the 4 Bank centers: (2.5,1.5), (5.5,1.5), (5.5,4.5), (2.5,4.5)
    fx, fy, fw, fh = x_at(2.5), y_at(1.5), cw * 3, ch * 3

    # Subtle coastal shoreline sweeping across bottom-right waterfront
    coast_path = (
        f"M {x_at(4.35):.1f} {h + 10} "
        f"C {x_at(4.9):.1f} {y_at(5.05):.1f}, {x_at(6.1):.1f} {y_at(4.55):.1f}, {x_at(7.15):.1f} {y_at(4.2):.1f} "
        f"C {x_at(7.6):.1f} {y_at(4.02):.1f}, {x_at(7.85):.1f} {y_at(3.65):.1f}, {w + 10} {y_at(3.25):.1f} "
        f"L {w + 10} {h + 10} Z"
    )
    shallow_path = (
        f"M {x_at(4.7):.1f} {h + 10} "
        f"C {x_at(5.25):.1f} {y_at(5.25):.1f}, {x_at(6.35):.1f} {y_at(4.82):.1f}, {x_at(7.3):.1f} {y_at(4.5):.1f} "
        f"C {x_at(7.72):.1f} {y_at(4.34):.1f}, {x_at(7.9):.1f} {y_at(4.0):.1f}, {w + 10} {y_at(3.65):.1f} "
        f"L {w + 10} {h + 10} Z"
    )

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        '<defs>',
        '  <pattern id="fine-grain" width="16" height="16" patternUnits="userSpaceOnUse">',
        '    <circle cx="3" cy="3" r="0.6" fill="#16161B" opacity="0.035"/>',
        '    <circle cx="11" cy="11" r="0.5" fill="#16161B" opacity="0.025"/>',
        '  </pattern>',
        '</defs>',
        # Warm stone urban base
        f'<rect width="{w}" height="{h}" fill="#EAE3D2"/>',
        f'<rect width="{w}" height="{h}" fill="url(#fine-grain)"/>',

        # Whisper-soft graphic parks (top-left botanical park + east greenbelt)
        f'<rect x="{x_at(1)+8:.1f}" y="{y_at(0)+8:.1f}" width="{cw-16:.1f}" height="{ch-16:.1f}" rx="12" fill="#DCE6D5"/>',
        f'<circle cx="{x_at(1.32):.1f}" cy="{y_at(0.35):.1f}" r="14" fill="#C7D9BC"/>',
        f'<circle cx="{x_at(1.68):.1f}" cy="{y_at(0.65):.1f}" r="11" fill="#C7D9BC"/>',
        f'<rect x="{x_at(0)+8:.1f}" y="{y_at(2)+8:.1f}" width="{cw-16:.1f}" height="{ch-16:.1f}" rx="12" fill="#DCE6D5"/>',
        f'<circle cx="{x_at(0.65):.1f}" cy="{y_at(2.52):.1f}" r="13" fill="#C7D9BC"/>',
        f'<rect x="{x_at(6)+8:.1f}" y="{y_at(1)+8:.1f}" width="{cw-16:.1f}" height="{ch-16:.1f}" rx="12" fill="#DCE6D5"/>',
        f'<circle cx="{x_at(6.55):.1f}" cy="{y_at(1.45):.1f}" r="12" fill="#C7D9BC"/>',

        # Cartel Harbor (clean coastal water with minimal architectural pier + graphic sailboats)
        f'<path d="{coast_path}" fill="#CBE5DE"/>',
        f'<path d="{shallow_path}" fill="#AED6CC"/>',
        f'<path d="{coast_path}" fill="none" stroke="#149B7A" stroke-width="2.5" stroke-dasharray="10 7" opacity="0.45"/>',
        # Minimalist wooden pier jutting into harbor
        f'<line x1="{x_at(5.85):.1f}" y1="{y_at(5.12):.1f}" x2="{x_at(6.35):.1f}" y2="{y_at(5.48):.1f}" stroke="#149B7A" stroke-width="5" stroke-linecap="round" opacity="0.45"/>',
        # Geometric sailboats
        f'<polygon points="{x_at(6.55):.1f},{y_at(5.48):.1f} {x_at(6.72):.1f},{y_at(5.48):.1f} {x_at(6.62):.1f},{y_at(5.16):.1f}" fill="#FFFDF7" stroke="#149B7A" stroke-width="1.6" opacity="0.85"/>',
        f'<polygon points="{x_at(7.32):.1f},{y_at(4.56):.1f} {x_at(7.45):.1f},{y_at(4.56):.1f} {x_at(7.38):.1f},{y_at(4.32):.1f}" fill="#FFFDF7" stroke="#149B7A" stroke-width="1.4" opacity="0.85"/>',

        # FINANCIAL RING TRANSIT LOOP (Coral dashed architectural metro ring connecting the 4 Banks!)
        f'<rect x="{fx:.1f}" y="{fy:.1f}" width="{fw:.1f}" height="{fh:.1f}" rx="28" fill="none" stroke="#F04E3E" stroke-width="4" stroke-dasharray="12 10" opacity="0.32"/>',

        # DOWNTOWN NEON STRIP PLAZA HALO (Cobalt central district)
        f'<rect x="{dx - 7:.1f}" y="{dy - 7:.1f}" width="{dw + 14:.1f}" height="{dh + 14:.1f}" rx="18" fill="#1E5CE6" opacity="0.11"/>',

        # CLEAN ARCHITECTURAL STREET GRID (calm warm charcoal roads — NOT heavy black jail bars!)
    ]

    # Secondary local streets (calm warm graphite, 6px)
    for c in range(1, cols):
        cx = x_at(c)
        is_major = c in (3, 5)
        sw = 9 if is_major else 5.5
        col = "#2E2E38" if is_major else "#BDB5A2"
        parts.append(f'<line x1="{cx:.1f}" y1="{pad_y}" x2="{cx:.1f}" y2="{h - pad_y}" stroke="{col}" stroke-width="{sw}"/>')
        if is_major:
            parts.append(f'<line x1="{cx:.1f}" y1="{pad_y}" x2="{cx:.1f}" y2="{h - pad_y}" stroke="#F4EFE1" stroke-width="1.2" stroke-dasharray="10 10" opacity="0.6"/>')

    for r in range(1, rows):
        ry = y_at(r)
        is_major = r in (2, 4)
        sw = 9 if is_major else 5.5
        col = "#2E2E38" if is_major else "#BDB5A2"
        parts.append(f'<line x1="{pad_x}" y1="{ry:.1f}" x2="{w - pad_x}" y2="{ry:.1f}" stroke="{col}" stroke-width="{sw}"/>')
        if is_major:
            parts.append(f'<line x1="{pad_x}" y1="{ry:.1f}" x2="{w - pad_x}" y2="{ry:.1f}" stroke="#F4EFE1" stroke-width="1.2" stroke-dasharray="10 10" opacity="0.6"/>')

    # Clean outer perimeter ring road
    parts.append(
        f'<rect x="{pad_x}" y="{pad_y}" width="{gw}" height="{gh}" rx="14" fill="none" stroke="#2E2E38" stroke-width="7"/>'
    )

    # 4 Crisp Vignelli Intersection Nodes framing the Neon Strip Downtown core
    for nc, nr in [(3, 2), (5, 2), (3, 4), (5, 4)]:
        ix, iy = x_at(nc), y_at(nr)
        parts.append(f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="9.5" fill="#FFFDF7" stroke="#16161B" stroke-width="3"/>')
        parts.append(f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="3.6" fill="#1E5CE6"/>')

    parts.append("</svg>")
    return "\n".join(parts)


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

    city_svg = build_city_svg(1716, 924)

    en = lang == "en"
    wpn_lbl = "WEAPONS" if en else "ARMES"
    wpn_link = "PAY FOR CORAL BANKS" if en else "POUR LES BANQUES"
    drg_lbl = "DRUGS" if en else "DROGUE"
    drg_link = "PAY FOR COBALT CASINOS" if en else "POUR LES CASINOS"
    start_lbl = "START" if en else "DÉPART"
    res_lbl = "RESIDENCE" if en else "RÉSIDENCE"
    res_sub = "SELL · KIDNAP" if en else "VENTE · ENLÈV."
    bnk_lbl = "BANK" if en else "BANQUE"
    bnk_sub = "USE WEAPONS" if en else "PISTE ARMES"
    cas_lbl = "CASINO"
    cas_sub = "USE DRUGS" if en else "PISTE DROGUE"
    sym_hdr = "EVENT SYMBOLS — TRIGGER AT 3 (4P) · 4 (5P) · 5 (6P)" if en else "SYMBOLES — SEUIL : 3 (4J) · 4 (5J) · 5 (6J)"
    sym_items = [
        ("symbol_dynamite", "DESTROY BLDG" if en else "DÉTRUIRE BÂT.", "#F04E3E"),
        ("symbol_vehicle", "MOVE ALL" if en else "TOUS BOUGENT", "#F4C427"),
        ("symbol_war", "-2 CORRUPT" if en else "-2 CORRUPT.", "#F04E3E"),
        ("symbol_elections", "ELECTIONS" if en else "ÉLECTIONS", "#1E5CE6"),
        ("symbol_reroll", "REDRAW HAND" if en else "REPIOCHER", "#149B7A"),
    ]
    strip_lbl = "THE NEON STRIP · CASINOS" if en else "QUARTIER CASINOS"
    harbor_lbl = "CARTEL HARBOR" if en else "PORT DU CARTEL"
    zone_key = (
        [("#F4C427", "RESIDENCE", "Sell / Kidnap"), ("#F04E3E", "BANK", "Weapons"), ("#1E5CE6", "CASINO", "Drugs"), ("#FFFDF7", "OPEN LOT", "Build")]
        if en else
        [("#F4C427", "RÉSIDENCE", "Vente / Enlèv."), ("#F04E3E", "BANQUE", "Armes"), ("#1E5CE6", "CASINO", "Drogue"), ("#FFFDF7", "TERRAIN", "Construire")]
    )

    residences = {(0, 0), (0, 7), (5, 0), (5, 7)}
    banks = {(1, 2), (1, 5), (4, 2), (4, 5)}
    casinos = {(2, 3), (2, 4), (3, 3), (3, 4)}

    def track_cells(accent):
        out = []
        for n in range(11):
            cls = "t-cell t-max" if n == 10 else ("t-cell t-start" if n == 1 else "t-cell")
            tag = f'<span class="t-tag">{start_lbl}</span>' if n == 1 else ('<span class="t-tag t-obj">OBJ</span>' if n == 10 else '')
            style = f'background:{accent};color:#FFFDF7;border-color:#16161B;' if n == 10 else ''
            out.append(f'<div class="{cls}" style="{style};--acc:{accent}">{tag}<span>{n}</span></div>')
            if n < 10:
                out.append('<span class="t-sep">›</span>')
        return "".join(out)

    cells_html = []
    for r in range(6):
        for c in range(8):
            if (r, c) in residences:
                cells_html.append(f'''
                <div class="cell cell-res">
                  <img src="{ic['bld_residence']}" class="venue-ic"/>
                  <div class="cell-title ink">{res_lbl}</div>
                  <div class="cell-pill ink-pill">{res_sub}</div>
                </div>''')
            elif (r, c) in banks:
                cells_html.append(f'''
                <div class="cell cell-bank">
                  <div class="ic-badge sq"><img src="{ic['action_heist']}"/></div>
                  <div class="cell-title white">{bnk_lbl}</div>
                  <div class="cell-pill gold-pill">{bnk_sub}</div>
                </div>''')
            elif (r, c) in casinos:
                cells_html.append(f'''
                <div class="cell cell-casino">
                  <div class="ic-badge"><img src="{ic['action_casino']}"/></div>
                  <div class="cell-title white">{cas_lbl}</div>
                  <div class="cell-pill gold-pill">{cas_sub}</div>
                </div>''')
            else:
                # Whisper-quiet architectural build lot — zero repeated text clutter!
                cells_html.append('''
                <div class="cell cell-lot">
                  <span class="lot-corner tl"></span>
                  <span class="lot-corner tr"></span>
                  <span class="lot-corner bl"></span>
                  <span class="lot-corner br"></span>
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
html, body {{ width: 1800px; height: 1260px; overflow: hidden; background: #F4EFE1; font-family: 'Space Grotesk', sans-serif; color: #16161B; }}

.board {{ width: 1800px; height: 1260px; display: flex; flex-direction: column; background: #F4EFE1; }}

/* SWISS EDITORIAL TOP & BOTTOM RAILS */
.rail {{ height: 152px; padding: 0 42px; display: flex; align-items: center; justify-content: space-between; background: #F4EFE1; position: relative; z-index: 5; }}
.rail.top {{ border-bottom: 3.5px solid #16161B; }}
.rail.bottom {{ border-top: 3.5px solid #16161B; }}

.brand-lockup {{ display: flex; align-items: center; gap: 20px; }}
.brand-lockup img.logo {{ height: 96px; width: auto; }}

.zone-key {{ display: flex; flex-direction: column; gap: 4px; border-left: 2.5px solid rgba(22,22,27,0.22); padding-left: 16px; }}
.zk-item {{ display: flex; align-items: center; gap: 7px; font-size: 11px; line-height: 1.1; }}
.zk-dot {{ width: 11px; height: 11px; border-radius: 3px; border: 1.8px solid #16161B; flex-shrink: 0; }}
.zk-item b {{ font-family: 'Archivo Black', sans-serif; font-size: 10px; letter-spacing: 0.04em; }}
.zk-sub {{ color: #525260; font-weight: 700; font-size: 10px; }}

.track-group {{ display: flex; align-items: center; gap: 16px; }}
.track-badge {{ display: flex; align-items: center; gap: 12px; }}
.track-icon {{ width: 62px; height: 62px; border-radius: 12px; background: #FFFDF7; border: 2.8px solid #16161B; box-shadow: 3.5px 3.5px 0 var(--acc); display: flex; align-items: center; justify-content: center; }}
.track-icon img {{ width: 44px; height: 44px; object-fit: contain; }}
.track-meta .t-name {{ font-family: 'Archivo Black', sans-serif; font-size: 20px; letter-spacing: 0.02em; line-height: 1.05; }}
.track-meta .t-link {{ display: inline-block; margin-top: 4px; font-size: 10px; font-weight: 700; letter-spacing: 0.07em; padding: 2px 7px; border-radius: 4px; color: #FFFDF7; background: var(--acc); }}

.track-row {{ display: flex; align-items: center; gap: 5px; }}
.t-cell {{ width: 76px; height: 76px; border-radius: 11px; background: #FFFDF7; border: 2.5px solid #16161B; border-bottom: 5px solid var(--acc); display: flex; align-items: center; justify-content: center; font-family: 'Archivo Black', sans-serif; font-size: 30px; position: relative; }}
.t-cell.t-start {{ background: #FFF5D1; }}
.t-cell.t-max {{ border-bottom: 5px solid #16161B; }}
.t-tag {{ position: absolute; top: -11px; left: 50%; transform: translateX(-50%); background: #16161B; color: #FFFDF7; font-family: 'Space Grotesk', sans-serif; font-size: 9px; font-weight: 700; letter-spacing: 0.08em; padding: 1.5px 6px; border-radius: 4px; white-space: nowrap; }}
.t-tag.t-obj {{ background: #F4C427; color: #16161B; border: 1.5px solid #16161B; }}
.t-sep {{ font-weight: 700; font-size: 18px; color: #9A9585; }}

/* BOTTOM LEFT 5-SYMBOL STRIP (OPEN SWISS BAR) */
.sym-strip {{ background: #FFFDF7; border: 2.5px solid #16161B; border-radius: 12px; padding: 7px 14px 6px; display: flex; flex-direction: column; gap: 5px; }}
.sym-hdr {{ font-size: 9px; font-weight: 700; letter-spacing: 0.08em; color: #F04E3E; text-align: center; }}
.sym-row {{ display: flex; align-items: center; gap: 10px; }}
.sym-item {{ display: flex; flex-direction: column; align-items: center; gap: 3px; width: 66px; }}
.sym-ring {{ width: 38px; height: 38px; border-radius: 999px; background: #FFFDF7; border: 2.2px solid #16161B; box-shadow: 2px 2px 0 var(--sc); display: flex; align-items: center; justify-content: center; }}
.sym-ring img {{ width: 26px; height: 26px; object-fit: contain; }}
.sym-item span {{ font-size: 8px; font-weight: 700; letter-spacing: 0.03em; color: #16161B; text-align: center; white-space: nowrap; }}

/* CENTER ARCHITECTURAL CITY VIEWPORT */
.city-stage {{ flex: 1; position: relative; padding: 16px 42px; background: #EFE9DA; overflow: hidden; }}
.city-svg-wrap {{ position: absolute; inset: 16px 42px; border-radius: 14px; overflow: hidden; border: 3px solid #16161B; }}

.district-tag {{ position: absolute; z-index: 6; font-family: 'Archivo Black', sans-serif; font-size: 11px; letter-spacing: 0.14em; padding: 3px 12px; border-radius: 6px; border: 2px solid #16161B; background: #FFFDF7; }}
.tag-strip {{ top: 320px; left: 50%; transform: translateX(-50%); color: #1E5CE6; box-shadow: 2px 2px 0 #1E5CE6; }}
.tag-harbor {{ bottom: 4px; right: 274px; color: #149B7A; box-shadow: 2px 2px 0 #149B7A; }}

/* 8x6 CITY BLOCK GRID */
.grid {{ position: relative; z-index: 4; width: 100%; height: 100%; padding: 18px 24px; display: grid; grid-template-columns: repeat(8, 1fr); grid-template-rows: repeat(6, 1fr); gap: 14px; }}

.cell {{ border-radius: 12px; position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 8px; }}

/* WHISPER-QUIET OPEN CITY LOTS (recede cleanly behind landmarks & placed buildings) */
.cell-lot {{
  background: rgba(255, 253, 247, 0.54);
  border: 1.5px solid rgba(22, 22, 27, 0.12);
}}
.lot-corner {{ position: absolute; width: 9px; height: 9px; border-color: rgba(22, 22, 27, 0.24); border-style: solid; }}
.lot-corner.tl {{ top: 8px; left: 8px; border-width: 1.8px 0 0 1.8px; border-top-left-radius: 2px; }}
.lot-corner.tr {{ top: 8px; right: 8px; border-width: 1.8px 1.8px 0 0; border-top-right-radius: 2px; }}
.lot-corner.bl {{ bottom: 8px; left: 8px; border-width: 0 0 1.8px 1.8px; border-bottom-left-radius: 2px; }}
.lot-corner.br {{ bottom: 8px; right: 8px; border-width: 0 1.8px 1.8px 0; border-bottom-right-radius: 2px; }}

/* ILLUMINATED FUNCTIONAL DISTRICTS */
.cell-res {{ background: #F4C427; border: 3px solid #16161B; box-shadow: 4px 4px 0 #16161B; gap: 4px; }}
.cell-bank {{ background: #F04E3E; border: 3px solid #16161B; box-shadow: 4px 4px 0 #16161B; gap: 4px; }}
.cell-casino {{ background: #1E5CE6; border: 3px solid #16161B; box-shadow: 4px 4px 0 #16161B; gap: 4px; }}

.venue-ic {{ width: 54px; height: 54px; object-fit: contain; }}
.ic-badge {{ width: 52px; height: 52px; border-radius: 999px; background: #FFFDF7; border: 2.5px solid #16161B; display: flex; align-items: center; justify-content: center; }}
.ic-badge.sq {{ border-radius: 12px; }}
.ic-badge img {{ width: 34px; height: 34px; object-fit: contain; }}

.cell-title {{ font-family: 'Archivo Black', sans-serif; font-size: 16px; letter-spacing: 0.04em; line-height: 1.05; }}
.cell-title.ink {{ color: #16161B; }}
.cell-title.white {{ color: #FFFDF7; }}
.cell-pill {{ font-size: 9px; font-weight: 700; letter-spacing: 0.08em; padding: 2.5px 9px; border-radius: 5px; }}
.cell-pill.ink-pill {{ background: #16161B; color: #FFFDF7; }}
.cell-pill.gold-pill {{ background: rgba(22, 22, 27, 0.22); color: #FFF6D6; border: 1px solid rgba(255, 246, 214, 0.35); }}
</style>
</head>
<body>
  <div class="board">
    <!-- TOP RAIL: LOGO + 4-ZONE KEY + WEAPONS TRACK (BRIDGED TO BANKS) -->
    <div class="rail top">
      <div class="brand-lockup">
        <img src="{logo_uri}" class="logo"/>
        <div class="zone-key">{key_html}</div>
      </div>
      <div class="track-group">
        <div class="track-badge" style="--acc:#F04E3E">
          <div class="track-icon"><img src="{ic['tok_weapon']}"/></div>
          <div class="track-meta">
            <div class="t-name" style="color:#F04E3E">{wpn_lbl}</div>
            <div class="t-link">{wpn_link}</div>
          </div>
        </div>
        <div class="track-row">{track_cells('#F04E3E')}</div>
      </div>
    </div>

    <!-- CENTER GRAPHIC METROPOLIS -->
    <div class="city-stage">
      <div class="city-svg-wrap">{city_svg}</div>
      <div class="district-tag tag-strip">{strip_lbl}</div>
      <div class="district-tag tag-harbor">{harbor_lbl}</div>
      <div class="grid">
        {''.join(cells_html)}
      </div>
    </div>

    <!-- BOTTOM RAIL: 5-SYMBOL BAR + DRUGS TRACK (BRIDGED TO CASINOS) -->
    <div class="rail bottom">
      <div class="sym-strip">
        <div class="sym-hdr">{sym_hdr}</div>
        <div class="sym-row">{syms_html}</div>
      </div>
      <div class="track-group">
        <div class="track-badge" style="--acc:#1E5CE6">
          <div class="track-icon"><img src="{ic['tok_drug']}"/></div>
          <div class="track-meta">
            <div class="t-name" style="color:#1E5CE6">{drg_lbl}</div>
            <div class="t-link">{drg_link}</div>
          </div>
        </div>
        <div class="track-row">{track_cells('#1E5CE6')}</div>
      </div>
    </div>
  </div>
</body>
</html>'''


def build_backdrop_only_html() -> str:
    """Clean 1600x900 Vignelli coastal city backdrop aligned 1:1 with the web app's 8x6 grid."""
    svg = build_city_svg(1600, 900)
    return f'<!DOCTYPE html><html><body style="margin:0;padding:0;width:1600px;height:900px;overflow:hidden;">{svg}</body></html>'


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])

        # 1. Export clean architectural city backdrop for the Web App (1600x900)
        pg_bg = browser.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=1)
        pg_bg.set_content(build_backdrop_only_html(), wait_until="load")
        bg_png = os.path.join(ART_RISO, "riso_board_map.png")
        pg_bg.screenshot(path=bg_png)
        Image.open(bg_png).convert("RGB").save(os.path.join(PUBLIC_ART, "riso_board_map.webp"), "WEBP", quality=92)
        pg_bg.close()
        print(f"  [v8 BOARD BACKDROP OK] {bg_png}")

        # 2. Render EN & FR 300 DPI Folding City Boards (1800x1260 x3 = exact 5400x3780px!)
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
            print(f"  [v8 300 DPI BOARD OK] {out_path} ({im.size})")
        browser.close()


if __name__ == "__main__":
    main()
