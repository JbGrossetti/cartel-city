#!/usr/bin/env python3
"""
Cartel City — Commercial Retail Print-on-Demand & PnP Generator v4 (300 DPI + 3mm Bleed)
Brand Direction: LOGO 2A (Crown-A CARTEL CITY) x DIRECTION 1 (Risograph Heist Pop — Mucho Barcelona x Saul Bass)
Board Game UI/UX Upgrades (v4):
  - Action Cards: Fanned-hand Top-Left Dual-Action + Event Symbol Corner Index + Beat-1 Vertical/Horizontal cue
  - Objectives (14) & Events (6): 100% bespoke Saul Bass Risograph illustrations (zero duplicate card art!)
  - Venue Tiles (12 Banks + 12 Casinos): Scannable Iconographic Cost Chips + Epic Tier-3 Big Bank/Big Jack art banners
  - Folding Board: Track Icons, 5-Symbol Trigger Legend Bar, Residence Mansion emblems, Bank/Casino watermarks, A-H/1-6 coords
  - Complete Retail Components: Box Front + Box Back, 12 Track Markers, Pizza First-Player Token, 3 Syndicate Team Cards, Color-blind Player Shapes
  - Illustrated 6-Page Agency Rulebook PDF (with Turn Diagrams, Icon Grids, Role Portraits & Board Setup Diagram)
  - Print-and-Play (PnP) Ready A4 Cut-Sheet PDF with crop marks for immediate home/print-shop prototyping
"""

import math
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = "/home/antigravity/cartel-city"
OUT_ROOT = os.path.join(BASE_DIR, "print-kit")
ART_RISO = os.path.join(BASE_DIR, "assets/art_riso")
ICONS_RISO = os.path.join(BASE_DIR, "assets/icons_riso")
FONTS_DIR = os.path.join(BASE_DIR, "assets/fonts")

LOGO_RISO = os.path.join(ART_RISO, "logo_2a_riso.png")
LOGO_INK = os.path.join(ART_RISO, "logo_2a_ink.png")
LOGO_CREAM = os.path.join(ART_RISO, "logo_2a_cream.png")

FONT_DISPLAY = os.path.join(FONTS_DIR, "ArchivoBlack-Regular.ttf")
FONT_BODY_REG = os.path.join(FONTS_DIR, "SpaceGrotesk-Regular.ttf")
FONT_BODY_MED = os.path.join(FONTS_DIR, "SpaceGrotesk-Medium.ttf")
FONT_BODY_BOLD = os.path.join(FONTS_DIR, "SpaceGrotesk-Bold.ttf")

# 300 DPI Commercial Print Specs (including 3mm / 35px bleed on all 4 edges)
BLEED = 35
SAFE = 71
POKER_W, POKER_H = 822, 1122
SQUARE_W, SQUARE_H = 822, 822
TAROT_W, TAROT_H = 898, 1488
TILE_W, TILE_H = 520, 520
TOKEN_W, TOKEN_H = 350, 350
BOARD_W, BOARD_H = 5400, 3780
BOX_W, BOX_H = 3071, 3071
BOOK_W, BOOK_H = 1819, 2551

# v9 M4 Luis Barragán Modernist Atlas Palette
C_PAPER = (239, 231, 216)       # Archival Limestone paper (#EFE7D8)
C_CARD = (250, 246, 238)        # Crisp Warm Cotton panel (#FAF6EE)
C_PAPER_DARK = (223, 209, 184)  # Sandstone Avenue (#DFD1B8)
C_INK = (30, 23, 21)            # Espresso Ink (#1E1715)
C_INK_SOFT = (94, 80, 73)       # Muted Umber
C_CORAL = (142, 30, 41)         # Barragán Oxblood Crimson — Banks / Weapons (#8E1E29)
C_COBALT = (50, 74, 84)         # Deep Mineral Slate — Plaza Central / Casinos (#324A54)
C_PINK = (226, 82, 143)         # Iconic Bougainvillea Pink — Plaza Accent / Drugs (#E2528F)
C_MUSTARD = (233, 166, 59)      # Sunburst Apricot — Haciendas / Gold (#E9A63B)
C_TEAL = (78, 154, 168)         # Azul Pool — Team / Build / Harbor (#4E9AA8)

# 6 Harmonious Barragán Player Colors + Color-Blind-Safe Geometric Shape Badges
PLAYER_COLORS = [
    ("crimson", C_CORAL, {"en": "Oxblood", "fr": "Bordeaux"}, "circle"),
    ("cobalt", C_PINK, {"en": "Bougainvillea", "fr": "Bougainvillier"}, "square"),
    ("amber", C_MUSTARD, {"en": "Apricot", "fr": "Abricot"}, "triangle"),
    ("emerald", C_TEAL, {"en": "Azul Pool", "fr": "Bleu Piscine"}, "diamond"),
    ("magenta", C_COBALT, {"en": "Mineral Slate", "fr": "Ardoise"}, "star"),
    ("lime", (184, 107, 67), {"en": "Terracotta", "fr": "Terre Cuite"}, "cross"),
]

TEAMS = [
    ("sinaloa", C_CORAL, {"en": "SINALOA SYNDICATE", "fr": "SYNDICAT SINALOA"}, {"en": "Sit OPPOSITE your partner. Never hint at card order, actions, or symbols!", "fr": "Asseyez-vous FACE à votre partenaire. Ne donnez jamais d'indices sur vos cartes !"}, "riso_bank_heist.png"),
    ("medellin", C_PINK, {"en": "MEDELLÍN CARTEL", "fr": "CARTEL DE MEDELLÍN"}, {"en": "Sit OPPOSITE your partner. Never hint at card order, actions, or symbols!", "fr": "Asseyez-vous FACE à votre partenaire. Ne donnez jamais d'indices sur vos cartes !"}, "riso_casino_caper.png"),
    ("juarez", C_TEAL, {"en": "JUÁREZ BROTHERHOOD", "fr": "CONFRÉRIE JUÁREZ"}, {"en": "Sit OPPOSITE your partner (6-Player Mode). Silent tactical coordination!", "fr": "Asseyez-vous FACE à votre partenaire (Mode 6 joueurs). Coordination silencieuse !"}, "riso_city_chaos.png"),
]

