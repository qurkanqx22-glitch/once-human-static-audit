# ONCE HUMAN — IN-DEPTH STATIC DATA, MONETIZATION, AND ALGORITHM AUDIT (PHASE 2)

> [!IMPORTANT]
> **Methodology and Scope:** This report was produced via **100% offline static analysis** of files from a local Steam installation (`ONCE_HUMAN.exe`, `script.npk`, and `Documents/script.npk` inside the `Steam/steamapps/common/Once Human/` directory). **No interference whatsoever** was performed on the running game process, memory, or anti-cheat components.
>
> A total of **101,851** merged archive entries (`script.npk`: 101,807 + `Documents/script.npk`: 2,345 patch entries) were indexed; **9,929** core `.pyc` modules (1,806 `game_common\data` tables, 812 `client_data` tables, all 7 regions, and 4,564 logic modules) were decoded with zero errors. Every quantitative finding in this report can be independently re-verified in a single command (`12/12 PASS`) using [verify_all_findings_part2.py](../../../verify/verify_all.py).

> [!NOTE]
> **Language / Localization Note:** The game's `translate\` directory contains 49 translation files (`en`, `de`, `fr`, `jp`, `kr`, `la_es`, `pt`, `ru`, `cn_zh`, `hk_zh`); **no Turkish localization (`tr`) exists**. All cross-verifications were conducted using verbatim quotations from the game's official English (`translate_data_en*.pyc`) and Chinese source texts.

---

## 1. EXECUTIVE SUMMARY: TOP 5 NEW FINDINGS

1. **Systematic Fake Discounts / Strikethrough Price Illusion (`store_data.pyc`, `store_single_item_price_data.pyc`, `battle_pass_discount_data.pyc`):**
   - Out of 720 discounted store items, **635 (88.2%)** were either **never sold at full price** in the database (372 items whose discount window covers 100% of their sale window) or are configured as **permanent/fake discounts lasting 365–499 days** (263 items).
   - In the single-item pricing table (`store_single_item_price_data.pyc`), **251 of 478 items (52.5%)** are defined **permanently** with `discount_price < price` (fake discounts up to `-93.8%`) without any date or campaign duration field at all.
   - Across all 6 consecutive seasons, the Battle Pass promotion marketed as **"Luxurious Edition Flash Sale (10% off)"** remains active in the database for **372 to 450.4 days** per season (more than 6× the duration of a 60-day season).

2. **China (`cn_pc`) vs. Global Regional Discrimination — 2× Draw Allocation and Hidden Price Premiums Up to 40% (`lucky_draw_logic_data.pyc`, `recharge_data.pyc`, `recharge_stage_node_data.pyc`):**
   - In `lucky_draw_logic_data.pyc`, China (`cn_pc`) is configured with `draw_count = 10`, whereas EU, NA, JP, KR, SEA, SA, and HMT servers are all halved to `draw_count = 5` (**2.0× difference**).
   - Across all core Crystgin/Battle Pass/Meta Pass packs in `recharge_data.pyc`, US players pay **+6.5% to +20.6%** more than China, while European (EUR) players pay **+15.0% to +30.2%** more. More strikingly, on the discounted SKUs `h73.yj98.x90` (1,090 Crystgin) and `h73.yj198.x85` (2,280 Crystgin), China's price is discounted by 10%–15% (`¥98 → ¥88`, `¥198 → ¥168`), while US and EU prices are **not reduced at all** (`\$14.99` / `€14.99` and `\$29.99` / `€29.99`), pushing the EU markup to **+39.8%**.
   - The China server also features 10 exclusive exchange-shop items (including S13–S15 Stardust Secret Crates) and 12 vs. 5 chat gift events.

3. **Hidden Exponential Drop Decay (`prob → 0.0001%`) and 794 Silent Daily/Cyclic Caps (`DropHelper.pyc`, `gift_player_drop_rule_data.pyc`):**
   - Across **246 distinct drop rules** (weapons, armor, furniture formulas, Chaos Deviations), the `DropHelper.cal_avatar_limit_drop_prob` function **exponentially cuts drop probability** after a drop threshold (`half_num`) via $\text{prob} \times (1 - \text{half\_rate})^{\text{half\_times}}$, collapsing it to **`1e-06` (0.0001% — one in a million)** at `max_half_times`.
   - A total of **794** rules enforce silent daily/hourly/cyclic upper caps; players are never informed of this exponential decay in any UI.

4. **EOMM Loss-Streak Protection, 3,114 Fake Player Profiles, and AI "Robot Territories" (`matching_room_parameters_data.pyc`, `dummy_player_info_data.pyc`, `robot_territory_*`):**
   - The matchmaking table explicitly defines **`rounds_consecutive_lose_triggered_protection`** (protection triggered after 1, 2, or 4 consecutive losses) and **`time_trigger_for_robot_matching`** (a timer that **silently places the player into a bot match** after 120 or 180 seconds).
   - `dummy_player_info_data.pyc` and `pvp_robot_name_lib.pyc` contain **3,114 EU / 3,105 China** fake player profiles; the `check_uds_robot_name()` function in `game_common\utility.pyc` **prohibits real players from registering any of these 3,114 usernames**, preventing name collisions with disguised bots.
   - On RaidZone (`rust`) servers, **7 to 17 fake AI "Robot Territories"** selected from 52 prebuilt base templates are spawned and maintained on the map every 120 seconds depending on online player count.

5. **0.0003% Grand Prize in Paid Lucky Bags, Dead 0% Wheel Slices, and a Hidden 23-Tier VIP + Big Data Store Engine (`military_supply_crate_*`, `turntable_lottery_*`, `charge_vip_param_data.pyc`, `MallBigDataHelper.pyc`):**
   - In the 100-Crystgin `Black Friday / New Year / Carnival Special Lucky Bag` packs, the advertised `6,666 Crystgin` reward has an actual probability of **`0.0003%` (1 in 333,333)**, and direct expected Crystgin return is only **`10.07` Crystgin**. The `Surprise Lucky Gift Box` (100 Crystgin) awards **spend-gated coupons (`100–500 Crystgin` minimum spend) 88.0% of the time**, with only **`0.20%`** per outfit set (pity = `0`).
   - On the 8-slice `Starfire Wheel` (`100301`), the 2 S-tier slices have a combined weight of **`1.0%`** (`0.50%`/slice), whereas C-tier filler holds **`55%`**. On the returning-player upgraded wheel (`100102`), S-tier rewards (`Lucky Crit`, `Treasure Vault Tier Upgrade`) remain listed in the table yet are assigned **`weight = 0` (0.000% dead bait slices)**.
   - A hidden **23-tier VIP spending ladder** (`¥4` → `¥1,500,000` ≈ **\$207,000 USD**) and NetEase's live Big Data recommendation API (`h73na-udataresys-extranet.nie.easebar.com/recommender/play`) collect 11 separate store click-funnel events and serve up to **1,000 targeted purchase pop-ups per day** (`notify_pay_recommend`) to Level 40+ players.

