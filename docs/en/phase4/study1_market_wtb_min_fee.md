# Study 1: Economic Analysis of the Market Center and WTB Minimum Commission System Across 2,241 Trade Records

**Date:** 2026-12-08 16:13:21  
**Scope:** Offline static analysis (`vending_item_category_data.pyc`, `marketplace_category_data.pyc`, `marketplace_param_data.pyc`, `marketplace_wtb_param_data.pyc`, `item_data.pyc` [live `114083c7`], `MarketplaceHelper.pyc`, `MarketplaceWTBHelper.pyc`, `UIOnlineTradeData.pyc`, `UIOnlineTradeSellItemDetail.pyc`, `PanelOnlineTradeSellPop.pyc`)  
**Evidence Level:** **`E1_PROVEN_STATIC`** for formulas, item counts, price floors, and UI discrepancies; **`E2_MODEL_CONDITIONED`** for market price regimes (live player transaction prices are server-side).

---

## 1. Executive Summary and Critical Corrections

1. **How Many of the 2,241 Records Are Actually Active Market Center Items? (`E1_PROVEN_STATIC`):**
   - Out of **`2,241`** raw keys in `game_common/data/vending_item_category_data.pyc`, **`1`** is not an item but index metadata (`'extra_info'`).
   - Of the remaining **`2,240`** item records, **`182`** are rejected via `ignore = 1` by both `MarketplaceHelper.check_valid_item_no` and `MarketplaceWTBHelper.check_valid_item_no`.
   - **`168`** items (`74` Deviation [cat. 9] + `94` Combat [cat. 13]) are exclusively for personal Vending Machines; because they fall outside `marketplace_category_data.pyc` (11 categories), they cannot be listed on Market Center.
   - The true **active Market Center / WTB tradable item pool is `1,890` items** (`1,321` stackable [`stack_num > 1`, `69.89%`] + `569` single-unit [`stack_num == 1`, `30.11%`]). Among active stackable items, **`566`** have a stack cap of `1,000`, **`712`** have a stack cap of `100`, and **`4`** have a stack cap `>1,000`.

2. **Exact Conditions Where the `1 EL` Minimum Deduction Applies (`E1_PROVEN_STATIC`):**
   - **Sales Commission (`calculate_profit`):** Both Market Center (`MarketplaceHelper.pyc:L378`) and WTB (`MarketplaceWTBHelper.pyc:L398`) apply the sales commission **PER UNIT via a `for _ in range(num)` loop rather than per transaction**.
   - **2 EL Price Floor Safeguard:** `MarketplaceHelper.get_lowest_price` (L404) and `UIOnlineTradeData.try_trade_item_sell` (L851) enforce **`lowest_sell_price[2004] = 2 EL`** for Energy Link (`2004`) across **all 11/11 active categories**. Consequently, **`p = 1 EL`**—which would create a theoretical `100%` tax—**is blocked**. The maximum practically achievable effective tax rate is **`50.00%` at `p = 2 EL`**.
   - **Two-Sided Asymmetry (Penalty Band vs. Truncation Advantage):**
     - **Penalty Band (`p ∈ {2, 3, 4, 5, 6, 7, 8}` — only 7 integer unit prices):** Because `int(p * 1200 / 10000) == 0`, `min = 1 EL` activates and the effective rate lands between `50.00%` and `12.50%`.
     - **Player-Favorable `int()` Truncation Band (`p >= 9` and `p % 25 != 0`):** Due to integer truncation, the effective fee drops **BELOW `12.00%`**; at **`p = 16 EL`**, `int(1.92) = 1 EL` → **`6.25%`** effective rate (nearly half the nominal `12%`!).
     - **Exact `12.00%` Points:** Exclusively exact multiples `p = 25k` (`25, 50, 75, 100, ...`).
   - **Deposit (`calc_deposit`, L366) and WTB Cancellation Penalty (`calc_token_off_deducted`, L423):** These are computed **PER TRANSACTION** (`clamp(int(Q * p * 100 / 10000), 1, 999999)`). The `1 EL` floor activates only when the **total transaction value is `Q × p ≤ 99 EL`**. Market Center deposits are **refunded** upon sale or after 48 hours (`mail 100209`) and forfeited only upon manual cancellation. On WTB, the upfront deposit is `0%`; `1%` (`min 1 EL`) is deducted only upon manual cancellation of an unfilled remaining order.

3. **Two-Sided Amplification Effect in Stack Sales (`E1_PROVEN_STATIC`):**
   - On a `Q`-unit stack sale, the per-unit loop magnifies the divergence relative to a per-transaction `12%` rule by a factor of **`Q`**:
     - `p = 2 EL, Q = 1,000` (gross `2,000 EL`): per-transaction `12%` would be `240 EL`, whereas actual deduction is **`1,000 EL` (`+760 EL` excess deduction, `50.00%`)**.
     - `p = 16 EL, Q = 1,000` (gross `16,000 EL`): per-transaction `12%` would be `1,920 EL`, whereas actual deduction is **`1,000 EL` (`-920 EL` LOWER deduction, `6.25%`)**.

