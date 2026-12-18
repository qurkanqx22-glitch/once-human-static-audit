# Study 4: Live `Documents/script.npk` Patch Delta (`3e14b370` → `114083c7`) and Phase 3 Re-Verification

**Date:** 2026-12-08 16:13:21  
**Evidence Level:** **`E1_PROVEN_STATIC`** (direct SHA-256, NXFN/CRC, and row/bytecode-level diff from raw Steam archives).

---

## 1. Archive Integrity and Size / Module Delta

| Metric | Old Archive (Phase 3 Snapshot) | New Live Archive (`Documents/script.npk`) | Delta |
|---|---:|---:|---:|
| **SHA-256** | `3e14b370bdbe11edb6a479f94e5697bd35093c4ee354f637206fd3b183dd7b94` | `114083c7ec8b1ed67c796e2fa7eb17a4d10b896eb033503bf327841271420749` | **CHANGED** |
| **Size** | `95,946,618 B` | `96,075,654 B` | **`+129,036 B`** |
| **Total `.pyc`** | `2,342` | `2,352` | **`+10` `.pyc`** |
| **Byte-Identical `.pyc`** | — | `2,334 / 2,342` (`99.66%`) | `10` added, `8` modified, `0` deleted |
| **`ONCE_HUMAN.exe` SHA-256** | `a8c25789a9c38414...` | `a8c25789a9c38414...` | Identical |
| **Base `script.npk` SHA-256** | `1f56130cc09ae359...` | `1f56130cc09ae359...` | Identical |

---

## 2. 4 Logical Change Groups Across the 18 Added/Modified Files

1. **Group A (11 files) — Withdrawal of Cosmetic Deviation Skin `87000540`:** Item `87000540` (`睡意正浓-庞然大菇`, `sco_me37_fashion_02`, `store_skin = True`, `skill_id = 0`) for `99000037` (*Growshroom* / `sco_me37`) was simultaneously removed across 11 linked data tables (`item_data` `34,866 → 34,865`, `deviation_skin_config_data` `239 → 238`, `deviation_skin_icon_config_data` `53 → 52`, `deviation_skin_item_config_data` `53 → 52`, `achieve_item_data`, `task_object_relative_nos`, etc.).
2. **Group B (1 file) — `season_soc_event_effect_data.pyc`:** Single-field change on key `500104` only: `effect_type: 101 → 103`.
3. **Group C (4 files) — Launcher PCDN Disablement:** Added `forbiden_pcdn = True` flag and `is_current_special_t1_downloading` for patch downloads in `patch/launcher.pyc`, `patch/mixins/orbit_mixin.pyc`, `patch/mixins/subpackage_mixin.pyc`, and `patch/patch_utils/orbitDownloader.pyc`.
4. **Group D (2 files) — Private-Server GM Dropdown UI Fix:** Refactored into helper function `fit_dropdown_bg` in `gm_dropdown_small_content.pyc` and `popup_setting_widgets.pyc`.

### 2.1. 10 Files Newly Added to the Patch (`ADDED_TO_PATCH` — Diff Against Base `script.npk`)
| File | New Size | Diff vs. Base `script.npk` |
|---|---:|---|
| `client_data/deviation_fashion_mapping_config_data.pyc` | `2,019 B` | rows `61→61`, +0/-0/~1 |
| `game_common/data/combat_deviation_skin_data.pyc` | `95,260 B` | rows `449→449`, +0/-0/~1 |
| `game_common/data/deviation_skin_config_data.pyc` | `58,711 B` | rows `239→238`, +0/-1/~0 |
| `game_common/data/deviation_skin_icon_config_data.pyc` | `4,959 B` | rows `53→52`, +0/-1/~0 |
| `game_common/data/deviation_skin_item_config_data.pyc` | `1,563 B` | rows `53→52`, +0/-1/~0 |
| `game_common/data/season_soc_event_effect_data.pyc` | `15,381 B` | rows `64→64`, +0/-0/~1 |
| `patch/launcher.pyc` | `279,996 B` | modified funcs: `['LauncherBase._imp_fetch_patch_npks']`, added funcs: `[]`, new strings: `['fetch_patch_npks, forbiden_pcdn = True']` |
| `patch/mixins/orbit_mixin.pyc` | `14,910 B` | modified funcs: `['OrbitMixin.fetch_file_orbit']`, added funcs: `[]`, new strings: `[]` |
| `patch/mixins/subpackage_mixin.pyc` | `101,061 B` | modified funcs: `['SubpackageMixin']`, added funcs: `['SubpackageMixin.is_current_special_t1_downloading']`, new strings: `[]` |
| `patch/patch_utils/orbitDownloader.pyc` | `16,112 B` | modified funcs: `['OrbitDownloader.downloadFile']`, added funcs: `[]`, new strings: `[', forbiden_pcdn:']` |

