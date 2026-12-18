# ONCE HUMAN — FAZ 3 DENETİM RAPORU YENİDEN DEĞERLENDİRME VE 10 DÜZELTME RAPORU

> [!IMPORTANT]
> **Bütünlük ve İzolasyon İlkesi:** Bu rapor, mevcut Faz 3 dosyalarının (`ONCE_HUMAN_DEEP_AUDIT_PART3.md` ve alt raporlar) **hiçbirinin üzerine yazılmadan**, bağımsız `part3_corrections/` klasöründe oluşturulmuştur. Her bir madde için önceki rapordaki hatalı/eksik ifade, ham kaynak tablo ve fonksiyonlar, orijinal kayıtlar, düzeltilmiş matematiksel hesaplama ve kanıt düzeyi eksiksiz olarak belgelenmiştir.

## 0. Özet Düzeltme Tablosu (10 Madde)

| ID | Madde | Hata Şiddeti | Önceki Faz 3 İfadesi | Düzeltilmiş Doğru Sonuç | Kanıt Düzeyi |
|---|---:|---|---|---|---|
| `C01` | 1 | **Orta (Aritmetik / Küme Kesişimi Raporlama Hatası)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-10 / Test 2): 794 kural için 448 tek seferlik, 47 süresi dolmuş, 124 bağlan... | `MECE toplam = 47 + 103 + 14 + 432 + 198 = 794 (kesişim fazlası 23 giderildi)` | Statik Olarak Kesin Kanıtlandı (Tam Küme Ayrışımı) |
| `C02` | 2 | **Yüksek (Beklenen Maliyette +%21.5 Sapma)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md & audit_probability_models.md: 2.12 gün/kutu kiralık EV üzerinden 45 günlük eşi... | `Geçici EV=2.12 gün (koşullu 2.1633); Kalıcı dahil EV=3.02 gün-eşdeğeri; Kesin E[N]=17.4749 kutu (349.50 Crystgin), %34.95 doğrudan kalıcı` | Statik Olarak Kesin Kanıtlandı (Analitik DP + PMF + 200k MC) |
| `C03` | 3 | **Orta-Yüksek (Tarihsel Canlılık İddiasında Aşırı Yorum Riski)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-01) & audit_version_diff.md: Havuz 29 (29,15) değişikliği "geriye dönük ola... | `Base-vs-Patch=35.85x (%3.7200->%0.1038); Resmi %7.00-vs-Patch=67.47x (Pity-20 etkin %6.9518 -> 67.00x); Base canlılığı kanıtlanamaz` | Statik Arşiv Farkı Kesin (35.85x & 67.47x); Base Canlı Aktivasyonu Doğrulanamaz |
| `C04` | 4 | **Orta-Yüksek (0-Ağırlıklı Shiny Özelliklerin Yanlış Yorumlanması & Çoklu Seçim Etkisi)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-04) & audit_probability_models.md: 34:1–69:1 ham ağırlık oranları doğrudan ... | `Pool 3: k=1 69.00x -> k=2 55.88x -> k=3 41.48x; 9/11 Pool-4 weight=0 trait ayrı deviation_skin_config_data tablosunda` | Havuz Ağırlıkları & Shiny Tablosu Kesin; Sunucu Çoklu Slot / Dışlama Algoritması Doğrulanamaz |
| `C05` | 5 | **Yüksek (impPrivacy Yanlış Kategorizasyonu & Rıza İhlali Aşırı İddiası)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-02) & audit_player_data_flow.md: impPrivacy.get_privacy_status() fonksiyonu... | `impPrivacy=iOS OS izinleri (düzeltildi); impCMP iOS-gating; PC EULA=NtUniSdkProtocol; AF _white_channels=4 kanal + limit_ad_tracking=False (hukuki ihlal statik kanıtlanamaz)` | Python Çağrı Zinciri Kesin; Hukuki Rıza İhlali ve Canlı Kanal/Native Davranış Doğrulanamaz |
| `C06` | 6 | **Kritik (19 Paketin 15 i Yanlış Sınıflandırıldı / Yanlış Tablo Referansı)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-05) & audit_probability_models.md: 19/130 pakette liste fiyatının bileşenle... | `Gerçek CAT1 şişirilmiş=4 SKU / 3 paket (maks +%11.92); 7 SKU yanlış pozitif; 8 SKU CAT2 (tekil satılamayan bileşenli)` | Statik Olarak Kesin Kanıtlandı (130 Paket x Tüm Bileşenler Çapraz Kontrol) |
| `C07` | 7 | **Kritik (Elma-Armut Karşılaştırması ve Çoklu Tarif Üzerine Yazma Hatası)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-07) & audit_economy_map.md: 747 eşyada hurda geri dönüş oranının ortalama %... | `Aynı malzeme kümesi (n=61): Medyan %32.00, Ort %29.68 (tekil n=23: medyan %25.00); 1,633 ayrık + 494 karma eşya birim yüzdesiyle kıyaslanamaz` | Statik Olarak Kesin Kanıtlandı (2,223 Eşya Tam Ayrışım) |
| `C08` | 8 | **Kritik (İade Edilen Depozitonun Kalıcı Komisyonla Toplanması)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-06) & audit_economy_map.md: Market Center ve WTB de satıcının %1 peşin list... | `Başarılı satış net kesinti=%12 EL / %8 Crystgin (%1 depozito iade); iptal=%1 ceza; relist=%0 ek; 1–8 EL/adet yığınlarda etkin kesinti %12.5–%100` | Statik Olarak Kesin Kanıtlandı (Baytkod + Resmi Oyun İçi Kurallar + Posta Şablonu) |
| `C09` | 9 | **Orta-Yüksek (Senaryo 1001 Eksik Tanımı ve Sunucu-Taraflı Tablo Kesinliği)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-03) & audit_season_progression.md: season_list=[1001] yalnızca "acemi senar... | `1001=Evolution's Call (yalnızca Novice değil); rule_info 1=Crafting/2=Combat/3=Other; battle_pass_exp_control_data=0 istemci çağrısı (sunucu eşlemesi doğrulanamaz)` | Tablo Değerleri & Senaryo 1001 Kesin; Type 1/2/3 Sunucu Eşlemesi Doğrulanamaz |
| `C10` | 10 | **Orta (Kapsam Şeffaflığı Eksikliği)** | ONCE_HUMAN_DEEP_AUDIT_PART3.md: "Tüm 11,832 .pyc modülü tarandı" ifadesi, bunun ham script.npk arşivindeki top... | `P2=9,929 (%9.83) + P3_ek=1,903 (0 çakışma) = 11,832 (%11.72) / 100,972 arşiv .pyc; çıkarılmayan=89,140` | Statik Olarak Kesin Kanıtlandı (Ham NXFN Sayımı) |