ACTION_META = {
    "move": {"en": "MOVE", "fr": "DÉPLACEMENT", "scope": {"en": "PLAYER ONLY", "fr": "JOUEUR SEUL"}, "color": C_MUSTARD},
    "build": {"en": "BUILD", "fr": "CONSTRUCTION", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": C_TEAL},
    "heist": {"en": "BANK HEIST", "fr": "BRAQUAGE", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": C_CORAL},
    "casino": {"en": "CASINO", "fr": "CASINO", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": C_PINK},
    "produce": {"en": "PRODUCE", "fr": "PRODUCTION", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": C_COBALT},
    "sell": {"en": "SELL", "fr": "VENTE", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": C_TEAL},
    "kidnap": {"en": "KIDNAP", "fr": "ENLÈVEMENT", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": C_CORAL},
}

SYMBOL_META = {
    "dynamite": {"en": "DYNAMITE", "fr": "DYNAMITE", "desc": {"en": "Destroy 1 enemy building", "fr": "Détruisez 1 bâtiment adverse"}, "color": C_CORAL},
    "vehicle": {"en": "FAST VEHICLE", "fr": "VÉHICULE RAPIDE", "desc": {"en": "Move all your pawns", "fr": "Déplacez vos personnages"}, "color": C_MUSTARD},
    "war": {"en": "CARTEL WAR", "fr": "GUERRE", "desc": {"en": "Strip 2 Corruption from foe", "fr": "Retirez 2 Corruption à un rival"}, "color": C_CORAL},
    "elections": {"en": "ELECTIONS", "fr": "ÉLECTIONS", "desc": {"en": "Trigger City Hall Elections", "fr": "Déclenche les Élections"}, "color": C_COBALT},
    "reroll": {"en": "REROLL", "fr": "RELANCE", "desc": {"en": "Discard & redraw any cards", "fr": "Défaussez & repiochez"}, "color": C_TEAL},
}

# All 14 Objectives now map to bespoke, unmistakable Saul Bass Risograph illustrations + target badges!
OBJECTIVES = [
    ("A_01", "A", "×7", {"en": "Ransom Empire", "fr": "Empire des Otages"}, {"en": "Store 7 Hostage tokens in your warehouses.", "fr": "Avoir 7 jetons Otage stockés dans vos entrepôts."}, "riso_obj_hostages.png"),
    ("A_02", "A", "×6", {"en": "White Gold Stash", "fr": "Stock de Drogue"}, {"en": "Store 6 Drug tokens in your warehouses.", "fr": "Avoir 6 jetons Drogue stockés dans vos entrepôts."}, "riso_obj_drug_stash.png"),
    ("A_03", "A", "×6", {"en": "Secret Armory", "fr": "Arsenal Secret"}, {"en": "Store 6 Weapon tokens in your warehouses.", "fr": "Avoir 6 jetons Arme stockés dans vos entrepôts."}, "riso_obj_armory.png"),
    ("A_04", "A", "×10", {"en": "Untouchable", "fr": "Intouchable"}, {"en": "Hold 10 Corruption tokens in your reserve.", "fr": "Réunir 10 jetons Corruption."}, "riso_role_godfather.png"),
    ("A_05", "A", "10", {"en": "Kingpin of Narco", "fr": "Baron de la Drogue"}, {"en": "Reach level 10 on the Drugs track.", "fr": "Atteindre 10 sur la piste de Drogue."}, "riso_obj_narco_kingpin.png"),
    ("A_06", "A", "10", {"en": "Warlord", "fr": "Seigneur de Guerre"}, {"en": "Reach level 10 on the Weapons track.", "fr": "Atteindre 10 sur la piste des Armes."}, "riso_obj_warlord.png"),
    ("A_07", "A", "2·2·1", {"en": "Full Supply Chain", "fr": "Trafic Diversifié"}, {"en": "Store at least 2 Drugs, 2 Weapons, and 1 Hostage.", "fr": "Stocker au moins 2 Drogues, 2 Armes et 1 Otage."}, "riso_obj_supply_chain.png"),
    ("B_01", "B", "ROLE", {"en": "City Hall", "fr": "Devenir le Maire"}, {"en": "Hold the Mayor role.", "fr": "Détenir le rôle du Maire."}, "riso_role_mayor.png"),
    ("B_02", "B", "ROLE", {"en": "Dirty Badge", "fr": "Devenir le Commissaire"}, {"en": "Hold the Commissioner role.", "fr": "Détenir le rôle du Commissaire."}, "riso_role_commissioner.png"),
    ("B_03", "B", "ROLE", {"en": "Crown of Steel", "fr": "Devenir le Parrain"}, {"en": "Hold the Godfather role.", "fr": "Détenir le rôle du Parrain."}, "riso_role_godfather.png"),
    ("B_04", "B", "×3", {"en": "Neon Strip Monopoly", "fr": "Contrôler 3 Casinos"}, {"en": "Your team controls 3 Casinos of any tier.", "fr": "Contrôler 3 casinos (en équipe)."}, "riso_casino_caper.png"),
    ("B_05", "B", "T3", {"en": "Take the Big Jack", "fr": "Contrôler un Big Jack"}, {"en": "Your team controls a Tier 3 Big Jack Casino.", "fr": "Contrôler un Big Jack — casino niveau 3 (en équipe)."}, "riso_venue_big_jack.png"),
    ("B_06", "B", "T3", {"en": "Crack the Big Bank", "fr": "Braquer une Big Bank"}, {"en": "Your team robs a Tier 3 Big Bank.", "fr": "Braquer une Big Bank — banque niveau 3 (en équipe)."}, "riso_venue_big_bank.png"),
    ("B_07", "B", "×3", {"en": "Vault Breakers", "fr": "Braquer 3 Banques"}, {"en": "Your team robs 3 Banks of any tier.", "fr": "Braquer 3 banques (en équipe)."}, "riso_bank_heist.png"),
]

# Structured cost chips for tabletop iconography: list of (icon_name, qty_label, sub_label_en, sub_label_fr)
BANK_COSTS = {
    1: [("action_move", "2", "PAWNS", "PIONS"), ("tok_weapon", "2", "WEAPONS", "ARMES")],
    2: [("action_move", "3", "PAWNS", "PIONS"), ("tok_weapon", "4", "WEAPONS", "ARMES"), ("tok_corruption", "2", "CORRUPT", "CORRUPT")],
    3: [("action_move", "4", "PAWNS", "PIONS"), ("tok_weapon", "7", "WEAPONS", "ARMES"), ("tok_corruption", "4", "CORRUPT", "CORRUPT"), ("bld_warehouse", "1", "WPN TOK", "JET. ARME")],
}

CASINO_COSTS = {
    1: [("action_move", "2", "PAWNS", "PIONS"), ("tok_drug", "2", "DRUGS", "DROGUE")],
    2: [("action_move", "3", "PAWNS", "PIONS"), ("tok_drug", "4", "DRUGS", "DROGUE"), ("tok_corruption", "2", "CORRUPT", "CORRUPT")],
    3: [("action_move", "4", "PAWNS", "PIONS"), ("tok_drug", "7", "DRUGS", "DROGUE"), ("tok_corruption", "4", "CORRUPT", "CORRUPT"), ("bld_warehouse", "1", "DRG TOK", "JET. DRG")],
}

BANKS = [
    ("bank_1a", 1, {"en": "Corner Credit Union", "fr": "Caisse de Quartier"}, {"en": "+2 Drugs\n+2 Corruption", "fr": "+2 Drogue\n+2 Corruption"}),
    ("bank_1b", 1, {"en": "Harbor Savings", "fr": "Banque du Port"}, {"en": "1 Free Warehouse\n+2 Drugs", "fr": "1 Entrepôt gratuit\n+2 Drogue"}),
    ("bank_1c", 1, {"en": "Metro Trust", "fr": "Crédit Métro"}, {"en": "1 Free Drug Lab\n+2 Corruption", "fr": "1 Labo Drogue gratuit\n+2 Corruption"}),
    ("bank_1d", 1, {"en": "Municipal Vault", "fr": "Coffre Municipal"}, {"en": "+4 Corruption", "fr": "+4 Corruption"}),
    ("bank_2a", 2, {"en": "Banco Central", "fr": "Banco Central"}, {"en": "+5 Drugs\n+2 Corruption", "fr": "+5 Drogue\n+2 Corruption"}),
    ("bank_2b", 2, {"en": "Armored Clearinghouse", "fr": "Banque Blindée"}, {"en": "1 Warehouse + 1 Factory\n+3 Drugs", "fr": "1 Entrepôt + 1 Usine\n+3 Drogue"}),
    ("bank_2c", 2, {"en": "Pacific Bullion", "fr": "Réserve Pacifique"}, {"en": "2 Free Buildings (Choice)\n+2 Drugs", "fr": "2 Bâtiments au choix\n+2 Drogue"}),
    ("bank_2d", 2, {"en": "Offshore Exchange", "fr": "Banque Offshore"}, {"en": "+6 Corruption\n+2 Drugs", "fr": "+6 Corruption\n+2 Drogue"}),
    ("bank_3a", 3, {"en": "BIG BANK · Federal Reserve", "fr": "BIG BANK · Réserve Fédérale"}, {"en": "Jump to 10 on DRUGS Track\n+6 Corruption", "fr": "Passez à 10 sur la piste DROGUE\n+6 Corruption"}),
    ("bank_3b", 3, {"en": "BIG BANK · Sovereign Vault", "fr": "BIG BANK · Coffre Souverain"}, {"en": "Claim Any 1 Election Role\n+4 Drugs", "fr": "Prenez 1 Rôle au choix\n+4 Drogue"}),
    ("bank_3c", 3, {"en": "BIG BANK · Gold Depository", "fr": "BIG BANK · Dépôt d'Or"}, {"en": "Fill ALL your Warehouses\n(+Track / Corruption bonuses)", "fr": "Remplissez tous vos entrepôts\n(+Bonus pistes / corruption)"}),
    ("bank_3d", 3, {"en": "BIG BANK · Cartel Treasury", "fr": "BIG BANK · Trésor du Cartel"}, {"en": "Claim 1 Extra Bank/Casino (Tier 1–2)\n+3 Corruption", "fr": "Prenez 1 Banque/Casino (Niv. 1–2)\n+3 Corruption"}),
]

CASINOS = [
    ("casino_1a", 1, {"en": "El Dorado Lounge", "fr": "Salon El Dorado"}, {"en": "+2 Weapons\n+2 Corruption", "fr": "+2 Armes\n+2 Corruption"}),
    ("casino_1b", 1, {"en": "Velvet Dice Club", "fr": "Club Velours"}, {"en": "1 Free Warehouse\n+2 Weapons", "fr": "1 Entrepôt gratuit\n+2 Armes"}),
    ("casino_1c", 1, {"en": "Neon Roulette", "fr": "Roulette Néon"}, {"en": "1 Free Weapons Factory\n+2 Corruption", "fr": "1 Usine Armes gratuite\n+2 Corruption"}),
    ("casino_1d", 1, {"en": "Midnight Poker Den", "fr": "Cercle de Minuit"}, {"en": "+4 Corruption", "fr": "+4 Corruption"}),
    ("casino_2a", 2, {"en": "Grand Mirage Palace", "fr": "Palais Grand Mirage"}, {"en": "+5 Weapons\n+2 Corruption", "fr": "+5 Armes\n+2 Corruption"}),
    ("casino_2b", 2, {"en": "Aztec Crown Resort", "fr": "Couronne Aztèque"}, {"en": "1 Warehouse + 1 Drug Lab\n+3 Weapons", "fr": "1 Entrepôt + 1 Labo\n+3 Armes"}),
    ("casino_2c", 2, {"en": "La Santa Royale", "fr": "La Santa Royale"}, {"en": "2 Free Buildings (Choice)\n+2 Weapons", "fr": "2 Bâtiments au choix\n+2 Armes"}),
    ("casino_2d", 2, {"en": "Golden Flamingo", "fr": "Flamant d'Or"}, {"en": "+6 Corruption\n+2 Weapons", "fr": "+6 Corruption\n+2 Armes"}),
    ("casino_3a", 3, {"en": "BIG JACK · Imperial Strip", "fr": "BIG JACK · Impérial"}, {"en": "Jump to 10 on WEAPONS Track\n+6 Corruption", "fr": "Passez à 10 sur la piste ARMES\n+6 Corruption"}),
    ("casino_3b", 3, {"en": "BIG JACK · Diamond Bellagio", "fr": "BIG JACK · Diamant"}, {"en": "Claim Any 1 Election Role\n+4 Weapons", "fr": "Prenez 1 Rôle au choix\n+4 Armes"}),
    ("casino_3c", 3, {"en": "BIG JACK · Syndicate Penthouse", "fr": "BIG JACK · Penthouse"}, {"en": "Sell ALL Team Stock Immediately\nat +2 pts per token", "fr": "Vendez tout le stock équipe\nà +2 pts par jeton"}),
    ("casino_3d", 3, {"en": "BIG JACK · High Roller Citadel", "fr": "BIG JACK · Citadelle"}, {"en": "Claim 1 Extra Casino/Bank (Tier 1–2)\n+3 Corruption", "fr": "Prenez 1 Casino/Banque (Niv. 1–2)\n+3 Corruption"}),
]

# All 6 Events now have their own bespoke Risograph illustration!
EVENTS = [
    ("01_economic_crisis", {"en": "Economic Crisis", "fr": "Crise économique"}, {"en": "Every player gains +1 Gangster pawn (maximum 4, or 5 for Godfather).", "fr": "Chaque joueur gagne 1 pion malfrat supplémentaire (max 4, ou 5 pour le Parrain)."}, "riso_evt_economic_crisis.png"),
    ("02_construction_boom", {"en": "Construction Boom", "fr": "Vague de construction"}, {"en": "Every player builds 1 building of their choice for free on any empty plot.", "fr": "Chaque joueur construit gratuitement 1 bâtiment de son choix sur une case vide."}, "riso_evt_construction_boom.png"),
    ("03_friendly_negotiation", {"en": "Friendly Negotiation", "fr": "Négociation à l'amiable"}, {"en": "Each player may discard any number of cards and draw back up to 6.", "fr": "Chaque joueur peut défausser autant de cartes qu'il veut et repiocher jusqu'à 6."}, "riso_evt_negotiation.png"),
    ("04_season_change", {"en": "Change of Season", "fr": "Changement de saison"}, {"en": "Reshuffle the entire Event discard pile back into the Event deck.", "fr": "Mélangez toute la pile de défausse d'événements dans la pioche."}, "riso_evt_season_change.png"),
    ("05_weekend", {"en": "Cartel Weekend", "fr": "Week-end"}, {"en": "All players immediately reposition all of their pawns anywhere on the city grid.", "fr": "Tous les joueurs peuvent immédiatement déplacer tous leurs personnages."}, "riso_evt_weekend.png"),
    ("06_elections", {"en": "Snap Elections", "fr": "Élections"}, {"en": "City Hall is up for grabs! Immediately resolve a full blind-bid Election phase.", "fr": "Une phase complète d'élections à enchères secrètes se déclenche immédiatement."}, "riso_evt_snap_elections.png"),
]

ROLES = [
    ("mayor", {"en": "THE MAYOR", "fr": "LA MAIRE"}, {"en": "On election: Randomly replace 1 incomplete secret objective of any player (same pile A or B).", "fr": "À son élection : remplace au hasard 1 objectif non accompli d'un joueur (même pile A ou B)."}, "riso_role_mayor.png"),
    ("commissioner", {"en": "THE COMMISSIONER", "fr": "LA COMMISSAIRE"}, {"en": "On election: Build 1 new Warehouse on any empty lot, filled with 3 tokens of your choice (Drugs, Weapons, or Hostages).", "fr": "À son élection : construisez 1 nouvel Entrepôt sur une case vide, rempli de 3 jetons au choix (Drogue, Armes ou Otages)."}, "riso_role_commissioner.png"),
    ("godfather", {"en": "THE GODFATHER", "fr": "LE PARRAIN"}, {"en": "While holding this role: Gain +1 bonus Gangster pawn (up to 5 max). Lost if unseated.", "fr": "Reçoit 1 pion malfrat supplémentaire (max 5) tant que vous détenez ce rôle."}, "riso_role_godfather.png"),
]

_ICON_CACHE = {}

def get_icon(name: str, size: int) -> Image.Image:
    key = (name, size)
    if key not in _ICON_CACHE:
        im = Image.open(os.path.join(ICONS_RISO, f"{name}.png")).convert("RGBA")
        _ICON_CACHE[key] = im.resize((size, size), Image.Resampling.LANCZOS)
    return _ICON_CACHE[key]


def f_disp(size):
    return ImageFont.truetype(FONT_DISPLAY, size)


def f_body(size, weight="reg"):
    p = FONT_BODY_BOLD if weight == "bold" else (FONT_BODY_MED if weight == "med" else FONT_BODY_REG)
    return ImageFont.truetype(p, size)


def paste_logo(img: Image.Image, target_w: int, cx: int, cy: int, variant="riso"):
    path = LOGO_RISO if variant == "riso" else (LOGO_CREAM if variant == "cream" else LOGO_INK)
    logo = Image.open(path).convert("RGBA")
    th = int(logo.height * target_w / logo.width)
    logo = logo.resize((target_w, th), Image.Resampling.LANCZOS)
    img.paste(logo, (cx - target_w // 2, cy - th // 2), logo)


def cover_crop(im: Image.Image, tw: int, th: int, align_y: float = 0.25) -> Image.Image:
    im = im.convert("RGB")
    src_ratio = im.width / im.height
    dst_ratio = tw / th
    if src_ratio > dst_ratio:
        nh = th
        nw = int(th * src_ratio)
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - tw) // 2
        return im.crop((left, 0, left + tw, th))
    else:
        nw = tw
        nh = int(tw / src_ratio)
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        top = max(0, min(nh - th, int((nh - th) * align_y)))
        return im.crop((0, top, tw, top + th))


def contain_pad(im: Image.Image, tw: int, th: int, align_y: float = 1.0, pad_frac: float = 0.0) -> Image.Image:
    """Fit artwork cleanly inside (tw, th) without cropping away negative space, sampling its exact paper corner color."""
    im = im.convert("RGB")
    bg = im.getpixel((min(8, im.width - 1), min(8, im.height - 1)))
    canvas = Image.new("RGB", (tw, th), bg)
    avail_w = max(1, int(tw * (1.0 - 2.0 * pad_frac)))
    avail_h = max(1, int(th * (1.0 - 2.0 * pad_frac)))
    scale = min(avail_w / im.width, avail_h / im.height)
    nw = max(1, int(round(im.width * scale)))
    nh = max(1, int(round(im.height * scale)))
    im_r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (tw - nw) // 2
    y0 = int(round((th - nh) * align_y))
    canvas.paste(im_r, (x0, y0))
    return canvas


def draw_centered_text(draw, xy, text, font, fill, max_width=None, line_spacing=10):
    cx, cy = xy
    if max_width:
        lines = []
        for para in text.split("\n"):
            words = para.split(" ")
            cur = ""
            for w in words:
                test = f"{cur} {w}".strip()
                if draw.textlength(test, font=font) <= max_width:
                    cur = test
                else:
                    if cur:
                        lines.append(cur)
                    cur = w
            if cur:
                lines.append(cur)
    else:
        lines = text.split("\n")

    heights = []
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        heights.append(bb[3] - bb[1])
    total_h = sum(heights) + line_spacing * max(0, len(lines) - 1)
    y = cy - total_h / 2
    for ln, lh in zip(lines, heights):
        w = draw.textlength(ln, font=font)
        draw.text((cx - w / 2, y), ln, font=font, fill=fill)
        y += lh + line_spacing


def draw_starburst(draw, cx, cy, r_outer, r_inner, points, fill, outline=C_INK, width=4):
    pts = []
    for i in range(points * 2):
        ang = (math.pi * i) / points - math.pi / 2
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    draw.polygon(pts, fill=fill, outline=outline)
    if width > 1:
        for i in range(len(pts)):
            draw.line([pts[i], pts[(i + 1) % len(pts)]], fill=outline, width=width)


def draw_stars_row(draw, cx, cy, count, r_outer=30, r_inner=13, spacing=72, fill=C_MUSTARD, outline=C_INK, width=4):
    total_w = (count - 1) * spacing
    start_x = cx - total_w / 2
    for idx in range(count):
        draw_starburst(draw, start_x + idx * spacing, cy, r_outer, r_inner, 5, fill, outline=outline, width=width)


def draw_player_shape(draw, shape: str, cx: int, cy: int, r: int, fill, outline=C_INK, width=4):
    """Color-blind-safe geometric emblem for each of the 6 player colors."""
    if shape == "circle":
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=outline, width=width)
    elif shape == "square":
        draw.rectangle([cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2], fill=fill, outline=outline, width=width)
    elif shape == "triangle":
        pts = [(cx, cy - r), (cx + r, cy + r - 2), (cx - r, cy + r - 2)]
        draw.polygon(pts, fill=fill, outline=outline)
        for i in range(3):
            draw.line([pts[i], pts[(i + 1) % 3]], fill=outline, width=width)
    elif shape == "diamond":
        pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
        draw.polygon(pts, fill=fill, outline=outline)
        for i in range(4):
            draw.line([pts[i], pts[(i + 1) % 4]], fill=outline, width=width)
    elif shape == "star":
        draw_starburst(draw, cx, cy, r + 2, int(r * 0.48), 5, fill, outline=outline, width=width)
    else:  # cross
        t = max(4, r // 2)
        pts = [
            (cx - t, cy - r), (cx + t, cy - r), (cx + t, cy - t),
            (cx + r, cy - t), (cx + r, cy + t), (cx + t, cy + t),
            (cx + t, cy + r), (cx - t, cy + r), (cx - t, cy + t),
            (cx - r, cy + t), (cx - r, cy - t), (cx - t, cy - t),
        ]
        draw.polygon(pts, fill=fill, outline=outline)
        for i in range(len(pts)):
            draw.line([pts[i], pts[(i + 1) % len(pts)]], fill=outline, width=width)


def draw_riso_shadow_box(draw, rect, radius, fill, shadow_col=C_INK, offset=8, border_w=4):
    x0, y0, x1, y1 = rect
    draw.rounded_rectangle([x0 + offset, y0 + offset, x1 + offset, y1 + offset], radius=radius, fill=shadow_col)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=C_INK, width=border_w)


def draw_rubber_stamp(img: Image.Image, text: str, cx: int, cy: int, color=C_CORAL, angle=-7):
    stamp = Image.new("RGBA", (320, 140), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle([8, 22, 312, 118], radius=14, fill=(*C_CARD, 238), outline=(*color, 235), width=6)
    sd.rounded_rectangle([18, 32, 302, 108], radius=8, outline=(*color, 185), width=2)
    draw_centered_text(sd, (160, 70), text.upper(), f_disp(26), (*color, 240))
    rot = stamp.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    img.paste(rot, (cx - rot.width // 2, cy - rot.height // 2), rot)


def draw_halftone_band(img: Image.Image, x0, y0, x1, y1, color, step=16, r=3, alpha=56):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for yy in range(y0, y1, step):
        shift = (step // 2) if ((yy // step) % 2 == 1) else 0
        for xx in range(x0 + shift, x1, step):
            od.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(*color, alpha))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))


def draw_perforated_line(draw, x0, x1, y, color=C_INK, dash=14, gap=10, width=4):
    x = x0
    while x < x1:
        draw.line([(x, y), (min(x1, x + dash), y)], fill=color, width=width)
        x += dash + gap


def draw_riso_card_frame(img, accent=C_CORAL):
    d = ImageDraw.Draw(img)
    w, h = img.size
    d.rounded_rectangle([SAFE, SAFE, w - SAFE, h - SAFE], radius=24, outline=C_INK, width=5)
    d.line([(SAFE + 18, SAFE - 12), (SAFE + 90, SAFE - 12)], fill=accent, width=6)
    d.line([(w - SAFE - 90, h - SAFE + 12), (w - SAFE - 18, h - SAFE + 12)], fill=accent, width=6)


def build_action_deck_spec():
    symbols = ["dynamite", "vehicle", "war", "elections", "reroll"]
    move_pairs = [
        ("move", "build"), ("move", "sell"), ("move", "casino"),
        ("move", "produce"), ("move", "heist"), ("move", "kidnap"),
    ]
    tactical_pairs = [
        ("produce", "casino"), ("produce", "heist"), ("produce", "kidnap"),
        ("casino", "kidnap"), ("casino", "build"), ("heist", "build"),
        ("heist", "sell"), ("kidnap", "sell"), ("sell", "build"),
    ]
    bonus_pairs = [("move", "produce"), ("move", "heist"), ("move", "casino"), ("move", "build")]

    cards = []
    idx = 0
    for pair in move_pairs:
        for _ in range(7):
            cards.append((idx + 1, pair, symbols[idx % 5]))
            idx += 1
    for pair in tactical_pairs:
        for _ in range(4):
            cards.append((idx + 1, pair, symbols[idx % 5]))
            idx += 1
    for pair in bonus_pairs:
        cards.append((idx + 1, pair, symbols[idx % 5]))
        idx += 1
    return cards


def generate_card_back(w, h, subtitle, bg_col, accent_col):
    img = Image.new("RGB", (w, h), bg_col)
    d = ImageDraw.Draw(img)
    d.polygon([(w, 0), (w, h), (0, h)], fill=C_PAPER)
    draw_halftone_band(img, SAFE, SAFE, w - SAFE, h - SAFE, C_INK, step=22, r=3, alpha=42)
    d = ImageDraw.Draw(img)
    draw_riso_shadow_box(d, [110, h // 2 - 190, w - 110, h // 2 + 190], 28, C_CARD, shadow_col=accent_col, offset=12, border_w=6)
    paste_logo(img, w - 310, w // 2, h // 2 - 10, variant="riso")
    draw_riso_card_frame(img, accent=accent_col)
    draw_riso_shadow_box(d, [w // 2 - 190, h - 186, w // 2 + 190, h - 110], 14, C_CARD, shadow_col=C_INK, offset=5, border_w=4)
    draw_centered_text(d, (w // 2, h - 148), subtitle.upper(), f_disp(28), C_INK)
    return img


def generate_action_cards(lang: str, out_dir: str):
    """v4: Ergonomic Fanned-Hand Top-Left Index (Action1 + Action2 + Event Symbol) + Beat-1 orientation cue!"""
    os.makedirs(out_dir, exist_ok=True)
    deck = build_action_deck_spec()
    for num, (a1, a2), sym in deck:
        c1 = ACTION_META[a1]["color"]
        c2 = ACTION_META[a2]["color"]
        smeta = SYMBOL_META[sym]

        img = Image.new("RGB", (POKER_W, POKER_H), C_PAPER)
        d = ImageDraw.Draw(img)
        # Signature Diagonal Risograph Color Slash (clean negative-space paper below — zero halftone clutter!)
        d.polygon([(0, 0), (POKER_W, 0), (POKER_W, 260), (0, 520)], fill=c1)
        d.polygon([(0, 520), (POKER_W, 260), (POKER_W, POKER_H), (0, POKER_H)], fill=C_PAPER)
        # Subtle crisp diagonal overprint accent ribbon in bottom-right corner
        d.polygon([(POKER_W - 220, POKER_H), (POKER_W, POKER_H - 180), (POKER_W, POKER_H)], fill=c2)

        draw_riso_card_frame(img, accent=c2)

        # v4 ERGONOMIC FANNED-HAND TOP-LEFT INDEX PILL (Action 1 / Action 2 + Symbol)
        draw_riso_shadow_box(d, [96, 86, 360, 158], 16, C_CARD, shadow_col=C_INK, offset=4, border_w=4)
        mini_a1 = get_icon(f"action_{a1}", 50)
        mini_a2 = get_icon(f"action_{a2}", 50)
        mini_sy = get_icon(f"symbol_{sym}", 48)
        d.ellipse([108, 96, 162, 150], fill=(*c1, 255) if c1 == C_MUSTARD else C_PAPER, outline=C_INK, width=2)
        img.paste(mini_a1, (110, 98), mini_a1)
        d.text((170, 108), "/", font=f_disp(24), fill=C_INK_SOFT)
        d.ellipse([190, 96, 244, 150], fill=(*c2, 255) if c2 == C_MUSTARD else C_PAPER, outline=C_INK, width=2)
        img.paste(mini_a2, (192, 98), mini_a2)
        d.line([(256, 98), (256, 146)], fill=C_INK, width=3)
        d.ellipse([268, 96, 322, 150], fill=smeta["color"], outline=C_INK, width=2)
        d.ellipse([273, 101, 317, 145], fill=C_CARD)
        img.paste(mini_sy, (271, 99), mini_sy)
        d.text((328, 114), f"{num:02d}", font=f_body(16, "bold"), fill=C_INK_SOFT)

        # Top-Right Turn Tempo Cue Pill (v10: Play 2 cards one-by-one, choose 1 action each!)
        cue = "CHOOSE 1 · 1/TURN" if lang == "en" else "1 ACTION · 1/TOUR"
        cw = int(d.textlength(cue, font=f_body(18, "bold"))) + 26
        draw_riso_shadow_box(d, [POKER_W - 96 - cw, 98, POKER_W - 96, 146], 12, C_CARD, shadow_col=C_INK, offset=4, border_w=3)
        draw_centered_text(d, (POKER_W - 96 - cw // 2, 122), cue, f_body(18, "bold"), C_INK)

        # Two crisp offset-shadow Risograph Action Cards inside the split field
        for idx, act in enumerate([a1, a2]):
            y0 = 180 + idx * 276
            y1 = y0 + 236
            meta = ACTION_META[act]
            col = meta["color"]
            draw_riso_shadow_box(d, [102, y0, POKER_W - 102, y1], 20, C_CARD, shadow_col=C_INK, offset=9, border_w=5)
            d.rounded_rectangle([106, y0 + 4, 126, y1 - 4], radius=6, fill=col)
            ic = get_icon(f"action_{act}", 152)
            img.paste(ic, (138, (y0 + y1) // 2 - 76), ic)
            d.text((308, y0 + 50), meta[lang], font=f_disp(40), fill=C_INK)
            scope_txt = meta["scope"][lang]
            sw = int(d.textlength(scope_txt, font=f_body(22, "bold"))) + 30
            d.rounded_rectangle([308, y0 + 122, 308 + sw, y0 + 164], radius=10, fill=col, outline=C_INK, width=3)
            d.text((323, y0 + 129), scope_txt, font=f_body(22, "bold"), fill=C_CARD if col != C_MUSTARD else C_INK)

        # Sleek Black + Mustard Geometric OR / OU Connector Pill (matches New-Role minimalist restraint!)
        draw_riso_shadow_box(d, [POKER_W // 2 - 44, 412, POKER_W // 2 + 44, 460], 14, C_INK, shadow_col=C_MUSTARD, offset=5, border_w=3)
        draw_centered_text(d, (POKER_W // 2, 436), "OR" if lang == "en" else "OU", f_disp(22), C_CARD)

        # Clean perforated divider + Sleek Black-Ringed Color-Offset Event Symbol Medal
        draw_perforated_line(d, 102, POKER_W - 102, 732, color=C_INK, dash=14, gap=10, width=4)
        # Offset colored shadow circle behind pitch-black ringed white medal
        d.ellipse([196 - 78 + 8, 884 - 78 + 8, 196 + 78 + 8, 884 + 78 + 8], fill=smeta["color"])
        d.ellipse([196 - 78, 884 - 78, 196 + 78, 884 + 78], fill=C_CARD, outline=C_INK, width=7)
        sic = get_icon(f"symbol_{sym}", 108)
        img.paste(sic, (196 - 54, 884 - 54), sic)

        # Clean minimalist rules box with colored accent bar
        draw_riso_shadow_box(d, [306, 796, POKER_W - 102, 974], 16, C_CARD, shadow_col=C_INK, offset=6, border_w=4)
        d.rounded_rectangle([310, 800, 324, 970], radius=5, fill=smeta["color"])
        d.text((342, 814), smeta[lang], font=f_disp(32), fill=C_INK)
        d.text((342, 868), smeta["desc"][lang], font=f_body(23, "bold"), fill=C_INK_SOFT)
        d.text((342, 922), "Trigger: 3 (4P) · 4 (5P) · 4 (6P)" if lang == "en" else "Seuil : 3 (4J) · 4 (5J) · 4 (6J)", font=f_body(19, "bold"), fill=C_CORAL)

        img.save(os.path.join(out_dir, f"action_{num:02d}_{a1}_{a2}_{sym}.png"), dpi=(300, 300))

    generate_card_back(POKER_W, POKER_H, "ACTION", C_CORAL, C_COBALT).save(
        os.path.join(out_dir, "action_back.png"), dpi=(300, 300)
    )


def generate_objective_cards(lang: str, out_dir: str):
    """v4: Unique bespoke Saul Bass Risograph artwork on every Objective + Top-Right Target Counter Badge."""
    os.makedirs(out_dir, exist_ok=True)
    for oid, pile, badge, title, desc, art_fn in OBJECTIVES:
        accent = C_COBALT if pile == "A" else C_CORAL
        img = Image.new("RGB", (POKER_W, POKER_H), C_PAPER)
        d = ImageDraw.Draw(img)
        d.polygon([(0, 0), (POKER_W, 0), (POKER_W, 185), (0, 295)], fill=accent)

        art = cover_crop(Image.open(os.path.join(ART_RISO, art_fn)), POKER_W - 210, 460, 0.30)
        draw_riso_shadow_box(d, [105, 175, POKER_W - 105, 635], 18, C_CARD, shadow_col=C_INK, offset=10, border_w=5)
        img.paste(art, (105, 175))
        d.rounded_rectangle([105, 175, POKER_W - 105, 635], radius=18, outline=C_INK, width=5)

        draw_riso_card_frame(img, accent=accent)

        # Pile Badge top left
        pill_txt = f"{'OBJECTIVE' if lang == 'en' else 'OBJECTIF'} {pile}"
        pw = int(d.textlength(pill_txt, font=f_disp(26))) + 40
        draw_riso_shadow_box(d, [98, 94, 98 + pw, 152], 12, C_MUSTARD, shadow_col=C_INK, offset=5, border_w=4)
        d.text((118, 108), pill_txt, font=f_disp(26), fill=C_INK)

        # Target Counter Badge top right
        bw = max(108, int(d.textlength(badge, font=f_disp(26))) + 34)
        draw_riso_shadow_box(d, [POKER_W - 98 - bw, 94, POKER_W - 98, 152], 12, C_CARD, shadow_col=C_INK, offset=5, border_w=4)
        draw_centered_text(d, (POKER_W - 98 - bw // 2, 123), badge, f_disp(26), accent)

        draw_centered_text(d, (POKER_W // 2, 715), title[lang].upper(), f_disp(40), C_INK, max_width=620)
        draw_perforated_line(d, 130, POKER_W - 130, 786, color=accent, dash=14, gap=10, width=4)
        draw_centered_text(d, (POKER_W // 2, 882), desc[lang], f_body(31, "bold"), C_INK_SOFT, max_width=600, line_spacing=12)

        draw_rubber_stamp(img, "TOP SECRET" if lang == "en" else "SECRET", POKER_W - 220, 990, color=accent, angle=-8)
        img.save(os.path.join(out_dir, f"objective_{oid}.png"), dpi=(300, 300))

    generate_card_back(POKER_W, POKER_H, "OBJECTIVE A" if lang == "en" else "OBJECTIF A", C_COBALT, C_MUSTARD).save(
        os.path.join(out_dir, "objective_back_pile_A.png"), dpi=(300, 300)
    )
    generate_card_back(POKER_W, POKER_H, "OBJECTIVE B" if lang == "en" else "OBJECTIF B", C_CORAL, C_MUSTARD).save(
        os.path.join(out_dir, "objective_back_pile_B.png"), dpi=(300, 300)
    )


def generate_venue_tiles(lang: str, out_dir: str):
    """v10: EVERY single one of the 12 Banks & 12 Casinos features its own unique bespoke M4 architectural illustration + iconographic cost chips!"""
    os.makedirs(out_dir, exist_ok=True)
    art_venues_dir = os.path.join(BASE_DIR, "assets/art_venues")
    for kind, items, cost_map in [
        ("bank", BANKS, BANK_COSTS),
        ("casino", CASINOS, CASINO_COSTS),
    ]:
        accent = C_CORAL if kind == "bank" else C_COBALT
        icon_nm = "action_heist" if kind == "bank" else "action_casino"
        label = ("BANK" if lang == "en" else "BANQUE") if kind == "bank" else "CASINO"

        for vid, tier, name, reward in items:
            costs = cost_map[tier]

            # FRONT (Unique M4 Venue Illustration + Nameplate + High-Contrast Cost Chips!)
            front = Image.new("RGB", (SQUARE_W, SQUARE_H), C_PAPER)
            d = ImageDraw.Draw(front)
            d.polygon([(0, 0), (SQUARE_W, 0), (SQUARE_W, 224), (0, 306)], fill=accent)

            # Unique bespoke M4 illustration for EVERY Bank (bank_1a..3d) and Casino (casino_1a..3d)!
            venue_art_path = os.path.join(art_venues_dir, f"{vid}.png")
            art = cover_crop(Image.open(venue_art_path), SQUARE_W - 200, 212, 0.48)
            draw_riso_shadow_box(d, [100, 206, SQUARE_W - 100, 418], 16, C_CARD, shadow_col=C_INK, offset=7, border_w=4)
            front.paste(art, (100, 206))
            d.rounded_rectangle([100, 206, SQUARE_W - 100, 418], radius=16, outline=C_INK, width=4)

            # Nameplate banner below bespoke art (Sunburst Apricot for Tier-3 Big Bank/Big Jack, Warm Cotton for Tiers 1-2)
            plate_fill = C_MUSTARD if tier == 3 else C_CARD
            draw_riso_shadow_box(d, [100, 430, SQUARE_W - 100, 498], 14, plate_fill, shadow_col=C_INK, offset=6, border_w=4)
            draw_centered_text(d, (SQUARE_W // 2, 464), name[lang].upper(), f_disp(25 if tier == 3 else 27), C_INK, max_width=596)

            cost_box_y0, cost_box_y1 = 514, 718
            draw_riso_card_frame(front, accent=accent)

            # Top header: Icon badge + crisp vector stars + label
            ic = get_icon(icon_nm, 76)
            d.ellipse([96, 86, 204, 194], fill=C_CARD, outline=C_INK, width=5)
            front.paste(ic, (150 - 38, 140 - 38), ic)
            draw_stars_row(d, SQUARE_W // 2 + 44, 122, tier, r_outer=26, r_inner=11, spacing=64, fill=C_MUSTARD, outline=C_INK, width=4)
            draw_centered_text(d, (SQUARE_W // 2 + 44, 174), label, f_disp(24), C_CARD)

            # COST TO CLAIM box with big visual ICON CHIPS!
            draw_riso_shadow_box(d, [100, cost_box_y0, SQUARE_W - 100, cost_box_y1], 16, C_PAPER_DARK if tier < 3 else C_CARD, shadow_col=accent, offset=6, border_w=4)
            draw_centered_text(d, (SQUARE_W // 2, cost_box_y0 + 24), "COST TO CLAIM" if lang == "en" else "COÛT DU BRAQUAGE", f_body(18, "bold"), C_INK_SOFT)

            n_chips = len(costs)
            avail_w = (SQUARE_W - 236)
            gap_c = 14
            chip_w = (avail_w - gap_c * (n_chips - 1)) // n_chips
            chip_y0 = cost_box_y0 + 44
            chip_y1 = cost_box_y1 - 14
            for ci, (ic_nm, qty, lbl_en, lbl_fr) in enumerate(costs):
                cx0 = 118 + ci * (chip_w + gap_c)
                cx1 = cx0 + chip_w
                ccx = (cx0 + cx1) // 2
                draw_riso_shadow_box(d, [cx0, chip_y0, cx1, chip_y1], 12, C_CARD if tier < 3 else C_PAPER, shadow_col=C_INK, offset=4, border_w=3)
                icon_sz = 50 if n_chips <= 3 else 42
                cic = get_icon(ic_nm, icon_sz)
                front.paste(cic, (ccx - icon_sz // 2, chip_y0 + 8), cic)
                draw_centered_text(d, (ccx, chip_y0 + icon_sz + 28), f"×{qty}", f_disp(30 if n_chips <= 3 else 26), accent)
                draw_centered_text(d, (ccx, chip_y1 - 15), lbl_en if lang == "en" else lbl_fr, f_body(13 if n_chips <= 3 else 11, "bold"), C_INK)

            front.save(os.path.join(out_dir, f"{vid}_front.png"), dpi=(300, 300))

            # BACK (Reward)
            back = Image.new("RGB", (SQUARE_W, SQUARE_H), C_PAPER)
            db = ImageDraw.Draw(back)
            db.polygon([(0, 0), (SQUARE_W, 0), (SQUARE_W, 240), (0, 340)], fill=C_TEAL)
            draw_riso_card_frame(back, accent=C_TEAL)
            draw_stars_row(db, SQUARE_W // 2, 134, tier, r_outer=32, r_inner=14, spacing=74, fill=C_MUSTARD, outline=C_INK, width=4)
            draw_centered_text(db, (SQUARE_W // 2, 214), "HEIST REWARD" if lang == "en" else "RÉCOMPENSE", f_disp(32), C_CARD)
            draw_riso_shadow_box(db, [100, 290, SQUARE_W - 100, 650], 22, C_CARD, shadow_col=C_TEAL, offset=10, border_w=5)
            draw_centered_text(db, (SQUARE_W // 2, 470), reward[lang], f_body(38, "bold"), C_INK, max_width=560, line_spacing=16)
            draw_centered_text(db, (SQUARE_W // 2, 712), name[lang], f_body(22, "bold"), C_INK_SOFT)
            back.save(os.path.join(out_dir, f"{vid}_back.png"), dpi=(300, 300))


def generate_event_cards(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    for eid, title, desc, art_fn in EVENTS:
        img = Image.new("RGB", (POKER_W, POKER_H), C_PAPER)
        d = ImageDraw.Draw(img)
        d.polygon([(0, 0), (POKER_W, 0), (POKER_W, 200), (0, 310)], fill=C_MUSTARD)

        art = contain_pad(Image.open(os.path.join(ART_RISO, art_fn)), POKER_W - 210, 460, align_y=0.50, pad_frac=0.05)
        draw_riso_shadow_box(d, [105, 175, POKER_W - 105, 635], 18, C_CARD, shadow_col=C_INK, offset=10, border_w=5)
        img.paste(art, (105, 175))
        d.rounded_rectangle([105, 175, POKER_W - 105, 635], radius=18, outline=C_INK, width=5)

        draw_riso_card_frame(img, accent=C_CORAL)
        # Sleek minimalist CITY EVENT pill top-left (matches Objective & Role architectural hierarchy!)
        pill_txt = "CITY EVENT" if lang == "en" else "ÉVÉNEMENT"
        pw = int(d.textlength(pill_txt, font=f_disp(26))) + 40
        draw_riso_shadow_box(d, [98, 94, 98 + pw, 150], 12, C_INK, shadow_col=C_CORAL, offset=5, border_w=4)
        d.text((118, 108), pill_txt, font=f_disp(26), fill=C_CARD)
        draw_rubber_stamp(img, "SURPRISE!" if lang == "en" else "SURPRISE !", POKER_W - 210, 155, color=C_CORAL, angle=6)

        draw_centered_text(d, (POKER_W // 2, 718), title[lang].upper(), f_disp(40), C_INK, max_width=620)
        draw_perforated_line(d, 130, POKER_W - 130, 790, color=C_CORAL, dash=14, gap=10, width=4)
        draw_centered_text(d, (POKER_W // 2, 912), desc[lang], f_body(31, "bold"), C_INK_SOFT, max_width=610, line_spacing=14)
        img.save(os.path.join(out_dir, f"event_{eid}.png"), dpi=(300, 300))

    generate_card_back(POKER_W, POKER_H, "SURPRISE EVENT" if lang == "en" else "ÉVÉNEMENT", C_MUSTARD, C_CORAL).save(
        os.path.join(out_dir, "event_back.png"), dpi=(300, 300)
    )


def generate_team_cards(lang: str, out_dir: str):
    """v4: 3 Syndicate Team Affiliation Cards (Poker size) + Back."""
    os.makedirs(out_dir, exist_ok=True)
    for slug, accent, title, note, art_fn in TEAMS:
        img = Image.new("RGB", (POKER_W, POKER_H), C_PAPER)
        d = ImageDraw.Draw(img)
        d.polygon([(0, 0), (POKER_W, 0), (POKER_W, 240), (0, 350)], fill=accent)

        art = contain_pad(Image.open(os.path.join(ART_RISO, art_fn)), POKER_W - 210, 440, align_y=0.50, pad_frac=0.05)
        draw_riso_shadow_box(d, [105, 185, POKER_W - 105, 625], 18, C_CARD, shadow_col=C_INK, offset=10, border_w=5)
        img.paste(art, (105, 185))
        d.rounded_rectangle([105, 185, POKER_W - 105, 625], radius=18, outline=C_INK, width=5)

        draw_riso_card_frame(img, accent=accent)
        pill = "SYNDICATE TEAM" if lang == "en" else "ÉQUIPE SYNDICAT"
        pw = int(d.textlength(pill, font=f_disp(24))) + 38
        draw_riso_shadow_box(d, [98, 94, 98 + pw, 148], 12, C_MUSTARD, shadow_col=C_INK, offset=5, border_w=4)
        d.text((117, 108), pill, font=f_disp(24), fill=C_INK)

        draw_centered_text(d, (POKER_W // 2, 718), title[lang], f_disp(40), accent, max_width=620)
        draw_perforated_line(d, 130, POKER_W - 130, 795, color=accent, dash=14, gap=10, width=4)
        draw_centered_text(d, (POKER_W // 2, 912), note[lang], f_body(28, "bold"), C_INK_SOFT, max_width=600, line_spacing=12)
        img.save(os.path.join(out_dir, f"team_{slug}.png"), dpi=(300, 300))

    generate_card_back(POKER_W, POKER_H, "SYNDICATE" if lang == "en" else "SYNDICAT", C_INK, C_CORAL).save(
        os.path.join(out_dir, "team_back.png"), dpi=(300, 300)
    )


def generate_role_plaques(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    accents = {"mayor": C_MUSTARD, "commissioner": C_COBALT, "godfather": C_CORAL}
    for rid, title, power, art_fn in ROLES:
        acc = accents[rid]
        img = Image.new("RGB", (TAROT_W, TAROT_H), C_PAPER)
        d = ImageDraw.Draw(img)
        d.polygon([(0, 0), (TAROT_W, 0), (TAROT_W, 300), (0, 440)], fill=acc)

        art = contain_pad(Image.open(os.path.join(ART_RISO, art_fn)), TAROT_W - 210, 860, align_y=1.0, pad_frac=0.0)
        draw_riso_shadow_box(d, [105, 150, TAROT_W - 105, 1010], 22, C_CARD, shadow_col=C_INK, offset=12, border_w=6)
        img.paste(art, (105, 150))
        d.rounded_rectangle([105, 150, TAROT_W - 105, 1010], radius=22, outline=C_INK, width=6)

        draw_riso_card_frame(img, accent=acc)
        draw_centered_text(d, (TAROT_W // 2, 1095), title[lang], f_disp(54), C_INK)
        draw_perforated_line(d, 150, TAROT_W - 150, 1165, color=acc, dash=14, gap=10, width=5)
        draw_centered_text(d, (TAROT_W // 2, 1285), power[lang], f_body(32, "bold"), C_INK_SOFT, max_width=680, line_spacing=14)
        draw_rubber_stamp(img, "CITY HALL" if lang == "en" else "POUVOIR", TAROT_W - 210, 185, color=C_CORAL if acc != C_CORAL else C_COBALT, angle=6)
        img.save(os.path.join(out_dir, f"role_{rid}.png"), dpi=(300, 300))

    generate_card_back(TAROT_W, TAROT_H, "CITY HALL ROLE" if lang == "en" else "HÔTEL DE VILLE", C_INK, C_MUSTARD).save(
        os.path.join(out_dir, "role_back.png"), dpi=(300, 300)
    )


def generate_player_aid(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    front = Image.new("RGB", (POKER_W, POKER_H), C_PAPER)
    d = ImageDraw.Draw(front)
    d.rectangle([0, 0, POKER_W, 178], fill=C_CORAL)
    draw_riso_card_frame(front, accent=C_COBALT)
    draw_centered_text(d, (POKER_W // 2, 122), "PLAYER AID · ACTIONS" if lang == "en" else "AIDE DE JEU · ACTIONS", f_disp(34), C_CARD)

    rows = [
        ("move", {"en": "Move ALL your pawns anywhere (Player only)", "fr": "Déplacez TOUS vos pions (Joueur seul)"}),
        ("build", {"en": "Build Warehouse / Lab / Factory on empty plot", "fr": "Construisez Entrepôt / Labo / Usine (case vide)"}),
        ("heist", {"en": "Rob Bank (≥1 team pawn, split team costs)", "fr": "Braquez Banque (≥1 pion équipe, coût partagé)"}),
        ("casino", {"en": "Control Casino (≥1 team pawn, split costs)", "fr": "Prenez Casino (≥1 pion équipe, coût partagé)"}),
        ("produce", {"en": "Occupied Lab/Factory: +1 token & +1 track", "fr": "Labo/Usine occupé : +1 jeton & +1 piste"}),
        ("sell", {"en": "On Residence: sell any stock (+1 pt each)", "fr": "En Résidence : vendez votre stock (+1 pt/jeton)"}),
        ("kidnap", {"en": "On Residence: +1 Hostage & +1 Corruption", "fr": "En Résidence : +1 Otage & +1 Corruption"}),
    ]
    y = 198
    for act, desc in rows:
        meta = ACTION_META[act]
        draw_riso_shadow_box(d, [96, y, POKER_W - 96, y + 104], 14, C_CARD, shadow_col=meta["color"], offset=5, border_w=3)
        ic = get_icon(f"action_{act}", 78)
        front.paste(ic, (112, y + 13), ic)
        d.text((206, y + 16), f"{meta[lang]} · {meta['scope'][lang]}", font=f_disp(22), fill=C_INK)
        d.text((206, y + 56), desc[lang], font=f_body(20, "bold"), fill=C_INK_SOFT)
        y += 118
    front.save(os.path.join(out_dir, "player_aid_front.png"), dpi=(300, 300))

    back = Image.new("RGB", (POKER_W, POKER_H), C_PAPER)
    db = ImageDraw.Draw(back)
    db.rectangle([0, 0, POKER_W, 178], fill=C_COBALT)
    draw_riso_card_frame(back, accent=C_CORAL)
    draw_centered_text(db, (POKER_W // 2, 114), "SYMBOLS & TURN" if lang == "en" else "SYMBOLES & TOUR", f_disp(34), C_CARD)
    draw_centered_text(db, (POKER_W // 2, 158), "Trigger: 3 (4p) · 4 (5p) · 4 (6p)" if lang == "en" else "Déclenche : 3 (4j) · 4 (5j) · 4 (6j)", f_body(22, "bold"), C_MUSTARD)
    y = 204
    for sym in ["dynamite", "vehicle", "war", "elections", "reroll"]:
        smeta = SYMBOL_META[sym]
        draw_riso_shadow_box(db, [96, y, POKER_W - 96, y + 104], 14, C_CARD, shadow_col=smeta["color"], offset=5, border_w=3)
        ic = get_icon(f"symbol_{sym}", 78)
        back.paste(ic, (112, y + 13), ic)
        db.text((206, y + 16), smeta[lang], font=f_disp(24), fill=C_INK)
        db.text((206, y + 56), smeta["desc"][lang], font=f_body(21, "bold"), fill=C_INK_SOFT)
        y += 118

    draw_riso_shadow_box(db, [96, 810, POKER_W - 96, 1020], 16, C_MUSTARD, shadow_col=C_INK, offset=6, border_w=4)
    turn_txt = (
        "1. Your Turn: Play 1 Action card -> Symbol -> 1 of 2 actions\n"
        "2. Round Flow: 2 clockwise table passes before Events\n"
        "3. End of Round: Draw 2 (max 6), Refill Venues, Flip 1 Event\n"
        "4. Elections: Blind-bid Mayor -> Commissioner -> Godfather"
        if lang == "en"
        else
        "1. Votre tour : Jouez 1 carte Action -> Symbole -> 1 action\n"
        "2. Manche : 2 tours de table horaires avant l'Événement\n"
        "3. Fin de manche : Piochez 2 (max 6), Lieux, 1 Événement\n"
        "4. Élections : Enchère secrète Maire -> Comm. -> Parrain"
    )
    draw_centered_text(db, (POKER_W // 2, 915), turn_txt, f_body(20, "bold"), C_INK, line_spacing=12)
    back.save(os.path.join(out_dir, "player_aid_back.png"), dpi=(300, 300))


def generate_buildings_and_tokens(lang: str, bld_dir: str, tok_dir: str):
    """v4: Color-blind-safe shape badges on all buildings, pawns & 12 Track Markers + Pizza First-Player Token!"""
    os.makedirs(bld_dir, exist_ok=True)
    os.makedirs(tok_dir, exist_ok=True)

    btypes = [
        ("warehouse", {"en": "WAREHOUSE", "fr": "ENTREPÔT"}, "bld_warehouse"),
        ("drug_lab", {"en": "DRUG LAB", "fr": "LABO DROGUE"}, "bld_drug_lab"),
        ("weapons_factory", {"en": "ARMS FACTORY", "fr": "USINE ARMES"}, "bld_weapons_factory"),
    ]
    for slug, rgb, _, shape in PLAYER_COLORS:
        for bslug, blabel, icon_nm in btypes:
            img = Image.new("RGB", (TILE_W, TILE_H), rgb)
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([42, 42, TILE_W - 42, TILE_H - 42], radius=24, fill=C_CARD, outline=C_INK, width=10)
            # Color-blind shape badge in top-right corner
            draw_player_shape(d, shape, TILE_W - 86, 86, 18, rgb, outline=C_INK, width=3)
            draw_centered_text(d, (TILE_W // 2 - 12, 96), blabel[lang], f_disp(30), C_INK)
            if bslug == "warehouse":
                ic = get_icon(icon_nm, 165)
                img.paste(ic, (TILE_W // 2 - 82, 136), ic)
                for dx in (-108, 0, 108):
                    d.ellipse([TILE_W // 2 + dx - 38, 326, TILE_W // 2 + dx + 38, 402], fill=C_PAPER, outline=C_INK, width=5)
                draw_centered_text(d, (TILE_W // 2, 438), "CAPACITY 3" if lang == "en" else "CAPACITÉ 3", f_body(22, "bold"), C_INK)
            else:
                ic = get_icon(icon_nm, 210)
                img.paste(ic, (TILE_W // 2 - 105, 150), ic)
                sub = ("+1 DRUG" if lang == "en" else "+1 DROGUE") if bslug == "drug_lab" else ("+1 WEAPON" if lang == "en" else "+1 ARME")
                draw_centered_text(d, (TILE_W // 2, 412), sub, f_disp(30), C_COBALT if bslug == "drug_lab" else C_CORAL)
            img.save(os.path.join(bld_dir, f"building_{slug}_{bslug}.png"), dpi=(300, 300))

        # Gangster Pawn Token (Saul Bass silhouette + Color-blind shape badge!)
        pw = Image.new("RGB", (TOKEN_W, TOKEN_H), rgb)
        dp = ImageDraw.Draw(pw)
        dp.ellipse([34, 34, TOKEN_W - 34, TOKEN_H - 34], fill=C_CARD, outline=C_INK, width=10)
        ic = get_icon("action_move", 174)
        pw.paste(ic, (TOKEN_W // 2 - 87, 54), ic)
        draw_player_shape(dp, shape, TOKEN_W // 2, 266, 22, rgb, outline=C_INK, width=4)
        pw.save(os.path.join(tok_dir, f"pawn_{slug}.png"), dpi=(300, 300))

        # 2 Track Markers per Player (Weapons & Drugs) = 12 Track Markers total!
        for tr_slug, tr_ic, tr_col in [("weapons", "tok_weapon", C_CORAL), ("drugs", "tok_drug", C_COBALT)]:
            mk = Image.new("RGB", (TOKEN_W, TOKEN_H), rgb)
            dm = ImageDraw.Draw(mk)
            dm.rounded_rectangle([38, 38, TOKEN_W - 38, TOKEN_H - 38], radius=36, fill=C_CARD, outline=C_INK, width=10)
            tic = get_icon(tr_ic, 146)
            mk.paste(tic, (TOKEN_W // 2 - 73, 56), tic)
            dm.rounded_rectangle([76, 216, TOKEN_W - 76, 282], radius=14, fill=tr_col, outline=C_INK, width=4)
            draw_player_shape(dm, shape, TOKEN_W // 2, 249, 18, rgb, outline=C_INK, width=3)
            mk.save(os.path.join(tok_dir, f"marker_{slug}_{tr_slug}.png"), dpi=(300, 300))

    # Resource & Corruption Tokens
    res_specs = [
        ("token_corruption", C_MUSTARD, "tok_corruption", "CORRUPTION"),
        ("token_drug", C_COBALT, "tok_drug", "DRUG" if lang == "en" else "DROGUE"),
        ("token_weapon", C_CORAL, "tok_weapon", "WEAPON" if lang == "en" else "ARME"),
        ("token_hostage", C_TEAL, "tok_hostage", "HOSTAGE" if lang == "en" else "OTAGE"),
    ]
    for fn, col, ic_nm, lbl in res_specs:
        tk = Image.new("RGB", (TOKEN_W, TOKEN_H), col)
        dt = ImageDraw.Draw(tk)
        dt.ellipse([30, 30, TOKEN_W - 30, TOKEN_H - 30], fill=C_CARD, outline=C_INK, width=10)
        ic = get_icon(ic_nm, 174)
        tk.paste(ic, (TOKEN_W // 2 - 87, 56), ic)
        dt.rounded_rectangle([62, 232, TOKEN_W - 62, 286], radius=12, fill=col, outline=C_INK, width=4)
        draw_centered_text(dt, (TOKEN_W // 2, 259), lbl, f_disp(22), C_CARD if col != C_MUSTARD else C_INK)
        tk.save(os.path.join(tok_dir, f"{fn}.png"), dpi=(300, 300))

    # First-Player "LAST ATE PIZZA!" Oversized Token (520x520)
    pz = Image.new("RGB", (TILE_W, TILE_H), C_MUSTARD)
    dpz = ImageDraw.Draw(pz)
    dpz.ellipse([42, 42, TILE_W - 42, TILE_H - 42], fill=C_CARD, outline=C_INK, width=12)
    draw_centered_text(dpz, (TILE_W // 2, 108), "1ST PLAYER" if lang == "en" else "1ER JOUEUR", f_disp(32), C_CORAL)
    pic = get_icon("tok_pizza", 200)
    pz.paste(pic, (TILE_W // 2 - 100, 148), pic)
    dpz.rounded_rectangle([96, 368, TILE_W - 96, 434], radius=14, fill=C_CORAL, outline=C_INK, width=5)
    draw_centered_text(dpz, (TILE_W // 2, 401), "PIZZA BOSS!" if lang == "en" else "ROI PIZZA !", f_disp(28), C_CARD)
    pz.save(os.path.join(tok_dir, "token_first_player_pizza.png"), dpi=(300, 300))


def generate_game_board(lang: str, out_dir: str):
    """v5: Vivid Living Coastal City Board — illustrated streets, harbor, parks & rooftops shine directly through translucent architectural city lots!"""
    os.makedirs(out_dir, exist_ok=True)
    # Place vivid illustrated coastal city map cleanly inside the central city viewport (between top & bottom rails)
    board = Image.new("RGB", (BOARD_W, BOARD_H), C_PAPER)
    city_h = BOARD_H - 860
    city_art = cover_crop(Image.open(os.path.join(ART_RISO, "riso_board_map.png")), BOARD_W, city_h, 0.5)
    # Slight warm cream harmony blend (92% pure vivid city!) so pawns/buildings pop cleanly while the city stays unmistakable
    city_art = Image.blend(Image.new("RGB", (BOARD_W, city_h), C_PAPER), city_art, 0.92)
    board.paste(city_art, (0, 430))
    draw = ImageDraw.Draw(board, "RGBA")

    # Top bar: Logo 2A + Weapons Track Icon + WEAPONS TRACK (0-10)
    draw.rectangle([0, 0, BOARD_W, 430], fill=(*C_PAPER, 255))
    draw.line([(0, 430), (BOARD_W, 430)], fill=C_INK, width=12)
    paste_logo(board, 640, 460, 195, variant="riso")

    # Weapons Track Icon Badge
    draw_riso_shadow_box(draw, [845, 110, 1035, 300], 24, C_CARD, shadow_col=C_CORAL, offset=8, border_w=6)
    wic = get_icon("tok_weapon", 142)
    board.paste(wic, (940 - 71, 205 - 71), wic)
    draw.text((1070, 128), "WEAPONS" if lang == "en" else "ARMES", font=f_disp(60), fill=C_CORAL)
    draw.text((1070, 206), "TRACK" if lang == "en" else "PISTE", font=f_body(42, "bold"), fill=C_INK)

    track_x0 = 1520
    step_w = 336
    for n in range(11):
        x0 = track_x0 + n * step_w
        fill = C_CORAL if n == 10 else C_CARD
        draw_riso_shadow_box(draw, [x0, 96, x0 + 292, 336], 24, fill, shadow_col=C_CORAL if n < 10 else C_INK, offset=10, border_w=7)
        draw_centered_text(draw, (x0 + 146, 216), str(n), f_disp(104), C_CARD if n == 10 else C_INK)

    # Bottom bar: 5-Symbol Visual Trigger Bar (left) + Drugs Track Icon + DRUGS TRACK (0-10)
    draw.rectangle([0, BOARD_H - 430, BOARD_W, BOARD_H], fill=(*C_PAPER, 255))
    draw.line([(0, BOARD_H - 430), (BOARD_W, BOARD_H - 430)], fill=C_INK, width=12)

    # 5-Symbol Trigger Legend Box on bottom-left
    draw_riso_shadow_box(draw, [130, BOARD_H - 365, 815, BOARD_H - 75], 22, C_CARD, shadow_col=C_INK, offset=8, border_w=6)
    trig = "EVENT SYMBOLS · 3 (4P) · 4 (5P) · 4 (6P)" if lang == "en" else "SYMBOLES · 3 (4J) · 4 (5J) · 4 (6J)"
    draw_centered_text(draw, (472, BOARD_H - 322), trig, f_body(25, "bold"), C_CORAL)
    syms = [
        ("dynamite", "DYNAMITE", "DYNAMITE"),
        ("vehicle", "VEHICLE", "VÉHICULE"),
        ("war", "WAR", "GUERRE"),
        ("elections", "ELECTION", "ÉLECTION"),
        ("reroll", "REROLL", "RELANCE"),
    ]
    for si, (snm, lbl_en, lbl_fr) in enumerate(syms):
        sx = 198 + si * 136
        draw.ellipse([sx - 48, BOARD_H - 255, sx + 48, BOARD_H - 159], fill=C_PAPER, outline=C_INK, width=4)
        sic = get_icon(f"symbol_{snm}", 74)
        board.paste(sic, (sx - 37, BOARD_H - 207 - 37), sic)
        draw_centered_text(draw, (sx, BOARD_H - 122), lbl_en if lang == "en" else lbl_fr, f_body(18, "bold"), C_INK)

    # Drugs Track Icon Badge
    draw_riso_shadow_box(draw, [845, BOARD_H - 315, 1035, BOARD_H - 125], 24, C_CARD, shadow_col=C_COBALT, offset=8, border_w=6)
    dic = get_icon("tok_drug", 142)
    board.paste(dic, (940 - 71, BOARD_H - 220 - 71), dic)
    draw.text((1070, BOARD_H - 300), "DRUGS" if lang == "en" else "DROGUE", font=f_disp(60), fill=C_COBALT)
    draw.text((1070, BOARD_H - 220), "TRACK" if lang == "en" else "PISTE", font=f_body(42, "bold"), fill=C_INK)

    for n in range(11):
        x0 = track_x0 + n * step_w
        fill = C_COBALT if n == 10 else C_CARD
        draw_riso_shadow_box(draw, [x0, BOARD_H - 340, x0 + 292, BOARD_H - 100], 24, fill, shadow_col=C_COBALT if n < 10 else C_INK, offset=10, border_w=7)
        draw_centered_text(draw, (x0 + 146, BOARD_H - 220), str(n), f_disp(104), C_CARD if n == 10 else C_INK)

    # Center 8 x 6 City Blocks integrated with crisp architectural street grid!
    grid_x0, grid_y0 = 180, 504
    grid_w, grid_h = BOARD_W - 320, BOARD_H - 1008
    gap = 28
    cw = (grid_w - gap * 7) // 8
    ch = (grid_h - gap * 5) // 6

    # Draw subtle dark translucent street avenues in the gutters between blocks so the grid IS a city boulevard network!
    for c in range(1, 8):
        gx = grid_x0 + c * cw + (c - 1) * gap + gap // 2
        draw.line([(gx, grid_y0 - 8), (gx, grid_y0 + grid_h + 8)], fill=(*C_INK, 150), width=14)
        for yy in range(grid_y0, grid_y0 + grid_h, 46):
            draw.line([(gx, yy), (gx, min(grid_y0 + grid_h, yy + 22))], fill=(*C_PAPER, 190), width=3)
    for r in range(1, 6):
        gy = grid_y0 + r * ch + (r - 1) * gap + gap // 2
        draw.line([(grid_x0 - 8, gy), (grid_x0 + grid_w + 8, gy)], fill=(*C_INK, 150), width=14)
        for xx in range(grid_x0, grid_x0 + grid_w, 46):
            draw.line([(xx, gy), (min(grid_x0 + grid_w, xx + 22), gy)], fill=(*C_PAPER, 190), width=3)

    # Coordinate pills along city edge (A-H, 1-6) with clean cream pill backing
    for c in range(8):
        cx = grid_x0 + c * (cw + gap) + cw // 2
        draw.rounded_rectangle([cx - 28, 444, cx + 28, 490], radius=10, fill=(*C_CARD, 235), outline=C_INK, width=3)
        draw_centered_text(draw, (cx, 467), chr(65 + c), f_disp(26), C_INK)
    for r in range(6):
        cy = grid_y0 + r * (ch + gap) + ch // 2
        draw.rounded_rectangle([96, cy - 26, 152, cy + 26], radius=10, fill=(*C_CARD, 235), outline=C_INK, width=3)
        draw_centered_text(draw, (124, cy), str(r + 1), f_disp(26), C_INK)

    residences = {(0, 0), (0, 7), (5, 0), (5, 7)}
    banks = {(1, 2), (1, 5), (4, 2), (4, 5)}
    casinos = {(2, 3), (2, 4), (3, 3), (3, 4)}

    res_ic = get_icon("bld_residence", 140)
    bnk_ic = get_icon("action_heist", 120)
    cas_ic = get_icon("action_casino", 120)

    for r in range(6):
        for c in range(8):
            x0 = grid_x0 + c * (cw + gap)
            y0 = grid_y0 + r * (ch + gap)
            x1, y1 = x0 + cw, y0 + ch
            ccx, ccy = (x0 + x1) // 2, (y0 + y1) // 2
            if (r, c) in residences:
                draw_riso_shadow_box(draw, [x0, y0, x1, y1], 24, (*C_MUSTARD, 238), shadow_col=C_INK, offset=10, border_w=7)
                board.paste(res_ic, (ccx - 70, y0 + 44), res_ic)
                draw_centered_text(draw, (ccx, y1 - 122), "RESIDENCE" if lang == "en" else "RÉSIDENCE", f_disp(42), C_INK)
                draw_centered_text(draw, (ccx, y1 - 62), "SELL / KIDNAP" if lang == "en" else "VENTE / ENLÈVEMENT", f_body(26, "bold"), C_INK)
            elif (r, c) in banks:
                draw_riso_shadow_box(draw, [x0, y0, x1, y1], 24, (*C_CORAL, 242), shadow_col=C_INK, offset=10, border_w=7)
                draw.ellipse([ccx - 74, y0 + 38, ccx + 74, y0 + 186], fill=C_CARD, outline=C_INK, width=5)
                board.paste(bnk_ic, (ccx - 60, y0 + 52), bnk_ic)
                draw_centered_text(draw, (ccx, y1 - 116), "BANK" if lang == "en" else "BANQUE", f_disp(50), C_CARD)
                draw_centered_text(draw, (ccx, y1 - 56), "PLACE BANK CARD" if lang == "en" else "CARTE BANQUE", f_body(24, "bold"), C_MUSTARD)
            elif (r, c) in casinos:
                draw_riso_shadow_box(draw, [x0, y0, x1, y1], 24, (*C_COBALT, 242), shadow_col=C_INK, offset=10, border_w=7)
                draw.ellipse([ccx - 74, y0 + 38, ccx + 74, y0 + 186], fill=C_CARD, outline=C_INK, width=5)
                board.paste(cas_ic, (ccx - 60, y0 + 52), cas_ic)
                draw_centered_text(draw, (ccx, y1 - 116), "CASINO", f_disp(50), C_CARD)
                draw_centered_text(draw, (ccx, y1 - 56), "PLACE CASINO CARD" if lang == "en" else "CARTE CASINO", f_body(24, "bold"), C_MUSTARD)
            else:
                # Translucent architectural lot frame so the illustrated city rooftops, parks, pools & harbor shine right through!
                draw.rounded_rectangle([x0, y0, x1, y1], radius=20, fill=(255, 253, 247, 46), outline=(*C_INK, 200), width=5)
                # Crisp white architectural corner brackets inside each lot
                bk = 36
                draw.line([(x0 + 16, y0 + 16 + bk), (x0 + 16, y0 + 16), (x0 + 16 + bk, y0 + 16)], fill=(*C_CARD, 220), width=5)
                draw.line([(x1 - 16 - bk, y0 + 16), (x1 - 16, y0 + 16), (x1 - 16, y0 + 16 + bk)], fill=(*C_CARD, 220), width=5)
                draw.line([(x0 + 16, y1 - 16 - bk), (x0 + 16, y1 - 16), (x0 + 16 + bk, y1 - 16)], fill=(*C_CARD, 220), width=5)
                draw.line([(x1 - 16 - bk, y1 - 16), (x1 - 16, y1 - 16), (x1 - 16, y1 - 16 - bk)], fill=(*C_CARD, 220), width=5)

    board.convert("RGB").save(os.path.join(out_dir, f"cartel_city_board_{lang}_300dpi.png"), dpi=(300, 300))


def generate_box_front_and_back(lang: str, out_dir: str, root_dir: str):
    """Generates both the Retail Box Lid (Front) AND the Retail Box Bottom (Back with Component Preview & Specs)."""
    os.makedirs(out_dir, exist_ok=True)
    # 1. FRONT LID — Seamless Full-Bleed Archival Cream Poster Box (Logo 2A above unobstructed Crown-A Syndicate Arch!)
    img = Image.new("RGB", (BOX_W, BOX_H), C_PAPER)
    # Fit the 1:1 cover artwork cleanly into the central-lower poster field with matching archival cream background
    raw_cov = Image.open(os.path.join(ART_RISO, "riso_cover_art.png")).convert("RGB")
    # Sample top-left cream pixel of cover art so the sky blends 100% invisibly with no seam!
    sky_col = raw_cov.getpixel((12, 12))
    img = Image.new("RGB", (BOX_W, BOX_H), sky_col)
    art_side = 1920
    art_im = raw_cov.resize((art_side, art_side), Image.Resampling.LANCZOS)
    img.paste(art_im, ((BOX_W - art_side) // 2, 855))

    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, BOX_H - 300, BOX_W, BOX_H], fill=(*C_PAPER, 255))
    d.line([(0, BOX_H - 300), (BOX_W, BOX_H - 300)], fill=C_INK, width=14)

    paste_logo(img, 1520, BOX_W // 2, 370, variant="riso")
    ds = ImageDraw.Draw(img)
    sub = "CHAOS · COOPERATION · CONQUEST" if lang == "en" else "CHAOS · COOPÉRATION · CONQUÊTE"
    draw_centered_text(ds, (BOX_W // 2, 770), sub, f_disp(52), C_CORAL)
    meta_line = "4–6 PLAYERS  ·  45 MIN  ·  AGES 12+" if lang == "en" else "4–6 JOUEURS  ·  45 MIN  ·  12 ANS+"
    draw_centered_text(ds, (BOX_W // 2, BOX_H - 198), meta_line, f_disp(60), C_INK)
    credits = (
        "A Tactical Team Board Game by Jean-Baptiste Grossetti & Gabriel Fernandez"
        if lang == "en"
        else "Un jeu de plateau tactique en équipe de Jean-Baptiste Grossetti & Gabriel Fernandez"
    )
    draw_centered_text(ds, (BOX_W // 2, BOX_H - 104), credits, f_body(40, "bold"), C_INK_SOFT)
    img.save(os.path.join(out_dir, f"box_cover_{lang}_300dpi.png"), dpi=(300, 300))

    # 2. RETAIL BOX BACK (Bottom)
    back = Image.new("RGB", (BOX_W, BOX_H), C_PAPER)
    db = ImageDraw.Draw(back)
    db.polygon([(0, 0), (BOX_W, 0), (BOX_W, 640), (0, 820)], fill=C_CORAL)
    db.line([(0, 820), (BOX_W, 640)], fill=C_INK, width=14)
    draw_halftone_band(back, 100, 1850, BOX_W - 100, BOX_H - 100, C_COBALT, step=28, r=5, alpha=26)
    db = ImageDraw.Draw(back)

    paste_logo(back, 1120, 740, 330, variant="cream")
    pitch_hdr = "PROGRAM IN SILENCE.\nCONQUER THE CITY TOGETHER!" if lang == "en" else "PROGRAMMEZ EN SILENCE.\nCONQUÉREZ LA VILLE EN ÉQUIPE !"
    draw_centered_text(db, (2140, 310), pitch_hdr, f_disp(58), C_MUSTARD, line_spacing=18)

    blurb = (
        "Team up across the table in a fast, explosive battle for Cartel City! Each round runs 2 clockwise table passes in strict silence — "
        "play 1 Action card per turn to Move into Bank Heists, take over Plaza Casinos, trigger city-wide Chaos Events, "
        "and outbid rivals in blind-fist City Hall Elections to fulfill your secret objectives first!"
        if lang == "en"
        else
        "Faites équipe face à face dans une lutte explosive pour le contrôle de Cartel City ! Chaque manche enchaîne 2 tours de table en silence absolu : "
        "jouez 1 carte Action par tour pour Braquer les banques, contrôler les casinos de Plaza Central, "
        "déclencher des Événements surprise et remporter les élections secrètes de l'Hôtel de Ville !"
    )
    draw_riso_shadow_box(db, [160, 860, BOX_W - 160, 1210], 26, C_CARD, shadow_col=C_INK, offset=14, border_w=7)
    draw_centered_text(db, (BOX_W // 2, 1035), blurb, f_body(42, "bold"), C_INK, max_width=2520, line_spacing=16)

    # Live Component Spread Collage (Mini Board + Action Card + Big Bank + Mayor Role!)
    draw_riso_shadow_box(db, [160, 1290, 1790, 2140], 24, C_CARD, shadow_col=C_COBALT, offset=14, border_w=7)
    mini_board = Image.open(os.path.join(root_dir, "board", f"cartel_city_board_{lang}_300dpi.png")).convert("RGB")
    mini_board = cover_crop(mini_board, 1590, 810, 0.5)
    back.paste(mini_board, (180, 1310))

    sample_cards = [
        (os.path.join(root_dir, "cards_action", "action_01_move_build_dynamite.png"), (1880, 1290), (460, 628)),
        (os.path.join(root_dir, "cards_roles", "role_mayor.png"), (2400, 1290), (500, 828)),
        (os.path.join(root_dir, "tiles_venues", "bank_3a_front.png"), (1880, 1950), (460, 460)),
    ]
    for cp, (px, py), (pw, ph) in sample_cards:
        im = Image.open(cp).convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
        draw_riso_shadow_box(db, [px, py, px + pw, py + ph], 18, C_CARD, shadow_col=C_INK, offset=10, border_w=6)
        back.paste(im, (px, py))
        db.rounded_rectangle([px, py, px + pw, py + ph], radius=18, outline=C_INK, width=6)

    # Box Contents Panel bottom-left
    draw_riso_shadow_box(db, [160, 2220, 1790, 2860], 24, C_CARD, shadow_col=C_INK, offset=12, border_w=7)
    db.text((220, 2270), "INSIDE THE BOX" if lang == "en" else "CONTENU DE LA BOÎTE", font=f_disp(46), fill=C_CORAL)
    contents = (
        "• 1 Folding 10×7 City Board · 82 Action Cards · 14 Objective Cards\n"
        "• 12 Bank Tiles (Tiers 1–3) · 12 Casino Tiles (Tiers 1–3)\n"
        "• 6 Surprise Event Cards · 3 City Hall Role Plaques · 3 Team Cards\n"
        "• 6 Player Aids · 120 Building Tiles (6 colors, color-blind shapes)\n"
        "• 30 Gangster Pawns · 12 Track Markers · 1 Pizza First-Player Token\n"
        "• 45 Corruption · 20 Drug · 20 Weapon · 20 Hostage Tokens · Rulebook"
        if lang == "en"
        else
        "• 1 Plateau pliant 10×7 · 82 Cartes Action · 14 Cartes Objectif\n"
        "• 12 Tuiles Banque (Niv. 1–3) · 12 Tuiles Casino (Niv. 1–3)\n"
        "• 6 Cartes Événement · 3 Plaques Rôle · 3 Cartes Équipe\n"
        "• 6 Aides de jeu · 120 Bâtiments (6 couleurs & formes accessibles)\n"
        "• 30 Pions Malfrats · 12 Marqueurs de piste · 1 Jeton Pizza 1er Joueur\n"
        "• 45 Corruption · 20 Drogues · 20 Armes · 20 Otages · Livret de règles"
    )
    y_c = 2360
    for ln in contents.split("\n"):
        db.text((220, y_c), ln, font=f_body(35, "bold"), fill=C_INK)
        y_c += 76

    # Specs Pill + Retail Barcode Zone bottom-right
    draw_riso_shadow_box(db, [1880, 2460, BOX_W - 160, 2620], 20, C_MUSTARD, shadow_col=C_INK, offset=10, border_w=6)
    draw_centered_text(db, (2395, 2540), meta_line, f_disp(42), C_INK)

    draw_riso_shadow_box(db, [1880, 2660, 2480, 2860], 16, C_CARD, shadow_col=C_INK, offset=8, border_w=5)
    draw_centered_text(db, (2180, 2760), "RETAIL BARCODE ZONE", f_body(28, "bold"), C_INK_SOFT)
    db.text((2520, 2700), "RISOGRAPH EDITION", font=f_disp(28), fill=C_INK)
    db.text((2520, 2750), "© Grossetti & Fernandez", font=f_body(28, "bold"), fill=C_INK_SOFT)

    back.save(os.path.join(out_dir, f"box_back_{lang}_300dpi.png"), dpi=(300, 300))


def generate_rulebook_pdf(lang: str, out_dir: str, root_dir: str):
    """v4: Illustrated 6-Page Agency Rulebook with Turn Diagrams, 2-Column Icon Grids, Role Portraits & Board Diagram!"""
    os.makedirs(out_dir, exist_ok=True)
    pages = []

    def new_page(title, accent, page_num):
        pg = Image.new("RGB", (BOOK_W, BOOK_H), C_PAPER)
        d = ImageDraw.Draw(pg)
        d.rectangle([0, 0, BOOK_W, 235], fill=accent)
        d.line([(0, 235), (BOOK_W, 235)], fill=C_INK, width=8)
        draw_riso_card_frame(pg, accent=accent)
        d.text((120, 114), title, font=f_disp(50), fill=C_CARD if accent != C_MUSTARD else C_INK)
        draw_centered_text(d, (BOOK_W // 2, BOOK_H - 122), f"CARTEL CITY · RISOGRAPH EDITION  —  PAGE {page_num} / 6", f_disp(22), C_INK_SOFT)
        return pg, d

    # PAGE 1: COVER
    p1 = Image.new("RGB", (BOOK_W, BOOK_H), C_PAPER)
    raw_cov = Image.open(os.path.join(ART_RISO, "riso_cover_art.png")).convert("RGB")
    sky_c = raw_cov.getpixel((12, 12))
    art = Image.new("RGB", (BOOK_W - 220, 1180), sky_c)
    cov_sq = raw_cov.resize((1140, 1140), Image.Resampling.LANCZOS)
    art.paste(cov_sq, ((art.width - 1140) // 2, 20))
    d1 = ImageDraw.Draw(p1)
    d1.polygon([(0, 0), (BOOK_W, 0), (BOOK_W, 650), (0, 820)], fill=C_MUSTARD)
    draw_riso_card_frame(p1, accent=C_CORAL)
    paste_logo(p1, 1160, BOOK_W // 2, 370, variant="riso")
    draw_centered_text(d1, (BOOK_W // 2, 695), "OFFICIAL RULEBOOK" if lang == "en" else "LIVRET DE RÈGLES OFFICIEL", f_disp(56), C_INK)
    draw_riso_shadow_box(d1, [110, 800, BOOK_W - 110, 1980], 24, sky_c, shadow_col=C_CORAL, offset=14, border_w=6)
    p1.paste(art, (110, 800))
    d1.rounded_rectangle([110, 800, BOOK_W - 110, 1980], radius=24, outline=C_INK, width=6)
    draw_centered_text(d1, (BOOK_W // 2, 2130), "4–6 PLAYERS · 45 MIN · AGES 12+" if lang == "en" else "4–6 JOUEURS · 45 MIN · 12 ANS+", f_disp(46), C_INK)
    draw_centered_text(d1, (BOOK_W // 2, 2240), "Jean-Baptiste Grossetti & Gabriel Fernandez", f_body(36, "bold"), C_INK_SOFT)
    pages.append(p1)

    # PAGE 2: OVERVIEW, SEATING & VISUAL BOARD SETUP
    p2, d2 = new_page("1. OVERVIEW & BOARD SETUP" if lang == "en" else "1. PRINCIPE & INSTALLATION", C_CORAL, 2)
    intro = (
        "Cartel City is a 4 to 6 player tactical team game of silent card programming, shared heists, and city-wide chaos. "
        "Teammates sit OPPOSITE each other (2v2 at 4p · 3v2 at 5p · 2v2v2 at 6p) — never side by side!"
        if lang == "en" else
        "Cartel City est un jeu stratégique en équipe de 4 à 6 joueurs mêlant programmation silencieuse, braquages partagés et coups de théâtre. "
        "Les coéquipiers s'assoient FACE À FACE (2v2 à 4j · 3v2 à 5j · 2v2v2 à 6j) — jamais côte à côte !"
    )
    y = 285
    for wl in textwrap.wrap(intro, 60):
        d2.text((120, y), wl, font=f_body(31, "bold"), fill=C_INK)
        y += 44

    # Embedded Annotated Mini-Board Diagram!
    draw_riso_shadow_box(d2, [120, 495, BOOK_W - 120, 1465], 20, C_CARD, shadow_col=C_INK, offset=10, border_w=5)
    mini_b = Image.open(os.path.join(root_dir, "board", f"cartel_city_board_{lang}_300dpi.png")).convert("RGB")
    mini_b = mini_b.resize((BOOK_W - 280, 930), Image.Resampling.LANCZOS)
    p2.paste(mini_b, (140, 515))

    # 4 Step Setup Cards underneath!
    steps = (
        [
            ("1. VENUES", "Place four Tier 1 Banks on Coral spaces and four Tier 1 Casinos on Cobalt spaces. Stack Tier 2 & 3 decks nearby."),
            ("2. PLAYERS", "Each boss sets Weapons & Drugs tracks to 1, takes 1 Corruption token, places 1 starting Warehouse (capacity 3) on an empty plot."),
            ("3. SECRETS", "Deal 6 Action cards (max 6 in hand) + 1 secret Objective A & 1 secret Objective B to each player. Keep objectives hidden!"),
            ("4. PIZZA BOSS!", "The player who last ate pizza takes the Pizza Token and starts alternating placing 2 Gangster pawns each on any tiles."),
        ]
        if lang == "en" else
        [
            ("1. LIEUX", "Placez 4 Banques Niv. 1 sur les cases Corail et 4 Casinos Niv. 1 sur les cases Cobalt. Gardez les piles Niv. 2 et 3 à portée."),
            ("2. JOUEURS", "Chaque joueur met Armes et Drogue à 1, prend 1 Corruption et pose 1 Entrepôt (capacité 3) sur une case vide."),
            ("3. SECRETS", "Distribuez 6 cartes Action (max 6 en main) + 1 Objectif A secret et 1 Objectif B secret à chacun. Gardez vos objectifs cachés !"),
            ("4. ROI PIZZA !", "Le dernier à avoir mangé de la pizza prend le Jeton Pizza et lance la pose alternée de 2 pions malfrats chacun."),
        ]
    )
    for si, (stitle, sdesc) in enumerate(steps):
        row, col = divmod(si, 2)
        sx0 = 120 + col * 800
        sy0 = 1520 + row * 380
        draw_riso_shadow_box(d2, [sx0, sy0, sx0 + 760, sy0 + 340], 18, C_CARD, shadow_col=[C_CORAL, C_COBALT, C_TEAL, C_MUSTARD][si], offset=8, border_w=5)
        d2.text((sx0 + 32, sy0 + 28), stitle, font=f_disp(32), fill=[C_CORAL, C_COBALT, C_TEAL, C_INK][si])
        yy = sy0 + 88
        for wl in textwrap.wrap(sdesc, 34):
            d2.text((sx0 + 32, yy), wl, font=f_body(26, "med"), fill=C_INK_SOFT)
            yy += 38
    pages.append(p2)

    # PAGE 3: 2 TABLE PASSES DIAGRAM & 5 ILLUSTRATED EVENT SYMBOLS
    p3, d3 = new_page("2. ROUND FLOW (2 TABLE PASSES) & SYMBOLS" if lang == "en" else "2. 2 TOURS DE TABLE & SYMBOLES", C_COBALT, 3)

    # Visual 2-Table-Passes Diagram Box
    draw_riso_shadow_box(d3, [120, 290, BOOK_W - 120, 960], 22, C_CARD, shadow_col=C_MUSTARD, offset=10, border_w=5)
    d3.text((160, 325), "HOW A ROUND WORKS (STRICT SILENCE RULE!)" if lang == "en" else "DÉROULEMENT D'UNE MANCHE (SILENCE ABSOLU !)", font=f_disp(34), fill=C_COBALT)

    # Pass 1 -> Pass 2 -> End of Round visual boxes
    draw_riso_shadow_box(d3, [160, 405, 650, 810], 16, C_PAPER, shadow_col=C_CORAL, offset=6, border_w=4)
    d3.text((190, 428), "1. TABLE PASS 1/2" if lang == "en" else "1. 1er TOUR DE TABLE", font=f_disp(26), fill=C_CORAL)
    d3.rounded_rectangle([320, 488, 460, 668], radius=12, fill=C_CORAL, outline=C_INK, width=5)
    draw_centered_text(d3, (390, 578), "1 CARD\nPER TURN", f_disp(22), C_CARD)
    draw_centered_text(d3, (405, 735), "Clockwise from Pizza Boss:\nplay 1 card & resolve 1 action." if lang == "en" else "En sens horaire : posez 1 carte\n& résolvez 1 action, passez.", f_body(23, "bold"), C_INK)

    draw_riso_shadow_box(d3, [695, 405, 1185, 810], 16, C_PAPER, shadow_col=C_TEAL, offset=6, border_w=4)
    d3.text((725, 428), "2. TABLE PASS 2/2" if lang == "en" else "2. 2e TOUR DE TABLE", font=f_disp(26), fill=C_TEAL)
    d3.rounded_rectangle([870, 488, 1010, 668], radius=12, fill=C_TEAL, outline=C_INK, width=5)
    draw_centered_text(d3, (940, 578), "2nd PASS\nAROUND!", f_disp(22), C_CARD)
    draw_centered_text(d3, (940, 735), "Go around a 2nd time:\n1 more card each clockwise." if lang == "en" else "2e tour de table complet :\n1 carte chacun en horaire.", f_body(23, "bold"), C_INK)

    draw_riso_shadow_box(d3, [1230, 405, 1660, 810], 16, C_PAPER, shadow_col=C_MUSTARD, offset=6, border_w=4)
    d3.text((1260, 428), "3. END OF ROUND" if lang == "en" else "3. FIN DE MANCHE", font=f_disp(26), fill=C_INK)
    d3.rounded_rectangle([1310, 495, 1585, 655], radius=10, fill=C_MUSTARD, outline=C_INK, width=4)
    draw_centered_text(d3, (1447, 575), "EVENTS &\nDRAW 2!", f_disp(22), C_INK)
    draw_centered_text(d3, (1445, 735), "Only after Pass 2: discard,\ndraw 2, refill & 1 Event!" if lang == "en" else "Après le 2e tour : défausse,\npioche 2, lieux & 1 Événement !", f_body(22, "bold"), C_INK)

    silence = (
        "SILENCE RULE: Never hint at your planned action, card order, or ask a teammate to play a matching Event Symbol!"
        if lang == "en" else
        "RÈGLE DU SILENCE : N'évoquez jamais vos cartes, votre ordre de jeu ou un symbole d'événement souhaité !"
    )
    draw_centered_text(d3, (BOOK_W // 2, 888), silence, f_body(25, "bold"), C_CORAL, max_width=1480)

    # 5 Illustrated Event Symbols List
    d3.text((120, 1020), "EVENT SYMBOLS — TRIGGER AT 3 (4P) · 4 (5P) · 4 (6P)" if lang == "en" else "SYMBOLES D'ÉVÉNEMENT — SEUIL : 3 (4J) · 4 (5J) · 4 (6J)", font=f_disp(36), fill=C_INK)
    sy = 1100
    sym_details = {
        "dynamite": {"en": "Triggering player immediately destroys 1 enemy building anywhere on the city board.", "fr": "Le joueur déclencheur détruit immédiatement 1 bâtiment adverse sur le plateau."},
        "vehicle": {"en": "Every player (starting with triggerer) may immediately move ALL of their pawns anywhere.", "fr": "Chaque joueur (en commençant par le déclencheur) peut immédiatement déplacer tous ses pions."},
        "war": {"en": "Triggering player strips 2 Corruption tokens from any one opponent of their choice.", "fr": "Le joueur déclencheur retire immédiatement 2 jetons Corruption à un adversaire au choix."},
        "elections": {"en": "Immediately pause action play and resolve a full Blind-Bid City Hall Election phase!", "fr": "Déclenche immédiatement une phase complète d'Élections secrètes à l'Hôtel de Ville !"},
        "reroll": {"en": "Every player may discard any number of Action cards from hand and draw back to the same count.", "fr": "Chaque joueur peut défausser autant de cartes Action qu'il le souhaite et en repiocher autant."},
    }
    for snm in ["dynamite", "vehicle", "war", "elections", "reroll"]:
        sm = SYMBOL_META[snm]
        draw_riso_shadow_box(d3, [120, sy, BOOK_W - 120, sy + 215], 18, C_CARD, shadow_col=sm["color"], offset=8, border_w=4)
        d3.ellipse([232 - 68 + 8, sy + 107 - 68 + 8, 232 + 68 + 8, sy + 107 + 68 + 8], fill=sm["color"])
        d3.ellipse([232 - 68, sy + 107 - 68, 232 + 68, sy + 107 + 68], fill=C_CARD, outline=C_INK, width=6)
        sic = get_icon(f"symbol_{snm}", 92)
        p3.paste(sic, (232 - 46, sy + 107 - 46), sic)
        d3.text((350, sy + 36), sm[lang], font=f_disp(34), fill=C_INK)
        yy = sy + 94
        for wl in textwrap.wrap(sym_details[snm][lang], 56):
            d3.text((350, yy), wl, font=f_body(27, "med"), fill=C_INK_SOFT)
            yy += 38
        sy += 245
    pages.append(p3)

    # PAGE 4: THE 7 ACTIONS (ILLUSTRATED 2-COLUMN ICON GRID)
    p4, d4 = new_page("3. THE 7 ACTIONS (TEAM-SHARED!)" if lang == "en" else "3. LES 7 ACTIONS (EN ÉQUIPE !)", C_TEAL, 4)
    lead4 = (
        "All actions EXCEPT Move benefit your ENTIRE TEAM! When you play a Team Action, both you and your partner(s) resolve it simultaneously."
        if lang == "en" else
        "Toutes les actions SAUF Déplacement profitent à TOUTE VOTRE ÉQUIPE ! Lorsque vous jouez une action Équipe, vos coéquipiers la résolvent aussi."
    )
    draw_centered_text(d4, (BOOK_W // 2, 310), lead4, f_body(29, "bold"), C_INK, max_width=1540)

    act_rules = [
        ("move", {"en": "Reposition ALL of your own Gangster pawns anywhere on the 8×6 city grid. Does NOT move teammates.", "fr": "Repositionnez TOUS vos propres pions malfrats sur n'importe quelles cases du plateau. Ne déplace pas vos coéquipiers."}),
        ("build", {"en": "Each team pawn on an empty plot constructs a Warehouse (holds 3 tokens), Drug Lab, or Weapons Factory for free.", "fr": "Chaque pion de l'équipe sur une case vide construit gratuitement un Entrepôt (3 places), un Labo de Drogue ou une Usine d'Armes."}),
        ("heist", {"en": "Rob any Bank where your team has ≥1 pawn. ALL pawns there (even rivals!) count toward headcount. Split costs, flip the reward, choose the replacement Tier (1–3), then each player with pawns there picks where their own pawns move!", "fr": "Braquez une Banque avec ≥1 pion équipe. TOUS les pions présents comptent. Partagez les coûts, prenez la récompense, choisissez le remplacement (Niv. 1–3), puis chaque joueur présent choisit où déplacer ses pions !"}),
        ("casino", {"en": "Take over any Casino where your team has ≥1 pawn (uses Drugs instead of Weapons). Same team cost-splitting, reward flip, replacement tier choice, and player-chosen pawn relocation as Bank Heist.", "fr": "Contrôlez un Casino avec ≥1 pion équipe (coût en Drogue). Même partage des coûts, récompense, choix du remplacement (Niv. 1–3) et redéploiement au choix que le Braquage."}),
        ("produce", {"en": "Each occupied Drug Lab or Weapons Factory owned by your team produces 1 token (into any of your Warehouses) AND advances +1 on its score track.", "fr": "Chaque Labo de Drogue ou Usine d'Armes occupé par un pion de l'équipe produit 1 jeton (dans un Entrepôt) ET avance de +1 sur sa piste."}),
        ("sell", {"en": "Any single team pawn standing on a corner Residence sells any number of stored tokens from your Warehouses: +1 Weapons/Drugs per token, or +1 chosen Weapons/Drugs/Corruption per Hostage.", "fr": "Un seul pion de l'équipe sur une Résidence vend autant de jetons stockés que voulu : +1 Arme/Drogue par jeton, ou +1 pt au choix (Arme/Drogue/Corruption) par Otage."}),
        ("kidnap", {"en": "Each team pawn standing on a corner Residence places 1 Hostage token into a Warehouse (if space allows) AND immediately grants +1 Corruption token.", "fr": "Chaque pion de l'équipe sur une Résidence ajoute 1 jeton Otage dans un Entrepôt (si de la place est libre) ET rapporte immédiatement +1 jeton Corruption."}),
    ]
    ay = 395
    for act, rtxt in act_rules:
        am = ACTION_META[act]
        h_box = 248 if act in ("heist", "casino") else 225
        draw_riso_shadow_box(d4, [120, ay, BOOK_W - 120, ay + h_box], 18, C_CARD, shadow_col=am["color"], offset=8, border_w=4)
        aic = get_icon(f"action_{act}", 140)
        p4.paste(aic, (152, ay + (h_box - 140) // 2), aic)
        d4.text((325, ay + 24), am[lang], font=f_disp(34), fill=C_INK)
        sc = am["scope"][lang]
        sw = int(d4.textlength(sc, font=f_body(20, "bold"))) + 26
        d4.rounded_rectangle([710, ay + 26, 710 + sw, ay + 62], radius=10, fill=am["color"], outline=C_INK, width=3)
        d4.text((723, ay + 31), sc, font=f_body(20, "bold"), fill=C_CARD if am["color"] != C_MUSTARD else C_INK)
        yy = ay + 82
        for wl in textwrap.wrap(rtxt[lang], 62):
            d4.text((325, yy), wl, font=f_body(25, "med"), fill=C_INK_SOFT)
            yy += 34
        ay += h_box + 26
    pages.append(p4)

    # PAGE 5: BLIND-BID ELECTIONS & CITY HALL ROLES (WITH PORTRAITS!)
    p5, d5 = new_page("4. BLIND-BID CITY HALL ELECTIONS" if lang == "en" else "4. ÉLECTIONS À L'HÔTEL DE VILLE", C_MUSTARD, 5)
    el_txt = (
        "Whenever Elections trigger (Symbol or Snap Elections), first run a 1-time SECRET UNLOCK VOTE: every player hides 0+ Corruption in their fist and reveals simultaneously (ALL tokens are discarded, pass or fail!). "
        "If the combined table pot is < 5, honest citizens keep City Hall clean and Elections are cancelled. If ≥ 5, all 3 offices unlock in strict order: (1) MAYOR → (2) COMMISSIONER → (3) GODFATHER. "
        "For each office, blind-bid remaining Corruption simultaneously (all bids discarded!). Highest team total assigns the seat (tie = vacant)."
        if lang == "en" else
        "Dès que les Élections se déclenchent, faites d'abord un VOTE SECRET DE DÉBLOCAGE : chacun cache 0+ Corruption dans son poing et révèle en même temps (TOUS les jetons sont défaussés, succès ou échec !). "
        "Si le pot total de la table est < 5, les citoyens honnêtes gardent la Mairie et les Élections sont annulées. Si ≥ 5, les 3 postes s'ouvrent : (1) MAIRE → (2) COMMISSAIRE → (3) PARRAIN. "
        "Pour chaque poste, misez secrètement votre Corruption restante (tout est défaussé). La plus haute somme d'équipe attribue le rôle (égalité = vacant)."
    )
    yy = 290
    for para in el_txt.split("\n"):
        for wl in textwrap.wrap(para, 62):
            d5.text((120, yy), wl, font=f_body(29, "med"), fill=C_INK)
            yy += 42
        yy += 18

    # 3 Illustrated Role Cards Side-by-Side!
    role_accents = [C_MUSTARD, C_COBALT, C_CORAL]
    for ri, (rid, rtitle, rpower, rart) in enumerate(ROLES):
        rx0 = 120 + ri * 535
        ry0 = 670
        draw_riso_shadow_box(d5, [rx0, ry0, rx0 + 495, ry0 + 960], 20, C_CARD, shadow_col=role_accents[ri], offset=10, border_w=5)
        rimg = cover_crop(Image.open(os.path.join(ART_RISO, rart)), 455, 560, 0.2)
        p5.paste(rimg, (rx0 + 20, ry0 + 20))
        d5.rounded_rectangle([rx0 + 20, ry0 + 20, rx0 + 475, ry0 + 580], radius=14, outline=C_INK, width=4)
        draw_centered_text(d5, (rx0 + 247, ry0 + 642), f"{ri+1}. {rtitle[lang]}", f_disp(26), C_INK, max_width=450)
        draw_perforated_line(d5, rx0 + 40, rx0 + 455, ry0 + 688, color=role_accents[ri], dash=10, gap=8, width=4)
        draw_centered_text(d5, (rx0 + 247, ry0 + 812), rpower[lang], f_body(25, "bold"), C_INK_SOFT, max_width=440, line_spacing=10)

    # Bottom Tip: Tier-3 Big Bank Example Visual!
    draw_riso_shadow_box(d5, [120, 1700, BOOK_W - 120, 2320], 20, C_CARD, shadow_col=C_CORAL, offset=10, border_w=5)
    d5.text((160, 1740), "READING BANK & CASINO COSTS AT A GLANCE" if lang == "en" else "LIRE LES COÛTS DES BANQUES & CASINOS", font=f_disp(32), fill=C_CORAL)
    sample_b = Image.open(os.path.join(root_dir, "tiles_venues", "bank_3a_front.png")).convert("RGB").resize((460, 460), Image.Resampling.LANCZOS)
    p5.paste(sample_b, (165, 1815))
    d5.rounded_rectangle([165, 1815, 625, 2275], radius=14, outline=C_INK, width=4)
    tip_txt = (
        "• STARS (1–3): Venue tier & reward power.\n"
        "• PAWNS: Total gangsters on the tile (ALL players' pawns count!).\n"
        "• WEAPONS / DRUGS: Combined team track points spent.\n"
        "• CORRUPTION & TOKENS: Combined team tokens discarded.\n"
        "• REPLACEMENT: Claimer flips the reward, picks a Tier 1–3 replacement, then each player with pawns there picks where their own pawns move!"
        if lang == "en" else
        "• ÉTOILES (1–3) : Niveau du lieu et puissance de la récompense.\n"
        "• PIONS : Total de pions présents sur la case (TOUS les joueurs comptent !).\n"
        "• ARMES / DROGUE : Total combiné de l'équipe sur la piste.\n"
        "• CORRUPTION & JETONS : Jetons défaussés par l'équipe.\n"
        "• REMPLACEMENT : Prenez la récompense, choisissez le niveau (1–3), puis chaque joueur présent choisit où déplacer ses pions !"
    )
    ty = 1835
    for ln in tip_txt.split("\n"):
        for wl in textwrap.wrap(ln, 44):
            d5.text((665, ty), wl, font=f_body(25, "bold" if wl.startswith("•") else "med"), fill=C_INK if wl.startswith("•") else C_INK_SOFT)
            ty += 34
        ty += 12
    pages.append(p5)

    # PAGE 6: END OF ROUND, SURPRISE EVENTS & WINNING THE GAME
    p6, d6 = new_page("5. END OF ROUND & VICTORY" if lang == "en" else "5. FIN DE MANCHE & VICTOIRE", C_CORAL, 6)
    eor_steps = (
        "1. DISCARD played Action cards from Passes 1 & 2.\n"
        "2. DRAW 2 Action cards each (max 6 in hand; reshuffle discard if empty).\n"
        "3. REFILL any empty Bank or Casino slots (if any remain empty).\n"
        "4. FLIP & RESOLVE 1 Surprise Event card from the Event deck!"
        if lang == "en" else
        "1. DÉFAUSSEZ toutes les cartes Action jouées aux Tours 1 et 2.\n"
        "2. PIOCHEZ 2 cartes Action chacun (max 6 en main ; mélangez si vide).\n"
        "3. COMPLÉTEZ les emplacements Banque/Casino vides.\n"
        "4. RÉVÉLEZ & RÉSOLVEZ 1 carte Événement surprise !"
    )
    draw_riso_shadow_box(d6, [120, 290, BOOK_W - 120, 620], 20, C_CARD, shadow_col=C_COBALT, offset=10, border_w=5)
    ey = 335
    for ln in eor_steps.split("\n"):
        d6.text((165, ey), ln, font=f_body(31, "bold"), fill=C_INK)
        ey += 64

    # 6 Surprise Events Visual Strip (3x2 mini-gallery)
    d6.text((120, 675), "THE 6 SURPRISE CITY EVENTS" if lang == "en" else "LES 6 ÉVÉNEMENTS SURPRISE", font=f_disp(36), fill=C_INK)
    for ei, (eid, etitle, edesc, eart) in enumerate(EVENTS):
        er, ec = divmod(ei, 3)
        ex0 = 120 + ec * 535
        ey0 = 745 + er * 435
        draw_riso_shadow_box(d6, [ex0, ey0, ex0 + 495, ey0 + 400], 16, C_CARD, shadow_col=C_MUSTARD, offset=7, border_w=4)
        eimg = cover_crop(Image.open(os.path.join(ART_RISO, eart)), 455, 225, 0.35)
        p6.paste(eimg, (ex0 + 20, ey0 + 18))
        d6.rounded_rectangle([ex0 + 20, ey0 + 18, ex0 + 475, ey0 + 243], radius=10, outline=C_INK, width=3)
        draw_centered_text(d6, (ex0 + 247, ey0 + 278), etitle[lang].upper(), f_disp(21), C_CORAL, max_width=450)
        draw_centered_text(d6, (ex0 + 247, ey0 + 342), edesc[lang], f_body(19, "med"), C_INK_SOFT, max_width=450, line_spacing=5)

    # Victory Banner at Bottom!
    draw_riso_shadow_box(d6, [120, 1665, BOOK_W - 120, 2310], 22, C_MUSTARD, shadow_col=C_INK, offset=12, border_w=6)
    draw_centered_text(d6, (BOOK_W // 2, 1745), "HOW TO WIN CARTEL CITY" if lang == "en" else "COMMENT GAGNER À CARTEL CITY", f_disp(44), C_INK)
    win_txt = (
        "Each boss secretly holds 1 Objective A and 1 Objective B.\n\n"
        "• DONE & REMOVED: The moment you complete an objective, it is permanently DONE — reveal and remove it! Once YOU remove both, you may secretly peek at your partner's.\n\n"
        "• INSTANT TEAM VICTORY: The first syndicate where EVERY member has completed & removed both of their objectives wins Cartel City immediately!"
        if lang == "en" else
        "Chaque joueur détient secrètement 1 Objectif A et 1 Objectif B.\n\n"
        "• VALIDÉ & RETIRÉ : Dès que vous validez un objectif, il est définitivement TERMINÉ — révélez-le et retirez-le ! Vos 2 objectifs retirés, regardez ceux de votre partenaire.\n\n"
        "• VICTOIRE IMMÉDIATE : La première équipe dont TOUS les membres ont validé et retiré leurs deux objectifs remporte immédiatement la partie !"
    )
    draw_centered_text(d6, (BOOK_W // 2, 2045), win_txt, f_body(29, "bold"), C_INK, max_width=1440, line_spacing=12)
    pages.append(p6)

    pdf_name = "Cartel_City_Rulebook_EN.pdf" if lang == "en" else "Cartel_City_Regles_FR.pdf"
    pages[0].save(
        os.path.join(out_dir, pdf_name),
        "PDF",
        resolution=300.0,
        save_all=True,
        append_images=pages[1:],
    )


def generate_pnp_a4_sheets(lang: str, root_dir: str):
    """Generates a ready-to-print A4 Cut-Sheet PDF (300 DPI) with crop marks so the game can be printed at any print shop immediately!"""
    A4_W, A4_H = 2480, 3508  # 210x297mm @ 300 DPI
    sheets = []

    def add_grid_sheets(file_paths, cols, rows, card_w, card_h, title, crop_bleed=BLEED):
        per_page = cols * rows
        margin_x = (A4_W - cols * card_w) // 2
        margin_y = (A4_H - rows * card_h) // 2 + 24
        for start in range(0, len(file_paths), per_page):
            batch = file_paths[start : start + per_page]
            pg = Image.new("RGB", (A4_W, A4_H), (255, 255, 255))
            d = ImageDraw.Draw(pg)
            d.text((80, 36), f"CARTEL CITY ({lang.upper()}) · {title} · Sheet {start // per_page + 1}", font=f_body(28, "bold"), fill=C_INK_SOFT)
            for idx, fp in enumerate(batch):
                r, c = divmod(idx, cols)
                x0 = margin_x + c * card_w
                y0 = margin_y + r * card_h
                im = Image.open(fp).convert("RGB")
                # Trim commercial 3mm bleed so PnP cards butt cleanly for single-cut scissors/guillotine!
                if crop_bleed > 0:
                    im = im.crop((crop_bleed, crop_bleed, im.width - crop_bleed, im.height - crop_bleed))
                im = im.resize((card_w, card_h), Image.Resampling.LANCZOS)
                pg.paste(im, (x0, y0))
                d.rectangle([x0, y0, x0 + card_w, y0 + card_h], outline=(160, 160, 170), width=2)
            # Outer crop tick lines
            for c in range(cols + 1):
                gx = margin_x + c * card_w
                d.line([(gx, margin_y - 35), (gx, margin_y - 8)], fill=C_INK, width=2)
                d.line([(gx, margin_y + rows * card_h + 8), (gx, margin_y + rows * card_h + 35)], fill=C_INK, width=2)
            for r in range(rows + 1):
                gy = margin_y + r * card_h
                d.line([(margin_x - 35, gy), (margin_x - 8, gy)], fill=C_INK, width=2)
                d.line([(margin_x + cols * card_w + 8, gy), (margin_x + cols * card_w + 35, gy)], fill=C_INK, width=2)
            sheets.append(pg)

    # Poker cards trimmed to exact 63x88mm @ 300 DPI = 744x1039px (3x3 = 2232x3117 fits A4 cleanly!)
    PW, PH = 744, 1039
    act_files = sorted(
        os.path.join(root_dir, "cards_action", fn)
        for fn in os.listdir(os.path.join(root_dir, "cards_action"))
        if fn.startswith("action_") and fn != "action_back.png"
    )
    add_grid_sheets(act_files, 3, 3, PW, PH, "ACTION CARDS (82)")

    obj_files = sorted(
        os.path.join(root_dir, "cards_objectives", fn)
        for fn in os.listdir(os.path.join(root_dir, "cards_objectives"))
        if fn.startswith("objective_") and "back" not in fn
    )
    evt_files = sorted(
        os.path.join(root_dir, "cards_events", fn)
        for fn in os.listdir(os.path.join(root_dir, "cards_events"))
        if fn.startswith("event_") and "back" not in fn
    )
    team_files = sorted(
        os.path.join(root_dir, "cards_teams", fn)
        for fn in os.listdir(os.path.join(root_dir, "cards_teams"))
        if fn.startswith("team_") and "back" not in fn
    )
    aid_files = [
        os.path.join(root_dir, "cards_player_aid", "player_aid_front.png"),
        os.path.join(root_dir, "cards_player_aid", "player_aid_back.png"),
    ] * 2
    add_grid_sheets(obj_files + evt_files + team_files + aid_files, 3, 3, PW, PH, "OBJECTIVES · EVENTS · TEAMS · AIDS")

    # Tarot Role Plaques (3 roles on 1 sheet)
    role_files = [os.path.join(root_dir, "cards_roles", f"role_{r}.png") for r in ("mayor", "commissioner", "godfather")]
    add_grid_sheets(role_files, 2, 2, 826, 1417, "CITY HALL ROLE PLAQUES (3)")

    # Square Venue Tiles (63x63mm = 744x744px -> 3x4 = 12 per page!)
    SW = 744
    v_fronts = sorted(
        os.path.join(root_dir, "tiles_venues", fn)
        for fn in os.listdir(os.path.join(root_dir, "tiles_venues"))
        if fn.endswith("_front.png")
    )
    v_backs = [p.replace("_front.png", "_back.png") for p in v_fronts]
    add_grid_sheets(v_fronts, 3, 4, SW, SW, "BANKS & CASINOS — FRONTS (24)")
    add_grid_sheets(v_backs, 3, 4, SW, SW, "BANKS & CASINOS — REWARD BACKS (24)")

    # Buildings (18 unique -> 4x5 @ 450px) & Tokens/Pawns/Markers (23 unique -> 6x8 @ 300px)
    bld_files = sorted(
        os.path.join(root_dir, "tiles_buildings", fn)
        for fn in os.listdir(os.path.join(root_dir, "tiles_buildings"))
        if fn.endswith(".png")
    )
    add_grid_sheets(bld_files, 4, 5, 450, 450, "BUILDINGS SAMPLE SHEET (6 COLORS × 3 TYPES)")

    tok_files = sorted(
        os.path.join(root_dir, "tokens", fn)
        for fn in os.listdir(os.path.join(root_dir, "tokens"))
        if fn.endswith(".png")
    )
    add_grid_sheets(tok_files, 6, 8, 300, 300, "PAWNS · TRACK MARKERS · TOKENS · PIZZA BOSS", crop_bleed=20)

    # Save 150 DPI A4 Print-and-Play PDF (crisp & compact ~25MB instead of 200MB!)
    out_pnp = os.path.join(root_dir, f"Cartel_City_PnP_A4_Sheets_{lang.upper()}.pdf")
    scaled = [s.resize((1240, 1754), Image.Resampling.LANCZOS) for s in sheets]
    scaled[0].save(out_pnp, "PDF", resolution=150.0, save_all=True, append_images=scaled[1:])
    print(f"  Generated PnP A4 Cut-Sheets PDF ({len(sheets)} sheets): {out_pnp}")


def main():
    import subprocess, sys
    print("=== Rendering v9 M4 Luis Barragán Modernist Atlas Board (EN + FR + Web Backdrop) ===")
    subprocess.check_call([sys.executable, os.path.join(BASE_DIR, "scripts", "render_editorial_board.py")])

    for lang in ["en", "fr"]:
        root = os.path.join(OUT_ROOT, lang)
        print(f"=== Generating {lang.upper()} v9 M4 BARRAGÁN Print Kit ===")
        generate_action_cards(lang, os.path.join(root, "cards_action"))
        generate_objective_cards(lang, os.path.join(root, "cards_objectives"))
        generate_venue_tiles(lang, os.path.join(root, "tiles_venues"))
        generate_event_cards(lang, os.path.join(root, "cards_events"))
        generate_team_cards(lang, os.path.join(root, "cards_teams"))
        generate_role_plaques(lang, os.path.join(root, "cards_roles"))
        generate_player_aid(lang, os.path.join(root, "cards_player_aid"))
        generate_buildings_and_tokens(
            lang,
            os.path.join(root, "tiles_buildings"),
            os.path.join(root, "tokens"),
        )
        # Box Front + Retail Box Back (embeds v9 M4 Barragán Board!)
        generate_box_front_and_back(lang, os.path.join(root, "box"), root)
        # Ready-to-Print A4 PnP Cut-Sheet PDF
        generate_pnp_a4_sheets(lang, root)
        print(f"Completed {lang.upper()} v9 M4 Barragán Print Kit!")

    print("=== Rendering v9 M4 12-Page Swiss Editorial Rulebook PDFs (EN + FR) ===")
    subprocess.check_call([sys.executable, os.path.join(BASE_DIR, "scripts", "render_editorial_rulebook.py")])


if __name__ == "__main__":
    main()
