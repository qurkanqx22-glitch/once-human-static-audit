# ONCE HUMAN — PROBABILITY, CRAFTING, MOD, DEVIATION, AND MULTI-ASSET EV MODELS (TEST 5 & VECTOR I)

> [!WARNING]
> **ERRATA / CORRECTION NOTE (TRANSPARENCY RECORD):** This document is the original historical snapshot of the Phase 3 investigation. During an independent re-audit prior to publication, **corrections / clarifications were made across 10 items** (e.g., `SkinTimeBox` expected cost `21.23 → 17.47` boxes, true CAT1 inflated bundles `19 → 3` unique bundles + `7` completion traps in Phase 4, Market Center `13% → 12%` sales fee + `1%` refundable deposit, MECE breakdown of the `794` rules, `impPrivacy` iOS scope, and the `11,832 / 100,972` coverage ratio).
> For the current, finalized, and corrected metrics, first consult the **[Phase 3 Corrections Report](../phase3_corrections/corrections_report.md)** and the **[Phase 4 (Stage 1) Report](../phase4/04_phase4_stage1_report.md)**. The original report is archived without deletion in the interest of research transparency.

## 1. TEST 5 — Paid Lucky Bags Multi-Asset Expected Value (EV) Models (§17)

Reward classes are strictly separated: **Permanent Crystgin (`1004`)**, **Time-Limited T-Crystgin (`1005`)**, **Lightforge Ingot (`20001`)**, **Lightforge Relic (`20002`)**, **Spend-Gated Coupons**, and **Rental vs. Permanent Cosmetics**. No fabricated monetary values were assigned to unpriced cosmetics.

### Analytical Pity Formula
Given pity threshold $N = 20$ and single-draw base rare probability $p$, the expected number of draws to obtain one rare reward is:

$$E[T] = \sum_{k=0}^{N-1} (1 - p)^k = \frac{1 - (1 - p)^N}{p}$$

Thus, the long-run pity-adjusted rare reward rate is $p_{\text{eff}} = 1 / E[T]$.

| Product | Price | Pity ($N$) | Permanent Crystgin EV | Time-Limited T-Crystgin EV | Ingot EV (pity-adj) | Total Liquid (@160 / @80) | Relic EV | Spend-Gated Coupon % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `37570071` Black Friday Special Pack | 100 | 20 | `9.70` | `0.00` | `0.06585` | **`20.23`** / `14.97` | `0.00` | `27.0%` (300–500 extra spend) |
| `37570177` Lightforge Lucky Bag | 100 | 20 | `4.89` | `0.00` | `0.06026` | **`14.53`** / `9.71` | `0.42` | `14.0%` (300–500 extra spend) |
| `37570258` Limited-time Return Lucky Bag | 100 | 20 | `0.00` | `8.12` | `0.06988` | **`19.30`** (permanent `11.18`) / `13.71` | `0.32` | `27.0%` (300–500 extra spend) |
| `37570343` Surprise Lucky Gift Box *(corrected)* | Special | 0 | `0.00` | `0.00` | `0.00400` | **`0.64`** / `0.32` | `0.00` | Cosmetic/Fragment pool |

- **`37520001` SkinTimeBox Distribution Model:** `2.0%` permanent outfit, `98.0%` rental (`1/3/7` days). Expected rental duration per box is **`2.12` days**. Without rolling the `2%` permanent drop, the expected number of boxes needed to reach the 45-day permanent conversion threshold is $45 / 2.12 \approx 21.23$ boxes.

## 2. Vector I — 34x–69x Negative Weight Skew in Deviation Trait Pools (§20)

By joining `game_common/data/deviation_quality_drop_data.pyc` and `deviation_quality_data.pyc`, the complete probability distribution of each trait pool was computed:

| Pool | Total / Active / 0-Weight | Total Weight | Dominant Group (Negative/Basic) | Rarest Group (Positive/Top) | Weight Skew Ratio |
|---|---:|---:|---|---|---:|
| **Pool 1** (Gathering/Territory) | `28 / 28 / 0` | `291` | **4 negative** (`Clumsy`, `Lazy`, `No Such Thing As a Small Cup`, `Smooth Sheep Rustler`): weight `42` -> **`57.732%`** | **15 positive** (`Little Helper`, `Mineral Talent`, `Stardust Empowerment`, etc.): weight `1` -> **`0.344%`/each** (`5.154%` total) | **42 : 1** |
| **Pool 2** (Crafting) | `25 / 25 / 0` | `261` | **4 negative** (`Baffling Behavior`, `Holding the team back`, `Lazy Bones`, `Slacking Off`): weight `38` -> **`58.238%`** | **17 positive** (`Voluntary Overtime`, `Stardust Affinity`, `Hydrophilic`, etc.): weight `1` -> **`0.383%`/each** (`6.513%` total) | **38 : 1** |
| **Pool 3** (Combat) | `19 / 19 / 0` | `227` | **2 negative** (`Sedantary`, `Stay Indoors`): weight `69` -> **`60.793%`** | **5 top combat** (`Crack Shot`, `Psychic Kid`, `Heavy and solid`, etc.): weight `1` -> **`0.441%`/each** (`2.203%` total) | **69 : 1** |
| **Pool 4** (General/Growth) | `41 / 30 / 11` | `360` | **10 basic** (`Growing Pains 1–5`, `Cheer Up 1–5`): weight `34` -> **`94.444%`** | **20 rare**: weight `1` (`0.278%`/each, `5.556%` total); **11 special shiny**: weight **`0` (`0.000%`)** | **34 : 1** (and **∞** 0-weight) |
| **Pool 11** (Cosmetic/Furniture) | `177 / 177 / 0` | `1,725` | 172 standard (`Impressionism`, etc.): weight `10` -> `99.708%` | 5 rare: weight `1` (`0.290%` total) | **10 : 1** |