4. **New Static Finding — Stack Sale UI Preview vs. Actual Deduction Mismatch (`E1_PROVEN_STATIC`):**
   - When `sell_num_max > 1` (stack sales), `PanelOnlineTradeSellPopBase.refresh_item_info` (L219) makes the `node_item_quantity_2` (`UIOnlineTradeSellNumDetailBase`) panel visible.
   - Instead of calling `MarketplaceHelper.calculate_profit`, `UIOnlineTradeSellNumDetailBase.refresh_total_price` (`ui/online_trade_part/UIOnlineTradeSellItemDetail.pyc:L985`) directly computes **`charge_num = int(total_price * charge_fee_percent / 10000)`** (**no `min = 1 EL`, no per-unit loop**) and hardcodes `fee_coin_type = 2004` for the deposit preview!
   - By contrast, `UIOnlineTradeSellItemDetailBase.refresh_total_price` (L1214), `UIOnlineTradeData.try_trade_item_sell` (L851), and `UIOnlineTradeSellPartBase.refresh_goods_info` (L400) invoke the actual **`MarketplaceHelper.calculate_profit`** function.

---

## 2. Raw Configuration Records and Complete Formulas (`E1_PROVEN_STATIC`)

### 2.1. Raw Table Parameters
- **`game_common/data/marketplace_param_data.pyc`:**
  - `marketcenter_money_type`: `value = '2004'` (Energy Link only on standard servers), `season_script_mark_type1 = (1008,)` → `value1 = '2004;37300104'` (*Heart of the Ocean*, Forbidden Island / RaidZone scenario).
  - `marketcenter_trade_fee_percent_v2`: `value = '2004,1200;1004,800'`, `value1 = '2004,1200;37300104,0'`.
  - `marketcenter_trade_fee_min`: `value = '2004,1;1004,0'`, `value1 = '2004,1;37300104,0'`.
  - `marketcenter_trade_fee_max`: `value = '2004,9999999;1004,9999999'`.
  - `marketcenter_put_on_storage_fee_type`: `'2004'`; `percent`: `value = '2004,100;1004,100'`, `value1 = '2004,100;37300104,100000'` (`10 EL` refundable deposit per unit for `37300104`!); `min`: `'2004,1;1004,0'`; `max`: `'2004,999999;1004,99999'`.
  - `marketcenter_put_on_default_hour = '48'`, `marketcenter_remove_mail = '100209'`, `marketcenter_single_buy_max_num = '99999'`.
- **`game_common/data/marketplace_wtb_param_data.pyc`:**
  - `wtb_trade_fee_percent`: `'2004,1200;1004,800'` (`value1 = '2004,1200;37300104,0'`).
  - `wtb_trade_fee_min`: `'2004,1;1004,0'`; `wtb_put_on_storage_fee_percent`: `'2004,100;1004,100'`; `wtb_put_on_storage_fee_min`: `'2004,1;1004,0'`.
- **IEEE-754 Floating-Point Verification:** Across all integers `p ∈ [2, 9,999,999]`, there are **`0` discrepancies** between `MarketplaceHelper` (`int(p * 1200 / 10000)`) and `MarketplaceWTBHelper` (`int(p * (1200 / 10000))`) — the two engines are completely identical in integer output.

### 2.2. Mathematical Formulas
For unit price `p` (EL), quantity `Q >= 1`, and gross amount `G = Q · p`:

$$
\text{Fee}_{\text{sale}}(Q, p) = \sum_{i=1}^{Q} \min\!\Big(9{,}999{,}999,\ \max\!\big(1,\ \lfloor 0.12 \cdot p \rfloor\big)\Big) = Q \cdot \max\!\big(1,\ \lfloor 0.12 \cdot p \rfloor\big)
$$

$$
\text{Fee}_{\text{deposit / WTB cancel}}(Q, p) = \min\!\Big(999{,}999,\ \max\!\big(1,\ \lfloor 0.01 \cdot Q \cdot p \rfloor\big)\Big)
$$

$$
\Delta_{\text{stack vs per-tx}}(Q, p) = Q \cdot \max\!\big(1,\ \lfloor 0.12 \cdot p \rfloor\big) - \max\!\big(1,\ \lfloor 0.12 \cdot Q \cdot p \rfloor\big)
$$


---

## 3. Category and Stackability Distribution Across the 2,241 Records (`E1_PROVEN_STATIC`)

