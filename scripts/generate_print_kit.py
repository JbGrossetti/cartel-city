#!/usr/bin/env python3
"""
Cartel City — Commercial Print-on-Demand Generator v3 (300 DPI + 3mm Bleed)
Brand Direction: LOGO 2A (Crown-A CARTEL CITY) x DIRECTION 1 (Risograph Heist Pop — Mucho Barcelona x Saul Bass)
Typography: Archivo Black (matches Logo 2A geometric display) + Space Grotesk (rules & stats)
Iconography & Art: 19 Saul Bass cut-paper Risograph icons + 8 editorial Risograph heist illustrations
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

# Direction 1: Risograph Heist Pop Palette
C_PAPER = (244, 239, 225)       # Warm archival cream stock
C_CARD = (255, 253, 247)        # Crisp warm white panel
C_PAPER_DARK = (232, 223, 200)
C_INK = (22, 22, 27)            # Overprint ink black
C_INK_SOFT = (74, 74, 88)
C_CORAL = (240, 78, 62)         # Fluorescent Risograph coral-red
C_COBALT = (30, 92, 230)        # Electric Risograph cobalt
C_MUSTARD = (244, 196, 39)      # Risograph mustard yellow
C_TEAL = (20, 155, 122)         # Risograph emerald teal
C_OVERPRINT = (42, 31, 94)      # Multiply indigo overlap

PLAYER_COLORS = [
    ("crimson", C_CORAL, {"en": "Coral", "fr": "Corail"}),
    ("cobalt", C_COBALT, {"en": "Cobalt", "fr": "Cobalt"}),
    ("amber", C_MUSTARD, {"en": "Mustard", "fr": "Moutarde"}),
    ("emerald", C_TEAL, {"en": "Teal", "fr": "Turquoise"}),
    ("magenta", (217, 56, 138), {"en": "Magenta", "fr": "Magenta"}),
    ("lime", (125, 178, 36), {"en": "Olive", "fr": "Olive"}),
]

ACTION_META = {
    "move": {"en": "MOVE", "fr": "DÉPLACEMENT", "scope": {"en": "PLAYER ONLY", "fr": "JOUEUR SEUL"}, "color": C_MUSTARD},
    "build": {"en": "BUILD", "fr": "CONSTRUCTION", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": C_TEAL},
    "heist": {"en": "BANK HEIST", "fr": "BRAQUAGE", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": C_CORAL},
    "casino": {"en": "CASINO", "fr": "CASINO", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": C_COBALT},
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

OBJECTIVES = [
    ("A_01", "A", {"en": "Ransom Empire", "fr": "Empire des Otages"}, {"en": "Store 7 Hostage tokens in your warehouses.", "fr": "Avoir 7 jetons Otage stockés dans vos entrepôts."}, "riso_city_chaos.png"),
    ("A_02", "A", {"en": "White Gold Stash", "fr": "Stock de Drogue"}, {"en": "Store 6 Drug tokens in your warehouses.", "fr": "Avoir 6 jetons Drogue stockés dans vos entrepôts."}, "riso_casino_caper.png"),
    ("A_03", "A", {"en": "Secret Armory", "fr": "Arsenal Secret"}, {"en": "Store 6 Weapon tokens in your warehouses.", "fr": "Avoir 6 jetons Arme stockés dans vos entrepôts."}, "riso_bank_heist.png"),
    ("A_04", "A", {"en": "Untouchable", "fr": "Intouchable"}, {"en": "Hold 10 Corruption tokens in your reserve.", "fr": "Réunir 10 jetons Corruption."}, "riso_role_godfather.png"),
    ("A_05", "A", {"en": "Kingpin of Narco", "fr": "Baron de la Drogue"}, {"en": "Reach level 10 on the Drugs track.", "fr": "Atteindre 10 sur la piste de Drogue."}, "riso_casino_caper.png"),
    ("A_06", "A", {"en": "Warlord", "fr": "Seigneur de Guerre"}, {"en": "Reach level 10 on the Weapons track.", "fr": "Atteindre 10 sur la piste des Armes."}, "riso_city_chaos.png"),
    ("A_07", "A", {"en": "Full Supply Chain", "fr": "Trafic Diversifié"}, {"en": "Store at least 2 Drugs, 2 Weapons, and 2 Hostages.", "fr": "Stocker au moins 2 Drogues, 2 Armes et 2 Otages."}, "riso_cover_art.png"),
    ("B_01", "B", {"en": "City Hall", "fr": "Devenir le Maire"}, {"en": "Hold the Mayor role.", "fr": "Détenir le rôle du Maire."}, "riso_role_mayor.png"),
    ("B_02", "B", {"en": "Dirty Badge", "fr": "Devenir le Commissaire"}, {"en": "Hold the Commissioner role.", "fr": "Détenir le rôle du Commissaire."}, "riso_role_commissioner.png"),
    ("B_03", "B", {"en": "Crown of Steel", "fr": "Devenir le Parrain"}, {"en": "Hold the Godfather role.", "fr": "Détenir le rôle du Parrain."}, "riso_role_godfather.png"),
    ("B_04", "B", {"en": "Neon Strip Monopoly", "fr": "Contrôler 3 Casinos"}, {"en": "Your team controls 3 Casinos of any tier.", "fr": "Contrôler 3 casinos (en équipe)."}, "riso_casino_caper.png"),
    ("B_05", "B", {"en": "Take the Big Jack", "fr": "Contrôler un Big Jack"}, {"en": "Your team controls a 3-Star Big Jack Casino.", "fr": "Contrôler un Big Jack — casino niveau 3 (en équipe)."}, "riso_casino_caper.png"),
    ("B_06", "B", {"en": "Crack the Big Bank", "fr": "Braquer une Big Bank"}, {"en": "Your team robs a 3-Star Big Bank.", "fr": "Braquer une Big Bank — banque niveau 3 (en équipe)."}, "riso_bank_heist.png"),
    ("B_07", "B", {"en": "Vault Breakers", "fr": "Braquer 3 Banques"}, {"en": "Your team robs 3 Banks of any tier.", "fr": "Braquer 3 banques (en équipe)."}, "riso_bank_heist.png"),
]

BANKS = [
    ("bank_1a", 1, {"en": "Corner Credit Union", "fr": "Caisse de Quartier"}, {"en": "2 Pawns · 2 Weapons", "fr": "2 Pions · 2 Armes"}, {"en": "+2 Drugs\n+2 Corruption", "fr": "+2 Drogue\n+2 Corruption"}),
    ("bank_1b", 1, {"en": "Harbor Savings", "fr": "Banque du Port"}, {"en": "2 Pawns · 2 Weapons", "fr": "2 Pions · 2 Armes"}, {"en": "1 Free Warehouse\n+2 Drugs", "fr": "1 Entrepôt gratuit\n+2 Drogue"}),
    ("bank_1c", 1, {"en": "Metro Trust", "fr": "Crédit Métro"}, {"en": "2 Pawns · 2 Weapons", "fr": "2 Pions · 2 Armes"}, {"en": "1 Free Drug Lab\n+2 Corruption", "fr": "1 Labo Drogue gratuit\n+2 Corruption"}),
    ("bank_1d", 1, {"en": "Municipal Vault", "fr": "Coffre Municipal"}, {"en": "2 Pawns · 2 Weapons", "fr": "2 Pions · 2 Armes"}, {"en": "+4 Corruption", "fr": "+4 Corruption"}),
    ("bank_2a", 2, {"en": "Banco Central", "fr": "Banco Central"}, {"en": "3 Pawns · 4 Weapons\n2 Corruption", "fr": "3 Pions · 4 Armes\n2 Corruption"}, {"en": "+5 Drugs\n+2 Corruption", "fr": "+5 Drogue\n+2 Corruption"}),
    ("bank_2b", 2, {"en": "Armored Clearinghouse", "fr": "Banque Blindée"}, {"en": "3 Pawns · 4 Weapons\n2 Corruption", "fr": "3 Pions · 4 Armes\n2 Corruption"}, {"en": "1 Warehouse + 1 Factory\n+3 Drugs", "fr": "1 Entrepôt + 1 Usine\n+3 Drogue"}),
    ("bank_2c", 2, {"en": "Pacific Bullion", "fr": "Réserve Pacifique"}, {"en": "3 Pawns · 4 Weapons\n2 Corruption", "fr": "3 Pions · 4 Armes\n2 Corruption"}, {"en": "2 Free Buildings (Choice)\n+2 Drugs", "fr": "2 Bâtiments au choix\n+2 Drogue"}),
    ("bank_2d", 2, {"en": "Offshore Exchange", "fr": "Banque Offshore"}, {"en": "3 Pawns · 4 Weapons\n2 Corruption", "fr": "3 Pions · 4 Armes\n2 Corruption"}, {"en": "+6 Corruption\n+2 Drugs", "fr": "+6 Corruption\n+2 Drogue"}),
    ("bank_3a", 3, {"en": "BIG BANK\nFederal Reserve", "fr": "BIG BANK\nRéserve Fédérale"}, {"en": "4 Pawns · 7 Weapons\n4 Corruption · 1 Weapon Token", "fr": "4 Pions · 7 Armes\n4 Corruption · 1 Jeton Arme"}, {"en": "Jump to 10 on BOTH Tracks\n+4 Corruption", "fr": "Passez à 10 sur les 2 pistes\n+4 Corruption"}),
    ("bank_3b", 3, {"en": "BIG BANK\nSovereign Vault", "fr": "BIG BANK\nCoffre Souverain"}, {"en": "4 Pawns · 7 Weapons\n4 Corruption · 1 Weapon Token", "fr": "4 Pions · 7 Armes\n4 Corruption · 1 Jeton Arme"}, {"en": "Claim Any 1 Election Role\n+4 Drugs", "fr": "Prenez 1 Rôle au choix\n+4 Drogue"}),
    ("bank_3c", 3, {"en": "BIG BANK\nGold Depository", "fr": "BIG BANK\nDépôt d'Or"}, {"en": "4 Pawns · 7 Weapons\n4 Corruption · 1 Weapon Token", "fr": "4 Pions · 7 Armes\n4 Corruption · 1 Jeton Arme"}, {"en": "Fill ALL your Warehouses\n(+Track / Corruption bonuses)", "fr": "Remplissez tous vos entrepôts\n(+Bonus pistes / corruption)"}),
    ("bank_3d", 3, {"en": "BIG BANK\nCartel Treasury", "fr": "BIG BANK\nTrésor du Cartel"}, {"en": "4 Pawns · 7 Weapons\n4 Corruption · 1 Weapon Token", "fr": "4 Pions · 7 Armes\n4 Corruption · 1 Jeton Arme"}, {"en": "Claim 1 Extra Bank/Casino (Tier 1–2)\n+3 Corruption", "fr": "Prenez 1 Banque/Casino (Niv. 1–2)\n+3 Corruption"}),
]

CASINOS = [
    ("casino_1a", 1, {"en": "El Dorado Lounge", "fr": "Salon El Dorado"}, {"en": "2 Pawns · 2 Drugs", "fr": "2 Pions · 2 Drogue"}, {"en": "+2 Weapons\n+2 Corruption", "fr": "+2 Armes\n+2 Corruption"}),
    ("casino_1b", 1, {"en": "Velvet Dice Club", "fr": "Club Velours"}, {"en": "2 Pawns · 2 Drugs", "fr": "2 Pions · 2 Drogue"}, {"en": "1 Free Warehouse\n+2 Weapons", "fr": "1 Entrepôt gratuit\n+2 Armes"}),
    ("casino_1c", 1, {"en": "Neon Roulette", "fr": "Roulette Néon"}, {"en": "2 Pawns · 2 Drugs", "fr": "2 Pions · 2 Drogue"}, {"en": "1 Free Weapons Factory\n+2 Corruption", "fr": "1 Usine Armes gratuite\n+2 Corruption"}),
    ("casino_1d", 1, {"en": "Midnight Poker Den", "fr": "Cercle de Minuit"}, {"en": "2 Pawns · 2 Drugs", "fr": "2 Pions · 2 Drogue"}, {"en": "+4 Corruption", "fr": "+4 Corruption"}),
    ("casino_2a", 2, {"en": "Grand Mirage Palace", "fr": "Palais Grand Mirage"}, {"en": "3 Pawns · 4 Drugs\n2 Corruption", "fr": "3 Pions · 4 Drogue\n2 Corruption"}, {"en": "+5 Weapons\n+2 Corruption", "fr": "+5 Armes\n+2 Corruption"}),
    ("casino_2b", 2, {"en": "Aztec Crown Resort", "fr": "Couronne Aztèque"}, {"en": "3 Pawns · 4 Drugs\n2 Corruption", "fr": "3 Pions · 4 Drogue\n2 Corruption"}, {"en": "1 Warehouse + 1 Drug Lab\n+3 Weapons", "fr": "1 Entrepôt + 1 Labo\n+3 Armes"}),
    ("casino_2c", 2, {"en": "La Santa Royale", "fr": "La Santa Royale"}, {"en": "3 Pawns · 4 Drugs\n2 Corruption", "fr": "3 Pions · 4 Drogue\n2 Corruption"}, {"en": "2 Free Buildings (Choice)\n+2 Weapons", "fr": "2 Bâtiments au choix\n+2 Armes"}),
    ("casino_2d", 2, {"en": "Golden Flamingo", "fr": "Flamant d'Or"}, {"en": "3 Pawns · 4 Drugs\n2 Corruption", "fr": "3 Pions · 4 Drogue\n2 Corruption"}, {"en": "+6 Corruption\n+2 Weapons", "fr": "+6 Corruption\n+2 Armes"}),
    ("casino_3a", 3, {"en": "BIG JACK\nImperial Strip", "fr": "BIG JACK\nImpérial"}, {"en": "4 Pawns · 7 Drugs\n4 Corruption · 1 Drug Token", "fr": "4 Pions · 7 Drogue\n4 Corruption · 1 Jeton Drogue"}, {"en": "Jump to 10 on BOTH Tracks\n+4 Corruption", "fr": "Passez à 10 sur les 2 pistes\n+4 Corruption"}),
    ("casino_3b", 3, {"en": "BIG JACK\nDiamond Bellagio", "fr": "BIG JACK\nDiamant"}, {"en": "4 Pawns · 7 Drugs\n4 Corruption · 1 Drug Token", "fr": "4 Pions · 7 Drogue\n4 Corruption · 1 Jeton Drogue"}, {"en": "Claim Any 1 Election Role\n+4 Weapons", "fr": "Prenez 1 Rôle au choix\n+4 Armes"}),
    ("casino_3c", 3, {"en": "BIG JACK\nSyndicate Penthouse", "fr": "BIG JACK\nPenthouse"}, {"en": "4 Pawns · 7 Drugs\n4 Corruption · 1 Drug Token", "fr": "4 Pions · 7 Drogue\n4 Corruption · 1 Jeton Drogue"}, {"en": "Sell ALL Team Stock Immediately\nat +2 pts per token", "fr": "Vendez tout le stock équipe\nà +2 pts par jeton"}),
    ("casino_3d", 3, {"en": "BIG JACK\nHigh Roller Citadel", "fr": "BIG JACK\nCitadelle"}, {"en": "4 Pawns · 7 Drugs\n4 Corruption · 1 Drug Token", "fr": "4 Pions · 7 Drogue\n4 Corruption · 1 Jeton Drogue"}, {"en": "Claim 1 Extra Casino/Bank (Tier 1–2)\n+3 Corruption", "fr": "Prenez 1 Casino/Banque (Niv. 1–2)\n+3 Corruption"}),
]

EVENTS = [
    ("01_economic_crisis", {"en": "Economic Crisis", "fr": "Crise économique"}, {"en": "Every player gains +1 Gangster pawn (maximum 4, or 5 for Godfather).", "fr": "Chaque joueur gagne 1 pion malfrat supplémentaire (max 4, ou 5 pour le Parrain)."}, "riso_city_chaos.png"),
    ("02_construction_boom", {"en": "Construction Boom", "fr": "Vague de construction"}, {"en": "Every player builds 1 building of their choice for free on any empty plot.", "fr": "Chaque joueur construit gratuitement 1 bâtiment de son choix sur une case vide."}, "riso_cover_art.png"),
    ("03_friendly_negotiation", {"en": "Friendly Negotiation", "fr": "Négociation à l'amiable"}, {"en": "Each player may discard any number of cards and draw back up to 7.", "fr": "Chaque joueur peut défausser puis piocher autant de cartes qu'il le souhaite."}, "riso_casino_caper.png"),
    ("04_season_change", {"en": "Change of Season", "fr": "Changement de saison"}, {"en": "Reshuffle the entire Event discard pile back into the Event deck.", "fr": "Mélangez toute la pile de défausse d'événements dans la pioche."}, "riso_board_map.png"),
    ("05_weekend", {"en": "Cartel Weekend", "fr": "Week-end"}, {"en": "All players immediately reposition all of their pawns anywhere on the city grid.", "fr": "Tous les joueurs peuvent immédiatement déplacer tous leurs personnages."}, "riso_bank_heist.png"),
    ("06_elections", {"en": "Snap Elections", "fr": "Élections"}, {"en": "City Hall is up for grabs! Immediately resolve a full blind-bid Election phase.", "fr": "Une phase complète d'élections à enchères secrètes se déclenche immédiatement."}, "riso_role_mayor.png"),
]

ROLES = [
    ("mayor", {"en": "THE MAYOR", "fr": "LE MAIRE"}, {"en": "On election: Randomly replace 1 secret objective of any player (same pile A or B).", "fr": "À son élection : change aléatoirement 1 objectif d'un joueur au choix (même pile A ou B)."}, "riso_role_mayor.png"),
    ("commissioner", {"en": "THE COMMISSIONER", "fr": "LE COMMISSAIRE"}, {"en": "On election: Seize control of ALL buildings belonging to one chosen player.", "fr": "À son élection : prend le contrôle de TOUS les bâtiments d'un joueur au choix."}, "riso_role_commissioner.png"),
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


def draw_riso_shadow_box(draw, rect, radius, fill, shadow_col=C_INK, offset=8, border_w=4):
    x0, y0, x1, y1 = rect
    draw.rounded_rectangle([x0 + offset, y0 + offset, x1 + offset, y1 + offset], radius=radius, fill=shadow_col)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=C_INK, width=border_w)


def draw_rubber_stamp(img: Image.Image, text: str, cx: int, cy: int, color=C_CORAL, angle=-7):
    stamp = Image.new("RGBA", (320, 140), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle([8, 22, 312, 118], radius=14, fill=(*C_CARD, 236), outline=(*color, 235), width=6)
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
    # Misregistered riso accent frame corner ticks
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
    # Bold diagonal Risograph split on back!
    d.polygon([(w, 0), (w, h), (0, h)], fill=C_PAPER)
    draw_halftone_band(img, SAFE, SAFE, w - SAFE, h - SAFE, C_INK, step=22, r=3)
    d = ImageDraw.Draw(img)
    draw_riso_shadow_box(d, [110, h // 2 - 190, w - 110, h // 2 + 190], 28, C_CARD, shadow_col=accent_col, offset=12, border_w=6)
    paste_logo(img, w - 310, w // 2, h // 2 - 10, variant="riso")
    draw_riso_card_frame(img, accent=accent_col)
    draw_centered_text(d, (w // 2, h - 145), subtitle.upper(), f_disp(34), C_INK)
    return img


def generate_action_cards(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    deck = build_action_deck_spec()
    for num, (a1, a2), sym in deck:
        c1 = ACTION_META[a1]["color"]
        c2 = ACTION_META[a2]["color"]
        smeta = SYMBOL_META[sym]

        img = Image.new("RGB", (POKER_W, POKER_H), C_PAPER)
        d = ImageDraw.Draw(img)
        # Signature Diagonal Risograph Color Slash (Direction 1 DNA!)
        d.polygon([(0, 0), (POKER_W, 0), (POKER_W, 290), (0, 620)], fill=c1)
        d.polygon([(0, 620), (POKER_W, 290), (POKER_W, POKER_H), (0, POKER_H)], fill=C_PAPER)
        draw_halftone_band(img, SAFE, 620, POKER_W - SAFE, POKER_H - SAFE, c2, step=18, r=3, alpha=34)

        d = ImageDraw.Draw(img)
        draw_riso_card_frame(img, accent=c2)

        # Corner playing-card index top-left & top-right
        d.text((100, 96), "ACTION", font=f_disp(26), fill=C_CARD if c1 != C_MUSTARD else C_INK)
        mini_sym = get_icon(f"symbol_{sym}", 64)
        d.ellipse([POKER_W - 166, 86, POKER_W - 92, 160], fill=C_CARD, outline=C_INK, width=4)
        img.paste(mini_sym, (POKER_W - 161, 91), mini_sym)

        # Two crisp offset-shadow Risograph Action Cards inside the split field
        for idx, act in enumerate([a1, a2]):
            y0 = 178 + idx * 276
            y1 = y0 + 236
            meta = ACTION_META[act]
            col = meta["color"]
            draw_riso_shadow_box(d, [102, y0, POKER_W - 102, y1], 22, C_CARD, shadow_col=C_INK, offset=9, border_w=5)
            ic = get_icon(f"action_{act}", 156)
            img.paste(ic, (124, (y0 + y1) // 2 - 78), ic)
            d.text((296, y0 + 54), meta[lang], font=f_disp(42), fill=C_INK)
            scope_txt = meta["scope"][lang]
            sw = int(d.textlength(scope_txt, font=f_body(22, "bold"))) + 30
            d.rounded_rectangle([296, y0 + 124, 296 + sw, y0 + 166], radius=10, fill=col, outline=C_INK, width=3)
            d.text((311, y0 + 131), scope_txt, font=f_body(22, "bold"), fill=C_CARD if col != C_MUSTARD else C_INK)

        # Jagged OR / OU Surprise Badge
        draw_starburst(d, POKER_W // 2, 434, 46, 33, 12, C_MUSTARD, outline=C_INK, width=4)
        draw_centered_text(d, (POKER_W // 2, 434), "OR" if lang == "en" else "OU", f_disp(22), C_INK)

        # Perforated divider + Bottom Starburst Event Symbol
        draw_perforated_line(d, 102, POKER_W - 102, 730, color=C_INK, dash=14, gap=10, width=4)
        draw_starburst(d, 196, 882, 104, 82, 16, smeta["color"], outline=C_INK, width=4)
        d.ellipse([196 - 68, 882 - 68, 196 + 68, 882 + 68], fill=C_CARD, outline=C_INK, width=4)
        sic = get_icon(f"symbol_{sym}", 104)
        img.paste(sic, (196 - 52, 882 - 52), sic)

        d.text((322, 818), smeta[lang], font=f_disp(36), fill=C_INK)
        d.text((322, 876), smeta["desc"][lang], font=f_body(24, "bold"), fill=C_INK_SOFT)
        d.text((322, 924), "3 (4P) · 4 (5P) · 5 (6P)" if lang == "en" else "3 (4J) · 4 (5J) · 5 (6J)", font=f_body(20, "bold"), fill=C_CORAL)

        img.save(os.path.join(out_dir, f"action_{num:02d}_{a1}_{a2}_{sym}.png"), dpi=(300, 300))

    generate_card_back(POKER_W, POKER_H, "ACTION", C_CORAL, C_COBALT).save(
        os.path.join(out_dir, "action_back.png"), dpi=(300, 300)
    )


def generate_objective_cards(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    for oid, pile, title, desc, art_fn in OBJECTIVES:
        accent = C_COBALT if pile == "A" else C_CORAL
        img = Image.new("RGB", (POKER_W, POKER_H), C_PAPER)
        d = ImageDraw.Draw(img)
        # Diagonal header splash
        d.polygon([(0, 0), (POKER_W, 0), (POKER_W, 180), (0, 290)], fill=accent)

        # Framed Risograph Editorial Illustration
        art = cover_crop(Image.open(os.path.join(ART_RISO, art_fn)), POKER_W - 210, 460, 0.30)
        draw_riso_shadow_box(d, [105, 175, POKER_W - 105, 635], 18, C_CARD, shadow_col=C_INK, offset=10, border_w=5)
        img.paste(art, (105, 175))
        d.rounded_rectangle([105, 175, POKER_W - 105, 635], radius=18, outline=C_INK, width=5)

        draw_riso_card_frame(img, accent=accent)

        # Pile Badge top left
        pill_txt = f"{'OBJECTIVE' if lang == 'en' else 'OBJECTIF'} {pile}"
        pw = int(d.textlength(pill_txt, font=f_disp(28))) + 44
        draw_riso_shadow_box(d, [98, 94, 98 + pw, 152], 12, C_MUSTARD, shadow_col=C_INK, offset=5, border_w=4)
        d.text((120, 108), pill_txt, font=f_disp(28), fill=C_INK)

        draw_centered_text(d, (POKER_W // 2, 718), title[lang].upper(), f_disp(42), C_INK, max_width=620)
        draw_perforated_line(d, 130, POKER_W - 130, 790, color=accent, dash=14, gap=10, width=4)
        draw_centered_text(d, (POKER_W // 2, 888), desc[lang], f_body(32, "bold"), C_INK_SOFT, max_width=600, line_spacing=12)

        # Rubber stamp bottom-right!
        draw_rubber_stamp(img, "TOP SECRET" if lang == "en" else "SECRET", POKER_W - 220, 990, color=accent, angle=-8)

        img.save(os.path.join(out_dir, f"objective_{oid}.png"), dpi=(300, 300))

    generate_card_back(POKER_W, POKER_H, "OBJECTIVE A" if lang == "en" else "OBJECTIF A", C_COBALT, C_MUSTARD).save(
        os.path.join(out_dir, "objective_back_pile_A.png"), dpi=(300, 300)
    )
    generate_card_back(POKER_W, POKER_H, "OBJECTIVE B" if lang == "en" else "OBJECTIF B", C_CORAL, C_MUSTARD).save(
        os.path.join(out_dir, "objective_back_pile_B.png"), dpi=(300, 300)
    )


def generate_venue_tiles(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    for kind, items in [("bank", BANKS), ("casino", CASINOS)]:
        accent = C_CORAL if kind == "bank" else C_COBALT
        icon_nm = "action_heist" if kind == "bank" else "action_casino"
        label = ("BANK" if lang == "en" else "BANQUE") if kind == "bank" else "CASINO"

        for vid, tier, name, cost, reward in items:
            # FRONT (Cost) — Perforated Banknote Risograph Card
            front = Image.new("RGB", (SQUARE_W, SQUARE_H), C_PAPER)
            d = ImageDraw.Draw(front)
            d.polygon([(0, 0), (SQUARE_W, 0), (SQUARE_W, 250), (0, 370)], fill=accent)
            draw_riso_card_frame(front, accent=accent)

            draw_stars_row(d, SQUARE_W // 2 + 40, 138, tier, r_outer=32, r_inner=14, spacing=74, fill=C_MUSTARD, outline=C_INK, width=4)
            ic = get_icon(icon_nm, 88)
            d.ellipse([96, 94, 224, 222], fill=C_CARD, outline=C_INK, width=5)
            front.paste(ic, (160 - 44, 158 - 44), ic)
            draw_centered_text(d, (SQUARE_W // 2 + 40, 212), label, f_disp(30), C_CARD)

            draw_riso_shadow_box(d, [100, 278, SQUARE_W - 100, 446], 18, C_CARD, shadow_col=C_INK, offset=8, border_w=5)
            draw_centered_text(d, (SQUARE_W // 2, 362), name[lang].upper(), f_disp(38), C_INK, max_width=590, line_spacing=8)

            draw_riso_shadow_box(d, [100, 484, SQUARE_W - 100, 710], 18, C_MUSTARD if tier == 3 else C_PAPER_DARK, shadow_col=accent, offset=8, border_w=5)
            draw_centered_text(d, (SQUARE_W // 2, 526), "COST TO CLAIM" if lang == "en" else "COÛT DU BRAQUAGE", f_body(22, "bold"), C_INK)
            draw_centered_text(d, (SQUARE_W // 2, 622), cost[lang], f_body(32, "bold"), C_INK, max_width=560, line_spacing=10)
            front.save(os.path.join(out_dir, f"{vid}_front.png"), dpi=(300, 300))

            # BACK (Reward)
            back = Image.new("RGB", (SQUARE_W, SQUARE_H), C_PAPER)
            db = ImageDraw.Draw(back)
            db.polygon([(0, 0), (SQUARE_W, 0), (SQUARE_W, 240), (0, 340)], fill=C_TEAL)
            draw_riso_card_frame(back, accent=C_TEAL)
            draw_stars_row(db, SQUARE_W // 2, 138, tier, r_outer=32, r_inner=14, spacing=74, fill=C_MUSTARD, outline=C_INK, width=4)
            draw_centered_text(db, (SQUARE_W // 2, 220), "HEIST REWARD" if lang == "en" else "RÉCOMPENSE", f_disp(32), C_CARD)
            draw_riso_shadow_box(db, [100, 300, SQUARE_W - 100, 650], 22, C_CARD, shadow_col=C_TEAL, offset=10, border_w=5)
            draw_centered_text(db, (SQUARE_W // 2, 475), reward[lang], f_body(38, "bold"), C_INK, max_width=560, line_spacing=16)
            draw_centered_text(db, (SQUARE_W // 2, 716), name[lang].replace("\n", " — "), f_body(22, "bold"), C_INK_SOFT)
            back.save(os.path.join(out_dir, f"{vid}_back.png"), dpi=(300, 300))


def generate_event_cards(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    for eid, title, desc, art_fn in EVENTS:
        img = Image.new("RGB", (POKER_W, POKER_H), C_PAPER)
        d = ImageDraw.Draw(img)
        d.polygon([(0, 0), (POKER_W, 0), (POKER_W, 220), (0, 320)], fill=C_MUSTARD)

        art = cover_crop(Image.open(os.path.join(ART_RISO, art_fn)), POKER_W - 210, 450, 0.35)
        draw_riso_shadow_box(d, [105, 180, POKER_W - 105, 630], 18, C_CARD, shadow_col=C_CORAL, offset=10, border_w=5)
        img.paste(art, (105, 180))
        d.rounded_rectangle([105, 180, POKER_W - 105, 630], radius=18, outline=C_INK, width=5)

        draw_riso_card_frame(img, accent=C_CORAL)
        tag = "CITY EVENT!" if lang == "en" else "ÉVÉNEMENT !"
        draw_starburst(d, 230, 128, 80, 60, 14, C_CORAL, outline=C_INK, width=4)
        draw_centered_text(d, (230, 128), "EVENT" if lang == "en" else "CHOC", f_disp(24), C_CARD)
        d.text((330, 108), tag, font=f_disp(32), fill=C_INK)

        draw_centered_text(d, (POKER_W // 2, 715), title[lang].upper(), f_disp(42), C_INK, max_width=620)
        draw_perforated_line(d, 130, POKER_W - 130, 790, color=C_CORAL, dash=14, gap=10, width=4)
        draw_centered_text(d, (POKER_W // 2, 910), desc[lang], f_body(32, "bold"), C_INK_SOFT, max_width=610, line_spacing=14)
        img.save(os.path.join(out_dir, f"event_{eid}.png"), dpi=(300, 300))

    generate_card_back(POKER_W, POKER_H, "SURPRISE EVENT" if lang == "en" else "ÉVÉNEMENT", C_MUSTARD, C_CORAL).save(
        os.path.join(out_dir, "event_back.png"), dpi=(300, 300)
    )


def generate_role_plaques(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    accents = {"mayor": C_MUSTARD, "commissioner": C_COBALT, "godfather": C_CORAL}
    for rid, title, power, art_fn in ROLES:
        acc = accents[rid]
        img = Image.new("RGB", (TAROT_W, TAROT_H), C_PAPER)
        d = ImageDraw.Draw(img)
        d.polygon([(0, 0), (TAROT_W, 0), (TAROT_W, 300), (0, 440)], fill=acc)

        art = cover_crop(Image.open(os.path.join(ART_RISO, art_fn)), TAROT_W - 210, 860, 0.2)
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
    draw_centered_text(db, (POKER_W // 2, 158), "Trigger: 3 (4p) · 4 (5p) · 5 (6p)" if lang == "en" else "Déclenche : 3 (4j) · 4 (5j) · 5 (6j)", f_body(22, "bold"), C_MUSTARD)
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
        "1. Beat 1: Play Vertical (now) OR Horizontal (bank)\n"
        "2. Beat 2: Play 2nd card (+ banked card in chosen order)\n"
        "3. End of Round: Draw 2, Refill Venues, Flip 1 Event\n"
        "4. Elections: Blind-bid Mayor -> Commissioner -> Godfather"
        if lang == "en"
        else
        "1. Tour 1 : Vertical (immédiat) OU Horizontal (stocké)\n"
        "2. Tour 2 : Jouez 2e carte (+ carte stockée au choix)\n"
        "3. Fin de manche : Piochez 2, Banques/Casinos, 1 Événement\n"
        "4. Élections : Enchère secrète Maire -> Commissaire -> Parrain"
    )
    draw_centered_text(db, (POKER_W // 2, 915), turn_txt, f_body(20, "bold"), C_INK, line_spacing=12)
    back.save(os.path.join(out_dir, "player_aid_back.png"), dpi=(300, 300))


def generate_buildings_and_tokens(lang: str, bld_dir: str, tok_dir: str):
    os.makedirs(bld_dir, exist_ok=True)
    os.makedirs(tok_dir, exist_ok=True)

    btypes = [
        ("warehouse", {"en": "WAREHOUSE", "fr": "ENTREPÔT"}, "bld_warehouse"),
        ("drug_lab", {"en": "DRUG LAB", "fr": "LABO DROGUE"}, "bld_drug_lab"),
        ("weapons_factory", {"en": "ARMS FACTORY", "fr": "USINE ARMES"}, "bld_weapons_factory"),
    ]
    for slug, rgb, _ in PLAYER_COLORS:
        for bslug, blabel, icon_nm in btypes:
            img = Image.new("RGB", (TILE_W, TILE_H), rgb)
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([42, 42, TILE_W - 42, TILE_H - 42], radius=24, fill=C_CARD, outline=C_INK, width=10)
            draw_centered_text(d, (TILE_W // 2, 102), blabel[lang], f_disp(32), C_INK)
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

        # Gangster Pawn Token (Saul Bass silhouette!)
        pw = Image.new("RGB", (TOKEN_W, TOKEN_H), rgb)
        dp = ImageDraw.Draw(pw)
        dp.ellipse([36, 36, TOKEN_W - 36, TOKEN_H - 36], fill=C_CARD, outline=C_INK, width=10)
        ic = get_icon("action_move", 190)
        pw.paste(ic, (TOKEN_W // 2 - 95, TOKEN_H // 2 - 95), ic)
        pw.save(os.path.join(tok_dir, f"pawn_{slug}.png"), dpi=(300, 300))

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


def generate_game_board(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    bg = cover_crop(Image.open(os.path.join(ART_RISO, "riso_board_map.png")), BOARD_W, BOARD_H, 0.5)
    board = Image.blend(Image.new("RGB", (BOARD_W, BOARD_H), C_PAPER), bg, 0.42)
    draw = ImageDraw.Draw(board, "RGBA")

    # Top bar: Logo 2A (Risograph Overprint) + WEAPONS TRACK (Coral)
    draw.rectangle([0, 0, BOARD_W, 430], fill=(*C_PAPER, 244))
    draw.line([(0, 430), (BOARD_W, 430)], fill=C_INK, width=10)
    paste_logo(board, 680, 520, 185, variant="riso")
    draw.text((920, 120), "WEAPONS" if lang == "en" else "ARMES", font=f_disp(64), fill=C_CORAL)
    draw.text((920, 200), "TRACK" if lang == "en" else "PISTE", font=f_body(44, "bold"), fill=C_INK)

    track_x0 = 1480
    step_w = 340
    for n in range(11):
        x0 = track_x0 + n * step_w
        fill = C_CORAL if n == 10 else C_CARD
        draw_riso_shadow_box(draw, [x0, 96, x0 + 296, 336], 24, fill, shadow_col=C_CORAL if n < 10 else C_INK, offset=10, border_w=7)
        draw_centered_text(draw, (x0 + 148, 216), str(n), f_disp(104), C_CARD if n == 10 else C_INK)

    # Bottom bar: DRUGS TRACK (Cobalt) + Symbol Threshold Legend
    draw.rectangle([0, BOARD_H - 430, BOARD_W, BOARD_H], fill=(*C_PAPER, 244))
    draw.line([(0, BOARD_H - 430), (BOARD_W, BOARD_H - 430)], fill=C_INK, width=10)
    draw.text((140, BOARD_H - 350), "DRUGS TRACK" if lang == "en" else "PISTE DE DROGUE", font=f_disp(58), fill=C_COBALT)
    trig = "SYMBOLS TRIGGER: 3 (4P) · 4 (5P) · 5 (6P)" if lang == "en" else "SYMBOLES : 3 (4J) · 4 (5J) · 5 (6J)"
    draw.text((140, BOARD_H - 220), trig, font=f_body(34, "bold"), fill=C_INK)

    for n in range(11):
        x0 = track_x0 + n * step_w
        fill = C_COBALT if n == 10 else C_CARD
        draw_riso_shadow_box(draw, [x0, BOARD_H - 340, x0 + 296, BOARD_H - 100], 24, fill, shadow_col=C_COBALT if n < 10 else C_INK, offset=10, border_w=7)
        draw_centered_text(draw, (x0 + 148, BOARD_H - 220), str(n), f_disp(104), C_CARD if n == 10 else C_INK)

    # Center 8 x 6 Risograph City Grid
    grid_x0, grid_y0 = 150, 488
    grid_w, grid_h = BOARD_W - 300, BOARD_H - 976
    gap = 28
    cw = (grid_w - gap * 7) // 8
    ch = (grid_h - gap * 5) // 6

    residences = {(0, 0), (0, 7), (5, 0), (5, 7)}
    banks = {(1, 2), (1, 5), (4, 2), (4, 5)}
    casinos = {(2, 3), (2, 4), (3, 3), (3, 4)}

    for r in range(6):
        for c in range(8):
            x0 = grid_x0 + c * (cw + gap)
            y0 = grid_y0 + r * (ch + gap)
            x1, y1 = x0 + cw, y0 + ch
            if (r, c) in residences:
                draw_riso_shadow_box(draw, [x0, y0, x1, y1], 24, C_MUSTARD, shadow_col=C_INK, offset=10, border_w=7)
                draw_centered_text(draw, ((x0 + x1) // 2, (y0 + y1) // 2 - 22), "RESIDENCE" if lang == "en" else "RÉSIDENCE", f_disp(46), C_INK)
                draw_centered_text(draw, ((x0 + x1) // 2, (y0 + y1) // 2 + 46), "SELL / KIDNAP" if lang == "en" else "VENTE / ENLÈVEMENT", f_body(28, "bold"), C_INK)
            elif (r, c) in banks:
                draw_riso_shadow_box(draw, [x0, y0, x1, y1], 24, C_CORAL, shadow_col=C_INK, offset=10, border_w=7)
                draw_centered_text(draw, ((x0 + x1) // 2, (y0 + y1) // 2 - 22), "BANK" if lang == "en" else "BANQUE", f_disp(58), C_CARD)
                draw_centered_text(draw, ((x0 + x1) // 2, (y0 + y1) // 2 + 48), "PLACE BANK CARD" if lang == "en" else "CARTE BANQUE", f_body(26, "bold"), C_MUSTARD)
            elif (r, c) in casinos:
                draw_riso_shadow_box(draw, [x0, y0, x1, y1], 24, C_COBALT, shadow_col=C_INK, offset=10, border_w=7)
                draw_centered_text(draw, ((x0 + x1) // 2, (y0 + y1) // 2 - 22), "CASINO", f_disp(58), C_CARD)
                draw_centered_text(draw, ((x0 + x1) // 2, (y0 + y1) // 2 + 48), "PLACE CASINO CARD" if lang == "en" else "CARTE CASINO", f_body(26, "bold"), C_MUSTARD)
            else:
                draw.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(255, 253, 247, 175), outline=(*C_INK, 145), width=5)

    board.convert("RGB").save(os.path.join(out_dir, f"cartel_city_board_{lang}_300dpi.png"), dpi=(300, 300))


def generate_box_cover(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    img = Image.new("RGB", (BOX_W, BOX_H), C_PAPER)
    # Full Risograph Heist Art on lower 68% + crisp archival cream poster top with Logo 2A!
    art = cover_crop(Image.open(os.path.join(ART_RISO, "riso_cover_art.png")), BOX_W, BOX_H, 0.55)
    img.paste(art, (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # Clean diagonal archival-paper header ribbon across top so Logo 2A pops off the shelf!
    d.polygon([(0, 0), (BOX_W, 0), (BOX_W, 890), (0, 1080)], fill=(*C_PAPER, 248))
    d.line([(0, 1080), (BOX_W, 890)], fill=C_INK, width=16)
    # Bottom cream footer strip
    d.rectangle([0, BOX_H - 320, BOX_W, BOX_H], fill=(*C_PAPER, 246))
    d.line([(0, BOX_H - 320), (BOX_W, BOX_H - 320)], fill=C_INK, width=14)

    # Giant Master Logo 2A (Risograph Overprint Crown-A CARTEL CITY)
    paste_logo(img, 1680, BOX_W // 2, 430, variant="riso")

    ds = ImageDraw.Draw(img)
    sub = "CHAOS · COOPERATION · CONQUEST" if lang == "en" else "CHAOS · COOPÉRATION · CONQUÊTE"
    draw_centered_text(ds, (BOX_W // 2, 860), sub, f_disp(58), C_CORAL)

    meta_line = "4–6 PLAYERS  ·  45 MIN  ·  AGES 12+" if lang == "en" else "4–6 JOUEURS  ·  45 MIN  ·  12 ANS+"
    draw_centered_text(ds, (BOX_W // 2, BOX_H - 210), meta_line, f_disp(64), C_INK)
    credits = (
        "A Tactical Team Board Game by Jean-Baptiste Grossetti & Gabriel Fernandez"
        if lang == "en"
        else "Un jeu de plateau tactique en équipe de Jean-Baptiste Grossetti & Gabriel Fernandez"
    )
    draw_centered_text(ds, (BOX_W // 2, BOX_H - 110), credits, f_body(42, "bold"), C_INK_SOFT)
    img.save(os.path.join(out_dir, f"box_cover_{lang}_300dpi.png"), dpi=(300, 300))


def generate_rulebook_pdf(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    pages = []

    p1 = Image.new("RGB", (BOOK_W, BOOK_H), C_PAPER)
    art = cover_crop(Image.open(os.path.join(ART_RISO, "riso_cover_art.png")), BOOK_W - 220, 1180, 0.5)
    d1 = ImageDraw.Draw(p1)
    d1.polygon([(0, 0), (BOOK_W, 0), (BOOK_W, 650), (0, 820)], fill=C_MUSTARD)
    draw_riso_card_frame(p1, accent=C_CORAL)
    paste_logo(p1, 1160, BOOK_W // 2, 370, variant="riso")
    draw_centered_text(d1, (BOOK_W // 2, 695), "OFFICIAL RULEBOOK" if lang == "en" else "LIVRET DE RÈGLES OFFICIEL", f_disp(56), C_INK)
    draw_riso_shadow_box(d1, [110, 800, BOOK_W - 110, 1980], 24, C_CARD, shadow_col=C_CORAL, offset=14, border_w=6)
    p1.paste(art, (110, 800))
    d1.rounded_rectangle([110, 800, BOOK_W - 110, 1980], radius=24, outline=C_INK, width=6)
    draw_centered_text(d1, (BOOK_W // 2, 2130), "4–6 PLAYERS · 45 MIN · AGES 12+" if lang == "en" else "4–6 JOUEURS · 45 MIN · 12 ANS+", f_disp(46), C_INK)
    draw_centered_text(d1, (BOOK_W // 2, 2240), "Jean-Baptiste Grossetti & Gabriel Fernandez", f_body(36, "bold"), C_INK_SOFT)
    pages.append(p1)

    sections = (
        [
            ("1. OVERVIEW & SETUP", C_CORAL, [
                "Cartel City is a 4 to 6 player tactical team board game (2v2 at 4p, 3v2 at 5p, 2v2v2 at 6p). Teammates sit opposite each other — never adjacent.",
                "BOX CONTENTS: 1 Folding City Board · 82 Action Cards · 14 Objective Cards (7 Pile A + 7 Pile B) · 12 Bank Tiles (4x Tier 1, 4x Tier 2, 4x Tier 3) · 12 Casino Tiles · 6 Event Cards · 3 Role Plaques · 120 Building Tiles (6 colors) · 30 Gangster Pawns · 12 Track Markers · 45 Corruption Tokens · 20 Drug, 20 Weapon, 20 Hostage Tokens.",
                "SETUP: Place four Tier 1 Banks and four Tier 1 Casinos on the board. Each player sets Weapons & Drugs tracks to 1, takes 1 Corruption token, places 1 starting Warehouse (capacity 3) on an empty plot, draws 7 Action cards, and secretly draws 1 Objective A and 1 Objective B. Starting with the player who last ate pizza, players alternate placing 2 Gangster pawns on any tiles.",
                "VICTORY: Once you fulfill BOTH of your secret objectives, you may peek at your teammate's objectives. The first team where EVERY member fulfills both objectives wins immediately!"
            ]),
            ("2. TWO-BEAT TURN & SYMBOLS", C_COBALT, [
                "Each round consists of TWO BEATS followed by End of Round:",
                "BEAT 1: Play 1 Action card face-up EITHER Vertically (resolve immediately) OR Horizontally (bank it to combo on Beat 2).",
                "BEAT 2: Play a 2nd Action card face-up and resolve it — if you banked a card in Beat 1, resolve BOTH cards now in whichever order you choose.",
                "SILENCE RULE: Never hint at which action you will choose, your card order, or request an Event Symbol.",
                "EVENT SYMBOLS: Whenever face-up cards this round reach 3 matching symbols (4p), 4 (5p), or 5 (6p), that Event triggers immediately:",
                "• DYNAMITE: Destroy 1 enemy building.\n• FAST VEHICLE: Immediately reposition all of your pawns.\n• CARTEL WAR: Strip 2 Corruption tokens from any opponent.\n• ELECTIONS: Trigger a full Blind-Bid Election phase.\n• REROLL: Players may discard & redraw any number of cards."
            ]),
            ("3. THE 7 ACTIONS (TEAM-SHARED!)", C_TEAL, [
                "All actions EXCEPT Move are shared by your entire team:",
                "• MOVE (Player Only — Any tile): Reposition all of your own pawns anywhere on the board.",
                "• BUILD (Team — Empty Plot): Each team pawn on an empty plot builds a Warehouse (holds 3 tokens), Drug Lab, or Weapons Factory for free.",
                "• BANK HEIST / CASINO (Team): Hit any venue where your team has ≥1 pawn. ALL pawns there (including rivals!) count toward headcount. Teammates split costs. Claimer flips reward, chooses replacement tier (Tier 1–3), and ALL pawns relocate.",
                "• PRODUCE (Team — Own Lab/Factory): Each occupied Lab/Factory produces 1 token into a Warehouse + 1 track point.",
                "• SELL (Team — Residence): A single pawn sells any number of stored tokens (+1 Weapons/Drugs; +1 chosen Weapons/Drugs/Corruption per Hostage).",
                "• KIDNAP (Team — Residence): Each team pawn on a Residence places 1 Hostage in a Warehouse and gains +1 Corruption."
            ]),
            ("4. ELECTIONS & END OF ROUND", C_MUSTARD, [
                "END OF ROUND: Discard played cards, each player draws 2 Action cards, refill empty Bank/Casino slots, then flip & resolve 1 Event Card (Economic Crisis, Construction Boom, Friendly Negotiation, Change of Season, Weekend, or Snap Elections).",
                "BLIND-BID ELECTIONS: Resolved sequentially for (1) THE MAYOR, (2) THE COMMISSIONER, then (3) THE GODFATHER.",
                "For each role, every player secretly hides 0+ Corruption tokens in their fist, then all reveal simultaneously. ALL bid tokens are spent! Highest team total wins and assigns the role to any teammate (ties award no one).",
                "• THE MAYOR: Randomly replace 1 secret objective of any player (same pile A or B).",
                "• THE COMMISSIONER: Seize control of ALL buildings of one chosen player.",
                "• THE GODFATHER: Gain +1 bonus Gangster pawn (max 5) while holding the role."
            ]),
        ]
        if lang == "en"
        else [
            ("1. PRINCIPE & INSTALLATION", C_CORAL, [
                "Cartel City est un jeu stratégique en équipe de 4 à 6 joueurs (2v2 à 4j, 3v2 à 5j, 2v2v2 à 6j). Les coéquipiers se font face et ne sont jamais côte à côte.",
                "MATÉRIEL : 1 Plateau · 82 Cartes Action · 14 Cartes Objectif (7 Pile A + 7 Pile B) · 12 Tuiles Banque · 12 Tuiles Casino · 6 Cartes Événement · 3 Plaques Rôle · 120 Bâtiments (6 couleurs) · 30 Pions Malfrats · 12 Jetons de Piste · 45 Jetons Corruption · 20 Drogues, 20 Armes, 20 Otages.",
                "INSTALLATION : Placez 4 Banques Niv. 1 et 4 Casinos Niv. 1. Chaque joueur met Armes et Drogue à 1, prend 1 Corruption, pose 1 Entrepôt (capacité 3), pioche 7 cartes Action et 2 Objectifs secrets (1 A et 1 B). Le dernier à avoir mangé de la pizza commence : chacun pose 2 pions malfrats.",
                "VICTOIRE : Dès que vous remplissez vos 2 objectifs, vous pouvez voir ceux de votre partenaire. La première équipe dont TOUS les membres remplissent leurs objectifs gagne immédiatement !"
            ]),
            ("2. TOUR EN 2 TEMPS & SYMBOLES", C_COBALT, [
                "Chaque manche se joue en DEUX TOURS suivis de la Fin de manche :",
                "TOUR 1 : Jouez 1 carte Action face visible Verticalement (résolution immédiate) OU Horizontalement (stockée pour le Tour 2).",
                "TOUR 2 : Jouez une 2e carte Action et résolvez-la — si vous aviez stocké une carte au Tour 1, résolvez les DEUX cartes dans l'ordre de votre choix.",
                "RÈGLE DU SILENCE : Interdiction de commenter les cartes ou suggérer une action, un ordre ou un symbole.",
                "SYMBOLES D'ÉVÉNEMENT : Dès que 3 symboles identiques sont posés à 4j (4 à 5j, 5 à 6j), l'effet se déclenche immédiatement :",
                "• DYNAMITE : Détruisez 1 bâtiment adverse.\n• VÉHICULE RAPIDE : Déplacez immédiatement vos personnages.\n• GUERRE : Retirez 2 jetons Corruption à un adversaire.\n• ÉLECTIONS : Déclenche une phase complète d'élections.\n• RELANCE : Défaussez et repiochez autant de cartes que voulu."
            ]),
            ("3. LES 7 ACTIONS (EN ÉQUIPE !)", C_TEAL, [
                "Toutes les actions SAUF Déplacement profitent à toute votre équipe :",
                "• DÉPLACEMENT (Joueur seul — Toute case) : Repositionnez tous vos propres pions sur le plateau.",
                "• CONSTRUCTION (Équipe — Case vide) : Chaque pion de l'équipe sur une case vide construit gratuitement un Entrepôt (3 places), Labo de Drogue ou Usine d'Armes.",
                "• BRAQUAGE / CASINO (Équipe) : Ciblez une Banque/Casino avec ≥1 pion de l'équipe. TOUS les pions présents comptent. L'équipe partage les coûts. Le vainqueur retourne la récompense, choisit le remplacement (Niv. 1–3) et tous les pions se déplacent.",
                "• PRODUCTION (Équipe — Labo/Usine) : Chaque bâtiment occupé produit 1 jeton en entrepôt + 1 pt sur sa piste.",
                "• VENTE (Équipe — Résidence) : 1 seul pion vend autant de jetons que voulu (+1 Arme/Drogue ; +1 pt au choix par Otage).",
                "• ENLÈVEMENT (Équipe — Résidence) : Chaque pion en Résidence ajoute 1 Otage en entrepôt et rapporte +1 Corruption."
            ]),
            ("4. ÉLECTIONS & FIN DE MANCHE", C_MUSTARD, [
                "FIN DE MANCHE : Défaussez les cartes jouées, piochez 2 cartes Action chacun, replacez les Banques/Casinos manquants, puis révélez 1 carte Événement (Crise économique, Vague de construction, Négociation à l'amiable, Changement de saison, Week-end ou Élections).",
                "ÉLECTIONS À ENCHÈRES SECRÈTES : Votées dans l'ordre : (1) LE MAIRE, (2) LE COMMISSAIRE, puis (3) LE PARRAIN.",
                "Pour chaque rôle, chaque joueur mise secrètement des jetons Corruption en main puis révèle simultanément. TOUS les jetons misés sont défaussés ! L'équipe la plus offrante attribue le rôle au coéquipier de son choix (égalité = non attribué).",
                "• LE MAIRE : Remplace aléatoirement 1 objectif d'un joueur au choix (même pile A ou B).",
                "• LE COMMISSAIRE : Confisque TOUS les bâtiments d'un joueur au choix.",
                "• LE PARRAIN : Reçoit 1 pion malfrat supplémentaire (max 5) tant qu'il détient le rôle."
            ]),
        ]
    )

    for heading, accent, paragraphs in sections:
        pg = Image.new("RGB", (BOOK_W, BOOK_H), C_PAPER)
        d = ImageDraw.Draw(pg)
        d.rectangle([0, 0, BOOK_W, 250], fill=accent)
        d.line([(0, 250), (BOOK_W, 250)], fill=C_INK, width=8)
        draw_riso_card_frame(pg, accent=accent)
        d.text((130, 125), heading, font=f_disp(54), fill=C_CARD if accent != C_MUSTARD else C_INK)
        y = 310
        for para in paragraphs:
            for subline in para.split("\n"):
                wrapped = textwrap.wrap(subline, width=54)
                for wl in wrapped:
                    d.text((130, y), wl, font=f_body(33, "bold" if wl.startswith("•") else "med"), fill=C_INK if wl.startswith("•") else C_INK_SOFT)
                    y += 48
                y += 14
            y += 24
        draw_centered_text(d, (BOOK_W // 2, BOOK_H - 130), "CARTEL CITY · RISOGRAPH EDITION", f_disp(24), C_INK_SOFT)
        pages.append(pg)

    pdf_name = "Cartel_City_Rulebook_EN.pdf" if lang == "en" else "Cartel_City_Regles_FR.pdf"
    pages[0].save(
        os.path.join(out_dir, pdf_name),
        "PDF",
        resolution=300.0,
        save_all=True,
        append_images=pages[1:],
    )


def main():
    for lang in ["en", "fr"]:
        root = os.path.join(OUT_ROOT, lang)
        print(f"=== Regenerating {lang.upper()} v3 RISOGRAPH HEIST POP Print Kit (Logo 2A + Direction 1) ===")
        generate_box_cover(lang, os.path.join(root, "box"))
        generate_game_board(lang, os.path.join(root, "board"))
        generate_action_cards(lang, os.path.join(root, "cards_action"))
        generate_objective_cards(lang, os.path.join(root, "cards_objectives"))
        generate_venue_tiles(lang, os.path.join(root, "tiles_venues"))
        generate_event_cards(lang, os.path.join(root, "cards_events"))
        generate_role_plaques(lang, os.path.join(root, "cards_roles"))
        generate_player_aid(lang, os.path.join(root, "cards_player_aid"))
        generate_buildings_and_tokens(
            lang,
            os.path.join(root, "tiles_buildings"),
            os.path.join(root, "tokens"),
        )
        generate_rulebook_pdf(lang, os.path.join(root, "rulebook"))
        print(f"Completed {lang.upper()} v3 Risograph print kit!")


if __name__ == "__main__":
    main()
