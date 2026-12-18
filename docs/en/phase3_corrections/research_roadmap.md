# ONCE HUMAN — PRIORITIZED RESEARCH ROADMAP FOR THE NEXT PHASE

> [!NOTE]
> This roadmap was prepared based on genuine blind spots and high-value new finding candidates surfaced by the Phase 3 reassessment (`PART3_CORRECTIONS_REPORT.md`). Transition to the next phase has not yet started; only the approval/execution sequence has been defined.

| Priority | Code | Research Area | Why Prioritized? | Method / Effort | Expected Evidence Gain |
|---:|---|---|---|---|---|
| **1** | `P4-01` | **Full Scan of Remaining Logic Modules (`dcs_extend` 4,116 + `ui` 5,281 + `game_common` code modules)** | C10 accounting showed that the unextracted 89,140 `.pyc` files contain 4,116 `dcs_extend` and 5,281 `ui` logic modules. Claims of "0 client references" for Test 1 (bot/matchmaking), Vector I (Deviation multi-trait), and Vector J (BP XP) must be brought to 100% code coverage. | Low-Medium (Offline Static) | **Very High** |
| **2** | `P4-02` | **Owned-Item Bundle Credit Haircut & Full Store SKU Audit** | NEW finding discovered during C06 correction: `store_single_item_price_data["price"]` values sit 10%–15% below actual `store_data.pyc` standalone retail prices (e.g., 693 credit for a 780 Crystgin item = -11.15%). A 1-to-1 comparison of all 478 rows against `store_data.pyc` will clarify the direct financial impact on consumers. | Low (Offline Static) | **Very High** |
| **3** | `P4-03` | **Economic Impact Analysis of Market Center & WTB Per-Unit `min=1` EL Floor Commission** | The per-unit `min=1` EL (`for _ in range(num)`) loop proven in C08 creates a hidden 12.5%–100% effective fee on stack items priced at 1–8 EL (ammo, raw materials, consumables). It should be cross-analyzed against the 2,241 vending/market items. | Low (Offline Static) | **High** |
| **4** | `P4-04` | **Common-Currency (Energy Link / Astral Sand) Full Salvage & Economy Valuation Model** | C07 correction showed that 95.7% of the 2,223 items (1,633 disjoint + 494 mixed) cannot be compared by unit-count percentage. True economic loss should be calculated by converting all materials into a common valuation unit via NPC sell price / Astral Sand (`worth_for_neverland` & `break_never_land_num`). | Medium (Offline Static) | **High** |
| **5** | `P4-05` | **Cross-Checking Official Patch Notes and Regional Odds Disclosures Against External Archives (Pool 29 & 330003)** | C03 correction established that whether the Base `script.npk` (`weight_rule=0`) state was ever active live cannot be proven from local files. `versionPackage 2464723` should be correlated with official Once Human web announcements / SteamDB build history. | Medium (Open-Source / Web Archive) | **Very High** |
| **6** | `P4-06` | **Dynamic Network & Consent Flow Verification in an Authorized Isolated Lab (AppsFlyer, DRPF, CMP, Hotfix)** | C05 (PC AppsFlyer & EULA sequence), Test 4 (`NtUniSdkBase.dll` native HTTP payload), and Vector M (live `HotfixHelper` payloads) sit at the boundary of static analysis. Strictly on the user's own machine without touching anti-cheat, passive external network/TLS/install-log observation (or Wireshark/router-level DNS+SNI analysis) can verify which endpoints fire pre- vs. post-EULA. | High (Passive Network Observation — Without Touching Process/Memory) | **Very High** |
| **7** | `P4-07` | **Static PE Import/Export Analysis of Native DLLs & Legacy Libraries (Chromium 109 / OpenSSL 1.0.0d / NtUniSdkFaceDetect)** | Whether DLLs present on disk (especially `NtUniSdkFaceDetect.dll`, `NtUniSdkAdsEventReporter.dll`, `cc_bin/libeay32.dll`) are loaded statically by `ONCE_HUMAN.exe` or conditionally via `LoadLibrary` can be verified through PE import table and string scanning (without touching the running process). | Medium (Offline Static PE Analysis) | **Medium-High** |

