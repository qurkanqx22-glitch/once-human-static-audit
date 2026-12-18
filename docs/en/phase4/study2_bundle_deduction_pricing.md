# Study 2: `store_single_item_price_data` (478 Records) and Bundle Price Calculation Audit

**Date:** 2026-12-08 16:13:21  
**Scope:** `store_single_item_price_data.pyc` (`478` records), `store_data.pyc` (`1,938` records, `213` `is_combine=1` bundles), `gift_input_data_client.pyc` (`22,196` records), `store_item_to_good_data.pyc`, `impSysStore.pyc::get_gift_minus_price` (L513), `SysStoreHelper.pyc::get_goods_total_discount_price` (L978), `MallDataTools.pyc` (L3006/L3018)  
**Framing:** This analysis evaluates owned-item deductions **not as a general credit refund**, but directly as **bundle price calculation** (pro-rata bundle pricing and remaining-item completion cost).  
**Evidence Level:** **`E1_PROVEN_STATIC`** for formulas, 478-record accounting, and per-bundle subset calculations; **`E2_MODEL_CONDITIONED`** for expected values over random ownership subsets.

---

## 1. Answer to the Core Question: Why Is `693` Used Instead of `780`? (`E1_PROVEN_STATIC`)

1. **Design Mechanism — Pro-Rata Bundle Allocation:**
   - `store_single_item_price_data.pyc` is designed not to refund an item's standalone retail price, but to **allocate the bundle price across its components (`sum(ssip.price) == bundle.orig_price`)**.
   - Excluding internal `999900xxx` sentinel records (`9` bundles, `6` standalone placeholders priced at `99,999,999` Crystgin):
     - In **`70` of `124` unique real bundles (`56.45%`)** and **`38` of `45` unique CAT1 bundles (`84.44%`)** where all components are purchasable standalone, the sum of `store_single_item_price_data.price` across components **equals the bundle's full list price (`orig_price`) without a single Crystgin of discrepancy (`Δ = 0`)!**
     - Example (*Teddy Partner Theme Pack* `100500004`): Standalone sum `1,280 + 780 + 180 + 60 = 2,300`, bundle full price `1,980`, `ssip.price = 1,160 + 680 + 120 + 20 = 1,980` (`Δ = 0`).
   - If full standalone retail prices (`780`) were deducted for owned items in a discounted bundle (`2,080` vs. `2,340` standalone), the entire bundle discount would stack onto the final remaining single item, and the bundle price would turn negative for a player owning all items. Consequently, in **exact pro-rata (`sum(ssip) == P_bundle`) bundles, `ssip < standalone` is not by itself an unfair surcharge**; rather, it is the **forfeited bundle discount** incurred by buying individual items earlier instead of buying the bundle upfront.

2. **However, a Genuine Discrepancy Exists Specifically for *Starry Cuties Securement Set* (`170100001`) (`E1_PROVEN_STATIC`):**
   - Bundle full price: `orig_price = 2,340` (`3 × 780`), discounted price: `eff_price = 1,880` (`sale_rate = 0.80341`, window: `2025-11-18 .. 2026-11-25`).
   - Each of the 3 components sells standalone for `780` Crystgin (`170100002`, `170100003`, `170100004`).
   - `store_single_item_price_data` entries: `693`, `694`, `693` (`price == discount_price`, **sum = `2,080`** = `2,080 / 3`).
   - **The total `2,080` matches neither `orig_price = 2,340` (`-260` under-deduction!) nor `eff_price = 1,880` (`+200` over-deduction!):**
     - **Inside the active discount window (`eff = 1,880`, prior to `2026-11-25`):**
       - Owns 0 items → pays `1,880`.
       - Owns 1 item (paid `780` standalone) → pays `1,880 - 693 = 1,187` for the remaining 2 items (**`373` Crystgin CHEAPER than standalone `1,560`**; total spend `780 + 1,187 = 1,967`, `+87` forfeited bundle discount vs. buying the bundle upfront).
       - Owns 2 items (paid `1,560` standalone) → pays `1,880 - 1,387 = 493` for the remaining 1 item (**`287` Crystgin CHEAPER than standalone `780`**; total spend `2,053`, `+173` vs. buying upfront).
     - **Outside the discount window (`cur_time > 2026-11-25`, full price `orig = 2,340`):**
       - `impSysStore.get_gift_minus_price` sets `discount = 0`; `SysStoreHelper` applies `2,340 - minus_price`:
       - Owns 1 item → pays `2,340 - 693 = 1,647` for the remaining 2 items (**`+87` Crystgin MORE EXPENSIVE than buying the remaining 2 items standalone at `1,560`!**).
       - Owns 2 items → pays `2,340 - 1,387 = 953` (or `954` if `693+693`) for the remaining 1 item (**`+173/+174` Crystgin MORE EXPENSIVE than buying the remaining 1 item standalone at `780`!**).

