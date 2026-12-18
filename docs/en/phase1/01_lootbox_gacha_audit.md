# Once Human Loot Box / Gacha Probability and Weight Audit (Static Analysis Report)

> [!IMPORTANT]
> **Methodology and Scope:** This analysis was conducted **entirely offline (statically)** using files from a local Steam installation (`ONCE_HUMAN.exe`, `script.npk`, and `Documents/script.npk` inside the `Steam/steamapps/common/Once Human/` directory). No interference of any kind was performed on the running game process, memory, or anti-cheat protections.
>
> In NetEase's NeoX architecture, the `game_common\data\*` and `game_common\lottery\*` / `game_common\wish\*` modules constitute the shared server-client data and computation layer. Live draws are executed server-side; this report provides a direct, verbatim comparison between the official `game_common` tables embedded in the client, Python 3.11 bytecode logic, and in-game probability disclosure texts.

---

## Executive Summary: "Getting the Exact Same Drops Across 20 Accounts" Is Not a Coincidence

The official data tables (`bindict`) and shared draw algorithms (`ReturnLotteryHelper.pyc`, `LotteryHelper.pyc`, `WishHelper.pyc`) we audited show that across four distinct crate/draw systems, **reward probabilities are deliberately suppressed or reduced entirely to zero (0.000%) during early draws**:

| System | In-Game Disclosure (`activity_pop_window_desc`) | Actual Table / Code Behavior (`game_common`) | Early-Draw Impact |
| :--- | :--- | :--- | :--- |
| **Combo Crate (Surprise Blind Box — Pool 19: Stellar Rush)** | `Neon Turbo (0.87%)`, first purchase discounted; **no** lockout warning | `base_weight=5`, `weight_rule_1=1600115` → draws 1–20 apply `weight_change = -5` (`max(5-5, 0) = 0`) | **0.000% on draws 1–20** (mathematically impossible) |
| **Combo Crate (Pools 11, 12, 13, 15, 17, 18)** | Grand prizes `0.91% – 2.26%`, first purchase discounted; **no** lockout warning | `base_weight=5`, `weight_rule_1=1600111/112/113` → draws 1–3 apply `weight_change = -5` | **0.000% on draws 1–3** (impossible to pull on initial discounted draws) |
| **Lightforge Loot Crate (26+ paid crates)** | `Lightforge Gem: 7.00%`, first 10 draws half price; **no** dynamic penalty warning | `base_weight=3720/100000` (`3.72%`), `weight_rule=320001..320003` → draws 1–5 apply `-3617 .. -1627` penalty | **0.107% on draw 1** (**65× lower** than the disclosed `7.00%`); cumulative probability across the first 10 half-price draws is only **`24.65%`** instead of `51.6%` |
| **No-Return Step-Up Blind Box (Pools 1–16)** | Escalating-price (`20 → 1,680`) non-repeating blind box | Grand prize weight `0.28%–0.85%`, 2 cheap filler items `56.6%–68.4%` | Probability of pulling the grand prize on the **very last box** is **`78.0% – 80.2%`** (`90.5% – 93.1%` in the final 2 boxes) |
| **Wish Machine (20-Hole Whack-a-Mole Board)** | 20-hole board graphic (visual perception of uniform `1/20 = 5%`) | `wish_probability_data.pyc` + `WishHelper.rand_prize_grade_type` weighted tiers | First-draw gold blueprint chance is **`0.50%`** instead of `5.0%` (**`0.71%`** instead of `20%` in 4-gold pools) |

---

## 1. Most Critical Finding: **0.000%** Hard Lockout on Draws 1–3 and Draws 1–20 in Combo Crates

### 1.1. Source Bytecode (`game_common\lottery\ReturnLotteryHelper.pyc`)
The actual weight calculation function decompiled from `ReturnLotteryHelper.pyc`:

