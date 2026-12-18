# Çalışma 3: Deviation Trait Çoklu Seçim Olasılıkları, Tekrar Engeli, Shiny Havuzları ve Sunucu Sınırları

**Tarih:** 2026-12-08 16:13:21  
**Kapsam:** `game_common/helper/DeviationHelper.pyc` (L1806–L5750), `game_common/deviation/fusion/FusionResult.pyc`, `dcs_extend/const/collect_const.pyc::weighted_choice_list`, `deviation_quality_drop_data.pyc`, `deviation_quality_data.pyc` (`873` anahtar, `167` `mutex_groups`), `deviation_quality_with_skin_data.pyc`, `deviation_skin_config_data.pyc` (`238` canlı kayıt), `deviation_base_data.pyc` (`174` kayıt), `deviation_drop_config_data.pyc` (`136` kayıt).  
**Kanıt Düzeyi:** İki üretim mimarisi, `mutex_groups`, Shiny öncelik kuralı, ücretli kozmetik ayrımı ve L5004 bisect hatası için **`E1_PROVEN_STATIC`**; WOR karşı-olgusal ve L5004 senaryo modelleri için **`E2_MODEL_CONDITIONED`**; sunucu-özel `DataMgr.server_data(...)` içerikleri için **`E3_HYPOTHESIS_SERVER`**.

---

## 1. İki Üretim Mimarisi ve Tekrar/Grup Engeli (`E1_PROVEN_STATIC`)

`game_common/helper/DeviationHelper.pyc` disassembly'si, Once Human'da **iki ayrı trait üretim motoru** bulunduğunu ve her ikisinde de tekrar/çakışma kontrolünün tam olarak nasıl işlediğini ortaya koymuştur:

### 1.1. Mimari A — Slot Bazlı Üretici (`random_deviation_skills_by_rule` L1868 → `random_deviation_skill_list_for_slot` L2133)
- `deviation_base_data.pyc` içindeki **`173 / 173` (`%100`)** Deviation için `quality_dict == {1: 0, 2: 1, 3: 2}` tanımlıdır (Kalite 1 → 0 trait, Kalite 2 → 1 trait, Kalite 3 → 2 trait).
- **Slot 1 (`skill_count >= 1`):** `COMMON` havuzundan (**Pool 4**, `30` pozitif trait, `sum_w = 360`) `collect_const.weighted_choice_list(..., limit=1)` ile **`k = 1`** trait çeker. `with_skin_lib=True` ise `deviation_quality_with_skin_data[4]`'teki ilgili Deviation'ın pozitif ağırlıklı Shiny trait'leri bu listeye eklenir.
- **Slot 2 (`skill_count >= 2`):** Deviation'ın kendi tip havuzundan (**Pool 1 MATERIAL / Pool 2 WORKER / Pool 3 FIGHT**) **`k = 1`** trait çeker (`with_skin_lib=True` ise o tipteki Shiny trait'leri eklenir).
- **`skill_count >= 3` dalı (L2173):** Bytecode'da boş `NOP` (`pass`) olarak bırakılmıştır!
- **Çoklu Shiny Çözümleme (`filter_multi_skin_skills_and_replace`, L2061):** Hem Slot 1 hem Slot 2 Shiny trait verirse, **COMMON olmayan (Tip 1/2/3) Shiny trait DAİMA kazanır**; kaybeden COMMON Shiny trait atılır ve `choice_deviation_skills_by_type` ile normal (non-Shiny) bir trait'le değiştirilir.

