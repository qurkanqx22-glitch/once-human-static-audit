# 《七日世界》（Once Human）宝箱 / 抽卡概率与权重审计（静态分析报告）

> [!IMPORTANT]
> **方法论与范围：** 本分析**完全以离线（静态）方式**基于本地 Steam 安装目录中的文件（`ONCE_HUMAN.exe`、`script.npk` 与 `Documents/script.npk`，均位于 `Steam/steamapps/common/Once Human/`）开展，未对运行中的游戏进程、内存或反作弊保护实施任何干预。
>
> 在网易 NeoX 架构中，`game_common\data\*` 与 `game_common\lottery\*` / `game_common\wish\*` 模块构成服务端与客户端共享的数据和计算层。线上抽奖在服务端执行；本报告对客户端内置的官方 `game_common` 数据表、Python 3.11 字节码逻辑与游戏内概率公示文本进行了逐字比对。

---

## 执行摘要：“20 个账号反复抽出相同物品”并非巧合

我们对官方数据表（`bindict`）及共享抽奖算法（`ReturnLotteryHelper.pyc`、`LotteryHelper.pyc`、`WishHelper.pyc`）的审计表明，在四套不同的宝箱/抽奖系统中，**早期抽取的奖励概率均被刻意压制，甚至被彻底归零（0.000%）**：

| 系统 | 游戏内公示（`activity_pop_window_desc`） | 实际数据表 / 代码行为（`game_common`） | 早期抽取影响 |
| :--- | :--- | :--- | :--- |
| **组合盲盒（Combo Crate：Surprise Blind Box — 奖池 19：Stellar Rush）** | `Neon Turbo (0.87%)`，首次购买享折扣；**无**锁定提示 | `base_weight=5`，`weight_rule_1=1600115` → 第 1–20 抽 `weight_change = -5`（`max(5-5, 0) = 0`） | **前 20 抽为 0.000%**（数学上不可能抽出） |
| **组合盲盒（Combo Crate — 奖池 11、12、13、15、17、18）** | 核心大奖 `0.91% – 2.26%`，首次购买享折扣；**无**锁定提示 | `base_weight=5`，`weight_rule_1=1600111/112/113` → 第 1–3 抽 `weight_change = -5` | **前 3 抽为 0.000%**（首批折扣抽取中不可能抽出） |
| **辉光宝箱（Lightforge Loot Crate，26+ 个付费宝箱）** | `Lightforge Gem: 7.00%`，前 10 抽半价；**无**动态惩罚提示 | `base_weight=3720/100000`（`3.72%`），`weight_rule=320001..320003` → 第 1–5 抽施加 `-3617 .. -1627` 权重惩罚 | **第 1 抽为 0.107%**（比公示的 `7.00%` **低 65 倍**）；前 10 次半价抽取的累计出货率仅为 **`24.65%`**，而非 `51.6%` |
| **不放回递进盲盒（No-Return Step-Up Blind Box — 奖池 1–16）** | 价格递增（`20 → 1680`）的不放回盲盒 | 核心大奖权重 `0.28%–0.85%`，2 件廉价填充物品占比 `56.6%–68.4%` | 核心大奖在**最后一个盲盒**才抽出的概率为 **`78.0% – 80.2%`**（最后 2 个盲盒合计 `90.5% – 93.1%`） |
| **愿望机（Wish Machine — 20 孔打地鼠棋盘）** | 20 孔棋盘视觉呈现（营造等概率 `1/20 = 5%` 观感） | `wish_probability_data.pyc` + `WishHelper.rand_prize_grade_type` 分档加权 | 第 1 抽金色蓝图概率为 **`0.50%`** 而非 `5.0%`（4 金奖池中为 **`0.71%`** 而非 `20%`） |

---

## 1. 最关键发现：组合盲盒（Combo Crate）前 3 抽与前 20 抽存在 **0.000%** 硬锁定（Hard Lockout）

### 1.1. 源字节码（`game_common\lottery\ReturnLotteryHelper.pyc`）
从 `ReturnLotteryHelper.pyc` 反汇编还原的实际权重计算函数如下：

