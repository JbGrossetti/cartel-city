#!/usr/bin/env python3
"""
Cartel City — Commercial Print-on-Demand Asset Generator (300 DPI + 3mm Bleed)
Generates complete English (en/) and French (fr/) print-ready kits compatible with
MakePlayingCards (MPC) and The Game Crafter (TGC).
"""

import math
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = "/home/antigravity/cartel-city"
OUT_ROOT = os.path.join(BASE_DIR, "print-kit")
ART_SRC = "/tmp/game_materials/illus_pick"
BOARD_SRC = "/tmp/game_materials/cartel_city"
VEHICLE_SRC = "/tmp/game_materials/samples/action_pictogram_vehicle.png"

# Fonts (full Unicode + French accents + stars)
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

# Standard 300 DPI sizes including 3mm (35px) bleed on all 4 edges
BLEED = 35
SAFE = 71  # 6mm safe margin from outer edge
POKER_W, POKER_H = 822, 1122     # 63.5 x 88.9 mm + 3mm bleed
SQUARE_W, SQUARE_H = 822, 822    # 63.5 x 63.5 mm + 3mm bleed
TAROT_W, TAROT_H = 898, 1488     # 70 x 120 mm + 3mm bleed
TILE_W, TILE_H = 520, 520        # 38 x 38 mm + 3mm bleed
TOKEN_W, TOKEN_H = 350, 350      # 23.6 x 23.6 mm + 3mm bleed
BOARD_W, BOARD_H = 5400, 3780    # 18 x 12.6 in (incl. bleed) @ 300 DPI
BOX_W, BOX_H = 3071, 3071        # 254 x 254 mm + 3mm bleed @ 300 DPI
BOOK_W, BOOK_H = 1819, 2551      # A5 (148x210mm) + 3mm bleed @ 300 DPI

# Twilight Noir Cartel City Palette
C_BG = (10, 16, 30)
C_PANEL = (18, 28, 48)
C_PANEL_DARK = (12, 19, 34)
C_BORDER = (52, 74, 115)
C_AMBER = (245, 158, 11)
C_AMBER_LIGHT = (252, 211, 77)
C_CRIMSON = (225, 29, 72)
C_SKY = (56, 189, 248)
C_EMERALD = (16, 185, 129)
C_WHITE = (244, 247, 252)
C_MUTED = (156, 173, 200)

PLAYER_COLORS = [
    ("crimson", (239, 68, 68), {"en": "Crimson", "fr": "Cramoisi"}),
    ("cobalt", (56, 189, 248), {"en": "Cobalt", "fr": "Cobalt"}),
    ("amber", (245, 158, 11), {"en": "Amber", "fr": "Ambre"}),
    ("emerald", (16, 185, 129), {"en": "Emerald", "fr": "Émeraude"}),
    ("magenta", (236, 72, 153), {"en": "Magenta", "fr": "Magenta"}),
    ("lime", (163, 230, 53), {"en": "Lime", "fr": "Citron"}),
]