### 1.2. Mimari B — `ctl_id` Havuz & Mutex-Grup Üreticisi (`random_deviation_skill_lst_by_pool_and_rule` L1890 → `random_deviation_skill_lst_by_ctl_id` L2272 → `random_deviation_skill_by_group_except` L5209)
- Sunucu-özel `DataMgr.server_data('deviation_skill_ctl_data')[ctl_id]` üzerinden `pool_lst`, `pool_season_lst`, `pool_weight_lst` (`1..100` yüzde tetikleme) taranır.
- Her slotta **`except_group_lst`** taşınır; seçilen her trait'in `group` kimliği (`deviation_quality_data[skill_id]['group']`) `except_group_lst`'ye eklenir.
- Her slotta `random_deviation_skill_by_group_except` (L5209), sunucu-özel `deviation_skill_pool_upgrade_data` içindeki **3 ayrı alt-havuzun** kalan (dışlanmamış) ağırlıklarını toplar: (1) Shiny/Skin alt-havuzu, (2) Tip-özel alt-havuz, (3) Ortak (normal) alt-havuz; ardından orantılı rastgele seçim yapar.
- **Son Onarım (`repair_deviation_skill`, L2239):** Çıktı listesinde **en fazla 1 Shiny/skin trait** ve **sıfır tekrarlayan `skill_id`** olmasını zorunlu kılar (ikinci Shiny veya kopya varsa hata loglayıp listeden düşürür).
- **Önceden Atanmış Shiny Skin Değişimi (`replace_deviation_skill_for_skin_config`, L2316):** Deviation doğrudan bir Shiny `skin_id` ile düştüğünde, `deviation_skin_config_data[skin_id]['skill_id']` alınır ve mevcut trait'lerden **aynı `type` sınıfındaki rastgele biri** bununla değiştirilir.

---

## 2. `34–69:1` Ağırlık Farklarının Gerçek Olasılıklara Dönüşümü (`E1_PROVEN_STATIC` + `E2_MODEL_CONDITIONED`)

### 2.1. Havuz Ağırlıkları, Kalite Kademeleri ve Tek Mutex Grubu Kilidi
| Havuz | Pozitif / Sıfır | Toplam Ağırlık | Maks:Min Oran | Pozitif `mutex_groups` | `q=1` (Olumsuz/Temel) | `q=2` (Orta) | `q=3` (Altın/Nadir) |
|---|---:|---:|---:|---|---:|---:|---:|
| Pool 1 (MATERIAL (Territory/Crafting)) | `28` (`0` sıfır) | `291` | `42:1` (`42:1`) | `{'1': 28}` | 4 (`%57.73`) | 9 (`%37.11`) | 15 (`%5.15`) |
| Pool 2 (WORKER (Territory/Production)) | `25` (`0` sıfır) | `261` | `38:1` (`38:1`) | `{'2': 25}` | 4 (`%58.24`) | 4 (`%35.25`) | 17 (`%6.51`) |
| Pool 3 (FIGHT (Combat)) | `19` (`0` sıfır) | `227` | `69:1` (`69:1`) | `{'3': 19}` | 2 (`%60.79`) | 12 (`%37.00`) | 5 (`%2.20`) |
| Pool 4 (COMMON (Universal Slot 1)) | `30` (`11` sıfır) | `360` | `34:1` (`34:1`) | `{'4': 30}` | 4 (`%37.78`) | 6 (`%56.67`) | 20 (`%5.56`) |
| Pool 11 (POOL_11 (Item/Special/Furniture?)) | `177` (`0` sıfır) | `1725` | `10:1` (`10:1`) | `{'11': 172, '11000': 5}` | 0 | 0 | 177 (`%100.00`) |

**Kritik Mekanik Sonuç:**
- Pool 1 (`Clumsy` w=42 vs `One more Bottle` w=1), Pool 2 (`Baffling Behavior` w=38 vs `Wildwood Spirit` w=1), Pool 3 (`Sedantary` w=69 vs `Crack Shot` w=1) ve Pool 4 (`Growing Pains 1` w=34 vs `Covert Energy 1` w=1) içindeki **TÜM pozitif trait'ler havuz başına TEK BİR `mutex_group` (`1, 2, 3, 4`) paylaşır!**
- **Bu iki bağımsız nedenle `34–69:1` oranları canlı düşüşlerde çoklu çekimle sıkışmaz:**
  1. Mimari A'da Slot 1 ve Slot 2 zaten **ayrık havuzlardan `k = 1`** çeker → oranlar **`%100` değişmeden (`1:1`)** nihai olasılık oranına yansır (`q=1` olumsuz/temel trait'ler Pool 1–3'te **`%57,73 – %60,79`**, `q=3` altın trait'ler toplamda yalnızca **`%2,20 – %6,51`**!).
  2. Mimari B'de `except_group_lst` ilk seçimden sonra o grubu tamamen kilitlediği için, 3–4 trait'li bir Deviation bile Pool 1, 2, 3 veya 4'ün herhangi birinden **en fazla 1 trait** alabilir; ek trait'ler ancak farklı `group` kimliğine sahip havuzlardan (`group=6` Shiny, Pool 11 `11/11000`, vb.) gelebilir.

