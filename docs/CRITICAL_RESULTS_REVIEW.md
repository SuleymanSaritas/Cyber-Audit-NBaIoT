# Yüksek başarıya eleştirel değerlendirme

28 Ekim 2026. Kullanıcının isteğiyle yerel kayıtlar ve hedefli internet araştırması incelendi. Yeni eğitim yapılmadı; ham veri, donmuş protokol ve ana sonuçlar değiştirilmedi. Bu not T06 için kısmi araştırma, T15–T17 için öneri niteliğindedir; bu görevlerin tamamlandığı anlamına gelmez.

## Ne ölçülüyor?

Buradaki yüksek oranlar optimizer learning rate değil, değerlendirme metrikleridir. AP sıralama başarısını, recall seçilmiş eşikte yakalanan saldırı payını, FPR ise meşru kayıtlarda yanlış pozitif payını gösterir. AP olasılık kalibrasyonu veya belirli eşikteki başarı garantisi değildir.

CPU referansı, önce seed ortalamaları sonra eşit cihaz ağırlıkları:

| Model | AP | Recall (%) | FPR (%) |
|---|---:|---:|---:|
| LR | 0.999940 | 99.8275 | 2.9666 |
| RF | 0.999994 | 99.9658 | 2.5269 |
| IF | 0.968532 | 30.1306 | 4.8298 |

Kaynaklar: reports/core_summary.csv, core_device_means.csv; docs/MAIN_EXPERIMENT_RESULT.md. GPU sonucu ayrı uzantıdır; CPU/GPU rakamları bu tabloda karıştırılmadı.

## Yüksek skorun olası açıklamaları ve kanıt gücü

1. **Bilinen saldırı örüntülerinin aktarımı — güçlü tasarım açıklaması.** Cihaz ayrımı var; saldırı ailesini tüm eğitim/ayar sürecinden dışlayan deney yok. Mirai/Gafgyt davranışları farklı kaynak cihazlarda görülebilir. Sonuç, gözlenmemiş cihazda bu benchmark içindeki saldırıların ayrılmasıdır; görülmemiş saldırı ailesi veya yeni ağ başarısı değildir.
2. **Özellik uzayında güçlü ayrılabilirlik — gözlemle uyumlu hipotez.** Signed-log ve eğitimde öğrenilmiş ölçekleme kullanan LR de tavana yakın. Bu, RF karmaşıklığının tek açıklama olamayacağını gösterir. Hangi özelliklerin ayrımı sağladığı ve bunların saldırı semantiği mi toplama artefaktı mı olduğu henüz ablation/SHAP ile belirlenmedi. RF'nin LR üzerindeki AP farkı yalnız yaklaşık 0.00005345.
3. **Tekrar ve bağımlılık — doğrudan yerel kanıt.** 7,062,606 kaydın 4,579,930'u ilk benzersiz vektörünün üzerindeki tekrarlardır (%64.8476). Toplam 2,482,676 benzersiz vektörün 1,871,053'ü birden fazla cihazda bulunur (%75.3644). Bu ikinci oran tüm satırların oranı değildir. Kaynak: reports/data_inventory.json; tanım src/cyber_audit/prepare.py içindeki membership hesabıyla kontrol edildi. Bu sayılar cihaz donanımlarının aynı olduğunu veya tüm tekrarların saldırı olduğunu kanıtlamaz. Sınıf/alt tip bazında tekrar ve etiket çelişkisi dökümü bu oturumda yapılmadı.
4. **Doğrudan kopya sızıntısı için önlemler var.** Mevcut doğrulama 81 dış koşu ve 81 iç fold için cihaz/hash ayrılığını doğruluyor. Fit havuzundaki satırların dış koşula göre %40.28–72.34'ü kalibrasyon/test özellik vektörleriyle örtüştüğü için dışlanmış; bunlar örneklenen 25k içinden çıkarılan oranlar değildir. Test korunmuş. Ancak eşit olmayan yakın vektörler, ilişkili pencereler ve ortak laboratuvar koşulları bu kontrolle ortadan kalkmaz. Test özellik hash erişimi açıkça açıklanan mekanik temizliktir. Kaynaklar: reports/verification.json, partition_exclusions.csv, config/protocol_v1.json.
5. **Saldırı ağırlıklı test — metrik yorumu için önemli.** Saldırı oranı havuzda %92.1285, eşit cihaz ortalamasında %91.7500; cihazlarda %84.05–98.43. Bilgisiz sabit skorlu sıralamanın AP referansı bu prevalanstır. Dolayısıyla IF AP=0.9685 tek başına güçlü eşik başarısı değildir. RF/LR'nin tavana yakın ROC-AUC ve recall'ı nedeniyle sınıf dengesizliği onların tüm başarısını açıklamaz. Kaynak: reports/baseline_reference.csv.

## Cihazlar benzer mi?

Veri setinde farklı tür cihazlar ve aynı markanın farklı modelleri var. Temsil edilen trafik kalıpları arasında doğrudan tam vektör ortaklığı var; buna karşılık meşru trafik dağılımlarının eşdeğerliği gösterilmiş değil. RF FPR, Provision PT-838 kamerada %9.5986, SimpleHome XCS7-1002 kamerada %5.9397. LR aynı SimpleHome cihazda %17.0992. Bu heterojenlik, eşik aktarımının ciddi sorun olduğunu gösterir; tek başına sorunun nedenini ayırmaz.

