# ONCE HUMAN — PHASE 3 IN-DEPTH STATIC DATA, ECONOMY, PROBABILITY, AND TELEMETRY AUDIT REPORT (MASTER AUDIT)

> [!WARNING]
> **ERRATA / CORRECTION NOTE (TRANSPARENCY RECORD):** This document is the original historical snapshot of the Phase 3 investigation. During an independent re-audit prior to publication, **corrections / clarifications were made across 10 items** (e.g., `SkinTimeBox` expected cost `21.23 → 17.47` boxes, true CAT1 inflated bundles `19 → 3` unique bundles + `7` completion traps in Phase 4, Market Center `13% → 12%` sales fee + `1%` refundable deposit, MECE breakdown of the `794` rules, `impPrivacy` iOS scope, and the `11,832 / 100,972` coverage ratio).
> For the current, finalized, and corrected metrics, first consult the **[Phase 3 Corrections Report](../phase3_corrections/corrections_report.md)** and the **[Phase 4 (Stage 1) Report](../phase4/04_phase4_stage1_report.md)**. The original report is archived without deletion in the interest of research transparency.

> [!NOTE]
> **Research Principle and Methodology:** This report was produced exclusively through **100% offline static analysis** of static archives, disassembled Python 3.11 bytecode (`11,832` `.pyc` modules), `bindict` tables, and local DLL/PE metadata from a local Steam PC installation (`C:\Program Files (x86)\Steam\steamapps\common\Once Human`). The running game process, live memory, and anti-cheat mechanisms were never touched. No presumption of developer wrongdoing was assumed; statically proven findings and server-side unverifiable mechanisms are separated by strict boundaries. All sensitive API keys have been redacted.

## 1. Version, Environment, and File Integrity Manifest (§30.1)

| Parameter | Value |
|---|---|
| Analysis Date | `2026-12-08 08:02:45` |
| Game Release Tag | `"tag version[1.68.5]"` |
| Patch Package (`Documents/versionPackage`) | `2464723` |
| Steam AppID | `2139460` |
| Parser Version | `oh_lib.py v3.0 (Python 3.11 shuffled opcode + BinDictDecoder + Node v26 ZSTD)` |
| Python Version | `3.12.8` |
| Script Version | `p3_build_core_data.py v1.0` |
| `ONCE_HUMAN.exe` SHA-256 (122,424,840 bytes) | `a8c25789a9c38414ca0c2d21d63211ad9df64c30ec6ae86972c5c30b94d97f58` |
| `script.npk` SHA-256 (375,099,404 bytes) | `1f56130cc09ae359df794db3281ad53ea15e08a42fa8a824f3e5d92dde2a0aa5` |
| `Documents\script.npk` SHA-256 (95,946,618 bytes) | `3e14b370bdbe11edb6a479f94e5697bd35093c4ee354f637206fd3b183dd7b94` |

### Sub-Report Directory (§31)
- **Master Report:** `ONCE_HUMAN_DEEP_AUDIT_PART3.md`
- **Machine-Readable Records:** `audit_new_vectors_part3.json` · `audit_findings_part3.csv`
- **Economy and Marketplace Map (Vectors G & H):** `audit_economy_map.md`
- **Player Data Flow, A/B Testing, and Third-Party SDK Inventory (Test 4, Vectors M & N):** `audit_player_data_flow.md`
- **Season, Battle Pass, Timezone, and Asset Protection (Vectors J & O):** `audit_season_progression.md`
- **Probability, Crafting, Mod, Deviation, and Multi-Asset EV Models (Test 5, Vectors I & R):** `audit_probability_models.md`
- **Base Archive vs. Patch Diff Analysis (Vector P):** `audit_version_diff.md`
- **Unverified Claims and Static Analysis Boundaries:** `audit_unverified_claims.md`
- **Independent Verification Script:** `verify_all_findings_part3.py`

## 2. Executive Summary: Top 10 New Findings and Prioritization (§32)

Phase 1 and Phase 2 findings are not double-counted as new discoveries. The following 10 findings are ranked by the 25-point (§29) priority score from among newly discovered systems and mandatory evidence-strengthening corrections in Phase 3:

### #1 — `F3-01` (24/25 · Evidence: 5/5 · Vector P) — 35.85x Suppression of Pool 29 Lightforge Gem Draw-1 Probability via `Documents/script.npk` Patch (`weight_rule` 0 → 330003)
- **Classification:** Priority Finding | **Evidence Level:** Statically Proven Beyond Doubt (Base vs. Patch Diff Within Same Installation)
- **Key Metric:** `3.720% -> 0.1038% (35.85x drop)`
- **Why It Matters:** The Pool 29 Lightforge Gem (`item 20004`) reward, which held a flat 3.720% weight in the base client archive, was retroactively suppressed across Draws 1–5 (`-362..-163`) via supplemental patch package `2464723`, cutting the Draw-1 probability by 35.85x. In the same patch, weights were also altered for Pool 39 (`item 6`: `700->175`, `-75%`) and Pool 4 (rewards 11–21 reduced while filler weights 22–24 increased `1100->1250`), and 6 lottery pools (`56->50`) were removed.
- **Corroborating Files:** `script.npk :: game_common/data/lottery_new_pool_data.pyc (base)`, `Documents/script.npk (pkg 2464723) :: game_common/data/lottery_new_pool_data.pyc (patch)`, `Documents/script.npk (pkg 2464723) :: game_common/data/lucky_draw_weight.pyc (new rule 330003)`
- **Call / Data Chain:** `script.npk (base weight=372, weight_rule=0 -> 372/10000=3.720%) -> Documents/script.npk (2464723) (+rule 330003: [-362,-341,-268,-216,-163,...,+9628], weight_rule=330003 -> Draw1 10/9638=0.1038%)`
- **Remaining Open Question:** Whether the patch was disclosed to players in patch notes and the exact live dates during which Pool 29 was active are not present in local files.

