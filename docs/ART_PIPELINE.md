# Cartel City — Saved Character Illustration, Lighting, Colorimetry & Mixed-Media Overpainting Pipeline (v6)

This document records the canonical, repeatable art-finishing workflow used for all character illustrations in **Cartel City** (`Box Cover`, `The Mayor`, `The 1-Star Commissioner`, `The Godfather`, and Objectives `B_01–B_03`).

---

## 1. Visual Identity & Non-Negotiable Art Direction
- **Inspiration:** Original *Illus Cartel City* Google Drive artwork (`pizzapieyes_*` low-angle cinematic swagger, bold chiaroscuro ink shadows, modern street antihero charisma) translated into the sunlit **M4 Luis Barragán** palette.
- **Palette Tokens:**
  - Warm Travertine Cream (dominant negative space): `#F3EBDA`
  - Bougainvillea Pink: `#E2528F`
  - Coastal Bay Teal: `#1B6A7D` / Turquoise `#4EB2BE`
  - Sunburst Marigold: `#E9A63B` / Highlight `#FED26C`
  - Oxblood Crimson: `#8E1E29`
  - Plaza Slate / Velvety Shadow Floor: `#2B4049` / `#162A36`
- **Character Rules:**
  - Zero 1920s mafia gangster tropes (no fedoras, no bowler hats, no trench coats).
  - Global diversity (Black, Arab / North African, Latino, East Asian) and 50/50 women & men.
  - Commissioner peaked cap carries **strictly ONE single gold star**.
  - Dominant sunlit travertine negative space preserved above and around every figure.

---

## 2. Two-Stage Production Workflow

### Stage 1 — Base Character Generation (Nano Banana 2)
- Model: OpenRouter `google/gemini-3.1-flash-image` (**Nano Banana 2**, ~\$0.0685/image).
- Aspect ratio: `3:4` full-frame character portrait on warm travertine cream (`#F2EAD9`) negative space.
- Pass 2 original Drive reference illustrations (`Illus Cartel City/`) as multimodal style anchors for low-angle cinematic tension and bold graphic-novel chiaroscuro.

### Stage 2 — Repeatable Code Finishing Engine (`scripts/overpaint_indie_art.py`, \$0.00 cost)
Every character image is run through our saved 3-phase procedural studio engine:

1. **2.5D Golden-Hour Cinema Relighting (`apply_cinema_relighting_and_colorimetry`)**
   - Computes foreground mask & smooth silhouette outward normal field (`distance_transform_edt` + `sobel`).
   - Applies upper-left warm golden-hour key light + backlit sunlit silhouette rim-light halo.
   - Applies lower-right cool Coastal-Teal shadow sculpting & bounce light.
2. **Unified M4 Luis Barragán Film Colorimetry**
   - Filmic photographic S-curve with velvety lifted Coastal Midnight Slate shadow floor (`#162A36`) — eliminates muddy blacks.
   - Selective HSV hue & vibrance cohesion pulling pinks toward `#E2528F`, teals toward `#1B6A7D`, and golds toward `#E9A63B`.
   - Harmonizes paper background to exact `#F3EBDA` with soft upper-left golden-hour radiance.
   - Subtle 35mm warm specular halation on sunlit highlights.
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
