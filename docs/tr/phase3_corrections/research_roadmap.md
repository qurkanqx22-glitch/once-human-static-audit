# ONCE HUMAN — SONRAKİ ARAŞTIRMA FAZI İÇİN ÖNCELİKLENDİRİLMİŞ YOL HARİTASI

> [!NOTE]
> Bu yol haritası, Faz 3 yeniden denetimi (`PART3_CORRECTIONS_REPORT.md`) sonucunda ortaya çıkan gerçek kör noktalar ve yüksek değerli yeni bulgu adayları temel alınarak hazırlanmıştır. Henüz yeni faza geçilmemiş; yalnızca onay/yürütme sırası belirlenmiştir.

| Öncelik | Kod | Araştırma Alanı | Neden Öncelikli? | Yöntem / Efor | Beklenen Kanıt Kazancı |
|---:|---|---|---|---|---|
| **1** | `P4-01` | **Kalan Mantık Modüllerinin Tam Taraması (`dcs_extend` 4,116 + `ui` 5,281 + `game_common` kod modülleri)** | C10 muhasebesi, çıkarılmayan 89,140 .pyc içinde 4,116 dcs_extend ve 5,281 ui mantık modülü bulunduğunu gösterdi. Test 1 (bot/eşleştirme), Vektör I (Deviation çoklu trait) ve Vektör J (BP XP) için "0 istemci referansı" iddialarının %100 kod kapsama çıkarılması gerekir. | Düşük-Orta (Çevrimdışı Statik) | **Çok Yüksek** |
| **2** | `P4-02` | **Sahip Olunan Eşya Paket Düşüm Kesintisi (Owned-Item Credit Haircut) & Tüm Mağaza SKU Denetimi** | C06 düzeltmesinde keşfedilen YENİ bulgu: store_single_item_price_data["price"] değerleri gerçek store_data.pyc tekil perakende fiyatlarının %10–%15 altındadır (ör. 780 Crystgin eşya için 693 kredi = -%11.15). Tüm 478 satırın store_data.pyc ile birebir karşılaştırılması tüketiciye doğrudan mali etkiyi netleştirecektir. | Düşük (Çevrimdışı Statik) | **Çok Yüksek** |
| **3** | `P4-03` | **Market Center & WTB Birim Başı min=1 EL Taban Komisyonunun Ekonomik Etki Analizi** | C08 düzeltmesinde kanıtlanan per-unit min=1 EL (for _ in range(num)) döngüsü, 1–8 EL fiyatlı yığın eşyalarda (cephane, hammadde, iksir) %12.5–%100 arası gizli etkin kesinti doğurur. 2,241 vending/market eşyası ile çapraz analiz yapılmalıdır. | Düşük (Çevrimdışı Statik) | **Yüksek** |
| **4** | `P4-04` | **Ortak Para Birimli (Energy Link / Astral Sand) Tam Salvage & Ekonomi Değerleme Modeli** | C07 düzeltmesi, 2,223 eşyanın %95.7 sinin (1,633 ayrık + 494 karma) birim-adet yüzdesiyle kıyaslanamayacağını gösterdi. Tüm malzemeleri NPC satış fiyatı / Astral Sand (worth_for_neverland & break_never_land_num) ortak değerleme birimine çevirerek gerçek ekonomik kayıp hesaplanmalıdır. | Orta (Çevrimdışı Statik) | **Yüksek** |
| **5** | `P4-05` | **Resmi Yama Notları ve Bölgesel Şans Açıklamalarının Dış Arşivle Karşılaştırılması (Pool 29 & 330003)** | C03 düzeltmesinde Base script.npk (weight_rule=0) halinin canlıda aktif olup olmadığının yerel dosyalardan kanıtlanamadığı belirlendi. Resmi Once Human web duyuruları / SteamDB build geçmişi ile versionPackage 2464723 eşleştirilmelidir. | Orta (Açık Kaynak / Web Arşiv) | **Çok Yüksek** |
| **6** | `P4-06` | **Yetkili İzole Laboratuvar Ortamında Dinamik Ağ & Rıza Akışı Doğrulaması (AppsFlyer, DRPF, CMP, Hotfix)** | C05 (PC AppsFlyer & EULA sırası), Test 4 (NtUniSdkBase.dll native HTTP gövdesi) ve Vektör M (canlı HotfixHelper yükleri) statik analiz sınırındadır. Yalnızca kullanıcının kendi makinesinde anti-cheat e dokunmadan, pasif dış ağ/TLS/kurulum-günlüğü gözlemi (veya Wireshark/router düzeyinde DNS+SNI analizi) ile hangi uç noktaların EULA öncesi/sonrası tetiklendiği doğrulanabilir. | Yüksek (Pasif Ağ Gözlemi — Sürece/Belleğe Dokunmadan) | **Çok Yüksek** |
| **7** | `P4-07` | **Native DLL & Eski Kütüphane (Chromium 109 / OpenSSL 1.0.0d / NtUniSdkFaceDetect) Statik PE İçe/Dışa Aktarım (Import/Export) Analizi** | Diskte bulunan DLL lerin (özellikle NtUniSdkFaceDetect.dll, NtUniSdkAdsEventReporter.dll, cc_bin/libeay32.dll) ONCE_HUMAN.exe tarafından statik olarak mı yoksa koşullu LoadLibrary ile mi yüklendiği PE import tablosu ve string taramasıyla (çalışan sürece dokunmadan) doğrulanabilir. | Orta (Çevrimdışı Statik PE Analizi) | **Orta-Yüksek** |

