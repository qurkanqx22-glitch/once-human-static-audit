# ONCE HUMAN — SEZON, BATTLE PASS, ZAMAN BASKISI VE VARLIK KORUMA ANALİZİ (VEKTÖR J & O)

> [!WARNING]
> **ERRATA / DÜZELTME NOTU (ŞEFFAFLIK KAYDI):** Bu belge, Faz 3 araştırmasının orijinal tarihî anlık görüntüsüdür. Rapor yayımlanmadan önce yapılan bağımsız yeniden denetimde **10 maddede düzeltme / netleştirme** yapılmıştır (ör. `SkinTimeBox` beklenen maliyeti `21,23 → 17,47` kutu, gerçek CAT1 şişirilmiş paket `19 → 3` benzersiz paket + Faz 4'te `7` tamamlama tuzağı, Market Center `%13 → %12` satış + `%1` iadeli depozito, `794` kuralda MECE ayrışım, `impPrivacy` iOS kapsamı ve `11.832 / 100.972` kapsam oranı).
> Güncel ve kesin düzeltilmiş metrikler için önce **[Faz 3 Düzeltme Raporu](../phase3_corrections/corrections_report.md)** ve **[Faz 4 (1. Aşama) Raporu](../phase4/04_phase4_stage1_report.md)** belgelerine bakın. Orijinal rapor, araştırma şeffaflığı gereği silinmeden arşivlenmiştir.


## 1. Battle Pass XP Matematiği ve Kademeli XP Kısıtlaması (Vektör J, §21)

### 1.1 Gerçek XP Gereksinimleri ve Seviye Atlatma Maliyeti
| Parametre | Eski BP (`70001..120001`) | Yeni BP (`130001..150001`) | Kaynak Tablo |
|---|---:|---:|---|
| Temel Maksimum Seviye (Lv 1 → 60) | `60` (`59` seviye atlama) | `60` (+ Lv `200` e kadar 5 er seviye kilometre taşı) | `battle_pass_reward_data.pyc` |
| Seviye Başına XP (`battle_pass_level_exp`) | `500 XP` | `500 XP` | `battle_pass_params_data.pyc` |
| Lv 60 Toplam XP | **`29,500 XP`** | **`29,500 XP`** | `battle_pass_reward_data.pyc` |
| Lv 200 Toplam XP (Tüm Kilometre Taşları) | Yok (1,000 XP/taşma sandığı) | **`99,500 XP`** (+70,000 ekstra XP) | `battle_pass_reward_data.pyc` |
| Seviye Satın Alma Bedeli (`battle_pass_buy_exp_cost`) | `100 Crystgin / 500 XP` | `100 Crystgin / 500 XP` | `battle_pass_params_data.pyc` |
| Lv 1 → 60 Tam Satın Alma Maliyeti | **`5,900 Crystgin`** (~\$90) | **`5,900 Crystgin`** | Hesaplandı (`59 x 100`) |
| Luxurious Edition Anında XP (`battle_pass_advanced_exp`) | `7,500 XP` (`15` seviye) | `7,500 XP` (`15` seviye) | `battle_pass_params_data.pyc` |
| Dönemsel/Eylem XP Tavanı (`battle_pass_exp_max`) | `20,000 XP` (`v_battle_exp_limited_max=[3000,3000]`) | `20,000 XP` | `battle_pass_params_data.pyc` |
| Görev Yenileme Bedeli (`battle_pass_refresh_cost`) | 1 ücretsiz / 3 ücretli (`100` Starchrom) | `100 Starchrom` | `battle_pass_params_data.pyc` |

### 1.2 Gizli Kademeli Battle Pass XP Kısıtlaması (`battle_pass_exp_control_data.pyc`, 150 Kayıt)
Oyuncu seviyesi ilerledikçe BP XP kazanım çarpanı (`factor`) kademeli olarak düşürülürken yalnızca acemi senaryoda (`season_list = [1001]`) yüksek telafi çarpanı uygulanır:

| Kaynak Tipi | Seviye Aralığı | Standart Çarpan (`factor`) | Etki | Acemi Senaryo (`1001`) Çarpanı |
|---|---|---:|---|---:|
| `type = 1` | Lv `1–50` | `1.00x` | Değişim yok | `2.50x` |
| `type = 2` | Lv `1–20` | `1.00x` | Değişim yok | `1.15x` |
| `type = 2` | Lv `21–50` | **`0.50x`** | **-%50 XP kısıtlaması** | `2.30x` |
| `type = 3` | Lv `1–20` | `1.00x` | Değişim yok | `3.00x` |
| `type = 3` | Lv `21–30` | **`0.60x`** | **-%40 XP kısıtlaması** | `5.00x` |
| `type = 3` | Lv `31–40` | **`0.50x`** | **-%50 XP kısıtlaması** | `6.00x` |
| `type = 3` | Lv `41–50` | **`0.40x`** | **-%60 XP kısıtlaması** | `7.50x` |

### 1.3 Telafi Mekanikleri, 371–450 Günlük "Flash Sale" ve Saat Dilimi (`fix_gmt8`)
- **Telafi / Hafta Sonu Mekanikleri:** `battle_pass_daily_double_num = 8` (ilk 8 günlük tetiklemede 2x), `battle_pass_daily_exp = 300`, `battle_pass_weekend_exp_up = 600`, `battle_pass_hive_factor = 10` (maks `50`). Ücretsiz oyuncu normal sezon süresi (88–185 gün, `season_bp_info_data.pyc`) boyunca günlük/haftalık görevler ve hafta sonu bonusu ile Lv 60 a (`29,500 XP`) ulaşabilir; ancak Lv 200 e (`99,500 XP`) ulaşmak çok yüksek sürekli oyun veya ücretli atlama gerektirir. Kodda zaman baskısı ile satın alma arasında kasıtlı zorlama bağlantısı kurulmamış, objektif XP/süre matematiği verilmiştir (§21).
- **Luxurious Edition "Flash Sale" Süresi (`battle_pass_discount_data.pyc`):** İncelenen **6/6** Battle Pass sezonunda (`100001..150001`) "Luxurious Edition Flash Sale" (`%10` indirim, `h73.bp168.x90`) süresi **`371.96` gün** (`110001..150001`) ile **`450.42` gün** (`100001`) arasında tanımlanmıştır — yani ~60–100 günlük bir Battle Pass in tamamı boyunca (hatta 1 yılı aşkın süreyle) "Flash Sale" etiketi aktiftir.
- **Sunucu Saati vs Yerel Saat (`time_utility.pyc::fix_gmt8`):** `fix_gmt8(timestamp) = timestamp - FIX_GMT8_OFFSET` formülü ile çalışır; **`113`** veri tablosu `timezone_related = True` işaretlidir. UTC+8 (Pekin) dışındaki bölgelerde etkinlik ve mağaza kapanış saatleri oyuncunun yerel gece yarısından kayar.
- **Talep Edilmeyen BP Ödülleri:** Sezon sonunda alınmayan ödüller için posta şablonları tanımlıdır (`battle_pass_end_mail = 100072`, `battle_pass_exp_endmail = 100153`, `bp_week_day_reward_mail_id = 100172`).

## 2. Hesap, Envanter, Posta Silinme, Sezon Sıfırlama ve İade Mekanikleri (Vektör O, §26)

### 2.1 Posta Saklama ve Silinme Süreleri (`mail_type_data.pyc` & `mail_template_data.pyc` [544 şablon])
| Posta Tipi | Kategori / Açıklama | Saklama Süresi (`save_time`) | Silinme Riski |
|---:|---|---:|---|
| `5` | Sistem İpucu (`系统提示`) | **`24.0` saat (1 gün)** | Çok yüksek — 24 saatte silinir |
| `6` | Sistem Postası (`系统邮件`) | **`30.0` saat** | Yüksek |
| `1` | Sistem Duyurusu (`系统公告`) | **`720.0` saat (30 gün)** | Orta — 30 günde silinir |
| `4` | Warband / Klan Postası (`战群信件`) | **`720.0` saat (30 gün)** | Orta — 30 günde silinir |
| `2` | Bakım / Yeniden Başlatma Telafisi (`重启补偿`) | **`-1.0` (Süresiz)** | Süresiz korunur |
| `3` | Kişisel Ödüller (`个人奖励`) | **`-1.0` (Süresiz)** | Süresiz korunur |

### 2.2 Envanter Kapasiteleri, Taşma Dönüşümü ve Sezon Sıfırlama (`item_data.pyc` & `bag_global_para_data.pyc`)
- **Envanter Slot Limitleri:** Silah `50`, Tüketilebilir `128`, SCO `96`, Hurda `32`, Mod `2,000`, Aksesuar `2,000`, Şema/Parça `500`, Krono/Transfer Deposu `500`–`2,000`, Hesap Ekipman Deposu `5,000`.
- **Çanta Taşma Dönüşümü (`bag_cross_limit_convert_items`):** **`7,307`** eşya envanter/limit aşıldığında otomatik olarak başka eşya veya para birimine dönüştürülme kuralına sahiptir.
- **Sezon Geçişi & Eternaland Transfer Vergisi:** **`29,588`** eşya (`script_nev_transfer_limit_point`: `4,079`) yeni sezona aktarılırken Eternaland transfer puanına tabidir; **`15,325`** eşya `worth_for_neverland` ile Astral Sand e tasfiye edilebilir; yalnızca **`210`** eşya `account_transfer` bayrağına sahiptir. Energy Link (`2004`) sezon sonunda 1:1 Astral Sand (`10001`) olur.
- **Süreli Para Birimi ve Eşyalar:** `1005` T-Crystgin `is_limit_time = True` ile süre dolduğunda geçersizleşir; `SkinTimeBox` kiralık kozmetikleri süre bitiminde kaldırılır.
- **Geri Yükleme, Hatalı Gönderim ve Chargeback:** İstemcide `incorrectly_sent_email_data.pyc` tablosu ve `impSysStore` içinde `client_req_charge_back_reward`, `on_charge_back_flag_change`, `client_req_mobile_back_reward` kancaları mevcuttur; ancak hatalı satın alma iadesi (rollback), karakter silme geri alma penceresi ve chargeback hesap yaptırımları tamamen sunucu tarafında yürütülür.
