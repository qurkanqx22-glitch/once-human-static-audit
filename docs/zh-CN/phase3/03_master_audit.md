# 七日世界（ONCE HUMAN）— 第 3 阶段深度静态数据、经济、概率与遥测审计总报告（MASTER AUDIT）

> [!WARNING]
> **勘误 / 修订说明（透明度记录）：** 本文档为第 3 阶段研究的原始历史快照。在报告公开发布前进行的独立复核中，共有 **10 项内容进行了勘误或澄清**（例如：`SkinTimeBox` 期望成本由 `21.23 → 17.47` 箱；真实的 CAT1 虚高礼包由 `19 → 3` 个独立礼包 + 第 4 阶段的 `7` 个凑单陷阱；交易行（Market Center）由 `13% → 12%` 交易税 + `1%` 可退还押金；`794` 条规则的 MECE 互斥完备拆解；`impPrivacy` 的 iOS 适用范围；以及 `11,832 / 100,972` 的覆盖率比例）。
> 如需获取最新且最终核定的修正指标，请先参阅 **[第 3 阶段勘误报告](../phase3_corrections/corrections_report.md)** 与 **[第 4 阶段（第一阶段）报告](../phase4/04_phase4_stage1_report.md)**。出于研究透明度要求，本原始报告予以保留归档，未作删除。


> [!NOTE]
> **研究原则与方法论：** 本报告完全基于本地 Steam PC 安装目录（`C:\Program Files (x86)\Steam\steamapps\common\Once Human`）内的静态归档文件、反编译/解析后的 Python 3.11 字节码（`11,832` 个 `.pyc` 模块）、`bindict` 数据表及本地 DLL/PE 元数据，通过 **100% 离线静态分析** 生成。分析过程未触及运行中的游戏进程、内存或反作弊机制。本研究不对开发者作有罪推定，而是严格划清“经静态证据确证的发现”与“依赖服务端执行而无法验证的机制”之间的界限。所有敏感 API 密钥均已脱敏处理。

## 1. 版本、环境与文件完整性清单（§30.1）

| 参数 | 数值 |
|---|---|
| 分析日期 | `2026-12-08 08:02:45` |
| 游戏发布标签（Release Tag） | `"tag version[1.68.5]"` |
| 补丁包（`Documents/versionPackage`） | `2464723` |
| Steam AppID | `2139460` |
| 解析器（Parser）版本 | `oh_lib.py v3.0 (Python 3.11 shuffled opcode + BinDictDecoder + Node v26 ZSTD)` |
| Python 版本 | `3.12.8` |
| 脚本版本 | `p3_build_core_data.py v1.0` |
| `ONCE_HUMAN.exe` SHA-256（122,424,840 字节） | `a8c25789a9c38414ca0c2d21d63211ad9df64c30ec6ae86972c5c30b94d97f58` |
| `script.npk` SHA-256（375,099,404 字节） | `1f56130cc09ae359df794db3281ad53ea15e08a42fa8a824f3e5d92dde2a0aa5` |
| `Documents\script.npk` SHA-256（95,946,618 字节） | `3e14b370bdbe11edb6a479f94e5697bd35093c4ee354f637206fd3b183dd7b94` |

### 子报告目录（§31）
- **总报告：** `ONCE_HUMAN_DEEP_AUDIT_PART3.md`
- **机器可读记录：** `audit_new_vectors_part3.json` · `audit_findings_part3.csv`
- **经济与交易市场全景图（向量 G & H）：** `audit_economy_map.md`
- **玩家数据流、A/B 测试与第三方 SDK 清单（测试 4、向量 M & N）：** `audit_player_data_flow.md`
- **赛季、战令、时区与资产留存分析（向量 J & O）：** `audit_season_progression.md`
- **概率、制造、模组、异常物与多资产期望值（EV）模型（测试 5、向量 I & R）：** `audit_probability_models.md`
- **主归档与补丁包差异分析（向量 P）：** `audit_version_diff.md`
- **无法验证的主张与静态分析边界：** `audit_unverified_claims.md`
- **独立验证脚本：** `verify_all_findings_part3.py`

## 2. 执行摘要：十大最重要新发现及优先级排序（§32）

第 1 阶段与第 2 阶段的既得发现未重复计入新发现。以下 10 项发现系从第 3 阶段新发掘的系统及强制性证据强化修正中遴选而出，并按 25 分制（§29）优先级评分排序：

### #1 — `F3-01`（24/25 · 证据：5/5 · 向量 P）— `Documents/script.npk` 补丁将卡池 29 铸光宝石（Lightforge Gem）首抽概率压制 35.85 倍（`weight_rule` 0 → 330003）
- **分类：** 核心优先发现 | **证据等级：** 静态确凿证实（同一客户端安装内的 Base vs Patch 差异对比）
- **核心指标：** `3.720% -> 0.1038% (下降 35.85x)`
- **重要性说明：** 在主客户端归档中，卡池 29 的铸光宝石（Lightforge Gem，物品 `20004`）原本具有固定 `3.720%` 的基础权重，但增量补丁包 `2464723` 在事后对其第 1–5 抽施加了负向压制（`-362` 至 `-163`），导致第 1 抽中奖概率骤降 `35.85x`。同一补丁中还修改了卡池 39（物品 6 权重从 `700->175`，下降 `-75%`）与卡池 4（编号 11–21 奖励权重下调，同时将编号 22–24 填充物权重从 `1100->1250` 上调），并移除了 6 个抽奖卡池（`56->50`）。
- **验证文件：** `script.npk :: game_common/data/lottery_new_pool_data.pyc (base)`、`Documents/script.npk (pkg 2464723) :: game_common/data/lottery_new_pool_data.pyc (patch)`、`Documents/script.npk (pkg 2464723) :: game_common/data/lucky_draw_weight.pyc`（新增规则 `330003`）
- **调用 / 数据链：** `script.npk (base weight=372, weight_rule=0 -> 372/10000=3.720%) -> Documents/script.npk (2464723) (+rule 330003: [-362,-341,-268,-216,-163,...,+9628], weight_rule=330003 -> Draw1 10/9638=0.1038%)`
- **仍需调查之处：** 该补丁改动是否已通过更新公告向玩家披露，以及卡池 29 在实装该补丁时的具体线上开放时间，均无法从本地文件中得知。

