# Once Human — Bağımsız Statik Denetim Arşivi (Türkçe)

**Diller / Languages:** [English](README.md) | [简体中文](README.zh-CN.md) | **Türkçe**

[![Kapsam](https://img.shields.io/badge/Kapsam-Faz%201%E2%80%934%20%2B%2010%20D%C3%BCzeltme-blue)](docs/tr/MASTER_SUMMARY.md)
[![Yöntem](https://img.shields.io/badge/Y%C3%B6ntem-%25100%20%C3%87evrimd%C4%B1%C5%9F%C4%B1%20Statik%20Analiz-brightgreen)](METHODOLOGY.md)
[![So%C4%9Fuk Do%C4%9Frulama](https://img.shields.io/badge/So%C4%9Fuk%20Do%C4%9Frulay%C4%B1c%C4%B1-18%20Kontrol%20PASS-success)](verify/README.md)
[![Oyun Dosyas%C4%B1 Yok](https://img.shields.io/badge/DMCA%20Hijyeni-S%C4%B1f%C4%B1r%20Tescilli%20%C4%B0kili-informational)](LICENSE)


## Hızlı Erişim

| Ne yapmak istiyorsunuz? | Açın |
| :--- | :--- |
| Dört fazın özeti (20 bulgu + `C01–C10`) | [Türkçe Ana Özet](docs/tr/MASTER_SUMMARY.md) · [English](docs/en/MASTER_SUMMARY.md) · [简体中文](docs/zh-CN/MASTER_SUMMARY.md) |
| 17 temel vektör + 1 genişletilmiş kontrol kendi Steam kopyanızda doğrulama | [verify/README.md](verify/README.md) · [verify/verify_all.py](verify/verify_all.py) |
| 2026-12-18 canlı sürüm bağımsız çapraz doğrulama | [VERIFICATION_ADDENDUM_2026-12-18.md](VERIFICATION_ADDENDUM_2026-12-18.md) |
| Yöntem, kanıt seviyeleri ve iddia edilmeyenler | [METHODOLOGY.md](METHODOLOGY.md) · [Doğrulanamayan İddialar](docs/tr/phase3/unverified_claims.md) |
| Tüm raporlar, veriler ve araçlar | [Depo Haritası](#depo-haritası) |

## Depo Haritası

| Bölüm | Yol |
| :--- | :--- |
| Ana özet (TR / EN / zh-CN) | [docs/tr/MASTER_SUMMARY.md](docs/tr/MASTER_SUMMARY.md) · [docs/en/MASTER_SUMMARY.md](docs/en/MASTER_SUMMARY.md) · [docs/zh-CN/MASTER_SUMMARY.md](docs/zh-CN/MASTER_SUMMARY.md) |
| Faz 1–4 raporları (TR) | `docs/tr/phase1/` · `docs/tr/phase2/` · `docs/tr/phase3/` · `docs/tr/phase3_corrections/` · `docs/tr/phase4/` |
| Faz 1–4 raporları (EN) | `docs/en/phase1/` · `docs/en/phase2/` · `docs/en/phase3/` · `docs/en/phase3_corrections/` · `docs/en/phase4/` |
| Çince raporlar | `docs/zh-CN/` |
| Kanıt verileri | `data/csv/` (özet tablolar) · `data/json/` (makine-okunur kayıtlar) |
| Doğrulama ve hijyen araçları | [verify/README.md](verify/README.md) · [verify/verify_all.py](verify/verify_all.py) · [verify/check_archive_hygiene.py](verify/check_archive_hygiene.py) |
| Bağımsız doğrulama eki | [VERIFICATION_ADDENDUM_2026-12-18.md](VERIFICATION_ADDENDUM_2026-12-18.md) · [JSON kaydı](data/json/cross_verification_2026-12-18.json) |

---

## Bu Arşiv Nedir?

Bu depo, *Once Human* PC Steam istemcisinin (Steam AppID `2139460`, sürüm etiketi `1.68.5`, canlı yama arşivi `Documents/script.npk` SHA-256 `114083c7...`) **dört araştırma fazını** ve **10 maddelik bağımsız öz-düzeltme denetimini** kapsayan **eksiksiz, yeniden üretilebilir, %100 çevrimdışı statik** bir denetimidir.

**Tam açıklama taahhüdü:** Hiçbir bulgu seçilip ayıklanmadı veya gizlenmedi. Arşiv; **negatif/açıklanmamış mekanikleri**, **kod hatalarını**, **geliştirici lehine / adil bulguları**, **sunucu taraflı doğrulanamaz hipotezleri** ve **kendi Faz 3 ifadelerimizin bir metriği abarttığı veya yanlış hesapladığı 10 öz-düzeltmenin tamamını** yayınlar.

Bu arşivdeki her olgusal iddia açık bir kanıt seviyesiyle (`E1_PROVEN_STATIC`, `E2_MODEL_CONDITIONED`, `E3_HYPOTHESIS_SERVER`) etiketlenmiştir ve [verify/verify_all.py](verify/verify_all.py) bağımsız doğrulama betiğiyle herhangi bir yerel Steam kopyasına karşı **5 saniyeden kısa sürede** yeniden üretilebilir.

---

## Tek Komutla Bağımsız Doğrulama

Oyuncular, gazeteciler, düzenleyiciler veya NetEase / Starry Studio mühendisleri, JSON dışa aktarımlarımıza güvenmeden tüm temel iddiaları kendi yerel Steam kurulumlarından doğrulayabilir:

```bash
# Python 3.10+ (yalnızca standart kütüphane) ve Node.js v22.15+ / v24+ / v26+ gerekir
python verify/verify_all.py --game-dir "C:\Program Files (x86)\Steam\steamapps\common\Once Human"
```

- **%100 salt-okunur ve çevrimdışı:** Çalışan bir sürece asla bağlanmaz, belleği asla okumaz, anti-cheat'e asla dokunmaz, oyun dosyalarını asla değiştirmez ve geçici çıkarım klasörünü çıkışta siler.
- Ayrıntılar: [verify/README.md](verify/README.md) ve son soğuk çalıştırma çıktısı: [data/json/cold_verification_results.json](data/json/cold_verification_results.json) (**18 doğrulama kontrolü PASS**).
- **Bağımsız çapraz doğrulama eki (2026-12-18):** [VERIFICATION_ADDENDUM_2026-12-18.md](VERIFICATION_ADDENDUM_2026-12-18.md) — özgün araştırma hattı (`npk_tool.js` + `oh_lib.py`) ile ikinci ve bağımsız bir çözümleme hattı kullanılarak güncel canlı sürümde 17/17 tekrar doğrulanmıştır; makine-okunur kayıt: [data/json/cross_verification_2026-12-18.json](data/json/cross_verification_2026-12-18.json).

---

## Öne Çıkan Doğrulanmış Bulgular (Dengeli Tam Açıklama Özeti)

> Dört fazın tamamının kesin formüller, atıflar ve kanıt seviyeleriyle birleştirilmiş özeti için **[docs/tr/MASTER_SUMMARY.md](docs/tr/MASTER_SUMMARY.md)** veya **[data/csv/master_findings_index.csv](data/csv/master_findings_index.csv)** dosyasına bakın.

| ID | Alan | Doğrulanmış Sonuç | Denge / Tür | Kanıt |
| :--- | :--- | :--- | :--- | :--- |
| `P1-01` | Gacha | Combo Crate `%0,000` sert kilidi: Pool 19'da 1–20, Pool 11/12/13/15/17/18'de 1–3. çekilişlerde ağırlığı 5 olan büyük ödül `weight_change = -5` ile `0`'a düşer | Açıklanmamış / Negatif | `E1_PROVEN_STATIC` |
| `P1-02` | Gacha | Lightforge 1. çekiliş bastırması (30 havuz): kural `320001–320003` / `330001–330003`, 1. çekilişte `%0,104–%0,107` (ilan edilen %7,00 ortalamanın ~65–67 kat altı) | Açıklanmamış / Negatif | `E1_PROVEN_STATIC` |
| `P1-03` | Gacha | İadesiz kademeli kör kutu (Pool 1–16): büyük ödül `%77,98–%80,17` olasılıkla son kutuda | Tasarım / Çarpık | `E1_PROVEN_STATIC` |
| `P1-04` | Gacha / UX | Wish Machine 20 delikli tahta: görsel %5 beklentisine karşı 1. çekilişte altın plan `%0,50` | UX / Çarpık | `E1_PROVEN_STATIC` |
| `P2-01` | Mağaza | Kalıcı / sahte üstü çizili indirimler: `635 / 720` (%88,2) indirimli SKU hiç tam fiyattan satılmıyor; 6 sezonluk Battle Pass "flaş indirimi" `372–450,4` gün | Fiyatlama / Negatif | `E1_PROVEN_STATIC` |
| `P2-02` | Bölgesel | CN–Global farkı: `draw_count` CN `10` / Global `5` (2×); +10 CN'ye özel takas ürünü; CNY %10–15 indirimli, USD/EUR sabit | Bölgesel / Negatif | `E1_PROVEN_STATIC` |
| `P2-03` | Düşüşler | Sessiz üstel sönümleme ve 794 tavan: `DropHelper.cal_avatar_limit_drop_prob` 246 kuralda `1e-06` tabanına iner; MECE dağılım `C01`'de düzeltildi | Açıklanmamış / Negatif | `E1_PROVEN_STATIC` |
| `P2-04` | Eşleştirme | EOMM kayıp serisi koruması (`1/2/4`), robot eşleştirme (`120/180 sn`), `3.114` EU / `3.105` CN sahte oyuncu adı, `52` AI üs şablonu | Şeffaflık / Negatif | `E1_PROVEN_STATIC` |
| `P2-05` | Para kazanma | `%0,0003` şanslı kese, %0 ölü çark dilimleri, 23 kademeli gizli VIP (`¥1.500.000` ≈ `$207.000`) ve Big Data mağaza önericisi (`1.000` popup/gün) | Para kazanma / Negatif | `E1_PROVEN_STATIC` |
| `P3-01` | Yama farkı | Lightforge Pool 29 bastırması: taban `weight_rule = 0` (%3,720) → canlı `330003` (`-362`, %0,1038; tabana göre 35,85× düşüş); `C03` canlı etkinleşme sınırını belirtir | Yama Değişikliği / Negatif | `E1_PROVEN_STATIC` |
| `P3-02` | Battle Pass | XP kontrol çarpanları: Tip 2 için `0,5×`, Tip 3 için `0,6/0,5/0,4×`; istemcide çağrı yeri yok, sunucu eşlemesi `E3` | Sunucuya Bağlı | `E1_DATA / E3_SERVER` |
| `P3-03` | EV modelleri | Çoklu varlıklı şanslı kese EV'si (`14,53–20,23` Crystgin+Ingot) ve `SkinTimeBox 37520001` için kesin beklenen değer `E[N] = 17,4749` kutu (`349,50` Crystgin); `C02` naif 21,23 hesabını düzeltir | Fiyatlama / Düzeltilmiş | `E1_PROVEN_STATIC` |
| `P3-04` | Telemetri | AppsFlyer `limit_ad_tracking = False`, Twitch/AFK raporlayıcı `thisisafk.com`, EOL Chromium `109` ve OpenSSL `1.0.0d`; `C05` `impPrivacy` kapsamını düzeltir | Gizlilik / Hijyen | `E1_CODE / E3_RUNTIME` |
| `P3-05` | Ekonomi | Hurda oranları (`C07` düzeltmesiyle eşleştirilmiş malzemede medyan `%32,00`); Q5 mod `+6` sökümünde `57.000 EL`'nin `%0`'ı ve `990` mod parçasının `%70`'i geri döner | Ekonomi / Düzeltilmiş | `E1_PROVEN_STATIC` |
| `P4-01` | Pazar / Hata | Market Center yığın satış UI uyuşmazlığı (`L985`) vs kırpma avantajı; `2 EL` taban; `%1` depozito satış/son kullanımda iade (`C08`) | Kod Hatası / Karışık | `E1_PROVEN_STATIC` |
| `P4-02` | Paketler | 7 tam fiyatlı paket tuzağı, 38 adil orantılı ve 32 oyuncu lehine satış (`38/45` adil; `C06` düzeltmesi) | Karışık (7 Tuzak / 38 Adil) | `E1_PROVEN_STATIC` |
| `P4-03` | Deviation RNG | `34:1–69:1` negatif özellik ağırlıkları sıkıştırılmıyor; `173/173` tek `mutex_group` | Açıklanmamış / Negatif | `E1_PROVEN_STATIC` |
| `P4-04` | Deviation hatası | `DeviationHelper L5004` `bisect_left` kuyruk açlığı hatası: `G1` `%33,33 → %66,67`, kuyruk `G3` `%0,00`; canlı tetikleme sunucuya bağlı `E3` | Kod Hatası / Sunucu E3 | `E1_CODE / E3_SERVER` |
| `P4-05` | Adalet | Ödemeli Deviation görünümlerinin tamamı (`52/52`) `skill_id = 0`; `175` Shiny oynanış görünümü ücretli değil (`0` örtüşme) | Geliştirici Lehine | `E1_PROVEN_STATIC` |
| `P4-06` | Yama yeniden doğrulama | Canlı yama deltası ve sıfır gerileme: `87000540` kozmetik geri çekildi (`34.865` ürün), `forbiden_pcdn = True`, tüm vektörler yeniden doğrulandı | Doğrulama | `E1_PROVEN_STATIC` |

---

## Öz-Düzeltme Günlüğü (`C01–C10`)

Tam kanıtlar ve türetmeler: [docs/tr/phase3_corrections/corrections_report.md](docs/tr/phase3_corrections/corrections_report.md).

1. **`C01`** Metodolojik düzeltme: tavan sayımı `794` için kesişmeyen MECE dağılımı.
2. **`C02`** `SkinTimeBox` beklenen maliyeti kesin DP ile `17,4749` kutu (`349,50` Crystgin).
3. **`C03`** Pool 29 canlı etkinleşme kapsamı: taban arşivin canlıda etkinliği çevrimdışı kanıtlanamaz.
4. **`C04`** Pool 4 sıfır ağırlıklarının `deviation_skin_config_data` bağlantıları.
5. **`C05`** `impPrivacy` iOS izin sarmalayıcısı; hukuki/rıza sonuçları `E3`.
6. **`C06`** Paket referans fiyatlaması: `4` gerçek SKU'dan tam `478` satırlık orantı denetimine.
7. **`C07`** Hurda iadesi eşleştirilmiş malzeme bazına çekildi (medyan `%32,00`).
8. **`C08`** Pazar depozitosu: `%12` kalıcı ücret + `%1` iade edilebilir depozito.
9. **`C09`** Senaryo `1001`: *Evolution's Call*; XP tablosunun istemcide çağrı yeri yok.
10. **`C10`** Modül kapsamı şeffaflığı: `11.832 / 100.972 = %11,72` çekirdek mantık/veri modülü.

---

## Önerilen Okuma Sırası

1. Bu dosya, [docs/tr/MASTER_SUMMARY.md](docs/tr/MASTER_SUMMARY.md) ve [METHODOLOGY.md](METHODOLOGY.md).
2. Kendi Steam kopyanızda `python verify/verify_all.py` çalıştırın ([verify/README.md](verify/README.md)).
3. Dört fazın kronolojik raporları:
   - [Faz 1 – Lootbox ve Gacha Denetimi](docs/tr/phase1/01_lootbox_gacha_audit.md)
   - [Faz 2 – Para Kazanma, Bölgesel Fiyatlama, Düşüşler, Botlar ve Telemetri](docs/tr/phase2/02_deep_audit_monetization_bots_telemetry.md)
   - [Faz 3 – Ana Denetim](docs/tr/phase3/03_master_audit.md), [Düzeltmeler (`C01–C10`)](docs/tr/phase3_corrections/corrections_report.md) ve [Doğrulanamayan İddialar](docs/tr/phase3/unverified_claims.md)
   - [Faz 4 – Pazar, Paketler, Deviation ve Canlı Yama](docs/tr/phase4/04_phase4_stage1_report.md)
4. Ekler: [Bağımsız Çapraz Doğrulama (2026-12-18)](VERIFICATION_ADDENDUM_2026-12-18.md) ve İngilizce tam metin sürümü [README.md](README.md).

---

## Yasal ve Etik Çerçeve

- **Tescilli oyun ikilisi yoktur:** Depoda hiçbir oyun yürütülebilir dosyası, `.npk` arşivi veya çıkarılmış `.pyc` dosyası bulunmaz; yalnızca sayısal bulgular, kısa kod alıntıları ve kanıt özetleri yer alır.
- **Kişisel veri yoktur:** Token, parola, kullanıcı adı veya cihaz kimliği yayınlanmaz; hijyen betiği (`verify/check_archive_hygiene.py`) 0 hata / 0 uyarı verir.
- **Yanıt hakkı:** Starry Studio / NetEase, bulgulara ilişkin düzeltme veya yanıt gönderebilir; geçerli düzeltmeler `C01–C10` günlüğüne aynı şekilde eklenecektir.
- **Oyuncu hesabı veya cihaz verisi yoktur:** Bu arşivde araştırmacının oyun içi hesap adı, karakter adı, Steam ID'si, donanım kimliği, ekran görüntüsü veya oynanış kaydı bulunmaz. Arşiv bağımsız bir takma adla yayınlanır; yalnızca herkese dağıtılan istemci tabloları ve bunlardan türetilen istatistikler yer alır.
- Ayrıntılı lisans ve kullanım koşulları: [LICENSE](LICENSE).

