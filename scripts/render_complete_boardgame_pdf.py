#!/usr/bin/env python3
"""
Cartel City — v11 Complete True Vector PDF Boardgame Builder (Images + Code)
Rebuilds EVERY playable card, venue tile, role plaque, building, token, and A4 Print-and-Play sheet
in true HTML/CSS + Embedded High-Res Artwork -> Playwright Vector PDF (zero blurry raster text!):
  - 14 Brand-New / Gallery-Framed M4 Bespoke Objective Cards (7 Pile A + 7 Pile B + 2 Backs)
  - 24 Redesigned Uncropped Ultra-Readable Bank & Casino Cards (63x63mm):
      * 65% tall uncropped architectural artwork frame (3:2 ratio — zero harsh cropping!)
      * Floating minimal Tier + Type pill (zero wasted header dead space)
      * Huge bold horizontal Cost Strip readable from 2 meters across the table
  - 82 Vector Action Cards (63x88mm, CHOOSE 1 · 1/TURN — 1 card per turn)
  - 6 Surprise City Events, 3 Syndicate Team Cards, 2 Double-Sided Player Aids (2 clockwise table passes before Events)
  - 3 Tarot City Hall Role Plaques (70x120mm)
  - 18 Color-Blind Building Templates (6 colors x 3 types), Pawns, Track Markers, Resource Tokens & Pizza Boss
Exports BOTH:
  1. True Vector A4 Cut-Sheet Master PDF with crisp hairline crop marks (Cartel_City_PnP_A4_Sheets_{EN,FR}.pdf)
  2. Individual 300 DPI PNGs for all 14 Objectives & 24 Venues (front + back) for commercial POD & showcases!
"""

import base64
import os
import sys
from PIL import Image
from playwright.sync_api import sync_playwright

BASE = "/home/antigravity/cartel-city"
sys.path.insert(0, os.path.join(BASE, "scripts"))
import generate_print_kit as gpk

OUT_ROOT = os.path.join(BASE, "print-kit")
ART_RISO = os.path.join(BASE, "assets/art_riso")
ART_VENUES = os.path.join(BASE, "assets/art_venues")
ART_OBJS = os.path.join(BASE, "assets/art_objectives")
ICONS = os.path.join(BASE, "assets/icons_riso")
FONTS = os.path.join(BASE, "public/fonts")

def b64(path: str, mime="image/png") -> str:
    return f"file://{path}"


def rgb_hex(rgb) -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def star_svg(count: int, sz: str = "3.4mm") -> str:
    s = f'<svg viewBox="0 0 24 24" style="width:{sz};height:{sz};display:inline-block;vertical-align:middle;"><polygon points="12,1.8 15.1,8.3 22.2,9.2 17,14.1 18.3,21.2 12,17.7 5.7,21.2 7,14.1 1.8,9.2 8.9,8.3" fill="#E9A63B" stroke="#1E1715" stroke-width="1.8" stroke-linejoin="round"/></svg>'
    return f'<span class="stars-row">{s * count}</span>'


def shape_svg(shape: str, fill_hex: str, sz: str = "4.2mm") -> str:
    if shape == "circle":
        inner = f'<circle cx="12" cy="12" r="9" fill="{fill_hex}" stroke="#1E1715" stroke-width="2.4"/>'
    elif shape == "square":
        inner = f'<rect x="3.5" y="3.5" width="17" height="17" fill="{fill_hex}" stroke="#1E1715" stroke-width="2.4"/>'
    elif shape == "triangle":
        inner = f'<polygon points="12,2.5 21.5,20 2.5,20" fill="{fill_hex}" stroke="#1E1715" stroke-width="2.4" stroke-linejoin="round"/>'
    elif shape == "diamond":
        inner = f'<polygon points="12,2 22,12 12,22 2,12" fill="{fill_hex}" stroke="#1E1715" stroke-width="2.4" stroke-linejoin="round"/>'
    elif shape == "star":
        inner = f'<polygon points="12,2 15,8.5 22,9.3 16.8,14 18.2,21 12,17.5 5.8,21 7.2,14 2,9.3 9,8.5" fill="{fill_hex}" stroke="#1E1715" stroke-width="2.2" stroke-linejoin="round"/>'
    else:
        inner = f'<polygon points="9,2.5 15,2.5 15,9 21.5,9 21.5,15 15,15 15,21.5 9,21.5 9,15 2.5,15 2.5,9 9,9" fill="{fill_hex}" stroke="#1E1715" stroke-width="2.2" stroke-linejoin="round"/>'
    return f'<svg viewBox="0 0 24 24" style="width:{sz};height:{sz};display:inline-block;">{inner}</svg>'