### #2 — `F3-03`（23/25 · 证据：5/5 · 向量 J）— 战令（Battle Pass）21–50 级隐蔽阶梯式经验衰减（0.6x / 0.5x / 0.4x）及长达 371–450 天的“限时闪购（Flash Sale）”折扣
- **分类：** 核心优先发现 | **证据等级：** 静态确凿证实（数据表）
- **核心指标：** `0.4x (-60% 经验，Lv 41-50 Type 3)；371.96-450.42 天限时闪购（Flash Sale）`
- **重要性说明：** 随着玩家等级提升，战令经验获取倍率在 `Type 2` 中降至 `50%`，在 `Type 3` 中降至 `40%`（Lv 41–50），而仅有新手剧本（`1001`）享有补偿倍率（`1.15x–7.5x`）。新战令赛季（`130001–150001`）在 Lv 60（`29,500 XP`）之后进一步延伸至 Lv 200（`99,500 XP`）。此外，全部 6 个赛季中的“豪华版限时闪购（Luxurious Edition Flash Sale）”（9 折 / 10% 折扣）持续时长均被设定为 `371.96–450.42` 天。
- **验证文件：** `game_common/data/battle_pass_exp_control_data.pyc`、`game_common/data/battle_pass_params_data.pyc`、`game_common/data/battle_pass_discount_data.pyc`、`game_common/data/battle_pass_reward_data.pyc`
- **调用 / 数据链：** `battle_pass_exp_control_data[(lv, type)] -> factor (Type 2 Lv21-50: 0.5x; Type 3 Lv21-30: 0.6x, Lv31-40: 0.5x, Lv41-50: 0.4x); battle_pass_discount_data[100001..150001] -> 371.96..450.42 天`
- **仍需调查之处：** `battle_pass_exp_control_data` 数据表在服务端具体作用于哪些经验来源（每日/每周任务经验，还是战斗/制造行为经验）由服务端代码决定。

### #3 — `F3-04`（23/25 · 证据：5/5 · 向量 I）— 异常物（Deviation）词条（Trait）池中负面词条权重高出 34x–69x
- **分类：** 核心优先发现 | **证据等级：** 静态确凿证实（完整权重表）
- **核心指标：** `69:1 (Pool 3), 42:1 (Pool 1), 38:1 (Pool 2), 34:1 (Pool 4)`
- **重要性说明：** 在异常物收容/产出词条池中，负面词条占据压倒性权重：卡池 3（Pool 3）中“Sedantary”与“Stay Indoors”（权重 `69x2=138/227 = 60.79%`），而“Crack Shot”与“Psychic Kid”仅占 `0.441%`（`1/227`，稀缺度相差 `69x`）；卡池 1（Pool 1）中 4 个负面词条（“Clumsy”、“Lazy”等）合计占 `57.73%`（`42:1`）；卡池 2（Pool 2）中 4 个负面词条合计占 `58.24%`（`38:1`）；卡池 4（Pool 4）中 10 个基础词条占 `94.44%`（`34:1`），且 11 个特殊异色（shiny）词条权重为 `0.000%`。
- **验证文件：** `game_common/data/deviation_quality_drop_data.pyc`、`game_common/data/deviation_quality_data.pyc`
- **调用 / 数据链：** `deviation_quality_drop_data[0]["weight_list"][pool_id] -> deviation_quality_data[trait_id]["quality_name"]`
- **仍需调查之处：** 游戏界面并未公示异常物词条的掉落概率，玩家无法得知这 `34x–69x` 的权重倾斜；服务端是否存在额外的保底（pity）机制在本地文件中亦无体现。

### #4 — `F3-05`（23/25 · 证据：5/5 · 向量 R）— 商城礼包存在虚高参考原价：19 个礼包的标示原价高于单品价格之和 12.5%–34.2%
- **分类：** 核心优先发现 | **证据等级：** 静态确凿证实（130 个完全匹配礼包的交叉核验）
- **核心指标：** `19/130 个礼包（最高 +34.2%：5,340 vs 3,980 星源）`
- **重要性说明：** 在 130 个完全匹配的礼包中，有 108 个礼包的标示原价等于其内含单品价格之和，但有 19 个礼包的划线参考原价高出单品总价 `12.5%–34.2%`（例如 `Ebon Threnody Theme Pack` 标示原价 `5,340` 对比单品总价 `3,980` 星源（Crystgin）→ 界面展示的 `31.1%` 折扣相对单品总价实际仅为 `7.5%`；`Starry Cuties` `999900387` 无折扣价为 `2,340` 星源，而单品总价仅 `2,080` 星源）。
- **验证文件：** `game_common/data/store_data.pyc`、`game_common/data/store_single_item_price_data.pyc`、`client_data/gift_input_data_client.pyc`
- **调用 / 数据链：** `store_data[goods_id](is_combine=1, coin_num) vs sum(store_single_item_price_data[sub_item]["price"] for sub_item in gift_input_data_client[(item_no,0)]["common_items"])`
- **仍需调查之处：** 部分单品可能未开放单独直售而仅随礼包捆绑销售；但即便如此，其与 `store_single_item_price_data` 中的单品定价仍存在明确出入。

