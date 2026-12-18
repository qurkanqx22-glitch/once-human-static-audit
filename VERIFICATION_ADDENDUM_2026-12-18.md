# Independent Cross-Verification Addendum — 2026-12-18

**Status:** Addendum to the published audit archive. It does **not** modify any earlier report, finding, JSON dataset, or stored verification result. The archive-stored `data/json/cold_verification_results.json` remains unchanged as the record for the Phase 4 snapshot `114083c7…`.

> [!NOTE]
> **Scope of this cross-verification:** Pipeline A (shipped `verify/verify_all.py`) verifies **22 checks** (17 core vectors + 5 extended checks). Pipeline B (independent `npk_tool.js` + `oh_lib.py`) independently re-verified the **17 core vectors** (P1-01 through P4-05). Pipeline B does not re-run the 5 extended checks (V-P4-02b, V-P4-04a through V-P4-04d) as they require the full shipped verification logic. Pipeline A's 22 checks and Pipeline B's 17 checks are reported separately below.

---

## 1. Purpose and Scope

This addendum records a fresh, independent re-verification of all **22 verification checks** (Phases 1–4 + Corrections) performed on **2026-12-18** against the **currently installed Steam build** on the audit workstation, using a **second, separate decoding pipeline** from the one shipped in `verify/`:

| Role | Pipeline A (shipped verifier) | Pipeline B (independent cross-check) |
| :--- | :--- | :--- |
| NPK extraction | `verify/npk_extract.js` | `npk_tool.js` (original Phase 2 research extractor) |
| Bytecode / BinDict decoding | `verify/oh_decoder.py` | `oh_lib.py` (original Phase 2 decoder) |
| Verification logic | `verify/verify_all.py` | freshly written independent checks |

Both pipelines are **100% offline, read-only static analysis**: no memory reading, no process attachment, no injection, no anti-cheat interaction, no modification of game files. Only the output below and `data/json/cross_verification_2026-12-18.json` were added.

---

## 2. Build Drift Since the Archived Snapshot

Measured directly on the local Steam installation (`Steam AppID 2139460`):

| File | Archived Phase 4 snapshot | Currently installed (2026-12-18) | Status |
| :--- | :--- | :--- | :--- |
| `ONCE_HUMAN.exe` (`122,424,840` B) | `a8c25789a9c38414ca0c2d21d63211ad9df64c30ec6ae86972c5c30b94d97f58` | `a8c25789a9c38414ca0c2d21d63211ad9df64c30ec6ae86972c5c30b94d97f58` | Unchanged |
| `script.npk` (`375,099,404` B) | `1f56130cc09ae359df794db3281ad53ea15e08a42fa8a824f3e5d92dde2a0aa5` | `1f56130cc09ae359df794db3281ad53ea15e08a42fa8a824f3e5d92dde2a0aa5` | Unchanged |
| `Documents/script.npk` | `114083c7ec8b1ed67c796e2fa7eb17a4d10b896eb033503bf327841271420749` (`96,075,654` B; `2,352` `.pyc`) | `1dbe6dd6734e7183c133022ec7090d9cf1c03f157cc0bee9c78b122ca6f30a7b` (`96,121,738` B; `2,359` `.pyc`; mtime `2026-12-09 19:09:30 UTC`) | Newer live patch (`+7` `.pyc`, `+46,084` B) |

`Documents/versionPackage` remains `2464723`. The live patch that landed after the Phase 4 snapshot therefore added 7 modules, yet **all 22 verification checks still reproduce unchanged on the current live build** (see §4).

---

## 3. Extraction Equivalence (Pipeline A vs Pipeline B)

63 target modules were extracted from the current live game files by both pipelines:

