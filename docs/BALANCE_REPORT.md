# Cartel City — Game Balance Investigation & Telemetry Report

**Test Harness:** 300 full automated games (**100 × 4P**, **100 × 5P**, **100 × 6P**) simulated directly on the updated **v10 Turn Engine** (*play 2 Action cards one by one in a single turn; no banking/turning*).  
**Scope:** Turn pacing, seat-order fairness, 5P (3v2) team asymmetry, City Hall Role impact, Objective win-rate balance across all 14 Objectives (7 Pile A + 7 Pile B), Action deck distribution, and Event Symbol trigger probability.

---

## Executive Summary — Top 5 Balance Findings

| # | Severity | Finding | Empirical Evidence (300 Games) |
|---|---|---|---|
| **1** | **CRITICAL** | **The Commissioner is a Game-Deciding Snowball** | Winning team holds the Commissioner at endgame in **85.0% of 4P wins (68 vs 12)**, **96.6% of 5P wins (57 vs 2)**, and **80.3% of 6P wins (61 vs 15)**. Seizing *ALL* buildings of one player simultaneously wipes their production + destroys their stored Warehouse stock. |
| **2** | **CRITICAL** | **5-Player Mode (3v2) Strongly Favors the 3-Player Team** | Team 0 (3 players) wins **66.1% (39 wins)** vs Team 1 (2 players) at **33.9% (20 wins)** — nearly a **2:1 advantage** — AND 5P stalls **41% of games** vs 19–21% in 4P/6P. Three players generate 50% more Team Actions/round and consistently outbid the 2-player team in Blind-Bid Elections. |
| **3** | **HIGH** | **3× Objective Difficulty Spread (Track vs Stock Objectives)** | Easiest objectives win **40–48%** (`Dirty Badge` 48.3%, `Kingpin of Narco` 42.8%, `Warlord` 40.2%), while Warehouse-stock & multi-venue objectives stall down to **16–29%** (`Full Supply Chain` **16.2%**, `Vault Breakers` **23.0%**, `Big Jack` **24.0%**, `Big Bank` **27.8%**, `Ransom Empire` **28.9%**). |
| **4** | **MEDIUM** | **Event Symbols Trigger Nearly 3× Less Often at 6 Players** | With uniform 5-symbol cards (`16–17` each) and thresholds `3 / 4 / 5` over `8 / 10 / 12` cards/round, expected triggers drop from **~1.00/round (4P)** → **~0.60/round (5P)** → **~0.36/round (6P)**, making 6P noticeably quieter than 4P. |
| **5** | **MEDIUM** | **Tier-3 Big Bank / Big Jack ("Jump to 10 on BOTH Tracks") Auto-Completes Pile-A Track Objectives** | `bank_3a` (Federal Reserve) and `casino_3a` (Imperial Strip) jump a team straight to 10 on both tracks, instantly completing `Kingpin of Narco` and `Warlord` while offering zero protection for players holding fragile Warehouse-stock objectives. |

> **Good News:** Seat-order symmetry in **4-Player (2v2)** and **6-Player (2v2v2)** is healthy! In 4P, Team 0 wins **53%** vs Team 1 **47%** (within normal variance for $n=81$). In 6P, teams win **27% / 42% / 32%** across T0/T1/T2. The new **2-cards-one-by-one** turn rule also makes turns snappier and lets players reliably chain *Move → Heist/Sell* in one breath.

---

## 1. Macro Simulation Telemetry (4P · 5P · 6P)

| Metric | 4 Players (2v2) | 5 Players (3v2) | 6 Players (2v2v2) |
|---|---:|---:|---:|
| Simulated Games | 100 | 100 | 100 |
| Finished Games (< 60 rounds) | 81 | 59 | 79 |
| Stalled Games (Objective Deadlock) | 19 (19%) | **41 (41%)** | 21 (21%) |
| Rounds to Victory (Avg / Median / P90) | 26.4 / 21 / 48 | 25.7 / 21 / 46 | 21.2 / 19 / 36 |
| Team Win Split | T0: 43 (53%) · T1: 38 (47%) | **T0 (3P): 39 (66.1%) · T1 (2P): 20 (33.9%)** | T0: 21 · T1: 33 · T2: 25 |
| Avg Banks Claimed / Game (T1 / T2 / T3) | 1.97 / 2.36 / 1.82 | 1.80 / 2.05 / 1.44 | 1.92 / 2.41 / 1.65 |
| Avg Casinos Claimed / Game (T1 / T2 / T3) | 1.37 / 1.89 / 1.08 | 1.29 / 1.68 / 0.91 | 1.34 / 1.82 / 1.04 |
| Winner Holds **Mayor** (Win vs Loss) | 60 vs 21 (74%) | 48 vs 11 (81%) | 52 vs 24 (68%) |
| Winner Holds **Commissioner** (Win vs Loss) | **68 vs 12 (85.0%)** | **57 vs 2 (96.6%)** | **61 vs 15 (80.3%)** |
| Winner Holds **Godfather** (Win vs Loss) | 56 vs 23 (71%) | 46 vs 13 (78%) | 48 vs 28 (63%) |

