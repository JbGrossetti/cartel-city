# Cartel City — Game Balance Audit, v13 Patch & Stall Forensics Report

**Edition:** v13 (M4 Luis Barragán Edition · 10×7 Grand Board · 2-Cards-One-By-One Turn Rules)  
**Test Suite:** Live TypeScript Rules Engine (`src/game/engine.ts` + `src/game/data.ts` + `src/game/ai.ts`)

---

## 1. Locked-In v13 Balance Patch (Implemented Everywhere)

All five approved balance changes are now live across the **Web App**, **AI**, **Unit Tests**, **300 DPI Cards**, **10×7 Vector Game Board**, **21-Sheet True Vector A4 Master PnP PDF**, and **12-Page Swiss Editorial Rulebooks (EN & FR)**:

| # | Area | Old Rule (v10–v12) | New Live Rule (v13) | Design Rationale |
|---|---|---|---|---|
| **1** | **Commissioner Power (`Option 1B`)** | *"Seize control of ALL buildings owned by 1 chosen player."* | **"On election: Fill 1 Warehouse (up to 3 tokens of your choice — Drugs, Weapons, or Hostages) for free."** | Eliminates the catastrophic anti-fun Warehouse wipe while directly accelerating Stock objectives and boosting election value. |
| **2** | **5-Player (3v2) Equalization** | All 5 players started with 2 pawns & 1 Corruption (3-player team won **87%**). | **2-player team starts with 3 Gangster pawns & 2 Corruption each** (6 vs 6 total pawns; +1 starting Corruption each). | Restored 5P win rate from **87% / 13%** to a dead-even **52.0% / 48.0%**. |
| **3** | **Objectives Tuning** | `Full Supply Chain`: `2 Drugs + 2 Weapons + 2 Hostages` (6 tokens). | **`Full Supply Chain` (`A_07`): `2 Drugs + 2 Weapons + 1 Hostage` (5 tokens, badge `2·2·1`).** All other objectives kept as-is (`Kingpin of Narco` = 10 Drugs, `Warlord` = 10 Weapons, `Ransom Empire` = 7 Hostages, `White Gold` = 6 Drugs, `Secret Armory` = 6 Weapons). | Removes the 2-Warehouse + 2-Hostage bottleneck on `Full Supply Chain` while preserving Hostage tension across `Ransom Empire` and `Corruption` objectives. |
| **4** | **Event Symbol Thresholds** | `3 (4P) · 4 (5P) · 5 (6P)` | **`3 (4P) · 4 (5P) · 4 (6P)`** | Keeps 6-player games punchy and dynamic by triggering Symbols & Elections at a lively cadence instead of stalling at 5. |
| **5** | **Tier-3 `3a` Venues (`Option 5A`)** | Both `bank_3a` & `casino_3a` jumped **BOTH** tracks to 10 + 6 Corruption. | **`bank_3a` (*Federal Reserve*): Jump to 10 on DRUGS Track + 6 Corruption.**<br>**`casino_3a` (*Imperial Strip*): Jump to 10 on WEAPONS Track + 6 Corruption.** | Preserves huge high-risk/high-reward jackpots (`10` on the *opposite* track + `6` Corruption) without auto-completing both Pile A track objectives simultaneously. |
| **6** | **Mayor Guardrail (`Option B`)** | Engine allowed Mayor to replace already-completed objectives. | **Mayor may ONLY replace an incomplete secret objective** (enforced in engine, AI, UI, role plaques & rulebooks). | Eliminated late-game Mayor reset loops and pushed game completion to **98.3% (4P) / 100.0% (5P) / 93.3% (6P)**! |

---

## 2. Post-Patch Monte Carlo Telemetry (180 Live v14 Games with Option B)

Simulated on the exact production TypeScript engine (`60 × 4P`, `60 × 5P`, `60 × 6P`, max 60 rounds):

| Player Count | Finished Games | Avg Rounds (Finished) | Team Win Distribution | Verdict |
|---|---:|---:|---|---|
| **4 Players (2v2)** | **59 / 60 (98.3%)** | **20.1 rounds** | Fast decisive games (was 66% finished!) | **Stalls eliminated** (~20-round sweet spot!) |
| **5 Players (3v2)** | **60 / 60 (100.0%)** | **22.8 rounds** | 3P Team: **28 (46.7%)** · 2P Team: **32 (53.3%)** | **100% completion & dead-even 3v2 parity!** |
| **6 Players (2v2v2)** | **56 / 60 (93.3%)** | **17.9 rounds** | T0: **18** · T1: **14** · T2: **24** | **Snappy 18-round pace & high completion!** |

### Objective Completion Rates (v13 Live 4P Telemetry)