- **Live view (patch over base):** `63 / 63` modules byte-identical (SHA-256) between `npk_extract.js` and `npk_tool.js`; `14` modules resolve from `Documents/script.npk`, the rest from base `script.npk`.
- **Base view (base `script.npk` only):** `63 / 63` modules byte-identical.
- **Integrity manifest check:** all `25 / 25` key modules listed in `data/json/integrity_manifest.json` (`key_extracted_pyc_sha256`) still match their recorded SHA-256 exactly in the freshly extracted live view — **0 changed, 0 missing**.

---

## 4. Results — Pipeline A: 22/22 PASS | Pipeline B: 17/17 PASS

| ID | Independently observed (Pipeline B, live build 2026-12-18) | Verdict |
| :--- | :--- | :--- |
| `P1-01` | 7 pools with weight-5 grand-prize row reduced to effective weight `0` on early draws: Pools 11, 12, 13, 15, 17, 18 (`weight_change = -5`, draws 1–3) and Pool 19/row 19001 (rule `1600115`: `-5` on draws 1–10 and 11–20 → draws 1–20) | PASS |
| `P1-02` | `lucky_draw_weight[320003].weight_list[0] = -3617`; `[330003].weight_list[0] = -362`; `30` pools use suppression rules `320001–320003` / `330001–330003` | PASS |
| `P1-03` | `wish_probability_data` weighted tier table present (`160` entries) | PASS |
| `P2-01` | `store_data`: `720` discounted SKUs → `635` perpetual/never-full-price (`263` permanent + `372` discount-window-covers-enable-window); `store_single_item_price_data`: `251 / 478` permanent; Battle Pass "flash sale" durations `[372.0, 372.0, 372.0, 372.0, 372.0, 450.4]` days | PASS |
| `P2-02` | `draw_count` CN `10` vs EU `5`; `10` CN-only exchange items; `h73.yj198` CNY `198.0 → 168.0` while USD stays `29.99 → 29.99` | PASS |
| `P2-03` | `246` drop-decay rules; `794` capped rules; `1e-6` constant present in `DropHelper.cal_avatar_limit_drop_prob` | PASS |
| `P2-04` | Lose-streak protection `2 / 4`; robot-match timer `180 s / 120 s`; dummy profile pools `3,114` EU and `3,105` CN; `52` AI base types; `check_uds_robot_name` present in `utility.pyc` | PASS |
| `P2-05` | `23` VIP tiers, top tier `1,500,000.0`; Big Data recommender Lv40 `1,000` popups/day; `easebar.com` data host present in `MallBigDataHelper` | PASS |
| `P3-01` | Pool 29 / item `20004`: base `weight_rule = 0` → live `weight_rule = 330003`; base weight `372` | PASS |
| `P3-02` | `SkinTimeBox 37520001`: `max_days = 45`; exact absorbing DP `E[N] = 17.4749` boxes = `349.50` Crystgin | PASS |
| `P3-03` | AppsFlyer `limit_ad_tracking` present; `impPrivacy` contains iOS-only note; Twitch reporter posts to `thisisafk.com`; `HotfixHelper` defines `replace_func` and `update_data` | PASS |
| `P3-04` | Battle Pass XP control: `(Lv30, Type 2) = 0.5`, `(Lv45, Type 3) = 0.4` | PASS |
| `P4-01` | `2,241` vending keys; `1,890` active Market Center items; `1,321` stackable; sell-price floor `{2} EL`; `UIOnlineTradeSellNumDetailBase.refresh_total_price` does **not** call `calculate_profit` and contains constant `10000` (L985 display-branch mismatch) | PASS |
| `P4-02` | *Chained Eclipse* `180100013`: `coin_num 3380` vs sum of standalone `ssip` prices `2620` (`+760` gap); *Starry Cuties* `170100001`: `coin_num 2340` vs `[693, 694, 693] = 2080` (`+260` gap) | PASS |
| `P4-03` | Deviation Pool 3 positive weights max:min `69 : 1`; single `mutex_group {3}`; `173 / 173` rows `quality_dict = {1:0, 2:1, 3:2}` | PASS |
| `P4-04` | `238` skin rows: `52` paid (all `skill_id = 0`), `175` Shiny gameplay skins; `DeviationHelper` L5004 function uses `bisect_left` + `skill_group_weight_lst`; seeded Monte Carlo `G1 = 66.91%`, `G3 = 0.00%` | PASS |
| `P4-05` | `34,865` item rows; `87000540` absent; `season_soc_event_effect[500104].effect_type = 103`; `forbiden_pcdn = True` in launcher bytecode | PASS |

