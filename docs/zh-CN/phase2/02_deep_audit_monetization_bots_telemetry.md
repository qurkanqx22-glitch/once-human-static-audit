# 《七日世界》（Once Human）—— 深度静态数据、商业化与算法审计（第二阶段）

> [!IMPORTANT]
> **方法论与范围：** 本报告通过 **100% 离线（offline）静态分析**生成，研究对象为本地 Steam 安装目录中的文件（`ONCE_HUMAN.exe`、`script.npk` 与 `Documents/script.npk`，均位于 `Steam/steamapps/common/Once Human/`）。未对运行中的游戏进程、内存或反作弊组件实施**任何干预**。
>
> 本次审计共索引 **101,851** 条合并归档条目（`script.npk`：101,807 条 + `Documents/script.npk`：2,345 条补丁记录），并以零错误完整解析了 **9,929** 个核心 `.pyc` 模块（1,806 张 `game_common\data` 表、812 张 `client_data` 表、全部 7 个区域配置以及 4,564 个逻辑模块）。本报告中的全部数值发现均可通过 [verify_all_findings_part2.py](../../../verify/verify_all.py) 单条命令独立复现验证（`18/18 PASS`）。

> [!NOTE]
> **语言与本地化说明：** 游戏 `translate\` 目录下共包含 49 个翻译文件（`en`、`de`、`fr`、`jp`、`kr`、`la_es`、`pt`、`ru`、`cn_zh`、`hk_zh`），**不包含土耳其语本地化（`tr`）**。所有交叉核验均直接援引游戏官方英文（`translate_data_en*.pyc`）及中文源文本的逐字内容。

---

## 1. 执行摘要：最具冲击力的 5 项新发现

1. **系统性虚假折扣 / 划线价幻觉（`store_data.pyc`、`store_single_item_price_data.pyc`、`battle_pass_discount_data.pyc`）：**
   - 商城 720 件打折商品中，高达 **635 件（88.2%）** 要么在数据库中**从未以原价售卖过**（372 件商品的折扣周期 100% 覆盖整个上架售卖周期），要么属于持续 **365–499 天的永久/虚假折扣**（263 件商品）。
   - 在单品价格表（`store_single_item_price_data.pyc`）中，**478 件商品中有 251 件（52.5%）**在没有任何日期或促销期限字段的情况下，被**永久配置为** `discount_price < price`（虚假折扣幅度最高达 **`-93.8%`**）。
   - 连续 6 个赛季全部冠以 **"Luxurious Edition Flash Sale (10% off)"**（典藏版限时闪购 9 折）名义宣传的战令（Battle Pass）“闪购优惠”，在数据库中每赛季的持续时长高达 **372 至 450.4 天**（超过 60 天赛季周期的 6 倍以上）。

2. **国服（`cn_pc`）与国际服区域差别待遇 —— 2× 抽奖次数与高达 40% 的隐性价格溢价（`lucky_draw_logic_data.pyc`、`recharge_data.pyc`、`recharge_stage_node_data.pyc`）：**
   - 在 `lucky_draw_logic_data.pyc` 中，国服（`cn_pc`）配置为 `draw_count = 10`，而 EU、NA、JP、KR、SEA、SA 及 HMT 全部国际服均被腰斩至 `draw_count = 5`（**2.0× 差距**）。
   - 在 `recharge_data.pyc` 涵盖的所有基础星源（Crystgin）/ 战令（Battle Pass）/ 超越者通行证（Meta Pass）礼包中，美国玩家比国服多支付 **+6.5% 至 +20.6%**，欧洲（EUR）玩家则多支付 **+15.0% 至 +30.2%**。更为显著的是，针对 `h73.yj98.x90`（1,090 星源）与 `h73.yj198.x85`（2,280 星源）折扣 SKU，国服价格下调了 10%–15%（`¥98 → ¥88`、`¥198 → ¥168`），但美服和欧服价格**完全未做下调**（仍为 `$14.99` / `€14.99` 与 `$29.99` / `€29.99`），导致欧服溢价攀升至 **+39.8%**。
   - 国服额外独享 10 件专属兑换商店商品（包含 S13–S15 星尘秘藏宝箱 [Stardust Secret Crate]），以及 12 个（对比国际服 5 个）聊天口令福利活动。

3. **隐藏指数级掉落衰减（`prob → 0.0001%`）与 794 条静默每日/周期上限（`DropHelper.pyc`、`gift_player_drop_rule_data.pyc`）：**
   - `DropHelper.cal_avatar_limit_drop_prob` 函数在 **246 条不同掉落规则**（武器、防具、家具配方、混沌异常物 [Chaos Deviation]）中，当掉落次数达到阈值（`half_num`）后，每次均按 $\text{prob} \times (1 - \text{half\_rate})^{\text{half\_times}}$ 对概率进行**指数级削减**，并在触及 `max_half_times` 阈值时骤降至 **`1e-06`（0.0001% —— 百万分之一）**。
   - 总计 **794** 条规则实施静默的每日/每小时/周期硬上限；游戏内没有任何界面向玩家披露这一指数衰减机制。

4. **EOMM 连败保护机制、3,114 个虚假玩家档案与 AI “机器人领地”（`matching_room_parameters_data.pyc`、`dummy_player_info_data.pyc`、`robot_territory_*`）：**
   - 匹配参数表明确配置了 **`rounds_consecutive_lose_triggered_protection`**（连续失败 1、2 或 4 场触发保护）与 **`time_trigger_for_robot_matching`**（等待 120 秒或 180 秒后**在玩家毫无察觉的情况下将其分配进人机对局**的计时器）。
   - `dummy_player_info_data.pyc` 与 `pvp_robot_name_lib.pyc` 内置了 **3,114 个欧服 / 3,105 个国服**虚假玩家档案；`game_common\utility.pyc` 中的 `check_uds_robot_name()` 函数会**禁止真实玩家选用这 3,114 个角色名**，从而防止隐藏机器人与真实玩家撞名。
   - 在掠夺区（RaidZone，`rust`）服务器中，系统会根据在线人数从 52 套预设领地模板中每隔 120 秒在地图上动态维持 **7 至 17 座伪装 AI “机器人领地”**。

5. **付费福袋 0.0003% 大奖概率、0% 死角诱饵转盘格，以及隐藏 23 级 VIP 体系 + 大数据商城推荐引擎（`military_supply_crate_*`、`turntable_lottery_*`、`charge_vip_param_data.pyc`、`MallBigDataHelper.pyc`）：**
   - 售价 100 星源的 `Black Friday / New Year / Carnival Special Lucky Bag` 福袋中，宣传的 `6,666 Crystgin` 奖励实际概率仅为 **`0.0003%`（333,333 分之 1）**，直接星源期望收益仅 **`10.07` 星源**。而 `Surprise Lucky Gift Box`（100 星源）有 **88.0% 的概率开出满减消费券**（需消费 `100–500` 星源），单套时装概率仅 **0.20%**（保底 `must_rare = 0`）。
   - `Starfire Wheel`（星火转盘，`100301`）的 8 格转盘中，2 个 S 级格子的总权重仅为 **`1.0%`**（每格 `0.50%`），而 C 级填充物高达 **`55%`**。在回归玩家升级转盘（`100102`）中，S 级奖励（`Lucky Crit`、`Treasure Vault Tier Upgrade`）虽出现在转盘配置表中，但其权重被设为 **`0`（0.000% 死角诱饵格）**。
   - 隐藏的 **23 级 VIP 累充阶梯**（`¥4` → `¥1,500,000` ≈ **\$207,000 USD**）与网易线上大数据推荐 API（`h73na-udataresys-extranet.nie.easebar.com/recommender/play`）采集 11 类独立的商城点击事件，并向 40 级及以上玩家每天推送**高达 1,000 次**定向购买弹窗（`notify_pay_recommend`）。

---

## 2. 向量 A：此前遗漏的抽卡、战令、活动转盘与重复转化陷阱

### A1. 另外 4 个辉光宝箱（Lightforge Crate）存在 67.4 倍早期抽取压制（`330001..330003`）
第一阶段已查明 26 个使用 `320001..320003` 规则的辉光宝箱。对全部 `lucky_draw_weight.pyc`（22 条规则）与 `lottery_new_pool_data.pyc`（1,050 行）进行全量扫描后，又发现 **4 个此前未统计的辉光宝箱**使用了 **`330001`、`330002`、`330003`** 规则（受压制的辉光宝箱总数增至 **30** 个）：

| 奖池 / 活动 | 宝箱名称（EN） | 规则 ID | 基础权重（`20004` 宝石） | 第 1 抽增量（`d1`） | **实际第 1 抽概率** | 官方公示（`activity_pop_window_desc`） | **差异倍数** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **16** | Youthful Glory | `330001` | `372 / 10,000` (`3.72%`) | **`-362`** | **`0.1038%`**（`10 / 9,638`） | `Lightforge Gem: 7.00%` (`APWD 900017`) | **低 67.4×** |
| **17** | Nightbloom Sect | `330002` | `744 / 19,951` (`3.73%`) | **`-724`** | **`0.1040%`**（`20 / 19,227`） | `Lightforge Gem: 7.00%` | **低 67.3×** |
| **29** | Rimecold Sovereign | `330003` | `372 / 10,000` (`3.72%`) | **`-362`** | **`0.1038%`**（`10 / 9,638`） | `Lightforge Gem: 7.00%` (`APWD 900029`) | **低 67.4×** |
| **31** | Scorching Craving | `330001` | `372 / 10,000` (`3.72%`) | **`-362`** | **`0.1038%`**（`10 / 9,638`） | `Lightforge Gem: 7.00%` (`APWD 900031`) | **低 67.4×** |

- **完整权重曲线（`330001` / `330003`，前 10 抽）：** `[-362, -341, -268, -216, -163, +25, +25, +25, +169, +169]` —— 第 20 抽触发 `+9,628` 硬保底。半价的前 5 抽全部处于严厉的负权重惩罚之下。

### A2. 组合盲盒（Combo Crate）次级大奖压制（`1600114`、`1600116`）与折损 80% 的重复转化机制
对 `lucky_draw_weight_group.pyc` 全部 6 条规则的扫描证实，除核心大奖外，**次级大奖同样在早期抽取中遭到压制**：
- **奖池 15（`Umbral Weaver`）— `Roentgen Reveal - KAM`（`rk=15002`，`item=15423008`）：**
  - 官方公示（`APWD 920014`）：*"This Crate includes: Midnight Weave Set (0.91%), **Roentgen Reveal - KAM (1.41%)**..."*
  - 实际数据表（`return_gift_box_pool_data.pyc` + `rule 1600114`）：基础权重 `10 / 1,790`（`0.559%`），**第 1–3 抽施加 `weight_change = -5`** → 有效权重 `5 / 1,780` = **`0.281%`**（**比公示的 `1.41%` 低 5.02 倍！**）。
- **奖池 19（`Stellar Rush`）— `Midnight Drift Set`（`rk=19002`，`item=37540375`）：**
  - 官方公示（`APWD 920019`）：*"**Midnight Drift Set (1.86%)**"*
  - 实际数据表（`rule 1600116`）：基础权重 `30 / 1,805`（`1.662%`），**第 1–10 抽施加 `weight_change = -5`** → **`25 / 1,795 = 1.393%`**（在同一第 1–20 抽区间内，核心大奖 `Neon Turbo` 则被锁定为 `0.000%`）。
- **隐藏重复（Duplicate）转化价值缩水：**
  - **辉光宝箱（`lottery_new_pool_data.pyc` 对比 `lottery_new_shop_data.pyc`）：** 在全部 976 个可匹配分解的奖池槽位中，**430 个槽位（44.1%）**的重复返还率恰好为 **`20.0%`**（商城售价为 **5 个辉光遗珍 [`20002`，Lightforge Relic]** 的常见贴纸/挂饰 —— 它们占全部抽取结果的 **83.7%–92.0%** —— 重复抽到时仅分解为 **1 个 Relic**，即 **80% 价值蒸发！**）。共有 **628 个槽位（64.3%）**的返还率**低于或等于商城售价的 `33.3%`**（`12.5%` 至 `33.3%`）；`100%` 全额返还仅适用于极稀有的 `is_treasure=1` 物品（330 个槽位）。
  - **组合盲盒重复返还（`return_gift_box_pool_data.pyc`）：** 重复抽到 `Neon Turbo`（`deduct_price=2,480` 星源）仅返还 **`33`** 枚碎片（`20005`），`Midnight Drift Set`（`1,080` 星源）仅返还 **`13`** 枚碎片，填充物品则仅返还 **`1–2`** 枚碎片。

### A3. 活动转盘（Turntable Roulette）：1% 的 S 级权重与升级转盘中的 **0.000% 死角诱饵格**
- **涉及数据表：** `turntable_lottery_pool_data.pyc`、`turntable_lottery_sub_pool_data.pyc`、`turntable_lottery_reward_data.pyc`、`turntable_lottery_special_effect_data.pyc`
- **星火转盘（`Starfire Wheel`，`sub_pool=100301`，`activity_id=3510801`）：**
  - 官方公示（`APWD 3510801`）：*"Reward Grades: There are four grades: S, A, B, and C. Guarantee System: After 20 total spins, you are guaranteed 1 Grade S reward."* —— **未公示任何概率百分比。**
  - 实际数据表：在视觉上 8 等分的转盘中（`reward_counts = [2, 2, 2, 2]`），实际权重分配为 **`reward_weights = [1, 14, 30, 55]`**：
    - 2 个 **S 级（Grade S）**格子（`Stardust Secret Crate S12 Legendary`、`Starfire Festival 5-5 Deviation Selection Pack`）：合计仅 **`1.0%`**（**单格 `0.50%`** —— 比视觉上 `1/8 = 12.5%` 的直觉低 **25 倍！**）。
    - 2 个 **C 级（Grade C）**填充格（`Mod Dust x500`、`Active Starchrom Crate`）：高达 **`55.0%`**（每格 `27.5%`）。B 级与 C 级合计占 **`85.0%`**。
- **回归玩家升级转盘（`activity_backflo_wheel`，`sub_pool=100102`）：**
  - 数据表定义为 `reward_tiers = [1, 2, 3, 4]` 且 `reward_weights = [0, 15, 36, 49]`。
  - 在 `turntable_lottery_reward_data.pyc` 中，**`10030`（`Lucky Crit`，`tier=1, is_special=1`）**与 **`10031`（`Treasure Vault Tier Upgrade`，`tier=1, is_special=1`）**两个奖励虽然仍归属 `pool_id = 100102` 并显示在转盘格子上，但因 **`weight = 0`（`0.000%`）** 而成为**永远无法抽中的视觉诱饵格**。

### A4. 付费福袋、蝶之使者（Butterfly's Emissary）`-5` 惩罚与战令星尘秘藏宝箱（Stardust Secret Crate）
对包含 56 个宝箱的 `military_supply_crate_data.pyc` + `military_supply_crate_drop_data.pyc` + `military_supply_crate_rare_reward_drop_config_data.pyc` 及 `MilitarySupplyCrateHelper.pyc` 的分析结果如下：

1. **付费福袋（`37570071 Black Friday`、`37570092 New Year`、`37570160 Carnival`、`37570177 Lightforge Lucky Bag` —— 售价：`100 Crystgin`）：**
   - 官方物品描述（`item_data.pyc`）：*"Open in your backpack to randomly receive one of the following rewards: **Lightforge Ingot ×10, Crystgin ×6,666**, Lightforge Ingot ×1, Crystgin ×66, Crystgin ×20, Crystgin ×10, Crystgin ×5, [100 Off 500] Shop Coupon, [50 Off 300] Shop Coupon."*（**未注明任何概率！**）
   - 实际数据表（`tot_weight = 1,000,000`）：
     - `Crystgin ×6,666`：**`3 / 1,000,000 = 0.0003%`**（**333,333 分之 1！**）
     - `Lightforge Ingot ×10`：**`10 / 1,000,000 = 0.0010%`**（**100,000 分之 1！**）
     - `Lightforge Ingot ×1`：`2.9987%`（`must_rare = 20`；在 `37570177` 中为 `1.9987%`）
     - `Crystgin ×5 / ×10 / ×20 / ×66`：分别为 `27% / 22% / 16% / 5%`（**70% 的结果远低于所支付的 100 星源，构成直接现金亏损！**）
     - 满减消费券（`[50 Off 300]`、`[100 Off 500]`）：**`27.0%`**（`16% + 11%`）。
     - **直接星源期望价值（EV）：** $6666 \times 3\cdot10^{-6} + 66\times 0.05 + 20\times 0.16 + 10\times 0.22 + 5\times 0.27 = \mathbf{10.07\text{ Crystgin}}$（投入 100 星源，直接期望回报率仅为 10.07%！）。
2. **`Surprise Lucky Gift Box`（`37570343`，售价：`100 Crystgin`，`must_rare = 0` —— 无保底！）：**
   - 物品说明将 3 套时装（`Royal Era Set`、`Cityscape Set`、`Mithril Traveler Set`）列在首位；但每套时装的实际概率仅为 **`0.20%`**（合计 `0.60%`），高达 **`88.0%`** 的产出是**需要额外消费 `100–500` 星源才能使用的商城满减券**（`[60 Off 100]` 占 27%、`[200 Off 500]` 占 27%、`[100 Off 200]` 占 17%、`[150 Off 300]` 占 17%）。
3. **`Butterfly's Emissary Crate I`（`37560002`）与 `II`（`37560017`）：**
   - 在 `military_supply_crate_rare_reward_drop_config_data.pyc` 中，针对 **`count = 0`（首次开启）施加了 `add_weight = -5`** 的惩罚（基础 `rare_w = 70` 被降为 `65`，概率由 `0.870%` 降至 `0.808%`；概率递增直到第 14 抽才开始生效）。
