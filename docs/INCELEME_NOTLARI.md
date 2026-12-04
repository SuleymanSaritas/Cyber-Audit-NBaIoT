# Dosya incelemesi ve planlama dayanağı

Tarih: 28 Ekim 2026 · Kapsam: ProjectMaster klasörü · Bu belge deney sonucu değildir.

## 1. İncelenen malzeme

| Dosya / grup | İncelemede saptanan rol ve durum |
|---|---|
| `BAU_English_Project_Proposal-2.docx` | Araştırmanın kapsam otoritesi; orijinal korunuyor. Bölüm 4/5 gözlenmiş sonuç içermiyor. Onay/etik bilgileri beklemede. |
| `Proposal_Extracted_Text.txt` | Tamamı okundu; DOCX paragraf ve tablo metniyle boşluk normalizasyonu sonrası aynı. İki tablo ayrıca yapısal olarak kontrol edildi. |
| `Claude_Project_Handoff_EN.md` | Tamamı okundu; 22 Ekim tarihli geçmiş/rasyonel aktarımı. Tam sohbet dökümü değil. RAG/AML önceki alternatifler; seçilmiş proje değil. |
| `STATUS_AND_BACKLOG.md` | Hazırlıkta tamamlananları, uygulanmamış aşamaları ve açık yöntem seçimlerini ayırıyor. |
| `DECISION_LOG.md` | Kapsam ve yöntem gerekçelerini içeriyor; deney karar günlüğü için devam ettirilebilir. |
| `protocol_draft.json` | Geçerli JSON; 7/1/1, model adayları ve duyarlılıklar var. Seed, kantil ve bazı dönüşüm kararları eksik. Çalıştırılabilir/dondurulmuş değil. |
| `README.md`, `AGENTS.md`, `CODEX_START_PROMPT.md` | Taşıma paketi ve ilk uygulama başlangıcı için yazılmış; bu planlamadan sonra kısa devam akışına yönlendirildi. |
| `SOURCES.md`, `Proposal_References_Extract.txt` | Veri ve bibliyografya bağlantıları. İkinci dosya yalnız kaynakçayı değil ekleri de içeriyor; yeni bilgi kaynağı sayılmamalı. |
| `.gitignore`, `CONTENTS_SHA256.json` | Temel dışlamalar ve ilk taşıma paketinin bütünlük listesi. Planlama düzenlemelerinden önce 12/12 kayıt byte/SHA-256 açısından eşleşti. |
| `archive/dataset/*.csv` | 89 trafik dosyasının başlığı ve ilk üç satır genişliği; 3 yardımcı dosyanın içeriği/eşleşmesi incelendi. Tam veri taraması yapılmadı. |

Özgün DOCX içinde comment, tracked insertion/deletion bulunmadı. Bu inceleme içerik ve yöntem incelemesidir; 30 sayfa bilgisi önceki belgelerde kayıtlıdır, bu oturumda yeniden render edilip sayfa düzeni doğrulanmış değildir. Final rapor hazırlanırken görsel kontrol ayrıca yapılacaktır.

## 2. Mevcut durumun kanıtları

- Proje ve çalışma alanı köklerinde `.git` bulunmadı. İleride sürümleme kurulması planlandı; kurulmuş sayılmaz.
- Envanterde Python uygulaması, bağımlılık tanımı, test, model, Parquet, sonuç veya dashboard bulunmadı.
- Yerel veri toplamı **92 CSV / 8.140.837.682 bayt**: yaklaşık 8,14 GB veya 7,58 GiB.
- **89 trafik başlığının tamamı 115 sütun** ve aynı sırada. Her dosyanın ilk 3 veri satırının sütun genişliği 115; bu 267 satırlık yapısal kontrol, tam sayısal kalite kontrolü değildir.
- `features.csv` içindeki 115 özellik adı başlık sırasıyla aynı. Açıklamalarının bilimsel doğruluğu henüz ayrıca kaynakla kontrol edilmedi.
- `data_summary.csv` 89 trafik dosyasını eksiksiz listeliyor; fazladan/eksik ad yok. Bildirdiği sayıların toplamı **7.062.606**. Bu sayı CSV satırlarının bağımsız yeniden sayımı değildir.
- Kaynak URL/edinim tarihi/checksum içeren yerel veri edinim manifesti bulunmadı. Yerel dosya adları UCI'nin özgün dizin yapısından farklı; ad eşlemesi ve köken doğrulaması T03'ün kritik işi.

