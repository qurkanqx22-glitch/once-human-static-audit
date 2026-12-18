# ONCE HUMAN — PHASE 3 AUDIT REASSESSMENT AND 10-ITEM CORRECTIONS REPORT

> [!IMPORTANT]
> **Integrity and Isolation Principle:** This report was created inside an independent `part3_corrections/` folder **without overwriting any** of the existing Phase 3 files (`ONCE_HUMAN_DEEP_AUDIT_PART3.md` and its sub-reports). For each item, the erroneous/incomplete statement from the previous report, raw source tables and functions, original records, corrected mathematical calculation, and evidence level are documented in full.

## 0. Summary Corrections Table (10 Items)

| ID | Item | Error Severity | Previous Phase 3 Statement | Corrected Result | Evidence Level |
|---|---:|---|---|---|---|
| `C01` | 1 | **Medium (Arithmetic / Set Intersection Reporting Error)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-10 / Test 2): For 794 rules, 448 one-time, 47 expired, 124 unlinked... | `MECE total = 47 + 103 + 14 + 432 + 198 = 794 (overlap excess of 23 resolved)` | Statically Proven with Certainty (Full Set Partition) |
| `C02` | 2 | **High (+21.5% Deviation in Expected Cost)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md & audit_probability_models.md: Based on 2.12 days/box rental EV, reaching the 45-day threshold... | `Temporary EV=2.12 days (conditional 2.1633); Total EV incl. permanent=3.02 day-equivalents; Exact E[N]=17.4749 boxes (349.50 Crystgin), 34.95% direct permanent` | Statically Proven with Certainty (Analytical DP + PMF + 200k MC) |
| `C03` | 3 | **Medium-High (Over-Interpretation Risk in Live History Claim)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-01) & audit_version_diff.md: Pool 29 (29,15) change was described as "retroactively..." | `Base-vs-Patch=35.85x (3.7200%->0.1038%); Official 7.00%-vs-Patch=67.47x (Pity-20 effective 6.9518% -> 67.00x); Base live activation cannot be proven` | Static Archive Diff Proven (35.85x & 67.47x); Base Live Activation Unverifiable |
| `C04` | 4 | **Medium-High (Misinterpretation of 0-Weight Shiny Traits & Multi-Draw Effect)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-04) & audit_probability_models.md: Raw 34:1–69:1 weight ratios were presented directly... | `Pool 3: k=1 69.00x -> k=2 55.88x -> k=3 41.48x; 9/11 Pool-4 weight=0 traits reside in separate deviation_skin_config_data table` | Pool Weights & Shiny Table Proven; Server Multi-Slot / Exclusion Algorithm Unverifiable |
| `C05` | 5 | **High (Misclassification of impPrivacy & Overclaim of Consent Violation)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-02) & audit_player_data_flow.md: The impPrivacy.get_privacy_status() function... | `impPrivacy=iOS OS permissions (corrected); impCMP iOS-gating; PC EULA=NtUniSdkProtocol; AF _white_channels=4 channels + limit_ad_tracking=False (legal violation cannot be statically proven)` | Python Call Chain Proven; Legal Consent Violation and Live Channel/Native Behavior Unverifiable |
| `C06` | 6 | **Critical (15 of 19 Bundles Misclassified / Wrong Table Reference)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-05) & audit_probability_models.md: In 19/130 bundles, list price exceeded component... | `Actual inflated CAT1=4 SKUs / 3 bundles (max +11.92%); 7 SKUs false positives; 8 SKUs CAT2 (contain non-standalone components)` | Statically Proven with Certainty (130 Bundles x All Components Cross-Check) |
| `C07` | 7 | **Critical (Apples-to-Oranges Comparison and Multi-Recipe Overwrite Error)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-07) & audit_economy_map.md: Across 747 items, mean salvage return rate was... | `Exact same material set (n=61): Median 32.00%, Mean 29.68% (single n=23: median 25.00%); 1,633 disjoint + 494 mixed items cannot be compared by unit percentage` | Statically Proven with Certainty (Full 2,223-Item Decomposition) |
| `C08` | 8 | **Critical (Adding Refunded Deposit to Permanent Commission)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-06) & audit_economy_map.md: On Market Center and WTB, sellers paid 1% upfront list... | `Net fee on successful sale=12% EL / 8% Crystgin (1% deposit refunded); cancel=1% penalty; relist=0% extra; 1–8 EL/unit stacks incur 12.5%–100% effective fee` | Statically Proven with Certainty (Bytecode + Official In-Game Rules + Mail Template) |
| `C09` | 9 | **Medium-High (Incomplete Scenario 1001 Definition and Server-Side Table Certainty)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-03) & audit_season_progression.md: season_list=[1001] was referred to only as "novice scenario..." | `1001=Evolution's Call (not Novice only); rule_info 1=Crafting/2=Combat/3=Other; battle_pass_exp_control_data=0 client calls (server mapping unverifiable)` | Table Values & Scenario 1001 Proven; Type 1/2/3 Server Mapping Unverifiable |
| `C10` | 10 | **Medium (Lack of Scope Transparency)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md: "All 11,832 .pyc modules were scanned" did not state this represents out of total in raw script.npk... | `P2=9,929 (9.83%) + P3_extra=1,903 (0 overlap) = 11,832 (11.72%) / 100,972 archive .pyc; unextracted=89,140` | Statically Proven with Certainty (Raw NXFN Count) |

