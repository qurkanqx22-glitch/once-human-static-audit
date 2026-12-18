# 七日世界（ONCE HUMAN）— 无法验证的主张与静态分析边界（AUDIT UNVERIFIED CLAIMS）

> [!CAUTION]
> **科学诚信原则（§17–§32）：** 本文件明确列出所有已在本地客户端文件中静态检出配置、特性开关或 SDK 存在，但**其线上服务端真实行为、实际玩家影响或真实网络外传无法通过离线分析证实**的机制。任何未经证实的假设均不会作为确凿的消费者权益侵害事实呈现。

| # | 关联测试 / 向量 | 静态检出的要素 | 为何无法证实？ | 证实所需的动态/外部测试 |
|---:|---|---|---|---|
| 1 | **测试 1**（机器人匹配） | `dummy_player_info_data`（3,114 EU / 3,105 CN）、`pvp_robot_name_lib`、`matching_room_parameters_data`（120/180 秒，1-2-4 场连败保护） | 客户端字节码中读取这些参数的调用数为 **0**；匹配逻辑与机器人注入完全运行于服务端。客户端代码无法证明机器人被伪装为真人玩家。 | 受控多账号对局录屏/日志记录与官方开发者或服务端响应分析。 |
| 2 | **测试 2**（794 条掉落上限 — 124 条未关联规则） | `gift_player_drop_rule_data` 中有 124 条在客户端奖励表内找不到对应引用的规则 | 客户端数据无法区分这些规则究竟是绑定在服务端隐藏活动掉落表上，还是已废弃的历史残留记录。 | 服务端掉落表数据或长期玩家实际掉落日志统计。 |
| 3 | **测试 3**（历史商城售价） | `store_data.pyc` 中 372 条 Cat-A 与 2 条 Cat-E 全窗口打折记录 | 本地文件仅保存当前静态快照，本地磁盘不含过去线上商城的成交/定价历史流水（historical transaction logs）。理论上不能排除某商品在更早版本中曾以原价售卖的可能。 | 跨版本纵向（longitudinal）商城价格档案与实时货架监测。 |
| 4 | **测试 4**（DRPF 原生 C++ 报文体） | `ChannelBase.channel_drpf` -> `unisdk.DRPF(json_str)` 调用与 `NtUniSdkBase.dll` | 在调用 `unisdk.DRPF()` 之后，原生 `NtUniSdkBase.dll` 动态库究竟对哪些字段进行了加密、裁剪或实际外发，无法仅靠 Python 静态分析下定论。 | 在受权实验室环境中开展 TLS 抓包分析（动态网络审计）。 |
| 5 | **向量 M**（线上热更新与 A/B 经济个性化） | `helper/HotfixHelper.pyc`（`replace_func`、`update_data`）、`MallBigDataHelper`（`udataresys`）、356 个开关/灰度模块 | 基础设施的存在本身并不证明线上会话中存在面向个人的动态差异化定价或定制化抽卡概率操纵。服务端下发的实时热更载荷在离线环境中不可见。 | 使用不同消费画像的账号同步对比线上商城定价与热更新流量载荷。 |
| 6 | **向量 N**（磁盘内 DLL 的实际加载与 EULA 同意流程） | `NtUniSdkFaceDetect.dll`、`AppsFlyerReporter._white_channels`、`TiktokHelper.pyc`、`CCGameCaptureHook64.dll` | 某 DLL 存在于安装目录并不证明其在 Steam 国际服运行时会被载入内存（`FaceDetect` 可能是为国服实名认证一并打包）。此外，`AppsFlyerReporter._white_channels` 的线上渠道匹配及首次启动 UniSDK WebView 同意弹窗均无法静态验证。 | 在全新安装环境下进行网络与 DLL 加载监控（Process Monitor + 网络代理）。 |
| 7 | **向量 K**（PvE 组队动态缩放与贡献度阈值） | `dungeon_config_data`、`public_event_config_data`（`reward_level_0..5`）、`season_monster_difficulty_adjustment_data` | 1–4 人组队时的 Boss 动态生命值缩放系数、精确伤害上限（damage cap）及领取奖励所需的最低贡献百分比均位于服务端战斗引擎而非客户端数据表中。 | 受控的 1/2/3/4 人副本及根源之战伤害/奖励实测记录。 |
| 8 | **向量 L**（炮塔索敌逻辑与 PvP 表现奖励） | `PVP_const_args`、`build_rust_season_constant_data`、`robot_territory_*` | 防御炮塔的目标优先级判定逻辑及根据 PvP 对局表现浮动的奖励计算公式均位于服务端。 | 受控的突袭区（RaidZone）/ PvP 数值平衡测试。 |
| 9 | **向量 J**（`battle_pass_exp_control_data` 生效范围） | Lv 21–50 间的 `0.6x / 0.5x / 0.4x` 经验倍率表 | 该压制表究竟仅适用于行为（战斗/制造）经验，还是同样作用于任务经验，取决于服务端经验结算函数。 | 使用 Lv 15 与 Lv 45 角色执行相同操作并实测实际获得的战令经验值。 |
| 10 | **向量 O**（限时星源扣款顺序、退款与拒付处罚） | `1005` 限时星源（`is_limit_time=True`）、`impSysStore.on_charge_back_flag_change` | 同时持有永久星源与限时星源时的优先扣费顺序，以及拒付/误购回滚的具体账号处置规则均由服务端控制。 | 官方支付/退款客服回复及测试账号实测余额变动观察。 |
| 11 | **向量 P**（补丁发布日期与玩家公告披露情况） | `Documents/script.npk`（`versionPackage = 2464723`）内的 538 项数据表变更（含卡池 29 规则 `330003`） | 本地归档未记载该补丁的确切上线时间戳，也无法反映官方更新公告是否向玩家如实披露了相关概率改动。 | 将官方历史更新公告档案与 `versionPackage 2464723` 进行交叉比对。 |
