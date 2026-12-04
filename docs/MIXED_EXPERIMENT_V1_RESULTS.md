# Bağımsız karma veri GPU deneyi — v1

29 Ekim 2026. Kullanıcının isteğiyle eski modeller korunarak ayrı18 yeni model eğitildi.216 koşul kaydı doğrulandı. Eski artifact dosyalarının 3271 tanesi SHA256/byte kontrolünde değişmeden kaldı.

## Deney düzeni

Kaynak fold1, üç seed ve LR/RF/IF; toplam25k eğitim satırı/model. Karma eğitim ailesi kotası8334N-BaIoT +8333IoT-23 +8333Kitsune; LR/RF aynı satırlar ve aile içinde yaklaşık eşit sınıf, IF yalnız normal trafik. Parametreler eski kaynak seçimine göre sabit; yeni hiperparametre taraması veya iyi görünen model/kalibratör seçimi yok. GPU cuML/CuPy/cuDF, estimator CPU fallback yok. Yeni eğitimler artifacts/mixed_experiment_v1/gpu altında; eski modellerin yerine geçirilmedi.

A: Hue/Hakai/Fuzzing eğitim; Echo normal kalibrasyon; Torii/Mirai/OS Scan test. B: Echo/Mirai/OS Scan eğitim; Hue normal kalibrasyon; Hakai/Torii/Fuzzing test. N-BaIoT cihaz3..9 eğitim, cihaz2 normal kalibrasyon, cihaz1 her iki senaryoda test. İki senaryo ayrı keşifsel paneldir, bağımsız ağ tekrarı değildir.

Her test yakalamasından sabit seed2701 ile uniform en fazla100k satır seçildi; aynı örnek bütün modeller/seed/koşullarda korunur. Bilinmeyen etiketler skorlanır, metrik paydasından çıkarılır. Bu sonuçlar tam yakalama metrikleri değildir. Önceki dış veri/etiket ve legacy feature artefaktı sınırları devam eder. İlk dış sonuçlar görüldüğü için yeni kör dış doğrulama iddiası yok.

Orijinal float64 hash ile tüm kalibrasyon/test yakalamaları fittingden ayrıldı, kalibrasyonun tüm testlerle tam ortaklığı dışlandı. Bu disclosed test-feature access kontrolüdür; yakın tekrar ve ortak capture etkilerini ortadan kaldırmaz. Cihaz/yakalama kimliği predictor değildir.

Karşılaştırma: eski9 donmuş25kGPU model ve kendi orijinal kaynak eşikleri; yeni karma model için source_only ve pooled_benign eşikleri ayrı. Yeni kalibrasyon her alanda en fazla10k bilinen normal satırdır; orijinal referans tam13113 kaynak normal satır kullanmıştı. Bu fark nedeniyle baseline→mixed değişimi yalnız eğitim kompozisyonunun nedensel etkisi sayılmaz. Pooled eşik ayrıca dış normal etiket erişimi kullanır. Higher%99 ve strict > sabit. Kaynak eğitimden öğrenilen LR dönüşümü yeni karma fit içinde yalnız eğitimden öğrenilir.

## Dış test yakalamaları — eşit yakalama ortalaması