---

## 2. VECTOR A: OVERLOOKED GACHA, BATTLE PASS, EVENT WHEEL, AND CONVERSION TRAPS

### A1. 67.4× Early-Draw Suppression in 4 Additional Lightforge Crates (`330001..330003`)
Phase 1 identified 26 Lightforge crates using rules `320001..320003`. Scanning the entire `lucky_draw_weight.pyc` (22 rules) and `lottery_new_pool_data.pyc` (1,050 rows) revealed **4 additional Lightforge crates** using previously unexamined rules **`330001`, `330002`, and `330003`** (bringing the total to **30** suppressed Lightforge crates):

| Pool / Event | Crate Name (EN) | Rule ID | Base Weight (`20004` Gem) | Draw 1 Delta (`d1`) | **Actual Draw 1 Probability** | Official Disclosure (`activity_pop_window_desc`) | **Discrepancy Factor** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **16** | Youthful Glory | `330001` | `372 / 10,000` (`3.72%`) | **`-362`** | **`0.1038%`** (`10 / 9,638`) | `Lightforge Gem: 7.00%` (`APWD 900017`) | **67.4× lower** |
| **17** | Nightbloom Sect | `330002` | `744 / 19,951` (`3.73%`) | **`-724`** | **`0.1040%`** (`20 / 19,227`) | `Lightforge Gem: 7.00%` | **67.3× lower** |
| **29** | Rimecold Sovereign | `330003` | `372 / 10,000` (`3.72%`) | **`-362`** | **`0.1038%`** (`10 / 9,638`) | `Lightforge Gem: 7.00%` (`APWD 900029`) | **67.4× lower** |
| **31** | Scorching Craving | `330001` | `372 / 10,000` (`3.72%`) | **`-362`** | **`0.1038%`** (`10 / 9,638`) | `Lightforge Gem: 7.00%` (`APWD 900031`) | **67.4× lower** |

- **Complete Weight Curve (`330001` / `330003`, first 10 draws):** `[-362, -341, -268, -216, -163, +25, +25, +25, +169, +169]` — `+9,628` hard pity on draw 20. All 5 of the initial half-price draws are subjected to severe negative penalties.

### A2. Combo Crate Secondary-Prize Suppression (`1600114`, `1600116`) and 80% Value-Destroying Duplicate Conversion
Auditing all 6 rules in `lucky_draw_weight_group.pyc` confirmed that in addition to grand prizes, **secondary marquee rewards are also suppressed** during early draws:
- **Pool 15 (`Umbral Weaver`) — `Roentgen Reveal - KAM` (`rk=15002`, `item=15423008`):**
  - Official Disclosure (`APWD 920014`): *"This Crate includes: Midnight Weave Set (0.91%), **Roentgen Reveal - KAM (1.41%)**..."*
  - Actual Table (`return_gift_box_pool_data.pyc` + `rule 1600114`): Base weight `10 / 1,790` (`0.559%`), **draws 1–3 apply `weight_change = -5`** -> effective weight `5 / 1,780` = **`0.281%`** (**5.02× lower than the disclosed `1.41%`!**).
- **Pool 19 (`Stellar Rush`) — `Midnight Drift Set` (`rk=19002`, `item=37540375`):**
  - Official Disclosure (`APWD 920019`): *"**Midnight Drift Set (1.86%)**"*
  - Actual Table (`rule 1600116`): Base `30 / 1,805` (`1.662%`), **draws 1–10 apply `weight_change = -5`** -> **`25 / 1,795 = 1.393%`** (over the same draws 1–20 range, the grand prize `Neon Turbo` is hard-locked at `0.000%`).
- **Hidden Duplicate Conversion Value Destruction:**
  - **Lightforge Loot Crate (`lottery_new_pool_data.pyc` vs. `lottery_new_shop_data.pyc`):** Out of 976 matched decomposable pool slots, **430 slots (44.1%)** refund exactly **`20.0%`** (common Stickers/Charms priced at **5 Lightforge Relics [`20002`]** in the shop — which account for **83.7%–92.0%** of all pulls — convert into only **1 Relic** on duplicate = **80% value destruction!**). A total of **628 slots (64.3%)** refund **`33.3%` or less** (`12.5%` to `33.3%`) of shop price; a `100%` refund applies only to ultra-rare `is_treasure=1` items (330 slots).
  - **Combo Crate Duplicate Refund (`return_gift_box_pool_data.pyc`):** A duplicate `Neon Turbo` (`deduct_price=2,480` Crystgin) refunds only **`33`** fragments (`20005`), `Midnight Drift Set` (`1,080` Crystgin) refunds only **`13`** fragments, and filler items refund **`1–2`** fragments.

### A3. Event Wheels (Turntable Roulette): 1% S-Tier and **0.000% Dead Bait Slices** on the Upgraded Wheel
- **Tables:** `turntable_lottery_pool_data.pyc`, `turntable_lottery_sub_pool_data.pyc`, `turntable_lottery_reward_data.pyc`, `turntable_lottery_special_effect_data.pyc`
- **Starfire Wheel (`sub_pool=100301`, `activity_id=3510801`):**
  - Official Disclosure (`APWD 3510801`): *"Reward Grades: There are four grades: S, A, B, and C. Guarantee System: After 20 total spins, you are guaranteed 1 Grade S reward."* — **Zero probability percentages are disclosed.**
  - Actual Table: On a visually uniform 8-slice wheel (`reward_counts = [2, 2, 2, 2]`), weights are set to **`reward_weights = [1, 14, 30, 55]`**:
    - 2 **Grade S** slices (`Stardust Secret Crate S12 Legendary`, `Starfire Festival 5-5 Deviation Selection Pack`): Combined **`1.0%`** (**`0.50%` per slice** — **25× lower** than the visual `1/8 = 12.5%` cue!).
    - 2 **Grade C** filler slices (`Mod Dust x500`, `Active Starchrom Crate`): **`55.0%`** (`27.5%`/slice). Grade B+C combined = **`85.0%`**.