---
## 1. (`C01`) 794 Drop Kuralında 448 + 47 + 124 + 198 = 817 Çakışma Hatası ve Birbirini Dışlayan (MECE) Sınıflandırma
- **Önceki Rapordaki Hatalı İfade:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-10 / Test 2): 794 kural için 448 tek seferlik, 47 süresi dolmuş, 124 bağlantısız ve 198 aktif-bağlı tekrarlayan sayıları birlikte verildi; ancak toplamları 817 olup birbirini dışlamayan marjinal sayımlar olduğu belirtilmedi.
- **Kaynak Tablo / Fonksiyon:** `game_common/data/gift_player_drop_rule_data.pyc (1,102 kayıt; 794 sınırlı)`, `client_data/gift_drop_normal_data_client.pyc (rule_lst)`, `client_data/gift_drop_rare_data_client.pyc (rule_lst)`, `p3_tests_1_to_5.py (satır 170–209)`
- **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (Tam Küme Ayrışımı)

### 1.1 `448 + 47 + 124 + 198 = 817` Fazlalığının (23 Kayıt) Dahil-Hariç İspatı
Faz 3 betiğinde (`p3_tests_1_to_5.py` satır 170–209), `expired` ($|E|=47$), `unlinked` ($|U|=124$) ve `one_time` ($|O|=448$, tanım: `(cycle_length >= 365 and cycle_num <= 2) or (cycle_type == 1 and cycle_length >= 999)`) bayrakları **794 kuralın tamamı üzerinde örtüşen marjinal sayımlar** olarak toplanmış; yalnızca `recurring_active_linked` ($198$) kesişim dışı bırakılmıştır.

| Hücre (`expired`, `unlinked`, `one_time`) | Açıklama | Kural Sayısı | Faz 3 Toplamında Kaç Kez Sayıldı? |
|---|---|---:|---:|
| `(0, 0, 0)` | Aktif + Bağlı + Tekrarlayan | **198** | 1 kez (`198`) |
| `(0, 0, 1)` | Aktif + Bağlı + Tek Seferlik | **432** | 1 kez (`448`) |
| `(0, 1, 0)` | Aktif + Bağlantısız + Tekrarlayan | **103** | 1 kez (`124`) |
| `(0, 1, 1)` | Aktif + Bağlantısız + Tek Seferlik | **14** | **2 kez** (`124` & `448`) |
| `(1, 0, 0)` | Süresi Dolmuş + Bağlı + Tekrarlayan | **40** | 1 kez (`47`) |
| `(1, 0, 1)` | Süresi Dolmuş + Bağlı + Tek Seferlik | **0** | — |
| `(1, 1, 0)` | Süresi Dolmuş + Bağlantısız + Tekrarlayan | **5** | **2 kez** (`47` & `124`) |
| `(1, 1, 1)` | Süresi Dolmuş + Bağlantısız + Tek Seferlik | **2** | **3 kez** (`47`, `124` & `448`) |
| **TOPLAM** | **Tüm Sınırlı Drop Kuralları** | **794** | **`817` (`+23` fazlalık = `19×1 + 2×2`)** |

Dahil-Hariç doğrulaması: $|E \cap U| = 7$, $|E \cap O| = 2$, $|U \cap O| = 16$, $|E \cap U \cap O| = 2$ olmak üzere:

$$|E \cup U \cup O| = 47 + 124 + 448 - (7 + 2 + 16) + 2 = 596, \qquad 596 + 198 = 794$$

### 1.2 Yeni Birbirini Dışlayan (MECE) 5 Sınıflı Tablo (Toplam = `794`)
| MECE Sınıfı | Kural Sayısı | Pay (%) | Alt Detay |
|---|---:|---:|---|
| **1. Süresi Dolmuş (`expired = 1`)** | **47** | 5.92% | `40` bağlı tekrarlayan, `5` bağlantısız tekrarlayan, `2` bağlantısız tek seferlik |
| **2. Aktif & Bağlantısız Tekrarlayan (`0, 1, 0`)** | **103** | 12.97% | İstemci `gift_drop_*` tablolarında karşılığı yok (sunucu taraflı / artık) |
| **3. Aktif & Bağlantısız Tek Seferlik (`0, 1, 1`)** | **14** | 1.76% | Tek seferlik olup istemci drop tablolarına bağlı değil |
| **4. Aktif & Bağlı Tek Seferlik (`0, 0, 1`)** | **432** | 54.41% | Görev/açılış kilidi (yinelenmeyen farm limiti değildir) |
| **5. Aktif & Bağlı Tekrarlayan (`0, 0, 0`)** | **198** | 24.94% | Gerçek tekrarlayan farm limiti (**189** pratikte ulaşılabilir, **9** ulaşılamaz) |
| **TOPLAM (0 Çakışma)** | **794** | **100.00%** | `1,102` toplam kuralın kalan `308` i sınırsızdır (`cycle_num = 999999`) |

