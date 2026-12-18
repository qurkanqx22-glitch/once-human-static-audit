# ONCE HUMAN — BASE ARCHIVE (`script.npk`) VS. PATCH ARCHIVE (`Documents/script.npk`) DIFF ANALYSIS (VECTOR P)

> [!WARNING]
> **ERRATA / CORRECTION NOTE (TRANSPARENCY RECORD):** This document is the original historical snapshot of the Phase 3 investigation. During an independent re-audit prior to publication, **corrections / clarifications were made across 10 items** (e.g., `SkinTimeBox` expected cost `21.23 → 17.47` boxes, true CAT1 inflated bundles `19 → 3` unique bundles + `7` completion traps in Phase 4, Market Center `13% → 12%` sales fee + `1%` refundable deposit, MECE breakdown of the `794` rules, `impPrivacy` iOS scope, and the `11,832 / 100,972` coverage ratio).
> For the current, finalized, and corrected metrics, first consult the **[Phase 3 Corrections Report](../phase3_corrections/corrections_report.md)** and the **[Phase 4 (Stage 1) Report](../phase4/04_phase4_stage1_report.md)**. The original report is archived without deletion in the interest of research transparency.

> [!NOTE]
> **Archive and Date Disclosure (§27):** Because local archives do not record the patch release date, no date has been fabricated; changes are documented strictly between `script.npk` (base) and `Documents/script.npk` (`versionPackage=2464723`).

## 1. Compared Archive Identities
| Archive | Version / Package | File Count | SHA-256 |
|---|---|---:|---|
| Base Client Archive (`script.npk`) | Base (`tag version[1.68.5]`) | ~`11,800+` `.pyc` | `1f56130cc09ae359df794db3281ad53ea15e08a42fa8a824f3e5d92dde2a0aa5` |
| Patch Archive (`Documents/script.npk`) | `versionPackage = 2464723` | `2,342` `.pyc` (`41` new, `827` modified, `1,474` identical) | `3e14b370bdbe11edb6a479f94e5697bd35093c4ee354f637206fd3b183dd7b94` |

- **Parsed Data Table Differences:** **`538`** tables (`18` gacha/drop/pity, `127` store/price/marketplace, `124` BP/season/event, `9` game balance).
- **Parsed Code Module Differences:** **`81`** modules (`15` telemetry/SDK/payment, gacha UI, store/trade UI).

## 2. Critical Gacha Probability Change: Pool 29 Lightforge Gem (`weight_rule: 0 → 330003`)

Patch package `2464723` added a new early-draw suppression rule **`330003`** to `game_common/data/lucky_draw_weight.pyc` and bound it to record **`(29, 15)`** (`item_id = 20004` Lightforge Gem, `is_treasure = 1`, base `weight = 372 / 10,000`) inside `game_common/data/lottery_new_pool_data.pyc`:

```text
Rule 330003 weight_list (Draw 1..20):
[-362, -341, -268, -216, -163, +25, +25, +25, +169, +169, +169, +648, +648, +648, +648, +1037, +1037, +1037, +1313, +9628]
```

| Draw # | Base `script.npk` Weight & Probability | Patch `2464723` Delta | Patch Effective Weight / Pool Total | Patch Actual Probability | Change vs. Base |
|---:|---|---:|---|---:|---:|
| Draw 1 | `372 / 10,000` (`3.7200%`) | `-362` | `10 / 9638` | **`0.1038%`** | `0.03x` (35.85x drop) |
| Draw 2 | `372 / 10,000` (`3.7200%`) | `-341` | `31 / 9659` | **`0.3209%`** | `0.09x` (suppression) |
| Draw 3 | `372 / 10,000` (`3.7200%`) | `-268` | `104 / 9732` | **`1.0686%`** | `0.29x` (suppression) |
| Draw 4 | `372 / 10,000` (`3.7200%`) | `-216` | `156 / 9784` | **`1.5944%`** | `0.43x` (suppression) |
| Draw 5 | `372 / 10,000` (`3.7200%`) | `-163` | `209 / 9837` | **`2.1246%`** | `0.57x` (suppression) |
| Draw 6 | `372 / 10,000` (`3.7200%`) | `+25` | `397 / 10025` | **`3.9601%`** | `1.06x` (increase) |
| Draw 12 | `372 / 10,000` (`3.7200%`) | `+648` | `1020 / 10648` | **`9.5793%`** | `2.58x` (increase) |
| Draw 16 | `372 / 10,000` (`3.7200%`) | `+1037` | `1409 / 11037` | **`12.7662%`** | `3.43x` (increase) |
| Draw 20 | `372 / 10,000` (`3.7200%`) | `+9628` | `10000 / 19628` | **`50.9476%`** | `13.70x` (increase) |

