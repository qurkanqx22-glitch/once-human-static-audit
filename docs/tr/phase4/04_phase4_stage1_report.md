# Once Human Statik Denetim Raporu — FAZ 4 (1. Aşama)

**Oluşturma Tarihi:** 2026-12-08 16:13:21  
**Denetim Türü:** `%100` Çevrimdışı Statik Analiz + Analitik Modelleme + Monte Carlo Simülasyonu (`%95` Güven Aralığı)  
**Bütünlük Kuralı:** Mevcut Faz 2, Faz 3 ve `part3_corrections` klasörlerindeki hiçbir dosya değiştirilmemiştir. Tüm çıktılar yalnızca `once_human_audit_part4` altındadır.

---

## 1. Dosya Haritası ve Alt Raporlar

- **Çalışma 1 (Market Center & WTB 1 EL Minimum Komisyon):** [study1_market_wtb_min_fee.md](./study1_market_wtb_min_fee.md)
- **Çalışma 2 (`store_single_item_price_data` 478 Kayıt & Paket Fiyatı Hesaplaması):** [study2_bundle_deduction_pricing.md](./study2_bundle_deduction_pricing.md)
- **Çalışma 3 (Deviation Trait Çoklu Seçim, Shiny Havuzları & L5004 Bisect Hatası):** [study3_deviation_traits_shiny.md](./study3_deviation_traits_shiny.md)
- **Çalışma 4 (Canlı `Documents/script.npk` Farkı `3e14b370→114083c7` & Faz 3 Yeniden Doğrulaması):** [study4_live_patch_delta_and_reverify.md](./study4_live_patch_delta_and_reverify.md)
- **Kanıt Veri Seti (JSON):** [phase4_stage1_data.json](../../../data/json/phase4_stage1_data.json)
- **Özet Tablo (CSV):** [phase4_stage1_summary.csv](../../../data/csv/phase4_stage1_summary.csv)
- **Bağımsız Soğuk Doğrulayıcı:** [verify_part4_stage1.py](../../../verify/verify_all.py)

---

## 2. Kanıt Düzeyi Ölçeği

- **`E1_PROVEN_STATIC`:** Doğrudan Steam arşivlerinden çıkarılan `.pyc` bytecode disassembly ve ham `bindict` kayıtlarıyla matematiksel olarak kesinleştirilmiş bulgu.
- **`E2_MODEL_CONDITIONED`:** Statik olarak kanıtlanan formüller üzerinde analitik model + sabit tohumlu Monte Carlo (`N = 200.000`, Wilson / Normal `%95 GA`) ile hesaplanan senaryo çıktısı; canlı oyuncu fiyat/sahiplik dağılımı sunucu tarafındadır.
- **`E3_HYPOTHESIS_SERVER`:** İstemci arşivinde yer almayan `DataMgr.server_data(...)` tablolarına veya canlı sunucu vitrin/ekonomi durumuna bağlı, statik olarak kesinleştirilemeyen hipotez.

---

## 3. Yönetici Özeti — Dört Çalışmanın Temel Doğrulanmış Sonuçları

