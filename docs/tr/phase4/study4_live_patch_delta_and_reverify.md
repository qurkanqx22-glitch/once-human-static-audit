# Çalışma 4: Canlı `Documents/script.npk` Yama Farkı (`3e14b370` → `114083c7`) ve Faz 3 Yeniden Doğrulaması

**Tarih:** 2026-12-08 16:13:21  
**Kanıt Düzeyi:** **`E1_PROVEN_STATIC`** (doğrudan ham Steam arşivlerinden SHA-256, NXFN/CRC ve satır/bytecode bazlı karşılaştırma).

---

## 1. Arşiv Bütünlüğü ve Boyut / Modül Farkı

| Metrik | Eski Arşiv (Faz 3 Anlık Görüntü) | Yeni Canlı Arşiv (`Documents/script.npk`) | Fark |
|---|---:|---:|---:|
| **SHA-256** | `3e14b370bdbe11edb6a479f94e5697bd35093c4ee354f637206fd3b183dd7b94` | `114083c7ec8b1ed67c796e2fa7eb17a4d10b896eb033503bf327841271420749` | **DEĞİŞTİ** |
| **Boyut** | `95.946.618 B` | `96.075.654 B` | **`+129.036 B`** |
| **Toplam `.pyc`** | `2.342` | `2.352` | **`+10` `.pyc`** |
| **Byte-Özdeş `.pyc`** | — | `2.334 / 2.342` (`%99,66`) | `10` eklendi, `8` değişti, `0` silindi |
| **`ONCE_HUMAN.exe` SHA-256** | `a8c25789a9c38414...` | `a8c25789a9c38414...` | Özdeş |
| **Temel `script.npk` SHA-256** | `1f56130cc09ae359...` | `1f56130cc09ae359...` | Özdeş |

---

## 2. 18 Değişen/Eklenen Dosyanın 4 Mantıksal Değişiklik Grubu

1. **Grup A (11 dosya) — Kozmetik Deviation Skini `87000540` Geri Çekilmesi:** `99000037` (*Growshroom* / `sco_me37`) için `87000540` (`睡意正浓-庞然大菇`, `sco_me37_fashion_02`, `store_skin = True`, `skill_id = 0`) öğesi 11 bağlı veri tablosundan (`item_data` `34.866 → 34.865`, `deviation_skin_config_data` `239 → 238`, `deviation_skin_icon_config_data` `53 → 52`, `deviation_skin_item_config_data` `53 → 52`, `achieve_item_data`, `task_object_relative_nos`, vb.) eşzamanlı kaldırılmıştır.
2. **Grup B (1 dosya) — `season_soc_event_effect_data.pyc`:** Yalnızca `500104` anahtarında `effect_type: 101 → 103` tek alan değişikliği.
3. **Grup C (4 dosya) — Launcher PCDN Devre Dışı Bırakma:** `patch/launcher.pyc`, `patch/mixins/orbit_mixin.pyc`, `patch/mixins/subpackage_mixin.pyc`, `patch/patch_utils/orbitDownloader.pyc` içinde yama indirmelerinde `forbiden_pcdn = True` bayrağı ve `is_current_special_t1_downloading` eklendi.
4. **Grup D (2 dosya) — Özel Sunucu GM Dropdown UI Düzeltmesi:** `gm_dropdown_small_content.pyc` ve `popup_setting_widgets.pyc` içinde `fit_dropdown_bg` yardımcı fonksiyonuna taşıma.

### 2.1. Yamaya Yeni Eklenen 10 Dosya (`ADDED_TO_PATCH` — Temel `script.npk` ile Fark)
| Dosya | Yeni Boyut | Temel `script.npk` Farkı |
|---|---:|---|
| `client_data/deviation_fashion_mapping_config_data.pyc` | `2,019 B` | satır `61→61`, +0/-0/~1 |
| `game_common/data/combat_deviation_skin_data.pyc` | `95,260 B` | satır `449→449`, +0/-0/~1 |
| `game_common/data/deviation_skin_config_data.pyc` | `58,711 B` | satır `239→238`, +0/-1/~0 |
| `game_common/data/deviation_skin_icon_config_data.pyc` | `4,959 B` | satır `53→52`, +0/-1/~0 |
| `game_common/data/deviation_skin_item_config_data.pyc` | `1,563 B` | satır `53→52`, +0/-1/~0 |
| `game_common/data/season_soc_event_effect_data.pyc` | `15,381 B` | satır `64→64`, +0/-0/~1 |
| `patch/launcher.pyc` | `279,996 B` | değişen fonk: `['LauncherBase._imp_fetch_patch_npks']`, eklenen fonk: `[]`, yeni dizgeler: `['fetch_patch_npks, forbiden_pcdn = True']` |
| `patch/mixins/orbit_mixin.pyc` | `14,910 B` | değişen fonk: `['OrbitMixin.fetch_file_orbit']`, eklenen fonk: `[]`, yeni dizgeler: `[]` |
| `patch/mixins/subpackage_mixin.pyc` | `101,061 B` | değişen fonk: `['SubpackageMixin']`, eklenen fonk: `['SubpackageMixin.is_current_special_t1_downloading']`, yeni dizgeler: `[]` |
| `patch/patch_utils/orbitDownloader.pyc` | `16,112 B` | değişen fonk: `['OrbitDownloader.downloadFile']`, eklenen fonk: `[]`, yeni dizgeler: `[', forbiden_pcdn:']` |

