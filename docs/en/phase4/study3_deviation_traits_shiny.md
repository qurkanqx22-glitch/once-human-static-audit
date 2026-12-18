# Study 3: Deviation Trait Multi-Draw Probabilities, Duplicate Prevention, Shiny Pools, and Server Boundaries

**Date:** 2026-12-08 16:13:21  
**Scope:** `game_common/helper/DeviationHelper.pyc` (L1806–L5750), `game_common/deviation/fusion/FusionResult.pyc`, `dcs_extend/const/collect_const.pyc::weighted_choice_list`, `deviation_quality_drop_data.pyc`, `deviation_quality_data.pyc` (`873` keys, `167` `mutex_groups`), `deviation_quality_with_skin_data.pyc`, `deviation_skin_config_data.pyc` (`238` live records), `deviation_base_data.pyc` (`174` records), `deviation_drop_config_data.pyc` (`136` records).  
**Evidence Level:** **`E1_PROVEN_STATIC`** for the two generation architectures, `mutex_groups`, Shiny priority rule, paid cosmetic separation, and the L5004 bisect bug; **`E2_MODEL_CONDITIONED`** for without-replacement (WOR) counterfactual and L5004 scenario models; **`E3_HYPOTHESIS_SERVER`** for server-only `DataMgr.server_data(...)` table contents.

---

## 1. Two Generation Architectures and Duplicate/Group Exclusion (`E1_PROVEN_STATIC`)

Disassembly of `game_common/helper/DeviationHelper.pyc` reveals that Once Human contains **two distinct trait generation engines** and establishes exactly how duplicate/conflict control operates in each:

### 1.1. Architecture A — Slot-Based Generator (`random_deviation_skills_by_rule` L1868 → `random_deviation_skill_list_for_slot` L2133)
- For **`173 / 173` (`100%`)** Deviations in `deviation_base_data.pyc`, `quality_dict == {1: 0, 2: 1, 3: 2}` is configured (Quality 1 → 0 traits, Quality 2 → 1 trait, Quality 3 → 2 traits).
- **Slot 1 (`skill_count >= 1`):** Draws **`k = 1`** trait from the `COMMON` pool (**Pool 4**, `30` positive traits, `sum_w = 360`) via `collect_const.weighted_choice_list(..., limit=1)`. When `with_skin_lib=True`, positive-weight Shiny traits for that Deviation from `deviation_quality_with_skin_data[4]` are appended to this list.
- **Slot 2 (`skill_count >= 2`):** Draws **`k = 1`** trait from the Deviation's own type pool (**Pool 1 MATERIAL / Pool 2 WORKER / Pool 3 FIGHT**) (when `with_skin_lib=True`, Shiny traits for that type are appended).
- **`skill_count >= 3` branch (L2173):** Left as an empty `NOP` (`pass`) in bytecode!
- **Multi-Shiny Resolution (`filter_multi_skin_skills_and_replace`, L2061):** If both Slot 1 and Slot 2 roll Shiny traits, the **non-COMMON (Type 1/2/3) Shiny trait ALWAYS wins**; the losing COMMON Shiny trait is discarded and replaced with a normal (non-Shiny) trait via `choice_deviation_skills_by_type`.

### 1.2. Architecture B — `ctl_id` Pool & Mutex-Group Generator (`random_deviation_skill_lst_by_pool_and_rule` L1890 → `random_deviation_skill_lst_by_ctl_id` L2272 → `random_deviation_skill_by_group_except` L5209)
- Iterates over `pool_lst`, `pool_season_lst`, and `pool_weight_lst` (`1..100` percentage trigger) from server-only `DataMgr.server_data('deviation_skill_ctl_data')[ctl_id]`.
- Carries **`except_group_lst`** across slots; each selected trait's `group` ID (`deviation_quality_data[skill_id]['group']`) is appended to `except_group_lst`.
- At each slot, `random_deviation_skill_by_group_except` (L5209) sums the remaining (non-excluded) weights across **3 separate sub-pools** in server-only `deviation_skill_pool_upgrade_data`: (1) Shiny/Skin sub-pool, (2) Type-specific sub-pool, (3) Common (normal) sub-pool; then performs proportional random selection.
- **Final Repair (`repair_deviation_skill`, L2239):** Enforces **at most 1 Shiny/skin trait** and **zero duplicate `skill_id`s** in the output list (if a second Shiny or duplicate appears, it logs an error and drops it from the list).
- **Pre-Assigned Shiny Skin Replacement (`replace_deviation_skill_for_skin_config`, L2316):** When a Deviation drops directly with a Shiny `skin_id`, `deviation_skin_config_data[skin_id]['skill_id']` is fetched and replaces a **random existing trait of the same `type` class**.

