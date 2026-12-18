# 七日世界（ONCE HUMAN）— 玩家数据流、A/B 测试与第三方 SDK 清单（测试 4、向量 M & N）

> [!WARNING]
> **勘误 / 修订说明（透明度记录）：** 本文档为第 3 阶段研究的原始历史快照。在报告公开发布前进行的独立复核中，共有 **10 项内容进行了勘误或澄清**（例如：`SkinTimeBox` 期望成本由 `21.23 → 17.47` 箱；真实的 CAT1 虚高礼包由 `19 → 3` 个独立礼包 + 第 4 阶段的 `7` 个凑单陷阱；交易行（Market Center）由 `13% → 12%` 交易税 + `1%` 可退还押金；`794` 条规则的 MECE 互斥完备拆解；`impPrivacy` 的 iOS 适用范围；以及 `11,832 / 100,972` 的覆盖率比例）。
> 如需获取最新且最终核定的修正指标，请先参阅 **[第 3 阶段勘误报告](../phase3_corrections/corrections_report.md)** 与 **[第 4 阶段（第一阶段）报告](../phase4/04_phase4_stage1_report.md)**。出于研究透明度要求，本原始报告予以保留归档，未作删除。


> [!IMPORTANT]
> **静态证据边界：** 本地安装目录中存在某个 DLL 或函数，本身并不能单独证明其在所有地区与每次会话中都会主动外传数据。下文分析明确区分了“从 Python 字节码直至网络调用均可确证的完整链路”与“进入原生 C++ DLL（`NtUniSdkBase.dll`、`NtUniSdkAdsEventReporter.dll`）后在静态层面不可追踪的边界”。

## 1. 端到端玩家数据流向图

```mermaid
flowchart TD
  OS["Windows OS / Win32 API (GetDiskFreeSpaceExW, GPU, CPU, MAC, IP)"] --> DrpfBase["impDrpf._get_base_drpf_common_info()"]
  Steam["Steamworks / UniSDK (STEAM_ID, player_uid, hostid, ISP)"] --> DrpfPlayer["impDrpf._get_player_drpf_common_info()"]
  DrpfBase --> DrpfCommon["impDrpf._drpf_common() (except_keys / include_keys)"]
  DrpfPlayer --> DrpfCommon
  DrpfCommon --> ChanDrpf["ChannelBase.channel_drpf() -> json.dumps() -> unisdk.DRPF()"]
  ChanDrpf --> NativeNet["[原生 C++ 边界] NtUniSdkBase.dll -> https://drpf-{gameid}.proxima.nie.easebar.com"]
  ShopUI["商城事件"] --> MallLog["ShoppingMallLog.send_recommend_log() (7 字段白名单)"]
  MallLog --> DrpfCommon
  ShopUI --> BigData["MallBigDataHelper._create_request() -> POST https://h73na-udataresys-extranet.nie.easebar.com/recommender/play"]
  PayEvent["首次启动 / 会话 / 内购"] --> AF["AppsFlyerReporter._send_request() (limit_ad_tracking=False, 无 PC 同意门控)"]
  AF --> AFEnd["HTTPS POST https://events.appsflyer.com/v1.0/s2s/..."]
  TwitchEv["主播 / 推广活动事件"] --> TwitchRep["TwitchReporter.do_report() -> curl.async_http_post"]
  TwitchRep --> AFKEnd["https://api.thisisafk.com/partners/events"]
```

## 2. 测试 4 — 按个人数据类别划分的 6 阶段传输链（§17）