### #2 — `F3-03` (23/25 · Evidence: 5/5 · Vector J) — Undisclosed Stepped Battle Pass XP Throttling Between Levels 21–50 (`0.6x` / `0.5x` / `0.4x`) and 371–450 Day "Flash Sale" Discount
- **Classification:** Priority Finding | **Evidence Level:** Statically Proven Beyond Doubt (Data Tables)
- **Key Metric:** `0.4x (-60% XP, Lv 41-50 Type 3); 371.96-450.42 day Flash Sale`
- **Why It Matters:** As players progress, the Battle Pass XP earning multiplier drops to 50% for Type 2 and down to 40% for Type 3 (Lv 41–50), whereas only the novice scenario (`1001`) receives a catch-up multiplier (`1.15x–7.5x`). Newer BP seasons (`130001–150001`) have been extended beyond Lv 60 (`29,500 XP`) to Lv 200 (`99,500 XP`). Additionally, across all 6 seasons, the "Luxurious Edition Flash Sale" (10% discount) lasts 371.96–450.42 days.
- **Corroborating Files:** `game_common/data/battle_pass_exp_control_data.pyc`, `game_common/data/battle_pass_params_data.pyc`, `game_common/data/battle_pass_discount_data.pyc`, `game_common/data/battle_pass_reward_data.pyc`
- **Call / Data Chain:** `battle_pass_exp_control_data[(lv, type)] -> factor (Type 2 Lv21-50: 0.5x; Type 3 Lv21-30: 0.6x, Lv31-40: 0.5x, Lv41-50: 0.4x); battle_pass_discount_data[100001..150001] -> 371.96..450.42 days`
- **Remaining Open Question:** Which specific XP sources on the server (daily/weekly quests vs. combat/crafting action XP) are governed by `battle_pass_exp_control_data` runs in server-side code.

### #3 — `F3-04` (23/25 · Evidence: 5/5 · Vector I) — Negative Traits Weighted 34x–69x Higher Than Positive Traits in Deviation Trait Pools
- **Classification:** Priority Finding | **Evidence Level:** Statically Proven Beyond Doubt (Full Weight Table)
- **Key Metric:** `69:1 (Pool 3), 42:1 (Pool 1), 38:1 (Pool 2), 34:1 (Pool 4)`
- **Why It Matters:** Negative traits carry overwhelming weight in Deviation capture/generation trait pools: in Pool 3, "Sedantary" and "Stay Indoors" have weight `69x2=138/227 = 60.79%`, whereas "Crack Shot" and "Psychic Kid" sit at `0.441%` (`1/227`, 69x rarer); in Pool 1, 4 negative traits ("Clumsy", "Lazy", etc.) account for `57.73%` (`42:1`); in Pool 2, 4 negative traits account for `58.24%` (`38:1`); in Pool 4, 10 basic traits account for `94.44%` (`34:1`) and 11 special shiny traits carry `0.000%` weight.
- **Corroborating Files:** `game_common/data/deviation_quality_drop_data.pyc`, `game_common/data/deviation_quality_data.pyc`
- **Call / Data Chain:** `deviation_quality_drop_data[0]["weight_list"][pool_id] -> deviation_quality_data[trait_id]["quality_name"]`
- **Remaining Open Question:** Because Deviation trait drop rates are not disclosed in the game UI, players cannot know about this 34x–69x skew; whether the server applies additional guarantees/pity is absent from local files.

### #4 — `F3-05` (23/25 · Evidence: 5/5 · Vector R) — Inflated Reference Prices on Store Bundles: List Price Exceeds Individual Component Sum by 12.5%–34.2% Across 19 Bundles
- **Classification:** Priority Finding | **Evidence Level:** Statically Proven Beyond Doubt (Cross-Analysis of 130 Fully Matched Bundles)
- **Key Metric:** `19/130 bundles (max +34.2%: 5340 vs 3980 Crystgin)`
- **Why It Matters:** While the list price matches the component sum in 108 of 130 fully matched bundles, in 19 bundles the strikethrough reference price is 12.5%–34.2% higher than the sum of individual component prices (e.g., Ebon Threnody Theme Pack `5340` vs. `3980` Crystgin -> the displayed `31.1%` discount is actually `7.5%` relative to the component sum; Starry Cuties `999900387` undiscounted `2340` vs. component sum `2080` Crystgin).
- **Corroborating Files:** `game_common/data/store_data.pyc`, `game_common/data/store_single_item_price_data.pyc`, `client_data/gift_input_data_client.pyc`
- **Call / Data Chain:** `store_data[goods_id](is_combine=1, coin_num) vs sum(store_single_item_price_data[sub_item]["price"] for sub_item in gift_input_data_client[(item_no,0)]["common_items"])`
- **Remaining Open Question:** Some components may have individual standalone sales disabled and be offered exclusively inside bundles; nevertheless, the discrepancy against individual valuations in `store_single_item_price_data` is clear.

