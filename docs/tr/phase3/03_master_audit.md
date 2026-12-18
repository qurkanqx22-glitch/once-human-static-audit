# ONCE HUMAN — FAZ 3 DERİNLEMESİNE STATİK VERİ, EKONOMİ, OLASILIK VE TELEMETRİ DENETİM RAPORU (MASTER AUDIT)

> [!WARNING]
> **ERRATA / DÜZELTME NOTU (ŞEFFAFLIK KAYDI):** Bu belge, Faz 3 araştırmasının orijinal tarihî anlık görüntüsüdür. Rapor yayımlanmadan önce yapılan bağımsız yeniden denetimde **10 maddede düzeltme / netleştirme** yapılmıştır (ör. `SkinTimeBox` beklenen maliyeti `21,23 → 17,47` kutu, gerçek CAT1 şişirilmiş paket `19 → 3` benzersiz paket + Faz 4'te `7` tamamlama tuzağı, Market Center `%13 → %12` satış + `%1` iadeli depozito, `794` kuralda MECE ayrışım, `impPrivacy` iOS kapsamı ve `11.832 / 100.972` kapsam oranı).
> Güncel ve kesin düzeltilmiş metrikler için önce **[Faz 3 Düzeltme Raporu](../phase3_corrections/corrections_report.md)** ve **[Faz 4 (1. Aşama) Raporu](../phase4/04_phase4_stage1_report.md)** belgelerine bakın. Orijinal rapor, araştırma şeffaflığı gereği silinmeden arşivlenmiştir.


> [!NOTE]
> **Araştırma İlkesi ve Metodoloji:** Bu rapor, yalnızca yerel Steam PC kurulumundaki (`C:\Program Files (x86)\Steam\steamapps\common\Once Human`) statik arşivler, ayrıştırılmış Python 3.11 baytkodu (`11,832` `.pyc` modülü), `bindict` tabloları ve yerel DLL/PE meta verileri üzerinde **%100 çevrimdışı (offline) statik analiz** ile üretilmiştir. Çalışan oyun sürecine, belleğe veya anti-cheat mekanizmalarına dokunulmamıştır. Geliştirici peşinen suçlu kabul edilmemiş; statik olarak kanıtlanan bulgular ile sunucu taraflı doğrulanamayan mekanizmalar kesin sınırlarla ayrılmıştır. Tüm hassas API anahtarları maskelenmiştir.

## 1. Sürüm, Ortam ve Dosya Bütünlüğü Manifestosu (§30.1)

| Parametre | Değer |
|---|---|
| Analiz Tarihi | `2026-12-08 08:02:45` |
| Oyun Release Tag | `"tag version[1.68.5]"` |
| Patch Paketi (`Documents/versionPackage`) | `2464723` |
| Steam AppID | `2139460
` |
| Ayrıştırıcı (Parser) Sürümü | `oh_lib.py v3.0 (Python 3.11 shuffled opcode + BinDictDecoder + Node v26 ZSTD)` |
| Python Sürümü | `3.12.8` |
| Script Sürümü | `p3_build_core_data.py v1.0` |
| `ONCE_HUMAN.exe` SHA-256 (122,424,840 bayt) | `a8c25789a9c38414ca0c2d21d63211ad9df64c30ec6ae86972c5c30b94d97f58` |
| `script.npk` SHA-256 (375,099,404 bayt) | `1f56130cc09ae359df794db3281ad53ea15e08a42fa8a824f3e5d92dde2a0aa5` |
| `Documents\script.npk` SHA-256 (95,946,618 bayt) | `3e14b370bdbe11edb6a479f94e5697bd35093c4ee354f637206fd3b183dd7b94` |

### Alt Rapor Dizini (§31)
- **Ana Rapor:** `ONCE_HUMAN_DEEP_AUDIT_PART3.md`
- **Makine-Okunabilir Kayıtlar:** `audit_new_vectors_part3.json` · `audit_findings_part3.csv`
- **Ekonomi ve Pazar Haritası (Vektör G & H):** `audit_economy_map.md`
- **Oyuncu Veri Akışı, A/B Test ve Üçüncü Taraf SDK Envanteri (Test 4, Vektör M & N):** `audit_player_data_flow.md`
- **Sezon, Battle Pass, Saat Dilimi ve Varlık Koruma (Vektör J & O):** `audit_season_progression.md`
- **Olasılık, Crafting, Mod, Deviation ve Çok Varlıklı EV Modelleri (Test 5, Vektör I & R):** `audit_probability_models.md`
- **Ana Arşiv vs Yama Fark Analizi (Vektör P):** `audit_version_diff.md`
- **Doğrulanamayan İddialar ve Statik Analiz Sınırları:** `audit_unverified_claims.md`
- **Bağımsız Doğrulama Scripti:** `verify_all_findings_part3.py`

## 2. Yönetici Özeti: En Önemli 10 Yeni Bulgu ve Önceliklendirme (§32)

Faz 1 ve Faz 2 bulguları tekrar keşif olarak sayılmamıştır. Aşağıdaki 10 bulgu, Faz 3 kapsamında keşfedilen yeni sistemler ve zorunlu kanıt güçlendirme düzeltmeleri arasından 25 puanlık (§29) öncelik puanına göre sıralanmıştır:

### #1 — `F3-01` (24/25 · Kanıt: 5/5 · Vektör P) — Documents/script.npk Yaması ile Havuz 29 Lightforge Gem İlk Çekim Olasılığının 35.85 Kat Bastırılması (weight_rule 0 → 330003)
- **Sınıflandırma:** Öncelikli Bulgu | **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (Aynı Kurulumda Base vs Patch Diff)
- **Ana Metrik:** `3.720% -> 0.1038% (35.85x düşüş)`
- **Neden Önemli:** Ana istemci arşivinde düz 3.720% ağırlığa sahip Havuz 29 Lightforge Gem (item 20004) ödülü, ek yama paketi 2464723 ile geriye dönük olarak 1–5. çekimlerde bastırılmış (-362..-163), 1. çekim ihtimali 35.85 kat düşürülmüştür. Aynı yamada Havuz 39 (item 6: 700->175, -75%) ve Havuz 4 (11–21 arası ödüller azaltılıp 22–24 dolgu ağırlıkları 1100->1250 artırılmış) ağırlıkları da değiştirilmiş, 6 piyango havuzu (56->50) kaldırılmıştır.
- **Doğrulayan Dosyalar:** `script.npk :: game_common/data/lottery_new_pool_data.pyc (base)`, `Documents/script.npk (pkg 2464723) :: game_common/data/lottery_new_pool_data.pyc (patch)`, `Documents/script.npk (pkg 2464723) :: game_common/data/lucky_draw_weight.pyc (yeni kural 330003)`
- **Çağrı / Veri Zinciri:** `script.npk (base weight=372, weight_rule=0 -> 372/10000=3.720%) -> Documents/script.npk (2464723) (+rule 330003: [-362,-341,-268,-216,-163,...,+9628], weight_rule=330003 -> Draw1 10/9638=0.1038%)`
- **Hâlâ Araştırma Gerektiren Nokta:** Yamanın oyunculara yama notlarıyla açıklanıp açıklanmadığı ve Havuz 29 un o an hangi canlı tarihte aktif olduğu yerel dosyalarda yer almaz.

### #2 — `F3-03` (23/25 · Kanıt: 5/5 · Vektör J) — Battle Pass Seviye 21–50 Arasında Gizli Kademeli XP Kısıtlaması (0.6x / 0.5x / 0.4x) ve 371–450 Günlük "Flash Sale" İndirimi
- **Sınıflandırma:** Öncelikli Bulgu | **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (Veri Tabloları)
- **Ana Metrik:** `0.4x (-60% XP, Lv 41-50 Type 3); 371.96-450.42 gün Flash Sale`
- **Neden Önemli:** Oyuncu ilerledikçe Battle Pass XP kazanım çarpanı Type 2 de %50 ye, Type 3 te %40 a (Lv 41–50) düşürülürken yalnızca acemi senaryo (1001) telafi çarpanı (1.15x–7.5x) alır. Yeni BP sezonları (130001–150001) Lv 60 (29,500 XP) ötesinde Lv 200 e (99,500 XP) uzatılmıştır. Ayrıca 6 sezonda da "Luxurious Edition Flash Sale" (%10 indirim) 371.96–450.42 gün sürmektedir.
- **Doğrulayan Dosyalar:** `game_common/data/battle_pass_exp_control_data.pyc`, `game_common/data/battle_pass_params_data.pyc`, `game_common/data/battle_pass_discount_data.pyc`, `game_common/data/battle_pass_reward_data.pyc`
- **Çağrı / Veri Zinciri:** `battle_pass_exp_control_data[(lv, type)] -> factor (Type 2 Lv21-50: 0.5x; Type 3 Lv21-30: 0.6x, Lv31-40: 0.5x, Lv41-50: 0.4x); battle_pass_discount_data[100001..150001] -> 371.96..450.42 gün`
- **Hâlâ Araştırma Gerektiren Nokta:** battle_pass_exp_control_data tablosunun sunucuda hangi XP kaynaklarına (günlük/haftalık görev vs savaş/üretim eylem XP si) uygulandığı sunucu kodunda çalışır.

### #3 — `F3-04` (23/25 · Kanıt: 5/5 · Vektör I) — Deviation Özellik (Trait) Havuzlarında Olumsuz Özelliklerin 34x–69x Daha Yüksek Ağırlıklandırılması
- **Sınıflandırma:** Öncelikli Bulgu | **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (Tam Ağırlık Tablosu)
- **Ana Metrik:** `69:1 (Pool 3), 42:1 (Pool 1), 38:1 (Pool 2), 34:1 (Pool 4)`
- **Neden Önemli:** Deviation yakalama/üretim özellik havuzlarında olumsuz özellikler ezici ağırlıktadır: Havuz 3 te "Sedantary" ve "Stay Indoors" (ağırlık 69x2=138/227 = %60.79) iken "Crack Shot" ve "Psychic Kid" %0.441 (1/227, 69x nadir); Havuz 1 de 4 olumsuz özellik ("Clumsy", "Lazy" vb.) %57.73 (42:1); Havuz 2 de 4 olumsuz özellik %58.24 (38:1); Havuz 4 te 10 temel özellik %94.44 (34:1) ve 11 özel shiny özellik %0.000 ağırlıktadır.
- **Doğrulayan Dosyalar:** `game_common/data/deviation_quality_drop_data.pyc`, `game_common/data/deviation_quality_data.pyc`
- **Çağrı / Veri Zinciri:** `deviation_quality_drop_data[0]["weight_list"][pool_id] -> deviation_quality_data[trait_id]["quality_name"]`
- **Hâlâ Araştırma Gerektiren Nokta:** Oyunun arayüzünde Deviation özellik düşme oranları açıklanmadığından oyuncuların bu 34x–69x sapmadan haberdar olması mümkün değildir; sunucuda ek garanti/pity olup olmadığı yerel dosyada yoktur.

### #4 — `F3-05` (23/25 · Kanıt: 5/5 · Vektör R) — Mağaza Paketlerinde Şişirilmiş Referans Fiyatlar: 19 Pakette Liste Fiyatı Bileşenlerin Tekil Toplamından %12.5–%34.2 Daha Yüksek
- **Sınıflandırma:** Öncelikli Bulgu | **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (130 Tam Eşleşen Paket Çapraz Analizi)
- **Ana Metrik:** `19/130 paket (maks +34.2%: 5340 vs 3980 Crystgin)`
- **Neden Önemli:** Tam eşleşen 130 paketin 108 inde liste fiyatı bileşen toplamına eşitken, 19 pakette üstü çizili referans fiyat bileşenlerin tekil fiyat toplamından %12.5–%34.2 daha yüksektir (ör. Ebon Threnody Theme Pack 5340 vs 3980 Crystgin -> gösterilen %31.1 indirim gerçekte bileşen toplamına göre %7.5 tir; Starry Cuties 999900387 indirimsiz 2340 vs bileşen toplamı 2080 Crystgin).
- **Doğrulayan Dosyalar:** `game_common/data/store_data.pyc`, `game_common/data/store_single_item_price_data.pyc`, `client_data/gift_input_data_client.pyc`
- **Çağrı / Veri Zinciri:** `store_data[goods_id](is_combine=1, coin_num) vs sum(store_single_item_price_data[sub_item]["price"] for sub_item in gift_input_data_client[(item_no,0)]["common_items"])`
- **Hâlâ Araştırma Gerektiren Nokta:** Bileşenlerin bazılarının tekil satışı kapalı olup yalnızca paket içinde sunuluyor olabilir; yine de store_single_item_price_data üzerindeki tekil değerlemelerle tutarsızlık nettir.

### #5 — `F3-13` (23/25 · Kanıt: 5/5 · Vektör TEST-5) — TEST 5 Çok Varlıklı Beklenen Değer (EV) Modeli: 100 Crystgin Şans Çantalarında Doğrudan + Ingot Likit EV 14.53–20.23 Crystgin; T-Crystgin Süreli, Kuponlar Harcama Şartlı
- **Sınıflandırma:** Öncelikli Bulgu | **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (Tam Analitik & Pity Modeli)
- **Ana Metrik:** `14.53-20.23 Crystgin (100 harcamaya %14.5-%20.2 likit dönüş)`
- **Neden Önemli:** Uydurma kozmetik fiyatı atamadan yapılan çok varlıklı ayrışımda 100 Crystgin lik 3 ana şans çantasının likit Crystgin + Lightforge Ingot (160 Crystgin bazında) EV si 14.53–20.23 Crystgin arasında kalır (37570071: 20.23; 37570177: 14.53; 37570258: 0 kalıcı Crystgin + 8.12 süreli T-Crystgin + 11.18 Ingot). Ödüllerin %14–%27 si 300–500 Crystgin ek harcama şartlı kuponlardır. SkinTimeBox 37520001 de %98 kiralık düşer (2.12 gün EV/kutu).
- **Doğrulayan Dosyalar:** `client_data/gift_drop_normal_data_client.pyc`, `client_data/gift_drop_rare_data_client.pyc`, `game_common/data/gift_player_drop_rule_data.pyc`, `game_common/data/money_material_data.pyc`
- **Çağrı / Veri Zinciri:** `gift_input_data_client -> gift_drop_normal/rare_data_client -> çok varlıklı ayrışım (Crystgin, T-Crystgin, Ingot 20001, Relic 20002, harcama şartlı kupon, kiralık/kalıcı kozmetik)`
- **Hâlâ Araştırma Gerektiren Nokta:** Fiyatı tanımlanmamış kozmetiklerin öznel oyuncu değeri parasallaştırılmamış, ayrı oyun içi varlık sınıfı olarak raporlanmıştır.

### #6 — `F3-02` (22/25 · Kanıt: 5/5 · Vektör N) — Windows PC İstemcisinde Onay Kapısı Olmadan limit_ad_tracking=False ile AppsFlyer S2S ve Twitch/AFK Üçüncü Taraf Veri Aktarımı
- **Sınıflandırma:** Öncelikli Bulgu | **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (Tam 6 Aşamalı Python→HTTP Zinciri)
- **Ana Metrik:** `limit_ad_tracking=False (hardcoded); impPrivacy yalnızca iOS`
- **Neden Önemli:** impPrivacy.get_privacy_status() Windows PC de erken çıkış yaparak "get_privacy_status is only useful for ios" loglar. AppsFlyerReporter ise yerel gizli cihaz kimliği (DEVICE_ID_FILE_TEMP), GPU adı, genel IP ve satın alma tutarlarını (af_revenue/af_currency) limit_ad_tracking=False sabitiyle doğrudan AppsFlyer S2S uç noktasına gönderir; TwitchReporter ise https://api.thisisafk.com/partners/events adresine etkinlik raporlar.
- **Doğrulayan Dosyalar:** `unisdk_helper/platform_manager/AppsflyerReporter.pyc`, `unisdk_helper/gamereleated_members/impPrivacy.pyc`, `unisdk_helper/platform_manager/TwitchReporter.pyc`, `game_common/helper/TiktokHelper.pyc`
- **Çağrı / Veri Zinciri:** `AppsFlyerReporter.report_event() -> _need_report() [yalnızca _white_channels kontrolü] -> _send_request() [device_ids, GPU=_gpu_name, _ip, af_revenue, af_currency, limit_ad_tracking=False] -> HMAC-SHA256 -> HTTPS POST https://events.appsflyer.com/v1.0/s2s/{first_open|session|inapp}/app/...`
- **Hâlâ Araştırma Gerektiren Nokta:** Ülke/kanal bazında _white_channels listesinin canlı oturumda hangi PC kanallarını kapsadığı ve oyunun ilk açılış EULA/UniSDK WebView onay akışının bu çağrıyı önceden engelleyip engellemediği dinamik ağ izleme gerektirir.

### #7 — `F3-06` (22/25 · Kanıt: 5/5 · Vektör H) — Oyuncu Pazarında (Market Center & WTB) Çift Katmanlı Komisyon (%13 Energy Link / %9 Crystgin), 5% Dayanıklılık Kaybı ve CBG 30 Günlük Yeniden Satış Kilidi
- **Sınıflandırma:** Öncelikli Bulgu | **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (Tam Pazar Parametreleri)
- **Ana Metrik:** `13.0% EL (1% listeleme + 12% satış); 9.0% Crystgin (1% + 8%)`
- **Neden Önemli:** Market Center da satıcılar Energy Link satışlarında %1 peşin listeleme + %12 işlem kesintisiyle toplam %13 kaybeder (net %87); Crystgin ticaretinde kesinti %1 + %8 = %9 dur (net %91). Ekipman listeleme %5 dayanıklılık düşürür (min %20). NetEase CBG (Treasure Room) yalnızca 191 eşyayı kapsar, Lv 30 + 7 gün şartı ve alım sonrası 30 günlük yeniden satış kilidi uygular.
- **Doğrulayan Dosyalar:** `game_common/data/marketplace_param_data.pyc`, `game_common/data/marketplace_wtb_param_data.pyc`, `game_common/data/cbg_global_params.pyc`, `game_common/data/cbg_item_data.pyc`
- **Çağrı / Veri Zinciri:** `marketplace_param_data[marketcenter_put_on_storage_fee_percent=100 bps + marketcenter_trade_fee_percent_v2=1200/800 bps]; durability_rate_reduction_value=500 (5%); cbg_buy_item_binding_time=30 gün`
- **Hâlâ Araştırma Gerektiren Nokta:** Global sunucularda Crystgin (1004) ile P2P pazar işleminin hangi senaryolarda açık olduğu sunucu anahtarıyla (marketcenter_money_type) yönetilir.

### #8 — `F3-07` (22/25 · Kanıt: 5/5 · Vektör G) — Ekonomi ve Hurda Darboğazı: 747 Eşyada Ortalama %12.18 (Medyan %7.69) Hurda Geri Dönüşü, Q5 Mod Sökümünde %0 Energy Link İadesi ve 4x Artan Mod Reroll Maliyeti
- **Sınıflandırma:** Öncelikli Bulgu | **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (747 Üretim/Söküm + 72 Mod + 70 Reroll Kaydı)
- **Ana Metrik:** `Medyan 7.69% (Ort 12.18%) salvage; Q5 Mod: 0% EL, 70% Parça; 4x Reroll`
- **Neden Önemli:** Eşleştirilen 747 eşyanın 746 sında söküm geri dönüşü %50 nin altındadır (medyan %7.69). Efsanevi (Q5/Q6) bir Modu +6 ya yükseltmek 57,000 Energy Link ve 990 Mod Parçası gerektirir; söküldüğünde Energy Link in tamamı (%100 kayıp) ve Mod Parçalarının %30 u silinir. Q5 alt-nitelik yeniden zar (reroll) maliyeti 1. denemede 30 dan 7. denemede 120 Sand of Creation a (4x) çıkar ve Sun/Lunar alt-nitelik reroll limiti 1 ile sınırlıdır.
- **Doğrulayan Dosyalar:** `game_common/data/forge_data.pyc`, `game_common/data/item_forge_dis_data.pyc`, `game_common/data/mod_enhance_data.pyc`, `game_common/data/mod_entry_reroll_consume_data.pyc`, `game_common/data/mod_sys_const_data.pyc`
- **Çağrı / Veri Zinciri:** `forge_data[cost_item_list] vs item_forge_dis_data[breaked_output_item_list]; mod_enhance_data[(type,5,1..6)] -> 57000 EL (0% iade), 990 Mod Parts (693 = 70% iade); mod_entry_reroll_consume_data -> 30..120 Sand of Creation`
- **Hâlâ Araştırma Gerektiren Nokta:** Sunucu taraflı sezon ortası geri ödeme etkinlikleri yerel statik tablolarda sabit değildir.

### #9 — `F3-09` (22/25 · Kanıt: 5/5 · Vektör TEST-3) — TEST 3 Yeniden Değerlendirme ve Önceki Bulgu Düzeltmesi: store_single_item_price_data (251/478) Paket Düşüm Tablosudur; store_data da 374/720 Ürün Tam Süreli İndirimlidir
- **Sınıflandırma:** Önceki Bulgu Düzeltmesi / Kanıt Güçlendirme | **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (Baytkod Çağıran Analizi + Zaman Penceresi Ayrımı)
- **Ana Metrik:** `372 Cat-A + 2 Cat-E = 374/720 tam süreli; 137/720 gerçek indirim öncesi tam fiyat; 251/478 paket düşüm tablosu`
- **Neden Önemli:** Faz 2 de doğrudan vitrin indirimi sanılan store_single_item_price_data (251/478) tablosunun istemcideki TEK çağırıcısı impSysStore.get_gift_minus_price olup, sahip olunan paket içi eşyaların paket fiyatından düşümünü hesaplar (düzeltildi). store_data daki 720 indirimli kayıtta ise 372 ürün (Cat A) tüm satış ömrü boyunca %100 indirimli, 2 ürün (Cat E) süresiz indirimli, 124 ürün (Cat B) 365+ gün indirimli, buna karşın 137 ürün (Cat D) veritabanında gerçek indirim öncesi tam fiyat dönemine sahiptir.
- **Doğrulayan Dosyalar:** `game_common/data/store_data.pyc`, `game_common/data/store_single_item_price_data.pyc`, `entities/clientavatar_members/impSysStore.pyc::get_gift_minus_price`
- **Çağrı / Veri Zinciri:** `impSysStore.get_gift_minus_price(goods_id) -> store_single_item_price_data[sub_item_no]["discount_price" if discount else "price"]`
- **Hâlâ Araştırma Gerektiren Nokta:** Yerel istemci dosyaları geçmiş canlı satış/fiyat günlüklerini (historical transaction logs) barındırmaz; bu nedenle bir ürünün geçmiş bir yamada tam fiyattan satılıp satılmadığı tam olarak kanıtlanamaz.

### #10 — `F3-10` (21/25 · Kanıt: 5/5 · Vektör TEST-2) — TEST 2 Yeniden Değerlendirme: 794 Drop Limitinin 448 i Tek Seferlik Görev/Açılış Kilidi, Yalnızca 198 i Aktif-Bağlı-Tekrarlayan Farm Limitidir (cycle_type 0=dk, 1=gün)
- **Sınıflandırma:** Önceki Bulgu Düzeltmesi / Kanıt Güçlendirme | **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (1,102 Kural + ModDataHelper Baytkodu)
- **Ana Metrik:** `198 aktif+bağlı tekrarlayan (189 ulaşılabilir, 9 ulaşılamaz); 448 tek seferlik kilit; 47 süresi dolmuş`
- **Neden Önemli:** 794 kuralın tamamı gerçek farm limiti değildir: 448 i tek seferlik (cap=1, len=99999/999999) görev/ödül kilidi, 47 si süresi dolmuş, 124 ü istemci ödül tablolarına bağlı değildir. Gerçek anlamda aktif, eşyaya bağlı ve dönemsel yenilenen limit sayısı 198 dir (189 u normal oyunda ulaşılabilir). 360 kural hesap paylaşımlı, 434 ü karakter bazlıdır; 214 kuralda bless mekaniği, 25/794 (tüm 1102 de 246) kuralda half_rate üstel düşüş bulunur.
- **Doğrulayan Dosyalar:** `game_common/data/gift_player_drop_rule_data.pyc`, `client_data/gift_drop_normal_data_client.pyc`, `client_data/gift_drop_rare_data_client.pyc`, `game_common/Mod/ModDataHelper.pyc::get_mod_v2_shiny_chest_remain_time`
- **Çağrı / Veri Zinciri:** `ModDataHelper.get_mod_v2_shiny_chest_remain_time() -> cycle = (60 if cycle_type==0 else 86400) * cycle_length; account_player_endows if is_account_shared else player_endows`
- **Hâlâ Araştırma Gerektiren Nokta:** İstemci tablolarına bağlı olmayan 124 kuralın sunucu taraflı etkinliklerde kullanılıp kullanılmadığı yerel dosyalardan doğrulanamaz.

## 3. Tüm Faz 3 Bulguları Önceliklendirme ve Puanlama Matrisi (§29)

> [!IMPORTANT]
> **Kanıt Enflasyonu Yasağı (§29):** Yüksek ekonomik etki puanı, teknik kanıt düzeyini yükseltmez. Örneğin `F3-08` (Hotfix/Öneri altyapısı, Ekonomik=4, Kanıt=3) ve `F3-11` (Bot eşleştirme, Kanıt=2) açıkça **"Acil Araştırılması Gereken Hipotez"** sınıfında tutulmuştur.

| Sıra | ID | Vektör | Kategori | Ekonomik (0-5) | Kapsam (0-5) | Bilgilendirme Açığı (0-5) | Teknik Kanıt (0-5) | Tekrarlanabilirlik (0-5) | Toplam (/25) | Ana Metrik |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | `F3-01` | `P` | Öncelikli Bulgu | 5 | 4 | 5 | 5 | 5 | **24** | `3.720% -> 0.1038% (35.85x düşüş)` |
| 2 | `F3-03` | `J` | Öncelikli Bulgu | 4 | 5 | 4 | 5 | 5 | **23** | `0.4x (-60% XP, Lv 41-50 Type 3); 371.96-450.42 gün Flash Sale` |
| 3 | `F3-04` | `I` | Öncelikli Bulgu | 3 | 5 | 5 | 5 | 5 | **23** | `69:1 (Pool 3), 42:1 (Pool 1), 38:1 (Pool 2), 34:1 (Pool 4)` |
| 4 | `F3-05` | `R` | Öncelikli Bulgu | 4 | 4 | 5 | 5 | 5 | **23** | `19/130 paket (maks +34.2%: 5340 vs 3980 Crystgin)` |
| 5 | `F3-13` | `TEST-5` | Öncelikli Bulgu | 5 | 4 | 4 | 5 | 5 | **23** | `14.53-20.23 Crystgin (100 harcamaya %14.5-%20.2 likit dönüş)` |
| 6 | `F3-02` | `N` | Öncelikli Bulgu | 2 | 5 | 5 | 5 | 5 | **22** | `limit_ad_tracking=False (hardcoded); impPrivacy yalnızca iOS` |
| 7 | `F3-06` | `H` | Öncelikli Bulgu | 4 | 5 | 3 | 5 | 5 | **22** | `13.0% EL (1% listeleme + 12% satış); 9.0% Crystgin (1% + 8%)` |
| 8 | `F3-07` | `G` | Öncelikli Bulgu | 4 | 5 | 3 | 5 | 5 | **22** | `Medyan 7.69% (Ort 12.18%) salvage; Q5 Mod: 0% EL, 70% Parça; 4x Reroll` |
| 9 | `F3-09` | `TEST-3` | Önceki Bulgu Düzeltmesi / Kanıt Güçlendirme | 4 | 4 | 4 | 5 | 5 | **22** | `372 Cat-A + 2 Cat-E = 374/720 tam süreli; 137/720 gerçek indirim öncesi tam fiyat; 251/478 paket düşüm tablosu` |
| 10 | `F3-10` | `TEST-2` | Önceki Bulgu Düzeltmesi / Kanıt Güçlendirme | 3 | 4 | 4 | 5 | 5 | **21** | `198 aktif+bağlı tekrarlayan (189 ulaşılabilir, 9 ulaşılamaz); 448 tek seferlik kilit; 47 süresi dolmuş` |
| 11 | `F3-15` | `O` | Teknik Olarak Doğrulanmış İkincil Bulgu | 3 | 5 | 3 | 5 | 5 | **21** | `29,588 transfer puanlı eşya; 7,307 taşma dönüşümlü; Posta: 24s / 30s / 720s / sınırsız` |
| 12 | `F3-08` | `M` | Acil Araştırılması Gereken Hipotez | 4 | 5 | 4 | 3 | 5 | **21** | `HotfixHelper (replace_func + update_data); 356 bayrak/gray modülü` |
| 13 | `F3-12` | `TEST-4` | Öncelikli Bulgu | 1 | 5 | 4 | 5 | 5 | **20** | `12+ kategori (MAC, IPv4/6, UDID, IMEI/OAID/CAID, GPU/CPU, C:\ Disk, SteamID, ISP)` |
| 14 | `F3-14` | `G` | Önceki Bulgu Düzeltmesi / Kanıt Güçlendirme | 3 | 5 | 2 | 5 | 5 | **20** | `141 para birimi; 1001=Starchrom (düzeltme), 2004=Energy Link (1:1 Astral Sand)` |
| 15 | `F3-18` | `N` | Teknik Olarak Doğrulanmış İkincil Bulgu | 1 | 5 | 3 | 5 | 5 | **19** | `208 dosya, 19 UniSDK modülü, CEF Chromium 109.0.5414.120, OpenSSL 1.0.0d` |
| 16 | `F3-17` | `L` | Teknik Olarak Doğrulanmış İkincil Bulgu | 3 | 3 | 2 | 5 | 5 | **18** | `8-17 AI üssü (pop 0-999); Devil ölüm: +150% drop; PvP Deviation: 0.63x` |
| 17 | `F3-16` | `K` | Teknik Olarak Doğrulanmış İkincil Bulgu | 2 | 5 | 2 | 4 | 5 | **18** | `0.441x - 3.11x max_hp (337 senaryo ayarı + 3,825 zorluk prototipi)` |
| 18 | `F3-11` | `TEST-1` | Acil Araştırılması Gereken Hipotez | 2 | 4 | 4 | 2 | 5 | **17** | `3,114 EU + 3,105 CN bot profili & 120/180sn config; 0 istemci çağrısı` |

## 4. Zorunlu Kanıt Güçlendirme Testleri Özeti (§17)

### TEST 1 — Bot ve Eşleştirme Mekaniği (6 Katmanlı Ayrım)
| Katman | Statik Durum | Kanıt / Bulgular |
|---|---|---|
| 1. Bot profillerinin bulunması | **KANITLANDI** | `dummy_player_info_data.pyc` içinde **3,114 EU** ve **3,105 CN** sahte profil; `DummyUidHelper.batch_get_dummy_config_id` (`region_dummy_uid_data`) mevcut. |
| 2. Bot kullanıcı adlarının rezerve edilmesi | **KANITLANDI** | `pvp_robot_name_lib.pyc` -> `game_common/utility.pyc::check_uds_robot_name` bot isimlerini oyuncu adlandırmasından ayırır. |
| 3. Bot eşleştirme zamanlayıcısının bulunması | **KANITLANDI (Config)** | `matching_room_parameters_data.pyc`: `time_trigger_for_robot_matching=120/180` sn, `rounds_consecutive_lose_triggered_protection=1/2/4`, `score_default=800/1200`. |
| 4. Gerçek maç oluşturma kodunun bot ataması | **KANITLANAMADI (Sunucu)** | Tüm `11,832` istemci `.pyc` dosyasında `time_trigger_for_robot_matching`, `rounds_consecutive_lose_triggered_protection` veya `dummy_player_info_data` okuyan **0** fonksiyon vardır. İstemci (`impRoomMatchAvatar.pyc`, `CompRoomMatch.pyc`) yalnızca `req_match_room` gönderir ve `match_room_info_sync` işler. |
| 5. Botun gerçek oyuncu gibi gösterilmesi | **KANITLANAMADI (Sunucu)** | İstemci UI kodunda bot bayrağını kasten gizleyen bir maskeleme çağrısı statik olarak bulunmamıştır (`is_robot`/`is_dummy_player` için 0 istemci çağrısı). |
| 6. Performansa bağlı dinamik eşleştirme | **KANITLANAMADI (Sunucu)** | Yenilgi serisi koruma parametresi tabloda bulunsa da eşleştirme motoru tamamen sunucuda çalışır; canlı aktivasyon statik analizle ispatlanamaz. |

### TEST 2 — 794 Drop Limiti Detaylı Ayrıştırma
`gift_player_drop_rule_data.pyc` toplam **1,102** kural içerir; bunların **794** tanesinde `cycle_num < 999999` veya `max_cycle_num > 0` koşulu mevcuttur. Ancak bu 794 kaydın tamamı gerçek tekrarlayan farm limiti değildir:

- **Aktif vs Süresi Dolmuş (2026-12-08 itibarıyla):** **747** aktif, **47** süresi dolmuş (`expired_time < 2026-12-08`), **0** gelecek tarihli.
- **Eşya/Ödül Bağlantısı:** **670** kural `gift_drop_normal/rare_data_client.pyc` içinde gerçek ödüllere bağlı; **124** kural istemci ödül tablolarında bağlantısız (sunucu taraflı veya artık). **630** kural hem aktif hem bağlı.
- **Tek Seferlik Kilitler vs Gerçek Tekrarlayan Limitler:** **448** kural tek seferlik görev/ödül kilididir (`type=1, len=99999, cap=1`: 221; `len=999999, cap=1`: 203; `len=999, cap=1`: 14). Gerçek anlamda **aktif + bağlı + tekrarlayan** farm limiti sayısı **198** dir (**189** u normal oyunda pratikte ulaşılabilir, **9** u düşük drop ihtimali/yüksek tavan nedeniyle pratikte ulaşılamaz).
- **Hesap vs Karakter & Mekanikler:** **360** kural hesap paylaşımlı (`is_account_shared=True` -> `account_player_endows`), **434** kural karakter bazlı (`player_endows`); **214** kuralda `bless` mekaniği, **25/794** (tüm 1,102 de **246**) kuralda `half_rate > 0` üstel olasılık düşüşü (`prob *= (1-half_rate)**half_times -> 1e-06`) mevcuttur.
- **`cycle_type` Birim Kanıtı:** `game_common/Mod/ModDataHelper.pyc::get_mod_v2_shiny_chest_remain_time` baytkodu kesinleştirir: `cycle_type == 0` **dakika** (`60 * cycle_length`, 162 kural), `cycle_type == 1` **gün** (`86400 * cycle_length`, 632 kural).

### TEST 3 — Sahte İndirim ve Tarihsel Fiyat Yeniden Denetimi (Önemli Düzeltme)
- **Önceki Faz 2 Düzeltmesi (`store_single_item_price_data.pyc`, 251/478):** İstemci genelinde bu tablonun **TEK** çağırıcısı `entities/clientavatar_members/impSysStore.pyc::get_gift_minus_price` fonksiyonudur. Bu tablo doğrudan mağaza vitrinindeki üstü çizili indirim tablosu DEĞİLDİR; oyuncu bir paketteki eşyalardan birine zaten sahipse, paket indirimdeyken `discount_price`, tam fiyattayken `price` değerini paket tutarından düşmek için kullanılır.
- **`store_data.pyc` Yeniden Hesaplaması (`sale_rate < 1.0` olan 720 ürün; 719 u `1004` Crystgin, 1 i `2014`):**
  - **Cat A (`372` ürün, tamamı `1004` Crystgin):** Sonlu satış penceresi (`enable_start` ve `enable_end` tanımlı) VE indirim süresi tüm satış ömrünün **%100 ünü** kapsar (bu veritabanı anlık görüntüsünde hiç tam fiyattan listelenmemiştir).
  - **Cat E (`2` ürün):** `rate_start=0` ve `rate_end=0` -> bitiş tarihi olmaksızın kalıcı indirim.
  - **Cat B (`124` ürün):** Kalıcı raf (`enable_end=NONE`) üzerinde `>365` günlük indirim (bitiş sonrası tam fiyata döner).
  - **Cat D (`137` ürün):** `rate_start > enable_start + 1 gün` -> **veritabanında gerçek bir indirim öncesi tam fiyat dönemi bulunur.**
  - **Cat C (`21` ürün):** Kalıcı rafta `<=365` gün lansman indirimi; **Cat F (`64` ürün):** Sonlu satış penceresinde kısmi süreli indirim.
- **Tarihsel Satış Kaydı Eksikliği (Açık Beyan):** Yerel istemci dosyaları yalnızca mevcut anlık yapılandırmayı (ve Vektör P deki base vs patch farkını) içerir; geçmişte canlı mağazada gerçekleşmiş işlem/fiyat kayıtları (historical sales ledger) yerel olarak mevcut değildir.

### TEST 4 — Telemetri ve Veri Aktarımı (6 Aşamalı Zincir Özeti)
Tam 6 aşamalı tablo ve Mermaid diyagramı `audit_player_data_flow.md` dosyasındadır. Özet zincirler:
1. **NetEase DRPF:** `Win32/UniSDK -> impDrpf._get_base_drpf_common_info() / _get_player_drpf_common_info() -> impDrpf._drpf_common() -> SocialPlatform.channel_drpf() -> ChannelBase.channel_drpf() [_add_drpf_special_fields + json.dumps] -> unisdk.DRPF(json_str) -> [NATIVE C++ SINIRI: NtUniSdkBase.dll -> https://drpf-{gameid}.proxima.nie.{easebar|netease}.com]`. *Ayrım:* `FPS_EXCEPT_KEYS` yüksek frekanslı FPS loglarından MAC/ISP/IMEI/VIP alanlarını çıkarır; `ShoppingMallLog.send_recommend_log` yalnızca 7 mağaza alanı + 3 zorunlu alanı (`type, project, source`) beyaz listeler.
2. **AppsFlyer S2S (Windows PC):** `AppsFlyerReporter.report_event() -> _need_report() [yalnızca _white_channels; PC rıza kapısı yok] -> _send_request() [device_ids, GPU=_gpu_name, _ip, af_revenue, af_currency, limit_ad_tracking=False] -> HMAC-SHA256 -> HTTPS POST https://events.appsflyer.com/v1.0/s2s/...`.
3. **Twitch / AFK Partner Attribution:** `TwitchReporter.do_report() -> json.dumps({request_id, streamer, event, game, username, currency, value}) -> curl.async_http_post -> https://api.thisisafk.com/partners/events`.
4. **Mağaza Büyük Veri Öneri:** `MallBigDataHelper._create_request() -> SimpleAsyncHTTPClient2 -> POST https://h73na-udataresys-extranet.nie.easebar.com/recommender/play` (tüm gömülü tokenlar maskelenmiştir).

### TEST 5 — Çok Varlıklı Beklenen Değer (EV) Özeti
Ayrıntılı matematiksel dağılımlar `audit_probability_models.md` dosyasındadır. Fiyatı tanımlanmamış kozmetiklere uydurma fiyat atanmamıştır:

| Paket / Kutu | Maliyet | Pity | Kalıcı Crystgin EV | Süreli T-Crystgin EV | Ingot (`20001`) EV | Likit Toplam EV (@160 / @80) | Relic (`20002`) EV | Harcama Şartlı Kupon Olasılığı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `37570071` Black Friday Special Pack | 100 Crystgin | 20 | 9.70 | 0.00 | 0.06585 | **20.23** / 14.97 | 0.00 | %27.0 (300–500 ek harcama) |
| `37570177` Lightforge Lucky Bag | 100 Crystgin | 20 | 4.89 | 0.00 | 0.06026 | **14.53** / 9.71 | 0.42 | %14.0 (300–500 ek harcama) |
| `37570258` Limited-time Return Lucky Bag | 100 Crystgin | 20 | 0.00 | 8.12 | 0.06988 | **19.30*** / 13.71* | 0.32 | %27.0 (300–500 ek harcama) |
| `37570343` Surprise Lucky Gift Box (düzeltildi) | Özel/Etkinlik | 0 | 0.00 | 0.00 | 0.00400 | **0.64** / 0.32 | 0.00 | Kozmetik / Token ağırlıklı |
| `37520001` SkinTimeBox | Kutu | — | — | — | — | %2 kalıcı / %98 kiralık | — | 2.12 gün EV/kutu (~21.2 kutu = 45 gün) |

*Not: `37570258` içindeki `8.12` tutarı kalıcı Crystgin değil, `is_limit_time=True` özellikli **süreli T-Crystgin** (`1005`) olup yalnızca Ingot bazlı kalıcı değer `11.18` (@160) / `5.59` (@80) Crystgin dir.*

## 5. Vektör G–R Sentezi ve Gösterilen Değer vs Gerçek Değer Sınıflandırması (§18–§28)

- **Vektör G (Ekonomi Haritası):** `141` para birimi çözümlendi (`1001=Starchrom`, `2004=Energy Link -> 1:1 Astral Sand`, `1005=T-Crystgin` süreli). 747 eşyada hurda/söküm geri dönüşü medyan **%7.69** (ort **%12.18**). Q5 Mod sökümünde **%0** Energy Link ve **%70** Mod Parçası iadesi. Detay: `audit_economy_map.md`.
- **Vektör H (Marketplace & CBG):** Market Center ve WTB komisyonu Energy Link te **%13** (%1 peşin listeleme + %12 satış = satıcı net **%87**), Crystgin de **%9** (%1 + %8 = net **%91**). Ekipman listeleme **%5** dayanıklılık kaybı getirir. CBG (Treasure Room) `191` eşya, Lv 30 + 7 gün şartı ve **30 gün** alım sonrası yeniden satış kilidine sahiptir. Detay: `audit_economy_map.md`.
- **Vektör I (Crafting, Mod, Deviation Olasılıkları):** Deviation özellik havuzlarında olumsuz özellikler **34x–69x** daha ağır (%57.7–%94.4). Q5 Mod alt-nitelik yeniden zar (reroll) maliyeti **30 → 120** (4x) artar; Sun/Lunar reroll limiti **1** dir. Mod Dönüşüm tablosunda (`mod_level_lib_data 5201–5208`) açıklanan Epic olasılıkları gerçeğe yakındır veya oyuncu lehinedir (`5203`: %40 beyan vs %48.03 gerçek; ancak en yüksek kombinasyon `[4,3,3,2]` yalnızca `%0.787`). Detay: `audit_probability_models.md`.
- **Vektör J & O (Sezon, Battle Pass, Varlık Koruma):** BP Lv 1–60 = `29,500 XP` (yeni sezonlarda Lv 200 = `99,500 XP`); `battle_pass_exp_control_data` Lv 21–50 de XP yi **0.6x / 0.5x / 0.4x** oranında kısar. 6 sezonun tamamında "Luxurious Edition Flash Sale" **371.96–450.42 gün** sürer. `113` tablo `timezone_related=True` / `fix_gmt8` kullanır. Posta saklama: Tip 5 (`24s`), Tip 6 (`30s`), Tip 1/4 (`720s`), Tip 2/3 (`-1` süresiz). `29,588` eşya Eternaland transfer puanına, `7,307` eşya çanta taşma dönüşümüne tabidir. Detay: `audit_season_progression.md`.
- **Vektör K & L (PvE & PvP / RaidZone):** Senaryolar arası düşman HP çarpanı **0.441x–3.11x** (`337` kayıt), Public Event ler 6 kademeli (`reward_level_0..5`). PvP de şema yıldız (`0.6` / mod 3 te `0.0`), nadirlik (`0.8–1.0`) ve Deviation (`0.63x`) sıkıştırılır; Devil kaos ölümü +%150 drop cezası getirir. AI robot üsleri 52 sabit şablondan oluşur ve sunucu yaşı × nüfusa göre **8–17** adet üretilir.
- **Vektör M & N (A/B Test & Üçüncü Taraf SDK):** `356` bayrak/gray modülü (`159` altyapı/hotfix, `42` teklif/kohort, `5` öneri/UDS); `HotfixHelper.pyc` istemci güncellemesi olmadan kod ve veri tablosu değiştirebilir. `208` yerel ikili/yapılandırma ve `19` UniSDK modülü envanterlendi; PC de `AppsFlyerReporter` rıza kapısı olmadan `limit_ad_tracking=False` ile S2S gönderim yapar; gömülü `libcef.dll` (Chromium 109) ve `cc_bin/libeay32.dll` (OpenSSL 1.0.0d) EOL sürümlerdedir. Detay: `audit_player_data_flow.md`.
- **Vektör P (Base vs Patch Diff):** `Documents/script.npk` (`versionPackage=2464723`) içinde `2,342` dosya (`41` yeni, `827` değişen, `1,474` aynı); `538` veri tablosu ve `81` kod modülü farklı. En kritik değişiklik: Havuz 29 `(29,15)` Lightforge Gem e yeni `330003` bastırma kuralı eklenerek 1. çekim ihtimalinin **`3.720% → 0.1038%`** (**35.85x** düşüş) indirilmesi. Detay: `audit_version_diff.md`.

### Vektör R — Gösterilen Değer vs Gerçek Değer Çapraz Sınıflandırma Tablosu (§28)

| İncelenen Karşılaştırma | Sınıflandırma (§28 Taksonomisi) | Doğrulanmış Metrik |
|---|---|---|
| Mağaza paket liste fiyatı vs bileşen tekil toplamı (19/130 paket) | **Sayısal uyuşmazlık / Teknik olarak doğru fakat ekonomik olarak yanıltıcı olabilecek sunum** | `19/130 paket (+%12.5 ile +%34.2 şişirilmiş referans fiyat)` |
| Battle Pass Luxurious Edition "Flash Sale" süresi (6/6 sezon) | **Görsel sunum kaynaklı yanlış izlenim** | `371.96–450.42 gün (12–15 aylık "Flash Sale")` |
| Havuz 29 Lightforge Gem yama ile erken çekim bastırması (330003) | **Sayısal uyuşmazlık / Eksik açıklama** | `Draw 1: 3.720% -> 0.1038% (35.85x düşüş)` |
| Deviation özellik (trait) havuzu ağırlık dağılımı (Pool 1–4) | **Eksik açıklama** | `Olumsuz özellikler 34x–69x daha ağır (%57.7–%94.4)` |
| Battle Pass Lv 21–50 XP çarpanı düşüşü (battle_pass_exp_control_data) | **Eksik açıklama** | `0.6x / 0.5x / 0.4x kademeli XP kısıtlaması` |
| Mağaza süreli indirimleri (374/720 tam satış penceresi indirimli) | **Görsel sunum kaynaklı yanlış izlenim / Veri yetersizliği (geçmiş satış günlüğü yok)** | `372 Cat-A + 2 Cat-E (ancak 137 Cat-D gerçek tam fiyat dönemi içerir)` |
| 100 Crystgin Şans Çantaları (37570071 / 177 / 258) | **Teknik olarak doğru fakat ekonomik olarak yanıltıcı olabilecek sunum** | `Likit EV 14.53–20.23 Crystgin + %14–%27 harcama şartlı kupon` |
| SkinTimeBox (37520001) kozmetik kalıcılığı | **Belirsiz açıklama / Teknik olarak doğru fakat ekonomik olarak yanıltıcı** | `%2 kalıcı, %98 kiralık (2.12 gün EV/kutu -> 45 gün eşiği ~21.2 kutu)` |
| Mod Dönüşümü (mod_level_lib_data 5201–5208) açıklanan vs gerçek % | **Doğrulanan / Oyuncu Lehine veya Tutarlı Sunum** | `5201: 20% vs 19.86%; 5202: 30% vs 30.25%; 5203: 40% vs 48.03% (+8.03%)` |
| Salvage & Q5 Mod Sökümü vs Üretim/Yükseltme Maliyeti | **Eksik açıklama** | `747 eşya medyan %7.69 geri dönüş; Q5 Mod: %0 EL, %70 Parça` |
| Sunucu taraflı bot maç enjeksiyonu ve dinamik A/B fiyatlandırma iddiaları | **Veri yetersizliği nedeniyle doğrulanamayan iddia** | `İstemcide 0 canlı çağrı / sunucu yürütmesi çevrimdışı görülemez` |

## 6. Bilinmeyenler ve Statik Analiz Sınırları Özeti (§32)

Statik istemci analiziyle kesinleştirilemeyen tüm mekanizmalar (sunucu taraflı bot eşleştirme, canlı `HotfixHelper` yükleri, geçmiş mağaza satış kayıtları, `NtUniSdkBase.dll` native HTTP gövdesi, dinamik parti boss HP ölçeği, sunucu taraflı chargeback/rollback eşikleri) eksiksiz olarak `audit_unverified_claims.md` raporunda belgelenmiştir.