def shared_css() -> str:
    font_disp = b64(os.path.join(FONTS, "ArchivoBlack-Regular.woff2"), "font/woff2")
    font_reg = b64(os.path.join(FONTS, "SpaceGrotesk-Regular.woff2"), "font/woff2")
    font_med = b64(os.path.join(FONTS, "SpaceGrotesk-Medium.woff2"), "font/woff2")
    font_bold = b64(os.path.join(FONTS, "SpaceGrotesk-Bold.woff2"), "font/woff2")
    return f'''
@font-face {{ font-family: 'Archivo Black'; src: url('{font_disp}') format('woff2'); font-weight: 400; }}
@font-face {{ font-family: 'Space Grotesk'; src: url('{font_reg}') format('woff2'); font-weight: 400; }}
@font-face {{ font-family: 'Space Grotesk'; src: url('{font_med}') format('woff2'); font-weight: 500; }}
@font-face {{ font-family: 'Space Grotesk'; src: url('{font_bold}') format('woff2'); font-weight: 700; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ font-family: 'Space Grotesk', sans-serif; color: #1E1715; background: #ffffff; }}

/* ================= A4 CUT-SHEET LAYOUT (EXACT MILLIMETERS + CROP MARKS) ================= */
@page {{ size: 210mm 297mm; margin: 0; }}
.sheet {{
  width: 210mm; height: 297mm; background: #ffffff; position: relative;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  page-break-after: always; overflow: hidden;
}}
.sheet:last-child {{ page-break-after: auto; }}
.sheet-hdr {{
  position: absolute; top: 5.5mm; left: 10mm; right: 10mm;
  display: flex; justify-content: space-between; align-items: baseline;
  font-size: 7pt; font-weight: 700; letter-spacing: 0.08em; color: #5E5049;
  border-bottom: 0.5pt solid #D6BE9B; padding-bottom: 1mm;
}}
.sheet-hdr b {{ font-family: 'Archivo Black', sans-serif; color: #1E1715; }}
.cut-grid {{
  display: grid; gap: 0; position: relative; margin-top: 3mm;
}}
.cut-cell {{
  position: relative; outline: 0.35pt solid rgba(30,23,21,0.35); overflow: hidden;
}}
/* Outer hairline crop ticks around the full grid */
.crop-h {{ position: absolute; width: 4mm; height: 0.35pt; background: #1E1715; }}
.crop-v {{ position: absolute; width: 0.35pt; height: 4mm; background: #1E1715; }}

/* ================= V11 REDESIGNED BANK & CASINO TILES (63 x 63mm) ================= */
.venue-card {{
  width: 63mm; height: 63mm; background: #EFE7D8; position: relative;
  padding: 2.2mm; display: flex; flex-direction: column;
}}
.vc-inner {{
  flex: 1; border: 1.2pt solid #1E1715; border-radius: 2.4mm; overflow: hidden;
  background: #FAF6EE; display: flex; flex-direction: column;
}}
.vc-art-wrap {{
  position: relative; height: 37.8mm; width: 100%; overflow: hidden;
  border-bottom: 1.2pt solid #1E1715; background: #EFE7D8;
}}
.vc-art-wrap img {{
  width: 100%; height: 100%; object-fit: cover; object-position: center 45%; display: block;
}}
.vc-badge {{
  position: absolute; top: 1.8mm; left: 1.8mm;
  display: inline-flex; align-items: center; gap: 1.2mm;
  padding: 0.8mm 2mm; border-radius: 1.3mm; border: 1pt solid #1E1715;
  background: var(--acc); color: #FAF6EE;
  box-shadow: 1.2pt 1.2pt 0 #1E1715;
}}
.vc-badge .vb-lbl {{
  font-family: 'Archivo Black', sans-serif; font-size: 6.4pt; letter-spacing: 0.06em;
  line-height: 1;
}}
.vc-tier-pill {{
  position: absolute; top: 1.8mm; right: 1.8mm;
  display: inline-flex; align-items: center; gap: 0.5mm;
  padding: 0.7mm 1.5mm; border-radius: 1.3mm; border: 1pt solid #1E1715;
  background: rgba(250,246,238,0.94); box-shadow: 1.2pt 1.2pt 0 #1E1715;
}}
.stars-row {{ display: inline-flex; align-items: center; gap: 0.3mm; }}

.vc-name {{
  height: 7.4mm; display: flex; align-items: center; justify-content: center;
  padding: 0 2mm; text-align: center;
  background: var(--name-bg, #FAF6EE); border-bottom: 1.1pt solid #1E1715;
  font-family: 'Archivo Black', sans-serif; font-size: 7.6pt; letter-spacing: 0.02em;
  text-transform: uppercase; line-height: 1.05; color: #1E1715;
}}
.vc-cost-bar {{
  flex: 1; display: flex; align-items: stretch; background: #EFE7D8;
}}
.vc-chip {{
  flex: 1; display: flex; align-items: center; justify-content: center; gap: 1.2mm;
  border-right: 0.9pt solid rgba(30,23,21,0.35); padding: 0 0.8mm;
}}
.vc-chip:last-child {{ border-right: none; }}
.vc-chip img {{ width: 5.2mm; height: 5.2mm; object-fit: contain; flex-shrink: 0; }}
.vc-chip .vc-num {{
  font-family: 'Archivo Black', sans-serif; font-size: 11.5pt; line-height: 1; color: var(--acc);
}}
.vc-cost-bar.dense .vc-chip {{ gap: 0.8mm; padding: 0 0.4mm; }}
.vc-cost-bar.dense .vc-chip img {{ width: 4.3mm; height: 4.3mm; }}
.vc-cost-bar.dense .vc-chip .vc-num {{ font-size: 9.8pt; }}

/* Venue Reward Back */
.vb-head {{
  background: #4E9AA8; border-bottom: 1.2pt solid #1E1715;
  padding: 2.8mm 2mm 2.2mm; text-align: center;
  display: flex; flex-direction: column; align-items: center; gap: 1.2mm;
}}
.vb-head .vbh-t {{ font-family: 'Archivo Black', sans-serif; font-size: 8.2pt; color: #FAF6EE; letter-spacing: 0.08em; }}
.vb-body {{
  flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center;
  padding: 3mm; text-align: center; background: #FAF6EE;
}}
.vb-rew {{ font-size: 10.2pt; font-weight: 700; line-height: 1.32; color: #1E1715; white-space: pre-line; }}
.vb-foot {{
  border-top: 0.8pt solid rgba(30,23,21,0.22); padding: 1.8mm 2mm;
  text-align: center; font-size: 6.8pt; font-weight: 700; color: #5E5049; background: #EFE7D8;
}}

/* ================= V11 REDESIGNED OBJECTIVE CARDS (63 x 88mm) ================= */
.poker-card {{
  width: 63mm; height: 88mm; background: #EFE7D8; position: relative;
  padding: 2.5mm; display: flex; flex-direction: column;
}}
.pk-inner {{
  flex: 1; border: 1.2pt solid #1E1715; border-radius: 2.6mm; overflow: hidden;
  background: #FAF6EE; display: flex; flex-direction: column; position: relative;
}}
.obj-head {{
  height: 9.5mm; background: var(--acc); border-bottom: 1.2pt solid #1E1715;
  padding: 0 2.6mm; display: flex; align-items: center; justify-content: space-between;
}}
.obj-pile {{
  font-family: 'Archivo Black', sans-serif; font-size: 7.4pt; letter-spacing: 0.09em; color: #FAF6EE;
}}
.obj-badge {{
  background: #E9A63B; color: #1E1715; border: 1pt solid #1E1715; border-radius: 1.2mm;
  font-family: 'Archivo Black', sans-serif; font-size: 7.8pt; padding: 0.5mm 2.2mm;
  box-shadow: 1pt 1pt 0 #1E1715;
}}
.obj-art {{
  height: 47.5mm; width: 100%; overflow: hidden; border-bottom: 1.2pt solid #1E1715;
  background: #EFE7D8; position: relative;
}}
.obj-art img {{
  width: 100%; height: 100%; object-fit: cover; object-position: center center; display: block;
}}
.obj-body {{
  flex: 1; padding: 2.8mm 3mm 2.5mm; display: flex; flex-direction: column;
  align-items: center; justify-content: center; text-align: center; background: #FAF6EE;
}}
.obj-title {{
  font-family: 'Archivo Black', sans-serif; font-size: 9.4pt; letter-spacing: 0.02em;
  text-transform: uppercase; line-height: 1.12; color: #1E1715;
}}
.obj-rule {{
  width: 24mm; height: 1.2pt; background: var(--acc); margin: 2mm auto 2.2mm;
}}
.obj-desc {{
  font-size: 7.8pt; font-weight: 700; line-height: 1.32; color: #4A3E38;
}}

/* Card Backs (63 x 88mm) */
.back-inner {{
  flex: 1; border: 1.2pt solid #1E1715; border-radius: 2.6mm; overflow: hidden;
  position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center;
  background: linear-gradient(132deg, var(--bg) 0%, var(--bg) 50%, #EFE7D8 50.3%, #EFE7D8 100%);
}}
.back-logo-box {{
  width: 44mm; background: #FAF6EE; border: 1.4pt solid #1E1715; border-radius: 2.4mm;
  padding: 5mm 4mm; box-shadow: 2.2pt 2.2pt 0 var(--acc); display: flex; justify-content: center;
}}
.back-logo-box img {{ width: 34mm; height: auto; display: block; }}
.back-pill {{
  position: absolute; bottom: 5mm; background: #FAF6EE; border: 1.1pt solid #1E1715;
  border-radius: 1.4mm; padding: 1.1mm 4mm; font-family: 'Archivo Black', sans-serif;
  font-size: 7.4pt; letter-spacing: 0.08em; color: #1E1715; box-shadow: 1.4pt 1.4pt 0 #1E1715;
}}

/* ================= ACTION CARDS (63 x 88mm VECTOR) ================= */
.act-inner {{
  flex: 1; border: 1.2pt solid #1E1715; border-radius: 2.6mm; overflow: hidden;
  position: relative; display: flex; flex-direction: column; padding: 2.2mm;
  background: linear-gradient(156deg, var(--c1) 0%, var(--c1) 36%, #EFE7D8 36.2%, #EFE7D8 88%, var(--c2) 88.2%, var(--c2) 100%);
}}
.act-top {{
  display: flex; align-items: center; justify-content: space-between; margin-bottom: 2.2mm;
}}
.act-idx {{
  display: inline-flex; align-items: center; gap: 1mm; background: #FAF6EE;
  border: 1pt solid #1E1715; border-radius: 1.4mm; padding: 0.6mm 1.4mm;
  box-shadow: 1pt 1pt 0 #1E1715;
}}
.act-idx img {{ width: 3.8mm; height: 3.8mm; object-fit: contain; }}
.act-idx .sep {{ width: 0.7pt; height: 3.4mm; background: #1E1715; margin: 0 0.4mm; }}
.act-idx .num {{ font-size: 5.5pt; font-weight: 700; color: #5E5049; }}
.act-cue {{
  background: #FAF6EE; border: 1pt solid #1E1715; border-radius: 1.2mm;
  padding: 0.6mm 1.5mm; font-size: 5.4pt; font-weight: 700; letter-spacing: 0.04em;
  box-shadow: 1pt 1pt 0 #1E1715;
}}
.act-box {{
  background: #FAF6EE; border: 1.2pt solid #1E1715; border-radius: 2mm;
  box-shadow: 1.8pt 1.8pt 0 #1E1715; padding: 2mm 2.2mm 2mm 3mm;
  display: flex; align-items: center; gap: 2.4mm; position: relative; overflow: hidden;
  height: 18.2mm;
}}
.act-box::before {{
  content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: 1.8mm; background: var(--ac);
}}
.act-box img {{ width: 11.5mm; height: 11.5mm; object-fit: contain; flex-shrink: 0; }}
.act-nm {{ font-family: 'Archivo Black', sans-serif; font-size: 9.2pt; line-height: 1.05; }}
.act-sc {{
  display: inline-block; margin-top: 1.2mm; padding: 0.4mm 1.8mm; border-radius: 1mm;
  border: 0.8pt solid #1E1715; background: var(--ac); color: var(--sc-fg, #FAF6EE);
  font-size: 5.4pt; font-weight: 700; letter-spacing: 0.05em;
}}
.act-or {{
  align-self: center; margin: -1.4mm 0; z-index: 2;
  background: #1E1715; color: #FAF6EE; border-radius: 1.2mm;
  padding: 0.5mm 2.6mm; font-family: 'Archivo Black', sans-serif; font-size: 6pt;
  box-shadow: 1pt 1pt 0 #E9A63B;
}}
.act-perf {{
  border-top: 1pt dashed #1E1715; margin: 3.2mm 0 2.6mm;
}}
.act-sym-row {{
  display: flex; align-items: center; gap: 2.2mm; margin-top: auto; margin-bottom: 0.8mm;
}}
.act-medal {{
  width: 13mm; height: 13mm; border-radius: 999px; background: #FAF6EE;
  border: 1.5pt solid #1E1715; box-shadow: 1.8pt 1.8pt 0 var(--sc);
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}}
.act-medal img {{ width: 8.5mm; height: 8.5mm; object-fit: contain; }}
.act-sbox {{
  flex: 1; background: #FAF6EE; border: 1.1pt solid #1E1715; border-radius: 1.6mm;
  box-shadow: 1.4pt 1.4pt 0 #1E1715; padding: 1.5mm 1.8mm 1.5mm 2.6mm;
  position: relative; overflow: hidden;
}}
.act-sbox::before {{
  content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: 1.3mm; background: var(--sc);
}}
.act-snm {{ font-family: 'Archivo Black', sans-serif; font-size: 7.4pt; line-height: 1.05; }}
.act-sds {{ font-size: 5.9pt; font-weight: 700; color: #5E5049; line-height: 1.2; margin-top: 0.6mm; }}
.act-str {{ font-size: 5.2pt; font-weight: 700; color: #8E1E29; margin-top: 0.8mm; }}

/* ================= EVENTS, TEAMS, PLAYER AIDS & TAROT ROLES ================= */
.evt-head {{
  height: 9mm; background: #E9A63B; border-bottom: 1.2pt solid #1E1715;
  padding: 0 2.6mm; display: flex; align-items: center; justify-content: space-between;
}}
.evt-tag {{
  background: #1E1715; color: #FAF6EE; font-family: 'Archivo Black', sans-serif;
  font-size: 6.6pt; letter-spacing: 0.08em; padding: 0.6mm 2mm; border-radius: 1mm;
}}
.evt-art {{
  height: 45mm; width: 100%; background: #FAF6EE; border-bottom: 1.2pt solid #1E1715;
  display: flex; align-items: center; justify-content: center; overflow: hidden;
}}
.evt-art img {{ width: 100%; height: 100%; object-fit: contain; padding: 1.5mm; }}

.tarot-card {{
  width: 70mm; height: 120mm; background: #EFE7D8; padding: 3mm;
  display: flex; flex-direction: column;
}}
.tarot-art {{
  height: 76mm; width: 100%; background: #F3EBDA; border-bottom: 1.3pt solid #1E1715;
  overflow: hidden; display: flex; align-items: flex-end; justify-content: center;
}}
.tarot-art img {{ width: 100%; height: 100%; object-fit: contain; object-position: center bottom; background: #F3EBDA; }}
.tarot-body {{
  flex: 1; padding: 3.5mm; display: flex; flex-direction: column;
  align-items: center; justify-content: center; text-align: center; background: #FAF6EE;
}}
.tarot-title {{ font-family: 'Archivo Black', sans-serif; font-size: 13pt; color: #1E1715; }}
.tarot-rule {{ width: 30mm; height: 1.5pt; background: var(--acc); margin: 2.2mm auto; }}
.tarot-desc {{ font-size: 8.6pt; font-weight: 700; line-height: 1.36; color: #4A3E38; }}

.aid-hdr {{
  background: var(--bg); color: #FAF6EE; text-align: center; padding: 2.2mm 2mm;
  border-bottom: 1.2pt solid #1E1715;
}}
.aid-hdr .ah-t {{ font-family: 'Archivo Black', sans-serif; font-size: 8.4pt; letter-spacing: 0.06em; }}
.aid-hdr .ah-s {{ font-size: 5.8pt; font-weight: 700; color: #E9A63B; margin-top: 0.4mm; }}
.aid-list {{ flex: 1; padding: 1.8mm 2mm; display: flex; flex-direction: column; gap: 1.2mm; background: #EFE7D8; }}
.aid-row {{
  flex: 1; background: #FAF6EE; border: 0.9pt solid #1E1715; border-left: 2.2mm solid var(--rc);
  border-radius: 1.2mm; padding: 0.8mm 1.6mm; display: flex; align-items: center; gap: 1.8mm;
}}
.aid-row img {{ width: 5.8mm; height: 5.8mm; object-fit: contain; flex-shrink: 0; }}
.aid-row b {{ font-family: 'Archivo Black', sans-serif; font-size: 6pt; display: block; }}
.aid-row span {{ font-size: 5.5pt; font-weight: 700; color: #5E5049; display: block; line-height: 1.18; }}
.aid-turn {{
  background: #E9A63B; border: 1pt solid #1E1715; border-radius: 1.4mm;
  padding: 1.6mm 2mm; font-size: 5.6pt; font-weight: 700; line-height: 1.32; color: #1E1715;
}}

/* ================= BUILDINGS (38 x 38mm) & TOKENS (26 x 26mm) ================= */
.bld-tile {{
  width: 38mm; height: 38mm; background: var(--pc); padding: 2.4mm;
  display: flex; flex-direction: column;
}}
.bld-in {{
  flex: 1; background: #FAF6EE; border: 1.2pt solid #1E1715; border-radius: 2mm;
  padding: 1.5mm; display: flex; flex-direction: column; align-items: center; justify-content: space-between;
  position: relative;
}}
.bld-top {{ width: 100%; display: flex; align-items: center; justify-content: space-between; }}
.bld-top b {{ font-family: 'Archivo Black', sans-serif; font-size: 6.2pt; }}
.bld-ic {{ width: 15mm; height: 15mm; object-fit: contain; }}
.wh-slots {{ display: flex; gap: 1.8mm; }}
.wh-slots span {{ width: 5.2mm; height: 5.2mm; border-radius: 999px; background: #EFE7D8; border: 1pt solid #1E1715; }}
.bld-sub {{ font-family: 'Archivo Black', sans-serif; font-size: 5.8pt; color: var(--sc, #1E1715); }}

.tok-tile {{
  width: 26mm; height: 26mm; background: var(--tc); padding: 1.8mm;
  display: flex; align-items: center; justify-content: center;
}}
.tok-in {{
  width: 100%; height: 100%; border-radius: 999px; background: #FAF6EE;
  border: 1.2pt solid #1E1715; display: flex; flex-direction: column;
  align-items: center; justify-content: center; gap: 0.8mm;
}}
.tok-in.sq {{ border-radius: 3mm; }}
.tok-in img {{ width: 11.5mm; height: 11.5mm; object-fit: contain; }}
.tok-lbl {{
  background: var(--tc); color: var(--fg, #FAF6EE); border: 0.7pt solid #1E1715;
  border-radius: 1mm; padding: 0.2mm 1.4mm; font-family: 'Archivo Black', sans-serif; font-size: 4.8pt;
}}
'''