| Senaryo | Koşul | Eşik | Model | AP | Recall % | FPR % |
|---|---|---|---|---:|---:|---:|
| A | mixed | pooled_benign | IF | 0.77213 | 1.18 | 2.61 |
| A | mixed | pooled_benign | LR | 0.70897 | 44.57 | 22.38 |
| A | mixed | pooled_benign | RF | 0.63609 | 34.24 | 6.59 |
| A | mixed | source_only | IF | 0.77213 | 27.13 | 28.07 |
| A | mixed | source_only | LR | 0.70897 | 43.53 | 20.25 |
| A | mixed | source_only | RF | 0.63609 | 59.04 | 47.37 |
| A | reference | original_source | IF | 0.58791 | 35.75 | 61.13 |
| A | reference | original_source | LR | 0.65569 | 57.28 | 43.24 |
| A | reference | original_source | RF | 0.74448 | 68.35 | 65.77 |
| B | mixed | pooled_benign | IF | 0.57192 | 0.02 | 0.00 |
| B | mixed | pooled_benign | LR | 0.56807 | 1.82 | 2.62 |
| B | mixed | pooled_benign | RF | 0.67596 | 16.01 | 3.52 |
| B | mixed | source_only | IF | 0.57192 | 0.02 | 0.00 |
| B | mixed | source_only | LR | 0.56807 | 7.84 | 3.16 |
| B | mixed | source_only | RF | 0.67596 | 29.46 | 4.63 |
| B | reference | original_source | IF | 0.57273 | 33.27 | 33.28 |
| B | reference | original_source | LR | 0.42437 | 22.05 | 34.57 |
| B | reference | original_source | RF | 0.71780 | 68.19 | 37.30 |

## Eski kaynak cihazında korunan başarı — seed ortalaması

| Senaryo | Koşul | Eşik | Model | AP | Recall % | FPR % |
|---|---|---|---|---:|---:|---:|
| A | mixed | pooled_benign | IF | 0.99948 | 0.00 | 0.02 |
| A | mixed | pooled_benign | LR | 0.99997 | 96.26 | 0.27 |
| A | mixed | pooled_benign | RF | 1.00000 | 99.75 | 0.03 |
| A | mixed | source_only | IF | 0.99948 | 0.02 | 0.06 |
| A | mixed | source_only | LR | 0.99997 | 95.62 | 0.21 |
| A | mixed | source_only | RF | 1.00000 | 99.99 | 0.47 |
| A | reference | original_source | IF | 0.99988 | 27.93 | 0.04 |
| A | reference | original_source | LR | 0.99999 | 99.92 | 0.39 |
| A | reference | original_source | RF | 1.00000 | 100.00 | 0.52 |
| B | mixed | pooled_benign | IF | 0.99904 | 0.00 | 0.03 |
| B | mixed | pooled_benign | LR | 0.99981 | 97.88 | 1.30 |
| B | mixed | pooled_benign | RF | 1.00000 | 99.96 | 0.19 |
| B | mixed | source_only | IF | 0.99904 | 0.00 | 0.05 |
| B | mixed | source_only | LR | 0.99981 | 98.38 | 1.86 |
| B | mixed | source_only | RF | 1.00000 | 99.98 | 0.86 |
| B | reference | original_source | IF | 0.99988 | 27.93 | 0.04 |
| B | reference | original_source | LR | 0.99999 | 99.92 | 0.39 |
| B | reference | original_source | RF | 1.00000 | 100.00 | 0.52 |

## Kanıt ve yorum sınırı

216/216 saved-score metrik hesabı1e-12 toleransta geçti;18/18 yeni model aynı50k partide yeniden yüklendi. Kalibrasyon eşikleri sıralı skorlarla bağımsız yeniden oluşturuldu. Eski bütün kayıtlı artifact dosyaları değişmeden kaldı. Ayrı dizin deneysel bağımsızlık sağlar; veri kaynaklarının istatistiksel bağımsızlığını veya yeni ortamlara evrensel genellemeyi kanıtlamaz.

Eldeki iki benign-only dış capture Hue/Echo bu senaryolarda eğitim veya kalibrasyon rolündedir; üçüncü bağımsız benign-only dış capture test edilmedi. Dış FPR, testte kalan saldırılı yakalamalardaki destek kontrollü normal paketlerden hesaplanır. Dolayısıyla Echo gibi tamamen normal yeni bir cihazda iyileşme kanıtlanmış sayılmaz. Bunun için kullanılmamış ayrı normal capture gerekir.

