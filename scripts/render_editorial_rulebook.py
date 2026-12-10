#!/usr/bin/env python3
"""
Cartel City — v8 12-Page Saddle-Stitched Swiss Editorial Rulebook Generator
True International Typographic Style (Pentagram × Mucho Barcelona × Oink Games):
  - Format: A5 (148 × 210 mm), 12 pages (3 folded A4 sheets), true facing-page margins & outer folios
  - Grid: Strict 6-Column Asymmetric Swiss Editorial Grid (2-col marginalia + 4-col reading / 3+3 / 2+2+2)
  - ZERO "Box-itis": Open typography directly on archival cream paper, crisp hairline dividers, generous negative space
  - Pedagogical Chemin de Fer (Zero Forward References):
      P1:  Front Cover
      P2:  Spread 1 · L — 01 Premise, Victory Goal & Opposite Seating (4P / 5P / 6P)
      P3:  Spread 1 · R — 01 Box Contents & Color-Blind Geometric Key
      P4:  Spread 2 · L — 02 Setup: Annotated v8 City Board & The 4 Districts
      P5:  Spread 2 · R — 02 Setup: 6-Step Checklist (paired across gutter) & Action Card Anatomy
      P6:  Spread 3 · L — 03 Anatomy of a Round: Beat 1 (Vertical vs Horizontal) & Beat 2 Combo
      P7:  Spread 3 · R — 03 Golden Rules & The Strict Silence Rule (Allowed vs Forbidden)
      P8:  Spread 4 · L — 04 The 7 Actions: Move (Solo), Build, Produce, Sell, Kidnap & Warehouses
      P9:  Spread 4 · R — 04 Heists & Casino Takeovers (Annotated Big Bank, Headcount & Cost Split)
      P10: Spread 5 · L — 05 Event Symbols, End of Round & The 6 Surprise City Events
      P11: Spread 5 · R — 06 Blind-Bid City Hall Elections (3 Cinematic Roles) & Instant Team Victory
      P12: Back Cover   — Keep-Face-Up Tabletop Quick Reference
"""

import base64
import os
from playwright.sync_api import sync_playwright

BASE = "/home/antigravity/cartel-city"
OUT_ROOT = os.path.join(BASE, "print-kit")
ART_RISO = os.path.join(BASE, "assets/art_riso")
ICONS = os.path.join(BASE, "assets/icons_riso")
FONTS = os.path.join(BASE, "public/fonts")


def b64(path: str, mime="image/png") -> str:
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode("ascii")


def seating_svg(mode: int) -> str:
    """Minimalist Swiss geometric seating diagram in true M4 Luis Barragán Map colors."""
    if mode == 4:
        pts = [(50, 14, "#E2528F", "A"), (86, 50, "#1B6A7D", "B"), (50, 86, "#E2528F", "A"), (14, 50, "#1B6A7D", "B")]
        lines = [(50, 22, 50, 78, "#E2528F"), (22, 50, 78, 50, "#1B6A7D")]
        sub = "2 vs 2"
    elif mode == 5:
        pts = [(50, 13, "#E2528F", "A"), (85, 39, "#1B6A7D", "B"), (72, 83, "#E2528F", "A"), (28, 83, "#1B6A7D", "B"), (15, 39, "#E2528F", "A")]
        lines = [(50, 19, 72, 78, "#E2528F"), (50, 19, 19, 41, "#E2528F"), (81, 41, 31, 78, "#1B6A7D")]
        sub = "3 vs 2"
    else:
        pts = [(50, 13, "#E2528F", "A"), (83, 32, "#1B6A7D", "B"), (83, 68, "#E9A63B", "C"), (50, 87, "#E2528F", "A"), (17, 68, "#1B6A7D", "B"), (17, 32, "#E9A63B", "C")]
        lines = [(50, 20, 50, 80, "#E2528F"), (77, 35, 23, 65, "#1B6A7D"), (77, 65, 23, 35, "#E9A63B")]
        sub = "2 vs 2 vs 2"

    parts = [
        '<svg viewBox="0 0 100 100" class="seat-svg">',
        '<circle cx="50" cy="50" r="27" fill="none" stroke="#2B4049" stroke-width="1.4" stroke-dasharray="2.5 2.5" opacity="0.45"/>',
    ]
    for x1, y1, x2, y2, col in lines:
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="1.6" stroke-dasharray="3 2" opacity="0.82"/>')
    for cx, cy, col, lbl in pts:
        fg = "#1E1715" if col == "#E9A63B" else "#FAF6EE"
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="9.5" fill="{col}" stroke="#1E1715" stroke-width="1.6"/>')
        parts.append(f'<text x="{cx}" y="{cy + 3.2}" text-anchor="middle" font-family="Archivo Black" font-size="8.5" fill="{fg}">{lbl}</text>')
    parts.append(f'<text x="50" y="53" text-anchor="middle" font-family="Space Grotesk" font-weight="700" font-size="8" fill="#1E1715">{sub}</text>')
    parts.append("</svg>")
    return "".join(parts)