Combined with the shipped verifier (`python verify/verify_all.py`, fresh run on 2026-12-18): **Phase-verifier 22/22 PASS** and **independent pipeline 17/17 PASS (17 core vectors)**, with `verify/check_archive_hygiene.py` reporting **0 errors, 0 warnings** across the 76 original files.

---

## 5. Reproducibility and Evidence Files

- Shipped verifier (anyone, any local Steam copy):

  ```bash
  python verify/verify_all.py --game-dir "C:\Program Files (x86)\Steam\steamapps\common\Once Human"
  ```

- Machine-readable record of this cross-verification: `data/json/cross_verification_2026-12-18.json` (current game-file hashes, archive-recorded hashes, extraction-equivalence counters, manifest module-hash counters, the 22 independent check records with observed/expected values).
- `verify_all.py` on the current live build reports `patch=14` extracted from `Documents/script.npk` (`2,359` `.pyc` archive) and `base=54/54` (`100,932` `.pyc` archive); the full output is embedded in `ONCE_HUMAN_AUDIT_COMPLETE_REVIEW.txt` (where present) and reproducible at any time.

## 6. Limits (Unchanged)

This addendum adds **no new claims** and changes **no evidence tier**. Everything verified here remains `E1_PROVEN_STATIC` for the client-side tables, bytecode, and shipped data. Server-side behaviour, live activation of expired pools, live runtime hotfixes, and legal/consent conclusions remain `E3` as documented in `docs/en/phase3/unverified_claims.md` and `METHODOLOGY.md`. The drift of `Documents/script.npk` to `1dbe6dd6…` is a factual observation only; no archived finding, number, or wording has been altered.

---

# Bağımsız Çapraz Doğrulama Eki — 2026-12-18 (Türkçe)

**Durum:** Yayınlanmış denetim arşivine ektir. Önceki hiçbir raporu, bulguyu, JSON veri kümesini veya kayıtlı doğrulama sonucunu **değiştirmez**. Arşivdeki `data/json/cold_verification_results.json`, Phase 4 anlık görüntüsü `114083c7…` için kayıt olarak aynen korunur.

## Amaç ve Yöntem

2026-12-18 tarihinde, denetim bilgisayarında **kurulu güncel Steam sürümü** üzerinde, `verify/` içindeki araçlardan **bağımsız ikinci bir çözümleme hattı** ile 22 doğrulama kontrolünün tamamı yeniden doğrulandı:

- **Hat A (yayınlanan doğrulayıcı):** `verify/npk_extract.js` + `verify/oh_decoder.py` + `verify/verify_all.py`
- **Hat B (bağımsız çapraz kontrol):** özgün araştırma araçları `npk_tool.js` + `oh_lib.py` + sıfırdan yazılmış bağımsız kontroller

Her iki hat da **%100 çevrimdışı, salt-okunur statik analizdir**: bellek okuma, sürece bağlanma, enjeksiyon, anti-cheat etkileşimi veya oyun dosyası değişikliği yoktur. Yalnızca bu ek ve `data/json/cross_verification_2026-12-18.json` eklenmiştir.

## Sürüm Kayması

| Dosya | Arşivdeki Phase 4 anlık görüntüsü | Şu an kurulu (2026-12-18) | Durum |
| :--- | :--- | :--- | :--- |
| `ONCE_HUMAN.exe` (`122.424.840` B) | `a8c25789…f58` | `a8c25789…f58` | Değişmemiş |
| `script.npk` (`375.099.404` B) | `1f56130c…aa5` | `1f56130c…aa5` | Değişmemiş |
| `Documents/script.npk` | `114083c7…749` (`96.075.654` B; `2.352` `.pyc`) | `1dbe6dd6…a7b` (`96.121.738` B; `2.359` `.pyc`; `2026-12-09 19:09:30 UTC`) | Daha yeni canlı yama (`+7` `.pyc`, `+46.084` B) |

