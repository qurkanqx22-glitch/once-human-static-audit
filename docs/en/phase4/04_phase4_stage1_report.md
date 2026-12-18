# Once Human Static Audit Report — PHASE 4 (Stage 1)

**Generated:** 2026-12-08 16:13:21  
**Audit Type:** `100%` Offline Static Analysis + Analytical Modeling + Monte Carlo Simulation (`95%` Confidence Interval)  
**Integrity Rule:** No files in the existing Phase 2, Phase 3, or `part3_corrections` directories were modified. All outputs reside exclusively under `once_human_audit_part4`.

---

## 1. File Map and Sub-Reports

- **Study 1 (Market Center & WTB 1 EL Minimum Commission):** [study1_market_wtb_min_fee.md](./study1_market_wtb_min_fee.md)
- **Study 2 (`store_single_item_price_data` 478 Records & Bundle Price Calculation):** [study2_bundle_deduction_pricing.md](./study2_bundle_deduction_pricing.md)
- **Study 3 (Deviation Trait Multi-Draw, Shiny Pools & L5004 Bisect Bug):** [study3_deviation_traits_shiny.md](./study3_deviation_traits_shiny.md)
- **Study 4 (Live `Documents/script.npk` Delta `3e14b370→114083c7` & Phase 3 Re-Verification):** [study4_live_patch_delta_and_reverify.md](./study4_live_patch_delta_and_reverify.md)
- **Evidence Dataset (JSON):** [phase4_stage1_data.json](../../../data/json/phase4_stage1_data.json)
- **Summary Table (CSV):** [phase4_stage1_summary.csv](../../../data/csv/phase4_stage1_summary.csv)
- **Independent Cold Verifier:** [verify_part4_stage1.py](../../../verify/verify_all.py)

---

## 2. Evidence Level Scale

- **`E1_PROVEN_STATIC`:** Finding mathematically established directly from `.pyc` bytecode disassembly and raw `bindict` records extracted from Steam archives.
- **`E2_MODEL_CONDITIONED`:** Scenario output computed via analytical model + fixed-seed Monte Carlo (`N = 200,000`, Wilson / Normal `95% CI`) over statically proven formulas; live player price/ownership distributions are server-side.
- **`E3_HYPOTHESIS_SERVER`:** Hypothesis that cannot be statically confirmed because it depends on `DataMgr.server_data(...)` tables absent from client archives or on live server storefront/economy state.

---

## 3. Executive Summary — Key Verified Results of the Four Studies

### 3.1. Study 1: Market Center & WTB Minimum Commission System (`2,241` Records → `1,890` Active Items)
- **Record Decomposition (`E1`):** Out of `2,241` keys in `vending_item_category_data.pyc`, `1` is metadata (`extra_info`), `182` are rejected via `ignore=1`, and `168` (`74` Deviation + `94` Combat) are personal Vending-only. Active Market Center/WTB items total **`1,890`** (`1,321` stackable, `569` single-unit).
- **`1 EL` Minimum Condition and 2 EL Floor (`E1`):** `get_lowest_price` enforces a **`2 EL` price floor** across all 11 categories (`p=1 EL` / `100%` tax blocked). Sales commission (`calculate_profit`) executes in a **per-unit** loop: it exceeds `12%` solely in **`p ∈ {2..8}` (7 integers)** (`50.00% → 12.50%`); conversely, across all **`p ≥ 9` (`p % 25 != 0`)** prices it falls **below `12%`** due to `int()` truncation (`6.25%` at `p=16`). Deposit (`calc_deposit`) and WTB cancellation deduction (`calc_token_off_deducted`) operate **per transaction** (`1 EL` floor only when `Q×p ≤ 99 EL`).
- **Stack Multiplier & UI Preview Mismatch (`E1` + `E2`):** On stack sales, the per-unit loop magnifies both the `p ∈ {2..8}` penalty (**R1:** volume-weighted `20.00%`, `+97.96 EL` per stack `[+97.31, +98.62]`) and the `p ∈ {9..20}` truncation advantage (**R2:** volume-weighted `11.00%`, `-27.13 EL` `[-27.93, -26.33]`) by a factor of `Q`. Furthermore, `UIOnlineTradeSellNumDetailBase.refresh_total_price` (L985) computes `int(Q*p*1200/10000)` directly instead of calling `calculate_profit`, diverging from the actual deduction on stack sales (`p=2,Q=1000`: preview `240 EL` vs. actual `1,000 EL`; `p=16,Q=1000`: preview `1,920 EL` vs. actual `1,000 EL`).

