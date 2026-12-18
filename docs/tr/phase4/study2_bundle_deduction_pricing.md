# Çalışma 2: `store_single_item_price_data` (478 Kayıt) ve Paket Fiyatı Hesaplama Denetimi

**Tarih:** 2026-12-08 16:13:21  
**Kapsam:** `store_single_item_price_data.pyc` (`478` kayıt), `store_data.pyc` (`1.938` kayıt, `213` `is_combine=1` paket), `gift_input_data_client.pyc` (`22.196` kayıt), `store_item_to_good_data.pyc`, `impSysStore.pyc::get_gift_minus_price` (L513), `SysStoreHelper.pyc::get_goods_total_discount_price` (L978), `MallDataTools.pyc` (L3006/L3018)  
**Çerçeve:** Bu analiz sahip olunan eşya düşümlerini genel bir **kredi iadesi olarak değil**, doğrudan **paket fiyatı hesaplaması** (pro-rata paket fiyatlandırması ve kalan eşya tamamlama maliyeti) olarak değerlendirir.  
**Kanıt Düzeyi:** Formüller, 478 kayıt sayımı, paket bazlı alt-küme hesapları için **`E1_PROVEN_STATIC`**; rastgele sahiplik alt-kümeleri beklentisi için **`E2_MODEL_CONDITIONED`**.

---

## 1. Temel Sorunun Cevabı: Neden `780` Yerine `693` Kullanılıyor? (`E1_PROVEN_STATIC`)

1. **Tasarım Mekanizması — Pro-Rata Paket Paylaştırması:**
   - `store_single_item_price_data.pyc` bir eşyanın tekil perakende fiyatını iade etmek için değil, **paket fiyatını bileşenler arasında paylaştırmak (`sum(ssip.price) == bundle.orig_price`)** için tasarlanmıştır.
   - Dahili `999900xxx` sentinel kayıtları (`9` paket, `6` `99.999.999` Crystgin tekil yer tutucu) hariç tutulduğunda:
     - **`124` benzersiz gerçek paketin `70`'inde (`%56,45`)** ve tüm bileşenleri tekil satın alınabilen **`45` CAT1 benzersiz paketin `38`'inde (`%84,44`)**, bileşenlerin `store_single_item_price_data.price` toplamı **tek bir Crystgin fark olmaksızın (`Δ = 0`) paketin tam fiyatına (`orig_price`) eşittir!**
     - Örnek (*Teddy Partner Theme Pack* `100500004`): Tekil toplam `1280 + 780 + 180 + 60 = 2.300`, paket tam fiyatı `1.980`, `ssip.price = 1160 + 680 + 120 + 20 = 1.980` (`Δ = 0`).
   - Eğer bir indirimli pakette (`2.080` yerine tekil `2.340`) sahip olunan eşyalar için tam tekil fiyat (`780`) düşülseydi, paketin tüm indirimi kalan son tek eşyaya yığılır ve tüm eşyalara sahip olan oyuncuda paket fiyatı negatife düşerdi. Bu nedenle **tam pro-rata (`sum(ssip) == P_bundle`) paketlerde `ssip < standalone` olması tek başına haksız ek ücret değildir**; aksine, daha önce tekil alınan eşyalarda paketi baştan almamanın yarattığı **kaybedilen paket indirimi (forfeited bundle discount)** sonucudur.

