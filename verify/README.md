# Independent Offline Verification Suite / 独立离线验证工具套件

This folder contains the portable, zero-dependency verification tools that let anyone reproduce all core findings from **Phases 1–4 + Corrections** directly against their own local Steam copy of *Once Human*.

本目录提供跨平台、零第三方依赖的独立验证脚本，任何人均可在本地正版 Steam《七日世界》（*Once Human*）客户端上直接复现**第 1–4 阶段及全部勘误**的核心结论。

---

## Requirements / 运行环境要求

- **Python 3.10+** (standard library only / 仅使用标准库)
- **Node.js v22.15+ / v24+ / v26+** (requires built-in `zlib.zstdDecompressSync` / 需内置 ZSTD 解压支持)
- A local Steam installation of *Once Human* containing `ONCE_HUMAN.exe`, `script.npk`, and optionally `Documents/script.npk`.

---

## 1. Run Cold Verification Against Local Game Archives / 本地冷验证

```bash
# Default Steam path auto-detection / 自动检测默认 Steam 路径
python verify/verify_all.py

# Explicit game install directory / 指定游戏目录
python verify/verify_all.py --game-dir "D:\SteamLibrary\steamapps\common\Once Human"

# Explicit Node.js path + JSON output / 指定 Node.js 路径并导出 JSON 结果
python verify/verify_all.py --game-dir "C:\Program Files (x86)\Steam\steamapps\common\Once Human" --node "node" --json-out verify_result.json
```

### What `verify_all.py` Does / 运行流程
1. Computes SHA-256 hashes of `ONCE_HUMAN.exe`, `script.npk`, and `Documents/script.npk`.
2. Runs `npk_extract.js` in read-only mode to extract **only the 54 target `.pyc` modules** into an OS temporary directory (`tempfile.TemporaryDirectory`).
3. Decodes NeoX `BinDict` tables and Python 3.11 shuffled-opcode `.pyc` code objects using `oh_decoder.py`.
4. Executes **22 independent checks** spanning Phase 1 (`V-P1-01..03`), Phase 2 (`V-P2-01..05`), Phase 3 + Corrections (`V-P3-01..04`), and Phase 4 (`V-P4-01..05` + `V-P4-02b` + `V-P4-04a..04d`).
5. Deletes the entire temporary extraction directory automatically before exiting (`0` = all pass).

> **Note on check count:** The verifier runs **22 independent checks**. These correspond to **17 core verification vectors** (Phases 1–4 structural/numerical assertions) plus **5 extended checks** (`V-P4-02b`, `V-P4-04a` through `V-P4-04d`) covering CAT1 bundle enumeration, Pool 3 source data, bisect_left bug synthetic test, real Pool 3 Monte Carlo, and code pattern detection. The cold verification result JSON reports both individual check statuses and the aggregate.

### Per-Vector Scope Table / 逐向量验证范围