---
## 1. (`C01`) Overlap Error of `448 + 47 + 124 + 198 = 817` Across 794 Drop Rules and Mutually Exclusive (MECE) Classification
- **Erroneous Statement in Previous Report:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-10 / Test 2): For the 794 rules, the counts of 448 one-time, 47 expired, 124 unlinked, and 198 active-linked recurring rules were presented together, without stating that their sum is 817 and that they are overlapping marginal counts.
- **Source Table / Function:** `game_common/data/gift_player_drop_rule_data.pyc (1,102 records; 794 capped)`, `client_data/gift_drop_normal_data_client.pyc (rule_lst)`, `client_data/gift_drop_rare_data_client.pyc (rule_lst)`, `p3_tests_1_to_5.py (lines 170–209)`
- **Evidence Level:** Statically Proven with Certainty (Full Set Partition)

### 1.1 Inclusion-Exclusion Proof of the `448 + 47 + 124 + 198 = 817` Excess (23 Records)
In the Phase 3 script (`p3_tests_1_to_5.py` lines 170–209), the flags `expired` ($|E|=47$), `unlinked` ($|U|=124$), and `one_time` ($|O|=448$, defined as `(cycle_length >= 365 and cycle_num <= 2) or (cycle_type == 1 and cycle_length >= 999)`) were summed as **overlapping marginal counts across all 794 rules**; only `recurring_active_linked` ($198$) was kept disjoint from the intersections.

| Cell (`expired`, `unlinked`, `one_time`) | Description | Rule Count | Times Counted in Phase 3 Sum |
|---|---|---:|---:|
| `(0, 0, 0)` | Active + Linked + Recurring | **198** | 1 time (`198`) |
| `(0, 0, 1)` | Active + Linked + One-Time | **432** | 1 time (`448`) |
| `(0, 1, 0)` | Active + Unlinked + Recurring | **103** | 1 time (`124`) |
| `(0, 1, 1)` | Active + Unlinked + One-Time | **14** | **2 times** (`124` & `448`) |
| `(1, 0, 0)` | Expired + Linked + Recurring | **40** | 1 time (`47`) |
| `(1, 0, 1)` | Expired + Linked + One-Time | **0** | — |
| `(1, 1, 0)` | Expired + Unlinked + Recurring | **5** | **2 times** (`47` & `124`) |
| `(1, 1, 1)` | Expired + Unlinked + One-Time | **2** | **3 times** (`47`, `124` & `448`) |
| **TOTAL** | **All Capped Drop Rules** | **794** | **`817` (`+23` excess = `19×1 + 2×2`)** |

Inclusion-Exclusion verification: with $|E \cap U| = 7$, $|E \cap O| = 2$, $|U \cap O| = 16$, and $|E \cap U \cap O| = 2$:

$$|E \cup U \cup O| = 47 + 124 + 448 - (7 + 2 + 16) + 2 = 596, \qquad 596 + 198 = 794$$

### 1.2 New Mutually Exclusive, Collectively Exhaustive (MECE) 5-Class Table (Total = `794`)
| MECE Class | Rule Count | Share (%) | Sub-Details |
|---|---:|---:|---|
| **1. Expired (`expired = 1`)** | **47** | 5.92% | `40` linked recurring, `5` unlinked recurring, `2` unlinked one-time |
| **2. Active & Unlinked Recurring (`0, 1, 0`)** | **103** | 12.97% | No match in client `gift_drop_*` tables (server-side / residual) |
| **3. Active & Unlinked One-Time (`0, 1, 1`)** | **14** | 1.76% | One-time rules not linked to client drop tables |
| **4. Active & Linked One-Time (`0, 0, 1`)** | **432** | 54.41% | Quest/unlock gates (not recurring farm caps) |
| **5. Active & Linked Recurring (`0, 0, 0`)** | **198** | 24.94% | Genuine recurring farm caps (**189** practically reachable, **9** unreachable) |
| **TOTAL (0 Overlap)** | **794** | **100.00%** | Remaining `308` of `1,102` total rules are unlimited (`cycle_num = 999999`) |