### #5 — `F3-13` (23/25 · Evidence: 5/5 · Vector TEST-5) — TEST 5 Multi-Asset Expected Value (EV) Model: Direct + Ingot Liquid EV in 100-Crystgin Lucky Bags Is 14.53–20.23 Crystgin; T-Crystgin Is Time-Limited, Coupons Are Spend-Gated
- **Classification:** Priority Finding | **Evidence Level:** Statically Proven Beyond Doubt (Full Analytical & Pity Model)
- **Key Metric:** `14.53-20.23 Crystgin (14.5%-20.2% liquid return per 100 spent)`
- **Why It Matters:** Under a multi-asset breakdown without assigning fabricated cosmetic valuations, the liquid Crystgin + Lightforge Ingot (valued at 160 Crystgin) EV of the 3 primary 100-Crystgin lucky bags falls between 14.53 and 20.23 Crystgin (`37570071`: `20.23`; `37570177`: `14.53`; `37570258`: `0` permanent Crystgin + `8.12` time-limited T-Crystgin + `11.18` Ingot). Between 14% and 27% of drops are coupons requiring 300–500 Crystgin in additional spending. `SkinTimeBox 37520001` drops rentals 98% of the time (`2.12` days EV/box).
- **Corroborating Files:** `client_data/gift_drop_normal_data_client.pyc`, `client_data/gift_drop_rare_data_client.pyc`, `game_common/data/gift_player_drop_rule_data.pyc`, `game_common/data/money_material_data.pyc`
- **Call / Data Chain:** `gift_input_data_client -> gift_drop_normal/rare_data_client -> multi-asset decomposition (Crystgin, T-Crystgin, Ingot 20001, Relic 20002, spend-gated coupons, rental/permanent cosmetics)`
- **Remaining Open Question:** Subjective player valuation of unpriced cosmetics is not monetized and is reported as a separate in-game asset class.

### #6 — `F3-02` (22/25 · Evidence: 5/5 · Vector N) — Third-Party AppsFlyer S2S (`limit_ad_tracking=False`) and Twitch/AFK Data Transmission Without a Consent Gate on the Windows PC Client
- **Classification:** Priority Finding | **Evidence Level:** Statically Proven Beyond Doubt (Complete 6-Stage Python→HTTP Chain)
- **Key Metric:** `limit_ad_tracking=False (hardcoded); impPrivacy iOS-only`
- **Why It Matters:** `impPrivacy.get_privacy_status()` exits early on Windows PC and logs `"get_privacy_status is only useful for ios"`. Meanwhile, `AppsFlyerReporter` transmits a local hidden device identifier (`DEVICE_ID_FILE_TEMP`), GPU name, public IP, and purchase amounts (`af_revenue`/`af_currency`) with a hardcoded `limit_ad_tracking=False` directly to the AppsFlyer S2S endpoint; `TwitchReporter` reports events to `https://api.thisisafk.com/partners/events`.
- **Corroborating Files:** `unisdk_helper/platform_manager/AppsflyerReporter.pyc`, `unisdk_helper/gamereleated_members/impPrivacy.pyc`, `unisdk_helper/platform_manager/TwitchReporter.pyc`, `game_common/helper/TiktokHelper.pyc`
- **Call / Data Chain:** `AppsFlyerReporter.report_event() -> _need_report() [_white_channels check only] -> _send_request() [device_ids, GPU=_gpu_name, _ip, af_revenue, af_currency, limit_ad_tracking=False] -> HMAC-SHA256 -> HTTPS POST https://events.appsflyer.com/v1.0/s2s/{first_open|session|inapp}/app/...`
- **Remaining Open Question:** Which PC channels are covered by `_white_channels` per country/channel in live sessions, and whether the first-launch EULA/UniSDK WebView consent flow blocks this call beforehand, require dynamic network monitoring.

### #7 — `F3-06` (22/25 · Evidence: 5/5 · Vector H) — Dual-Layer Player Marketplace Fees (13% Energy Link / 9% Crystgin), 5% Durability Loss, and CBG 30-Day Resale Lock
- **Classification:** Priority Finding | **Evidence Level:** Statically Proven Beyond Doubt (Complete Marketplace Parameters)
- **Key Metric:** `13.0% EL (1% listing + 12% sale); 9.0% Crystgin (1% + 8%)`
- **Why It Matters:** On Market Center, sellers lose a combined 13% on Energy Link sales (1% upfront listing fee + 12% transaction fee = 87% net); on Crystgin trades, the combined cut is 1% + 8% = 9% (91% net). Listing equipment inflicts a 5% durability reduction (minimum 20%). NetEase CBG (Treasure Room) covers only 191 items, enforces a Lv 30 + 7-day prerequisite, and applies a 30-day post-purchase resale lock.
- **Corroborating Files:** `game_common/data/marketplace_param_data.pyc`, `game_common/data/marketplace_wtb_param_data.pyc`, `game_common/data/cbg_global_params.pyc`, `game_common/data/cbg_item_data.pyc`
- **Call / Data Chain:** `marketplace_param_data[marketcenter_put_on_storage_fee_percent=100 bps + marketcenter_trade_fee_percent_v2=1200/800 bps]; durability_rate_reduction_value=500 (5%); cbg_buy_item_binding_time=30 days`
- **Remaining Open Question:** Which scenarios on global servers have Crystgin (`1004`) P2P marketplace trading enabled is controlled by a server switch (`marketcenter_money_type`).

