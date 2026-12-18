# 七日世界（Once Human）— 第三阶段审计报告重新评估与 10 项修正报告

> [!IMPORTANT]
> **完整性与隔离原则：** 本报告在**不覆盖**任何现有第三阶段文件（`ONCE_HUMAN_DEEP_AUDIT_PART3.md` 及各子报告）的前提下，独立创建于 `part3_corrections/` 目录中。针对每一项条目，均完整记录了原报告中的错误/缺漏表述、原始源表与函数、原始数据记录、修正后的数学计算以及证据等级。

## 0. 修正汇总表（10 项）

| ID | 编号 | 错误严重程度 | 原第三阶段表述 | 修正后的准确结论 | 证据等级 |
|---|---:|---|---|---|---|
| `C01` | 1 | **中等（算术 / 集合交集报告误差）** | `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-10 / Test 2）：针对 794 条规则并列给出 448 条一次性、47 条已过期、124 条未关联与 198 条活跃且已关联的循环规则，但四者之和为 817，未说明其存在交集重叠 | `MECE 总计 = 47 + 103 + 14 + 432 + 198 = 794（消除了 23 条重复计数）` | 静态确证（完整集合划分） |
| `C02` | 2 | **高（期望成本偏差 +21.5%）** | `ONCE_HUMAN_DEEP_AUDIT_PART3.md` 与 `audit_probability_models.md`：按每箱 2.12 天限时期望值估算 45 天门槛需 45 / 2.12 ≈ 21.23 箱，未计入 2% 直接出永久提前终止过程 | `限时 EV = 2.12 天（条件期望 2.1633）；含永久等价 EV = 3.02 天-等价；精确 E[N] = 17.4749 箱（349.50 星源），34.95% 直接出永久` | 静态确证（解析 DP + PMF + 200k MC） |
| `C03` | 3 | **中高（历史线上生效主张存在过度解读风险）** | `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-01）与 `audit_version_diff.md`：将星铸池 29 `(29,15)` 变更表述为“追溯压低 / 35.85x 下降”，未充分界定基础包是否曾在线上生效以及与官方公示 67.47x 差值的边界 | `Base 对比 Patch = 35.85x（3.7200% -> 0.1038%）；官方 7.00% 对比 Patch = 67.47x（20 抽保底综合有效概率 6.9518% -> 67.00x）；Base 线上激活无法证明` | 静态归档差异确证（35.85x 与 67.47x）；Base 线上激活无法验证 |
| `C04` | 4 | **中高（0 权重异色词条误读与多选无放回效应）** | `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-04）与 `audit_probability_models.md`：将 34:1–69:1 原始权重比直接当作最终获取概率，且将 4 号池 11 个 `weight=0` 词条脱离上下文表述为“0.000% 权重” | `3 号池：k=1 69.00x -> k=2 55.88x -> k=3 41.48x；4 号池 11 个 weight=0 词条中有 9 个位于独立的 deviation_skin_config_data 表` | 池权重与异色表确证；服务端多槽位 / 互斥算法无法验证 |
| `C05` | 5 | **高（`impPrivacy` 归类错误与同意违规过度断言）** | `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-02）与 `audit_player_data_flow.md`：将 `impPrivacy.get_privacy_status()` 在 PC 端提前返回当作“PC 端无广告/遥测同意闸门”的证据，并将 `limit_ad_tracking=False` 直接定性为合规漏洞 | `impPrivacy = iOS 系统权限（已更正）；impCMP 为 iOS 门控；PC EULA = NtUniSdkProtocol；AF _white_channels = 4 个渠道 + limit_ad_tracking=False（法律违规无法静态证明）` | Python 调用链确证；法律意义上的同意违规及线上渠道/原生层行为无法验证 |
| `C06` | 6 | **严重（19 个礼包中有 15 个归类错误 / 引用错误数据表）** | `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-05）与 `audit_probability_models.md`：声称 19/130 个礼包的标价高于组件单买总价 +12.5% 至 +34.2% | `真实 CAT1 虚高 = 4 个 SKU / 3 个唯一礼包（最高 +11.92%）；7 个 SKU 为误报；8 个 SKU 为 CAT2（含不可单买组件）` | 静态确证（130 个礼包 × 全组件交叉核验） |
| `C07` | 7 | **严重（跨材料不可比口径与多配方字典覆写错误）** | `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-07）与 `audit_economy_map.md`：报告 747 件物品分解返还率均值 12.18%、中位数 7.69%，且 746/747 低于 50% | `完全相同材料集合（n=61）：中位数 32.00%、均值 29.68%（单体 n=23：中位数 25.00%）；1,633 件异质材料 + 494 件混合材料物品不可按件数百分比直接比较` | 静态确证（2,223 件物品完整拆分） |
| `C08` | 8 | **严重（将可退还押金与永久抽成直接相加）** | `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-06）与 `audit_economy_map.md`：称交易市场（Market Center）与求购（WTB）中卖家损失 1% 预付上架费 + 12% 成交税 = 13% 电池（及 1% + 8% = 9% 星源） | `成功售出净扣除 = 12% 电池 / 8% 星源（1% 押金退还）；手动撤单 = 1% 罚没；重新上架 = 0% 额外费用；单价 1–8 EL 堆叠场景有效扣除 12.5%–100%` | 静态确证（字节码 + 官方游戏内规则 + 邮件模板） |
| `C09` | 9 | **中高（剧本 1001 定义不全与服务端独占表边界缺失）** | `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-03）与 `audit_season_progression.md`：仅将 `season_list=[1001]` 称作“新手剧本”，未说明 Type 1/2/3 定义，也未注明 `battle_pass_exp_control_data` 在客户端为 0 次调用 | `1001 = 天空之触（Evolution's Call，不限于新手）；rule_info 1=制作 / 2=战斗 / 3=其他；battle_pass_exp_control_data 客户端调用数为 0（服务端映射无法验证）` | 表值与剧本 1001 确证；Type 1/2/3 服务端映射无法验证 |
| `C10` | 10 | **中等（扫描覆盖范围透明度不足）** | `ONCE_HUMAN_DEEP_AUDIT_PART3.md`：“扫描了全部 11,832 个 `.pyc` 模块”的表述未说明这仅占原始 `script.npk` 归档 100,972 个 `.pyc` 文件的 11.72%，也未列明较第二阶段新增的 1,903 个文件来源 | `P2 = 9,929（9.83%）+ P3 新增 = 1,903（0 重叠）= 11,832（11.72%）/ 100,972 归档 .pyc；未解包 = 89,140` | 静态确证（原始 NXFN 目录计数） |

