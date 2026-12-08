# Cartel City — Saved Character Illustration, Gritty Atmospheric Lighting & Mixed-Media Overpainting Pipeline (v7)

This document records the canonical, repeatable art-finishing workflow used for all character illustrations in **Cartel City** (`4-Character Ensemble Box Cover`, `The Mayor`, `The 1-Star Commissioner`, `The Godfather`, and Objectives `B_01–B_03`).

---

## 1. Visual Identity & Non-Negotiable Art Direction
- **Inspiration:** Original *Illus Cartel City* Google Drive artwork (`pizzapieyes_*` low-angle cinematic swagger, dark high-contrast chiaroscuro shadows, modern street antihero charisma) translated into the **M4 Luis Barragán** palette.
- **Palette Tokens:**
  - Warm Travertine Cream (dominant seamless negative space): `#F3EBDA`
  - Bougainvillea Pink: `#E2528F`
  - Deep Coastal Bay Teal: `#186276` / Turquoise `#48A8B6`
  - Sunburst Marigold: `#E9A63B` / Highlight `#FECE60`
  - Oxblood Crimson: `#8A1A26`
  - Deep Velvety Coastal-Midnight Shadow Floor: `#0D1922`
- **Character & Negative-Space Rules:**
  - Zero 1920s mafia gangster tropes (no fedoras, no bowler hats, no trench coats).
  - Global diversity (Black, Arab / North African, Latino, East Asian) and 50/50 women & men.
  - Commissioner peaked cap carries **strictly ONE single gold star**.
  - **Dominant negative space:** Box Cover keeps ~55–60% airy negative space above the 4-character ensemble & soaring tilted crown; all Role Cards (`900×1050`) pull characters back to ~60–64% height anchored at bottom with **36–40% soaring headroom** and **16–22% side margins**, rendered via `contain_pad` / `object-fit: contain` on exact `#F3EBDA`.

---

## 2. Two-Stage Production Workflow

### Stage 1 — Base Character Generation (Nano Banana 2)
- Model: OpenRouter `google/gemini-3.1-flash-image` (**Nano Banana 2**, ~\$0.0685/image).
- Pass 2–3 original Drive reference illustrations (`Illus Cartel City/`) as multimodal style anchors for low-angle cinematic tension and dark chiaroscuro lighting.

### Stage 2 — Repeatable Code Finishing Engine (`scripts/overpaint_indie_art.py` v7, \$0.00 cost)
Every character image is run through our saved 3-phase procedural studio engine:

1. **Gritty Atmospheric Noir-Cinema Relighting (`apply_gritty_cinema_relighting`)**
   - Harsh directional side-key chiaroscuro (left sunlit key -> shadow half plunged `-34%` into deep `#0D1922` midnight-slate gloom).
   - Razor-sharp backlit golden-amber & bougainvillea rim-light halo along sunlit silhouette edges.
   - Procedural wispy atmospheric smoke/dusk mist drifting across the lower third.
2. **Unified M4 Luis Barragán Film Colorimetry**
   - Punchy Neo-Noir photographic S-curve (`0.082`) with deep velvety `#0D1922` shadow floor, 35mm warm halation, and gritty 35mm cinema film grain.
   - Selective HSV hue cohesion pulling pinks toward `#E2528F`, teals toward `#186276`, and golds toward `#E9A63B`, plus seamless `#F3EBDA` outer edges.
3. **Master Painter Procedural Mixed-Media Overpaint**
   - **Sculptural Kuwahara planar base** (`radius=5`) turning smooth digital skin & fabric shading into tactile painted planes.
   - **Wide-diffused anatomical flow field (`sigma=24`)** propagating brow-ridge, cheekbone, and jawline angles smoothly across flat foreheads & cheeks while tightly locking tiny micro-features (eyes, lashes, lip lines, sunglasses rims, 1-star emblem).
   - **Chromatic temperature alchemy on skin planes:** sunlit marigold/peach impasto palette-knife slabs, subtle Bougainvillea rose blush on midtones, and cool coastal-teal reflected shadow glazes.
   - **Broken-color flat gouache & oil-pastel brushwork** on jackets, lapels, sashes, and hair masses + selective ink-line re-assertion (`84%` head / `70%` body).
   - **Coherent diagonal shoulder dry-brush sweeps**, dip-pen overshoots, restrained gouache spatter, physical impasto raking light, subtle riso edge split, and **300gsm Arches cold-press cotton paper tooth**.

---

## 3. CLI Commands

### Finish a Single Character Illustration
```bash
python3 scripts/overpaint_indie_art.py \
  --input path/to/raw_character.png \
  --output path/to/finished_character.png \
  --seed 106 \
  --head-frac 0.40 \
  --intensity 1.0 \
  --relight 1.0
```
*(Adjust `--head-frac` to match how much of the character's vertical span is head/face: `0.30–0.36` for 3/4-body portraits, `0.46–0.50` for close bust/duo, `0.64` for macro close-up.)*

### Re-apply Pipeline to All Game Character Assets & Rebuild Showcase Sheets
```bash
python3 scripts/apply_game_character_art.py
```
This automatically updates:
- `assets/art_riso/riso_cover_art.png` & `public/art/riso_cover_art.webp`
- `assets/art_riso/riso_role_mayor.png`, `assets/art_objectives/obj_B_01.png`, & `.webp` copies
- `assets/art_riso/riso_role_commissioner.png`, `assets/art_objectives/obj_B_02.png`, & `.webp` copies
- `assets/art_riso/riso_role_godfather.png`, `assets/art_objectives/obj_B_03.png`, & `.webp` copies