### #5 — `F3-13`（23/25 · 证据：5/5 · 向量 TEST-5）— 测试 5 多资产期望值（EV）模型：100 星源福袋的直接货币 + 铸光锭流动期望值仅 14.53–20.23 星源；限时星源有过期限制，代金券附带消费门槛
- **分类：** 核心优先发现 | **证据等级：** 静态确凿证实（完整解析解与保底模型）
- **核心指标：** `14.53-20.23 星源（每投入 100 星源对应 14.5%-20.2% 流动性回报）`
- **重要性说明：** 在不为未定价外观凭空赋予假设价值的前提下进行多资产拆解，3 款售价 100 星源的主力福袋之“星源 + 铸光锭（按 160 星源折算）”流动期望值仅在 `14.53–20.23` 星源之间（`37570071`：`20.23`；`37570177`：`14.53`；`37570258`：`0` 永久星源 + `8.12` 限时星源（T-Crystgin）+ `11.18` 铸光锭）。奖品中 `14%–27%` 为需额外消费 `300–500` 星源方可使用的高门槛满减券。`SkinTimeBox` `37520001` 中 `98%` 的产出为限时体验外观（单箱期望 `2.12` 天）。
- **验证文件：** `client_data/gift_drop_normal_data_client.pyc`、`client_data/gift_drop_rare_data_client.pyc`、`game_common/data/gift_player_drop_rule_data.pyc`、`game_common/data/money_material_data.pyc`
- **调用 / 数据链：** `gift_input_data_client -> gift_drop_normal/rare_data_client -> 多资产拆解（星源 Crystgin、限时星源 T-Crystgin、铸光锭 20001、铸光遗珍 20002、满减消费券、限时/永久外观）`
- **仍需调查之处：** 未标注官方直售价的外观饰品未按主观估值折现为货币，而是作为独立的游戏内资产类别单独列报。

### #6 — `F3-02`（22/25 · 证据：5/5 · 向量 N）— Windows PC 客户端在缺乏同意门控下以硬编码 `limit_ad_tracking=False` 向 AppsFlyer S2S 与 Twitch/AFK 传输第三方数据
- **分类：** 核心优先发现 | **证据等级：** 静态确凿证实（完整 6 阶段 Python→HTTP 传输链）
- **核心指标：** `limit_ad_tracking=False (硬编码)；impPrivacy 仅适用于 iOS`
- **重要性说明：** `impPrivacy.get_privacy_status()` 在 Windows PC 端直接提前返回，并记录日志 `"get_privacy_status is only useful for ios"`。与此同时，`AppsFlyerReporter` 将本地隐藏设备标识符（`DEVICE_ID_FILE_TEMP`）、GPU 型号、公网 IP 及内购金额（`af_revenue`/`af_currency`）连同硬编码的 `limit_ad_tracking=False` 直接发往 AppsFlyer S2S 端点；`TwitchReporter` 则向 `https://api.thisisafk.com/partners/events` 上报事件数据。
- **验证文件：** `unisdk_helper/platform_manager/AppsflyerReporter.pyc`、`unisdk_helper/gamereleated_members/impPrivacy.pyc`、`unisdk_helper/platform_manager/TwitchReporter.pyc`、`game_common/helper/TiktokHelper.pyc`
- **调用 / 数据链：** `AppsFlyerReporter.report_event() -> _need_report() [仅校验 _white_channels] -> _send_request() [device_ids, GPU=_gpu_name, _ip, af_revenue, af_currency, limit_ad_tracking=False] -> HMAC-SHA256 -> HTTPS POST https://events.appsflyer.com/v1.0/s2s/{first_open|session|inapp}/app/...`
- **仍需调查之处：** 线上会话中按国家/渠道下发的 `_white_channels` 列表具体涵盖哪些 PC 渠道，以及游戏首次启动时的 EULA/UniSDK WebView 同意流程是否在更早阶段拦截该调用，均需借助动态网络监测验证。

### #7 — `F3-06`（22/25 · 证据：5/5 · 向量 H）— 玩家交易市场（交易行与求购行）双层抽成（电池 13% / 星源 9%）、5% 耐久损耗及藏宝阁（CBG）30 天转售冷却期
- **分类：** 核心优先发现 | **证据等级：** 静态确凿证实（完整市场参数表）
- **核心指标：** `13.0% 电池（1% 上架费 + 12% 交易税）；9.0% 星源（1% + 8%）`
- **重要性说明：** 在交易行（Market Center）中，卖家进行电池（Energy Link）交易需承担 `1%` 预付上架费 + `12%` 交易抽成，合计损失 `13%`（净得 `87%`）；星源（Crystgin）交易抽成为 `1% + 8% = 9%`（净得 `91%`）。装备上架即扣除 `5%` 耐久度（低于 `20%` 禁止上架）。网易藏宝阁（CBG / Treasure Room）仅涵盖 `191` 种物品，设有 Lv 30 + 7 天准入门槛，且购入后强制绑定 `30` 天不可转售。
- **验证文件：** `game_common/data/marketplace_param_data.pyc`、`game_common/data/marketplace_wtb_param_data.pyc`、`game_common/data/cbg_global_params.pyc`、`game_common/data/cbg_item_data.pyc`
- **调用 / 数据链：** `marketplace_param_data[marketcenter_put_on_storage_fee_percent=100 bps + marketcenter_trade_fee_percent_v2=1200/800 bps]; durability_rate_reduction_value=500 (5%); cbg_buy_item_binding_time=30 天`
- **仍需调查之处：** 国际服中哪些剧本开启了星源（`1004`）玩家间交易功能，由服务端开关（`marketcenter_money_type`）控制。