## 1. `P4-01` — Kalan Mantık Modüllerinin Tam Taraması (`dcs_extend` 4,116 + `ui` 5,281 + `game_common` kod modülleri)
- **Gerekçe:** C10 muhasebesi, çıkarılmayan 89,140 .pyc içinde 4,116 dcs_extend ve 5,281 ui mantık modülü bulunduğunu gösterdi. Test 1 (bot/eşleştirme), Vektör I (Deviation çoklu trait) ve Vektör J (BP XP) için "0 istemci referansı" iddialarının %100 kod kapsama çıkarılması gerekir.
- **Beklenen Çıktı:** Tüm veri-dışı kod modüllerinin 100% çıkarımı (harita indicator_data hariç) ve eksiksiz çağrı grafiği.
- **Metodoloji & Efor:** Düşük-Orta (Çevrimdışı Statik) · **Kanıt Kazancı:** Çok Yüksek

## 2. `P4-02` — Sahip Olunan Eşya Paket Düşüm Kesintisi (Owned-Item Credit Haircut) & Tüm Mağaza SKU Denetimi
- **Gerekçe:** C06 düzeltmesinde keşfedilen YENİ bulgu: store_single_item_price_data["price"] değerleri gerçek store_data.pyc tekil perakende fiyatlarının %10–%15 altındadır (ör. 780 Crystgin eşya için 693 kredi = -%11.15). Tüm 478 satırın store_data.pyc ile birebir karşılaştırılması tüketiciye doğrudan mali etkiyi netleştirecektir.
- **Beklenen Çıktı:** 478 eşyalık perakende fiyat vs paket düşüm kredisi fark matrisi ve gerçek kayıp hesabı.
- **Metodoloji & Efor:** Düşük (Çevrimdışı Statik) · **Kanıt Kazancı:** Çok Yüksek

## 3. `P4-03` — Market Center & WTB Birim Başı min=1 EL Taban Komisyonunun Ekonomik Etki Analizi
- **Gerekçe:** C08 düzeltmesinde kanıtlanan per-unit min=1 EL (for _ in range(num)) döngüsü, 1–8 EL fiyatlı yığın eşyalarda (cephane, hammadde, iksir) %12.5–%100 arası gizli etkin kesinti doğurur. 2,241 vending/market eşyası ile çapraz analiz yapılmalıdır.
- **Beklenen Çıktı:** Eşya kategorilerine göre etkin komisyon eğrisi ve 100% kesinti (0 net gelir) eşiği haritası.
- **Metodoloji & Efor:** Düşük (Çevrimdışı Statik) · **Kanıt Kazancı:** Yüksek