## 1. `P4-01` — Full Scan of Remaining Logic Modules (`dcs_extend` 4,116 + `ui` 5,281 + `game_common` code modules)
- **Rationale:** C10 accounting showed that the unextracted 89,140 `.pyc` files contain 4,116 `dcs_extend` and 5,281 `ui` logic modules. Claims of "0 client references" for Test 1 (bot/matchmaking), Vector I (Deviation multi-trait), and Vector J (BP XP) must be brought to 100% code coverage.
- **Expected Deliverable:** 100% extraction of all non-data code modules (excluding map `indicator_data`) and a complete call graph.
- **Methodology & Effort:** Low-Medium (Offline Static) · **Evidence Gain:** Very High

## 2. `P4-02` — Owned-Item Bundle Credit Haircut & Full Store SKU Audit
- **Rationale:** NEW finding discovered during C06 correction: `store_single_item_price_data["price"]` values sit 10%–15% below actual `store_data.pyc` standalone retail prices (e.g., 693 credit for a 780 Crystgin item = -11.15%). A 1-to-1 comparison of all 478 rows against `store_data.pyc` will clarify the direct financial impact on consumers.
- **Expected Deliverable:** 478-item retail price vs. bundle deduction credit discrepancy matrix and real loss calculation.
- **Methodology & Effort:** Low (Offline Static) · **Evidence Gain:** Very High

## 3. `P4-03` — Economic Impact Analysis of Market Center & WTB Per-Unit `min=1` EL Floor Commission
- **Rationale:** The per-unit `min=1` EL (`for _ in range(num)`) loop proven in C08 creates a hidden 12.5%–100% effective fee on stack items priced at 1–8 EL (ammo, raw materials, consumables). It should be cross-analyzed against the 2,241 vending/market items.
- **Expected Deliverable:** Effective commission curve by item category and 100% deduction (0 net revenue) threshold map.
- **Methodology & Effort:** Low (Offline Static) · **Evidence Gain:** High

## 4. `P4-04` — Common-Currency (Energy Link / Astral Sand) Full Salvage & Economy Valuation Model
- **Rationale:** C07 correction showed that 95.7% of the 2,223 items (1,633 disjoint + 494 mixed) cannot be compared by unit-count percentage. True economic loss should be calculated by converting all materials into a common valuation unit via NPC sell price / Astral Sand (`worth_for_neverland` & `break_never_land_num`).
- **Expected Deliverable:** Astral Sand & NPC-price-based 2,223-item economic value retention model.
- **Methodology & Effort:** Medium (Offline Static) · **Evidence Gain:** High

## 5. `P4-05` — Cross-Checking Official Patch Notes and Regional Odds Disclosures Against External Archives (Pool 29 & 330003)
- **Rationale:** C03 correction established that whether the Base `script.npk` (`weight_rule=0`) state was ever active live cannot be proven from local files. `versionPackage 2464723` should be correlated with official Once Human web announcements / SteamDB build history.
- **Expected Deliverable:** Patch timeline and historical comparison of official disclosures vs. code tables.
- **Methodology & Effort:** Medium (Open-Source / Web Archive) · **Evidence Gain:** Very High

## 6. `P4-06` — Dynamic Network & Consent Flow Verification in an Authorized Isolated Lab (AppsFlyer, DRPF, CMP, Hotfix)
- **Rationale:** C05 (PC AppsFlyer & EULA sequence), Test 4 (`NtUniSdkBase.dll` native HTTP payload), and Vector M (live `HotfixHelper` payloads) sit at the boundary of static analysis. Strictly on the user's own machine without touching anti-cheat, passive external network/TLS/install-log observation (or Wireshark/router-level DNS+SNI analysis) can verify which endpoints fire pre- vs. post-EULA.
- **Expected Deliverable:** Pre- vs. post-EULA DNS/SNI connection timeline and `<doc_dir>/app_channel` observation.
- **Methodology & Effort:** High (Passive Network Observation — Without Touching Process/Memory) · **Evidence Gain:** Very High

## 7. `P4-07` — Static PE Import/Export Analysis of Native DLLs & Legacy Libraries (Chromium 109 / OpenSSL 1.0.0d / NtUniSdkFaceDetect)
- **Rationale:** Whether DLLs present on disk (especially `NtUniSdkFaceDetect.dll`, `NtUniSdkAdsEventReporter.dll`, `cc_bin/libeay32.dll`) are loaded statically by `ONCE_HUMAN.exe` or conditionally via `LoadLibrary` can be verified through PE import table and string scanning (without touching the running process).
- **Expected Deliverable:** PE Import/Export dependency graph and unused/conditional DLL classification.
- **Methodology & Effort:** Medium (Offline Static PE Analysis) · **Evidence Gain:** Medium-High