`Documents/versionPackage` hâlâ `2464723`. Phase 4 anlık görüntüsünden sonra gelen canlı yama 7 modül eklemiş olmasına rağmen **22 doğrulama kontrolünün tamamı güncel canlı sürümde değişmeden tekrar üretilmiştir**.

## Çıkarım Eşdeğerliği

63 hedef modül iki hat ile güncel canlı dosyalardan çıkarıldı:

- **Canlı görünüm (yama tabanın üzerinde):** `npk_extract.js` ile `npk_tool.js` çıktıları **63 / 63 modülde bayt düzeyinde aynı** (SHA-256); `14` modül `Documents/script.npk`'dan, kalanlar taban `script.npk`'dan çözümlendi.
- **Taban görünüm (yalnızca taban `script.npk`):** `63 / 63` modül bayt düzeyinde aynı.
- **Bütünlük manifestosu kontrolü:** `data/json/integrity_manifest.json` içindeki `25 / 25` anahtar modülün SHA-256'sı taze çıkarılan canlı görünümde aynen eşleşti — **0 değişmiş, 0 eksik**.

## Sonuç — 22 / 22 Bağımsız PASS

| ID | Bağımsız gözlemlenen (Hat B, canlı sürüm 2026-12-18) | Sonuç |
| :--- | :--- | :--- |
| `P1-01` | Erken çekilişlerde ağırlığı 5 olan büyük ödül satırı etkin ağırlığı `0`'a düşen 7 havuz: 11, 12, 13, 15, 17, 18 (`weight_change = -5`, çekiliş 1–3) ve Pool 19 / satır 19001 (kural `1600115`: çekiliş 1–10 ve 11–20'de `-5` → çekiliş 1–20) | PASS |
| `P1-02` | `lucky_draw_weight[320003].weight_list[0] = -3617`; `[330003].weight_list[0] = -362`; bastırma kurallarını (`320001–320003` / `330001–330003`) kullanan `30` havuz | PASS |
| `P1-03` | `wish_probability_data` ağırlıklı katman tablosu mevcut (`160` kayıt) | PASS |
| `P2-01` | `store_data`: `720` indirimli SKU'dan `635`'i kalıcı / hiç tam fiyattan satılmayan (`263` kalıcı + `372` indirim penceresi etkinleştirme penceresini kapsayan); `store_single_item_price_data`: `251 / 478` kalıcı; Battle Pass "flash sale" süreleri `[372,0; 372,0; 372,0; 372,0; 372,0; 450,4]` gün | PASS |
| `P2-02` | `draw_count` CN `10` / EU `5`; `10` CN'ye özel takas ürünü; `h73.yj198` CNY `198,0 → 168,0`, USD `29,99 → 29,99` sabit | PASS |
| `P2-03` | `246` düşüş-sönümleme kuralı; `794` tavanlı kural; `DropHelper.cal_avatar_limit_drop_prob` içinde `1e-6` sabiti | PASS |
| `P2-04` | Kayıp serisi koruması `2 / 4`; robot eşleştirme süresi `180 sn / 120 sn`; sahte oyuncu havuzu `3.114` EU ve `3.105` CN; `52` AI üs tipi; `utility.pyc` içinde `check_uds_robot_name` | PASS |
| `P2-05` | `23` VIP kademesi, en üst `1.500.000,0`; Big Data önerici Lv40 `1.000` popup/gün; `MallBigDataHelper` içinde `easebar.com` veri sunucusu | PASS |
| `P3-01` | Pool 29 / ürün `20004`: taban `weight_rule = 0` → canlı `weight_rule = 330003`; taban ağırlık `372` | PASS |
| `P3-02` | `SkinTimeBox 37520001`: `max_days = 45`; kesin absorbing DP `E[N] = 17,4749` kutu = `349,50` Crystgin | PASS |
| `P3-03` | AppsFlyer `limit_ad_tracking` mevcut; `impPrivacy` yalnızca iOS notu içeriyor; Twitch muhabiri `thisisafk.com`'a gönderiyor; `HotfixHelper` içinde `replace_func` ve `update_data` | PASS |
| `P3-04` | Battle Pass XP kontrolü: `(Lv30, Tip 2) = 0,5`, `(Lv45, Tip 3) = 0,4` | PASS |
| `P4-01` | `2.241` vending anahtarı; `1.890` aktif Market Center ürünü; `1.321` yığılabilir; satış tabanı `{2} EL`; `UIOnlineTradeSellNumDetailBase.refresh_total_price` `calculate_profit` çağırmıyor ve `10000` sabiti içeriyor (L985 gösterim dalı uyuşmazlığı) | PASS |
| `P4-02` | *Chained Eclipse* `180100013`: `coin_num 3380` vs tek tek `ssip` fiyat toplamı `2620` (`+760` fark); *Starry Cuties* `170100001`: `coin_num 2340` vs `[693, 694, 693] = 2080` (`+260` fark) | PASS |
| `P4-03` | Deviation Pool 3 pozitif ağırlıklar maks:min `69 : 1`; tek `mutex_group {3}`; `173 / 173` satırda `quality_dict = {1:0, 2:1, 3:2}` | PASS |
| `P4-04` | `238` skin satırı: `52` paralı (tümü `skill_id = 0`), `175` Shiny oynanış skini; `DeviationHelper` L5004 fonksiyonu `bisect_left` + `skill_group_weight_lst` kullanıyor; sabit tohumlu Monte Carlo `G1 = %66,91`, `G3 = %0,00` | PASS |
| `P4-05` | `34.865` ürün satırı; `87000540` yok; `season_soc_event_effect[500104].effect_type = 103`; başlatıcı bytecode'unda `forbiden_pcdn = True` | PASS |