### 2.2. Karşı-Olgusal: Grup Kilidi Olmadan Yerine Koymadan `k = 1..4` Çekim (`Exact DP` + `MC N = 200.000`, `%95 GA`)
Eğer bir havuz içinde grup-mutex olmadan `collect_const.weighted_choice_list(..., pop=True)` ile `k = 1, 2, 3, 4` kez çekim yapılsaydı gerçekleşecek kesin analitik Wallenius/DP oranları ve 200.000 denemelik Monte Carlo doğrulaması:

| Havuz | `k = 1` (Canlı Gerçek Oran) | `k = 2` (DP) | `k = 3` (DP) | `k = 4` (DP — Maks / Min %) | `k = 4` Monte Carlo (`%95 GA`) |
|---|---:|---:|---:|---:|---:|
| Pool 1 | `42.00:1` (`%14.43` / `%0.34`) | `38.71:1` | `35.40:1` | `32.08:1` (`%52.45` / `%1.64`) | `33.20:1` `[31.94, 34.52]` |
| Pool 2 | `38.00:1` (`%14.56` / `%0.38`) | `35.03:1` | `31.97:1` | `28.82:1` (`%54.59` / `%1.89`) | `29.65:1` `[28.60, 30.74]` |
| Pool 3 | `69.00:1` (`%30.40` / `%0.44`) | `55.88:1` | `42.31:1` | `31.78:1` (`%85.70` / `%2.70`) | `31.72:1` `[30.84, 32.62]` |
| Pool 4 | `34.00:1` (`%9.44` / `%0.28`) | `32.35:1` | `30.65:1` | `28.88:1` (`%37.41` / `%1.30`) | `29.26:1` `[27.99, 30.58]` |
| Pool 11 | `10.00:1` (`%0.58` / `%0.06`) | `9.97:1` | `9.95:1` | `9.92:1` (`%2.32` / `%0.23`) | `10.11:1` `[8.97, 11.38]` |

