# 研究 4：线上 `Documents/script.npk` 补丁增量差异（`3e14b370` → `114083c7`）与第三阶段复验

**日期：** 2026-12-08 16:13:21  
**证据等级：** **`E1_PROVEN_STATIC`**（直接基于 Steam 原始归档执行 SHA-256、NXFN/CRC 以及行级/字节码级比对）。

---

## 1. 归档完整性与体积 / 模块差异

| 指标 | 旧归档（第三阶段快照） | 新线上归档（`Documents/script.npk`） | 差异 |
|---|---:|---:|---:|
| **SHA-256** | `3e14b370bdbe11edb6a479f94e5697bd35093c4ee354f637206fd3b183dd7b94` | `114083c7ec8b1ed67c796e2fa7eb17a4d10b896eb033503bf327841271420749` | **已变更** |
| **体积** | `95,946,618 B` | `96,075,654 B` | **`+129,036 B`** |
| **`.pyc` 总数** | `2,342` | `2,352` | **`+10` `.pyc`** |
| **逐字节一致 `.pyc`** | — | `2,334 / 2,342`（`99.66%`） | 新增 `10` 个，修改 `8` 个，删除 `0` 个 |
| **`ONCE_HUMAN.exe` SHA-256** | `a8c25789a9c38414...` | `a8c25789a9c38414...` | 一致 |
| **基础包 `script.npk` SHA-256** | `1f56130cc09ae359...` | `1f56130cc09ae359...` | 一致 |

---

## 2. 18 个新增/修改文件的 4 组逻辑变更

1. **变更组 A（11 个文件）— 撤回异常物外观皮肤 `87000540`：** 从 11 张关联数据表（`item_data` `34,866 → 34,865`、`deviation_skin_config_data` `239 → 238`、`deviation_skin_icon_config_data` `53 → 52`、`deviation_skin_item_config_data` `53 → 52`、`achieve_item_data`、`task_object_relative_nos` 等）中同步移除归属 `99000037`（庞然大菇 *Growshroom* / `sco_me37`）的外观皮肤条目 `87000540`（`睡意正浓-庞然大菇`，`sco_me37_fashion_02`，`store_skin = True`，`skill_id = 0`）。
2. **变更组 B（1 个文件）— `season_soc_event_effect_data.pyc`：** 仅对键 `500104` 执行单字段修改 `effect_type: 101 → 103`。
3. **变更组 C（4 个文件）— 启动器禁用 PCDN：** 在 `patch/launcher.pyc`、`patch/mixins/orbit_mixin.pyc`、`patch/mixins/subpackage_mixin.pyc` 与 `patch/patch_utils/orbitDownloader.pyc` 中为补丁下载流程加入 `forbiden_pcdn = True` 标记及 `is_current_special_t1_downloading`。
4. **变更组 D（2 个文件）— 私人服 GM 下拉菜单 UI 修复：** 在 `gm_dropdown_small_content.pyc` 与 `popup_setting_widgets.pyc` 中将背景自适应逻辑重构迁移至辅助函数 `fit_dropdown_bg`。

### 2.1. 补丁新增的 10 个文件（`ADDED_TO_PATCH` — 与基础包 `script.npk` 对比）
| 文件 | 新体积 | 相对基础包 `script.npk` 差异 |
|---|---:|---|
| `client_data/deviation_fashion_mapping_config_data.pyc` | `2,019 B` | 行数 `61→61`，+0/-0/~1 |
| `game_common/data/combat_deviation_skin_data.pyc` | `95,260 B` | 行数 `449→449`，+0/-0/~1 |
| `game_common/data/deviation_skin_config_data.pyc` | `58,711 B` | 行数 `239→238`，+0/-1/~0 |
| `game_common/data/deviation_skin_icon_config_data.pyc` | `4,959 B` | 行数 `53→52`，+0/-1/~0 |
| `game_common/data/deviation_skin_item_config_data.pyc` | `1,563 B` | 行数 `53→52`，+0/-1/~0 |
| `game_common/data/season_soc_event_effect_data.pyc` | `15,381 B` | 行数 `64→64`，+0/-0/~1 |
| `patch/launcher.pyc` | `279,996 B` | 修改函数：`['LauncherBase._imp_fetch_patch_npks']`，新增函数：`[]`，新增字符串：`['fetch_patch_npks, forbiden_pcdn = True']` |
| `patch/mixins/orbit_mixin.pyc` | `14,910 B` | 修改函数：`['OrbitMixin.fetch_file_orbit']`，新增函数：`[]`，新增字符串：`[]` |
| `patch/mixins/subpackage_mixin.pyc` | `101,061 B` | 修改函数：`['SubpackageMixin']`，新增函数：`['SubpackageMixin.is_current_special_t1_downloading']`，新增字符串：`[]` |
| `patch/patch_utils/orbitDownloader.pyc` | `16,112 B` | 修改函数：`['OrbitDownloader.downloadFile']`，新增函数：`[]`，新增字符串：`[', forbiden_pcdn:']` |