```python
def get_weight_group_change(rule_id, n):
    if rule_id <= 0:
        return 0
    data = DataMgr.common_data('lucky_draw_weight_group')
    group_ids = data.get('id_to_group_ids', {}).get('id_to_group_ids', {}).get(rule_id, ())
    for group_id in group_ids:
        row = data.get(rule_id * 1000 + group_id, {})
        draw_range = row.get('draw_range', ())
        if len(draw_range) >= 2 and draw_range[0] <= n <= draw_range[1]:
            return row.get('weight_change', 0)
    return 0

def calc_dynamic_weight(reward_key, guarantee_dict, disabled_marks):
    cfg = get_reward_data(reward_key)
    weight = cfg.get('weight', 1)
    pity_marks = cfg.get('pity_mark', ())
    if not pity_marks or (disabled_marks and pity_marks[0] in disabled_marks):
        return max(weight, 0)
    n = guarantee_dict.get(pity_marks[0], 0) + 1
    weight += get_weight_group_change(cfg.get('weight_rule_1', 0), n)
    weight += get_weight_list_change(cfg.get('weight_rule_2', 0), n)
    return max(weight, 0)
```

### 1.2. Table Evidence (`return_gift_box_pool_data.pyc` + `lucky_draw_weight_group.pyc`)
Across all 7 paid Combo Crate pools, the grand prize has a base weight of `5`, while the `lucky_draw_weight_group` table applies **`weight_change = -5`** on early draws, producing `max(5 + (-5), 0) = 0`:

| Pool ID | Crate Name (EN) | Grand Prize | In-Game Disclosure (`activity_pop_window_desc`) | Base Weight | Rule ID | **0.000% Locked Draws** | Cumulative Draws 1–10 | Cumulative Draws 1–20 |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **19** | **Combo Crate: Stellar Rush** | **Neon Turbo** (`31031022`) | **0.87%** | `5 / 1805` (`0.28%`) | `1600115` | **Draws 1 – 20 (20 draws!)** | **0.00%** | **0.00%** |
| **11** | Combo Crate: Mirror Knight | Prism Mirror Set (`37540324`) | **1.41%** | `5 / 1785` (`0.28%`) | `1600111` | **Draws 1 – 3** | 2.33% | 5.56% |
| **12** | Combo Crate: Veil of Moon | Veil of Moon (`84600085`) | **2.26%** | `5 / 1785` (`0.28%`) | `1600111` | **Draws 1 – 3** | 2.33% | 5.56% |
| **13** | Combo Crate: Bonebound | Bonebound Set (`37540353`) | **1.90%** | `5 / 1985` (`0.25%`) | `1600112` | **Draws 1 – 3** | 2.10% | 5.01% |
| **15** | Combo Crate: Midnight Weave | Midnight Weave Set (`37540269`) | **0.91%** | `5 / 1790` (`0.28%`) | `1600113` | **Draws 1 – 3** | 2.32% | 5.54% |
| **17** | Combo Crate: Poem of Binding | Poem of Binding Set (`37540370`) | **1.70%** | `5 / 1785` (`0.28%`) | `1600111` | **Draws 1 – 3** | 2.33% | 5.56% |
| **18** | Combo Crate: Midnight Fairytale | Midnight Fairytale Set (`37540372`) | **1.31%** | `5 / 1785` (`0.28%`) | `1600111` | **Draws 1 – 3** | 2.33% | 5.56% |

> [!WARNING]
> **In-Game Disclosure Text (`ID 920019` — Stellar Rush, Verbatim English):**
> - *"Your first purchase of Crate Draw Tickets comes with a discount."*
> - *"Each opening grants 1 random reward, including Crate Cosmetics and Crate Fragments."*
> - *"The current Crate includes: **Neon Turbo (0.87%)**, Midnight Drift Set (1.86%)..."*
>
> The disclosure text contains **no statement whatsoever** that **`Neon Turbo` has a 0.000% drop probability across the first 20 draws**, nor that the secondary reward `Midnight Drift Set` (`1600116`) incurs a `-5` weight penalty across the first 10 draws. Furthermore, although Pools 11, 12, and 18 share identical base weights (`5/1785`), the exact same rule (`1600111`), and the exact same 80-draw pity threshold, the UI advertises mutually inconsistent percentages of `1.41%`, `2.26%`, and `1.31%`, respectively.

---

## 2. Lightforge Loot Crates: Up to 65× Hidden Suppression on the First 5 Draws (`weight_rule = 320001..320003`)