---
## 2. (`C02`) SkinTimeBox (37520001) Beklenen Değer (EV) Hesabının Markov Zinciri / DP ile Düzeltilmesi
- **Önceki Rapordaki Hatalı İfade:** ONCE_HUMAN_DEEP_AUDIT_PART3.md & audit_probability_models.md: 2.12 gün/kutu kiralık EV üzerinden 45 günlük eşiğe ulaşmak için 45 / 2.12 ≈ 21.23 kutu gerektiği belirtildi; %2 doğrudan kalıcı düşme olasılığının süreci erken sonlandırması hesaba katılmadı.
- **Kaynak Tablo / Fonksiyon:** `game_common/data/skin_time_box_info_data.pyc[37520001]`, `game_common/data/store_data.pyc[110200001]`
- **Orijinal Ham Kayıt:** `skin_time_box_info_data[37520001]`: `max_days = 45`, `max_buy = 10`, `probability_info = [['Permanent', '2%'], ['7 days', '10%'], ['3 days', '27%'], ['1 day', '61%']]`. `store_data[110200001]`: `coin_num = 20`, `coin_type = 1004` (`20` Crystgin/kutu).
- **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (Analitik DP + PMF + 200k MC)

### 2.1 Geçici Ödül EV vs 45 Günlük Kalıcı Dahil Toplam EV ve Kesin Markov Zinciri Çözümü
1. **Yalnızca Geçici (Kiralık) Süreli Ödüllerin Beklenen Değeri:**
   - Kutu başına koşulsuz kiralık gün EV (`%2` kalıcı sonucun `0` gün katkısı dahil):
     $$E[D_{\text{temp}}] = 0.10 \times 7 + 0.27 \times 3 + 0.61 \times 1 = 0.70 + 0.81 + 0.61 = 2.1200 \text{ gün/kutu}$$
   - Geçici ödül düşmesi koşuluna bağlı kiralık gün EV: $2.1200 / 0.98 = \mathbf{2.1633}$ **gün/kutu**.
2. **45 Günlük Kalıcı Ödül Dahil Gün-Eşdeğeri Toplam EV:**
   - Kalıcı kostümün mekanik değişim eşiği olan $45$ gün-eşdeğeri üzerinden:
     $$E[D_{\text{total}}] = 0.02 \times 45 + 2.1200 = 0.9000 + 2.1200 = 3.0200 \text{ gün-eşdeğeri/kutu}$$
3. **Kesin Yutucu Markov Zinciri / Dinamik Programlama ($d \in \{0, 1, \dots, 44\}$):**
   $$E[N_d] = 1 + 0.61 E[N_{\min(45, d+1)}] + 0.27 E[N_{\min(45, d+3)}] + 0.10 E[N_{\min(45, d+7)}], \qquad E[N_{45}] = 0$$

| Metrik | Faz 3 Naif Hesap | Düzeltilmiş Kesin DP / PMF | Bağımsız 200k Monte Carlo |
|---|---:|---:|---:|
| Geçici ödül EV (koşulsuz / koşullu) | `2.12` gün | **`2.1200`** / **`2.1633`** gün | — |
| Kalıcı dahil gün-eşdeğeri EV (`perm = 45g`) | Hesaplanmadı | **`3.0200`** gün-eşdeğeri/kutu | — |
| **Kalıcı kostüm için beklenen kutu ($E[N_0]$)** | `21.23` kutu *(hatalı +%21.5)* | **`17.4749` kutu** | **`17.4760` kutu** |
| Beklenen Crystgin maliyeti (`20` Crystgin/kutu) | `424.53` Crystgin | **`349.50` Crystgin** | `349.52` Crystgin |
| `%2` doğrudan kalıcıyla bitirme olasılığı | Hesaplanmadı | **`34.9499%`** | **`34.883%`** |
| `45` gün birikimiyle bitirme olasılığı | — | **`65.0501%`** | `65.117%` |
| Kutu başına etkin kalıcı kazanım ($1 / E[N_0]$) | — | **`5.7225%`** / kutu | — |
| Medyan / P90 / En Kötü Durum | — | **`19`** / **`25`** / **`45`** kutu | — |
| Yalnızca `%2` hiç gelmezse (koşullu DP + taşma) | `21.23` kutu | **`21.4364` kutu** (`+0.8922` gün taşma) | — |

---
## 3. (`C03`) Lightforge Havuz 29: 35.85x (Base-Patch) ile 67.47x (Resmi Beyan-Patch) Karşılaştırmalarının Ayrılması ve Canlı Tarihçe Şerhi
- **Önceki Rapordaki Hatalı İfade:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-01) & audit_version_diff.md: Havuz 29 (29,15) değişikliği "geriye dönük olarak bastırıldı / 35.85x düşüş" ifadesiyle sunuldu; base kaydın canlı oyuncularda gerçekten aktif olup olmadığı belirsizliği yeterince vurgulanmadı ve 67.4x resmi beyan farkıyla sınır ayrımı yapılmadı.
- **Kaynak Tablo / Fonksiyon:** `script.npk :: game_common/data/lottery_new_pool_data.pyc[(29,15)]`, `Documents/script.npk (2464723) :: lottery_new_pool_data.pyc[(29,15)] & lucky_draw_weight.pyc[330003]`, `game_common/data/lottery_new_activity_data.pyc[29] & translate_data_en`
- **Orijinal Ham Kayıt:** `script.npk` `(29,15)`: `weight=372`, `weight_rule=0`, havuz toplamı `10,000`. `Documents/script.npk (2464723)` `(29,15)`: `weight_rule=330003`, `weight_list[0]=-362` -> `10 / 9,638`. Oyun içi yerelleştirme (`translate_data_en`): *"1) Lightforge Gems: 7.00% ... Guaranteed 1 Lightforge Gem within 20 openings."*
- **Kanıt Düzeyi:** Statik Arşiv Farkı Kesin (35.85x & 67.47x); Base Canlı Aktivasyonu Doğrulanamaz