### 2.2. Yamada Değiştirilen 8 Dosya (`MODIFIED_IN_PATCH` — Eski `3e14b370` Yaması ile Fark)
| Dosya | Boyut Değişimi | Eski Yama Farkı |
|---|---:|---|
| `game_common/data/achieve_item_data.pyc` | `487,319 → 487,305 B` | satır `34866→34865`, +0/-1/~0 |
| `game_common/data/achieve_item_monitor_data.pyc` | `125,999 → 125,995 B` | satır `296→296`, +0/-0/~1 |
| `game_common/data/item_data.pyc` | `11,697,755 → 11,697,417 B` | satır `34866→34865`, +0/-1/~0 |
| `game_common/data/item_same_name_data.pyc` | `200,582 → 200,578 B` | satır `2793→2793`, +0/-0/~1 |
| `game_common/data/task_object_relative_nos.pyc` | `502,458 → 502,440 B` | satır `463→463`, +0/-0/~2 |
| `game_common/data/type_2_item_data.pyc` | `144,361 → 144,357 B` | satır `206→206`, +0/-0/~1 |
| `ui/private_server_gm_ui_part/set/gm_dropdown_small_content.pyc` | `12,337 → 10,818 B` | değişen fonk: `['<module>', 'GMDropdownSmallContentBase', 'GMDropdownSmallContentBase.__init_ui_node']`, eklenen: `[]`, silinen: `['GMDropdownSmallContentBase._fit_bg_to_items']` |
| `ui/private_server_popup_setting_part/popup_setting_widgets.pyc` | `43,090 → 45,025 B` | değişen fonk: `['<module>', 'PopupSetAbsTimeDropdownBase.show_dropdown', 'PopupSetDropDownBase.on_menu_click', 'PopupSetTimeDropdownBase.show_dropdown']`, eklenen: `['fit_dropdown_bg']`, silinen: `[]` |

---

## 3. Faz 3 ve `part3_corrections` Bulgularının Yeni Canlı Sürümde (`114083c7`) Yeniden Doğrulaması

**Özet Karar:** **`7` UNCHANGED_VERIFIED**, **`2` MINOR_DELTA (metrik etkisi 0)**, **`0` CHANGED / INVALIDATED**.

| Bulgu | Kapsam | Canlı `114083c7` Durumu | Dokunan Hotfix Dosyası | Doğrulama Notu |
|---|---|---|---|---|
| `P3-F01 / C3` | Lightforge Pool 29 (330003) draw-1 weight suppression | `UNCHANGED_VERIFIED` | `Yok` | Neither lucky_draw_weight.pyc nor lottery_new_pool_data.pyc changed between 3e14b370 and 114083c7; weight_list[0] remains -362 (100% byte-identical). |
| `P3-F02 / C1` | gift_player_drop_rule_data 794 drop limit records (capped out of 1,102) | `UNCHANGED_VERIFIED` | `Yok` | Byte-identical across 3e14b370 -> 114083c7 (1,102 total rows; exactly 794 capped rules). |
| `P3-F03 / C2 / C6` | Store / SkinTimeBox / Bundle tables + item_data (87000540 removed) | `MINOR_DELTA_NO_METRIC_IMPACT` | `['game_common/data/item_data.pyc']` | store_data (1,938) & store_single_item_price_data (478) are byte-identical. item_data decreased 34,866 -> 34,865 solely from removal of Deviation fashion skin item 87000540 (sco_me37_fashion_02); 87000540 was NOT in store_data, NOT in ssip, and NOT in vending_item_category_data. |
| `P3-F04 / C7` | 747-item salvage/dismantle economy | `UNCHANGED_VERIFIED` | `['game_common/data/item_data.pyc']` | Removed item 87000540 was an auto-use cosmetic fashion token with no dismantle recipe; salvage/dismantle ratios are 100% unaffected. |
| `P3-F05 / C4` | Deviation trait weights & deviation_skin_config_data (239 -> 238) | `MINOR_DELTA_VERIFIED` | `['game_common/data/deviation_skin_config_data.pyc']` | deviation_quality_drop_data & deviation_quality_data are byte-identical (all 34-69:1 trait weights unchanged). deviation_skin_config_data was added to the hotfix patch removing 1 store cosmetic skin (87000540, sco_me37_fashion_02, store_skin=True, skill_id=0): 239 -> 238 rows (store_skin 53 -> 52). Zero effect on any Shiny gameplay trait (175 Shiny skill_id skins untouched). |
| `P3-F06 / C8` | Market Center & WTB fee parameters + 2,241 vending entries | `UNCHANGED_VERIFIED` | `Yok` | All marketplace/WTB param, category, and helper .pyc files are byte-identical in 114083c7. |
| `P3-F07 / C9` | Battle Pass XP multipliers (Type 2 & Type 3) | `UNCHANGED_VERIFIED` | `Yok` | Zero battle_pass* modules were modified in 114083c7. |
| `P3-F08 / C5` | AppsFlyer / UniSDK / Telemetry & Privacy Consent Chain | `UNCHANGED_VERIFIED` | `Yok` | Zero telemetry/SDK/privacy modules changed in 114083c7. Note: 4 launcher/orbit downloader modules added 'forbiden_pcdn = True' (PCDN network flag), unrelated to AppsFlyer/UniSDK telemetry. |
| `P3-F09 / TEST1` | Bot & Matchmaking mechanics | `UNCHANGED_VERIFIED` | `Yok` | Zero bot or matchmaking modules changed in 114083c7. |
