# Çalışma 1: Market Center ve WTB Minimum Komisyon Sisteminin 2.241 Ticaret Kaydı Üzerindeki Ekonomik Analizi

**Tarih:** 2026-12-08 16:13:21  
**Kapsam:** Çevrimdışı statik analiz (`vending_item_category_data.pyc`, `marketplace_category_data.pyc`, `marketplace_param_data.pyc`, `marketplace_wtb_param_data.pyc`, `item_data.pyc` [canlı `114083c7`], `MarketplaceHelper.pyc`, `MarketplaceWTBHelper.pyc`, `UIOnlineTradeData.pyc`, `UIOnlineTradeSellItemDetail.pyc`, `PanelOnlineTradeSellPop.pyc`)  
**Kanıt Düzeyi:** Formüller, eşya sayımı, taban fiyatlar ve UI farkı için **`E1_PROVEN_STATIC`**; piyasa fiyat rejimleri için **`E2_MODEL_CONDITIONED`** (canlı oyuncu işlem fiyatları sunucu tarafındadır).

---

## 1. Yönetici Özeti ve Kritik Düzeltmeler

1. **2.241 Kayıt Gerçekte Kaç Aktif Market Center Eşyasıdır? (`E1_PROVEN_STATIC`):**
   - `game_common/data/vending_item_category_data.pyc` içindeki **`2.241`** ham anahtarın **`1`** tanesi eşya değil, indeks meta verisidir (`'extra_info'`).
   - Kalan **`2.240`** eşya kaydının **`182`** tanesi `ignore = 1` ile hem `MarketplaceHelper.check_valid_item_no` hem `MarketplaceWTBHelper.check_valid_item_no` tarafından reddedilir.
   - **`168`** eşya (`74` Deviation [kat. 9] + `94` Combat [kat. 13]) yalnızca kişisel Vending Machine içindir; `marketplace_category_data.pyc` (11 kategori) dışında kaldıkları için Market Center'da listelenemez.
   - Gerçek **aktif Market Center / WTB ticareti yapılabilir eşya havuzu `1.890` eşyadır** (`1.321` yığınlanabilir [`stack_num > 1`, `%69,89`] + `569` tekil [`stack_num == 1`, `%30,11`]). Aktif yığınlanabilir eşyaların **`566`** adedi `1.000` yığın, **`712`** adedi `100` yığın, **`4`** adedi `>1.000` yığın limitlidir.