```python
def get_weight_group_change(rule_id, n):
    if rule_id <= 0:
        return 0
    data = DataMgr.common_data('lucky_draw_weight_group')
    group_ids = data.get('id_to_group_ids', {}).get('id_to_group_ids', {}).get(rule_id, ())
    for group_id in group_ids:
        row = data.get(rule_id * 1000 + group_id, {})
        draw_range = row.get('draw_range', ())
        if len(draw_range) >= 2 and draw_range[0] <= n <= draw_range[1]:
            return row.get('weight_change', 0)
    return 0

def calc_dynamic_weight(reward_key, guarantee_dict, disabled_marks):
    cfg = get_reward_data(reward_key)
    weight = cfg.get('weight', 1)
    pity_marks = cfg.get('pity_mark', ())
    if not pity_marks or (disabled_marks and pity_marks[0] in disabled_marks):
        return max(weight, 0)
    n = guarantee_dict.get(pity_marks[0], 0) + 1
    weight += get_weight_group_change(cfg.get('weight_rule_1', 0), n)
    weight += get_weight_list_change(cfg.get('weight_rule_2', 0), n)
    return max(weight, 0)
```

### 1.2. 数据表证据（`return_gift_box_pool_data.pyc` + `lucky_draw_weight_group.pyc`）
在全部 7 个付费组合盲盒（Combo Crate）奖池中，核心大奖的基础权重均为 `5`，而 `lucky_draw_weight_group` 数据表在早期抽取阶段施加 **`weight_change = -5`**，导致 `max(5 + (-5), 0) = 0`：

| 奖池 ID | 宝箱名称（EN） | 核心大奖 | 游戏内公示（`activity_pop_window_desc`） | 基础权重 | 规则 ID | **0.000% 锁定抽次** | 第 1–10 抽累计概率 | 第 1–20 抽累计概率 |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **19** | **Combo Crate: Stellar Rush** | **Neon Turbo** (`31031022`) | **0.87%** | `5 / 1805` (`0.28%`) | `1600115` | **第 1 – 20 抽（共 20 抽！）** | **0.00%** | **0.00%** |
| **11** | Combo Crate: Mirror Knight | Prism Mirror Set (`37540324`) | **1.41%** | `5 / 1785` (`0.28%`) | `1600111` | **第 1 – 3 抽** | 2.33% | 5.56% |
| **12** | Combo Crate: Veil of Moon | Veil of Moon (`84600085`) | **2.26%** | `5 / 1785` (`0.28%`) | `1600111` | **第 1 – 3 抽** | 2.33% | 5.56% |
| **13** | Combo Crate: Bonebound | Bonebound Set (`37540353`) | **1.90%** | `5 / 1985` (`0.25%`) | `1600112` | **第 1 – 3 抽** | 2.10% | 5.01% |
| **15** | Combo Crate: Midnight Weave | Midnight Weave Set (`37540269`) | **0.91%** | `5 / 1790` (`0.28%`) | `1600113` | **第 1 – 3 抽** | 2.32% | 5.54% |
| **17** | Combo Crate: Poem of Binding | Poem of Binding Set (`37540370`) | **1.70%** | `5 / 1785` (`0.28%`) | `1600111` | **第 1 – 3 抽** | 2.33% | 5.56% |
| **18** | Combo Crate: Midnight Fairytale | Midnight Fairytale Set (`37540372`) | **1.31%** | `5 / 1785` (`0.28%`) | `1600111` | **第 1 – 3 抽** | 2.33% | 5.56% |

> [!WARNING]
> **游戏内公示文本（`ID 920019` — Stellar Rush，英文原文）：**
> - *"Your first purchase of Crate Draw Tickets comes with a discount."*
> - *"Each opening grants 1 random reward, including Crate Cosmetics and Crate Fragments."*
> - *"The current Crate includes: **Neon Turbo (0.87%)**, Midnight Drift Set (1.86%)..."*
>
> 公示文本中**只字未提 `Neon Turbo` 在前 20 抽的掉落概率为 0.000%**，也未说明次级大奖 `Midnight Drift Set`（规则 `1600116`）在前 10 抽会受到 `-5` 的权重惩罚。此外，奖池 11、12 与 18 拥有完全相同的基础权重（`5/1785`）、完全相同的权重规则（`1600111`）以及相同的 80 抽保底机制，但在界面上却分别公示了 `1.41%`、`2.26%` 和 `1.31%` 三个彼此矛盾的概率数值。

---

## 2. 辉光宝箱（Lightforge Loot Crate）：前 5 抽高达 65 倍的隐藏概率压制（`weight_rule = 320001..320003`）

在 **26 个不同的辉光宝箱（Lightforge Loot Crate）** 活动中（例如 `Forsaken Wings` [Act 60]、`Party Boing!` [Act 59]、`Lightforge Legacy` [Act 53]，以及 Act 16、17、29、31、34、36、38–42、44–49、51–55、57–60）：

