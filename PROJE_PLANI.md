# Siber denetim projesi — görev ve ajan planı

Sürüm 1.0 · 28 Ekim 2026 · Süleyman Sarıtaş · BAU tezsiz yüksek lisans

## Güncel kullanıcı talimatı — 28 Ekim 2026

Son ek: kullanıcı Colab GPU odaklı tasarım istedi. GPU bağlantısı ve 25k/100k × 9 cihaz × 3 seed × 3 model uzantısı tamamlandı; 162 koşul yerelde doğrulandı. cuDF/CuPy/cuML yolu, ayrı gpu_profile_v2 ve rapor docs/COLAB_GPU_RESULTS.md kullanılır. CPU ana deney referans olarak korunur; sonraki eğitimlerde GPU yolu önceliklidir. Şifreler projeye yazılmaz; OAuth CLI'nin özel Linux alanında tutulur. Güncel durum DEVAM.md.

Uygulamaya başlandı. Mevcut Kaggle kopyası kullanıcı tarafından doğru kaynak olarak kabul edildi; T03 dış kaynak karşılaştırması/yeniden indirme yapılmayacak. Teknik parse, satır uzlaşması ve deney için gerekli hash/split işlemleri uygulanır. Takvim önceliği kaldırıldı: önce ana dokuz-cihaz/üç-model/üç-seed deneyini bugün tamamla. VS Code ve proje sanal ortamı kullanılır; gereken kütüphanelerin kurulumu yetkilendirildi. Akademik tarih bilgisi ortam/deney hazırlığına kapı değildir; onay/etik durumu dosyalardan çıkarılmaz. Teslimler proposal'ın devamı ve proje sunumudur. Savunma paketi kapsam dışı.

Güncel durum DEVAM.md'dedir. Aşağıdaki ilk takvim tarihsel planlama varsayımıdır; yürütmeyi sınırlamaz.

## 1. Hedef, kapsam ve mevcut durum

Amaç, N-BaIoT verisinde eğitimde görülmemiş cihazlara aktarımı denetlenebilir biçimde değerlendirmektir. Çıktı: doğrulanmış veri hattı, LR/RF/IF deneyleri, kayıtlı tahminler, açıklamalar, mühendislik ölçümleri, yerel Streamlit dashboard, yeniden üretim paketi, akademik rapor ve sunum. Başarı belirli bir doğruluk oranına veya RF'nin kazanmasına bağlı değildir.

İlk ayrıntılı inceleme tamamlandı. Özgün proposal ve önceki sohbetten devir belgesi mevcut; tam sohbet dökümü yok. Uygulama kodu, model, sonuç ve dashboard yok. Mevcut veri klasörü 89 trafik CSV'si ve 3 yardımcı CSV içeriyor. Bu yerel kopya henüz resmî kaynakla eşleştirilmiş, tam sayılmış veya bütünlük kontrolünden geçmiş değildir. Ayrıntılı kanıt ve uyuşmazlıklar [inceleme notlarında](Cyber_Audit_Codex_Project/Cyber_Audit_Codex/docs/INCELEME_NOTLARI.md).

Bu dosya iş tanımlarını tutar. Güncel görev durumunun tek kaydı [DEVAM.md](DEVAM.md) dosyasıdır; her oturumda bütün planı okuma. Buradaki öneriler deney ön kaydı değildir. `config/protocol_draft.json` bu planlama sırasında değiştirilmedi.

Yol kısaltmaları: **P** = `Cyber_Audit_Codex_Project/Cyber_Audit_Codex/`; **D** = `archive/dataset/`. Kartlardaki çıktı yolları, aksi yazmadıkça P'ye göredir. Çoğu henüz oluşturulacak hedeftir.

## 2. Ajan ve düşünme seviyesi seçimi

“Ajan” işin sorumluluk rolüdür; her rol için ayrı sohbet veya paralel alt ajan açılmaz. Varsayılan: mevcut tek ajanla bir görev tamamlanır, kontrol edilir, durum kaydedilir. Model seçimi önerileri mevcut oturumda bildirilen model seçeneklerine dayanır; otomatik ayar değişikliği yapmaz ve hesap erişimini garanti etmez.

| Kısa ad | Tam model kimliği | Bu plandaki kullanım |
|---|---|---|
| Luna | `gpt-6-luna` | Envanter özeti, sınırları belli kontroller, durum ve rutin belge işleri |
| Sol | `gpt-6.1-sol` | Veri hattı, model kodu, analiz, dashboard ve bütünleştirme |
| Astra | `gpt-6-astra` | Bilimsel protokol ve son geçerlilik denetimi gibi az sayıdaki kritik görev |