---

## 2. Translation of `34–69:1` Weight Skew into Real Probabilities (`E1_PROVEN_STATIC` + `E2_MODEL_CONDITIONED`)

### 2.1. Pool Weights, Quality Tiers, and Single Mutex-Group Lock
| Pool | Positive / Zero | Total Weight | Max:Min Ratio | Positive `mutex_groups` | `q=1` (Negative/Basic) | `q=2` (Mid) | `q=3` (Gold/Rare) |
|---|---:|---:|---:|---|---:|---:|---:|
| Pool 1 (MATERIAL (Territory/Crafting)) | `28` (`0` zero) | `291` | `42:1` (`42:1`) | `{'1': 28}` | 4 (`57.73%`) | 9 (`37.11%`) | 15 (`5.15%`) |
| Pool 2 (WORKER (Territory/Production)) | `25` (`0` zero) | `261` | `38:1` (`38:1`) | `{'2': 25}` | 4 (`58.24%`) | 4 (`35.25%`) | 17 (`6.51%`) |
| Pool 3 (FIGHT (Combat)) | `19` (`0` zero) | `227` | `69:1` (`69:1`) | `{'3': 19}` | 2 (`60.79%`) | 12 (`37.00%`) | 5 (`2.20%`) |
| Pool 4 (COMMON (Universal Slot 1)) | `30` (`11` zero) | `360` | `34:1` (`34:1`) | `{'4': 30}` | 4 (`37.78%`) | 6 (`56.67%`) | 20 (`5.56%`) |
| Pool 11 (POOL_11 (Item/Special/Furniture?)) | `177` (`0` zero) | `1,725` | `10:1` (`10:1`) | `{'11': 172, '11000': 5}` | 0 | 0 | 177 (`100.00%`) |

**Critical Mechanical Conclusion:**
- **ALL positive traits** inside Pool 1 (`Clumsy` w=42 vs. `One more Bottle` w=1), Pool 2 (`Baffling Behavior` w=38 vs. `Wildwood Spirit` w=1), Pool 3 (`Sedantary` w=69 vs. `Crack Shot` w=1), and Pool 4 (`Growing Pains 1` w=34 vs. `Covert Energy 1` w=1) **share a SINGLE `mutex_group` per pool (`1, 2, 3, 4`)!**
- **For two independent reasons, the `34–69:1` ratios do NOT compress under multi-draw in live drops:**
  1. In Architecture A, Slot 1 and Slot 2 already draw **`k = 1` from disjoint pools** → ratios pass through **`100%` unchanged (`1:1`)** into final probability ratios (`q=1` negative/basic traits hold **`57.73%–60.79%`** in Pools 1–3, while all `q=3` gold traits combined hold only **`2.20%–6.51%`**!).
  2. In Architecture B, because `except_group_lst` locks that group completely after the first draw, even a 3–4 trait Deviation can draw **at most 1 trait** from any of Pools 1, 2, 3, or 4; additional traits can only come from pools with distinct `group` IDs (`group=6` Shiny, Pool 11 `11/11000`, etc.).

### 2.2. Counterfactual: Without-Replacement `k = 1..4` Draws Without Group Lock (`Exact DP` + `MC N = 200,000`, `95% CI`)
Exact analytical Wallenius/DP ratios and 200,000-trial Monte Carlo verification showing what would occur if `k = 1, 2, 3, 4` draws were taken from a single pool via `collect_const.weighted_choice_list(..., pop=True)` without group-mutex locking:

| Pool | `k = 1` (Actual Live Ratio) | `k = 2` (DP) | `k = 3` (DP) | `k = 4` (DP — Max / Min %) | `k = 4` Monte Carlo (`95% CI`) |
|---|---:|---:|---:|---:|---:|
| Pool 1 | `42.00:1` (`14.43%` / `0.34%`) | `38.71:1` | `35.40:1` | `32.08:1` (`52.45%` / `1.64%`) | `33.20:1` `[31.94, 34.52]` |
| Pool 2 | `38.00:1` (`14.56%` / `0.38%`) | `35.03:1` | `31.97:1` | `28.82:1` (`54.59%` / `1.89%`) | `29.65:1` `[28.60, 30.74]` |
| Pool 3 | `69.00:1` (`30.40%` / `0.44%`) | `55.88:1` | `42.31:1` | `31.78:1` (`85.70%` / `2.70%`) | `31.72:1` `[30.84, 32.62]` |
| Pool 4 | `34.00:1` (`9.44%` / `0.28%`) | `32.35:1` | `30.65:1` | `28.88:1` (`37.41%` / `1.30%`) | `29.26:1` `[27.99, 30.58]` |
| Pool 11 | `10.00:1` (`0.58%` / `0.06%`) | `9.97:1` | `9.95:1` | `9.92:1` (`2.32%` / `0.23%`) | `10.11:1` `[8.97, 11.38]` |