def render_venue_front_html(kind: str, vid: str, tier: int, name: str, lang: str) -> str:
    acc = "#8E1E29" if kind == "bank" else "#324A54"
    name_bg = "#E9A63B" if tier == 3 else "#FAF6EE"
    if kind == "bank":
        badge_lbl = ("BIG BANK" if tier == 3 else ("BANK" if lang == "en" else "BANQUE"))
    else:
        badge_lbl = ("BIG JACK" if tier == 3 else "CASINO")
    art_uri = b64(os.path.join(ART_VENUES, f"{vid}.png"))
    costs = gpk.BANK_COSTS[tier] if kind == "bank" else gpk.CASINO_COSTS[tier]
    dense = " dense" if len(costs) >= 4 else ""
    chips = "".join(
        f'<div class="vc-chip"><img src="{b64(os.path.join(ICONS, f"{ic_nm}.png"))}"/><span class="vc-num">{qty}</span></div>'
        for ic_nm, qty, _, _ in costs
    )
    return f'''
    <div class="venue-card" style="--acc:{acc};--name-bg:{name_bg};">
      <div class="vc-inner">
        <div class="vc-art-wrap">
          <img src="{art_uri}"/>
          <div class="vc-badge"><span class="vb-lbl">{badge_lbl}</span></div>
          <div class="vc-tier-pill">{star_svg(tier, "3.3mm")}</div>
        </div>
        <div class="vc-name">{name}</div>
        <div class="vc-cost-bar{dense}">{chips}</div>
      </div>
    </div>'''


