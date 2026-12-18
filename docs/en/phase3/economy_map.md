# ONCE HUMAN — COMPLETE GAME ECONOMY AND MARKETPLACE MAP (VECTORS G & H)

> [!WARNING]
> **ERRATA / CORRECTION NOTE (TRANSPARENCY RECORD):** This document is the original historical snapshot of the Phase 3 investigation. During an independent re-audit prior to publication, **corrections / clarifications were made across 10 items** (e.g., `SkinTimeBox` expected cost `21.23 → 17.47` boxes, true CAT1 inflated bundles `19 → 3` unique bundles + `7` completion traps in Phase 4, Market Center `13% → 12%` sales fee + `1%` refundable deposit, MECE breakdown of the `794` rules, `impPrivacy` iOS scope, and the `11,832 / 100,972` coverage ratio).
> For the current, finalized, and corrected metrics, first consult the **[Phase 3 Corrections Report](../phase3_corrections/corrections_report.md)** and the **[Phase 4 (Stage 1) Report](../phase4/04_phase4_stage1_report.md)**. The original report is archived without deletion in the interest of research transparency.

> [!NOTE]
> **Phase 2 Currency ID Correction:** When `new_player_replace_dict` was examined in the earlier Phase 2 report, ID `1001` was provisionally referred to as Energy Link. A complete dump of `game_common/data/money_material_data.pyc` (`141` currencies) has established definitively: **`1001` = Starchrom** (`shared_token=True`), **`2004` = Energy Link** (`shared_token=False`, converts 1:1 to Astral Sand at season end).

## 1. Currencies and Resource Flow Diagram (§18)

```mermaid
flowchart LR
  Fiat["Real Money (USD/EUR/CNY)"] --> Crystgin["1004 Crystgin (Account)"]
  Crystgin -->|"1:1"| Badge["2014 Colorful Badge"]
  Crystgin -->|"160/80 or 60"| Ingot["20001 Lightforge Ingot"]
  Crystgin -->|"Lucky Bag"| TCrystgin["1005 T-Crystgin (Time-Limited)"]
  Crystgin -->|"Market Center -9% Fee"| SellerC["Seller Net 91% Crystgin"]
  Gameplay["Quests / Bosses / Events"] --> EL["2004 Energy Link (Character)"]
  Gameplay --> Starchrom["1001 Starchrom (Account)"]
  EL -->|"Mod Upgrade 57k -> 0% Refund"| Sink1["Permanent Economy Sink"]
  EL -->|"Market Center -13% Fee"| SellerEL["Seller Net 87% EL"]
  EL -->|"Season End 1:1"| Astral["10001 Astral Sand (Eternaland)"]
  Starchrom -->|"Wish Machine / BP Refresh"| Blueprint["Weapon & Armor Blueprints"]
```

## 2. Core Currencies 10-Criteria Audit Table (`money_material_data.pyc`, 141 Records)

| ID | Name | Account/Character (`shared_token`) | Time-Limited (`is_limit_time`) | Conversion Rule | Season-End Fate | Access / Bottleneck Role |
|---:|---|---|---|---|---|---|
| 1004 | Crystgin | Account (`True`) | No | Direct IAP; `2014` (1:1), `2009` (60) | Retained | Paid primary premium currency (no F2P access). |
| 1005 | T-Crystgin | Account (`True`) | **Yes (`True`)** | Lucky bag / promotional refund | Deleted upon expiration | Time-pressured promotional Crystgin. |
| 1001 | Starchrom | Account (`True`) | No | `2001` Starkinetic Link 1:1 | Retained | Core progression bottleneck for Wish Machine & BP quest refresh (`100` Starchrom). |
| 2004 | Energy Link | Character (`False`) | No | Season-end `10001` Astral Sand (1:1) | **Wiped / 1:1 Astral Sand** | Crafting, repairs, Mod upgrades (`57,000` EL/Q5), Market Center trading. |
| 20001 | Lightforge Ingot | Account (`True`) | No | Gacha draw token (160/80 Crystgin) | Retained | Primary entry token for Lightforge Loot Crates. |
| 20002 | Lightforge Relic | Account (`True`) | No | Duplicate conversion / Relic shop | Retained | Lightforge cosmetic exchange unit. |
| 20004 | Lightforge Gem | Account (`True`) | No | Lightforge grand prize stone | Retained | Grand prize unlock stone (suppressed across first 5 draws). |
| 2007 | Mitsuko's Mark | Account (`True`) | No | Season goals -> Mitsuko shop | Retained | Seasonal cosmetic and crate exchange token. |
| 2011 | Sproutlet | Account (`True`) | No | Cargo Scramble PvP -> Sproutlet shop | Retained | PvP event resource currency. |
| 2013 | Cosmetic Token | Account (`True`) | No | Duplicate cosmetic conversion | Retained | Cosmetic fragment shop currency. |
| 2014 | Colorful Badge | Account (`True`) | No | `1004` Crystgin 1:1 | Retained | Event/store conversion badge. |
| 8001/8002 | Sand of Creation | Character/Item | No | Mod dismantling -> Mod sub-attribute reroll | Subject to season rules | Q5 Mod reroll bottleneck (escalating 30 -> 120 cost). |
| 19000001/2 | Weapon/Armor Mod Parts | Item (`item_data`) | No | Mod dismantling -> Mod upgrades | Subject to Eternaland transfer | Requires `990` parts per Q5 Mod; dismantling returns `693` (70%). |
| 30350001 | Stardust Source | Item (`item_data`) | No | Calibration & gear enhancement | Subject to Eternaland transfer | Primary sink for high-tier calibration and strengthening (30/75/150). |