- **Returning-Player Upgraded Wheel (`activity_backflo_wheel`, `sub_pool=100102`):**
  - The table defines `reward_tiers = [1, 2, 3, 4]` and `reward_weights = [0, 15, 36, 49]`.
  - In `turntable_lottery_reward_data.pyc`, although **`10030` (`Lucky Crit`, `tier=1, is_special=1`)** and **`10031` (`Treasure Vault Tier Upgrade`, `tier=1, is_special=1`)** remain present as wheel slices under `pool_id = 100102`, they have **`weight = 0` (`0.000%`)**, making them **unwinnable visual bait slices**.

### A4. Paid Lucky Bags, Butterfly's Emissary `-5` Penalty, and Battle Pass Stardust Secret Crates
Analysis of `military_supply_crate_data.pyc` (56 crates) + `military_supply_crate_drop_data.pyc` + `military_supply_crate_rare_reward_drop_config_data.pyc` and `MilitarySupplyCrateHelper.pyc`:

1. **Paid Lucky Bags (`37570071 Black Friday`, `37570092 New Year`, `37570160 Carnival`, `37570177 Lightforge Lucky Bag` — Price: `100 Crystgin`):**
   - Official Item Description (`item_data.pyc`): *"Open in your backpack to randomly receive one of the following rewards: **Lightforge Ingot ×10, Crystgin ×6,666**, Lightforge Ingot ×1, Crystgin ×66, Crystgin ×20, Crystgin ×10, Crystgin ×5, [100 Off 500] Shop Coupon, [50 Off 300] Shop Coupon."* (**No odds listed!**)
   - Actual Table (`tot_weight = 1,000,000`):
     - `Crystgin ×6,666`: **`3 / 1,000,000 = 0.0003%`** (**1 in 333,333!**)
     - `Lightforge Ingot ×10`: **`10 / 1,000,000 = 0.0010%`** (**1 in 100,000!**)
     - `Lightforge Ingot ×1`: `2.9987%` (`must_rare = 20`; `1.9987%` in `37570177`)
     - `Crystgin ×5 / ×10 / ×20 / ×66`: `27% / 22% / 16% / 5%` respectively (**70% result in an immediate cash loss far below the 100 Crystgin paid!**)
     - Spend-gated coupons (`[50 Off 300]`, `[100 Off 500]`): **`27.0%`** (`16% + 11%`).
     - **Direct Expected Crystgin Value (EV):** $6666 \times 3\cdot10^{-6} + 66\times 0.05 + 20\times 0.16 + 10\times 0.22 + 5\times 0.27 = \mathbf{10.07\text{ Crystgin}}$ (only a 10.07% direct currency return on 100 Crystgin spent!).
2. **`Surprise Lucky Gift Box` (`37570343`, Price: `100 Crystgin`, `must_rare = 0` — NO Pity!):**
   - The item description leads with 3 outfit sets (`Royal Era Set`, `Cityscape Set`, `Mithril Traveler Set`); actual probability is **`0.20%`** per set (`0.60%` total), while **`88.0%`** consists of **shop coupons requiring `100–500 Crystgin` in additional spending** (`[60 Off 100]` 27%, `[200 Off 500]` 27%, `[100 Off 200]` 17%, `[150 Off 300]` 17%).
3. **`Butterfly's Emissary Crate I` (`37560002`) and `II` (`37560017`):**
   - `military_supply_crate_rare_reward_drop_config_data.pyc` applies an **`add_weight = -5`** penalty at **`count = 0` (first draw)** (reducing base `rare_w = 70` → `65`, dropping probability from `0.870% → 0.808%`; positive ramp-up does not begin until draw 14).
4. **Battle Pass `Stardust Secret Crate` (S12, S13, S14, S15 — `38600132..135`, `37570186..189`, `37570294..297`, `37570323..326`):**
   - **Rare (`20` tokens):** **`80.0%`** basic materials/currency (`Random Supply Crate` alone is `45.0%`), featured Deviation skins **`0.0150%` (1 in 6,667!)**, **`must_rare = 0` (NO Pity!)**.
   - **Epic (`35` tokens):** `60.0%` tokens/currency, featured Mythic Deviation skin **`0.1500%` (1 in 667)**, **`must_rare = 0` (NO Pity!)**.
   - **Legendary (`70` tokens):** `2.50%` and **`must_rare = 0`** in S12–S14; S15 (`37570325`) added a 40-draw pity (`R=1 / N=999,999` trigger + `2.50%` in the normal pool).
   - **Mythic (`100` tokens):** `15.0%` Mythic skin, `must_rare = 5`.
5. **`Skin Time Boxes` (`skin_time_box_info_data.pyc`, 48 boxes):** Disclosed odds (`Permanent 2% / 7d 10% / 3d 27% / 1d 61%`) match table weights (`[66, 330, 891, 2013]`, sum `3,300`); however, **88%** of draws yield temporary 1–3 day rentals (`days=[45, 7, 3, 1]`, `max_days=45` permanent conversion threshold).
6. **`Red Envelope Crystgin Rebate` (`red_envelope_rebate_amount_data.pyc`):** Across all 5 spending tiers (`100` / `1,000` / `2,000` Crystgin), weights are **`(53, 45, 2)`**: **53%** receive the lowest `15%` rebate, **45%** receive `30%`, and the advertised **`75%` rebate has only a `2.00%`** probability (expected average rebate = **`22.95%`**).
7. **Additional Wish Machine Finding (`wish_prize_property_data.pyc`):** Across **113 of 340** rewards, internal `grade` does not match the player-facing `show_grade` (e.g., internal `grade=4` displayed as `show_grade=3`, or `grade=3` displayed as `show_grade=2`).

#### Bytecode Evidence (Vector A — `MilitarySupplyCrateHelper.pyc` & `LotteryNewHelper.pyc`)
Inside `game_common\helper\MilitarySupplyCrateHelper.pyc`, **`no_rare_loot_times`, `no_middle_loot_times`, `total_loot_times`, and `rare_idx_get`** are all declared `SERVER_ONLY` and concealed from the player (lines 126–198):
```python
# game_common\helper\MilitarySupplyCrateHelper.pyc [line 20-30] (Decompiled Bytecode)
class SingleMilitarySupplyCrateDef(CustomDict):
    Property('left_free_loot_times', 0, OWN_CLIENT, LOD_LOW, PER)
    Property('no_rare_loot_times',   0, SERVER_ONLY, LOD_LOW, PER)  # Pity counter NOT sent to client
    Property('no_middle_loot_times', 0, SERVER_ONLY, LOD_LOW, PER)
    Property('total_loot_times',     0, SERVER_ONLY, LOD_LOW, PER)  # Total draw count NOT sent to client
    Property('rare_idx_get', IntKeyIntValueDict, SERVER_ONLY, LOD_LOW, PER)
```