---
## 1. (`C01`) 794 条掉落规则中 `448 + 47 + 124 + 198 = 817` 重叠计数错误与相互独立、完全穷尽（MECE）分类
- **原报告错误表述：** `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-10 / Test 2）：针对 794 条规则同时给出了 448 条一次性、47 条已过期、124 条未关联与 198 条活跃且已关联的循环规则；但四者总和为 817，且未注明它们是互不排斥的边际计数。
- **源表 / 函数：** `game_common/data/gift_player_drop_rule_data.pyc`（1,102 条记录；794 条受限规则），`client_data/gift_drop_normal_data_client.pyc`（`rule_lst`），`client_data/gift_drop_rare_data_client.pyc`（`rule_lst`），`p3_tests_1_to_5.py`（第 170–209 行）
- **证据等级：** 静态确证（完整集合划分）

### 1.1 `448 + 47 + 124 + 198 = 817` 溢出项（23 条记录）的容斥证明
在第三阶段脚本（`p3_tests_1_to_5.py` 第 170–209 行）中，`expired`（$|E|=47$）、`unlinked`（$|U|=124$）与 `one_time`（$|O|=448$，定义为 `(cycle_length >= 365 and cycle_num <= 2) or (cycle_type == 1 and cycle_length >= 999)`）三个标记是在**全部 794 条规则上按重叠边际数量统计**的；仅 `recurring_active_linked`（`198`）位于交集之外。

| 单元格（`expired`, `unlinked`, `one_time`） | 说明 | 规则数量 | 在第三阶段总和中计入次数 |
|---|---|---:|---:|
| `(0, 0, 0)` | 活跃 + 已关联 + 循环 | **198** | 1 次（`198`） |
| `(0, 0, 1)` | 活跃 + 已关联 + 一次性 | **432** | 1 次（`448`） |
| `(0, 1, 0)` | 活跃 + 未关联 + 循环 | **103** | 1 次（`124`） |
| `(0, 1, 1)` | 活跃 + 未关联 + 一次性 | **14** | **2 次**（`124` 与 `448`） |
| `(1, 0, 0)` | 已过期 + 已关联 + 循环 | **40** | 1 次（`47`） |
| `(1, 0, 1)` | 已过期 + 已关联 + 一次性 | **0** | — |
| `(1, 1, 0)` | 已过期 + 未关联 + 循环 | **5** | **2 次**（`47` 与 `124`） |
| `(1, 1, 1)` | 已过期 + 未关联 + 一次性 | **2** | **3 次**（`47`、`124` 与 `448`） |
| **总计** | **全部受限掉落规则** | **794** | **`817`（`+23` 溢出 = `19×1 + 2×2`）** |

容斥原理验证：已知 $|E \cap U| = 7$，$|E \cap O| = 2$，$|U \cap O| = 16$，$|E \cap U \cap O| = 2$，则：

$$|E \cup U \cup O| = 47 + 124 + 448 - (7 + 2 + 16) + 2 = 596, \qquad 596 + 198 = 794$$

### 1.2 新的相互独立、完全穷尽（MECE）5 分类表（总计 = `794`）
| MECE 类别 | 规则数量 | 占比 (%) | 细分明细 |
|---|---:|---:|---|
| **1. 已过期（`expired = 1`）** | **47** | 5.92% | `40` 条已关联循环，`5` 条未关联循环，`2` 条未关联一次性 |
| **2. 活跃且未关联的循环规则（`0, 1, 0`）** | **103** | 12.97% | 在客户端 `gift_drop_*` 表中无对应项（服务端逻辑 / 历史遗留） |
| **3. 活跃且未关联的一次性规则（`0, 1, 1`）** | **14** | 1.76% | 一次性规则，未关联客户端掉落表 |
| **4. 活跃且已关联的一次性规则（`0, 0, 1`）** | **432** | 54.41% | 任务/解锁限制（非循环刷取上限） |
| **5. 活跃且已关联的循环规则（`0, 0, 0`）** | **198** | 24.94% | 真实循环刷取上限（**189** 条实际可达，**9** 条不可达） |
| **总计（0 重叠）** | **794** | **100.00%** | 全部 `1,102` 条规则中其余 `308` 条为无上限规则（`cycle_num = 999999`） |

---
## 2. (`C02`) `SkinTimeBox (37520001)` 期望值（EV）计算的马尔可夫链 / 动态规划（DP）修正
- **原报告错误表述：** `ONCE_HUMAN_DEEP_AUDIT_PART3.md` 与 `audit_probability_models.md`：直接按每箱 2.12 天限时体验期望值推导达到 45 天门槛需要 `45 / 2.12 ≈ 21.23` 箱，未计入 2% 直接抽中永久奖励会提前终止抽箱过程。
- **源表 / 函数：** `game_common/data/skin_time_box_info_data.pyc[37520001]`，`game_common/data/store_data.pyc[110200001]`
- **原始记录：** `skin_time_box_info_data[37520001]`：`max_days = 45`，`max_buy = 10`，`probability_info = [['Permanent', '2%'], ['7 days', '10%'], ['3 days', '27%'], ['1 day', '61%']]`。`store_data[110200001]`：`coin_num = 20`，`coin_type = 1004`（每箱 `20` 星源 / Crystgin）。
- **证据等级：** 静态确证（解析 DP + PMF + 200k MC）

### 2.1 限时奖励 EV 对比含 45 天永久等价总 EV 及精确马尔可夫链解
1. **仅限限时（体验）天数奖励的期望值：**
   - 每箱无条件限时天数 EV（计入 `2%` 永久结果贡献 `0` 天）：
     $$E[D_{\text{temp}}] = 0.10 \times 7 + 0.27 \times 3 + 0.61 \times 1 = 0.70 + 0.81 + 0.61 = 2.1200 \text{ 天/箱}$$
   - 在未直接抽中永久（即掉落限时奖励）条件下的条件天数 EV：$2.1200 / 0.98 = \mathbf{2.1633}$ **天/箱**。
2. **计入 45 天永久兑换等价后的总天数等价 EV：**
   - 按永久时装机制转换阈值 $45$ 天等价计算：
     $$E[D_{\text{total}}] = 0.02 \times 45 + 2.1200 = 0.9000 + 2.1200 = 3.0200 \text{ 天-等价/箱}$$
3. **精确吸收马尔可夫链 / 动态规划（$d \in \{0, 1, \dots, 44\}$）：**
   $$E[N_d] = 1 + 0.61 E[N_{\min(45, d+1)}] + 0.27 E[N_{\min(45, d+3)}] + 0.10 E[N_{\min(45, d+7)}], \qquad E[N_{45}] = 0$$

| 指标 | 第三阶段朴素估算 | 修正后精确 DP / PMF | 独立 200k 蒙特卡洛（MC） |
|---|---:|---:|---:|
| 限时奖励 EV（无条件 / 条件） | `2.12` 天 | **`2.1200`** / **`2.1633`** 天 | — |
| 含永久天数等价 EV（`perm = 45 天`） | 未计算 | **`3.0200`** 天-等价/箱 | — |
| **获取永久时装期望箱数（$E[N_0]$）** | `21.23` 箱 *（偏高 +21.5%）* | **`17.4749` 箱** | **`17.4760` 箱** |
| 期望星源（Crystgin）成本（`20` 星源/箱） | `424.53` 星源 | **`349.50` 星源** | `349.52` 星源 |
| 通过 `2%` 直接抽出永久结束的概率 | 未计算 | **`34.9499%`** | **`34.883%`** |
| 通过累计满 `45` 天结束的概率 | — | **`65.0501%`** | `65.117%` |
| 单箱等效永久获取率（$1 / E[N_0]$） | — | **`5.7225%`** / 箱 | — |
| 中位数 / P90 / 最坏情况 | — | **`19`** / **`25`** / **`45`** 箱 | — |
| 仅当全程从未触发 `2%` 时（条件 DP + 溢出） | `21.23` 箱 | **`21.4364` 箱**（`+0.8922` 天溢出） | — |

---
## 3. (`C03`) 星铸池 29（Lightforge Pool 29）：`35.85x`（Base 对比 Patch）与 `67.47x`（官方公示对比 Patch）的边界区分及线上历史声明
- **原报告错误表述：** `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-01）与 `audit_version_diff.md`：将星铸池 29 `(29,15)` 的改动表述为“被追溯压低 / 35.85x 下调”，未充分强调基础归档记录是否曾在线上玩家环境实际生效的不确定性，也未将其与官方公示概率的 67.47x 差距明确切割。
- **源表 / 函数：** `script.npk :: game_common/data/lottery_new_pool_data.pyc[(29,15)]`，`Documents/script.npk (2464723) :: lottery_new_pool_data.pyc[(29,15)] & lucky_draw_weight.pyc[330003]`，`game_common/data/lottery_new_activity_data.pyc[29] & translate_data_en`
- **原始记录：** `script.npk` `(29,15)`：`weight=372`，`weight_rule=0`，卡池总权重 `10,000`。`Documents/script.npk (2464723)` `(29,15)`：`weight_rule=330003`，`weight_list[0]=-362` -> `10 / 9,638`。游戏内本地化文本（`translate_data_en`）：*"1) Lightforge Gems: 7.00% ... Guaranteed 1 Lightforge Gem within 20 openings."*
- **证据等级：** 静态归档差异确证（35.85x 与 67.47x）；Base 线上激活无法验证