*(Not: Pool 3'te `k = 4` karşı-olgusal çekimde bile `69:1` oranı yalnızca `31,78:1`'e iner; Pool 11'de ise `10,00:1` → `9,92:1` neredeyse hiç değişmez.)*

---

## 3. Özel Shiny Havuzları, Ücretli Kozmetik Ayrımı ve `400105`/`400115` İzi (`E1_PROVEN_STATIC`)

1. **`deviation_quality_with_skin_data.pyc` (`206` Shiny Trait Eşlemesi):**
   - `type = 1` (MATERIAL): `3` Shiny trait — **`0` pozitif ağırlık** (tamamı `w=0`, `group=6`).
   - `type = 2` (WORKER): `17` Shiny trait — **`7` pozitif ağırlık** (`w ≤ 130`), `10` sıfır ağırlık.
   - `type = 3` (FIGHT): `23` Shiny trait — **`21` pozitif ağırlık** (`w = 1` *Lunar Oracle* varyantları ile `w = 115` *Glistening Blue* arasında **115× fark!**), `2` sıfır ağırlık.
   - `type = 4` (COMMON): `163` Shiny trait — yalnızca **`2` pozitif ağırlık** (`w = 350`, *Growshroom* ve *Extradimensional Cat*), `161` sıfır ağırlık (`group = 6`).
2. **Mimari A (`with_skin_lib=True`, Kalite 3) Temsili Shiny Olasılıkları (Analitik vs MC `N = 200.000`, `%95 GA`):**

| Deviation | Tip | Slot 1 (COMMON) Shiny `w` | Slot 2 (Tip) Shiny `w` | Analitik Herhangi Shiny % | MC Herhangi Shiny % (`%95 GA`) | Çift-Shiny Ezme % (`filter_multi_skin`) |
|---|---|---:|---:|---:|---:|---:|
| Fetch-A-Lot Bunny (`99000014`) | Tip `2` | `0` | `260` | `%49.9040` | `%49.8650` `[%49.6459, %50.0841]` | `%0.00` (MC `%0.00`) |
| Festering Gel (`99000008`) | Tip `3` | `0` | `231` | `%50.4367` | `%50.6395` `[%50.4204, %50.8586]` | `%0.00` (MC `%0.00`) |
| Polar Jelly (`99000003`) | Tip `3` | `0` | `1` | `%0.4386` | `%0.4575` `[%0.4289, %0.4880]` | `%0.00` (MC `%0.00`) |
| Growshroom (`99000037`) | Tip `2` | `350` | `100` | `%63.3413` | `%63.1500` `[%62.9383, %63.3612]` | `%13.66` (MC `%13.69`) |
| Extradimensional Cat (`99000051`) | Tip `2` | `350` | `150` | `%67.8010` | `%67.9455` `[%67.7406, %68.1497]` | `%17.99` (MC `%18.03`) |

3. **Ücretli Kozmetik Skinler vs Oynanış Shiny Skinleri (`deviation_skin_config_data.pyc`, `238` canlı kayıt — `114083c7`):**
   - **`52 / 52` (`%100`)** ücretli mağaza skini (`store_skin = True`) **`skill_id = 0`** değerine sahiptir (**sıfır oyun-içi güç/P2W — tamamen kozmetik**).
   - **`175`** Shiny skinin tamamında `skill_id > 0` ve `store_skin = False` tanımlıdır (`store_skin & skill_id` kesişimi = **`0`**).
4. **Pool-4 `weight = 0` Olan 11 Trait'in Tam İzlemesi:**

| `skill_id` | Trait Adı | `group` | `deviation_skin_config_data` Bağlantısı | Durum |
|---:|---|---:|---|---|
| `400071` | Zeno-Purifier - Dusken of Evernight | `6` | `[990003802]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400092` | Zeno-Purifier - Tiger Slash | `6` | `[990003803]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400098` | Zeno-Purifier - Unending Blade | `6` | `[990003804]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400099` | Mr. Wish - Park Core | `6` | `[990003401]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400100` | Pyro Dino - Burning Justice | `6` | `[990003002]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400101` | Mini Wonder - World Devourer | `6` | `[990005003]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400103` | Snowsprite - Flawless Eternal Dreamer | `6` | `[990005802]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400105` | By-the-Wind - Dream Fairy | `6` | `[]` | UNREFERENCED_IN_CLIENT_TABLES (server-only or unreleased) |
| `400106` | Hydronaut Fish - Evergreen | `6` | `[990004401]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400112` | Gazocchio - Blossoms | `6` | `[990004304]` | LINKED_IN_DEVIATION_SKIN_CONFIG_DATA |
| `400115` | Rebecca - Predecessor | `6` | `[]` | UNREFERENCED_IN_CLIENT_TABLES (server-only or unreleased) |

**Sonuç:** Önceki fazda yeri bulunamayan `400105` (*By-the-Wind - Dream Fairy*) ve `400115` (*Rebecca - Predecessor*), tüm `279` Deviation veri tablosunda taranmış ve **yalnızca `deviation_quality_data.pyc` ile `deviation_quality_drop_data.pyc` (`weight=0`) içinde yer aldıkları**, istemcide hiçbir skin veya drop tablosuna bağlı olmadıkları kanıtlanmıştır (yayınlanmamış veya yalnızca sunucu `drop_rule.param6` / `deviation_skill_pool_upgrade_data` ile dağıtılabilir — `E3_HYPOTHESIS_SERVER`).

---

## 4. Yeni Statik Kod Hatası: `_find_one_deviation_skill_by_random_group_conf` (L5004) Prefix-Sum Bisect Bozulması

`DeviationHelper.pyc` satır 5004–5054 incelendiğinde, `except_group_lst` boş değilken **kesin bir algoritma hatası (`E1_PROVEN_STATIC`)** tespit edilmiştir:
1. `all_weight = skill_group_weight_lst[-1] - dec_weight` ile üst sınır daraltılır ve `group_rate = random.randint(1, all_weight)` çekilir.
2. Ancak `bisect.bisect_left(skill_group_weight_lst, group_rate)` çağrısı **dışlanan grupların ağırlığı çıkarılmamış ORİJİNAL kümülatif dizi** üzerinde yapılır!
3. Eğer isabet eden `group_id` dışlanmışsa, döngü ileri tarayarak ilk dışlanmamış gruba atlar (sona kadar hepsi dışlandıysa `0` döndürüp slotu düşürür).

**Matematiksel Sonuç (`E1_PROVEN_STATIC` + `E2_MODEL_CONDITIONED`, `N = 200.000`, `%95 GA`):** Dışlanan grubun ağırlığı bir sonraki gruba taşar (**ağırlık taşması**), kümülatif dizinin sonundaki gruplar `all_weight` üst sınırının ötesinde kaldığı için **`%0,00` ulaşılabilirliğe düşer (kuyruk açlığı / tail starvation)**!

| Senaryo | Hedef Grup | Adil Koşullu % | Hatalı L5004 Analitik % | Hatalı L5004 MC % (`%95 GA`) | Sapma |
|---|---|---:|---:|---:|---:|
| `case_A_head_excluded_3groups_50_40_10` | `G1` (w=`40`) | `%80.00` | **`%100.00`** | `%100.00` `[%100.00, %100.00]` | `+20.00 pp` |
| `case_A_head_excluded_3groups_50_40_10` | `G2` (w=`10`) | `%20.00` | **`%0.00`** | `%0.00` `[%0.00, %0.00]` | `-20.00 pp` |
| `case_B_head_excluded_4equal_25_25_25_25` | `G1` (w=`25`) | `%33.33` | **`%66.67`** | `%66.57` `[%66.36, %66.78]` | `+33.33 pp` |
| `case_B_head_excluded_4equal_25_25_25_25` | `G2` (w=`25`) | `%33.33` | **`%33.33`** | `%33.43` `[%33.22, %33.64]` | `+0.00 pp` |
| `case_B_head_excluded_4equal_25_25_25_25` | `G3` (w=`25`) | `%33.33` | **`%0.00`** | `%0.00` `[%0.00, %0.00]` | `-33.33 pp` |
| `case_C_middle_excluded_4groups_40_30_20_10` | `G0` (w=`40`) | `%57.14` | **`%57.14`** | `%57.39` `[%57.17, %57.61]` | `+0.00 pp` |
| `case_C_middle_excluded_4groups_40_30_20_10` | `G2` (w=`20`) | `%28.57` | **`%42.86`** | `%42.61` `[%42.39, %42.83]` | `+14.29 pp` |
| `case_C_middle_excluded_4groups_40_30_20_10` | `G3` (w=`10`) | `%14.29` | **`%0.00`** | `%0.00` `[%0.00, %0.00]` | `-14.29 pp` |
| `case_D_pool11_2groups_1720_vs_5_head_excluded` | `G1` (w=`5`) | `%100.00` | **`%100.00`** | `%100.00` `[%100.00, %100.00]` | `+0.00 pp` |

---

## 5. Sunucu Tarafından Yönetilen Seçim Koşulları (Statik Hipotez Sınırı — `E3_HYPOTHESIS_SERVER`)

`DeviationHelper.pyc` doğrudan şu **4 sunucu-özel tabloyu** (`DataMgr.server_data(...)`) okur; bu tablolar Steam istemcisindeki `script.npk` veya `Documents/script.npk` arşivlerinde **hiç bulunmaz**:
1. `drop_rule`: Yakalama kalitesi (`param5`), denge derecesi (`param2`) ve garantili trait ekleme (`param6`).
2. `deviation_skill_ctl_data`: Hangi `ctl_id`'nin kaç slotlu `pool_lst`, hangi `pool_season_lst` ve hangi `pool_weight_lst` (`0..100`) yüzdeleriyle çalıştığı.
3. `deviation_skill_pool_data`: Havuz bazlı trait listeleri.
4. `deviation_skill_pool_upgrade_data`: Önceden gruplanmış `skill_group_weight_lst` dizileri ve grup sıralaması — dolayısıyla **L5004 bisect hatasının canlı sunucu düşüşlerinde hangi `pool_id`'lerde ve ne sıklıkta tetiklendiği statik olarak kanıtlanamaz ve Hipotez olarak tutulur**.
