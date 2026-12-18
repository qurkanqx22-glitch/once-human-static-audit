# Methodology, Evidence Standards & Reproducibility

**Languages / 语言:** **English** | [简体中文](METHODOLOGY.zh-CN.md) | [Back to Archive Home](README.md)

---

## 1. Guiding Research Principles

This audit was conducted under five strict engineering and journalistic standards:

1. **100% Offline Static Analysis:** All findings derive exclusively from read-only inspection of locally installed Steam files (`ONCE_HUMAN.exe`, `script.npk`, `Documents/script.npk`, and local PE/DLL metadata). At no point did any script attach to a running game process, read live memory, hook APIs, intercept encrypted server traffic, or interact with anti-cheat (`SecureEngineSDK64.dll`).
2. **No Presumption of Malice:** Both developer-unfavorable defects/practices and developer-favorable fairness proofs (e.g., `52/52` zero-P2W paid Deviation skins, `84.4%` exact pro-rata CAT1 bundles, `32` player-favorable over-deducting sale bundles, `<12%` market fee truncation at `p ≥ 9`) are reported with equal prominence.
3. **Explicit Evidence Tiers:** Every claim is strictly categorized into one of three evidence tiers (`E1`, `E2`, `E3`) so readers can immediately distinguish hard bytecode/table facts from scenario simulations and server-side unknowns.
4. **Immutable Self-Correction Trail:** When our independent re-audit of Phase 3 uncovered 10 errors or over-broad claims (`C01–C10`), we did **not** silently overwrite history. Instead, we published the full [Phase 3 Corrections Report](docs/en/phase3_corrections/corrections_report.md) and added explicit errata banners to the archived Phase 3 documents.
5. **Cold Reproducibility:** Every core metric can be independently regenerated from a fresh local Steam install via [verify/verify_all.py](verify/verify_all.py) without relying on pre-extracted dumps.

---

## 2. Target Build & Cryptographic Fingerprints

All hashes below were measured directly on the audited PC Steam installation (`Steam AppID 2139460`, release tag `tag version[1.68.5]`):

| File | Size (Bytes) | SHA-256 | Notes |
| :--- | ---: | :--- | :--- |
| `ONCE_HUMAN.exe` | `122,424,840` | `a8c25789a9c38414ca0c2d21d63211ad9df64c30ec6ae86972c5c30b94d97f58` | Contains embedded 256 KiB ZSTD dictionary (`37a430ec6bc74a6a`) |
| `script.npk` (Base Archive) | `375,099,404` | `1f56130cc09ae359df794db3281ad53ea15e08a42fa8a824f3e5d92dde2a0aa5` | `101,807` entries (`100,932` `.pyc` modules) |
| `Documents/script.npk` (Phase 3 Snapshot) | `95,946,618` | `3e14b370bdbe11edb6a479f94e5697bd35093c4ee354f637206fd3b183dd7b94` | `2,342` `.pyc` modules (Patch pkg `2464723`) |
| `Documents/script.npk` (Phase 4 Live Patch) | `96,075,654` | `114083c7ec8b1ed67c796e2fa7eb17a4d10b896eb033503bf327841271420749` | `2,352` `.pyc` modules (`+129,036 B`, `99.66%` byte-identical to Phase 3) |

**Scope transparency ([C10](docs/en/phase3_corrections/corrections_report.md)):** Across Phases 2–3, `11,832` core `.pyc` modules (`9,929` in Phase 2 + `1,903` non-overlapping in Phase 3 = `11.72%` of the `100,972` merged archive `.pyc` entries, covering game logic, `game_common/data`, `client_data`, `ui`, `unisdk_helper`, and all 7 regional variants) were decoded and audited. The remaining `89,140` unextracted `.pyc` files consist primarily of map/scene/animation/UI-layout assets outside economic and telemetry scope. Phase 4 additionally performed a 100% full-archive CRC/diff across all `2,352` live patch `.pyc` files.

---

## 3. Technical Pipeline (Offline Decoding)

1. **Archive Parsing (`verify/npk_extract.js`):**
   - Parses NetEase NeoX `.npk` index tables and trailing `NXFN` UTF-8 filename tables.
   - Locates the embedded 262,144-byte ZSTD dictionary in `ONCE_HUMAN.exe` via magic bytes `37 a4 30 ec 6b c7 4a 6a`.
   - Decompresses targeted entries using Node.js native `zlib.zstdDecompressSync` (flags `4`/`5`) or `zlib.inflateSync` (flags `1`/`2`).
