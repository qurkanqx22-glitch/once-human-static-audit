# Once Human — Birleşik 4 Fazlı Ana Denetim Özeti (Düzeltilmiş ve Canlı Doğrulanmış)

**Diller:** **Türkçe** | [English](../en/MASTER_SUMMARY.md) | [简体中文](../zh-CN/MASTER_SUMMARY.md) | [Arşiv Ana Sayfası](../../README.tr.md) | [Metodoloji](../../METHODOLOGY.md)

> **Yetkili Referans:** Bu belge, **dört fazın tamamını** (`Faz 1`, `Faz 2`, `Faz 3`, `Bölüm 3 Düzeltmeleri C01–C10` ve `Faz 4 Aşama 1`) **son düzeltilmiş sayılarla** sentezler. Birleşik 20 bulgu tablosu ve düzeltme günlüğünün İngilizce tam sürümü [docs/en/MASTER_SUMMARY.md](../en/MASTER_SUMMARY.md) dosyasındadır; bu Türkçe belge aynı içeriğin özetidir. En güncel bağımsız doğrulama için [VERIFICATION_ADDENDUM_2026-12-18.md](../../VERIFICATION_ADDENDUM_2026-12-18.md) eki ve [verify/verify_all.py](../../verify/verify_all.py) kullanılmalıdır.

---

## 1. Yönetici Karnesi (Tüm Fazlardan 20 Birleşik Bulgu)

