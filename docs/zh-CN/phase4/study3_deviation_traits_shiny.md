# 研究 3：异常物（Deviation）词条多选概率、去重互斥机制、异色（Shiny）词条池与服务端边界

**日期：** 2026-12-08 16:13:21  
**范围：** `game_common/helper/DeviationHelper.pyc`（L1806–L5750）、`game_common/deviation/fusion/FusionResult.pyc`、`dcs_extend/const/collect_const.pyc::weighted_choice_list`、`deviation_quality_drop_data.pyc`、`deviation_quality_data.pyc`（`873` 个键，`167` 个 `mutex_groups`）、`deviation_quality_with_skin_data.pyc`、`deviation_skin_config_data.pyc`（`238` 条线上记录）、`deviation_base_data.pyc`（`174` 条记录）、`deviation_drop_config_data.pyc`（`136` 条记录）。  
**证据等级：** 两套生成架构、`mutex_groups`、异色优先规则、付费外观分离以及 L5004 二分查找缺陷为 **`E1_PROVEN_STATIC`**；无放回（WOR）反事实模型与 L5004 情景仿真为 **`E2_MODEL_CONDITIONED`**；服务端独占 `DataMgr.server_data(...)` 表内容为 **`E3_HYPOTHESIS_SERVER`**。

---

## 1. 两套词条生成架构与去重/组互斥机制（`E1_PROVEN_STATIC`）

对 `game_common/helper/DeviationHelper.pyc` 的反汇编揭示，《七日世界》（Once Human）内部存在**两套独立的异常物词条生成引擎**，并明确了二者如何执行去重与冲突拦截：

### 1.1. 架构 A — 按槽位生成器（`random_deviation_skills_by_rule` L1868 → `random_deviation_skill_list_for_slot` L2133）
- `deviation_base_data.pyc` 中 **`173 / 173`（`100%`）** 个异常物均配置为 `quality_dict == {1: 0, 2: 1, 3: 2}`（品质 1 → 0 词条，品质 2 → 1 词条，品质 3 → 2 词条）。
- **槽位 1（`skill_count >= 1`）：** 从 `COMMON` 词条池（**Pool 4**，`30` 个正权重词条，`sum_w = 360`）通过 `collect_const.weighted_choice_list(..., limit=1)` 抽取 **`k = 1`** 个词条。若 `with_skin_lib=True`，会将 `deviation_quality_with_skin_data[4]` 中归属该异常物的正权重异色词条并入候选列表。
- **槽位 2（`skill_count >= 2`）：** 从该异常物所属类型词条池（**Pool 1 MATERIAL / Pool 2 WORKER / Pool 3 FIGHT**）抽取 **`k = 1`** 个词条（若 `with_skin_lib=True`，并入对应类型的异色词条）。
- **`skill_count >= 3` 分支（L2173）：** 字节码中留空为 `NOP`（`pass`）。
- **双异色冲突消解（`filter_multi_skin_skills_and_replace`，L2061）：** 若槽位 1 与槽位 2 同时抽出异色词条，**非 COMMON（类型 1/2/3）异色词条始终胜出**；落败的 COMMON 异色词条被移除，并通过 `choice_deviation_skills_by_type` 替换为常规（非异色）词条。