4. **战令 `Stardust Secret Crate`（星尘秘藏宝箱，S12、S13、S14、S15 — `38600132..135`、`37570186..189`、`37570294..297`、`37570323..326`）：**
   - **稀有（Rare，`20` 代币）：** **`80.0%`** 为基础材料/货币（仅 `Random Supply Crate` 就占 `45.0%`），主打异常物（Deviation）外观概率为 **`0.0150%`（6,667 分之 1！）**，且 **`must_rare = 0`（无保底！）**。
   - **史诗（Epic，`35` 代币）：** `60.0%` 为代币/货币，核心神话异常物外观概率为 **`0.1500%`（667 分之 1）**，且 **`must_rare = 0`（无保底！）**。
   - **传说（Legendary，`70` 代币）：** S12–S14 为 `2.50%` 且 **`must_rare = 0`**；直至 S15（`37570325`）才加入 40 抽保底（`R=1 / N=999,999` 触发器 + 普通奖池内 `2.50%`）。
   - **神话（Mythic，`100` 代币）：** `15.0%` 神话外观，`must_rare = 5`。
5. **`Skin Time Boxes`（`skin_time_box_info_data.pyc`，共 48 个宝箱）：** 公示的 `Permanent 2% / 7d 10% / 3d 27% / 1d 61%` 与表内权重（`[66, 330, 891, 2013]`，总权重 `3,300`）相符；但高达 **88%** 的抽取结果仅为 1–3 天的限时体验（`days=[45, 7, 3, 1]`，`max_days=45` 为永久转化阈值）。
6. **`Red Envelope Crystgin Rebate`（红包星源返利，`red_envelope_rebate_amount_data.pyc`）：** 在全部 5 个消费档位（`100` / `1,000` / `2,000` 星源）中，权重均为 **`(53, 45, 2)`**：**53%** 获得最低的 `15%` 返利，**45%** 获得 `30%` 返利，而大肆宣传的 **`75%` 返利概率仅为 `2.00%`**（期望平均返利仅 **`22.95%`**）。
7. **愿望机补充发现（`wish_prize_property_data.pyc`）：** 340 个奖励中有 **113 个**的内部真实 `grade` 与向玩家展示的 `show_grade` 不一致（例如内部 `grade=4` 而展示 `show_grade=3`，或 `grade=3` 而展示 `show_grade=2`）。

