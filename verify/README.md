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
4. Executes **17 independent assertions** spanning Phase 1 (`V-P1-01..03`), Phase 2 (`V-P2-01..05`), Phase 3 + Corrections (`V-P3-01..04`), and Phase 4 (`V-P4-01..05`).
5. Deletes the entire temporary extraction directory automatically before exiting (`0` = all pass).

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