def render_venue_back_html(vid: str, tier: int, name: str, reward: str, lang: str) -> str:
    hdr = "HEIST REWARD" if lang == "en" else "RÉCOMPENSE"
    return f'''
    <div class="venue-card">
      <div class="vc-inner">
        <div class="vb-head">
          {star_svg(tier, "4.2mm")}
          <div class="vbh-t">{hdr}</div>
        </div>
        <div class="vb-body">
          <div class="vb-rew">{reward}</div>
        </div>
        <div class="vb-foot">{name}</div>
      </div>
    </div>'''


def render_objective_html(oid: str, pile: str, badge: str, title: str, desc: str, lang: str) -> str:
    acc = "#324A54" if pile == "A" else "#8E1E29"
    pile_lbl = f"{'OBJECTIVE' if lang == 'en' else 'OBJECTIF'} {pile}"
    art_uri = b64(os.path.join(ART_OBJS, f"obj_{oid}.png"))
    img_style = ' style="object-fit:contain;object-position:center bottom;background:#F3EBDA;"' if oid in ("B_01", "B_02", "B_03") else ""
    return f'''
    <div class="poker-card" style="--acc:{acc};">
      <div class="pk-inner">
        <div class="obj-head">
          <span class="obj-pile">{pile_lbl}</span>
          <span class="obj-badge">{badge}</span>
        </div>
        <div class="obj-art" style="background:#F2EAD9;"><img src="{art_uri}"{img_style}/></div>
        <div class="obj-body">
          <div class="obj-title">{title}</div>
          <div class="obj-rule"></div>
          <div class="obj-desc">{desc}</div>
        </div>
      </div>
    </div>'''


