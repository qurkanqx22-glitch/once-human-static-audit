# 七日世界（Once Human）静态审计报告 — 第四阶段（第一期）

**生成日期：** 2026-12-08 16:13:21  
**审计类型：** `100%` 离线静态分析 + 解析建模 + 蒙特卡洛仿真（`95%` 置信区间）  
**完整性原则：** 现有第二阶段、第三阶段与 `part3_corrections` 目录中的任何文件均未作修改。所有产出仅位于 `once_human_audit_part4` 之下。

---

## 1. 文件索引与子报告

- **研究 1（交易市场与求购 1 EL 最低手续费）：** [study1_market_wtb_min_fee.md](./study1_market_wtb_min_fee.md)
- **研究 2（`store_single_item_price_data` 478 条记录与礼包定价核算）：** [study2_bundle_deduction_pricing.md](./study2_bundle_deduction_pricing.md)
- **研究 3（异常物词条多选机制、异色词条池与 L5004 二分查找缺陷）：** [study3_deviation_traits_shiny.md](./study3_deviation_traits_shiny.md)
- **研究 4（线上 `Documents/script.npk` 增量差异 `3e14b370→114083c7` 与第三阶段复验）：** [study4_live_patch_delta_and_reverify.md](./study4_live_patch_delta_and_reverify.md)
- **证据数据集（JSON）：** [phase4_stage1_data.json](../../../data/json/phase4_stage1_data.json)
- **汇总表（CSV）：** [phase4_stage1_summary.csv](../../../data/csv/phase4_stage1_summary.csv)
- **独立冷验证脚本：** [verify_part4_stage1.py](../../../verify/verify_all.py)

---

## 2. 证据等级标准

- **`E1_PROVEN_STATIC`：** 直接基于 Steam 归档解包的 `.pyc` 字节码反汇编与原始 `bindict` 记录在数学上严格确证的发现。
- **`E2_MODEL_CONDITIONED`：** 在静态确证的公式之上，通过解析模型与固定随机种子蒙特卡洛仿真（`N = 200,000`，Wilson / 正态近似 `95% CI`）推导的情景结果；线上玩家的真实成交价格与道具持有分布由服务端掌握。
- **`E3_HYPOTHESIS_SERVER`：** 依赖客户端归档中不存在的 `DataMgr.server_data(...)` 数据表，或依赖线上服务器商城货架/经济实时状态、无法通过静态分析定论的假设。

---

## 3. 执行摘要 — 四项研究的核心确证结论

### 3.1. 研究 1：交易市场（Market Center）与求购（WTB）最低手续费机制（`2,241` 条记录 → `1,890` 件活跃物品）
- **记录拆分（`E1`）：** `vending_item_category_data.pyc` 的 `2,241` 个键中，`1` 个为元数据（`extra_info`），`182` 个因 `ignore=1` 被拒，`168` 个（`74` 件异常物 + `94` 件战斗类）仅限个人贩卖机（Vending Machine）。真正活跃的交易市场/求购物品为 **`1,890`** 件（`1,321` 件可堆叠，`569` 件不可堆叠）。
- **`1 EL` 最低扣费条件与 2 EL 底价（`E1`）：** `get_lowest_price` 对全部 11 个分类强制执行 **`2 EL` 价格下限**（封堵了 `p=1 EL` / `100%` 税率）。成交税（`calculate_profit`）按**逐件**循环计算：仅在 **`p ∈ {2..8}`（7 个整数单价）** 区间高于 `12%`（`50.00% → 12.50%`）；而在全部 **`p ≥ 9`（且 `p % 25 != 0`）** 价位上，因 `int()` 截断而**低于 `12%`**（`p=16` 时低至 `6.25%`）。押金（`calc_deposit`）与求购撤单费（`calc_token_off_deducted`）按**单笔交易**计算（`1 EL` 保底仅在 `Q×p ≤ 99 EL` 时生效）。
- **堆叠放大效应与 UI 预览失真（`E1` + `E2`）：** 在堆叠出售中，逐件循环将 `p ∈ {2..8}` 区间的惩罚（**R1：** 成交额加权 `20.00%`，每组多扣 `+97.96 EL` [`+97.31, +98.62`]）与 `p ∈ {9..20}` 区间的截断优惠（**R2：** 成交额加权 `11.00%`，每组少扣 `-27.13 EL` [`-27.93, -26.33`]）同步放大 `Q` 倍。此外，`UIOnlineTradeSellNumDetailBase.refresh_total_price`（L985）未调用 `calculate_profit`，而是直接计算 `int(Q*p*1200/10000)`，导致堆叠上架时的预览税费与实际扣费严重偏离（`p=2,Q=1000`：预览 `240 EL` vs 实际 `1,000 EL`；`p=16,Q=1000`：预览 `1,920 EL` vs 实际 `1,000 EL`）。