### #8 — `F3-07` (22/25 · Evidence: 5/5 · Vector G) — Economy and Salvage Bottleneck: 12.18% Mean (7.69% Median) Salvage Return Across 747 Items, 0% Energy Link Refund on Q5 Mod Dismantling, and 4x Escalating Mod Reroll Costs
- **Classification:** Priority Finding | **Evidence Level:** Statically Proven Beyond Doubt (747 Craft/Salvage + 72 Mod + 70 Reroll Records)
- **Key Metric:** `Median 7.69% (Mean 12.18%) salvage; Q5 Mod: 0% EL, 70% Parts; 4x Reroll`
- **Why It Matters:** In 746 of 747 matched items, salvage recovery is below 50% (median 7.69%). Upgrading a Legendary (Q5/Q6) Mod to +6 requires 57,000 Energy Link and 990 Mod Parts; dismantling destroys 100% of the Energy Link and 30% of the Mod Parts. Q5 sub-attribute reroll cost escalates 4x from 30 on attempt 1 to 120 Sand of Creation on attempt 7, and Sun/Lunar sub-attribute rerolls are capped at 1.
- **Corroborating Files:** `game_common/data/forge_data.pyc`, `game_common/data/item_forge_dis_data.pyc`, `game_common/data/mod_enhance_data.pyc`, `game_common/data/mod_entry_reroll_consume_data.pyc`, `game_common/data/mod_sys_const_data.pyc`
- **Call / Data Chain:** `forge_data[cost_item_list] vs item_forge_dis_data[breaked_output_item_list]; mod_enhance_data[(type,5,1..6)] -> 57000 EL (0% refund), 990 Mod Parts (693 = 70% refund); mod_entry_reroll_consume_data -> 30..120 Sand of Creation`
- **Remaining Open Question:** Server-side mid-season refund events are not fixed in local static tables.

### #9 — `F3-09` (22/25 · Evidence: 5/5 · Vector TEST-3) — TEST 3 Re-Evaluation and Prior Finding Correction: `store_single_item_price_data` (251/478) Is a Bundle Deduction Table; 374/720 Items in `store_data` Are Discounted for Their Entire Sale Window
- **Classification:** Prior Finding Correction / Evidence Strengthening | **Evidence Level:** Statically Proven Beyond Doubt (Bytecode Caller Analysis + Time-Window Classification)
- **Key Metric:** `372 Cat-A + 2 Cat-E = 374/720 full-duration; 137/720 genuine pre-discount full price; 251/478 bundle deduction table`
- **Why It Matters:** The `store_single_item_price_data` (`251/478`) table, mistaken in Phase 2 for direct storefront discounts, has only ONE caller in the client (`impSysStore.get_gift_minus_price`), where it computes price deductions for already-owned items inside a bundle (corrected). Among 720 discounted entries in `store_data`, 372 items (Cat A) are discounted for 100% of their entire sale lifetime, 2 items (Cat E) are indefinitely discounted, and 124 items (Cat B) are discounted for 365+ days, whereas 137 items (Cat D) have a genuine pre-discount full-price period in the database.
- **Corroborating Files:** `game_common/data/store_data.pyc`, `game_common/data/store_single_item_price_data.pyc`, `entities/clientavatar_members/impSysStore.pyc::get_gift_minus_price`
- **Call / Data Chain:** `impSysStore.get_gift_minus_price(goods_id) -> store_single_item_price_data[sub_item_no]["discount_price" if discount else "price"]`
- **Remaining Open Question:** Local client files do not contain historical live sales/price logs (historical transaction logs); therefore, whether an item was sold at full price in an earlier patch cannot be conclusively proved.

### #10 — `F3-10` (21/25 · Evidence: 5/5 · Vector TEST-2) — TEST 2 Re-Evaluation: 448 of 794 Drop Limits Are One-Time Quest/Unlock Locks, Only 198 Are Active-Linked Recurring Farm Limits (`cycle_type` 0=min, 1=day)
- **Classification:** Prior Finding Correction / Evidence Strengthening | **Evidence Level:** Statically Proven Beyond Doubt (1,102 Rules + `ModDataHelper` Bytecode)
- **Key Metric:** `198 active+linked recurring (189 reachable, 9 unreachable); 448 one-time locks; 47 expired`
- **Why It Matters:** Not all 794 rules are actual farm limits: 448 are one-time (`cap=1`, `len=99999/999999`) quest/reward locks, 47 have expired, and 124 are unlinked in client reward tables. The number of genuinely active, item-linked, periodically resetting farm limits is 198 (189 practically reachable in normal play). Of the 794 rules, 360 are account-shared and 434 are character-scoped; 214 carry a `bless` mechanic, and `25/794` (`246` across all `1,102`) carry exponential `half_rate` decay.
- **Corroborating Files:** `game_common/data/gift_player_drop_rule_data.pyc`, `client_data/gift_drop_normal_data_client.pyc`, `client_data/gift_drop_rare_data_client.pyc`, `game_common/Mod/ModDataHelper.pyc::get_mod_v2_shiny_chest_remain_time`
- **Call / Data Chain:** `ModDataHelper.get_mod_v2_shiny_chest_remain_time() -> cycle = (60 if cycle_type==0 else 86400) * cycle_length; account_player_endows if is_account_shared else player_endows`
- **Remaining Open Question:** Whether the 124 rules not linked to client tables are used by server-side events cannot be verified from local files.

