# ONCE HUMAN — DERİNLEMESİNE STATİK VERİ, MONETİZASYON VE ALGORİTMA DENETİMİ (2. FAZ)

> [!IMPORTANT]
> **Metodoloji ve Kapsam:** Bu rapor **%100 çevrimdışı (offline) statik analiz** ile yerel Steam kurulumundaki dosyalardan (`ONCE_HUMAN.exe`/Steam/steamapps/common/Once%20Human/ONCE_HUMAN.exe), `script.npk`/Steam/steamapps/common/Once%20Human/script.npk) ve `Documents/script.npk`/Steam/steamapps/common/Once%20Human/Documents/script.npk)) üretilmiştir. Çalışan oyun sürecine, belleğe veya anti-cheat bileşenlerine **hiçbir müdahale yapılmamıştır**.
>
> Toplam **101.851** birleştirilmiş arşiv girdisi (`script.npk`: 101.807 + `Documents/script.npk`: 2.345 yama kaydı) indekslenmiş; **9.929** çekirdek `.pyc` modülü (1.806 `game_common\data` tablosu, 812 `client_data` tablosu, 7 bölgenin tamamı ve 4.564 mantık modülü) sıfır hatayla ayrıştırılmıştır. Bu rapordaki tüm sayısal bulgular [verify_all_findings_part2.py](../../../verify/verify_all.py) ile tek komutta (`12/12 PASS`) bağımsız olarak yeniden doğrulanabilir.