## 4. `P4-04` — Ortak Para Birimli (Energy Link / Astral Sand) Tam Salvage & Ekonomi Değerleme Modeli
- **Gerekçe:** C07 düzeltmesi, 2,223 eşyanın %95.7 sinin (1,633 ayrık + 494 karma) birim-adet yüzdesiyle kıyaslanamayacağını gösterdi. Tüm malzemeleri NPC satış fiyatı / Astral Sand (worth_for_neverland & break_never_land_num) ortak değerleme birimine çevirerek gerçek ekonomik kayıp hesaplanmalıdır.
- **Beklenen Çıktı:** Astral Sand & NPC-fiyat bazlı 2,223 eşyalık ekonomik değer korunum modeli.
- **Metodoloji & Efor:** Orta (Çevrimdışı Statik) · **Kanıt Kazancı:** Yüksek

## 5. `P4-05` — Resmi Yama Notları ve Bölgesel Şans Açıklamalarının Dış Arşivle Karşılaştırılması (Pool 29 & 330003)
- **Gerekçe:** C03 düzeltmesinde Base script.npk (weight_rule=0) halinin canlıda aktif olup olmadığının yerel dosyalardan kanıtlanamadığı belirlendi. Resmi Once Human web duyuruları / SteamDB build geçmişi ile versionPackage 2464723 eşleştirilmelidir.
- **Beklenen Çıktı:** Yama zaman çizelgesi, resmi beyan vs kod tablosu tarihsel karşılaştırması.
- **Metodoloji & Efor:** Orta (Açık Kaynak / Web Arşiv) · **Kanıt Kazancı:** Çok Yüksek

## 6. `P4-06` — Yetkili İzole Laboratuvar Ortamında Dinamik Ağ & Rıza Akışı Doğrulaması (AppsFlyer, DRPF, CMP, Hotfix)
- **Gerekçe:** C05 (PC AppsFlyer & EULA sırası), Test 4 (NtUniSdkBase.dll native HTTP gövdesi) ve Vektör M (canlı HotfixHelper yükleri) statik analiz sınırındadır. Yalnızca kullanıcının kendi makinesinde anti-cheat e dokunmadan, pasif dış ağ/TLS/kurulum-günlüğü gözlemi (veya Wireshark/router düzeyinde DNS+SNI analizi) ile hangi uç noktaların EULA öncesi/sonrası tetiklendiği doğrulanabilir.
- **Beklenen Çıktı:** EULA öncesi vs sonrası DNS/SNI bağlantı zaman çizelgesi ve <doc_dir>/app_channel gözlemi.
- **Metodoloji & Efor:** Yüksek (Pasif Ağ Gözlemi — Sürece/Belleğe Dokunmadan) · **Kanıt Kazancı:** Çok Yüksek

## 7. `P4-07` — Native DLL & Eski Kütüphane (Chromium 109 / OpenSSL 1.0.0d / NtUniSdkFaceDetect) Statik PE İçe/Dışa Aktarım (Import/Export) Analizi
- **Gerekçe:** Diskte bulunan DLL lerin (özellikle NtUniSdkFaceDetect.dll, NtUniSdkAdsEventReporter.dll, cc_bin/libeay32.dll) ONCE_HUMAN.exe tarafından statik olarak mı yoksa koşullu LoadLibrary ile mi yüklendiği PE import tablosu ve string taramasıyla (çalışan sürece dokunmadan) doğrulanabilir.
- **Beklenen Çıktı:** PE Import/Export bağımlılık grafiği ve kullanılmayan/koşullu DLL ayrımı.
- **Metodoloji & Efor:** Orta (Çevrimdışı Statik PE Analizi) · **Kanıt Kazancı:** Orta-Yüksek