| Cat. | Name | On Market Center? | Raw Records | `ignore=1` | Active | Stackable (`stack>1`) | Floor Price (EL) | `worth ≤ 8` / `worth > 0` |
|---:|---|---:|---:|---:|---:|---|---:|---:|
| 1 | Tools | Yes | 93 | 15 | 78 | 12 (4 with ≥1000) | 2 | 0 / 39 |
| 2 | Consumable | Yes | 103 | 19 | 84 | 78 (43 with ≥1000) | 2 | 0 / 25 |
| 3 | Food | Yes | 678 | 0 | 678 | 625 (8 with ≥1000) | 2 | 7 / 671 |
| 4 | Ammo | Yes | 56 | 24 | 32 | 32 (26 with ≥1000) | 2 | 0 / 0 |
| 5 | Gatherable | Yes | 13 | 0 | 13 | 13 (13 with ≥1000) | 2 | 0 / 0 |
| 6 | Materials | Yes | 481 | 42 | 439 | 439 (435 with ≥1000) | 2 | 43 / 71 |
| 7 | Formula | Yes | 289 | 0 | 289 | 38 (0 with ≥1000) | 2 | 0 / 251 |
| 8 | Tactical Item | Yes | 95 | 29 | 66 | 47 (5 with ≥1000) | 2 | 4 / 50 |
| 9 | Deviation | No (Vending) | 74 | 0 | 74 | 0 (0 with ≥1000) | — | 0 / 0 |
| 11 | Livestock | Yes | 37 | 0 | 37 | 1 (0 with ≥1000) | 2 | 0 / 37 |
| 12 | Facilities | Yes | 224 | 53 | 171 | 33 (33 with ≥1000) | 2 | 0 / 147 |
| 13 | Combat | No (Vending) | 94 | 0 | 94 | 0 (0 with ≥1000) | — | 0 / 0 |
| 14 | Special | Yes | 3 | 0 | 3 | 3 (3 with ≥1000) | 2 | 0 / 0 |

- **Summary:** `2,241` keys = `1` meta (`extra_info`) + `182` `ignore=1` + `168` Vending-only (`74` Deviation + `94` Combat) + **`1,890` active Market Center/WTB items**.
- NPC reference `worth` distribution across the `1,890` active items: `0` (undefined) = `599`, **`1..8 EL` = `54` (`4.18%` of `worth > 0`)**, **`9..16 EL` = `127` (`9.84%`)**, `17..50 EL` = `712`, `51..200 EL` = `214`, `>200 EL` = `184`.

---

## 4. Unit Price Schedule and Stack Sale Comparison (`Q = 1` vs. `Q = 1,000`)

| Unit Price `p` (EL) | Regime | Unit Commission | Effective % | `Q=1` Deposit | `Q=1000` Gross | `Q=1000` Actual Commission | `Q=1000` Per-Tx 12% | Delta (`Δ`) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `1` | BLOCKED (floor 2) | `1` | `100.00%` | `1` (`100.00%`) | `1,000` | `1,000` | `120` | `+880` |
| `2` | PENALTY_MIN_1EL_GT_12PCT | `1` | `50.00%` | `1` (`50.00%`) | `2,000` | `1,000` | `240` | `+760` |
| `3` | PENALTY_MIN_1EL_GT_12PCT | `1` | `33.33%` | `1` (`33.33%`) | `3,000` | `1,000` | `360` | `+640` |
| `4` | PENALTY_MIN_1EL_GT_12PCT | `1` | `25.00%` | `1` (`25.00%`) | `4,000` | `1,000` | `480` | `+520` |
| `5` | PENALTY_MIN_1EL_GT_12PCT | `1` | `20.00%` | `1` (`20.00%`) | `5,000` | `1,000` | `600` | `+400` |
| `6` | PENALTY_MIN_1EL_GT_12PCT | `1` | `16.67%` | `1` (`16.67%`) | `6,000` | `1,000` | `720` | `+280` |
| `7` | PENALTY_MIN_1EL_GT_12PCT | `1` | `14.29%` | `1` (`14.29%`) | `7,000` | `1,000` | `840` | `+160` |
| `8` | PENALTY_MIN_1EL_GT_12PCT | `1` | `12.50%` | `1` (`12.50%`) | `8,000` | `1,000` | `960` | `+40` |
| `9` | FAVORABLE_INT_TRUNC_LT_12PCT | `1` | `11.11%` | `1` (`11.11%`) | `9,000` | `1,000` | `1,080` | `-80` |
| `10` | FAVORABLE_INT_TRUNC_LT_12PCT | `1` | `10.00%` | `1` (`10.00%`) | `10,000` | `1,000` | `1,200` | `-200` |
| `12` | FAVORABLE_INT_TRUNC_LT_12PCT | `1` | `8.33%` | `1` (`8.33%`) | `12,000` | `1,000` | `1,440` | `-440` |
| `16` | FAVORABLE_INT_TRUNC_LT_12PCT | `1` | `6.25%` | `1` (`6.25%`) | `16,000` | `1,000` | `1,920` | `-920` |
| `17` | FAVORABLE_INT_TRUNC_LT_12PCT | `2` | `11.76%` | `1` (`5.88%`) | `17,000` | `2,000` | `2,040` | `-40` |
| `20` | FAVORABLE_INT_TRUNC_LT_12PCT | `2` | `10.00%` | `1` (`5.00%`) | `20,000` | `2,000` | `2,400` | `-400` |
| `24` | FAVORABLE_INT_TRUNC_LT_12PCT | `2` | `8.33%` | `1` (`4.17%`) | `24,000` | `2,000` | `2,880` | `-880` |
| `25` | EXACT_12PCT | `3` | `12.00%` | `1` (`4.00%`) | `25,000` | `3,000` | `3,000` | `+0` |
| `50` | EXACT_12PCT | `6` | `12.00%` | `1` (`2.00%`) | `50,000` | `6,000` | `6,000` | `+0` |
| `99` | FAVORABLE_INT_TRUNC_LT_12PCT | `11` | `11.11%` | `1` (`1.01%`) | `99,000` | `11,000` | `11,880` | `-880` |
| `100` | EXACT_12PCT | `12` | `12.00%` | `1` (`1.00%`) | `100,000` | `12,000` | `12,000` | `+0` |
| `1000` | EXACT_12PCT | `120` | `12.00%` | `10` (`1.00%`) | `1,000,000` | `120,000` | `120,000` | `+0` |

