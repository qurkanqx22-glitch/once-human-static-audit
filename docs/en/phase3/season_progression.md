# ONCE HUMAN — SEASON, BATTLE PASS, TIME PRESSURE, AND ASSET PROTECTION ANALYSIS (VECTORS J & O)

> [!WARNING]
> **ERRATA / CORRECTION NOTE (TRANSPARENCY RECORD):** This document is the original historical snapshot of the Phase 3 investigation. During an independent re-audit prior to publication, **corrections / clarifications were made across 10 items** (e.g., `SkinTimeBox` expected cost `21.23 → 17.47` boxes, true CAT1 inflated bundles `19 → 3` unique bundles + `7` completion traps in Phase 4, Market Center `13% → 12%` sales fee + `1%` refundable deposit, MECE breakdown of the `794` rules, `impPrivacy` iOS scope, and the `11,832 / 100,972` coverage ratio).
> For the current, finalized, and corrected metrics, first consult the **[Phase 3 Corrections Report](../phase3_corrections/corrections_report.md)** and the **[Phase 4 (Stage 1) Report](../phase4/04_phase4_stage1_report.md)**. The original report is archived without deletion in the interest of research transparency.

## 1. Battle Pass XP Mathematics and Stepped XP Throttling (Vector J, §21)

### 1.1 Actual XP Requirements and Tier-Skip Costs
| Parameter | Legacy BP (`70001..120001`) | New BP (`130001..150001`) | Source Table |
|---|---:|---:|---|
| Base Max Level (Lv 1 → 60) | `60` (`59` level-ups) | `60` (+ milestones every 5 levels up to Lv `200`) | `battle_pass_reward_data.pyc` |
| XP per Level (`battle_pass_level_exp`) | `500 XP` | `500 XP` | `battle_pass_params_data.pyc` |
| Lv 60 Total XP | **`29,500 XP`** | **`29,500 XP`** | `battle_pass_reward_data.pyc` |
| Lv 200 Total XP (All Milestones) | None (1,000 XP/overflow crate) | **`99,500 XP`** (+70,000 extra XP) | `battle_pass_reward_data.pyc` |
| Level Purchase Cost (`battle_pass_buy_exp_cost`) | `100 Crystgin / 500 XP` | `100 Crystgin / 500 XP` | `battle_pass_params_data.pyc` |
| Lv 1 → 60 Full Buyout Cost | **`5,900 Crystgin`** (~\$90) | **`5,900 Crystgin`** | Calculated (`59 x 100`) |
| Luxurious Edition Instant XP (`battle_pass_advanced_exp`) | `7,500 XP` (`15` levels) | `7,500 XP` (`15` levels) | `battle_pass_params_data.pyc` |
| Periodic/Action XP Cap (`battle_pass_exp_max`) | `20,000 XP` (`v_battle_exp_limited_max=[3000,3000]`) | `20,000 XP` | `battle_pass_params_data.pyc` |
| Quest Refresh Cost (`battle_pass_refresh_cost`) | 1 free / 3 paid (`100` Starchrom) | `100 Starchrom` | `battle_pass_params_data.pyc` |

### 1.2 Undisclosed Stepped Battle Pass XP Throttling (`battle_pass_exp_control_data.pyc`, 150 Records)
As player level advances, the BP XP gain multiplier (`factor`) is stepped downward, while only the novice scenario (`season_list = [1001]`) receives a high catch-up multiplier:

| Source Type | Level Range | Standard Multiplier (`factor`) | Effect | Novice Scenario (`1001`) Multiplier |
|---|---|---:|---|---:|
| `type = 1` | Lv `1–50` | `1.00x` | Unchanged | `2.50x` |
| `type = 2` | Lv `1–20` | `1.00x` | Unchanged | `1.15x` |
| `type = 2` | Lv `21–50` | **`0.50x`** | **-50% XP throttling** | `2.30x` |
| `type = 3` | Lv `1–20` | `1.00x` | Unchanged | `3.00x` |
| `type = 3` | Lv `21–30` | **`0.60x`** | **-40% XP throttling** | `5.00x` |
| `type = 3` | Lv `31–40` | **`0.50x`** | **-50% XP throttling** | `6.00x` |
| `type = 3` | Lv `41–50` | **`0.40x`** | **-60% XP throttling** | `7.50x` |