### #8 — `F3-07`（22/25 · 证据：5/5 · 向量 G）— 经济与分解瓶颈：747 件物品拆解平均回收 12.18%（中位数 7.69%）、Q5 模组分解 0% 电池返还与 4x 递增模组重随成本
- **分类：** 核心优先发现 | **证据等级：** 静态确凿证实（747 条制造/拆解记录 + 72 条模组强化 + 70 条重随记录）
- **核心指标：** `分解回收中位数 7.69%（均值 12.18%）；Q5 模组：0% 电池返还、70% 零件返还；重随成本递增 4x`
- **重要性说明：** 在成功匹配的 747 件物品中，有 746 件的拆解材料回收率低于 `50%`（中位数 `7.69%`）。将一件金色传奇（Q5/Q6）模组强化至 +6 需消耗 `57,000` 电池与 `990` 模组零件；分解该模组时，所消耗的电池将 **100% 损失**（返还 `0%`），模组零件亦永久损耗 `30%`。Q5 模组副词条重随（reroll）费用从第 1 次的 `30` 造物之砂（Sand of Creation）递增至第 7 次的 `120`（`4x`），且日/月（Sun/Lunar）专属副词条重随次数上限仅为 `1` 次。
- **验证文件：** `game_common/data/forge_data.pyc`、`game_common/data/item_forge_dis_data.pyc`、`game_common/data/mod_enhance_data.pyc`、`game_common/data/mod_entry_reroll_consume_data.pyc`、`game_common/data/mod_sys_const_data.pyc`
- **调用 / 数据链：** `forge_data[cost_item_list] vs item_forge_dis_data[breaked_output_item_list]; mod_enhance_data[(type,5,1..6)] -> 57000 EL (0% 返还), 990 Mod Parts (693 = 70% 返还); mod_entry_reroll_consume_data -> 30..120 Sand of Creation`
- **仍需调查之处：** 服务端赛季中临时开启的材料返还活动不会固定写入本地静态数据表。

### #9 — `F3-09`（22/25 · 证据：5/5 · 向量 TEST-3）— 测试 3 复核与前阶段发现修正：`store_single_item_price_data`（251/478）实为礼包抵扣表；`store_data` 中 374/720 商品呈全售卖期打折
- **分类：** 前阶段发现修正 / 证据强化 | **证据等级：** 静态确凿证实（字节码调用方分析 + 时间窗口拆解）
- **核心指标：** `372 个 Cat-A + 2 个 Cat-E = 374/720 全周期打折；137/720 具备真实折前原价期；251/478 为礼包抵扣表`
- **重要性说明：** 第 2 阶段曾误将 `store_single_item_price_data`（`251/478`）视为直接面向货架的折扣表，但经全量字节码检索证实，其在客户端中的**唯一**调用方是 `impSysStore.get_gift_minus_price`，用于在玩家已拥有礼包内部分物品时计算礼包价格抵扣额（此项已更正）。而在 `store_data` 的 `720` 条折扣记录中，有 `372` 件商品（Cat A）在其整个有限售卖周期内 `100%` 处于打折状态，`2` 件商品（Cat E）为无截止时间的永久折扣，`124` 件商品（Cat B）折扣期超过 `365` 天；相对地，亦有 `137` 件商品（Cat D）在数据表中存在真实的折前全价售卖期。
- **验证文件：** `game_common/data/store_data.pyc`、`game_common/data/store_single_item_price_data.pyc`、`entities/clientavatar_members/impSysStore.pyc::get_gift_minus_price`
- **调用 / 数据链：** `impSysStore.get_gift_minus_price(goods_id) -> store_single_item_price_data[sub_item_no]["discount_price" if discount else "price"]`
- **仍需调查之处：** 本地客户端文件不包含历史线上销售/成交价格日志（historical transaction logs），因此无法完全证实某商品在更早版本中是否曾以原价售卖。

### #10 — `F3-10`（21/25 · 证据：5/5 · 向量 TEST-2）— 测试 2 复核：794 条掉落上限规则中有 448 条为一次性任务/开启锁，仅 198 条为活跃、关联且周期性刷新的刷取上限（`cycle_type` 0=分钟，1=天）
- **分类：** 前阶段发现修正 / 证据强化 | **证据等级：** 静态确凿证实（1,102 条规则 + `ModDataHelper` 字节码）
- **核心指标：** `198 条活跃+关联周期规则（189 条可达，9 条不可达）；448 条一次性锁；47 条已过期`
- **重要性说明：** `794` 条规则并非全部都是日常刷取上限：其中 `448` 条为一次性任务/奖励锁（`cap=1, len=99999/999999`），`47` 条已过期，`124` 条未关联至客户端奖励表。真正处于活跃状态、绑定到物品且按周期重置的刷取上限共有 `198` 条（其中 `189` 条在正常游玩中实际可达）。按范围划分，`360` 条为账号共享，`434` 条为角色独立；`214` 条带有 `bless` 机制，`25/794`（全部 `1,102` 条中为 `246` 条）带有 `half_rate` 指数衰减机制。
- **验证文件：** `game_common/data/gift_player_drop_rule_data.pyc`、`client_data/gift_drop_normal_data_client.pyc`、`client_data/gift_drop_rare_data_client.pyc`、`game_common/Mod/ModDataHelper.pyc::get_mod_v2_shiny_chest_remain_time`
- **调用 / 数据链：** `ModDataHelper.get_mod_v2_shiny_chest_remain_time() -> cycle = (60 if cycle_type==0 else 86400) * cycle_length; account_player_endows if is_account_shared else player_endows`
- **仍需调查之处：** 未关联至客户端奖励表的 `124` 条规则是否在服务端活动中生效，无法通过本地文件验证。

