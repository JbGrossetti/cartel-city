#!/usr/bin/env python3
"""
Cartel City — 8-Page Saddle-Stitched Swiss Editorial Rulebook Generator (v7)
Uses Headless Chrome / Playwright HTML+CSS Paged Media on a strict 12-Column Swiss Editorial Grid (A5: 148x210mm):
  CHEMIN DE FER (FLATPLAN):
    P1: Front Cover (Full-bleed Archival Cream + Logo 2A + Unified Crown-A Arch)
    P2: Spread 1 Left  — 01 · Welcome, Opposite Seating Diagrams (4p/5p/6p) & Box Contents
    P3: Spread 1 Right — 02 · 6-Step Board Setup (Annotated v7 Board) & Action Card Anatomy
    P4: Spread 2 Left  — 03 · Anatomy of a Round (Beat 1 Vertical vs Horizontal -> Beat 2 Combo) & Silence Rule
    P5: Spread 2 Right — 04 · The 5 Event Symbols, End of Round & 6 Surprise Events Strip
    P6: Spread 3 Left  — 05 · The 7 Actions (Solo Move vs 6 Team-Shared Actions) & Warehouse Capacity
    P7: Spread 3 Right — 06 · Heists (Annotated Big Bank), Blind-Bid Elections (3 Cinematic Roles) & Victory
    P8: Back Cover     — 1-Page Tabletop Quick Reference Cheat Sheet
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
    """Clean geometric tabletop seating diagram showing teammates sitting OPPOSITE each other."""
    if mode == 4:
        pts = [(50, 12, "#F04E3E", "A"), (88, 50, "#1E5CE6", "B"), (50, 88, "#F04E3E", "A"), (12, 50, "#1E5CE6", "B")]
        lines = [(50, 18, 50, 82, "#F04E3E"), (18, 50, 82, 50, "#1E5CE6")]
        sub = "2 vs 2"
    elif mode == 5:
        pts = [(50, 12, "#F04E3E", "A"), (86, 38, "#1E5CE6", "B"), (72, 84, "#F04E3E", "A"), (28, 84, "#1E5CE6", "B"), (14, 38, "#F04E3E", "A")]
        lines = [(50, 16, 72, 80, "#F04E3E"), (50, 16, 18, 40, "#F04E3E"), (84, 40, 30, 80, "#1E5CE6")]
        sub = "3 vs 2"
    else:
        pts = [(50, 12, "#F04E3E", "A"), (84, 31, "#1E5CE6", "B"), (84, 69, "#149B7A", "C"), (50, 88, "#F04E3E", "A"), (16, 69, "#1E5CE6", "B"), (16, 31, "#149B7A", "C")]
        lines = [(50, 18, 50, 82, "#F04E3E"), (80, 33, 20, 67, "#1E5CE6"), (80, 67, 20, 33, "#149B7A")]
        sub = "2 vs 2 vs 2"

    parts = [
        '<svg viewBox="0 0 100 100" class="seat-svg">',
        '<circle cx="50" cy="50" r="28" fill="#FFFDF7" stroke="#16161B" stroke-width="2" stroke-dasharray="3 2"/>',
    ]
    for x1, y1, x2, y2, col in lines:
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="1.6" stroke-dasharray="3 2" opacity="0.7"/>')
    for cx, cy, col, lbl in pts:
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="9.5" fill="{col}" stroke="#16161B" stroke-width="1.8"/>')
        parts.append(f'<text x="{cx}" y="{cy + 3.2}" text-anchor="middle" font-family="Archivo Black" font-size="8.5" fill="#FFFDF7">{lbl}</text>')
    parts.append(f'<text x="50" y="53" text-anchor="middle" font-family="Space Grotesk" font-weight="700" font-size="8.5" fill="#16161B">{sub}</text>')
    parts.append("</svg>")
    return "".join(parts)


def build_rulebook_html(lang: str) -> str:
    en = lang == "en"
    root = os.path.join(OUT_ROOT, lang)

    font_disp = b64(os.path.join(FONTS, "ArchivoBlack-Regular.woff2"), "font/woff2")
    font_reg = b64(os.path.join(FONTS, "SpaceGrotesk-Regular.woff2"), "font/woff2")
    font_med = b64(os.path.join(FONTS, "SpaceGrotesk-Medium.woff2"), "font/woff2")
    font_bold = b64(os.path.join(FONTS, "SpaceGrotesk-Bold.woff2"), "font/woff2")

    logo = b64(os.path.join(ART_RISO, "logo_2a_riso.png"))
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
        ("riso_evt_construction_boom.png", "Construction Boom" if en else "Vague de construction", "Build 1 free building on empty plot" if en else "1 bâtiment gratuit sur case vide"),
        ("riso_evt_negotiation.png", "Friendly Negotiation" if en else "Négociation", "Discard & redraw any cards up to 7" if en else "Défaussez & repiochez jusqu'à 7"),
        ("riso_evt_season_change.png", "Change of Season" if en else "Changement de saison", "Reshuffle Event discard into deck" if en else "Mélangez la défausse Événements"),
        ("riso_evt_weekend.png", "Cartel Weekend" if en else "Week-end", "All players move all pawns anywhere" if en else "Tous déplacent tous leurs pions"),
        ("riso_evt_snap_elections.png", "Snap Elections" if en else "Élections", "Trigger full Blind-Bid Election phase" if en else "Déclenche une phase d'Élections"),
    ]
    evt_cards_html = "".join(
        f'''<div class="evt-mini">
              <img src="{b64(os.path.join(ART_RISO, fn))}"/>
              <div class="evt-mini-body">
                <div class="evt-mini-t">{t}</div>
                <div class="evt-mini-d">{d}</div>
              </div>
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

    # Components manifest (2 columns)
    comps = (
        [
            ("1", "Folding 8×6 City Board", "bld_residence"),
            ("82", "Action Cards (Poker)", "symbol_reroll"),
            ("14", "Objective Cards (7 A · 7 B)", "tok_corruption"),
            ("24", "Venue Tiles (12 Banks · 12 Casinos)", "action_heist"),
            ("6", "Surprise Event Cards", "symbol_dynamite"),
            ("3", "City Hall Role Plaques (Tarot)", "symbol_elections"),
            ("6+3", "Player Aids & Syndicate Team Cards", "action_casino"),
            ("120", "Building Tiles (6 colors × 20)", "bld_warehouse"),
            ("30+12", "Gangster Pawns & Track Markers", "action_move"),
            ("105+1", "45 Corr · 20 Drug/Wpn/Host · 1 Pizza", "tok_pizza"),
        ]
        if en else
        [
            ("1", "Plateau pliant 8×6", "bld_residence"),
            ("82", "Cartes Action (Poker)", "symbol_reroll"),
            ("14", "Cartes Objectif (7 A · 7 B)", "tok_corruption"),
            ("24", "Tuiles Lieux (12 Banques · 12 Casinos)", "action_heist"),
            ("6", "Cartes Événement surprise", "symbol_dynamite"),
            ("3", "Plaques Rôle Hôtel de Ville (Tarot)", "symbol_elections"),
            ("6+3", "Aides de jeu & Cartes Équipe", "action_casino"),
            ("120", "Tuiles Bâtiment (6 couleurs × 20)", "bld_warehouse"),
            ("30+12", "Pions Malfrats & Marqueurs de piste", "action_move"),
            ("105+1", "45 Corr · 20 Drg/Arm/Otg · 1 Pizza", "tok_pizza"),
        ]
    )
    comps_html = "".join(
        f'<div class="comp-row"><img src="{ic[icn]}"/><span class="comp-qty">{qty}</span><span class="comp-lbl">{lbl}</span></div>'
        for qty, lbl, icn in comps
    )

    # Setup 6 steps
    setup_steps = (
        [
            ("1", "Place four Tier 1 Banks on Coral pads and four Tier 1 Casinos on Cobalt pads. Keep Tier 2 & 3 stacks beside the board."),
            ("2", "Each player takes 1 color (matching geometric shape) and places Track Markers on space 1 of Weapons & Drugs."),
            ("3", "Give each player 1 Corruption token and place 1 starting Warehouse (capacity 3) on any empty Build Plot."),
            ("4", "Shuffle Action cards and deal 7 cards to each boss. Place the Surprise Event deck face-down nearby."),
            ("5", "Deal 1 secret Objective A and 1 secret Objective B to each player. Keep both hidden from everyone!"),
            ("6", "Whoever last ate pizza takes the Pizza Boss token. Going clockwise, place 2 starting Gangster pawns each on any tiles."),
        ]
        if en else
        [
            ("1", "Placez 4 Banques Niv. 1 sur les cases Corail et 4 Casinos Niv. 1 sur les cases Cobalt. Gardez les piles Niv. 2 et 3 à côté."),
            ("2", "Chaque joueur choisit 1 couleur (avec sa forme dédiée) et place ses Marqueurs sur la case 1 des pistes Armes & Drogue."),
            ("3", "Prenez 1 jeton Corruption chacun et placez 1 Entrepôt de départ (capacité 3) sur un Terrain vide."),
            ("4", "Mélangez les cartes Action et distribuez-en 7 à chacun. Placez la pioche Événement face cachée."),
            ("5", "Distribuez 1 Objectif A secret et 1 Objectif B secret à chacun. Gardez-les secrets pour tous !"),
            ("6", "Le dernier à avoir mangé de la pizza prend le jeton Roi Pizza. Posez tour à tour 2 pions malfrats chacun."),
        ]
    )
    setup_html = "".join(
        f'<div class="step-row"><span class="step-num">{n}</span><span>{txt}</span></div>'
        for n, txt in setup_steps
    )

    # 5 Event symbols
    syms_data = (
        [
            ("symbol_dynamite", "DYNAMITE", "#F04E3E", "Triggering player immediately destroys 1 enemy building anywhere on the board (stored tokens are lost)."),
            ("symbol_vehicle", "FAST VEHICLE", "#F4C427", "Starting with triggerer, every player may immediately reposition ALL of their pawns anywhere."),
            ("symbol_war", "CARTEL WAR", "#F04E3E", "Triggering player immediately strips 2 Corruption tokens from any one opponent."),
            ("symbol_elections", "ELECTIONS", "#1E5CE6", "Pause action play immediately and resolve a full Blind-Bid City Hall Election (see Page 7)."),
            ("symbol_reroll", "REROLL", "#149B7A", "Every player may discard any number of Action cards from hand and draw back the same count."),
        ]
        if en else
        [
            ("symbol_dynamite", "DYNAMITE", "#F04E3E", "Le déclencheur détruit immédiatement 1 bâtiment adverse sur le plateau (les jetons stockés sont perdus)."),
            ("symbol_vehicle", "VÉHICULE RAPIDE", "#F4C427", "En commençant par le déclencheur, chaque joueur peut immédiatement déplacer TOUS ses pions."),
            ("symbol_war", "GUERRE", "#F04E3E", "Le déclencheur retire immédiatement 2 jetons Corruption à un adversaire de son choix."),
            ("symbol_elections", "ÉLECTIONS", "#1E5CE6", "Interrompt brièvement le tour pour résoudre une phase complète d'Élections secrètes (Page 7)."),
            ("symbol_reroll", "RELANCE", "#149B7A", "Chaque joueur peut défausser autant de cartes Action qu'il le souhaite et en repiocher autant."),
        ]
    )
    syms_html = "".join(
        f'''<div class="sym-line">
              <div class="sym-medal" style="--sc:{col}"><img src="{ic[nm]}"/></div>
              <div class="sym-copy"><b>{title}</b><span>{desc}</span></div>
            </div>'''
        for nm, title, col, desc in syms_data
    )

    # 6 Team actions (Move is separate solo callout on Page 6)
    team_actions = (
        [
            ("action_build", "BUILD", "EMPTY PLOT", "#149B7A", "Each team pawn on an empty Build Plot constructs a free Warehouse (holds 3 tokens), Drug Lab, or Arms Factory."),
            ("action_produce", "PRODUCE", "OWN LAB / FACTORY", "#1E5CE6", "Each occupied Lab or Factory owned by your team produces 1 token into a Warehouse AND +1 on its track."),
            ("action_sell", "SELL", "RESIDENCE", "#149B7A", "A single team pawn on a Residence sells any number of stored tokens (+1 track; +1 chosen Wpn/Drg/Corr per Hostage)."),
            ("action_kidnap", "KIDNAP", "RESIDENCE", "#F04E3E", "Each team pawn on a Residence places 1 Hostage token into an open Warehouse slot AND gains +1 Corruption."),
            ("action_heist", "BANK HEIST", "BANK TILE", "#F04E3E", "Rob a Bank where your team has ≥1 pawn. All pawns there count toward headcount; teammates split Weapons & token costs."),
            ("action_casino", "CASINO", "CASINO TILE", "#1E5CE6", "Take over a Casino where your team has ≥1 pawn. Uses Drugs track instead of Weapons; same cost-split & replacement rules."),
        ]
        if en else
        [
            ("action_build", "CONSTRUCTION", "TERRAIN VIDE", "#149B7A", "Chaque pion équipe sur un Terrain vide construit gratuitement 1 Entrepôt (3 places), Labo Drogue ou Usine Armes."),
            ("action_produce", "PRODUCTION", "LABO / USINE", "#1E5CE6", "Chaque Labo ou Usine occupé par l'équipe produit 1 jeton en Entrepôt ET +1 sur sa piste dédiée."),
            ("action_sell", "VENTE", "RÉSIDENCE", "#149B7A", "Un seul pion équipe en Résidence vend autant de jetons que voulu (+1 piste ; +1 Arme/Drogue/Corr au choix par Otage)."),
            ("action_kidnap", "ENLÈVEMENT", "RÉSIDENCE", "#F04E3E", "Chaque pion équipe en Résidence stocke 1 Otage en Entrepôt (si place libre) ET rapporte +1 Corruption."),
            ("action_heist", "BRAQUAGE", "BANQUE", "#F04E3E", "Braquez une Banque avec ≥1 pion équipe. Tous les pions présents comptent ; l'équipe partage les coûts en Armes & jetons."),
            ("action_casino", "CASINO", "CASINO", "#1E5CE6", "Contrôlez un Casino avec ≥1 pion équipe. Utilise la piste Drogue ; mêmes règles de partage et de remplacement."),
        ]
    )
    team_actions_html = "".join(
        f'''<div class="act-card" style="--ac:{col}">
              <div class="act-head">
                <img src="{ic[nm]}"/>
                <div>
                  <div class="act-name">{title}</div>
                  <span class="loc-tag">{loc}</span>
                </div>
              </div>
              <p>{desc}</p>
            </div>'''
        for nm, title, loc, col, desc in team_actions
    )

    # Back cover quick reference rows
    qr_actions = (
        [
            ("action_move", "Move", "Solo", "Any tile", "Move ALL your own pawns anywhere."),
            ("action_build", "Build", "Team", "Empty plot", "Build Warehouse (3), Lab, or Arms Factory."),
            ("action_produce", "Produce", "Team", "Lab/Factory", "+1 token in Warehouse & +1 on track."),
            ("action_sell", "Sell", "Team", "Residence", "Sell any stock (+1 track; Hostage = any)."),
            ("action_kidnap", "Kidnap", "Team", "Residence", "+1 Hostage in Warehouse & +1 Corruption."),
            ("action_heist", "Bank Heist", "Team", "Bank", "Hit Bank (all pawns count, split Wpn costs)."),
            ("action_casino", "Casino", "Team", "Casino", "Take Casino (all pawns count, split Drg costs)."),
        ]
        if en else
        [
            ("action_move", "Déplacement", "Solo", "Toute case", "Déplacez TOUS vos propres pions."),
            ("action_build", "Construction", "Équipe", "Terrain vide", "Entrepôt (3), Labo ou Usine gratuit."),
            ("action_produce", "Production", "Équipe", "Labo/Usine", "+1 jeton en Entrepôt & +1 sur la piste."),
            ("action_sell", "Vente", "Équipe", "Résidence", "Vendez votre stock (+1 piste ; Otage = choix)."),
            ("action_kidnap", "Enlèvement", "Équipe", "Résidence", "+1 Otage en Entrepôt & +1 Corruption."),
            ("action_heist", "Braquage", "Équipe", "Banque", "Braquez Banque (tous pions, coûts Armes)."),
            ("action_casino", "Casino", "Équipe", "Casino", "Prenez Casino (tous pions, coûts Drogue)."),
        ]
    )
    qr_rows_html = "".join(
        f'<tr><td><img src="{ic[nm]}" class="qr-ic"/></td><td><b>{a}</b></td><td><span class="sc-pill {"solo" if sc in ("Solo",) else "team"}">{sc}</span></td><td>{wh}</td><td>{ef}</td></tr>'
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
body {{ background: #F4EFE1; font-family: 'Space Grotesk', sans-serif; color: #16161B; font-size: 7.8pt; line-height: 1.38; }}

/* STRICT SWISS A5 PAGE CANVAS (148mm x 210mm) */
.page {{
  width: 148mm; height: 210mm; position: relative; overflow: hidden;
  background: #F4EFE1; page-break-after: always;
  display: flex; flex-direction: column;
  padding: 9mm 10mm 8.5mm 10mm;
}}
.page:last-child {{ page-break-after: auto; }}

/* SWISS 12-COLUMN GRID HELPERS */
.grid12 {{ display: grid; grid-template-columns: repeat(12, 1fr); gap: 3mm; }}
.c12 {{ grid-column: span 12; }} .c8 {{ grid-column: span 8; }} .c7 {{ grid-column: span 7; }}
.c6 {{ grid-column: span 6; }} .c5 {{ grid-column: span 5; }} .c4 {{ grid-column: span 4; }}

/* RUNNING HEADER & FOOTER (Editorial Discipline) */
.hdr {{
  display: flex; align-items: baseline; justify-content: space-between;
  border-bottom: 1.8pt solid #16161B; padding-bottom: 2.2mm; margin-bottom: 4mm;
}}
.hdr-num {{ font-family: 'Archivo Black', sans-serif; font-size: 13pt; color: var(--sec, #F04E3E); margin-right: 2.5mm; }}
.hdr-title {{ font-family: 'Archivo Black', sans-serif; font-size: 11.5pt; letter-spacing: 0.02em; text-transform: uppercase; }}
.hdr-kicker {{ font-size: 6.5pt; font-weight: 700; letter-spacing: 0.14em; text-transform: uppercase; color: #5C5C6C; }}

.ftr {{
  margin-top: auto; padding-top: 2mm; border-top: 0.8pt solid rgba(22,22,27,0.28);
  display: flex; justify-content: space-between; align-items: center;
  font-size: 6.5pt; font-weight: 700; letter-spacing: 0.1em; color: #5C5C6C; text-transform: uppercase;
}}
.ftr .pg-badge {{ background: #16161B; color: #FFFDF7; padding: 0.7mm 2.2mm; border-radius: 2pt; font-family: 'Archivo Black', sans-serif; }}

.sec-kicker {{
  font-family: 'Archivo Black', sans-serif; font-size: 7.5pt; letter-spacing: 0.08em;
  text-transform: uppercase; color: #16161B; margin-bottom: 1.8mm;
  display: flex; align-items: center; gap: 2mm;
}}
.sec-kicker::before {{ content: ''; width: 3mm; height: 3mm; background: var(--sec, #F04E3E); display: inline-block; border-radius: 1pt; }}

.panel {{
  background: #FFFDF7; border: 1.3pt solid #16161B; border-radius: 3mm;
  box-shadow: 2.2pt 2.2pt 0 var(--sh, #16161B); padding: 3mm;
}}
.lead {{ font-size: 8.3pt; font-weight: 500; color: #262630; margin-bottom: 3.5mm; }}
.lead b {{ color: #16161B; font-weight: 700; }}

/* ================= PAGE 1: FULL-BLEED COVER ================= */
.page.cover {{ padding: 0; background: #F2EDE0; justify-content: space-between; }}
.cover-top {{ padding: 13mm 12mm 0; text-align: center; }}
.cover-top img.logo {{ width: 92mm; height: auto; display: block; margin: 0 auto 2.5mm; }}
.cover-pill {{
  display: inline-block; background: #16161B; color: #FFFDF7;
  font-family: 'Archivo Black', sans-serif; font-size: 8.5pt; letter-spacing: 0.16em;
  padding: 1.5mm 5mm; border-radius: 2mm;
}}
.cover-art-wrap {{ flex: 1; display: flex; align-items: center; justify-content: center; padding: 2mm 8mm; }}
.cover-art-wrap img {{ max-width: 112mm; max-height: 112mm; object-fit: contain; }}
.cover-foot {{
  background: #F4EFE1; border-top: 2.2pt solid #16161B; padding: 5mm 10mm 6.5mm; text-align: center;
}}
.cover-meta {{ font-family: 'Archivo Black', sans-serif; font-size: 10pt; letter-spacing: 0.08em; margin-bottom: 1mm; }}
.cover-auth {{ font-size: 7.5pt; font-weight: 700; color: #5C5C6C; }}

/* ================= PAGE 2: SEATING & COMPONENTS ================= */
.seat-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 2.5mm; margin-bottom: 3.5mm; }}
.seat-card {{ background: #FFFDF7; border: 1.2pt solid #16161B; border-radius: 2.5mm; padding: 2mm; text-align: center; box-shadow: 2pt 2pt 0 #16161B; }}
.seat-card .sc-h {{ font-family: 'Archivo Black', sans-serif; font-size: 7.5pt; margin-bottom: 1mm; }}
.seat-svg {{ width: 32mm; height: 32mm; display: block; margin: 0 auto; }}
.comp-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1.8mm 3mm; }}
.comp-row {{ display: flex; align-items: center; gap: 2mm; padding: 1.2mm 2mm; background: #FFFDF7; border: 1pt solid rgba(22,22,27,0.25); border-radius: 2mm; }}
.comp-row img {{ width: 5.5mm; height: 5.5mm; object-fit: contain; flex-shrink: 0; }}
.comp-qty {{ font-family: 'Archivo Black', sans-serif; font-size: 7.8pt; color: #F04E3E; min-width: 8mm; }}
.comp-lbl {{ font-size: 7pt; font-weight: 700; line-height: 1.2; }}

/* ================= PAGE 3: SETUP & CARD ANATOMY ================= */
.step-row {{ display: flex; gap: 2mm; margin-bottom: 1.8mm; font-size: 7.1pt; line-height: 1.32; }}
.step-num {{
  width: 4.5mm; height: 4.5mm; border-radius: 999px; background: #16161B; color: #FFFDF7;
  font-family: 'Archivo Black', sans-serif; font-size: 6.5pt; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center; margin-top: 0.3mm;
}}
.board-box {{ position: relative; border: 1.4pt solid #16161B; border-radius: 2.5mm; overflow: hidden; background: #FFFDF7; box-shadow: 2.5pt 2.5pt 0 #F04E3E; }}
.board-box img {{ width: 100%; display: block; }}
.pin {{
  position: absolute; width: 4.5mm; height: 4.5mm; border-radius: 999px;
  background: #F04E3E; color: #FFFDF7; border: 1pt solid #16161B;
  font-family: 'Archivo Black', sans-serif; font-size: 6.2pt;
  display: flex; align-items: center; justify-content: center;
}}

.anatomy-wrap {{ display: grid; grid-template-columns: 38mm 1fr; gap: 4mm; align-items: center; }}
.anatomy-card-box {{ position: relative; width: 38mm; }}
.anatomy-card {{ width: 38mm; border-radius: 2.5mm; border: 1.2pt solid #16161B; box-shadow: 2.5pt 2.5pt 0 #16161B; display: block; }}
.card-pin {{
  position: absolute; width: 4.4mm; height: 4.4mm; border-radius: 1.2mm;
  background: var(--c, #1E5CE6); color: #FFFDF7; border: 1pt solid #16161B;
  font-family: 'Archivo Black', sans-serif; font-size: 6.2pt;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 1pt 1pt 0 #16161B;
}}
.call-item {{ display: flex; gap: 2mm; margin-bottom: 2.2mm; font-size: 7.2pt; }}
.call-badge {{
  width: 4.5mm; height: 4.5mm; border-radius: 1.2mm; background: var(--c, #1E5CE6); color: #FFFDF7;
  font-family: 'Archivo Black', sans-serif; font-size: 6.5pt; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center; border: 0.8pt solid #16161B;
}}

/* ================= PAGE 4: TWO-BEAT TURN & SILENCE ================= */
.timeline {{ display: grid; grid-template-columns: 1fr 4mm 1fr 4mm 1fr; align-items: center; margin-bottom: 4mm; }}
.tl-box {{ background: #FFFDF7; border: 1.3pt solid #16161B; border-radius: 2.5mm; padding: 2.2mm; text-align: center; box-shadow: 2pt 2pt 0 var(--c); }}
.tl-box .tl-k {{ font-family: 'Archivo Black', sans-serif; font-size: 7.5pt; color: var(--c); }}
.tl-box .tl-d {{ font-size: 6.8pt; font-weight: 700; margin-top: 0.6mm; }}
.tl-arr {{ text-align: center; font-family: 'Archivo Black', sans-serif; font-size: 10pt; color: #16161B; }}

.beat-compare {{ display: grid; grid-template-columns: 1fr 1fr; gap: 3.5mm; margin-bottom: 4mm; }}
.beat-panel {{ background: #FFFDF7; border: 1.4pt solid #16161B; border-radius: 3mm; padding: 3mm; box-shadow: 2.5pt 2.5pt 0 var(--c); }}
.beat-pill {{ display: inline-block; background: var(--c); color: var(--fg, #FFFDF7); font-family: 'Archivo Black', sans-serif; font-size: 7pt; padding: 0.8mm 2.5mm; border-radius: 1.5mm; border: 1pt solid #16161B; margin-bottom: 2mm; }}
.card-demo {{ height: 32mm; display: flex; align-items: center; justify-content: center; margin: 2mm 0; background: #F4EFE1; border-radius: 2mm; border: 1pt dashed rgba(22,22,27,0.3); }}
.card-demo img.vert {{ height: 26mm; border-radius: 1.5mm; border: 1pt solid #16161B; box-shadow: 2pt 2pt 0 #16161B; }}
.card-demo img.horiz {{ height: 26mm; transform: rotate(90deg); border-radius: 1.5mm; border: 1pt solid #16161B; box-shadow: 2pt -2pt 0 #16161B; }}

.combo-strip {{ display: flex; align-items: center; gap: 3.5mm; background: #FFFDF7; border: 1.4pt solid #16161B; border-radius: 3mm; padding: 2.8mm 3.5mm; box-shadow: 2.5pt 2.5pt 0 #149B7A; margin-bottom: 4mm; }}
.combo-imgs {{ display: flex; align-items: center; gap: 2mm; flex-shrink: 0; }}
.combo-imgs img {{ height: 21mm; border-radius: 1.5mm; border: 1pt solid #16161B; }}

.silence-box {{ background: #16161B; color: #FFFDF7; border-radius: 3mm; padding: 3.5mm 4mm; border: 1.5pt solid #16161B; box-shadow: 3pt 3pt 0 #F04E3E; }}
.silence-box .s-h {{ font-family: 'Archivo Black', sans-serif; font-size: 8.5pt; color: #F4C427; letter-spacing: 0.06em; margin-bottom: 1.2mm; }}
.silence-box p {{ font-size: 7.4pt; color: #F4EFE1; line-height: 1.4; }}

/* ================= PAGE 5: EVENT SYMBOLS & END OF ROUND ================= */
.thresh-bar {{ display: flex; justify-content: space-between; align-items: center; background: #16161B; color: #FFFDF7; border-radius: 2.2mm; padding: 1.4mm 3mm; margin-bottom: 2mm; font-size: 7pt; font-weight: 700; }}
.thresh-bar .th-pills span {{ background: #F4C427; color: #16161B; padding: 0.4mm 1.8mm; border-radius: 1.2mm; margin-left: 1.4mm; font-family: 'Archivo Black', sans-serif; font-size: 6.8pt; }}

.sym-line {{ display: flex; align-items: center; gap: 2.6mm; background: #FFFDF7; border: 1.2pt solid #16161B; border-radius: 2.2mm; padding: 1.25mm 2.4mm; margin-bottom: 1.4mm; box-shadow: 1.8pt 1.8pt 0 #16161B; }}
.sym-medal {{ width: 8mm; height: 8mm; border-radius: 999px; background: #FFFDF7; border: 1.3pt solid #16161B; box-shadow: 1.5pt 1.5pt 0 var(--sc); display: flex; align-items: center; justify-content: center; flex-shrink: 0; }}
.sym-medal img {{ width: 5.6mm; height: 5.6mm; object-fit: contain; }}
.sym-copy b {{ font-family: 'Archivo Black', sans-serif; font-size: 7.2pt; display: block; line-height: 1.12; }}
.sym-copy span {{ font-size: 6.7pt; color: #3E3E4C; display: block; line-height: 1.24; }}

.eor-strip {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1.8mm; margin: 1.4mm 0 2.2mm; }}
.eor-step {{ background: #FFFDF7; border: 1.1pt solid #16161B; border-radius: 2mm; padding: 1.4mm 1.5mm; font-size: 6.4pt; font-weight: 700; text-align: center; line-height: 1.22; }}
.eor-step b {{ display: block; font-family: 'Archivo Black', sans-serif; font-size: 7.2pt; color: #1E5CE6; margin-bottom: 0.4mm; }}

.evt-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.8mm; }}
.evt-mini {{ background: #FFFDF7; border: 1.1pt solid #16161B; border-radius: 2mm; overflow: hidden; }}
.evt-mini img {{ width: 100%; height: 13mm; object-fit: contain; background: #F4EFE1; padding: 0.4mm; display: block; border-bottom: 1pt solid #16161B; }}
.evt-mini-body {{ padding: 1mm 1.4mm; }}
.evt-mini-t {{ font-family: 'Archivo Black', sans-serif; font-size: 6pt; color: #F04E3E; text-transform: uppercase; line-height: 1.12; }}
.evt-mini-d {{ font-size: 5.8pt; color: #3E3E4C; line-height: 1.18; margin-top: 0.3mm; }}

/* ================= PAGE 6: THE 7 ACTIONS ================= */
.solo-banner {{
  display: flex; align-items: center; gap: 3.5mm; background: #FFF6D6;
  border: 1.5pt solid #16161B; border-radius: 3mm; padding: 2.8mm 3.5mm;
  box-shadow: 2.5pt 2.5pt 0 #F4C427; margin-bottom: 3.5mm;
}}
.solo-banner img {{ width: 12mm; height: 12mm; object-fit: contain; flex-shrink: 0; }}
.solo-tag {{ display: inline-block; background: #F4C427; color: #16161B; font-family: 'Archivo Black', sans-serif; font-size: 6.5pt; padding: 0.4mm 2mm; border-radius: 1.2mm; border: 1pt solid #16161B; margin-left: 1.5mm; }}

.act-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 2.6mm; margin-bottom: 3.5mm; }}
.act-card {{ background: #FFFDF7; border: 1.3pt solid #16161B; border-radius: 2.5mm; padding: 2.6mm; box-shadow: 2.2pt 2.2pt 0 var(--ac); }}
.act-head {{ display: flex; align-items: center; gap: 2.2mm; margin-bottom: 1.5mm; }}
.act-head img {{ width: 9.5mm; height: 9.5mm; object-fit: contain; flex-shrink: 0; }}
.act-name {{ font-family: 'Archivo Black', sans-serif; font-size: 8.2pt; line-height: 1.1; }}
.loc-tag {{ display: inline-block; font-size: 5.8pt; font-weight: 700; letter-spacing: 0.08em; background: var(--ac); color: #FFFDF7; padding: 0.3mm 1.6mm; border-radius: 1mm; margin-top: 0.5mm; }}
.act-card p {{ font-size: 6.9pt; color: #363642; line-height: 1.34; }}

.wh-box {{ display: flex; align-items: center; justify-content: space-between; gap: 3mm; background: #FFFDF7; border: 1.3pt solid #16161B; border-radius: 2.5mm; padding: 2.5mm 3.5mm; box-shadow: 2pt 2pt 0 #16161B; }}
.wh-slots {{ display: flex; gap: 2mm; align-items: center; flex-shrink: 0; }}
.wh-slot {{ width: 8mm; height: 8mm; border-radius: 999px; background: #F4EFE1; border: 1.3pt solid #16161B; display: flex; align-items: center; justify-content: center; }}
.wh-slot img {{ width: 5.5mm; height: 5.5mm; object-fit: contain; }}

/* ================= PAGE 7: HEISTS, ELECTIONS & VICTORY ================= */
.heist-wrap {{ display: grid; grid-template-columns: 33mm 1fr; gap: 3.5mm; align-items: center; margin-bottom: 3.5mm; }}
.heist-tile {{ width: 33mm; border-radius: 2.5mm; border: 1.3pt solid #16161B; box-shadow: 2.5pt 2.5pt 0 #F04E3E; display: block; }}
.heist-pts {{ list-style: none; font-size: 7pt; }}
.heist-pts li {{ margin-bottom: 1.2mm; padding-left: 3mm; position: relative; line-height: 1.3; }}
.heist-pts li::before {{ content: '▪'; position: absolute; left: 0; color: #F04E3E; font-weight: 700; }}

.roles-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 2.5mm; margin: 2mm 0 3.5mm; }}
.role-mini {{ background: #FFFDF7; border: 1.3pt solid #16161B; border-radius: 2.5mm; overflow: hidden; box-shadow: 2pt 2pt 0 var(--rc); }}
.role-mini img {{ width: 100%; height: 29mm; object-fit: cover; object-position: bottom; display: block; border-bottom: 1.2pt solid #16161B; }}
.role-mini-b {{ padding: 1.8mm 2mm; }}
.role-mini-t {{ font-family: 'Archivo Black', sans-serif; font-size: 6.8pt; margin-bottom: 0.6mm; }}
.role-mini-d {{ font-size: 6.2pt; color: #3E3E4C; line-height: 1.25; }}

.win-banner {{ background: #F4C427; border: 1.6pt solid #16161B; border-radius: 3mm; padding: 3mm 3.8mm; box-shadow: 3pt 3pt 0 #16161B; }}
.win-banner .w-h {{ font-family: 'Archivo Black', sans-serif; font-size: 8.8pt; margin-bottom: 1mm; }}
.win-banner p {{ font-size: 7.2pt; font-weight: 500; line-height: 1.35; }}

/* ================= PAGE 8: BACK COVER QUICK REFERENCE ================= */
.qr-table {{ width: 100%; border-collapse: collapse; background: #FFFDF7; border: 1.3pt solid #16161B; border-radius: 2.5mm; overflow: hidden; margin-bottom: 3.5mm; }}
.qr-table th {{ background: #16161B; color: #FFFDF7; font-family: 'Archivo Black', sans-serif; font-size: 6.5pt; letter-spacing: 0.06em; text-align: left; padding: 1.8mm 2mm; text-transform: uppercase; }}
.qr-table td {{ padding: 1.5mm 2mm; border-bottom: 0.8pt solid rgba(22,22,27,0.16); font-size: 6.9pt; vertical-align: middle; }}
.qr-table tr:last-child td {{ border-bottom: none; }}
.qr-ic {{ width: 5.5mm; height: 5.5mm; object-fit: contain; display: block; }}
.sc-pill {{ display: inline-block; font-size: 5.8pt; font-weight: 700; text-transform: uppercase; padding: 0.3mm 1.5mm; border-radius: 1mm; border: 0.8pt solid #16161B; }}
.sc-pill.solo {{ background: #F4C427; color: #16161B; }}
.sc-pill.team {{ background: #149B7A; color: #FFFDF7; }}

.qr-syms {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 2mm; margin-bottom: 4mm; }}
.qr-sym-box {{ background: #FFFDF7; border: 1.2pt solid #16161B; border-radius: 2mm; padding: 2mm 1.2mm; text-align: center; box-shadow: 1.8pt 1.8pt 0 var(--sc); }}
.qr-sym-box img {{ width: 7mm; height: 7mm; object-fit: contain; display: block; margin: 0 auto 1mm; }}
.qr-sym-box b {{ font-family: 'Archivo Black', sans-serif; font-size: 6pt; display: block; }}
.qr-sym-box span {{ font-size: 5.8pt; color: #4A4A58; display: block; line-height: 1.15; margin-top: 0.4mm; }}

.colophon {{ margin-top: auto; display: flex; align-items: center; justify-content: space-between; border-top: 1.8pt solid #16161B; padding-top: 3mm; }}
.colophon img {{ height: 12mm; width: auto; }}
.colophon-txt {{ text-align: right; font-size: 6.6pt; color: #4A4A58; font-weight: 700; line-height: 1.35; }}
</style>
</head>
<body>

<!-- ==================== PAGE 1: FRONT COVER ==================== -->
<section class="page cover">
  <div class="cover-top">
    <img src="{logo}" class="logo"/>
    <div class="cover-pill">{"OFFICIAL RULEBOOK" if en else "LIVRET DE RÈGLES OFFICIEL"}</div>
  </div>
  <div class="cover-art-wrap">
    <img src="{cover_art}"/>
  </div>
  <div class="cover-foot">
    <div class="cover-meta">{"4–6 PLAYERS · 45 MIN · AGES 12+" if en else "4–6 JOUEURS · 45 MIN · 12 ANS+"}</div>
    <div class="cover-auth">{"A Tactical Team Board Game by Jean-Baptiste Grossetti & Gabriel Fernandez" if en else "Un jeu de plateau tactique en équipe de Jean-Baptiste Grossetti & Gabriel Fernandez"}</div>
  </div>
</section>

<!-- ==================== PAGE 2: SPREAD 1 LEFT — WELCOME & COMPONENTS ==================== -->
<section class="page" style="--sec:#F04E3E">
  <div class="hdr">
    <div><span class="hdr-num">01</span><span class="hdr-title">{"Welcome & Components" if en else "Principe & Matériel"}</span></div>
    <span class="hdr-kicker">Cartel City</span>
  </div>

  <p class="lead">
    {"<b>Program in silence. Conquer the city together.</b> In Cartel City, rival syndicates battle for control of banks, casinos, warehouses, and City Hall. Every player holds two secret objectives — the first team where <b>every member</b> fulfills both wins immediately!" if en else "<b>Programmez en silence. Conquérez la ville ensemble.</b> À Cartel City, des syndicats rivaux s'affrontent pour contrôler banques, casinos, entrepôts et Hôtel de Ville. La première équipe dont <b>chaque membre</b> remplit ses deux objectifs secrets gagne immédiatement !"}
  </p>

  <div class="sec-kicker">{"Opposite Seating — Never Sit Next to Your Partner" if en else "Placement en face à face — Jamais côte à côte"}</div>
  <div class="seat-grid">
    <div class="seat-card"><div class="sc-h">{"4 PLAYERS" if en else "4 JOUEURS"}</div>{seating_svg(4)}</div>
    <div class="seat-card"><div class="sc-h">{"5 PLAYERS" if en else "5 JOUEURS"}</div>{seating_svg(5)}</div>
    <div class="seat-card"><div class="sc-h">{"6 PLAYERS" if en else "6 JOUEURS"}</div>{seating_svg(6)}</div>
  </div>

  <div class="sec-kicker">{"Box Contents" if en else "Contenu de la boîte"}</div>
  <div class="comp-grid">
    {comps_html}
  </div>

  <div class="panel" style="--sh:#F4C427;margin-top:3.2mm;padding:2.5mm 3mm;">
    <div style="display:flex;align-items:center;gap:2.5mm;">
      <img src="{ic['tok_corruption']}" style="width:8mm;height:8mm;object-fit:contain;flex-shrink:0;"/>
      <div style="font-size:6.9pt;line-height:1.34;">
        <b style="font-family:'Archivo Black',sans-serif;font-size:7.2pt;letter-spacing:0.03em;">{"SECRET OBJECTIVES — PILE A & PILE B" if en else "OBJECTIFS SECRETS — PILE A & PILE B"}</b><br/>
        {"Every player secretly holds 1 <b>Pile A</b> (empire/track goal) + 1 <b>Pile B</b> (heist/building/role goal). Keep both hidden — the first syndicate where <b>every member</b> finishes both objectives reveals them and wins immediately!" if en else "Chaque joueur reçoit secrètement 1 carte <b>Pile A</b> (piste/empire) + 1 carte <b>Pile B</b> (braquage/bâtiment/rôle). Gardez-les secrètes : la première équipe dont <b>chaque membre</b> remplit ses deux objectifs gagne immédiatement !"}
      </div>
    </div>
  </div>

  <div class="ftr">
    <span>{"Cartel City · Risograph Edition" if en else "Cartel City · Édition Risographie"}</span>
    <span class="pg-badge">2</span>
  </div>
</section>

<!-- ==================== PAGE 3: SPREAD 1 RIGHT — SETUP & CARD ANATOMY ==================== -->
<section class="page" style="--sec:#F04E3E">
  <div class="hdr">
    <div><span class="hdr-num">02</span><span class="hdr-title">{"Setup & Card Anatomy" if en else "Installation & Carte"}</span></div>
    <span class="hdr-kicker">{"Ready in 3 Minutes" if en else "Prêt en 3 minutes"}</span>
  </div>

  <div class="grid12" style="margin-bottom:4mm;align-items:start;">
    <div class="c5">
      <div class="sec-kicker">{"6-Step Setup" if en else "Installation"}</div>
      {setup_html}
    </div>
    <div class="c7">
      <div class="sec-kicker">{"City Board Zones" if en else "Zones du plateau"}</div>
      <div class="board-box">
        <img src="{board_img}"/>
        <span class="pin" style="top:4%;left:41%;">2</span>
        <span class="pin" style="top:28%;left:28%;">1</span>
        <span class="pin" style="top:44%;left:46%;background:#1E5CE6;">1</span>
        <span class="pin" style="top:17%;left:8%;background:#F4C427;color:#16161B;">6</span>
        <span class="pin" style="top:20%;left:20%;background:#149B7A;">3</span>
      </div>
      <p style="font-size:6.6pt;color:#4A4A58;margin-top:1.5mm;">
        {"<b>Tip:</b> Each of the 6 player colors carries its own geometric shape (● ■ ▲ ◆ ★ ✚) across Buildings, Pawns & Track Markers." if en else "<b>Astuce :</b> Chacune des 6 couleurs possède sa propre forme géométrique (● ■ ▲ ◆ ★ ✚) sur ses Bâtiments, Pions et Marqueurs."}
      </p>
    </div>
  </div>

  <div class="sec-kicker" style="--sec:#1E5CE6">{"Anatomy of an Action Card" if en else "Anatomie d'une carte Action"}</div>
  <div class="panel" style="--sh:#1E5CE6">
    <div class="anatomy-wrap">
      <div class="anatomy-card-box">
        <img src="{act_sample}" class="anatomy-card"/>
        <span class="card-pin" style="top:3%;left:-2.2mm;--c:#F4C427;color:#16161B;">1</span>
        <span class="card-pin" style="top:3%;right:-2.2mm;--c:#16161B;">2</span>
        <span class="card-pin" style="top:42%;right:-2.2mm;--c:#149B7A;">3</span>
        <span class="card-pin" style="bottom:14%;right:-2.2mm;--c:#F04E3E;">4</span>
      </div>
      <div>
        <div class="call-item"><span class="call-badge" style="--c:#F4C427;color:#16161B;">1</span><div><b>{"Fanned-Hand Index:" if en else "Index en main :"}</b> {"Shows both Actions + Event Symbol so you can read all 7 cards fanned in one hand." if en else "Affiche les 2 Actions + le Symbole pour lire vos 7 cartes en éventail."}</div></div>
        <div class="call-item"><span class="call-badge" style="--c:#16161B;">2</span><div><b>{"Beat-1 Orientation Cue:" if en else "Repère Tour 1 :"}</b> {"Play upright (↑) to resolve immediately, or sideways (→) to bank for a Beat-2 combo." if en else "Verticale (↑) = résolution directe ; Horizontale (→) = stockée pour le Tour 2."}</div></div>
        <div class="call-item"><span class="call-badge" style="--c:#149B7A;">3</span><div><b>{"Choose 1 of 2 Actions:" if en else "Choisissez 1 Action sur 2 :"}</b> {"Pick ONE action when resolving. Only Move is Player Only — all other 6 actions are TEAM-shared!" if en else "Choisissez UNE action. Seul Déplacement est solo : les 6 autres profitent à l'ÉQUIPE !"}</div></div>
        <div class="call-item" style="margin-bottom:0;"><span class="call-badge" style="--c:#F04E3E;">4</span><div><b>{"Event Symbol:" if en else "Symbole d'Événement :"}</b> {"Counts immediately whenever the card is played face-up (even if banked sideways!)." if en else "Compte dès que la carte est posée face visible (même stockée horizontalement !)."}</div></div>
      </div>
    </div>
  </div>

  <div class="ftr">
    <span>{"Spread 1 · Setup" if en else "Double-page 1 · Installation"}</span>
    <span class="pg-badge">3</span>
  </div>
</section>

<!-- ==================== PAGE 4: SPREAD 2 LEFT — TWO-BEAT TURN & SILENCE ==================== -->
<section class="page" style="--sec:#1E5CE6">
  <div class="hdr">
    <div><span class="hdr-num">03</span><span class="hdr-title">{"Anatomy of a Round" if en else "Déroulement d'une manche"}</span></div>
    <span class="hdr-kicker">{"Two-Beat System" if en else "Système en 2 temps"}</span>
  </div>

  <p class="lead">
    {"Each round runs in <b>two quick Beats</b> around the table (clockwise from the Pizza Boss), followed by End of Round. On Beat 1, decide whether to strike right away or hold back for a devastating two-card Beat 2 combo!" if en else "Chaque manche se joue en <b>deux Tours rapides</b> (sens horaire depuis le Roi Pizza), suivis de la Fin de manche. Au Tour 1, choisissez d'agir tout de suite ou de préparer un combo explosif au Tour 2 !"}
  </p>

  <div class="timeline">
    <div class="tl-box" style="--c:#F04E3E"><div class="tl-k">{"BEAT 1" if en else "TOUR 1"}</div><div class="tl-d">{"Play 1 card: Vertical OR Banked" if en else "1 carte : Verticale OU Stockée"}</div></div>
    <div class="tl-arr">→</div>
    <div class="tl-box" style="--c:#1E5CE6"><div class="tl-k">{"BEAT 2" if en else "TOUR 2"}</div><div class="tl-d">{"Play 2nd card (+ Banked combo!)" if en else "2e carte (+ Combo stocké !)"}</div></div>
    <div class="tl-arr">→</div>
    <div class="tl-box" style="--c:#149B7A"><div class="tl-k">{"END OF ROUND" if en else "FIN DE MANCHE"}</div><div class="tl-d">{"Draw 2 · Refill · 1 Event" if en else "Pioche 2 · Lieux · 1 Événement"}</div></div>
  </div>

  <div class="sec-kicker">{"Beat 1 — Choose Your Orientation" if en else "Tour 1 — Choisissez votre orientation"}</div>
  <div class="beat-compare">
    <div class="beat-panel" style="--c:#F04E3E">
      <div class="beat-pill">{"OPTION A · VERTICAL (NOW)" if en else "OPTION A · VERTICALE (DIRECT)"}</div>
      <div class="card-demo"><img src="{act_sample}" class="vert"/></div>
      <p style="font-size:7pt;">{"Play 1 card upright face-up. Its Event Symbol counts immediately, and you resolve <b>1 of its 2 actions right now</b>." if en else "Posez 1 carte verticale face visible. Son Symbole compte aussitôt et vous résolvez <b>1 de ses 2 actions maintenant</b>."}</p>
    </div>
    <div class="beat-panel" style="--c:#F4C427;--fg:#16161B">
      <div class="beat-pill">{"OPTION B · HORIZONTAL (BANK)" if en else "OPTION B · HORIZONTALE (STOCK)"}</div>
      <div class="card-demo"><img src="{act_sample}" class="horiz"/></div>
      <p style="font-size:7pt;">{"Play 1 card sideways face-up. Its Event Symbol still counts now, but you <b>do NOT resolve an action yet</b> — save it for Beat 2!" if en else "Posez 1 carte horizontale face visible. Son Symbole compte, mais vous <b>gardez son action en réserve</b> pour le Tour 2 !"}</p>
    </div>
  </div>

  <div class="sec-kicker" style="--sec:#149B7A">{"Beat 2 — Unleash Your Double Combo!" if en else "Tour 2 — Déclenchez votre Double Combo !"}</div>
  <div class="combo-strip">
    <div class="combo-imgs">
      <img src="{act_sample2}"/>
      <span style="font-family:'Archivo Black';font-size:10pt;color:#149B7A;">+</span>
      <img src="{act_sample}"/>
    </div>
    <div style="font-size:7.2pt;line-height:1.36;">
      {"On Beat 2, play a 2nd Action card face-up. If you banked a card on Beat 1, turn it upright and resolve <b>BOTH cards in whichever order you choose</b> (e.g., Move into a Bank first, then immediately launch a Bank Heist before rivals react!)." if en else "Au Tour 2, jouez une 2e carte face visible. Si vous aviez stocké une carte au Tour 1, redressez-la et résolvez les <b>DEUX cartes dans l'ordre de votre choix</b> (ex. Déplacement vers une Banque, puis Braquage immédiat !)."}
    </div>
  </div>

  <div class="silence-box">
    <div class="s-h">{"STRICT SILENCE RULE — NO TABLE TALK ON CARDS!" if en else "RÈGLE DU SILENCE — AUCUN INDICE SUR VOS CARTES !"}</div>
    <p>
      {"You may banter freely about the board state, but you may <b>NEVER</b> tell or hint to your partner which card you will play, which of its 2 actions you plan to pick, your Beat-2 resolution order, or ask them to trigger an Event Symbol. Read each other's moves through pure tactical intuition!" if en else "Vous pouvez bluffer librement sur le plateau, mais vous ne pouvez <b>JAMAIS</b> indiquer ou suggérer quelle carte vous jouerez, quelle action vous choisirez, votre ordre du Tour 2, ni demander un Symbole d'Événement. Lisez le jeu de votre partenaire par pure intuition tactique !"}
    </p>
  </div>

  <div class="ftr">
    <span>{"Spread 2 · Playing a Round" if en else "Double-page 2 · Jouer une manche"}</span>
    <span class="pg-badge">4</span>
  </div>
</section>

<!-- ==================== PAGE 5: SPREAD 2 RIGHT — SYMBOLS & END OF ROUND ==================== -->
<section class="page" style="--sec:#1E5CE6">
  <div class="hdr">
    <div><span class="hdr-num">04</span><span class="hdr-title">{"Event Symbols & End of Round" if en else "Symboles & Fin de manche"}</span></div>
    <span class="hdr-kicker">{"Chaos & Surprise" if en else "Chaos & Surprise"}</span>
  </div>

  <div class="thresh-bar">
    <span>{"IMMEDIATE TRIGGER WHEN FACE-UP CARDS REACH:" if en else "DÉCLENCHEMENT IMMÉDIAT DÈS QUE LA TABLE ATTEINT :"}</span>
    <span class="th-pills"><span>{"3 (4P)" if en else "3 (4J)"}</span><span>{"4 (5P)" if en else "4 (5J)"}</span><span>{"5 (6P)" if en else "5 (6J)"}</span></span>
  </div>

  {syms_html}

  <p style="font-size:6.5pt;color:#5C5C6C;margin:0.5mm 0 2.5mm;">
    {"Each symbol can trigger <b>once per round</b>. As soon as the Nth matching card hits the table, resolve the symbol before that card's action." if en else "Chaque symbole se déclenche <b>1 fois max par manche</b>. Dès que la Nième carte identique est posée, résolvez le symbole avant son action."}
  </p>

  <div class="sec-kicker" style="--sec:#F04E3E">{"End of Round (4 Quick Steps)" if en else "Fin de manche (4 étapes rapides)"}</div>
  <div class="eor-strip">
    <div class="eor-step"><b>1. {"DISCARD" if en else "DÉFAUSSE"}</b>{"Clear all played Action cards" if en else "Défaussez les cartes jouées"}</div>
    <div class="eor-step"><b>2. {"DRAW 2" if en else "PIOCHE 2"}</b>{"Each boss draws 2 Action cards" if en else "Piochez 2 cartes Action chacun"}</div>
    <div class="eor-step"><b>3. {"REFILL" if en else "LIEUX"}</b>{"Fill any empty Bank/Casino slot" if en else "Complétez tout lieu vide"}</div>
    <div class="eor-step"><b>4. {"1 EVENT" if en else "1 ÉVÉNEMENT"}</b>{"Flip & resolve 1 Event card" if en else "Révélez 1 carte Événement"}</div>
  </div>

  <div class="sec-kicker" style="--sec:#F4C427">{"The 6 Surprise City Events" if en else "Les 6 Événements Surprise"}</div>
  <div class="evt-grid">
    {evt_cards_html}
  </div>

  <div class="ftr">
    <span>{"Spread 2 · Symbols & Events" if en else "Double-page 2 · Symboles & Événements"}</span>
    <span class="pg-badge">5</span>
  </div>
</section>

<!-- ==================== PAGE 6: SPREAD 3 LEFT — THE 7 ACTIONS ==================== -->
<section class="page" style="--sec:#149B7A">
  <div class="hdr">
    <div><span class="hdr-num">05</span><span class="hdr-title">{"The 7 Actions" if en else "Les 7 Actions"}</span></div>
    <span class="hdr-kicker">{"1 Solo · 6 Team-Shared" if en else "1 Solo · 6 En Équipe"}</span>
  </div>

  <div class="sec-kicker" style="--sec:#F4C427">{"Solo Action — Active Player Only" if en else "Action Solo — Joueur Actif Uniquement"}</div>
  <div class="solo-banner">
    <img src="{ic['action_move']}"/>
    <div>
      <div style="font-family:'Archivo Black';font-size:9pt;">{"MOVE" if en else "DÉPLACEMENT"} <span class="solo-tag">{"PLAYER ONLY · ANY TILE" if en else "JOUEUR SEUL · TOUTE CASE"}</span></div>
      <p style="font-size:7.2pt;margin-top:0.8mm;">
        {"Reposition <b>ALL</b> of your own Gangster pawns to any tiles on the 8×6 city grid (no movement distance limit). Teammates do <b>NOT</b> move." if en else "Repositionnez <b>TOUS</b> vos propres pions malfrats sur n'importe quelles cases du plateau 8×6 (sans limite de distance). Vos coéquipiers ne bougent <b>PAS</b>."}
      </p>
    </div>
  </div>

  <div class="sec-kicker">{"Team-Shared Actions — Your Entire Syndicate Resolves!" if en else "Actions d'Équipe — Tout votre syndicat en profite !"}</div>
  <div class="act-grid">
    {team_actions_html}
  </div>

  <div class="wh-box">
    <div style="font-size:7pt;line-height:1.34;">
      <b style="font-family:'Archivo Black';font-size:7.5pt;display:block;margin-bottom:0.5mm;">{"WAREHOUSE STORAGE RULE (CAPACITY 3)" if en else "RÈGLE DES ENTREPÔTS (CAPACITÉ 3)"}</b>
      {"Each Warehouse holds up to <b>3 tokens</b> (any mix of Drugs, Weapons, Hostages). If all your Warehouses are full, you still gain track points or Corruption, but surplus tokens are discarded." if en else "Chaque Entrepôt stocke jusqu'à <b>3 jetons</b> (Drogues, Armes, Otages au choix). S'ils sont pleins, vous gagnez quand même les points de piste / Corruption."}
    </div>
    <div class="wh-slots">
      <div class="wh-slot"><img src="{ic['tok_drug']}"/></div>
      <div class="wh-slot"><img src="{ic['tok_weapon']}"/></div>
      <div class="wh-slot"><img src="{ic['tok_hostage']}"/></div>
    </div>
  </div>

  <div class="ftr">
    <span>{"Spread 3 · Actions" if en else "Double-page 3 · Actions"}</span>
    <span class="pg-badge">6</span>
  </div>
</section>

<!-- ==================== PAGE 7: SPREAD 3 RIGHT — HEISTS, ELECTIONS & VICTORY ==================== -->
<section class="page" style="--sec:#149B7A">
  <div class="hdr">
    <div><span class="hdr-num">06</span><span class="hdr-title">{"Heists, Elections & Victory" if en else "Braquages, Élections & Victoire"}</span></div>
    <span class="hdr-kicker">{"Conquest & Power" if en else "Conquête & Pouvoir"}</span>
  </div>

  <div class="sec-kicker" style="--sec:#F04E3E">{"Bank Heists & Casino Takeovers" if en else "Braquages de Banques & Prises de Casinos"}</div>
  <div class="heist-wrap">
    <img src="{big_bank}" class="heist-tile"/>
    <ul class="heist-pts">
      <li><b>{"Headcount:" if en else "Effectif :"}</b> {"Your team needs ≥1 pawn on the venue — <b>ALL pawns there (even rivals!)</b> count toward the pawn cost." if en else "Il faut ≥1 pion de votre équipe sur place — <b>TOUS les pions présents (même rivaux !)</b> comptent."}</li>
      <li><b>{"Team Cost Split:" if en else "Coût partagé :"}</b> {"Teammates freely split Weapons/Drugs track points, Corruption, and stored tokens to pay the icons." if en else "L'équipe répartit librement les points Armes/Drogue, la Corruption et les jetons à payer."}</li>
      <li><b>{"Reward & Refill:" if en else "Récompense & Suite :"}</b> {"Flip the tile to claim its reward, choose the replacement Tier (1–3), then <b>relocate ALL pawns</b> off that tile!" if en else "Retournez la récompense, choisissez le remplacement (Niv. 1–3) et <b>déplacez TOUS les pions</b> hors de la case !"}</li>
    </ul>
  </div>

  <div class="sec-kicker" style="--sec:#1E5CE6">{"Blind-Bid City Hall Elections (Strict Order: 1 → 2 → 3)" if en else "Élections secrètes à l'Hôtel de Ville (Ordre : 1 → 2 → 3)"}</div>
  <p style="font-size:7pt;margin-bottom:1.5mm;">
    {"For each role in order, every player secretly hides 0+ Corruption tokens in their fist and reveals simultaneously. <b>ALL bid tokens are discarded!</b> Highest team total wins and assigns the role to any teammate (ties leave the seat vacant)." if en else "Pour chaque rôle, misez secrètement 0+ jetons Corruption en poing fermé puis révélez simultanément. <b>TOUS les jetons misés sont défaussés !</b> L'équipe gagnante attribue le rôle au coéquipier voulu (égalité = vacant)."}
  </p>

  <div class="roles-grid">
    <div class="role-mini" style="--rc:#F4C427">
      <img src="{roles_art['mayor']}"/>
      <div class="role-mini-b">
        <div class="role-mini-t">{"1. THE MAYOR" if en else "1. LE MAIRE"}</div>
        <div class="role-mini-d">{"On election: Randomly replace 1 secret objective of any player (same pile A or B)." if en else "À son élection : remplace au hasard 1 objectif d'un joueur (même pile A/B)."}</div>
      </div>
    </div>
    <div class="role-mini" style="--rc:#1E5CE6">
      <img src="{roles_art['commissioner']}"/>
      <div class="role-mini-b">
        <div class="role-mini-t">{"2. COMMISSIONER" if en else "2. COMMISSAIRE"}</div>
        <div class="role-mini-d">{"On election: Seize control of ALL buildings owned by one chosen player." if en else "À son élection : confisque TOUS les bâtiments d'un joueur au choix."}</div>
      </div>
    </div>
    <div class="role-mini" style="--rc:#F04E3E">
      <img src="{roles_art['godfather']}"/>
      <div class="role-mini-b">
        <div class="role-mini-t">{"3. GODFATHER" if en else "3. LE PARRAIN"}</div>
        <div class="role-mini-d">{"While holding role: Gain +1 bonus Gangster pawn (max 5). Lost if unseated." if en else "Tant que détenu : +1 pion malfrat bonus (max 5). Perdu si détrôné."}</div>
      </div>
    </div>
  </div>

  <div class="win-banner">
    <div class="w-h">{"SECRET REVEAL & INSTANT TEAM VICTORY" if en else "RÉVÉLATION SECRÈTE & VICTOIRE IMMÉDIATE"}</div>
    <p>
      {"<b>1. Peek at Partner:</b> The instant YOU fulfill BOTH of your secret objectives, you may secretly view your teammate's objectives and help push them over the finish line.<br/><b>2. Win Immediately:</b> The first syndicate where <b>EVERY member simultaneously fulfills both objectives</b> wins Cartel City on the spot!" if en else "<b>1. Voir votre partenaire :</b> Dès que VOUS remplissez vos DEUX objectifs, vous pouvez secrètement regarder ceux de votre partenaire pour l'aider à conclure.<br/><b>2. Victoire immédiate :</b> La première équipe dont <b>TOUS les membres remplissent simultanément leurs deux objectifs</b> remporte aussitôt la partie !"}
    </p>
  </div>

  <div class="ftr">
    <span>{"Spread 3 · Conquest & Victory" if en else "Double-page 3 · Conquête & Victoire"}</span>
    <span class="pg-badge">7</span>
  </div>
</section>

<!-- ==================== PAGE 8: BACK COVER QUICK REFERENCE ==================== -->
<section class="page" style="--sec:#16161B">
  <div class="hdr">
    <div><span class="hdr-num" style="color:#F04E3E">★</span><span class="hdr-title">{"Tabletop Quick Reference" if en else "Aide de jeu rapide"}</span></div>
    <span class="hdr-kicker">{"Keep Face-Up" if en else "Garder visible"}</span>
  </div>

  <div class="sec-kicker" style="--sec:#F04E3E">{"Round Flow" if en else "Séquence de manche"}</div>
  <div class="timeline" style="margin-bottom:3.5mm;">
    <div class="tl-box" style="--c:#F04E3E;padding:1.8mm 2mm;">
      <div class="tl-k">{"1. BEAT 1" if en else "1. TOUR 1"}</div>
      <div class="tl-d" style="font-size:6.3pt;">{"Play 1 card Vertical (now) OR Horizontal (bank)" if en else "1 carte Verticale (direct) OU Horizontale (stock)"}</div>
    </div>
    <div class="tl-arr">→</div>
    <div class="tl-box" style="--c:#1E5CE6;padding:1.8mm 2mm;">
      <div class="tl-k">{"2. BEAT 2" if en else "2. TOUR 2"}</div>
      <div class="tl-d" style="font-size:6.3pt;">{"Play 2nd card (+ banked card in chosen order)" if en else "2e carte (+ carte stockée dans l'ordre voulu)"}</div>
    </div>
    <div class="tl-arr">→</div>
    <div class="tl-box" style="--c:#149B7A;padding:1.8mm 2mm;">
      <div class="tl-k">{"3. END OF ROUND" if en else "3. FIN DE MANCHE"}</div>
      <div class="tl-d" style="font-size:6.3pt;">{"Discard · Draw 2 · Refill venues · Flip 1 Event" if en else "Défausse · Pioche 2 · Lieux · 1 Événement"}</div>
    </div>
  </div>

  <div class="sec-kicker" style="--sec:#149B7A">{"The 7 Actions" if en else "Les 7 Actions"}</div>
  <table class="qr-table">
    <thead>
      <tr>
        <th style="width:9mm;"></th>
        <th>{"Action" if en else "Action"}</th>
        <th>{"Scope" if en else "Portée"}</th>
        <th>{"Where" if en else "Lieu"}</th>
        <th>{"Effect" if en else "Effet"}</th>
      </tr>
    </thead>
    <tbody>
      {qr_rows_html}
    </tbody>
  </table>

  <div class="sec-kicker" style="--sec:#1E5CE6">{"Event Symbols — Trigger at 3 (4P) · 4 (5P) · 5 (6P)" if en else "Symboles — Déclenche à 3 (4J) · 4 (5J) · 5 (6J)"}</div>
  <div class="qr-syms">
    <div class="qr-sym-box" style="--sc:#F04E3E"><img src="{ic['symbol_dynamite']}"/><b>DYNAMITE</b><span>{"Destroy 1 foe bldg" if en else "Détruit 1 bât."}</span></div>
    <div class="qr-sym-box" style="--sc:#F4C427"><img src="{ic['symbol_vehicle']}"/><b>{"VEHICLE" if en else "VÉHICULE"}</b><span>{"Move all pawns" if en else "Déplace pions"}</span></div>
    <div class="qr-sym-box" style="--sc:#F04E3E"><img src="{ic['symbol_war']}"/><b>{"WAR" if en else "GUERRE"}</b><span>{"-2 foe Corrupt" if en else "-2 Corr. rival"}</span></div>
    <div class="qr-sym-box" style="--sc:#1E5CE6"><img src="{ic['symbol_elections']}"/><b>{"ELECTIONS" if en else "ÉLECTIONS"}</b><span>{"Mayor→Comm→Godf" if en else "Maire→Comm→Parr"}</span></div>
    <div class="qr-sym-box" style="--sc:#149B7A"><img src="{ic['symbol_reroll']}"/><b>{"REROLL" if en else "RELANCE"}</b><span>{"Discard & redraw" if en else "Défausse/pioche"}</span></div>
  </div>

  <div class="panel" style="--sh:#F4C427;font-size:7pt;">
    <b>{"VENUE COSTS AT A GLANCE:" if en else "COÛTS DES LIEUX EN UN COUP D'ŒIL :"}</b>
    {" Tier 1 = 2 Pawns · 2 Wpn/Drg   |   Tier 2 = 3 Pawns · 4 Wpn/Drg · 2 Corr   |   Tier 3 (Big Bank / Big Jack) = 4 Pawns · 7 Wpn/Drg · 4 Corr · 1 Stored Token." if en else " Niv. 1 = 2 Pions · 2 Arm/Drg   |   Niv. 2 = 3 Pions · 4 Arm/Drg · 2 Corr   |   Niv. 3 (Big Bank / Big Jack) = 4 Pions · 7 Arm/Drg · 4 Corr · 1 Jeton stocké."}
  </div>

  <div class="colophon">
    <img src="{logo}"/>
    <div class="colophon-txt">
      {"CARTEL CITY · RISOGRAPH EDITION" if en else "CARTEL CITY · ÉDITION RISOGRAPHIE"}<br/>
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
            print(f"  [8-PAGE EDITORIAL RULEBOOK OK] {out_pdf}")
        browser.close()


if __name__ == "__main__":
    main()