Integer interval counts (`E1_PROVEN_STATIC`):
- `p ∈ [2, 25]` (`24` prices): `7` penalty (`>12%`), `1` exact `12%` (`p=25`), `16` player-favorable (`<12%`).
- `p ∈ [2, 100]` (`99` prices): `7` penalty (`7.07%`), `4` exact `12%`, `88` player-favorable (`88.89%`).
- `p ∈ [2, 1000]` (`999` prices): `7` penalty (`0.70%`), `40` exact `12%`, `952` player-favorable (`95.30%`).

---

## 5. Analytical Model and Monte Carlo Simulation (`N = 200,000`, `95% CI`, `E2_MODEL_CONDITIONED`)

Because live player transaction prices are server-side data, **4 explicit price regimes** were modeled both analytically and via fixed-seed (`seed = 20261208`, `N = 200,000`) Monte Carlo over the static data (`1,890` active items, actual `stack_num` and `worth` distributions):

| Regime | Analytical Mean Effective % | MC Mean Effective % (`95% CI`) | Volume-Weighted % (Ana / MC) | Per-Stack Delta vs. Per-Tx `12%` (MC, `95% CI`) | Penalty Band (`>12%`) Share |
|---|---:|---:|---:|---:|---:|
| **R1: Penalty band** (`p ∈ {2..8}`, `1,321` stackable items) | `24.54%` | `24.52%` `[24.47%, 24.57%]` | `20.00%` / `20.00%` | **`+97.96 EL`** `[+97.31, +98.62]` | `100.00%` |
| **R2: Low band** (`p ∈ {2..20}`, `1,321` stackable items) | `14.81%` | `14.78%` `[14.73%, 14.83%]` | `11.00%` / `10.98%` | **`-27.13 EL`** `[-27.93, -26.33]` | `36.84%` (MC `36.61%`) |
| **R3: `worth`-anchored** (`1,291` items, `LogUnif[0.1, 2.0]×worth`) | `12.81%` (det. `worth`) | `14.63%` `[14.58%, 14.67%]` | — / `12.01%` | `+1.65 EL` `[+1.23, +2.08]` | `24.21%` (`73.32%` `<12%`) |
| **R4: Broad market** (`LogUnif[2, 10000]`, `1,890` items) | `13.97%` | `13.96%` `[13.93%, 14.00%]` | — / `11.97%` | **`-53.10 EL`** `[-53.83, -52.37]` | `16.99%` (`79.93%` `<12%`) |

---

## 6. Boundaries and Hypotheses (`E3_HYPOTHESIS_SERVER`)

- **Live transaction volume distribution cannot be known statically:** What share of real server transaction volume consists of ammo/wood/ore trades concentrated in the `2–8 EL` unit-price range (e.g., `5%` vs. `40%`) can only be measured from server economy telemetry.
- **WTB buy-order price floor:** Client-side `UIWtbTradeBuyBtnPartBase._on_submit_click` checks only `once_price <= 0`; although `MarketplaceWTBHelper.get_lowest_price` (L353 → `MarketplaceHelper.get_lowest_price`) exists, whether the `2 EL` floor is also enforced on the server RPC (`request_put_on_item_to_wtb`) when creating a WTB buy order cannot be statically verified (**Hypothesis**).
