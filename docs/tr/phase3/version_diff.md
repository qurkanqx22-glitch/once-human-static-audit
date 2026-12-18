# ONCE HUMAN — ANA ARŞİV (`script.npk`) VS YAMA ARŞİVİ (`Documents/script.npk`) FARK ANALİZİ (VEKTÖR P)

> [!WARNING]
> **ERRATA / DÜZELTME NOTU (ŞEFFAFLIK KAYDI):** Bu belge, Faz 3 araştırmasının orijinal tarihî anlık görüntüsüdür. Rapor yayımlanmadan önce yapılan bağımsız yeniden denetimde **10 maddede düzeltme / netleştirme** yapılmıştır (ör. `SkinTimeBox` beklenen maliyeti `21,23 → 17,47` kutu, gerçek CAT1 şişirilmiş paket `19 → 3` benzersiz paket + Faz 4'te `7` tamamlama tuzağı, Market Center `%13 → %12` satış + `%1` iadeli depozito, `794` kuralda MECE ayrışım, `impPrivacy` iOS kapsamı ve `11.832 / 100.972` kapsam oranı).
> Güncel ve kesin düzeltilmiş metrikler için önce **[Faz 3 Düzeltme Raporu](../phase3_corrections/corrections_report.md)** ve **[Faz 4 (1. Aşama) Raporu](../phase4/04_phase4_stage1_report.md)** belgelerine bakın. Orijinal rapor, araştırma şeffaflığı gereği silinmeden arşivlenmiştir.


> [!NOTE]
> **Arşiv ve Tarih Beyanı (§27):** Yerel arşivlerde yamanın yayınlanma tarihi bulunmadığından tarih uydurulmamıştır; değişiklikler kesin olarak script.npk (base) ile Documents/script.npk (versionPackage=2464723) arşivleri arasında belgelenmiştir.

## 1. Karşılaştırılan Arşiv Kimlikleri
| Arşiv | Sürüm / Paket | Dosya Sayısı | SHA-256 |
|---|---|---:|---|
| Ana İstemci Arşivi (`script.npk`) | Base (`tag version[1.68.5]`) | ~`11,800+` `.pyc` | `1f56130cc09ae359df794db3281ad53ea15e08a42fa8a824f3e5d92dde2a0aa5` |
| Yama Arşivi (`Documents/script.npk`) | `versionPackage = 2464723` | `2,342` `.pyc` (`41` yeni, `827` değişen, `1,474` aynı) | `3e14b370bdbe11edb6a479f94e5697bd35093c4ee354f637206fd3b183dd7b94` |

- **Ayrıştırılan Veri Tablosu Farkları:** **`538`** tablo (`18` gacha/drop/pity, `127` mağaza/fiyat/pazar, `124` BP/sezon/etkinlik, `9` oyun dengesi).
- **Ayrıştırılan Kod Modülü Farkları:** **`81`** modül (`15` telemetri/SDK/ödeme, gacha UI, mağaza/ticaret UI).

## 2. Kritik Gacha Olasılık Değişikliği: Havuz 29 Lightforge Gem (`weight_rule: 0 → 330003`)

Yama paketi `2464723`, `game_common/data/lucky_draw_weight.pyc` tablosuna **`330003`** numaralı yeni bir erken çekim bastırma kuralı eklemiş ve bunu `game_common/data/lottery_new_pool_data.pyc` içindeki **`(29, 15)`** (`item_id = 20004` Lightforge Gem, `is_treasure = 1`, temel `weight = 372 / 10,000`) kaydına bağlamıştır:

```text
Rule 330003 weight_list (Draw 1..20):
[-362, -341, -268, -216, -163, +25, +25, +25, +169, +169, +169, +648, +648, +648, +648, +1037, +1037, +1037, +1313, +9628]
```

| Çekim # | Base `script.npk` Ağırlık & Olasılık | Patch `2464723` Delta | Patch Etkili Ağırlık / Havuz Toplamı | Patch Gerçek Olasılık | Base e Göre Değişim |
|---:|---|---:|---|---:|---:|
| Çekim 1 | `372 / 10,000` (`3.7200%`) | `-362` | `10 / 9638` | **`0.1038%`** | `0.03x` (35.85x düşüş) |
| Çekim 2 | `372 / 10,000` (`3.7200%`) | `-341` | `31 / 9659` | **`0.3209%`** | `0.09x` (bastırma) |
| Çekim 3 | `372 / 10,000` (`3.7200%`) | `-268` | `104 / 9732` | **`1.0686%`** | `0.29x` (bastırma) |
| Çekim 4 | `372 / 10,000` (`3.7200%`) | `-216` | `156 / 9784` | **`1.5944%`** | `0.43x` (bastırma) |
| Çekim 5 | `372 / 10,000` (`3.7200%`) | `-163` | `209 / 9837` | **`2.1246%`** | `0.57x` (bastırma) |
| Çekim 6 | `372 / 10,000` (`3.7200%`) | `+25` | `397 / 10025` | **`3.9601%`** | `1.06x` (artış) |
| Çekim 12 | `372 / 10,000` (`3.7200%`) | `+648` | `1020 / 10648` | **`9.5793%`** | `2.58x` (artış) |
| Çekim 16 | `372 / 10,000` (`3.7200%`) | `+1037` | `1409 / 11037` | **`12.7662%`** | `3.43x` (artış) |
| Çekim 20 | `372 / 10,000` (`3.7200%`) | `+9628` | `10000 / 19628` | **`50.9476%`** | `13.70x` (artış) |

## 3. Diğer Tüm Kritik Veri ve Kod Değişiklikleri (Base vs Patch `2464723`)

| Dosya | Sistem | Eski Değer (`script.npk`) | Yeni Değer (`Documents/script.npk` `2464723`) | Açıklanma Durumu | Ekonomik / Teknik Etki |
|---|---|---|---|---|---|
| `lottery_new_pool_data.pyc` `(29, 15)` | Lightforge Gacha | `weight_rule = 0` (Draw 1 `%3.7200`) | `weight_rule = 330003` (Draw 1 `%0.1038`) | Yerel dosyada açıklama yok | İlk 5 çekimde Lightforge Gem olasılığı sert biçimde bastırıldı (Draw 1 de **35.85x** düşüş). |
| `lottery_new_pool_data.pyc` `(39, 4..6)` | Gacha Havuz 39 | Ağırlıklar `240, 240, 700` | Ağırlıklar **`175, 175, 175`** (`-27%` / **`-75%`**) | Yerel dosyada açıklama yok | Havuz 39 ödül ağırlıkları doğrudan düşürüldü. |
| `lottery_new_pool_data.pyc` `(4, 1..24)` | Gacha Havuz 4 | `(4,1/2/10) is_treasure=1`; `(4,11..21)` `670–1100`; `(4,22..24)` `1100` | `is_treasure=0`; `(4,11..21)` **`350–1000`**; dolgu `(4,22..24)` **`1250`** | Yerel dosyada açıklama yok | Orta/üst ödüller düşürülürken alt kademe/dolgu ağırlıkları artırıldı. |
| `lottery_new_activity_data.pyc` & `pool_to_lottery_id_data.pyc` | Gacha Havuzları | `56` piyango havuzu (ID `100..105` dahil) | **`50` havuz (`-6` havuz silindi)** | Bilinmiyor | 6 piyango etkinliği istemci tablosundan kaldırıldı. |
| `lottery_new_param_data.pyc` (key `4`) | Gacha Ödülleri | `stone_list=[97001001..3]`, `stone_final_reward=[[30180316,1],[30180221,1]]` | `stone_list=[]`, `stone_final_reward=[]`, `after_mail=0` | Bilinmiyor | Havuz 4 ek taş/final ödül referansları temizlendi. |
| `lottery_new_shop_data.pyc` (28 kayıt) | Gacha Mağazası | `share_number = 1` veya `4` | **`share_number = 0`** | Bilinmiyor | 28 gacha mağaza kaydında paylaşım/limit bağlantısı sıfırlandı. |
| `gift_player_drop_rule_data.pyc` (`125050`) | Drop Limiti | `start_time = 1794348000` | `start_time = 1798149600` (**+44 gün**) | Bilinmiyor | Drop kuralı başlangıç zamanı 44 gün ileri alındı. |
| `store_data.pyc` (+2, ~12) | Mağaza & Kupon | `999900703/704` & `100100091` `enable_start=1765317600`; `100100090` `coupon_group 103030` | Tarihler `+365` gün kaydırıldı (`1796853600`); `coupon_group -> 102030` | Bilinmiyor | Mağaza satış ve indirim pencereleri ile kupon grupları güncellendi. |
| `activity_config.pyc` (8 bölge) | Etkinlikler | Tüm bölgelerde `+6` etkinlik kaydı | **`-6` kayıt kaldırıldı, `14–15` kayıt tarih güncellendi** | Bilinmiyor | Bölgesel etkinlik takvimi güncellendi. |
| `unisdk_helper/.../impPay.pyc` & `Channel_epic_sdk.pyc` | Ödeme & SDK | `impPay._get_epic_native_pay_gray` mevcut | Fonksiyon **kaldırıldı**; `check_order` & `_check_order_imp` değişti | Bilinmiyor | Epic ödeme akışı ve sipariş doğrulama mantığı güncellendi. |
| `ui/mall_part/NodeShopBuyBtn.pyc` | Mağaza UI | Deneme süresi gösterimi yok | `__update_trial_time_display` **eklendi** | Bilinmiyor | Bina/kozmetik deneme süresi arayüzü eklendi. |
| `ui/social/UIChatAIPartnerDialog.pyc` | AI Sohbet | Eski beğenme/hata akışı | `+25` fonksiyon eklendi (`_on_sensitive_checked` vb.) | Bilinmiyor | AI sohbet hassas içerik kontrolü ve UI güncellendi. |