Across **26 distinct Lightforge Loot Crate** events (e.g., `Forsaken Wings` [Act 60], `Party Boing!` [Act 59], `Lightforge Legacy` [Act 53], as well as Acts 16, 17, 29, 31, 34, 36, 38–42, 44–49, 51–55, and 57–60):

- In-game probability disclosure (`ID 900060`, `900059`, `900053`):
  - **"1) Lightforge Gem: 7.00%"**
  - **"The first 10 Lightforge Ingot purchases will be at half price."**
  - *"A Lightforge Gem is guaranteed every 20 crate openings."*
- However, inside `lottery_new_pool_data.pyc`, `Lightforge Gem` (`item_id = 20004`) is defined with a base weight of `3720 / 100000` (`3.72%`), on top of which `rule_id = 320003` from `lucky_draw_weight.pyc` is applied:

| Draw Number (`n`) | `weight_list` Delta | Effective Weight | **Actual Single-Draw Probability** | Discrepancy vs. Disclosed (`7.00%`) | Cumulative Drop Probability | If Fixed `7.00%` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **-3,617** | 103 | **0.107%** | **65.4× lower** | 0.11% | 7.00% |
| **2** | **-3,412** | 308 | **0.319%** | **21.9× lower** | 0.43% | 13.51% |
| **3** | **-2,685** | 1,035 | **1.064%** | **6.6× lower** | 1.48% | 19.56% |
| **4** | **-2,159** | 1,561 | **1.595%** | **4.4× lower** | 3.06% | 25.20% |
| **5** | **-1,627** | 2,093 | **2.128%** | **3.3× lower** | **5.12%** | **30.43%** |
| 6–8 | +247 | 3,967 | 3.957% | 1.8× lower | 15.94% (draw 8) | 44.04% |
| 9–10 | +1,689 | 5,409 | 5.319% | 1.3× lower | **24.65%** (draw 10) | **51.60%** |
| 12–15 | +6,475 | 10,195 | 9.575% | +1.4× | 52.30% (draw 15) | 66.33% |
| 16–18 | +10,370 | 14,090 | 12.766% | +1.8× | 68.34% (draw 18) | 72.93% |
| 19 | +13,129 | 16,849 | 14.894% | +2.1× | 73.05% | 74.82% |
| 20 | +96,280 (Pity) | Guaranteed | 100.000% | Hard Pity | 100.00% | 100.00% |

### Mathematical Conclusion
- The **long-run expected average** over the 20-draw cycle is engineered to hit $E[N] = 14.386$ draws → $1 / E[N] = 6.95\% \approx 7.00\%$.
- However, across the **first 10 half-price draws**, the probability that a player receives zero Lightforge Gems is **`75.35%`** (under a flat `7.00%` rate, this would be `48.4%`). This curve renders the discounted first 10 draws nearly barren, pushing players into the full-price draws 11–20.
- **Hidden Intra-Tier Weight Disparity:** For example, in `Party Boing!` (Act 59), the UI states *"Gold Ultra Item: 0.04% — Includes: Gurgle Express, Void Wings Skin: Wildlands Cutie"*; in reality, `Gurgle Express` is **`0.008%`** (`8/100,000`, 1 in 12,500), while the other reward is `0.030%` (a 3.75× disparity). Conversely, the cheapest 5–7 filler items (stickers/charms) account for **`83.7% – 92.0%`** of the pool (**`86.9%`** on draw 1 due to Gem suppression).

---

## 3. No-Return Step-Up Blind Boxes (`no_return_lottery_*`): 4 Out of 5 Players Receive the Grand Prize on the Very Last Box

Exact dynamic programming (exact DP) calculation for non-repeating escalating-price boxes (`no_return_lottery_pool_data.pyc` + `no_return_lottery_box_data.pyc`):

| Box ID | Box Name | Price Steps (Crystgin) | Total | Grand Prize on Draw 1 | **Probability of Dropping on Final Draw** | **Probability in Final 2 Draws** | Expected Cost |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | Newbie Blind Box (`Purple Lightning`) | `[0, 0, 20, 60, 120, 320]` | 520 | 0.85% | **77.98%** (draw 6) | **92.26%** | 437 (84.1%) |
| **2** | YaoGuang / Moon (`84600069`) | `[20, 60, 120, 240, 360, 480, 780, 1680]` | 3,740 | 0.45% | **79.96%** (draw 8) | **90.95%** | 3,291 (88.0%) |
| **5** | Flying Tour (`86000118`) | `[20, 60, 100, 160, 300, 480, 680, 1680]` | 3,480 | 0.45% | **79.33%** (draw 8) | **90.52%** | 3,029 (87.0%) |
| **16** | Nailoong (`Spirited Nailoong`) | `[20, 60, 100, 160, 320, 480, 980, 1560]` | 3,680 | 0.28% | **80.17%** (draw 8) | **93.08%** | 3,277 (89.1%) |