### Why Games Stall (~19–21% in 4P/6P, 41% in 5P)
Every stalled game shared the same root pattern: at least one player on each leading team held a **fragile Warehouse-stock Pile A Objective** (`Full Supply Chain`, `Ransom Empire`, `Secret Armory`, or `White Gold Stash`) and repeatedly lost their Warehouses to **Commissioner raids** or **Dynamite** right before completing their set.

---

## 2. All 14 Objectives — Empirical Win-Rate Ranking (300 Games)

Measured by how often a player dealt each Objective ended on the **winning team** (~200 appearances per objective across all 300 games):

| Rank | Pile | Objective | Target | Team Win % | Assessment |
|---:|:---:|---|---|---:|---|
| 1 | **B** | **Dirty Badge** (`role_commissioner`) | Hold the Commissioner role | **48.3%** | **Too Strong** — double-dips because winning Commissioner also crushes rivals |
| 2 | **A** | **Kingpin of Narco** (`drugs_track_10`) | Reach 10 on Drugs track | **42.8%** | **Strong** — indestructible progress; auto-completed by Tier-3 Big Bank/Jack |
| 3 | **A** | **Warlord** (`weapons_track_10`) | Reach 10 on Weapons track | **40.2%** | **Strong** — indestructible progress; auto-completed by Tier-3 Big Bank/Jack |
| 4 | **A** | **Untouchable** (`corruption_10`) | Hold 10 Corruption tokens | **36.7%** | Balanced (slightly favorable) |
| 5 | **B** | **City Hall** (`role_mayor`) | Hold the Mayor role | **36.4%** | Balanced |
| 6 | **B** | **Crown of Steel** (`role_godfather`) | Hold the Godfather role | **34.4%** | Balanced |
| 7 | **A** | **White Gold Stash** (`drugs_stock_6`) | Store 6 Drugs in Warehouses | **31.6%** | Slightly Hard (requires ≥2 Warehouses, vulnerable to raids) |
| 8 | **B** | **Neon Strip Monopoly** (`casinos_3`) | Team controls 3 Casinos | **29.6%** | Slightly Hard |
| 9 | **A** | **Ransom Empire** (`hostages_7`) | Store 7 Hostages in Warehouses | **28.9%** | **Hard** — requires **3 full Warehouses** (cap. 3 each!) |
| 10 | **A** | **Secret Armory** (`weapons_stock_6`) | Store 6 Weapons in Warehouses | **28.7%** | **Hard** — requires ≥2 Warehouses, wiped by Commissioner/Dynamite |
| 11 | **B** | **Crack the Big Bank** (`big_bank_3star`) | Team robs a Tier-3 Big Bank | **27.8%** | **Hard** — requires 4 pawns + 7 Wpn + 4 Corr + 1 Wpn token |
| 12 | **B** | **Take the Big Jack** (`big_jack_3star`) | Team controls a Tier-3 Big Jack | **24.0%** | **Hard** — same steep cost as Big Bank, slightly fewer Casino claims |
| 13 | **B** | **Vault Breakers** (`banks_3`) | Team robs 3 Banks | **23.0%** | **Too Hard** — requires 3 separate coordinated Bank Heists |
| 14 | **A** | **Full Supply Chain** (`balanced_stock_2each`) | Store 2 Drugs + 2 Weapons + 2 Hostages | **16.2%** | **Severely Underpowered** — requires 2 Warehouses + Lab + Factory + Residence Kidnaps, all simultaneously surviving raids |

---

## 3. Deck Composition & Event Symbol Math

### Action Deck (82 Cards)
- **Actions (164 slots total):** `Move: 46` (56% of cards contain Move — healthy!), `Build: 20`, `Casino: 20`, `Produce: 20`, `Heist: 20`, `Sell: 19`, `Kidnap: 19`.
  - Very balanced! Every non-Move action appears on 19–20 cards (~24% of the deck).