> [!NOTE]
> **Dil / Lokalizasyon Notu:** Oyunun `translate\` dizininde toplam 49 çeviri dosyası (`en`, `de`, `fr`, `jp`, `kr`, `la_es`, `pt`, `ru`, `cn_zh`, `hk_zh`) bulunmaktadır; **Türkçe lokalizasyon (`tr`) mevcut değildir**. Tüm çapraz doğrulamalar oyunun resmi İngilizce (`translate_data_en*.pyc`) ve Çince kaynak metinleri üzerinden birebir alıntıyla yapılmıştır.

---

## 1. YÖNETİCİ ÖZETİ: EN ÇARPICI 5 YENİ BULGU

1. **Sistematik Sahte İndirim / Üstü Çizili Fiyat İllüzyonu (`store_data.pyc`, `store_single_item_price_data.pyc`, `battle_pass_discount_data.pyc`):**
   - Mağazadaki 720 indirimli ürünün **635'i (%88,2)** ya veri tabanında **hiçbir zaman tam fiyattan satılmamış** (372 üründe indirim penceresi tüm satış penceresini %100 kapsıyor) ya da **365–499 gün süren kalıcı/sahte indirim** (263 ürün) statüsündedir.
   - Tekil ürün fiyat tablosunda (`store_single_item_price_data.pyc`) **478 ürünün 251'i (%52,5)** herhangi bir tarih/kampanya süresi olmaksızın **kalıcı olarak** `discount_price < price` (`-%93,8`'e varan sahte indirim) ile tanımlıdır.
   - 6 ardışık sezonun tamamında **"Luxurious Edition Flash Sale (10% off)"** olarak pazarlanan Battle Pass "flaş indirimi", veri tabanında sezon başına **372 ile 450,4 gün** arası sürmektedir (60 günlük sezonun 6 katından uzun).

2. **Çin (`cn_pc`) vs Global Bölge Ayrımcılığı — 2× Fazla Çekiliş ve %40'a Varan Gizli Fiyat Primi (`lucky_draw_logic_data.pyc`, `recharge_data.pyc`, `recharge_stage_node_data.pyc`):**
   - `lucky_draw_logic_data.pyc` içinde Çin (`cn_pc`) için `draw_count = 10` iken; EU, NA, JP, KR, SEA, SA ve HMT sunucularının tamamında `draw_count = 5` olarak yarıya indirilmiştir (**2,0× fark**).
   - `recharge_data.pyc` içindeki tüm temel Crystgin/Battle Pass/Meta Pass paketlerinde ABD oyuncuları Çin'e göre **+%6,5 ila +%20,6**, Avrupa (EUR) oyuncuları ise **+%15,0 ila +%30,2** daha fazla öder. Daha çarpıcısı: `h73.yj98.x90` (1.090 Crystgin) ve `h73.yj198.x85` (2.280 Crystgin) indirim SKU'larında Çin fiyatı %10–%15 düşürülürken (`¥98 → ¥88`, `¥198 → ¥168`), ABD ve AB fiyatları **hiç düşürülmeden** (`\$14.99` / `€14.99` ve `\$29.99` / `€29.99`) bırakılmış, AB primi **+%39,8**'e çıkmıştır.
   - Çin sunucusunda 10 adet özel takas mağazası ürünü (S13–S15 Stardust Secret Crate dâhil) ve 12 vs 5 sohbet hediye etkinliği bulunmaktadır.

3. **Gizli Üstel Drop Azaltma (`prob → 0.0001%`) ve 794 Sessiz Günlük/Döngüsel Limit (`DropHelper.pyc`, `gift_player_drop_rule_data.pyc`):**
   - `DropHelper.cal_avatar_limit_drop_prob` fonksiyonu, **246 farklı drop kuralında** (silahlar, zırhlar, mobilya formülleri, Chaos Deviation'lar) belirli düşme sayısından (`half_num`) sonra olasılığı her seferinde $\text{prob} \times (1 - \text{half\_rate})^{\text{half\_times}}$ şeklinde **üstel olarak kırpar** ve `max_half_times` eşiğinde **`1e-06` (%0,0001 — milyonda bir)** seviyesine çökertir.
   - Toplam **794** kural sessiz günlük/saatlik/döngüsel üst limit uygular; oyunculara hiçbir arayüzde bu üstel düşüş bildirilmez.

4. **EOMM Seri Mağlubiyet Koruması, 3.114 Sahte Oyuncu Profili ve Yapay Zekâ "Robot Üsleri" (`matching_room_parameters_data.pyc`, `dummy_player_info_data.pyc`, `robot_territory_*`):**
   - Eşleştirme tablosunda açıkça **`rounds_consecutive_lose_triggered_protection`** (1, 2 veya 4 ardışık yenilgide tetiklenen koruma) ve **`time_trigger_for_robot_matching`** (120 veya 180 saniye sonra oyuncuyu **fark ettirmeden bot maçına atan** zamanlayıcı) tanımlıdır.
   - `dummy_player_info_data.pyc` ve `pvp_robot_name_lib.pyc` içinde **3.114 AB / 3.105 Çin** sahte oyuncu profili yer alır; `game_common\utility.pyc` içindeki `check_uds_robot_name()` fonksiyonu **gerçek oyuncuların bu 3.114 kullanıcı adını almasını yasaklayarak** gizli botların gerçek oyuncularla çakışmasını önler.
   - RaidZone (`rust`) sunucularında çevrimiçi oyuncu sayısına göre 52 hazır üs şablonundan **7 ila 17 sahte AI "Robot Üssü"** her 120 saniyede bir haritaya yerleştirilir.

5. **Ücretli Şans Çantalarında %0,0003 Büyük Ödül, Ölü %0 Çark Dilimleri ve Gizli 23 Kademeli VIP + Big Data Mağaza Motoru (`military_supply_crate_*`, `turntable_lottery_*`, `charge_vip_param_data.pyc`, `MallBigDataHelper.pyc`):**
   - 100 Crystgin'lik `Black Friday / New Year / Carnival Special Lucky Bag` çantalarında açıklanan `6.666 Crystgin` ödülünün gerçek olasılığı **`%0,0003` (333.333'te 1)**, doğrudan beklenen Crystgin getirisi ise yalnızca **`10,07` Crystgin**dir. `Surprise Lucky Gift Box` (100 Crystgin) ise **%88,0 oranla harcama şartlı kupon** (`100–500 Crystgin` harca), yalnızca **%0,20** kostüm verir (pity = `0`).
   - `Starfire Wheel` (`100301`) 8 dilimli çarkında 2 adet S-kademe dilimin toplam ağırlığı **`%1,0`** (`%0,50`/dilim) iken C-kademe dolgu **`%55`**tir. Geri dönen oyuncu yükseltilmiş çarkında (`100102`) ise S-kademe ödüller (`Lucky Crit`, `Treasure Vault Tier Upgrade`) tabloda görünmesine rağmen ağırlığı **`0` (%0,000 ölü yem dilim)** olarak ayarlanmıştır.
   - Gizli **23 kademeli VIP harcama merdiveni** (`¥4` → `¥1.500.000` ≈ **\$207.000 USD**) ve NetEase'in canlı Big Data tavsiye API'si (`h73na-udataresys-extranet.nie.easebar.com/recommender/play`) 11 ayrı mağaza tıklama olayını toplayarak Seviye 40+ oyunculara günde **1.000'e kadar** hedefli pop-up satın alma teklifi (`notify_pay_recommend`) gönderir.

---

## 2. VEKTÖR A: GÖZDEN KAÇAN GACHA, BATTLE PASS, ETKİNLİK ÇARKI VE DÖNÜŞÜM TUZAKLARI

### A1. 4 Ek Lightforge Sandığında Daha 67,4 Kat Erken Çekim Bastırması (`330001..330003`)
1. Faz'da `320001..320003` kurallarını kullanan 26 Lightforge sandığı tespit edilmişti. Tüm `lucky_draw_weight.pyc` (22 kural) ve `lottery_new_pool_data.pyc` (1.050 satır) taraması sonucunda, daha önce incelenmemiş **`330001`, `330002`, `330003`** kurallarını kullanan **4 ek Lightforge sandığı** daha tespit edilmiştir (toplam **30** bastırılmış Lightforge sandığı):

| Havuz / Etkinlik | Sandık Adı (EN) | Kural ID | Taban Ağırlık (`20004` Gem) | 1. Çekim Deltası (`d1`) | **Gerçek 1. Çekim Olasılığı** | Resmi Beyan (`activity_pop_window_desc`) | **Fark Katı** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **16** | Youthful Glory | `330001` | `372 / 10.000` (`3.72%`) | **`-362`** | **`0.1038%`** (`10 / 9.638`) | `Lightforge Gem: 7.00%` (`APWD 900017`) | **67,4× düşük** |
| **17** | Nightbloom Sect | `330002` | `744 / 19.951` (`3.73%`) | **`-724`** | **`0.1040%`** (`20 / 19.227`) | `Lightforge Gem: 7.00%` | **67,3× düşük** |
| **29** | Rimecold Sovereign | `330003` | `372 / 10.000` (`3.72%`) | **`-362`** | **`0.1038%`** (`10 / 9.638`) | `Lightforge Gem: 7.00%` (`APWD 900029`) | **67,4× düşük** |
| **31** | Scorching Craving | `330001` | `372 / 10.000` (`3.72%`) | **`-362`** | **`0.1038%`** (`10 / 9.638`) | `Lightforge Gem: 7.00%` (`APWD 900031`) | **67,4× düşük** |

- **Tam Ağırlık Eğrisi (`330001` / `330003`, ilk 10 çekim):** `[-362, -341, -268, -216, -163, +25, +25, +25, +169, +169]` — 20. çekimde `+9.628` hard pity. Yarı fiyatlı ilk 5 çekimin tamamı ağır negatif ceza altındadır.

### A2. Combo Crate İkincil Ödül Bastırması (`1600114`, `1600116`) ve %80 Değer Kaybettiren Tekrar Dönüşümü
`lucky_draw_weight_group.pyc` içindeki tüm 6 kural tarandığında, ana ödüllere ek olarak **ikincil büyük ödüllerin de** erken çekimlerde bastırıldığı doğrulanmıştır:
- **Havuz 15 (`Umbral Weaver`) — `Roentgen Reveal - KAM` (`rk=15002`, `item=15423008`):**
  - Resmi Beyan (`APWD 920014`): *"This Crate includes: Midnight Weave Set (0.91%), **Roentgen Reveal - KAM (1.41%)**..."*
  - Gerçek Tablo (`return_gift_box_pool_data.pyc` + `rule 1600114`): Taban ağırlık `10 / 1.790` (`0.559%`), **1–3. çekimlerde `weight_change = -5`** -> efektif ağırlık `5 / 1.780` = **`%0,281`** (**beyan edilen `%1,41`'in 5,02 kat altı!**).
- **Havuz 19 (`Stellar Rush`) — `Midnight Drift Set` (`rk=19002`, `item=37540375`):**
  - Resmi Beyan (`APWD 920019`): *"**Midnight Drift Set (1.86%)**"*
  - Gerçek Tablo (`rule 1600116`): Taban `30 / 1.805` (`1.662%`), **1–10. çekimlerde `weight_change = -5`** -> **`25 / 1.795 = %1,393`** (aynı 1–20 çekim aralığında ana ödül `Neon Turbo` `%0,000` kilitlidir).
- **Gizli Tekrar (Duplicate) Dönüşüm Değer Kaybı:**
  - **Lightforge Loot Crate (`lottery_new_pool_data.pyc` vs `lottery_new_shop_data.pyc`):** Toplam 976 eşleştirilen ayrıştırılabilir havuz slotunun **430 slotu (%44,1)** tam **`%20,0`** iade verir (mağazada **5 Lightforge Relic [`20002`]** fiyatlı yaygın Sticker/Charm'lar — ki tüm çekimlerin **%83,7–%92,0**'sini oluşturur — tekrar çıktığında sadece **1 Relic**'e dönüşür = **%80 değer yıkımı!**). Toplam **628 slot (%64,3)** mağaza fiyatının **`%33,3` veya daha azını** (`%12,5` ila `%33,3`) iade eder; `%100` iade yalnızca ultra-nadir `is_treasure=1` eşyalara (330 slot) uygulanır.
  - **Combo Crate Tekrar İadesi (`return_gift_box_pool_data.pyc`):** `Neon Turbo` (`deduct_price=2.480` Crystgin) tekrarı yalnızca **`33`** parça (`20005`), `Midnight Drift Set` (`1.080` Crystgin) yalnızca **`13`** parça, dolgu eşyalar ise **`1–2`** parça iade eder.

### A3. Etkinlik Çarkları (Turntable Roulette): %1 S-Kademe ve Yükseltilmiş Çarkta **%0,000 Ölü Yem Dilimler**
- **Tablolar:** `turntable_lottery_pool_data.pyc`, `turntable_lottery_sub_pool_data.pyc`, `turntable_lottery_reward_data.pyc`, `turntable_lottery_special_effect_data.pyc`
- **Starfire Wheel (`sub_pool=100301`, `activity_id=3510801`):**
  - Resmi Beyan (`APWD 3510801`): *"Reward Grades: There are four grades: S, A, B, and C. Guarantee System: After 20 total spins, you are guaranteed 1 Grade S reward."* — **Hiçbir olasılık yüzdesi açıklanmaz.**
  - Gerçek Tablo: Görsel olarak eşit 8 dilimli çarkta (`reward_counts = [2, 2, 2, 2]`) ağırlıklar **`reward_weights = [1, 14, 30, 55]`** olarak atanmıştır:
    - 2 adet **Grade S** dilimi (`Stardust Secret Crate S12 Legendary`, `Starfire Festival 5-5 Deviation Selection Pack`): Toplam **`%1,0`** (**dilim başına `%0,50`** — görsel `1/8 = %12,5` algısının **25 kat altı!**).
    - 2 adet **Grade C** dolgu dilimi (`Mod Dust x500`, `Active Starchrom Crate`): **`%55,0`** (`%27,5`/dilim). Grade B+C toplamı **`%85,0`**.
- **Geri Dönen Oyuncu Yükseltilmiş Çarkı (`activity_backflo_wheel`, `sub_pool=100102`):**
  - Tabloda `reward_tiers = [1, 2, 3, 4]` ve `reward_weights = [0, 15, 36, 49]` tanımlıdır.
  - `turntable_lottery_reward_data.pyc` içinde **`10030` (`Lucky Crit`, `tier=1, is_special=1`)** ve **`10031` (`Treasure Vault Tier Upgrade`, `tier=1, is_special=1`)** ödülleri `pool_id = 100102` altında hâlâ çark dilimi olarak yer almasına rağmen **`weight = 0` (`%0,000`)** nedeniyle **asla düşemeyen görsel yem dilimlerdir**.

### A4. Ücretli Şans Çantaları, Butterfly's Emissary `-5` Cezası ve Battle Pass Stardust Secret Crate'leri
56 adet sandık içeren `military_supply_crate_data.pyc` + `military_supply_crate_drop_data.pyc` + `military_supply_crate_rare_reward_drop_config_data.pyc` ve `MilitarySupplyCrateHelper.pyc` analizi:

1. **Ücretli Şans Çantaları (`37570071 Black Friday`, `37570092 New Year`, `37570160 Carnival`, `37570177 Lightforge Lucky Bag` — Fiyat: `100 Crystgin`):**
   - Resmi Eşya Açıklaması (`item_data.pyc`): *"Open in your backpack to randomly receive one of the following rewards: **Lightforge Ingot ×10, Crystgin ×6,666**, Lightforge Ingot ×1, Crystgin ×66, Crystgin ×20, Crystgin ×10, Crystgin ×5, [100 Off 500] Shop Coupon, [50 Off 300] Shop Coupon."* (**Hiçbir oran yazmaz!**)
   - Gerçek Tablo (`tot_weight = 1.000.000`):
     - `Crystgin ×6.666`: **`3 / 1.000.000 = %0,0003`** (**333.333'te 1!**)
     - `Lightforge Ingot ×10`: **`10 / 1.000.000 = %0,0010`** (**100.000'de 1!**)
     - `Lightforge Ingot ×1`: `%2,9987` (`must_rare = 20`; `37570177`'de `%1,9987`)
     - `Crystgin ×5 / ×10 / ×20 / ×66`: sırasıyla `%27 / %22 / %16 / %5` (**%70'i ödenen 100 Crystgin'in çok altında nakit zararı!**)
     - Harcama şartlı kuponlar (`[50 Off 300]`, `[100 Off 500]`): **`%27,0`** (`%16 + %11`).
     - **Beklenen Doğrudan Crystgin Değeri (EV):** $6666 \times 3\cdot10^{-6} + 66\times 0.05 + 20\times 0.16 + 10\times 0.22 + 5\times 0.27 = \mathbf{10,07\text{ Crystgin}}$ (100 Crystgin karşılığı yalnızca %10,07 doğrudan geri dönüş!).
2. **`Surprise Lucky Gift Box` (`37570343`, Fiyat: `100 Crystgin`, `must_rare = 0` — Pity YOK!):**
   - Eşya açıklaması ilk sırada 3 kostüm setini (`Royal Era Set`, `Cityscape Set`, `Mithril Traveler Set`) listeler; gerçek olasılık her bir set için **`%0,20`** (toplam `%0,60`), **`%88,0`** ise **`100–500 Crystgin` ekstra harcama gerektiren mağaza kuponlarıdır** (`[60 Off 100]` %27, `[200 Off 500]` %27, `[100 Off 200]` %17, `[150 Off 300]` %17).
3. **`Butterfly's Emissary Crate I` (`37560002`) ve `II` (`37560017`):**
   - `military_supply_crate_rare_reward_drop_config_data.pyc` içinde **`count = 0` (ilk çekim) için `add_weight = -5`** cezası uygulanır (taban `rare_w = 70` → `65`, olasılık `%0,870 → %0,808`'e düşürülür; artış ancak 14. çekimde başlar).
4. **Battle Pass `Stardust Secret Crate` (S12, S13, S14, S15 — `38600132..135`, `37570186..189`, `37570294..297`, `37570323..326`):**
   - **Rare (`20` jeton):** **`%80,0`** basit malzeme/para (`Random Supply Crate` tek başına `%45,0`), öne çıkan Deviation kostümleri **`%0,0150` (6.667'de 1!)**, **`must_rare = 0` (Pity YOK!)**.
   - **Epic (`35` jeton):** `%60,0` jeton/para, ana Mythic Deviation kostümü **`%0,1500` (667'de 1)**, **`must_rare = 0` (Pity YOK!)**.
   - **Legendary (`70` jeton):** S12–S14'te `%2,50` ve **`must_rare = 0`**; S15 (`37570325`) ile 40-çekim pity eklendi (`R=1 / N=999.999` tetikleyici + normal havuzda `%2,50`).
   - **Mythic (`100` jeton):** `%15,0` Mythic kostüm, `must_rare = 5`.
5. **`Skin Time Boxes` (`skin_time_box_info_data.pyc`, 48 kutu):** Beyan `Permanent 2% / 7d 10% / 3d 27% / 1d 61%` tablo ağırlıklarıyla (`[66, 330, 891, 2013]`, toplam `3.300`) uyumludur; ancak çekimlerin **%88'i 1–3 günlük geçici kiralama** verir (`days=[45, 7, 3, 1]`, `max_days=45` kalıcı eşiği).
6. **`Red Envelope Crystgin Rebate` (`red_envelope_rebate_amount_data.pyc`):** Tüm 5 harcama kademesinde (`100` / `1.000` / `2.000` Crystgin) ağırlıklar **`(53, 45, 2)`** şeklindedir: **%53** en düşük `%15` iade, **%45** `%30` iade, reklamı yapılan **`%75` iade yalnızca `%2,00`** olasılıktır (beklenen ortalama iade = **`%22,95`**).
7. **Wish Machine Ek Tespiti (`wish_prize_property_data.pyc`):** 340 ödülün **113'ünde** dahili `grade` ile oyuncuya gösterilen `show_grade` değeri uyuşmamaktadır (örn. `grade=4` iken `show_grade=3`, veya `grade=3` iken `show_grade=2`).

#### Bytecode Kanıtı (Vektör A — `MilitarySupplyCrateHelper.pyc` & `LotteryNewHelper.pyc`)
`game_common\helper\MilitarySupplyCrateHelper.pyc` içinde **`no_rare_loot_times`, `no_middle_loot_times`, `total_loot_times`, `rare_idx_get`** alanlarının tamamı `SERVER_ONLY` olarak tanımlı olup oyuncudan gizlenir (satır 126–198):
```python
# game_common\helper\MilitarySupplyCrateHelper.pyc [line 20-30] (Ayrıştırılmış Bytecode)
class SingleMilitarySupplyCrateDef(CustomDict):
    Property('left_free_loot_times', 0, OWN_CLIENT, LOD_LOW, PER)
    Property('no_rare_loot_times',   0, SERVER_ONLY, LOD_LOW, PER)  # Pity sayacı istemciye GÖNDERİLMEZ
    Property('no_middle_loot_times', 0, SERVER_ONLY, LOD_LOW, PER)
    Property('total_loot_times',     0, SERVER_ONLY, LOD_LOW, PER)  # Toplam çekim istemciye GÖNDERİLMEZ
    Property('rare_idx_get', IntKeyIntValueDict, SERVER_ONLY, LOD_LOW, PER)
```

---

## 3. VEKTÖR B: OYUNCU PROFİLİNE / HARCAMAYA / BÖLGEYE GÖRE AYRIMCILIK

### B1. Çin (`cn_pc`) vs Global (`eu_pc`, `na_pc`, `jp_pc`, `kr_pc`, `sea_pc`, `sa_pc`, `hmt_pc`) Tam Kıyaslaması
`game_common\data\<bölge>\` (31 tablo × 7 bölge + `root_na`) ve `client_data\<bölge>\` (17 tablo) üzerindeki tüm `_$S@TIDS$_` çeviri anahtarı gürültüleri elendikten sonra **21 tabloda gerçek veri/parametre farkı** tespit edilmiştir:

| Tablo / Sistem | Çin (`cn_pc`) | Global (`eu_pc` / `na_pc` / `jp` / `kr` / `sea`) | Fark / Etki |
| :--- | :---: | :---: | :--- |
| **`lucky_draw_logic_data.pyc`** (`draw_count`) | **`10` çekim** | **`5` çekim** (tüm 7 global bölgede!) | Çin'de **2,0× fazla** çekiliş hakkı/kazanan |
| **`unit_exchange_shop_data.pyc`** | **637 ürün** (`tab 4202` + `4002` dâhil) | **627 ürün** | **10 Çin'e özel** takas ürünü (S13/S14/S15 Stardust Secret Crate dâhil) |
| **`chat_gift_data.pyc`** | **13** sohbet ödül etkinliği | **6** etkinlik (`+12` CN vs `+5` EU) | Çin'de 2× fazla ücretsiz sohbet kod etkinliği |
| **`activity_config.pyc`** | `+6` CN-özel (`Treasure Room` C2C pazarı, WeChat Aylık Ödül, Doğum Günü Hediyesi) | `+4` EU-özel (Creator Program, Konsol geri bildirim) | Çin'de aylık düzenli ödül & oyuncu-arası takas pazarı |
| **`magic_shop_data.pyc`** (`week_limit_num`) | `[7, 30]` | `[8, 30]` | Haftalık limit farkı |
| **`activity_gravity_params_data.pyc`** | `[100M, 250M, 460M, 700M]` | `[20M, 50M, 90M, 150M]` | Sunucu nüfusuna göre ölçeklendirilmiş etkinlik eşiği |

### B2. Gerçek Para Fiyatlandırmasında Bölgesel Prim (`recharge_data.pyc` & `recharge_stage_node_data.pyc`)
Kur referansı `1 USD = 7.25 CNY`, `1 EUR = 1.08 USD` alındığında **175 çift-fiyatlı SKU** genelinde Çin'e kıyasla ABD ve özellikle Avrupa (EUR = USD 1:1 parite cezası nedeniyle) sistematik olarak fazla ücretlendirilmektedir:

| SKU / Paket | İçerik | Çin (`CNY`) | USD Karşılığı | ABD (`USD`) | **ABD Farkı** | Avrupa (`EUR`) | **AB Farkı (USD bazlı)** |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `h73.yj6` | 60 Crystgin | ¥6 | \$0.83 | \$0.99 | **+19,6%** | €0.99 (\$1.07) | **+29,2%** |
| `h73.yj30` / `h73.qyk` | 330 Crystgin / Meta Pass | ¥30 | \$4.14 | \$4.99 | **+20,6%** | €4.99 (\$5.39) | **+30,2%** |
| `h73.yj98` | 1.090 Crystgin | ¥98 | \$13.52 | \$14.99 | **+10,9%** | €14.99 (\$16.19) | **+19,8%** |
| **`h73.yj98.x90`** *(10% indirim)* | **1.090 Crystgin** | **¥88** *(indirimli!)* | \$12.14 | **\$14.99** *(indirim YOK!)* | **+23,5%** | **€14.99** *(indirim YOK!)* | **+33,4%** |
| `h73.yj198` | 2.280 Crystgin | ¥198 | \$27.31 | \$29.99 | **+9,8%** | €29.99 (\$32.39) | **+18,6%** |
| **`h73.yj198.x85`** *(15% indirim)* | **2.280 Crystgin** | **¥168** *(indirimli!)* | \$23.17 | **\$29.99** *(indirim YOK!)* | **+29,4%** | **€29.99** *(indirim YOK!)* | **+39,8%** |
| `h73.yj648` | 7.880 Crystgin | ¥648 | \$89.38 | \$99.99 | **+11,9%** | €99.99 (\$107.99) | **+20,8%** |
| `h73.bp168` | Battle Pass Luxurious | ¥158 | \$21.79 | \$23.99 | **+10,1%** | €23.99 (\$25.91) | **+18,9%** |
| `h73.bp100` | Battle Pass Level Up | ¥90 | \$12.41 | \$13.99 | **+12,7%** | €13.99 (\$15.11) | **+21,7%** |
| **Recharge Milestone `10009`** | **En Üst Harcama Ödülü** | **¥5.000** | **\$689.66** | **\$769.99** | **+11,6%** | **€769.99 (\$831.59)** | **+20,6% (+\$142 fazla!)** |

### B3. Hesap Durumuna ve Harcamaya Bağlı Kod Dallanmaları
Tüm 4.564 mantık modülü (`game_common\*`, `entities\*`, `helper\*`, `ui\*`) tarandığında:
- **Gacha / Lootbox Ağırlıklarında Harcama/VIP Dallanması (Dürüst Negatif Bulgu):** `ReturnLotteryHelper.pyc`, `LotteryNewHelper.pyc`, `NoReturnLotteryHelper.pyc`, `WishHelper.pyc` istemci-ortak bytecode'larında `total_pay` veya `vip_level`'a bağlı doğrudan ağırlık değişimi **bulunmamıştır** (canlı sunucu-özel kodlar istemcide yoktur; ancak istemci-ortak katmanda çekim ağırlıkları çekim sayacına `guarantee_dict` bağlıdır).
- **DOĞRULANAN Hesap-Durumu Manipülasyonları:**
  1. **Yeni Oyuncu Drop Değişimi (`DropHelper.get_new_player_replace_item_dict` + `unit_die_drop_data.pyc`):** 5 drop ID'sinde (`1200401..1200404`, `1200717`) yeni oyuncular için **`20001` (Lightforge Ingot) → `(37900112, 1)`** ve **`20002` (Lightforge Relic) → `(1001, 266/388 Energy Link)`** ile değiştirilir.
  2. **Geri Dönen Oyuncu 2× Şans Bonusu (`activity_deviation_data.pyc`, `id=2200043`):** Normal oran `base_rate = 10` iken geri dönen oyunculara **`returning_add_rate = +10`** (toplam `20` — **2,0× oran!**) uygulanır (`new_player_define = 20`).
  3. **Geri Dönen Oyuncu Özel Çarkı (`ReturningHelper.pyc` + `turntable_lottery_pool_data[1004]`):** Çevrimdışı gün (`lost_days`, `account_history_online_times`) eşiklerine göre özel `backflow` çarkı ve ödülleri tetiklenir.
  4. **Gizli 23 Kademeli VIP Harcama Sınırı (`charge_vip_param_data.pyc` + `SysStoreHelper.check_store_goods_vip_lv_limit`):** Oyuncu arayüzünde gizli tutulan `VIP 0 (¥4)` → `VIP 22 (¥1.500.000 ≈ \$207.000 USD)` harcama kademeleri `get_avatar_vip_level` üzerinden mağaza ürün erişimini (`vip_limit`) kontrol edebilir.

---

## 4. VEKTÖR C: MAĞAZA, SAHTE İNDİRİMLER VE DİNAMİK FİYATLANDIRMA KARANLIK DESENLERİ

### C1. `store_data.pyc` ve `store_single_item_price_data.pyc`: 886 Adet Sahte / Kalıcı Üstü Çizili Fiyat
`game_common\data\store_data.pyc` (1.931 mağaza ürünü) ve `store_single_item_price_data.pyc` (478 tekil fiyat) tam zaman damgası analizi:

| Kategori | Tespit Edilen Ürün Sayısı | Oran | Somut Kanıt Örnekleri (`good_id` / `item_id`) |
| :--- | :---: | :---: | :--- |
| **1. Hiçbir Zaman Tam Fiyattan Satılmamış (`rate_start <= enable_start` ve `rate_end >= enable_end`)** | **372 ürün** | İndirimlilerin **%51,7**'si | `100100026 Aerial Set` (`2.280 → 1.280`, satış & indirim `2025-11-18..2026-11-25` = **372 gün**); `100100057 Whimsical Night Set` (`1.280 → 880`, **379 gün**); `100100083 Golden Years Set` (`1.280 → 780`, **379 gün**); `100100089 Plushie Party Set` (`1.280 → 1.080`, **393 gün**) |
| **2. Kalıcı / Bitişsiz / >365 Günlük "İndirim"** | **263 ürün** | İndirimlilerin **%36,5**'i | `100100004 Furutaka Demeanor Set` (`1.280 → 1.080`, **499 gün**); `100100040 Blackfire Skull Set` (`580 → 60`, `-%89,7`, **470 gün**); `100100001 Shadow Panther Set` (`2.280 → 1.780`, **381 gün**); `100100002 Punk Puppy Set` (`1.280 → 1.089`, **392 gün**) |
| **TOPLAM SAHTE / KALICI İNDİRİM (`store_data.pyc`)** | **635 / 720** | **%88,2** | Geri kalanların 17'si de 180–365 gün (`Lightforge Ingot x40`: `6.700 → 4.880`, **315 gün**); yalnızca 68'i ≤180 gün |
| **3. Zamansız Kalıcı Üstü Çizili Fiyat (`store_single_item_price_data.pyc`)** | **251 / 478** | **%52,5** | Zaman damgası alanı dahi yok: `11022248 Weapon Charm: Floral` (`160 → 10`, **`-%93,8`**); `32550564 Wooden Record Player` (`110 → 10`, **`-%90,9`**); `31032022 Purple Lightning` (`1.280 → 320`, **`-%75,0`**); `84100129 Stellar Mew-verse Hat` (`4.200 → 1.280`, **`-%69,5`**) |
| **4. 1 Yılı Aşan Battle Pass "Flash Sale" (`battle_pass_discount_data.pyc`)** | **6 / 6 sezon** | **%100,0** | Tüm 6 sezon (`100001..150001`) **"Luxurious Edition Flash Sale — 10% off"** metniyle **372,0 – 450,4 gün** arası aktif kalır |

### C2. Wish Bazaar / Magic Shop Kişiselleştirilmiş Rastgele İndirim Çarpıklığı (`magic_shop_random_data.pyc`)
Resmi UI açıklaması (*"random limited-time discounts"*, `magic_shop_data.pyc`) indirim oranlarının ağırlığını gizler:
- **Sezon 1–4 (`sum=145`):** En yüksek **%70 indirim (`0.3`, `is_lucky=1`)** olasılığı yalnızca **`%5,52`** (`8/145`); buna karşın en zayıf **%20 (`0.8`)** ve **%25 (`0.75`)** indirimler toplam **`%67,59`** (`%41,38 + %26,21`) ağırlıkla baskındır.
- **Sezon 6 (`sum=118`):** %70 indirim **`%5,08`**'e (`6/118`) düşürülmüş, zayıf %20+%25 indirimler **`%68,65`**'e (`%47,46 + %21,19`) çıkarılmıştır.

### C3. Canlı NetEase Big Data Kişiselleştirilmiş Mağaza Motoru ve Seviyeye Göre Artan Pop-Up Baskısı
`helper\MallBigDataHelper.pyc`, `helper\ShoppingMallLog.pyc`, `entities\clientavatar_members\impSysStore.pyc` ve `game_common\data\mall_scene_recommend_params.pyc` bytecode analizi:
- **Üretim API Uç Noktaları:**
  - Global: `POST https://h73na-udataresys-extranet.nie.easebar.com/recommender/play` (`app=h73na`, sabit token: `[REDACTED_BIGDATA_TOKEN_GLOBAL]`)
  - Çin: `POST https://h73-udataresys-extranet.nie.netease.com/recommender/play` (`app=h73`, sabit token: `[REDACTED_BIGDATA_TOKEN_CN]`)
- **4 Aktif Yapay Zekâ Öneri Modeli:** `MallHotBannerRecommond` (sıcak banner sırası), `MallCommodity` (ürün önerisi), `MallNewItem` (yeni ürün yerleşimi), `MallBuildRecemmond` (inşaat/mobilya paketi önerisi).
- **Seviye Bazlı Günlük Satın Alma Pop-Up Eskalasyonu (`mall_scene_recommend_params.pyc` + `impSysStore.check_can_show_time`):**
  ```python
  # entities\clientavatar_members\impSysStore.pyc -> check_can_show_time [Ayrıştırılmış Bytecode]
  # mall_scene_recommend_params['recommend_frequency_level']['dict'] = {5: 3, 20: 10, 40: 1000, 50: 1000}
  max_show_time = 0
  for key, value in max_show_time_dict.items():
      if self.level >= key:
          max_show_time = value
  if cur_show_time < max_show_time:
      UIUtils.set_avatar_ui_setting('PanelBubbleMallRecommend', setting_key, cur_show_time + 1)
      return True
  return False
  ```
  - Seviye 5–19: Günde **3** hedefli satın alma pop-up'ı (`notify_pay_recommend`)
  - Seviye 20–39: Günde **10** pop-up
  - **Seviye 40+:** Günde **1.000** pop-up (pratikte sınırsız dürtme!)

---

## 5. VEKTÖR D: OYUN İÇİ DROP KISITLAMALARI, DEVIATION ORANLARI VE EOMM / BOT MANİPÜLASYONU

### D1. Gizli Üstel Drop Kırpma (`prob → 1e-06`) ve 794 Sessiz Döngü Limiti
`game_common\drop\DropHelper.pyc` içindeki `cal_avatar_limit_drop_prob(drop_record, drop_conf)` fonksiyonunun ayrıştırılmış Python 3.11 bytecode mantığı:

```python
# game_common\drop\DropHelper.pyc -> cal_avatar_limit_drop_prob [line 451] (Birebir Bytecode Çevirisi)
def cal_avatar_limit_drop_prob(drop_record, drop_conf):
    prob = 1.0 * drop_conf['prob'] / drop_conf['prob_base']
    this_time = drop_record.tot_num + 1
    is_last_win = (drop_record.last_succ > 0) and (drop_record.last_succ == drop_record.tot_num)
    if is_last_win and (drop_record.last_succ2 + 1 != drop_record.last_succ) and drop_conf['double_rate']:
        prob = 1.0 * drop_conf['double_rate'] / drop_conf['prob_base']
    else:
        # GİZLİ ÜSTEL AZALTMA (EXPONENTIAL DECAY / SOFT-CAP)
        if this_time <= drop_record.half_till:
            if 'max_half_times' in drop_conf and drop_record.half_times >= drop_conf['max_half_times']:
                prob = 1e-06                                           # %0.0001 (MİLYONDA BİR!)
            else:
                prob *= (1 - drop_conf['half_rate']) ** drop_record.half_times
        # Ardışık başarısızlık (continuous_fail_num) sonrası gizli 'bless' kurtarma eğrisi
        if drop_conf['bless_times'] != 0 and continuous_fail_num >= drop_conf['bless_times']:
            if drop_conf.get('max_bless_times', 0) > 0 and (continuous_fail_num - bless_times) >= drop_conf['max_bless_times']:
                prob = 1.0
            else:
                prob *= (1 + drop_conf['bless_rate']) ** (continuous_fail_num - bless_times + 1)
    return min(1.0 * drop_conf['max_rate'] / drop_conf['prob_base'], prob)
```

`game_common\data\gift_player_drop_rule_data.pyc` (**1.102 kural**) üzerindeki gerçek etkiler:
- **246 kuralda üstel olasılık kırpması (`half_rate > 0`):**
  - **Silah Düşmeleri (`rule=110001`, ACS12/SN700 vb.):** Günlük 5 düşme sonrası her düşmede **`%30` kırpma** (`half_rate=0.3`), günlük sert tavan = **`6`**.
  - **Zırh Düşmeleri (`rule=110011`, Agent Set vb.):** 5 düşme sonrası her düşmede **`%50` yarılanma** (`half_rate=0.5`), günlük tavan = **`10`**.
  - **Mobilya Formülleri (`rule=110021`):** 5 düşme sonrası **`%20` kırpma**, günlük tavan = **`10`** (`rule=110031` duvar/zemin formülleri günlük tavan = **`15`**).
  - **Chaos Code Deviation'lar (`120108..120111` — Extradimensional Cat `%0,1`, Pyro Dino `%0,5`, Snowsprite `%1,0`, Mr. Wish `%5,0`):** 10 düşme sonrası **`%50` yarılanma** (`half_rate=0.5`, `max_half_times=10..16` → **`%0,0001`**), günlük tavan = **`5`**.
  - **Gravity Tide Kozmetikleri (`150211/150213`):** 4 düşme sonrası **`%50` yarılanma**, tavan = **`15`**.
- **794 kuralda sessiz döngüsel limit (`cycle_num`):** Örn. `The Digby Boy` (`rule=110052`: 30 dakikada en fazla 2 düşme, `%10` taban); `Artisan's Touch` (`110053`: 240 dakikada en fazla 2 düşme); ayrıca `unit_die_drop_data.pyc` içinde **7 hesap geneli günlük/haftalık limit** (`account_limit_num = 1..50`) ve `unit_die_drop_group_data[104]` içinde haftalık 15 hesap limiti.

### D2. Nadir / Yüksek Seviye Deviation Yakalama Oranları (`abnormal_capture_rate_data.pyc`)
Seviye/kademe farkına (`delta = -4 .. +2`) göre yakalama başarısızlığı ve kaçış matematiği:

| Kademe Farkı (`delta`) | İlk Olasılık (`init_rate`) | 1–4. Deneme Oranları (`settlement_rate1..4`) | Maks. Deneme | Garanti (`must_succeed_num`) | **4 Denemede Kaçış İhtimali** |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`-4`** | **`0.2%`** | `0.5% → 1.0% → 3.0% → 6.0%` | 4 | `99` *(pratikte YOK)* | **`89,82%`** |
| **`-3`** | **`0.5%`** | `1.0% → 3.0% → 6.0% → 10.0%` | 4 | `99` *(pratikte YOK)* | **`81,22%`** |
| **`-2`** | **`1.0%`** | `5.0% → 8.0% → 10.0% → 15.0%` | 4 | `99` *(pratikte YOK)* | **`66,86%`** |
| `0` | `20.0%` | `40.0% → 60.0% → 80.0% → 90.0%` | 4 | `99` | `0,48%` |
| `+2` | `70.0%` | `80.0% → 100.0%` | 2 | `2` | `0,00%` |

- Ayrıca `ModDataHelper.get_mod_v2_shiny_probability()` varsayılan shiny mod olasılığını `0.3` (`mod2_flash_pity_range` ile) okur; `gift_player_drop_rule_data` içindeki nadir Deviation düşmeleri (`110075..110079`, `110242`, `119127..119229`) **`%0,01` (10.000'de 1)** taban olasılıktan başlayıp `bless` eğrisiyle yükselir.

### D3. EOMM Seri Mağlubiyet Koruması, Gizli Bot Lobileri ve Sahte AI "Robot Üsleri"
1. **EOMM ve Gizli Bot Eşleştirme (`game_common\data\matching_room_parameters_data.pyc`):**
   - **Mod `610001040` (`match_type=3`):** `rounds_consecutive_lose_triggered_protection = 1` (**tek bir yenilgiden sonra** koruma tetiklenir!), `score_default = 800`.
   - **Deviation Arena (`1311001..1311005`, `match_type=2`):** `rounds_consecutive_lose_triggered_protection = 2` (2 ardışık yenilgide koruma), `time_trigger_for_robot_matching = 180` (**180 sn sonra sessiz bot rakip**), `time_trigger_for_matching_interval_expansion = 3` sn, `score_default = 1200`.
   - **Sıralamalı / Sezonluk Mod (`1315002`, `match_type=4`):** `rounds_consecutive_lose_triggered_protection = 4` (4 ardışık yenilgide koruma), `time_trigger_for_robot_matching = 120` (**120 sn sonra sessiz bot rakip**), `score_default = 800`.
   - Arayüz yalnızca *"Searching for suitable opponents..."* (`后台匹配中，正在为你寻找合适的对手···`) yazar; bot ataması veya seri-yenilgi koruması oyuncuya bildirilmez.
2. **3.114 Sahte Oyuncu Profili ve Ad Çakışma Engeli (`dummy_player_info_data.pyc`, `pvp_robot_name_lib.pyc`, `game_common\utility.pyc`):**
   - AB (`eu_pc`) sunucularında **3.114** (1.590 erkek + 1.524 kadın: `Tenboy`, `CapMicious`, `Frerash`, `Zayorright`, `PXXester`, `SirAllPR`), Çin (`cn_pc`) sunucularında **3.105** gerçekçi sahte oyuncu profili tanımlıdır.
   - `game_common\utility.pyc` içindeki **`check_uds_robot_name(char_name)`** fonksiyonu, gerçek oyuncuların bu 3.114 ismi seçmesini engeller:
     ```python
     # game_common\utility.pyc -> check_uds_robot_name [line 807] (Ayrıştırılmış Bytecode)
     def check_uds_robot_name(char_name):
         for name_list in DataMgr.common_data('pvp_robot_name_lib').values():
             if char_name in name_list['name_list']:
                 return False   # Gerçek oyuncu bu ismi ALAMAZ -> bot kimliği korunur
         return True
     ```
3. **RaidZone (`rust`) Sunucularında Sahte AI "Robot Üsleri" (`robot_territory_*` + `SeasonHelper.get_rust_server_robot_territory_conf_id`):**
   - `robot_territory_type_data.pyc` içinde **52 hazır oyuncu üssü şablonu** (4 kademe: `11001`, `21001`, `31001`, `41001`) bulunur.
   - `robot_territory_refresh_data.pyc` tablosu, sunucu yaşına (`1–12s`, `12–24s`, `24–48s`, `48–72s`, `72–120s`, `120–999s`) ve oyuncu sayısına (`0–20`, `20–50`, `50–120`, `120–200`, `200–999`) göre haritada **7 ila 17 sahte AI üssünü** her **120 saniyede bir** (`robot_territory_const_data.pyc`: `refresh_interval=120`) aktif tutar.

---

## 6. VEKTÖR E: ARKA PLAN TELEMETRİ, DONANIM PARMAK İZİ VE VERİ TOPLAMA DENETİMİ

4.564 istemci betiği statik olarak tarandığında **95 harici alan adı**, **74 zengin telemetri/SDK toplayıcısı** ve **267 DRPF raporlama fonksiyonu** tespit edilmiştir:

### E1. Toplanan Sistem, Donanım ve Kimlik Verileri (Statik Bytecode Envanteri)

| Kategori | İstemci Modülü / Fonksiyon | Toplanan Somut Alanlar & API'ler | Hedef Uç Nokta |
| :--- | :--- | :--- | :--- |
| **Giriş Öncesi & Oyun İçi Donanım Parmak İzi** | `patch\patch_utils\patch_drpf.pyc`, `pre_patch_drpf.pyc`, `unisdk_helper\gamereleated_members\impDrpf.pyc` (`flash_base_drpf_common_info`, `_get_pc_c_block_info`) | `mac_addr`, `udid`, `first_device_id`, `unisdk_deviceid`, `transid`, `imei`, `oaid`, **`caid`** (Çin Reklam Kimliği — IDFA alternatifi kalıcı parmak izi), `device_model`, `adapter_id` (GPU PCI ID), `driver_version`, `cpu_model`, `gpu_model`, `manufacturer`, `is_laptop`, `os_name`, `os_ver`, `device_width/height`, `shader_cache_version`, `is_emulator`, `is_root`, `wired_network`, **`kernel32.GetDiskFreeSpaceExW("C:\\")`** ile C: diski boyut/boş alan bilgisi | `https://drpf-{id}.proxima.nie.easebar.com` / `.netease.com` |
| **Stüdyo / Farm Cihaz Kara Listesi** | `impDrpf._check_studio_device_blacklist` + `client_const.STUDIO_DEVICE_RULES` | CPU/GPU/marka/model/çözünürlük anahtar kelimelerini çapraz eşleştirerek **`is_suspected_studio_device`** bayrağıyla raporlar | DRPF |
| **Ağ, Konum ve Hesap İlişkilendirme** | `impDrpf.flash_player_drpf_common_info`, `impDrpf._drpf_common`, `impNet.pyc` | Genel IPv4 (`ip`), genel IPv6 (`ipv6`), `tzname`, `country_code`, `prepatch_region_info`, ISP (`SDC_LOG_APP_ISP`), `STEAM_ID`, `hostid`, `player_uid`, `username`, `create_time`, **`vip` (`get_vip`)**, `grade`, `socket.gethostname()` | `https://who.nie.easebar.com/`, `probe.easebar.com`, DRPF |
| **Windows Kayıt Defteri (Registry) Erişimi** | `unisdk_helper\CommonSDKManager.pyc` | `winreg.OpenKey(HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run", 0, KEY_ALL_ACCESS)` ile tüm başlangıç anahtarlarını numaralandırır (`EnumValue`) ve eski AppsFlyer kalıcı takip anahtarlarını (`AF_counter_*`, `AF_uuid_*`) siler (yerel `Documents\` klasöründe `AF_COUNTER_FILE_TEMP`, `DEVICE_ID_FILE_TEMP`, `TICKTOK_ACTIVE_FLAG` dosyaları bırakır) | Yerel Registry & AppsFlyer |
| **11 Adımlı Mağaza Davranışsal İzleme (Funnel)** | `helper\ShoppingMallLog.pyc`, `helper\MallBigDataHelper.pyc`, `helper\CharmUdsDataHelper.pyc` | Mağazada sekme tıklama, sayfa kaydırma, ürün tıklama, satın alma onayı açma, onay penceresinde seçenek değiştirme ve tamamlama adımlarının tamamı (`add_click_tab_log`, `shop_goods_shelf_log`, `add_click_goods_item_log`, `add_open_buy_confirm_log`, `add_confirm_check_buy_log`, `success_buy_confirm_log`) `ItemRec` / `mall_buy_recommend_info` olarak aktarılır | `h73na-udataresys-extranet.nie.easebar.com/recommender/play`, DRPF |
| **Çoklu Reklam Atıf & Performans / Anti-Cheat SDK** | `AppsflyerReporter.pyc`, `TwitchReporter.pyc`, `TiktokHelper.pyc`, `impPerformanceCollector.pyc`, `impJankTrace.pyc`, `impFaceDetect.pyc` | 5 reklam ağı (`AD_CHANNEL_APPSFLYER`, `FACEBOOK`, `FIREBASE`, `GAMESIGHT`, `GOOGLE`), pil durumu, kare süresi, anti-cheat telemetrisi, ekran görüntüsü/fotoğraf yükleyicileri (`fp.ps.easebar.com`), `NtUniSdkFaceDetect.dll` | `acsdk.gameyw.easebar.com`, `applog.matrix.easebar.com`, `sigma-performance-h73na.proxima.nie.easebar.com`, `sigma-janktrace-h73na.proxima.nie.easebar.com` |

---

## 7. VEKTÖR F: RESMİ OYUN İÇİ BEYAN vs GERÇEK MATEMATİK KARŞILAŞTIRMA TABLOSU

| # | Sistem | Oyun İçi Resmi Beyan (Birebir EN) | Kod / Tablo Gerçeği | Somut Sapma / Fark |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Lightforge Pools 16/17/29/31** | *"1) Lightforge Gem: 7.00%"* (`APWD 900017/29/31`) | `330001..330003`: 1. çekim `10/9.638 = 0.1038%` | **67,4× daha düşük** (1. çekim) |
| 2 | **Combo Crate Pool 15 (`Umbral Weaver`)** | *"Roentgen Reveal - KAM (1.41%)"* (`APWD 920014`) | `1600114`: 1–3. çekim `5/1.780 = 0.281%` | **5,02× daha düşük** (1–3. çekim) |
| 3 | **Combo Crate Pool 19 (`Stellar Rush`)** | *"Midnight Drift Set (1.86%)"* (`APWD 920019`) | `1600116`: 1–10. çekim `25/1.795 = 1.393%` | **1,34× daha düşük** (1–10. çekim) |
| 4 | **Starfire Wheel (`100301`)** | *"Four grades: S, A, B, and C"* (8 eşit görsel dilim; oran **yok**) | `reward_weights = [1, 14, 30, 55]` (S = `%1`, C = `%55`) | Görsel `%25` algısından **25× düşük** |
| 5 | **Backflow Upgraded Wheel (`100102`)** | S-kademe `Lucky Crit` / `Upgrade` çarkta yer alır | `reward_weights = [0, 15, 36, 49]` (`tier=1` = **`0`**) | **%0,000** (imkânsız ölü dilim) |
| 6 | **Paid Lucky Bags (`37570071/092/160`)** | *"Randomly receive: Ingot ×10, Crystgin ×6,666..."* (oran **yok**) | `6.666 Crystgin = 0.0003%` (1/333.333); nakit EV = `10.07` | **100 Crystgin → 10,07 EV (%90 kayıp)** |
| 7 | **Surprise Lucky Gift Box (`37570343`)** | Önce 3 kostüm setini listeler (oran **yok**, pity **yok**) | Her set `%0,20`, harcama şartlı kuponlar **`%88,0`** | **440×** daha olası kupon vs tekil kostüm |
| 8 | **Red Envelope Rebate** | *"Up to 75% rebate"* | `%15` (`%53`), `%30` (`%45`), `%75` (**`%2`**); EV = `%22,95` | **3,27× düşük** ortalama getiri |
| 9 | **Magic Shop / Wish Bazaar** | *"Random limited-time discounts"* | `%70` indirim `%5,08–%5,52`; `%20–%25` indirim **`%67,6–%68,6`** | **12–13×** zayıf indirim ağırlığı |
| 10 | **Mağaza İndirimleri (`store_data`)** | Üstü çizili yüksek "eski fiyat" etiketi | **635 / 720 (%88,2)** hiç tam fiyattan satılmamış veya >365 gün | **%88,2 sahte/kalıcı referans fiyat** |
| 11 | **Battle Pass "Flash Sale"** | *"Luxurious Edition Flash Sale — 10% off"* | **6 / 6 sezon** boyunca **372–450,4 gün** aktif | Sezon süresinin **6–7×** uzunluğu |
| 12 | **Bölge Eşitliği (CN vs Global)** | Bölgesel oran/çekiliş farkı beyanı **yok** | `draw_count` CN `10` vs Global `5`; EUR fiyatlar `+%15–%39,8` | **2× çekiliş & +%40'a varan AB primi** |
| 13 | **Açık Dünya / Zindan Drop'ları** | Üstel düşme azaltması beyanı **yok** | **246 kural** `prob *= (1-half_rate)^n → 0.0001%` | **1.000–100.000×** sessiz düşüş |
| 14 | **PvP / Arena Eşleştirme** | *"Searching for suitable opponents..."* | 1/2/4 yenilgide koruma, 120–180 sn'de bot, 3.114 sahte profil | **Açıklanmayan EOMM & gizli botlar** |

---

## 8. TÜKETİCİ HAKLARI, HUKUKİ VE TEKNİK ETKİ ANALİZİ

> [!CAUTION]
> **Hukuki Tavsiye Değildir:** Aşağıdaki analiz, statik istemci verilerine dayanarak **potansiyel tüketici şeffaflığı endişeleri ve düzenleyici risk alanlarını** belirler. Bu bir **hukuki ihlal kararı değildir**. Herhangi bir resmi değerlendirme, bu çevrimdışı arşivin kapsamı dışında kalan canlı kanıtlar (sunucu davranışı, geçmiş fiyat kayıtları, ağ trafiği) ve bağımsız yeterli hukuki danışmanlık gerektirir. Geçmiş fiyatlandırma kısıtı için bkz. [unverified_claims.md](../phase3/unverified_claims.md) (TEST 3).

1. **Potansiyel Sahte Referans Fiyat / Üstü Çizili İndirim Endişeleri (AB Omnibus Direktifi 2019/2161, FTC 16 CFR Part 233, 6502 Sayılı TKHK m. 61 & Ticari Reklam Yönetmeliği m. 14):**
   - AB Omnibus Direktifi (Madde 6a) ve Türkiye Ticari Reklam ve Haksız Ticari Uygulamalar Yönetmeliği uyarınca, indirimli olarak sunulan bir ürünün üstü çizili "eski fiyatı" **son 30 gün içinde fiilen uygulanan en düşük fiyat** olmalıdır.
   - `store_data.pyc` içindeki **372 ürünün tüm satış penceresi boyunca %100 indirimli olması**, `store_single_item_price_data.pyc` içindeki **251 ürünün zaman damgasız kalıcı indirimli olması** ve **6 sezonun tamamında 372–450 günlük "Flash Sale"** etiketi kullanması, **"yanıltıcı fiyat karşılaştırması / sahte aciliyet (false urgency)"** hükümleri kapsamında **potansiyel endişeler doğurur**. Geçen 30 günde daha düşük bir fiyat fiilen sunulup sunulmadığını kesin olarak belirlemek için canlı geçmiş fiyat kayıtları gerekir (bkz. [unverified_claims.md](../phase3/unverified_claims.md) TEST 3).
2. **Eksik ve Potansiyel Olarak Yanıltıcı Şans Oyunu / Lootbox Beyanları (AB UCPD Ek I, FTC Section 5, PEGI/ESRB/Çin Kültür Bakanlığı Olasılık Bildirimi Kuralları):**
   - Lightforge Havuz `16/17/29/31`'de beyan edilen `%7,00`'nin ilk çekimde **`%0,1038` (67,4× düşük)** olması, Combo Crate Havuz 15'te `%1,41` beyan edilen ödülün **`%0,281` (5,02× düşük)** olması, yükseltilmiş çarkta (`100102`) **`%0,000` ağırlıklı ölü yem dilimlerin** tutulması ve 100 Crystgin'lik şans çantalarında (`37570071`, `37570343`) **`%0,0003`** oranların hiç açıklanmaması, tüketici satın alma kararlarını saptırabilecek **asimetrik bilgi ve gizli ağırlık manipülasyonu sorularını** gündeme getirir.
3. **Veri Minimizasyonu, Profilleme ve Kişisel Veri Hukuku (GDPR Madde 5, 6, 22 & 6698 Sayılı KVKK m. 4, 5, 10):**
   - Giriş öncesinde dahi (`patch_drpf.pyc`) `MAC`, `UDID`, `CAID`, `OAID`, GPU PCI ID, `C:\` disk alanı (`GetDiskFreeSpaceExW`), genel IPv4/IPv6 ve `STEAM_ID` + `VIP` harcama seviyesinin toplanması, `HKCU\...\CurrentVersion\Run` kayıt defterinin `KEY_ALL_ACCESS` ile taranması ve 11 adımlı mağaza tıklama hunisinin NetEase'in canlı ML tavsiye motoruna (`udataresys`) + 5 harici reklam ağına aktarılması, açık rıza ve veri minimizasyonu ilkeleri açısından **potansiyel uyum riski** taşır.

---

## 9. BAĞIMSIZ DOĞRULAMA TALİMATI

Bu rapordaki tüm sayısal bulgular ve bytecode tespitleri, herhangi bir yerel Once Human Steam kurulumu üzerinde tek komutla doğrulanabilir:

```powershell
python "<ARCHIVE_ROOT>\once_human_audit_part2\verify_all_findings_part2.py"
```

- Ham makine-okunabilir kanıt dökümü: [audit_evidence_part2.json](../../../data/json/phase2_evidence.json)
- Bağımsız doğrulama script'i: [verify_all_findings_part2.py](../../../verify/verify_all.py)
- Denetim ilerleme günlüğü: `audit_progress.log`