| 比较维度 | 分子（参考概率） | 分母（Patch `2464723` 第 1 抽） | 倍率 | 静态证据范围 |
|---|---:|---:|---:|---|
| **A. Base `script.npk` 对比 Patch `2464723`** | `3.7200%`（`372/10,000`） | `0.1038%`（`10/9,638`） | **`35.85x`** | 两个本地归档间的差异确凿；但 **Base 状态是否曾在线上激活无法证明** |
| **B1. Patch `330003` 20 抽保底综合有效概率对比第 1 抽** | `6.9518%`（$1 / 14.3848$） | `0.1038%`（`10/9,638`） | **`67.0x`** | 规则 `330003` 内部的动态前置压低（第 1 抽对比 20 抽均值）确凿 |
| **B2. 官方游戏内公示（`7.00%`）对比第 1 抽** | `7.0000%`（官方文本） | `0.1038%`（`10/9,638`） | **`67.47x`** | 向玩家展示的综合均值（`7.00%`）与第 1 抽真实概率之间的差距确凿 |

> [!CAUTION]
> **线上历史声明（明确界定）：** 主归档 `script.npk` 中的 `(29, 15) weight_rule = 0` 记录过去是否曾在正式线上服务器向玩家实际生效，**无法通过本地文件证明**。完全存在以下可能：星铸池 29 在正式上线前先以默认/占位草稿（`weight_rule = 0`）写入主归档，随后在上线前通过 `Documents/script.npk`（`2464723`）绑定至 `330003` 动态权重规则。