*(Note: Even under a counterfactual `k = 4` draw in Pool 3, the `69:1` ratio declines only to `31.78:1`; in Pool 11, `10.00:1` → `9.92:1` barely changes at all.)*

---

## 3. Separate Shiny Pools, Paid Cosmetic Separation, and Tracing `400105`/`400115` (`E1_PROVEN_STATIC`)

1. **`deviation_quality_with_skin_data.pyc` (`206` Shiny Trait Mappings):**
   - `type = 1` (MATERIAL): `3` Shiny traits — **`0` positive weight** (all `w=0`, `group=6`).
   - `type = 2` (WORKER): `17` Shiny traits — **`7` positive weight** (`w ≤ 130`), `10` zero weight.
   - `type = 3` (FIGHT): `23` Shiny traits — **`21` positive weight** (**115× gap** between `w = 1` *Lunar Oracle* variants and `w = 115` *Glistening Blue*!), `2` zero weight.
   - `type = 4` (COMMON): `163` Shiny traits — only **`2` positive weight** (`w = 350`, *Growshroom* and *Extradimensional Cat*), `161` zero weight (`group = 6`).
2. **Architecture A (`with_skin_lib=True`, Quality 3) Representative Shiny Probabilities (Analytical vs. MC `N = 200,000`, `95% CI`):**

| Deviation | Type | Slot 1 (COMMON) Shiny `w` | Slot 2 (Type) Shiny `w` | Analytical Any Shiny % | MC Any Shiny % (`95% CI`) | Dual-Shiny Override % (`filter_multi_skin`) |
|---|---|---:|---:|---:|---:|---:|
| Fetch-A-Lot Bunny (`99000014`) | Type `2` | `0` | `260` | `49.9040%` | `49.8650%` `[49.6459%, 50.0841%]` | `0.00%` (MC `0.00%`) |
| Festering Gel (`99000008`) | Type `3` | `0` | `231` | `50.4367%` | `50.6395%` `[50.4204%, 50.8586%]` | `0.00%` (MC `0.00%`) |
| Polar Jelly (`99000003`) | Type `3` | `0` | `1` | `0.4386%` | `0.4575%` `[0.4289%, 0.4880%]` | `0.00%` (MC `0.00%`) |
| Growshroom (`99000037`) | Type `2` | `350` | `100` | `63.3413%` | `63.1500%` `[62.9383%, 63.3612%]` | `13.66%` (MC `13.69%`) |
| Extradimensional Cat (`99000051`) | Type `2` | `350` | `150` | `67.8010%` | `67.9455%` `[67.7406%, 68.1497%]` | `17.99%` (MC `18.03%`) |

3. **Paid Cosmetic Skins vs. Gameplay Shiny Skins (`deviation_skin_config_data.pyc`, `238` live records — `114083c7`):**
   - **`52 / 52` (`100%`)** paid store skins (`store_skin = True`) have **`skill_id = 0`** (**zero in-game power/P2W — purely cosmetic**).
   - All **`175`** Shiny skins have `skill_id > 0` and `store_skin = False` (intersection of `store_skin & skill_id` = **`0`**).
4. **Full Trace of the 11 Pool-4 `weight = 0` Traits:**

| `skill_id` | Trait Name | `group` | `deviation_skin_config_data` Link | Status |
|---:|---|---:|---|---|
| `400071` | Zeno-Purifier - Dusken of Evernight | `6` | `[990003802]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400092` | Zeno-Purifier - Tiger Slash | `6` | `[990003803]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400098` | Zeno-Purifier - Unending Blade | `6` | `[990003804]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400099` | Mr. Wish - Park Core | `6` | `[990003401]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400100` | Pyro Dino - Burning Justice | `6` | `[990003002]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400101` | Mini Wonder - World Devourer | `6` | `[990005003]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400103` | Snowsprite - Flawless Eternal Dreamer | `6` | `[990005802]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400105` | By-the-Wind - Dream Fairy | `6` | `[]` | UNREFERENCED_IN_CLIENT_TABLES (server-only or unreleased) |
| `400106` | Hydronaut Fish - Evergreen | `6` | `[990004401]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400112` | Gazocchio - Blossoms | `6` | `[990004304]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400115` | Rebecca - Predecessor | `6` | `[]` | UNREFERENCED_IN_CLIENT_TABLES (server-only or unreleased) |