def render_card_back_html(subtitle: str, bg: str, acc: str) -> str:
    logo_uri = b64(os.path.join(ART_RISO, "logo_2a_riso.png"))
    return f'''
    <div class="poker-card">
      <div class="back-inner" style="--bg:{bg};--acc:{acc};">
        <div class="back-logo-box"><img src="{logo_uri}"/></div>
        <div class="back-pill">{subtitle}</div>
      </div>
    </div>'''


def render_action_card_html(num: int, a1: str, a2: str, sym: str, lang: str) -> str:
    m1, m2 = gpk.ACTION_META[a1], gpk.ACTION_META[a2]
    sm = gpk.SYMBOL_META[sym]
    c1, c2, sc = rgb_hex(m1["color"]), rgb_hex(m2["color"]), rgb_hex(sm["color"])
    ic1 = b64(os.path.join(ICONS, f"action_{a1}.png"))
    ic2 = b64(os.path.join(ICONS, f"action_{a2}.png"))
    ics = b64(os.path.join(ICONS, f"symbol_{sym}.png"))
    cue = "CHOOSE 1 · 1/TURN" if lang == "en" else "1 ACTION · 1/TOUR"
    or_lbl = "OR" if lang == "en" else "OU"
    trig = "Trigger: 3 (4P) · 4 (5P) · 4 (6P)" if lang == "en" else "Seuil : 3 (4J) · 4 (5J) · 4 (6J)"
    fg1 = "#1E1715" if c1 == "#e9a63b" else "#FAF6EE"
    fg2 = "#1E1715" if c2 == "#e9a63b" else "#FAF6EE"
    return f'''
    <div class="poker-card">
      <div class="act-inner" style="--c1:{c1};--c2:{c2};">
        <div class="act-top">
          <div class="act-idx">
            <img src="{ic1}"/><span style="font-size:6pt;font-weight:700;color:#5E5049">/</span><img src="{ic2}"/>
            <span class="sep"></span><img src="{ics}"/><span class="num">{num:02d}</span>
          </div>
          <div class="act-cue">{cue}</div>
        </div>
        <div class="act-box" style="--ac:{c1};--sc-fg:{fg1};">
          <img src="{ic1}"/>
          <div><div class="act-nm">{m1[lang]}</div><span class="act-sc">{m1["scope"][lang]}</span></div>
        </div>
        <div class="act-or">{or_lbl}</div>
        <div class="act-box" style="--ac:{c2};--sc-fg:{fg2};">
          <img src="{ic2}"/>
          <div><div class="act-nm">{m2[lang]}</div><span class="act-sc">{m2["scope"][lang]}</span></div>
        </div>
        <div class="act-perf"></div>
        <div class="act-sym-row" style="--sc:{sc};">
          <div class="act-medal"><img src="{ics}"/></div>
          <div class="act-sbox">
            <div class="act-snm">{sm[lang]}</div>
            <div class="act-sds">{sm["desc"][lang]}</div>
            <div class="act-str">{trig}</div>
          </div>
        </div>
      </div>
    </div>'''


def render_event_html(title: str, desc: str, art_fn: str, lang: str) -> str:
    tag = "CITY EVENT" if lang == "en" else "ÉVÉNEMENT"
    art_uri = b64(os.path.join(ART_RISO, art_fn))
    return f'''
    <div class="poker-card" style="--acc:#8E1E29;">
      <div class="pk-inner">
        <div class="evt-head">
          <span class="evt-tag">{tag}</span>
          <span style="font-family:'Archivo Black';font-size:6.8pt;color:#8E1E29;">{"SURPRISE!" if lang=="en" else "SURPRISE !"}</span>
        </div>
        <div class="evt-art"><img src="{art_uri}"/></div>
        <div class="obj-body">
          <div class="obj-title">{title}</div>
          <div class="obj-rule"></div>
          <div class="obj-desc">{desc}</div>
        </div>
      </div>
    </div>'''


def render_team_html(accent_hex: str, title: str, note: str, art_fn: str, lang: str) -> str:
    pill = "SYNDICATE TEAM" if lang == "en" else "ÉQUIPE SYNDICAT"
    art_uri = b64(os.path.join(ART_RISO, art_fn))
    return f'''
    <div class="poker-card" style="--acc:{accent_hex};">
      <div class="pk-inner">
        <div class="obj-head"><span class="obj-pile">{pill}</span></div>
        <div class="obj-art"><img src="{art_uri}"/></div>
        <div class="obj-body">
          <div class="obj-title" style="color:{accent_hex};">{title}</div>
          <div class="obj-rule"></div>
          <div class="obj-desc">{note}</div>
        </div>
      </div>
    </div>'''