### 1.2. 架构 B — `ctl_id` 词条池与互斥组生成器（`random_deviation_skill_lst_by_pool_and_rule` L1890 → `random_deviation_skill_lst_by_ctl_id` L2272 → `random_deviation_skill_by_group_except` L5209）
- 读取服务端独占表 `DataMgr.server_data('deviation_skill_ctl_data')[ctl_id]`，遍历 `pool_lst`、`pool_season_lst` 与 `pool_weight_lst`（`1..100` 百分比触发率）。
- 跨槽位维护 **`except_group_lst`**；每抽中一个词条，即将其所属 `group` 编号（`deviation_quality_data[skill_id]['group']`）加入 `except_group_lst`。
- 在每个槽位中，`random_deviation_skill_by_group_except`（L5209）对服务端独占表 `deviation_skill_pool_upgrade_data` 下的 **3 个子池**汇总剩余未排除权重：（1）异色/皮肤子池、（2）类型专属子池、（3）通用（常规）子池；随后按权重比例随机抽取。
- **终态修复（`repair_deviation_skill`，L2239）：** 强制约束输出列表中**最多包含 1 个异色/皮肤词条**且**不含重复 `skill_id`**（若检测到第二个异色词条或重复项，则记录错误日志并将其剔除）。
- **预分配异色皮肤词条替换（`replace_deviation_skill_for_skin_config`，L2316）：** 当异常物直接携带异色 `skin_id` 掉落时，提取 `deviation_skin_config_data[skin_id]['skill_id']`，并用其替换现有词条中**同一 `type` 分类下的随机一个词条**。

---

## 2. `34–69:1` 权重差距向实际概率的转化（`E1_PROVEN_STATIC` + `E2_MODEL_CONDITIONED`）

### 2.1. 词条池权重、品质层级与单一互斥组锁定
| 词条池 | 正权重 / 零权重 | 总权重 | 最大:最小权重比 | 正权重 `mutex_groups` | `q=1`（负面/基础） | `q=2`（中档） | `q=3`（金色/稀有） |
|---|---:|---:|---:|---|---:|---:|---:|
| Pool 1（MATERIAL — 领地/采集） | `28`（`0` 个零权） | `291` | `42:1`（`42:1`） | `{'1': 28}` | 4（`57.73%`） | 9（`37.11%`） | 15（`5.15%`） |
| Pool 2（WORKER — 领地/生产） | `25`（`0` 个零权） | `261` | `38:1`（`38:1`） | `{'2': 25}` | 4（`58.24%`） | 4（`35.25%`） | 17（`6.51%`） |
| Pool 3（FIGHT — 战斗） | `19`（`0` 个零权） | `227` | `69:1`（`69:1`） | `{'3': 19}` | 2（`60.79%`） | 12（`37.00%`） | 5（`2.20%`） |
| Pool 4（COMMON — 通用槽位 1） | `30`（`11` 个零权） | `360` | `34:1`（`34:1`） | `{'4': 30}` | 4（`37.78%`） | 6（`56.67%`） | 20（`5.56%`） |
| Pool 11（POOL_11 — 道具/特殊/家具?） | `177`（`0` 个零权） | `1,725` | `10:1`（`10:1`） | `{'11': 172, '11000': 5}` | 0 | 0 | 177（`100.00%`） |

**核心机制结论：**
- Pool 1（*Clumsy* w=42 vs *One more Bottle* w=1）、Pool 2（*Baffling Behavior* w=38 vs *Wildwood Spirit* w=1）、Pool 3（*Sedantary* w=69 vs *Crack Shot* w=1）以及 Pool 4（*Growing Pains 1* w=34 vs *Covert Energy 1* w=1）中的**全部正权重词条，在每个池内共享唯一一个 `mutex_group`（`1, 2, 3, 4`）**。
- **基于以下两项独立机制，`34–69:1` 极值比在真实线上掉落中并不会因多词条抽取而收窄：**
  1. 在架构 A 中，槽位 1 与槽位 2 本就从**彼此独立的池中分别执行 `k = 1` 单抽** → 权重比 **`100%` 原样（`1:1`）** 映射到最终获取概率（Pool 1–3 中 `q=1` 负面/基础词条权重占比高达 **`57.73%–60.79%`**，而全部 `q=3` 金色词条总权重合计仅有 **`2.20%–6.51%`**）。
  2. 在架构 B 中，`except_group_lst` 在首次抽取后即锁定整组，因此即便拥有 3–4 个词条的异常物，也最多只能从 Pool 1、2、3 或 4 中的任意一池获得 **1 个词条**；额外词条只能来自不同 `group` 编号的池（如 `group=6` 异色、Pool 11 的 `11/11000` 等）。