- **Total Currencies in `money_material_data.pyc`:** `141` (regional payment currencies in `recharge_stage_region_currency_data.pyc`: CN=`CNY`, EU=`EUR`, NA/SA/SEA=`USD`, HMT=`TWD`, JP=`JPY`, KR=`KRW`).
- **Multi-Store Cross-Availability:** `249` items appear across multiple store/exchange systems (`store_data`, `unit_exchange_shop_data`, `lottery_new_shop_data`).

## 3. Sources, Sinks, Salvage, and Economic Bottleneck Analysis (§18.1–18.2)

1. **Crafting vs. Salvage Dismantling Loss (`forge_data.pyc` [17,951 rows] vs. `item_forge_dis_data.pyc` [9,647 rows]):**
   - A total of **`747`** items having both crafting and dismantling records for the same item were compared.
   - Mean material recovery rate: **`12.18%`**, Median: **`7.69%`**, Min: **`1.61%`**, Max: **`66.67%`**.
   - In **`746 / 747`** items, salvage recovery is below 50%.
2. **Mod Upgrade Sink and Dismantling Loss (`mod_enhance_data.pyc`, 72 records):**

| Mod Rarity | Level Count | Total Energy Link | Total Mod Parts | Parts Refunded on Dismantle | Parts Refund % | Energy Link Refund % |
|---|---:|---:|---:|---:|---:|---:|
| Q1 (Common) | 6 | 2,850 | 99 | 99 | 100.0% | **0.0%** |
| Q2 (Uncommon) | 6 | 2,850 | 198 | 198 | 100.0% | **0.0%** |
| Q3 (Rare) | 6 | 11,400 | 396 | 396 | 100.0% | **0.0%** |
| Q4 (Epic) | 6 | 28,500 | 594 | 535 | 90.07% | **0.0%** |
| Q5 (Legendary) | 6 | 57,000 | 990 | 693 | 70.0% | **0.0%** |
| Q6 (Mythic/Special) | 6 | 57,000 | 990 | 693 | 70.0% | **0.0%** |

3. **Mod Sub-Attribute Reroll Cost Escalation (`mod_entry_reroll_consume_data.pyc`):** For Q5 Mods, per-attempt cost scales `30 -> 45 -> 60 -> 75 -> 90 -> 105 -> 120` Sand of Creation (4x escalation; 7-attempt cumulative total `525`). Furthermore, `mod_sys_const_data.pyc` restricts special Sun/Lunar sub-attribute rerolls via **`mod_sun_entry_reroll_limit = 1`**.
4. **Same-Item Valuation Discrepancies (§18.2):** Across 19 store bundles, the list price is +12.5% to +34.2% higher than the sum of component prices in `store_single_item_price_data` (`Collection: Ebon Threnody` 5,340 vs. 3,980 Crystgin); Battle Pass quest refresh costs `100` Starchrom.

## 4. Marketplace, Player-to-Player Trading, Vending Machines, and Treasure Room / CBG (Vector H, §19)

### 4.1 Buyer Payment vs. Seller Net Proceeds Comparison

| Market Channel / Currency | Upfront Listing Fee | Sales Commission | Total Deduction | Seller Net on 10,000 Paid by Buyer | Additional Restrictions |
|---|---:|---:|---:|---:|---|
| Market Center & WTB — Energy Link (`2004`) | `1.0%` (`100` bps, min 1) | `12.0%` (`1200` bps) | **`13.0%`** | **8,700 EL** | Lv 10 unlock; max 10 listings; 5–10 min publication delay; 48h (WTB 72h) duration; mail return after 168h |
| Market Center & WTB — Crystgin (`1004`) | `1.0%` (`100` bps, min 0) | `8.0%` (`800` bps) | **`9.0%`** | **9,100 Crystgin** | Max price `999,999` Crystgin (EL max `9,999,999`); subject to server toggle |
| Market Center — Scenario 1008 (`37300104` Heart of the Ocean) | Custom (`100000`) | `0.0%` | `0%` sale | **10,000** (no sales commission) | Only `season_script_mark_type1 = [1008]` |
| NetEase Treasure Room / CBG (`cbg_global_params`) | Server/CBG web | Server/CBG web | Absent in client | Server-side | Only `191` items; **Lv 30**, **7-day** wait, max **10** orders, **30-day** post-purchase resale lock |
| Solar Vending Machine (`trade_area_constant_data`) | None (building/power) | Absent in client | — | — | `24h` (type 0) / `120h` (type 1) shelf duration; `5`m radius |

### 4.2 Binding, Durability Penalty, and Trade Restrictions
- **Item Binding Ratio (`item_data.pyc`):** Out of `34,866` items, **`10,801`** (`31.0%`) are character/account-bound via `is_bind = 1` (`24,065` have `is_bind = 0`).
- **Marketplace Durability Penalty (`marketplace_param_data.pyc`):** Listing specific equipment types (`durability_rate_reduction_item_type = "3,6;3,7"`) reduces durability by **`5.0%`** (`500/10000`), and items below **`20.0%`** (`2000/10000`) cannot be listed.
- **Anti-Sniping / RMT Delay:** Randomized listing delay `marketcenter_put_on_delay_min = 5`, `max = 10` (minutes); storage capacity `100,000`, warning threshold `80,000`; page refresh cooldown `5` sec.
- **Regional Marketplace Differences:** CBG (`cbg_*`) integrates with NetEase's Chinese ecosystem (藏宝阁); which `marketcenter_money_type` and CBG flags are active on global servers depends on live server configuration.