---
## 4. (`C04`) 异常物词条（Deviation Trait）34–69:1 权重倾斜的多重无放回抽取、条件词条池与独立异色（Shiny）词条池重新评估
- **原报告错误表述：** `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-04）与 `audit_probability_models.md`：将 34:1–69:1 原始权重比直接当作最终获取概率呈现，并将 4 号池中的 11 个 `weight=0` 词条脱离上下文表述为“0.000% 权重”。
- **源表 / 函数：** `game_common/data/deviation_quality_drop_data.pyc`，`game_common/data/deviation_quality_data.pyc`，`game_common/data/deviation_skin_config_data.pyc`，`game_common/data/deviation_quality_with_skin_data.pyc`，`game_common/deviation/fusion/FusionResult.pyc::get_fusion_skill_group_weight`
- **证据等级：** 词条池权重与异色表确证；服务端多槽位 / 互斥算法无法验证

### 4.1 独立异色词条池、条件分类池与无放回多重抽取
1. **4 号池 `weight = 0` 异色词条定义在独立数据表中：** 4 号池中权重显示为 `0` 的 `11` 个专属异色（Shiny）词条中，有 **`9` 个**（`400071, 400092, 400098, 400099, 400100, 400101, 400103, 400106, 400112`）直接作为皮肤/变体绑定词条收录于 **`game_common/data/deviation_skin_config_data.pyc`**。也就是说，它们并非“不可获取”，而是为了避免从常规随机词条池掉落才将权重设为 `0`，改由独立的变体/皮肤机制发放。
2. **条件分类池：** 1 号池（采集）、2 号池（制造）、3 号池（战斗）、4 号池（通用/成长）以及 11 号池（家具/外观）分别对应不同的异常物（Deviation）类别/槽位。
3. **无放回多重抽取（$k = 1, 2, 3$）对权重偏斜的收敛效应：** 若在同一池中进行无放回（without replacement）$k$ 次抽取，高权重负面词条在首次抽中后移出卡池，会相对抬高剩余抽取中稀有正面词条的中选概率：

| 词条池 | 单次抽取（$k=1$）倍率（权重） | $k=2$ 无放回（精确解析） | $k=3$ 无放回（100k MC） |
|---|---:|---|---|
| **Pool 1（采集）** | **42.0x**（`14.433%` vs `0.3436%`） | **38.71x**（`28.0699%` vs `0.7251%`） | **35.73x**（`40.874%` vs `1.144%`） |
| **Pool 2（制造）** | **38.0x**（`14.5594%` vs `0.3831%`） | **35.03x**（`28.5823%` vs `0.816%`） | **33.18x**（`41.912%` vs `1.263%`） |
| **Pool 3（战斗）** | **69.0x**（`30.3965%` vs `0.4405%`） | **55.88x**（`55.9493%` vs `1.0013%`） | **41.48x**（`74.002%` vs `1.784%`） |
| **Pool 4（通用）** | **34.0x**（`9.4444%` vs `0.2778%`） | **32.35x**（`18.8356%` vs `0.5822%`） | **30.66x**（`27.96%` vs `0.912%`） |

- **服务端边界：** 实际异常物掉落时开启多少个词条槽位（$k$）、同组互斥规则如何执行，以及融合继承逻辑（`FusionResult.pyc::get_fusion_skill_group_weight`）均运行于服务端。因此，`34–69:1` 并非“最终玩家获取概率比”，而是**单次抽取的基础卡池权重比**。

---
## 5. (`C05`) AppsFlyer `limit_ad_tracking=False` 与 PC 端隐私 / EULA / CMP / 渠道白名单调用链重新评估
- **原报告错误表述：** `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-02）与 `audit_player_data_flow.md`：将 `impPrivacy.get_privacy_status()` 在 PC 端提前返回当作“PC 端不存在广告/遥测同意闸门”的证明，并将 `limit_ad_tracking=False` 直接框定为同意合规漏洞。
- **源表 / 函数：** `unisdk_helper/unisdk_const.pyc::PrivacyName`，`unisdk_helper/gamereleated_members/impPrivacy.pyc::get_privacy_status`，`unisdk_helper/gamereleated_members/impCMP.pyc::_on_cmp_inited & open_cmp_consent_toolview`，`unisdk_helper/gamereleated_members/impUserProtocal.pyc::onProtocolFinish`，`patch/patch_utils/unisdk_helper.pyc::UnisdkHelper._init_protocol`，`unisdk_helper/platform_manager/AppsflyerReporter.pyc::__init__ & _need_report & _send_request`，`unisdk_helper/CommonSDKManager.pyc::_get_local_app_channel & check_support_silent_user_protocol`
- **证据等级：** Python 调用链确证；法律意义上的同意违规及线上渠道/原生层行为无法验证