def build_rulebook_html(lang: str) -> str:
    en = lang == "en"
    root = os.path.join(OUT_ROOT, lang)

    font_disp = b64(os.path.join(FONTS, "ArchivoBlack-Regular.woff2"), "font/woff2")
    font_reg = b64(os.path.join(FONTS, "SpaceGrotesk-Regular.woff2"), "font/woff2")
    font_med = b64(os.path.join(FONTS, "SpaceGrotesk-Medium.woff2"), "font/woff2")
    font_bold = b64(os.path.join(FONTS, "SpaceGrotesk-Bold.woff2"), "font/woff2")

    logo = b64(os.path.join(BASE, "public/art/logo_2a_riso.png"))
    cover_art = b64(os.path.join(ART_RISO, "riso_cover_art.png"))
    board_img = b64(os.path.join(root, "board", f"cartel_city_board_{lang}_300dpi.png"))
    act_sample = b64(os.path.join(root, "cards_action", "action_01_move_build_dynamite.png"))
    act_sample2 = b64(os.path.join(root, "cards_action", "action_15_move_casino_reroll.png"))
    big_bank = b64(os.path.join(root, "tiles_venues", "bank_3a_front.png"))

    roles_art = {
        "mayor": b64(os.path.join(ART_RISO, "riso_role_mayor.png")),
        "commissioner": b64(os.path.join(ART_RISO, "riso_role_commissioner.png")),
        "godfather": b64(os.path.join(ART_RISO, "riso_role_godfather.png")),
    }
    evt_arts = [
        ("riso_evt_economic_crisis.png", "Economic Crisis" if en else "Crise économique", "+1 Pawn each (max 4, or 5 Godfather)" if en else "+1 pion chacun (max 4, ou 5 Parrain)"),
        ("riso_evt_construction_boom.png", "Construction Boom" if en else "Vague de construction", "Build 1 free building on an empty lot" if en else "1 bâtiment gratuit sur un terrain libre"),
        ("riso_evt_negotiation.png", "Friendly Negotiation" if en else "Négociation", "Discard & redraw up to 6 cards" if en else "Défaussez et repiochez jusqu'à 6 cartes"),
        ("riso_evt_season_change.png", "Change of Season" if en else "Changement de saison", "Reshuffle Event discard into deck" if en else "Mélangez la défausse Événements"),
        ("riso_evt_weekend.png", "Cartel Weekend" if en else "Week-end", "Every player moves all pawns anywhere" if en else "Chacun déplace tous ses pions où il veut"),
        ("riso_evt_snap_elections.png", "Snap Elections" if en else "Élections anticipées", "Immediately trigger full Elections" if en else "Déclenche aussitôt une phase d'Élections"),
    ]
    evt_gallery_html = "".join(
        f'''<div class="evt-cell">
              <div class="evt-frame"><img src="{b64(os.path.join(ART_RISO, fn))}"/></div>
              <div class="evt-t">{t}</div>
              <div class="evt-d">{d}</div>
            </div>'''
        for fn, t, d in evt_arts
    )

    ic = {
        nm: b64(os.path.join(ICONS, f"{nm}.png"))
        for nm in [
            "action_move", "action_build", "action_heist", "action_casino", "action_produce", "action_sell", "action_kidnap",
            "symbol_dynamite", "symbol_vehicle", "symbol_war", "symbol_elections", "symbol_reroll",
            "bld_warehouse", "bld_drug_lab", "bld_weapons_factory", "bld_residence",
            "tok_corruption", "tok_drug", "tok_weapon", "tok_hostage", "tok_pizza",
        ]
    }

    # P3: Structured 3-group Swiss Component Inventory
    comp_groups = (
        [
            ("BOARD & VENUES", [
                ("1", "Folding Architectural City Board (10×7)", "bld_residence"),
                ("12", "Bank Tiles (4 Tier 1 · 4 Tier 2 · 4 Tier 3 Big Bank)", "action_heist"),
                ("12", "Casino Tiles (4 Tier 1 · 4 Tier 2 · 4 Tier 3 Big Jack)", "action_casino"),
            ]),
            ("CARDS & CITY HALL ROLES", [
                ("82", "Action Cards (dual-action + Event Symbol)", "symbol_reroll"),
                ("14", "Secret Objective Cards (7 Pile A · 7 Pile B)", "tok_corruption"),
                ("6", "Surprise City Event Cards", "symbol_dynamite"),
                ("3", "City Hall Role Plaques (Mayor · Commissioner · Godfather)", "symbol_elections"),
                ("9", "6 Double-Sided Player Aids + 3 Syndicate Team Cards", "action_sell"),
            ]),
            ("PLAYER PIECES & TOKENS", [
                ("120", "Building Tiles (6 player colors × 20: Warehouses, Labs, Factories)", "bld_warehouse"),
                ("42", "30 Gangster Pawns (5/color) + 12 Track Markers (2/color)", "action_move"),
                ("105", "45 Corruption · 20 Drug · 20 Weapon · 20 Hostage Tokens", "tok_weapon"),
                ("1", "First-Player “Pizza Boss!” Token", "tok_pizza"),
            ]),
        ] if en else [
            ("PLATEAU & LIEUX", [
                ("1", "Plateau Ville pliant (10×7 cases)", "bld_residence"),
                ("12", "Tuiles Banque (4 Niv. 1 · 4 Niv. 2 · 4 Niv. 3 Big Bank)", "action_heist"),
                ("12", "Tuiles Casino (4 Niv. 1 · 4 Niv. 2 · 4 Niv. 3 Big Jack)", "action_casino"),
            ]),
            ("CARTES & RÔLES DE L'HÔTEL DE VILLE", [
                ("82", "Cartes Action (2 actions + 1 Symbole d'Événement)", "symbol_reroll"),
                ("14", "Cartes Objectif secret (7 Pile A · 7 Pile B)", "tok_corruption"),
                ("6", "Cartes Événement surprise", "symbol_dynamite"),
                ("3", "Tuiles Rôle (Maire · Commissaire · Parrain)", "symbol_elections"),
                ("9", "6 Aides de jeu recto-verso + 3 Cartes Gang", "action_sell"),
            ]),
            ("PIONS & JETONS", [
                ("120", "Tuiles Bâtiment (6 couleurs × 20 : Entrepôts, Labos, Usines)", "bld_warehouse"),
                ("42", "30 Pions Malfrats (5/couleur) + 12 Marqueurs de piste", "action_move"),
                ("105", "45 Corruption · 20 Drogue · 20 Arme · 20 Otage", "tok_weapon"),
                ("1", "Jeton Premier joueur « Roi Pizza ! »", "tok_pizza"),
            ]),
        ]
    )

    comp_html = []
    for grp_title, items in comp_groups:
        rows = "".join(
            f'''<div class="inv-row">
                  <img src="{ic[icn]}"/>
                  <span class="inv-qty">{qty}</span>
                  <span class="inv-desc">{desc}</span>
                </div>'''
            for qty, desc, icn in items
        )
        comp_html.append(f'<div class="inv-group"><div class="micro-head">{grp_title}</div>{rows}</div>')
    comp_sections_html = "".join(comp_html)

    # P5: 6-Step Setup Checklist (paired across the gutter with pins 1-6 on P4!)
    setup_steps = (
        [
            ("1", "#8E1E29", "Place Venues", "Place 2×1★, 1×2★ & 1×3★ Banks on Oxblood pads, and 2×1★, 1×2★ & 1×3★ Casinos on Plaza pads. Stack leftover tiles beside the board."),
            ("2", "#324A54", "Track Markers", "Each player picks 1 color (matching shape) and sets both Track Markers on space 1 of Weapons & Drugs."),
            ("3", "#4E9AA8", "Starting Empire", "Take 1 Corruption token (2 for the 2-player team in 5P) and place 1 starting Warehouse (capacity 3) on any open lot."),
            ("4", "#1E1715", "Action & Event Decks", "Shuffle the 82 Action cards and deal 6 to each boss (max 6 in hand). Place the 6 Event cards face-down nearby."),
            ("5", "#1E1715", "Secret Objectives", "Deal 1 Pile A + 1 Pile B Objective to every player. Keep both hidden from everyone — even your partner!"),
            ("6", "#E9A63B", "Pizza Boss & Pawns", "Whoever last ate pizza takes the Pizza Boss token. Going clockwise, place 2 starting pawns (3 each for the 2-player team in 5P)."),
        ] if en else [
            ("1", "#8E1E29", "Placez les lieux", "Posez 2×1★, 1×2★ et 1×3★ Banques (cases Bordeaux) et 2×1★, 1×2★ et 1×3★ Casinos (Plaza). Empilez le reste par niveau à côté."),
            ("2", "#324A54", "Marqueurs de piste", "Chaque joueur choisit une couleur (et son symbole) et pose ses 2 marqueurs sur la case 1 des pistes Armes et Drogue."),
            ("3", "#4E9AA8", "Base de départ", "Prenez 1 jeton Corruption (2 chacun pour le duo à 5J) et posez 1 Entrepôt (capacité 3) sur un terrain libre."),
            ("4", "#1E1715", "Pioches Action & Événements", "Mélangez les 82 cartes Action et distribuez-en 6 par joueur (max 6 en main). Posez les 6 Événements face cachée."),
            ("5", "#1E1715", "Objectifs secrets", "Distribuez 1 Objectif Pile A et 1 Pile B à chacun. Gardez-les secrets — même vis-à-vis de votre propre gang !"),
            ("6", "#E9A63B", "Roi Pizza & Pions", "Le dernier à avoir mangé une pizza reçoit le jeton Roi Pizza. En sens horaire, chacun pose 2 pions (3 chacun pour le duo à 5J)."),
        ]
    )
    setup_html = "".join(
        f'''<div class="stp-row">
              <span class="stp-dot" style="background:{col};color:{"#1E1715" if col=="#E9A63B" else "#FAF6EE"}">{n}</span>
              <div><b>{h}</b> — {d}</div>
            </div>'''
        for n, col, h, d in setup_steps
    )

    # P8: First 5 Core Actions (Move Solo + Build, Produce, Sell, Kidnap)
    empire_actions = (
        [
            ("action_build", "2. BUILD", "OPEN LOT", "#4E9AA8", "Each team pawn standing on an open city lot builds 1 free Warehouse (holds 3 tokens), Drug Lab, or Arms Factory."),
            ("action_produce", "3. PRODUCE", "OWN LAB / FACTORY", "#324A54", "Each occupied Lab or Factory owned by your syndicate produces 1 matching token into an open Warehouse slot AND advances +1 on its track."),
            ("action_sell", "4. SELL", "RESIDENCE", "#E9A63B", "A single team pawn on a Residence sells any number of stored tokens (+1 matching track per Drug/Weapon; +1 chosen Weapons, Drugs, or Corruption per Hostage)."),
            ("action_kidnap", "5. KIDNAP", "RESIDENCE", "#8E1E29", "Each team pawn standing on a Residence places 1 Hostage token into an open Warehouse slot AND immediately gains +1 Corruption token."),
        ] if en else [
            ("action_build", "2. CONSTRUIRE", "TERRAIN LIBRE", "#4E9AA8", "Chaque pion du gang sur un terrain libre bâtit gratuitement 1 Entrepôt (capacité 3), 1 Labo de Drogue ou 1 Usine d'Armes."),
            ("action_produce", "3. PRODUIRE", "LABO / USINE", "#324A54", "Chaque Labo ou Usine occupé de votre gang produit 1 jeton dans un Entrepôt libre ET fait avancer de +1 la piste associée."),
            ("action_sell", "4. VENDRE", "RÉSIDENCE", "#E9A63B", "Un seul pion du gang sur une Résidence suffit pour vendre autant de jetons que voulu (+1 piste par Drogue/Arme ; +1 Armes, Drogue ou Corruption par Otage)."),
            ("action_kidnap", "5. ENLEVER", "RÉSIDENCE", "#8E1E29", "Chaque pion du gang sur une Résidence place 1 jeton Otage dans un Entrepôt libre ET rapporte aussitôt +1 jeton Corruption."),
        ]
    )
    empire_html = "".join(
        f'''<div class="act-row">
              <img src="{ic[icn]}" class="act-ic"/>
              <div class="act-body">
                <div class="act-top">
                  <span class="act-t">{nm}</span>
                  <span class="tag-pill" style="background:{col};color:{"#1E1715" if col=="#E9A63B" else "#FAF6EE"}">{loc}</span>
                  <span class="tag-team">{"TEAM" if en else "GANG"}</span>
                </div>
                <p>{desc}</p>
              </div>
            </div>'''
        for icn, nm, loc, col, desc in empire_actions
    )

    # P10: 5 Event Symbols open hairline table
    sym_rows = (
        [
            ("symbol_dynamite", "Dynamite", "#8E1E29", "Triggering player immediately destroys 1 enemy building anywhere on the board (stored tokens are lost)."),
            ("symbol_vehicle", "Fast Vehicle", "#E9A63B", "Starting with triggerer, every player may immediately reposition ALL of their pawns anywhere."),
            ("symbol_war", "Cartel War", "#8E1E29", "Triggering player immediately strips 2 Corruption tokens from any one opponent."),
            ("symbol_elections", "Elections", "#324A54", "Pause card resolution immediately and hold a full Blind-Bid City Hall Election (see facing Page 11)."),
            ("symbol_reroll", "Reroll", "#4E9AA8", "Every player may discard any number of Action cards from hand and draw back the same count."),
        ] if en else [
            ("symbol_dynamite", "Dynamite", "#8E1E29", "Le déclencheur détruit aussitôt 1 bâtiment adverse sur le plateau (les jetons stockés sont perdus)."),
            ("symbol_vehicle", "Véhicule rapide", "#E9A63B", "En commençant par le déclencheur, chaque joueur peut replacer TOUS ses pions où il le souhaite."),
            ("symbol_war", "Guerre de gangs", "#8E1E29", "Le déclencheur retire aussitôt 2 jetons Corruption à l'adversaire de son choix."),
            ("symbol_elections", "Élections", "#324A54", "Interrompez aussitôt le tour et lancez une phase d'Élections secrètes (voir page 11 ci-contre)."),
            ("symbol_reroll", "Relance", "#4E9AA8", "Chaque joueur peut défausser autant de cartes Action qu'il le souhaite, puis en piocher autant."),
        ]
    )
    syms_table_html = "".join(
        f'''<div class="sym-tr">
              <div class="sym-dot" style="--sc:{col}"><img src="{ic[icn]}"/></div>
              <div class="sym-nm">{nm}</div>
              <div class="sym-ef">{ef}</div>
            </div>'''
        for icn, nm, col, ef in sym_rows
    )

    # P12: Quick Reference 7-Action matrix
    qr_actions = (
        [
            ("action_move", "Move", "Solo", "Any tile", "Move ALL your own pawns anywhere on the city grid."),
            ("action_build", "Build", "Team", "Open lot", "Build 1 Warehouse (cap. 3), Drug Lab, or Arms Factory."),
            ("action_produce", "Produce", "Team", "Lab / Factory", "+1 matching token in Warehouse & +1 on its track."),
            ("action_sell", "Sell", "Team", "Residence", "Sell any stock (+1 track; Hostage = Wpn / Drg / Corr)."),
            ("action_kidnap", "Kidnap", "Team", "Residence", "+1 Hostage in Warehouse & +1 Corruption token."),
            ("action_heist", "Bank Heist", "Team", "Oxblood Bank", "All pawns count; team splits Weapons, Corr & token costs."),
            ("action_casino", "Casino", "Team", "Plaza Casino", "All pawns count; team splits Drugs, Corr & token costs."),
        ] if en else [
            ("action_move", "Déplacement", "Solo", "Toute case", "Déplacez TOUS vos propres pions où vous voulez."),
            ("action_build", "Construire", "Gang", "Terrain libre", "Bâtissez 1 Entrepôt (cap. 3), Labo ou Usine."),
            ("action_produce", "Produire", "Gang", "Labo / Usine", "+1 jeton en Entrepôt et +1 sur la piste."),
            ("action_sell", "Vendre", "Gang", "Résidence", "Vendez votre stock (+1 piste ; Otage = choix)."),
            ("action_kidnap", "Enlever", "Gang", "Résidence", "+1 Otage en Entrepôt et +1 jeton Corruption."),
            ("action_heist", "Braquage", "Gang", "Banque Bordeaux", "Tous les pions comptent ; coûts Armes dépensés."),
            ("action_casino", "Casino", "Gang", "Casino Plaza", "Tous les pions comptent ; coûts Drogue dépensés."),
        ]
    )
    qr_rows_html = "".join(
        f'<tr><td><img src="{ic[nm]}" class="qr-ic"/></td><td><b>{a}</b></td><td><span class="sc-pill {"solo" if sc=="Solo" else "team"}">{sc}</span></td><td>{wh}</td><td>{ef}</td></tr>'
        for nm, a, sc, wh, ef in qr_actions
    )

    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8"/>
<style>
@font-face {{ font-family: 'Archivo Black'; src: url('{font_disp}') format('woff2'); font-weight: 400; }}
@font-face {{ font-family: 'Space Grotesk'; src: url('{font_reg}') format('woff2'); font-weight: 400; }}
@font-face {{ font-family: 'Space Grotesk'; src: url('{font_med}') format('woff2'); font-weight: 500; }}
@font-face {{ font-family: 'Space Grotesk'; src: url('{font_bold}') format('woff2'); font-weight: 700; }}