def render_player_aid_front_html(lang: str) -> str:
    rows = [
        ("move", {"en": "Move ALL your pawns anywhere (Solo)", "fr": "Déplacez TOUS vos pions (Solo)"}),
        ("build", {"en": "Build Warehouse / Lab / Factory on open lot", "fr": "Construisez Entrepôt / Labo / Usine"}),
        ("heist", {"en": "Rob Bank (≥1 team pawn, split team costs)", "fr": "Braquez Banque (≥1 pion, coût partagé)"}),
        ("casino", {"en": "Control Casino (≥1 team pawn, split costs)", "fr": "Prenez Casino (≥1 pion, coût partagé)"}),
        ("produce", {"en": "Occupied Lab/Factory: +1 token & +1 track", "fr": "Labo/Usine occupé : +1 jeton & +1 piste"}),
        ("sell", {"en": "On Hacienda: sell any stock (+1 pt each)", "fr": "En Hacienda : vendez stock (+1 pt/jeton)"}),
        ("kidnap", {"en": "On Hacienda: +1 Hostage & +1 Corruption", "fr": "En Hacienda : +1 Otage & +1 Corruption"}),
    ]
    items = "".join(
        f'<div class="aid-row" style="--rc:{rgb_hex(gpk.ACTION_META[act]["color"])}"><img src="{b64(os.path.join(ICONS, f"action_{act}.png"))}"/><div><b>{gpk.ACTION_META[act][lang]} · {gpk.ACTION_META[act]["scope"][lang]}</b><span>{desc[lang]}</span></div></div>'
        for act, desc in rows
    )
    return f'''
    <div class="poker-card">
      <div class="pk-inner">
        <div class="aid-hdr" style="--bg:#8E1E29;"><div class="ah-t">{"PLAYER AID · ACTIONS" if lang=="en" else "AIDE DE JEU · ACTIONS"}</div></div>
        <div class="aid-list">{items}</div>
      </div>
    </div>'''


def render_player_aid_back_html(lang: str) -> str:
    items = "".join(
        f'<div class="aid-row" style="--rc:{rgb_hex(gpk.SYMBOL_META[s]["color"])}"><img src="{b64(os.path.join(ICONS, f"symbol_{s}.png"))}"/><div><b>{gpk.SYMBOL_META[s][lang]}</b><span>{gpk.SYMBOL_META[s]["desc"][lang]}</span></div></div>'
        for s in ("dynamite", "vehicle", "war", "elections", "reroll")
    )
    turn_txt = (
        "1. Your Turn: Play 1 Action card → Symbol → 1 of 2 actions<br/>2. Round Flow: 2 clockwise table passes before Events<br/>3. End of Round: Draw 2 (max 6), Refill Venues, Flip 1 Event<br/>4. Elections: Blind-bid Mayor → Commissioner → Godfather"
        if lang == "en" else
        "1. Votre tour : Jouez 1 carte Action → Symbole → 1 action<br/>2. Manche : 2 tours de table horaires avant l'Événement<br/>3. Fin de manche : Piochez 2 (max 6), Lieux, 1 Événement<br/>4. Élections : Enchère secrète Maire → Comm. → Parrain"
    )
    return f'''
    <div class="poker-card">
      <div class="pk-inner">
        <div class="aid-hdr" style="--bg:#324A54;">
          <div class="ah-t">{"SYMBOLS & TURN" if lang=="en" else "SYMBOLES & TOUR"}</div>
          <div class="ah-s">{"Trigger: 3 (4P) · 4 (5P) · 4 (6P)" if lang=="en" else "Seuil : 3 (4J) · 4 (5J) · 4 (6J)"}</div>
        </div>
        <div class="aid-list">{items}<div class="aid-turn">{turn_txt}</div></div>
      </div>
    </div>'''


def render_role_html(rid: str, title: str, power: str, art_fn: str) -> str:
    acc = {"mayor": "#E2528F", "commissioner": "#1B6A7D", "godfather": "#8E1E29"}[rid]
    art_uri = b64(os.path.join(ART_RISO, art_fn))
    return f'''
    <div class="tarot-card" style="--acc:{acc};">
      <div class="pk-inner">
        <div class="tarot-art" style="background:#F4EDD8;"><img src="{art_uri}" style="object-fit:contain;"/></div>
        <div class="tarot-body">
          <div class="tarot-title">{title}</div>
          <div class="tarot-rule"></div>
          <div class="tarot-desc">{power}</div>
        </div>
      </div>
    </div>'''


def wrap_a4_sheets(items_html: list, cols: int, rows: int, cw_mm: float, ch_mm: float, title: str, lang: str) -> list:
    per_page = cols * rows
    sheets = []
    for s_idx, start in enumerate(range(0, len(items_html), per_page), 1):
        batch = items_html[start : start + per_page]
        cells = "".join(f'<div class="cut-cell" style="width:{cw_mm}mm;height:{ch_mm}mm;">{it}</div>' for it in batch)
        # Outer crop ticks along all 4 edges of the grid
        ticks = []
        tot_w, tot_h = cols * cw_mm, rows * ch_mm
        for c in range(cols + 1):
            x = c * cw_mm
            ticks.append(f'<div class="crop-v" style="left:{x}mm;top:-5mm;"></div>')
            ticks.append(f'<div class="crop-v" style="left:{x}mm;bottom:-5mm;"></div>')
        for r in range(rows + 1):
            y = r * ch_mm
            ticks.append(f'<div class="crop-h" style="top:{y}mm;left:-5mm;"></div>')
            ticks.append(f'<div class="crop-h" style="top:{y}mm;right:-5mm;"></div>')
        sheets.append(f'''
        <section class="sheet">
          <div class="sheet-hdr">
            <span><b>CARTEL CITY ({lang.upper()})</b> · {title}</span>
            <span>SHEET {s_idx} · TRUE VECTOR PRINT-AND-PLAY (M4 BARRAGÁN EDITION)</span>
          </div>
          <div class="cut-grid" style="grid-template-columns:repeat({cols},{cw_mm}mm);width:{tot_w}mm;height:{tot_h}mm;">
            {"".join(ticks)}
            {cells}
          </div>
        </section>''')
    return sheets


