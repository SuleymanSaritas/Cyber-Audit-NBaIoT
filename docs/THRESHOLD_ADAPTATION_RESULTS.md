# Ayrı normal trafikle eşik uyarlaması

29 Ekim 2026. Kullanıcının ilk adım isteği tamamlandı; karma veriyle yeniden eğitim yapılmadı. 36 eşik ve 216 eşleştirilmiş koşul doğrulandı.

## Tasarım ve sınırlar

Sabit kaynak fold device_1, üç seed, LR/RF/IF ve mevcut CPU/GPU modellerinin doğrulanmış skorları kullanıldı. İki ayrı senaryo: yalnız Hue normal trafiğiyle eşik belirleme ve yalnız Echo normal trafiğiyle eşik belirleme. Her senaryo diğer altı tam yakalamada test edilir. Kendi kalibrasyon yakalaması kendi testine girmez. Daha iyi görünen kalibrasyon sonradan seçilmez. Hue/Echo farklı cihaz/yakalamalardır; bu, aynı cihazdan yeni normal trafik edinmenin tam karşılığı değildir.

Yalnız destek kontrollü y=0 kayıtları kullanılır; Hue16.747 ve Echo396.638 normal paket. Belirsiz etiketler kalibrasyona katılmaz. Eşik, sıralı skorların ceil(0,99×(n−1)) konumudur (higher); karar strict >. Hedef saldırı etiketleri eşik seçimine girmez. İstatistikler, ölçekleyici ve model ağırlıkları sabittir. Yeni fit0, yeni inference0; Colab açılmadı. GPU skorları cuML deneyinden gelir, yerel CPU yalnız eşik/metrik hesaplar.

Bu deney ilk dış sonuçlar görüldükten sonra tasarlandı. Önceki kaynak-only sıfır uyarlama deneyi korunur; yeni koşul etiketli normal trafik erişimi kullanan keşifsel uyarlamadır. AP/ROC sıralaması değişmez; yalnız karar noktası değişir. Kalibrasyondaki en fazla%1 yanlış alarm test ortamı garantisi değildir. Satır/seed sayıları bağımsız ağ sayısı sayılmaz. Aynı test paketleri iki senaryoda tekrarlandığı için216 koşul bağımsız216 deney değildir.

## RF karşılaştırması — üç seed ortalaması

| Eşik normal kaynağı | Test | Backend | Önce recall % | Sonra recall % | Önce FPR % | Sonra FPR % |
|---|---|---|---:|---:|---:|---:|
| Hue | Echo | cpu | NA | NA | 96.47 | 94.10 |
| Hue | Torii | cpu | 52.48 | 8.61 | 15.27 | 1.56 |
| Hue | Mirai | cpu | 74.33 | 73.26 | 86.19 | 83.14 |
| Hue | Hakai | cpu | 81.88 | 13.66 | 7.00 | 0.30 |
| Hue | Fuzzing | cpu | 99.98 | 99.84 | 100.00 | 99.93 |
| Hue | OS Scan | cpu | 99.93 | 99.84 | 99.99 | 99.92 |
| Echo | Hue | cpu | NA | NA | 9.90 | 0.00 |
| Echo | Torii | cpu | 52.48 | 0.00 | 15.27 | 0.00 |
| Echo | Mirai | cpu | 74.33 | 52.83 | 86.19 | 53.23 |
| Echo | Hakai | cpu | 81.88 | 0.00 | 7.00 | 0.00 |
| Echo | Fuzzing | cpu | 99.98 | 0.03 | 100.00 | 0.04 |
| Echo | OS Scan | cpu | 99.93 | 98.63 | 99.99 | 3.98 |
| Hue | Echo | gpu | NA | NA | 96.70 | 92.29 |
| Hue | Torii | gpu | 31.04 | 0.05 | 10.91 | 0.83 |
| Hue | Mirai | gpu | 73.95 | 73.15 | 86.30 | 82.85 |
| Hue | Hakai | gpu | 73.53 | 6.09 | 0.98 | 0.06 |
| Hue | Fuzzing | gpu | 100.00 | 99.17 | 100.00 | 99.94 |
| Hue | OS Scan | gpu | 99.93 | 99.84 | 100.00 | 99.91 |
| Echo | Hue | gpu | NA | NA | 8.28 | 0.00 |
| Echo | Torii | gpu | 31.04 | 0.00 | 10.91 | 0.00 |
| Echo | Mirai | gpu | 73.95 | 71.32 | 86.30 | 78.34 |
| Echo | Hakai | gpu | 73.53 | 0.00 | 0.98 | 0.00 |
| Echo | Fuzzing | gpu | 100.00 | 0.12 | 100.00 | 0.10 |
| Echo | OS Scan | gpu | 99.93 | 99.13 | 100.00 | 4.02 |