2. **Bytecode & BinDict Decoding (`verify/oh_decoder.py`):**
   - **NeoX `BinDict` Decoder:** Reads custom compressed binary dictionaries (ULEB128 headers, string pools, struct schemas, typed value tags) embedded inside compiled data `.pyc` modules.
   - **Python 3.11 Shuffled-Opcode Reader:** Custom `MarshalReader` and opcode mapping table (`opcode.pyc`) decode Python 3.11 code objects, constants, names, and bytecode disassembly without executing untrusted bytecode.
3. **Mathematical & Statistical Verification:**
   - **Exact Combinatorics / Absorbing Markov DP:** Used for No-Return Step-Up boxes, `SkinTimeBox` (`E[N] = 17.4749`), Lightforge 20-draw expected cycle (`E[N] = 14.386`), CAT1 bundle subset enumeration, and Deviation multi-draw Wallenius DP.
   - **Fixed-Seed Monte Carlo (`N = 50,000 – 200,000`):** Used to cross-check analytical formulas and compute exact `95%` Wilson / Normal confidence intervals.

---

## 4. Evidence Tier Scale

| Tier | Definition | What It Proves | What It Does NOT Prove |
| :--- | :--- | :--- | :--- |
| **`E1_PROVEN_STATIC`** | Directly extracted from official client `BinDict` tables and Python 3.11 bytecode disassembly, verified mathematically and reproducible cold via `verify_all.py`. | Exact data values, formulas, control flow, hardcoded flags, and algorithm bugs present in the shipped client and shared `game_common` layer. | Does not by itself prove whether a live server applies an overriding hotfix or whether a deprecated event pool is currently active on live storefronts. |
| **`E2_MODEL_CONDITIONED`** | Exact analytical + fixed-seed Monte Carlo outputs evaluated over `E1` formulas under explicitly stated behavioral/price distributions. | Exact economic/probabilistic consequences *given* the stated regime (e.g., `p ∈ {2..8}` stacks, uniform owned-item subsets). | Live player transaction volume weights and actual ownership frequencies are server-side telemetry and remain unknown. |
| **`E3_HYPOTHESIS_SERVER`** | Mechanics depending on `DataMgr.server_data(...)` tables absent from client archives, live storefront toggles, native C++ DLL internals (`NtUniSdkBase.dll`), or runtime legal/consent behavior. | Clearly documented hypotheses and explicit static boundaries. | **Never presented as proven fact.** Requires live server observation, network capture, or official publisher disclosure to settle. |

---

## 5. Known Static Boundaries (Explicit Limitations)

In NetEase's NeoX architecture, `game_common/` is shared between client and server, making it an unusually high-fidelity static source — **but server execution always remains authoritative**. Specifically, offline analysis cannot prove:
1. Contents of server-only `DataMgr.server_data(...)` tables (e.g., `drop_rule`, `deviation_skill_ctl_data`, `deviation_skill_pool_data`, `deviation_skill_pool_upgrade_data`).
2. Dynamic runtime overrides pushed via `helper/HotfixHelper.pyc` (`replace_func`, `update_data`).
3. Native C++ HTTP payload trimming or filtering inside closed-source `NtUniSdkBase.dll` after `unisdk.DRPF(...)`.
4. Live storefront visibility of expired discount SKUs (`rate_end_time` passed) or server-side floor clamping when `P_pay <= 0`.
5. Legal compliance determinations (e.g., GDPR / CCPA consent validity of EULA/CMP WebViews), which require live network & legal review.

See [docs/en/phase3/unverified_claims.md](docs/en/phase3/unverified_claims.md) for the complete inventory of unverified claims.

---

## 6. Sanitization, DMCA & Researcher OpSec Standards

Before publication, the entire archive passed automated verification via [verify/check_archive_hygiene.py](verify/check_archive_hygiene.py):
- **Zero proprietary binaries or dumps:** No `.npk`, `.pyc`, `.dll`, `.exe`, or full disassembly (`*_dis.txt`) files are distributed.
- **Zero PII:** All local user paths, Windows usernames, Steam IDs, and local file-scheme URIs were stripped.
- **Redacted embedded tokens:** Hardcoded third-party/recommender tokens discovered during static inspection are replaced with `[REDACTED_BIGDATA_TOKEN_GLOBAL]`, `[REDACTED_BIGDATA_TOKEN_CN]`, and `[REDACTED_SIGN_TOKEN]`.
- **Cross-language numeric integrity:** Automated checks confirm that core numerical findings, table IDs, and hashes remain identical across English, Simplified Chinese, and Turkish source documents.