---

## 3. VECTOR B: DISCRIMINATION BY PLAYER PROFILE, SPENDING, AND REGION

### B1. Complete Comparison: China (`cn_pc`) vs. Global (`eu_pc`, `na_pc`, `jp_pc`, `kr_pc`, `sea_pc`, `sa_pc`, `hmt_pc`)
After stripping `_$S@TIDS$_` translation-key noise across `game_common\data\<region>\` (31 tables × 7 regions + `root_na`) and `client_data\<region>\` (17 tables), **21 tables exhibited substantive data/parameter differences**:

| Table / System | China (`cn_pc`) | Global (`eu_pc` / `na_pc` / `jp` / `kr` / `sea`) | Difference / Impact |
| :--- | :---: | :---: | :--- |
| **`lucky_draw_logic_data.pyc`** (`draw_count`) | **`10` draws** | **`5` draws** (across all 7 global regions!) | **2.0× more** draw entries/winners in China |
| **`unit_exchange_shop_data.pyc`** | **637 items** (incl. `tab 4202` + `4002`) | **627 items** | **10 China-exclusive** exchange items (incl. S13/S14/S15 Stardust Secret Crates) |
| **`chat_gift_data.pyc`** | **13** chat reward events | **6** events (`+12` CN vs. `+5` EU) | 2× more free chat code events in China |
| **`activity_config.pyc`** | `+6` CN-exclusive (`Treasure Room` C2C marketplace, WeChat Monthly Reward, Birthday Gift) | `+4` EU-exclusive (Creator Program, Console feedback) | Recurring monthly rewards & peer-to-peer trading marketplace in China |
| **`magic_shop_data.pyc`** (`week_limit_num`) | `[7, 30]` | `[8, 30]` | Weekly limit difference |
| **`activity_gravity_params_data.pyc`** | `[100M, 250M, 460M, 700M]` | `[20M, 50M, 90M, 150M]` | Event milestone threshold scaled by server population |

### B2. Regional Markup in Real-Money Pricing (`recharge_data.pyc` & `recharge_stage_node_data.pyc`)
At reference exchange rates of `1 USD = 7.25 CNY` and `1 EUR = 1.08 USD`, across **175 dual-priced SKUs**, US and especially European players (compounded by 1:1 EUR=USD parity pricing) are systematically charged higher prices than China:

| SKU / Pack | Contents | China (`CNY`) | USD Equivalent | US (`USD`) | **US Markup** | Europe (`EUR`) | **EU Markup (USD Basis)** |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `h73.yj6` | 60 Crystgin | ¥6 | \$0.83 | \$0.99 | **+19.6%** | €0.99 (\$1.07) | **+29.2%** |
| `h73.yj30` / `h73.qyk` | 330 Crystgin / Meta Pass | ¥30 | \$4.14 | \$4.99 | **+20.6%** | €4.99 (\$5.39) | **+30.2%** |
| `h73.yj98` | 1,090 Crystgin | ¥98 | \$13.52 | \$14.99 | **+10.9%** | €14.99 (\$16.19) | **+19.8%** |
| **`h73.yj98.x90`** *(10% off)* | **1,090 Crystgin** | **¥88** *(discounted!)* | \$12.14 | **\$14.99** *(NO discount!)* | **+23.5%** | **€14.99** *(NO discount!)* | **+33.4%** |
| `h73.yj198` | 2,280 Crystgin | ¥198 | \$27.31 | \$29.99 | **+9.8%** | €29.99 (\$32.39) | **+18.6%** |
| **`h73.yj198.x85`** *(15% off)* | **2,280 Crystgin** | **¥168** *(discounted!)* | \$23.17 | **\$29.99** *(NO discount!)* | **+29.4%** | **€29.99** *(NO discount!)* | **+39.8%** |
| `h73.yj648` | 7,880 Crystgin | ¥648 | \$89.38 | \$99.99 | **+11.9%** | €99.99 (\$107.99) | **+20.8%** |
| `h73.bp168` | Battle Pass Luxurious | ¥158 | \$21.79 | \$23.99 | **+10.1%** | €23.99 (\$25.91) | **+18.9%** |
| `h73.bp100` | Battle Pass Level Up | ¥90 | \$12.41 | \$13.99 | **+12.7%** | €13.99 (\$15.11) | **+21.7%** |
| **Recharge Milestone `10009`** | **Top Spending Reward** | **¥5,000** | **\$689.66** | **\$769.99** | **+11.6%** | **€769.99 (\$831.59)** | **+20.6% (+\$142 extra!)** |

### B3. Code Branches Dependent on Account State and Spending
Scanning all 4,564 logic modules (`game_common\*`, `entities\*`, `helper\*`, `ui\*`) yielded:
- **Spending/VIP Branching in Gacha / Lootbox Weights (Honest Negative Finding):** No direct weight modifications conditioned on `total_pay` or `vip_level` were **found** in the shared client-side bytecode of `ReturnLotteryHelper.pyc`, `LotteryNewHelper.pyc`, `NoReturnLotteryHelper.pyc`, or `WishHelper.pyc` (live server-exclusive code is absent from the client; within the shared client-server layer, draw weights depend on the draw counter `guarantee_dict`).
- **CONFIRMED Account-State Manipulations:**
  1. **New-Player Drop Substitution (`DropHelper.get_new_player_replace_item_dict` + `unit_die_drop_data.pyc`):** Across 5 drop IDs (`1200401..1200404`, `1200717`), new players have **`20001` (Lightforge Ingot) substituted with `(37900112, 1)`** and **`20002` (Lightforge Relic) substituted with `(1001, 266/388 Energy Link)`**.
  2. **Returning-Player 2× Luck Bonus (`activity_deviation_data.pyc`, `id=2200043`):** While the standard rate is `base_rate = 10`, returning players receive **`returning_add_rate = +10`** (total `20` — **2.0× rate!**) (`new_player_define = 20`).
  3. **Returning-Player Exclusive Wheel (`ReturningHelper.pyc` + `turntable_lottery_pool_data[1004]`):** Offline duration (`lost_days`, `account_history_online_times`) thresholds trigger a dedicated `backflow` wheel and reward flow.
  4. **Hidden 23-Tier VIP Spending Threshold (`charge_vip_param_data.pyc` + `SysStoreHelper.check_store_goods_vip_lv_limit`):** Hidden spending tiers from `VIP 0 (¥4)` to `VIP 22 (¥1,500,000 ≈ \$207,000 USD)` — concealed from the player UI — can gate store item access (`vip_limit`) via `get_avatar_vip_level`.

---

## 4. VECTOR C: STOREFRONT, FAKE DISCOUNTS, AND DYNAMIC PRICING DARK PATTERNS

### C1. `store_data.pyc` and `store_single_item_price_data.pyc`: 886 Fake / Permanent Strikethrough Prices
Complete timestamp audit of `game_common\data\store_data.pyc` (1,931 store items) and `store_single_item_price_data.pyc` (478 individual prices):

| Category | Items Identified | Share | Concrete Evidence Examples (`good_id` / `item_id`) |
| :--- | :---: | :---: | :--- |
| **1. Never Sold at Full Price (`rate_start <= enable_start` and `rate_end >= enable_end`)** | **372 items** | **51.7%** of discounted | `100100026 Aerial Set` (`2,280 → 1,280`, sale & discount `2025-11-18..2026-11-25` = **372 days**); `100100057 Whimsical Night Set` (`1,280 → 880`, **379 days**); `100100083 Golden Years Set` (`1,280 → 780`, **379 days**); `100100089 Plushie Party Set` (`1,280 → 1,080`, **393 days**) |
| **2. Permanent / Open-Ended / >365-Day "Discounts"** | **263 items** | **36.5%** of discounted | `100100004 Furutaka Demeanor Set` (`1,280 → 1,080`, **499 days**); `100100040 Blackfire Skull Set` (`580 → 60`, `-89.7%`, **470 days**); `100100001 Shadow Panther Set` (`2,280 → 1,780`, **381 days**); `100100002 Punk Puppy Set` (`1,280 → 1,089`, **392 days**) |
| **TOTAL FAKE / PERMANENT DISCOUNTS (`store_data.pyc`)** | **635 / 720** | **88.2%** | 17 of the remaining items also last 180–365 days (`Lightforge Ingot x40`: `6,700 → 4,880`, **315 days**); only 68 last ≤180 days |
| **3. Timeless Permanent Strikethrough Prices (`store_single_item_price_data.pyc`)** | **251 / 478** | **52.5%** | No timestamp field exists at all: `11022248 Weapon Charm: Floral` (`160 → 10`, **`-93.8%`**); `32550564 Wooden Record Player` (`110 → 10`, **`-90.9%`**); `31032022 Purple Lightning` (`1,280 → 320`, **`-75.0%`**); `84100129 Stellar Mew-verse Hat` (`4,200 → 1,280`, **`-69.5%`**) |
| **4. Battle Pass "Flash Sale" Exceeding 1 Year (`battle_pass_discount_data.pyc`)** | **6 / 6 seasons** | **100.0%** | All 6 seasons (`100001..150001`) remain active for **372.0 – 450.4 days** under the banner **"Luxurious Edition Flash Sale — 10% off"** |

### C2. Wish Bazaar / Magic Shop Personalized Random Discount Skew (`magic_shop_random_data.pyc`)
The official UI description (*"random limited-time discounts"*, `magic_shop_data.pyc`) omits the underlying discount weights:
- **Seasons 1–4 (`sum=145`):** The headline **70% discount (`0.3`, `is_lucky=1`)** has a probability of only **`5.52%`** (`8/145`); conversely, the weakest **20% (`0.8`)** and **25% (`0.75`)** discounts dominate with a combined **`67.59%`** (`41.38% + 26.21%`) weight.
- **Season 6 (`sum=118`):** The 70% discount was further reduced to **`5.08%`** (`6/118`), while the weak 20%+25% tiers were raised to **`68.65%`** (`47.46% + 21.19%`).

### C3. Live NetEase Big Data Personalized Store Engine and Level-Scaled Pop-Up Pressure
Bytecode analysis of `helper\MallBigDataHelper.pyc`, `helper\ShoppingMallLog.pyc`, `entities\clientavatar_members\impSysStore.pyc`, and `game_common\data\mall_scene_recommend_params.pyc`:
- **Production API Endpoints:**
  - Global: `POST https://h73na-udataresys-extranet.nie.easebar.com/recommender/play` (`app=h73na`, hardcoded token: `[REDACTED_BIGDATA_TOKEN_GLOBAL]`)
  - China: `POST https://h73-udataresys-extranet.nie.netease.com/recommender/play` (`app=h73`, hardcoded token: `[REDACTED_BIGDATA_TOKEN_CN]`)