Seviyeler: **low** = düşük; **medium** = orta; **high** = yüksek. Varsayılan `xhigh/max/ultra` kullanılmaz. Basit işte Luna/low; uygulamada Sol/medium; metodolojik riskte Sol/high veya kartta belirtilen Astra/high kullanılır. Bunlar bu proje için öneridir, ölçülmüş token tasarrufu iddiası değildir. Resmî kılavuz, daha düşük çabayı hız/token açısından başlangıç seçeneği olarak ele alır; kaliteyi kabul ölçütleriyle sınamak gerekir. [Model seçimi](https://developers.openai.com/api/docs/guides/model-selection), [düşünme seviyesi](https://developers.openai.com/api/docs/guides/reasoning) (28 Ekim 2026).

Yükseltme kuralı: önce eksik girdiyi veya başarısız kontrolü belirle. Tek odaklı düzeltme yetmezse yalnız o işte Luna→Sol/medium veya Sol/medium→Sol/high kullan. Araştırma geçerliliğini etkileyen çözümsüz çelişki Astra/high incelemesine gider. Tam geçmiş yerine görev, ilgili dosyalar, hata ve kabul ölçütü aktarılır. Seçenek yoksa mevcut modelle ayar sınırlamasını açıkça belirt; görevi yapılmamış model değişikliğine bağlama.

## 3. Değişmeyecek araştırma çerçevesi

- Yalnız kamuya açık veri; işveren/banka/müşteri verisi ve sistem erişimi kapsam dışı. Banka güvenliği, mevzuat sertifikasyonu, sıfırıncı gün veya canlı IDS iddiası yok.
- Doğrulanmış özgün cihaz adları alfabetik sıralanır; her dış turda 7 eğitim, sonraki döngüsel cihaz kalibrasyon, 1 cihaz test. Toplam 9 tur; içeride 3 cihaz-grup doğrulama katı.
- Sayısal 115 özelliğin doğrulanmış izin listesi kullanılır. Etiket, cihaz, dosya/yol, kaynak satırı, alt saldırı ve kimlikler yalnız metadata'dır.
- LR/RF aynı örneklenen satırları kullanır; eğitim başına en çok 100.000 satır. IF en çok 100.000 benign satır; üç sabit seed kaydedilecek.
- Dönüşümler/eksik değer işlemleri her ilgili eğitim katında öğrenilir. Kalibrasyon ve testin uygun satırları toplu işlenir, kolaylık için küçültülmez.
- Fit→kalibrasyon/test ve kalibrasyon→test tam vektör örtüşmeleri kayıtlı hash kuralıyla ayıklanır; test satırları korunur. Test özellik hash'lerine mekanik erişim açıkça bildirilir; “hiç erişilmedi” denmez.
- Kalibrasyon benign skorlarının muhafazakâr %99 yüzdeliği; eşik üstü kesin `>` kararı. Test etiketi veya test yüzdeliğiyle eşik/model seçilmez.
- AP birincildir; trapezoidal PR-AUC ayrı ölçüttür. Cihazlar eşit ağırlıklı; recall yanında FPR, paydalar ve belirsiz/başarısız sonuçlar gösterilir. Milyonlarca satır bağımsız tekrar sayılmaz.
- Rastgele satır karşılaştırması betimseldir. SHAP nedensellik kanıtı değildir. Appendix D geri eklenmez, kısaltılmış Appendix B genişletilmez.

## 4. Görev dizini

Her satırdaki model kısa adı §2'deki tam kimliğe karşılık gelir. T00 tamamlandı; diğerlerinin canlı durumu DEVAM.md'dedir. “Bağımlılık” teknik tamamlanma ön koşuludur; yalnız bilgi bekleyen bağımsız işler ilerleyebilir.

| ID | İş | Sorumlu ajan | Model | Seviye | Bağımlılık |
|---|---|---|---|---|---|
| T00 | Dosya inceleme ve bu plan | Planlayıcı | Sol | high | — |
| T01 | Akademik koşullar ve tarih | Koordinatör | Luna | low | T00 |
| T02 | Ortam ve proje iskeleti | Veri mühendisi | Sol | medium | T00 |
| T03 | Yerel verinin kaynak/eşleme doğrulaması | Veri mühendisi | Sol | medium | T02 |
| T04 | Tam envanter ve kalite | Veri mühendisi | Sol | medium | T03 |
| T05 | Parquet, DuckDB ve köken takibi | Veri mühendisi | Sol | medium | T04 |
| T06 | Literatür ve kapsam karşılaştırması | Araştırmacı | Sol | high | T00 |
| T07 | Açık protokol kararları | Metodoloji denetçisi | Astra | high | T04, T06; T01 akademik durumu kayıtlı |
| T08 | Bölümler, örnekleme, hash hijyeni | ML mühendisi | Sol | high | T05, T07 |
| T09 | Ön işleme ve üç çekirdek model | ML mühendisi | Sol | medium | T08 |
| T10 | Kaynak sınırlı pilot | Deney mühendisi | Sol | medium | T09 |
| T11 | Protokolü dondurma ve sızıntı denetimi | Metodoloji denetçisi | Astra | high | T07–T10; T01 gerekli koşulları |
| T12 | Metrik, kalibrasyon ve kayıt altyapısı | ML mühendisi | Sol | high | T11 |
| T13 | Çekirdek deneyleri çalıştırma | Deney operatörü | Sol | medium | T12 |
| T14 | RQ1/RQ2, H1/H2 sonuç analizi | İstatistik analisti | Sol | high | T13 |
| T15 | Rastgele satır referansı / RQ3 | ML mühendisi | Sol | medium | T13; T11'de kayıtlı tasarım |
| T16 | Sağlamlık ve duyarlılık deneyleri | Deney mühendisi | Sol | medium | T13; T11'de kayıtlı matris |
| T17 | Açıklamalar ve kararlılık / RQ4 | Açıklanabilirlik araştırmacısı | Sol | high | T13; T11'de kayıtlı örnekleme |
| T18 | Mühendislik ölçümleri / RQ5 | Performans mühendisi | Sol | medium | T05, T13 |
| T19 | Kanıt paketinin ortak şeması | Uygulama mühendisi | Sol | medium | T14–T18 |
| T20 | Yerel audit dashboard | Uygulama mühendisi | Sol | medium | T19 |
| T21 | Temiz yeniden çalıştırma ve işlev kontrolü | Kalite denetçisi | Sol | high | T20 |
| T22 | Bilimsel geçerlilik ve iddia kontrolü | Metodoloji denetçisi | Astra | high | T21 |
| T23 | Akademik rapor | Akademik yazar | Sol | high | T06, T14–T18, T22 |
| T24 | Proje sunumu | Sunum hazırlayıcı | Sol | medium | T23 |
| T25 | Teslim paketi ve son kontrol | Teslim sorumlusu | Luna | medium | T21–T24, T01 |
| T26 | Her görev sonunda kısa devir | Kayıt sorumlusu | Luna | low | Tamamlanan etkin görev |

T26 aynı çalışan ajan tarafından yapılabilir; bunun için yeni ajan açmak veya model değiştirmek gerekmez. T23 için rapor iskeleti daha erken oluşturulabilir; bulgular deneylerden önce doldurulmaz. T06 ve T01 bağımsız ilerleyebilir; bu, paralel ajan çalıştırma talimatı değildir.

## 5. Görev kartları

### T01 — Akademik koşullar

**Girdi:** DEVAM.md ve proposal onay/etik bölümleri. **İş:** danışman geri bildirimi, kesin teslim tarihi, BAU biçim şartları, etik/muafiyet gereğini tek kısa bilgi talebinde topla; yanıtları varsayımlardan ayır. Gerekirse gönderilmemiş danışman soru taslağı hazırla.

**Çıktı/kabul:** `docs/ACADEMIC_REQUIREMENTS.md`; her madde doğrulandı/bekliyor/gerekli değil ve kaynağıyla kayıtlı. Bilgi gelmemesi ortam/veri hazırlığını engellemez. Gerekli kurum şartları netleşmeden araştırma yürütme izni var sayılmaz. E-posta gönderme bu plana dahil değildir.

### T02 — Ortam ve iskelet

**Girdi:** P/AGENTS.md, inceleme notlarının donanım bölümü. **İş:** Python sürümünü seç; `pyproject.toml`, kilitlenmiş bağımlılıklar, `.venv`, `src/cyber_audit/`, `tests/`, yapılandırma ve komut arayüzü kur. Python/PyArrow/DuckDB/scikit-learn temel; SHAP/Streamlit ilgili aşamada. Git yerel sürümleme kurulabilir; uzak yayın ayrı iş.

**Çıktı/kabul:** `docs/ENVIRONMENT.md`, kurulum ve yardım komutu; temiz ortamda kurulum, import ve küçük geçici fixture üzerinde duman kontrolü. Veri yolu yapılandırılır; 8,14 GB kopyalanmaz. Ham veri/çıktılar Git'e girmez. Paket sürümleri uygulama gününde uyumlulukla seçilir.

### T03 — Kaynak ve eşleme

**Girdi:** D/device_info.csv, data_summary.csv, features.csv; P/sources/SOURCES.md. **İş:** yerel dosyaların edinim kaynağını belirle; UCI lisansı ve resmî cihaz/alt dosya eşlemesini doğrula. Numaralı düz adları özgün üye yollarına açık tabloyla bağla. Kaynak URL, edinim tarihi biliniyorsa tarih, byte/SHA-256 ve dönüşüm bilgisi kaydet; bilinmeyen geçmişi uydurma.

**Çıktı/kabul:** `manifests/acquisition.json`, `config/source_mapping.json`, kaynak/lisans kaydı. Her trafik dosyası tekil doğrulanmış cihaz/etikete bağlı. Yerel hash tek başına UCI eşitliği kanıtı değildir. Köken kanıtlanamıyorsa resmî edinim komutunu uygula; ZIP/RAR desteği ve dizin dışına çıkarma kontrolü bu dalda zorunlu. İndirme öncesi disk ihtiyacı hesaplanır; mevcut veriler silinmez. Başarısız/şüpheli dosya açıkça karantinaya alınır.

### T04 — Tam veri doğrulama

**Girdi:** T03 manifestleri ve 89 dosya. **İş:** sınırlı bellekle bütün satırları say/parse et; sütun sırası, sayı dönüşümü, NaN/Inf, sabit özellik, tam vektör tekrarları ve cihaz×etiket×alt saldırı desteklerini kaydet. Yardımcı özetle ve katalogla bağımsız sayımı karşılaştır.

**Çıktı/kabul:** `manifests/inventory.parquet`, `reports/data_quality.json`, `docs/DATA_DICTIONARY.md`. Kaynak, kabul, red/karantina ve çıktı sayıları uzlaşır; tekrarlar ayrıca ölçülür, gizlice silinmez. Bilinmeyen ad, eksik sütun, bozuk sayı ve eksik destek için anlamlı hata testleri geçer. Cihaz 3/7 Mirai yokluğu kaynağa göre açıklanır; otomatik eksik indirme sayılmaz.

### T05 — Analitik veri katmanı

**Girdi:** T04 doğrulaması. **İş:** CSV→bölümlenmiş Parquet; DuckDB kalite sorguları; checksum+özgün/eşlenmiş yol+satır sırasından kararlı kimlik. Metadata ve özellik izin listesini ayrı tut; sayısal tür ve null politikasını kaydet.

**Çıktı/kabul:** `data/processed/`, dönüşüm manifesti ve tekrar üretilebilir komut. Tüm kaynak/çıktı sayıları uzlaşır; örnek kaynak satırına geri izleme ve yeniden çalıştırmada kimlik tutarlılığı doğrulanır. Araçlar tüm veriyi RAM'e yüklemez; ham dosyalar değişmez.

### T06 — Literatür kontrolü

**Girdi:** proposal Bölüm 2, bibliyografya, devir §18. **İş:** atıfları birincil kaynaklardan doğrula; özellikle aynı N-BaIoT cihaz ayrımı/kalibrasyon tasarımına yakın çalışmaları ara. Makale başlığı, yıl/DOI, veri, split, etiket erişimi ve bu projeden farkını kaydet.

**Çıktı/kabul:** `docs/LITERATURE_MATRIX.md` ve gerekiyorsa bibliyografya düzeltme önerisi. Okunmayan/tam metne erişilemeyen kaynak işaretli; “ilk kez” gibi kanıtsız yenilik iddiası yok. Yalnız kaynak doğrulaması için gereken metinler açılır; tüm kütüphane her oturumda yeniden yüklenmez.

### T07 — Protokol kararları

**Girdi:** proposal §3.3, taslak JSON, kalite raporu, literatür matrisi. **İş:** §6'daki açık kararları sonuç görmeden çöz; ön işleme, iç katlar, metrik/NA politikası, deney matrisi ve kabul kontrollerini yaz. H1/H2 yönleri proposal ile aynı kalır.

**Çıktı/kabul:** `config/protocol_candidate.json` ve `docs/DECISION_LOG.md` kayıtları; uygulamayı etkileyen null/belirsiz alan kalmaz, kaynak/pilot gerektirenler açık işaretlidir. Henüz donduruldu sayılmaz; T10 sadece kaynak fizibilitesi sağlar.

### T08 — Bölümler ve örnekleme

**Girdi:** doğrulanmış eşleme, T05 analitik veri, T07 kararları. **İş:** 9 dış tur, 3 iç grup katı, kalibrasyon döngüsü, deterministik kota/seed örneklemesi; LR/RF eşleşen satırlar, IF benign seçimi. Hash normalizasyonunu sürümle; iç eğitim/doğrulama sınırlarında da kayıtlı örtüşme politikasını uygula.

**Çıktı/kabul:** `manifests/splits/`, örnek kimlikleri ve dışlama kayıtları. Cihaz ayrılığı, eğitim limiti, tekrarsız örnekleme, LR/RF kimlik eşitliği, IF benign-only ve test satırlarının korunması gerçek hata senaryolarıyla sınanır. Bilinmeyen cihazla sessiz devam edilmez.

### T09 — Çekirdek model kodu

**Girdi:** T07/T08. **İş:** LR signed-log+ölçekleme, RF, IF pipeline'ları; eğitim içinde imputer/ölçekleyici; yüksek skor=saldırı yönü; model/özellik/sürüm serileştirme. LR C={0.1,1}; RF 200 ağaç, yaprak=5, derinlik={12,24}; IF 200 ağaç ve max_samples=256.

**Çıktı/kabul:** model modülleri ve tahmin arayüzü. Metadata sızıntısı, dönüşümün eğitim dışı öğrenilmesi, skor yönü ve kaydet/yükle tahmin eşitliği kontrol edilir. Sentetik fixture yalnız test içindir; araştırma sonucu diye sunulmaz.

### T10 — Kaynak pilotu

**Girdi:** T09, donanım kaydı. **İş:** önceden seçilmiş bir dış turun yalnız fitting cihazlarında küçük iş yükü; eğitim/scoring süresi, bellek, thread ve batch fizibilitesi. Yapısal testlerde sentetik fixture kullan. Hiçbir dış test cihazının performansına bakarak seçim yapma.

**Çıktı/kabul:** `reports/pilot_resources.json`; güvenli batch/thread ve eğitim bütçesi önerisi. Başlangıç önerisi 25.000 eğitim satırı, 10.000–50.000 skor batch'i ve 2–4 işçi; ölçüm sonrası değişebilir. Dokuz cihaz daha sonra test olacağı için pilot performansını küresel model/özellik seçimine dönüştürme. Kaynak gerekçeli değişikliklerin tamamı nihai değerlendirmeden önce kayıtlıdır.

### T11 — Dondurma ve ön denetim

**Girdi:** T07–T10 çıktıları ve T01'in gereken kurum koşulları. **İş:** aday protokolü son kez denetle; seçim/kalibrasyon/test veri erişimleri, iç kat preprocessing, bütçeler, istatistik ve duyarlılık matrisi üzerinde kontrol yap.

**Çıktı/kabul:** `config/protocol_v1.json`, hash/tarih, `reports/preflight.md`; seed ve tüm yöntem seçimleri kesin. Gerekli araştırma koşulları açık, sızıntı kontrolleri başarılı. Sonuç görüldükten sonraki değişiklik yeni sürüm ve keşifsel analiz olarak ayrılır; eskisi üzerine yazılmaz.

### T12 — Kalibrasyon, metrik ve sonuç kaydı

**Girdi:** dondurulmuş protokol. **İş:** benign kaynak eşiği/tie kuralı, AP/PR-AUC ayrımı, confusion matrix, FPR/recall ve alt tip destekleri; koşu kimliği, checkpoint, hata/NA durumları, tahmin ve paydalar için şema uygula. AP/ROC gibi sıralama metrikleri için kesin hesaplama bellek stratejisini belirle.

**Çıktı/kabul:** küçük bilinen fixture'larda bağlar, sabit skor, tek sınıf, sıfır payda ve NaN davranışı sınanır; kaydedilmiş tahminlerden aynı metrik yeniden üretilir. Kalibrasyon hedef FPR'si ile elde edilen FPR ayrı alanlardır. Test eşiği uyarlaması mümkün değildir.

### T13 — Ana deney

**Girdi:** T11/T12. **İş:** her dış tur ve seed için yalnız fitting cihazlarında iç AP seçimi, yeniden fit, ayrı benign kalibrasyon, tam uygun test satırlarında batch scoring. Tamamlanan koşuyu hash/ayar eşleşmesiyle atlayabilen devam mekanizması kullan.

**Çıktı/kabul:** 9×3×3=81 final model/tur/seed değerlendirme kaydı; her biri başarılı veya gerekçeli başarısız, sessiz eksilme yok. Mevcut adaylarla yaklaşık 324 iç fit + 81 final fit = 405 fit planlanır; pilot/ek analizler dahil değildir. Model, sample, eşik, skor, süre, hata ve veri/protokol hash'leri kayıtlı. Sayı bir plan hesabıdır, yapılmış deney değildir.

### T14 — Ana bilimsel sonuçlar

**Girdi:** kayıtlı skorlar. **İş:** cihaz bazlı AP, ROC-AUC, PR-AUC, precision/recall/F1, FPR ve FP/10.000 benign; alt saldırı destekleri; no-skill AP=prevalans ve always-benign referansı. H1 için seed ortalamalı cihaz bazında RF−LR AP farkı; H2 için RF FPR ve recall birlikte.

**Çıktı/kabul:** yeniden üretilebilir değerlendirme betiği/notebook, tablolar/şekiller. Dokuz cihaz eşit ağırlıklı; pooled ayrı. Ortalama/medyan/aralık ve kayıtlıysa sınırlılıklarıyla cihaz bootstrap özeti. 0,1/%1/%10 varsayımsal prevalans senaryoları açık varsayımla; banka tahmini değil. Her sayısal sonuç tahmin kaydından yeniden hesaplanır.

### T15 — Rastgele satır referansı

**Girdi:** T11'de dondurulan ayrı fit/calibration/test oranları ve duplicate politikası. **İş:** eşleşen eğitim bütçeleri, cihaz/sınıf dağılımları ve aynı metriklerle referans koşulları çalıştır.

**Çıktı/kabul:** ayrı experiment_type ve sonuç tablosu; aynı satırın roller arasında bulunması kayıtlı kurala göre kontrol edilir. Cihaz örtüşmesi açık etiketlidir; karşılaştırma tüm farkı nedensel sızıntı miktarı olarak sunmaz. Satır sırası zamansal split sayılmaz.

### T16 — Sağlamlık deneyleri

**Girdi:** kayıtlı tek-değişkenli duyarlılık matrisi ve ana koşular. **İş:** %0,1 ve %5 kaynak FPR hedefleri; alternatif kalibrasyon cihazı; 25k/100k bütçe; en uzun decay grubu çıkarma; ortak saldırı alt tipleri; tam örtüşmeleri tutma referansı.

**Çıktı/kabul:** her varyant kendi config/hash ve karşılaştırmasıyla kayıtlı; test sınırları korunur. Uygunsa eşik ve alt tip analizleri kayıtlı skorlardan türetilir; yeniden fit gerektirenler ayrı çalışır. Tüm değişkenlerin pahalı Kartezyen çarpımı varsayılmaz. Atlanan kayıtlı analiz raporda gerekçeli eksikliktir; sessizce opsiyonel sayılmaz.

### T17 — Açıklanabilirlik

**Girdi:** kayıtlı RF/LR/IF ve T11 örnekleme politikası. **İş:** RF global/lokal SHAP; yalnız fit background; açıklanan çıkış ve tolerans; LR katsayı/standartlaştırılmış katkı; IF benign referans sapmaları. Sabit özellik ailelerinde cihaz/seed kararlılığı.

**Çıktı/kabul:** `artifacts/explanations/`, örnek kimlikleri ve kararlılık tablosu. RF açıklanan çıktıyı tolerans içinde yeniden oluşturur; background test içermez. Açıklama örneklerinin seçimi geriye dönük iyi sonuç seçimine dönüşmez. IF sapmaları “SHAP” veya nedensel kanıt diye etiketlenmez.

### T18 — Mühendislik ölçümleri

**Girdi:** T05/T13 ve kayıtlı ölçüm planı. **İş:** yaklaşık %10/%50/%100 veri, cihaz kapsamı korunarak; CSV/Parquet eşdeğer sorguları, ilk koşu/ısınmış tekrarlar, ingestion, dönüşüm, fit, scoring, depolama ve peak bellek.

**Çıktı/kabul:** `reports/engineering.csv`, donanım/thread/batch/sürüm bilgisi. Eşdeğer sorgu sonuçları aynı; tekrar sayıları ve ölçüm sınırları kayıtlı. Gerçekte önbellek temizlenmediyse “cold cache” denmez. Paket yakalama/özellik çıkarma süreye dahilmiş gibi sunulmaz; tek makineden dağıtık ölçeklenme iddiası çıkarılmaz.

### T19 — Kanıt paketi

**Girdi:** T14–T18 çıktıları. **İş:** run ID→protokol/veri/model hash'i→partition→kaynak satırı→eşik→skor/etiket→açıklama zincirini tek şemada birleştir; eksik/başarısız kayıt davranışını belirle.

**Çıktı/kabul:** `artifacts/evidence/`, veri sözlüğü ve JSON/CSV dışa aktarımı. Seçilen bir tahmin ham kayda ve modeline geri izlenebilir; toplu metrik yeniden üretilebilir; açıklaması yoksa bağlantı uydurulmaz.

### T20 — Dashboard

**Girdi:** kanıt şeması. **İş:** veri envanteri, bölüm denetimi, cihaz×model sonuçları, FPR/recall, açıklamalar, mühendislik ve sınırlılıklar görünümleri. Kaydedilmiş sonuçları tüketen yerel Streamlit arayüzü.

**Çıktı/kabul:** `src/cyber_audit/dashboard/`; filtrelenen değerler kanıt kayıtlarıyla aynı; başarısız/NA durumları görünür; örnek kanıt dışa aktarımı çalışır. Sayfa açılışında model eğitimi başlatılmaz. Canlı ağ izleme/saldırı üretme yok. Ekran üzerinden temel akış kontrol edilir.

### T21 — Yeniden üretim ve kalite

**Girdi:** temiz ortam, kilitli bağımlılıklar ve kaynak manifestleri. **İş:** testler, temiz kurulum, çıktıdan metriklerin tamamını yeniden hesaplama; en az bir tam dış turu üç model/seed planıyla yeniden çalıştır; tüm ana koşuların yeniden çalıştırılması için komut ve kaynak maliyeti ver.

**Çıktı/kabul:** `reports/reproducibility.md`; yapılan ve yapılmayan yeniden koşular açık, toleranslar kayıtlı. Deterministik manifestler aynı; metrik farkları tolerans içinde. Tam 81 koşu temizden tekrarlanmadıysa böyle bir iddia yapılmaz; gereklilik/danışman talebine göre genişletilir. Dashboard→kanıt→kaynak zinciri yeniden kontrol edilir.

### T22 — Son bilimsel inceleme

**Girdi:** yöntem özeti, ana/ek sonuçlar, başarısızlıklar ve yeniden üretim kaydı. **İş:** bağımsız bir inceleme geçişiyle sızıntı, seçim yanlılığı, test sonrası değişiklik, sahte bağımsızlık, iddia/kanıt uyumu ve açıklama sınırlarını kontrol et.

**Çıktı/kabul:** `reports/final_validity_review.md`, `docs/MODEL_LIMITATIONS.md`. Kritik bulgu kapatılmadan T23 sonuçları kesinleştirmez. Olumsuz/eksik bulgular saklanmaz. Yeni ajan şart değildir; rol ve model önerisi dizindedir.

### T23 — Rapor

**29 Ekim kullanıcı geri bildirimi sonrası güncel revizyon:** Özgün BAU DOCX paketinden türetilen PROPOSAL_ORIGINAL_FORMAT_REVISED.docx güncel proposal'dır:32 sayfa, kaynak kapak/stil/kenar/section/sayfa sistemi, yazar–yıl atıf,15 kaynak, güncel bağlantılı içindekiler ve4 deney tablosu/2 şekil. Önceki genel tasarımlı16 sayfalık proposal bu dosyayla aşıldı. Kaynağın22 opak paket parçası ve cover piksel/XML eşitliği doğrulandı. revision_validation.json passed.

**29 Ekim teslim durumu:** Mevcut deneyleri birleştiren ayrı İngilizce proposal + Türkçe öz (16 sayfa, 15 kaynak) ve Türkçe genel rapor (11 sayfa) P/deliverables/2026-10-29 içinde; Word render ve tüm sayfa görsel kontrolü tamam. Özgün proposal korundu. Bu raporlama teslimi T18 tam RQ5/T01 kurumsal onay kapanışı değildir. Ayrıca PDF istenmediğinden PDF'ler QA ara çıktısıdır. Kanıt: P/reports/research_delivery/delivery_validation.json.

**Girdi:** özgün DOCX, T01 biçim koşulları, doğrulanmış literatür ve deney kayıtları. **İş:** İngilizce ana metin, Türkçe öz, RQ1–RQ5 tartışması, yöntem, sınırlılıklar, gerçek tablo/şekil/atıflar. Proposal gelecek zaman ifadelerini yalnız tamamlanan işlerde sonuç diline çevir.

**Çıktı/kabul:** ayrı yeni nihai DOCX ve istenen PDF; özgün proposal korunur. Appendix D yok, B kısa kalır. Başlık/TOC/sayfa/atıf tutarlılığı, tüm sayfaların render ve görsel kontrolü tamamlanır. Tekrarlanabilir notebook/şekiller rapor sayılarını üretir; “30 sayfa” değişmez final şartı sayılmaz.

### T24 — Proje sunumu

**29 Ekim kullanıcı geri bildirimi sonrası güncel revizyon:** PROJE_SUNUMU_YENI_TASARIM.pptx güncel sunumdur.16 slayt,10 yerel grafik,3 tablo,16 not,10 veri kitabı; kavramsal IoT kapağı, büyük bulgular ve değişken veri düzenleri. Gerçek PowerPoint görsel kontrolü ve finalizer passed. Önceki14 slaytlık sürüm geçmiş olarak korundu. Yeni bilimsel deney/eğitim yapılmadı.

**29 Ekim teslim durumu:** Altı deney ailesi ve akademik karşılıkları için 14 slaytlık PPTX hazır; 9 yerel düzenlenebilir grafik, 4 tablo, 14 kaynaklı konuşmacı notu ve çevrimdışı anlatım. Gerçek PowerPoint render ve her slayt görsel kontrolü; finalizer paket/veri/yerleşim/font/yeniden import passed. Canlı uygulama bağımlılığı olmadan sunulabilir. P/deliverables/2026-10-29/PROJE_SUNUMU_DENEYLER_VE_SONUCLAR.pptx.

**Girdi:** proposal devamı ve gösterilebilir sonuçlar/dashboard. **İş:** motivasyon, 7/1/1 şeması, sonuçlar, eşik aktarımı, mühendislik, sınırlılıklar ve demo; yaklaşık 10–12 slaytlık proje sunumu.

**Çıktı/kabul:** PPTX ve sunum konuşmacı notları; görsel kontrol tamam, bütün sayılar raporla eşleşir. Savunma belgesi hazırlanmaz. Demo bağımlılıkları ve kısa çevrimdışı yedek anlatım mevcut.

### T25 — Teslim

**Girdi:** onaylanmış final çıktılar ve T01 gereklilikleri. **İş:** README çalışma komutları, konfigürasyonlar, lisans, veri edinim yolu, model/sonuç manifestleri, rapor/sunum, sınırlılıklar, sürüm ve checksum listesi.

**Çıktı/kabul:** `release/` teslim paketi ve checklist; bağlantılar ve yeniden üretim talimatı denenmiş. Gereksiz 8 GB ham veri arşive eklenmez; veri/model paylaşım koşulları kayıtlı. Kullanıcı adına gönderim, yayınlama veya danışman onayı tamamlandı denmez.

### T26 — Kısa devir

**Girdi:** biten görevin gerçek çıktısı. **İş:** DEVAM.md'ye ID/durum, değişen dosya, kontrol komutu ve sonucu, açık risk, sıradaki tek işi yaz; bilimsel değişiklik varsa karar günlüğüne ekle.

**Çıktı/kabul:** 1 sayfaya yakın güncel özet; `tamam` yalnız kabul ölçütü sağlanınca. Uzun loglar `reports/` içinde, sohbet çıktısı kısa. Tarihsel devir belgesi güncel durum yerine kullanılmaz.

## 6. T07/T11'de kesinleştirilecek tercihler

Aşağıdakiler öneridir; bu planla dondurulmuş sayılmaz. Hedef sonuçlara göre değiştirilemez.

| Konu | Başlangıç önerisi / karar gereği | Kayıt zamanı |
|---|---|---|
| Seed | 17, 42, 2026; rol bazında deterministik RNG türetimi | T07 |
| Cihaz sırası | Yerel eşlemeyi resmî adlarla doğrula, özgün adlarda lexicographic sort | T03/T07 |
| Alternatif kalibrasyon | Ana +1 döngüsüne karşı +2 döngüsü | T07 |
| İç katlar | 7 cihazı deterministik 3 grup katına ayır; manifest sakla | T07/T08 |
| Örnekleme | Cihaz/sınıf kota hesabı, eksik kota aktarımı ve kullanılmayan kapasite açık | T07 |
| LR dönüşümü | `sign(x) * log1p(abs(x))`, yalnız fit üzerinde standardizasyon | T07 |
| IF dönüşümü | Signed-log seçeneğini gerekçelendir; performansa bakmadan tek politika seç | T07 |
| NaN/Inf, sabitler | Hata/karantina veya train-fit imputer; dtype ve sabit filtre politikası | T04/T07 |
| Hash | Özellik sırası, sayısal tür, -0/NaN temsili, eşitlik ve hash çakışması politikası | T07 |
| Eşik | Örn. `higher` kantil yöntemi; strict `>`, ties ve küçük benign n testi | T07/T12 |
| Sınıf desteği | Eğitim/kalibrasyon yetersizliğinde hata; tanımsız metrikte NA+gerekçe | T07 |
| Random-row | Örn. %60/%20/%20 stratified fit/calibration/test; kendi hijyen ve seed kuralı | T07 |
| SHAP | Fit background 100, test açıklama örneği tur/seed başına en çok 200 başlangıç önerisi; katman/kota, output, tolerans, top-k kararlılık sabitlenir | T07/T11 |
| Sağlamlık | Tek-etken değişimleri; model/tur/seed kapsamı, toplam koşu ve kaynak bütçesi açık | T07/T11 |
| Belirsizlik | Cihaz bootstrap kullanılacak mı, tekrar/seed ve sınırlılık ifadesi; satır testi yok | T07 |
| Ölçümler | %10/%50/%100 kapsamı, batch seçenekleri, örn. 3 tekrar; ilk/warm ve peak ölçüm yöntemi | T10/T11 |
| Sayısal tolerans | Serileştirme, metrik yeniden üretimi ve SHAP için ayrı tolerans | T11 |

## 7. Kaynak ve takvim

Gözlenen makine Ryzen 7 5800U (8 çekirdek/16 mantıksal işlemci), yaklaşık 16 GB RAM; disk inceleme anında yaklaşık 200 GB boş. CSV'lerin tamamını pandas'a yükleme. Chunk/Parquet, fit sınırı ve batch scoring kullan. CSV 8,14 GB; Parquet, hash indeksleri, skorlar, modeller ve geçici alan için pilotta ayrı bütçe çıkar. Sabit bir sıkıştırma oranı veya çalışma süresi vaat etme.

Proposal'daki 14 hafta, 28 Ekim'den başlanırsa yaklaşık 3 Şubat 2027'de biter. Bu nedenle Ocak teslimiyle otomatik uyumlu değildir. Aşağıdaki 12 haftalık sıkıştırılmış taslak, 19 Ocak'a kadar çalışma ve tarih uygunsa sonrasında tampon varsayar. Kesin tarih T01'de gelince yeniden düzenlenir; haftalık 8–10 saat bir varsayımdır. İnsan emeği ile otomatik deney süreleri ayrı izlenir.

| Dönem | Öncelik ve çıkış kanıtı |
|---|---|
| 28 Ekim–10 Kasım | T01–T04, T06: kaynak, ortam, gerçek envanter, literatür |
| 11–24 Kasım | T05, T07–T10: analitik katman, split/model kodu, kaynak pilotu |
| 25 Kasım–8 Aralık | T11–T14: dondurma, ana deney, ilk doğrulanmış tablolar |
| 9–22 Aralık | T15–T18: referans/sağlamlık, açıklamalar, mühendislik |
| 23 Aralık–5 Ocak | T19–T22: kanıt, dashboard, yeniden üretim, geçerlilik |
| 6–19 Ocak | T23–T25: final rapor, sunum, teslim kontrolü |

Kayma halinde önce opsiyoneller çıkarılır; ana dokuz cihaz/üç model, RQ1–RQ5, kanıt ve rapor korunur. Çekirdek kapsam değişecekse kullanıcı/danışman yönü ve protokol etkisi kayda alınır. Sonuç görüldükten sonra kapsamı iyi skora göre daraltma.

## 8. Opsiyoneller — çekirdek tamamlandıktan sonra

| ID | İş | Ajan / model / seviye | Koşul ve kabul |
|---|---|---|---|
| O01 | LOF novelty karşılaştırması | ML mühendisi / Sol / medium | T25 sonrası zaman varsa; IF ile aynı sınırlı fit/test alt kümesi, açık subset etiketi |
| O02 | Sığ autoencoder | ML mühendisi / Sol / high | T25 sonrası zaman/kaynak varsa; ayrı ön kayıt, aynı bilgi sınırı ve kanıtlar |
| O03 | Spark karşılaştırması | Performans mühendisi / Sol / medium | T25 sonrası ihtiyaç varsa; eşdeğer yerel iş yükü, tek makine ölçümünden cluster iddiası yok |

Bu plan opsiyonelleri başlatmaz. LLM/RAG, AML ve canlı güvenlik izleme bu projenin iş listesi değildir.

## 9. Az token ile devam protokolü

1. DEVAM.md ve geçerli AGENTS.md kurallarını oku. Plan içinden yalnız görev başlığını `rg` ile bul ve o kartı aç.
2. Bir oturumda bir somut çıktı hedefle. Kartın girdilerini oku; tam proposal yalnız ilgili yöntem belirsizse açılır. Devir metnini tekrar özetleme.
3. Aynı kaynak doğrulamasını yeniden yapma; kayıtlı kontrol değişiklikten etkileniyorsa veya bilgi güncel değilse yenile. Büyük veri, log ve notebook çıktısını bağlama dökme.
4. Sınırlı bir kabul kontrolü uygula; başarısızlığı dar kapsamda düzelt. Çalıştırılmayan test veya planlanan deneyi başarılı yazma.
5. T26 ile kısa devir bırak. Bağımlılığı tamamlanan sıradaki işe geçiş, kullanıcının o oturumdaki kapsamına göre yapılır.

Kopyalanabilir devam isteği:

> DEVAM.md'yi ve ilgili AGENTS.md kurallarını oku. PROJE_PLANI.md'deki sıradaki hazır görevi, kartındaki ajan/model/seviye önerisini dikkate alarak tamamla. Yalnız gerekli dosyaları aç. Model ayarını gerçekten değiştiremiyorsan bunu belirt. Kabul kontrollerini çalıştır, DEVAM.md'yi güncelle ve kısa sonuç ver.

Bu ilk oturum yalnız inceleme ve planlamayı kapsar; T00 tamamlandıktan sonra uygulama başlatılmaz.