### 1.3 Catch-Up Mechanics, 371–450 Day "Flash Sale", and Timezone (`fix_gmt8`)
- **Catch-Up / Weekend Mechanics:** `battle_pass_daily_double_num = 8` (2x on the first 8 daily triggers), `battle_pass_daily_exp = 300`, `battle_pass_weekend_exp_up = 600`, `battle_pass_hive_factor = 10` (max `50`). Over a normal season length (88–185 days, `season_bp_info_data.pyc`), a free player can reach Lv 60 (`29,500 XP`) via daily/weekly tasks and weekend bonuses; however, reaching Lv 200 (`99,500 XP`) requires very heavy sustained play or paid tier skips. No intentional coercive link between time pressure and purchasing is inferred from the code; objective XP/duration mathematics are reported (§21).
- **Luxurious Edition "Flash Sale" Duration (`battle_pass_discount_data.pyc`):** Across all **6/6** examined Battle Pass seasons (`100001..150001`), the "Luxurious Edition Flash Sale" (`10%` discount, `h73.bp168.x90`) duration is defined between **`371.96` days** (`110001..150001`) and **`450.42` days** (`100001`) — meaning the "Flash Sale" label remains active throughout the entire ~60–100 day Battle Pass (and in fact for over a year).
- **Server Time vs. Local Time (`time_utility.pyc::fix_gmt8`):** Operates via `fix_gmt8(timestamp) = timestamp - FIX_GMT8_OFFSET`; **`113`** data tables are flagged `timezone_related = True`. In regions outside UTC+8 (Beijing), event and store closing times shift away from the player's local midnight.
- **Unclaimed BP Rewards:** Mail templates are defined for unclaimed end-of-season rewards (`battle_pass_end_mail = 100072`, `battle_pass_exp_endmail = 100153`, `bp_week_day_reward_mail_id = 100172`).

## 2. Account, Inventory, Mail Expiration, Season Reset, and Refund Mechanics (Vector O, §26)

### 2.1 Mail Retention and Expiration Durations (`mail_type_data.pyc` & `mail_template_data.pyc` [544 templates])
| Mail Type | Category / Description | Retention Period (`save_time`) | Deletion Risk |
|---:|---|---:|---|
| `5` | System Tip (`系统提示`) | **`24.0` hours (1 day)** | Very high — deleted after 24 hours |
| `6` | System Mail (`系统邮件`) | **`30.0` hours** | High |
| `1` | System Announcement (`系统公告`) | **`720.0` hours (30 days)** | Moderate — deleted after 30 days |
| `4` | Warband / Clan Mail (`战群信件`) | **`720.0` hours (30 days)** | Moderate — deleted after 30 days |
| `2` | Maintenance / Restart Compensation (`重启补偿`) | **`-1.0` (Unlimited)** | Retained indefinitely |
| `3` | Personal Rewards (`个人奖励`) | **`-1.0` (Unlimited)** | Retained indefinitely |

### 2.2 Inventory Capacities, Overflow Conversion, and Season Reset (`item_data.pyc` & `bag_global_para_data.pyc`)
- **Inventory Slot Limits:** Weapons `50`, Consumables `128`, SCO `96`, Junk/Scrap `32`, Mods `2,000`, Accessories `2,000`, Blueprints/Fragments `500`, Chrono/Transfer Storage `500`–`2,000`, Account Equipment Storage `5,000`.
- **Bag Overflow Conversion (`bag_cross_limit_convert_items`):** **`7,307`** items have rules that automatically convert them into another item or currency when inventory/limit capacity is exceeded.
- **Season Transition & Eternaland Transfer Tax:** **`29,588`** items (`script_nev_transfer_limit_point`: `4,079`) are subject to Eternaland transfer points when carried into a new season; **`15,325`** items can be liquidated into Astral Sand via `worth_for_neverland`; only **`210`** items carry the `account_transfer` flag. Energy Link (`2004`) converts 1:1 into Astral Sand (`10001`) at season end.
- **Time-Limited Currencies and Items:** `1005` T-Crystgin expires upon timeout via `is_limit_time = True`; `SkinTimeBox` rental cosmetics are removed when their timer lapses.
- **Restoration, Misdirected Mail, and Chargebacks:** The client contains the `incorrectly_sent_email_data.pyc` table and hooks in `impSysStore` (`client_req_charge_back_reward`, `on_charge_back_flag_change`, `client_req_mobile_back_reward`); however, accidental purchase rollbacks, character deletion recovery windows, and chargeback account penalties are executed entirely on the server side.