- **4 Active AI Recommendation Models:** `MallHotBannerRecommond` (hot banner ordering), `MallCommodity` (product recommendation), `MallNewItem` (new arrival placement), `MallBuildRecemmond` (building/furniture pack recommendation).
- **Level-Based Daily Purchase Pop-Up Escalation (`mall_scene_recommend_params.pyc` + `impSysStore.check_can_show_time`):**
  ```python
  # entities\clientavatar_members\impSysStore.pyc -> check_can_show_time [Decompiled Bytecode]
  # mall_scene_recommend_params['recommend_frequency_level']['dict'] = {5: 3, 20: 10, 40: 1000, 50: 1000}
  max_show_time = 0
  for key, value in max_show_time_dict.items():
      if self.level >= key:
          max_show_time = value
  if cur_show_time < max_show_time:
      UIUtils.set_avatar_ui_setting('PanelBubbleMallRecommend', setting_key, cur_show_time + 1)
      return True
  return False
  ```
  - Level 5–19: **3** targeted purchase pop-ups per day (`notify_pay_recommend`)
  - Level 20–39: **10** pop-ups per day
  - **Level 40+:** **1,000** pop-ups per day (effectively unlimited nudging!)

---

## 5. VECTOR D: IN-GAME DROP THROTTLING, DEVIATION RATES, AND EOMM / BOT MANIPULATION

### D1. Hidden Exponential Drop Decay (`prob → 1e-06`) and 794 Silent Cyclic Caps
Decompiled Python 3.11 bytecode logic of `cal_avatar_limit_drop_prob(drop_record, drop_conf)` in `game_common\drop\DropHelper.pyc`:

```python
# game_common\drop\DropHelper.pyc -> cal_avatar_limit_drop_prob [line 451] (Verbatim Bytecode Reconstruction)
def cal_avatar_limit_drop_prob(drop_record, drop_conf):
    prob = 1.0 * drop_conf['prob'] / drop_conf['prob_base']
    this_time = drop_record.tot_num + 1
    is_last_win = (drop_record.last_succ > 0) and (drop_record.last_succ == drop_record.tot_num)
    if is_last_win and (drop_record.last_succ2 + 1 != drop_record.last_succ) and drop_conf['double_rate']:
        prob = 1.0 * drop_conf['double_rate'] / drop_conf['prob_base']
    else:
        # HIDDEN EXPONENTIAL DECAY / SOFT-CAP
        if this_time <= drop_record.half_till:
            if 'max_half_times' in drop_conf and drop_record.half_times >= drop_conf['max_half_times']:
                prob = 1e-06                                           # 0.0001% (ONE IN A MILLION!)
            else:
                prob *= (1 - drop_conf['half_rate']) ** drop_record.half_times
        # Hidden 'bless' recovery curve after consecutive failures (continuous_fail_num)
        if drop_conf['bless_times'] != 0 and continuous_fail_num >= drop_conf['bless_times']:
            if drop_conf.get('max_bless_times', 0) > 0 and (continuous_fail_num - bless_times) >= drop_conf['max_bless_times']:
                prob = 1.0
            else:
                prob *= (1 + drop_conf['bless_rate']) ** (continuous_fail_num - bless_times + 1)
    return min(1.0 * drop_conf['max_rate'] / drop_conf['prob_base'], prob)
```

Concrete impact across `game_common\data\gift_player_drop_rule_data.pyc` (**1,102 rules**):
- **Exponential probability decay (`half_rate > 0`) on 246 rules:**
  - **Weapon Drops (`rule=110001`, ACS12/SN700, etc.):** After 5 daily drops, **`30%` decay** per drop (`half_rate=0.3`), hard daily cap = **`6`**.
  - **Armor Drops (`rule=110011`, Agent Set, etc.):** After 5 drops, **`50%` halving** per drop (`half_rate=0.5`), daily cap = **`10`**.
  - **Furniture Formulas (`rule=110021`):** After 5 drops, **`20%` decay**, daily cap = **`10`** (`rule=110031` wall/floor formulas daily cap = **`15`**).
  - **Chaos Code Deviations (`120108..120111` — Extradimensional Cat `0.1%`, Pyro Dino `0.5%`, Snowsprite `1.0%`, Mr. Wish `5.0%`):** After 10 drops, **`50%` halving** (`half_rate=0.5`, `max_half_times=10..16` → **`0.0001%`**), daily cap = **`5`**.
  - **Gravity Tide Cosmetics (`150211/150213`):** After 4 drops, **`50%` halving**, cap = **`15`**.
- **Silent cyclic limits (`cycle_num`) on 794 rules:** E.g., `The Digby Boy` (`rule=110052`: max 2 drops per 30 minutes, `10%` base); `Artisan's Touch` (`110053`: max 2 drops per 240 minutes); plus **7 account-wide daily/weekly limits** in `unit_die_drop_data.pyc` (`account_limit_num = 1..50`) and a weekly account limit of 15 in `unit_die_drop_group_data[104]`.

### D2. Rare / High-Tier Deviation Capture Rates (`abnormal_capture_rate_data.pyc`)
Capture failure and escape mathematics by tier differential (`delta = -4 .. +2`):

| Tier Differential (`delta`) | Initial Rate (`init_rate`) | Attempt 1–4 Rates (`settlement_rate1..4`) | Max Attempts | Guarantee (`must_succeed_num`) | **4-Attempt Escape Probability** |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`-4`** | **`0.2%`** | `0.5% → 1.0% → 3.0% → 6.0%` | 4 | `99` *(effectively NONE)* | **`89.82%`** |
| **`-3`** | **`0.5%`** | `1.0% → 3.0% → 6.0% → 10.0%` | 4 | `99` *(effectively NONE)* | **`81.22%`** |
| **`-2`** | **`1.0%`** | `5.0% → 8.0% → 10.0% → 15.0%` | 4 | `99` *(effectively NONE)* | **`66.86%`** |
| `0` | `20.0%` | `40.0% → 60.0% → 80.0% → 90.0%` | 4 | `99` | `0.48%` |
| `+2` | `70.0%` | `80.0% → 100.0%` | 2 | `2` | `0.00%` |

- Furthermore, `ModDataHelper.get_mod_v2_shiny_probability()` reads a default shiny mod probability of `0.3` (with `mod2_flash_pity_range`); rare Deviation drops in `gift_player_drop_rule_data` (`110075..110079`, `110242`, `119127..119229`) start at a base probability of **`0.01%` (1 in 10,000)** before ramping up via the `bless` curve.

### D3. EOMM Loss-Streak Protection, Hidden Bot Lobbies, and Fake AI "Robot Territories"
1. **EOMM and Disguised Bot Matchmaking (`game_common\data\matching_room_parameters_data.pyc`):**
   - **Mode `610001040` (`match_type=3`):** `rounds_consecutive_lose_triggered_protection = 1` (protection triggers **after a single loss!**), `score_default = 800`.
   - **Deviation Arena (`1311001..1311005`, `match_type=2`):** `rounds_consecutive_lose_triggered_protection = 2` (protection after 2 consecutive losses), `time_trigger_for_robot_matching = 180` (**silent bot opponent after 180 s**), `time_trigger_for_matching_interval_expansion = 3` s, `score_default = 1200`.
   - **Ranked / Seasonal Mode (`1315002`, `match_type=4`):** `rounds_consecutive_lose_triggered_protection = 4` (protection after 4 consecutive losses), `time_trigger_for_robot_matching = 120` (**silent bot opponent after 120 s**), `score_default = 800`.
   - The UI displays only *"Searching for suitable opponents..."* (`后台匹配中，正在为你寻找合适的对手···`); neither bot backfill nor loss-streak protection is disclosed to players.
2. **3,114 Fake Player Profiles and Name-Collision Blocklist (`dummy_player_info_data.pyc`, `pvp_robot_name_lib.pyc`, `game_common\utility.pyc`):**
   - **3,114** realistic fake player profiles are defined on EU (`eu_pc`) servers (1,590 male + 1,524 female: `Tenboy`, `CapMicious`, `Frerash`, `Zayorright`, `PXXester`, `SirAllPR`), and **3,105** on China (`cn_pc`) servers.
   - The **`check_uds_robot_name(char_name)`** function in `game_common\utility.pyc` blocks real players from choosing any of these 3,114 names:
     ```python
     # game_common\utility.pyc -> check_uds_robot_name [line 807] (Decompiled Bytecode)
     def check_uds_robot_name(char_name):
         for name_list in DataMgr.common_data('pvp_robot_name_lib').values():
             if char_name in name_list['name_list']:
                 return False   # Real players CANNOT claim this name -> bot identity preserved
         return True
     ```
