# 方法论、证据分级与可复现性规范

**语言 / Languages:** [English](METHODOLOGY.md) | **简体中文** | [返回档案首页](README.zh-CN.md)

---

## 1. 核心研究原则

本独立审计严格遵循以下五项工程与学术规范：

1. **100% 离线静态分析：** 所有结论均仅源自对本地正版 Steam 安装文件（`ONCE_HUMAN.exe`、`script.npk`、`Documents/script.npk` 及本地 PE/DLL 元数据）的只读解析。全程未附加任何运行中的游戏进程、未读取内存、未注入 Hook、未拦截加密通信，也未接触反作弊模块（`SecureEngineSDK64.dll`）。
2. **不做有罪推定：** 报告以同等篇幅公开对玩家不利的未披露机制/代码缺陷，以及证明公平或对玩家有利的发现（如 `52/52` 商城异常物皮肤零数值、`84.4%` CAT1 礼包按比例公平分摊、`32` 个折扣礼包偏向玩家过度抵扣、`p ≥ 9` 交易税整除低于 `12%`）。
3. **显式证据分级：** 每一条结论均强制标注 `E1`、`E2` 或 `E3` 等级，严格区分确定性字节码/数据表事实、条件化数学模型以及服务端未知假设。
4. **不可篡改的自我纠偏记录：** 在对第 3 阶段独立复核中发现 10 项计算偏差或过度表述（`C01–C10`）后，我们**没有**悄悄覆盖旧报告，而是完整发布了[第 3 阶段 10 项纠偏报告](docs/zh-CN/phase3_corrections/corrections_report.md)，并在原第 3 阶段归档文档顶部加注醒目勘误横幅。
5. **一键冷复现：** 任何研究者均可直接运行 [verify/verify_all.py](verify/verify_all.py)，不依赖任何预解压文件，从本地 Steam 客户端冷提取并验证全部核心结论。

---

## 2. 审计目标版本与加密指纹（SHA-256）

以下哈希值直接采集自受审 PC Steam 客户端（Steam AppID `2139460`，发布标签 `tag version[1.68.5]`）：

| 文件 | 大小（字节） | SHA-256 | 说明 |
| :--- | ---: | :--- | :--- |
| `ONCE_HUMAN.exe` | `122,424,840` | `a8c25789a9c38414ca0c2d21d63211ad9df64c30ec6ae86972c5c30b94d97f58` | 内嵌 256 KiB ZSTD 字典（魔数 `37a430ec6bc74a6a`） |
| `script.npk`（基础归档） | `375,099,404` | `1f56130cc09ae359df794db3281ad53ea15e08a42fa8a824f3e5d92dde2a0aa5` | `101,807` 条目（含 `100,932` 个 `.pyc` 模块） |
| `Documents/script.npk`（第 3 阶段快照） | `95,946,618` | `3e14b370bdbe11edb6a479f94e5697bd35093c4ee354f637206fd3b183dd7b94` | `2,342` 个 `.pyc` 模块（补丁包 `2464723`） |
| `Documents/script.npk`（第 4 阶段实时补丁） | `96,075,654` | `114083c7ec8b1ed67c796e2fa7eb17a4d10b896eb033503bf327841271420749` | `2,352` 个 `.pyc` 模块（`+129,036 B`，与第 3 阶段 `99.66%` 字节一致） |

**覆盖范围透明说明（[C10](docs/zh-CN/phase3_corrections/corrections_report.md)）：** 第 2–3 阶段共解码并审计了 `11,832` 个核心 `.pyc` 模块（第 2 阶段 `9,929` 个 + 第 3 阶段无重叠新增 `1,903` 个，占合并归档总计 `100,972` 个 `.pyc` 条目的 `11.72%`，完整覆盖业务逻辑、`game_common/data`、`client_data`、`ui`、`unisdk_helper` 及全部 7 大区服分支）。未解压的 `89,140` 个模块主要为场景/地图/动画/界面布局资源。第 4 阶段进一步对实时补丁中全部 `2,352` 个 `.pyc` 执行了 100% 全量字节/CRC 差异比对。

---

## 3. 离线解码与验证技术流水线

1. **归档解析（`verify/npk_extract.js`）：**
   - 解析网易 NeoX `.npk` 索引表与尾部 `NXFN` UTF-8 文件名表。
   - 通过魔数 `37 a4 30 ec 6b c7 4a 6a` 从 `ONCE_HUMAN.exe` 定位并读取 262,144 字节 ZSTD 字典。
   - 调用 Node.js 内置 `zlib.zstdDecompressSync`（标志 `4`/`5`）或 `zlib.inflateSync`（标志 `1`/`2`）定向解压目标模块。
