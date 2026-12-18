# Once Human Kutu / Gacha Olasılık ve Ağırlık Denetimi (Statik Analiz Raporu)

> [!IMPORTANT]
> **Metodoloji ve Kapsam:** Bu analiz **tamamen çevrimdışı (statik)** olarak yerel Steam kurulumundaki dosyalardan (`ONCE_HUMAN.exe`/Steam/steamapps/common/Once%20Human/ONCE_HUMAN.exe), `script.npk`/Steam/steamapps/common/Once%20Human/script.npk) ve `Documents/script.npk`/Steam/steamapps/common/Once%20Human/Documents/script.npk)) yapılmıştır. Çalışan oyuna, belleğe veya anti-cheat korumasına hiçbir müdahale yapılmamıştır.
>
> NetEase NeoX mimarisinde `game_common\data\*` ve `game_common\lottery\*` / `game_common\wish\*` modülleri sunucu-istemci ortak veri ve hesaplama katmanıdır. Canlı çekilişler sunucu tarafında yürütülür; bu rapor istemciye gömülü resmi `game_common` tabloları, Python 3.11 bytecode mantığı ve oyun içi olasılık beyan metinlerinin birebir karşılaştırmasını içerir.

---

## Yönetici Özeti: "20 Hesapta Sürekli Aynı Şeylerin Çıkması" Tesadüf Değil

İncelediğimiz resmi veri tabloları (`bindict`) ve paylaşılan çekiliş algoritmaları (`ReturnLotteryHelper.pyc`, `LotteryHelper.pyc`, `WishHelper.pyc`) dört farklı kutu/çekiliş sisteminde **erken çekimlerde ödül olasılıklarının kasıtlı olarak bastırıldığını veya tamamen sıfırlandığını (0.000%)** göstermektedir:

| Sistem | Oyun İçi Beyan (`activity_pop_window_desc`) | Gerçek Tablo / Kod Davranışı (`game_common`) | Erken Çekim Etkisi |
| :--- | :--- | :--- | :--- |
| **Combo Crate (Surprise Blind Box — Havuz 19: Stellar Rush)** | `Neon Turbo (0.87%)`, ilk alımda indirim; kilit uyarısı **yok** | `base_weight=5`, `weight_rule_1=1600115` → 1–20. çekimlerde `weight_change = -5` (`max(5-5, 0) = 0`) | **İlk 20 çekimde %0.000** (matematiksel olarak imkânsız) |
| **Combo Crate (Havuz 11, 12, 13, 15, 17, 18)** | Ana ödüller `%0.91 – %2.26`, ilk alımda indirim; kilit uyarısı **yok** | `base_weight=5`, `weight_rule_1=1600111/112/113` → 1–3. çekimlerde `weight_change = -5` | **İlk 3 çekimde %0.000** (ilk indirimli çekimlerde çıkması imkânsız) |
| **Lightforge Loot Crate (26+ ücretli sandık)** | `Lightforge Gem: 7.00%`, ilk 10 çekim yarı fiyat; dinamik ceza uyarısı **yok** | `base_weight=3720/100000` (`3.72%`), `weight_rule=320001..320003` → 1–5. çekimlerde `-3617 .. -1627` ceza | **1. çekimde %0.107** (beyan edilen `%7.00`'nin **65 kat altı**); ilk 10 yarı fiyatlı çekimde çıkma ihtimali `%51.6` yerine sadece **`%24.65`** |
| **No-Return Step-Up Blind Box (Havuz 1–16)** | Artan fiyatlı (`20 → 1680`) tekrarsız kutu | Ana ödül ağırlığı `%0.28–%0.85`, 2 ucuz dolgu eşya `%56.6–%68.4` | Ana ödülün **en son kutudan** çıkma olasılığı **`%78.0 – %80.2`** (son 2 kutuda `%90.5 – %93.1`) |
| **Wish Machine (20 Delikli Köstebek Tahtası)** | 20 delikli tahta görseli (eşit `1/20 = %5` algısı) | `wish_probability_data.pyc` + `WishHelper.rand_prize_grade_type` ağırlıklı kademe | 1. çekimde altın şema şansı `%5.0` yerine **`%0.50`** (4 altınlı havuzda `%20` yerine **`%0.71`**) |

---

## 1. En Kritik Bulgu: Combo Crate'lerde İlk 3 ve İlk 20 Çekimde **%0.000** Kilit (Hard Lockout)

### 1.1. Kaynak Bytecode (`game_common\lottery\ReturnLotteryHelper.pyc`)
`ReturnLotteryHelper.pyc` içinden ayrıştırılan gerçek ağırlık hesaplama fonksiyonu:

```python
def get_weight_group_change(rule_id, n):
    if rule_id <= 0:
        return 0
    data = DataMgr.common_data('lucky_draw_weight_group')
    group_ids = data.get('id_to_group_ids', {}).get('id_to_group_ids', {}).get(rule_id, ())
    for group_id in group_ids:
        row = data.get(rule_id * 1000 + group_id, {})
        draw_range = row.get('draw_range', ())
        if len(draw_range) >= 2 and draw_range[0] <= n <= draw_range[1]:
            return row.get('weight_change', 0)
    return 0

def calc_dynamic_weight(reward_key, guarantee_dict, disabled_marks):
    cfg = get_reward_data(reward_key)
    weight = cfg.get('weight', 1)
    pity_marks = cfg.get('pity_mark', ())
    if not pity_marks or (disabled_marks and pity_marks[0] in disabled_marks):
        return max(weight, 0)
    n = guarantee_dict.get(pity_marks[0], 0) + 1
    weight += get_weight_group_change(cfg.get('weight_rule_1', 0), n)
    weight += get_weight_list_change(cfg.get('weight_rule_2', 0), n)
    return max(weight, 0)
```

### 1.2. Tablo Kanıtları (`return_gift_box_pool_data.pyc` + `lucky_draw_weight_group.pyc`)
Tüm 7 ücretli Combo Crate havuzunda ana ödülün taban ağırlığı `5` iken `lucky_draw_weight_group` tablosu erken çekimlerde **`weight_change = -5`** uygular ve `max(5 + (-5), 0) = 0` sonucu üretir:

| Havuz ID | Sandık Adı (EN) | Ana Ödül | Oyun İçi Beyan (`activity_pop_window_desc`) | Taban Ağırlık | Kural ID | **%0.000 Kilitli Çekimler** | 1–10. Çekim Kümülatif | 1–20. Çekim Kümülatif |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **19** | **Combo Crate: Stellar Rush** | **Neon Turbo** (`31031022`) | **0.87%** | `5 / 1805` (`0.28%`) | `1600115` | **1 – 20. çekimler (20 çekim!)** | **0.00%** | **0.00%** |
| **11** | Combo Crate: Mirror Knight | Prism Mirror Set (`37540324`) | **1.41%** | `5 / 1785` (`0.28%`) | `1600111` | **1 – 3. çekimler** | 2.33% | 5.56% |
| **12** | Combo Crate: Veil of Moon | Veil of Moon (`84600085`) | **2.26%** | `5 / 1785` (`0.28%`) | `1600111` | **1 – 3. çekimler** | 2.33% | 5.56% |
| **13** | Combo Crate: Bonebound | Bonebound Set (`37540353`) | **1.90%** | `5 / 1985` (`0.25%`) | `1600112` | **1 – 3. çekimler** | 2.10% | 5.01% |
| **15** | Combo Crate: Midnight Weave | Midnight Weave Set (`37540269`) | **0.91%** | `5 / 1790` (`0.28%`) | `1600113` | **1 – 3. çekimler** | 2.32% | 5.54% |
| **17** | Combo Crate: Poem of Binding | Poem of Binding Set (`37540370`) | **1.70%** | `5 / 1785` (`0.28%`) | `1600111` | **1 – 3. çekimler** | 2.33% | 5.56% |
| **18** | Combo Crate: Midnight Fairytale | Midnight Fairytale Set (`37540372`) | **1.31%** | `5 / 1785` (`0.28%`) | `1600111` | **1 – 3. çekimler** | 2.33% | 5.56% |

> [!WARNING]
> **Oyun İçi Beyan Metni (`ID 920019` — Stellar Rush, Birebir İngilizce):**
> - *"Your first purchase of Crate Draw Tickets comes with a discount."*
> - *"Each opening grants 1 random reward, including Crate Cosmetics and Crate Fragments."*
> - *"The current Crate includes: **Neon Turbo (0.87%)**, Midnight Drift Set (1.86%)..."*
>
> Beyan metninde **ilk 20 çekimde `Neon Turbo` düşme olasılığının %0.000 olduğuna**, ya da 2. ödül `Midnight Drift Set`'in (`1600116`) ilk 10 çekimde `-5` ağırlık cezası yediğine dair **hiçbir ifade yer almamaktadır**. Ayrıca Havuz 11, 12 ve 18 birebir aynı ağırlıklara (`5/1785`), aynı kurala (`1600111`) ve aynı 80-çekim pity değerine sahip olmalarına rağmen arayüzde sırasıyla `1.41%`, `2.26%` ve `1.31%` gibi birbirinden tutarsız yüzdeler ilan edilmektedir.

---

## 2. Lightforge Loot Crate'ler: İlk 5 Çekimde 65 Kata Varan Gizli Bastırma (`weight_rule = 320001..320003`)

**26 farklı Lightforge Loot Crate** etkinliğinde (örn. `Forsaken Wings` [Act 60], `Party Boing!` [Act 59], `Lightforge Legacy` [Act 53] ve Act 16, 17, 29, 31, 34, 36, 38–42, 44–49, 51–55, 57–60):

- Oyun içi olasılık tablosu (`ID 900060`, `900059`, `900053`):
  - **"1) Lightforge Gem: 7.00%"**
  - **"The first 10 Lightforge Ingot purchases will be at half price."**
  - *"A Lightforge Gem is guaranteed every 20 crate openings."*
- Ancak `lottery_new_pool_data.pyc` içinde `Lightforge Gem` (`item_id = 20004`) taban ağırlığı `3720 / 100000` (`%3.72`) olarak tanımlı ve üzerine `lucky_draw_weight.pyc` içindeki `rule_id = 320003` uygulanmaktadır:

| Çekim Sırası (`n`) | `weight_list` Deltası | Efektif Ağırlık | **Gerçek Tekil Olasılık** | Beyan (`7.00%`) ile Fark | Kümülatif Çıkma Olasılığı | Sabit `%7.00` Olsaydı |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **-3,617** | 103 | **0.107%** | **65.4× daha düşük** | 0.11% | 7.00% |
| **2** | **-3,412** | 308 | **0.319%** | **21.9× daha düşük** | 0.43% | 13.51% |
| **3** | **-2,685** | 1,035 | **1.064%** | **6.6× daha düşük** | 1.48% | 19.56% |
| **4** | **-2,159** | 1,561 | **1.595%** | **4.4× daha düşük** | 3.06% | 25.20% |
| **5** | **-1,627** | 2,093 | **2.128%** | **3.3× daha düşük** | **5.12%** | **30.43%** |
| 6–8 | +247 | 3,967 | 3.957% | 1.8× daha düşük | 15.94% (8. çekim) | 44.04% |
| 9–10 | +1,689 | 5,409 | 5.319% | 1.3× daha düşük | **24.65%** (10. çekim) | **51.60%** |
| 12–15 | +6,475 | 10,195 | 9.575% | +1.4× | 52.30% (15. çekim) | 66.33% |
| 16–18 | +10,370 | 14,090 | 12.766% | +1.8× | 68.34% (18. çekim) | 72.93% |
| 19 | +13,129 | 16,849 | 14.894% | +2.1× | 73.05% | 74.82% |
| 20 | +96,280 (Pity) | Garanti | 100.000% | Hard Pity | 100.00% | 100.00% |

### Matematiksel Sonuç
- 20 çekimlik döngünün **uzun vadeli beklenen ortalaması** $E[N] = 14.386$ çekim → $1 / E[N] = 6.95\% \approx 7.00\%$ olarak denk getirilmiştir.
- Ancak **yarı fiyatlı ilk 10 çekimde** bir oyuncunun hiç Lightforge Gem alamama olasılığı **`%75.35`**tir (düz `%7.00` olasılıkta bu oran `%48.4` olurdu). Bu eğri, indirimli ilk 10 çekimi neredeyse tamamen boş geçirtip oyuncuyu tam fiyatlı 11–20. çekimlere zorlar.
- **Aynı kademede gizli ağırlık farkı:** Örneğin `Party Boing!` (Act 59) içinde UI *"Gold Ultra Item: 0.04% — Includes: Gurgle Express, Void Wings Skin: Wildlands Cutie"* yazar; gerçekte `Gurgle Express` **`%0.008`** (`8/100,000`, 12.500'de 1), diğer ödül ise `%0.030`'dur (3.75× fark). Buna karşın en ucuz 5–7 dolgu eşya (sticker/charm) havuzun **`%83.7 – %92.0`**'sini kaplar (1. çekimde Gem bastırıldığı için **`%86.9`**).

---

## 3. No-Return Step-Up Blind Box'lar (`no_return_lottery_*`): 5 Oyuncudan 4'ü Ana Ödülü En Son Kutuda Alır

Tekrarsız artan fiyatlı kutularda (`no_return_lottery_pool_data.pyc` + `no_return_lottery_box_data.pyc`) tam dinamik programlama (exact DP) hesabı:

| Kutu ID | Kutu Adı | Fiyat Basamakları (Crystgin) | Toplam | 1. Çekimde Ana Ödül | **En Son Çekimde Çıkma Olasılığı** | **Son 2 Çekimde Çıkma** | Beklenen Maliyet |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | Newbie Blind Box (`Purple Lightning`) | `[0, 0, 20, 60, 120, 320]` | 520 | 0.85% | **77.98%** (6. çekim) | **92.26%** | 437 (%84.1) |
| **2** | YaoGuang / Moon (`84600069`) | `[20, 60, 120, 240, 360, 480, 780, 1680]` | 3,740 | 0.45% | **79.96%** (8. çekim) | **90.95%** | 3,291 (%88.0) |
| **5** | Flying Tour (`86000118`) | `[20, 60, 100, 160, 300, 480, 680, 1680]` | 3,480 | 0.45% | **79.33%** (8. çekim) | **90.52%** | 3,029 (%87.0) |
| **16** | Nailoong (`Spirited Nailoong`) | `[20, 60, 100, 160, 320, 480, 980, 1560]` | 3,680 | 0.28% | **80.17%** (8. çekim) | **93.08%** | 3,277 (%89.1) |

- **Newbie Blind Box**'ta verilen "2 ücretsiz çekim"de 2 ucuz dolgu eşya tek başına **`%68.38`** (`34.19% + 34.19%`) ağırlığa sahiptir; yeni hesapların **`%97.96`**'sı 2 ücretsiz çekimde ana ödülü göremez ve sürekli aynı 2–4 dolgu eşyayı alır.

---

## 4. Wish Machine (`wish_probability_data.pyc` + `WishHelper.rand_prize_grade_type`): 20 Delik Eşit Değil

Oyun içi arayüz 20 köstebek delikli bir tahta sunar; ancak `WishHelper.rand_prize_grade_type` her çekimde `wish_probability_data.pyc` tablosundan **çekim sırasına bağlı aşırı dengesiz ağırlıklar** okur (50.000 tekrarlı tam kod simülasyonu):

| Wish Havuzu (`lib`) | Altın Ödül Sayısı | Adil Tahta (1. Çekim) | **Gerçek 1. Çekim** | İlk 5 Çekim (Adil: %25 / %68) | İlk 10 Çekim (Adil: %50) | Ortalama Çekim (Adil: 10.5) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **201** | 1 / 20 | 5.0% | **0.50%** (10× düşük) | **5.35%** | **20.50%** | **14.13 / 20** |
| **101** | 1 / 20 | 5.0% | **0.62%** (8× düşük) | **5.93%** | **27.51%** | **13.28 / 20** |
| **102 / 202** | 4 / 20 | 20.0% | **0.71%** (28× düşük) | **12.78%** | **61.95%** | **9.33 / 20** |

---

## 5. Ek Teknik Bulgular

1. **Klasik Çekiliş (`lottery_data.pyc` / `lottery_group_data.pyc` / `LotteryHelper.pyc`):**
   - `get_first_N_must_show` fonksiyonu `free_must_items` alanındaki eşyaları (`(121, 127)` ve `(102, 103, 104)`) **ilk çekimlerde %100 sabit sırayla** verir.
   - `lottery_group_data[1_5]` (`5级特质`) üzerinde `back_num = (3, 3)` kuralı bulunur: Son düşmeden itibaren 3 çekim geçmeden (`lgap_num < 3`), yüksek kademenin tüm olasılığı doğrudan alt kademeye (`group 3`) aktarılır (**%0 kilit**).
2. **Bölgesel Fark (`lucky_draw_logic_data.pyc`):**
   - `cn_pc` (Çin istemcisi) yapılandırmasında `draw_count: 10` iken `eu_pc`, `jp_pc`, `kr_pc`, `sea_pc`, `sa_pc` (Global) sürümlerinde `draw_count: 5` olarak tanımlıdır.
3. **Doğrulama Script'leri (Tekrarlanabilir Kanıt):**
   - `bindict` çözücü (Ghidra ile `ONCE_HUMAN.exe`/Steam/steamapps/common/Once%20Human/ONCE_HUMAN.exe) `0x1404ccf4c` / `0x1404ccbc4` fonksiyonlarından doğrulanmıştır): `bindict_decoder.py`
   - Bytecode ayrıştırıcı (NetEase özel Python 3.11 opcode tablosu `opcode.pyc` üzerinden): `dis_lottery.py`
   - Tam matematiksel doğrulama & DP hesabı: `audit_part4_math.py`
   - İngilizce oyun içi beyan metni & Wish simülasyonu: `audit_en_exact.py` & `audit_part6_en_and_wish.py`

---

## 6. Önemli Hukuki / Bilimsel Not
- Bu bulgular **istemci kurulumunda resmi olarak dağıtılan `game_common` veri tabloları ve paylaşılan kodlardan** elde edilmiştir.
- Canlı sunucuda gerçekten bu tabloların çalıştığını tüketici mercileri / kamuoyu önünde **kesin deneysel kanıtla** desteklemek için bir sonraki adım, özellikle:
  1. **Combo Crate: Stellar Rush (Pool 19)** ilk 20 çekimde hiç `Neon Turbo` düşüp düşmediğini,
  2. **Lightforge Loot Crate** ilk 5 çekimde `Lightforge Gem` oranının `%7.00` yerine `~%1.0` civarında kalıp kalmadığını
  topluluk çekim geçmişi (draw history) verisi üzerinde **Binom / Ki-Kare hipotez testiyle** doğrulamaktır (ör. Lightforge ilk 5 çekimde sadece 200 çekimlik örneklemde dahi `p < 0.0001` ile `%7.00` iddiası reddedilir).