## 3. All Other Critical Data and Code Changes (Base vs. Patch `2464723`)

| File | System | Old Value (`script.npk`) | New Value (`Documents/script.npk` `2464723`) | Disclosure Status | Economic / Technical Impact |
|---|---|---|---|---|---|
| `lottery_new_pool_data.pyc` `(29, 15)` | Lightforge Gacha | `weight_rule = 0` (Draw 1 `3.7200%`) | `weight_rule = 330003` (Draw 1 `0.1038%`) | No disclosure in local files | Lightforge Gem odds sharply suppressed across first 5 draws (**35.85x** drop on Draw 1). |
| `lottery_new_pool_data.pyc` `(39, 4..6)` | Gacha Pool 39 | Weights `240, 240, 700` | Weights **`175, 175, 175`** (`-27%` / **`-75%`**) | No disclosure in local files | Pool 39 reward weights directly reduced. |
| `lottery_new_pool_data.pyc` `(4, 1..24)` | Gacha Pool 4 | `(4,1/2/10) is_treasure=1`; `(4,11..21)` `670–1100`; `(4,22..24)` `1100` | `is_treasure=0`; `(4,11..21)` **`350–1000`**; filler `(4,22..24)` **`1250`** | No disclosure in local files | Mid/high rewards reduced while low-tier/filler weights increased. |
| `lottery_new_activity_data.pyc` & `pool_to_lottery_id_data.pyc` | Gacha Pools | `56` lottery pools (including IDs `100..105`) | **`50` pools (`-6` pools removed)** | Unknown | 6 lottery events removed from the client table. |
| `lottery_new_param_data.pyc` (key `4`) | Gacha Rewards | `stone_list=[97001001..3]`, `stone_final_reward=[[30180316,1],[30180221,1]]` | `stone_list=[]`, `stone_final_reward=[]`, `after_mail=0` | Unknown | Pool 4 auxiliary stone/final reward references cleared. |
| `lottery_new_shop_data.pyc` (28 records) | Gacha Shop | `share_number = 1` or `4` | **`share_number = 0`** | Unknown | Shared/limit linkage reset across 28 gacha shop entries. |
| `gift_player_drop_rule_data.pyc` (`125050`) | Drop Limit | `start_time = 1794348000` | `start_time = 1798149600` (**+44 days**) | Unknown | Drop rule start time pushed forward by 44 days. |
| `store_data.pyc` (+2, ~12) | Store & Coupons | `999900703/704` & `100100091` `enable_start=1765317600`; `100100090` `coupon_group 103030` | Dates shifted `+365` days (`1796853600`); `coupon_group -> 102030` | Unknown | Store sale/discount windows and coupon groups updated. |
| `activity_config.pyc` (8 regions) | Events | `+6` event records across all regions | **`-6` records removed, `14–15` record dates updated** | Unknown | Regional event calendar updated. |
| `unisdk_helper/.../impPay.pyc` & `Channel_epic_sdk.pyc` | Payment & SDK | `impPay._get_epic_native_pay_gray` present | Function **removed**; `check_order` & `_check_order_imp` modified | Unknown | Epic payment flow and order verification logic updated. |
| `ui/mall_part/NodeShopBuyBtn.pyc` | Store UI | No trial duration display | `__update_trial_time_display` **added** | Unknown | Building/cosmetic trial duration UI added. |
| `ui/social/UIChatAIPartnerDialog.pyc` | AI Chat | Legacy like/error flow | `+25` functions added (`_on_sensitive_checked`, etc.) | Unknown | AI chat sensitive-content moderation check and UI updated. |