ACTION_META = {
    "move": {"en": "MOVE", "fr": "DÉPLACEMENT", "scope": {"en": "PLAYER ONLY", "fr": "JOUEUR SEUL"}, "color": C_AMBER},
    "build": {"en": "BUILD", "fr": "CONSTRUCTION", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": C_EMERALD},
    "heist": {"en": "BANK HEIST", "fr": "BRAQUAGE", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": C_CRIMSON},
    "casino": {"en": "CASINO", "fr": "CASINO", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": (244, 63, 94)},
    "produce": {"en": "PRODUCE", "fr": "PRODUCTION", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": C_SKY},
    "sell": {"en": "SELL", "fr": "VENTE", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": (52, 211, 153)},
    "kidnap": {"en": "KIDNAP", "fr": "ENLÈVEMENT", "scope": {"en": "TEAM", "fr": "ÉQUIPE"}, "color": (251, 146, 60)},
}

SYMBOL_META = {
    "dynamite": {"en": "DYNAMITE", "fr": "DYNAMITE", "desc": {"en": "Destroy 1 opponent building", "fr": "Détruisez 1 bâtiment adverse"}, "color": C_CRIMSON},
    "vehicle": {"en": "FAST VEHICLE", "fr": "VÉHICULE RAPIDE", "desc": {"en": "Move all your pawns", "fr": "Déplacez vos personnages"}, "color": C_AMBER},
    "war": {"en": "CARTEL WAR", "fr": "GUERRE", "desc": {"en": "Strip 2 Corruption from foe", "fr": "Retirez 2 Corruption à un rival"}, "color": (251, 113, 133)},
    "elections": {"en": "ELECTIONS", "fr": "ÉLECTIONS", "desc": {"en": "Trigger City Hall Elections", "fr": "Déclenche les Élections"}, "color": C_AMBER_LIGHT},
    "reroll": {"en": "REROLL", "fr": "RELANCE", "desc": {"en": "Discard & redraw any cards", "fr": "Défaussez & repiochez"}, "color": C_SKY},
}

OBJECTIVES = [
    ("A_01", "A", {"en": "Ransom Empire", "fr": "Empire des Otages"}, {"en": "Store 7 Hostage tokens in your warehouses.", "fr": "Avoir 7 jetons Otage stockés dans vos entrepôts."}, "gang_top.png"),
    ("A_02", "A", {"en": "White Gold Stash", "fr": "Stock de Drogue"}, {"en": "Store 6 Drug tokens in your warehouses.", "fr": "Avoir 6 jetons Drogue stockés dans vos entrepôts."}, "boss_masked_1.png"),
    ("A_03", "A", {"en": "Secret Armory", "fr": "Arsenal Secret"}, {"en": "Store 6 Weapon tokens in your warehouses.", "fr": "Avoir 6 jetons Arme stockés dans vos entrepôts."}, "foggy_city.png"),
    ("A_04", "A", {"en": "Untouchable", "fr": "Intouchable"}, {"en": "Hold 10 Corruption tokens in your reserve.", "fr": "Réunir 10 jetons Corruption."}, "boss_cash_1.png"),
    ("A_05", "A", {"en": "Kingpin of Narco", "fr": "Baron de la Drogue"}, {"en": "Reach level 10 on the Drugs track.", "fr": "Atteindre 10 sur la piste de Drogue."}, "boss_masked_1.png"),
    ("A_06", "A", {"en": "Warlord", "fr": "Seigneur de Guerre"}, {"en": "Reach level 10 on the Weapons track.", "fr": "Atteindre 10 sur la piste des Armes."}, "cover_explosion.png"),
    ("A_07", "A", {"en": "Full Supply Chain", "fr": "Trafic Diversifié"}, {"en": "Store at least 2 Drugs, 2 Weapons, and 2 Hostages.", "fr": "Stocker au moins 2 Drogues, 2 Armes et 2 Otages."}, "foggy_city.png"),
    ("B_01", "B", {"en": "City Hall", "fr": "Devenir le Maire"}, {"en": "Hold the Mayor role.", "fr": "Détenir le rôle du Maire."}, "mayor_celebrate.png"),
    ("B_02", "B", {"en": "Dirty Badge", "fr": "Devenir le Commissaire"}, {"en": "Hold the Commissioner role.", "fr": "Détenir le rôle du Commissaire."}, "commissaire_1.png"),
    ("B_03", "B", {"en": "Crown of Steel", "fr": "Devenir le Parrain"}, {"en": "Hold the Godfather role.", "fr": "Détenir le rôle du Parrain."}, "parrain_throne.png"),
    ("B_04", "B", {"en": "Neon Strip Monopoly", "fr": "Contrôler 3 Casinos"}, {"en": "Your team controls 3 Casinos of any tier.", "fr": "Contrôler 3 casinos (en équipe)."}, "boss_masked_1.png"),
    ("B_05", "B", {"en": "Take the Big Jack", "fr": "Contrôler un Big Jack"}, {"en": "Your team controls a 3-Star Big Jack Casino.", "fr": "Contrôler un Big Jack — casino niveau 3 (en équipe)."}, "boss_masked_1.png"),
    ("B_06", "B", {"en": "Crack the Big Bank", "fr": "Braquer une Big Bank"}, {"en": "Your team robs a 3-Star Big Bank.", "fr": "Braquer une Big Bank — banque niveau 3 (en équipe)."}, "boss_cash_1.png"),
    ("B_07", "B", {"en": "Vault Breakers", "fr": "Braquer 3 Banques"}, {"en": "Your team robs 3 Banks of any tier.", "fr": "Braquer 3 banques (en équipe)."}, "boss_cash_1.png"),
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
    ("bank_3d", 3, {"en": "BIG BANK\nCartel Treasury", "fr": "BIG BANK\nTrésor du Cartel"}, {"en": "4 Pawns · 7 Weapons\n4 Corruption · 1 Weapon Token", "fr": "4 Pions · 7 Armes\n4 Corruption · 1 Jeton Arme"}, {"en": "Claim 1 Extra Bank/Casino (≤2★)\n+3 Corruption", "fr": "Prenez 1 Banque/Casino (≤2★)\n+3 Corruption"}),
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
    ("casino_3d", 3, {"en": "BIG JACK\nHigh Roller Citadel", "fr": "BIG JACK\nCitadelle"}, {"en": "4 Pawns · 7 Drugs\n4 Corruption · 1 Drug Token", "fr": "4 Pions · 7 Drogue\n4 Corruption · 1 Jeton Drogue"}, {"en": "Claim 1 Extra Casino/Bank (≤2★)\n+3 Corruption", "fr": "Prenez 1 Casino/Banque (≤2★)\n+3 Corruption"}),
]

EVENTS = [
    ("01_economic_crisis", {"en": "Economic Crisis", "fr": "Crise économique"}, {"en": "Every player gains +1 Gangster pawn (maximum 4, or 5 for Godfather).", "fr": "Chaque joueur gagne 1 pion malfrat supplémentaire (max 4, ou 5 pour le Parrain)."}, "gang_top.png"),
    ("02_construction_boom", {"en": "Construction Boom", "fr": "Vague de construction"}, {"en": "Every player builds 1 building of their choice for free on any empty plot.", "fr": "Chaque joueur construit gratuitement 1 bâtiment de son choix sur une case vide."}, "foggy_city.png"),
    ("03_friendly_negotiation", {"en": "Friendly Negotiation", "fr": "Négociation à l'amiable"}, {"en": "Each player may discard any number of cards and draw back up to 7.", "fr": "Chaque joueur peut défausser puis piocher autant de cartes qu'il le souhaite."}, "boss_masked_1.png"),
    ("04_season_change", {"en": "Change of Season", "fr": "Changement de saison"}, {"en": "Reshuffle the entire Event discard pile back into the Event deck.", "fr": "Mélangez toute la pile de défausse d'événements dans la pioche."}, "cover_trio_2.png"),
    ("05_weekend", {"en": "Cartel Weekend", "fr": "Week-end"}, {"en": "All players immediately reposition all of their pawns anywhere on the city grid.", "fr": "Tous les joueurs peuvent immédiatement déplacer tous leurs personnages."}, "cover_explosion.png"),
    ("06_elections", {"en": "Snap Elections", "fr": "Élections"}, {"en": "City Hall is up for grabs! Immediately resolve a full blind-bid Election phase.", "fr": "Une phase complète d'élections à enchères secrètes se déclenche immédiatement."}, "mayor_celebrate.png"),
]

ROLES = [
    ("mayor", {"en": "THE MAYOR", "fr": "LE MAIRE"}, {"en": "On election: Randomly replace 1 secret objective of any player (same pile A or B).", "fr": "À son élection : change aléatoirement 1 objectif d'un joueur au choix (même pile A ou B)."}, "mayor_celebrate.png"),
    ("commissioner", {"en": "THE COMMISSIONER", "fr": "LE COMMISSAIRE"}, {"en": "On election: Seize control of ALL buildings belonging to one chosen player.", "fr": "À son élection : prend le contrôle de TOUS les bâtiments d'un joueur au choix."}, "commissaire_1.png"),
    ("godfather", {"en": "THE GODFATHER", "fr": "LE PARRAIN"}, {"en": "While holding this role: Gain +1 bonus Gangster pawn (up to 5 max). Lost if unseated.", "fr": "Reçoit 1 pion malfrat supplémentaire (max 5) tant que vous détenez ce rôle."}, "parrain_throne.png"),
]


def fnt(size, bold=True, mono=False):
    path = FONT_MONO if mono else (FONT_BOLD if bold else FONT_REG)
    return ImageFont.truetype(path, size)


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
        top = int((nh - th) * align_y)
        top = max(0, min(nh - th, top))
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


def draw_rounded_card_frame(img, accent=C_AMBER):
    draw = ImageDraw.Draw(img)
    w, h = img.size
    # Subtle inner border inside safe area
    draw.rounded_rectangle(
        [SAFE, SAFE, w - SAFE, h - SAFE],
        radius=28,
        outline=C_BORDER,
        width=4,
    )
    # Corner amber ticks
    tlen = 28
    for (x0, y0, dx, dy) in [
        (SAFE, SAFE, 1, 1),
        (w - SAFE, SAFE, -1, 1),
        (SAFE, h - SAFE, 1, -1),
        (w - SAFE, h - SAFE, -1, -1),
    ]:
        draw.line([(x0, y0 + dy * 14), (x0, y0 + dy * (14 + tlen))], fill=accent, width=5)
        draw.line([(x0 + dx * 14, y0), (x0 + dx * (14 + tlen), y0)], fill=accent, width=5)


def draw_action_icon(draw: ImageDraw.ImageDraw, action: str, cx: int, cy: int, r: int, color):
    # Clean bold vector pictogram
    if action == "move":
        # Stylized compass / directional arrows
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=8)
        draw.polygon([(cx, cy - r + 14), (cx - 18, cy + 8), (cx, cy - 2), (cx + 18, cy + 8)], fill=color)
        draw.polygon([(cx, cy + r - 14), (cx - 14, cy + 4), (cx + 14, cy + 4)], fill=C_WHITE)
    elif action == "build":
        draw.polygon([(cx, cy - r + 8), (cx - r + 8, cy - 6), (cx + r - 8, cy - 6)], fill=color)
        draw.rectangle([cx - r + 16, cy - 6, cx + r - 16, cy + r - 10], fill=color)
        draw.rectangle([cx - 14, cy + 12, cx + 14, cy + r - 10], fill=C_BG)
    elif action == "heist":
        draw.polygon([(cx, cy - r + 8), (cx - r + 6, cy - 12), (cx + r - 6, cy - 12)], fill=color)
        for dx in (-26, 0, 26):
            draw.rectangle([cx + dx - 8, cy - 6, cx + dx + 8, cy + r - 22], fill=C_WHITE)
        draw.rectangle([cx - r + 6, cy + r - 20, cx + r - 6, cy + r - 8], fill=C_AMBER)
    elif action == "casino":
        # Spade + chip accent
        draw.polygon([(cx, cy - r + 6), (cx - r + 10, cy + 10), (cx + r - 10, cy + 10)], fill=color)
        draw.ellipse([cx - 32, cy - 8, cx + 4, cy + 28], fill=color)
        draw.ellipse([cx - 4, cy - 8, cx + 32, cy + 28], fill=color)
        draw.polygon([(cx, cy + 10), (cx - 18, cy + r - 6), (cx + 18, cy + r - 6)], fill=color)
        draw.ellipse([cx - 10, cy - 2, cx + 10, cy + 18], fill=C_AMBER)
    elif action == "produce":
        draw.polygon([
            (cx - r + 10, cy + r - 10),
            (cx - r + 10, cy - 8),
            (cx - 10, cy + 10),
            (cx - 10, cy - 8),
            (cx + 14, cy + 10),
            (cx + 14, cy - r + 10),
            (cx + r - 10, cy - r + 10),
            (cx + r - 10, cy + r - 10),
        ], fill=color)
        for dx in (-22, 2, 24):
            draw.rectangle([cx + dx - 6, cy + 18, cx + dx + 6, cy + 32], fill=C_AMBER)
    elif action == "sell":
        draw.rounded_rectangle([cx - r + 6, cy - 28, cx + r - 6, cy + 28], radius=10, outline=color, width=8)
        draw.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=C_AMBER)
    elif action == "kidnap":
        draw.ellipse([cx - 34, cy - 34, cx - 2, cy - 2], fill=color)
        draw.chord([cx - 44, cy + 2, cx + 8, cy + 56], 180, 360, fill=color)
        draw.rounded_rectangle([cx + 10, cy - 6, cx + 44, cy + 34], radius=6, outline=C_AMBER, width=6)
        draw.arc([cx + 16, cy - 24, cx + 38, cy + 4], 180, 360, fill=C_AMBER, width=6)


def draw_symbol_medallion(img: Image.Image, symbol: str, cx: int, cy: int, r: int):
    draw = ImageDraw.Draw(img)
    col = SYMBOL_META[symbol]["color"]
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C_PANEL_DARK, outline=col, width=7)

    if symbol == "vehicle" and os.path.exists(VEHICLE_SRC):
        veh = Image.open(VEHICLE_SRC).convert("RGBA")
        # Remove white background cleanly -> transparent
        datas = veh.getdata()
        new_data = []
        for item in datas:
            if item[0] > 235 and item[1] > 235 and item[2] > 235:
                new_data.append((255, 255, 255, 0))
            else:
                new_data.append(item)
        veh.putdata(new_data)
        sz = int(r * 1.65)
        veh.thumbnail((sz, sz), Image.Resampling.LANCZOS)
        # Light halo circle inside medallion so dark armored vehicle pops
        ir = int(r * 0.84)
        draw.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=(232, 238, 246))
        img.paste(veh, (cx - veh.width // 2, cy - veh.height // 2), veh)
        return

    if symbol == "dynamite":
        for dx in (-22, 0, 22):
            draw.rounded_rectangle([cx + dx - 8, cy - 16, cx + dx + 8, cy + 38], radius=4, fill=C_CRIMSON)
        draw.rectangle([cx - 34, cy + 4, cx + 34, cy + 16], fill=(30, 41, 59))
        draw.arc([cx - 4, cy - 42, cx + 36, cy - 6], 180, 290, fill=C_AMBER, width=6)
        draw.ellipse([cx + 20, cy - 44, cx + 36, cy - 28], fill=C_AMBER_LIGHT)
    elif symbol == "war":
        draw.line([(cx - 34, cy - 34), (cx + 34, cy + 34)], fill=C_CRIMSON, width=12)
        draw.line([(cx + 34, cy - 34), (cx - 34, cy + 34)], fill=C_CRIMSON, width=12)
        draw.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=C_AMBER)
    elif symbol == "elections":
        draw.rounded_rectangle([cx - 36, cy - 4, cx + 36, cy + 38], radius=6, fill=C_WHITE)
        draw.rectangle([cx - 22, cy + 6, cx + 22, cy + 14], fill=C_BG)
        draw.polygon([(cx - 12, cy + 8), (cx + 2, cy - 34), (cx + 26, cy - 24), (cx + 12, cy + 8)], fill=C_AMBER)
    elif symbol == "reroll":
        draw.arc([cx - 34, cy - 34, cx + 34, cy + 34], 200, 350, fill=C_SKY, width=10)
        draw.arc([cx - 34, cy - 34, cx + 34, cy + 34], 20, 170, fill=C_SKY, width=10)
        draw.polygon([(cx + 34, cy - 6), (cx + 20, cy - 22), (cx + 42, cy - 22)], fill=C_AMBER)
        draw.polygon([(cx - 34, cy + 6), (cx - 20, cy + 22), (cx - 42, cy + 22)], fill=C_AMBER)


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


def generate_card_back(w, h, subtitle, accent, art_name=None):
    img = Image.new("RGB", (w, h), C_BG)
    if art_name and os.path.exists(os.path.join(ART_SRC, art_name)):
        bg = cover_crop(Image.open(os.path.join(ART_SRC, art_name)), w, h, 0.3)
        img = Image.blend(img, bg, 0.24)
    draw_rounded_card_frame(img, accent=accent)
    draw = ImageDraw.Draw(img)
    # Diamond center emblem
    cx, cy = w // 2, h // 2
    draw.polygon([(cx, cy - 170), (cx + 150, cy), (cx, cy + 170), (cx - 150, cy)], fill=C_PANEL_DARK, outline=accent, width=6)
    draw_centered_text(draw, (cx, cy - 26), "CARTEL", fnt(62), C_WHITE)
    draw_centered_text(draw, (cx, cy + 36), "CITY", fnt(62), accent)
    draw_centered_text(draw, (cx, h - 155), subtitle.upper(), fnt(30), C_MUTED)
    return img


def generate_action_cards(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    deck = build_action_deck_spec()
    for num, (a1, a2), sym in deck:
        img = Image.new("RGB", (POKER_W, POKER_H), C_BG)
        draw = ImageDraw.Draw(img)
        draw_rounded_card_frame(img, accent=C_AMBER)

        # Header brand tag
        draw_centered_text(draw, (POKER_W // 2, 118), "CARTEL CITY · ACTION", fnt(22), C_MUTED)

        # Two action panels
        for idx, act in enumerate([a1, a2]):
            y0 = 158 + idx * 285
            y1 = y0 + 250
            meta = ACTION_META[act]
            col = meta["color"]
            draw.rounded_rectangle([105, y0, POKER_W - 105, y1], radius=22, fill=C_PANEL, outline=C_BORDER, width=3)
            draw_action_icon(draw, act, 210, (y0 + y1) // 2, 54, col)
            draw.text((295, y0 + 62), meta[lang], font=fnt(44), fill=C_WHITE)
            # Scope pill
            scope_txt = meta["scope"][lang]
            sw = int(draw.textlength(scope_txt, font=fnt(22))) + 30
            draw.rounded_rectangle([295, y0 + 130, 295 + sw, y0 + 170], radius=10, fill=C_PANEL_DARK, outline=col, width=2)
            draw.text((310, y0 + 137), scope_txt, font=fnt(22), fill=col)

        # Divider "OR / OU"
        draw.ellipse([POKER_W // 2 - 36, 424 - 24, POKER_W // 2 + 36, 424 + 24], fill=C_BG, outline=C_AMBER, width=3)
        draw_centered_text(draw, (POKER_W // 2, 424), "OR" if lang == "en" else "OU", fnt(22), C_AMBER)

        # Bottom Event Symbol Medallion
        sym_y = 855
        draw_symbol_medallion(img, sym, POKER_W // 2, sym_y, 82)
        smeta = SYMBOL_META[sym]
        draw_centered_text(draw, (POKER_W // 2, 972), smeta[lang], fnt(30), smeta["color"])
        draw_centered_text(draw, (POKER_W // 2, 1014), smeta["desc"][lang], fnt(20, bold=False), C_MUTED)

        img.save(os.path.join(out_dir, f"action_{num:02d}_{a1}_{a2}_{sym}.png"), dpi=(300, 300))

    back = generate_card_back(POKER_W, POKER_H, "ACTION" if lang == "en" else "ACTION", C_AMBER, "cover_trio_1.png")
    back.save(os.path.join(out_dir, "action_back.png"), dpi=(300, 300))


def generate_objective_cards(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    for oid, pile, title, desc, art_fn in OBJECTIVES:
        img = Image.new("RGB", (POKER_W, POKER_H), C_BG)
        art = cover_crop(Image.open(os.path.join(ART_SRC, art_fn)), POKER_W, 590, 0.48)
        img.paste(art, (0, 0))
        # Dark gradient fade into bottom text zone
        draw = ImageDraw.Draw(img, "RGBA")
        for dy in range(180):
            alpha = int(255 * (dy / 180))
            draw.line([(0, 410 + dy), (POKER_W, 410 + dy)], fill=(*C_BG, alpha))

        accent = C_SKY if pile == "A" else C_AMBER
        draw_rounded_card_frame(img, accent=accent)

        # Pile Pill top left
        draw_solid = ImageDraw.Draw(img)
        pill_txt = f"{'OBJECTIVE' if lang == 'en' else 'OBJECTIF'} {pile}"
        pw = int(draw_solid.textlength(pill_txt, font=fnt(28))) + 44
        draw_solid.rounded_rectangle([100, 100, 100 + pw, 158], radius=14, fill=C_BG, outline=accent, width=4)
        draw_solid.text((122, 113), pill_txt, font=fnt(28), fill=accent)

        draw_centered_text(draw_solid, (POKER_W // 2, 650), title[lang].upper(), fnt(48), C_WHITE, max_width=640)
        draw_solid.line([(200, 725), (POKER_W - 200, 725)], fill=accent, width=4)
        draw_centered_text(draw_solid, (POKER_W // 2, 855), desc[lang], fnt(32, bold=False), C_MUTED, max_width=620, line_spacing=14)
        footer = "SECRET MISSION · CARTEL CITY" if lang == "en" else "MISSION SECRÈTE · CARTEL CITY"
        draw_centered_text(draw_solid, (POKER_W // 2, 1010), footer, fnt(20), C_BORDER)

        img.save(os.path.join(out_dir, f"objective_{oid}.png"), dpi=(300, 300))

    generate_card_back(POKER_W, POKER_H, "OBJECTIVE A" if lang == "en" else "OBJECTIF A", C_SKY, "foggy_city.png").save(
        os.path.join(out_dir, "objective_back_pile_A.png"), dpi=(300, 300)
    )
    generate_card_back(POKER_W, POKER_H, "OBJECTIVE B" if lang == "en" else "OBJECTIF B", C_AMBER, "parrain_throne.png").save(
        os.path.join(out_dir, "objective_back_pile_B.png"), dpi=(300, 300)
    )


def generate_venue_tiles(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    for kind, items in [("bank", BANKS), ("casino", CASINOS)]:
        accent = C_AMBER if kind == "bank" else C_CRIMSON
        art_file = "boss_cash_1.png" if kind == "bank" else "boss_masked_1.png"
        label = ("BANK" if lang == "en" else "BANQUE") if kind == "bank" else "CASINO"

        for vid, tier, name, cost, reward in items:
            # FRONT (Cost)
            front = Image.new("RGB", (SQUARE_W, SQUARE_H), C_BG)
            bg = cover_crop(Image.open(os.path.join(ART_SRC, art_file)), SQUARE_W, SQUARE_H, 0.25)
            front = Image.blend(front, bg, 0.18)
            draw_rounded_card_frame(front, accent=accent)
            d = ImageDraw.Draw(front)
            stars = "★" * tier
            draw_centered_text(d, (SQUARE_W // 2, 140), stars, fnt(66), C_AMBER_LIGHT)
            draw_centered_text(d, (SQUARE_W // 2, 222), label, fnt(28), accent)
            draw_centered_text(d, (SQUARE_W // 2, 330), name[lang].upper(), fnt(46), C_WHITE, max_width=640)
            # Cost box
            d.rounded_rectangle([110, 460, SQUARE_W - 110, 690], radius=20, fill=C_PANEL_DARK, outline=accent, width=4)
            draw_centered_text(d, (SQUARE_W // 2, 505), "COST TO CLAIM" if lang == "en" else "COÛT DU BRAQUAGE", fnt(22), C_MUTED)
            draw_centered_text(d, (SQUARE_W // 2, 600), cost[lang], fnt(32), C_WHITE, max_width=560, line_spacing=12)
            front.save(os.path.join(out_dir, f"{vid}_front.png"), dpi=(300, 300))

            # BACK (Reward)
            back = Image.new("RGB", (SQUARE_W, SQUARE_H), C_PANEL_DARK)
            draw_rounded_card_frame(back, accent=C_EMERALD)
            db = ImageDraw.Draw(back)
            draw_centered_text(db, (SQUARE_W // 2, 140), stars, fnt(66), C_AMBER_LIGHT)
            draw_centered_text(db, (SQUARE_W // 2, 230), ("HEIST REWARD" if lang == "en" else "RÉCOMPENSE"), fnt(30), C_EMERALD)
            db.rounded_rectangle([110, 310, SQUARE_W - 110, 650], radius=24, fill=C_BG, outline=C_EMERALD, width=4)
            draw_centered_text(db, (SQUARE_W // 2, 480), reward[lang], fnt(38), C_WHITE, max_width=560, line_spacing=18)
            draw_centered_text(db, (SQUARE_W // 2, 710), name[lang].replace("\n", " — "), fnt(22, bold=False), C_MUTED)
            back.save(os.path.join(out_dir, f"{vid}_back.png"), dpi=(300, 300))


def generate_event_cards(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    for eid, title, desc, art_fn in EVENTS:
        img = Image.new("RGB", (POKER_W, POKER_H), C_BG)
        art = cover_crop(Image.open(os.path.join(ART_SRC, art_fn)), POKER_W, 560, 0.25)
        img.paste(art, (0, 0))
        draw = ImageDraw.Draw(img, "RGBA")
        for dy in range(180):
            alpha = int(255 * (dy / 180))
            draw.line([(0, 380 + dy), (POKER_W, 380 + dy)], fill=(*C_BG, alpha))
        draw_rounded_card_frame(img, accent=C_CRIMSON)
        d = ImageDraw.Draw(img)
        tag = "CITY EVENT" if lang == "en" else "ÉVÉNEMENT"
        d.rounded_rectangle([100, 100, 360, 158], radius=14, fill=C_BG, outline=C_CRIMSON, width=4)
        draw_centered_text(d, (230, 129), tag, fnt(26), C_CRIMSON)
        draw_centered_text(d, (POKER_W // 2, 640), title[lang].upper(), fnt(48), C_WHITE, max_width=640)
        d.line([(200, 720), (POKER_W - 200, 720)], fill=C_CRIMSON, width=4)
        draw_centered_text(d, (POKER_W // 2, 860), desc[lang], fnt(32, bold=False), C_MUTED, max_width=620, line_spacing=14)
        img.save(os.path.join(out_dir, f"event_{eid}.png"), dpi=(300, 300))

    generate_card_back(POKER_W, POKER_H, "EVENT" if lang == "en" else "ÉVÉNEMENT", C_CRIMSON, "cover_explosion.png").save(
        os.path.join(out_dir, "event_back.png"), dpi=(300, 300)
    )


def generate_role_plaques(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    for rid, title, power, art_fn in ROLES:
        img = Image.new("RGB", (TAROT_W, TAROT_H), C_BG)
        art = cover_crop(Image.open(os.path.join(ART_SRC, art_fn)), TAROT_W, 1020, 0.15)
        img.paste(art, (0, 0))
        draw = ImageDraw.Draw(img, "RGBA")
        for dy in range(280):
            alpha = int(255 * (dy / 280))
            draw.line([(0, 740 + dy), (TAROT_W, 740 + dy)], fill=(*C_BG, alpha))
        draw_rounded_card_frame(img, accent=C_AMBER)
        d = ImageDraw.Draw(img)
        draw_centered_text(d, (TAROT_W // 2, 1030), "CITY HALL ROLE" if lang == "en" else "RÔLE OFFICIEL", fnt(24), C_AMBER)
        draw_centered_text(d, (TAROT_W // 2, 1105), title[lang], fnt(56), C_WHITE)
        d.line([(180, 1165), (TAROT_W - 180, 1165)], fill=C_AMBER, width=4)
        draw_centered_text(d, (TAROT_W // 2, 1295), power[lang], fnt(30, bold=False), C_MUTED, max_width=700, line_spacing=14)
        img.save(os.path.join(out_dir, f"role_{rid}.png"), dpi=(300, 300))

    generate_card_back(TAROT_W, TAROT_H, "CITY HALL" if lang == "en" else "HÔTEL DE VILLE", C_AMBER, "cover_trio_1.png").save(
        os.path.join(out_dir, "role_back.png"), dpi=(300, 300)
    )


def generate_player_aid(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    # Front: 7 Actions
    front = Image.new("RGB", (POKER_W, POKER_H), C_BG)
    draw_rounded_card_frame(front, accent=C_AMBER)
    d = ImageDraw.Draw(front)
    draw_centered_text(d, (POKER_W // 2, 130), "PLAYER AID · ACTIONS" if lang == "en" else "AIDE DE JEU · ACTIONS", fnt(34), C_AMBER)
    rows = [
        ("move", {"en": "Move ALL your pawns anywhere (Player only)", "fr": "Déplacez TOUS vos pions (Joueur seul)"}),
        ("build", {"en": "Build Warehouse / Lab / Factory on empty plot", "fr": "Construisez Entrepôt / Labo / Usine (case vide)"}),
        ("heist", {"en": "Rob Bank (≥1 team pawn, split team costs)", "fr": "Braquez Banque (≥1 pion équipe, coût partagé)"}),
        ("casino", {"en": "Control Casino (≥1 team pawn, split costs)", "fr": "Prenez Casino (≥1 pion équipe, coût partagé)"}),
        ("produce", {"en": "Occupied Lab/Factory: +1 token & +1 track", "fr": "Labo/Usine occupé : +1 jeton & +1 piste"}),
        ("sell", {"en": "On Residence: sell any stock (+1 pt each)", "fr": "En Résidence : vendez votre stock (+1 pt/jeton)"}),
        ("kidnap", {"en": "On Residence: +1 Hostage & +1 Corruption", "fr": "En Résidence : +1 Otage & +1 Corruption"}),
    ]
    y = 195
    for act, desc in rows:
        meta = ACTION_META[act]
        d.rounded_rectangle([95, y, POKER_W - 95, y + 108], radius=14, fill=C_PANEL, outline=C_BORDER, width=2)
        draw_action_icon(d, act, 152, y + 54, 30, meta["color"])
        d.text((202, y + 18), f"{meta[lang]} ({meta['scope'][lang]})", font=fnt(23), fill=C_WHITE)
        d.text((202, y + 58), desc[lang], font=fnt(19, bold=False), fill=C_MUTED)
        y += 120
    front.save(os.path.join(out_dir, "player_aid_front.png"), dpi=(300, 300))

    # Back: Symbols & Turn Flow
    back = Image.new("RGB", (POKER_W, POKER_H), C_BG)
    draw_rounded_card_frame(back, accent=C_SKY)
    db = ImageDraw.Draw(back)
    draw_centered_text(db, (POKER_W // 2, 130), "SYMBOLS & TURN ORDER" if lang == "en" else "SYMBOLES & TOUR DE JEU", fnt(32), C_SKY)
    draw_centered_text(db, (POKER_W // 2, 184), "Trigger: 3 (4p) · 4 (5p) · 5 (6p)" if lang == "en" else "Déclenche : 3 (4j) · 4 (5j) · 5 (6j)", fnt(22), C_AMBER)
    y = 228
    for sym in ["dynamite", "vehicle", "war", "elections", "reroll"]:
        smeta = SYMBOL_META[sym]
        db.rounded_rectangle([95, y, POKER_W - 95, y + 104], radius=14, fill=C_PANEL, outline=C_BORDER, width=2)
        draw_symbol_medallion(back, sym, 152, y + 52, 34)
        db.text((206, y + 18), smeta[lang], font=fnt(24), fill=smeta["color"])
        db.text((206, y + 56), smeta["desc"][lang], font=fnt(20, bold=False), fill=C_MUTED)
        y += 116
    db.rounded_rectangle([95, 825, POKER_W - 95, 1025], radius=16, fill=C_PANEL_DARK, outline=C_AMBER, width=3)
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
    draw_centered_text(db, (POKER_W // 2, 925), turn_txt, fnt(19, bold=False), C_WHITE, line_spacing=12)
    back.save(os.path.join(out_dir, "player_aid_back.png"), dpi=(300, 300))


def generate_buildings_and_tokens(lang: str, bld_dir: str, tok_dir: str):
    os.makedirs(bld_dir, exist_ok=True)
    os.makedirs(tok_dir, exist_ok=True)

    btypes = [
        ("warehouse", {"en": "WAREHOUSE", "fr": "ENTREPÔT"}),
        ("drug_lab", {"en": "DRUG LAB", "fr": "LABO DROGUE"}),
        ("weapons_factory", {"en": "ARMS FACTORY", "fr": "USINE ARMES"}),
    ]
    for slug, rgb, cname in PLAYER_COLORS:
        for bslug, blabel in btypes:
            img = Image.new("RGB", (TILE_W, TILE_H), C_PANEL_DARK)
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([BLEED, BLEED, TILE_W - BLEED, TILE_H - BLEED], radius=24, fill=C_BG, outline=rgb, width=14)
            draw_centered_text(d, (TILE_W // 2, 120), blabel[lang], fnt(34), C_WHITE)
            if bslug == "warehouse":
                # 3 physical token storage slots!
                for dx in (-110, 0, 110):
                    d.ellipse([TILE_W // 2 + dx - 44, 240, TILE_W // 2 + dx + 44, 328], fill=C_PANEL, outline=rgb, width=6)
                draw_centered_text(d, (TILE_W // 2, 395), "CAPACITY: 3" if lang == "en" else "CAPACITÉ : 3", fnt(24), rgb)
            elif bslug == "drug_lab":
                draw_action_icon(d, "produce", TILE_W // 2, 275, 76, C_SKY)
                draw_centered_text(d, (TILE_W // 2, 405), "+1 DRUG" if lang == "en" else "+1 DROGUE", fnt(26), C_SKY)
            else:
                draw_action_icon(d, "produce", TILE_W // 2, 275, 76, C_CRIMSON)
                draw_centered_text(d, (TILE_W // 2, 405), "+1 WEAPON" if lang == "en" else "+1 ARME", fnt(26), C_CRIMSON)
            img.save(os.path.join(bld_dir, f"building_{slug}_{bslug}.png"), dpi=(300, 300))

        # Gangster Pawn token
        pw = Image.new("RGB", (TOKEN_W, TOKEN_H), rgb)
        dp = ImageDraw.Draw(pw)
        dp.ellipse([40, 40, TOKEN_W - 40, TOKEN_H - 40], fill=C_BG, outline=C_WHITE, width=10)
        dp.ellipse([TOKEN_W // 2 - 42, 88, TOKEN_W // 2 + 42, 172], fill=rgb)
        dp.chord([TOKEN_W // 2 - 76, 176, TOKEN_W // 2 + 76, 300], 180, 360, fill=rgb)
        pw.save(os.path.join(tok_dir, f"pawn_{slug}.png"), dpi=(300, 300))

    # Resource & Corruption tokens
    res_specs = [
        ("token_corruption", C_AMBER, "$" if lang == "en" else "$", "CORRUPTION"),
        ("token_drug", C_SKY, "D", "DRUG" if lang == "en" else "DROGUE"),
        ("token_weapon", C_CRIMSON, "W" if lang == "en" else "A", "WEAPON" if lang == "en" else "ARME"),
        ("token_hostage", (251, 146, 60), "H" if lang == "en" else "O", "HOSTAGE" if lang == "en" else "OTAGE"),
    ]
    for fn, col, glyph, lbl in res_specs:
        tk = Image.new("RGB", (TOKEN_W, TOKEN_H), col)
        dt = ImageDraw.Draw(tk)
        dt.ellipse([36, 36, TOKEN_W - 36, TOKEN_H - 36], fill=C_BG, outline=C_WHITE, width=8)
        draw_centered_text(dt, (TOKEN_W // 2, TOKEN_H // 2 - 22), glyph, fnt(115), col)
        draw_centered_text(dt, (TOKEN_W // 2, TOKEN_H // 2 + 74), lbl, fnt(26), C_WHITE)
        tk.save(os.path.join(tok_dir, f"{fn}.png"), dpi=(300, 300))


def generate_game_board(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    # Build high-res 2x2 stitched twilight city backdrop from user's Cartel City 1..4.png
    tiles = [Image.open(os.path.join(BOARD_SRC, f"{i}.png")).convert("RGB") for i in [1, 2, 3, 4]]
    half_w, half_h = BOARD_W // 2, BOARD_H // 2
    bg = Image.new("RGB", (BOARD_W, BOARD_H), C_BG)
    bg.paste(cover_crop(tiles[0], half_w, half_h, 0.5), (0, 0))
    bg.paste(cover_crop(tiles[1], half_w, half_h, 0.5), (half_w, 0))
    bg.paste(cover_crop(tiles[2], half_w, half_h, 0.5), (0, half_h))
    bg.paste(cover_crop(tiles[3], half_w, half_h, 0.5), (half_w, half_h))

    board = Image.blend(Image.new("RGB", (BOARD_W, BOARD_H), C_BG), bg, 0.52)
    draw = ImageDraw.Draw(board, "RGBA")

    # Top bar: Title + WEAPONS TRACK (0..10)
    draw.rectangle([0, 0, BOARD_W, 430], fill=(8, 13, 24, 232))
    draw.text((130, 82), "CARTEL CITY", font=fnt(120), fill=C_AMBER)
    draw.text((136, 224), "WEAPONS TRACK" if lang == "en" else "PISTE DES ARMES", font=fnt(44), fill=C_CRIMSON)

    track_x0 = 1480
    step_w = 340
    for n in range(11):
        x0 = track_x0 + n * step_w
        fill = (225, 29, 72, 200) if n == 10 else (30, 41, 64, 220)
        draw.rounded_rectangle([x0, 100, x0 + 300, 340], radius=24, fill=fill, outline=C_CRIMSON, width=6)
        draw_centered_text(draw, (x0 + 150, 220), str(n), fnt(96, mono=True), C_WHITE)

    # Bottom bar: DRUGS TRACK (0..10) + Symbol Trigger legend
    draw.rectangle([0, BOARD_H - 430, BOARD_W, BOARD_H], fill=(8, 13, 24, 232))
    draw.text((136, BOARD_H - 330), "DRUGS TRACK" if lang == "en" else "PISTE DE DROGUE", font=fnt(46), fill=C_SKY)
    trig = "SYMBOLS: 3 (4P) · 4 (5P) · 5 (6P)" if lang == "en" else "SYMBOLES : 3 (4J) · 4 (5J) · 5 (6J)"
    draw.text((136, BOARD_H - 220), trig, font=fnt(34), fill=C_AMBER_LIGHT)

    for n in range(11):
        x0 = track_x0 + n * step_w
        fill = (56, 189, 248, 200) if n == 10 else (30, 41, 64, 220)
        draw.rounded_rectangle([x0, BOARD_H - 340, x0 + 300, BOARD_H - 100], radius=24, fill=fill, outline=C_SKY, width=6)
        draw_centered_text(draw, (x0 + 150, BOARD_H - 220), str(n), fnt(96, mono=True), C_WHITE)

    # Center 8 x 6 City Grid
    grid_x0, grid_y0 = 150, 490
    grid_w, grid_h = BOARD_W - 300, BOARD_H - 980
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
                draw.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=(120, 53, 15, 195), outline=C_AMBER, width=8)
                draw_centered_text(draw, ((x0 + x1) // 2, (y0 + y1) // 2 - 24), "RESIDENCE" if lang == "en" else "RÉSIDENCE", fnt(46), C_AMBER_LIGHT)
                draw_centered_text(draw, ((x0 + x1) // 2, (y0 + y1) // 2 + 44), "SELL / KIDNAP" if lang == "en" else "VENTE / ENLÈVEMENT", fnt(28), C_WHITE)
            elif (r, c) in banks:
                draw.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=(15, 23, 42, 220), outline=C_AMBER_LIGHT, width=8)
                draw_centered_text(draw, ((x0 + x1) // 2, (y0 + y1) // 2 - 20), "BANK" if lang == "en" else "BANQUE", fnt(56), C_AMBER_LIGHT)
                draw_centered_text(draw, ((x0 + x1) // 2, (y0 + y1) // 2 + 52), "PLACE BANK CARD" if lang == "en" else "CARTE BANQUE", fnt(26), C_MUTED)
            elif (r, c) in casinos:
                draw.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=(76, 5, 25, 215), outline=C_CRIMSON, width=8)
                draw_centered_text(draw, ((x0 + x1) // 2, (y0 + y1) // 2 - 20), "CASINO", fnt(56), (253, 164, 175))
                draw_centered_text(draw, ((x0 + x1) // 2, (y0 + y1) // 2 + 52), "PLACE CASINO CARD" if lang == "en" else "CARTE CASINO", fnt(26), C_MUTED)
            else:
                draw.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=(10, 16, 30, 145), outline=(148, 163, 184, 150), width=4)

    board.convert("RGB").save(os.path.join(out_dir, f"cartel_city_board_{lang}_300dpi.png"), dpi=(300, 300))


def generate_box_cover(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    img = cover_crop(Image.open(os.path.join(ART_SRC, "cover_trio_1.png")), BOX_W, BOX_H, 0.15)
    draw = ImageDraw.Draw(img, "RGBA")
    # Cinematic top & bottom gradients
    for dy in range(700):
        a = int(235 * (1 - dy / 700))
        draw.line([(0, dy), (BOX_W, dy)], fill=(7, 11, 20, a))
    for dy in range(760):
        a = int(245 * (dy / 760))
        draw.line([(0, BOX_H - 760 + dy), (BOX_W, BOX_H - 760 + dy)], fill=(7, 11, 20, a))

    d = ImageDraw.Draw(img)
    draw_centered_text(d, (BOX_W // 2, 280), "CARTEL CITY", fnt(250), C_WHITE)
    d.line([(560, 445), (BOX_W - 560, 445)], fill=C_AMBER, width=12)
    sub = "OWN THE STREETS. CORRUPT CITY HALL." if lang == "en" else "DOMINEZ LA VILLE. CORROMPEZ LE POUVOIR."
    draw_centered_text(d, (BOX_W // 2, 520), sub, fnt(62), C_AMBER_LIGHT)

    meta_line = "4–6 PLAYERS  ·  45 MIN  ·  AGES 12+" if lang == "en" else "4–6 JOUEURS  ·  45 MIN  ·  12 ANS+"
    draw_centered_text(d, (BOX_W // 2, BOX_H - 310), meta_line, fnt(64), C_WHITE)
    credits = (
        "A Tactical Team Board Game by Jean-Baptiste Grossetti & Gabriel Fernandez"
        if lang == "en"
        else "Un jeu de plateau tactique en équipe de Jean-Baptiste Grossetti & Gabriel Fernandez"
    )
    draw_centered_text(d, (BOX_W // 2, BOX_H - 190), credits, fnt(42, bold=False), C_MUTED)
    img.save(os.path.join(out_dir, f"box_cover_{lang}_300dpi.png"), dpi=(300, 300))


def generate_rulebook_pdf(lang: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    pages = []

    # Page 1: Illustrated Rulebook Cover
    p1 = cover_crop(Image.open(os.path.join(ART_SRC, "cover_trio_1.png")), BOOK_W, BOOK_H, 0.15)
    ov = ImageDraw.Draw(p1, "RGBA")
    ov.rectangle([0, 0, BOOK_W, BOOK_H], fill=(7, 11, 20, 145))
    d1 = ImageDraw.Draw(p1)
    draw_rounded_card_frame(p1, accent=C_AMBER)
    draw_centered_text(d1, (BOOK_W // 2, 540), "CARTEL CITY", fnt(165), C_WHITE)
    draw_centered_text(d1, (BOOK_W // 2, 700), "OFFICIAL RULEBOOK" if lang == "en" else "LIVRET DE RÈGLES OFFICIEL", fnt(64), C_AMBER_LIGHT)
    draw_centered_text(d1, (BOOK_W // 2, 1980), "4–6 PLAYERS · 45 MIN · AGES 12+" if lang == "en" else "4–6 JOUEURS · 45 MIN · 12 ANS+", fnt(44), C_WHITE)
    draw_centered_text(d1, (BOOK_W // 2, 2120), "Jean-Baptiste Grossetti & Gabriel Fernandez", fnt(36, bold=False), C_MUTED)
    pages.append(p1.convert("RGB"))

    # Content pages
    sections = (
        [
            ("1. OVERVIEW & COMPONENTS", [
                "Cartel City is a 4 to 6 player tactical team board game (2v2 at 4p, 3v2 at 5p, 2v2v2 at 6p). Teammates sit opposite each other — never adjacent.",
                "BOX CONTENTS: 1 Folding City Board · 82 Action Cards · 14 Objective Cards (7 Pile A + 7 Pile B) · 12 Bank Tiles (4x1★, 4x2★, 4x3★) · 12 Casino Tiles (4x1★, 4x2★, 4x3★) · 6 Event Cards · 3 Role Plaques · 120 Building Tiles (6 colors) · 30 Gangster Pawns · 12 Track Markers · 45 Corruption Tokens · 20 Drug, 20 Weapon, 20 Hostage Tokens.",
                "SETUP: Place four 1★ Banks and four 1★ Casinos on the board. Each player sets Weapons & Drugs tracks to 1, takes 1 Corruption token, places 1 starting Warehouse (capacity 3) on an empty plot, draws 7 Action cards, and secretly draws 1 Objective A and 1 Objective B. Starting with the player who last ate pizza, players alternate placing 2 Gangster pawns on any tiles.",
                "VICTORY: Once you fulfill BOTH of your secret objectives, you may peek at your teammate's objectives. The first team where EVERY member fulfills both objectives wins immediately!"
            ]),
            ("2. TWO-BEAT TURN & SILENT PLAY", [
                "Each round consists of TWO BEATS followed by End of Round:",
                "BEAT 1: In clockwise order, play 1 Action card face-up EITHER Vertically (resolve immediately) OR Horizontally (bank it without acting to combo on Beat 2).",
                "BEAT 2: Play a 2nd Action card face-up. Resolve it immediately — if you banked a card in Beat 1, resolve BOTH cards now in whichever order you choose.",
                "SILENCE RULE: While playing cards, you may NOT hint at which action you will choose, your card order, or request an Event Symbol.",
                "EVENT SYMBOLS: Whenever face-up cards played this round reach 3 matching symbols (4p), 4 (5p), or 5 (6p), that Event triggers immediately! Players who played the symbol resolve it clockwise (and later players who play that same symbol this round also apply it):",
                "• DYNAMITE: Destroy 1 opponent building (stored tokens return to supply).\n• FAST VEHICLE: Immediately reposition all of your pawns.\n• CARTEL WAR: Strip 2 Corruption tokens from any opponent.\n• ELECTIONS: Trigger a full Blind-Bid Election phase.\n• REROLL: Players may discard & redraw any number of cards."
            ]),
            ("3. THE 7 ACTIONS (TEAM-SHARED!)", [
                "All actions EXCEPT Move are shared by your entire team! Teammates may also perform the chosen action with their eligible pawns:",
                "• MOVE (Player Only — Any tile): Reposition all of your own pawns anywhere on the city grid.",
                "• BUILD (Team — Empty Plot): Each team pawn on an empty plot constructs a Warehouse (holds 3 tokens), Drug Lab, or Weapons Factory for free.",
                "• BANK HEIST / CASINO (Team — Bank / Casino): Hit any venue where your team has ≥1 pawn. ALL pawns on that tile (including rivals!) count toward headcount. Teammates split Weapons/Drugs/Corruption/Token costs. Claimer flips the reward, picks replacement tier (1★–3★), and ALL pawns on the tile relocate.",
                "• PRODUCE (Team — Own Lab/Factory): Each occupied Lab/Factory produces 1 token into a Warehouse + 1 track point (max once per building, limited by free Warehouse slots).",
                "• SELL (Team — Residence): A single pawn on a Residence sells any number of stored tokens (+1 Weapons/Drugs per matching token; +1 chosen Weapons/Drugs/Corruption per Hostage).",
                "• KIDNAP (Team — Residence): Each team pawn on a Residence places 1 Hostage in a Warehouse (if space) and gains +1 Corruption."
            ]),
            ("4. ELECTIONS & END OF ROUND", [
                "END OF ROUND: Discard played cards, each player draws 2 Action cards, refill any empty Bank/Casino slots, then flip & resolve 1 Event Card (Economic Crisis, Construction Boom, Friendly Negotiation, Change of Season, Weekend, or Snap Elections).",
                "BLIND-BID ELECTIONS: Resolved sequentially for (1) THE MAYOR, (2) THE COMMISSIONER, then (3) THE GODFATHER.",
                "For each role, every player secretly hides 0 or more Corruption tokens in their fist, then all reveal simultaneously. ALL bid tokens are discarded! The team with the highest combined bid wins the role and assigns it to any teammate (ties award no one).",
                "• THE MAYOR: Randomly replace 1 secret objective of any player (same pile A or B).",
                "• THE COMMISSIONER: Seize control of ALL buildings of one chosen player (replace with your color).",
                "• THE GODFATHER: Gain +1 bonus Gangster pawn (max 5) while holding the role."
            ]),
        ]
        if lang == "en"
        else [
            ("1. PRINCIPE & MISE EN PLACE", [
                "Cartel City est un jeu de plateau stratégique en équipe de 4 à 6 joueurs (2v2 à 4j, 3v2 à 5j, 2v2v2 à 6j). Les coéquipiers se font face et ne sont jamais côte à côte.",
                "MATÉRIEL : 1 Plateau · 82 Cartes Action · 14 Cartes Objectif (7 Pile A + 7 Pile B) · 12 Tuiles Banque (4x1★, 4x2★, 4x3★) · 12 Tuiles Casino · 6 Cartes Événement · 3 Plaques Rôle · 120 Bâtiments (6 couleurs) · 30 Pions Malfrats · 12 Jetons de Piste · 45 Jetons Corruption · 20 Drogues, 20 Armes, 20 Otages.",
                "INSTALLATION : Placez 4 Banques 1★ et 4 Casinos 1★ sur le plateau. Chaque joueur met ses pistes Armes et Drogue à 1, prend 1 jeton Corruption, pose 1 Entrepôt (capacité 3) sur une case vide, pioche 7 cartes Action et 2 Objectifs secrets (1 A et 1 B). Le dernier à avoir mangé de la pizza commence : chacun pose à tour de rôle 2 pions malfrats.",
                "VICTOIRE : Dès qu'un joueur remplit ses 2 objectifs, il peut regarder ceux de son partenaire. La première équipe dont TOUS les membres remplissent leurs objectifs gagne immédiatement !"
            ]),
            ("2. TOUR EN 2 TEMPS & SILENCE", [
                "Chaque manche se déroule en DEUX TOURS suivis de la Fin de manche :",
                "TOUR 1 : Jouez 1 carte Action face visible soit Verticalement (résolution immédiate), soit Horizontalement (stockée pour un combo au Tour 2).",
                "TOUR 2 : Jouez une 2e carte Action. Résolvez-la immédiatement — si vous aviez stocké une carte au Tour 1, résolvez les DEUX cartes dans l'ordre de votre choix.",
                "RÈGLE DU SILENCE : Interdiction de commenter le jeu des cartes, d'annoncer l'action choisie, l'ordre de résolution ou de suggérer un symbole.",
                "SYMBOLES D'ÉVÉNEMENT : Dès que 3 symboles identiques sont posés à 4j (4 à 5j, 5 à 6j), l'effet se déclenche dans le sens horaire (et s'applique aussi à tout joueur posant ce symbole ensuite) :",
                "• DYNAMITE : Détruisez 1 bâtiment adverse.\n• VÉHICULE RAPIDE : Déplacez immédiatement vos personnages.\n• GUERRE : Retirez 2 jetons Corruption à un adversaire.\n• ÉLECTIONS : Déclenche une phase complète d'élections.\n• RELANCE : Défaussez et repiochez autant de cartes que voulu."
            ]),
            ("3. LES 7 ACTIONS (PARTAGÉES EN ÉQUIPE)", [
                "Toutes les actions, SAUF Déplacement, profitent à toute votre équipe :",
                "• DÉPLACEMENT (Joueur seul — Toute case) : Repositionnez tous vos propres pions n'importe où sur le plateau.",
                "• CONSTRUCTION (Équipe — Case vide) : Chaque pion de l'équipe sur une case vide construit gratuitement un Entrepôt (3 places), un Labo de Drogue ou une Usine d'Armes.",
                "• BRAQUAGE / CASINO (Équipe) : Ciblez une Banque/Casino avec ≥1 pion de l'équipe. TOUS les pions présents (même adverses !) comptent. L'équipe partage les coûts. Le vainqueur retourne la récompense, choisit le niveau de remplacement (1★–3★) et tous les pions quittent la case.",
                "• PRODUCTION (Équipe — Labo/Usine) : Chaque bâtiment occupé produit 1 jeton en entrepôt + 1 pt sur sa piste (1 fois max par bâtiment, selon l'espace libre).",
                "• VENTE (Équipe — Résidence) : 1 seul pion suffit pour vendre autant de jetons que voulu (+1 Arme/Drogue par jeton associé ; +1 pt Arme/Drogue/Corruption par Otage).",
                "• ENLÈVEMENT (Équipe — Résidence) : Chaque pion en Résidence ajoute 1 Otage en entrepôt et rapporte +1 Corruption."
            ]),
            ("4. ÉLECTIONS & FIN DE MANCHE", [
                "FIN DE MANCHE : Défaussez les cartes jouées, piochez 2 cartes Action chacun, replacez les Banques/Casinos manquants, puis révélez 1 carte Événement (Crise économique, Vague de construction, Négociation à l'amiable, Changement de saison, Week-end ou Élections).",
                "ÉLECTIONS À ENCHÈRES SECRÈTES : Votées dans l'ordre : (1) LE MAIRE, (2) LE COMMISSAIRE, puis (3) LE PARRAIN.",
                "Pour chaque rôle, chaque joueur cache secrètement ses jetons Corruption en main puis révèle simultanément. TOUS les jetons misés sont défaussés ! L'équipe totalisant la plus haute mise attribue le rôle au coéquipier de son choix (égalité = non attribué).",
                "• LE MAIRE : Remplace aléatoirement 1 objectif d'un joueur au choix (même pile A ou B).",
                "• LE COMMISSAIRE : Confisque TOUS les bâtiments d'un joueur au choix (remplacés par sa couleur).",
                "• LE PARRAIN : Reçoit 1 pion malfrat supplémentaire (max 5) tant qu'il détient le rôle."
            ]),
        ]
    )

    for heading, paragraphs in sections:
        pg = Image.new("RGB", (BOOK_W, BOOK_H), C_BG)
        draw_rounded_card_frame(pg, accent=C_AMBER)
        d = ImageDraw.Draw(pg)
        d.text((130, 145), heading, font=fnt(56), fill=C_AMBER_LIGHT)
        d.line([(130, 230), (BOOK_W - 130, 230)], fill=C_AMBER, width=5)
        y = 285
        for para in paragraphs:
            for subline in para.split("\n"):
                wrapped = textwrap.wrap(subline, width=54)
                for wl in wrapped:
                    d.text((130, y), wl, font=fnt(32, bold=False), fill=C_WHITE if wl.startswith("•") else C_MUTED)
                    y += 48
                y += 14
            y += 28
        draw_centered_text(d, (BOOK_W // 2, BOOK_H - 130), "CARTEL CITY · 2025 EDITION", fnt(24), C_BORDER)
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
        print(f"=== Generating {lang.upper()} commercial print kit (300 DPI + 3mm bleed) ===")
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
        print(f"Completed {lang.upper()} print kit at {root}")


if __name__ == "__main__":
    main()