Meidan ve arkadaşları (2018), IoT'nin sınırlı işlevlerinin öngörülebilir trafik üretebileceğini tartışır; 115 istatistiğin beş geçmiş penceresinden çıkarıldığını açıklar. Bu yüzden milyonlarca satırı bağımsız deney tekrarı saymamak gerekir. Dokuz cihaz ve üç seed, 27 bağımsız ağ ortamı değildir.

## Operasyonel sınır ve mevcut geliştirme sinyali

RF'nin eşit cihaz ortalama FPR'si, aynı oranın uygulanacağı varsayımsal 10,000 benign kayıtta yaklaşık 253 yanlış işaretlemeye karşılık gelir. Bunlar bağımsız olay/uyarı veya günlük alarm sayısı değildir.

Daha somut senaryo: cihaz 6 RF'nin seed-ortalama recall=0.9998519275 ve FPR=0.0959863573 değerleri sabit kalsa, saldırı prevalansı %1 olduğunda precision yaklaşık %9.52 olur. Formül: TPR*p / (TPR*p + FPR*(1-p)). Bu gerçek saha tahmini değildir; koşullu oranları değiştirmeyen bir prevalans senaryosudur. Kaynak: core_device_means.csv ve prevalence_scenarios.csv yaklaşımı.

Kayıtlı kaynak-eşik duyarlılığı, seed ve cihazlara eşit ağırlıkla:

| RF kaynak FPR hedefi (%) | Test recall (%) | Test FPR (%) |
|---|---:|---:|
| 0.1 | 99.95 | 0.64 |
| 1 (ana deney) | 99.97 | 2.53 |
| 5 | 99.99 | 10.33 |

Kaynak: reports/threshold_sensitivity.csv ve core_summary.csv. Bu sonuçlar kaynak eşik hedefinin yeni cihazda garanti olmadığını gösterir. Test sonuçları görüldükten sonra daha iyi görünen eşik ana protokolün yerine geçirilmez.

GPU 25k→100k RF uzantısında recall yalnız +0.005733 yüzde puan artarken FPR +1.264533 yüzde puan arttı. Daha çok eğitim satırı bu deneyde otomatik kalite artışı sağlamadı; bu, veri miktarının genel olarak zararlı olduğu anlamına gelmez. Kaynak: reports/colab_gpu/training_budget_changes.csv.

## Önerilen geliştirmeler

1. **Önce kayıtlı T15 referansı:** aynı bütçe ve açık duplicate politikasıyla random-row karşılaştırması. Tavana yakın AP nedeniyle büyük fark çıkmayabilir; recall/FPR, dışlanan satırlar ve cihaz karışımı da raporlanmalı. Farkın tamamına nedensel sızıntı denmemeli.
2. **T16 önceliği eşik taşınabilirliği:** kayıtlı alternatif kalibrasyon cihazı ve kaynak FPR hedefleri. Ana test sonuçları korunmalı; yeni varyantlar ayrı config/hash altında, test etiketleriyle eşik seçmeden yürütülmeli. Mevcut duyarlılık tablosu bu görevin yalnız bir kısmıdır.
3. **Tekrar etkisini betimleme:** cihaz × sınıf/alt tip bazında tam tekrarlar, etiket çelişkileri, cihaz çifti ortaklık matrisi. Ardından aynı test tahminleri üzerinde cihaz içi benzersiz vektörlere eşit ağırlıklı ikincil metrik; özgün test kayıtları silinmez. Bu tanı analizi de yakın tekrar/bağımlılığı tümüyle çözmez.
4. **T16/T17 özellik denetimi:** en uzun decay grubunu çıkarma, özellik aileleriyle kaynakta seçilmiş küçük modeller, LR katkıları ve RF SHAP kararlılığı. Çok az özellik aynı başarıyı sağlarsa kolay ayrım hipotezi güçlenir; bu tek başına artefakt veya sızıntı kanıtı olmaz. Görselleştirme tek başına nedensellik sağlamaz.
5. **Yeni keşifsel uzantı:** ilişkili marka/modelleri birlikte dışlama; Mirai/Gafgyt ailelerini ve ardından alt tipleri tüm fit/ayar aşamasından dışlama. Bunlar donmuş protokolde tamamlanmış işler değildir. Etiket dağılımı ve veri yeterliliği kontrol edilip ayrı protokol hazırlanmalı; sonuç ne olursa olsun gerçek zero-day kanıtı diye sunulmamalı.

Yeni eğitimler kullanıcı talimatıyla cuDF/CuPy/cuML GPU yolunda yapılmalı; sessiz CPU estimator fallback olmamalı. Yeni dış veri edinimi veya yeniden kaynak eşleme önerilen mevcut adımların parçası değildir. Bağımsız ağ/zaman doğrulaması bulunmadığı için dış geçerlilik sınırlılığı korunur; satır sırası gerçek zaman damgası yerine kullanılmaz.

## Akademik yorum

Savunulabilir ifade: “Bu laboratuvar benchmark'ında bilinen saldırı davranışları, eğitimde yer almayan cihazlarda çok yüksek sıralama başarısıyla ayırt edilmiştir; buna karşılık kaynakta seçilen eşiğin yeni cihazlarda yanlış pozitif kontrolü sınırlıdır.” Yüksek skordan genel IoT güvenliği, banka uygulanabilirliği veya yeni saldırı tespiti çıkarılamaz. Projenin katkısı, skor yarışından çok başarı sınırlarını ve kanıt zincirini göstermekte güçlenir.

Literatür erişimi ve protokol farkları: LITERATURE_MATRIX.md. İnternet incelemesi yerel Kaggle kopyasının doğrulanması veya yeniden indirilmesi değildir.