#### 字节码证据（向量 A — `MilitarySupplyCrateHelper.pyc` & `LotteryNewHelper.pyc`）
在 `game_common\helper\MilitarySupplyCrateHelper.pyc` 中，**`no_rare_loot_times`、`no_middle_loot_times`、`total_loot_times`、`rare_idx_get`** 字段全部被标记为 `SERVER_ONLY`，完全对玩家隐藏（第 126–198 行）：
```python
# game_common\helper\MilitarySupplyCrateHelper.pyc [line 20-30] (反汇编字节码)
class SingleMilitarySupplyCrateDef(CustomDict):
    Property('left_free_loot_times', 0, OWN_CLIENT, LOD_LOW, PER)
    Property('no_rare_loot_times',   0, SERVER_ONLY, LOD_LOW, PER)  # 保底计数器不向客户端下发
    Property('no_middle_loot_times', 0, SERVER_ONLY, LOD_LOW, PER)
    Property('total_loot_times',     0, SERVER_ONLY, LOD_LOW, PER)  # 累计抽取次数不向客户端下发
    Property('rare_idx_get', IntKeyIntValueDict, SERVER_ONLY, LOD_LOW, PER)
```

---

## 3. 向量 B：基于玩家画像 / 消费额 / 区域的差别待遇

### B1. 国服（`cn_pc`）与国际服（`eu_pc`、`na_pc`、`jp_pc`、`kr_pc`、`sea_pc`、`sa_pc`、`hmt_pc`）全量比对
在剔除 `game_common\data\<区域>\`（31 张表 × 7 个区域 + `root_na`）与 `client_data\<区域>\`（17 张表）中所有的 `_$S@TIDS$_` 翻译键噪声后，共确认 **21 张数据表存在实质性的数据或参数差异**：

| 数据表 / 系统 | 国服（`cn_pc`） | 国际服（`eu_pc` / `na_pc` / `jp` / `kr` / `sea`） | 差异 / 影响 |
| :--- | :---: | :---: | :--- |
| **`lucky_draw_logic_data.pyc`**（`draw_count`） | **`10` 抽** | **`5` 抽**（全部 7 个国际服区域！） | 国服抽奖次数/中奖名额为国际服的 **2.0×** |
| **`unit_exchange_shop_data.pyc`** | **637 件商品**（含 `tab 4202` + `4002`） | **627 件商品** | **10 件国服专属**兑换商品（含 S13/S14/S15 Stardust Secret Crate） |
| **`chat_gift_data.pyc`** | **13** 个聊天奖励活动 | **6** 个活动（国服 `+12` vs 欧服 `+5`） | 国服免费聊天口令福利活动数量为国际服的 2× |
| **`activity_config.pyc`** | `+6` 国服专属（`Treasure Room` 玩家间 C2C 交易市场、微信月度福利、生日礼遇） | `+4` 欧服专属（创作者计划、主机版反馈） | 国服拥有常态化月度奖励及玩家间交易市场 |
| **`magic_shop_data.pyc`**（`week_limit_num`） | `[7, 30]` | `[8, 30]` | 每周限购次数差异 |
| **`activity_gravity_params_data.pyc`** | `[100M, 250M, 460M, 700M]` | `[20M, 50M, 90M, 150M]` | 按服务器人口规模缩放的活动目标阈值 |

### B2. 真实货币定价的区域溢价（`recharge_data.pyc` & `recharge_stage_node_data.pyc`）
以 `1 USD = 7.25 CNY`、`1 EUR = 1.08 USD` 作为汇率基准，在全部 **175 个双币种定价 SKU** 中，相较国服，美服尤其是欧服（因 EUR = USD 1:1 强行等值定价惩罚）均遭到系统性溢价收费：

| SKU / 礼包 | 内容 | 国服（`CNY`） | 折合美元 | 美服（`USD`） | **美服溢价** | 欧服（`EUR`） | **欧服溢价（以美元计）** |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `h73.yj6` | 60 星源（Crystgin） | ¥6 | \$0.83 | \$0.99 | **+19.6%** | €0.99 (\$1.07) | **+29.2%** |
| `h73.yj30` / `h73.qyk` | 330 星源 / Meta Pass | ¥30 | \$4.14 | \$4.99 | **+20.6%** | €4.99 (\$5.39) | **+30.2%** |
| `h73.yj98` | 1,090 星源 | ¥98 | \$13.52 | \$14.99 | **+10.9%** | €14.99 (\$16.19) | **+19.8%** |
| **`h73.yj98.x90`** *(9 折)* | **1,090 星源** | **¥88** *(已打折！)* | \$12.14 | **\$14.99** *(无折扣！)* | **+23.5%** | **€14.99** *(无折扣！)* | **+33.4%** |
| `h73.yj198` | 2,280 星源 | ¥198 | \$27.31 | \$29.99 | **+9.8%** | €29.99 (\$32.39) | **+18.6%** |
| **`h73.yj198.x85`** *(85 折)* | **2,280 星源** | **¥168** *(已打折！)* | \$23.17 | **\$29.99** *(无折扣！)* | **+29.4%** | **€29.99** *(无折扣！)* | **+39.8%** |
| `h73.yj648` | 7,880 星源 | ¥648 | \$89.38 | \$99.99 | **+11.9%** | €99.99 (\$107.99) | **+20.8%** |
| `h73.bp168` | 战令典藏版（Battle Pass Luxurious） | ¥158 | \$21.79 | \$23.99 | **+10.1%** | €23.99 (\$25.91) | **+18.9%** |
| `h73.bp100` | 战令直升（Battle Pass Level Up） | ¥90 | \$12.41 | \$13.99 | **+12.7%** | €13.99 (\$15.11) | **+21.7%** |
| **累充里程碑 `10009`** | **最高档累充奖励** | **¥5,000** | **\$689.66** | **\$769.99** | **+11.6%** | **€769.99 (\$831.59)** | **+20.6%（多付 \$142！）** |

### B3. 依赖账号状态与消费额的代码分支
对全部 4,564 个逻辑模块（`game_common\*`、`entities\*`、`helper\*`、`ui\*`）扫描后得出：
- **抽卡 / 宝箱权重中的消费额/VIP 分支（客观阴性结论）：** 在客户端共享字节码（`ReturnLotteryHelper.pyc`、`LotteryNewHelper.pyc`、`NoReturnLotteryHelper.pyc`、`WishHelper.pyc`）中，**未发现**直接根据 `total_pay` 或 `vip_level` 修改抽卡权重的逻辑（服务端私有代码不存在于客户端中；但在客户端共享层，抽卡权重仅与保底抽次计数器 `guarantee_dict` 挂钩）。
- **已证实的账号状态定向调控：**
  1. **新玩家掉落替换（`DropHelper.get_new_player_replace_item_dict` + `unit_die_drop_data.pyc`）：** 在 5 个掉落 ID（`1200401..1200404`、`1200717`）中，新玩家的 **`20001`（辉光铸锭 / Lightforge Ingot）会被替换为 `(37900112, 1)`**，**`20002`（辉光遗珍 / Lightforge Relic）会被替换为 `(1001, 266/388 电池 [Energy Link])`**。
  2. **回归玩家 2× 概率加成（`activity_deviation_data.pyc`，`id=2200043`）：** 常规基础概率为 `base_rate = 10`，而回归玩家可获得 **`returning_add_rate = +10`**（总计 `20` —— **2.0× 概率！**，`new_player_define = 20`）。
  3. **回归玩家专属转盘（`ReturningHelper.pyc` + `turntable_lottery_pool_data[1004]`）：** 根据离线天数（`lost_days`、`account_history_online_times`）阈值触发专属 `backflow` 回归转盘与奖励。
  4. **隐藏 23 级 VIP 消费门槛（`charge_vip_param_data.pyc` + `SysStoreHelper.check_store_goods_vip_lv_limit`）：** 游戏界面完全隐藏了 `VIP 0 (¥4)` → `VIP 22 (¥1,500,000 ≈ $207,000 USD)` 的累充等级体系，但代码可通过 `get_avatar_vip_level` 控制商城商品的购买权限（`vip_limit`）。

---

## 4. 向量 C：商城、虚假折扣与动态定价暗黑模式（Dark Patterns）

### C1. `store_data.pyc` 与 `store_single_item_price_data.pyc`：886 例虚假 / 永久划线价
对 `game_common\data\store_data.pyc`（1,931 件商城商品）与 `store_single_item_price_data.pyc`（478 件单品定价）的完整时间戳审计如下：

| 类别 | 检出商品数 | 占比 | 具体证据示例（`good_id` / `item_id`） |
| :--- | :---: | :---: | :--- |
| **1. 从未以原价售卖（`rate_start <= enable_start` 且 `rate_end >= enable_end`）** | **372 件** | 占折扣商品的 **51.7%** | `100100026 Aerial Set`（`2,280 → 1,280`，售卖与折扣期均为 `2025-11-18..2026-11-25` = **372 天**）；`100100057 Whimsical Night Set`（`1,280 → 880`，**379 天**）；`100100083 Golden Years Set`（`1,280 → 780`，**379 天**）；`100100089 Plushie Party Set`（`1,280 → 1,080`，**393 天**） |
| **2. 永久 / 无终止日 / 超 365 天的“折扣”** | **263 件** | 占折扣商品的 **36.5%** | `100100004 Furutaka Demeanor Set`（`1,280 → 1,080`，**499 天**）；`100100040 Blackfire Skull Set`（`580 → 60`，`-89.7%`，**470 天**）；`100100001 Shadow Panther Set`（`2,280 → 1,780`，**381 天**）；`100100002 Punk Puppy Set`（`1,280 → 1,089`，**392 天**） |
| **虚假 / 永久折扣总计（`store_data.pyc`）** | **635 / 720** | **88.2%** | 余下商品中另有 17 件持续 180–365 天（`Lightforge Ingot x40`：`6,700 → 4,880`，**315 天**）；仅 68 件 ≤180 天 |
| **3. 无时间戳的永久划线价（`store_single_item_price_data.pyc`）** | **251 / 478** | **52.5%** | 甚至不存在时间戳字段：`11022248 Weapon Charm: Floral`（`160 → 10`，**`-93.8%`**）；`32550564 Wooden Record Player`（`110 → 10`，**`-90.9%`**）；`31032022 Purple Lightning`（`1,280 → 320`，**`-75.0%`**）；`84100129 Stellar Mew-verse Hat`（`4,200 → 1,280`，**`-69.5%`**） |
| **4. 持续超 1 年的战令“Flash Sale”（`battle_pass_discount_data.pyc`）** | **6 / 6 赛季** | **100.0%** | 全部 6 个赛季（`100001..150001`）均打着 **"Luxurious Edition Flash Sale — 10% off"** 旗号持续生效 **372.0 – 450.4 天** |

### C2. 愿望集市 / 神秘商店（Wish Bazaar / Magic Shop）个性化随机折扣倾斜（`magic_shop_random_data.pyc`）
官方界面说明（*"random limited-time discounts"*，`magic_shop_data.pyc`）隐瞒了各档折扣的真实权重：
- **第 1–4 赛季（`sum=145`）：** 最高的 **70% 折扣（3 折，`0.3`，`is_lucky=1`）**概率仅为 **`5.52%`**（`8/145`）；相反，力度最弱的 **20% 折扣（8 折，`0.8`）**与 **25% 折扣（75 折，`0.75`）**合计权重高达 **`67.59%`**（`41.38% + 26.21%`），占据绝对主导。
- **第 6 赛季（`sum=118`）：** 70% 折扣进一步下调至 **`5.08%`**（`6/118`），而 20%+25% 低幅折扣的合计占比则上升至 **`68.65%`**（`47.46% + 21.19%`）。

### C3. 网易线上大数据个性化商城引擎与随等级攀升的弹窗施压机制
对 `helper\MallBigDataHelper.pyc`、`helper\ShoppingMallLog.pyc`、`entities\clientavatar_members\impSysStore.pyc` 与 `game_common\data\mall_scene_recommend_params.pyc` 的字节码分析揭示：
- **生产环境 API 端点：**
  - 国际服：`POST https://h73na-udataresys-extranet.nie.easebar.com/recommender/play`（`app=h73na`，硬编码令牌：`[REDACTED_BIGDATA_TOKEN_GLOBAL]`）
  - 国服：`POST https://h73-udataresys-extranet.nie.netease.com/recommender/play`（`app=h73`，硬编码令牌：`[REDACTED_BIGDATA_TOKEN_CN]`）