| Karşılaştırma Türü | Pay (Referans Oran) | Payda (Patch 2464723 Çekim 1) | Oran | Statik Kanıt Kapsamı |
|---|---:|---:|---:|---|
| **A. Base `script.npk` vs Patch `2464723`** | `%3.7200` (`372/10,000`) | `%0.1038` (`10/9,638`) | **`35.85x`** | İki yerel arşiv arasındaki fark kesin; ancak **Base halinin canlıda aktif olduğu KANITLANAMAZ** |
| **B1. Patch `330003` Pity-20 Etkin Oran vs Çekim 1** | `%6.9518` ($1 / 14.3848$) | `%0.1038` (`10/9,638`) | **`67.0x`** | Kural `330003` içi dinamik bastırma (1. çekim vs 20-çekim ortalaması) kesin |
| **B2. Resmi Oyun İçi Beyan (`%7.00`) vs Çekim 1** | `%7.0000` (resmi metin) | `%0.1038` (`10/9,638`) | **`67.47x`** | Oyuncuya gösterilen genel ortalama (`%7.00`) ile 1. çekim gerçek ihtimali arasındaki fark kesin |

> [!CAUTION]
> **Canlı Tarihçe Şerhi (Açık Beyan):** Ana `script.npk` dosyasındaki `(29, 15) weight_rule = 0` kaydının geçmişte canlı sunucularda oyunculara fiilen uygulanıp uygulanmadığı yerel dosyalardan **kanıtlanamaz**. Havuz 29 un canlı yayına girmeden önce ana arşivde varsayılan/taslak (`weight_rule = 0`) olarak bulunup yayın öncesinde `Documents/script.npk` (`2464723`) ile `330003` kuralına bağlanmış olması tamamen mümkündür.

---
## 4. (`C04`) Deviation Trait 34–69:1 Ağırlık Sapmasının Çoklu Seçim (Tekrarsız), Koşullu Havuz ve Ayrı Shiny Havuzu Açısından Yeniden Değerlendirilmesi
- **Önceki Rapordaki Hatalı İfade:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-04) & audit_probability_models.md: 34:1–69:1 ham ağırlık oranları doğrudan nihai elde etme olasılığı gibi sunuldu ve Havuz 4 teki 11 adet weight=0 özellik "%0.000 ağırlık" şeklinde bağlamsız verildi.
- **Kaynak Tablo / Fonksiyon:** `game_common/data/deviation_quality_drop_data.pyc`, `game_common/data/deviation_quality_data.pyc`, `game_common/data/deviation_skin_config_data.pyc`, `game_common/data/deviation_quality_with_skin_data.pyc`, `game_common/deviation/fusion/FusionResult.pyc::get_fusion_skill_group_weight`
- **Kanıt Düzeyi:** Havuz Ağırlıkları & Shiny Tablosu Kesin; Sunucu Çoklu Slot / Dışlama Algoritması Doğrulanamaz

### 4.1 Ayrı Shiny Havuzu, Koşullu Havuzlar ve Tekrarsız Çoklu Trait Seçimi
1. **Havuz 4 `weight = 0` Shiny Özellikleri Ayrı Tabloda Tanımlı:** Havuz 4 te ağırlığı `0` görünen `11` özel shiny özellikten **`9` tanesi** (`400071, 400092, 400098, 400099, 400100, 400101, 400103, 400106, 400112`) doğrudan **`game_common/data/deviation_skin_config_data.pyc`** içinde skin/varyant bağlı özellik olarak yer almaktadır. Yani bunlar "elde edilemez" değil; normal rastgele özellik havuzundan düşmemesi için `weight = 0` yapılıp ayrı varyant/skin mekanizmasıyla verilmektedir.
2. **Koşullu Kategori Havuzları:** Havuz 1 (Toplama), Havuz 2 (Üretim), Havuz 3 (Savaş), Havuz 4 (Genel/Büyüme) ve Havuz 11 (Mobilya/Kozmetik) farklı Deviation sınıflarına/slotlarına bağlı ayrı havuzlardır.
3. **Tekrarsız Çoklu Çekimde ($k = 1, 2, 3$) Ağırlık Sapmasının Sıkışması:** Aynı havuzdan tekrarsız (without replacement) $k$ özellik çekildiğinde, yüksek ağırlıklı olumsuz bir özelliğin ilk çekimde çıkıp havuzdan düşmesi kalan çekimlerde nadir olumlu özelliklerin şansını göreceli olarak yükseltir:

| Havuz | Tek Çekim ($k=1$) Oranı (Ağırlık) | $k=2$ Tekrarsız (Kesin Analitik) | $k=3$ Tekrarsız (100k MC) |
|---|---:|---|---|
| **Pool 1 (Toplama)** | **42.0x** (`%14.433` vs `%0.3436`) | **38.71x** (`%28.0699` vs `%0.7251`) | **35.73x** (`%40.874` vs `%1.144`) |
| **Pool 2 (Üretim)** | **38.0x** (`%14.5594` vs `%0.3831`) | **35.03x** (`%28.5823` vs `%0.816`) | **33.18x** (`%41.912` vs `%1.263`) |
| **Pool 3 (Savaş)** | **69.0x** (`%30.3965` vs `%0.4405`) | **55.88x** (`%55.9493` vs `%1.0013`) | **41.48x** (`%74.002` vs `%1.784`) |
| **Pool 4 (Genel)** | **34.0x** (`%9.4444` vs `%0.2778`) | **32.35x** (`%18.8356` vs `%0.5822`) | **30.66x** (`%27.96` vs `%0.912`) |

- **Sunucu Sınırı:** Gerçek bir Deviation düşüşünde kaç trait slotu ($k$) açıldığı, grup içi çakışma yasaklarının nasıl işletildiği ve Füzyon miras kuralları (`FusionResult.pyc::get_fusion_skill_group_weight`) sunucu tarafında yürütülür. Dolayısıyla `34–69:1` değeri "nihai oyuncu elde etme oranı" değil, **tek-çekim baz havuz ağırlık oranı**dır.