---
## 2. (`C02`) Correction of SkinTimeBox (37520001) Expected Value (EV) Calculation via Markov Chain / DP
- **Erroneous Statement in Previous Report:** ONCE_HUMAN_DEEP_AUDIT_PART3.md & audit_probability_models.md: Using the 2.12 days/box rental EV, it was stated that reaching the 45-day threshold required 45 / 2.12 ≈ 21.23 boxes; early termination from the 2% direct permanent drop probability was omitted.
- **Source Table / Function:** `game_common/data/skin_time_box_info_data.pyc[37520001]`, `game_common/data/store_data.pyc[110200001]`
- **Original Raw Record:** `skin_time_box_info_data[37520001]`: `max_days = 45`, `max_buy = 10`, `probability_info = [['Permanent', '2%'], ['7 days', '10%'], ['3 days', '27%'], ['1 day', '61%']]`. `store_data[110200001]`: `coin_num = 20`, `coin_type = 1004` (`20` Crystgin/box).
- **Evidence Level:** Statically Proven with Certainty (Analytical DP + PMF + 200k MC)

### 2.1 Temporary Reward EV vs. Total EV Including 45-Day Permanent and Exact Markov Chain Solution
1. **Expected Value of Temporary (Rental) Duration Rewards Only:**
   - Unconditional rental-day EV per box (including `0`-day contribution of the `2%` permanent outcome):
     $$E[D_{\text{temp}}] = 0.10 \times 7 + 0.27 \times 3 + 0.61 \times 1 = 0.70 + 0.81 + 0.61 = 2.1200 \text{ days/box}$$
   - Conditional rental-day EV given a temporary reward drops: $2.1200 / 0.98 = \mathbf{2.1633}$ **days/box**.
2. **Day-Equivalent Total EV Including the 45-Day Permanent Reward:**
   - Using the mechanical exchange threshold of $45$ day-equivalents for the permanent outfit:
     $$E[D_{\text{total}}] = 0.02 \times 45 + 2.1200 = 0.9000 + 2.1200 = 3.0200 \text{ day-equivalents/box}$$
3. **Exact Absorbing Markov Chain / Dynamic Programming ($d \in \{0, 1, \dots, 44\}$):**
   $$E[N_d] = 1 + 0.61 E[N_{\min(45, d+1)}] + 0.27 E[N_{\min(45, d+3)}] + 0.10 E[N_{\min(45, d+7)}], \qquad E[N_{45}] = 0$$

| Metric | Phase 3 Naive Calculation | Corrected Exact DP / PMF | Independent 200k Monte Carlo |
|---|---:|---:|---:|
| Temporary reward EV (unconditional / conditional) | `2.12` days | **`2.1200`** / **`2.1633`** days | — |
| Day-equivalent EV incl. permanent (`perm = 45d`) | Not computed | **`3.0200`** day-equivalents/box | — |
| **Expected boxes for permanent outfit ($E[N_0]$)** | `21.23` boxes *(erroneous +21.5%)* | **`17.4749` boxes** | **`17.4760` boxes** |
| Expected Crystgin cost (`20` Crystgin/box) | `424.53` Crystgin | **`349.50` Crystgin** | `349.52` Crystgin |
| Probability of finishing via `2%` direct permanent | Not computed | **`34.9499%`** | **`34.883%`** |
| Probability of finishing via `45`-day accumulation | — | **`65.0501%`** | `65.117%` |
| Effective permanent acquisition per box ($1 / E[N_0]$) | — | **`5.7225%`** / box | — |
| Median / P90 / Worst Case | — | **`19`** / **`25`** / **`45`** boxes | — |
| Conditional on `2%` never hitting (conditional DP + overshoot) | `21.23` boxes | **`21.4364` boxes** (`+0.8922` days overshoot) | — |

---
## 3. (`C03`) Lightforge Pool 29: Separating 35.85x (Base-vs-Patch) from 67.47x (Official Disclosure-vs-Patch) and Live History Caveat
- **Erroneous Statement in Previous Report:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-01) & audit_version_diff.md: The Pool 29 (29,15) change was framed as "retroactively suppressed / 35.85x drop"; the uncertainty over whether the base record was ever live for players was under-emphasized and the boundary against the 67.4x official disclosure gap was not separated.
- **Source Table / Function:** `script.npk :: game_common/data/lottery_new_pool_data.pyc[(29,15)]`, `Documents/script.npk (2464723) :: lottery_new_pool_data.pyc[(29,15)] & lucky_draw_weight.pyc[330003]`, `game_common/data/lottery_new_activity_data.pyc[29] & translate_data_en`
- **Original Raw Record:** `script.npk` `(29,15)`: `weight=372`, `weight_rule=0`, pool total `10,000`. `Documents/script.npk (2464723)` `(29,15)`: `weight_rule=330003`, `weight_list[0]=-362` -> `10 / 9,638`. In-game localization (`translate_data_en`): *"1) Lightforge Gems: 7.00% ... Guaranteed 1 Lightforge Gem within 20 openings."*
- **Evidence Level:** Static Archive Diff Proven (35.85x & 67.47x); Base Live Activation Unverifiable

