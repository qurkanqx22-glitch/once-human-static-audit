# 《七日世界》（Once Human）底层机制独立静态审计完整档案

**语言 / Languages:** [English](README.md) | **简体中文** | [Türkçe](README.tr.md) | [原始源记录 (TR)](docs/tr/phase4/04_phase4_stage1_report.md)

[![审计范围](https://img.shields.io/badge/Scope-Phases%201%E2%80%934%20%2B%2010%20Errata-blue)](docs/zh-CN/MASTER_SUMMARY.md)
[![分析方式](https://img.shields.io/badge/Method-100%25%20%E7%A6%BB%E7%BA%BF%E9%9D%99%E6%80%81%E5%88%86%E6%9E%90-brightgreen)](METHODOLOGY.zh-CN.md)
[![冷验证结果](https://img.shields.io/badge/Cold%20Verifier-22%E9%A1%B9%E6%A3%80%E6%9F%A5%20PASS-success)](verify/README.md)
[![版权合规](https://img.shields.io/badge/DMCA%20Hygiene-%E9%9B%B6%E6%B8%B8%E6%88%8F%E5%8E%9F%E5%A7%8B%E4%BA%8C%E8%BF%9B%E5%88%B6%E6%96%87%E4%BB%B6-informational)](LICENSE)


## 快速开始

| 目标 | 打开 |
| :--- | :--- |
| 四阶段汇总（20 项发现 + `C01–C10`） | [简体中文](docs/zh-CN/MASTER_SUMMARY.md) · [English](docs/en/MASTER_SUMMARY.md) · [Türkçe](docs/tr/MASTER_SUMMARY.md) |
| 在本机 Steam 副本复现 17 项验证 | [verify/README.md](verify/README.md) · [verify/verify_all.py](verify/verify_all.py) |
| 2026-12-18 实时版本独立交叉复核 | [VERIFICATION_ADDENDUM_2026-12-18.md](VERIFICATION_ADDENDUM_2026-12-18.md) |
| 方法、证据等级与未声明范围 | [METHODOLOGY.zh-CN.md](METHODOLOGY.zh-CN.md) · [未证实声明](docs/zh-CN/phase3/unverified_claims.md) |
| 全部报告、数据与工具 | [档案目录索引](#档案目录索引) |

---

## 本档案说明

本仓库是对《七日世界》（*Once Human*，Steam AppID `2139460`，发布标签 `1.68.5`，实时补丁包 `Documents/script.npk` SHA-256 `114083c7...`）PC Steam 客户端的**完整、可复现、100% 离线静态审计档案**，涵盖**全部四个研究阶段**以及一份**包含 10 项自我纠偏的独立复核报告**。

**完全公开原则：** 本档案不做选择性截取，也不隐藏不利于任何一方的结果——同时公开**未披露的抽卡/掉率/商业化机制**、**可复现的代码缺陷**、**对玩家有利或证明公平的结论**、**无法离线证实的服务器端假设**，以及**我们自己在第 3 阶段中存在过度推断或计算偏差并主动修正的全部 10 项勘误**。

所有结论均明确标注证据等级（`E1_PROVEN_STATIC`、`E2_MODEL_CONDITIONED`、`E3_HYPOTHESIS_SERVER`），任何人都无需盲信我们的 JSON 数据，可在自己的本地 Steam 客户端上用**不到 5 秒**完成独立冷验证（[verify/verify_all.py](verify/verify_all.py)）。

---

## 一键本地独立验证

无论你是玩家、媒体、监管机构，还是网易 / Starry Studio 工程师，均可直接对本地正版 Steam 安装目录运行以下单条命令复现全部核心结论：

```bash
# 需 Python 3.10+（仅用标准库）及 Node.js v22.15+ / v24+ / v26+
python verify/verify_all.py --game-dir "C:\Program Files (x86)\Steam\steamapps\common\Once Human"
```

- **100% 只读且离线：** 不附加运行中的游戏进程、不读写内存、不触碰反作弊、不修改任何游戏文件，运行结束后自动清理临时解压目录。
- 详细说明见 [verify/README.md](verify/README.md)，最新冷验证输出见 [data/json/cold_verification_results.json](data/json/cold_verification_results.json)（**18 项检查 PASS**）。

---

## 核心已验证发现总览（正反面完整呈现）

> 含完整数学公式、源码函数引用与证据分级的四阶段综合主报告见 **[docs/zh-CN/MASTER_SUMMARY.md](docs/zh-CN/MASTER_SUMMARY.md)**，结构化索引表见 **[data/csv/master_findings_index.csv](data/csv/master_findings_index.csv)**。

### 1. 未披露的抽卡机制、区服差异、商业化陷阱与代码缺陷（`E1_PROVEN_STATIC`）
- **Combo Crate 前期抽奖 `0.000%` 硬锁死（第 1 阶段）：** 在 7 个付费 Combo Crate 奖池（`return_gift_box_pool_data.pyc` + `lucky_draw_weight_group.pyc`）中，基础权重为 `5` 的大奖在前几抽被施加 `weight_change = -5`（`max(5-5, 0) = 0`）：*Stellar Rush*（19 号池，规则 `1600115`）**第 1–20 抽**、11/12/13/15/17/18 号池（规则 `1600111–1600113`）**第 1–3 抽**大奖概率被直接清零（`0.000%`），而游戏内公示文案未提及任何前期锁定。
- **辉光宝箱（Lightforge Loot Crate）首抽概率压制 65–67 倍（第 1 & 3 阶段）：** 在 **30 个奖池**（规则 `320001–320003` 与 `330001–330003`）中，辉光宝石（Lightforge Gem）第 1 抽实际概率降至 **`0.104%–0.107%`**（仅为公示长周期均值 `7.00%` 的 **1/65 至 1/67**），使前 10 次半价抽中奖概率从直观的 `51.60%` 降至 **`24.65%`**。在 29 号池中，热更新补丁追加规则 `330003`（`-362`），令首抽概率较基础 `script.npk` 骤降 **35.85 倍**（`3.720% → 0.1038%`；历史激活边界见 [C03](docs/zh-CN/phase3_corrections/corrections_report.md)）。
- **国服（`cn_pc`）与国际服差异（第 2 阶段）：** `cn_pc` 的 `draw_count = 10`，而 EU/NA/JP/KR/SEA/SA/HMT 均为 **`5`**（**2 倍差距**）；国服兑换商店多出 **10 件独占道具**；折扣充值档位 `h73.yj98.x90` / `h73.yj198.x85` 将人民币价格下调 10%–15%，而美元/欧元价格纹丝不动（导致欧服溢价高达 **`+39.8%`**）。
- **常态化“伪划线折扣”与 7 个原价礼包补齐陷阱（第 2 & 4 阶段）：** `store_data` 中 **`635 / 720`（`88.2%`）** 的折扣商品从未以原价售卖（`372` 件）或折扣长达 `365–499` 天（`263` 件）；战令“限时闪购（Flash Sale）”持续 `372–450.4` 天。在原价状态下，**`7 / 45`** 个独立全可单买（CAT1）礼包（共 `10` 个 SKU）存在**真实补齐陷阱**——拥有部分单品后再买礼包比直接单买剩余道具更贵，最高多付 **`+670` 星源**（*Combo Crate: Chained Eclipse* `180100013`）、**`+300` 星源**（*Limitless Valor Set* `100500023`）及折扣过期后的 **`+174` 星源**（*Starry Cuties* `170100001`）。
- **静默指数掉落衰减与 EOMM 人机机制（第 2 阶段）：** `DropHelper.cal_avatar_limit_drop_prob` 在 **246 条规则**中将掉落概率指数衰减至 **`1e-06`（`0.0001%`）**，另有 **794** 条周期上限规则（MECE 精确拆分见 [C01](docs/zh-CN/phase3_corrections/corrections_report.md)）。匹配参数明确配置了连败保护（`rounds_consecutive_lose_triggered_protection`：`1/2/4` 连败）、超时转人机计时器（`time_trigger_for_robot_matching`：`120s / 180s`）、通过 `check_uds_robot_name()` 禁止真人注册的 **`3,114` 欧服 / `3,105` 国服**假玩家档案，以及 `52` 套 RaidZone AI 人机基地模板。
- **异常物（Deviation）词条 `69:1` 无压缩比例与两个静态代码缺陷（第 4 阶段）：** 1–3 号池中 `q=1` 负面/基础词条占比高达 **`57.73%–60.79%`**，而全部 `q=3` 金色词条总权重仅为 **`2.20%–6.51%`**（3 号池 `69:1`、1 号池 `42:1`、2 号池 `38:1`、4 号池 `34:1`），且因独立 `k=1` 槽位与单 `mutex_group` 锁死，多槽位抽取时**完全不会压缩**。同时定位到两处确凿代码缺陷：
  1. **交易市场堆叠出售 UI 手续费预览错误（`UIOnlineTradeSellNumDetailBase.refresh_total_price`, L985）：** 界面按 `int(Q*p*1200/10000)` 预览（`p=2, Q=1,000` 显示 **`240 EL`**），而实际逐件循环扣除 **`1,000 EL`（`50%`，隐形差额 `+760 EL`）**。
  2. **异常物 `bisect_left` 尾部饥饿缺陷（`DeviationHelper.pyc`, L5004）：** 缩小随机上限后却在*未扣减*的原始前缀和数组上执行二分查找，导致排除靠前分组时尾部组可达概率直接跌至 **`0.00%`**（代码缺陷为 `E1`，线上触发频次取决于服务端表 `E3`）。

### 2. 对开发者有利、对玩家有利及主动纠偏的平衡发现（完整呈现）
- **付费异常物皮肤 100% 非氪金变强（Zero-P2W，`E1`）：** 实时 `deviation_skin_config_data`（238 条）中全部 **`52 / 52`（`100%`）** 商城付费皮肤（`store_skin=True`）均为 **`skill_id = 0`**（纯外观）；全部 `175` 款带词条异色（Shiny）皮肤均 `store_skin = False`（零交集）。
- **84.4% 的 CAT1 礼包按比例公平分摊，活动折扣期零陷阱且偏向玩家（`E1`）：** **`38 / 45`** 个原价 CAT1 礼包陷阱率为 **`0.00%`**（剩余道具平均省 `80.39` 星源）；**`33 / 33`** 个折扣期 CAT1 礼包陷阱率为 **`0.00%`**，更有 **`32`** 个独立折扣礼包出现**有利于玩家的过度抵扣**（*Amethyst Reaper* 最高多抵扣 `+4,300` 星源）。
- **交易市场 2 EL 底价阻止 100% 税率，`p ≥ 9` 整除截断反而低于 12%（`E1`）：** `2 EL` 底价封堵了 `p=1`；高于 `12%` 的惩罚仅存在于 **`7` 个整数单价（`p ∈ {2..8}`）**。当 `p ≥ 9`（且非 `25` 的倍数）时，整数截断使实际税率**低于 `12%`**（`p=16 EL` 时仅 **`6.25%`**，`Q=1,000` 堆叠比名义 `12%` 少扣 `920 EL`）。此外 `1%` 上架押金在成交或 48 小时过期后全额退还（[C08](docs/zh-CN/phase3_corrections/corrections_report.md)）。
- **10 项透明自我纠偏完整留档（[C01–C10](docs/zh-CN/phase3_corrections/corrections_report.md)）：** 包含 `SkinTimeBox` 精确马尔可夫期望（`21.23 → 17.4749` 盒）、CAT1 虚高礼包精确重分类（`19 → 3` 个独立礼包）、`impPrivacy` 属 iOS 系统权限等全部修订，原始报告保留勘误横幅而不篡改历史。

---

## 档案目录索引

| 板块 | 简体中文 (`docs/zh-CN/`) | English (`docs/en/`) | 原始记录 (`docs/tr/`) |
| :--- | :--- | :--- | :--- |
| **四阶段综合主报告** | [MASTER_SUMMARY.md](docs/zh-CN/MASTER_SUMMARY.md) | [MASTER_SUMMARY.md](docs/en/MASTER_SUMMARY.md) | — |
| **方法论、证据分级与安全规范** | [METHODOLOGY.zh-CN.md](METHODOLOGY.zh-CN.md) | [METHODOLOGY.md](METHODOLOGY.md) | — |
| **第 1 阶段 — 宝箱 / 抽卡 / 愿望机** | [01_lootbox_gacha_audit.md](docs/zh-CN/phase1/01_lootbox_gacha_audit.md) | [01_lootbox_gacha_audit.md](docs/en/phase1/01_lootbox_gacha_audit.md) | [TR](docs/tr/phase1/01_lootbox_gacha_audit.md) |
| **第 2 阶段 — 商业化、区服、掉率、人机与遥测** | [02_deep_audit_monetization_bots_telemetry.md](docs/zh-CN/phase2/02_deep_audit_monetization_bots_telemetry.md) | [02_deep_audit_monetization_bots_telemetry.md](docs/en/phase2/02_deep_audit_monetization_bots_telemetry.md) | [TR](docs/tr/phase2/02_deep_audit_monetization_bots_telemetry.md) |
| **第 3 阶段 — 深度主审计（附勘误横幅）** | [03_master_audit.md](docs/zh-CN/phase3/03_master_audit.md) | [03_master_audit.md](docs/en/phase3/03_master_audit.md) | [TR](docs/tr/phase3/03_master_audit.md) |
| ↳ 经济与交易市场图谱 | [economy_map.md](docs/zh-CN/phase3/economy_map.md) | [economy_map.md](docs/en/phase3/economy_map.md) | [TR](docs/tr/phase3/economy_map.md) |
| ↳ 玩家数据流与第三方 SDK 清单 | [player_data_flow.md](docs/zh-CN/phase3/player_data_flow.md) | [player_data_flow.md](docs/en/phase3/player_data_flow.md) | [TR](docs/tr/phase3/player_data_flow.md) |
| ↳ 概率与多资产期望值模型 | [probability_models.md](docs/zh-CN/phase3/probability_models.md) | [probability_models.md](docs/en/phase3/probability_models.md) | [TR](docs/tr/phase3/probability_models.md) |
| ↳ 赛季进度与战令机制 | [season_progression.md](docs/zh-CN/phase3/season_progression.md) | [season_progression.md](docs/en/phase3/season_progression.md) | [TR](docs/tr/phase3/season_progression.md) |
| ↳ 未证实主张与静态分析边界 | [unverified_claims.md](docs/zh-CN/phase3/unverified_claims.md) | [unverified_claims.md](docs/en/phase3/unverified_claims.md) | [TR](docs/tr/phase3/unverified_claims.md) |
| ↳ 基础包与补丁包版本差异 | [version_diff.md](docs/zh-CN/phase3/version_diff.md) | [version_diff.md](docs/en/phase3/version_diff.md) | [TR](docs/tr/phase3/version_diff.md) |
| **第 3 阶段勘误 — 10 项自我纠偏报告** | [corrections_report.md](docs/zh-CN/phase3_corrections/corrections_report.md) | [corrections_report.md](docs/en/phase3_corrections/corrections_report.md) | [TR](docs/tr/phase3_corrections/corrections_report.md) |
| ↳ 下一阶段研究路线图 | [research_roadmap.md](docs/zh-CN/phase3_corrections/research_roadmap.md) | [research_roadmap.md](docs/en/phase3_corrections/research_roadmap.md) | [TR](docs/tr/phase3_corrections/research_roadmap.md) |
| **第 4 阶段（第一部分）— 综合报告** | [04_phase4_stage1_report.md](docs/zh-CN/phase4/04_phase4_stage1_report.md) | [04_phase4_stage1_report.md](docs/en/phase4/04_phase4_stage1_report.md) | [TR](docs/tr/phase4/04_phase4_stage1_report.md) |
| ↳ 研究 1：交易市场 1 EL 最低税与 UI 缺陷 | [study1_market_wtb_min_fee.md](docs/zh-CN/phase4/study1_market_wtb_min_fee.md) | [study1_market_wtb_min_fee.md](docs/en/phase4/study1_market_wtb_min_fee.md) | [TR](docs/tr/phase4/study1_market_wtb_min_fee.md) |
| ↳ 研究 2：478 条单品抵扣与礼包定价审计 | [study2_bundle_deduction_pricing.md](docs/zh-CN/phase4/study2_bundle_deduction_pricing.md) | [study2_bundle_deduction_pricing.md](docs/en/phase4/study2_bundle_deduction_pricing.md) | [TR](docs/tr/phase4/study2_bundle_deduction_pricing.md) |
| ↳ 研究 3：异常物词条权重、异色池与 L5004 缺陷 | [study3_deviation_traits_shiny.md](docs/zh-CN/phase4/study3_deviation_traits_shiny.md) | [study3_deviation_traits_shiny.md](docs/en/phase4/study3_deviation_traits_shiny.md) | [TR](docs/tr/phase4/study3_deviation_traits_shiny.md) |
| ↳ 研究 4：实时补丁差异（`114083c7`）与全量复核 | [study4_live_patch_delta_and_reverify.md](docs/zh-CN/phase4/study4_live_patch_delta_and_reverify.md) | [study4_live_patch_delta_and_reverify.md](docs/en/phase4/study4_live_patch_delta_and_reverify.md) | [TR](docs/tr/phase4/study4_live_patch_delta_and_reverify.md) |
| **脱敏结构化证据数据** | [CSV 总表](data/csv/master_findings_index.csv) · [JSON 数据](data/json/cold_verification_results.json) | [CSV](data/csv/master_findings_index.csv) · [JSON](data/json/cold_verification_results.json) | — |
| **独立验证与合规检查工具** | [verify/README.md](verify/README.md) · [verify_all.py](verify/verify_all.py) · [check_archive_hygiene.py](verify/check_archive_hygiene.py) | [Verifier Guide](verify/README.md) | — |

---

## 法律、版权（DMCA）与研究者隐私声明

1. **零专有游戏文件分发：** 本仓库**不包含**任何《七日世界》专有 `.npk`、`.pyc`、`.dll`、`.exe` 或完整反汇编转储文件，仅包含独立数学分析、必要结构引用、脱敏 JSON/CSV 统计结果与开源验证脚本。
2. **零个人隐私信息与密钥脱敏：** 所有本地路径、用户名、SteamID、IP 地址及内嵌第三方 API/签名令牌（`[REDACTED_*]`）均已彻底脱敏，并由 [verify/check_archive_hygiene.py](verify/check_archive_hygiene.py) 自动校验通过。
3. **善意消费者透明与缺陷研究：** 本项目旨在围绕本地分发的客户端数据表进行消费者透明度审查、公平性评估及软件缺陷核查，不包含也不支持任何外挂、漏洞利用、内存篡改或反作弊绕过手段。
4. **不含玩家账号或设备数据：** 本档案不包含研究者的游戏内账号名、角色名、SteamID、硬件标识、截图或游玩日志；仅以独立匿名身份发布公开分发的客户端数据表及其统计结果。