---
## 5. (`C05`) AppsFlyer limit_ad_tracking=False ve PC Gizlilik / EULA / CMP / Kanal İzin Zincirinin Yeniden Değerlendirilmesi
- **Önceki Rapordaki Hatalı İfade:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-02) & audit_player_data_flow.md: impPrivacy.get_privacy_status() fonksiyonunun PC de erken çıkış yapması "PC de reklam/telemetri rıza kapısı yok" kanıtı gibi sunuldu ve limit_ad_tracking=False doğrudan rıza açığı olarak çerçevelendi.
- **Kaynak Tablo / Fonksiyon:** `unisdk_helper/unisdk_const.pyc::PrivacyName`, `unisdk_helper/gamereleated_members/impPrivacy.pyc::get_privacy_status`, `unisdk_helper/gamereleated_members/impCMP.pyc::_on_cmp_inited & open_cmp_consent_toolview`, `unisdk_helper/gamereleated_members/impUserProtocal.pyc::onProtocolFinish`, `patch/patch_utils/unisdk_helper.pyc::UnisdkHelper._init_protocol`, `unisdk_helper/platform_manager/AppsflyerReporter.pyc::__init__ & _need_report & _send_request`, `unisdk_helper/CommonSDKManager.pyc::_get_local_app_channel & check_support_silent_user_protocol`
- **Kanıt Düzeyi:** Python Çağrı Zinciri Kesin; Hukuki Rıza İhlali ve Canlı Kanal/Native Davranış Doğrulanamaz

### 5.1 PC Gizlilik, EULA, UniSDK CMP ve Kanal İzin Zincirinin Tam Ayrımı
1. **`impPrivacy.pyc` Hatasının Düzeltilmesi:** `unisdk_helper/unisdk_const.pyc::PrivacyName` sabitleri şunlardır: `notification`, `location`, `contact`, `calendar`, `reminder`. Yani `impPrivacy.get_privacy_status()` reklam izleme/GDPR rızası değil, **iOS işletim sistemi donanım izinlerini** sorgular; bu yüzden Windows PC de erken çıkar. Bunu "PC reklam rıza kapısının yokluğu" olarak sunmak hatalıydı.
2. **PC de Mevcut Olan EULA / Sözleşme / CMP Bileşenleri:**
   - **Bölgesel Sözleşme / EULA:** `patch/patch_utils/unisdk_helper.pyc::UnisdkHelper._init_protocol()` `PatchRegionQueryService.get_country()` üzerinden bölgeye göre `NT_COMPACT_URL` (TW/JP/Global) atar; native **`NtUniSdkProtocol.dll` (`v1.2.6.0`)** sözleşme penceresini yönetir ve `impUserProtocal.pyc::onProtocolFinish` geri çağrısını tetikler (`impDoubleList.pyc::show_privacy_protocol`, `PlatformUtil.need_hide_netease_protocol`, `CommonSDKManager.check_support_silent_user_protocol`).
   - **CMP (EU GDPR Consent Management Platform):** `unisdk_helper/gamereleated_members/impCMP.pyc` tam AB/EEA dil kümesini (`_CMP_LANGUAGE_CODE`) ve `open_cmp_consent_toolview` (`ngconsentmanager`) çağrısını barındırır; **ancak** `impCMP._on_cmp_inited()` `game3d.get_platform() != game3d.PLATFORM_IOS` koşulunda erken dönüş yapar (otomatik `NT_CMP_NOT_IN_EEA` / IDFA akışı yalnızca iOS ta çalışır).
   - **AppsFlyer Kanal Beyaz Listesi & Çağrı Zinciri:** `ProjectPlatformModeBase.__init__` → `AppsFlyerReporter.__init__` (`_white_channels = {AppChannel.GLOBLA_STEAM, AppChannel.A50_TW, AppChannel.A50, AppChannel.STEAM_CHINA}`, `_appsflyer_id = "oncehumanpc"`) → `h73_pc_mode.track_custom_event` → `_need_report()` (`CommonSDKManager._get_local_app_channel()`, `<doc_dir>/app_channel` dosyasını okur) → `_send_request()` (`limit_ad_tracking = False`).
3. **Kanıtlanan vs Kanıtlanamayan Sınır:**
   - **Statik Olarak Kanıtlandı:** `AppsFlyerReporter._send_request()` S2S gövdesine sabit `limit_ad_tracking = False` yazar; `_need_report()` Python katmanında bir CMP/opt-out bayrağı sorgulamaz; `impCMP._on_cmp_inited()` PC de erken döner.
   - **Statik Olarak Kanıtlanamaz (Hukuki İhlal Sayılamaz):** `limit_ad_tracking = False` tek başına bir rıza ihlali kanıtı değildir. Başlangıç EULA/Protokol kabulünün (`NtUniSdkProtocol.dll`) AppsFlyer çağrısından önce mi sonra mı zorunlu tutulduğu, kullanıcının hangi sözleşme metnini onayladığı, canlı `<doc_dir>/app_channel` değeri ve native `NtUniSdkAdsEventReporter.dll` içi filtreler çevrimdışı analizle doğrulanamaz.

---
## 6. (`C06`) Mağaza Paket Referans Fiyatlarında Tekil Satın Alınabilirlik Denetimi (19 -> Gerçek 4 SKU / 3 Benzersiz Paket)
- **Önceki Rapordaki Hatalı İfade:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-05) & audit_probability_models.md: 19/130 pakette liste fiyatının bileşenlerin tekil toplamından +%12.5 ile +%34.2 daha yüksek olduğu iddia edildi (ör. Ebon Threnody 5,340 vs 3,980; Starry Cuties 2,340 vs 2,080).
- **Kaynak Tablo / Fonksiyon:** `game_common/data/store_data.pyc (is_combine=1 ve is_combine=0 standalone kayıtlar)`, `game_common/data/store_single_item_price_data.pyc (sahip olunan eşya paket düşüm tablosu)`, `client_data/gift_input_data_client.pyc (common_items, rare_items, tokens)`
- **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (130 Paket x Tüm Bileşenler Çapraz Kontrol)