### 5.1 PC 端隐私、EULA、UniSDK CMP 与渠道白名单链路完整拆分
1. **更正 `impPrivacy.pyc` 归类错误：** `unisdk_helper/unisdk_const.pyc::PrivacyName` 定义的常量为 `notification`、`location`、`contact`、`calendar`、`reminder`。可见 `impPrivacy.get_privacy_status()` 查询的并非广告追踪或 GDPR 同意状态，而是 **iOS 操作系统硬件/系统权限**，因此在 Windows PC 上提前返回属正常行为。此前将其表述为“PC 广告同意闸门缺失”属于误判。
2. **PC 端实际存在的 EULA / 协议 / CMP 组件：**
   - **区域协议 / EULA：** `patch/patch_utils/unisdk_helper.pyc::UnisdkHelper._init_protocol()` 通过 `PatchRegionQueryService.get_country()` 按地区设置 `NT_COMPACT_URL`（TW/JP/Global）；原生模块 **`NtUniSdkProtocol.dll`（`v1.2.6.0`）** 负责协议弹窗流程并触发 `impUserProtocal.pyc::onProtocolFinish` 回调（相关函数包括 `impDoubleList.pyc::show_privacy_protocol`、`PlatformUtil.need_hide_netease_protocol`、`CommonSDKManager.check_support_silent_user_protocol`）。
   - **CMP（欧盟 GDPR 同意管理平台）：** `unisdk_helper/gamereleated_members/impCMP.pyc` 包含完整的欧盟/EEA 语言集（`_CMP_LANGUAGE_CODE`）及 `open_cmp_consent_toolview`（`ngconsentmanager`）调用；**但是** `impCMP._on_cmp_inited()` 在 `game3d.get_platform() != game3d.PLATFORM_IOS` 时提前返回（自动 `NT_CMP_NOT_IN_EEA` / IDFA 流程仅在 iOS 运行）。
   - **AppsFlyer 渠道白名单与调用链：** `ProjectPlatformModeBase.__init__` → `AppsFlyerReporter.__init__`（`_white_channels = {AppChannel.GLOBLA_STEAM, AppChannel.A50_TW, AppChannel.A50, AppChannel.STEAM_CHINA}`，`_appsflyer_id = "oncehumanpc"`）→ `h73_pc_mode.track_custom_event` → `_need_report()`（调用 `CommonSDKManager._get_local_app_channel()`，读取 `<doc_dir>/app_channel` 文件）→ `_send_request()`（写入 `limit_ad_tracking = False`）。
3. **可证明与不可证明的边界：**
   - **静态确证：** `AppsFlyerReporter._send_request()` 向 S2S 请求体硬编码写入 `limit_ad_tracking = False`；`_need_report()` 在 Python 层未检查任何 CMP/退出追踪标志；`impCMP._on_cmp_inited()` 在 PC 端提前返回。
   - **无法静态证明（不能直接认定为法律违规）：** 仅凭 `limit_ad_tracking = False` 本身不足以证明存在同意违规。启动阶段的 EULA/协议确认（`NtUniSdkProtocol.dll`）究竟强制发生在 AppsFlyer 上报之前还是之后、玩家实际同意了何种条款文本、线上 `<doc_dir>/app_channel` 取值，以及原生 `NtUniSdkAdsEventReporter.dll` 内部是否另有过滤逻辑，均无法通过离线静态分析验证。