- **4 个线上 AI 推荐模型：** `MallHotBannerRecommond`（热门横幅排序）、`MallCommodity`（商品推荐）、`MallNewItem`（新品展位排序）、`MallBuildRecemmond`（建造/家具礼包推荐）。
- **按角色等级递增的每日付费弹窗频率（`mall_scene_recommend_params.pyc` + `impSysStore.check_can_show_time`）：**
  ```python
  # entities\clientavatar_members\impSysStore.pyc -> check_can_show_time [反汇编字节码]
  # mall_scene_recommend_params['recommend_frequency_level']['dict'] = {5: 3, 20: 10, 40: 1000, 50: 1000}
  max_show_time = 0
  for key, value in max_show_time_dict.items():
      if self.level >= key:
          max_show_time = value
  if cur_show_time < max_show_time:
      UIUtils.set_avatar_ui_setting('PanelBubbleMallRecommend', setting_key, cur_show_time + 1)
      return True
  return False
  ```
  - 5–19 级：每日 **3** 次定向购买弹窗（`notify_pay_recommend`）
  - 20–39 级：每日 **10** 次弹窗
  - **40 级及以上：** 每日 **1,000** 次弹窗（事实上构成无上限高频推销！）

---

## 5. 向量 D：游戏内掉落限制、异常物（Deviation）概率与 EOMM / 机器人操控