### 2.2. 8 Files Modified in the Patch (`MODIFIED_IN_PATCH` — Diff Against Old `3e14b370` Patch)
| File | Size Change | Diff vs. Old Patch |
|---|---:|---|
| `game_common/data/achieve_item_data.pyc` | `487,319 → 487,305 B` | rows `34,866→34,865`, +0/-1/~0 |
| `game_common/data/achieve_item_monitor_data.pyc` | `125,999 → 125,995 B` | rows `296→296`, +0/-0/~1 |
| `game_common/data/item_data.pyc` | `11,697,755 → 11,697,417 B` | rows `34,866→34,865`, +0/-1/~0 |
| `game_common/data/item_same_name_data.pyc` | `200,582 → 200,578 B` | rows `2,793→2,793`, +0/-0/~1 |
| `game_common/data/task_object_relative_nos.pyc` | `502,458 → 502,440 B` | rows `463→463`, +0/-0/~2 |
| `game_common/data/type_2_item_data.pyc` | `144,361 → 144,357 B` | rows `206→206`, +0/-0/~1 |
| `ui/private_server_gm_ui_part/set/gm_dropdown_small_content.pyc` | `12,337 → 10,818 B` | modified funcs: `['<module>', 'GMDropdownSmallContentBase', 'GMDropdownSmallContentBase.__init_ui_node']`, added: `[]`, removed: `['GMDropdownSmallContentBase._fit_bg_to_items']` |
| `ui/private_server_popup_setting_part/popup_setting_widgets.pyc` | `43,090 → 45,025 B` | modified funcs: `['<module>', 'PopupSetAbsTimeDropdownBase.show_dropdown', 'PopupSetDropDownBase.on_menu_click', 'PopupSetTimeDropdownBase.show_dropdown']`, added: `['fit_dropdown_bg']`, removed: `[]` |

---

## 3. Re-Verification of Phase 3 and `part3_corrections` Findings on the New Live Build (`114083c7`)

**Summary Verdict:** **`7` UNCHANGED_VERIFIED**, **`2` MINOR_DELTA (`0` metric impact)**, **`0` CHANGED / INVALIDATED**.

| Finding | Scope | Live `114083c7` Status | Touched Hotfix File(s) | Verification Note |
|---|---|---|---|---|
| `P3-F01 / C3` | Lightforge Pool 29 (330003) draw-1 weight suppression | `UNCHANGED_VERIFIED` | `None` | Neither lucky_draw_weight.pyc nor lottery_new_pool_data.pyc changed between 3e14b370 and 114083c7; weight_list[0] remains -362 (100% byte-identical). |
| `P3-F02 / C1` | gift_player_drop_rule_data 794 drop limit records (capped out of 1,102) | `UNCHANGED_VERIFIED` | `None` | Byte-identical across 3e14b370 -> 114083c7 (1,102 total rows; exactly 794 capped rules). |
| `P3-F03 / C2 / C6` | Store / SkinTimeBox / Bundle tables + item_data (87000540 removed) | `MINOR_DELTA_NO_METRIC_IMPACT` | `['game_common/data/item_data.pyc']` | store_data (1,938) & store_single_item_price_data (478) are byte-identical. item_data decreased 34,866 -> 34,865 solely from removal of Deviation fashion skin item 87000540 (sco_me37_fashion_02); 87000540 was NOT in store_data, NOT in ssip, and NOT in vending_item_category_data. |
| `P3-F04 / C7` | 747-item salvage/dismantle economy | `UNCHANGED_VERIFIED` | `['game_common/data/item_data.pyc']` | Removed item 87000540 was an auto-use cosmetic fashion token with no dismantle recipe; salvage/dismantle ratios are 100% unaffected. |
| `P3-F05 / C4` | Deviation trait weights & deviation_skin_config_data (239 -> 238) | `MINOR_DELTA_VERIFIED` | `['game_common/data/deviation_skin_config_data.pyc']` | deviation_quality_drop_data & deviation_quality_data are byte-identical (all 34-69:1 trait weights unchanged). deviation_skin_config_data was added to the hotfix patch removing 1 store cosmetic skin (87000540, sco_me37_fashion_02, store_skin=True, skill_id=0): 239 -> 238 rows (store_skin 53 -> 52). Zero effect on any Shiny gameplay trait (175 Shiny skill_id skins untouched). |
| `P3-F06 / C8` | Market Center & WTB fee parameters + 2,241 vending entries | `UNCHANGED_VERIFIED` | `None` | All marketplace/WTB param, category, and helper .pyc files are byte-identical in 114083c7. |
| `P3-F07 / C9` | Battle Pass XP multipliers (Type 2 & Type 3) | `UNCHANGED_VERIFIED` | `None` | Zero battle_pass* modules were modified in 114083c7. |
| `P3-F08 / C5` | AppsFlyer / UniSDK / Telemetry & Privacy Consent Chain | `UNCHANGED_VERIFIED` | `None` | Zero telemetry/SDK/privacy modules changed in 114083c7. Note: 4 launcher/orbit downloader modules added 'forbiden_pcdn = True' (PCDN network flag), unrelated to AppsFlyer/UniSDK telemetry. |
| `P3-F09 / TEST1` | Bot & Matchmaking mechanics | `UNCHANGED_VERIFIED` | `None` | Zero bot or matchmaking modules changed in 114083c7. |