| Vector ID | Phase | What is Verified (Exact Values) | What is NOT Verified Here |
| :--- | :---: | :--- | :--- |
| `V-P1-01` | 1 | Combo Crate 7 pools: weight=5, `weight_change=-5` on draws 1–20 / 1–3 | Full probability curve per draw |
| `V-P1-02` | 1 | Lightforge rule `320003[0]=-3617`, `330003[0]=-362`, ≥30 suppressed pools | Exact 0.104–0.107% per-pool probability |
| `V-P1-03` | 1 | `wish_probability_data` has grand-prize tier `weight=50, grade=1` | Full tier distribution EV |
| `V-P2-01` | 2 | **Exactly** 635/720 store_data perpetual/fake, 251/478 ssip permanent, BP durations `[372,372,372,372,372,450.4]` | 372/263 sub-breakdown, per-SKU details |
| `V-P2-02` | 2 | CN `draw_count=10` vs EU `5`, +10 CN exchange items, CNY discount on `yj198.x85` only | Full 175-SKU price table, EUR/USD markup per item |
| `V-P2-03` | 2 | 246 half-decay rules, 794 capped rules, `1e-6` in `cal_avatar_limit_drop_prob` constants | Per-rule decay curves, 124 unlinked rules |
| `V-P2-04` | 2 | Lose-streak protection **1 / 2 / 4**, bot timers 180/120s, 3114 EU / 3105 CN dummies, 52 AI bases, `check_uds_robot_name` exists | Live bot assignment rate, EOMM behavior (see `unverified_claims.md` TEST 1) |
| `V-P2-05` | 2 | 23 VIP tiers (top=1,500,000), Lv40=1000 popups/day, `easebar.com` in `MallBigDataHelper` | Actual network calls, per-player targeting |
| `V-P3-01` | 3+C03 | Pool 29 base `weight_rule=0` → live `330003`, `weight_list[0]=-362` | Exact 35.85× suppression factor derivation |
| `V-P3-02` | 3+C02 | SkinTimeBox `37520001` max_days=45, exact absorbing DP `E[N]=17.4749` | Full 48-box EV table |
| `V-P3-03` | 3+C05 | AppsFlyer `limit_ad_tracking`, `impPrivacy` iOS note, Twitch `thisisafk.com`, Hotfix `replace_func`/`update_data` | Live data exfiltration, consent flow |
| `V-P3-04` | 3+C09 | BP XP table `(30,2)=0.5`, `(45,3)=0.4` | Scope: action XP only? (see `unverified_claims.md` Vector J) |
| `V-P4-01` | 4 | 2241 keys, 1890 active, 1321 stackable, floor={2} EL, UI L985 skips `calculate_profit` | Full 1,890-item market catalog |
| `V-P4-02` | 4 | Chained Eclipse 3380 vs 2620 (+670), Starry Cuties 2340 vs 2080 | **All 45 CAT1 bundles** (trap count=7) — see `V-P4-02b` |
| `V-P4-02b` | 4 | **All 45 CAT1 bundles enumerated, exactly 7 traps at full price** | Sale-price traps (0/33) |
| `V-P4-03` | 4 | Pool 3 max:min=69:1, single mutex_group={3}, 173/173 quality_dict={1:0,2:1,3:2} | Pools 1,2,4 ratios (reported 42:1, 38:1, 34:1) |
| `V-P4-04` | 4 | 238 skins: 52 paid (0 P2W), 175 shiny | — |
| `V-P4-04a` | 4 | Pool 3 source data: 19 entries, groups {1,2,3}, total weight 227 | — |
| `V-P4-04b` | 4 | bisect_left tail-starvation bug (synthetic): excluded group 4, G1 gets 0% (bug), G2 gets ~66.67%, G4 gets 0% | — |
| `V-P4-04c` | 4 | Real Pool 3 Monte Carlo: Q1~60.8%, Q2~37.0%, Q3~2.2% | — |
| `V-P4-04d` | 4 | DeviationHelper L5004 contains `bisect_left` + `skill_group_weight_lst` pattern | — |
| `V-P4-05` | 4 | 34,865 items, 87000540 absent, soc500104.effect_type=103, `forbiden_pcdn=True` in launcher | Live patch date, patch notes (see `unverified_claims.md` Vector P) |

> **Note on Future Game Updates / 关于后续版本更新：** If NetEase releases a newer patch after `114083c7...`, some exact row counts (e.g., `item_data = 34,865` or `deviation_skin_config_data = 238`) will naturally shift — the verifier prints both observed and reference values so researchers can immediately see what changed between patches.

---

## 2. Run Archive Hygiene, OpSec & Parity Check / 档案隐私与一致性校验

```bash
python verify/check_archive_hygiene.py
```

Verifies:
- **0** local user paths / PII (local home directories, file-scheme URIs, personal usernames)
- **0** unmasked API/signing tokens
- **0** proprietary binaries or raw disassembly dumps (`.pyc`, `.npk`, `.dll`, `.exe`, `*_dis.txt`)
- Valid JSON, CSV, Python syntax, and zero broken relative Markdown links
- 100% file parity and core numeric anchor parity across `docs/en/`, `docs/zh-CN/`, and `docs/tr/`