### 3.1. Çalışma 1: Market Center & WTB Minimum Komisyon Sistemi (`2.241` Kayıt → `1.890` Aktif Eşya)
- **Kayıt Ayrışması (`E1`):** `vending_item_category_data.pyc` içindeki `2.241` anahtarın `1`'i meta veridir (`extra_info`), `182`'si `ignore=1` ile reddedilir, `168`'i (`74` Deviation + `94` Combat) yalnızca kişisel Vending içindir. Aktif Market Center/WTB eşyası **`1.890`** (`1.321` yığınlanabilir, `569` tekil).
- **`1 EL` Minimum Koşulu ve 2 EL Tabanı (`E1`):** `get_lowest_price` tüm 11 kategoride **`2 EL` fiyat tabanı** uygular (`p=1 EL` / `%100` vergi engelli). Satış komisyonu (`calculate_profit`) **birim başı** döngüyle çalışır: yalnızca **`p ∈ {2..8}` (7 tam sayı)** aralığında `%12`'yi aşar (`%50,00 → %12,50`); buna karşılık **`p ≥ 9` (`p % 25 != 0`)** fiyatlarının tamamında `int()` budaması nedeniyle **`%12`'nin altındadır** (`p=16`'da `%6,25`). Depozito (`calc_deposit`) ve WTB iptal kesintisi (`calc_token_off_deducted`) **işlem başı** çalışır (`1 EL` tabanı yalnızca `Q×p ≤ 99 EL`).
- **Yığın Çarpanı & UI Önizleme Uyumsuzluğu (`E1` + `E2`):** Yığın satışlarında birim başı döngü hem `p ∈ {2..8}` cezasını (**R1:** hacim ağırlıklı `%20,00`, yığın başı `+97,96 EL` [`+97,31, +98,62`]) hem de `p ∈ {9..20}` budama avantajını (**R2:** hacim ağırlıklı `%11,00`, `-27,13 EL` [`-27,93, -26,33`]) `Q` kat büyütür. Ayrıca `UIOnlineTradeSellNumDetailBase.refresh_total_price` (L985), `calculate_profit` yerine doğrudan `int(Q*p*1200/10000)` hesaplayarak yığın satışlarında gerçek kesintiden sapar (`p=2,Q=1000`: önizleme `240 EL` vs gerçek `1.000 EL`; `p=16,Q=1000`: önizleme `1.920 EL` vs gerçek `1.000 EL`).

### 3.2. Çalışma 2: `store_single_item_price_data` (`478` Kayıt) ve Paket Fiyatı Hesaplaması
- **Neden `693` Yerine `780` Değil? (`E1`):** `store_single_item_price_data` bir kredi iadesi değil, **pro-rata paket fiyat paylaştırmasıdır**. `9` dahili `999900xxx` sentinel paket hariç tutulduğunda, **`124` benzersiz gerçek paketin `70`'inde (`%56,5`)** ve tüm bileşenleri tekil alınabilir **`45` CAT1 paketin `38`'inde (`%84,4`)** `sum(ssip.price) == bundle.orig_price` tam eşittir.
- **Gerçek Fazla Ödeme Ayrımı (`E1` + `E2`):**
  - `38 / 45` `EXACT_PRORATA` CAT1 pakette tamamlama tuzağı **`%0,00`**'dır (kalan eşyalarda tekile kıyasla ort. **`-80,39` Crystgin tasarruf**; baştan paket almaya kıyasla `+80,39` fark yalnızca kaybedilen paket indirimidir).
  - **`7 / 45` `UNDER_DEDUCT` benzersiz CAT1 pakette (`10` gerçek SKU)** tam fiyat durumunda **`%92,86`** alt kümede **Gerçek Tamamlama Tuzağı (`P_bundle_rem > P_rem_standalone`, ort. `+150,00` Crystgin, maks. `+670` Crystgin *Chained Eclipse* `180100013`)** oluşur. *Starry Cuties* (`170100001`) için `693+694+693 = 2.080` toplamı, indirim penceresi (`eff=1.880`, `2026-11-25` öncesi) içinde kalan eşyalarda `-373 / -287` Crystgin **tasarruf** sağlarken, indirim bitiminde (`orig=2.340`) `+87 / +174` Crystgin **fazla ödeme** yaratır.
  - **Aktif indirimli `33` benzersiz CAT1 pakette tuzak oranı `%0,00`'dır** (MC `%0,00` `[%0,00, %0,0019]`, kalan eşyalarda ort. `-580,70` Crystgin tasarruf); hatta `32` benzersiz indirimli pakette `sum(ssip.discount_price) > eff_price` (**oyuncu lehine aşırı düşüm**) vardır.

### 3.3. Çalışma 3: Deviation Trait Olasılıkları, Shiny Havuzları ve Sunucu Sınırları
- **`34–69:1` Oranları Çoklu Seçimde Sıkışmaz (`E1`):** Hem Mimari A'da (`173/173` Deviation'da `quality_dict = {1:0, 2:1, 3:2}`, ayrık `k=1` slotlar) hem Mimari B'de (`Pool 1..4` pozitif trait'lerinin tamamı havuz başına tek bir `mutex_group` `1,2,3,4` paylaşır ve `except_group_lst` grubu kilitler), canlı çekimlerde `42:1`, `38:1`, `69:1`, `34:1` oranları **`1:1` korunur**. Pool 1–3'te `q=1` olumsuz/temel trait'ler **`%57,73–%60,79`**, `q=3` altın trait'ler toplamda yalnızca **`%2,20–%6,51`** ağırlık taşır. Karşı-olgusal yerine koymadan `k=4` çekimde (DP+MC `%95 GA`) dahi Pool 3 oranı `31,78:1` (`MC 31,72:1 [30,84, 32,62]`) düzeyinde kalır.
- **Shiny Havuzları ve Ücretli Kozmetik Adalet Kontrolü (`E1`):** `deviation_skin_config_data.pyc` (`238` canlı kayıt) içindeki **`52 / 52` (`%100`) ücretli `store_skin=True` skinin `skill_id = 0`** olduğu (sıfır oyun-içi güç) doğrulanmıştır. `175` Shiny skin `store_skin = False`'tur. Çift-Shiny olasılığı olan *Growshroom* (`%63,34`) ve *Extradimensional Cat* (`%67,80`) için `filter_multi_skin_skills_and_replace` (L2061) non-COMMON Shiny'yi daima COMMON Shiny'ye tercih eder (`%13,66` ve `%17,99` ezme). `400105` ve `400115` istemcide hiçbir skin/drop tablosuna bağlı değildir.
- **Yeni Statik Kod Hatası (`E1` / Canlı Etki `E3`):** `DeviationHelper._find_one_deviation_skill_by_random_group_conf` (L5004), `dec_weight` düşülmemiş orijinal `skill_group_weight_lst` üzerinde `bisect_left` yaparak ileri tarar; çok-gruplu bir havuzda baş grup dışlandığında `[25,25,25,25]` örneğinde `G1` `%33,33 → %66,67` sıçrarken son grup `G3` **`%0,00` ulaşılabilirliğe (kuyruk açlığı)** düşer. Canlı düşüş sıklığı sunucu-özel `deviation_skill_pool_upgrade_data` yapısına bağlı olduğundan **Hipotez (`E3`)** olarak tutulur.

### 3.4. Çalışma 4: Canlı `Documents/script.npk` Farkı (`3e14b370` → `114083c7`) ve Faz 3 Yeniden Doğrulaması
- **`+129.036 B`, `2.342 → 2.352` `.pyc` (`E1`):** `2.334 / 2.342` dosya (`%99,66`) byte-özdeştir. Değişiklik yalnızca **4 cerrahi gruptan** ibarettir: (1) `87000540` kozmetik Deviation skininin 11 tablodan geri çekilmesi (`item_data` `34.866 → 34.865`, `deviation_skin_config_data` `239 → 238`), (2) `season_soc_event_effect[500104]` (`101 → 103`), (3) 4 `patch/` indiricisinde `forbiden_pcdn = True`, (4) 2 özel sunucu UI düzeltmesi.
- **Faz 3 Yeniden Doğrulama Kararı:** **`7/9` UNCHANGED_VERIFIED**, **`2/9` MINOR_DELTA (metrik etkisi `0`)**, **`0` bozulan/geçersizleşen bulgu**.