## 3. 第 3 阶段全部发现优先级与评分矩阵（§29）

> [!IMPORTANT]
> **禁止证据膨胀原则（§29）：** 较高的经济影响分不得拔高技术证据等级。例如 `F3-08`（热更/推荐基础设施，经济分=4，证据分=3）与 `F3-11`（人机匹配，证据分=2）均明确归类为 **“亟待深入调查的假设”**。

| 排名 | 编号 | 向量 | 分类 | 经济影响 (0-5) | 影响范围 (0-5) | 信息披露缺口 (0-5) | 技术证据 (0-5) | 可复现性 (0-5) | 总分 (/25) | 核心指标 |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | `F3-01` | `P` | 核心优先发现 | 5 | 4 | 5 | 5 | 5 | **24** | `3.720% -> 0.1038% (下降 35.85x)` |
| 2 | `F3-03` | `J` | 核心优先发现 | 4 | 5 | 4 | 5 | 5 | **23** | `0.4x (-60% XP, Lv 41-50 Type 3); 371.96-450.42 天限时闪购` |
| 3 | `F3-04` | `I` | 核心优先发现 | 3 | 5 | 5 | 5 | 5 | **23** | `69:1 (Pool 3), 42:1 (Pool 1), 38:1 (Pool 2), 34:1 (Pool 4)` |
| 4 | `F3-05` | `R` | 核心优先发现 | 4 | 4 | 5 | 5 | 5 | **23** | `19/130 礼包 (最高 +34.2%: 5,340 vs 3,980 星源)` |
| 5 | `F3-13` | `TEST-5` | 核心优先发现 | 5 | 4 | 4 | 5 | 5 | **23** | `14.53-20.23 星源 (每 100 投入对应 14.5%-20.2% 流动回报)` |
| 6 | `F3-02` | `N` | 核心优先发现 | 2 | 5 | 5 | 5 | 5 | **22** | `limit_ad_tracking=False (硬编码); impPrivacy 仅限 iOS` |
| 7 | `F3-06` | `H` | 核心优先发现 | 4 | 5 | 3 | 5 | 5 | **22** | `13.0% EL (1% 上架费 + 12% 交易税); 9.0% 星源 (1% + 8%)` |
| 8 | `F3-07` | `G` | 核心优先发现 | 4 | 5 | 3 | 5 | 5 | **22** | `中位数 7.69% (均值 12.18%) 分解回收; Q5 模组: 0% EL, 70% 零件; 4x 重随` |
| 9 | `F3-09` | `TEST-3` | 前阶段发现修正 / 证据强化 | 4 | 4 | 4 | 5 | 5 | **22** | `372 Cat-A + 2 Cat-E = 374/720 全周期打折; 137/720 真实折前全价期; 251/478 礼包抵扣表` |
| 10 | `F3-10` | `TEST-2` | 前阶段发现修正 / 证据强化 | 3 | 4 | 4 | 5 | 5 | **21** | `198 活跃+关联周期规则 (189 可达, 9 不可达); 448 一次性锁; 47 已过期` |
| 11 | `F3-15` | `O` | 经技术验证的次级发现 | 3 | 5 | 3 | 5 | 5 | **21** | `29,588 件带转移点数物品; 7,307 件溢出转化物品; 邮件留存: 24h / 30h / 720h / 永久` |
| 12 | `F3-08` | `M` | 亟待深入调查的假设 | 4 | 5 | 4 | 3 | 5 | **21** | `HotfixHelper (replace_func + update_data); 356 个开关/灰度模块` |
| 13 | `F3-12` | `TEST-4` | 核心优先发现 | 1 | 5 | 4 | 5 | 5 | **20** | `12+ 类数据 (MAC, IPv4/6, UDID, IMEI/OAID/CAID, GPU/CPU, C:\ 磁盘, SteamID, ISP)` |
| 14 | `F3-14` | `G` | 前阶段发现修正 / 证据强化 | 3 | 5 | 2 | 5 | 5 | **20** | `141 种货币; 1001=星之彩 (勘误), 2004=电池 (1:1 转永恒之沙)` |
| 15 | `F3-18` | `N` | 经技术验证的次级发现 | 1 | 5 | 3 | 5 | 5 | **19** | `208 个文件, 19 个 UniSDK 模块, CEF Chromium 109.0.5414.120, OpenSSL 1.0.0d` |
| 16 | `F3-17` | `L` | 经技术验证的次级发现 | 3 | 3 | 2 | 5 | 5 | **18** | `8-17 座 AI 基地 (在线人数 0-999); 恶魔混沌死亡: +150% 掉落; PvP 异常物: 0.63x` |
| 17 | `F3-16` | `K` | 经技术验证的次级发现 | 2 | 5 | 2 | 4 | 5 | **18** | `0.441x - 3.11x max_hp (337 条剧本调整 + 3,825 个难度原型)` |
| 18 | `F3-11` | `TEST-1` | 亟待深入调查的假设 | 2 | 4 | 4 | 2 | 5 | **17** | `3,114 EU + 3,105 CN 机器人档案及 120/180 秒配置; 客户端调用数 0` |

## 4. 强制性证据强化测试汇总（§17）