---

## 2. Authoritative Pricing Chain and Formulas (`E1_PROVEN_STATIC`)

- **Deduction Sum (`entities/clientavatar_members/impSysStore.pyc::get_gift_minus_price`, L513):**
  - For `is_combine == 1` bundles, iterates through `gift_input_data_client[(item_no, 0)]['common_items']`.
  - Ownership check: `history_store_buy_info.get(single_goods_id, 0) > 0 or is_commodity_bag_owned(sub_item_no, 2, item_no)`.
  - If a sale is active (`is_sale == 1` and `rate_start_time <= cur_time <= rate_end_time`): checks `no_return_lottery_gift_data` `minus_price` first, otherwise sums `store_single_item_price_data[sub_item_no]['discount_price']`.
  - If no sale is active: sums `store_single_item_price_data[sub_item_no]['price']`.
- **Final Payable Price (`game_common/mall/SysStoreHelper.pyc::get_goods_total_discount_price`, L978):**
  - Full price (`not is_sale` or `not use_discount`):
    $$P_{\text{pay}}^{\text{full}}(B, S) = P_0 - \sum_{i \in S} \text{ssip}[i].\text{price}$$
  - Standard store sale (`is_sale` active, no `magic_shop_discount`):
    $$P_{\text{pay}}^{\text{sale}}(B, S) = \left\lceil P_0 \cdot r - \sum_{i \in S} \text{ssip}[i].\text{discount\_price} \right\rceil$$
  - Magic Shop (`0 < magic_shop_discount <= 1`):
    $$P_{\text{pay}}^{\text{magic}}(B, S) = \left\lceil \big(P_0 - \text{minus\_price}(S)\big) \cdot d \right\rceil$$

---

## 3. Complete Census of 478 Records and 204 Real Bundles (124 Unique) (`E1_PROVEN_STATIC`)

- **`store_single_item_price_data.pyc` (`478` records):**
  - Currency (`token_id`): `477` entries with `1004` (Crystgin), `1` entry with `0`.
  - Comparison against real `1004` standalone store prices (excluding `999900xxx` sentinels):
    - `ssip.price < standalone_orig`: **`260`** records
    - `ssip.price == standalone_orig`: **`70`** records
    - `ssip.price > standalone_orig`: **`4`** records (`31033063` Decal: Waltz `180 vs 60`, `37590023` Rustic Lag `480 vs 180`, `84100161` Rainboweave Hat `180 vs 120`, `89000179` Edge `240 vs 120`)
    - No real `1004` standalone listing: **`144`** records
  - `ssip.price / standalone_orig` (`n = 334`): mean **`0.8885`**, median **`0.8966`**, P25 `0.8333`, P75 `0.9167`, min `0.3333`, max `3.0000`.
  - `discount_price < price`: `251` records; `discount_price == price`: `227` records.
  - **Architectural Root Cause — Global `item_no` Keying:** The table is keyed solely by **`item_no`** rather than `(goods_id, item_no)`. **`33`** items are shared across **2 distinct unique bundles**, and including rerun (`500100xxx`) SKUs, a total of **`193`** items are shared across multiple bundle SKUs. Because bundles with different discount rates are forced to share the same static `(price, discount_price)` pair, pro-rata mismatches arise.
- **Breakdown of 213 `is_combine=1` Bundles:** Excluding `9` `999900xxx` sentinels → **`204` real SKUs / `124` unique bundles**:
  - Standalone purchasability (`124` unique): **`45` CAT1** (all standalone-purchasable), **`55` CAT2** (partially standalone), **`24` CAT3** (fully bundle-exclusive).
  - Full-price pro-rata (`124` unique): **`70` EXACT_PRORATA** (`sum_p == orig`), **`47` UNDER_DEDUCT** (`sum_p < orig`), **`1` OVER_DEDUCT** (`sum_p > orig`), **`6` NO_SSIP_COVERAGE**.
  - Discounted-price pro-rata (`88` unique discounted bundles): **`34` EXACT_PRORATA**, **`32` OVER_DEDUCT** (player-favorable!), **`16` UNDER_DEDUCT**, **`6` NO_SSIP_COVERAGE**.

---

## 4. Per-Bundle True Overpayment and Completion Trap Analysis (`E1_PROVEN_STATIC`)