## 3. All Phase 3 Findings Prioritization and Scoring Matrix (§29)

> [!IMPORTANT]
> **Prohibition Against Evidence Inflation (§29):** A high economic impact score never elevates the technical evidence level. For example, `F3-08` (Hotfix/Recommendation infrastructure, Economic=4, Evidence=3) and `F3-11` (Bot matchmaking, Evidence=2) are explicitly kept in the **"Hypothesis Requiring Urgent Investigation"** category.

| Rank | ID | Vector | Category | Economic (0-5) | Scope (0-5) | Disclosure Gap (0-5) | Technical Evidence (0-5) | Reproducibility (0-5) | Total (/25) | Key Metric |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | `F3-01` | `P` | Priority Finding | 5 | 4 | 5 | 5 | 5 | **24** | `3.720% -> 0.1038% (35.85x drop)` |
| 2 | `F3-03` | `J` | Priority Finding | 4 | 5 | 4 | 5 | 5 | **23** | `0.4x (-60% XP, Lv 41-50 Type 3); 371.96-450.42 day Flash Sale` |
| 3 | `F3-04` | `I` | Priority Finding | 3 | 5 | 5 | 5 | 5 | **23** | `69:1 (Pool 3), 42:1 (Pool 1), 38:1 (Pool 2), 34:1 (Pool 4)` |
| 4 | `F3-05` | `R` | Priority Finding | 4 | 4 | 5 | 5 | 5 | **23** | `19/130 bundles (max +34.2%: 5340 vs 3980 Crystgin)` |
| 5 | `F3-13` | `TEST-5` | Priority Finding | 5 | 4 | 4 | 5 | 5 | **23** | `14.53-20.23 Crystgin (14.5%-20.2% liquid return per 100 spent)` |
| 6 | `F3-02` | `N` | Priority Finding | 2 | 5 | 5 | 5 | 5 | **22** | `limit_ad_tracking=False (hardcoded); impPrivacy iOS-only` |
| 7 | `F3-06` | `H` | Priority Finding | 4 | 5 | 3 | 5 | 5 | **22** | `13.0% EL (1% listing + 12% sale); 9.0% Crystgin (1% + 8%)` |
| 8 | `F3-07` | `G` | Priority Finding | 4 | 5 | 3 | 5 | 5 | **22** | `Median 7.69% (Mean 12.18%) salvage; Q5 Mod: 0% EL, 70% Parts; 4x Reroll` |
| 9 | `F3-09` | `TEST-3` | Prior Finding Correction / Evidence Strengthening | 4 | 4 | 4 | 5 | 5 | **22** | `372 Cat-A + 2 Cat-E = 374/720 full-duration; 137/720 genuine pre-discount full price; 251/478 bundle deduction table` |
| 10 | `F3-10` | `TEST-2` | Prior Finding Correction / Evidence Strengthening | 3 | 4 | 4 | 5 | 5 | **21** | `198 active+linked recurring (189 reachable, 9 unreachable); 448 one-time locks; 47 expired` |
| 11 | `F3-15` | `O` | Technically Verified Secondary Finding | 3 | 5 | 3 | 5 | 5 | **21** | `29,588 transfer-point items; 7,307 overflow-converted; Mail: 24h / 30h / 720h / unlimited` |
| 12 | `F3-08` | `M` | Hypothesis Requiring Urgent Investigation | 4 | 5 | 4 | 3 | 5 | **21** | `HotfixHelper (replace_func + update_data); 356 flag/gray modules` |
| 13 | `F3-12` | `TEST-4` | Priority Finding | 1 | 5 | 4 | 5 | 5 | **20** | `12+ categories (MAC, IPv4/6, UDID, IMEI/OAID/CAID, GPU/CPU, C:\ Disk, SteamID, ISP)` |
| 14 | `F3-14` | `G` | Prior Finding Correction / Evidence Strengthening | 3 | 5 | 2 | 5 | 5 | **20** | `141 currencies; 1001=Starchrom (correction), 2004=Energy Link (1:1 Astral Sand)` |
| 15 | `F3-18` | `N` | Technically Verified Secondary Finding | 1 | 5 | 3 | 5 | 5 | **19** | `208 files, 19 UniSDK modules, CEF Chromium 109.0.5414.120, OpenSSL 1.0.0d` |
| 16 | `F3-17` | `L` | Technically Verified Secondary Finding | 3 | 3 | 2 | 5 | 5 | **18** | `8-17 AI bases (pop 0-999); Devil death: +150% drop; PvP Deviation: 0.63x` |
| 17 | `F3-16` | `K` | Technically Verified Secondary Finding | 2 | 5 | 2 | 4 | 5 | **18** | `0.441x - 3.11x max_hp (337 scenario adjustments + 3,825 difficulty prototypes)` |
| 18 | `F3-11` | `TEST-1` | Hypothesis Requiring Urgent Investigation | 2 | 4 | 4 | 2 | 5 | **17** | `3,114 EU + 3,105 CN bot profiles & 120/180s config; 0 client calls` |