| 数据类别 | 1. 数据源（Data Source） | 2. 采集器（Collector） | 3. 序列化器（Serializer） | 4. 载荷字段（Payload） | 5. 网络请求（Network Request） | 6. 目标端点 / 边界 |
|---|---|---|---|---|---|---|
| MAC 地址与设备标识符（UDID/IMEI/OAID/CAID） | UniSDK 设备属性 + 系统网络适配器 | `impDrpf._get_base_drpf_common_info()` | `ChannelBase.channel_drpf()` -> `json.dumps(ensure_ascii=False)` | `mac_addr, udid, first_device_id, imei, oaid, caid`（*FPS 日志中经 `FPS_EXCEPT_KEYS` 排除*） | `unisdk.DRPF(json_str)` | `https://drpf-{gameid}.proxima.nie.{easebar|netease}.com`（**原生 C++ 边界**） |
| 公网 IP（IPv4/IPv6）与 ISP | UniSDK `USER_IP` / 网络查询 | `impDrpf._get_base/player_drpf_common_info()` & `AppsFlyerReporter` | `json.dumps` | `ip, ipv6, isp`（DRPF）及 `ip`（AppsFlyer） | `unisdk.DRPF()` & `AppsFlyerReporter._send_request()` | DRPF（**原生边界**）+ **`https://events.appsflyer.com/v1.0/s2s/...`（完整 Python HTTP 证实）** |
| 硬件信息（GPU、CPU、`C:\` 磁盘空间、工作室设备检测） | Win32 `GetDiskFreeSpaceExW`、DX/GPU 驱动 | `impDrpf._get_base_drpf_common_info()` & `AppsFlyerReporter._gpu_name` | `json.dumps` | `gpu, gpu_driver, cpu, disk_free, is_suspected_studio_device`；AF：`device_model=_gpu_name` | `unisdk.DRPF()` & `AppsFlyerReporter._send_request()` | DRPF + **`events.appsflyer.com`** |
| SteamID 与账号/角色标识 | `steam_api64.dll` / UniSDK `STEAM_ID` | `impDrpf._get_player_drpf_common_info()` | `json.dumps` | `steam_id, player_uid, hostid, role_level, vip, role_name, create_time` | `unisdk.DRPF(json_str)` | DRPF（**原生边界**） |
| 内购与消费收入（`af_revenue`） | 游戏内 IAP / 商城交易事件 | `AppsFlyerReporter.report_event()` | `json.dumps` + `_mx_hmac_sha256` | `device_ids, request_id, device_os_version, device_model, limit_ad_tracking=False, ip, ua, af_currency, af_revenue, event_name` | 异步 HTTPS POST（Python） | **`https://events.appsflyer.com/v1.0/s2s/inapp/app/...`（完整证实）** |
| 商城点击与推荐遥测 | 商城 UI（`ShoppingMallLog`） | `impDrpf.mall_buy_recommend_info()` | `json.dumps`（**仅限 7+3 字段白名单**） | `sence_id, item_id, state, us_index, org_buy_item_id, server, role_id, type, project, source` | `unisdk.DRPF()` + `SimpleAsyncHTTPClient2` | DRPF + **`https://h73na-udataresys-extranet.nie.easebar.com/recommender/play`** |
| Twitch / 主播推广归因 | 推广活动 / 账号事件 | `TwitchReporter.do_report()` | `json.dumps` | `request_id, streamer (uid), event, campaign, game="Once Human", username, currency="USD", value=1000` | `curl.async_http_post()` | **`https://api.thisisafk.com/partners/events`（完整证实）** |

## 3. 向量 M — A/B 测试、远程配置、热更新与玩家分群（§24）

全量扫描了 `11,832` 个 `.pyc` 模块，共在 **`356`** 个模块中检出实验、灰度发布（gray-release）、热更（hotfix）、推荐或玩家分群引用，并将其清晰划分为“技术基础设施”与“经济个性化”两大类：

- **基础设施 / 技术灰度发布 / 热更新（`159` 个模块）：** 包括 `BINDICT_MMAP_GRAY_STATE`、`pyl_gray_state`、`mbs/common/entity_decl_hotfix.pyc`，尤其是 **`helper/HotfixHelper.pyc`**。
  - **免版本更新动态修改代码与数据证据（`helper/HotfixHelper.pyc`）：** 包含 `replace_func`、`replace_func_code`、`update_data`、`update_data_batch`、`del_data`、`update_data_attr`、`update_data_multi_attr`、`del_data_attr`、`reload_data`（`__hotfix_data__`）等函数。客户端无需下载新的 `.exe` 或 `.npk` 补丁，即可在运行时直接替换 Python 函数实现及只读数据表内容。
- **推荐与 UDS / A/B 基础设施（`5` 个模块）：** `helper/MallBigDataHelper.pyc`（`https://h73na-udataresys-extranet.nie.easebar.com/recommender/play`）、`helper/CharmUdsDataHelper.pyc`（通过 MD5 签名 + nonce 请求 UDS 收藏/排序查询）。
- **商业化定向礼包 / 回流与新手分群（`42` 个模块）：** 面向新手（`new_player_replace_dict`）、回流玩家（`reflux`/`return_lottery`）以及弹窗礼包（`pop_gift`）的目标分群逻辑。
- **关键边界说明（§24）：** 特性开关或 `HotfixHelper` 基础设施的存在，本身**并不证明**其被用于对不同玩家实施差异化定价或暗改抽卡概率。服务端实时下发的热更载荷与 `udataresys` 排序权重均无法通过静态分析观测。