### 6.1 `130` Paketin Gerçek Tekil Satın Alınabilirlik Ayrışımı (`store_data.pyc` `is_combine=0, is_not_can_buy=0`)
| Kategori | Tüm `130` Paket | Eski `19` SKU | Gerçek Perakende Toplamını Aşan (`orig > real_sa`) | Açıklama |
|---|---:|---:|---:|---|
| **CAT1: Tüm bileşenler tekil satın alınabilir** | **88** | **11** | **4 SKU (3 benzersiz paket)** | 7 SKU yanlış pozitifti (`orig == real_sa`, ör. *Starry Cuties* `3×780 = 2,340`) |
| **CAT2: Kısmi (pakete özel satılamayan bileşen içerir)** | **33** | **8** | **Karşılaştırma geçersiz** | Ör. *Collection: Ebon Threnody* (`6/11` tekil), *Doomsday Lifestyle* (`4/7`), *Block World* (`4/14`) |
| **CAT3: Hiçbiri tekil satılmıyor (tamamen pakete özel)** | **9** | **0** | **Karşılaştırma geçersiz** | Tekil mağaza fiyatı yok |

### 6.2 Gerçekten Şişirilmiş 4 CAT1 SKU (`3` Benzersiz Paket — Bonus Token/Eşya = `0`)
| `goods_id` | `item_no` | Paket Adı | Paket Liste Fiyatı | İndirimli Fiyat | Gerçek Tekil `store_data` Toplamı | Fazlalık (%) | `store_single_item_price` Toplamı |
|---:|---:|---|---:|---:|---:|---:|---:|
| `180100013` | `37570320` | Combo Crate: Chained Eclipse | `3,380` | `2,400` | **`3,020`** (`1280+580×3`) | **`+%11.92`** | `2,620` |
| `180100019` | `37570363` | Combo Crate: Stellar Rush | `4,800` | `3,560` | **`4,560`** (`3280+1280`) | **`+%5.26`** | `4,560` |
| `170100010` | `37570143` | Cute Crew Securement Set | `1,580` | `1,180` | **`1,560`** (`780×2`) | **`+%1.28`** | `1,560` |
| `999900389` | `37570143` | Cute Crew Securement Set (İndirimsiz) | `1,580` | **`1,580`** | **`1,560`** (`780×2`) | **`+%1.28`** | `1,560` |

> [!TIP]
> **Yan Ürün Olarak Keşfedilen Yeni Bulgu (Owned-Item Credit Haircut):** Faz 3 ün 7 yanlış pozitife düşmesinin sebebi, `store_single_item_price_data["price"]` değerinin gerçek tekil `store_data` fiyatından `%10–%15` daha düşük olmasıdır (ör. `780` Crystgin e tekil satılan eşyaya zaten sahipseniz, paket fiyatından yalnızca `693` Crystgin düşülür = **`-%11.15` kredi kesintisi**).

---
## 7. (`C07`) 747 Eşyalık Salvage (Hurda) Oranlarının Malzeme Türü & Çoklu Tarif Çakışması Açısından Düzeltilmesi (%7.69 -> %32.00)
- **Önceki Rapordaki Hatalı İfade:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-07) & audit_economy_map.md: 747 eşyada hurda geri dönüş oranının ortalama %12.18, medyan %7.69 olduğu ve 746/747 sinin %50 altında kaldığı raporlandı.
- **Kaynak Tablo / Fonksiyon:** `game_common/data/forge_data.pyc (17,951 tarif; 4,771 çoklu-tarifli eşya)`, `game_common/data/item_forge_dis_data.pyc (9,647 söküm kaydı)`
- **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (2,223 Eşya Tam Ayrışım)

### 7.1 `2,223` Ortak Eşyanın Malzeme Türü Ayrışımı (Neden `%7.69` Hatalıydı?)
1. `forge_data.pyc` içinde **`4,771`** eşyanın birden fazla tarifi (farklı kademe/adet) bulunduğundan Faz 3 teki sözlük üzerine yazma, yüksek kademe üretim maliyetini temel söküm çıktısıyla çarpıştırmıştır.
2. Farklı kaynak türlerinin ham adet oranlarıyla karşılaştırılması metodolojik olarak yanlıştır. `2,223` eşyanın gerçek ayrışımı:

| Salvage Sınıflandırması | Eşya Sayısı | Pay (%) | Birim-Adet Oranı Geçerli mi? | Hesaplanan Korunum |
|---|---:|---:|---|---|
| **EXACT_SAME_MATERIAL_SET** (Birebir aynı malzeme ID leri) | **61** | 2.74% | **Evet (Elma-Elma)** | **Medyan `%32.00`**, Ort. **`%29.68`** (`%4.0`–`%39.0`) *(tekil n=23: medyan `%25.00`; toplu n=38: medyan `%34.22`)* |
| **SUBSET_SOME_INPUTS_100PCT_LOST** (Kısmi iade, diğer girdiler %0) | **35** | 1.57% | Kısmi (kayıp girdiler ayrı değerlenmeli) | Yalnızca ortak girdi oranı tek başına yetersiz |
| **MIXED_SHARED_PLUS_NEW_OUTPUTS** (Ortak + yeni farklı çıktılar) | **494** | 22.22% | **Hayır** (yeni söküm çıktıları yok sayılmamalı) | Ortak para/Astral Sand değerlemesi gerekir |
| **DISJOINT_MATERIALS_TRANSFORMED** (Tamamen farklı malzeme) | **1,633** | 73.46% | **Hayır** (malzeme dönüşümü) | Ortak para/Astral Sand değerlemesi gerekir |
| **TOPLAM** | **2,223** | **100.00%** | — | Eski `747` eşya `%7.69` medyanı geçersiz sayıldı |