3. **Fake AI "Robot Territories" on RaidZone (`rust`) Servers (`robot_territory_*` + `SeasonHelper.get_rust_server_robot_territory_conf_id`):**
   - `robot_territory_type_data.pyc` stores **52 prebuilt player base templates** (4 tiers: `11001`, `21001`, `31001`, `41001`).
   - Based on server age (`1–12h`, `12–24h`, `24–48h`, `48–72h`, `72–120h`, `120–999h`) and active player count (`0–20`, `20–50`, `50–120`, `120–200`, `200–999`), `robot_territory_refresh_data.pyc` maintains **7 to 17 fake AI bases** active on the map, refreshed every **120 seconds** (`robot_territory_const_data.pyc`: `refresh_interval=120`).

---

## 6. VECTOR E: BACKGROUND TELEMETRY, HARDWARE FINGERPRINTING, AND DATA COLLECTION AUDIT

Static scanning of all 4,564 client scripts identified **95 external domains**, **74 rich telemetry/SDK collectors**, and **267 DRPF reporting functions**:

### E1. Collected System, Hardware, and Identity Data (Static Bytecode Inventory)

| Category | Client Module / Function | Concrete Fields & APIs Collected | Target Endpoint |
| :--- | :--- | :--- | :--- |
| **Pre-Login & In-Game Hardware Fingerprinting** | `patch\patch_utils\patch_drpf.pyc`, `pre_patch_drpf.pyc`, `unisdk_helper\gamereleated_members\impDrpf.pyc` (`flash_base_drpf_common_info`, `_get_pc_c_block_info`) | `mac_addr`, `udid`, `first_device_id`, `unisdk_deviceid`, `transid`, `imei`, `oaid`, **`caid`** (China Advertising ID — persistent IDFA alternative fingerprint), `device_model`, `adapter_id` (GPU PCI ID), `driver_version`, `cpu_model`, `gpu_model`, `manufacturer`, `is_laptop`, `os_name`, `os_ver`, `device_width/height`, `shader_cache_version`, `is_emulator`, `is_root`, `wired_network`, and C: drive capacity/free space via **`kernel32.GetDiskFreeSpaceExW("C:\\")`** | `https://drpf-{id}.proxima.nie.easebar.com` / `.netease.com` |
| **Studio / Farm Device Blacklist** | `impDrpf._check_studio_device_blacklist` + `client_const.STUDIO_DEVICE_RULES` | Cross-matches CPU/GPU/brand/model/resolution keywords and reports under the **`is_suspected_studio_device`** flag | DRPF |
| **Network, Location, and Account Correlation** | `impDrpf.flash_player_drpf_common_info`, `impDrpf._drpf_common`, `impNet.pyc` | Public IPv4 (`ip`), public IPv6 (`ipv6`), `tzname`, `country_code`, `prepatch_region_info`, ISP (`SDC_LOG_APP_ISP`), `STEAM_ID`, `hostid`, `player_uid`, `username`, `create_time`, **`vip` (`get_vip`)**, `grade`, `socket.gethostname()` | `https://who.nie.easebar.com/`, `probe.easebar.com`, DRPF |
| **Windows Registry Access** | `unisdk_helper\CommonSDKManager.pyc` | Calls `winreg.OpenKey(HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run", 0, KEY_ALL_ACCESS)` to enumerate all startup keys (`EnumValue`) and delete legacy AppsFlyer persistent tracking keys (`AF_counter_*`, `AF_uuid_*`) (writes local files `AF_COUNTER_FILE_TEMP`, `DEVICE_ID_FILE_TEMP`, `TICKTOK_ACTIVE_FLAG` under `Documents\`) | Local Registry & AppsFlyer |
| **11-Step Store Behavioral Tracking (Funnel)** | `helper\ShoppingMallLog.pyc`, `helper\MallBigDataHelper.pyc`, `helper\CharmUdsDataHelper.pyc` | Every store tab click, page scroll, item click, purchase-confirmation open, option toggle inside the confirmation dialog, and purchase completion (`add_click_tab_log`, `shop_goods_shelf_log`, `add_click_goods_item_log`, `add_open_buy_confirm_log`, `add_confirm_check_buy_log`, `success_buy_confirm_log`) is transmitted as `ItemRec` / `mall_buy_recommend_info` | `h73na-udataresys-extranet.nie.easebar.com/recommender/play`, DRPF |
| **Multi-Network Ad Attribution & Performance / Anti-Cheat SDK** | `AppsflyerReporter.pyc`, `TwitchReporter.pyc`, `TiktokHelper.pyc`, `impPerformanceCollector.pyc`, `impJankTrace.pyc`, `impFaceDetect.pyc` | 5 ad networks (`AD_CHANNEL_APPSFLYER`, `FACEBOOK`, `FIREBASE`, `GAMESIGHT`, `GOOGLE`), battery state, frame timing, anti-cheat telemetry, screenshot/photo uploaders (`fp.ps.easebar.com`), `NtUniSdkFaceDetect.dll` | `acsdk.gameyw.easebar.com`, `applog.matrix.easebar.com`, `sigma-performance-h73na.proxima.nie.easebar.com`, `sigma-janktrace-h73na.proxima.nie.easebar.com` |

---

## 7. VECTOR F: OFFICIAL IN-GAME DISCLOSURES VS. ACTUAL MATHEMATICS COMPARISON TABLE

| # | System | Official In-Game Disclosure (Verbatim EN) | Code / Table Reality | Concrete Discrepancy / Gap |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Lightforge Pools 16/17/29/31** | *"1) Lightforge Gem: 7.00%"* (`APWD 900017/29/31`) | `330001..330003`: Draw 1 `10/9,638 = 0.1038%` | **67.4× lower** (Draw 1) |
| 2 | **Combo Crate Pool 15 (`Umbral Weaver`)** | *"Roentgen Reveal - KAM (1.41%)"* (`APWD 920014`) | `1600114`: Draws 1–3 `5/1,780 = 0.281%` | **5.02× lower** (Draws 1–3) |
| 3 | **Combo Crate Pool 19 (`Stellar Rush`)** | *"Midnight Drift Set (1.86%)"* (`APWD 920019`) | `1600116`: Draws 1–10 `25/1,795 = 1.393%` | **1.34× lower** (Draws 1–10) |
| 4 | **Starfire Wheel (`100301`)** | *"Four grades: S, A, B, and C"* (8 equal visual slices; **no** odds) | `reward_weights = [1, 14, 30, 55]` (S = `1%`, C = `55%`) | **25× lower** than visual `25%` cue |
| 5 | **Backflow Upgraded Wheel (`100102`)** | S-tier `Lucky Crit` / `Upgrade` displayed on wheel | `reward_weights = [0, 15, 36, 49]` (`tier=1` = **`0`**) | **0.000%** (impossible dead slice) |
| 6 | **Paid Lucky Bags (`37570071/092/160`)** | *"Randomly receive: Ingot ×10, Crystgin ×6,666..."* (**no** odds) | `6,666 Crystgin = 0.0003%` (1/333,333); cash EV = `10.07` | **100 Crystgin → 10.07 EV (90% loss)** |
| 7 | **Surprise Lucky Gift Box (`37570343`)** | Lists 3 outfit sets first (**no** odds, **no** pity) | `0.20%` per set, spend-gated coupons **`88.0%`** | **440×** more likely coupon vs. single outfit |
| 8 | **Red Envelope Rebate** | *"Up to 75% rebate"* | `15%` (`53%`), `30%` (`45%`), `75%` (**`2%`**); EV = `22.95%` | **3.27× lower** mean return |
| 9 | **Magic Shop / Wish Bazaar** | *"Random limited-time discounts"* | `70%` off `5.08%–5.52%`; `20%–25%` off **`67.6%–68.6%`** | **12–13×** weight on weak discounts |
| 10 | **Store Discounts (`store_data`)** | High strikethrough "original price" label | **635 / 720 (88.2%)** never sold at full price or >365 days | **88.2% fake/permanent reference prices** |
| 11 | **Battle Pass "Flash Sale"** | *"Luxurious Edition Flash Sale — 10% off"* | Active for **372–450.4 days** across **6 / 6 seasons** | **6–7×** the length of a season |
| 12 | **Regional Parity (CN vs. Global)** | **No** disclosure of regional odds/draw differences | `draw_count` CN `10` vs. Global `5`; EUR prices `+15%–39.8%` | **2× draws & up to +40% EU premium** |
| 13 | **Open-World / Dungeon Drops** | **No** disclosure of exponential drop decay | **246 rules** `prob *= (1-half_rate)^n → 0.0001%` | **1,000–100,000×** silent reduction |
| 14 | **PvP / Arena Matchmaking** | *"Searching for suitable opponents..."* | Protection at 1/2/4 losses, bot at 120–180 s, 3,114 fake profiles | **Undisclosed EOMM & disguised bots** |

---

## 8. CONSUMER PROTECTION, LEGAL, AND TECHNICAL IMPACT ANALYSIS

> [!CAUTION]
> **Not Legal Advice:** The following analysis identifies **potential consumer transparency concerns and regulatory risk areas** based on static client data. It does **not** constitute a legal determination of violations. Any formal assessment requires independent qualified counsel and live evidence (server behavior, historical pricing logs, network traffic) beyond the scope of this offline archive. See [unverified_claims.md](../phase3/unverified_claims.md) (TEST 3) for the historical pricing limitation.

1. **Potential Fictitious Reference Pricing / Strikethrough Discount Concerns (EU Omnibus Directive 2019/2161, FTC 16 CFR Part 233, Turkish Consumer Protection Law No. 6502 Art. 61 & Regulation on Commercial Advertising and Unfair Commercial Practices Art. 14):**
   - Under the EU Omnibus Directive (Article 6a) and Turkey's Regulation on Commercial Advertising and Unfair Commercial Practices, the strikethrough "prior price" of a discounted product must be the **lowest price actually applied within the preceding 30 days**.
   - Having **372 items in `store_data.pyc` discounted across 100% of their entire sale window**, **251 items in `store_single_item_price_data.pyc` permanently discounted without any timestamps**, and a **372–450 day "Flash Sale" label across all 6 seasons** **raises potential concerns under** **"misleading price comparison / false urgency"** provisions. Historical live pricing logs would be required to conclusively establish whether a lower price was actually offered in the preceding 30 days (see [unverified_claims.md](../phase3/unverified_claims.md) TEST 3).
2. **Incomplete and Potentially Misleading Chance-Based / Loot Box Disclosures (EU UCPD Annex I, FTC Section 5, PEGI/ESRB/PRC Ministry of Culture Probability Disclosure Rules):**
   - Delivering **`0.1038%` (67.4× lower)** on draw 1 against a disclosed `7.00%` in Lightforge Pools `16/17/29/31`, delivering **`0.281%` (5.02× lower)** against a disclosed `1.41%` in Combo Crate Pool 15, retaining **`0.000%`-weight dead bait slices** on the upgraded wheel (`100102`), and completely omitting **`0.0003%`** odds on 100-Crystgin lucky bags (`37570071`, `37570343`) **raises questions of asymmetric information and hidden weight manipulation** that may distort consumer purchasing decisions.
3. **Data Minimization, Profiling, and Personal Data Protection Law (GDPR Articles 5, 6, 22 & Turkish Personal Data Protection Law No. 6698 / KVKK Arts. 4, 5, 10):**
   - Collecting `MAC`, `UDID`, `CAID`, `OAID`, GPU PCI ID, `C:\` disk space (`GetDiskFreeSpaceExW`), public IPv4/IPv6, and `STEAM_ID` + `VIP` spend tier even prior to login (`patch_drpf.pyc`), scanning the `HKCU\...\CurrentVersion\Run` registry hive with `KEY_ALL_ACCESS`, and streaming an 11-step store click funnel to NetEase's live ML recommender (`udataresys`) + 5 external ad networks **presents potential compliance exposure** under explicit consent and data minimization principles.

---

## 9. INDEPENDENT VERIFICATION INSTRUCTIONS

All quantitative findings and bytecode discoveries in this report can be independently reproduced in a single command against any local Once Human Steam installation:

```powershell
python "<ARCHIVE_ROOT>\once_human_audit_part2\verify_all_findings_part2.py"
```

- Raw machine-readable evidence dump: [audit_evidence_part2.json](../../../data/json/phase2_evidence.json)
- Independent verification script: [verify_all_findings_part2.py](../../../verify/verify_all.py)
- Audit progress log: `audit_progress.log`