## 4. Summary of Mandatory Evidence-Strengthening Tests (§17)

### TEST 1 — Bot and Matchmaking Mechanics (6-Layer Separation)
| Layer | Static Status | Evidence / Findings |
|---|---|---|
| 1. Existence of bot profiles | **PROVEN** | `dummy_player_info_data.pyc` contains **3,114 EU** and **3,105 CN** fake profiles; `DummyUidHelper.batch_get_dummy_config_id` (`region_dummy_uid_data`) is present. |
| 2. Reservation of bot usernames | **PROVEN** | `pvp_robot_name_lib.pyc` -> `game_common/utility.pyc::check_uds_robot_name` separates bot names from player naming. |
| 3. Existence of bot matchmaking timer | **PROVEN (Config)** | `matching_room_parameters_data.pyc`: `time_trigger_for_robot_matching=120/180` sec, `rounds_consecutive_lose_triggered_protection=1/2/4`, `score_default=800/1200`. |
| 4. Actual match creation code assigning bots | **UNPROVEN (Server)** | Across all `11,832` client `.pyc` files, there are **0** functions reading `time_trigger_for_robot_matching`, `rounds_consecutive_lose_triggered_protection`, or `dummy_player_info_data`. The client (`impRoomMatchAvatar.pyc`, `CompRoomMatch.pyc`) only sends `req_match_room` and handles `match_room_info_sync`. |
| 5. Disguising bots as real players | **UNPROVEN (Server)** | No masking call deliberately hiding a bot flag was statically found in client UI code (`0` client calls for `is_robot`/`is_dummy_player`). |
| 6. Performance-based dynamic matchmaking | **UNPROVEN (Server)** | Although the losing-streak protection parameter exists in the table, the matchmaking engine runs entirely on the server; live activation cannot be proved via static analysis. |

### TEST 2 — Detailed Breakdown of the 794 Drop Limits
`gift_player_drop_rule_data.pyc` contains **1,102** total rules, of which **794** satisfy `cycle_num < 999999` or `max_cycle_num > 0`. However, not all 794 entries are genuine recurring farm limits:

- **Active vs. Expired (as of 2026-12-08):** **747** active, **47** expired (`expired_time < 2026-12-08`), **0** future-dated.
- **Item/Reward Linkage:** **670** rules are linked to actual rewards in `gift_drop_normal/rare_data_client.pyc`; **124** rules are unlinked in client reward tables (server-side or legacy/residual). **630** rules are both active and linked.
- **One-Time Locks vs. Genuine Recurring Limits:** **448** rules are one-time quest/reward locks (`type=1, len=99999, cap=1`: 221; `len=999999, cap=1`: 203; `len=999, cap=1`: 14). The number of genuinely **active + linked + recurring** farm limits is **198** (**189** practically reachable in normal gameplay, **9** practically unreachable due to low drop probability / high cap).
- **Account vs. Character Scope & Mechanics:** **360** rules are account-shared (`is_account_shared=True` -> `account_player_endows`), **434** rules are character-scoped (`player_endows`); **214** rules include the `bless` mechanic, and **25/794** (**246** across all 1,102) feature exponential `half_rate > 0` probability decay (`prob *= (1-half_rate)**half_times -> 1e-06`).
- **`cycle_type` Unit Proof:** Bytecode of `game_common/Mod/ModDataHelper.pyc::get_mod_v2_shiny_chest_remain_time` establishes definitively: `cycle_type == 0` is **minutes** (`60 * cycle_length`, 162 rules), and `cycle_type == 1` is **days** (`86400 * cycle_length`, 632 rules).

### TEST 3 — Re-Audit of Fake Discounts and Historical Pricing (Important Correction)
- **Correction to Prior Phase 2 Finding (`store_single_item_price_data.pyc`, 251/478):** Across the entire client, the **ONLY** caller of this table is `entities/clientavatar_members/impSysStore.pyc::get_gift_minus_price`. This table is NOT a direct storefront strikethrough discount table; when a player already owns one of the items in a bundle, it is used to deduct `discount_price` (when the bundle is discounted) or `price` (when at full price) from the bundle total.
- **Recalculation of `store_data.pyc` (`720` items with `sale_rate < 1.0`; `719` priced in `1004` Crystgin, `1` in `2014`):**
  - **Cat A (`372` items, all `1004` Crystgin):** Finite sale window (`enable_start` and `enable_end` defined) AND the discount covers **100%** of the entire sale lifetime (never listed at full price in this database snapshot).
  - **Cat E (`2` items):** `rate_start=0` and `rate_end=0` -> permanent discount with no end date.
  - **Cat B (`124` items):** Discount lasting `>365` days on a permanent shelf (`enable_end=NONE`) (reverts to full price after expiration).
  - **Cat D (`137` items):** `rate_start > enable_start + 1 day` -> **contains a genuine pre-discount full-price period in the database.**
  - **Cat C (`21` items):** Launch discount of `<=365` days on a permanent shelf; **Cat F (`64` items):** Partial-duration discount within a finite sale window.