---
## 8. (`C08`) Market Center & WTB Ücretlerinin Düzeltilmesi (%13/%9 Değil -> Başarılı Satışta %12/%8 + İade Edilen %1 Depozito + Birim Başı 1 EL Taban Tuzağı)
- **Önceki Rapordaki Hatalı İfade:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-06) & audit_economy_map.md: Market Center ve WTB de satıcının %1 peşin listeleme + %12 satış = toplam %13 Energy Link (ve %1 + %8 = %9 Crystgin) kaybettiği yazıldı.
- **Kaynak Tablo / Fonksiyon:** `game_common/helper/MarketplaceHelper.pyc::calc_deposit & calculate_profit`, `game_common/helper/MarketplaceWTBHelper.pyc::calculate_profit & calc_token_off_deducted`, `game_common/data/marketplace_param_data.pyc & marketplace_wtb_param_data.pyc`, `game_common/data/mail_template_data.pyc[100209] & translate_data_en (Online Trading Kuralları 1–10)`
- **Orijinal Ham Kayıtlar:** `MarketplaceHelper.calc_deposit` (`100/10000`, `marketcenter_put_on_storage_fee_type=2004`), `MarketplaceHelper.calculate_profit` (`1200/10000` EL, `800/10000` Crystgin, `min=1` EL/adet), `MarketplaceWTBHelper.calc_token_off_deducted`, `mail_template_data[100209]`, Online Trading Kural 5, 7, 8, 9.
- **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (Baytkod + Resmi Oyun İçi Kurallar + Posta Şablonu)

### 8.1 Tüm Ücret Kalemlerinin Ayrı Hesaplanması
| İşlem Aşaması | Hesaplama Tabanı & Formül | Para Birimi | Başarılı Satışta | 48s/72s Süre Dolumunda | Manuel İptalde | Yeniden Listelemede |
|---|---|---|---|---|---|---|
| **Market Center Listeleme Depozitosu** (`calc_deposit`) | `clamp(int(item_num * unit_price * 100 / 10000), min, max)` (`%1`) | Energy Link (`2004`) | **İADE EDİLİR (`%0` net)** | **İADE EDİLİR (`%0` net)** | **YANAR (`%1` kayıp)** | **Ek `%0`** (önceki depozito devreder) |
| **WTB Alım Emri Depozito / İptal** (`calc_token_off_deducted`) | Peşin `%0`; erken iptalde `clamp(int(item_num * unit_price * 100 / 10000), min, max)` | Emir para birimi | **`%0` ek ücret** | **`%0` ek ücret** | **`%1` ceza kesilir** | Yeni emir (`%0` peşin) |
| **Satış Sonrası İşlem Komisyonu** (`calculate_profit`) | `sum_{i=1}^{num} clamp(int(unit_price * rate), min, max)` | EL (`%12`, `min=1`) / Crystgin (`%8`, `min=0`) | **`%12.0` EL / `%8.0` Crystgin** *(satıcı net `%88` / `%92`)* | Yok | Yok | Yok |

### 8.2 Yeni Keşif: Birim Başı `min = 1` EL Taban Kesintisinin Düşük Fiyatlı Yığınlardaki Etkisi
`calculate_profit` döngüsü komisyonu toplam fatura üzerinden değil **`for _ in range(num)` ile her birim üzerinden ayrı** hesaplayıp `max(int(unit_price * 0.12), 1)` uygular:

| Birim Fiyat (`unit_price`) | 1,000 Adet Brüt | Birim Komisyon (`max(int(p*0.12), 1)`) | Toplam Komisyon | Satıcı Net | Gerçek Etkin Komisyon % |
|---:|---:|---:|---:|---:|---:|
| `1 EL` | `1,000 EL` | `1 EL` | `1,000 EL` | **`0 EL`** | **`%100.00`** |
| `2 EL` | `2,000 EL` | `1 EL` | `1,000 EL` | `1,000 EL` | **`%50.00`** |
| `5 EL` | `5,000 EL` | `1 EL` | `1,000 EL` | `4,000 EL` | **`%20.00`** |
| `8 EL` | `8,000 EL` | `1 EL` | `1,000 EL` | `7,000 EL` | **`%12.50`** |
| `9 EL` | `9,000 EL` | `1 EL` (`int(1.08)=1`) | `1,000 EL` | `8,000 EL` | `%11.11` |
| `100 EL` | `100,000 EL` | `12 EL` | `12,000 EL` | `88,000 EL` | `%12.00` |

---
## 9. (`C09`) Battle Pass XP Çarpanları (battle_pass_exp_control_data): Type 1/2/3 Tanımları, Senaryo 1001 Düzeltmesi ve Sunucu Sınırı
- **Önceki Rapordaki Hatalı İfade:** ONCE_HUMAN_DEEP_AUDIT_PART3.md (F3-03) & audit_season_progression.md: season_list=[1001] yalnızca "acemi senaryo" olarak anıldı; Type 1/2/3 tanımları açıklanmadı ve battle_pass_exp_control_data nın istemcide 0 çağrısı olduğu belirtilmedi.
- **Kaynak Tablo / Fonksiyon:** `game_common/data/battle_pass_exp_control_data.pyc (150 satır; 0 istemci çağrısı)`, `game_common/data/battle_pass_exp_data.pyc (100 satır; BattlePassHelper.get_bp_exp_factor)`, `game_common/data/battle_pass_rule_info_data.pyc (3 kategori)`, `game_common/battle_pass/BattlePassHelper.pyc::BattlePassConst & get_bp_pri_battle_exp_limit_map`, `game_common/data/season_script_data.pyc (script_mark 1001/1002/1003/1008)`
- **Kanıt Düzeyi:** Tablo Değerleri & Senaryo 1001 Kesin; Type 1/2/3 Sunucu Eşlemesi Doğrulanamaz