### 2.2. 反事实情景：无互斥组锁定时执行无放回 `k = 1..4` 抽取（`Exact DP` + `MC N = 200,000`，`95% CI`）
假设在同一词条池内不存在组互斥，直接通过 `collect_const.weighted_choice_list(..., pop=True)` 连续无放回抽取 `k = 1, 2, 3, 4` 次，精确解析 Wallenius/DP 极值比及 200,000 次蒙特卡洛验证如下：

| 词条池 | `k = 1`（线上真实比值） | `k = 2`（DP） | `k = 3`（DP） | `k = 4`（DP — 最大 / 最小 %） | `k = 4` 蒙特卡洛（`95% CI`） |
|---|---:|---:|---:|---:|---:|
| Pool 1 | `42.00:1`（`14.43%` / `0.34%`） | `38.71:1` | `35.40:1` | `32.08:1`（`52.45%` / `1.64%`） | `33.20:1` [`31.94, 34.52`] |
| Pool 2 | `38.00:1`（`14.56%` / `0.38%`） | `35.03:1` | `31.97:1` | `28.82:1`（`54.59%` / `1.89%`） | `29.65:1` [`28.60, 30.74`] |
| Pool 3 | `69.00:1`（`30.40%` / `0.44%`） | `55.88:1` | `42.31:1` | `31.78:1`（`85.70%` / `2.70%`） | `31.72:1` [`30.84, 32.62`] |
| Pool 4 | `34.00:1`（`9.44%` / `0.28%`） | `32.35:1` | `30.65:1` | `28.88:1`（`37.41%` / `1.30%`） | `29.26:1` [`27.99, 30.58`] |
| Pool 11 | `10.00:1`（`0.58%` / `0.06%`） | `9.97:1` | `9.95:1` | `9.92:1`（`2.32%` / `0.23%`） | `10.11:1` [`8.97, 11.38`] |

*（注：即便在 Pool 3 的 `k = 4` 反事实抽取下，`69:1` 极值比也仅收敛至 `31.78:1`；Pool 11 则从 `10.00:1` 变为 `9.92:1`，几乎不变。）*

---

## 3. 专属异色（Shiny）词条池、付费外观分离与 `400105`/`400115` 溯源（`E1_PROVEN_STATIC`）

1. **`deviation_quality_with_skin_data.pyc`（`206` 条异色词条映射）：**
   - `type = 1`（MATERIAL）：`3` 个异色词条 — **`0` 个正权重**（全部 `w=0`，`group=6`）。
   - `type = 2`（WORKER）：`17` 个异色词条 — **`7` 个正权重**（`w ≤ 130`），`10` 个零权重。
   - `type = 3`（FIGHT）：`23` 个异色词条 — **`21` 个正权重**（`w = 1` 的 *Lunar Oracle* 变体与 `w = 115` 的 *Glistening Blue* 之间相差 **115×**），`2` 个零权重。
   - `type = 4`（COMMON）：`163` 个异色词条 — 仅 **`2` 个正权重**（`w = 350`，分别归属 *Growshroom* 与 *Extradimensional Cat*），`161` 个零权重（`group = 6`）。
2. **架构 A（`with_skin_lib=True`，品质 3）典型异色获取概率（解析 vs MC `N = 200,000`，`95% CI`）：**