## 4. 向量 N — 完整第三方 SDK 与本地 DLL 清单（§25，10 项必填字段）

共盘点本地安装目录中的 **`208`** 个二进制/配置文件，以及 `ReadMe_UniSDK.txt` 列出的 **`19`** 个网易 UniSDK 组件。其中特别证实：**`impPrivacy.pyc`** 模块在 Windows PC 上会直接输出 `get_privacy_status is only useful for ios`，导致非 iOS 平台的隐私状态查询失效；且 **`AppsFlyerReporter._send_request`** 函数硬编码写入了 **`limit_ad_tracking = False`**。

| 1. SDK / 类别 | 2. 版本 | 3. 本地模块路径 | 4. 读取的数据类型 | 5. 调用函数 | 6. 通信域名 | 7. 数据传输链 | 8. 权限 / 同意机制 | 9. 第三方归属关系 | 10. 静态分析边界 |
|---|---|---|---|---|---|---|---|---|---|
| **NetEase UniSDK Base & DRPF**（分析 / 登录 / 计费） | `v3.8.0.0` | `NtUniSdkBase.dll`, `unisdk_helper/gamereleated_members/impDrpf.pyc`, `ChannelBase.pyc` | MAC、UDID、IMEI/OAID/CAID、IPv4/6、GPU/CPU、`C:\` 磁盘、SteamID、ISP、VIP、角色等级 | `impDrpf._drpf_common`, `SocialPlatform.channel_drpf`, `ChannelBase.channel_drpf` | `drpf-*.proxima.nie.easebar.com`, `*.netease.com` | Python `json.dumps` -> `unisdk.DRPF()` -> `NtUniSdkBase.dll` | `impPrivacy` 在 PC 端仅限 iOS；EULA/WebView（`NtUniSdkProtocol.dll v1.2.6`） | 第一方发行商（网易 / Starry Studio / Exptional Global） | `unisdk.DRPF()` 之后的原生 HTTP 报文体与字段裁剪不可见 |
| **AppsFlyer S2S**（广告 / 归因） | `S2S v1.0` + `NtUniSdkAdsEventReporter.dll v1.0.4.0` | `unisdk_helper/platform_manager/AppsflyerReporter.pyc`, `NtUniSdkAdsEventReporter.dll` | `device_ids`（本地文件）、`_gpu_name`、`_ip`、`af_revenue`、`af_currency`、`event_name`、模拟 Steam/PC UA | `AppsFlyerReporter.af_first_open_request`, `af_session_request`, `report_event`, `_send_request` | `events.appsflyer.com` | Python dict（`limit_ad_tracking=False`）-> HMAC-SHA256 -> HTTPS POST | **`_need_report()` 仅校验 `_white_channels`；无 PC 端用户同意门控** | 第三方广告归因服务商（AppsFlyer Ltd.） | 线上 `_white_channels` 配置在 Steam 国际服是否激活需动态测试验证 |
| **Twitch / AFK Partner**（归因 / 社交） | 自定义 Python 客户端 | `unisdk_helper/platform_manager/TwitchReporter.pyc`, `impTwitchRivals.pyc` | `uid`（主播）、`username`、`event_name`、`currency="USD"`、`value=1000` | `TwitchReporter.do_report` | `api.thisisafk.com` | Python `json.dumps` -> `curl.async_http_post` | 无直接用户同意检查（由推广活动/事件触发） | 第三方主播/KOL 归因合作方（AFK） | 线上具体哪些事件会触发 `do_report` 取决于服务端活动配置 |
| **TikTok / ByteDance USDK**（归因 / 社交） | 自定义辅助模块 | `game_common/helper/TiktokHelper.pyc` | 带签名载荷（`hmac_sha256`、`base64_encode`、`nonce`） | `TiktokHelper.build_sign_header`, `get_payload` | `usdk.dailygn.com` | Python 签名生成器 -> HTTP（视调用方而定） | 客户端中无独立授权门控 | 第三方（字节跳动 / TikTok） | Steam 国际服客户端中的实际调用频率在静态层面不确定 |
| **Pharos**（性能 / 网络路由） | `v3.18.2.0` | `pharos.dll`, `NtUniSdkPharos.dll`, `net/PharosManager.pyc`, `unisdk_helper/gamereleated_members/impPharos.pyc` | 延迟（RTT）、IP/ISP 网络路由、连接质量 | `PharosManager`, `impPharos` | 网易 Pharos/HttpDNS 端点（`NtUniSdkHttpDNS.dll v1.0.0.0`） | Python `impPharos` -> `NtUniSdkPharos.dll` -> `pharos.dll` | 网络基础设施组件（无单独用户退出选项） | 网易自研网络优化 SDK | 原生 DLL 内部遥测细节不可见 |
| **CrashHunter & UniWER**（崩溃上报 / APM） | 定制版 + `UniWER.dll` | `CrashHunterMisc.dll`, `UniCrashReporterUtil.dll`, `UniWER.dll`, `cc_bin/ReportOnlineLog.dll`, `cc_bin/sysinfo.dll` | 崩溃调用栈、内存 minidump、操作系统/硬件信息 | 原生异常捕获器与 Python 崩溃模块（`13` 个模块） | 网易 CrashHunter / APM 端点 | SEH/WER -> minidump -> 原生上传程序 | 自动崩溃上报 | 网易第一方崩溃分析基础设施 | minidump 中具体包含哪些内存页内容无法静态确认 |
| **SecureEngineSDK64**（反作弊 / 安全） | 无 PE 版本号 | `SecureEngineSDK64.dll`（反作弊模块：`4` 处 Python 引用） | 进程/内存/硬件完整性信号、`is_suspected_studio_device` | 原生 `ONCE_HUMAN.exe` 加载 + 客户端安全桥接 | 网易安全服务器 | 原生 PE 保护 / 反作弊驱动或模块 | 游戏 EULA 强制要求 | 网易 / 反作弊安全保护组件 | 闭源/加壳二进制文件；未对运行时扫描行为进行检测 |
| **Steamworks**（登录 / 支付 / 平台） | `06.75.97.18` + `NtUniSdkSteam.dll v1.9.1.0` | `steam_api64.dll`, `NtUniSdkSteam.dll`, `unisdk_helper/` | `STEAM_ID`、Steam 会话票据、Steam IAP 支付凭证、语言/国家 | `impPay`, `impLoginData`, `CommonSDKManager` | Valve Steam 客户端 IPC / Steam Web API | `NtUniSdkSteam.dll` -> `steam_api64.dll` | Steam 平台会话及支付确认 | 第三方平台（Valve Corp.） | Steam 支付的服务端核验逻辑运行于服务端 |
| **Discord Game & Slayer SDK**（社交 / 登录） | `v1.0.3.0` & `v1.13.0.0` | `discord_game_sdk.dll`, `discord_partner_sdk.dll`, `NtUniSdkDiscordGame.dll`, `NtUniSdkDiscordSlayer.dll`, `impDiscordSocial.pyc`（`10` 个模块） | Discord 账号绑定、丰富状态（Rich Presence）、社交活动 | `impDiscordSocial`, `impDiscordActivity`, `ActivityDiscordBind` | Discord IPC / API | Python -> `NtUniSdkDiscord*.dll` -> `discord_*_sdk.dll` | 用户主动授权绑定 Discord 账号 | 第三方（Discord Inc.） | Discord RPC 是否启用取决于用户是否完成绑定 |
| **NetEase FaceDetect、CC Live 与内嵌 CEF WebView**（生物识别 / 视频 / 推送网页） | `FaceDetect v1.0.2.3`, `CEF Chromium 109.0.5414.120`, `OpenSSL 1.0.0d` | `NtUniSdkFaceDetect.dll`, `CCGameCaptureHook64.dll`, `CCLiveDataSdk.dll`, `webviewsupport.cef904430/libcef.dll`, `cc_bin/libeay32.dll` | 人脸识别（大概率用于国服实名认证）、屏幕/音频采集、内嵌网页会话 Cookie | `CCMiniManager.pyc`, `NtUniSdkNgWebview.dll v1.2.15.0` | 网易 CC / WebView 支付与公告页面 | 原生 DLL 加载 | 用户对 WebView / 语音聊天的交互授权 | 网易 CC / Chromium / OpenSSL 第三方组件 | **磁盘中存在该文件不代表 Steam 国际服运行时会加载**；Chromium 109（2023 EOL）与 OpenSSL 1.0.0d（2011 EOL）属于陈旧组件安全卫生隐患 |