### 2.2. 补丁内修改的 8 个文件（`MODIFIED_IN_PATCH` — 与旧补丁 `3e14b370` 对比）
| 文件 | 体积变化 | 相对旧补丁差异 |
|---|---:|---|
| `game_common/data/achieve_item_data.pyc` | `487,319 → 487,305 B` | 行数 `34,866→34,865`，+0/-1/~0 |
| `game_common/data/achieve_item_monitor_data.pyc` | `125,999 → 125,995 B` | 行数 `296→296`，+0/-0/~1 |
| `game_common/data/item_data.pyc` | `11,697,755 → 11,697,417 B` | 行数 `34,866→34,865`，+0/-1/~0 |
| `game_common/data/item_same_name_data.pyc` | `200,582 → 200,578 B` | 行数 `2,793→2,793`，+0/-0/~1 |
| `game_common/data/task_object_relative_nos.pyc` | `502,458 → 502,440 B` | 行数 `463→463`，+0/-0/~2 |
| `game_common/data/type_2_item_data.pyc` | `144,361 → 144,357 B` | 行数 `206→206`，+0/-0/~1 |
| `ui/private_server_gm_ui_part/set/gm_dropdown_small_content.pyc` | `12,337 → 10,818 B` | 修改函数：`['<module>', 'GMDropdownSmallContentBase', 'GMDropdownSmallContentBase.__init_ui_node']`，新增：`[]`，删除：`['GMDropdownSmallContentBase._fit_bg_to_items']` |
| `ui/private_server_popup_setting_part/popup_setting_widgets.pyc` | `43,090 → 45,025 B` | 修改函数：`['<module>', 'PopupSetAbsTimeDropdownBase.show_dropdown', 'PopupSetDropDownBase.on_menu_click', 'PopupSetTimeDropdownBase.show_dropdown']`，新增：`['fit_dropdown_bg']`，删除：`[]` |

---

## 3. 第三阶段及 `part3_corrections` 发现在新线上版本（`114083c7`）中的复验结果

**总评结论：** **`7` 项 `UNCHANGED_VERIFIED`**，**`2` 项 `MINOR_DELTA`（指标影响为 `0`）**，**`0` 项 `CHANGED / INVALIDATED`**。

| 发现编号 | 审计范围 | 线上 `114083c7` 状态 | 受影响热更文件 | 复验说明 |
|---|---|---|---|---|
| `P3-F01 / C3` | 星铸池 29（`330003`）第 1 抽权重压低 | `UNCHANGED_VERIFIED` | `无` | 在 `3e14b370` 与 `114083c7` 之间，`lucky_draw_weight.pyc` 与 `lottery_new_pool_data.pyc` 均未发生任何改动；`weight_list[0]` 仍为 `-362`（100% 逐字节一致）。 |
| `P3-F02 / C1` | `gift_player_drop_rule_data` 794 条受限掉落规则（共 1,102 条） | `UNCHANGED_VERIFIED` | `无` | `3e14b370 -> 114083c7` 间逐字节一致（总计 1,102 行；受限规则仍严格为 794 条）。 |
| `P3-F03 / C2 / C6` | 商城 / SkinTimeBox / 礼包表 + `item_data`（移除 `87000540`） | `MINOR_DELTA_NO_METRIC_IMPACT` | `['game_common/data/item_data.pyc']` | `store_data`（1,938 条）与 `store_single_item_price_data`（478 条）逐字节一致。`item_data` 从 `34,866 -> 34,865` 仅因撤回异常物外观皮肤 `87000540`（`sco_me37_fashion_02`）；该 ID 不在 `store_data`、不在 `ssip`，也不在 `vending_item_category_data` 中。 |
| `P3-F04 / C7` | 747 件物品分解/拆解经济模型 | `UNCHANGED_VERIFIED` | `['game_common/data/item_data.pyc']` | 被移除的 `87000540` 属于自动使用的外观时装道具，无拆解配方；分解/拆解返还率 100% 不受影响。 |
| `P3-F05 / C4` | 异常物词条权重与 `deviation_skin_config_data`（`239 -> 238`） | `MINOR_DELTA_VERIFIED` | `['game_common/data/deviation_skin_config_data.pyc']` | `deviation_quality_drop_data` 与 `deviation_quality_data` 逐字节一致（全部 34–69:1 词条权重未变）。热更补丁新增 `deviation_skin_config_data` 仅移除 1 款商城外观皮肤（`87000540`，`sco_me37_fashion_02`，`store_skin=True`，`skill_id=0`）：行数由 `239 -> 238`（`store_skin` 由 `53 -> 52`）。对任何异色局内词条无影响（175 款含 `skill_id` 的异色皮肤完全未动）。 |
| `P3-F06 / C8` | 交易市场与求购费率参数 + 2,241 条贩卖机条目 | `UNCHANGED_VERIFIED` | `无` | 全部交易市场/求购参数、分类及辅助 `.pyc` 文件在 `114083c7` 中均逐字节一致。 |
| `P3-F07 / C9` | 战令经验倍率（Type 2 与 Type 3） | `UNCHANGED_VERIFIED` | `无` | `114083c7` 中未修改任何 `battle_pass*` 模块。 |
| `P3-F08 / C5` | AppsFlyer / UniSDK / 遥测与隐私同意调用链 | `UNCHANGED_VERIFIED` | `无` | `114083c7` 中未修改任何遥测/SDK/隐私模块。注：4 个启动器/Orbit 下载器模块新增了 `'forbiden_pcdn = True'`（PCDN 网络标记），与 AppsFlyer/UniSDK 遥测无关。 |
| `P3-F09 / TEST1` | 人机与匹配机制 | `UNCHANGED_VERIFIED` | `无` | `114083c7` 中未修改任何 Bot 或匹配模块。 |