- 游戏内概率公示表（`ID 900060`、`900059`、`900053`）：
  - **"1) Lightforge Gem: 7.00%"**（辉光宝石：7.00%）
  - **"The first 10 Lightforge Ingot purchases will be at half price."**（前 10 次购买辉光铸锭享半价优惠）
  - *"A Lightforge Gem is guaranteed every 20 crate openings."*（每开启 20 次宝箱保底获得 1 颗辉光宝石）
- 然而在 `lottery_new_pool_data.pyc` 中，`Lightforge Gem`（`item_id = 20004`）的基础权重被定义为 `3720 / 100000`（`3.72%`），并且还会叠加 `lucky_draw_weight.pyc` 中的 `rule_id = 320003` 动态权重曲线：

| 抽次序数（`n`） | `weight_list` 增量 | 有效权重 | **实际单抽概率** | 与公示（`7.00%`）差异 | 累计出货概率 | 若按固定 `7.00%` 计算 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **-3,617** | 103 | **0.107%** | **低 65.4×** | 0.11% | 7.00% |
| **2** | **-3,412** | 308 | **0.319%** | **低 21.9×** | 0.43% | 13.51% |
| **3** | **-2,685** | 1,035 | **1.064%** | **低 6.6×** | 1.48% | 19.56% |
| **4** | **-2,159** | 1,561 | **1.595%** | **低 4.4×** | 3.06% | 25.20% |
| **5** | **-1,627** | 2,093 | **2.128%** | **低 3.3×** | **5.12%** | **30.43%** |
| 6–8 | +247 | 3,967 | 3.957% | 低 1.8× | 15.94%（第 8 抽） | 44.04% |
| 9–10 | +1,689 | 5,409 | 5.319% | 低 1.3× | **24.65%**（第 10 抽） | **51.60%** |
| 12–15 | +6,475 | 10,195 | 9.575% | +1.4× | 52.30%（第 15 抽） | 66.33% |
| 16–18 | +10,370 | 14,090 | 12.766% | +1.8× | 68.34%（第 18 抽） | 72.93% |
| 19 | +13,129 | 16,849 | 14.894% | +2.1× | 73.05% | 74.82% |
| 20 | +96,280（保底） | 保底 | 100.000% | 硬保底（Hard Pity） | 100.00% | 100.00% |

### 数学结论
- 该 20 抽循环的**长期数学期望**被刻意校准为 $E[N] = 14.386$ 抽 → $1 / E[N] = 6.95\% \approx 7.00\%$。
- 但在**半价的前 10 抽内**，玩家颗粒无收（未获得任何辉光宝石）的概率高达 **`75.35%`**（若按恒定 `7.00%` 概率计算，该比例仅为 `48.4%`）。这条权重曲线使前 10 次折扣抽取几乎空手而归，从而迫使玩家继续投入全价的第 11–20 抽。
- **同档位内的隐藏权重差异：** 例如在 `Party Boing!`（Act 59）中，界面标注 *"Gold Ultra Item: 0.04% — Includes: Gurgle Express, Void Wings Skin: Wildlands Cutie"*；而实际上，`Gurgle Express` 的真实概率仅为 **`0.008%`**（`8/100,000`，即 12,500 分之 1），另一件奖励的概率则为 `0.030%`（两者相差 3.75×）。与之相反，最廉价的 5–7 件填充物品（贴纸/挂饰）占据了整个奖池 **`83.7% – 92.0%`** 的概率（在第 1 抽由于辉光宝石被压制，填充物占比更是高达 **`86.9%`**）。

---

## 3. 不放回递进盲盒（No-Return Step-Up Blind Box，`no_return_lottery_*`）：每 5 名玩家中有 4 人在最后一个盲盒才拿到大奖

针对不放回价格递增盲盒（`no_return_lottery_pool_data.pyc` + `no_return_lottery_box_data.pyc`）的精确动态规划（exact DP）计算结果如下：

| 盲盒 ID | 盲盒名称 | 阶梯价格（星源 / Crystgin） | 总价 | 第 1 抽大奖概率 | **最后一抽才出大奖概率** | **最后 2 抽内出大奖概率** | 期望成本 |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | Newbie Blind Box (`Purple Lightning`) | `[0, 0, 20, 60, 120, 320]` | 520 | 0.85% | **77.98%**（第 6 抽） | **92.26%** | 437（84.1%） |
| **2** | YaoGuang / Moon (`84600069`) | `[20, 60, 120, 240, 360, 480, 780, 1680]` | 3,740 | 0.45% | **79.96%**（第 8 抽） | **90.95%** | 3,291（88.0%） |
| **5** | Flying Tour (`86000118`) | `[20, 60, 100, 160, 300, 480, 680, 1680]` | 3,480 | 0.45% | **79.33%**（第 8 抽） | **90.52%** | 3,029（87.0%） |
| **16** | Nailoong (`Spirited Nailoong`) | `[20, 60, 100, 160, 320, 480, 980, 1560]` | 3,680 | 0.28% | **80.17%**（第 8 抽） | **93.08%** | 3,277（89.1%） |