- **Absence of Historical Sales Records (Explicit Disclosure):** Local client files contain only the current configuration snapshot (and the base vs. patch delta in Vector P); historical live-store transaction/price records (historical sales ledger) do not exist locally.

### TEST 4 — Telemetry and Data Transmission (6-Stage Chain Summary)
The full 6-stage table and Mermaid diagram are in `audit_player_data_flow.md`. Summary chains:
1. **NetEase DRPF:** `Win32/UniSDK -> impDrpf._get_base_drpf_common_info() / _get_player_drpf_common_info() -> impDrpf._drpf_common() -> SocialPlatform.channel_drpf() -> ChannelBase.channel_drpf() [_add_drpf_special_fields + json.dumps] -> unisdk.DRPF(json_str) -> [NATIVE C++ BOUNDARY: NtUniSdkBase.dll -> https://drpf-{gameid}.proxima.nie.{easebar|netease}.com]`. *Distinction:* `FPS_EXCEPT_KEYS` strips MAC/ISP/IMEI/VIP fields from high-frequency FPS logs; `ShoppingMallLog.send_recommend_log` whitelists only 7 store fields + 3 mandatory fields (`type, project, source`).
2. **AppsFlyer S2S (Windows PC):** `AppsFlyerReporter.report_event() -> _need_report() [_white_channels only; no PC consent gate] -> _send_request() [device_ids, GPU=_gpu_name, _ip, af_revenue, af_currency, limit_ad_tracking=False] -> HMAC-SHA256 -> HTTPS POST https://events.appsflyer.com/v1.0/s2s/...`.
3. **Twitch / AFK Partner Attribution:** `TwitchReporter.do_report() -> json.dumps({request_id, streamer, event, game, username, currency, value}) -> curl.async_http_post -> https://api.thisisafk.com/partners/events`.
4. **Store Big Data Recommender:** `MallBigDataHelper._create_request() -> SimpleAsyncHTTPClient2 -> POST https://h73na-udataresys-extranet.nie.easebar.com/recommender/play` (all embedded tokens have been redacted).

### TEST 5 — Multi-Asset Expected Value (EV) Summary
Detailed mathematical distributions are in `audit_probability_models.md`. No fabricated monetary prices were assigned to unpriced cosmetics:

| Pack / Box | Cost | Pity | Permanent Crystgin EV | Time-Limited T-Crystgin EV | Ingot (`20001`) EV | Total Liquid EV (@160 / @80) | Relic (`20002`) EV | Spend-Gated Coupon Probability |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `37570071` Black Friday Special Pack | 100 Crystgin | 20 | 9.70 | 0.00 | 0.06585 | **20.23** / 14.97 | 0.00 | 27.0% (300–500 extra spend) |
| `37570177` Lightforge Lucky Bag | 100 Crystgin | 20 | 4.89 | 0.00 | 0.06026 | **14.53** / 9.71 | 0.42 | 14.0% (300–500 extra spend) |
| `37570258` Limited-time Return Lucky Bag | 100 Crystgin | 20 | 0.00 | 8.12 | 0.06988 | **19.30*** / 13.71* | 0.32 | 27.0% (300–500 extra spend) |
| `37570343` Surprise Lucky Gift Box (corrected) | Special/Event | 0 | 0.00 | 0.00 | 0.00400 | **0.64** / 0.32 | 0.00 | Cosmetic / Token weighted |
| `37520001` SkinTimeBox | Box | — | — | — | — | 2% permanent / 98% rental | — | 2.12 days EV/box (~21.2 boxes = 45 days) |

*Note: The `8.12` figure inside `37570258` is not permanent Crystgin, but **time-limited T-Crystgin** (`1005`, `is_limit_time=True`); permanent Ingot-only liquid value is `11.18` (@160) / `5.59` (@80) Crystgin.*

## 5. Vectors G–R Synthesis and Displayed Value vs. Actual Value Classification (§18–§28)