### Yerel yardımcı dosyadaki cihaz eşlemesi

Aşağıdaki tablo `device_info.csv` beyanıdır; resmî eşleme doğrulaması T03'te yapılacaktır.

| ID | Cihaz adı | Trafik dosyası | Yerel adlara göre kapsam |
|---|---|---:|---|
| 1 | Danmini_Doorbell | 11 | Benign + 5 Gafgyt + 5 Mirai |
| 2 | Ecobee_Thermostat | 11 | Benign + 5 Gafgyt + 5 Mirai |
| 3 | Ennio_Doorbell | 6 | Benign + 5 Gafgyt; Mirai dosyası yok |
| 4 | Philips_B120N10_Baby_Monitor | 11 | Benign + 5 Gafgyt + 5 Mirai |
| 5 | Provision_PT_737E_Security_Camera | 11 | Benign + 5 Gafgyt + 5 Mirai |
| 6 | Provision_PT_838_Security_Camera | 11 | Benign + 5 Gafgyt + 5 Mirai |
| 7 | Samsung_SNH_1011_N_Webcam | 6 | Benign + 5 Gafgyt; Mirai dosyası yok |
| 8 | SimpleHome_XCS7_1002_WHT_Security_Camera | 11 | Benign + 5 Gafgyt + 5 Mirai |
| 9 | SimpleHome_XCS7_1003_WHT_Security_Camera | 11 | Benign + 5 Gafgyt + 5 Mirai |

Üçüncü/yedinci cihazdaki Mirai yokluğu doğrudan eksik indirme kanıtı sayılmaz. Alt tip desteklerinin her cihazda aynı olduğu varsayılamaz. Sıralama ID numarasına güvenerek değil doğrulanmış özgün adlardan üretilmelidir.

### Kaynak sınırı

28 Ekim 2026'da [UCI katalog sayfası](https://archive.ics.uci.edu/dataset/442/detection+of+iot+botnet+attacks+n+baiot) açıldı: 7.062.606 katalog satırı, 9 cihaz, CC BY 4.0 ve özgün cihaz dizinleri/RAR yapısı görüldü. Bu kontrol yerel CSV'lerin UCI ile byte düzeyinde aynı olduğunu kanıtlamaz. UCI'nin orijinal cihaz başına autoencoder deneyi bu projenin cihazlar arası aktarım deneyinden farklıdır.

Proposal'da geçen 17 Ekim HTTP/ZIP/RAR ve 100 satırlık örnek kontrolleri tarihsel kayıttır; o indirme testleri bugün tekrar edilmiş gibi yazılmadı. Bibliyografyadaki makalelerin tümü bu planlama kapsamında yeniden okunmadı; kaynak ve yakın çalışma doğrulaması T06'da açık görevdir.

### Donanım

Yerel salt okunur sistem sorgusunda AMD Ryzen 7 5800U, 8 çekirdek/16 mantıksal işlemci ve 16.487.870.464 bayt fiziksel RAM bildirildi (yaklaşık 16 GB sınıfı / 15,36 GiB). C: diskinde ölçüm anında yaklaşık 200.309.837.824 bayt boşluk vardı; bu değer değişkendir. Kullanılabilir RAM/iş yükü pilotta ölçülmelidir. GPU veya cluster çekirdek tasarım için gerekli görülmedi; GPU envanteri yapılmadı.

## 3. Çelişkiler, açık kararlar ve plan etkisi

