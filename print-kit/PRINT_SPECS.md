# Cartel City — Commercial Print-on-Demand Specifications

All files in `print-kit/en/` (English) and `print-kit/fr/` (French) are exported at **300 DPI** with **3 mm full bleed** (`35 px` per edge) and a **6 mm safe text margin** (`71 px` from outer edge), ready for direct upload to **MakePlayingCards (MPC)** or **The Game Crafter (TGC)**.

---

## Component & Print Quantity Manifest

| Component | Folder | Trim Size | Bleed Canvas (300 DPI) | Unique Files | Print Qty / Copy | MPC / TGC Product |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Box Cover (Lid)** | `box/` | 254 × 254 mm (10"×10") | `3071 × 3071 px` | 1 | 1 | Large Square Game Box |
| **Folding Game Board** | `board/` | 451 × 314 mm (~18"×12.4") | `5400 × 3780 px` | 1 | 1 | Quad-Fold / Bi-Fold Board |
| **Action Cards** | `cards_action/` | 63.5 × 88.9 mm (Poker) | `822 × 1122 px` | 82 fronts + 1 back | 1 each (82 total) | Poker Deck (MPC 63×88mm / TGC Poker) |
| **Objective Cards** | `cards_objectives/` | 63.5 × 88.9 mm (Poker) | `822 × 1122 px` | 14 fronts + 2 backs | 1 each (14 total) | Poker Deck (Pile A & Pile B backs) |
| **Event Cards** | `cards_events/` | 63.5 × 88.9 mm (Poker) | `822 × 1122 px` | 6 fronts + 1 back | 1 each (6 total) | Poker Deck |
| **Player Aid Cards** | `cards_player_aid/` | 63.5 × 88.9 mm (Poker) | `822 × 1122 px` | 1 front + 1 back | **6** (1 per player) | Poker Deck (double-sided) |
| **Bank & Casino Tiles** | `tiles_venues/` | 63.5 × 63.5 mm (Square) | `822 × 822 px` | 24 fronts + 24 backs | 1 each (12 Banks + 12 Casinos) | Square Cards / Medium Square Chits (double-sided) |
| **City Hall Role Plaques** | `cards_roles/` | 70 × 120 mm (Tarot) | `898 × 1488 px` | 3 fronts + 1 back | 1 each (3 total) | Tarot Cards |
| **Building Tiles** | `tiles_buildings/` | 38 × 38 mm (1.5" Square) | `520 × 520 px` | 18 masters (6 colors × 3) | **120 total** (per color: 7 Warehouses, 6 Drug Labs, 7 Arms Factories) | Small Square Chits |
| **Gangster Pawns** | `tokens/pawn_*.png` | 23.6 mm Circle/Square | `350 × 350 px` | 6 colors | **30 total** (5 per color) | Small Circle Chits (or substitute 30 colored wooden meeples!) |
| **Resource & Corruption Tokens** | `tokens/token_*.png` | 23.6 mm Circle/Square | `350 × 350 px` | 4 masters | **45** Corruption · **20** Drug · **20** Weapon · **20** Hostage | Small Circle Chits (or colored wooden cubes/discs) |
| **Rulebook Booklet** | `rulebook/` | A5 (148 × 210 mm) | `1819 × 2551 px` (5 pp PDF) | 1 PDF | 1 | Saddle-Stitched A5 Booklet |

---

## Printing Tips
- **Color Profile**: Files are high-gamut 300 DPI sRGB PNGs/PDFs (the exact format requested by both MakePlayingCards and The Game Crafter, which perform press-calibrated CMYK conversion automatically).
- **Card Finish**: Select **M31 Linen** (MPC) or **UV Linen** (TGC) for Action, Objective, Event, and Role cards to resist fingerprints on the dark twilight-noir palette.
- **Tactile Upgrade**: For the 30 Gangster Pawns and 12 Track Markers, you can optionally pair the printed board & tiles with standard 16 mm wooden meeples and 8 mm wooden cubes in matching colors (`Crimson`, `Cobalt`, `Amber`, `Emerald`, `Magenta`, `Lime`).
- **Regenerating Assets**: Run `python3 scripts/generate_print_kit.py` anytime after tweaking card text or balance.