def build_buildings_and_tokens_html(lang: str) -> tuple:
    btypes = [
        ("warehouse", {"en": "WAREHOUSE", "fr": "ENTREPÔT"}, "bld_warehouse", None),
        ("drug_lab", {"en": "DRUG LAB", "fr": "LABO DROGUE"}, "bld_drug_lab", ("+1 DRUG" if lang == "en" else "+1 DROGUE", "#324A54")),
        ("weapons_factory", {"en": "ARMS FACTORY", "fr": "USINE ARMES"}, "bld_weapons_factory", ("+1 WEAPON" if lang == "en" else "+1 ARME", "#8E1E29")),
    ]
    blds = []
    toks = []
    for slug, rgb, _, shape in gpk.PLAYER_COLORS:
        phex = rgb_hex(rgb)
        for bslug, blbl, icn, sub in btypes:
            mid = f'<img src="{b64(os.path.join(ICONS, f"{icn}.png"))}" class="bld-ic"/>'
            if bslug == "warehouse":
                bot = '<div class="wh-slots"><span></span><span></span><span></span></div>'
            else:
                bot = f'<div class="bld-sub" style="--sc:{sub[1]}">{sub[0]}</div>'
            blds.append(f'''
            <div class="bld-tile" style="--pc:{phex};">
              <div class="bld-in">
                <div class="bld-top"><b>{blbl[lang]}</b>{shape_svg(shape, phex, "4mm")}</div>
                {mid}
                {bot}
              </div>
            </div>''')
        # Pawn + 2 Track Markers
        toks.append(f'<div class="tok-tile" style="--tc:{phex};"><div class="tok-in"><img src="{b64(os.path.join(ICONS, "action_move.png"))}" style="width:12mm;height:12mm;"/>{shape_svg(shape, phex, "4.6mm")}</div></div>')
        for tr_ic, tr_col in [("tok_weapon", "#8E1E29"), ("tok_drug", "#324A54")]:
            toks.append(f'<div class="tok-tile" style="--tc:{phex};"><div class="tok-in sq"><img src="{b64(os.path.join(ICONS, f"{tr_ic}.png"))}" style="width:10.5mm;height:10.5mm;"/><div style="background:{tr_col};border:0.7pt solid #1E1715;border-radius:1mm;padding:0.4mm 2.5mm;display:flex;">{shape_svg(shape, phex, "3.8mm")}</div></div></div>')

    # Resource Tokens + Pizza Boss
    for col, icn, lbl, fg in [
        ("#E9A63B", "tok_corruption", "CORRUPTION", "#1E1715"),
        ("#324A54", "tok_drug", "DRUG" if lang == "en" else "DROGUE", "#FAF6EE"),
        ("#8E1E29", "tok_weapon", "WEAPON" if lang == "en" else "ARME", "#FAF6EE"),
        ("#4E9AA8", "tok_hostage", "HOSTAGE" if lang == "en" else "OTAGE", "#FAF6EE"),
        ("#E9A63B", "tok_pizza", "PIZZA BOSS!" if lang == "en" else "ROI PIZZA !", "#1E1715"),
    ]:
        toks.append(f'<div class="tok-tile" style="--tc:{col};--fg:{fg};"><div class="tok-in"><img src="{b64(os.path.join(ICONS, f"{icn}.png"))}"/><span class="tok-lbl">{lbl}</span></div></div>')
    return blds, toks


def export_individual_300dpi_cards(page, lang: str):
    """Exports individual 300 DPI PNGs of the redesigned 14 Objectives (+2 backs) & 24 Venues (+backs) from exact same HTML/CSS!"""
    root = os.path.join(OUT_ROOT, lang)
    obj_dir = os.path.join(root, "cards_objectives")
    ven_dir = os.path.join(root, "tiles_venues")
    os.makedirs(obj_dir, exist_ok=True)
    os.makedirs(ven_dir, exist_ok=True)

    css = shared_css()
    # 1. All 14 Objectives + 2 Backs (63x88mm @ 300 DPI -> 744x1039px via 248x346px @ dpr=3!)
    page.set_viewport_size({"width": 320, "height": 420})
    obj_jobs = []
    for oid, pile, badge, title, desc, _ in gpk.OBJECTIVES:
        obj_jobs.append((f"objective_{oid}.png", render_objective_html(oid, pile, badge, title[lang], desc[lang], lang)))
    obj_jobs.append(("objective_back_pile_A.png", render_card_back_html("OBJECTIVE A" if lang == "en" else "OBJECTIF A", "#324A54", "#E9A63B")))
    obj_jobs.append(("objective_back_pile_B.png", render_card_back_html("OBJECTIVE B" if lang == "en" else "OBJECTIF B", "#8E1E29", "#E9A63B")))

    # Render all 16 Objectives on one single HTML page and screenshot each element (10x faster!)
    tmp_obj = f"/tmp/v11_objs_{lang}.html"
    obj_divs = "".join(f'<div class="cap" data-fn="{fn}">{html}</div>' for fn, html in obj_jobs)
    with open(tmp_obj, "w", encoding="utf-8") as f:
        f.write(f'<!DOCTYPE html><html><head><meta charset="utf-8"/><style>{css} body{{margin:0;background:#EFE7D8;display:flex;flex-wrap:wrap;gap:8px;}}</style></head><body>{obj_divs}</body></html>')
    page.set_viewport_size({"width": 1200, "height": 1200})
    page.goto(f"file://{tmp_obj}", wait_until="load")
    page.wait_for_timeout(200)
    for fn, _ in obj_jobs:
        el = page.locator(f'.cap[data-fn="{fn}"] > .poker-card').first
        outp = os.path.join(obj_dir, fn)
        el.screenshot(path=outp)
        Image.open(outp).convert("RGB").save(outp, dpi=(300, 300), optimize=True)

    # 2. All 24 Venues (12 Banks + 12 Casinos, front & back) rendered on one page
    ven_jobs = []
    for kind, items in [("bank", gpk.BANKS), ("casino", gpk.CASINOS)]:
        for vid, tier, name, reward in items:
            ven_jobs.append((f"{vid}_front.png", render_venue_front_html(kind, vid, tier, name[lang], lang)))
            ven_jobs.append((f"{vid}_back.png", render_venue_back_html(vid, tier, name[lang], reward[lang], lang)))

    tmp_ven = f"/tmp/v11_vens_{lang}.html"
    ven_divs = "".join(f'<div class="cap" data-fn="{fn}">{html}</div>' for fn, html in ven_jobs)
    with open(tmp_ven, "w", encoding="utf-8") as f:
        f.write(f'<!DOCTYPE html><html><head><meta charset="utf-8"/><style>{css} body{{margin:0;background:#EFE7D8;display:flex;flex-wrap:wrap;gap:8px;}}</style></head><body>{ven_divs}</body></html>')
    page.goto(f"file://{tmp_ven}", wait_until="load")
    page.wait_for_timeout(200)
    for fn, _ in ven_jobs:
        el = page.locator(f'.cap[data-fn="{fn}"] > .venue-card').first
        outp = os.path.join(ven_dir, fn)
        el.screenshot(path=outp)
        Image.open(outp).convert("RGB").save(outp, dpi=(300, 300), optimize=True)

    print(f"  [v11 300 DPI CARDS OK] {lang.upper()}: 16 Objectives + 48 Venue Sides rendered from HTML/CSS!", flush=True)