| Comparison Type | Numerator (Reference Rate) | Denominator (Patch 2464723 Draw 1) | Ratio | Static Evidence Scope |
|---|---:|---:|---:|---|
| **A. Base `script.npk` vs. Patch `2464723`** | `3.7200%` (`372/10,000`) | `0.1038%` (`10/9,638`) | **`35.85x`** | Diff between the two local archives is proven; however, **that the Base state was ever active live CANNOT BE PROVEN** |
| **B1. Patch `330003` Pity-20 Effective Rate vs. Draw 1** | `6.9518%` ($1 / 14.3848$) | `0.1038%` (`10/9,638`) | **`67.0x`** | Intra-rule `330003` dynamic suppression (Draw 1 vs. 20-draw average) is proven |
| **B2. Official In-Game Disclosure (`7.00%`) vs. Draw 1** | `7.0000%` (official text) | `0.1038%` (`10/9,638`) | **`67.47x`** | Gap between the displayed overall average (`7.00%`) and actual Draw 1 probability is proven |

> [!CAUTION]
> **Live History Caveat (Explicit Disclosure):** Whether the `(29, 15) weight_rule = 0` record in the base `script.npk` file was ever actually applied to players on live servers **cannot be proven** from local files. It is entirely possible that Pool 29 resided in the base archive as a default/draft (`weight_rule = 0`) prior to launch and was linked to rule `330003` via `Documents/script.npk` (`2464723`) before going live.

---
## 4. (`C04`) Reassessment of Deviation Trait 34–69:1 Weight Skew Under Multi-Draw (Without Replacement), Conditional Pools, and Separate Shiny Pools
- **Erroneous Statement in Previous Report:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-04) & audit_probability_models.md: Raw 34:1–69:1 weight ratios were presented as if they were direct final acquisition probabilities, and the 11 `weight=0` traits in Pool 4 were listed out of context as "0.000% weight."
- **Source Table / Function:** `game_common/data/deviation_quality_drop_data.pyc`, `game_common/data/deviation_quality_data.pyc`, `game_common/data/deviation_skin_config_data.pyc`, `game_common/data/deviation_quality_with_skin_data.pyc`, `game_common/deviation/fusion/FusionResult.pyc::get_fusion_skill_group_weight`
- **Evidence Level:** Pool Weights & Shiny Table Proven; Server Multi-Slot / Exclusion Algorithm Unverifiable

### 4.1 Separate Shiny Pool, Conditional Pools, and Without-Replacement Multi-Trait Selection
1. **Pool 4 `weight = 0` Shiny Traits Defined in a Separate Table:** Out of the `11` special shiny traits appearing with `weight = 0` in Pool 4, **`9`** (`400071, 400092, 400098, 400099, 400100, 400101, 400103, 400106, 400112`) appear directly in **`game_common/data/deviation_skin_config_data.pyc`** as skin/variant-bound traits. Thus, they are not "unobtainable"; they are set to `weight = 0` so they do not drop from the normal random trait pool and are instead granted via a separate variant/skin mechanism.
2. **Conditional Category Pools:** Pool 1 (Gathering), Pool 2 (Production), Pool 3 (Combat), Pool 4 (General/Growth), and Pool 11 (Furniture/Cosmetic) are separate pools bound to different Deviation classes/slots.
3. **Compression of Weight Skew in Without-Replacement Multi-Draw ($k = 1, 2, 3$):** When $k$ traits are drawn without replacement from the same pool, removing a high-weight negative trait on the first draw relatively increases the probability of rare positive traits on subsequent draws:

| Pool | Single-Draw ($k=1$) Ratio (Weight) | $k=2$ Without Replacement (Exact Analytical) | $k=3$ Without Replacement (100k MC) |
|---|---:|---|---|
| **Pool 1 (Gathering)** | **42.0x** (`14.433%` vs `0.3436%`) | **38.71x** (`28.0699%` vs `0.7251%`) | **35.73x** (`40.874%` vs `1.144%`) |
| **Pool 2 (Production)** | **38.0x** (`14.5594%` vs `0.3831%`) | **35.03x** (`28.5823%` vs `0.816%`) | **33.18x** (`41.912%` vs `1.263%`) |
| **Pool 3 (Combat)** | **69.0x** (`30.3965%` vs `0.4405%`) | **55.88x** (`55.9493%` vs `1.0013%`) | **41.48x** (`74.002%` vs `1.784%`) |
| **Pool 4 (General)** | **34.0x** (`9.4444%` vs `0.2778%`) | **32.35x** (`18.8356%` vs `0.5822%`) | **30.66x** (`27.96%` vs `0.912%`) |

- **Server Boundary:** How many trait slots ($k$) roll on an actual Deviation drop, how intra-group exclusion rules are enforced, and how Fusion inheritance rules (`FusionResult.pyc::get_fusion_skill_group_weight`) execute are handled server-side. Therefore, `34–69:1` is not a "final player acquisition ratio" but a **single-draw base pool weight ratio**.