### 9.1 Senaryo Kodları ve İki Ayrı BP XP Tablosunun Ayrıştırılması
1. **Senaryo Kimliği Düzeltmesi (`season_script_data.pyc`):** `season_list = [1001]` yalnızca "Novice" değil, **`Evolution's Call` senaryo ailesinin tamamıdır** (`script_mark = 1001`, Novice ve Normal dahil; `1002 = Prismverse's Clash`, `1003 = The Way of Winter`, `1008 = Isles of Abyss`).
2. **İstemcide Okunan Tablo (`battle_pass_exp_data.pyc`):** `BattlePassHelper.get_bp_exp_factor(battle_pass_id, lv)` tarafından okunur: `1001` (`lv 1..50`: `0.1515 → 0.0335`), `1002` (`lv 1..50`: `1.00 → 0.51`).
3. **Sunucu-Taraflı Tablo (`battle_pass_exp_control_data.pyc`, 0 İstemci Referansı):** `(lv 1..50, type 1..3)` yapısındadır:
   - `type = 1`: Lv 1–50 `factor = 1.0` (`season 1001`: `2.5x`)
   - `type = 2`: Lv 1–20 `1.0`, Lv 21–50 **`0.5`** (`season 1001`: `1.15x` / `2.3x`)
   - `type = 3`: Lv 1–20 `1.0`, Lv 21–30 **`0.6`**, Lv 31–40 **`0.5`**, Lv 41–50 **`0.4`** (`season 1001`: `3.0x` / `5.0x` / `6.0x` / `7.5x`)
4. **Type 1, Type 2, Type 3 Tanımları ve Statik Sınır:**
   - `battle_pass_rule_info_data.pyc` içinde `rule_group[1] = (1, 2, 3)` olarak 3 oynanış BP XP kategorisi tanımlıdır: **`1 = Crafting Exp Conversion`**, **`2 = Combat Exp Conversion`**, **`3 = Other Exp Acquisition`**.
   - Özel sunucu limit sabitlerinde (`BattlePassConst`) ayrıca `v_battle_exp_limited_type = [1, 2]` (`1 = BP_PRI_BATTLE_EXP_LIMIT_TYPE_BATTLE ["kill_unit_drop"]`, `2 = OTHER`, tavan `3000 / 3000`) bulunur.
   - **Açık Statik Sınır:** Çıkarılan `11,832` istemci `.pyc` modülünde `battle_pass_exp_control_data` yı okuyan **0** fonksiyon vardır. Bu nedenle `(1, 2, 3)` sütunlarının sunucu kodunda kesinlikle `Crafting / Combat / Other` ile mi eşlendiği ve günlük/haftalık görev XP sine mi yoksa yalnızca oynanış eylem XP sine mi uygulandığı statik istemci analiziyle **kanıtlanamaz**.

---
## 10. (`C10`) 11,832 (Faz 3) vs 9,929 (Faz 2) vs 100,972 (Ham Arşiv Toplamı) .pyc Kapsam Farkının Tam Muhasebesi
- **Önceki Rapordaki Hatalı İfade:** ONCE_HUMAN_DEEP_AUDIT_PART3.md: "Tüm 11,832 .pyc modülü tarandı" ifadesi, bunun ham script.npk arşivindeki toplam 100,972 .pyc dosyasının yalnızca %11.72 si olduğunu ve Faz 2 deki 9,929 modüle hangi 1,903 dosyanın eklendiğini açıklamıyordu.
- **Kaynak:** Ham `script.npk` ve `Documents/script.npk` `NXFN` dizin tabloları + yerel `extracted_pyc` / `extracted_extra` dizinleri.
- **Kanıt Düzeyi:** Statik Olarak Kesin Kanıtlandı (Ham NXFN Sayımı)

| Kapsam Katmanı | `.pyc` Sayısı | Arşiv Birleşimine Oranı (%) | Açıklama |
|---|---:|---:|---|
| Ham `script.npk` (Base) | `100,932` (`100,931` benzersiz) | `99.96%` | Toplam `101,808` arşiv girdisi (`1` yinelenen NXFN adı) |
| Ham `Documents/script.npk` (Patch `2464723`) | `2,342` | `2.32%` | `40`–`41` yeni `.pyc` (not: `2026-12-08 14:17:26` tarihinde yerel yama `95,946,618 B -> 96,075,654 B`, `sha256: 114083c7ec8b1ed6...` olarak güncellendi; bağımsız doğrulayıcı bu değişikliği `VERSION MISMATCH` olarak dürüstçe raporlar) |
| **Ham Arşiv Birleşimi (Evren)** | **`100,972`** | **`100.00%`** | Yerel kurulumdaki tüm `.pyc` dosyaları |
| Faz 2 Çıkarılan (`extracted_pyc`) | `9,929` | `9.83%` | Çekirdek `game_common/data`, `client_data`, `entities`, `helper`, `unisdk_helper`, `translate_en` |
| Faz 3 Ek Çıkarılan (`extracted_extra`) | `+1,903` | `+1.88%` | `0` çakışma: `ui (+1,102)`, `patch (+471)`, `dcs_extend (+209)`, `mbs (+67)`, `dcs_core (+54)` |
| **Faz 3 Toplam Taranan Birleşim** | **`11,832`** | **`11.72%`** | `entities` (`664/664`), `helper` (`486/486`) ve `patch` (`481/481`) **%100** taranmıştır |
| **Çıkarılmayan Kalan `.pyc`** | **`89,140`** | **`88.28%`** | `game_common` (`46,108` çoğunlukla harita/sahne `indicator_data`), `client_data` (`24,948`), `ui` (`5,281`), `ui_auto` (`4,770`), `dcs_extend` (`4,116`), `editor_platform` (`719`), `debug` (`563`), `dcs_engine` (`489`), `sunshine2` (`440`), `scapy` (`362`) |