def build_master_pnp_vector_pdf(page, lang: str):
    """Builds the COMPLETE board game as a TRUE VECTOR A4 Print-and-Play Master PDF (Images + Code)!"""
    css = shared_css()
    deck = gpk.build_action_deck_spec()
    sheets = []

    # 1. All 82 Action Cards (3x3 @ 63x88mm)
    act_html = [render_action_card_html(num, a1, a2, sym, lang) for num, (a1, a2), sym in deck]
    sheets += wrap_a4_sheets(act_html, 3, 3, 63, 88, "ACTION CARDS (82 · CHOOSE 1 · 1/TURN)", lang)

    # 2. All 14 Bespoke Objective Cards + 2 Backs (3x3 @ 63x88mm)
    obj_html = [render_objective_html(oid, pile, badge, title[lang], desc[lang], lang) for oid, pile, badge, title, desc, _ in gpk.OBJECTIVES]
    obj_html.append(render_card_back_html("OBJECTIVE A" if lang == "en" else "OBJECTIF A", "#324A54", "#E9A63B"))
    obj_html.append(render_card_back_html("OBJECTIVE B" if lang == "en" else "OBJECTIF B", "#8E1E29", "#E9A63B"))
    sheets += wrap_a4_sheets(obj_html, 3, 3, 63, 88, "SECRET OBJECTIVES — ALL 14 BESPOKE CARDS + BACKS", lang)

    # 3. 6 Events + 3 Team Cards + 2 Double-Sided Player Aids (3x3 @ 63x88mm)
    misc_html = [render_event_html(title[lang], desc[lang], art, lang) for _, title, desc, art in gpk.EVENTS]
    misc_html += [render_team_html(rgb_hex(acc), title[lang], note[lang], art, lang) for _, acc, title, note, art in gpk.TEAMS]
    misc_html += [render_player_aid_front_html(lang), render_player_aid_back_html(lang)] * 3
    sheets += wrap_a4_sheets(misc_html, 3, 3, 63, 88, "CITY EVENTS (6) · SYNDICATE TEAMS (3) · PLAYER AIDS", lang)

    # 4. 3 Tarot City Hall Role Plaques (2x2 @ 70x120mm)
    roles_html = [render_role_html(rid, title[lang], power[lang], art) for rid, title, power, art in gpk.ROLES]
    roles_html.append(render_card_back_html("CITY HALL" if lang == "en" else "HÔTEL DE VILLE", "#1E1715", "#E9A63B").replace("poker-card", "tarot-card"))
    sheets += wrap_a4_sheets(roles_html, 2, 2, 70, 120, "CITY HALL ROLE PLAQUES (TAROT 70×120mm)", lang)

    # 5. All 24 Unique Bank & Casino Cards — Fronts & Backs (3x4 @ 63x63mm)
    ven_fronts = []
    ven_backs = []
    for kind, items in [("bank", gpk.BANKS), ("casino", gpk.CASINOS)]:
        for vid, tier, name, reward in items:
            ven_fronts.append(render_venue_front_html(kind, vid, tier, name[lang], lang))
            ven_backs.append(render_venue_back_html(vid, tier, name[lang], reward[lang], lang))
    sheets += wrap_a4_sheets(ven_fronts, 3, 4, 63, 63, "24 UNIQUE BANKS & CASINOS — FRONTS (63×63mm)", lang)
    sheets += wrap_a4_sheets(ven_backs, 3, 4, 63, 63, "24 UNIQUE BANKS & CASINOS — REWARD BACKS (63×63mm)", lang)

    # 6. Buildings (18 unique @ 38x38mm -> 4x5) & Tokens/Pawns/Markers (23 unique @ 26x26mm -> 6x4)
    blds_html, toks_html = build_buildings_and_tokens_html(lang)
    sheets += wrap_a4_sheets(blds_html, 4, 5, 38, 38, "BUILDINGS — 6 COLOR-BLIND PLAYER COLORS × 3 TYPES", lang)
    sheets += wrap_a4_sheets(toks_html, 6, 4, 26, 26, "PAWNS · TRACK MARKERS · RESOURCES · PIZZA BOSS", lang)

    tmp_pnp = f"/tmp/v11_pnp_{lang}.html"
    with open(tmp_pnp, "w", encoding="utf-8") as f:
        f.write(f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"/><style>{css}</style></head><body>{"".join(sheets)}</body></html>')
    out_pdf = os.path.join(OUT_ROOT, lang, f"Cartel_City_PnP_A4_Sheets_{lang.upper()}.pdf")
    page.set_viewport_size({"width": 794, "height": 1123})
    page.goto(f"file://{tmp_pnp}", wait_until="load")
    page.wait_for_timeout(300)
    page.pdf(
        path=out_pdf,
        width="210mm",
        height="297mm",
        print_background=True,
        prefer_css_page_size=True,
        margin={"top": "0mm", "right": "0mm", "bottom": "0mm", "left": "0mm"},
    )
    print(f"  [v11 MASTER VECTOR PNP PDF OK] {out_pdf} ({len(sheets)} A4 sheets, {os.path.getsize(out_pdf)/1024/1024:.1f} MB)", flush=True)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg_png = browser.new_page(viewport={"width": 320, "height": 420}, device_scale_factor=3)
        pg_pdf = browser.new_page(viewport={"width": 794, "height": 1123})
        for lang in ("en", "fr"):
            print(f"=== Building v11 TRUE VECTOR PDF Boardgame ({lang.upper()}) ===")
            export_individual_300dpi_cards(pg_png, lang)
            build_master_pnp_vector_pdf(pg_pdf, lang)
        browser.close()


if __name__ == "__main__":
    main()