- **Vector G (Economy Map):** `141` currencies decoded (`1001=Starchrom`, `2004=Energy Link -> 1:1 Astral Sand`, `1005=T-Crystgin` time-limited). Across 747 items, salvage/dismantle recovery has a median of **7.69%** (mean **12.18%**). Q5 Mod dismantling refunds **0%** Energy Link and **70%** Mod Parts. Details: `audit_economy_map.md`.
- **Vector H (Marketplace & CBG):** Market Center and WTB fees total **13%** for Energy Link (1% upfront listing + 12% sale = **87%** seller net) and **9%** for Crystgin (1% + 8% = **91%** net). Listing equipment incurs a **5%** durability penalty. CBG (Treasure Room) covers `191` items, enforces Lv 30 + 7-day requirements, and imposes a **30-day** post-purchase resale lock. Details: `audit_economy_map.md`.
- **Vector I (Crafting, Mod, Deviation Probabilities):** In Deviation trait pools, negative traits are weighted **34x–69x** higher (57.7%–94.4%). Q5 Mod sub-attribute reroll cost rises **30 → 120** (4x); Sun/Lunar reroll limit is **1**. In the Mod Conversion table (`mod_level_lib_data 5201–5208`), disclosed Epic probabilities match or favor the player (`5203`: 40% stated vs. 48.03% actual; however, the highest combination `[4,3,3,2]` is only `0.787%`). Details: `audit_probability_models.md`.
- **Vectors J & O (Season, Battle Pass, Asset Protection):** BP Lv 1–60 = `29,500 XP` (extended to Lv 200 = `99,500 XP` in newer seasons); `battle_pass_exp_control_data` throttles XP across Lv 21–50 by **0.6x / 0.5x / 0.4x**. Across all 6 seasons, the "Luxurious Edition Flash Sale" lasts **371.96–450.42 days**. `113` tables use `timezone_related=True` / `fix_gmt8`. Mail retention: Type 5 (`24h`), Type 6 (`30h`), Types 1/4 (`720h`), Types 2/3 (`-1` unlimited). `29,588` items are subject to Eternaland transfer points and `7,307` items to bag-overflow conversion. Details: `audit_season_progression.md`.
- **Vectors K & L (PvE & PvP / RaidZone):** Cross-scenario enemy HP multipliers span **0.441x–3.11x** (`337` entries); Public Events have 6 tiers (`reward_level_0..5`). In PvP, blueprint stars (`0.6` / `0.0` in mode 3), rarity (`0.8–1.0`), and Deviations (`0.63x`) are compressed; Devil chaos death incurs a +150% drop penalty. AI robot bases come from 52 fixed templates and spawn **8–17** instances based on server age × population.
- **Vectors M & N (A/B Testing & Third-Party SDKs):** `356` flag/gray modules (`159` infrastructure/hotfix, `42` offer/cohort, `5` recommendation/UDS); `HotfixHelper.pyc` can modify code and data tables without a client update. `208` local binaries/configs and `19` UniSDK modules were inventoried; on PC, `AppsFlyerReporter` transmits S2S events with `limit_ad_tracking=False` without a consent gate; embedded `libcef.dll` (Chromium 109) and `cc_bin/libeay32.dll` (OpenSSL 1.0.0d) are EOL versions. Details: `audit_player_data_flow.md`.
- **Vector P (Base vs. Patch Diff):** `Documents/script.npk` (`versionPackage=2464723`) contains `2,342` files (`41` added, `827` modified, `1,474` identical); `538` data tables and `81` code modules differ. Most critical change: adding the new `330003` suppression rule to Pool 29 `(29,15)` Lightforge Gem, dropping Draw-1 odds from **`3.720% → 0.1038%`** (a **35.85x** reduction). Details: `audit_version_diff.md`.

### Vector R — Displayed Value vs. Actual Value Cross-Classification Table (§28)

| Examined Comparison | Classification (§28 Taxonomy) | Verified Metric |
|---|---|---|
| Store bundle list price vs. sum of individual components (19/130 bundles) | **Numerical discrepancy / Technically accurate yet economically potentially misleading presentation** | `19/130 bundles (+12.5% to +34.2% inflated reference price)` |
| Battle Pass Luxurious Edition "Flash Sale" duration (6/6 seasons) | **Misleading impression caused by visual presentation** | `371.96–450.42 days (12–15 month "Flash Sale")` |
| Pool 29 Lightforge Gem early-draw suppression via patch (330003) | **Numerical discrepancy / Incomplete disclosure** | `Draw 1: 3.720% -> 0.1038% (35.85x drop)` |
| Deviation trait pool weight distribution (Pools 1–4) | **Incomplete disclosure** | `Negative traits weighted 34x–69x higher (57.7%–94.4%)` |
| Battle Pass Lv 21–50 XP multiplier reduction (`battle_pass_exp_control_data`) | **Incomplete disclosure** | `0.6x / 0.5x / 0.4x stepped XP throttling` |
| Timed store discounts (374/720 discounted across entire sale window) | **Misleading impression caused by visual presentation / Insufficient data (no historical sales log)** | `372 Cat-A + 2 Cat-E (however 137 Cat-D contain genuine full-price periods)` |
| 100-Crystgin Lucky Bags (37570071 / 177 / 258) | **Technically accurate yet economically potentially misleading presentation** | `Liquid EV 14.53–20.23 Crystgin + 14%–27% spend-gated coupons` |
| SkinTimeBox (37520001) cosmetic permanence | **Ambiguous disclosure / Technically accurate yet economically potentially misleading** | `2% permanent, 98% rental (2.12 days EV/box -> 45-day threshold ~21.2 boxes)` |
| Mod Conversion (`mod_level_lib_data 5201–5208`) disclosed vs. actual % | **Verified / Player-favorable or consistent presentation** | `5201: 20% vs 19.86%; 5202: 30% vs 30.25%; 5203: 40% vs 48.03% (+8.03%)` |
| Salvage & Q5 Mod Dismantling vs. Crafting/Upgrade Cost | **Incomplete disclosure** | `747 items median 7.69% recovery; Q5 Mod: 0% EL, 70% Parts` |
| Server-side bot match injection and dynamic A/B pricing claims | **Unverifiable claim due to insufficient data** | `0 live calls in client / server execution cannot be observed offline` |

## 6. Summary of Unknowns and Static Analysis Boundaries (§32)

All mechanisms that cannot be established conclusively through static client analysis (server-side bot matchmaking, live `HotfixHelper` payloads, historical store sales logs, `NtUniSdkBase.dll` native HTTP bodies, dynamic party boss HP scaling, server-side chargeback/rollback thresholds) are documented in full in `audit_unverified_claims.md`.