---
## 5. (`C05`) Reassessment of AppsFlyer `limit_ad_tracking=False` and the PC Privacy / EULA / CMP / Channel Permission Chain
- **Erroneous Statement in Previous Report:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-02) & audit_player_data_flow.md: The early exit of `impPrivacy.get_privacy_status()` on PC was presented as evidence of "no ad/telemetry consent gate on PC," and `limit_ad_tracking=False` was framed directly as a consent loophole.
- **Source Table / Function:** `unisdk_helper/unisdk_const.pyc::PrivacyName`, `unisdk_helper/gamereleated_members/impPrivacy.pyc::get_privacy_status`, `unisdk_helper/gamereleated_members/impCMP.pyc::_on_cmp_inited & open_cmp_consent_toolview`, `unisdk_helper/gamereleated_members/impUserProtocal.pyc::onProtocolFinish`, `patch/patch_utils/unisdk_helper.pyc::UnisdkHelper._init_protocol`, `unisdk_helper/platform_manager/AppsflyerReporter.pyc::__init__ & _need_report & _send_request`, `unisdk_helper/CommonSDKManager.pyc::_get_local_app_channel & check_support_silent_user_protocol`
- **Evidence Level:** Python Call Chain Proven; Legal Consent Violation and Live Channel/Native Behavior Unverifiable

### 5.1 Complete Separation of PC Privacy, EULA, UniSDK CMP, and Channel Permission Chains
1. **Correction of the `impPrivacy.pyc` Error:** The constants in `unisdk_helper/unisdk_const.pyc::PrivacyName` are: `notification`, `location`, `contact`, `calendar`, `reminder`. Thus `impPrivacy.get_privacy_status()` queries **iOS operating system hardware permissions**, not ad-tracking/GDPR consent; that is why it returns early on Windows PC. Presenting this as "absence of a PC ad consent gate" was erroneous.
2. **EULA / Agreement / CMP Components Present on PC:**
   - **Regional Agreement / EULA:** `patch/patch_utils/unisdk_helper.pyc::UnisdkHelper._init_protocol()` assigns `NT_COMPACT_URL` (TW/JP/Global) by region via `PatchRegionQueryService.get_country()`; the native **`NtUniSdkProtocol.dll` (`v1.2.6.0`)** manages the agreement dialog and triggers the `impUserProtocal.pyc::onProtocolFinish` callback (`impDoubleList.pyc::show_privacy_protocol`, `PlatformUtil.need_hide_netease_protocol`, `CommonSDKManager.check_support_silent_user_protocol`).
   - **CMP (EU GDPR Consent Management Platform):** `unisdk_helper/gamereleated_members/impCMP.pyc` contains the full EU/EEA language set (`_CMP_LANGUAGE_CODE`) and the `open_cmp_consent_toolview` (`ngconsentmanager`) call; **however**, `impCMP._on_cmp_inited()` returns early when `game3d.get_platform() != game3d.PLATFORM_IOS` (the automatic `NT_CMP_NOT_IN_EEA` / IDFA flow executes only on iOS).
   - **AppsFlyer Channel Allowlist & Call Chain:** `ProjectPlatformModeBase.__init__` → `AppsFlyerReporter.__init__` (`_white_channels = {AppChannel.GLOBLA_STEAM, AppChannel.A50_TW, AppChannel.A50, AppChannel.STEAM_CHINA}`, `_appsflyer_id = "oncehumanpc"`) → `h73_pc_mode.track_custom_event` → `_need_report()` (`CommonSDKManager._get_local_app_channel()`, which reads `<doc_dir>/app_channel`) → `_send_request()` (`limit_ad_tracking = False`).
3. **Proven vs. Unprovable Boundary:**
   - **Statically Proven:** `AppsFlyerReporter._send_request()` writes hardcoded `limit_ad_tracking = False` into the S2S body; `_need_report()` does not query a CMP/opt-out flag in the Python layer; `impCMP._on_cmp_inited()` returns early on PC.
   - **Cannot Be Statically Proven (Cannot Be Claimed as a Legal Violation):** `limit_ad_tracking = False` alone is not proof of a consent violation. Whether initial EULA/Protocol acceptance (`NtUniSdkProtocol.dll`) is enforced before or after the AppsFlyer call, which exact agreement text the user accepted, the live `<doc_dir>/app_channel` value, and internal filters inside native `NtUniSdkAdsEventReporter.dll` cannot be verified through offline analysis.

---
## 6. (`C06`) Standalone Purchasability Audit of Store Bundle Reference Prices (19 -> Actual 4 SKUs / 3 Unique Bundles)
- **Erroneous Statement in Previous Report:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-05) & audit_probability_models.md: It was claimed that in 19/130 bundles the list price was +12.5% to +34.2% higher than the sum of standalone components (e.g., Ebon Threnody 5,340 vs. 3,980; Starry Cuties 2,340 vs. 2,080).
- **Source Table / Function:** `game_common/data/store_data.pyc (is_combine=1 and is_combine=0 standalone records)`, `game_common/data/store_single_item_price_data.pyc (owned-item bundle deduction table)`, `client_data/gift_input_data_client.pyc (common_items, rare_items, tokens)`
- **Evidence Level:** Statically Proven with Certainty (130 Bundles x All Components Cross-Check)