We draw a sharp distinction between two metrics:
1. **Forfeited Bundle Discount (`Forfeit = [P_st(S) + P_pay(B,S)] - P_pay(B,∅)`):** The extra amount paid by a player who bought items standalone first and completed the bundle later, compared to buying the bundle upfront. Even in exact pro-rata bundles this is greater than zero because the bundle discount on the initially purchased items was forfeited.
2. **True Bundle Completion Trap (`Trap = P_pay(B,S) - P_st(B \ S) > 0`):** Completing the bundle is **even more expensive than buying the remaining unowned items standalone**.

### 4.1. ALL CAT1 Bundles Exhibiting a True Completion Trap at Full Price (`10` Real SKUs / `7` Unique Bundles)
*(Note: Across `38 / 45` `EXACT_PRORATA` CAT1 bundles this rate is **`0.00%`**; it occurs exclusively in the `7 / 45` `UNDER_DEDUCT` CAT1 bundles.)*

| `goods_id` | Bundle Name | `orig` | `sum(ssip.price)` (`Δ`) | Discounted `eff` & Window | Trap Subsets | Max Overpayment (vs. Remaining Standalone) |
|---:|---|---:|---:|---|---:|---|
| `180100013` | Combo Crate: Chained Eclipse | `3,380` | `2,620` (`+760`) | `2,400` (2025-10-14..2026-11-11) | `14/14` | **`+670`** (`1,250` vs. standalone `580`) |
| `100500023` | Limitless Valor Set | `880` | `580` (`+300`) | `380` (2024-04-30..2025-05-14) | `1/2` | **`+300`** (`880` vs. standalone `580`) |
| `180100019` | Combo Crate: Stellar Rush | `4,800` | `4,560` (`+240`) | `3,560` (2026-12-09..2027-01-06) | `2/2` | **`+240`** (`1,520` vs. standalone `1,280`) |
| `170100001` | Starry Cuties Securement Set | `2,340` | `2,080` (`+260`) | `1,880` (2025-11-18..2026-11-25) | `6/6` | **`+174`** (`954` vs. standalone `780`) |
| `500100310` | Starry Cuties Securement Set | `2,340` | `2,080` (`+260`) | `1,880` (2025-11-18..2026-11-25) | `6/6` | **`+174`** (`954` vs. standalone `780`) |
| `200400015` | Loamy Soil: Spring Mud | `960` | `870` (`+90`) | `680` (2025-11-25..2026-12-02) | `6/6` | **`+60`** (`380` vs. standalone `320`) |
| `200400019` | Weapon Rack - Trend Collection | `960` | `870` (`+90`) | `680` (2025-11-18..2026-11-25) | `6/6` | **`+60`** (`380` vs. standalone `320`) |
| `500100318` | Weapon Rack - Trend Collection | `960` | `870` (`+90`) | `680` (2025-11-18..2026-11-25) | `6/6` | **`+60`** (`380` vs. standalone `320`) |
| `500100339` | Loamy Soil: Spring Mud | `960` | `870` (`+90`) | `680` (2025-11-25..2026-12-02) | `6/6` | **`+60`** (`380` vs. standalone `320`) |
| `170100010` | Cute Crew Securement Set | `1,580` | `1,560` (`+20`) | `1,180` (2025-04-22..2026-05-13) | `2/2` | **`+20`** (`800` vs. standalone `780`) |

- **Notable Live Examples (Discount Windows Expired as of `2026-12-08`):**
  - **`180100013` Combo Crate: Chained Eclipse** (`rate_end = 2026-11-11`): `orig = 3,380`, `sum_ssip = 2,620` (`-760` shortfall). A player owning 3 items pays **`1,250` Crystgin** in the bundle for the final item (*Planter Box - Obsidian*, standalone `580`) (**`+670` Crystgin overpayment**).
  - **`100500023` Limitless Valor Set** (`rate_end = 2025-05-14`): In this 2-piece bundle, *Fearless Radiance Set* (`37540096`, standalone `580`) is **completely absent from `store_single_item_price_data` (`0` deduction)**. A player owning it pays the full **`880` Crystgin** for the remaining *Whitebound Set* (standalone `580`) (**`+300` Crystgin overpayment**).
  - **`170100001` Starry Cuties Securement Set** (`rate_end = 2026-11-25`): After discount expiry at `orig = 2,340`, a player owning 2 items pays **`953–954` Crystgin** for the last `780` item (**`+173/+174` Crystgin overpayment**).
- **Active Discount State (`33` unique discounted CAT1 bundles):** **`0 / 33` traps (`0.00%`)!** While the discount window is active, in no CAT1 bundle does the completion price exceed the standalone sum of remaining items (instead yielding average **`-580.70` Crystgin** savings).