**Conclusion:** `400105` (*By-the-Wind - Dream Fairy*) and `400115` (*Rebecca - Predecessor*), whose origins were unlocated in the previous phase, were scanned across all `279` Deviation data tables and proven to exist **solely inside `deviation_quality_data.pyc` and `deviation_quality_drop_data.pyc` (`weight=0`)**, with no link to any skin or drop table in the client (unreleased, or distributable exclusively via server-side `drop_rule.param6` / `deviation_skill_pool_upgrade_data` — `E3_HYPOTHESIS_SERVER`).

---

## 4. New Static Code Bug: `_find_one_deviation_skill_by_random_group_conf` (L5004) Prefix-Sum Bisect Corruption

Inspection of `DeviationHelper.pyc` lines 5004–5054 identifies a **definitive algorithmic bug (`E1_PROVEN_STATIC`)** whenever `except_group_lst` is non-empty:
1. The upper bound is shrunk via `all_weight = skill_group_weight_lst[-1] - dec_weight` and `group_rate = random.randint(1, all_weight)` is drawn.
2. However, `bisect.bisect_left(skill_group_weight_lst, group_rate)` is executed on the **ORIGINAL cumulative prefix-sum array from which excluded group weights were never subtracted**!
3. If the matched `group_id` is excluded, the loop scans forward to jump to the first non-excluded group (or returns `0` and drops the slot if all remaining groups through the end are excluded).

**Mathematical Consequence (`E1_PROVEN_STATIC` + `E2_MODEL_CONDITIONED`, `N = 200,000`, `95% CI`):** The excluded group's weight spills over into the next group (**weight spillover**), while groups at the tail of the cumulative array fall beyond the `all_weight` upper bound and drop to **`0.00%` reachability (tail starvation)**!

| Scenario | Target Group | Fair Conditional % | Buggy L5004 Analytical % | Buggy L5004 MC % (`95% CI`) | Deviation |
|---|---|---:|---:|---:|---:|
| `case_A_head_excluded_3groups_50_40_10` | `G1` (w=`40`) | `80.00%` | **`100.00%`** | `100.00%` `[100.00%, 100.00%]` | `+20.00 pp` |
| `case_A_head_excluded_3groups_50_40_10` | `G2` (w=`10`) | `20.00%` | **`0.00%`** | `0.00%` `[0.00%, 0.00%]` | `-20.00 pp` |
| `case_B_head_excluded_4equal_25_25_25_25` | `G1` (w=`25`) | `33.33%` | **`66.67%`** | `66.57%` `[66.36%, 66.78%]` | `+33.33 pp` |
| `case_B_head_excluded_4equal_25_25_25_25` | `G2` (w=`25`) | `33.33%` | **`33.33%`** | `33.43%` `[33.22%, 33.64%]` | `+0.00 pp` |
| `case_B_head_excluded_4equal_25_25_25_25` | `G3` (w=`25`) | `33.33%` | **`0.00%`** | `0.00%` `[0.00%, 0.00%]` | `-33.33 pp` |
| `case_C_middle_excluded_4groups_40_30_20_10` | `G0` (w=`40`) | `57.14%` | **`57.14%`** | `57.39%` `[57.17%, 57.61%]` | `+0.00 pp` |
| `case_C_middle_excluded_4groups_40_30_20_10` | `G2` (w=`20`) | `28.57%` | **`42.86%`** | `42.61%` `[42.39%, 42.83%]` | `+14.29 pp` |
| `case_C_middle_excluded_4groups_40_30_20_10` | `G3` (w=`10`) | `14.29%` | **`0.00%`** | `0.00%` `[0.00%, 0.00%]` | `-14.29 pp` |
| `case_D_pool11_2groups_1720_vs_5_head_excluded` | `G1` (w=`5`) | `100.00%` | **`100.00%`** | `100.00%` `[100.00%, 100.00%]` | `+0.00 pp` |

---

## 5. Server-Controlled Selection Conditions (Static Hypothesis Boundary — `E3_HYPOTHESIS_SERVER`)

`DeviationHelper.pyc` directly reads the following **4 server-only tables** (`DataMgr.server_data(...)`), which are **completely absent** from the Steam client `script.npk` or `Documents/script.npk` archives:
1. `drop_rule`: Capture quality (`param5`), balance rating (`param2`), and guaranteed trait injection (`param6`).
2. `deviation_skill_ctl_data`: Which `ctl_id` executes with how many slots in `pool_lst`, which `pool_season_lst`, and which `pool_weight_lst` (`0..100`) percentages.
3. `deviation_skill_pool_data`: Pool-level trait lists.
4. `deviation_skill_pool_upgrade_data`: Pre-grouped `skill_group_weight_lst` arrays and group ordering — consequently, **on which `pool_id`s and how frequently the L5004 bisect bug triggers on live server drops cannot be statically proven and is retained as a Hypothesis**.