### 3.2. 研究 2：`store_single_item_price_data`（`478` 条记录）与礼包定价核算
- **为何是 `693` 而非 `780`？（`E1`）：** `store_single_item_price_data` 并非单品退款抵扣，而是**按比例分摊的礼包定价（pro-rata）**。剔除 `9` 个内部 `999900xxx` 占位哨兵礼包后，在 **`124` 个唯一真实礼包中的 `70` 个（`56.5%`）** 以及全部组件均可单买的 **`45` 个 CAT1 礼包中的 `38` 个（`84.4%`）** 中，`sum(ssip.price) == bundle.orig_price` 精确相等。
- **真实超付区分（`E1` + `E2`）：**
  - 在 `38 / 45` 个 `EXACT_PRORATA` CAT1 礼包中，补齐陷阱比例为 **`0.00%`**（相较单买剩余组件平均节省 **`-80.39` 星源**；相较最初直接购买整包多出的 `+80.39` 差额仅属于放弃的礼包折扣）。
  - 在 **`7 / 45` 个 `UNDER_DEDUCT` 唯一 CAT1 礼包（`10` 个真实 SKU）** 的原价状态下，高达 **`92.86%`** 的持有子集会出现**真实补齐陷阱（`P_bundle_rem > P_rem_standalone`，平均多付 `+150.00` 星源，最高达 `+670` 星源，见 *Chained Eclipse* `180100013`）**。以 *Starry Cuties*（`170100001`）为例，其 `693+694+693 = 2,080` 的抵扣总和在折扣窗口内（`eff=1,880`，`2026-11-25` 前）补齐剩余组件可**节省** `-373 / -287` 星源，但折扣结束后（`orig=2,340`）反而产生 `+87 / +174` 星源的**真实超付**。
  - **处于折扣期的 `33` 个唯一 CAT1 礼包中，陷阱比例为 `0.00%`**（MC `0.00%` [`0.00%, 0.0019%`]，补齐剩余组件平均节省 `-580.70` 星源）；其中甚至有 `32` 个唯一折扣礼包满足 `sum(ssip.discount_price) > eff_price`（**有利于玩家的过度抵扣**）。

### 3.3. 研究 3：异常物（Deviation）词条概率、异色（Shiny）词条池与服务端边界
- **`34–69:1` 权重比不会因多重抽取而被压缩（`E1`）：** 无论在架构 A（`173/173` 个异常物的 `quality_dict = {1:0, 2:1, 3:2}`，槽位分别从互斥卡池 `k=1` 抽取）还是架构 B（`Pool 1..4` 的全部正权重词条按池共享唯一 `mutex_group` `1,2,3,4`，并由 `except_group_lst` 锁定整组）下，线上实际掉落中的 `42:1`、`38:1`、`69:1`、`34:1` 倍率均 **`1:1` 完整保留**。在 Pool 1–3 中，`q=1` 负面/基础词条占据 **`57.73%–60.79%`** 权重，而 `q=3` 金色词条总权重合计仅有 **`2.20%–6.51%`**。即使在反事实的无互斥 `k=4` 无放回抽取模型（DP+MC `95% CI`）下，Pool 3 的极值比仍高达 `31.78:1`（`MC 31.72:1 [30.84, 32.62]`）。
- **异色词条池与付费外观公平性核查（`E1`）：** 经核实，`deviation_skin_config_data.pyc`（`238` 条线上记录）中 **`52 / 52`（`100%`）付费 `store_skin=True` 皮肤的 `skill_id = 0`**（零数值增益）。`175` 款异色皮肤的 `store_skin` 均为 `False`。对于存在双异色冲突概率的 *Growshroom*（`63.34%`）与 *Extradimensional Cat*（`67.80%`），`filter_multi_skin_skills_and_replace`（L2061）始终优先保留非 COMMON 异色而覆写 COMMON 异色（覆写率分别为 `13.66%` 与 `17.99%`）。`400105` 与 `400115` 在客户端未绑定至任何皮肤或掉落表。
- **新发现静态代码缺陷（`E1` / 线上影响 `E3`）：** `DeviationHelper._find_one_deviation_skill_by_random_group_conf`（L5004）在未扣除 `dec_weight` 的原始 `skill_group_weight_lst` 上执行 `bisect_left` 并向后顺延扫描；在多组词条池排除首组时（如 `[25,25,25,25]`），`G1` 命中率由 `33.33%` 跃升至 `66.67%`，而末尾组 `G3` 则跌至 **`0.00%` 可达率（尾部饥饿）**。由于线上实际触发频次取决于服务端独占的 `deviation_skill_pool_upgrade_data` 结构，其线上影响标记为**假设（`E3`）**。

### 3.4. 研究 4：线上 `Documents/script.npk` 增量差异（`3e14b370` → `114083c7`）与第三阶段复验
- **`+129,036 B`，`2,342 → 2,352` 个 `.pyc`（`E1`）：** `2,334 / 2,342` 个文件（`99.66%`）逐字节完全一致。变更仅集中于 **4 组精准改动**：（1）从 11 张表中同步撤回 `87000540` 异常物外观皮肤（`item_data` `34,866 → 34,865`，`deviation_skin_config_data` `239 → 238`）；（2）`season_soc_event_effect[500104]`（`101 → 103`）；（3）4 个 `patch/` 下载器模块新增 `forbiden_pcdn = True`；（4）2 处私人服 UI 调整。
- **第三阶段复验结论：** **`7/9` 项 `UNCHANGED_VERIFIED`**，**`2/9` 项 `MINOR_DELTA`（指标影响为 `0`）**，**`0` 项失效或推翻**。