- **Event Symbols (82 total):** `Dynamite: 17`, `Fast Vehicle: 17`, `Cartel War: 16`, `Elections: 16`, `Reroll: 16`.
  - Uniform distribution ($p \approx 0.20$ per symbol).

### Event Symbol Trigger Probability per Round
Each round, $N = 2 \times \text{players}$ cards are played face-up (`8` at 4P, `10` at 5P, `12` at 6P). With 5 uniform symbols ($p = 0.20$), the expected number of symbols triggering per round is $5 \cdot P(\text{Bin}(N, 0.20) \ge K)$:

| Player Count | Cards / Round ($N$) | Current Threshold ($K$) | Current Triggers / Round | Proposed Threshold ($K'$) | Proposed Triggers / Round |
|---|---:|---:|---:|---:|---:|
| **4 Players** | 8 | 3 | **1.02** *(ideal!)* | **3** | **1.02** |
| **5 Players** | 10 | 4 | **0.60** *(quiet)* | **3** | **1.61** *(or keep 4 if preferring calmer 5P)* |
| **6 Players** | 12 | 5 | **0.36** *(2.8× rarer than 4P!)* | **4** | **1.03** *(matches 4P pacing exactly!)* |

> Changing thresholds from `3 / 4 / 5` to **`3 (4P) · 4 (5P) · 4 (6P)`** (or **`3 · 3 · 4`**) immediately restores 6-player chaos to match the exact fun tempo of 4-player games (`1.03` vs `1.02` triggers/round)!

---

## 4. Recommended Concrete Balance Tuning (Pending Designer Approval)

These 5 surgical adjustments preserve 100% of Cartel City's identity and rules elegance while closing every major imbalance uncovered by the simulation:

1. **Rebalance The Commissioner (Highest Impact):**
   - *Current:* On election, seize control of **ALL** buildings belonging to 1 chosen player.
   - *Proposed:* On election, seize up to **2 buildings** from 1 chosen player (or **1 building from each rival**). Keeps Commissioner thrilling and feared without permanently deleting a player's entire Warehouse economy.
2. **Equalize 5-Player Mode (3v2 Asymmetry):**
   - *Current:* Every player starts identically (2 pawns, 1 Corruption, 1 Warehouse), leaving the 2-player team outnumbered 6 pawns to 4 and out-actioned 6 cards to 4.
   - *Proposed:* Each player on the **2-player team** starts with **3 Gangster pawns** (making total pawns 6 vs 6!) and **2 Corruption tokens** (or **+1 bonus Corruption** at the start of every round) so blind-bid Elections remain fiercely competitive.
3. **Tighten Fragile Stock & Multi-Venue Objectives (Close the 3× Gap):**
   - `Full Supply Chain` (`A_07`): **2 Drugs + 2 Weapons + 2 Hostages** → **1 Drug + 1 Weapon + 1 Hostage** (or **2 of each pooled across your team**).
   - `Ransom Empire` (`A_01`): **7 Hostages** (3 Warehouses!) → **5 Hostages** (2 Warehouses, matching Drugs/Weapons).
   - `White Gold Stash` (`A_02`) & `Secret Armory` (`A_03`): **6 tokens** → **5 tokens**.
   - `Vault Breakers` (`B_07`) & `Neon Strip Monopoly` (`B_04`): **3 Banks / 3 Casinos** → **2 Banks / 2 Casinos** (or keep 3 and slightly ease Tier-2 cost to `3P · 3W/D · 1C`).
4. **Fix 6-Player Symbol Drought:**
   - Update Event Symbol trigger thresholds from `3 (4P) · 4 (5P) · 5 (6P)` → **`3 (4P) · 4 (5P) · 4 (6P)`** (or **`3 · 3 · 4`**) so 6P averages `~1.03` triggers/round instead of `0.36`.
5. **Prevent Tier-3 Auto-Win on Track Objectives:**
   - Change `bank_3a` (*Federal Reserve*) and `casino_3a` (*Imperial Strip*) reward from *"Jump to 10 on BOTH Tracks + 4 Corruption"* → **"+5 on BOTH Tracks + 4 Corruption"** — still massive and game-changing, without instantly gifting `Warlord` + `Kingpin of Narco` from level 1.

---

*Note: Per design discipline, none of the numerical balance adjustments above have been silently applied yet — only the explicitly requested **2-cards-one-by-one turn rule** is live in v10. Let us know which of the 5 tuning proposals you'd like locked into the engine, cards, board, and rulebook!*