| 异常物 | 类型 | 槽位 1（COMMON）异色 `w` | 槽位 2（类型）异色 `w` | 解析任意异色率 (%) | MC 任意异色率（`95% CI`） | 双异色覆写率（`filter_multi_skin`） |
|---|---|---:|---:|---:|---:|---:|
| Fetch-A-Lot Bunny（`99000014`） | 类型 `2` | `0` | `260` | `49.9040%` | `49.8650%` [`49.6459%, 50.0841%`] | `0.00%`（MC `0.00%`） |
| Festering Gel（`99000008`） | 类型 `3` | `0` | `231` | `50.4367%` | `50.6395%` [`50.4204%, 50.8586%`] | `0.00%`（MC `0.00%`） |
| Polar Jelly（`99000003`） | 类型 `3` | `0` | `1` | `0.4386%` | `0.4575%` [`0.4289%, 0.4880%`] | `0.00%`（MC `0.00%`） |
| Growshroom（`99000037`） | 类型 `2` | `350` | `100` | `63.3413%` | `63.1500%` [`62.9383%, 63.3612%`] | `13.66%`（MC `13.69%`） |
| Extradimensional Cat（`99000051`） | 类型 `2` | `350` | `150` | `67.8010%` | `67.9455%` [`67.7406%, 68.1497%`] | `17.99%`（MC `18.03%`） |

3. **付费外观皮肤 vs 局内异色皮肤（`deviation_skin_config_data.pyc`，`238` 条线上记录 — `114083c7`）：**
   - **`52 / 52`（`100%`）** 商城付费皮肤（`store_skin = True`）均满足 **`skill_id = 0`**（**零局内数值强度 / 无 P2W — 纯外观装饰**）。
   - **`175`** 款异色皮肤全部配置为 `skill_id > 0` 且 `store_skin = False`（`store_skin` 与 `skill_id > 0` 交集为 **`0`**）。
4. **Pool-4 中 11 个 `weight = 0` 词条的完整追踪：**

| `skill_id` | 词条名称 | `group` | `deviation_skin_config_data` 关联 | 状态 |
|---:|---|---:|---|---|
| `400071` | Zeno-Purifier - Dusken of Evernight | `6` | `[990003802]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400092` | Zeno-Purifier - Tiger Slash | `6` | `[990003803]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400098` | Zeno-Purifier - Unending Blade | `6` | `[990003804]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400099` | Mr. Wish - Park Core | `6` | `[990003401]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400100` | Pyro Dino - Burning Justice | `6` | `[990003002]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400101` | Mini Wonder - World Devourer | `6` | `[990005003]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400103` | Snowsprite - Flawless Eternal Dreamer | `6` | `[990005802]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400105` | By-the-Wind - Dream Fairy | `6` | `[]` | UNREFERENCED_IN_CLIENT_TABLES (server-only or unreleased) |
| `400106` | Hydronaut Fish - Evergreen | `6` | `[990004401]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400112` | Gazocchio - Blossoms | `6` | `[990004304]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400115` | Rebecca - Predecessor | `6` | `[]` | UNREFERENCED_IN_CLIENT_TABLES (server-only or unreleased) |

**结论：** 上一阶段未能定位归属的 `400105`（*By-the-Wind - Dream Fairy*）与 `400115`（*Rebecca - Predecessor*），经全量扫描全部 `279` 张异常物数据表后确认，**仅存在于 `deviation_quality_data.pyc` 与 `deviation_quality_drop_data.pyc`（`weight=0`）中**，在客户端未关联至任何皮肤或掉落表（属于尚未实装内容，或仅通过服务端 `drop_rule.param6` / `deviation_skill_pool_upgrade_data` 分发 — `E3_HYPOTHESIS_SERVER`）。

---

## 4. 新发现静态代码缺陷：`_find_one_deviation_skill_by_random_group_conf`（L5004）前缀和二分查找失真

审查 `DeviationHelper.pyc` 第 5004–5054 行后，确认在 `except_group_lst` 非空时存在**确凿的算法缺陷（`E1_PROVEN_STATIC`）**：
1. 代码先通过 `all_weight = skill_group_weight_lst[-1] - dec_weight` 缩小随机上限，并抽取 `group_rate = random.randint(1, all_weight)`。
2. 然而随后的 `bisect.bisect_left(skill_group_weight_lst, group_rate)` 调用，却直接作用于**尚未扣除被排除组权重的原始前缀和数组**之上。
3. 若命中的 `group_id` 恰好属于被排除组，循环会向后顺序扫描并跳转至首个未被排除的组（若直至末尾均被排除，则返回 `0` 并丢弃该词条槽位）。