### D1. 隐藏指数级掉落削减（`prob → 1e-06`）与 794 条静默周期上限
`game_common\drop\DropHelper.pyc` 中 `cal_avatar_limit_drop_prob(drop_record, drop_conf)` 函数的反汇编 Python 3.11 字节码逻辑如下：

```python
# game_common\drop\DropHelper.pyc -> cal_avatar_limit_drop_prob [line 451] (逐行字节码还原)
def cal_avatar_limit_drop_prob(drop_record, drop_conf):
    prob = 1.0 * drop_conf['prob'] / drop_conf['prob_base']
    this_time = drop_record.tot_num + 1
    is_last_win = (drop_record.last_succ > 0) and (drop_record.last_succ == drop_record.tot_num)
    if is_last_win and (drop_record.last_succ2 + 1 != drop_record.last_succ) and drop_conf['double_rate']:
        prob = 1.0 * drop_conf['double_rate'] / drop_conf['prob_base']
    else:
        # 隐藏指数级衰减（EXPONENTIAL DECAY / SOFT-CAP）
        if this_time <= drop_record.half_till:
            if 'max_half_times' in drop_conf and drop_record.half_times >= drop_conf['max_half_times']:
                prob = 1e-06                                           # 0.0001%（百万分之一！）
            else:
                prob *= (1 - drop_conf['half_rate']) ** drop_record.half_times
        # 连续失败（continuous_fail_num）后的隐藏“bless”保底补偿曲线
        if drop_conf['bless_times'] != 0 and continuous_fail_num >= drop_conf['bless_times']:
            if drop_conf.get('max_bless_times', 0) > 0 and (continuous_fail_num - bless_times) >= drop_conf['max_bless_times']:
                prob = 1.0
            else:
                prob *= (1 + drop_conf['bless_rate']) ** (continuous_fail_num - bless_times + 1)
    return min(1.0 * drop_conf['max_rate'] / drop_conf['prob_base'], prob)
```