### 测试 1 — 机器人与匹配机制（6 层递进拆解）
| 层级 | 静态状态 | 证据 / 发现 |
|---|---|---|
| 1. 存在机器人档案数据 | **已证实** | `dummy_player_info_data.pyc` 包含 **3,114 个欧美服（EU）** 与 **3,105 个国服（CN）** 虚拟玩家档案；存在 `DummyUidHelper.batch_get_dummy_config_id`（`region_dummy_uid_data`）。 |
| 2. 机器人用户名预留机制 | **已证实** | `pvp_robot_name_lib.pyc` -> `game_common/utility.pyc::check_uds_robot_name` 将机器人名称从玩家可用命名池中隔离预留。 |
| 3. 存在机器人匹配计时器参数 | **已证实（配置表）** | `matching_room_parameters_data.pyc`：`time_trigger_for_robot_matching=120/180` 秒、`rounds_consecutive_lose_triggered_protection=1/2/4`、`score_default=800/1200`。 |
| 4. 实际组局代码注入机器人 | **无法证实（服务端）** | 在全部 `11,832` 个客户端 `.pyc` 文件中，读取 `time_trigger_for_robot_matching`、`rounds_consecutive_lose_triggered_protection` 或 `dummy_player_info_data` 的函数数量为 **0**。客户端（`impRoomMatchAvatar.pyc`、`CompRoomMatch.pyc`）仅发送 `req_match_room` 并处理 `match_room_info_sync`。 |
| 5. 将机器人伪装为真人玩家展示 | **无法证实（服务端）** | 在客户端 UI 代码中未静态发现刻意隐藏机器人标识的伪装调用（`is_robot`/`is_dummy_player` 客户端调用数为 0）。 |
| 6. 基于表现的动态匹配调控 | **无法证实（服务端）** | 尽管配置表中存在连败保护参数，但匹配引擎完全运行于服务端，无法通过静态分析证明其在线激活情况。 |

### 测试 2 — 794 条掉落上限规则精细拆解
`gift_player_drop_rule_data.pyc` 共计包含 **1,102** 条规则，其中 **794** 条满足 `cycle_num < 999999` 或 `max_cycle_num > 0`。但并非全部 794 条记录都是真实的周期性刷取上限：

- **活跃 vs 已过期（截至 2026-12-08）：** **747** 条活跃，**47** 条已过期（`expired_time < 2026-12-08`），**0** 条为未来生效日期。
- **物品/奖励关联状态：** **670** 条规则在 `gift_drop_normal/rare_data_client.pyc` 中关联至真实奖励；**124** 条在客户端奖励表中无引用（属于服务端侧使用或历史冗余）。同时满足活跃且已关联的规则共 **630** 条。
- **一次性锁 vs 真实周期刷取上限：** **448** 条规则为一次性任务/奖励锁（`type=1, len=99999, cap=1` 占 221 条；`len=999999, cap=1` 占 203 条；`len=999, cap=1` 占 14 条）。真正具备 **活跃 + 已关联 + 周期刷新** 属性的刷取上限共有 **198** 条（其中 **189** 条在常规游玩中实际可触及上限，**9** 条因极低掉落率或极高上限在实践中几乎无法触及）。
- **账号 vs 角色共享与附加机制：** **360** 条为账号共享（`is_account_shared=True` -> `account_player_endows`），**434** 条为角色独立（`player_endows`）；**214** 条含 `bless` 祝福机制，**25/794**（全部 `1,102` 条中为 **246** 条）含 `half_rate > 0` 指数衰减机制（`prob *= (1-half_rate)**half_times -> 1e-06`）。
- **`cycle_type` 时间单位实证：** `game_common/Mod/ModDataHelper.pyc::get_mod_v2_shiny_chest_remain_time` 的字节码明确证实：`cycle_type == 0` 表示 **分钟**（`60 * cycle_length`，162 条规则），`cycle_type == 1` 表示 **天**（`86400 * cycle_length`，632 条规则）。

### 测试 3 — 虚假折扣与历史价格重新审计（重要勘误）
- **第 2 阶段结论勘误（`store_single_item_price_data.pyc`，`251/478`）：** 客户端全量代码中该表的**唯一**调用者为 `entities/clientavatar_members/impSysStore.pyc::get_gift_minus_price`。该表并非商城货架直接展示的划线折扣表，而是用于当玩家已拥有礼包中的部分单品时，在礼包打折期间按 `discount_price`、原价期间按 `price` 从礼包总价中扣除已拥有单品的金额。
- **`store_data.pyc` 重新核定（`sale_rate < 1.0` 的 720 件商品；其中 719 件为 `1004` 星源，1 件为 `2014`）：**
  - **Cat A（`372` 件，全部为 `1004` 星源）：** 拥有有限售卖窗口（同时设定了 `enable_start` 与 `enable_end`）且折扣期覆盖整个售卖周期的 **100%**（在该数据表快照中从未以全价上架）。
  - **Cat E（`2` 件）：** `rate_start=0` 且 `rate_end=0` -> 无截止日期的永久折扣。
  - **Cat B（`124` 件）：** 常驻货架（`enable_end=NONE`）上持续 `>365` 天的超长折扣（到期后恢复原价）。
  - **Cat D（`137` 件）：** `rate_start > enable_start + 1 天` -> **数据表中具备真实的折前原价售卖期。**
  - **Cat C（`21` 件）：** 常驻货架上 `<=365` 天的首发折扣；**Cat F（`64` 件）：** 有限售卖窗口内的部分时段折扣。