- 在 **Newbie Blind Box** 赠送的“2 次免费抽取”中，仅 2 件廉价填充物品就合计占据了 **`68.38%`**（`34.19% + 34.19%`）的权重；高达 **`97.96%`** 的新账号无法在前 2 次免费抽取中获得核心大奖，只会反复抽到相同的 2–4 件填充物品。

---

## 4. 愿望机（Wish Machine，`wish_probability_data.pyc` + `WishHelper.rand_prize_grade_type`）：20 个孔位并非等概率

游戏界面呈现的是一个 20 孔打地鼠棋盘；但实际上，`WishHelper.rand_prize_grade_type` 每次抽取都会从 `wish_probability_data.pyc` 数据表中读取**随抽次剧烈失衡的动态权重**（基于 50,000 次完整代码复现模拟）：

| 愿望机奖池（`lib`） | 金色奖励数量 | 公平棋盘（第 1 抽） | **实际第 1 抽概率** | 前 5 抽累计（公平：25% / 68%） | 前 10 抽累计（公平：50%） | 平均出货抽数（公平：10.5） |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **201** | 1 / 20 | 5.0% | **0.50%**（低 10×） | **5.35%** | **20.50%** | **14.13 / 20** |
| **101** | 1 / 20 | 5.0% | **0.62%**（低 8×） | **5.93%** | **27.51%** | **13.28 / 20** |
| **102 / 202** | 4 / 20 | 20.0% | **0.71%**（低 28×） | **12.78%** | **61.95%** | **9.33 / 20** |

---

## 5. 补充技术发现

1. **经典抽奖（`lottery_data.pyc` / `lottery_group_data.pyc` / `LotteryHelper.pyc`）：**
   - `get_first_N_must_show` 函数会按照 **100% 固定顺序**在首次抽取中直接发放 `free_must_items` 字段中的指定物品（`(121, 127)` 与 `(102, 103, 104)`）。
   - `lottery_group_data[1_5]`（`5级特质`）配置了 `back_num = (3, 3)` 规则：距离上次掉落不足 3 抽时（`lgap_num < 3`），高档位的全部概率会被直接转移至低档位（`group 3`），形成 **0% 冷却锁定**。
2. **区域差异（`lucky_draw_logic_data.pyc`）：**
   - `cn_pc`（国服客户端）配置为 `draw_count: 10`，而 `eu_pc`、`jp_pc`、`kr_pc`、`sea_pc`、`sa_pc`（国际服）版本均被定义为 `draw_count: 5`。
3. **验证脚本（可复现证据）：**
   - `bindict` 解码器（已通过 Ghidra 对 `ONCE_HUMAN.exe` [`Steam/steamapps/common/Once Human/ONCE_HUMAN.exe`] 中的 `0x1404ccf4c` / `0x1404ccbc4` 函数验证）：`bindict_decoder.py`
   - 字节码反汇编器（基于网易定制 Python 3.11 操作码表 `opcode.pyc`）：`dis_lottery.py`
   - 完整数学验证与动态规划（DP）计算：`audit_part4_math.py`
   - 英文游戏内公示文本提取与愿望机模拟：`audit_en_exact.py` & `audit_part6_en_and_wish.py`

---

## 6. 重要法律与科学说明
- 上述所有发现均提取自**客户端安装包中官方分发的 `game_common` 数据表及共享代码**。
- 为向消费者权益保护机构及公众提供线上服务端确系按此表运行的**确凿实证依据**，下一步应基于社区收集的抽卡记录（draw history）数据，通过**二项检验 / 卡方假设检验（Binomial / Chi-Square hypothesis test）**重点验证以下两点：
  1. **Combo Crate: Stellar Rush（奖池 19）**在前 20 抽中是否完全没有出现任何 `Neon Turbo` 掉落记录；
  2. **辉光宝箱（Lightforge Loot Crate）**在前 5 抽中的 `Lightforge Gem` 实际出货率是否维持在 `~1.0%` 左右而非公示的 `7.00%`（例如，在辉光宝箱前 5 抽仅需 200 抽样本量，即可在 `p < 0.0001` 的显著性水平下拒绝 `7.00%` 的原假设）。