该算法在 `game_common\data\gift_player_drop_rule_data.pyc`（共 **1,102 条规则**）上的实际影响包括：
- **246 条规则启用了指数级概率衰减（`half_rate > 0`）：**
  - **武器掉落（`rule=110001`，ACS12/SN700 等）：** 每日掉落 5 次后，后续每次掉落衰减 **`30%`**（`half_rate=0.3`），每日硬上限 = **`6`**。
  - **防具掉落（`rule=110011`，Agent Set 等）：** 掉落 5 次后每次**减半 `50%`**（`half_rate=0.5`），每日硬上限 = **`10`**。
  - **家具配方（`rule=110021`）：** 掉落 5 次后衰减 **`20%`**，每日硬上限 = **`10`**（`rule=110031` 墙面/地板配方每日硬上限 = **`15`**）。
  - **混沌异常物（Chaos Code Deviation，`120108..120111` — Extradimensional Cat `0.1%`、Pyro Dino `0.5%`、Snowsprite `1.0%`、Mr. Wish `5.0%`）：** 掉落 10 次后每次**减半 `50%`**（`half_rate=0.5`，`max_half_times=10..16` → 最终骤降至 **`0.0001%`**），每日硬上限 = **`5`**。
  - **重力潮汐外观（Gravity Tide，`150211/150213`）：** 掉落 4 次后每次**减半 `50%`**，硬上限 = **`15`**。
- **794 条规则存在静默周期上限（`cycle_num`）：** 例如 `The Digby Boy`（`rule=110052`：每 30 分钟最多掉落 2 次，基础概率 `10%`）；`Artisan's Touch`（`110053`：每 240 分钟最多掉落 2 次）；此外 `unit_die_drop_data.pyc` 中还包含 **7 项账号级每日/每周上限**（`account_limit_num = 1..50`），`unit_die_drop_group_data[104]` 则设置了每周 15 次的账号上限。

### D2. 稀有 / 高等级异常物（Deviation）收容成功率（`abnormal_capture_rate_data.pyc`）
不同等级/阶位差（`delta = -4 .. +2`）对应的收容失败与逃脱数学模型如下：

| 阶位差（`delta`） | 初始概率（`init_rate`） | 第 1–4 次尝试成功率（`settlement_rate1..4`） | 最大尝试次数 | 保底次数（`must_succeed_num`） | **4 次尝试全部失败（逃脱）概率** |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`-4`** | **`0.2%`** | `0.5% → 1.0% → 3.0% → 6.0%` | 4 | `99` *(形同虚设)* | **`89.82%`** |
| **`-3`** | **`0.5%`** | `1.0% → 3.0% → 6.0% → 10.0%` | 4 | `99` *(形同虚设)* | **`81.22%`** |
| **`-2`** | **`1.0%`** | `5.0% → 8.0% → 10.0% → 15.0%` | 4 | `99` *(形同虚设)* | **`66.86%`** |
| `0` | `20.0%` | `40.0% → 60.0% → 80.0% → 90.0%` | 4 | `99` | `0.48%` |
| `+2` | `70.0%` | `80.0% → 100.0%` | 2 | `2` | `0.00%` |

- 此外，`ModDataHelper.get_mod_v2_shiny_probability()` 读取默认异色（Shiny）模组概率为 `0.3`（配合 `mod2_flash_pity_range`）；`gift_player_drop_rule_data` 中的稀有异常物掉落（`110075..110079`、`110242`、`119127..119229`）则以 **`0.01%`（10,000 分之 1）** 的基础概率起跳，再通过 `bless` 曲线逐步递增。

### D3. EOMM 连败保护、隐藏人机大厅与伪装 AI “机器人领地”
1. **EOMM 与隐藏机器人匹配（`game_common\data\matching_room_parameters_data.pyc`）：**
   - **模式 `610001040`（`match_type=3`）：** `rounds_consecutive_lose_triggered_protection = 1`（**仅输 1 场即触发**连败保护！），`score_default = 800`。
   - **异常物竞技场（Deviation Arena，`1311001..1311005`，`match_type=2`）：** `rounds_consecutive_lose_triggered_protection = 2`（2 连败触发保护），`time_trigger_for_robot_matching = 180`（**排队 180 秒后静默匹配机器人对手**），`time_trigger_for_matching_interval_expansion = 3` 秒，`score_default = 1200`。
   - **排位 / 赛季模式（`1315002`，`match_type=4`）：** `rounds_consecutive_lose_triggered_protection = 4`（4 连败触发保护），`time_trigger_for_robot_matching = 120`（**排队 120 秒后静默匹配机器人对手**），`score_default = 800`。
   - 客户端界面仅提示 *"Searching for suitable opponents..."*（`后台匹配中，正在为你寻找合适的对手···`），对机器人分配与连败保护机制绝口不提。