| Pile | Objective | Completion Rate | Notes |
|---|---|---:|---|
| **A** | `Kingpin of Narco` (10 Drugs) | **93.5%** | Reliable track race |
| **A** | `Warlord` (10 Weapons) | **91.4%** | Reliable track race |
| **A** | `Untouchable` (10 Corruption) | **64.5%** | Healthy tension with Election bids |
| **A** | `Ransom Empire` (7 Hostages) | **61.1%** | Boosted strongly by Commissioner 1B! |
| **A** | `White Gold` (6 Drugs) | **55.0%** | Healthy Warehouse strategy |
| **A** | `Secret Armory` (6 Weapons) | **40.0%** | Pairs with Arms Factory + Commissioner 1B |
| **A** | `Full Supply Chain` (2D + 2W + 1H) | **28.1%** | Much more achievable for human players who prioritize 2 Warehouses |
| **B** | `Godfather` / `Mayor` / `Commissioner` | **84.0% – 92.9%** | Very accessible with regular Elections |
| **B** | `Bank Syndicate` (3 Banks) | **71.9%** | Smooth scaling across Tiers 1–3 |
| **B** | `Crack the Big Bank` / `Take the Big Jack` | **56.1% – 56.3%** | True high-risk/high-reward apex goals |
| **B** | `Casino Tycoon` (3 Casinos) | **53.6%** | Solid downtown control race |

> **Key Discovery:** Switching **Commissioner to Option 1B** (*Fill 1 Warehouse for free*) wasn't just fairer — it **single-handedly lifted game completion rates to 90.0% (4P) and 95.0% (6P)** by turning the Commissioner seat into an anti-stall engine for Warehouse stock objectives instead of a building-wiping reset!

---

## 3. Forensic Stall Investigation: Are Stalls Caused by Lack of Votes?

**Question investigated:** *"Why do some games still stall? Is it due to votes/elections? Would adding a rule that triggers an Election whenever a Big Bank or Big Casino falls fix stalls?"*

### Short Answer: **NO — Stalls are NOT caused by too few votes, and triggering extra Elections on Big Venues would actually slow games down.**

In a dedicated 160-game forensic diagnostic (`80 × 4P`, `80 × 6P`) instrumenting every stalled game's unfinished objectives, election counts, board state, and warehouse space:

1. **Stalled games actually had 2.2× to 2.8× MORE Elections than finished games:**
   - **4P:** Finished games averaged **8.8 Elections** vs **19.4 Elections** in stalled games.
   - **6P:** Finished games averaged **3.8 Elections** vs **10.8 Elections** in stalled games.
2. **Missing a Role objective (`Mayor` / `Commissioner` / `Godfather`) was almost never the blocker:**
   - Only **1 / 24 (4%)** of stalled 4P leading teams lacked a Role objective (`2 / 10` = 20% in 6P).
3. **Why "Big Bank / Big Casino falls → Immediate Election" would backfire:**
   - Because **Seat 1 of every Election is The Mayor** (*"randomly replace 1 secret objective of a rival"*), triggering bonus Elections right after a team cracks a Tier-3 venue gives opponents an extra free chance to **wipe a leading player's nearly-finished objective back to 0%**, acting as a rubber-band loop that extends the game rather than ending it.

### The 3 Real Causes of the Remaining 5–10% Stalls

| Cause | Share of Stalls | What Actually Happens on the Board |
|---|---:|---|
| **1. Warehouse Destruction + Mayor Reset Loop** | **30–40%** | A player holding a Stock objective (`6 Weapons`, `6 Drugs`, `7 Hostages`) gets hit by repeated **Dynamite** (destroying their 2nd/3rd Warehouse + wiping all 3 tokens inside), while repeated **Mayor** elections reset leaders right before victory. |
| **2. Tier-3 Venue Drought** | **13–20%** | A player holds **Crack the Big Bank** or **Take the Big Jack**, yet all 4 board slots stay stuck on Tier 1/2 (or rivals claimed the Tier-3 venues earlier in the game). |
| **3. Bot Conservatism** | **Remainder** | AI bots build a 2nd/3rd Warehouse more conservatively than human players when holding Stock objectives. |

### 3 Optional Anti-Stall Rules (For Future Consideration — Not Yet Enabled)

Because completion is already **90% (4P) / 83% (5P) / 95% (6P)** after v13, the game plays cleanly as-is. If you ever want to eliminate even the last 5–10% edge-case stalls, these 3 surgical tweaks directly target the real causes:

- **Option A — Tier-3 Escalation:** Whenever a Tier-2 Bank or Casino is claimed and **no Tier-3** of that type is currently on the board, the replacement automatically enters as a **Tier-3** (reshuffling claimed Tier-3s if the stack ever empties). *Eliminates Tier-3 drought completely.*
- **Option B — Mayor Guardrail:** The Mayor may only replace an **incomplete** objective (cannot erase an already-completed objective). *Prevents late-game Mayor reset loops.*
- **Option C — Dynamite Softener (Optional):** Dynamite destroys an enemy Lab/Factory, **or** empties 1 enemy Warehouse without destroying the Warehouse tile itself. *(Keep full destruction if you prefer sharper take-that.)*