**数学后果（`E1_PROVEN_STATIC` + `E2_MODEL_CONDITIONED`，`N = 200,000`，`95% CI`）：** 被排除组的权重会全部溢出到紧邻的下一组（**权重溢出 / weight spillover**），而位于前缀和数组末端的组因超出 `all_weight` 上限，其可达概率直接跌至 **`0.00%`（尾部饥饿 / tail starvation）**。

| 测试情景 | 目标组 | 公平条件概率 (%) | 缺陷 L5004 解析概率 (%) | 缺陷 L5004 MC 概率（`95% CI`） | 偏差 |
|---|---|---:|---:|---:|---:|
| `case_A_head_excluded_3groups_50_40_10` | `G1`（w=`40`） | `80.00%` | **`100.00%`** | `100.00%` [`100.00%, 100.00%`] | `+20.00 pp` |
| `case_A_head_excluded_3groups_50_40_10` | `G2`（w=`10`） | `20.00%` | **`0.00%`** | `0.00%` [`0.00%, 0.00%`] | `-20.00 pp` |
| `case_B_head_excluded_4equal_25_25_25_25` | `G1`（w=`25`） | `33.33%` | **`66.67%`** | `66.57%` [`66.36%, 66.78%`] | `+33.33 pp` |
| `case_B_head_excluded_4equal_25_25_25_25` | `G2`（w=`25`） | `33.33%` | **`33.33%`** | `33.43%` [`33.22%, 33.64%`] | `+0.00 pp` |
| `case_B_head_excluded_4equal_25_25_25_25` | `G3`（w=`25`） | `33.33%` | **`0.00%`** | `0.00%` [`0.00%, 0.00%`] | `-33.33 pp` |
| `case_C_middle_excluded_4groups_40_30_20_10` | `G0`（w=`40`） | `57.14%` | **`57.14%`** | `57.39%` [`57.17%, 57.61%`] | `+0.00 pp` |
| `case_C_middle_excluded_4groups_40_30_20_10` | `G2`（w=`20`） | `28.57%` | **`42.86%`** | `42.61%` [`42.39%, 42.83%`] | `+14.29 pp` |
| `case_C_middle_excluded_4groups_40_30_20_10` | `G3`（w=`10`） | `14.29%` | **`0.00%`** | `0.00%` [`0.00%, 0.00%`] | `-14.29 pp` |
| `case_D_pool11_2groups_1720_vs_5_head_excluded` | `G1`（w=`5`） | `100.00%` | **`100.00%`** | `100.00%` [`100.00%, 100.00%`] | `+0.00 pp` |

---

## 5. 由服务端控制的筛选条件（静态假设边界 — `E3_HYPOTHESIS_SERVER`）

`DeviationHelper.pyc` 直接读取以下 **4 张服务端独占数据表**（`DataMgr.server_data(...)`），这些表在 Steam 客户端的 `script.npk` 与 `Documents/script.npk` 归档中**均不存在**：
1. `drop_rule`：收容品质（`param5`）、评级等级（`param2`）以及保底附加词条（`param6`）。
2. `deviation_skill_ctl_data`：各 `ctl_id` 对应的多槽位 `pool_lst`、赛季筛选 `pool_season_lst` 及 `pool_weight_lst`（`0..100`）触发百分比。
3. `deviation_skill_pool_data`：按池划分的词条列表。
4. `deviation_skill_pool_upgrade_data`：预分组的 `skill_group_weight_lst` 数组与分组排序 — 因此，**L5004 二分查找缺陷在线上服务器掉落中具体作用于哪些 `pool_id` 以及触发频率如何，无法通过静态分析证明，维持假设等级**。