---
## 6. (`C06`) 商城礼包参考标价的组件可单买性核验（19 -> 真实 4 个 SKU / 3 个唯一礼包）
- **原报告错误表述：** `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-05）与 `audit_probability_models.md`：声称 19/130 个礼包的标价高于组件单买总价 +12.5% 至 +34.2%（例如 *Ebon Threnody* 5,340 对比 3,980；*Starry Cuties* 2,340 对比 2,080）。
- **源表 / 函数：** `game_common/data/store_data.pyc`（`is_combine=1` 及 `is_combine=0` 单买记录），`game_common/data/store_single_item_price_data.pyc`（已拥有物品礼包抵扣表），`client_data/gift_input_data_client.pyc`（`common_items`、`rare_items`、`tokens`）
- **证据等级：** 静态确证（130 个礼包 × 全组件交叉核验）

### 6.1 `130` 个礼包的真实组件可单买性拆分（`store_data.pyc` 中 `is_combine=0, is_not_can_buy=0`）
| 分类 | 全部 `130` 个礼包 | 原报告 `19` 个 SKU | 标价高于真实单买总价（`orig > real_sa`） | 说明 |
|---|---:|---:|---:|---|
| **CAT1：全部组件均可单买** | **88** | **11** | **4 个 SKU（3 个唯一礼包）** | 其中 7 个 SKU 为误报（`orig == real_sa`，例如 *Starry Cuties* `3×780 = 2,340`） |
| **CAT2：部分可单买（含礼包独占组件）** | **33** | **8** | **对比无效** | 如 *Collection: Ebon Threnody*（`6/11` 可单买）、*Doomsday Lifestyle*（`4/7`）、*Block World*（`4/14`） |
| **CAT3：全部不可单买（纯礼包独占）** | **9** | **0** | **对比无效** | 无单品商城售价 |

### 6.2 真实标价虚高的 4 个 CAT1 SKU（`3` 个唯一礼包 — 附赠代币/赠品 = `0`）
| `goods_id` | `item_no` | 礼包名称 | 礼包标价 | 折后价 | 真实单买 `store_data` 总价 | 溢价幅度 (%) | `store_single_item_price` 总和 |
|---:|---:|---|---:|---:|---:|---:|---:|
| `180100013` | `37570320` | Combo Crate: Chained Eclipse | `3,380` | `2,400` | **`3,020`**（`1280+580×3`） | **`+11.92%`** | `2,620` |
| `180100019` | `37570363` | Combo Crate: Stellar Rush | `4,800` | `3,560` | **`4,560`**（`3280+1280`） | **`+5.26%`** | `4,560` |
| `170100010` | `37570143` | Cute Crew Securement Set | `1,580` | `1,180` | **`1,560`**（`780×2`） | **`+1.28%`** | `1,560` |
| `999900389` | `37570143` | Cute Crew Securement Set（无折扣） | `1,580` | **`1,580`** | **`1,560`**（`780×2`） | **`+1.28%`** | `1,560` |

> [!TIP]
> **副产品新发现（已拥有物品抵扣折损 / Owned-Item Credit Haircut）：** 第三阶段之所以产生 7 个误报，源于 `store_single_item_price_data["price"]` 的数值比 `store_data` 真实单品售价低 `10%–15%`（例如单买标价 `780` 星源的物品，若玩家已拥有，购买礼包时仅从礼包价中抵扣 `693` 星源 = **`-11.15%` 抵扣折损**）。

---
## 7. (`C07`) 747 件物品分解（Salvage）返还率的材料类型与多配方冲突修正（7.69% -> 32.00%）
- **原报告错误表述：** `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-07）与 `audit_economy_map.md`：报告 747 件物品分解返还率均值为 12.18%、中位数为 7.69%，且 746/747 低于 50%。
- **源表 / 函数：** `game_common/data/forge_data.pyc`（17,951 条配方；4,771 件多配方物品），`game_common/data/item_forge_dis_data.pyc`（9,647 条分解记录）
- **证据等级：** 静态确证（2,223 件物品完整拆分）

### 7.1 `2,223` 件共有物品的材料类型拆分（为何 `7.69%` 无效？）
1. `forge_data.pyc` 中有 **`4,771`** 件物品存在多条制作配方（不同等级/批量），第三阶段脚本直接用字典覆盖键导致高阶制作消耗与基础分解产出发生错配。
2. 将不同种类的材料直接按原始件数求比值在方法学上并不成立。`2,223` 件物品的真实分类如下：

| 分解分类 | 物品数量 | 占比 (%) | 单位件数百分比是否有效？ | 测算返还率 |
|---|---:|---:|---|---|
| **EXACT_SAME_MATERIAL_SET**（材料 ID 完全一致） | **61** | 2.74% | **有效（同口径可比）** | **中位数 `32.00%`**，均值 **`29.68%`**（`4.0%`–`39.0%`）*（单件配方 `n=23`：中位数 `25.00%`；批量配方 `n=38`：中位数 `34.22%`）* |
| **SUBSET_SOME_INPUTS_100PCT_LOST**（部分返还，其余原料 0% 返还） | **35** | 1.57% | 部分有效（损失原料须另行估值） | 仅看共有原料比例不足以衡量 |
| **MIXED_SHARED_PLUS_NEW_OUTPUTS**（共有材料 + 新增异质产出） | **494** | 22.22% | **无效**（不能忽略新增分解产出） | 需统一折算为货币/永恒之沙（Astral Sand）估值 |
| **DISJOINT_MATERIALS_TRANSFORMED**（完全转换为其他材料） | **1,633** | 73.46% | **无效**（材料形态转换） | 需统一折算为货币/永恒之沙（Astral Sand）估值 |
| **总计** | **2,223** | **100.00%** | — | 原 `747` 件物品 `7.69%` 中位数判定失效 |