2. **字节码与 BinDict 解析（`verify/oh_decoder.py`）：**
   - **NeoX `BinDict` 解码器：** 纯 Python 解析数据 `.pyc` 中嵌入的紧凑二进制字典（ULEB128 头部、字符串池、结构定义与类型标签）。
   - **Python 3.11 乱序操作码读取器：** 通过自定义 `MarshalReader` 与映射表读取代码对象、常量、符号名及反汇编流，全程不执行任何不可信字节码。
3. **精确数学建模与蒙特卡洛交叉验证：**
   - **精确组合 / 吸收马尔可夫链动态规划（DP）：** 用于无放回递进盲盒、`SkinTimeBox`（`E[N] = 17.4749`）、辉光宝箱 20 抽周期期望（`E[N] = 14.386`）、CAT1 礼包全子集枚举及异常物无放回 Wallenius DP。
   - **固定种子蒙特卡洛模拟（`N = 50,000 – 200,000`）：** 用于独立交叉验证解析公式，并给出精确的 `95%` Wilson / 正态置信区间。

---

## 4. 证据等级标准

| 等级 | 定义 | 可证明什么 | 不能证明什么 |
| :--- | :--- | :--- | :--- |
| **`E1_PROVEN_STATIC`** | 直接提取自官方客户端 `BinDict` 数据表与 Python 3.11 字节码，经数学验证且可通过 `verify_all.py` 冷复现。 | 已发布客户端与 `game_common` 共享层中确切存在的数值、公式、分支逻辑、硬编码标志与算法缺陷。 | 无法单独证明线上服务器是否通过热更新覆盖了某项配置，或某过期活动池当前是否在商城展示。 |
| **`E2_MODEL_CONDITIONED`** | 在 `E1` 确凿公式之上，基于明确公开的价格/行为分布假设运行的解析模型与固定种子蒙特卡洛结果。 | 在给定分布情景下（如 `p ∈ {2..8}` 堆叠或均匀拥有子集）的精确经济/概率后果。 | 真实玩家的线上成交价分布与实际单品持有比例属于服务端遥测数据，无法静态观测。 |
| **`E3_HYPOTHESIS_SERVER`** | 依赖客户端归档中不存在的 `DataMgr.server_data(...)` 服务端专属表、线上商城上下架开关、闭源 C++ DLL 内部行为或实时合规状态。 | 清晰界定的假设与静态分析边界。 | **绝不作为既定事实宣称。** 需结合实时抓包、线上抽样或官方披露方可定论。 |

---

## 5. 明确的静态分析边界

尽管网易 NeoX 架构中 `game_common/` 为客户端与服务端共享逻辑层（静态保真度极高），**线上裁决权始终在服务器端**。离线静态分析无法证明以下五类事项：
1. 仅驻留服务端的 `DataMgr.server_data(...)` 表内容（如 `drop_rule`、`deviation_skill_ctl_data`、`deviation_skill_pool_data`、`deviation_skill_pool_upgrade_data`）。
2. 通过 `helper/HotfixHelper.pyc`（`replace_func`、`update_data`）在运行时动态下发的内存热修补丁。
3. 闭源 C++ 模块 `NtUniSdkBase.dll` 在接收 `unisdk.DRPF(...)` 后的原生字段裁剪或上报过滤逻辑。
4. 折扣期已过商品（`rate_end_time` 到期）当前在实时商城中是恢复原价售卖还是直接下架，以及 `P_pay <= 0` 时服务端的下限保护逻辑。
5. 法律层面的合规结论（如 GDPR / CCPA 下 EULA/CMP 弹窗同意机制的有效性），这需要实时网络审计与法律评估。

完整的未证实主张清单详见 [docs/zh-CN/phase3/unverified_claims.md](docs/zh-CN/phase3/unverified_claims.md)。

---

## 6. 脱敏、版权（DMCA）与安全卫生规范

发布前，整个档案已通过 [verify/check_archive_hygiene.py](verify/check_archive_hygiene.py) 的自动化审查：
- **零专有二进制与反汇编转储：** 不分发任何 `.npk`、`.pyc`、`.dll`、`.exe` 或完整反汇编文本（`*_dis.txt`）。
- **零个人隐私信息（PII）：** 彻底清除所有本地磁盘路径、Windows 用户名、SteamID 及本地文件协议链接。
- **内嵌令牌脱敏：** 静态分析中发现的硬编码推荐接口令牌与签名密钥统一替换为 `[REDACTED_BIGDATA_TOKEN_GLOBAL]`、`[REDACTED_BIGDATA_TOKEN_CN]` 与 `[REDACTED_SIGN_TOKEN]`。
- **跨语言数值一致性：** 脚本自动核对英文、简体中文与土耳其语源文档之间的文件结构及核心数字锚点，确保翻译零失真。