- **Deviation Fusion Catalyst Multipliers (`deviation_fusion_catalyst_coe_data.pyc`):** Depending on the tiers of the two Deviations, the coefficient scales as `('A','B') = 0.35`, `('A','A') = 0.50`, `('B','S') = 0.60`, `('A','S') = 0.75`, `('S','S') = 1.00`; additive coefficients (`deviation_fusion_additive_coe_data.pyc`) rise from `2` to `15` across tiers 2→10.

## 3. Mod Conversion Disclosed vs. Actual Probability Model (`mod_level_lib_data.pyc`)

All 32 pools inside `mod_level_lib_data.pyc` were scanned, and the 8 tiers carrying user-facing percentage disclosures (`5201..5208`) were compared against exact analytical probabilities:

| Pool ID | Disclosed Text | Disclosed % | Actual Lv-4 (Epic) % | Delta | Highest Combination Probability | Total Weight | Assessment |
|---:|---|---:|---:|---:|---:|---:|---|
| `5201` | 20% chance of Epic attribute | `20.0%` | **`19.86%`** | `-0.14%` | `1.37%` (sum `12`) | `146.0` | Consistent / Player-Favorable |
| `5202` | 30% chance of Epic attribute | `30.0%` | **`30.25%`** | `+0.25%` | `1.235%` (sum `12`) | `162.0` | Consistent / Player-Favorable |
| `5203` | 40% chance of Epic attribute | `40.0%` | **`48.03%`** | `+8.03%` | `1.575%` (sum `12`) | `127.0` | Consistent / Player-Favorable |
| `5204` | 100% chance of Epic attribute | `100.0%` | **`100.0%`** | `+0.00%` | `1.538%` (sum `12`) | `65.0` | Consistent / Player-Favorable |
| `5205` | 100% chance of Epic attribute | `100.0%` | **`100.0%`** | `+0.00%` | `2.857%` (sum `12`) | `35.0` | Consistent / Player-Favorable |
| `5206` | 100% chance of Epic attribute | `100.0%` | **`100.0%`** | `+0.00%` | `9.091%` (sum `12`) | `22.0` | Consistent / Player-Favorable |
| `5207` | 100% chance of Epic attribute | `100.0%` | **`100.0%`** | `+0.00%` | `23.077%` (sum `12`) | `13.0` | Consistent / Player-Favorable |
| `5208` | 100% chance of Epic attribute | `100.0%` | **`100.0%`** | `+0.00%` | `100.0%` (sum `12`) | `4.0` | Consistent / Player-Favorable |

> [!TIP]
> **Neutral Finding:** The disclosed "Epic (Lv 4) sub-attribute" percentages in Mod Conversion are accurate and favor the player in pool `5203` (`40%` disclosed vs. `48.03%` actual). What remains undisclosed to players, however, is the internal distribution skew: in `5203`, the top combination `[4,3,3,2]` has a probability of only **`0.787%`** (`1/127`), whereas the lowest combinations `[3,2,2,1]` and `[3,3,1,1]` hold a combined **`31.50%`** (`40/127`, **40x more likely**).

## 4. Calibration, Crafting, Mod Upgrade, and Reroll Cost Models
- **Weapon & Armor Crafting Failure:** `forge_data.pyc` (`17,951` recipes) contains no crafting failure probability (`fail_rate`) field; crafting is deterministic, though equipment quality enhancement unlocks progressively through `equip_make_strengthen_rule.pyc` by spending additional **Stardust Source (`30350001`)** (`0 / 30 / 75 / 150`).
- **Weapon Calibration Affix Options (`gun_calibration_affix_option_data.pyc`):** Type 1 (`E0100=0.06, E0200=0.12, E0300=0.11`), Type 2 (+`E4300=0.08`).
- **Stepped Mod Reroll Cost (`mod_entry_reroll_consume_data.pyc`):** For Q5 Mods, attempts `k = 1..7` follow $C(k) = 15(k + 1)$ (`30, 45, 60, 75, 90, 105, 120` Sand of Creation; total `525`). For Q4: `20..80`, Q3: `12..48`, Q2: `6..24`, Q1: `2..8`.
- **Sun/Lunar Sub-Attribute Limit (`mod_sys_const_data.pyc`):** `mod_sun_entry_reroll_limit = 1`, `mod_sun_entry_reroll_start_season = 3`.
- **Store Bundle Component Value Comparison (Vector R):** Out of `130` fully matched bundles, the list price equals the component sum in `108` bundles, while in **`19` bundles** the list price is **+12.5% to +34.2%** (`112.5%`–`134.2%`) above the component sum (`Collection: Ebon Threnody` `5,340` vs. `3,980` Crystgin = **`134.2%`** -> displayed `31.1%` discount is actually `7.5%`).