### 3.2. Study 2: `store_single_item_price_data` (`478` Records) and Bundle Price Calculation
- **Why `693` Instead of `780`? (`E1`):** `store_single_item_price_data` is not a credit refund, but a **pro-rata bundle price allocation**. Excluding `9` internal `999900xxx` sentinel bundles, **`70` of `124` unique real bundles (`56.5%`)** and **`38` of `45` CAT1 bundles (`84.4%`)** whose components are all standalone-purchasable satisfy `sum(ssip.price) == bundle.orig_price` with zero discrepancy.
- **True Overpayment Separation (`E1` + `E2`):**
  - Across `38 / 45` `EXACT_PRORATA` CAT1 bundles, the completion trap rate is **`0.00%`** (on remaining items, average **`-80.39` Crystgin savings** vs. standalone; the `+80.39` difference relative to buying the bundle upfront is purely forfeited bundle discount).
  - Across **`7 / 45` `UNDER_DEDUCT` unique CAT1 bundles (`10` real SKUs)** at full price, **`92.86%`** of subsets produce a **True Completion Trap (`P_bundle_rem > P_rem_standalone`, mean `+150.00` Crystgin, max `+670` Crystgin *Chained Eclipse* `180100013`)**. For *Starry Cuties* (`170100001`), the `693+694+693 = 2,080` sum yields `-373 / -287` Crystgin **savings** on remaining items during the discount window (`eff=1,880`, prior to `2026-11-25`), while creating `+87 / +174` Crystgin **overpayment** once the discount expires (`orig=2,340`).
  - **Across `33` unique CAT1 bundles with active discounts, the trap rate is `0.00%`** (MC `0.00%` `[0.00%, 0.0019%]`, average `-580.70` Crystgin savings on remaining items); in fact, `32` unique discounted bundles have `sum(ssip.discount_price) > eff_price` (**player-favorable over-deduction**).

### 3.3. Study 3: Deviation Trait Probabilities, Shiny Pools, and Server Boundaries
- **`34–69:1` Ratios Do Not Compress Under Multi-Draw (`E1`):** Both in Architecture A (`quality_dict = {1:0, 2:1, 3:2}` across `173/173` Deviations, disjoint `k=1` slots) and Architecture B (all positive traits in `Pool 1..4` share a single `mutex_group` `1,2,3,4` per pool, and `except_group_lst` locks the group), live draws preserve the `42:1`, `38:1`, `69:1`, and `34:1` ratios **`1:1`**. In Pools 1–3, `q=1` negative/basic traits carry **`57.73%–60.79%`** total weight, whereas `q=3` gold traits carry only **`2.20%–6.51%`**. Even under counterfactual without-replacement `k=4` draws (DP+MC `95% CI`), the Pool 3 ratio remains at `31.78:1` (`MC 31.72:1 [30.84, 32.62]`).
- **Shiny Pools and Paid Cosmetic Fairness Check (`E1`):** Across `deviation_skin_config_data.pyc` (`238` live records), **`52 / 52` (`100%`) paid `store_skin=True` skins have `skill_id = 0`** (zero in-game power). All `175` Shiny skins have `store_skin = False`. For *Growshroom* (`63.34%`) and *Extradimensional Cat* (`67.80%`) with dual-Shiny possibilities, `filter_multi_skin_skills_and_replace` (L2061) always prefers the non-COMMON Shiny over the COMMON Shiny (`13.66%` and `17.99%` override rates). `400105` and `400115` are unlinked to any skin/drop table in the client.
- **New Static Code Bug (`E1` / Live Impact `E3`):** `DeviationHelper._find_one_deviation_skill_by_random_group_conf` (L5004) performs `bisect_left` on the original `skill_group_weight_lst` without subtracting `dec_weight` and scans forward; when the leading group is excluded in a multi-group pool, in a `[25,25,25,25]` example `G1` jumps `33.33% → 66.67%` while the tail group `G3` drops to **`0.00%` reachability (tail starvation)**. Because live trigger frequency depends on server-only `deviation_skill_pool_upgrade_data`, live impact is retained as a **Hypothesis (`E3`)**.

### 3.4. Study 4: Live `Documents/script.npk` Delta (`3e14b370` → `114083c7`) and Phase 3 Re-Verification
- **`+129,036 B`, `2,342 → 2,352` `.pyc` (`E1`):** `2,334 / 2,342` files (`99.66%`) are byte-identical. Changes consist exclusively of **4 surgical groups**: (1) withdrawal of cosmetic Deviation skin `87000540` across 11 tables (`item_data` `34,866 → 34,865`, `deviation_skin_config_data` `239 → 238`), (2) `season_soc_event_effect[500104]` (`101 → 103`), (3) `forbiden_pcdn = True` in 4 `patch/` downloaders, and (4) 2 private-server UI fixes.
- **Phase 3 Re-Verification Verdict:** **`7/9` UNCHANGED_VERIFIED**, **`2/9` MINOR_DELTA (`0` metric impact)**, **`0` broken/invalidated findings**.
