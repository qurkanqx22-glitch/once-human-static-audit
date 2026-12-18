# ONCE HUMAN — OLASILIK, CRAFTING, MOD, DEVIATION VE ÇOK VARLIKLI EV MODELLERİ (TEST 5 & VEKTÖR I)

> [!WARNING]
> **ERRATA / DÜZELTME NOTU (ŞEFFAFLIK KAYDI):** Bu belge, Faz 3 araştırmasının orijinal tarihî anlık görüntüsüdür. Rapor yayımlanmadan önce yapılan bağımsız yeniden denetimde **10 maddede düzeltme / netleştirme** yapılmıştır (ör. `SkinTimeBox` beklenen maliyeti `21,23 → 17,47` kutu, gerçek CAT1 şişirilmiş paket `19 → 3` benzersiz paket + Faz 4'te `7` tamamlama tuzağı, Market Center `%13 → %12` satış + `%1` iadeli depozito, `794` kuralda MECE ayrışım, `impPrivacy` iOS kapsamı ve `11.832 / 100.972` kapsam oranı).
> Güncel ve kesin düzeltilmiş metrikler için önce **[Faz 3 Düzeltme Raporu](../phase3_corrections/corrections_report.md)** ve **[Faz 4 (1. Aşama) Raporu](../phase4/04_phase4_stage1_report.md)** belgelerine bakın. Orijinal rapor, araştırma şeffaflığı gereği silinmeden arşivlenmiştir.


## 1. TEST 5 — Ücretli Şans Çantaları Çok Varlıklı Beklenen Değer (EV) Modelleri (§17)

Ödül sınıfları kesin olarak ayrılmıştır: **Kalıcı Crystgin (`1004`)**, **Süreli T-Crystgin (`1005`)**, **Lightforge Ingot (`20001`)**, **Lightforge Relic (`20002`)**, **Harcama Şartlı Kuponlar**, **Kiralık vs Kalıcı Kozmetikler**. Fiyatı olmayan kozmetiklere uydurma parasal değer atanmamıştır.

### Analitik Pity Formülü
Pity eşiği $N = 20$ ve tek çekim temel nadir olasılığı $p$ iken, bir nadir ödül elde etmek için beklenen çekim sayısı:

$$E[T] = \sum_{k=0}^{N-1} (1 - p)^k = \frac{1 - (1 - p)^N}{p}$$

Böylece uzun vadeli pity-düzeltilmiş nadir ödül oranı $p_{\text{eff}} = 1 / E[T]$ olur.

| Ürün | Fiyat | Pity ($N$) | Kalıcı Crystgin EV | Süreli T-Crystgin EV | Ingot EV (pity-adj) | Likit Toplam (@160 / @80) | Relic EV | Harcama Şartlı Kupon % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `37570071` Black Friday Special Pack | 100 | 20 | `9.70` | `0.00` | `0.06585` | **`20.23`** / `14.97` | `0.00` | `%27.0` (300–500 ek harcama) |
| `37570177` Lightforge Lucky Bag | 100 | 20 | `4.89` | `0.00` | `0.06026` | **`14.53`** / `9.71` | `0.42` | `%14.0` (300–500 ek harcama) |
| `37570258` Limited-time Return Lucky Bag | 100 | 20 | `0.00` | `8.12` | `0.06988` | **`19.30`** (kalıcı `11.18`) / `13.71` | `0.32` | `%27.0` (300–500 ek harcama) |
| `37570343` Surprise Lucky Gift Box *(düzeltildi)* | Özel | 0 | `0.00` | `0.00` | `0.00400` | **`0.64`** / `0.32` | `0.00` | Kozmetik/Parça havuzu |

- **`37520001` SkinTimeBox Dağılım Modeli:** `%2.0` kalıcı kostüm, `%98.0` kiralık (`1/3/7` gün). Kutu başına beklenen kiralama süresi **`2.12` gün**. `%2` kalıcı düşmeden 45 günlük kalıcı dönüşüm eşiğine ulaşmak için beklenen kutu sayısı $45 / 2.12 \approx 21.23$ kutudur.

## 2. Vektör I — Deviation Özellik (Trait) Havuzlarında 34x–69x Olumsuz Ağırlık Sapması (§20)

`game_common/data/deviation_quality_drop_data.pyc` ve `deviation_quality_data.pyc` birleştirilerek her özellik havuzunun tam olasılık dağılımı hesaplandı:

| Havuz | Toplam / Aktif / 0-Ağırlık | Toplam Ağırlık | Baskın Grup (Olumsuz/Temel) | En Nadir Grup (Olumlu/Üst) | Ağırlık Sapma Oranı |
|---|---:|---:|---|---|---:|
| **Pool 1** (Toplama/Üs) | `28 / 28 / 0` | `291` | **4 olumsuz** (`Clumsy`, `Lazy`, `No Such Thing As a Small Cup`, `Smooth Sheep Rustler`): ağırlık `42` -> **`%57.732`** | **15 olumlu** (`Little Helper`, `Mineral Talent`, `Stardust Empowerment` vb.): ağırlık `1` -> **`%0.344`/adet** (`%5.154` toplam) | **42 : 1** |
| **Pool 2** (Üretim) | `25 / 25 / 0` | `261` | **4 olumsuz** (`Baffling Behavior`, `Holding the team back`, `Lazy Bones`, `Slacking Off`): ağırlık `38` -> **`%58.238`** | **17 olumlu** (`Voluntary Overtime`, `Stardust Affinity`, `Hydrophilic` vb.): ağırlık `1` -> **`%0.383`/adet** (`%6.513` toplam) | **38 : 1** |
| **Pool 3** (Savaş) | `19 / 19 / 0` | `227` | **2 olumsuz** (`Sedantary`, `Stay Indoors`): ağırlık `69` -> **`%60.793`** | **5 üst savaş** (`Crack Shot`, `Psychic Kid`, `Heavy and solid` vb.): ağırlık `1` -> **`%0.441`/adet** (`%2.203` toplam) | **69 : 1** |
| **Pool 4** (Genel/Büyüme) | `41 / 30 / 11` | `360` | **10 temel** (`Growing Pains 1–5`, `Cheer Up 1–5`): ağırlık `34` -> **`%94.444`** | **20 nadir**: ağırlık `1` (`%0.278`/adet, `%5.556` toplam); **11 özel shiny**: ağırlık **`0` (`%0.000`)** | **34 : 1** (ve **∞** 0-ağırlık) |
| **Pool 11** (Kozmetik/Mobilya) | `177 / 177 / 0` | `1,725` | 172 standart (`Impressionism` vb.): ağırlık `10` -> `%99.708` | 5 nadir: ağırlık `1` (`%0.290` toplam) | **10 : 1** |

- **Deviation Füzyon Katalizör Çarpanları (`deviation_fusion_catalyst_coe_data.pyc`):** İki Deviation ın kademesine göre katsayı `('A','B') = 0.35`, `('A','A') = 0.50`, `('B','S') = 0.60`, `('A','S') = 0.75`, `('S','S') = 1.00` şeklinde ölçeklenir; katkı maddesi katsayıları (`deviation_fusion_additive_coe_data.pyc`) kademe 2→10 arasında `2` den `15` e çıkar.

## 3. Mod Dönüşümü (Mod Conversion) Beyan Edilen vs Gerçek Olasılık Modeli (`mod_level_lib_data.pyc`)

`mod_level_lib_data.pyc` içindeki tüm 32 havuz taranmış, kullanıcıya yüzdelik beyan içeren 8 kademe (`5201..5208`) tam analitik olasılıklarla karşılaştırılmıştır:

| Havuz ID | Beyan Edilen Metin | Beyan % | Gerçek Lv-4 (Epic) % | Fark | En Yüksek Kombinasyon Olasılığı | Toplam Ağırlık | Değerlendirme |
|---:|---|---:|---:|---:|---:|---:|---|
| `5201` | 20% chance of Epic attribute | `20.0%` | **`19.86%`** | `-0.14%` | `1.37%` (toplam `12`) | `146.0` | Tutarlı / Oyuncu Lehine |
| `5202` | 30% chance of Epic attribute | `30.0%` | **`30.25%`** | `+0.25%` | `1.235%` (toplam `12`) | `162.0` | Tutarlı / Oyuncu Lehine |
| `5203` | 40% chance of Epic attribute | `40.0%` | **`48.03%`** | `+8.03%` | `1.575%` (toplam `12`) | `127.0` | Tutarlı / Oyuncu Lehine |
| `5204` | 100% chance of Epic attribute | `100.0%` | **`100.0%`** | `+0.00%` | `1.538%` (toplam `12`) | `65.0` | Tutarlı / Oyuncu Lehine |
| `5205` | 100% chance of Epic attribute | `100.0%` | **`100.0%`** | `+0.00%` | `2.857%` (toplam `12`) | `35.0` | Tutarlı / Oyuncu Lehine |
| `5206` | 100% chance of Epic attribute | `100.0%` | **`100.0%`** | `+0.00%` | `9.091%` (toplam `12`) | `22.0` | Tutarlı / Oyuncu Lehine |
| `5207` | 100% chance of Epic attribute | `100.0%` | **`100.0%`** | `+0.00%` | `23.077%` (toplam `12`) | `13.0` | Tutarlı / Oyuncu Lehine |
| `5208` | 100% chance of Epic attribute | `100.0%` | **`100.0%`** | `+0.00%` | `100.0%` (toplam `12`) | `4.0` | Tutarlı / Oyuncu Lehine |

> [!TIP]
> **Tarafsız Bulgu:** Mod Dönüşümünde açıklanan "Epic (Lv 4) alt-nitelik" yüzdeleri doğrudur ve `5203` havuzunda (`%40` beyan vs `%48.03` gerçek) oyuncu lehinedir. Ancak oyuncuya açıklanmayan kısım iç dağılım çarpıklığıdır: `5203` te en yüksek kombinasyon `[4,3,3,2]` olasılığı yalnızca **`%0.787`** (`1/127`) iken en düşük kombinasyonlar `[3,2,2,1]` ve `[3,3,1,1]` toplam **`%31.50`** (`40/127`, **40x daha olası**) ağırlığa sahiptir.

## 4. Kalibrasyon, Üretim, Mod Yükseltme ve Yeniden Zar (Reroll) Maliyet Modelleri
- **Silah & Zırh Üretiminde Başarısızlık:** `forge_data.pyc` (`17,951` tarif) içinde üretim başarısızlık ihtimali (`fail_rate`) alanı bulunmamaktadır; üretim deterministiktir, ancak ekipman kalite yükseltmesi `equip_make_strengthen_rule.pyc` üzerinden ek **Stardust Source (`30350001`)** harcanarak (`0 / 30 / 75 / 150`) kademeli olarak açılır.
- **Silah Kalibrasyon Affix Seçenekleri (`gun_calibration_affix_option_data.pyc`):** Tip 1 (`E0100=0.06, E0200=0.12, E0300=0.11`), Tip 2 (+`E4300=0.08`).
- **Mod Yeniden Zar (Reroll) Kademeli Maliyeti (`mod_entry_reroll_consume_data.pyc`):** Q5 Modlar için deneme `k = 1..7` maliyeti $C(k) = 15(k + 1)$ (`30, 45, 60, 75, 90, 105, 120` Sand of Creation; toplam `525`). Q4 için `20..80`, Q3 için `12..48`, Q2 için `6..24`, Q1 için `2..8`.
- **Sun/Lunar Alt-Nitelik Sınırı (`mod_sys_const_data.pyc`):** `mod_sun_entry_reroll_limit = 1`, `mod_sun_entry_reroll_start_season = 3`.
- **Mağaza Paket Bileşen Değeri Karşılaştırması (Vektör R):** Tam eşleşen `130` paketin `108` inde liste fiyatı bileşen toplamına eşit, **`19` pakette** ise liste fiyatı bileşen toplamından **+%12.5 ile +%34.2** (`112.5%`–`134.2%` oranında) daha yüksektir (`Collection: Ebon Threnody` `5,340` vs `3,980` Crystgin = **`134.2%`** -> gösterilen `%31.1` indirim gerçekte `%7.5`).
