# Once Human — Under the Hood: Complete Independent Static Audit Archive

**Languages / 语言:** **English** | [简体中文 (Simplified Chinese)](README.zh-CN.md) | [Türkçe](README.tr.md) | [Original Source Notes (TR)](docs/tr/phase4/04_phase4_stage1_report.md)

[![Audit Scope](https://img.shields.io/badge/Scope-Phases%201%E2%80%934%20%2B%2010%20Errata-blue)](docs/en/MASTER_SUMMARY.md)
[![Method](https://img.shields.io/badge/Method-100%25%20Offline%20Static%20Analysis-brightgreen)](METHODOLOGY.md)
[![Cold Verification](https://img.shields.io/badge/Cold%20Verifier-22%20Checks%20PASS-success)](verify/README.md)
[![Zero Game Assets](https://img.shields.io/badge/DMCA%20Hygiene-Zero%20Proprietary%20Binaries-informational)](LICENSE)


## Start Here

| Goal | Open |
| :--- | :--- |
| Full 4-phase synthesis (20 findings + `C01–C10`) | [English](docs/en/MASTER_SUMMARY.md) · [Türkçe](docs/tr/MASTER_SUMMARY.md) · [简体中文](docs/zh-CN/MASTER_SUMMARY.md) |
| Reproduce **17 core vectors + 5 extended checks** (22 total) | [verify/README.md](verify/README.md) · [verify/verify_all.py](verify/verify_all.py) |
| Independent cross-verification on the 2026-12-18 live build | [VERIFICATION_ADDENDUM_2026-12-18.md](VERIFICATION_ADDENDUM_2026-12-18.md) |
| Rules, evidence tiers and what is *not* claimed | [METHODOLOGY.md](METHODOLOGY.md) · [Unverified Claims](docs/en/phase3/unverified_claims.md) |
| All reports, data and tools | [Archive Directory Map](#archive-directory-map) |

---

## What This Archive Is

This repository is a **complete, reproducible, 100% offline static audit** of the PC Steam client of *Once Human* (Steam AppID `2139460`, release tag `1.68.5`), spanning **four full research phases** plus a **10-item independent self-correction audit**.

**Archive snapshots:** Phase 4 base `script.npk` SHA-256 `1f56130c...`; Phase 4 live patch `Documents/script.npk` SHA-256 `114083c7...` (archived snapshot, 96,075,654 B, 2,352 `.pyc`). Current live patch (2026-12-18) is `1dbe6dd6...` (96,121,738 B, 2,359 `.pyc`, +7 modules) — see [VERIFICATION_ADDENDUM_2026-12-18.md](VERIFICATION_ADDENDUM_2026-12-18.md) for drift details.

**Full-disclosure commitment:** Nothing has been cherry-picked or hidden. This archive publishes **negative/undisclosed mechanics**, **code bugs**, **developer-favorable / fair findings**, **unverified server-side hypotheses**, and **all 10 self-corrections where our own earlier Phase 3 wording overstated or miscalculated a metric**.

Every factual claim in this archive is tagged with an explicit evidence tier (`E1_PROVEN_STATIC`, `E2_MODEL_CONDITIONED`, or `E3_HYPOTHESIS_SERVER`). **17 core verification vectors** (Phases 1–4 + Corrections) can be independently reproduced against any local Steam copy using our standalone verification script ([verify/verify_all.py](verify/verify_all.py)); typical runtime is a few seconds on modern hardware. The verifier checks structural presence and exact numerical values for the 17 vectors — it does not re-compute every derived statistic in the reports (see [verify/README.md](verify/README.md) for per-vector scope).

---

## Independent Verification in One Command

Anyone — players, journalists, regulators, or NetEase / Starry Studio engineers — can verify the **17 core verification vectors** directly from their own local Steam installation without trusting our JSON exports:

```bash
# Requires Python 3.10+ (standard library only) and Node.js v22.15+ / v24+ / v26+
python verify/verify_all.py --game-dir "C:\Program Files (x86)\Steam\steamapps\common\Once Human"
```

- **100% read-only & offline:** Never attaches to a running process, never reads memory, never touches anti-cheat, never modifies game files, and deletes its temporary extraction folder on exit.
- Each vector checks structural presence and **exact numerical values** (weights, counts, probabilities, constants) — see [verify/README.md](verify/README.md) for the per-vector scope table. The verifier does not re-compute every derived statistic published in the reports (e.g., the 635/720 discount ratio, 45 bundle trap list, 69:1 exact ratio for all 4 pools).
- Latest cold run output: [data/json/cold_verification_results.json](data/json/cold_verification_results.json) (**22 checks PASS**).
- **Independent cross-verification addendum (2026-12-18):** [VERIFICATION_ADDENDUM_2026-12-18.md](VERIFICATION_ADDENDUM_2026-12-18.md) — all 17 vectors re-verified on the live build by a second, separate offline pipeline (`npk_tool.js` + `oh_lib.py`); machine-readable record in [data/json/cross_verification_2026-12-18.json](data/json/cross_verification_2026-12-18.json).

---

## Headline Verified Findings (Balanced Full-Disclosure Overview)

> For the complete 4-phase synthesis with exact formulas, citations, and evidence levels, read **[docs/en/MASTER_SUMMARY.md](docs/en/MASTER_SUMMARY.md)** or inspect **[data/csv/master_findings_index.csv](data/csv/master_findings_index.csv)**.

### 1. Undisclosed Gacha Mechanics, Regional Disparities & Store Traps (`E1_PROVEN_STATIC`)
- **Combo Crate `0.000%` Early-Draw Hard Lockout (Phase 1):** In 7 paid Combo Crate pools (`return_gift_box_pool_data.pyc` + `lucky_draw_weight_group.pyc`), grand prizes with base weight `5` receive `weight_change = -5` (`max(5-5, 0) = 0`) on **draws 1–20** (*Stellar Rush* Pool 19, `1600115`) and **draws 1–3** (Pools 11, 12, 13, 15, 17, 18, `1600111–1600113`), making grand-prize drops mathematically impossible (`0.000%`) during the advertised discounted opening draws.
- **Lightforge Loot Crate Draw-1 Suppression (Phase 1 & 3):** Across **30 pools** (`weight_rule` `320001–320003` & `330001–330003`), draw-1 effective probability for a Lightforge Gem drops to **`0.104%–0.107%`** (**65×–67× below** the advertised `7.00%` long-run pity average), cutting first-10 half-price draw success from a naive `51.60%` to **`24.65%`**. In Pool 29, the live patch added rule `330003` (`-362`), cutting draw-1 probability **35.85×** vs base `script.npk` (`3.720% → 0.1038%`; see [C03](docs/en/phase3_corrections/corrections_report.md) for historical live-activation limits).
- **CN vs Global Regional Disparity (Phase 2):** `cn_pc` configures `draw_count = 10` vs **`5`** on EU/NA/JP/KR/SEA/SA/HMT (**2×**), carries **10 CN-exclusive exchange shop items**, and applies 10%–15% CNY discounts on `h73.yj98.x90` / `h73.yj198.x85` while leaving USD/EUR prices unchanged (pushing the EU price premium up to **`+39.8%`**).
- **Perpetual / Fake Strikethrough Discounts & 7 Full-Price Bundle Traps (Phase 2 & 4):** **`635 / 720` (`88.2%`)** discounted `store_data` SKUs are either never sold at full price (`372`) or discounted for `365–499` days (`263`); Battle Pass "Flash Sales" last `372–450.4` days. At full price, **`7 / 45`** unique CAT1 bundles (`10` SKUs) create a genuine **completion trap** where finishing a partially owned bundle costs MORE than buying the remaining items standalone — up to **`+670` Crystgin** (*Combo Crate: Chained Eclipse* `180100013`), **`+300` Crystgin** (*Limitless Valor Set* `100500023`), and **`+174` Crystgin** (*Starry Cuties* `170100001` post-sale).
- **Silent Exponential Drop Decay & Matchmaking/Bot Configuration (Phase 2):** `DropHelper.cal_avatar_limit_drop_prob` decays drop probabilities exponentially down to **`1e-06` (`0.0001%`)** across **246 rules**, alongside **794** cycle caps (MECE-verified in [C01](docs/en/phase3_corrections/corrections_report.md)). Matchmaking config defines `rounds_consecutive_lose_triggered_protection` (`1/2/4` losses), `time_trigger_for_robot_matching` (`120s / 180s`), **`3,114` EU / `3,105` CN** reserved fake player names blocked from human registration via `check_uds_robot_name()`, and `52` RaidZone AI base templates. **Note:** These are *client-side configuration tables*; live server bot assignment and EOMM (Engagement-Optimized Matchmaking) behavior cannot be proven from static analysis alone — see [unverified_claims.md](docs/en/phase3/unverified_claims.md) (TEST 1).
- **Deviation Traits (`69:1` Uncompressed Ratio) & Code Bugs (Phase 4):** Negative/basic `q=1` traits carry **`57.73%–60.79%`** weight in Pools 1–3 vs only **`2.20%–6.51%`** for all `q=3` gold traits combined (`69:1` Pool 3, `42:1` Pool 1, `38:1` Pool 2, `34:1` Pool 4). Disjoint `k=1` slots and single `mutex_group` locks prevent multi-draw compression (`1:1` live ratio). We also discovered two verified static code bugs:
  1. **Market Center Stack-Sale UI Mismatch (`UIOnlineTradeSellNumDetailBase.refresh_total_price`, L985):** Displays flat `int(Q*p*1200/10000)` (`240 EL` at `p=2, Q=1,000`) while the actual per-unit loop deducts **`1,000 EL` (`50%`, `+760 EL` hidden gap)**.
  2. **Deviation `bisect_left` Tail-Starvation Bug (`DeviationHelper.pyc`, L5004):** Shrinks the RNG upper bound by excluded group weight but binary-searches the *unadjusted* prefix-sum array, causing trailing groups to drop to **`0.00%`** reachability in multi-group excluded pools (code bug `E1`; live server trigger frequency `E3`).

### 2. Developer-Favorable, Player-Favorable & Corrected Findings (Full Balance)
- **Zero P2W in Paid Deviation Skins (`E1`):** **`52 / 52` (`100%`)** paid store Deviation skins (`store_skin=True`) have **`skill_id = 0`** (purely cosmetic). All `175` gameplay Shiny skins have `store_skin = False` (`0` overlap).
- **84.4% of CAT1 Bundles Are Fair Pro-Rata & Active Sales Favor Players (`E1`):** **`38 / 45`** full-price CAT1 bundles have **`0.00%` trap rate** (average `-80.39` Crystgin savings on remaining items); **`33 / 33`** active-sale CAT1 bundles have **`0.00%` trap rate**, and **`32`** unique sale bundles actually **over-deduct in players' favor** (up to `+4,300` Crystgin on *Amethyst Reaper*).
- **Market Fee Floor Blocks `100%` Tax & Truncation Favors Sellers at `p ≥ 9` (`E1`):** A `2 EL` floor blocks `p=1 EL`; the `>12%` penalty affects only **`7` integer prices (`p ∈ {2..8}`)**. At `p ≥ 9` (`p % 25 != 0`), integer truncation cuts fees **below `12%`** (`6.25%` at `p=16 EL`, saving `-920 EL` on a `1,000`-unit stack vs nominal `12%`). The `1%` listing deposit is refunded on sale or 48h expiry ([C08](docs/en/phase3_corrections/corrections_report.md)).
- **10 Transparent Self-Corrections Published in Full ([C01–C10](docs/en/phase3_corrections/corrections_report.md)):** Every arithmetic overlap, naive EV formula (`SkinTimeBox` `21.23 → 17.4749` boxes), over-broad category count (`19 → 3` CAT1 inflated bundles), and `impPrivacy` iOS-vs-PC clarification is preserved transparently without editing away the history.

---

## Archive Directory Map

| Section | English (`docs/en/`) | Simplified Chinese (`docs/zh-CN/`) | Turkish (`docs/tr/`) |
| :--- | :--- | :--- | :--- |
| **Unified 4-Phase Master Summary** | [MASTER_SUMMARY.md](docs/en/MASTER_SUMMARY.md) | [MASTER_SUMMARY.md](docs/zh-CN/MASTER_SUMMARY.md) | [MASTER_SUMMARY.md](docs/tr/MASTER_SUMMARY.md) |
| **Methodology, Evidence Tiers & OpSec** | [METHODOLOGY.md](METHODOLOGY.md) | [METHODOLOGY.zh-CN.md](METHODOLOGY.zh-CN.md) | — |
| **Phase 1 — Lootbox / Gacha / Wish** | [01_lootbox_gacha_audit.md](docs/en/phase1/01_lootbox_gacha_audit.md) | [01_lootbox_gacha_audit.md](docs/zh-CN/phase1/01_lootbox_gacha_audit.md) | [TR](docs/tr/phase1/01_lootbox_gacha_audit.md) |
| **Phase 2 — Monetization, Bots, Drops, Telemetry** | [02_deep_audit_monetization_bots_telemetry.md](docs/en/phase2/02_deep_audit_monetization_bots_telemetry.md) | [02_deep_audit_monetization_bots_telemetry.md](docs/zh-CN/phase2/02_deep_audit_monetization_bots_telemetry.md) | [TR](docs/tr/phase2/02_deep_audit_monetization_bots_telemetry.md) |
| **Phase 3 — Master Audit (with Errata Notice)** | [03_master_audit.md](docs/en/phase3/03_master_audit.md) | [03_master_audit.md](docs/zh-CN/phase3/03_master_audit.md) | [TR](docs/tr/phase3/03_master_audit.md) |
| ↳ Economy & Market Map | [economy_map.md](docs/en/phase3/economy_map.md) | [economy_map.md](docs/zh-CN/phase3/economy_map.md) | [TR](docs/tr/phase3/economy_map.md) |
| ↳ Player Data Flow & SDK Inventory | [player_data_flow.md](docs/en/phase3/player_data_flow.md) | [player_data_flow.md](docs/zh-CN/phase3/player_data_flow.md) | [TR](docs/tr/phase3/player_data_flow.md) |
| ↳ Probability & Multi-Asset EV Models | [probability_models.md](docs/en/phase3/probability_models.md) | [probability_models.md](docs/zh-CN/phase3/probability_models.md) | [TR](docs/tr/phase3/probability_models.md) |
| ↳ Season Progression & Battle Pass | [season_progression.md](docs/en/phase3/season_progression.md) | [season_progression.md](docs/zh-CN/phase3/season_progression.md) | [TR](docs/tr/phase3/season_progression.md) |
| ↳ Unverified Claims & Static Limits | [unverified_claims.md](docs/en/phase3/unverified_claims.md) | [unverified_claims.md](docs/zh-CN/phase3/unverified_claims.md) | [TR](docs/tr/phase3/unverified_claims.md) |
| ↳ Base vs Patch Version Diff | [version_diff.md](docs/en/phase3/version_diff.md) | [version_diff.md](docs/zh-CN/phase3/version_diff.md) | [TR](docs/tr/phase3/version_diff.md) |
| **Phase 3 Corrections — 10 Self-Corrections** | [corrections_report.md](docs/en/phase3_corrections/corrections_report.md) | [corrections_report.md](docs/zh-CN/phase3_corrections/corrections_report.md) | [TR](docs/tr/phase3_corrections/corrections_report.md) |
| ↳ Next-Phase Research Roadmap | [research_roadmap.md](docs/en/phase3_corrections/research_roadmap.md) | [research_roadmap.md](docs/zh-CN/phase3_corrections/research_roadmap.md) | [TR](docs/tr/phase3_corrections/research_roadmap.md) |
| **Phase 4 (Stage 1) — Overview** | [04_phase4_stage1_report.md](docs/en/phase4/04_phase4_stage1_report.md) | [04_phase4_stage1_report.md](docs/zh-CN/phase4/04_phase4_stage1_report.md) | [TR](docs/tr/phase4/04_phase4_stage1_report.md) |
| ↳ Study 1: Market & WTB 1 EL Fee + UI Bug | [study1_market_wtb_min_fee.md](docs/en/phase4/study1_market_wtb_min_fee.md) | [study1_market_wtb_min_fee.md](docs/zh-CN/phase4/study1_market_wtb_min_fee.md) | [TR](docs/tr/phase4/study1_market_wtb_min_fee.md) |
| ↳ Study 2: Bundle Pro-Rata Pricing (478 Rows) | [study2_bundle_deduction_pricing.md](docs/en/phase4/study2_bundle_deduction_pricing.md) | [study2_bundle_deduction_pricing.md](docs/zh-CN/phase4/study2_bundle_deduction_pricing.md) | [TR](docs/tr/phase4/study2_bundle_deduction_pricing.md) |
| ↳ Study 3: Deviation Traits, Shiny & L5004 Bug | [study3_deviation_traits_shiny.md](docs/en/phase4/study3_deviation_traits_shiny.md) | [study3_deviation_traits_shiny.md](docs/zh-CN/phase4/study3_deviation_traits_shiny.md) | [TR](docs/tr/phase4/study3_deviation_traits_shiny.md) |
| ↳ Study 4: Live Patch Delta (`114083c7`) & Re-Verify | [study4_live_patch_delta_and_reverify.md](docs/en/phase4/study4_live_patch_delta_and_reverify.md) | [study4_live_patch_delta_and_reverify.md](docs/zh-CN/phase4/study4_live_patch_delta_and_reverify.md) | [TR](docs/tr/phase4/study4_live_patch_delta_and_reverify.md) |
| **Sanitized Evidence Data** | [CSV Tables](data/csv/master_findings_index.csv) · [JSON Datasets](data/json/cold_verification_results.json) | [CSV 数据表](data/csv/master_findings_index.csv) · [JSON 数据集](data/json/cold_verification_results.json) | — |
| **Verification & Hygiene Tools** | [verify/README.md](verify/README.md) · [verify_all.py](verify/verify_all.py) · [check_archive_hygiene.py](verify/check_archive_hygiene.py) | [验证指南](verify/README.md) | — |

---

## Legal, DMCA & Researcher Safety Notice

1. **No Proprietary Game Files Distributed:** This repository contains **zero** `.npk`, `.pyc`, `.dll`, `.exe`, or full bytecode disassembly dumps from *Once Human*. Only independent mathematical analyses, minimal structural excerpts necessary for criticism/verification, clean JSON/CSV summary tables, and open-source verification scripts are included.
2. **Zero PII & Redacted Tokens:** All local filesystem paths, usernames, Steam IDs, IP addresses, and embedded third-party API/signing tokens (`[REDACTED_*]`) have been stripped and verified automatically by [verify/check_archive_hygiene.py](verify/check_archive_hygiene.py).
3. **Good-Faith Consumer & Security Research:** This work analyzes locally distributed client data tables for consumer transparency, fairness auditing, and software defect reporting. No cheats, exploits, memory hacks, or anti-cheat bypasses are included or endorsed.
4. **No Player-Account or Device Data:** This archive contains no in-game account names, character names, Steam IDs, hardware IDs, screenshots, or gameplay logs from the researcher. It is published under an independent pseudonymous identity and contains only publicly distributed client tables and derived statistics.
5. **No Legal Conclusions:** Findings described as "potential consumer transparency concerns," "pricing anomalies," or "undisclosed mechanics" are **statistical observations from static client data**. They do **not** constitute legal determinations of violations. Any regulatory or legal assessment requires independent qualified counsel and/or live evidence (server behavior, historical pricing logs, network traffic) that this offline archive cannot provide. See [unverified_claims.md](docs/en/phase3/unverified_claims.md) (TEST 3) for the historical pricing limitation.