- **历史成交记录缺失（明确声明）：** 本地客户端文件仅保留当前静态快照配置（及向量 P 中的 Base vs Patch 差异），不包含线上商城过去实际发生的历史交易与定价流水（historical sales ledger）。

### 测试 4 — 遥测与数据传输（6 阶段链路摘要）
完整的 6 阶段明细表及 Mermaid 流程图见 `audit_player_data_flow.md`。核心链路概要如下：
1. **网易 DRPF：** `Win32/UniSDK -> impDrpf._get_base_drpf_common_info() / _get_player_drpf_common_info() -> impDrpf._drpf_common() -> SocialPlatform.channel_drpf() -> ChannelBase.channel_drpf() [_add_drpf_special_fields + json.dumps] -> unisdk.DRPF(json_str) -> [原生 C++ 边界：NtUniSdkBase.dll -> https://drpf-{gameid}.proxima.nie.{easebar|netease}.com]`。*区分说明：* `FPS_EXCEPT_KEYS` 在高频 FPS 日志中剔除了 MAC/ISP/IMEI/VIP 等字段；`ShoppingMallLog.send_recommend_log` 仅白名单放行 7 个商城字段 + 3 个必填字段（`type, project, source`）。
2. **AppsFlyer S2S（Windows PC）：** `AppsFlyerReporter.report_event() -> _need_report() [仅校验 _white_channels，无 PC 端用户同意门控] -> _send_request() [device_ids, GPU=_gpu_name, _ip, af_revenue, af_currency, limit_ad_tracking=False] -> HMAC-SHA256 -> HTTPS POST https://events.appsflyer.com/v1.0/s2s/...`。
3. **Twitch / AFK 合作伙伴归因：** `TwitchReporter.do_report() -> json.dumps({request_id, streamer, event, game, username, currency, value}) -> curl.async_http_post -> https://api.thisisafk.com/partners/events`。
4. **商城大数据推荐：** `MallBigDataHelper._create_request() -> SimpleAsyncHTTPClient2 -> POST https://h73na-udataresys-extranet.nie.easebar.com/recommender/play`（所有内嵌令牌均已脱敏）。

### 测试 5 — 多资产期望值（EV）摘要
详细数学分布与推导见 `audit_probability_models.md`。未定价外观饰品均未赋予任何假设性货币估值：

| 礼包 / 宝箱 | 成本 | 保底（Pity） | 永久星源 EV | 限时星源 EV | 铸光锭（`20001`）EV | 流动性总 EV（@160 / @80） | 铸光遗珍（`20002`）EV | 满减消费券概率 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `37570071` Black Friday Special Pack | 100 星源 | 20 | 9.70 | 0.00 | 0.06585 | **20.23** / 14.97 | 0.00 | 27.0%（需再消费 300–500） |
| `37570177` Lightforge Lucky Bag | 100 星源 | 20 | 4.89 | 0.00 | 0.06026 | **14.53** / 9.71 | 0.42 | 14.0%（需再消费 300–500） |
| `37570258` Limited-time Return Lucky Bag | 100 星源 | 20 | 0.00 | 8.12 | 0.06988 | **19.30*** / 13.71* | 0.32 | 27.0%（需再消费 300–500） |
| `37570343` Surprise Lucky Gift Box（已更正） | 特殊/活动 | 0 | 0.00 | 0.00 | 0.00400 | **0.64** / 0.32 | 0.00 | 以外观 / 代币为主 |
| `37520001` SkinTimeBox | 宝箱 | — | — | — | — | 2% 永久 / 98% 限时体验 | — | 单箱期望 2.12 天（约 21.2 箱 = 45 天） |

*注：`37570258` 中的 `8.12` 并非永久星源，而是具有 `is_limit_time=True` 属性的 **限时星源（T-Crystgin，`1005`）**；仅计入铸光锭的永久等价价值为 `11.18`（@160）/ `5.59`（@80）星源。*

## 5. 向量 G–R 综合研判与“展示值 vs 实际值”分类体系（§18–§28）