| ID | Faz | Alan | Doğrulanmış Temel Sonuç | Denge / Tür | Kanıt |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `P1-01` | Faz 1 | Gacha | **Combo Crate `%0,000` Sert Kilidi:** 1–20. çekilişler (*Stellar Rush* Pool 19, `1600115`) ve 1–3. çekilişler (Pool 11, 12, 13, 15, 17, 18, `1600111–1600113`) taban ağırlık `5`'e `weight_change = -5` uygular → açıklanmadan `%0,000` düşüş şansı | Açıklanmamış / Negatif | `E1_PROVEN_STATIC` |
| `P1-02` | Faz 1–2 | Gacha | **Lightforge 1. Çekiliş Bastırması (30 Havuz):** `320001–320003` ve `330001–330003` kuralları 1. çekiliş Lightforge mücevher şansını **`%0,104–%0,107`**'ye düşürür (ilan edilen `%7,00` garanti ortalamasının 65–67 kat altı) | Açıklanmamış / Negatif | `E1_PROVEN_STATIC` |
| `P1-03` | Faz 1 | Gacha | **İadesiz Kademeli Kör Kutu (Pool 1–16):** Büyük ödül **`%77,98–%80,17`** olasılıkla son kutuda (`%90,52–%93,08` son iki kutuda) | Tasarım / Çarpık | `E1_PROVEN_STATIC` |
| `P1-04` | Faz 1 | Gacha / UX | **Wish Machine 20 Delikli Tahta Yanılsaması:** Görsel 20 delikli ızgara çekiliş başına `%5,0` izlenimi verirken 1. çekiliş altın plan olasılığı **`%0,50`** | UX / Çarpık | `E1_PROVEN_STATIC` |
| `P2-01` | Faz 2 | Mağaza | **Kalıcı / Sahte Üstü Çizili İndirimler:** **`635 / 720` (`%88,2`)** indirimli `store_data` SKU'su hiç tam fiyattan satılmaz; `251 / 478` tek ürün fiyatı kalıcı; 6 sezonluk Battle Pass "Flaş İndirimleri" `372–450,4` gün sürer | Fiyatlama / Negatif | `E1_PROVEN_STATIC` |
| `P2-02` | Faz 2 | Bölgesel | **CN–Global Farkı:** `cn_pc` `draw_count = 10` / Global `5` (**2×**); `+10` CN'ye özel takas ürünü; CNY fiyatları `%10–15` indirimli (`¥198 → ¥168`) iken USD/EUR sabit (EU'da `%39,8`'e varan fark) | Bölgesel / Negatif | `E1_PROVEN_STATIC` |
| `P2-03` | Faz 2 + C01 | Düşüşler | **Sessiz Üstel Sönümleme ve 794 Tavan:** `DropHelper.cal_avatar_limit_drop_prob` 246 kuralda düşüş oranını **`1e-06`** tabanına indirir; 794 tavanlı kuralın kesişmeyen MECE dağılımı `C01`'de düzeltilmiştir | Açıklanmamış / Negatif | `E1_PROVEN_STATIC` |
| `P2-04` | Faz 2 | Eşleştirme | **EOMM Kayıp Serisi ve Gizli Botlar:** `rounds_consecutive_lose_triggered_protection` (`1/2/4`), `time_trigger_for_robot_matching` (`120/180 sn`), **`3.114` EU / `3.105` CN** sahte oyuncu adı (`check_uds_robot_name` ile engellenir), `52` AI üs şablonu | Şeffaflık / Negatif | `E1_PROVEN_STATIC` |
| `P2-05` | Faz 2 | Para kazanma | **`%0,0003` Şanslı Kese, `%0` Ölü Çark Dilimleri ve 23 Kademeli VIP:** 100 Crystgin'lik şanslı kesede `6.666` ödülü `%0,0003` (`1/333.333`); çark `100102` S-kademe dilimleri `0` ağırlıkta; gizli 23 kademeli VIP (`¥1.500.000` ≈ `$207.000`) ve Big Data önericisi (`Lv40+` günde `1.000` popup) | Para kazanma / Negatif | `E1_PROVEN_STATIC` |
| `P3-01` | Faz 3 + C03 | Yama farkı | **Lightforge Pool 29 Yama Bastırması (`330003`):** Taban `weight_rule = 0` (`%3,720`); canlı yama `2464723` `330003` kuralını ekler (`-362` → `%0,1038`, tabana göre **35,85×**, ilan edilen `%7,00`'ye göre **67,47×** düşüş). `C03` tabanın canlıda etkinleştiğinin çevrimdışı kanıtlanamayacağını belirtir | Yama Değişikliği / Negatif | `E1_PROVEN_STATIC` |
| `P3-02` | Faz 3 + C09 | Battle Pass | **Battle Pass XP Kontrol Çarpanları:** `battle_pass_exp_control_data` `0,5×` (Tip 2) ve `0,6/0,5/0,4×` (Tip 3) tanımlar; istemcide çağrı yeri yoktur → sunucu XP eşlemesi `E3`. Senaryo `1001` *Evolution's Call* (`C09`) | Sunucuya Bağlı | `E1_DATA / E3_SERVER` |
| `P3-03` | Faz 3 + C02 | EV modelleri | **Çoklu Varlıklı Şanslı Kese EV'si ve Kesin SkinTimeBox Maliyeti:** 100 Crystgin'lik şanslı keseler **`14,53–20,23` likit Crystgin+Ingot EV** döndürür. `SkinTimeBox 37520001` için düzeltilmiş emici Markov DP (`C02`): **`E[N] = 17,4749` kutu (`349,50` Crystgin, `%34,95` doğrudan kalıcı bitirme)**; naif `21,23` hesabını (`%21,5` hata) düzeltir | Fiyatlama / Düzeltilmiş | `E1_PROVEN_STATIC` |
| `P3-04` | Faz 3 + C05 | Telemetri | **AppsFlyer S2S, Twitch/AFK ve EOL Yerel Kütüphaneler:** `AppsFlyerReporter` `limit_ad_tracking = False` sabitler; `TwitchReporter` `api.thisisafk.com`'a gönderir; istemci EOL Chromium `109.0.5414.120` ve OpenSSL `1.0.0d` taşır. `C05` `impPrivacy`'yi iOS OS izinleri olarak düzeltir; hukuki rıza geçerliliği `E3` | Gizlilik / Hijyen | `E1_CODE / E3_RUNTIME` |
| `P3-05` | Faz 3 + C07 | Ekonomi | **Hurda Oranları (Düzeltilmiş) ve Q5 Mod Sink:** `C07` eşleştirilmiş özdeş malzemede (`n=61`) medyan hurda getirisini **`%32,00`** (ortalama `%29,68`; tek malzeme `n=23` medyan `%25,00`) olarak düzeltir. Q5 mod `+6` sökümü `57.000 EL`'nin **`%0`**'ını, `990` mod parçasının `%70`'ini döndürür | Ekonomi / Düzeltilmiş | `E1_PROVEN_STATIC` |
| `P4-01` | Faz 4 + C08 | Pazar / Hata | **Market Center Yığın Satışı UI Uyuşmazlığı vs Kırpma Avantajı:** `refresh_total_price` (L985) `int(Q*p*1200/10000)` gösterirken `calculate_profit` birim başına (`min 1 EL`) hesaplar (`%50`, `+760 EL` fark). Ancak `p=1` engellenir (`2 EL` taban), yalnızca `7` tam sayı fiyat `%12`'yi aşar; `%1` depozito iade edilir (`C08`) | Kod Hatası / Karışık | `E1_PROVEN_STATIC` |
| `P4-02` | Faz 4 + C06 | Paketler | **7 Tam Fiyatlı Paket Tuzağı vs 38 Adil Orantılı ve 32 Oyuncu Lehine Satış:** **`38 / 45` (`%84,4`)** CAT1 paketi tam orantılı; **`33 / 33`** aktif indirimli paket tuzaksız (`32` benzersiz satış paketi oyuncu lehine). **`7 / 45`** `UNDER_DEDUCT` paket (10 SKU) tamamlanmayı tek tek almaktan pahalıya getirir (*Chained Eclipse* `+670` Crystgin, *Limitless Valor* `+300`, *Starry Cuties* satış sonrası `+174`) | Karışık (7 Tuzak / 38 Adil) | `E1_PROVEN_STATIC` |
| `P4-03` | Faz 4 + C04 | Deviation RNG | **`34:1–69:1` Negatif Özellik Ağırlıkları 1:1 Sıkıştırılmıyor:** Pool 1–3'te `q=1` negatif/temel özellikler **`%57,73–%60,79`** iken tüm `q=3` altın özellikler **`%2,20–%6,51`** (`69:1` Pool 3, `42:1` Pool 1, `38:1` Pool 2, `34:1` Pool 4). Ayrık `k=1` yuvalar (`173/173`) ve tek `mutex_group` canlı oranları `1:1` kilitler | Açıklanmamış / Negatif | `E1_PROVEN_STATIC` |
| `P4-04` | Faz 4 | Deviation hatası | **`DeviationHelper` L5004 `bisect_left` Kuyruk Açlığı Hatası:** RNG üst sınırını `dec_weight` kadar küçültülmesine karşın `bisect_left` ayarlanmamış önek toplamı dizisinde çağrılır → `G1` `%33,33'ten %66,67'ye` çıkar, kuyruk `G3` **`%0,00`** olur. Canlı tetikleme sunucuya bağlıdır (`E3`) | Kod Hatası / Sunucu E3 | `E1_CODE / E3_SERVER` |
| `P4-05` | Faz 4 | Adalet | **%100 Sıfır P2W Ücretli Deviation Görünümleri:** Canlı `deviation_skin_config_data` (`238` satır) içindeki **`52 / 52`** ücretli mağaza görünümünde (`store_skin=True`) `skill_id = 0`; **`175`** Shiny oynanış görünümü ücretli değildir (`0` örtüşme) | Geliştirici Lehine | `E1_PROVEN_STATIC` |
| `P4-06` | Faz 4 | Yama yeniden doğrulama | **Canlı Yama Deltası ve Sıfır Gerileme:** `+129.036 B` (`2.342 → 2.352` `.pyc`, `%99,66` bayt aynı): `87000540` kozmetik geri çekildi (`34.866 → 34.865` ürün), `forbiden_pcdn = True`, `season_soc_event_effect[500104]: 101 → 103`; tüm Faz 3 vektörleri yeniden doğrulandı (`7` değişmedi, `2` önemsiz fark, `0` geçersiz) | Doğrulama | `E1_PROVEN_STATIC` |

---

## 2. Şeffaf Öz-Düzeltme Günlüğü (`C01–C10` Özeti)

Tam kanıtlar ve türetmeler: [Faz 3 Düzeltme Raporu](phase3_corrections/corrections_report.md).

1. **`C01` (Düşüş Tavanı MECE Örtüşmesi):** Çakışan marjinal sayımlar (`448+47+124+198=817`) kesişmeyen `794` toplamına dönüştürüldü.
2. **`C02` (SkinTimeBox Beklenen Maliyet):** Naif `45 / 2,12 = 21,23` kutu yerine kesin emici Markov DP (`17,4749` kutu = `349,50` Crystgin).
3. **`C03` (Pool 29 Tarihsel Canlı Kapsamı):** Kesin statik oranlar (`35,85×` / `67,47×`) korunup tabanın canlıda etkinleşmesinin çevrimdışı kanıtlanamayacağı açıkça not edildi.
4. **`C04` (Deviation Çoklu Yuva ve Sıfır Ağırlık):** Pool 4 sıfır ağırlıklı özelliklerin bağlantıları açıklığa kavuşturuldu.
5. **`C05` (`impPrivacy` Kapsamı ve Hukuki Sınırlar):** "GDPR/CCPA rıza kapısı"ndan iOS OS izin sarmalayıcısına düzeltildi; hukuki uyumsuzluk `E3`.
6. **`C06` (Paket Referans Fiyatlaması):** İlk `19/130` iddiası `4` gerçek SKU'ya indirildi ve Faz 4'te tam `478` satırlık orantı denetimine genişletildi.
7. **`C07` (Hurda Getirisi Bazı):** Karışık birim karşılaştırması eşleştirilmiş malzeme oranlarına (`n=61`, medyan `%32,00`) düzeltildi.
8. **`C08` (Pazar Depozitosu İadesi):** `%13` kalıcı vergi çerçevesi `%12` kalıcı satış ücreti + `%1` iade edilebilir depozitoya düzeltildi.
9. **`C09` (Senaryo 1001 ve Sunucu XP Tablosu):** Senaryo `1001` *Evolution's Call* olarak düzeltildi; istemcide `0` çağrı yeri.
10. **`C10` (Modül Kapsamı Şeffaflığı):** Çıkarım oranı `11.832 / 100.972 = %11,72` çekirdek mantık/veri modülü olarak açıkça belgelendi.

---

## 3. Önerilen Okuma Sırası

1. Bu özet, [README.tr.md](../../README.tr.md) ve [METHODOLOGY.md](../../METHODOLOGY.md).
2. Kendi Steam kopyanızda `python verify/verify_all.py` çalıştırın ([verify/README.md](../../verify/README.md)) ve [Bağımsız Çapraz Doğrulama Eki (2026-12-18)](../../VERIFICATION_ADDENDUM_2026-12-18.md) belgesine bakın.
3. Dört kronolojik faz:
   - [Faz 1 – Lootbox ve Gacha Denetimi](phase1/01_lootbox_gacha_audit.md)
   - [Faz 2 – Para Kazanma, Bölgesel Fiyatlama, Düşüşler, Botlar ve Telemetri](phase2/02_deep_audit_monetization_bots_telemetry.md)
   - [Faz 3 – Ana Denetim](phase3/03_master_audit.md), [Düzeltmeler (`C01–C10`)](phase3_corrections/corrections_report.md) ve [Doğrulanamayan İddialar](phase3/unverified_claims.md)
   - [Faz 3 – Ekonomi Haritası](phase3/economy_map.md), [Oyuncu Veri Akışı](phase3/player_data_flow.md), [Olasılık Modelleri](phase3/probability_models.md), [Sezon İlerleyişi](phase3/season_progression.md), [Sürüm Farkı](phase3/version_diff.md)
   - [Faz 4 – Aşama 1 Raporu](phase4/04_phase4_stage1_report.md) ve çalışmalar: [Pazar](phase4/study1_market_wtb_min_fee.md), [Paketler](phase4/study2_bundle_deduction_pricing.md), [Deviation](phase4/study3_deviation_traits_shiny.md), [Canlı Yama ve Yeniden Doğrulama](phase4/study4_live_patch_delta_and_reverify.md)

---

## 4. Kanıt Seviyeleri ve Sınırlar

- `E1_PROVEN_STATIC`: İstemciye gönderilen tablolar, bytecode ve veri dosyalarında doğrudan kanıtlanır.
- `E2_MODEL_CONDITIONED`: İstemci verisine dayanan ancak model/varsayım gerektiren türetmeler.
- `E3_HYPOTHESIS_SERVER`: Sunucu taraflı davranış, canlı etkinleştirme, süresi dolmuş havuzlar ve hukuki/rıza sonuçları; [Doğrulanamayan İddialar](phase3/unverified_claims.md) ve [METHODOLOGY.md](../../METHODOLOGY.md) belgelerinde sınırlarıyla belgelenmiştir.

Bu arşiv **çevrimdışı statik analizdir**; çalışan oyuna bağlanmaz, bellek okumaz, oyun dosyalarını değiştirmez. 2026-12-18 tarihli bağımsız çapraz doğrulama eki yalnızca ikinci bir statik çözümleme hattıyla 18/18 doğrulamayı kayda geçirir; yeni iddia eklemez ve hiçbir kanıt seviyesini değiştirmez.