### 4.2. Player-Favorable Discount Over-Deduction Bundles (`54` Real SKUs / `32` Unique Bundles — Top 10)
In bundles where `discount_price` was left equal to `price`, causing `sum(ssip.discount_price) > eff_price` (producing `P_pay <= 0` subsets in 20 SKUs):

| `goods_id` | Bundle Name | Discounted `eff` | `sum(ssip.dp)` | Over-Deduction (`-Δ`) | `P_pay ≤ 0` Subsets |
|---:|---|---:|---:|---:|---:|
| `100500051` | Amethyst Reaper Theme Pack | `3,580` | `7,880` | `+4,300` | `4` |
| `500100220` | Amethyst Reaper Theme Pack | `3,580` | `7,880` | `+4,300` | `4` |
| `100500039` | Evergreen Sprite Theme Pack | `2,280` | `2,880` | `+600` | `2` |
| `100500012` | Black Gold Fighter Theme Pack | `2,380` | `2,950` | `+570` | `8` |
| `100500004` | Teddy Partner Theme Pack | `1,580` | `1,980` | `+400` | `3` |
| `100500052` | Starpunk Chord Theme Pack | `1,580` | `1,980` | `+400` | `1` |
| `500100184` | Ominous Bundle | `1,169` | `1,560` | `+391` | `0` |
| `100500008` | Steel Claw and Swift Shadow Theme Pack | `1,780` | `2,170` | `+390` | `2` |
| `500100230` | Steel Claw and Swift Shadow Theme Pack | `1,780` | `2,170` | `+390` | `2` |
| `110100001` | Ominous Bundle | `1,180` | `1,560` | `+380` | `0` |

---

## 5. Analytical Model and Monte Carlo Simulation (`N = 200,000`, `95% CI`, `E2_MODEL_CONDITIONED`)

Exact analytical combinatorial expectation and Monte Carlo verification over a uniformly random CAT1 bundle and non-empty proper ownership subset `S ⊂ B` (`seed = 20261209`, `N = 200,000`):

| Pool & State | Bundle Count | Analytical Mean Forfeit (vs. Upfront Bundle) | MC Mean Forfeit (`95% CI`) | Analytical Rem.-Standalone Diff (`P_rem - P_st`) | MC Rem.-Standalone Diff (`95% CI`) | Trap Probability (`P_rem > P_st`) Ana / MC (`95% CI`) |
|---|---:|---:|---:|---:|---:|---:|
| **Unique CAT1 — Full Price (All)** | `45` | `+83.67` | `+83.25` `[82.90, 83.61]` | `-44.56` | `-44.85` `[-45.42, -44.28]` | `14.44%` / **`14.42%`** `[14.27%, 14.58%]` |
| ↳ *EXACT_PRORATA Only* | `38` | `+80.39` | — | **`-80.39`** | — | **`0.00%`** |
| ↳ *UNDER_DEDUCT Only* | `7` | `+101.43` | — | **`+150.00`** | — | **`92.86%`** |
| **Unique CAT1 — Discounted (All)** | `33` | `+462.12` | `+459.36` `[454.93, 463.79]` | **`-580.70`** | `-577.38` `[-582.08, -572.67]` | `0.00%` / **`0.00%`** `[0.00%, 0.0019%]` |
| **All Real SKU CAT1 — Full Price** | `86` | `+85.35` | `+85.24` `[84.94, 85.54]` | `-59.77` | `-59.64` `[-60.10, -59.17]` | `11.05%` / `11.07%` `[10.93%, 11.21%]` |
| **All Real SKU CAT1 — Discounted** | `58` | `+342.12` | `+343.28` `[339.84, 346.72]` | `-470.90` | `-472.01` `[-475.66, -468.37]` | `0.00%` / `0.00%` `[0.00%, 0.0019%]` |

---

## 6. Boundaries and Hypotheses (`E3_HYPOTHESIS_SERVER`)

- **Server Floor When `P_pay <= 0`:** Client-side `SysStoreHelper.get_goods_total_discount_price` can return negative or `0` values (`20` real discounted SKUs contain `P_pay <= 0` subsets); whether server-side purchase validation charges `0`, `1` Crystgin, or blocks the purchase in that case cannot be statically verified (**Hypothesis**).
- **Live Storefront Visibility:** Whether bundles whose `rate_end_time` has elapsed (e.g., `100500023`, `180100013`, `170100001`) remain open at full price in the live store after that date or are delisted depends on live server storefront availability (**Hypothesis**).
