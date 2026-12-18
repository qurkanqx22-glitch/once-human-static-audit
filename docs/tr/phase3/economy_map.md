# ONCE HUMAN — OYUN EKONOMİSİ VE PAZAR YERİ TAM HARİTASI (VEKTÖR G & H)

> [!WARNING]
> **ERRATA / DÜZELTME NOTU (ŞEFFAFLIK KAYDI):** Bu belge, Faz 3 araştırmasının orijinal tarihî anlık görüntüsüdür. Rapor yayımlanmadan önce yapılan bağımsız yeniden denetimde **10 maddede düzeltme / netleştirme** yapılmıştır (ör. `SkinTimeBox` beklenen maliyeti `21,23 → 17,47` kutu, gerçek CAT1 şişirilmiş paket `19 → 3` benzersiz paket + Faz 4'te `7` tamamlama tuzağı, Market Center `%13 → %12` satış + `%1` iadeli depozito, `794` kuralda MECE ayrışım, `impPrivacy` iOS kapsamı ve `11.832 / 100.972` kapsam oranı).
> Güncel ve kesin düzeltilmiş metrikler için önce **[Faz 3 Düzeltme Raporu](../phase3_corrections/corrections_report.md)** ve **[Faz 4 (1. Aşama) Raporu](../phase4/04_phase4_stage1_report.md)** belgelerine bakın. Orijinal rapor, araştırma şeffaflığı gereği silinmeden arşivlenmiştir.


> [!NOTE]
> **Faz 2 Para Birimi ID Düzeltmesi:** Önceki Faz 2 raporunda `new_player_replace_dict` incelenirken `1001` kimliği geçici olarak Energy Link şeklinde anılmıştı. `game_common/data/money_material_data.pyc` tam dökümü (`141` para birimi) kesinleştirmiştir: **`1001` = Starchrom** (`shared_token=True`), **`2004` = Energy Link** (`shared_token=False`, sezon sonunda 1:1 Astral Sand dönüşümü).

## 1. Para Birimleri ve Kaynak Akış Diyagramı (§18)

```mermaid
flowchart LR
  Fiat["Gercek Para (USD/EUR/CNY)"] --> Crystgin["1004 Crystgin (Hesap)"]
  Crystgin -->|"1:1"| Badge["2014 Colorful Badge"]
  Crystgin -->|"160/80 veya 60"| Ingot["20001 Lightforge Ingot"]
  Crystgin -->|"Sans Cantasi"| TCrystgin["1005 T-Crystgin (Sureli)"]
  Crystgin -->|"Market Center -9% Kesinti"| SellerC["Satici Net 91% Crystgin"]
  Gameplay["Gorev / Boss / Etkinlik"] --> EL["2004 Energy Link (Karakter)"]
  Gameplay --> Starchrom["1001 Starchrom (Hesap)"]
  EL -->|"Mod Yukseltme 57k -> 0% Iade"| Sink1["Kalici Ekonomi Gideri"]
  EL -->|"Market Center -13% Kesinti"| SellerEL["Satici Net 87% EL"]
  EL -->|"Sezon Sonu 1:1"| Astral["10001 Astral Sand (Eternaland)"]
  Starchrom -->|"Wish Machine / BP Refresh"| Blueprint["Silah & Zirh Semalari"]
```

## 2. Temel Para Birimleri 10 Kriterli Denetim Tablosu (`money_material_data.pyc`, 141 Kayıt)

| ID | Adı | Hesap/Karakter (`shared_token`) | Süreli mi (`is_limit_time`) | Dönüşüm Kuralı | Sezon Sonu Akıbeti | Erişim / Darboğaz Rolü |
|---:|---|---|---|---|---|---|
| 1004 | Crystgin | Hesap (`True`) | Hayır | Doğrudan IAP; `2014` (1:1), `2009` (60) | Korunur | Ücretli premium ana para birimi (F2P erişimi yok). |
| 1005 | T-Crystgin | Hesap (`True`) | **Evet (`True`)** | Şans çantası / promosyon iadesi | Süre bitiminde silinir | Süre baskılı promosyon Crystgin i. |
| 1001 | Starchrom | Hesap (`True`) | Hayır | `2001` Starkinetic Link 1:1 | Korunur | Wish Machine & BP görev yenileme (`100` Starchrom) ana ilerleme darboğazı. |
| 2004 | Energy Link | Karakter (`False`) | Hayır | Sezon sonu `10001` Astral Sand (1:1) | **Silinir / 1:1 Astral Sand** | Üretim, tamir, Mod yükseltme (`57,000` EL/Q5), Market Center ticareti. |
| 20001 | Lightforge Ingot | Hesap (`True`) | Hayır | Gacha çekim jetonu (160/80 Crystgin) | Korunur | Lightforge Loot Crate ana giriş jetonu. |
| 20002 | Lightforge Relic | Hesap (`True`) | Hayır | Tekrar düşüm / Relic mağazası | Korunur | Lightforge kozmetik takas birimi. |
| 20004 | Lightforge Gem | Hesap (`True`) | Hayır | Lightforge büyük ödül taşı | Korunur | Büyük ödül açma taşı (ilk 5 çekimde bastırılır). |
| 2007 | Mitsuko's Mark | Hesap (`True`) | Hayır | Sezon hedefleri -> Mitsuko mağazası | Korunur | Sezon içi kozmetik ve sandık takas jetonu. |
| 2011 | Sproutlet | Hesap (`True`) | Hayır | Cargo Scramble PvP -> Sproutlet mağazası | Korunur | PvP etkinlik kaynak birimi. |
| 2013 | Cosmetic Token | Hesap (`True`) | Hayır | Tekrar kozmetik dönüşümü | Korunur | Kozmetik parça mağazası. |
| 2014 | Colorful Badge | Hesap (`True`) | Hayır | `1004` Crystgin 1:1 | Korunur | Etkinlik/mağaza dönüşüm rozeti. |
| 8001/8002 | Sand of Creation | Karakter/Öğe | Hayır | Mod söküm -> Mod alt-nitelik reroll | Sezon kurallarına tabi | Q5 Mod reroll darboğazı (30 -> 120 artan maliyet). |
| 19000001/2 | Weapon/Armor Mod Parts | Öğe (`item_data`) | Hayır | Mod söküm -> Mod yükseltme | Eternaland transferine tabi | Q5 Mod başına `990` parça gerekir, sökümde `693` (%70) döner. |
| 30350001 | Stardust Source | Öğe (`item_data`) | Hayır | Kalibrasyon & ekipman güçlendirme | Eternaland transferine tabi | Üst seviye kalibrasyon ve güçlendirme (30/75/150) ana gideri. |

- **Toplam `money_material_data.pyc` Para Birimi Sayısı:** `141` (bölgesel ödeme para birimleri `recharge_stage_region_currency_data.pyc`: CN=`CNY`, EU=`EUR`, NA/SA/SEA=`USD`, HMT=`TWD`, JP=`JPY`, KR=`KRW`).
- **Çoklu Mağaza Çapraz Erişimi:** `249` eşya birden fazla mağaza/takas sisteminde (`store_data`, `unit_exchange_shop_data`, `lottery_new_shop_data`) yer almaktadır.

## 3. Kaynak, Gider, Hurda (Salvage) ve Ekonomik Darboğaz Analizi (§18.1–18.2)

1. **Üretim vs Hurda Söküm Kaybı (`forge_data.pyc` [17,951 satır] vs `item_forge_dis_data.pyc` [9,647 satır]):**
   - Aynı eşya için hem üretim hem söküm kaydı bulunan **`747`** eşya karşılaştırıldı.
   - Ortalama malzeme geri dönüş oranı: **`12.18%`**, Medyan: **`7.69%`**, Min: **`1.61%`**, Maks: **`66.67%`**.
   - **`746 / 747`** eşyada söküm geri dönüşü %50 nin altındadır.
2. **Mod Yükseltme Gideri ve Söküm Kesintisi (`mod_enhance_data.pyc`, 72 kayıt):**

| Mod Nadirliği | Seviye Sayısı | Toplam Energy Link | Toplam Mod Parçası | Sökümde İade Edilen Parça | Parça İade % | Energy Link İade % |
|---|---:|---:|---:|---:|---:|---:|
| Q1 (Common) | 6 | 2,850 | 99 | 99 | 100.0% | **0.0%** |
| Q2 (Uncommon) | 6 | 2,850 | 198 | 198 | 100.0% | **0.0%** |
| Q3 (Rare) | 6 | 11,400 | 396 | 396 | 100.0% | **0.0%** |
| Q4 (Epic) | 6 | 28,500 | 594 | 535 | 90.07% | **0.0%** |
| Q5 (Legendary) | 6 | 57,000 | 990 | 693 | 70.0% | **0.0%** |
| Q6 (Mythic/Special) | 6 | 57,000 | 990 | 693 | 70.0% | **0.0%** |

3. **Mod Alt-Nitelik Yeniden Zar (Reroll) Maliyet Artışı (`mod_entry_reroll_consume_data.pyc`):** Q5 Modlar için deneme başına `30 -> 45 -> 60 -> 75 -> 90 -> 105 -> 120` Sand of Creation (4x artış; 7 deneme toplamı `525`). Ayrıca `mod_sys_const_data.pyc` özel Sun/Lunar alt-nitelik yeniden zar hakkını **`mod_sun_entry_reroll_limit = 1`** ile sınırlar.
4. **Aynı Eşya Değer Farklılıkları (§18.2):** 19 mağaza paketinde liste fiyatı bileşenlerin `store_single_item_price_data` toplamından +%12.5 ile +%34.2 daha yüksektir (`Collection: Ebon Threnody` 5,340 vs 3,980 Crystgin); Battle Pass görev yenileme bedeli `100` Starchrom dur.

## 4. Marketplace, Oyuncular Arası Ticaret, Otomat ve Treasure Room / CBG (Vektör H, §19)

### 4.1 Alıcı Ödemesi vs Satıcı Net Geliri Karşılaştırması

| Pazar Kanalı / Para Birimi | Peşin Listeleme Ücreti | Satış Komisyonu | Toplam Kesinti | Alıcı 10,000 Öderse Satıcı Net | Ek Kısıtlamalar |
|---|---:|---:|---:|---:|---|
| Market Center & WTB — Energy Link (`2004`) | `%1.0` (`100` bps, min 1) | `%12.0` (`1200` bps) | **`%13.0`** | **8,700 EL** | Lv 10 kilidi; maks 10 ilan; 5–10 dk yayın gecikmesi; 48s (WTB 72s) süre; 168s sonra posta iadesi |
| Market Center & WTB — Crystgin (`1004`) | `%1.0` (`100` bps, min 0) | `%8.0` (`800` bps) | **`%9.0`** | **9,100 Crystgin** | Maks fiyat `999,999` Crystgin (EL maks `9,999,999`); sunucu anahtarına tabi |
| Market Center — Senaryo 1008 (`37300104` Heart of the Ocean) | Özel (`100000`) | `%0.0` | `%0` satış | **10,000** (satış kesintisiz) | Yalnızca `season_script_mark_type1 = [1008]` |
| NetEase Treasure Room / CBG (`cbg_global_params`) | Sunucu/CBG web | Sunucu/CBG web | İstemcide yok | Sunucu taraflı | Yalnızca `191` eşya; **Lv 30**, **7 gün** bekleme, maks **10** sipariş, **30 gün** alım sonrası yeniden satış kilidi |
| Solar Vending Machine (`trade_area_constant_data`) | Yok (bina/enerji) | İstemcide yok | — | — | `24s` (tip 0) / `120s` (tip 1) raf süresi; `5`m yarıçap |

### 4.2 Bağlanma, Dayanıklılık Cezası ve Ticaret Kısıtları
- **Eşya Bağlanma Oranı (`item_data.pyc`):** `34,866` eşyanın **`10,801`** i (`%31.0`) `is_bind = 1` ile karaktere/hesaba bağlıdır (`24,065` i `is_bind = 0`).
- **Pazar Dayanıklılık Cezası (`marketplace_param_data.pyc`):** Belirli ekipman tipleri (`durability_rate_reduction_item_type = "3,6;3,7"`) listelendiğinde **`%5.0`** (`500/10000`) dayanıklılık kaybeder ve **`%20.0`** (`2000/10000`) altında listelenemez.
- **Sniping / RMT Gecikmesi:** `marketcenter_put_on_delay_min = 5`, `max = 10` (dakika) rastgele listeleme gecikmesi; depo kapasitesi `100,000`, uyarı eşiği `80,000`; sayfa yenileme bekleme süresi `5` sn.
- **Bölgesel Pazar Farkı:** CBG (`cbg_*`) NetEase Çin ekosistemi (藏宝阁) ile bütünleşiktir; global sunucularda hangi `marketcenter_money_type` ve CBG anahtarlarının açık olduğu canlı sunucu yapılandırmasına bağlıdır.