2. **Ancak *Starry Cuties Securement Set* (`170100001`) Özelinde Gerçek Bir Sapma Vardır (`E1_PROVEN_STATIC`):**
   - Paket tam fiyatı: `orig_price = 2.340` (`3 × 780`), indirimli fiyatı: `eff_price = 1.880` (`sale_rate = 0,80341`, pencere: `2025-11-18 .. 2026-11-25`).
   - 3 bileşenin her biri tekil olarak `780` Crystgin'dir (`170100002`, `170100003`, `170100004`).
   - `store_single_item_price_data` kayıtları: `693`, `694`, `693` (`price == discount_price`, **toplam = `2.080`** = `2.080 / 3`).
   - **`2.080` sayısı ne `orig_price = 2.340` ile (`-260` eksik düşüm!) ne de `eff_price = 1.880` ile (`+200` fazla düşüm!) eşleşir:**
     - **Aktif indirim penceresi içinde (`eff = 1.880`, `2026-11-25` öncesi):**
       - 0 eşya sahibi → `1.880` öder.
       - 1 eşya sahibi (tekil `780` ödemiş) → kalan 2 eşya için `1.880 - 693 = 1.187` öder (**tekil `1.560`'tan `373` Crystgin DAHA UCUZ**; toplam harcama `780 + 1.187 = 1.967`, paketi baştan almaya göre `+87` kaybedilen paket indirimi).
       - 2 eşya sahibi (tekil `1.560` ödemiş) → kalan 1 eşya için `1.880 - 1.387 = 493` öder (**tekil `780`'den `287` Crystgin DAHA UCUZ**; toplam harcama `2.053`, baştan almaya göre `+173`).
     - **İndirim penceresi dışında (`cur_time > 2026-11-25`, tam fiyat `orig = 2.340`):**
       - `impSysStore.get_gift_minus_price` `discount = 0` yapar; `SysStoreHelper` `2.340 - minus_price` uygular:
       - 1 eşya sahibi → kalan 2 eşya için `2.340 - 693 = 1.647` öder (**kalan 2 eşyayı tekil almaktan `1.560` → `+87` Crystgin DAHA PAHALI!**).
       - 2 eşya sahibi → kalan 1 eşya için `2.340 - 1.387 = 953` (`693+693` ise `954`) öder (**kalan 1 eşyayı tekil almaktan `780` → `+173/+174` Crystgin DAHA PAHALI!**).

---

## 2. Yetkili Fiyatlandırma Zinciri ve Formüller (`E1_PROVEN_STATIC`)

- **Düşüm Toplamı (`entities/clientavatar_members/impSysStore.pyc::get_gift_minus_price`, L513):**
  - `is_combine == 1` paketlerde `gift_input_data_client[(item_no, 0)]['common_items']` taranır.
  - Sahiplik kontrolü: `history_store_buy_info.get(single_goods_id, 0) > 0 or is_commodity_bag_owned(sub_item_no, 2, item_no)`.
  - İndirim aktifse (`is_sale == 1` ve `rate_start_time <= cur_time <= rate_end_time`): önce `no_return_lottery_gift_data` `minus_price`, yoksa `store_single_item_price_data[sub_item_no]['discount_price']` toplanır.
  - İndirim aktif değilse: `store_single_item_price_data[sub_item_no]['price']` toplanır.
- **Nihai Ödenecek Fiyat (`game_common/mall/SysStoreHelper.pyc::get_goods_total_discount_price`, L978):**
  - Tam fiyat (`not is_sale` veya `not use_discount`):
    $$P_{\text{pay}}^{\text{full}}(B, S) = P_0 - \sum_{i \in S} \text{ssip}[i].\text{price}$$
  - Standart mağaza indirimi (`is_sale` aktif, `magic_shop_discount` yok):
    $$P_{\text{pay}}^{\text{sale}}(B, S) = \left\lceil P_0 \cdot r - \sum_{i \in S} \text{ssip}[i].\text{discount\_price} \right\rceil$$
  - Magic Shop (`0 < magic_shop_discount <= 1`):
    $$P_{\text{pay}}^{\text{magic}}(B, S) = \left\lceil \big(P_0 - \text{minus\_price}(S)\big) \cdot d \right\rceil$$

---

## 3. 478 Kayıt ve 204 Gerçek Paket (124 Benzersiz) Tam Sayımı (`E1_PROVEN_STATIC`)

- **`store_single_item_price_data.pyc` (`478` kayıt):**
  - Para birimi (`token_id`): `477` adet `1004` (Crystgin), `1` adet `0`.
  - Gerçek `1004` tekil mağaza fiyatıyla karşılaştırma (`999900xxx` sentinel hariç):
    - `ssip.price < standalone_orig`: **`260`** kayıt
    - `ssip.price == standalone_orig`: **`70`** kayıt
    - `ssip.price > standalone_orig`: **`4`** kayıt (`31033063` Decal: Waltz `180 vs 60`, `37590023` Rustic Lag `480 vs 180`, `84100161` Rainboweave Hat `180 vs 120`, `89000179` Edge `240 vs 120`)
    - Gerçek `1004` tekil listelemesi yok: **`144`** kayıt
  - `ssip.price / standalone_orig` (`n = 334`): ort. **`0,8885`**, medyan **`0,8966`**, P25 `0,8333`, P75 `0,9167`, min `0,3333`, maks `3,0000`.
  - `discount_price < price`: `251` kayıt; `discount_price == price`: `227` kayıt.
  - **Mimari Kök Neden — Global `item_no` Anahtarı:** Tablo `(goods_id, item_no)` yerine yalnızca **`item_no`** ile anahtarlanmıştır. **`33`** eşya **2 farklı benzersiz pakette**, ve yeniden satış (`500100xxx`) SKU'larıyla birlikte toplam **`193`** eşya birden fazla paket SKU'sunda paylaşılır. Farklı indirim oranlı paketler aynı sabit `(price, discount_price)` çiftini paylaşmak zorunda kaldığından pro-rata sapmaları doğar.
- **213 `is_combine=1` Paket Ayrımı:** `9` adet `999900xxx` sentinel hariç → **`204` gerçek SKU / `124` benzersiz paket**:
  - Tekil satın alınabilirlik (`124` benzersiz): **`45` CAT1** (tümü tekil alınabilir), **`55` CAT2** (kısmen tekil), **`24` CAT3** (tamamen pakete özel).
  - Tam fiyat pro-rata (`124` benzersiz): **`70` EXACT_PRORATA** (`sum_p == orig`), **`47` UNDER_DEDUCT** (`sum_p < orig`), **`1` OVER_DEDUCT** (`sum_p > orig`), **`6` NO_SSIP_COVERAGE**.
  - İndirimli fiyat pro-rata (`88` indirimli benzersiz paket): **`34` EXACT_PRORATA**, **`32` OVER_DEDUCT** (oyuncu lehine!), **`16` UNDER_DEDUCT**, **`6` NO_SSIP_COVERAGE**.

---

## 4. Paket Bazında Gerçek Fazla Ödeme ve Tamamlama Tuzağı Analizi (`E1_PROVEN_STATIC`)

İki metriği kesin biçimde ayırıyoruz:
1. **Kaybedilen Paket İndirimi (`Forfeit = [P_st(S) + P_pay(B,S)] - P_pay(B,∅)`):** Oyuncunun önce tekil alıp sonra paketi tamamlaması nedeniyle, paketi baştan almaya kıyasla ödediği ek tutar. Tam pro-rata paketlerde bile sıfırdan büyüktür çünkü ilk alınan eşyalarda paket indirimi kaybedilmiştir.
2. **Gerçek Paket Tamamlama Tuzağı (`Trap = P_pay(B,S) - P_st(B \ S) > 0`):** Paketi tamamlamanın, **kalan sahipsiz eşyaları tekil olarak almaktan bile daha pahalı** olması.

### 4.1. Tam Fiyat Durumunda Gerçek Tamamlama Tuzağına Düşen TÜM CAT1 Paketler (`10` Gerçek SKU / `7` Benzersiz Paket)
*(Not: `38 / 45` `EXACT_PRORATA` CAT1 pakette bu oran **`%0,00`**'dır; yalnızca `7 / 45` `UNDER_DEDUCT` CAT1 pakette görülür.)*

| `goods_id` | Paket Adı | `orig` | `sum(ssip.price)` (`Δ`) | İndirimli `eff` & Pencere | Tuzak Alt-Küme | Maks. Fazla Ödeme (vs Kalan Tekil) |
|---:|---|---:|---:|---|---:|---|
| `180100013` | Combo Crate: Chained Eclipse | `3380` | `2620` (`+760`) | `2400` (2025-10-14..2026-11-11) | `14/14` | **`+670`** (`1250` vs tekil `580`) |
| `100500023` | Limitless Valor Set | `880` | `580` (`+300`) | `380` (2024-04-30..2025-05-14) | `1/2` | **`+300`** (`880` vs tekil `580`) |
| `180100019` | Combo Crate: Stellar Rush | `4800` | `4560` (`+240`) | `3560` (2026-12-09..2027-01-06) | `2/2` | **`+240`** (`1520` vs tekil `1280`) |
| `170100001` | Starry Cuties Securement Set | `2340` | `2080` (`+260`) | `1880` (2025-11-18..2026-11-25) | `6/6` | **`+174`** (`954` vs tekil `780`) |
| `500100310` | Starry Cuties Securement Set | `2340` | `2080` (`+260`) | `1880` (2025-11-18..2026-11-25) | `6/6` | **`+174`** (`954` vs tekil `780`) |
| `200400015` | Loamy Soil: Spring Mud | `960` | `870` (`+90`) | `680` (2025-11-25..2026-12-02) | `6/6` | **`+60`** (`380` vs tekil `320`) |
| `200400019` | Weapon Rack - Trend Collection | `960` | `870` (`+90`) | `680` (2025-11-18..2026-11-25) | `6/6` | **`+60`** (`380` vs tekil `320`) |
| `500100318` | Weapon Rack - Trend Collection | `960` | `870` (`+90`) | `680` (2025-11-18..2026-11-25) | `6/6` | **`+60`** (`380` vs tekil `320`) |
| `500100339` | Loamy Soil: Spring Mud | `960` | `870` (`+90`) | `680` (2025-11-25..2026-12-02) | `6/6` | **`+60`** (`380` vs tekil `320`) |
| `170100010` | Cute Crew Securement Set | `1580` | `1560` (`+20`) | `1180` (2025-04-22..2026-05-13) | `2/2` | **`+20`** (`800` vs tekil `780`) |

- **Öne Çıkan Canlı Örnekler (`2026-12-08` itibarıyla indirim penceresi bitmiş olanlar):**
  - **`180100013` Combo Crate: Chained Eclipse** (`rate_end = 2026-11-11`): `orig = 3.380`, `sum_ssip = 2.620` (`-760` eksik). 3 eşyaya sahip oyuncu son eşya (*Planter Box - Obsidian*, tekil `580`) için pakette **`1.250` Crystgin** öder (**`+670` Crystgin fazla ödeme**).
  - **`100500023` Limitless Valor Set** (`rate_end = 2025-05-14`): 2 parçalı pakette *Fearless Radiance Set* (`37540096`, tekil `580`) `store_single_item_price_data`'da **hiç yoktur (`0` düşüm)**. Ona sahip oyuncu kalan *Whitebound Set* (tekil `580`) için tam **`880` Crystgin** öder (**`+300` Crystgin fazla ödeme**).
  - **`170100001` Starry Cuties Securement Set** (`rate_end = 2026-11-25`): İndirim bitiminde `orig = 2.340` üzerinden 2 eşyaya sahip oyuncu son `780`'lik eşya için **`953–954` Crystgin** öder (**`+173/+174` Crystgin fazla ödeme**).
- **Aktif İndirim Durumu (`33` benzersiz indirimli CAT1 paket):** **`0 / 33` tuzak (`%0,00`)!** İndirim penceresi aktifken hiçbir CAT1 pakette tamamlama fiyatı kalan eşyaların tekil toplamını aşmaz (aksine ortalama **`-580,70` Crystgin** tasarruf sağlar).

### 4.2. Oyuncu Lehine İndirim Aşırı-Düşüm Paketleri (`54` Gerçek SKU / `32` Benzersiz Paket — İlk 10)
`discount_price` alanı `price` ile aynı bırakıldığı için `sum(ssip.discount_price) > eff_price` olan paketlerde (20 SKU'da `P_pay <= 0` alt kümeleri doğar):

| `goods_id` | Paket Adı | İndirimli `eff` | `sum(ssip.dp)` | Aşırı Düşüm (`-Δ`) | `P_pay ≤ 0` Alt-Küme |
|---:|---|---:|---:|---:|---:|
| `100500051` | Amethyst Reaper Theme Pack | `3580` | `7880` | `+4300` | `4` |
| `500100220` | Amethyst Reaper Theme Pack | `3580` | `7880` | `+4300` | `4` |
| `100500039` | Evergreen Sprite Theme Pack | `2280` | `2880` | `+600` | `2` |
| `100500012` | Black Gold Fighter Theme Pack | `2380` | `2950` | `+570` | `8` |
| `100500004` | Teddy Partner Theme Pack | `1580` | `1980` | `+400` | `3` |
| `100500052` | Starpunk Chord Theme Pack | `1580` | `1980` | `+400` | `1` |
| `500100184` | Ominous Bundle | `1169` | `1560` | `+391` | `0` |
| `100500008` | Steel Claw and Swift Shadow Theme Pack | `1780` | `2170` | `+390` | `2` |
| `500100230` | Steel Claw and Swift Shadow Theme Pack | `1780` | `2170` | `+390` | `2` |
| `110100001` | Ominous Bundle | `1180` | `1560` | `+380` | `0` |

---

## 5. Analitik Model ve Monte Carlo Simülasyonu (`N = 200.000`, `%95 GA`, `E2_MODEL_CONDITIONED`)

Tekdüze rastgele bir CAT1 paketi ve boş olmayan öz-alt-küme `S ⊂ B` sahipliği (`seed = 20261209`, `N = 200.000`) üzerinde tam analitik kombinatorik beklenti ve Monte Carlo doğrulaması:

| Havuz & Durum | Paket Sayısı | Analitik Ort. Forfeit (vs Baştan Paket) | MC Ort. Forfeit (`%95 GA`) | Analitik Kalan-Tekil Fark (`P_rem - P_st`) | MC Kalan-Tekil Fark (`%95 GA`) | Tuzak Olasılığı (`P_rem > P_st`) Ana / MC (`%95 GA`) |
|---|---:|---:|---:|---:|---:|---:|
| **Benzersiz CAT1 — Tam Fiyat (Tümü)** | `45` | `+83,67` | `+83,25` `[82,90, 83,61]` | `-44,56` | `-44,85` `[-45,42, -44,28]` | `%14,44` / **`%14,42`** `[%14,27, %14,58]` |
| ↳ *Yalnızca EXACT_PRORATA* | `38` | `+80,39` | — | **`-80,39`** | — | **`%0,00`** |
| ↳ *Yalnızca UNDER_DEDUCT* | `7` | `+101,43` | — | **`+150,00`** | — | **`%92,86`** |
| **Benzersiz CAT1 — İndirimli (Tümü)** | `33` | `+462,12` | `+459,36` `[454,93, 463,79]` | **`-580,70`** | `-577,38` `[-582,08, -572,67]` | `%0,00` / **`%0,00`** `[%0,00, %0,0019]` |
| **Tüm Gerçek SKU CAT1 — Tam Fiyat** | `86` | `+85,35` | `+85,24` `[84,94, 85,54]` | `-59,77` | `-59,64` `[-60,10, -59,17]` | `%11,05` / `%11,07` `[%10,93, %11,21]` |
| **Tüm Gerçek SKU CAT1 — İndirimli** | `58` | `+342,12` | `+343,28` `[339,84, 346,72]` | `-470,90` | `-472,01` `[-475,66, -468,37]` | `%0,00` / `%0,00` `[%0,00, %0,0019]` |

---

## 6. Sınırlar ve Hipotezler (`E3_HYPOTHESIS_SERVER`)

- **`P_pay <= 0` Durumunda Sunucu Alt Sınırı:** İstemci `SysStoreHelper.get_goods_total_discount_price` negatif veya `0` değer döndürebilir (`20` gerçek indirimli SKU'da `P_pay <= 0` alt-kümeleri mevcuttur); sunucu satın alma doğrulamasının bu durumda `0` mı, `1` Crystgin mi aldığı yoksa satın almayı mı engellediği statik olarak doğrulanamaz (**Hipotez**).
- **Canlı Vitrin Görünürlüğü:** `rate_end_time` süresi dolmuş paketlerin (ör. `100500023`, `180100013`, `170100001`) ilgili tarihten sonra canlı mağazada tam fiyatla mı açık tutulduğu yoksa raftan mı kaldırıldığı sunucu açık/kapalı vitrin durumuna bağlıdır (**Hipotez**).
