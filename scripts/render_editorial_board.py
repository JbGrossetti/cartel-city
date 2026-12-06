#!/usr/bin/env python3
"""
Cartel City — Precision Vector Architectural City Board Renderer (v7)
Uses Headless Chrome / Playwright to render razor-sharp vector cartography at exact 300 DPI (5400x3780px):
  1. Exports a calm, zero-clutter architectural coastal city backdrop aligned 1:1 to the 8x6 grid
     for the Lovable Web App (assets/art_riso/riso_board_map.png + public/art/riso_board_map.webp).
  2. Renders the complete EN & FR 300 DPI Folding City Boards with:
     - Crystal-clear figure-ground hierarchy (calm cream/sand city + teal coastal harbor + bold asphalt avenues)
     - Exact 8x6 grid alignment with dashed city streets, crosswalks, roundabouts & parks
     - Unmistakable functional zoning: 4 Mustard Residences, 4 Coral Banks (Financial Ring), 4 Cobalt Casinos (Neon Strip), 36 clean Empty Buildable Plots
     - Weapons (top) & Drugs (bottom) tracks with START (1) & MAX/OBJ (10) callouts + directional arrows
     - Actionable 5-Symbol Trigger Bar with 1-word effect labels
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
    """Pure precision vector architectural coastal metropolis aligned 1:1 with the 8x6 city grid!"""
    # Exact cell coordinates inside the SVG viewport
    pad_x, pad_y = 26, 20
    gw = w - pad_x * 2
    gh = h - pad_y * 2
    cw = gw / cols
    ch = gh / rows

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'<rect width="{w}" height="{h}" fill="#F2ECE0"/>',
        # Subtle archival warm-sand land blocks backdrop
        f'<rect x="{pad_x - 10}" y="{pad_y - 10}" width="{gw + 20}" height="{gh + 20}" rx="12" fill="#ECE4D0"/>',
        # Calm coastal Risograph teal harbor bay curving smoothly across the south-east waterfront!
        f'<path d="M {w * 0.42:.1f} {h} C {w * 0.48:.1f} {h * 0.87:.1f}, {w * 0.58:.1f} {h * 0.80:.1f}, {w * 0.72:.1f} {h * 0.76:.1f} '
        f'C {w * 0.84:.1f} {h * 0.73:.1f}, {w * 0.92:.1f} {h * 0.62:.1f}, {w} {h * 0.52:.1f} L {w} {h} Z" fill="#189B7C" opacity="0.26"/>',
        f'<path d="M {w * 0.48:.1f} {h} C {w * 0.54:.1f} {h * 0.90:.1f}, {w * 0.64:.1f} {h * 0.83:.1f}, {w * 0.76:.1f} {h * 0.80:.1f} '
        f'C {w * 0.87:.1f} {h * 0.77:.1f}, {w * 0.94:.1f} {h * 0.68:.1f}, {w} {h * 0.60:.1f} L {w} {h} Z" fill="#149B7A" opacity="0.40"/>',
        # Clean coastal shoreline seawall stroke
        f'<path d="M {w * 0.42:.1f} {h} C {w * 0.48:.1f} {h * 0.87:.1f}, {w * 0.58:.1f} {h * 0.80:.1f}, {w * 0.72:.1f} {h * 0.76:.1f} '
        f'C {w * 0.84:.1f} {h * 0.73:.1f}, {w * 0.92:.1f} {h * 0.62:.1f}, {w} {h * 0.52:.1f}" fill="none" stroke="#16161B" stroke-width="3" stroke-dasharray="10 6" opacity="0.45"/>',
        # Geometric Marina Piers & 3 sleek minimal white+ink sailboats in the harbor
        f'<g stroke="#16161B" stroke-width="2" opacity="0.72">'
        f'<rect x="{w * 0.64:.1f}" y="{h * 0.82:.1f}" width="10" height="58" rx="2" fill="#F4EFE1" transform="rotate(-18 {w * 0.64:.1f} {h * 0.82:.1f})"/>'
        f'<rect x="{w * 0.78:.1f}" y="{h * 0.78:.1f}" width="10" height="66" rx="2" fill="#F4EFE1" transform="rotate(-12 {w * 0.78:.1f} {h * 0.78:.1f})"/>'
        f'<polygon points="{w * 0.72:.1f},{h * 0.89:.1f} {w * 0.72 + 12:.1f},{h * 0.89 - 24:.1f} {w * 0.72 + 18:.1f},{h * 0.89:.1f}" fill="#FFFDF7"/>'
        f'<polygon points="{w * 0.86:.1f},{h * 0.85:.1f} {w * 0.86 + 10:.1f},{h * 0.85 - 20:.1f} {w * 0.86 + 15:.1f},{h * 0.85:.1f}" fill="#FFFDF7"/>'
        f'<polygon points="{w * 0.93:.1f},{h * 0.71:.1f} {w * 0.93 + 10:.1f},{h * 0.71 - 20:.1f} {w * 0.93 + 15:.1f},{h * 0.71:.1f}" fill="#FFFDF7"/>'
        f'</g>',
        # Calm pale-sage city park strips along the northwest & northeast greenbelts (subtle architectural greenery)
        f'<rect x="{pad_x + cw * 1.06:.1f}" y="{pad_y + ch * 0.08:.1f}" width="{cw * 0.88:.1f}" height="{ch * 0.84:.1f}" rx="10" fill="#149B7A" opacity="0.14"/>',
        f'<rect x="{pad_x + cw * 0.08:.1f}" y="{pad_y + ch * 2.08:.1f}" width="{cw * 0.84:.1f}" height="{ch * 1.84:.1f}" rx="10" fill="#149B7A" opacity="0.14"/>',
        f'<rect x="{pad_x + cw * 6.08:.1f}" y="{pad_y + ch * 1.08:.1f}" width="{cw * 0.84:.1f}" height="{ch * 0.84:.1f}" rx="10" fill="#149B7A" opacity="0.14"/>',
        # Minimalist circular trees in parks
        '<g fill="#149B7A" opacity="0.35">',
    ]
    tree_pts = [
        (pad_x + cw * 1.25, pad_y + ch * 0.25), (pad_x + cw * 1.75, pad_y + ch * 0.25), (pad_x + cw * 1.50, pad_y + ch * 0.75),
        (pad_x + cw * 0.28, pad_y + ch * 2.30), (pad_x + cw * 0.72, pad_y + ch * 2.60), (pad_x + cw * 0.35, pad_y + ch * 3.55),
        (pad_x + cw * 6.30, pad_y + ch * 1.30), (pad_x + cw * 6.72, pad_y + ch * 1.70),
    ]
    for tx, ty in tree_pts:
        parts.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="9"/>')
        parts.append(f'<circle cx="{tx + 12:.1f}" cy="{ty + 6:.1f}" r="6"/>')
    parts.append("</g>")

    # Quiet architectural urban block footprints (very soft warm sand, zero bright distracting colors!)
    parts.append('<g fill="#DFD6BF" stroke="#C8BEA5" stroke-width="1.2">')
    for r in range(rows):
        for c in range(cols):
            bx = pad_x + c * cw + 14
            by = pad_y + r * ch + 14
            bw = cw - 28
            bh = ch - 28
            # Subtle perimeter architectural massing hints along block edges only
            parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw * 0.32:.1f}" height="{bh * 0.24:.1f}" rx="3"/>')
            parts.append(f'<rect x="{bx + bw * 0.68:.1f}" y="{by + bh * 0.76:.1f}" width="{bw * 0.32:.1f}" height="{bh * 0.24:.1f}" rx="3"/>')
    parts.append("</g>")

    # Bold, clean architectural city avenues aligned EXACTLY to the 8x6 grid boundaries!
    parts.append('<g>')
    # Outer ring road
    parts.append(f'<rect x="{pad_x}" y="{pad_y}" width="{gw}" height="{gh}" rx="8" fill="none" stroke="#25252E" stroke-width="10"/>')
    # Vertical avenues (cols 1..7)
    for c in range(1, cols):
        x = pad_x + c * cw
        is_main = c in (2, 4, 6)
        sw = 12 if is_main else 8
        parts.append(f'<line x1="{x:.1f}" y1="{pad_y}" x2="{x:.1f}" y2="{pad_y + gh}" stroke="#25252E" stroke-width="{sw}"/>')
        parts.append(f'<line x1="{x:.1f}" y1="{pad_y}" x2="{x:.1f}" y2="{pad_y + gh}" stroke="#F4EFE1" stroke-width="1.6" stroke-dasharray="10 10" opacity="0.65"/>')
    # Horizontal avenues (rows 1..5)
    for r in range(1, rows):
        y = pad_y + r * ch
        is_main = r in (2, 4)
        sw = 12 if is_main else 8
        parts.append(f'<line x1="{pad_x}" y1="{y:.1f}" x2="{pad_x + gw}" y2="{y:.1f}" stroke="#25252E" stroke-width="{sw}"/>')
        parts.append(f'<line x1="{pad_x}" y1="{y:.1f}" x2="{pad_x + gw}" y2="{y:.1f}" stroke="#F4EFE1" stroke-width="1.6" stroke-dasharray="10 10" opacity="0.65"/>')

    # Clean traffic roundabouts at the 4 major district corners framing the Neon Strip!
    for rx, ry in [(3, 2), (5, 2), (3, 4), (5, 4)]:
        cx = pad_x + rx * cw
        cy = pad_y + ry * ch
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="14" fill="#25252E"/>')
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" fill="#F4EFE1" stroke="#1E5CE6" stroke-width="2"/>')

    # Subtle Financial Ring dotted connection linking the 4 Bank blocks (C2-F2-F5-C5)
    fx0 = pad_x + 2.5 * cw
    fy0 = pad_y + 1.5 * ch
    fx1 = pad_x + 5.5 * cw
    fy1 = pad_y + 4.5 * ch
    parts.append(f'<rect x="{fx0:.1f}" y="{fy0:.1f}" width="{fx1 - fx0:.1f}" height="{fy1 - fy0:.1f}" rx="18" fill="none" stroke="#F04E3E" stroke-width="2.5" stroke-dasharray="8 8" opacity="0.35"/>')

    # Central Neon Strip Cobalt plaza halo framing the 4 central Casinos (D3-E4)
    nx0 = pad_x + 3 * cw + 6
    ny0 = pad_y + 2 * ch + 6
    parts.append(f'<rect x="{nx0:.1f}" y="{ny0:.1f}" width="{cw * 2 - 12:.1f}" height="{ch * 2 - 12:.1f}" rx="14" fill="#1E5CE6" opacity="0.14" stroke="#1E5CE6" stroke-width="3" opacity="0.55"/>')
    parts.append("</g>")

    parts.append("</svg>")
    return "".join(parts)


def build_board_html(lang: str) -> str:
    logo_uri = b64(os.path.join(ART_RISO, "logo_2a_riso.png"))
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

    # Board viewport rendered at 1800x1260 CSS px with device_scale_factor=3 -> EXACT 5400x3780 px @ 300 DPI!
    city_svg = build_city_svg(1716, 932)

    is_en = lang == "en"
    wpn_lbl = "WEAPONS" if is_en else "ARMES"
    drg_lbl = "DRUGS" if is_en else "DROGUE"
    trk_lbl = "TRACK" if is_en else "PISTE"
    start_lbl = "START" if is_en else "DÉPART"
    res_lbl = "RESIDENCE" if is_en else "RÉSIDENCE"
    res_sub = "SELL · KIDNAP" if is_en else "VENTE · ENLÈV."
    bnk_lbl = "BANK" if is_en else "BANQUE"
    bnk_sub = "HEIST · WEAPONS" if is_en else "BRAQUAGE · ARMES"
    cas_lbl = "CASINO"
    cas_sub = "HEIST · DRUGS" if is_en else "PRISE · DROGUE"
    plot_lbl = "BUILD PLOT" if is_en else "TERRAIN"
    sym_hdr = "EVENT SYMBOLS — TRIGGER AT 3 (4P) · 4 (5P) · 5 (6P)" if is_en else "SYMBOLES — SEUIL : 3 (4J) · 4 (5J) · 5 (6J)"
    sym_items = [
        ("symbol_dynamite", "DESTROY" if is_en else "DÉTRUIRE", "#F04E3E"),
        ("symbol_vehicle", "MOVE ALL" if is_en else "DÉPLACER", "#F4C427"),
        ("symbol_war", "-2 CORR." if is_en else "-2 CORR.", "#F04E3E"),
        ("symbol_elections", "ELECT" if is_en else "ÉLECTION", "#1E5CE6"),
        ("symbol_reroll", "REDRAW" if is_en else "REPIOCHE", "#149B7A"),
    ]
    strip_lbl = "THE NEON STRIP" if is_en else "QUARTIER CASINOS"
    harbor_lbl = "CARTEL HARBOR" if is_en else "PORT DU CARTEL"

    residences = {(0, 0), (0, 7), (5, 0), (5, 7)}
    banks = {(1, 2), (1, 5), (4, 2), (4, 5)}
    casinos = {(2, 3), (2, 4), (3, 3), (3, 4)}

    # Track cells helper
    def track_cells(accent):
        out = []
        for n in range(11):
            cls = "track-box max" if n == 10 else ("track-box start" if n == 1 else "track-box")
            badge = f'<span class="start-tag">{start_lbl}</span>' if n == 1 else ('<span class="max-tag">OBJ</span>' if n == 10 else '')
            style = f'background:{accent};color:#FFFDF7;' if n == 10 else ''
            out.append(f'<div class="{cls}" style="{style};--acc:{accent}">{badge}<span>{n}</span></div>')
            if n < 10:
                out.append('<span class="trk-arrow">›</span>')
        return "".join(out)

    # 8x6 Grid cells
    cells_html = []
    for r in range(6):
        for c in range(8):
            coord = f"{chr(65 + c)}{r + 1}"
            if (r, c) in residences:
                cells_html.append(f'''
                <div class="cell cell-res">
                  <span class="coord-chip">{coord}</span>
                  <img src="{ic['bld_residence']}" class="venue-ic"/>
                  <div class="cell-title ink">{res_lbl}</div>
                  <div class="cell-pill ink-pill">{res_sub}</div>
                </div>''')
            elif (r, c) in banks:
                cells_html.append(f'''
                <div class="cell cell-bank">
                  <span class="coord-chip light">{coord}</span>
                  <div class="ic-ring sq"><img src="{ic['action_heist']}"/></div>
                  <div class="cell-title white">{bnk_lbl}</div>
                  <div class="cell-sub gold">{bnk_sub}</div>
                </div>''')
            elif (r, c) in casinos:
                cells_html.append(f'''
                <div class="cell cell-casino">
                  <span class="coord-chip light">{coord}</span>
                  <div class="ic-ring"><img src="{ic['action_casino']}"/></div>
                  <div class="cell-title white">{cas_lbl}</div>
                  <div class="cell-sub gold">{cas_sub}</div>
                </div>''')
            else:
                cells_html.append(f'''
                <div class="cell cell-empty">
                  <span class="coord-empty">{coord}</span>
                  <span class="crosshair">+</span>
                  <span class="plot-hint">{plot_lbl}</span>
                </div>''')

    syms_html = "".join(
        f'<div class="sym-item"><div class="sym-ring" style="--sc:{col}"><img src="{ic[nm]}"/></div><span>{lbl}</span></div>'
        for nm, lbl, col in sym_items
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

/* TOP & BOTTOM TRACK RAILS */
.rail {{ height: 148px; padding: 0 42px; display: flex; align-items: center; justify-content: space-between; background: #F4EFE1; position: relative; z-index: 5; }}
.rail.top {{ border-bottom: 4px solid #16161B; }}
.rail.bottom {{ border-top: 4px solid #16161B; }}

.brand-lockup {{ display: flex; align-items: center; gap: 22px; }}
.brand-lockup img.logo {{ height: 102px; width: auto; }}

.track-group {{ display: flex; align-items: center; gap: 18px; }}
.track-badge {{ display: flex; align-items: center; gap: 12px; }}
.track-icon {{ width: 66px; height: 66px; border-radius: 14px; background: #FFFDF7; border: 3px solid #16161B; box-shadow: 4px 4px 0 var(--acc); display: flex; align-items: center; justify-content: center; }}
.track-icon img {{ width: 48px; height: 48px; object-fit: contain; }}
.track-meta .t-name {{ font-family: 'Archivo Black', sans-serif; font-size: 21px; letter-spacing: 0.02em; line-height: 1.05; }}
.track-meta .t-sub {{ font-size: 13px; font-weight: 700; letter-spacing: 0.14em; color: #4A4A58; }}

.track-row {{ display: flex; align-items: center; gap: 6px; }}
.track-box {{ width: 82px; height: 82px; border-radius: 13px; background: #FFFDF7; border: 3px solid #16161B; box-shadow: 4px 4px 0 var(--acc); display: flex; align-items: center; justify-content: center; font-family: 'Archivo Black', sans-serif; font-size: 32px; position: relative; }}
.track-box.start {{ background: #FFF6D6; }}
.track-box.max {{ box-shadow: 4px 4px 0 #16161B; }}
.start-tag, .max-tag {{ position: absolute; top: -11px; left: 50%; transform: translateX(-50%); background: #16161B; color: #FFFDF7; font-family: 'Space Grotesk', sans-serif; font-size: 9px; font-weight: 700; letter-spacing: 0.08em; padding: 2px 6px; border-radius: 4px; white-space: nowrap; }}
.max-tag {{ background: #F4C427; color: #16161B; border: 1.5px solid #16161B; }}
.trk-arrow {{ font-weight: 700; font-size: 20px; color: #8A8678; user-select: none; }}

/* 5-SYMBOL LEGEND ON BOTTOM LEFT */
.sym-box {{ background: #FFFDF7; border: 3px solid #16161B; box-shadow: 4px 4px 0 #16161B; border-radius: 14px; padding: 7px 14px 6px; display: flex; flex-direction: column; gap: 4px; margin-right: 14px; }}
.sym-hdr {{ font-size: 9px; font-weight: 700; letter-spacing: 0.07em; color: #F04E3E; text-align: center; }}
.sym-row {{ display: flex; align-items: center; gap: 10px; }}
.sym-item {{ display: flex; flex-direction: column; align-items: center; gap: 3px; width: 58px; }}
.sym-ring {{ width: 40px; height: 40px; border-radius: 999px; background: #FFFDF7; border: 2.5px solid #16161B; box-shadow: 2.5px 2.5px 0 var(--sc); display: flex; align-items: center; justify-content: center; }}
.sym-ring img {{ width: 28px; height: 28px; object-fit: contain; }}
.sym-item span {{ font-size: 8.5px; font-weight: 700; letter-spacing: 0.04em; color: #16161B; }}

/* CENTER LIVING CITY VIEWPORT */
.city-stage {{ flex: 1; position: relative; padding: 16px 42px; background: #F2ECE0; overflow: hidden; }}
.city-svg-wrap {{ position: absolute; inset: 16px 42px; border-radius: 12px; overflow: hidden; border: 3px solid #16161B; }}

.district-tag {{ position: absolute; z-index: 6; font-family: 'Archivo Black', sans-serif; font-size: 11px; letter-spacing: 0.14em; padding: 3px 10px; border-radius: 6px; border: 2px solid #16161B; background: #FFFDF7; }}
.tag-strip {{ top: 325px; left: 50%; transform: translateX(-50%); color: #1E5CE6; box-shadow: 2px 2px 0 #1E5CE6; }}
.tag-harbor {{ bottom: 5px; right: 266px; color: #149B7A; box-shadow: 2px 2px 0 #149B7A; }}

/* 8x6 CITY BLOCK GRID ALIGNED PIXEL-FOR-PIXEL TO THE SVG STREETS */
.grid {{ position: relative; z-index: 4; width: 100%; height: 100%; padding: 20px 26px; display: grid; grid-template-columns: repeat(8, 1fr); grid-template-rows: repeat(6, 1fr); gap: 14px; }}

.cell {{ border-radius: 13px; position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 8px; }}

/* CALM, UNMISTAKABLE BUILDABLE EMPTY PLOTS */
.cell-empty {{
  background: rgba(255, 253, 247, 0.72);
  border: 2px dashed rgba(22, 22, 27, 0.34);
}}
.coord-empty {{ position: absolute; top: 6px; left: 8px; font-size: 10px; font-weight: 700; color: rgba(22, 22, 27, 0.42); }}
.crosshair {{ font-size: 24px; font-weight: 700; color: rgba(22, 22, 27, 0.18); line-height: 1; }}
.plot-hint {{ position: absolute; bottom: 6px; font-size: 8px; font-weight: 700; letter-spacing: 0.12em; color: rgba(22, 22, 27, 0.28); }}

/* HIGH-CONTRAST FUNCTIONAL DISTRICTS */
.cell-res {{ background: #F4C427; border: 3px solid #16161B; box-shadow: 4px 4px 0 #16161B; gap: 3px; }}
.cell-bank {{ background: #F04E3E; border: 3px solid #16161B; box-shadow: 4px 4px 0 #16161B; gap: 3px; }}
.cell-casino {{ background: #1E5CE6; border: 3px solid #16161B; box-shadow: 4px 4px 0 #16161B; gap: 3px; }}

.coord-chip {{ position: absolute; top: 6px; left: 8px; font-size: 10px; font-weight: 700; color: rgba(22, 22, 27, 0.7); }}
.coord-chip.light {{ color: rgba(255, 253, 247, 0.75); }}

.venue-ic {{ width: 52px; height: 52px; object-fit: contain; }}
.ic-ring {{ width: 52px; height: 52px; border-radius: 999px; background: #FFFDF7; border: 2.5px solid #16161B; display: flex; align-items: center; justify-content: center; }}
.ic-ring.sq {{ border-radius: 13px; }}
.ic-ring img {{ width: 35px; height: 35px; object-fit: contain; }}

.cell-title {{ font-family: 'Archivo Black', sans-serif; font-size: 15px; letter-spacing: 0.04em; line-height: 1.1; }}
.cell-title.ink {{ color: #16161B; }}
.cell-title.white {{ color: #FFFDF7; }}
.cell-sub.gold {{ font-size: 9px; font-weight: 700; letter-spacing: 0.1em; color: #F4C427; }}
.cell-pill.ink-pill {{ font-size: 9px; font-weight: 700; letter-spacing: 0.08em; background: #16161B; color: #FFFDF7; padding: 2px 8px; border-radius: 5px; }}
</style>
</head>
<body>
  <div class="board">
    <!-- TOP BAR: LOGO 2A + WEAPONS TRACK -->
    <div class="rail top">
      <div class="brand-lockup">
        <img src="{logo_uri}" class="logo"/>
      </div>
      <div class="track-group">
        <div class="track-badge">
          <div class="track-icon" style="--acc:#F04E3E"><img src="{ic['tok_weapon']}"/></div>
          <div class="track-meta">
            <div class="t-name" style="color:#F04E3E">{wpn_lbl}</div>
            <div class="t-sub">{trk_lbl}</div>
          </div>
        </div>
        <div class="track-row">{track_cells('#F04E3E')}</div>
      </div>
    </div>

    <!-- CENTER LIVING ARCHITECTURAL COASTAL CITY -->
    <div class="city-stage">
      <div class="city-svg-wrap">{city_svg}</div>
      <div class="district-tag tag-strip">{strip_lbl}</div>
      <div class="district-tag tag-harbor">{harbor_lbl}</div>
      <div class="grid">
        {''.join(cells_html)}
      </div>
    </div>

    <!-- BOTTOM BAR: 5-SYMBOL LEGEND + DRUGS TRACK -->
    <div class="rail bottom">
      <div class="sym-box">
        <div class="sym-hdr">{sym_hdr}</div>
        <div class="sym-row">{syms_html}</div>
      </div>
      <div class="track-group">
        <div class="track-badge">
          <div class="track-icon" style="--acc:#1E5CE6"><img src="{ic['tok_drug']}"/></div>
          <div class="track-meta">
            <div class="t-name" style="color:#1E5CE6">{drg_lbl}</div>
            <div class="t-sub">{trk_lbl}</div>
          </div>
        </div>
        <div class="track-row">{track_cells('#1E5CE6')}</div>
      </div>
    </div>
  </div>
</body>
</html>'''


def build_backdrop_only_html() -> str:
    """Clean 1600x900 vector coastal city backdrop aligned 1:1 with the web app's 8x6 grid."""
    svg = build_city_svg(1600, 900)
    return f'<!DOCTYPE html><html><body style="margin:0;padding:0;width:1600px;height:900px;overflow:hidden;">{svg}</body></html>'


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])

        # 1. Export clean architectural city backdrop for the Lovable Web App (1600x900)
        pg_bg = browser.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=1)
        pg_bg.set_content(build_backdrop_only_html(), wait_until="load")
        bg_png = os.path.join(ART_RISO, "riso_board_map.png")
        pg_bg.screenshot(path=bg_png)
        Image.open(bg_png).convert("RGB").save(os.path.join(PUBLIC_ART, "riso_board_map.webp"), "WEBP", quality=92)
        pg_bg.close()
        print(f"  [BOARD BACKDROP OK] {bg_png}")

        # 2. Render EN & FR 300 DPI Folding City Boards (1800x1260 x3 scale = exact 5400x3780px!)
        pg = browser.new_page(viewport={"width": 1800, "height": 1260}, device_scale_factor=3)
        for lang in ("en", "fr"):
            out_dir = os.path.join(OUT_ROOT, lang, "board")
            os.makedirs(out_dir, exist_ok=True)
            out_path = os.path.join(out_dir, f"cartel_city_board_{lang}_300dpi.png")
            pg.set_content(build_board_html(lang), wait_until="load")
            pg.wait_for_timeout(150)
            pg.screenshot(path=out_path)
            # Tag DPI metadata cleanly to 300 DPI
            im = Image.open(out_path).convert("RGB")
            im.save(out_path, dpi=(300, 300), optimize=True)
            print(f"  [300 DPI BOARD OK] {out_path} ({im.size})")
        browser.close()


if __name__ == "__main__":
    main()