Yeni veride iyileşme, eski cihazdaki bozulma, FPR ve recall birlikte değerlendirilmelidir. Dış testler yalnız üç capture/senaryo ve tek kaynak fold içerir; saldırı prevalansı ve bilinen etiket kapsamı AP yorumunda önemlidir. Tam capture tabloları capture_means.csv,216 kayıt runs.csv; bölümler split_verification.json, eski korunma preservation_verification.json, modeller ve GPU logları bu deney klasöründedir. Ana akademik rapor ve eski sonuçlar bu deneyle değiştirilmedi.


<!-- MIXED_CONCLUSION_BEGIN -->
## Sonuçların değerlendirmesi

Eski eğitilmiş hal korundu:3.271 artifact dosyasının tamamı başlangıç SHA256/byte kaydıyla aynı.18 yeni model yalnız ayrı mixed_experiment_v1/gpu dizinindedir. Bu çalışma eski modelin yerine geçirilmedi. Colab T4 sonuçlar indirildikten sonra kapatıldı; aktif atama0, kullanım0,00birim/saat.

RF dış-test ortalamaları A panelinde eski recall/FPR%68,35/%65,77; karma source_only%59,04/%47,37; karma pooled_benign%34,24/%6,59 oldu. B panelinde eski%68,19/%37,30; karma source_only%29,46/%4,63; karma pooled_benign%16,01/%3,52. Her panel3 dış capture eşit ağırlığıdır, üç seed capture içinde ortalanır. Paneller farklı hedefleri içerir; birbirlerine üstünlük testi değildir.

Yanlış alarmı azaltmak tek başına yeterli düzelme sağlamadı; saldırı yakalama kaybı büyük. RF dış AP de A panelinde0,74448→0,63609 ve B panelinde0,71780→0,67596 oldu. LR AP yükseldi (A0,65569→0,70897; B0,42437→0,56807), fakat seçili eşikte recall/FPR dengesi otomatik düzelmedi. IF normal eğitimin kapsamına duyarlı ve sabit eşikte çok düşük recall üretti. Bu pilotta evrensel kazanan veya çözüldü iddiası yoktur.

Eski N-BaIoT cihaz1 test örneğinde karma source_only RF recall A%99,99/B%99,98; FPR A%0,47/B%0,86. Sabit referans aynı örnekte yaklaşık%100 recall/%0,52FPR. Bu, tek kaynak cihazı ve100k örnek için sınırlı korunum bulgusudur; tüm dokuz cihazda korunum ölçülmedi.

Bu v1 eski kaynakta seçilmiş ayarları ve25k toplam eğitim bütçesini kullanır. Karma modelde N-BaIoT payı8334'e iner; daha fazla veriyi daha büyük toplam bütçeyle ekleme deneyi değildir. Yeni dağılıma uygun kaynak içi grup seçimi, yeni bağımsız normal capture ve özellik artefaktları ayrı araştırma gerektirir. Bu sonuç bütün karma eğitim stratejilerinin başarısız olduğunu göstermez. Görülen test sonuçlarına göre bu oturumda yeniden ayar/örnek/kalibratör seçimi yapılmadı.

İlk çalıştırma eksik seed çağrısıyla ilk yeni fit öncesi durdu; ilk hata logu korundu, çağrı düzeltildi. Son216 kayıt ve18 fit tam doğrulandı;18 model reload eşleşmesi maksimum skor farkı0. Son logda LR line-search/convergence veya Traceback eşleşmesi yok; eski referans model yüklemesinin Treelite sürüm uyarıları korunur. Mevcut yöntem testleri6 passed.

Kalıcı yerel notebook: notebooks/mixed_experiment_v1.ipynb. Colab'a notebook olarak açılıp Drive'a kopyası kaydedilebilir; Google Drive'a otomatik kaydedilmedi. Notebook kod hücreleri sözdizimi kontrolünden geçti; gerçek CLI çalıştırması ve çıktı kanıtları rapor klasöründedir. Grafik: reports/mixed_experiment_v1/mixed_rf_operating_points.png.
<!-- MIXED_CONCLUSION_END -->