- **向量 G（经济全景图）：** 完成 `141` 种货币解析（`1001=星之彩（Starchrom）`、`2004=电池（Energy Link）-> 1:1 转为永恒之沙（Astral Sand）`、`1005=限时星源（T-Crystgin）`）。747 件物品拆解回收中位数为 **7.69%**（均值 **12.18%**）。Q5 模组分解返还 **0%** 电池与 **70%** 模组零件。详见 `audit_economy_map.md`。
- **向量 H（交易市场与藏宝阁）：** 交易行与求购行对电池交易收取 **13%** 总费率（`1%` 预付上架费 + `12%` 交易税 = 卖家净得 **87%**），对星源交易收取 **9%**（`1% + 8%` = 净得 **91%**）。装备上架损耗 **5%** 耐久度。藏宝阁（CBG / Treasure Room）涵盖 `191` 种物品，设 Lv 30 + 7 天门槛及购入后 **30 天** 转售锁定期。详见 `audit_economy_map.md`。
- **向量 I（制造、模组与异常物概率）：** 异常物词条池中负面词条权重高出 **34x–69x**（占比 `57.7%–94.4%`）。Q5 模组副词条重随成本由 **30 → 120**（`4x`）递增，且日/月词条重随上限为 **1** 次。模组置换表（`mod_level_lib_data 5201–5208`）中公示的史诗级词条概率与实际相符或偏向有利于玩家（`5203`：公示 `40%` vs 实际 `48.03%`；但最高组合 `[4,3,3,2]` 概率仅为 `0.787%`）。详见 `audit_probability_models.md`。
- **向量 J & O（赛季、战令与资产留存）：** 战令 Lv 1–60 需 `29,500 XP`（新赛季 Lv 200 需 `99,500 XP`）；`battle_pass_exp_control_data` 在 Lv 21–50 将经验倍率阶梯式压低至 **0.6x / 0.5x / 0.4x**。全部 6 个赛季的“豪华版限时闪购”均持续 **371.96–450.42 天**。`113` 张数据表启用 `timezone_related=True` / `fix_gmt8`。邮件留存时长：类型 5（`24 小时`）、类型 6（`30 小时`）、类型 1/4（`720 小时`）、类型 2/3（`-1` 永久）。`29,588` 件物品受永恒岛转移点数约束，`7,307` 件物品存在背包溢出自动转化规则。详见 `audit_season_progression.md`。
- **向量 K & L（PvE 与 PvP / 突袭区）：** 跨剧本敌人生命值倍率覆盖 **0.441x–3.11x**（`337` 条记录），公共事件分 6 档奖励（`reward_level_0..5`）。PvP 中对蓝图星级（`0.6` / 模式 3 为 `0.0`）、稀有度（`0.8–1.0`）及异常物（`0.63x`）进行了数值压缩；恶魔混沌状态死亡附加 `+150%` 掉落惩罚。AI 机器人基地基于 52 套固定模板生成，按服务器开服天数 × 在线人数生成 **8–17** 座。
- **向量 M & N（A/B 测试与第三方 SDK）：** 识别出 `356` 个特性开关/灰度模块（`159` 个基础设施/热更、`42` 个营销/分层、`5` 个推荐/UDS）；`HotfixHelper.pyc` 具备免更新客户端动态替换代码与数据表的能力。盘点了 `208` 个本地二进制/配置文件及 `19` 个 UniSDK 模块；PC 端 `AppsFlyerReporter` 在缺乏同意门控下以 `limit_ad_tracking=False` 执行 S2S 上报；内嵌的 `libcef.dll`（Chromium 109）与 `cc_bin/libeay32.dll`（OpenSSL 1.0.0d）均为已停止维护（EOL）的陈旧版本。详见 `audit_player_data_flow.md`。
- **向量 P（Base vs Patch 差异分析）：** `Documents/script.npk`（`versionPackage=2464723`）包含 `2,342` 个文件（`41` 个新增、`827` 个变更、`1,474` 个一致）；涉及 `538` 张数据表与 `81` 个代码模块差异。最关键变更：为卡池 29 `(29,15)` 铸光宝石追加了新压制规则 `330003`，使第 1 抽概率从 **`3.720% → 0.1038%`**（下降 **35.85x**）。详见 `audit_version_diff.md`。

### 向量 R — 展示值 vs 实际值交叉分类表（§28）

| 审查对比项 | 分类（§28 分类法） | 经核实指标 |
|---|---|---|
| 商城礼包标示原价 vs 单品总价（19/130 礼包） | **数值不符 / 技术上成立但在经济层面可能具有误导性的呈现** | `19/130 礼包（参考原价虚高 +12.5% 至 +34.2%）` |
| 战令豪华版“限时闪购（Flash Sale）”时长（6/6 赛季） | **视觉呈现导致的错误观感** | `371.96–450.42 天（持续 12–15 个月的“闪购”）` |
| 卡池 29 铸光宝石经补丁追加早期抽数压制（330003） | **数值不符 / 信息披露缺失** | `第 1 抽：3.720% -> 0.1038%（下降 35.85x）` |
| 异常物词条（Trait）池权重分布（Pool 1–4） | **信息披露缺失** | `负面词条权重高出 34x–69x（占比 57.7%–94.4%）` |
| 战令 Lv 21–50 经验倍率下调（`battle_pass_exp_control_data`） | **信息披露缺失** | `0.6x / 0.5x / 0.4x 阶梯式经验压制` |
| 商城限时折扣（374/720 全售卖窗口打折） | **视觉呈现导致的错误观感 / 数据不足（缺少历史销售日志）** | `372 Cat-A + 2 Cat-E（但 137 个 Cat-D 存在真实折前原价期）` |
| 100 星源福袋（37570071 / 177 / 258） | **技术上成立但在经济层面可能具有误导性的呈现** | `流动 EV 为 14.53–20.23 星源 + 14%–27% 附带消费门槛的满减券` |
| SkinTimeBox（37520001）外观永久获取机制 | **披露模糊 / 技术上成立但在经济层面可能具误导性** | `2% 永久、98% 限时体验（2.12 天 EV/箱 -> 45 天门槛约需 21.2 箱）` |
| 模组置换（`mod_level_lib_data 5201–5208`）公示 vs 实际概率 | **经核实一致 / 偏向有利于玩家的披露** | `5201: 20% vs 19.86%; 5202: 30% vs 30.25%; 5203: 40% vs 48.03% (+8.03%)` |
| 分解回收与 Q5 模组拆解 vs 制造/强化成本 | **信息披露缺失** | `747 件物品中位数回收 7.69%；Q5 模组：0% 电池、70% 零件` |
| 服务端机器人对局注入与动态 A/B 差异化定价主张 | **因数据不足无法证实的主张** | `客户端线上调用数为 0 / 服务端执行逻辑离线不可见` |

## 6. 未知项与静态分析边界概要（§32）

所有无法通过静态客户端分析最终确证的机制（包括服务端机器人匹配、线上 `HotfixHelper` 下发载荷、历史商城成交日志、`NtUniSdkBase.dll` 原生 HTTP 报文体、组队动态 Boss 血量缩放、服务端拒付/回滚处置阈值等），均已在 `audit_unverified_claims.md` 报告中完整记录。