### 6.1 Actual Standalone Purchasability Decomposition of the `130` Bundles (`store_data.pyc` `is_combine=0, is_not_can_buy=0`)
| Category | All `130` Bundles | Prior `19` SKUs | Exceeds Actual Retail Sum (`orig > real_sa`) | Description |
|---|---:|---:|---:|---|
| **CAT1: All components purchasable standalone** | **88** | **11** | **4 SKUs (3 unique bundles)** | 7 SKUs were false positives (`orig == real_sa`, e.g., *Starry Cuties* `3×780 = 2,340`) |
| **CAT2: Partial (contains bundle-exclusive non-standalone items)** | **33** | **8** | **Comparison invalid** | E.g., *Collection: Ebon Threnody* (`6/11` standalone), *Doomsday Lifestyle* (`4/7`), *Block World* (`4/14`) |
| **CAT3: None sold standalone (fully bundle-exclusive)** | **9** | **0** | **Comparison invalid** | No standalone store price |

### 6.2 Actually Inflated 4 CAT1 SKUs (`3` Unique Bundles — Bonus Tokens/Items = `0`)
| `goods_id` | `item_no` | Bundle Name | Bundle List Price | Discounted Price | Actual Standalone `store_data` Sum | Excess (%) | `store_single_item_price` Sum |
|---:|---:|---|---:|---:|---:|---:|---:|
| `180100013` | `37570320` | Combo Crate: Chained Eclipse | `3,380` | `2,400` | **`3,020`** (`1280+580×3`) | **`+11.92%`** | `2,620` |
| `180100019` | `37570363` | Combo Crate: Stellar Rush | `4,800` | `3,560` | **`4,560`** (`3280+1280`) | **`+5.26%`** | `4,560` |
| `170100010` | `37570143` | Cute Crew Securement Set | `1,580` | `1,180` | **`1,560`** (`780×2`) | **`+1.28%`** | `1,560` |
| `999900389` | `37570143` | Cute Crew Securement Set (Undiscounted) | `1,580` | **`1,580`** | **`1,560`** (`780×2`) | **`+1.28%`** | `1,560` |

> [!TIP]
> **New Byproduct Finding (Owned-Item Credit Haircut):** The reason Phase 3 fell into 7 false positives is that `store_single_item_price_data["price"]` is `10%–15%` lower than the actual standalone `store_data` price (e.g., if you already own an item sold standalone for `780` Crystgin, only `693` Crystgin is deducted from the bundle price = **`-11.15%` credit haircut**).

---
## 7. (`C07`) Correction of the 747-Item Salvage Ratios for Material Type & Multi-Recipe Collision (7.69% -> 32.00%)
- **Erroneous Statement in Previous Report:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-07) & audit_economy_map.md: Across 747 items, the salvage return rate was reported as 12.18% mean, 7.69% median, with 746/747 below 50%.
- **Source Table / Function:** `game_common/data/forge_data.pyc (17,951 recipes; 4,771 multi-recipe items)`, `game_common/data/item_forge_dis_data.pyc (9,647 dismantle records)`
- **Evidence Level:** Statically Proven with Certainty (Full 2,223-Item Decomposition)

### 7.1 Material-Type Decomposition of the `2,223` Common Items (Why `7.69%` Was Erroneous)
1. Because **`4,771`** items in `forge_data.pyc` have multiple recipes (different tiers/quantities), the dictionary overwrite in Phase 3 collided high-tier crafting costs against base dismantle outputs.
2. Comparing raw unit counts across different resource types is methodologically invalid. The actual decomposition of the `2,223` items is:

| Salvage Classification | Item Count | Share (%) | Is Unit-Count Ratio Valid? | Computed Retention |
|---|---:|---:|---|---|
| **EXACT_SAME_MATERIAL_SET** (Identical material IDs) | **61** | 2.74% | **Yes (Apples-to-Apples)** | **Median `32.00%`**, Mean **`29.68%`** (`4.0%`–`39.0%`) *(single n=23: median `25.00%`; batch n=38: median `34.22%`)* |
| **SUBSET_SOME_INPUTS_100PCT_LOST** (Partial return, other inputs 0%) | **35** | 1.57% | Partial (lost inputs must be valued separately) | Shared-input ratio alone is insufficient |
| **MIXED_SHARED_PLUS_NEW_OUTPUTS** (Shared + new distinct outputs) | **494** | 22.22% | **No** (new dismantle outputs must not be ignored) | Requires common currency/Astral Sand valuation |
| **DISJOINT_MATERIALS_TRANSFORMED** (Completely different materials) | **1,633** | 73.46% | **No** (material transformation) | Requires common currency/Astral Sand valuation |
| **TOTAL** | **2,223** | **100.00%** | — | Old `747`-item `7.69%` median invalidated |