| Konu | Bulgudan çıkan karar |
|---|---|
| “Ham veri pakette yok” | Taşıma paketinin kendi kapsamı açısından doğru; ProjectMaster genelinde artık veri var. İlk iş koşulsuz yeniden indirme değil yerel köken/doğrulama. |
| “Önceki chat'in yaptığı işler” | Belgelenmiş konu/proposal/kısmi kaynak kontrolü var. Tam konuşma geçmişi, gönderilmiş e-posta veya danışman onayı çıkarılamaz. |
| “Zero-access test” | Proposal'ın hash hijyeni test özelliklerine sınırlı mekanik erişim gerektiriyor. Öğrenme/kalibrasyonda kullanılmama ile hiç erişmeme ayrılır. |
| Seed/kantil/IF dönüşümü boş | T07 aday kayıt, T10 kaynak pilotu, T11 dondurma sırası; bu plan taslak JSON'u sessizce kesinleştirmez. |
| İç katların öğrenme sınırı | Pipeline içindeki tüm öğrenilen işlemler ilgili iç eğitim katında; yalnız dış fit sınırı yeterli değil. |
| Cihazların tamamı sırayla test | Pilot kaynak ölçümüne odaklanır; bir cihazdaki pilot başarıya göre küresel yöntem değiştirmek sonraki testleri etkileyebilir. |
| 3 seed ve hesaplama | 81 final değerlendirme; 2 LR + 2 RF adayı × 3 iç kat × 9 dış tur × 3 seed = 324 iç fit. IF ayar araması olmadığı mevcut taslakta toplam yaklaşık 405 ana fit. |
| Tam değerlendirme | Eğitim örneklenebilir; kalibrasyon/test uygun satırlarının tam batch skoru öncelikli. Sıralama metrikleri için ayrıca bellek planı gerekli. |
| Duyarlılıklar ile opsiyoneller | Eşik/kalibrasyon/bütçe/decay/ortak alt tip/overlap analizleri proposal taahhüdü. LOF/AE/Spark ise çekirdek sonrası opsiyonel. |
| 14 hafta ve Ocak 2027 | Bugünden 14 hafta Şubat'a taşar. Kesin teslim günü bilinmeden rahat takvim varsayılmaz; plan 12 haftalık geçici sıkıştırma içeriyor. |
| Danışman ve etik | Tamamlandı sayılmaz. Kullanıcıdan bilgi T01'de; bağımsız ortam/veri hazırlığı ilerleyebilir. |
| Kaynaklar ve yenilik | Çalışmanın katkısı bütünleştirme/denetlenebilirlik; ilk yöntem veya üretim IDS'si gibi sunulmaz. |
| Belge tercihleri | Appendix D kaldırılmış, B kısaltılmış; plan bunları korur. |

## 4. Bu oturumda tamamlanan ve tamamlanmayanlar

Tamamlandı: dosya envanteri, tüm proje metinlerinin incelemesi, DOCX–metin içerik karşılaştırması, iki DOCX tablosunun yapısal okunması, başlangıç paketinin 12 checksum kontrolü, tüm trafik CSV başlıkları/ilk üç satır genişlik kontrolü, yardımcı metadata uzlaşması, donanım bilgisi, UCI katalog kontrolü ve görev/model/seviye planı.

Tamamlanmadı: 8,14 GB verinin tamamını sayma/parse etme, tüm CSV SHA-256'ları ve resmî içerikle karşılaştırma, veri kalite/duplicate taraması, bağımlılık kurma, uygulama, eğitim, deney, metrik, dashboard, rapor/sunum üretimi. Gelecek kabul kontrolleri başarılı test diye işaretlenmedi.

## 5. Dosya koruma ve devam düzeni

Yeni ana dosyalar çalışma alanı kökünde `PROJE_PLANI.md`, `DEVAM.md`, `AGENTS.md`; bu inceleme notu P/docs içindedir. Uygulama kökündeki AGENTS/README/STATUS/başlangıç promptuna kısa devam yolu eklendi. Özgün proposal, çıkarılmış metin, İngilizce devir, taslak protokol ve karar günlüğü bu planlama sırasında değiştirilmedi.

`CONTENTS_SHA256.json` ilk taşıma paketinin tarihsel manifesti olarak korundu. Planlama sonrasında yalnız düzenlenen yönerge/durum dosyalarının eski hash'lerle eşleşmemesi beklenir; ilk kontrolün 12/12 sonucu düzenleme öncesini anlatır. Yeni plan dosyaları eski manifest kapsamına girmez. Gelecek nihai teslim kendi yeni manifestini üretmelidir.

Öncelik: kullanıcı devam ettiğinde T01 eksik akademik bilgileri kaydet; bağımsız T02 ortam hazırlığına geç. Tam geçmişi yeniden okuyarak konu seçimini baştan başlatma.