---
## 8. (`C08`) 交易市场（Market Center）与求购（WTB）手续费修正（非 13%/9% -> 成交净扣 12%/8% + 可退 1% 押金 + 单件 1 EL 下限陷阱）
- **原报告错误表述：** `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-06）与 `audit_economy_map.md`：称在交易市场与求购中卖家会损失 1% 预付上架费 + 12% 成交税 = 总计 13% 电池（Energy Link）（以及 1% + 8% = 9% 星源）。
- **源表 / 函数：** `game_common/helper/MarketplaceHelper.pyc::calc_deposit & calculate_profit`，`game_common/helper/MarketplaceWTBHelper.pyc::calculate_profit & calc_token_off_deducted`，`game_common/data/marketplace_param_data.pyc & marketplace_wtb_param_data.pyc`，`game_common/data/mail_template_data.pyc[100209] & translate_data_en`（Online Trading 规则 1–10）
- **原始记录：** `MarketplaceHelper.calc_deposit`（`100/10000`，`marketcenter_put_on_storage_fee_type=2004`），`MarketplaceHelper.calculate_profit`（`1200/10000` 电池，`800/10000` 星源，`min=1` EL/件），`MarketplaceWTBHelper.calc_token_off_deducted`，`mail_template_data[100209]`，Online Trading 规则 5、7、8、9。
- **证据等级：** 静态确证（字节码 + 官方游戏内规则 + 邮件模板）

### 8.1 各项费用明细独立核算
| 流程环节 | 计算基准与公式 | 计价货币 | 成功售出时 | 48h/72h 到期下架时 | 手动撤单时 | 重新上架时 |
|---|---|---|---|---|---|---|
| **交易市场上架押金**（`calc_deposit`） | `clamp(int(item_num * unit_price * 100 / 10000), min, max)`（`1%`） | 电池（`2004`） | **退还（净 `0%`）** | **退还（净 `0%`）** | **没收（损失 `1%`）** | **额外 `0%`**（沿用原押金） |
| **求购订单押金 / 撤单费**（`calc_token_off_deducted`） | 预付 `0%`；提前撤单按 `clamp(int(item_num * unit_price * 100 / 10000), min, max)` 扣除 | 订单货币 | **`0%` 额外费用** | **`0%` 额外费用** | **扣除 `1%` 违约金** | 新建求购（预付 `0%`） |
| **成交后交易税**（`calculate_profit`） | `sum_{i=1}^{num} clamp(int(unit_price * rate), min, max)` | 电池（`12%`，`min=1`） / 星源（`8%`，`min=0`） | **`12.0%` 电池 / `8.0%` 星源** *（卖家实收 `88%` / `92%`）* | 无 | 无 | 无 |

### 8.2 新发现：单件 `min = 1` EL 保底扣费对低价堆叠物品的影响
`calculate_profit` 并非按订单总额一次性计税，而是通过 **`for _ in range(num)` 逐件循环**并执行 `max(int(unit_price * 0.12), 1)`：

| 单价（`unit_price`） | 1,000 件毛成交额 | 单件税费（`max(int(p*0.12), 1)`） | 总税费 | 卖家实收 | 实际有效税率 (%) |
|---:|---:|---:|---:|---:|---:|
| `1 EL` | `1,000 EL` | `1 EL` | `1,000 EL` | **`0 EL`** | **`100.00%`** |
| `2 EL` | `2,000 EL` | `1 EL` | `1,000 EL` | `1,000 EL` | **`50.00%`** |
| `5 EL` | `5,000 EL` | `1 EL` | `1,000 EL` | `4,000 EL` | **`20.00%`** |
| `8 EL` | `8,000 EL` | `1 EL` | `1,000 EL` | `7,000 EL` | **`12.50%`** |
| `9 EL` | `9,000 EL` | `1 EL`（`int(1.08)=1`） | `1,000 EL` | `8,000 EL` | `11.11%` |
| `100 EL` | `100,000 EL` | `12 EL` | `12,000 EL` | `88,000 EL` | `12.00%` |

---
## 9. (`C09`) 战令（Battle Pass）经验倍率（`battle_pass_exp_control_data`）：Type 1/2/3 定义、剧本 1001 更正与服务端边界
- **原报告错误表述：** `ONCE_HUMAN_DEEP_AUDIT_PART3.md`（F3-03）与 `audit_season_progression.md`：仅将 `season_list=[1001]` 描述为“新手剧本”；未解释 Type 1/2/3 定义，且未说明 `battle_pass_exp_control_data` 在客户端仅有 0 次调用。
- **源表 / 函数：** `game_common/data/battle_pass_exp_control_data.pyc`（150 行；0 次客户端调用），`game_common/data/battle_pass_exp_data.pyc`（100 行；`BattlePassHelper.get_bp_exp_factor`），`game_common/data/battle_pass_rule_info_data.pyc`（3 个类别），`game_common/battle_pass/BattlePassHelper.pyc::BattlePassConst & get_bp_pri_battle_exp_limit_map`，`game_common/data/season_script_data.pyc`（`script_mark` 1001/1002/1003/1008）
- **证据等级：** 数据表数值与剧本 1001 确证；Type 1/2/3 服务端映射无法验证

### 9.1 剧本代码更正与两张独立战令经验表的区分
1. **剧本 ID 更正（`season_script_data.pyc`）：** `season_list = [1001]` 并非仅指“新手服（Novice）”，而是涵盖整个**天空之触（*Evolution's Call*）剧本家族**（`script_mark = 1001`，同时包含新手与常规难度；`1002 = Prismverse's Clash`，`1003 = The Way of Winter`，`1008 = Isles of Abyss`）。
2. **客户端读取表（`battle_pass_exp_data.pyc`）：** 由 `BattlePassHelper.get_bp_exp_factor(battle_pass_id, lv)` 读取：`1001`（`lv 1..50`：`0.1515 → 0.0335`），`1002`（`lv 1..50`：`1.00 → 0.51`）。
3. **服务端表（`battle_pass_exp_control_data.pyc`，0 次客户端引用）：** 采用 `(lv 1..50, type 1..3)` 结构：
   - `type = 1`：Lv 1–50 `factor = 1.0`（`season 1001`：`2.5x`）
   - `type = 2`：Lv 1–20 `1.0`，Lv 21–50 **`0.5`**（`season 1001`：`1.15x` / `2.3x`）
   - `type = 3`：Lv 1–20 `1.0`，Lv 21–30 **`0.6`**，Lv 31–40 **`0.5`**，Lv 41–50 **`0.4`**（`season 1001`：`3.0x` / `5.0x` / `6.0x` / `7.5x`）