---
## 8. (`C08`) Correction of Market Center & WTB Fees (Not 13%/9% -> 12%/8% on Successful Sale + Refunded 1% Deposit + Per-Unit 1 EL Floor Trap)
- **Erroneous Statement in Previous Report:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-06) & audit_economy_map.md: It was written that on Market Center and WTB, sellers lost 1% upfront listing + 12% sale = 13% total Energy Link (and 1% + 8% = 9% Crystgin).
- **Source Table / Function:** `game_common/helper/MarketplaceHelper.pyc::calc_deposit & calculate_profit`, `game_common/helper/MarketplaceWTBHelper.pyc::calculate_profit & calc_token_off_deducted`, `game_common/data/marketplace_param_data.pyc & marketplace_wtb_param_data.pyc`, `game_common/data/mail_template_data.pyc[100209] & translate_data_en (Online Trading Rules 1–10)`
- **Original Raw Records:** `MarketplaceHelper.calc_deposit` (`100/10000`, `marketcenter_put_on_storage_fee_type=2004`), `MarketplaceHelper.calculate_profit` (`1200/10000` EL, `800/10000` Crystgin, `min=1` EL/unit), `MarketplaceWTBHelper.calc_token_off_deducted`, `mail_template_data[100209]`, Online Trading Rules 5, 7, 8, 9.
- **Evidence Level:** Statically Proven with Certainty (Bytecode + Official In-Game Rules + Mail Template)

### 8.1 Separate Accounting of All Fee Components
| Transaction Stage | Calculation Base & Formula | Currency | On Successful Sale | On 48h/72h Expiration | On Manual Cancellation | On Relisting |
|---|---|---|---|---|---|---|
| **Market Center Listing Deposit** (`calc_deposit`) | `clamp(int(item_num * unit_price * 100 / 10000), min, max)` (`1%`) | Energy Link (`2004`) | **REFUNDED (`0%` net)** | **REFUNDED (`0%` net)** | **FORFEITED (`1%` loss)** | **Extra `0%`** (prior deposit rolls over) |
| **WTB Buy Order Deposit / Cancel** (`calc_token_off_deducted`) | Upfront `0%`; on early cancel `clamp(int(item_num * unit_price * 100 / 10000), min, max)` | Order currency | **`0%` extra fee** | **`0%` extra fee** | **`1%` penalty deducted** | New order (`0%` upfront) |
| **Post-Sale Transaction Commission** (`calculate_profit`) | `sum_{i=1}^{num} clamp(int(unit_price * rate), min, max)` | EL (`12%`, `min=1`) / Crystgin (`8%`, `min=0`) | **`12.0%` EL / `8.0%` Crystgin** *(seller nets `88%` / `92%`)* | None | None | None |

### 8.2 New Discovery: Effect of the Per-Unit `min = 1` EL Floor Deduction on Low-Priced Stacks
The `calculate_profit` loop calculates commission **individually per unit via `for _ in range(num)`** rather than on the total invoice, applying `max(int(unit_price * 0.12), 1)`:

| Unit Price (`unit_price`) | 1,000-Unit Gross | Unit Commission (`max(int(p*0.12), 1)`) | Total Commission | Seller Net | True Effective Commission % |
|---:|---:|---:|---:|---:|---:|
| `1 EL` | `1,000 EL` | `1 EL` | `1,000 EL` | **`0 EL`** | **`100.00%`** |
| `2 EL` | `2,000 EL` | `1 EL` | `1,000 EL` | `1,000 EL` | **`50.00%`** |
| `5 EL` | `5,000 EL` | `1 EL` | `1,000 EL` | `4,000 EL` | **`20.00%`** |
| `8 EL` | `8,000 EL` | `1 EL` | `1,000 EL` | `7,000 EL` | **`12.50%`** |
| `9 EL` | `9,000 EL` | `1 EL` (`int(1.08)=1`) | `1,000 EL` | `8,000 EL` | `11.11%` |
| `100 EL` | `100,000 EL` | `12 EL` | `12,000 EL` | `88,000 EL` | `12.00%` |

---
## 9. (`C09`) Battle Pass XP Multipliers (`battle_pass_exp_control_data`): Type 1/2/3 Definitions, Scenario 1001 Correction, and Server Boundary
- **Erroneous Statement in Previous Report:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-03) & audit_season_progression.md: `season_list=[1001]` was referred to only as "novice scenario"; Type 1/2/3 definitions were not explained, and it was not noted that `battle_pass_exp_control_data` has 0 client calls.
- **Source Table / Function:** `game_common/data/battle_pass_exp_control_data.pyc (150 rows; 0 client calls)`, `game_common/data/battle_pass_exp_data.pyc (100 rows; BattlePassHelper.get_bp_exp_factor)`, `game_common/data/battle_pass_rule_info_data.pyc (3 categories)`, `game_common/battle_pass/BattlePassHelper.pyc::BattlePassConst & get_bp_pri_battle_exp_limit_map`, `game_common/data/season_script_data.pyc (script_mark 1001/1002/1003/1008)`
- **Evidence Level:** Table Values & Scenario 1001 Proven; Type 1/2/3 Server Mapping Unverifiable