2. **3,114 个虚假玩家档案与防重名隔离机制（`dummy_player_info_data.pyc`、`pvp_robot_name_lib.pyc`、`game_common\utility.pyc`）：**
   - 欧服（`eu_pc`）内置了 **3,114** 个（1,590 名男性 + 1,524 名女性，如 `Tenboy`、`CapMicious`、`Frerash`、`Zayorright`、`PXXester`、`SirAllPR`）、国服（`cn_pc`）内置了 **3,105** 个高度拟真的虚假玩家档案。
   - `game_common\utility.pyc` 中的 **`check_uds_robot_name(char_name)`** 函数会禁止真实玩家使用这 3,114 个角色名：
     ```python
     # game_common\utility.pyc -> check_uds_robot_name [line 807] (反汇编字节码)
     def check_uds_robot_name(char_name):
         for name_list in DataMgr.common_data('pvp_robot_name_lib').values():
             if char_name in name_list['name_list']:
                 return False   # 真实玩家无法注册该名称 -> 保护机器人身份不暴露
         return True
     ```
3. **掠夺区（RaidZone，`rust`）服务器中的伪装 AI “机器人领地”（`robot_territory_*` + `SeasonHelper.get_rust_server_robot_territory_conf_id`）：**
   - `robot_territory_type_data.pyc` 中内置了 **52 套预设玩家领地模板**（分 4 个档次：`11001`、`21001`、`31001`、`41001`）。
   - `robot_territory_refresh_data.pyc` 数据表依据开服时长（`1–12 小时`、`12–24 小时`、`24–48 小时`、`48–72 小时`、`72–120 小时`、`120–999 小时`）与在线人数（`0–20`、`20–50`、`50–120`、`120–200`、`200–999`），每隔 **120 秒**（`robot_territory_const_data.pyc`：`refresh_interval=120`）在地图上动态维持 **7 至 17 座伪装 AI 领地**。

---

## 6. 向量 E：后台遥测、硬件指纹与数据采集审计

对全部 4,564 个客户端脚本进行静态扫描，共检出 **95 个外部域名**、**74 个富遥测/SDK 采集器**以及 **267 个 DRPF 上报函数**：

### E1. 采集的系统、硬件与身份数据清单（静态字节码盘点）