4. **Type 1、Type 2、Type 3 定义与静态边界：**
   - `battle_pass_rule_info_data.pyc` 中以 `rule_group[1] = (1, 2, 3)` 定义了 3 类局内战令经验来源：**`1 = Crafting Exp Conversion`（制作经验转化）**、**`2 = Combat Exp Conversion`（战斗经验转化）**、**`3 = Other Exp Acquisition`（其他经验获取）**。
   - 私人服上限常量（`BattlePassConst`）中还定义了 `v_battle_exp_limited_type = [1, 2]`（`1 = BP_PRI_BATTLE_EXP_LIMIT_TYPE_BATTLE ["kill_unit_drop"]`，`2 = OTHER`，上限 `3000 / 3000`）。
   - **明确静态边界：** 在已解包的 `11,832` 个客户端 `.pyc` 模块中，读取 `battle_pass_exp_control_data` 的函数数量为 **0**。因此，服务端代码是否严格将 `(1, 2, 3)` 映射至 `Crafting / Combat / Other`，以及该系数是作用于日常/周常任务经验还是仅作用于局内行为经验，**无法通过客户端静态分析证明**。

---
## 10. (`C10`) `11,832`（第三阶段）vs `9,929`（第二阶段）vs `100,972`（原始归档总数）`.pyc` 覆盖范围完整核算
- **原报告错误表述：** `ONCE_HUMAN_DEEP_AUDIT_PART3.md`：“已扫描全部 11,832 个 `.pyc` 模块”的表述未披露这仅占原始 `script.npk` 归档总计 100,972 个 `.pyc` 文件的 11.72%，也未说明在第二阶段 9,929 个模块之外具体新增了哪 1,903 个文件。
- **数据来源：** 原始 `script.npk` 与 `Documents/script.npk` 的 `NXFN` 索引表 + 本地 `extracted_pyc` / `extracted_extra` 目录。
- **证据等级：** 静态确证（原始 NXFN 计数）

| 覆盖层级 | `.pyc` 数量 | 占归档并集比例 (%) | 说明 |
|---|---:|---:|---|
| 原始 `script.npk`（基础包 Base） | `100,932`（去重后 `100,931`） | `99.96%` | 归档总条目 `101,808`（存在 `1` 个重复 NXFN 名称） |
| 原始 `Documents/script.npk`（补丁 `2464723`） | `2,342` | `2.32%` | 新增 `40`–`41` 个 `.pyc`（注：本地补丁包于 `2026-12-08 14:17:26` 更新，体积由 `95,946,618 B -> 96,075,654 B`，`sha256: 114083c7ec8b1ed6...`；独立校验脚本如实将该变化报告为 `VERSION MISMATCH`） |
| **原始归档并集（全集）** | **`100,972`** | **`100.00%`** | 本地客户端安装中的全部 `.pyc` 文件 |
| 第二阶段已解包（`extracted_pyc`） | `9,929` | `9.83%` | 核心 `game_common/data`、`client_data`、`entities`、`helper`、`unisdk_helper`、`translate_en` |
| 第三阶段增补解包（`extracted_extra`） | `+1,903` | `+1.88%` | `0` 重叠：`ui (+1,102)`、`patch (+471)`、`dcs_extend (+209)`、`mbs (+67)`、`dcs_core (+54)` |
| **第三阶段已扫描总并集** | **`11,832`** | **`11.72%`** | `entities`（`664/664`）、`helper`（`486/486`）与 `patch`（`481/481`）实现 **100%** 覆盖 |
| **剩余未解包 `.pyc`** | **`89,140`** | **`88.28%`** | `game_common`（`46,108`，主要为地图/场景 `indicator_data`）、`client_data`（`24,948`）、`ui`（`5,281`）、`ui_auto`（`4,770`）、`dcs_extend`（`4,116`）、`editor_platform`（`719`）、`debug`（`563`）、`dcs_engine`（`489`）、`sunshine2`（`440`）、`scapy`（`362`） |