@page {{ size: 148mm 210mm; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ background: #EFE7D8; font-family: 'Space Grotesk', sans-serif; color: #1E1715; font-size: 8.3pt; line-height: 1.42; }}

/* ================= TRUE A5 SWISS EDITORIAL PAGE CANVAS ================= */
.page {{
  width: 148mm; height: 210mm; position: relative; overflow: hidden;
  background: #EFE7D8; page-break-after: always;
  display: flex; flex-direction: column;
}}
.page.verso {{ padding: 10mm 13mm 9mm 11mm; }} /* Left page: wider inner gutter on right */
.page.recto {{ padding: 10mm 11mm 9mm 13mm; }} /* Right page: wider inner gutter on left */
.page:last-child {{ page-break-after: auto; }}

/* TOP CHAPTER COLOR BAR (Vibrant 3mm M4 Luis Barragán architectural signal band) */
.page::before {{
  content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3mm;
  background: var(--ch, #E2528F);
}}
.page.cover::before, .page.back-ref::before {{
  display: block; height: 3.6mm;
  background: linear-gradient(90deg, #E2528F 0 25%, #1B6A7D 25% 50%, #E9A63B 50% 75%, #8E1E29 75% 100%);
}}

/* STRICT 6-COLUMN SWISS EDITORIAL GRID */
.g6 {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 3.5mm; }}
.s6 {{ grid-column: span 6; }}
.s4 {{ grid-column: span 4; }}
.s3 {{ grid-column: span 3; }}
.s2 {{ grid-column: span 2; }}

/* EDITORIAL MASTHEAD (NO BOXES — PURE SWISS TYPOGRAPHY + M4 BARRAGÁN COLOR RULE) */
.ed-head {{
  display: flex; align-items: flex-end; justify-content: space-between;
  border-bottom: 1.8pt solid #2B4049; padding-bottom: 2.5mm; margin-bottom: 5mm;
}}
.ed-head-l {{ display: flex; align-items: baseline; gap: 3mm; }}
.ch-num {{ font-family: 'Archivo Black', sans-serif; font-size: 20pt; line-height: 0.9; color: var(--ch, #E2528F); letter-spacing: -0.02em; }}
.ch-title {{ font-family: 'Archivo Black', sans-serif; font-size: 12pt; line-height: 1.05; text-transform: uppercase; letter-spacing: 0.02em; color: #1E1715; }}
.ch-kicker {{ font-size: 6.5pt; font-weight: 700; letter-spacing: 0.14em; text-transform: uppercase; color: #1B6A7D; }}

/* SECTION SUBHEADS & HAIRLINES */
.micro-head {{
  font-family: 'Archivo Black', sans-serif; font-size: 7.2pt; letter-spacing: 0.1em;
  text-transform: uppercase; color: var(--ch, #1B6A7D);
  border-top: 1.3pt solid var(--ch, #2B4049); padding-top: 1.8mm; margin-bottom: 2.5mm;
}}
.hairline {{ border: none; border-top: 0.6pt solid rgba(43,64,73,0.22); margin: 3.5mm 0; }}
.lead-copy {{ font-size: 9.2pt; line-height: 1.44; font-weight: 500; color: #20202A; }}
.lead-copy b {{ color: #1E1715; font-weight: 700; }}
.muted {{ font-size: 7.6pt; color: #4A4A58; line-height: 1.38; }}

/* RUNNING FOOTER (OUTER FOLIOS LIKE A REAL PRINTED BOOK) */
.ed-foot {{
  margin-top: auto; padding-top: 2mm; border-top: 0.8pt solid rgba(43,64,73,0.28);
  display: flex; justify-content: space-between; align-items: center;
  font-size: 6.6pt; font-weight: 700; letter-spacing: 0.11em; color: #2B4049; text-transform: uppercase;
}}
.folio {{ font-family: 'Archivo Black', sans-serif; font-size: 8.5pt; color: var(--ch, #E2528F); }}

/* MUSEUM PLATE (ONLY FOR VISUAL DIAGRAMS / ARTWORKS, NEVER FOR PROSE!) */
.plate {{
  background: #FAF6EE; border: 1.1pt solid #2B4049; border-radius: 1.8mm;
  padding: 2mm; position: relative;
}}

/* ================= PAGE 1: COVER ================= */
.page.cover {{ padding: 0; background: #EFE7D8; justify-content: space-between; }}
.cov-top {{ padding: 14mm 12mm 0; text-align: center; }}
.cov-top img.logo {{ width: 92mm; height: auto; display: block; margin: 0 auto 3mm; }}
.cov-kicker {{
  display: inline-block; border-top: 1.8pt solid #E2528F; border-bottom: 1.8pt solid #1B6A7D;
  font-family: 'Archivo Black', sans-serif; font-size: 8.2pt; letter-spacing: 0.2em;
  padding: 1.2mm 4.5mm; color: #2B4049;
}}
.cov-art {{ flex: 1; display: flex; align-items: center; justify-content: center; padding: 2mm 10mm; }}
.cov-art img {{ max-width: 110mm; max-height: 110mm; object-fit: contain; }}
.cov-foot {{
  background: #2B4049; color: #FAF6EE; padding: 5.5mm 12mm 6.5mm;
  border-top: 2.6pt solid #E2528F;
  display: flex; justify-content: space-between; align-items: center;
}}
.cov-meta {{ font-family: 'Archivo Black', sans-serif; font-size: 9pt; letter-spacing: 0.08em; color: #E9A63B; }}
.cov-auth {{ font-size: 7pt; font-weight: 500; color: #EFE7D8; text-align: right; line-height: 1.3; }}

/* ================= PAGE 2: PREMISE & SEATING ================= */
.goal-strip {{
  background: #FAF6EE; border-left: 3.8pt solid #E2528F; border-top: 0.6pt solid rgba(43,64,73,0.18); border-bottom: 0.6pt solid rgba(43,64,73,0.18);
  padding: 2.2mm 3.5mm; margin: 4mm 0 5mm; border-radius: 0 1.4mm 1.4mm 0;
}}
.goal-strip .g-h {{ font-family: 'Archivo Black', sans-serif; font-size: 8.5pt; letter-spacing: 0.04em; color: #E2528F; margin-bottom: 1.2mm; }}
.seat-trio {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm; margin-top: 2mm; }}
.seat-col {{ text-align: center; }}
.seat-col .sc-lbl {{ font-family: 'Archivo Black', sans-serif; font-size: 7.5pt; letter-spacing: 0.06em; color: #2B4049; margin-bottom: 1.5mm; }}
.seat-svg {{ width: 34mm; height: 34mm; display: block; margin: 0 auto 1.5mm; }}
.seat-col .sc-note {{ font-size: 6.8pt; color: #4A4A58; line-height: 1.28; }}

/* ================= PAGE 3: COMPONENT INVENTORY ================= */
.inv-group {{ margin-bottom: 4.2mm; }}
.inv-row {{
  display: grid; grid-template-columns: 6mm 9mm 1fr; gap: 2.5mm; align-items: center;
  padding: 1.6mm 0; border-bottom: 0.5pt solid rgba(43,64,73,0.16);
}}
.inv-row:last-child {{ border-bottom: none; }}
.inv-row img {{ width: 5.5mm; height: 5.5mm; object-fit: contain; }}
.inv-qty {{ font-family: 'Archivo Black', sans-serif; font-size: 8.5pt; color: #E2528F; }}
.inv-desc {{ font-size: 7.8pt; font-weight: 500; line-height: 1.28; }}

.cb-strip {{
  margin-top: 2.5mm; padding-top: 2.5mm; border-top: 1.4pt solid #1B6A7D;
  display: flex; justify-content: space-between; align-items: center; gap: 3mm;
}}
.cb-shapes {{ display: flex; gap: 2.2mm; font-size: 9pt; font-weight: 700; flex-shrink: 0; }}
.cb-dot {{ width: 5.2mm; height: 5.2mm; border-radius: 1mm; border: 1pt solid #1E1715; display: inline-flex; align-items: center; justify-content: center; font-size: 7pt; color: #FAF6EE; }}

/* ================= PAGE 4: ANNOTATED BOARD & 4 DISTRICTS ================= */
.board-plate {{ position: relative; border: 1.4pt solid #1E1715; border-radius: 1.8mm; overflow: hidden; background: #FAF6EE; margin-bottom: 5mm; }}
.board-plate img {{ width: 100%; display: block; }}
.pin {{
  position: absolute; width: 5.4mm; height: 5.4mm; border-radius: 999px;
  color: #FAF6EE; border: 1.2pt solid #1E1715;
  font-family: 'Archivo Black', sans-serif; font-size: 7.2pt;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 1.2pt 1.2pt 0 #1E1715;
}}
.zone-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 3.8mm 5mm; }}
.zone-item {{ border-top: 2.2pt solid var(--zc); padding-top: 1.8mm; }}
.zone-item .zt {{ font-family: 'Archivo Black', sans-serif; font-size: 8pt; letter-spacing: 0.03em; margin-bottom: 0.8mm; display: flex; align-items: center; gap: 1.8mm; }}
.zone-item p {{ font-size: 7.4pt; color: #363642; line-height: 1.35; }}

/* ================= PAGE 5: 6-STEP SETUP & CARD ANATOMY ================= */
.stp-row {{
  display: grid; grid-template-columns: 5.5mm 1fr; gap: 2.5mm; align-items: start;
  padding: 1.7mm 0; border-bottom: 0.5pt solid rgba(22,22,27,0.16);
  font-size: 7.6pt; line-height: 1.35;
}}
.stp-row:last-child {{ border-bottom: none; }}
.stp-dot {{
  width: 5.2mm; height: 5.2mm; border-radius: 999px; border: 1pt solid #1E1715;
  font-family: 'Archivo Black', sans-serif; font-size: 6.8pt;
  display: flex; align-items: center; justify-content: center; margin-top: 0.2mm;
}}

.card-anatomy {{ display: grid; grid-template-columns: 36mm 1fr; gap: 5.5mm; align-items: center; margin-top: 2mm; }}
.card-box {{ position: relative; width: 36mm; }}
.card-box img {{ width: 36mm; border-radius: 2mm; border: 1.2pt solid #1E1715; display: block; }}
.c-pin {{
  position: absolute; width: 4.6mm; height: 4.6mm; border-radius: 1mm;
  color: #FAF6EE; border: 1pt solid #1E1715;
  font-family: 'Archivo Black', sans-serif; font-size: 6.4pt;
  display: flex; align-items: center; justify-content: center;
}}
.c-call {{ display: grid; grid-template-columns: 4.8mm 1fr; gap: 2mm; margin-bottom: 2.2mm; font-size: 7.4pt; line-height: 1.34; }}
.c-call:last-child {{ margin-bottom: 0; }}
.c-tag {{
  width: 4.6mm; height: 4.6mm; border-radius: 1mm; border: 0.8pt solid #1E1715;
  font-family: 'Archivo Black', sans-serif; font-size: 6.4pt; color: #FAF6EE;
  display: flex; align-items: center; justify-content: center; margin-top: 0.2mm;
}}

/* ================= PAGE 6: ANATOMY OF A ROUND ================= */
.phase-flow {{ display: grid; grid-template-columns: 1fr 5mm 1fr 5mm 1fr; align-items: start; margin: 3.5mm 0 5.5mm; }}
.pf-col {{ border-top: 2.6pt solid var(--pc); padding-top: 2mm; }}
.pf-col .pk {{ font-family: 'Archivo Black', sans-serif; font-size: 8pt; color: var(--pc); margin-bottom: 0.8mm; }}
.pf-col .pd {{ font-size: 7.3pt; line-height: 1.32; color: #2A2A35; }}
.pf-arr {{ text-align: center; font-family: 'Archivo Black', sans-serif; font-size: 11pt; padding-top: 3mm; color: #1E1715; }}

.orient-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; margin-bottom: 5.5mm; }}
.orient-col {{ border-top: 1.2pt solid #1E1715; padding-top: 2.2mm; }}
.orient-lbl {{ display: inline-block; font-family: 'Archivo Black', sans-serif; font-size: 7.2pt; padding: 0.6mm 2.2mm; border-radius: 1mm; margin-bottom: 2.5mm; }}
.card-stage {{
  height: 35mm; background: #DFD1B8; border-radius: 1.8mm; border: 0.8pt solid rgba(22,22,27,0.2);
  display: flex; align-items: center; justify-content: center; margin-bottom: 2.5mm;
}}
.card-stage img.vert {{ height: 28mm; border-radius: 1.4mm; border: 1pt solid #1E1715; }}
.card-stage img.horiz {{ height: 28mm; transform: rotate(90deg); border-radius: 1.4mm; border: 1pt solid #1E1715; }}

.combo-row {{ display: grid; grid-template-columns: 38mm 1fr; gap: 4.5mm; align-items: center; border-top: 1.6pt solid #4E9AA8; padding-top: 3mm; }}
.combo-pair {{ display: flex; align-items: center; justify-content: center; gap: 2mm; }}
.combo-pair img {{ height: 23mm; border-radius: 1.2mm; border: 1pt solid #1E1715; }}

/* ================= PAGE 7: GOLDEN RULES & STRICT SILENCE ================= */
.gold-rule {{ margin-bottom: 4.5mm; }}
.gold-rule .gr-h {{ font-family: 'Archivo Black', sans-serif; font-size: 7.6pt; color: #1B6A7D; margin-bottom: 1mm; text-transform: uppercase; }}
.gold-rule p {{ font-size: 7.5pt; line-height: 1.38; color: #363642; }}

.silence-hero {{
  background: #2B4049; color: #EFE7D8; padding: 4.5mm 5mm; border-radius: 1.8mm; margin-bottom: 5mm;
  border-left: 4pt solid #E2528F;
}}
.silence-hero .sh-k {{ font-family: 'Archivo Black', sans-serif; font-size: 7pt; letter-spacing: 0.14em; color: #E9A63B; margin-bottom: 1.2mm; }}
.silence-hero .sh-t {{ font-family: 'Archivo Black', sans-serif; font-size: 11.5pt; line-height: 1.15; color: #FAF6EE; margin-bottom: 2mm; }}
.silence-hero p {{ font-size: 7.8pt; line-height: 1.42; color: #EFE7D8; }}

.af-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4.5mm; }}
.af-col {{ border-top: 2.4pt solid var(--ac); padding-top: 2mm; }}
.af-h {{ font-family: 'Archivo Black', sans-serif; font-size: 7.8pt; color: var(--ac); margin-bottom: 2mm; letter-spacing: 0.05em; }}
.af-list {{ list-style: none; font-size: 7.4pt; line-height: 1.38; }}
.af-list li {{ padding: 1.4mm 0; border-bottom: 0.5pt solid rgba(43,64,73,0.16); }}
.af-list li:last-child {{ border-bottom: none; }}

/* ================= PAGE 8: ACTIONS (MOVE & EMPIRE) ================= */
.solo-strip {{
  display: grid; grid-template-columns: 12mm 1fr; gap: 3.5mm; align-items: center;
  background: #FAF0D8; border-left: 3.8pt solid #E9A63B; border-top: 0.8pt solid #2B4049; border-bottom: 0.8pt solid #2B4049;
  padding: 3mm 3.5mm; margin-bottom: 4.5mm;
}}
.solo-strip img {{ width: 11.5mm; height: 11.5mm; object-fit: contain; }}

.act-row {{
  display: grid; grid-template-columns: 10.5mm 1fr; gap: 3mm; align-items: start;
  padding: 2.5mm 0; border-bottom: 0.6pt solid rgba(43,64,73,0.2);
}}
.act-row:last-child {{ border-bottom: none; }}
.act-ic {{ width: 9.5mm; height: 9.5mm; object-fit: contain; margin-top: 0.5mm; }}
.act-top {{ display: flex; align-items: center; gap: 2mm; margin-bottom: 0.8mm; }}
.act-t {{ font-family: 'Archivo Black', sans-serif; font-size: 8.6pt; }}
.tag-pill {{ font-size: 5.8pt; font-weight: 700; letter-spacing: 0.08em; padding: 0.4mm 1.8mm; border-radius: 0.8mm; }}
.tag-team {{ font-size: 5.8pt; font-weight: 700; letter-spacing: 0.08em; color: #1B6A7D; border: 0.8pt solid #1B6A7D; padding: 0.3mm 1.4mm; border-radius: 0.8mm; }}
.act-body p {{ font-size: 7.6pt; line-height: 1.36; color: #32323E; }}

.wh-band {{
  margin-top: 3.5mm; border-top: 1.6pt solid #1B6A7D; padding-top: 2.8mm;
  display: grid; grid-template-columns: 1fr 30mm; gap: 3.5mm; align-items: center;
}}
.wh-slots {{ display: flex; gap: 2mm; justify-content: flex-end; }}
.wh-slot {{ width: 8.5mm; height: 8.5mm; border-radius: 999px; background: #FAF6EE; border: 1.2pt solid #2B4049; display: flex; align-items: center; justify-content: center; }}
.wh-slot img {{ width: 5.8mm; height: 5.8mm; object-fit: contain; }}

/* ================= PAGE 9: HEISTS & CASINOS ================= */
.dual-venue {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4.5mm; margin-bottom: 4.5mm; }}
.dv-col {{ border-top: 2.8pt solid var(--vc); padding-top: 2mm; }}
.dv-head {{ display: flex; align-items: center; gap: 2.2mm; margin-bottom: 1.2mm; }}
.dv-head img {{ width: 7.5mm; height: 7.5mm; object-fit: contain; }}
.dv-head b {{ font-family: 'Archivo Black', sans-serif; font-size: 8.4pt; color: var(--vc); }}
.dv-col p {{ font-size: 7.5pt; line-height: 1.38; color: #32323E; }}

.tile-study {{ display: grid; grid-template-columns: 40mm 1fr; gap: 5mm; align-items: start; margin-bottom: 4.5mm; }}
.tile-study img {{ width: 40mm; border-radius: 2mm; border: 1.3pt solid #2B4049; display: block; }}
.rule-pt {{ padding: 2mm 0; border-bottom: 0.5pt solid rgba(43,64,73,0.18); font-size: 7.6pt; line-height: 1.38; }}
.rule-pt:last-child {{ border-bottom: none; }}
.rule-pt b {{ color: #1E1715; }}

.tier-table {{ width: 100%; border-collapse: collapse; margin-top: 1.5mm; }}
.tier-table th {{ text-align: left; font-family: 'Archivo Black', sans-serif; font-size: 6.6pt; letter-spacing: 0.08em; text-transform: uppercase; border-bottom: 1.5pt solid #2B4049; color: #2B4049; padding: 1.5mm 1.5mm; }}
.tier-table td {{ font-size: 7.4pt; padding: 1.6mm 1.5mm; border-bottom: 0.5pt solid rgba(43,64,73,0.18); }}

/* ================= PAGE 10: SYMBOLS & EVENTS ================= */
.thresh-line {{
  display: flex; justify-content: space-between; align-items: center;
  border-bottom: 1.4pt solid #E2528F; padding-bottom: 2mm; margin-bottom: 2mm;
  font-size: 7.4pt; font-weight: 700; color: #2B4049;
}}
.th-badges span {{ background: #2B4049; color: #E9A63B; font-family: 'Archivo Black', sans-serif; font-size: 7pt; padding: 0.6mm 2mm; border-radius: 1mm; margin-left: 1.5mm; }}

.sym-tr {{
  display: grid; grid-template-columns: 7.5mm 23mm 1fr; gap: 2.5mm; align-items: center;
  padding: 1.5mm 0; border-bottom: 0.5pt solid rgba(43,64,73,0.18);
}}
.sym-dot {{ width: 7mm; height: 7mm; border-radius: 999px; background: #FAF6EE; border: 1.2pt solid #2B4049; box-shadow: 1.2pt 1.2pt 0 var(--sc); display: flex; align-items: center; justify-content: center; }}
.sym-dot img {{ width: 4.8mm; height: 4.8mm; object-fit: contain; }}
.sym-nm {{ font-family: 'Archivo Black', sans-serif; font-size: 7.2pt; text-transform: uppercase; }}
.sym-ef {{ font-size: 7.1pt; line-height: 1.3; color: #363642; }}

.eor-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm; margin: 2.5mm 0 4mm; }}
.eor-col {{ border-top: 2pt solid #1B6A7D; padding-top: 1.2mm; font-size: 6.8pt; line-height: 1.28; }}
.eor-col b {{ display: block; font-family: 'Archivo Black', sans-serif; font-size: 7pt; color: #1B6A7D; margin-bottom: 0.4mm; }}

.evt-gallery {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 2.5mm 3mm; }}
.evt-frame {{ height: 15.5mm; background: #FAF6EE; border: 0.9pt solid #2B4049; border-radius: 1.2mm; display: flex; align-items: center; justify-content: center; overflow: hidden; margin-bottom: 1mm; }}
.evt-frame img {{ width: 100%; height: 100%; object-fit: contain; padding: 0.5mm; }}
.evt-t {{ font-family: 'Archivo Black', sans-serif; font-size: 6.3pt; color: #E2528F; text-transform: uppercase; line-height: 1.15; }}
.evt-d {{ font-size: 6.3pt; color: #3E3E4C; line-height: 1.22; margin-top: 0.3mm; }}

/* ================= PAGE 11: ELECTIONS & VICTORY ================= */
.bid-steps {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 3.5mm; margin: 3mm 0 4.5mm; }}
.bid-step {{ border-top: 2.2pt solid #1B6A7D; padding-top: 1.5mm; font-size: 7.2pt; line-height: 1.34; }}
.bid-step .bs-h {{ display: block; font-family: 'Archivo Black', sans-serif; font-size: 7.4pt; color: #1B6A7D; margin-bottom: 0.6mm; }}

.roles-trio {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 3.5mm; margin-bottom: 5mm; }}
.role-col {{ border-top: 2.8pt solid var(--rc); padding-top: 2mm; }}
.role-art {{ height: 34mm; background: #F2EAD9; border: 1.1pt solid #2B4049; border-radius: 1.4mm; overflow: hidden; margin-bottom: 2mm; }}
.role-art img {{ width: 100%; height: 100%; object-fit: cover; object-position: bottom; display: block; }}
.role-t {{ font-family: 'Archivo Black', sans-serif; font-size: 7.4pt; color: var(--rc); margin-bottom: 0.8mm; }}
.role-d {{ font-size: 6.9pt; color: #363642; line-height: 1.32; }}

.win-block {{
  background: #E9A63B; border-top: 2.4pt solid #2B4049; border-bottom: 2.4pt solid #E2528F;
  padding: 3.8mm 4.5mm;
}}
.win-block .wb-h {{ font-family: 'Archivo Black', sans-serif; font-size: 9.2pt; letter-spacing: 0.04em; color: #1E1715; margin-bottom: 1.6mm; }}
.win-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; font-size: 7.5pt; line-height: 1.38; }}

/* ================= PAGE 12: BACK COVER QUICK REFERENCE ================= */
.qr-table {{ width: 100%; border-collapse: collapse; margin-bottom: 4.5mm; }}
.qr-table th {{ text-align: left; font-family: 'Archivo Black', sans-serif; font-size: 6.4pt; letter-spacing: 0.08em; text-transform: uppercase; border-bottom: 1.6pt solid #2B4049; color: #2B4049; padding: 1.5mm 1.5mm; }}
.qr-table td {{ padding: 1.7mm 1.5mm; border-bottom: 0.5pt solid rgba(43,64,73,0.2); font-size: 7.2pt; vertical-align: middle; }}
.qr-ic {{ width: 5.5mm; height: 5.5mm; object-fit: contain; display: block; }}
.sc-pill {{ display: inline-block; font-size: 5.8pt; font-weight: 700; text-transform: uppercase; padding: 0.3mm 1.5mm; border-radius: 0.8mm; }}
.sc-pill.solo {{ background: #E9A63B; color: #1E1715; }}
.sc-pill.team {{ background: #1B6A7D; color: #FAF6EE; }}

.qr-syms {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 2.5mm; margin-bottom: 4.5mm; }}
.qr-sym {{ border-top: 2.2pt solid var(--sc); padding-top: 1.8mm; text-align: center; }}
.qr-sym img {{ width: 6.5mm; height: 6.5mm; object-fit: contain; display: block; margin: 0 auto 1mm; }}
.qr-sym b {{ font-family: 'Archivo Black', sans-serif; font-size: 6pt; display: block; }}
.qr-sym span {{ font-size: 6pt; color: #4A4A58; display: block; line-height: 1.2; margin-top: 0.4mm; }}

.colophon {{ margin-top: auto; display: flex; align-items: center; justify-content: space-between; border-top: 1.8pt solid #2B4049; padding-top: 3mm; }}
.colophon img {{ height: 11.5mm; width: auto; }}
.colophon-txt {{ text-align: right; font-size: 6.8pt; color: #4A4A58; font-weight: 700; line-height: 1.38; }}
</style>
</head>
<body>

<!-- ==================== P1: FRONT COVER ==================== -->
<section class="page cover">
  <div class="cov-top">
    <img src="{logo}" class="logo"/>
    <div class="cov-kicker">{"OFFICIAL RULEBOOK" if en else "LIVRET DE RÈGLES"}</div>
  </div>
  <div class="cov-art">
    <img src="{cover_art}"/>
  </div>
  <div class="cov-foot">
    <div class="cov-meta">{"4–6 PLAYERS · 45 MIN · 12+" if en else "4–6 JOUEURS · 45 MIN · 12 ANS+"}</div>
    <div class="cov-auth">
      {"Jean-Baptiste Grossetti & Gabriel Fernandez" if en else "Jean-Baptiste Grossetti & Gabriel Fernandez"}<br/>
      {"Luis Barragán Modernist Edition" if en else "Édition Moderniste Barragán"}
    </div>
  </div>
</section>

<!-- ==================== P2 (SPREAD 1 · L): 01 PREMISE, GOAL & SEATING ==================== -->
<section class="page verso" style="--ch:#E2528F">
  <div class="ed-head">
    <div class="ed-head-l"><span class="ch-num">01</span><span class="ch-title">{"The Premise & Goal" if en else "Principe & But du jeu"}</span></div>
    <span class="ch-kicker">{"Overview" if en else "Présentation"}</span>
  </div>

  <p class="lead-copy">
    {"<b>Program in silence. Conquer the city together.</b> In Cartel City, rival syndicates compete across an 10×7 metropolis to build warehouses, smuggle contraband, rob fortified banks, take over neon casinos, and buy City Hall." if en else "<b>Agissez en silence. Prenez la ville ensemble.</b> Dans Cartel City, des gangs rivaux s'affrontent sur un plateau 10×7 pour bâtir des entrepôts, écouler leur marchandise, braquer des banques, contrôler les casinos et acheter l'Hôtel de Ville."}
  </p>

  <div class="goal-strip">
    <div class="g-h">{"HOW YOUR SYNDICATE WINS" if en else "COMMENT VOTRE GANG L'EMPORTE"}</div>
    <p style="font-size:8pt;line-height:1.4;">
      {"Every player holds <b>two secret objectives</b> (1 Pile A + 1 Pile B). The moment you complete an objective, it is <b>permanently DONE — remove it!</b> Once you finish both, you may silently peek at your partner's. First syndicate where <b>every member removes both objectives</b> wins immediately!" if en else "Chaque joueur reçoit <b>deux objectifs secrets</b> (1 Pile A + 1 Pile B). Dès que vous validez un objectif, il est <b>acquis — défaussez-le !</b> Une fois vos deux objectifs accomplis, vous pouvez consulter en silence ceux de votre partenaire. Le premier gang dont <b>tous les membres ont validé leurs deux objectifs</b> remporte aussitôt la partie !"}
    </p>
  </div>

  <div class="micro-head">{"Opposite Seating — Never Sit Next to Your Partner" if en else "Placement face à face — Jamais à côté de votre allié"}</div>
  <p class="muted" style="margin-bottom:3mm;">
    {"Form teams using Syndicate Team cards and seat yourselves so teammates face each other across the table. This keeps turn order interleaved and prevents table-talk." if en else "Formez les gangs à l'aide des cartes Gang et installez-vous face à face autour de la table. L'ordre de jeu reste ainsi alterné et évite toute connivence."}
  </p>

  <div class="seat-trio">
    <div class="seat-col">
      <div class="sc-lbl">{"4 PLAYERS" if en else "4 JOUEURS"}</div>
      {seating_svg(4)}
      <div class="sc-note">{"2 teams of 2. Event Symbols trigger at <b>3</b>." if en else "2 gangs de 2. Seuil des Symboles : <b>3</b>."}</div>
    </div>
    <div class="seat-col">
      <div class="sc-lbl">{"5 PLAYERS" if en else "5 JOUEURS"}</div>
      {seating_svg(5)}
      <div class="sc-note">{"3 vs 2 (duo starts 3 pawns & 2 Corr). Symbols: <b>4</b>." if en else "3 contre 2 (duo : 3 pions & 2 Corr.). Seuil : <b>4</b>."}</div>
    </div>
    <div class="seat-col">
      <div class="sc-lbl">{"6 PLAYERS" if en else "6 JOUEURS"}</div>
      {seating_svg(6)}
      <div class="sc-note">{"3 teams of 2. Event Symbols trigger at <b>4</b>." if en else "3 gangs de 2. Seuil des Symboles : <b>4</b>."}</div>
    </div>
  </div>

  <div class="ed-foot">
    <span class="folio">2</span>
    <span>{"01 · Premise & Seating" if en else "01 · Principe & Placement"}</span>
  </div>
</section>

<!-- ==================== P3 (SPREAD 1 · R): 01 BOX CONTENTS ==================== -->
<section class="page recto" style="--ch:#E2528F">
  <div class="ed-head">
    <div class="ed-head-l"><span class="ch-num">01</span><span class="ch-title">{"Box Contents" if en else "Contenu de la boîte"}</span></div>
    <span class="ch-kicker">{"Components" if en else "Matériel"}</span>
  </div>

  {comp_sections_html}

  <div class="cb-strip">
    <div style="font-size:7.2pt;line-height:1.34;">
      <b style="font-family:'Archivo Black',sans-serif;font-size:7.3pt;display:block;margin-bottom:0.5mm;">{"COLOR-BLIND GEOMETRIC SYSTEM" if en else "REPÈRES ACCESSIBLES (DALTONISME)"}</b>
      {"Each of the 6 player colors carries its own geometric emblem across all Buildings, Gangster Pawns, and Track Markers." if en else "Chacune des 6 couleurs est associée à un symbole géométrique unique, repris sur tous ses Bâtiments, Pions et Marqueurs."}
    </div>
    <div class="cb-shapes">
      <span class="cb-dot" style="background:#8E1E29">●</span>
      <span class="cb-dot" style="background:#1B6A7D">■</span>
      <span class="cb-dot" style="background:#4E9AA8">▲</span>
      <span class="cb-dot" style="background:#E9A63B;color:#1E1715">◆</span>
      <span class="cb-dot" style="background:#E2528F">★</span>
      <span class="cb-dot" style="background:#2B4049">✚</span>
    </div>
  </div>

  <div class="ed-foot">
    <span>{"01 · Box Contents" if en else "01 · Matériel"}</span>
    <span class="folio">3</span>
  </div>
</section>

<!-- ==================== P4 (SPREAD 2 · L): 02 SETUP — THE CITY BOARD ==================== -->
<section class="page verso" style="--ch:#1B6A7D">
  <div class="ed-head">
    <div class="ed-head-l"><span class="ch-num">02</span><span class="ch-title">{"The City Board" if en else "Le Plateau Ville"}</span></div>
    <span class="ch-kicker">{"Setup · Spread Left" if en else "Mise en place · Gauche"}</span>
  </div>

  <p class="muted" style="margin-bottom:3mm;">
    {"Follow the numbered pins <b>1–6</b> with the setup checklist on the facing page. Every color on the board matches a resource or action." if en else "Suivez les repères numérotés <b>1 à 6</b> avec la mise en place en page de droite. Chaque couleur du plateau renvoie à une ressource ou à une action."}
  </p>

  <div class="board-plate">
    <img src="{board_img}"/>
    <span class="pin" style="top:3.5%;left:45%;background:#E2528F;">2</span>
    <span class="pin" style="top:29%;left:28%;background:#8E1E29;">1</span>
    <span class="pin" style="top:46%;left:47%;background:#E2528F;">1</span>
    <span class="pin" style="top:18%;left:8%;background:#E9A63B;color:#1E1715;">6</span>
    <span class="pin" style="top:20%;left:20%;background:#1B6A7D;">3</span>
  </div>

  <div class="micro-head">{"Reading the 4 City Zones in 3 Seconds" if en else "Lire les 4 quartiers en 3 secondes"}</div>
  <div class="zone-grid">
    <div class="zone-item" style="--zc:#E9A63B">
      <div class="zt">{"HACIENDAS (3 DRY-LAND CORNERS)" if en else "HACIENDAS (3 COINS TERRESTRES)"}</div>
      <p>{"The boss estates (NW, NE, SW). Send pawns here to <b>Sell</b> stored contraband for track points or <b>Kidnap</b> hostages for Corruption." if en else "Les villas des parrains (NO, NE, SO). Envoyez-y vos pions pour <b>Vendre</b> votre marchandise ou <b>Enlever</b> des otages (+Corruption)."}</p>
    </div>
    <div class="zone-item" style="--zc:#8E1E29">
      <div class="zt">{"BANKS (OXBLOOD RING)" if en else "BANQUES (ANNEAU BORDEAUX)"}</div>
      <p>{"Guarded vaults framing downtown. Paid with the <b>Oxblood Weapons Track</b> (top rail) during a Bank Heist." if en else "Coffres fortifiés autour du centre-ville. Leur braquage se paie via la <b>piste Armes Bordeaux</b> (en haut)."}</p>
    </div>
    <div class="zone-item" style="--zc:#E2528F">
      <div class="zt">{"PLAZA CENTRAL (CASINOS)" if en else "PLAZA CENTRAL (CASINOS)"}</div>
      <p>{"The glittering 2×2 downtown core. Paid with the <b>Bougainvillea Drugs Track</b> (bottom rail) during a Casino Takeover." if en else "Le cœur 2×2 de la ville. Leur contrôle se paie via la <b>piste Drogue Bougainvillier</b> (en bas)."}</p>
    </div>
    <div class="zone-item" style="--zc:#1B6A7D">
      <div class="zt">{"OPEN LOTS (56 PARCELS)" if en else "TERRAINS LIBRES (56 CASES)"}</div>
      <p>{"Spacious buildable city blocks. Construct your syndicate's <b>Warehouses</b>, <b>Drug Labs</b>, and <b>Arms Factories</b> here (SE sea bay is scenic)." if en else "Parcelles constructibles pour bâtir les <b>Entrepôts</b>, <b>Labos de Drogue</b> et <b>Usines d'Armes</b> de votre gang (la baie SE est maritime)."}</p>
    </div>
  </div>

  <div class="ed-foot">
    <span class="folio">4</span>
    <span>{"02 · Setup: Board Map" if en else "02 · Mise en place : Plateau"}</span>
  </div>
</section>

<!-- ==================== P5 (SPREAD 2 · R): 02 SETUP CHECKLIST & CARD ANATOMY ==================== -->
<section class="page recto" style="--ch:#1B6A7D">
  <div class="ed-head">
    <div class="ed-head-l"><span class="ch-num">02</span><span class="ch-title">{"Setup & Card Anatomy" if en else "Mise en place & Carte"}</span></div>
    <span class="ch-kicker">{"Ready in 3 Minutes" if en else "Prêt en 3 minutes"}</span>
  </div>

  <div class="micro-head">{"6-Step Table Setup (Matches Pins on Page 4)" if en else "Mise en place en 6 étapes (Repères page 4)"}</div>
  <div style="margin-bottom:5mm;">
    {setup_html}
  </div>

  <div class="micro-head" style="--ch:#E2528F">{"Anatomy of an Action Card" if en else "Anatomie d'une carte Action"}</div>
  <div class="card-anatomy">
    <div class="card-box">
      <img src="{act_sample}"/>
      <span class="c-pin" style="top:3%;left:-2.3mm;background:#E9A63B;color:#1E1715;">1</span>
      <span class="c-pin" style="top:3%;right:-2.3mm;background:#2B4049;">2</span>
      <span class="c-pin" style="top:42%;right:-2.3mm;background:#1B6A7D;">3</span>
      <span class="c-pin" style="bottom:14%;right:-2.3mm;background:#E2528F;">4</span>
    </div>
    <div>
      <div class="c-call"><span class="c-tag" style="background:#E9A63B;color:#1E1715;">1</span><div><b>{"Fanned-Hand Index:" if en else "Index en éventail :"}</b> {"Top-left icons summarize both Actions + Event Symbol so you can read all 6 cards fanned in one hand." if en else "Regroupe les 2 actions et le Symbole en haut à gauche pour lire vos 6 cartes d'un seul coup d'œil."}</div></div>
      <div class="c-call"><span class="c-tag" style="background:#2B4049;">2</span><div><b>{"One Card Per Turn:" if en else "Une carte par tour :"}</b> {"On your turn, play 1 Action card face-up and resolve it immediately — we do 2 full table passes per round." if en else "À votre tour, posez 1 carte Action face visible et appliquez-la aussitôt. Une manche compte 2 tours de table."}</div></div>
      <div class="c-call"><span class="c-tag" style="background:#1B6A7D;">3</span><div><b>{"Choose 1 of 2 Actions:" if en else "1 Action au choix :"}</b> {"Resolve ONE action per card. Only Move is Solo — all other 6 actions benefit your whole team!" if en else "Appliquez UNE des 2 actions de la carte. Seul Déplacement est individuel ; les 6 autres profitent à tout le gang !"}</div></div>
      <div class="c-call"><span class="c-tag" style="background:#E2528F;">4</span><div><b>{"Event Symbol:" if en else "Symbole d'Événement :"}</b> {"Counts toward the table trigger threshold immediately the moment the card is played face-up." if en else "Compte immédiatement dans le total de la table dès que la carte est posée face visible."}</div></div>
    </div>
  </div>

  <div class="ed-foot">
    <span>{"02 · Setup & Action Card" if en else "02 · Mise en place & Carte"}</span>
    <span class="folio">5</span>
  </div>
</section>

<!-- ==================== P6 (SPREAD 3 · L): 03 ANATOMY OF A ROUND ==================== -->
<section class="page verso" style="--ch:#E2528F">
  <div class="ed-head">
    <div class="ed-head-l"><span class="ch-num">03</span><span class="ch-title">{"Anatomy of a Round" if en else "Déroulement d'une manche"}</span></div>
    <span class="ch-kicker">{"1 Card · 2 Table Passes" if en else "1 carte · 2 tours de table"}</span>
  </div>

  <p class="lead-copy">
    {"Each round consists of <b>two full clockwise passes around the table</b> starting from the Pizza Boss. On your turn, you play <b>1 Action card</b> and resolve it immediately, then pass clockwise — after both table passes, flip 1 City Event!" if en else "Chaque manche se joue en <b>deux tours de table complets en sens horaire</b> à partir du Roi Pizza. À votre tour, jouez <b>1 seule carte Action</b> et appliquez son effet aussitôt. À l'issue des deux tours, révélez 1 Événement !"}
  </p>

  <div class="phase-flow">
    <div class="pf-col" style="--pc:#E2528F">
      <div class="pk">{"1. TABLE PASS 1/2" if en else "1. 1ER TOUR DE TABLE"}</div>
      <div class="pd">{"Clockwise from the Pizza Boss, each player plays <b>1 card</b>, checks its Event Symbol, and resolves 1 action." if en else "En sens horaire depuis le Roi Pizza, chacun pose <b>1 carte</b>, vérifie son Symbole et résout 1 action."}</div>
    </div>
    <div class="pf-arr">→</div>
    <div class="pf-col" style="--pc:#1B6A7D">
      <div class="pk">{"2. TABLE PASS 2/2" if en else "2. 2E TOUR DE TABLE"}</div>
      <div class="pd">{"Go around the table a <b>2nd time</b>: each player plays 1 more card, checks its Symbol, and resolves 1 action." if en else "Second tour de table : chacun pose <b>1 nouvelle carte</b>, vérifie son Symbole et résout 1 action."}</div>
    </div>
    <div class="pf-arr">→</div>
    <div class="pf-col" style="--pc:#E9A63B">
      <div class="pk" style="color:#B97414">{"3. END OF ROUND" if en else "3. FIN DE MANCHE"}</div>
      <div class="pd">{"After both table passes (2 cards each): discard played cards, draw 2 each, refill venues & flip 1 City Event." if en else "Après les 2 tours (2 cartes chacun) : défausse, pioche 2 cartes, recharge des lieux vides et 1 Événement."}</div>
    </div>
  </div>

  <div class="micro-head">{"Two Clockwise Table Passes Before Events" if en else "Deux tours de table complets avant l'Événement"}</div>
  <div class="orient-grid">
    <div class="orient-col">
      <span class="orient-lbl" style="background:#E2528F;color:#FAF6EE;">{"PASS 1 · 1 CARD EACH" if en else "TOUR 1 · 1 CARTE CHACUN"}</span>
      <div class="card-stage"><img src="{act_sample}" class="vert"/></div>
      <p style="font-size:7.6pt;line-height:1.38;">{"On your turn in Pass 1, place <b>1 Action card</b> face-up. Its Event Symbol counts immediately; pick <b>1 of its 2 actions</b>, resolve it, and pass clockwise." if en else "À votre tour, posez <b>1 carte Action</b> face visible. Son Symbole compte aussitôt ; choisissez <b>1 de ses 2 actions</b>, appliquez-la, puis la main passe à gauche."}</p>
    </div>
    <div class="orient-col">
      <span class="orient-lbl" style="background:#1B6A7D;color:#FAF6EE;">{"PASS 2 · 1 CARD EACH" if en else "TOUR 2 · 1 CARTE CHACUN"}</span>
      <div class="card-stage"><img src="{act_sample2}" class="vert"/></div>
      <p style="font-size:7.6pt;line-height:1.38;">{"Once everyone has played 1 card, begin Pass 2 from the Pizza Boss: each player plays <b>1 more card</b> before End-of-Round Events trigger." if en else "Dès que chacun a joué sa première carte, le Roi Pizza lance le 2e tour : chacun rejoue <b>1 carte</b> avant de passer à la Fin de manche."}</p>
    </div>
  </div>

  <div class="combo-row">
    <div class="combo-pair">
      <img src="{act_sample}"/>
      <span style="font-family:'Archivo Black';font-size:11pt;color:#4E9AA8;">→</span>
      <img src="{act_sample2}"/>
    </div>
    <div>
      <div style="font-family:'Archivo Black',sans-serif;font-size:8pt;color:#4E9AA8;margin-bottom:1mm;">{"READ THE TABLE & TAG-TEAM YOUR PARTNER!" if en else "LISEZ LE JEU & JOUEZ EN RELAIS !"}</div>
      <p style="font-size:7.6pt;line-height:1.38;">{"Because players alternate 1 card at a time across 2 passes, every move creates live tension — set up a <b>Move</b> into a Bank on Pass 1 so your teammate can strike with <b>Bank Heist</b> before rivals react, or pivot on Pass 2!" if en else "Jouer une carte à la fois sur deux tours crée une tension permanente : préparez un <b>Déplacement</b> vers une Banque au Tour 1 pour que votre allié enchaîne un <b>Braquage</b> avant la riposte adverse, ou ajustez votre plan au Tour 2 !"}</p>
    </div>
  </div>

  <div class="ed-foot">
    <span class="folio">6</span>
    <span>{"03 · Anatomy of a Round" if en else "03 · Déroulement d'une manche"}</span>
  </div>
</section>

<!-- ==================== P7 (SPREAD 3 · R): 03 GOLDEN RULES & STRICT SILENCE ==================== -->
<section class="page recto" style="--ch:#1B6A7D">
  <div class="ed-head">
    <div class="ed-head-l"><span class="ch-num">03</span><span class="ch-title">{"Table Rules & Silence" if en else "Règles de table & Silence"}</span></div>
    <span class="ch-kicker">{"Table Etiquette" if en else "Discipline"}</span>
  </div>

  <div class="g6" style="margin-bottom:5mm;">
    <div class="s2">
      <div class="micro-head">{"Golden Rules" if en else "Règles d'or"}</div>
      <div class="gold-rule">
        <div class="gr-h">{"Solo vs Team" if en else "Solo vs Gang"}</div>
        <p>{"Only <b>Move</b> affects just you. Every other action triggers for <b>every teammate</b> simultaneously!" if en else "Seul <b>Déplacement</b> ne concerne que vous. Les 6 autres actions s'activent simultanément pour <b>tout votre gang</b> !"}</p>
      </div>
      <div class="gold-rule">
        <div class="gr-h">{"No Range Limit" if en else "Portée illimitée"}</div>
        <p>{"Whenever you Move pawns, place them on <b>any tiles</b> on the 10×7 board — no adjacency limit." if en else "Lorsque vous déplacez vos pions, placez-les sur <b>n'importe quelles cases</b> du plateau 10×7, sans limite de distance."}</p>
      </div>
      <div class="gold-rule" style="margin-bottom:0;">
        <div class="gr-h">{"Pizza Boss" if en else "Roi Pizza"}</div>
        <p>{"The Pizza Boss always starts both clockwise table passes each round (1 card per turn; the token passes left at End of Round)." if en else "Le Roi Pizza entame toujours les 2 tours de table de la manche (1 carte par tour). Le jeton passe à gauche en Fin de manche."}</p>
      </div>
    </div>

    <div class="s4">
      <div class="silence-hero">
        <div class="sh-k">{"THE HEART OF CARTEL CITY" if en else "LE CŒUR DE CARTEL CITY"}</div>
        <div class="sh-t">{"THE STRICT SILENCE RULE" if en else "LA RÈGLE DU SILENCE STRICT"}</div>
        <p>
          {"Cartel City is a game of telepathic teamwork under pressure. You may laugh, taunt rivals, and point at threats on the board — but you may <b>NEVER communicate anything about your hand, planned actions, or hidden objectives</b>." if en else "Cartel City repose sur une complicité tacite sous pression. Vous pouvez chambrer, bluffer et commenter le plateau — mais il est <b>strictement interdit d'évoquer vos cartes en main, vos intentions ou vos objectifs secrets</b>."}
        </p>
      </div>

      <div class="af-grid">
        <div class="af-col" style="--ac:#1B6A7D">
          <div class="af-h">{"✓ ALLOWED" if en else "✓ AUTORISÉ"}</div>
          <ul class="af-list">
            <li>{"Public banter & bluffing about the board state." if en else "Bluffer et commenter librement la situation publique du plateau."}</li>
            <li>{"Pointing out how close rivals are to a Heist or Track 10." if en else "Attirer l'attention sur un gang rival proche d'un Braquage ou du niveau 10."}</li>
            <li>{"Coordinating how to split costs <i>after</i> a Heist is declared." if en else "Répartir les coûts entre alliés <i>une fois</i> un Braquage ou Casino déclaré."}</li>
          </ul>
        </div>
        <div class="af-col" style="--ac:#E2528F">
          <div class="af-h">{"✕ FORBIDDEN" if en else "✕ INTERDIT"}</div>
          <ul class="af-list">
            <li>{"Naming or hinting at cards in your hand." if en else "Nommer, décrire ou sous-entendre les cartes de votre main."}</li>
            <li>{"Telling your partner which action or card order to play." if en else "Suggérer à votre coéquipier quelle action jouer ou dans quel ordre."}</li>
            <li>{"Asking anyone to trigger a specific Event Symbol." if en else "Demander à quiconque de déclencher un Symbole d'Événement précis."}</li>
          </ul>
        </div>
      </div>
    </div>
  </div>

  <div class="ed-foot">
    <span>{"03 · Golden Rules & Silence" if en else "03 · Règles d'or & Silence"}</span>
    <span class="folio">7</span>
  </div>
</section>

<!-- ==================== P8 (SPREAD 4 · L): 04 THE 7 ACTIONS (MOVE & EMPIRE) ==================== -->
<section class="page verso" style="--ch:#8E1E29">
  <div class="ed-head">
    <div class="ed-head-l"><span class="ch-num">04</span><span class="ch-title">{"The 7 Actions" if en else "Les 7 Actions"}</span></div>
    <span class="ch-kicker">{"Movement & Empire (1–5)" if en else "Mouvement & Empire (1–5)"}</span>
  </div>

  <div class="solo-strip">
    <img src="{ic['action_move']}"/>
    <div>
      <div style="display:flex;align-items:center;gap:2mm;margin-bottom:0.8mm;">
        <span class="act-t">{"1. MOVE" if en else "1. DÉPLACEMENT"}</span>
        <span class="tag-pill" style="background:#2B4049;color:#E9A63B;">{"SOLO · ACTIVE PLAYER ONLY" if en else "SOLO · JOUEUR ACTIF SEUL"}</span>
      </div>
      <p style="font-size:7.6pt;line-height:1.36;">
        {"Reposition <b>ALL</b> of your own Gangster pawns to any tiles on the 10×7 city board (unlimited range). Your teammates do <b>NOT</b> move." if en else "Déplacez <b>TOUS</b> vos propres pions malfrats sur les cases de votre choix (portée illimitée). Les pions de vos coéquipiers ne bougent <b>PAS</b>."}
      </p>
    </div>
  </div>

  <div class="micro-head" style="--ch:#1B6A7D">{"Team-Shared Empire Actions — Your Entire Syndicate Resolves!" if en else "Actions d'Empire collectives — Tout votre gang agit !"}</div>
  <div>
    {empire_html}
  </div>

  <div class="wh-band">
    <div>
      <div style="font-family:'Archivo Black',sans-serif;font-size:7.6pt;color:#1B6A7D;margin-bottom:0.8mm;">{"WAREHOUSE CAPACITY (MAX 3 TOKENS EACH)" if en else "CAPACITÉ DES ENTREPÔTS (3 JETONS MAX CHACUN)"}</div>
      <p style="font-size:7.3pt;line-height:1.35;color:#363642;">
        {"Every Warehouse you own holds up to <b>3 tokens</b> (any mix of Drugs, Weapons, and Hostages). If all your Warehouses are full, you still gain track points or Corruption — surplus tokens are simply discarded." if en else "Chaque Entrepôt peut contenir jusqu'à <b>3 jetons</b> (Drogue, Armes ou Otages, librement panachés). S'ils sont tous pleins, vous gagnez malgré tout les points de piste ou la Corruption ; les jetons excédentaires sont perdus."}
      </p>
    </div>
    <div class="wh-slots">
      <div class="wh-slot"><img src="{ic['tok_drug']}"/></div>
      <div class="wh-slot"><img src="{ic['tok_weapon']}"/></div>
      <div class="wh-slot"><img src="{ic['tok_hostage']}"/></div>
    </div>
  </div>

  <div class="ed-foot">
    <span class="folio">8</span>
    <span>{"04 · Actions 1–5 & Warehouses" if en else "04 · Actions 1–5 & Entrepôts"}</span>
  </div>
</section>

<!-- ==================== P9 (SPREAD 4 · R): 04 HEISTS & CASINO TAKEOVERS ==================== -->
<section class="page recto" style="--ch:#E2528F">
  <div class="ed-head">
    <div class="ed-head-l"><span class="ch-num">04</span><span class="ch-title">{"Heists & Casinos" if en else "Braquages & Casinos"}</span></div>
    <span class="ch-kicker">{"Conquest Actions (6–7)" if en else "Conquête (6–7)"}</span>
  </div>

  <div class="dual-venue">
    <div class="dv-col" style="--vc:#8E1E29">
      <div class="dv-head"><img src="{ic['action_heist']}"/><b>{"6. BANK HEIST" if en else "6. BRAQUAGE"}</b></div>
      <p>{"Team action on any <b>Oxblood Bank</b> where your syndicate has ≥1 pawn. Costs are paid using the <b>Weapons Track</b> (+ Corruption & stored Weapon tokens on higher tiers)." if en else "Action de gang sur une <b>Banque Bordeaux</b> comptant au moins 1 pion allié. Le coût se paie sur la <b>piste Armes</b> (+ Corruption et jeton Arme aux niveaux supérieurs)."}</p>
    </div>
    <div class="dv-col" style="--vc:#E2528F">
      <div class="dv-head"><img src="{ic['action_casino']}"/><b>{"7. CASINO TAKEOVER" if en else "7. PRISE DE CASINO"}</b></div>
      <p>{"Team action on any <b>Plaza Casino</b> where your syndicate has ≥1 pawn. Identical rules to a Bank Heist, using the <b>Drugs Track</b> instead of Weapons." if en else "Action de gang sur un <b>Casino Plaza</b> comptant au moins 1 pion allié. Mêmes règles que le Braquage, mais payées sur la <b>piste Drogue</b>."}</p>
    </div>
  </div>

  <div class="micro-head" style="--ch:#8E1E29">{"Step-by-Step Resolution (Example: Tier-3 Big Bank)" if en else "Résolution pas à pas (Exemple : Big Bank Niv. 3)"}</div>
  <div class="tile-study">
    <img src="{big_bank}"/>
    <div>
      <div class="rule-pt"><b>{"1. Headcount (All Pawns Count!):" if en else "1. Effectif (Tous les pions comptent !) :"}</b> {"Your team must have at least 1 pawn on the tile, but <b>every pawn standing there — even rivals!</b> — counts toward the pawn icon requirement." if en else "Votre gang doit avoir au moins 1 pion sur la case, mais <b>tous les pions présents — même adverses !</b> — comptent pour atteindre l'effectif requis."}</div>
      <div class="rule-pt"><b>{"2. Team Cost Split (Spent & Lost):" if en else "2. Coûts partagés (Dépensés & perdus) :"}</b> {"Teammates freely split and <b>spend (lose)</b> Weapons/Drugs track points, Corruption tokens, and stored tokens to pay all icons on the tile." if en else "Les membres du gang répartissent librement et <b>dépensent (perdent)</b> les points de piste Armes/Drogue, jetons Corruption et jetons stockés exigés."}</div>
      <div class="rule-pt"><b>{"3. Claim Reward & Pick Pawn Moves:" if en else "3. Récompense & Redéploiement :"}</b> {"Flip the claimed venue to its reward side, keep it in front of your syndicate, choose which Tier (1–3) replaces it, then <b>each player with pawns there picks where their own pawns move</b> on the board!" if en else "Retournez la tuile pour appliquer sa récompense, gardez-la devant votre gang, choisissez le niveau (1 à 3) de la tuile suivante, puis <b>chaque joueur présent choisit où replacer ses propres pions</b> !"}</div>
    </div>
  </div>

  <div class="micro-head" style="--ch:#1B6A7D">{"Venue Tier Costs at a Glance" if en else "Coûts par niveau en un coup d'œil"}</div>
  <table class="tier-table">
    <thead>
      <tr>
        <th>{"Tier" if en else "Niv."}</th>
        <th>{"Pawns" if en else "Pions"}</th>
        <th>{"Track (Wpn/Drg)" if en else "Piste (Arm/Drg)"}</th>
        <th>{"Corruption" if en else "Corruption"}</th>
        <th>{"Stored Token" if en else "Jeton stocké"}</th>
      </tr>
    </thead>
    <tbody>
      <tr><td><b>{"Tier 1 ★" if en else "Niv. 1 ★"}</b></td><td>2</td><td>2</td><td>—</td><td>—</td></tr>
      <tr><td><b>{"Tier 2 ★★" if en else "Niv. 2 ★★"}</b></td><td>3</td><td>4</td><td>2</td><td>—</td></tr>
      <tr><td><b>{"Tier 3 ★★★" if en else "Niv. 3 ★★★"}</b></td><td>4</td><td>7</td><td>4</td><td>{"1 Weapon / Drug" if en else "1 Arme / Drogue"}</td></tr>
    </tbody>
  </table>

  <div class="ed-foot">
    <span>{"04 · Heists & Casinos" if en else "04 · Braquages & Casinos"}</span>
    <span class="folio">9</span>
  </div>
</section>

<!-- ==================== P10 (SPREAD 5 · L): 05 EVENT SYMBOLS & SURPRISE EVENTS ==================== -->
<section class="page verso" style="--ch:#E2528F">
  <div class="ed-head">
    <div class="ed-head-l"><span class="ch-num">05</span><span class="ch-title">{"Symbols & City Events" if en else "Symboles & Événements"}</span></div>
    <span class="ch-kicker">{"Chaos & Surprise" if en else "Chaos & Imprévus"}</span>
  </div>

  <div class="thresh-line">
    <span>{"IMMEDIATE TRIGGER WHEN TABLE CARDS REACH:" if en else "DÉCLENCHEMENT IMMÉDIAT DÈS QUE LA TABLE ATTEINT :"}</span>
    <span class="th-badges"><span>{"3 (4P)" if en else "3 (4J)"}</span><span>{"4 (5P)" if en else "4 (5J)"}</span><span>{"4 (6P)" if en else "4 (6J)"}</span></span>
  </div>

  <div>
    {syms_table_html}
  </div>
  <p class="muted" style="font-size:6.8pt;margin:1.5mm 0 3.5mm;">
    {"Each symbol triggers <b>at most once per round</b>. Resolve it immediately before resolving the triggering card's action." if en else "Chaque symbole ne se déclenche qu'<b>une fois maximum par manche</b>, immédiatement avant l'action de la carte qui l'active."}
  </p>

  <div class="micro-head" style="--ch:#1B6A7D">{"End of Round (4 Steps)" if en else "Fin de manche (4 étapes)"}</div>
  <div class="eor-row">
    <div class="eor-col"><b>1. {"DISCARD" if en else "DÉFAUSSE"}</b>{"Clear all played Action cards." if en else "Défaussez les cartes jouées."}</div>
    <div class="eor-col"><b>2. {"DRAW 2 (MAX 6)" if en else "PIOCHE 2 (MAX 6)"}</b>{"Draw 2 Action cards (hand limit: 6)." if en else "Piochez 2 cartes (6 max en main)."}</div>
    <div class="eor-col"><b>3. {"REFILL" if en else "LIEUX"}</b>{"Fill any empty Bank or Casino." if en else "Complétez les cases vides."}</div>
    <div class="eor-col"><b>4. {"1 EVENT" if en else "1 ÉVÉNEMENT"}</b>{"Flip & resolve 1 City Event." if en else "Révélez 1 Événement surprise."}</div>
  </div>

  <div class="micro-head" style="--ch:#E2528F">{"The 6 Surprise City Events" if en else "Les 6 Événements surprise"}</div>
  <div class="evt-gallery">
    {evt_gallery_html}
  </div>

  <div class="ed-foot">
    <span class="folio">10</span>
    <span>{"05 · Symbols & Events" if en else "05 · Symboles & Événements"}</span>
  </div>
</section>

<!-- ==================== P11 (SPREAD 5 · R): 06 ELECTIONS & VICTORY ==================== -->
<section class="page recto" style="--ch:#1B6A7D">
  <div class="ed-head">
    <div class="ed-head-l"><span class="ch-num">06</span><span class="ch-title">{"Elections & Victory" if en else "Élections & Victoire"}</span></div>
    <span class="ch-kicker">{"City Hall & Endgame" if en else "Pouvoir & Fin de partie"}</span>
  </div>

  <p class="lead-copy" style="font-size:8.2pt;">
    {"Triggered by the <b>Elections Symbol</b> or <b>Snap Elections</b>. First run a 1-time <b>Secret Unlock Vote</b>; if unlocked, contest <b>1. Mayor → 2. Commissioner → 3. Godfather</b> with remaining Corruption." if en else "Déclenchées par le <b>Symbole Élections</b> ou la carte <b>Élections anticipées</b>. Effectuez d'abord un <b>Vote secret de déblocage</b> ; s'il aboutit, disputez dans l'ordre <b>1. Maire → 2. Commissaire → 3. Parrain</b>."}
  </p>

  <div class="bid-steps">
    <div class="bid-step"><span class="bs-h">{"1. UNLOCK POT ≥ 5" if en else "1. CAGNOTTE ≥ 5"}</span>{"Secretly hide 0+ Corruption & reveal (<b>all discarded!</b>). Table pot < 5 = Elections cancelled!" if en else "Cachez 0+ Corruption en poing fermé puis révélez (<b>tout est défaussé !</b>). Total < 5 : Élections annulées !"}</div>
    <div class="bid-step"><span class="bs-h">{"2. ROLE AUCTIONS" if en else "2. ENCHÈRES SECRÈTES"}</span>{"If pot ≥ 5, blind-bid remaining Corruption for each role in order (<b>all bids discarded!</b>)." if en else "Si le total atteint 5+, misez secrètement votre reste pour chaque rôle dans l'ordre (<b>toute mise est perdue !</b>)."}</div>
    <div class="bid-step"><span class="bs-h">{"3. TEAM TOTAL WINS" if en else "3. TOTAL DE GANG"}</span>{"Highest syndicate sum assigns the seat to any teammate (tie = vacant)." if en else "Le gang au total le plus élevé attribue le poste à l'un de ses membres (égalité : poste vacant)."}</div>
  </div>

  <div class="roles-trio">
    <div class="role-col" style="--rc:#E2528F">
      <div class="role-art" style="background:#F4EDD8;"><img src="{roles_art['mayor']}" style="object-fit:contain;"/></div>
      <div class="role-t">{"1. THE MAYOR" if en else "1. LA MAIRE"}</div>
      <div class="role-d">{"<b>On election:</b> Randomly replace 1 <b>incomplete</b> secret objective of any player (same pile A or B)." if en else "<b>À son élection :</b> Remplace au hasard 1 objectif secret <b>non validé</b> du joueur de votre choix (même pile A ou B)."}</div>
    </div>
    <div class="role-col" style="--rc:#1B6A7D">
      <div class="role-art" style="background:#F4EDD8;"><img src="{roles_art['commissioner']}" style="object-fit:contain;"/></div>
      <div class="role-t">{"2. COMMISSIONER" if en else "2. LA COMMISSAIRE"}</div>
      <div class="role-d">{"<b>On election:</b> Build 1 new Warehouse on any empty lot, filled with 3 tokens of your choice (Drugs, Weapons, or Hostages)." if en else "<b>À son élection :</b> Bâtissez 1 nouvel Entrepôt sur un terrain libre et remplissez-le de 3 jetons au choix (Drogue, Armes ou Otages)."}</div>
    </div>
    <div class="role-col" style="--rc:#8E1E29">
      <div class="role-art" style="background:#F4EDD8;"><img src="{roles_art['godfather']}" style="object-fit:contain;"/></div>
      <div class="role-t">{"3. GODFATHER" if en else "3. LE PARRAIN"}</div>
      <div class="role-d">{"<b>While held:</b> Gain +1 bonus Gangster pawn immediately (max 5). Lost if unseated later." if en else "<b>Tant que vous gardez le rôle :</b> +1 pion malfrat bonus immédiat (max 5). Perdu si vous êtes détrôné."}</div>
    </div>
  </div>

  <div class="win-block">
    <div class="wb-h">{"DONE & REMOVED OBJECTIVES · INSTANT VICTORY" if en else "OBJECTIFS VALIDÉS · VICTOIRE IMMÉDIATE"}</div>
    <div class="win-grid">
      <div><b>{"1. Completed = DONE & Removed:" if en else "1. Validé = Acquis & défaussé :"}</b> {"The moment you complete an objective, reveal & <b>remove it permanently</b>! Once you remove both of yours, silently peek at your partner's remaining objective(s)." if en else "Dès qu'un objectif est rempli, révélez-le et <b>retirez-le définitivement</b> ! Une fois vos 2 objectifs validés, consultez en silence ceux de votre partenaire."}</div>
      <div><b>{"2. Win Immediately:" if en else "2. Victoire sur-le-champ :"}</b> {"The first syndicate where <b>EVERY member has completed & removed both objectives</b> wins Cartel City on the spot!" if en else "Le premier gang dont <b>TOUS les membres ont validé et retiré leurs deux objectifs</b> remporte Cartel City immédiatement !"}</div>
    </div>
  </div>

  <div class="ed-foot">
    <span>{"06 · Elections & Victory" if en else "06 · Élections & Victoire"}</span>
    <span class="folio">11</span>
  </div>
</section>

<!-- ==================== P12 (BACK COVER): QUICK REFERENCE ==================== -->
<section class="page verso back-ref" style="--ch:#E2528F">
  <div class="ed-head">
    <div class="ed-head-l"><span class="ch-num" style="color:#E2528F">★</span><span class="ch-title">{"Tabletop Quick Reference" if en else "Aide de jeu rapide"}</span></div>
    <span class="ch-kicker">{"Keep Face-Up" if en else "Garder visible"}</span>
  </div>

  <div class="phase-flow" style="margin:0 0 4.5mm;">
    <div class="pf-col" style="--pc:#E2528F">
      <div class="pk">{"1. TABLE PASS 1/2" if en else "1. 1ER TOUR DE TABLE"}</div>
      <div class="pd">{"Clockwise from Pizza Boss: play 1 card, check Symbol, 1 action." if en else "Sens horaire : 1 carte chacun, vérifiez le Symbole, 1 action."}</div>
    </div>
    <div class="pf-arr">→</div>
    <div class="pf-col" style="--pc:#1B6A7D">
      <div class="pk">{"2. TABLE PASS 2/2" if en else "2. 2E TOUR DE TABLE"}</div>
      <div class="pd">{"2nd clockwise pass around table: 1 more card each." if en else "2e tour de table horaire : 1 nouvelle carte chacun."}</div>
    </div>
    <div class="pf-arr">→</div>
    <div class="pf-col" style="--pc:#E9A63B">
      <div class="pk" style="color:#B97414">{"3. END OF ROUND" if en else "3. FIN DE MANCHE"}</div>
      <div class="pd">{"After Pass 2: Discard · Draw 2 (max 6) · Refill · 1 Event." if en else "Après le 2e tour : Défausse · Pioche 2 (max 6) · Lieux · 1 Événement."}</div>
    </div>
  </div>

  <div class="micro-head" style="--ch:#1B6A7D">{"The 7 Actions" if en else "Les 7 Actions"}</div>
  <table class="qr-table">
    <thead>
      <tr>
        <th style="width:8mm;"></th>
        <th>{"Action" if en else "Action"}</th>
        <th>{"Scope" if en else "Portée"}</th>
        <th>{"Zone" if en else "Zone"}</th>
        <th>{"Effect" if en else "Effet"}</th>
      </tr>
    </thead>
    <tbody>
      {qr_rows_html}
    </tbody>
  </table>

  <div class="micro-head" style="--ch:#E2528F">{"Event Symbols — Trigger at 3 (4P) · 4 (5P) · 4 (6P)" if en else "Symboles — Déclenche à 3 (4J) · 4 (5J) · 4 (6J)"}</div>
  <div class="qr-syms">
    <div class="qr-sym" style="--sc:#8E1E29"><img src="{ic['symbol_dynamite']}"/><b>DYNAMITE</b><span>{"Destroy 1 foe bldg" if en else "Détruit 1 bât."}</span></div>
    <div class="qr-sym" style="--sc:#E9A63B"><img src="{ic['symbol_vehicle']}"/><b>{"VEHICLE" if en else "VÉHICULE"}</b><span>{"Move all pawns" if en else "Déplace pions"}</span></div>
    <div class="qr-sym" style="--sc:#E2528F"><img src="{ic['symbol_war']}"/><b>{"WAR" if en else "GUERRE"}</b><span>{"-2 foe Corrupt" if en else "-2 Corr. rival"}</span></div>
    <div class="qr-sym" style="--sc:#1B6A7D"><img src="{ic['symbol_elections']}"/><b>{"ELECTIONS" if en else "ÉLECTIONS"}</b><span>{"Mayor→Comm→Godf" if en else "Maire→Comm→Parr"}</span></div>
    <div class="qr-sym" style="--sc:#4E9AA8"><img src="{ic['symbol_reroll']}"/><b>{"REROLL" if en else "RELANCE"}</b><span>{"Discard & redraw" if en else "Défausse/pioche"}</span></div>
  </div>

  <div style="border-top:1.3pt solid #2B4049;padding-top:2mm;font-size:7.2pt;line-height:1.38;">
    <b style="color:#8E1E29;">{"VENUE COSTS:" if en else "COÛTS DES LIEUX :"}</b>
    {" Tier 1 = 2 Pawns · 2 Wpn/Drg   |   Tier 2 = 3 Pawns · 4 Wpn/Drg · 2 Corr   |   Tier 3 = 4 Pawns · 7 Wpn/Drg · 4 Corr · 1 Token." if en else " Niv. 1 = 2 Pions · 2 Arm/Drg   |   Niv. 2 = 3 Pions · 4 Arm/Drg · 2 Corr   |   Niv. 3 = 4 Pions · 7 Arm/Drg · 4 Corr · 1 Jeton."}
  </div>

  <div class="colophon">
    <img src="{logo}"/>
    <div class="colophon-txt">
      {"CARTEL CITY · BARRAGÁN MODERNIST EDITION" if en else "CARTEL CITY · ÉDITION MODERNISTE BARRAGÁN"}<br/>
      {"Game Design: Jean-Baptiste Grossetti & Gabriel Fernandez" if en else "Auteurs : Jean-Baptiste Grossetti & Gabriel Fernandez"}<br/>
      {"4–6 Players · 45 Min · Ages 12+" if en else "4–6 Joueurs · 45 Min · 12 ans+"}
    </div>
  </div>
</section>

</body>
</html>'''


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        page = browser.new_page()
        for lang in ("en", "fr"):
            out_dir = os.path.join(OUT_ROOT, lang, "rulebook")
            os.makedirs(out_dir, exist_ok=True)
            pdf_name = "Cartel_City_Rulebook_EN.pdf" if lang == "en" else "Cartel_City_Regles_FR.pdf"
            out_pdf = os.path.join(out_dir, pdf_name)
            html = build_rulebook_html(lang)
            page.set_content(html, wait_until="load")
            page.wait_for_timeout(200)
            page.pdf(
                path=out_pdf,
                width="148mm",
                height="210mm",
                print_background=True,
                prefer_css_page_size=True,
                margin={"top": "0mm", "right": "0mm", "bottom": "0mm", "left": "0mm"},
            )
            print(f"  [v8 12-PAGE SWISS RULEBOOK OK] {out_pdf}")
        browser.close()


if __name__ == "__main__":
    main()