### 9.1 Scenario Codes and Separation of the Two Distinct BP XP Tables
1. **Scenario ID Correction (`season_script_data.pyc`):** `season_list = [1001]` is not merely "Novice," but the **entire `Evolution's Call` scenario family** (`script_mark = 1001`, including both Novice and Normal; `1002 = Prismverse's Clash`, `1003 = The Way of Winter`, `1008 = Isles of Abyss`).
2. **Client-Read Table (`battle_pass_exp_data.pyc`):** Read by `BattlePassHelper.get_bp_exp_factor(battle_pass_id, lv)`: `1001` (`lv 1..50`: `0.1515 → 0.0335`), `1002` (`lv 1..50`: `1.00 → 0.51`).
3. **Server-Side Table (`battle_pass_exp_control_data.pyc`, 0 Client References):** Structured as `(lv 1..50, type 1..3)`:
   - `type = 1`: Lv 1–50 `factor = 1.0` (`season 1001`: `2.5x`)
   - `type = 2`: Lv 1–20 `1.0`, Lv 21–50 **`0.5`** (`season 1001`: `1.15x` / `2.3x`)
   - `type = 3`: Lv 1–20 `1.0`, Lv 21–30 **`0.6`**, Lv 31–40 **`0.5`**, Lv 41–50 **`0.4`** (`season 1001`: `3.0x` / `5.0x` / `6.0x` / `7.5x`)
4. **Type 1, Type 2, Type 3 Definitions and Static Boundary:**
   - Inside `battle_pass_rule_info_data.pyc`, `rule_group[1] = (1, 2, 3)` defines 3 gameplay BP XP categories: **`1 = Crafting Exp Conversion`**, **`2 = Combat Exp Conversion`**, **`3 = Other Exp Acquisition`**.
   - Private-server cap constants (`BattlePassConst`) additionally contain `v_battle_exp_limited_type = [1, 2]` (`1 = BP_PRI_BATTLE_EXP_LIMIT_TYPE_BATTLE ["kill_unit_drop"]`, `2 = OTHER`, cap `3000 / 3000`).
   - **Explicit Static Boundary:** Across the `11,832` extracted client `.pyc` modules, there are **0** functions reading `battle_pass_exp_control_data`. Therefore, whether columns `(1, 2, 3)` definitively map to `Crafting / Combat / Other` in server code, and whether they apply to daily/weekly mission XP or only gameplay action XP, **cannot be proven** via static client analysis.

---
## 10. (`C10`) Complete Accounting of the `11,832` (Phase 3) vs. `9,929` (Phase 2) vs. `100,972` (Raw Archive Total) `.pyc` Coverage Gap
- **Erroneous Statement in Previous Report:** ONCE_HUMAN_DEEP_AUDIT_PART3.md: The phrase "All 11,832 .pyc modules were scanned" did not explain that this represents only 11.72% of the 100,972 `.pyc` files in the raw `script.npk` archive or which 1,903 files were added to Phase 2's 9,929 modules.
- **Source:** Raw `script.npk` and `Documents/script.npk` `NXFN` directory tables + local `extracted_pyc` / `extracted_extra` directories.
- **Evidence Level:** Statically Proven with Certainty (Raw NXFN Count)

| Coverage Layer | `.pyc` Count | Share of Archive Union (%) | Description |
|---|---:|---:|---|
| Raw `script.npk` (Base) | `100,932` (`100,931` unique) | `99.96%` | `101,808` total archive entries (`1` duplicate NXFN name) |
| Raw `Documents/script.npk` (Patch `2464723`) | `2,342` | `2.32%` | `40`–`41` new `.pyc` (note: on `2026-12-08 14:17:26`, the local patch updated `95,946,618 B -> 96,075,654 B`, `sha256: 114083c7ec8b1ed6...`; the independent verifier honestly reports this change as `VERSION MISMATCH`) |
| **Raw Archive Union (Universe)** | **`100,972`** | **`100.00%`** | All `.pyc` files in the local installation |
| Phase 2 Extracted (`extracted_pyc`) | `9,929` | `9.83%` | Core `game_common/data`, `client_data`, `entities`, `helper`, `unisdk_helper`, `translate_en` |
| Phase 3 Extra Extracted (`extracted_extra`) | `+1,903` | `+1.88%` | `0` overlap: `ui (+1,102)`, `patch (+471)`, `dcs_extend (+209)`, `mbs (+67)`, `dcs_core (+54)` |
| **Phase 3 Total Scanned Union** | **`11,832`** | **`11.72%`** | `entities` (`664/664`), `helper` (`486/486`), and `patch` (`481/481`) are **100%** scanned |
| **Remaining Unextracted `.pyc`** | **`89,140`** | **`88.28%`** | `game_common` (`46,108` mostly map/scene `indicator_data`), `client_data` (`24,948`), `ui` (`5,281`), `ui_auto` (`4,770`), `dcs_extend` (`4,116`), `editor_platform` (`719`), `debug` (`563`), `dcs_engine` (`489`), `sunshine2` (`440`), `scapy` (`362`) |