- In the **Newbie Blind Box**, on the "2 free draws" granted to players, 2 cheap filler items alone hold **`68.38%`** (`34.19% + 34.19%`) of the total weight; **`97.96%`** of new accounts fail to see the grand prize in their 2 free draws and repeatedly receive the exact same 2–4 filler items.

---

## 4. Wish Machine (`wish_probability_data.pyc` + `WishHelper.rand_prize_grade_type`): The 20 Holes Are Not Equal

The in-game UI presents a 20-hole whack-a-mole board; however, `WishHelper.rand_prize_grade_type` reads **heavily skewed, draw-order-dependent weights** from `wish_probability_data.pyc` on every draw (50,000-trial full code simulation):

| Wish Pool (`lib`) | Gold Rewards | Fair Board (Draw 1) | **Actual Draw 1** | First 5 Draws (Fair: 25% / 68%) | First 10 Draws (Fair: 50%) | Mean Draw (Fair: 10.5) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **201** | 1 / 20 | 5.0% | **0.50%** (10× lower) | **5.35%** | **20.50%** | **14.13 / 20** |
| **101** | 1 / 20 | 5.0% | **0.62%** (8× lower) | **5.93%** | **27.51%** | **13.28 / 20** |
| **102 / 202** | 4 / 20 | 20.0% | **0.71%** (28× lower) | **12.78%** | **61.95%** | **9.33 / 20** |

---

## 5. Additional Technical Findings

1. **Classic Lottery (`lottery_data.pyc` / `lottery_group_data.pyc` / `LotteryHelper.pyc`):**
   - The `get_first_N_must_show` function awards items from the `free_must_items` field (`(121, 127)` and `(102, 103, 104)`) in a **100% fixed sequence on early draws**.
   - `lottery_group_data[1_5]` (`5级特质`) carries a `back_num = (3, 3)` rule: until 3 draws have elapsed since the last drop (`lgap_num < 3`), the entire probability of the high tier is redirected directly to a lower tier (`group 3`) (**0% lockout**).
2. **Regional Disparity (`lucky_draw_logic_data.pyc`):**
   - While the `cn_pc` (China client) configuration defines `draw_count: 10`, the `eu_pc`, `jp_pc`, `kr_pc`, `sea_pc`, and `sa_pc` (Global) builds define `draw_count: 5`.
3. **Verification Scripts (Reproducible Evidence):**
   - `bindict` decoder (verified via Ghidra against functions `0x1404ccf4c` / `0x1404ccbc4` in `ONCE_HUMAN.exe`): `bindict_decoder.py`
   - Bytecode disassembler (using NetEase's custom Python 3.11 opcode map from `opcode.pyc`): `dis_lottery.py`
   - Complete mathematical verification & DP solver: `audit_part4_math.py`
   - English in-game disclosure extraction & Wish simulation: `audit_en_exact.py` & `audit_part6_en_and_wish.py`

---

## 6. Important Legal / Scientific Note
- These findings are derived from **official `game_common` data tables and shared code distributed directly inside the client installation**.
- To substantiate before consumer protection authorities or the public with **conclusive empirical proof** that these exact tables execute on live servers, the logical next step is to validate community draw history data via **Binomial / Chi-Square hypothesis testing**, specifically checking:
  1. Whether `Neon Turbo` ever drops within the first 20 draws of **Combo Crate: Stellar Rush (Pool 19)**, and
  2. Whether the `Lightforge Gem` drop rate on draws 1–5 of **Lightforge Loot Crates** hovers around `~1.0%` instead of the disclosed `7.00%` (for instance, even with a sample of just 200 draws across Lightforge draws 1–5, the `7.00%` claim is rejected at `p < 0.0001`).