| 类别 | 客户端模块 / 函数 | 采集的具体字段与系统 API | 目标端点 |
| :--- | :--- | :--- | :--- |
| **登录前与游戏内硬件指纹** | `patch\patch_utils\patch_drpf.pyc`、`pre_patch_drpf.pyc`、`unisdk_helper\gamereleated_members\impDrpf.pyc`（`flash_base_drpf_common_info`、`_get_pc_c_block_info`） | `mac_addr`、`udid`、`first_device_id`、`unisdk_deviceid`、`transid`、`imei`、`oaid`、**`caid`**（中国广告协会互联网广告标识 —— 替代 IDFA 的持久化设备指纹）、`device_model`、`adapter_id`（GPU PCI ID）、`driver_version`、`cpu_model`、`gpu_model`、`manufacturer`、`is_laptop`、`os_name`、`os_ver`、`device_width/height`、`shader_cache_version`、`is_emulator`、`is_root`、`wired_network`，以及通过 **`kernel32.GetDiskFreeSpaceExW("C:\\")`** 读取 C 盘总容量与可用空间 | `https://drpf-{id}.proxima.nie.easebar.com` / `.netease.com` |
| **工作室 / 搬砖农场设备黑名单** | `impDrpf._check_studio_device_blacklist` + `client_const.STUDIO_DEVICE_RULES` | 交叉匹配 CPU/GPU/品牌/型号/分辨率关键词，并以 **`is_suspected_studio_device`** 标记上报 | DRPF |
| **网络、地理位置与账号关联** | `impDrpf.flash_player_drpf_common_info`、`impDrpf._drpf_common`、`impNet.pyc` | 公网 IPv4（`ip`）、公网 IPv6（`ipv6`）、`tzname`、`country_code`、`prepatch_region_info`、运营商 ISP（`SDC_LOG_APP_ISP`）、`STEAM_ID`、`hostid`、`player_uid`、`username`、`create_time`、**`vip`（`get_vip`）**、`grade`、`socket.gethostname()` | `https://who.nie.easebar.com/`、`probe.easebar.com`、DRPF |
| **Windows 注册表（Registry）访问** | `unisdk_helper\CommonSDKManager.pyc` | 以 `KEY_ALL_ACCESS` 权限调用 `winreg.OpenKey(HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run", 0, KEY_ALL_ACCESS)` 枚举全部开机自启项（`EnumValue`）并清理旧版 AppsFlyer 持久化追踪键值（`AF_counter_*`、`AF_uuid_*`），同时在本地 `Documents\` 目录写入 `AF_COUNTER_FILE_TEMP`、`DEVICE_ID_FILE_TEMP`、`TICKTOK_ACTIVE_FLAG` 文件 | 本地注册表与 AppsFlyer |
| **11 步商城行为漏斗追踪（Funnel）** | `helper\ShoppingMallLog.pyc`、`helper\MallBigDataHelper.pyc`、`helper\CharmUdsDataHelper.pyc` | 完整记录商城页签点击、页面滑动、商品点击、打开购买确认框、在确认框中切换选项及完成支付的全部环节（`add_click_tab_log`、`shop_goods_shelf_log`、`add_click_goods_item_log`、`add_open_buy_confirm_log`、`add_confirm_check_buy_log`、`success_buy_confirm_log`），并作为 `ItemRec` / `mall_buy_recommend_info` 上报 | `h73na-udataresys-extranet.nie.easebar.com/recommender/play`、DRPF |
| **多广告归因与性能 / 反作弊 SDK** | `AppsflyerReporter.pyc`、`TwitchReporter.pyc`、`TiktokHelper.pyc`、`impPerformanceCollector.pyc`、`impJankTrace.pyc`、`impFaceDetect.pyc` | 5 家广告归因网络（`AD_CHANNEL_APPSFLYER`、`FACEBOOK`、`FIREBASE`、`GAMESIGHT`、`GOOGLE`）、电池状态、帧耗时、反作弊遥测、截图/照片上传模块（`fp.ps.easebar.com`）、`NtUniSdkFaceDetect.dll` | `acsdk.gameyw.easebar.com`、`applog.matrix.easebar.com`、`sigma-performance-h73na.proxima.nie.easebar.com`、`sigma-janktrace-h73na.proxima.nie.easebar.com` |

---

## 7. 向量 F：官方游戏内公示与真实数学模型对照总表

| # | 系统 | 游戏内官方公示（英文原文） | 代码 / 数据表实情 | 具体偏差 / 差距 |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **辉光宝箱奖池 16/17/29/31** | *"1) Lightforge Gem: 7.00%"* (`APWD 900017/29/31`) | `330001..330003`：第 1 抽 `10/9,638 = 0.1038%` | **低 67.4×**（第 1 抽） |
| 2 | **组合盲盒奖池 15（`Umbral Weaver`）** | *"Roentgen Reveal - KAM (1.41%)"* (`APWD 920014`) | `1600114`：第 1–3 抽 `5/1,780 = 0.281%` | **低 5.02×**（第 1–3 抽） |
| 3 | **组合盲盒奖池 19（`Stellar Rush`）** | *"Midnight Drift Set (1.86%)"* (`APWD 920019`) | `1600116`：第 1–10 抽 `25/1,795 = 1.393%` | **低 1.34×**（第 1–10 抽） |
| 4 | **星火转盘（`Starfire Wheel`，`100301`）** | *"Four grades: S, A, B, and C"*（视觉 8 等分；**无**概率说明） | `reward_weights = [1, 14, 30, 55]`（S = `1%`，C = `55%`） | 比视觉 `25%` 认知**低 25×** |
| 5 | **回归升级转盘（`100102`）** | S 级 `Lucky Crit` / `Upgrade` 陈列在转盘上 | `reward_weights = [0, 15, 36, 49]`（`tier=1` = **`0`**） | **0.000%**（不可能抽中的死角格） |
| 6 | **付费福袋（`37570071/092/160`）** | *"Randomly receive: Ingot ×10, Crystgin ×6,666..."*（**无**概率说明） | `6,666 Crystgin = 0.0003%`（1/333,333）；现金期望 EV = `10.07` | **100 星源 → 10.07 期望（亏损 90%）** |
| 7 | **Surprise Lucky Gift Box (`37570343`)** | 首列展示 3 套时装（**无**概率说明、**无**保底） | 每套时装 `0.20%`，满减消费券高达 **`88.0%`** | 消费券概率为单套时装的 **440×** |
| 8 | **红包返利（Red Envelope Rebate）** | *"Up to 75% rebate"* | `15%`（`53%`）、`30%`（`45%`）、`75%`（**`2%`**）；期望 EV = `22.95%` | 平均返利比宣传上限**低 3.27×** |
| 9 | **神秘商店 / 愿望集市（Magic Shop / Wish Bazaar）** | *"Random limited-time discounts"* | `70%` 折扣仅 `5.08%–5.52%`；`20%–25%` 折扣高达 **`67.6%–68.6%`** | 低幅折扣权重为高幅折扣的 **12–13×** |
| 10 | **商城折扣（`store_data`）** | 高价划线“原价”标签 | **635 / 720（88.2%）**从未原价售卖或持续超 365 天 | **88.2% 为虚假/永久参考价** |
| 11 | **战令“Flash Sale”** | *"Luxurious Edition Flash Sale — 10% off"* | **6 / 6 赛季**全部持续生效 **372–450.4 天** | 持续时长为赛季周期的 **6–7×** |
| 12 | **区域公平性（国服 vs 国际服）** | **未公示**任何区域概率或抽奖次数差异 | `draw_count` 国服 `10` vs 国际服 `5`；欧服定价 `+15%–39.8%` | **2× 抽奖次数 & 高达 +40% 欧服溢价** |
| 13 | **大世界 / 副本掉落** | **未公示**任何指数级掉落衰减机制 | **246 条规则**按 `prob *= (1-half_rate)^n → 0.0001%` 衰减 | **1,000–100,000×** 静默掉率骤降 |
| 14 | **PvP / 竞技场匹配** | *"Searching for suitable opponents..."* | 1/2/4 连败保护、120–180 秒切机器人、3,114 个虚假档案 | **未披露的 EOMM 与隐藏机器人** |

---

## 8. 消费者权益、法律与技术影响分析

> [!CAUTION]
> **非法律意见：** 以下分析基于静态客户端数据识别 **潜在的消费者透明度顾虑及合规风险点**。这 **不构成法律上的违规认定**。任何正式法律评估需要独立的合格法律顾问，并依赖本离线存档范围之外的活体证据（服务端行为、历史定价日志、网络流量等）。历史定价局限性见 [unverified_claims.md](../phase3/unverified_claims.md) (TEST 3)。

1. **潜在虚假参考价 / 划线折扣顾虑（欧盟《综合指令》EU Omnibus Directive 2019/2161、美国 FTC 16 CFR Part 233、土耳其《第 6502 号消费者保护法》第 61 条及《商业广告条例》第 14 条）：**
   - 根据欧盟《综合指令》（第 6a 条）以及土耳其《商业广告与不公平商业行为条例》，任何促销折扣商品所标注的划线“原价”必须是**过去 30 天内实际执行过的最低售价**。
   - `store_data.pyc` 中有 **372 件商品在整个上架售卖周期内 100% 处于打折状态**、`store_single_item_price_data.pyc` 中有 **251 件商品在无时间戳的情况下永久打折**，且**连续 6 个赛季全部贴着持续 372–450 天的“Flash Sale”标签**，这**在“误导性价格比较 / 虚假紧迫感（false urgency）”条款下引发潜在合规顾虑**。要确定前 30 天内是否真曾提供更低价格，需要历史实时定价日志（见 [unverified_claims.md](../phase3/unverified_claims.md) TEST 3）。
2. **缺失与潜在误导性的随机抽取 / 宝箱概率公示（欧盟《不公平商业行为指令》UCPD 附件 I、美国 FTC 法案第 5 条、PEGI / ESRB / 中国文化和旅游部概率公示规定）：**
   - 辉光宝箱奖池 `16/17/29/31` 公示 `7.00%` 而第 1 抽实际仅为 **`0.1038%`（低 67.4×）**，组合盲盒奖池 15 公示 `1.41%` 而实际仅为 **`0.281%`（低 5.02×）**，升级转盘（`100102`）中保留 **`0.000%` 权重的死角诱饵格**，以及售价 100 星源的付费福袋（`37570071`、`37570343`）对 **`0.0003%`** 的真实概率只字不提，上述做法**引发关于信息不对称与隐藏权重操纵的问题**，可能扭曲消费者决策。
3. **数据最小化、用户画像与个人数据保护合规风险（欧盟 GDPR 第 5、6、22 条及土耳其《第 6698 号个人数据保护法》KVKK 第 4、5、10 条）：**
   - 甚至在玩家登录之前（`patch_drpf.pyc`）便采集 `MAC`、`UDID`、`CAID`、`OAID`、GPU PCI ID、`C:\` 磁盘容量（`GetDiskFreeSpaceExW`）、公网 IPv4/IPv6 与 `STEAM_ID` + `VIP` 消费等级，以 `KEY_ALL_ACCESS` 权限扫描 `HKCU\...\CurrentVersion\Run` 注册表项，并将 11 步商城点击漏斗传输至网易线上机器学习推荐引擎（`udataresys`）及 5 家外部广告网络，在明示同意与数据最小化原则下**存在潜在合规风险**。

---

## 9. 独立复现验证说明

本报告中的所有数值发现与字节码证据均可在任意本地《七日世界》（Once Human）Steam 安装环境中通过单条命令复现验证：

```powershell
python "<ARCHIVE_ROOT>\once_human_audit_part2\verify_all_findings_part2.py"
```

- 原始机器可读证据转储文件：[audit_evidence_part2.json](../../../data/json/phase2_evidence.json)
- 独立验证脚本：[verify_all_findings_part2.py](../../../verify/verify_all.py)
- 审计进度日志：`audit_progress.log`