2. **`1 EL` Minimum Kesintisinin Uygulandığı Kesin Koşullar (`E1_PROVEN_STATIC`):**
   - **Satış Komisyonu (`calculate_profit`):** Hem Market Center (`MarketplaceHelper.pyc:L378`) hem WTB (`MarketplaceWTBHelper.pyc:L398`) satış komisyonunu **işlem başına değil, `for _ in range(num)` döngüsüyle BİRİM BAŞINA** uygular.
   - **2 EL Fiyat Tabanı Koruması:** `MarketplaceHelper.get_lowest_price` (L404) ve `UIOnlineTradeData.try_trade_item_sell` (L851), **11/11 aktif kategorinin tamamında** Energy Link (`2004`) için **`lowest_sell_price[2004] = 2 EL`** zorunlu kılar. Dolayısıyla teorik `%100` vergi yaratacak **`p = 1 EL` fiyatı engellenmiştir**. Fiilen ulaşılabilen azami efektif vergi oranı **`p = 2 EL` noktasında `%50,00`**'dir.
   - **İki Yönlü Asimetri (Ceza Bandı vs Budama Avantajı):**
     - **Ceza Bandı (`p ∈ {2, 3, 4, 5, 6, 7, 8}` — yalnızca 7 tam sayı birim fiyat):** `int(p * 1200 / 10000) == 0` olduğu için `min = 1 EL` devreye girer ve efektif oran `%50,00` ile `%12,50` arasında gerçekleşir.
     - **Oyuncu Lehine `int()` Budama Bandı (`p >= 9` ve `p % 25 != 0`):** Tamsayı budaması nedeniyle efektif kesinti **`%12,00`'nin ALTINA** düşer; **`p = 16 EL`**'de `int(1,92) = 1 EL` → **`%6,25`** efektif oran (nominal `%12`'nin neredeyse yarısı!).
     - **Tam `%12,00` Noktaları:** Yalnızca `p = 25k` (`25, 50, 75, 100, ...`) tam katları.
   - **Depozito (`calc_deposit`, L366) ve WTB İptal Cezası (`calc_token_off_deducted`, L423):** Bunlar **İŞLEM BAŞINA** hesaplanır (`clamp(int(Q * p * 100 / 10000), 1, 999999)`). `1 EL` tabanı yalnızca **toplam işlem tutarı `Q × p ≤ 99 EL`** iken devreye girer. Market Center depozitosu satışta veya 48 saat sonunda (`mail 100209`) **iade edilir**, yalnızca manuel iptalde yanar. WTB'de peşin depozito `%0`'dır; `%1` (`min 1 EL`) yalnızca gerçekleşmemiş kalan emrin manuel iptalinde kesilir.

3. **Yığın (Stack) Satışındaki Çift Yönlü Büyütme Etkisi (`E1_PROVEN_STATIC`):**
   - `Q` birimlik yığın satışında birim başı döngü, işlem başı `%12` kuralına kıyasla farkı **`Q` kat büyütür**:
     - `p = 2 EL, Q = 1.000` (brüt `2.000 EL`): işlem başı `%12` olsaydı `240 EL`, gerçek kesinti **`1.000 EL` (`+760 EL` fazla kesinti, `%50,00`)**.
     - `p = 16 EL, Q = 1.000` (brüt `16.000 EL`): işlem başı `%12` olsaydı `1.920 EL`, gerçek kesinti **`1.000 EL` (`-920 EL` DAHA AZ kesinti, `%6,25`)**.

4. **Yeni Statik Bulgu — Yığın Satış UI Önizleme vs Gerçek Kesinti Uyumsuzluğu (`E1_PROVEN_STATIC`):**
   - `PanelOnlineTradeSellPopBase.refresh_item_info` (L219), `sell_num_max > 1` (yığın satışları) durumunda `node_item_quantity_2` (`UIOnlineTradeSellNumDetailBase`) panelini görünür kılar.
   - `UIOnlineTradeSellNumDetailBase.refresh_total_price` (`ui/online_trade_part/UIOnlineTradeSellItemDetail.pyc:L985`), `MarketplaceHelper.calculate_profit` çağırmak yerine doğrudan **`charge_num = int(total_price * charge_fee_percent / 10000)`** hesaplar (**`min = 1 EL` yok, birim başı döngü yok**) ve depozito önizlemesi için `fee_coin_type = 2004` sabitler!
   - Buna karşılık `UIOnlineTradeSellItemDetailBase.refresh_total_price` (L1214), `UIOnlineTradeData.try_trade_item_sell` (L851) ve `UIOnlineTradeSellPartBase.refresh_goods_info` (L400) gerçek **`MarketplaceHelper.calculate_profit`** fonksiyonunu çağırır.

---

## 2. Ham Yapılandırma Kayıtları ve Tam Formüller (`E1_PROVEN_STATIC`)

### 2.1. Ham Tablo Parametreleri
- **`game_common/data/marketplace_param_data.pyc`:**
  - `marketcenter_money_type`: `value = '2004'` (Standart sunucularda yalnızca Energy Link), `season_script_mark_type1 = (1008,)` → `value1 = '2004;37300104'` (*Heart of the Ocean*, Forbidden Island / RaidZone senaryosu).
  - `marketcenter_trade_fee_percent_v2`: `value = '2004,1200;1004,800'`, `value1 = '2004,1200;37300104,0'`.
  - `marketcenter_trade_fee_min`: `value = '2004,1;1004,0'`, `value1 = '2004,1;37300104,0'`.
  - `marketcenter_trade_fee_max`: `value = '2004,9999999;1004,9999999'`.
  - `marketcenter_put_on_storage_fee_type`: `'2004'`; `percent`: `value = '2004,100;1004,100'`, `value1 = '2004,100;37300104,100000'` (`37300104` için birim başı `10 EL` iadeli depozito!); `min`: `'2004,1;1004,0'`; `max`: `'2004,999999;1004,99999'`.
  - `marketcenter_put_on_default_hour = '48'`, `marketcenter_remove_mail = '100209'`, `marketcenter_single_buy_max_num = '99999'`.
- **`game_common/data/marketplace_wtb_param_data.pyc`:**
  - `wtb_trade_fee_percent`: `'2004,1200;1004,800'` (`value1 = '2004,1200;37300104,0'`).
  - `wtb_trade_fee_min`: `'2004,1;1004,0'`; `wtb_put_on_storage_fee_percent`: `'2004,100;1004,100'`; `wtb_put_on_storage_fee_min`: `'2004,1;1004,0'`.
- **IEEE-754 Kayan Nokta Doğrulaması:** `MarketplaceHelper` (`int(p * 1200 / 10000)`) ile `MarketplaceWTBHelper` (`int(p * (1200 / 10000))`) arasında `p ∈ [2, 9.999.999]` tam sayılarında **`0` adet sapma** vardır — iki motor tam sayı sonuçlarında tamamen özdeştir.

### 2.2. Matematiksel Formüller
Birim fiyat `p` (EL), adet `Q >= 1` ve brüt tutar `G = Q · p` için:

$$
\text{Fee}_{\text{satış}}(Q, p) = \sum_{i=1}^{Q} \min\!\Big(9\,999\,999,\ \max\!\big(1,\ \lfloor 0.12 \cdot p \rfloor\big)\Big) = Q \cdot \max\!\big(1,\ \lfloor 0.12 \cdot p \rfloor\big)
$$

$$
\text{Fee}_{\text{depozito / WTB iptal}}(Q, p) = \min\!\Big(999\,999,\ \max\!\big(1,\ \lfloor 0.01 \cdot Q \cdot p \rfloor\big)\Big)
$$

$$
\Delta_{\text{yığın vs işlem-başı}}(Q, p) = Q \cdot \max\!\big(1,\ \lfloor 0.12 \cdot p \rfloor\big) - \max\!\big(1,\ \lfloor 0.12 \cdot Q \cdot p \rfloor\big)
$$


---

## 3. 2.241 Kayıtlık Kategori ve Yığınlanabilirlik Dağılımı (`E1_PROVEN_STATIC`)

| Kat. | Ad | Market Center'da? | Ham Kayıt | `ignore=1` | Aktif | Yığınlanabilir (`stack>1`) | Taban Fiyat (EL) | `worth ≤ 8` / `worth > 0` |
|---:|---|---:|---:|---:|---:|---|---:|---:|
| 1 | Tools | Evet | 93 | 15 | 78 | 12 (4 adet ≥1000) | 2 | 0 / 39 |
| 2 | Consumable | Evet | 103 | 19 | 84 | 78 (43 adet ≥1000) | 2 | 0 / 25 |
| 3 | Food | Evet | 678 | 0 | 678 | 625 (8 adet ≥1000) | 2 | 7 / 671 |
| 4 | Ammo | Evet | 56 | 24 | 32 | 32 (26 adet ≥1000) | 2 | 0 / 0 |
| 5 | Gatherable | Evet | 13 | 0 | 13 | 13 (13 adet ≥1000) | 2 | 0 / 0 |
| 6 | Materials | Evet | 481 | 42 | 439 | 439 (435 adet ≥1000) | 2 | 43 / 71 |
| 7 | Formula | Evet | 289 | 0 | 289 | 38 (0 adet ≥1000) | 2 | 0 / 251 |
| 8 | Tactical Item | Evet | 95 | 29 | 66 | 47 (5 adet ≥1000) | 2 | 4 / 50 |
| 9 | Deviation | Hayır (Vending) | 74 | 0 | 74 | 0 (0 adet ≥1000) | — | 0 / 0 |
| 11 | Livestock | Evet | 37 | 0 | 37 | 1 (0 adet ≥1000) | 2 | 0 / 37 |
| 12 | Facilities | Evet | 224 | 53 | 171 | 33 (33 adet ≥1000) | 2 | 0 / 147 |
| 13 | Combat | Hayır (Vending) | 94 | 0 | 94 | 0 (0 adet ≥1000) | — | 0 / 0 |
| 14 | Special | Evet | 3 | 0 | 3 | 3 (3 adet ≥1000) | 2 | 0 / 0 |

- **Özet:** `2.241` anahtar = `1` meta (`extra_info`) + `182` `ignore=1` + `168` Vending-only (`74` Deviation + `94` Combat) + **`1.890` aktif Market Center/WTB eşyası**.
- Aktif `1.890` eşyada NPC referans `worth` dağılımı: `0` (tanımsız) = `599`, **`1..8 EL` = `54` (`%4,18` worth>0 içinde)**, **`9..16 EL` = `127` (`%9,84`)**, `17..50 EL` = `712`, `51..200 EL` = `214`, `>200 EL` = `184`.

---

## 4. Birim Fiyat Çizelgesi ve Yığın Satışı Karşılaştırması (`Q = 1` vs `Q = 1.000`)

| Birim Fiyat `p` (EL) | Bölge | Birim Komisyon | Efektif % | `Q=1` Depozito | `Q=1000` Brüt | `Q=1000` Gerçek Komisyon | `Q=1000` İşlem-Başı %12 | Fark (`Δ`) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `1` | ENGEL (taban 2) | `1` | `%100.00` | `1` (`%100.00`) | `1,000` | `1,000` | `120` | `+880` |
| `2` | PENALTY_MIN_1EL_GT_12PCT | `1` | `%50.00` | `1` (`%50.00`) | `2,000` | `1,000` | `240` | `+760` |
| `3` | PENALTY_MIN_1EL_GT_12PCT | `1` | `%33.33` | `1` (`%33.33`) | `3,000` | `1,000` | `360` | `+640` |
| `4` | PENALTY_MIN_1EL_GT_12PCT | `1` | `%25.00` | `1` (`%25.00`) | `4,000` | `1,000` | `480` | `+520` |
| `5` | PENALTY_MIN_1EL_GT_12PCT | `1` | `%20.00` | `1` (`%20.00`) | `5,000` | `1,000` | `600` | `+400` |
| `6` | PENALTY_MIN_1EL_GT_12PCT | `1` | `%16.67` | `1` (`%16.67`) | `6,000` | `1,000` | `720` | `+280` |
| `7` | PENALTY_MIN_1EL_GT_12PCT | `1` | `%14.29` | `1` (`%14.29`) | `7,000` | `1,000` | `840` | `+160` |
| `8` | PENALTY_MIN_1EL_GT_12PCT | `1` | `%12.50` | `1` (`%12.50`) | `8,000` | `1,000` | `960` | `+40` |
| `9` | FAVORABLE_INT_TRUNC_LT_12PCT | `1` | `%11.11` | `1` (`%11.11`) | `9,000` | `1,000` | `1,080` | `-80` |
| `10` | FAVORABLE_INT_TRUNC_LT_12PCT | `1` | `%10.00` | `1` (`%10.00`) | `10,000` | `1,000` | `1,200` | `-200` |
| `12` | FAVORABLE_INT_TRUNC_LT_12PCT | `1` | `%8.33` | `1` (`%8.33`) | `12,000` | `1,000` | `1,440` | `-440` |
| `16` | FAVORABLE_INT_TRUNC_LT_12PCT | `1` | `%6.25` | `1` (`%6.25`) | `16,000` | `1,000` | `1,920` | `-920` |
| `17` | FAVORABLE_INT_TRUNC_LT_12PCT | `2` | `%11.76` | `1` (`%5.88`) | `17,000` | `2,000` | `2,040` | `-40` |
| `20` | FAVORABLE_INT_TRUNC_LT_12PCT | `2` | `%10.00` | `1` (`%5.00`) | `20,000` | `2,000` | `2,400` | `-400` |
| `24` | FAVORABLE_INT_TRUNC_LT_12PCT | `2` | `%8.33` | `1` (`%4.17`) | `24,000` | `2,000` | `2,880` | `-880` |
| `25` | EXACT_12PCT | `3` | `%12.00` | `1` (`%4.00`) | `25,000` | `3,000` | `3,000` | `+0` |
| `50` | EXACT_12PCT | `6` | `%12.00` | `1` (`%2.00`) | `50,000` | `6,000` | `6,000` | `+0` |
| `99` | FAVORABLE_INT_TRUNC_LT_12PCT | `11` | `%11.11` | `1` (`%1.01`) | `99,000` | `11,000` | `11,880` | `-880` |
| `100` | EXACT_12PCT | `12` | `%12.00` | `1` (`%1.00`) | `100,000` | `12,000` | `12,000` | `+0` |
| `1000` | EXACT_12PCT | `120` | `%12.00` | `10` (`%1.00`) | `1,000,000` | `120,000` | `120,000` | `+0` |

Tam sayı aralık sayımı (`E1_PROVEN_STATIC`):
- `p ∈ [2, 25]` (`24` fiyat): `7` ceza (`>%12`), `1` tam `%12` (`p=25`), `16` oyuncu lehine (`<%12`).
- `p ∈ [2, 100]` (`99` fiyat): `7` ceza (`%7,07`), `4` tam `%12`, `88` oyuncu lehine (`%88,89`).
- `p ∈ [2, 1000]` (`999` fiyat): `7` ceza (`%0,70`), `40` tam `%12`, `952` oyuncu lehine (`%95,30`).

---

## 5. Analitik Model ve Monte Carlo Simülasyonu (`N = 200.000`, `%95 GA`, `E2_MODEL_CONDITIONED`)

Canlı oyuncu işlem fiyatları sunucu verisi olduğu için statik veriler (`1.890` aktif eşya, gerçek `stack_num` ve `worth` dağılımları) üzerinde **4 açık fiyat rejimi** hem analitik hem de sabit tohumlu (`seed = 20261208`, `N = 200.000`) Monte Carlo ile modellenmiştir:

| Rejim | Analitik Ort. Efektif % | MC Ort. Efektif % (`%95 GA`) | Hacim Ağırlıklı % (Ana / MC) | Yığın Başı Fark vs İşlem-Başı `%12` (MC, `%95 GA`) | Ceza Bandı (`>%12`) Payı |
|---|---:|---:|---:|---:|---:|
| **R1: Ceza bandı** (`p ∈ {2..8}`, `1.321` yığınlı eşya) | `%24.54` | `%24.52` `[%24.47, %24.57]` | `%20.00` / `%20.00` | **`+97.96 EL`** `[+97.31, +98.62]` | `%100,00` |
| **R2: Düşük bant** (`p ∈ {2..20}`, `1.321` yığınlı eşya) | `%14.81` | `%14.78` `[%14.73, %14.83]` | `%11.00` / `%10.98` | **`-27.13 EL`** `[-27.93, -26.33]` | `%36,84` (MC `%36,61`) |
| **R3: `worth`-çıpalı** (`1.291` eşya, `LogUnif[0.1, 2.0]×worth`) | `%12.81` (det. `worth`) | `%14.63` `[%14.58, %14.67]` | — / `%12.01` | `+1.65 EL` `[+1.23, +2.08]` | `%24,21` (`%73,32` `<%12`) |
| **R4: Geniş piyasa** (`LogUnif[2, 10000]`, `1.890` eşya) | `%13.97` | `%13.96` `[%13.93, %14.00]` | — / `%11.97` | **`-53.10 EL`** `[-53.83, -52.37]` | `%16,99` (`%79,93` `<%12`) |

---

## 6. Sınırlar ve Hipotezler (`E3_HYPOTHESIS_SERVER`)

- **Canlı işlem hacmi dağılımı statik olarak bilinemez:** Birim fiyatı `2–8 EL` aralığında yoğunlaşan mermi/odun/cevher işlemlerinin gerçek sunucu işlem hacmindeki payı (ör. `%5` mi `%40` mı) yalnızca sunucu ekonomisi telemetrisinden ölçülebilir.
- **WTB alış emri fiyat tabanı:** İstemci `UIWtbTradeBuyBtnPartBase._on_submit_click` yalnızca `once_price <= 0` kontrolü yapar; `MarketplaceWTBHelper.get_lowest_price` (L353 → `MarketplaceHelper.get_lowest_price`) mevcut olsa da WTB alım emri oluşturmada `2 EL` tabanının sunucu RPC (`request_put_on_item_to_wtb`) tarafında da zorunlu tutulup tutulmadığı statik olarak doğrulanamaz (**Hipotez**).