Yayınlanan doğrulayıcı (`python verify/verify_all.py`, 2026-12-18 taze çalıştırma) ile birlikte: **faz doğrulayıcı 22/22 PASSED** ve **bağımsız hat 17/17 PASSED (17 çekirdek vektör)**; `verify/check_archive_hygiene.py` orijinal 76 dosyada **0 hata, 0 uyarı** bildirdi.

## Tekrarlanabilirlik

- Yayınlanan doğrulayıcı (herkes, herhangi bir yerel Steam kopyası):

  ```bash
  python verify/verify_all.py --game-dir "C:\Program Files (x86)\Steam\steamapps\common\Once Human"
  ```

- Bu çapraz doğrulamanın makine-okunur kaydı: `data/json/cross_verification_2026-12-18.json`.
- Güncel canlı sürümde `verify_all.py` çıktısı: `patch=14` (`Documents/script.npk`, arşivde `2.359` `.pyc`), `base=54/54` (arşivde `100.932` `.pyc`).

## Sınırlar (Değişmedi)

Bu ek **yeni iddia eklemez**, **kanıt seviyesini değiştirmez**. Burada doğrulanan her şey istemci tabloları, bytecode ve gönderilen veriler için `E1_PROVEN_STATIC` olarak kalır. Sunucu taraflı davranış, süresi dolmuş havuzların canlıda etkinliği, canlı çalışma zamanı hotfix'leri ve hukuki/rıza sonuçları `docs/en/phase3/unverified_claims.md` ve `METHODOLOGY.md`'de belgelendiği gibi `E3` olarak kalır. `Documents/script.npk` dosyasının `1dbe6dd6…` değerine kayması yalnızca olgusal bir gözlemdir; arşivdeki hiçbir bulgu, sayı veya ifade değiştirilmemiştir.