## Bütün modeller — betimsel yakalama ortalamaları

Her senaryoda6 test yakalaması eşit ağırlıklıdır; recall yalnız saldırı içeren5 yakalamada tanımlıdır. Bu iki farklı test panelinin ortalaması kalibratörler arası üstünlük testi değildir. Tam LR/RF/IF yakalama sonuçları capture_means.csv içindedir.

| Kalibrasyon | Backend | Model | Önce recall % | Sonra recall % | Önce FPR % | Sonra FPR % |
|---|---|---|---:|---:|---:|---:|
| Hue | cpu | IF | 42.62 | 29.17 | 63.52 | 57.07 |
| Hue | cpu | LR | 49.09 | 52.20 | 53.89 | 54.73 |
| Hue | cpu | RF | 81.72 | 59.04 | 67.49 | 63.16 |
| Echo | cpu | IF | 42.62 | 0.94 | 47.61 | 1.64 |
| Echo | cpu | LR | 49.09 | 10.70 | 38.96 | 0.33 |
| Echo | cpu | RF | 81.72 | 30.30 | 53.06 | 9.54 |
| Hue | gpu | IF | 41.42 | 28.03 | 63.46 | 57.67 |
| Hue | gpu | LR | 47.60 | 51.33 | 52.59 | 53.87 |
| Hue | gpu | RF | 75.69 | 55.66 | 65.82 | 62.65 |
| Echo | gpu | IF | 41.42 | 0.36 | 47.56 | 0.07 |
| Echo | gpu | LR | 47.60 | 10.68 | 37.68 | 0.33 |
| Echo | gpu | RF | 75.69 | 34.11 | 51.08 | 13.74 |

## Etiket ve eşik sınırları

Torii etiket kapsamı%45,89, Mirai%68,77; oranlar yalnız destek kontrollü bilinen etiket alt kümesinde. Kaynak ve hedef özellik sözleşmesi önceki20.000 paket fixture ile sınanmıştır; her protokolün veya özgün N-BaIoT PCAP üretiminin evrensel doğrulaması değildir. Legacy jitter epoch artefaktı ve veri toplama farkları devam eder.

RF gibi sınırlı skor üreten modellerde higher yüzdelik en yüksek skora ulaşabilir. Strict > ile hiçbir paket alarm üretmeyebilir; FPR düşüşünü recall ve eşik bağları olmadan başarı saymak hatalıdır. thresholds.csv maksimum skor ve eşikte bağlı kalibrasyon paketlerini kaydeder.

Kanıt: config/external_threshold_adaptation_v1.json; artifacts/threshold_adaptation thresholds/conditions/input_manifest.json; reports/threshold_adaptation verification/thresholds/paired_conditions/capture_means/descriptive_macro. Orijinal skorlar kopyalanmadı veya değiştirilmedi; referansları ve126 SHA-256 kaydı korunur.

## Bulguların yorumu

Echo normal trafiğiyle kalibrasyon, RF yanlış alarmlarını belirgin azaltırken saldırı yakalamayı da düşürdü. CPU RF için kendi6 yakalamalı panelinde ortalama FPR%53,06→%9,54; saldırı içeren5 yakalamada recall%81,72→%30,30. GPU RF için FPR%51,08→%13,74; recall%75,69→%34,11. Bu, tek başına başarılı bir düzeltme değildir.

Aynı Echo kalibrasyonuyla Hakai ve Torii bilinen saldırılarında RF recall her iki backend için%0 oldu. Kitsune Fuzzing recall CPU yaklaşık%99,98→%0,03, GPU yaklaşık%100→%0,12. Eşik yükselmesi bazı hatalı alarmlarla birlikte gerçek saldırıları da bastırıyor.

Hue normal trafiğiyle kalibrasyon RF panelinde daha az FPR değişimi yarattı: CPU%67,49→%63,16 ve GPU%65,82→%62,65. Recall ise CPU%81,72→%59,04 ve GPU%75,69→%55,66 oldu. İki senaryonun test panelleri farklıdır; bu ortalamalarla birini evrensel olarak daha iyi seçmiyoruz.

Bu sınırlı çalışmada yalnız ayrı normal yakalamadan eşik aktarmak dengeli dış performans sağlamadı. Modelin normal/saldırı sıralaması ve farklı trafik dağılımları da incelenmeli. Bu sonuç bütün olası aynı-cihaz kalibrasyonlarının başarısız olduğunu kanıtlamaz. Yarın düşünülen karma veriyle eğitim ayrı deney olarak ele alınmalı; mevcut kaynak-only ve bu uyarlama referansları korunmalı, veri ayrımı eğitimden önce cihaz/yakalama bazında sabitlenmelidir.
