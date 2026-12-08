# CARTEL CITY — Digital Web Game (Lovable) + Commercial Print Kit

A 4–6 player tactical team board game (*originally prototyped as Mafiapolis by Jean-Baptiste Grossetti & Gabriel Fernandez*), featuring silent 1-card turns across 2 clockwise table passes before events, team-shared actions, 3-tier Bank/Casino heists, blind-bid City Hall elections, and secret dual objectives.

## Phase 1 — Deployable Lovable Web App (React + Vite + TypeScript + Tailwind)

### Features
- **Full Streamlined Rules Engine** (`src/game/engine.ts`) with automated Vitest coverage (`src/game/engine.test.ts`):
  - 4p (2v2), 5p (3v2), and 6p (2v2v2) opposite-seating teams
  - 82 Action cards across 5 Event Symbols (`Dynamite`, `Fast Vehicle`, `Cartel War`, `Elections`, `Reroll`) with live threshold tracking (3/4/4)
  - 1 Action card per turn across 2 clockwise table passes (`2 tours de table`) before End-of-Round Events
  - Team-shared Build, Bank Heist, Casino, Produce, Sell, and Kidnap actions + Player-only Move
  - 3-token Warehouse capacity, 12 Banks (1★–3★ Big Bank), 12 Casinos (1★–3★ Big Jack)
  - Sequential blind-bid Elections (`Mayor`, `Commissioner`, `Godfather`)
  - 14 Secret Objectives (7 Pile A + 7 Pile B) with automatic teammate reveal once both of yours are complete
- **Bilingual EN / FR Toggle**: Instant live switching across UI, cards, logs, and in-game rulebook.
- **Play Modes**: Solo vs/with objective-driven AI Bots AND Local Hot-Seat Pass-and-Play (automatic device-pass privacy curtain).

### Deploy in Lovable
1. Push this repository (`cartel-city/`) to a GitHub repository.
2. In **Lovable**, import/connect that GitHub repository — Lovable automatically detects the Vite + React + TypeScript + Tailwind stack (`vite.config.ts`, `index.html`, `src/App.tsx`).
3. Click **Publish / Deploy** in Lovable!

### Local Development
```bash
npm install
npm run dev      # Starts dev server on http://localhost:8080
npm test         # Runs rules engine & full 4p/5p/6p AI match simulations
npm run build    # Type-checks and builds production bundle
```

## Phase 2 — Commercial Print-on-Demand Assets (`print-kit/`)

Complete **300 DPI + 3 mm bleed** print-ready packages in **English (`print-kit/en/`)** and **French (`print-kit/fr/`)** formatted for **MakePlayingCards (MPC)** and **The Game Crafter (TGC)**:
- Box Cover (`3071×3071 px`), Folding Board (`5400×3780 px`)
- 82 Action Cards + Back, 14 Objective Cards + Pile A/B Backs, 6 Event Cards + Back, Double-Sided Player Aid (`822×1122 px`)
- 12 Double-Sided Bank Tiles & 12 Double-Sided Casino Tiles (`822×822 px`)
- 3 Tarot Role Plaques + Back (`898×1488 px`)
- 18 Building Tile Masters (`520×520 px`) & 10 Token/Pawn Masters (`350×350 px`)
- Multi-page A5 Commercial Rulebook PDFs (`Cartel_City_Rulebook_EN.pdf` & `Cartel_City_Regles_FR.pdf`)

See [`print-kit/PRINT_SPECS.md`](print-kit/PRINT_SPECS.md) for the full manufacturer quantity and upload manifest.
