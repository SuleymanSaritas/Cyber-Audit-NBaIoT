# Mevcut veri geliştirmeleri — sonuç ve sınırlar

28 Ekim 2026. Ana CPU protokolü ve 81 koşu korundu. Yeni eğitimler T4 üzerinde cuML ile, yerel tanı ve açıklamalar kayıtlı CPU modelleriyle yapıldı. Yeni dış veri eklenmedi.

## GPU karşılaştırması

Seed ortalaması cihaz içinde; ardından eşit cihaz ağırlığı. Aile dışlama deneylerinde yalnız ilgili aileyi içeren cihazlar yer alır. Random-row satırları tam test cihazı deneyleriyle aynı gözlemler değildir; farkın tamamı sızıntı etkisi sayılmaz.

| Koşul | Model | AP | Recall % | FPR % |
|---|---|---:|---:|---:|
| alternate_calibration | IF | 0.973830 | 26.4578 | 3.0733 |
| alternate_calibration | LR | 0.999941 | 97.5471 | 2.9113 |
| alternate_calibration | RF | 0.999989 | 99.9808 | 5.2376 |
| gpu_baseline | IF | 0.967532 | 29.5604 | 4.8829 |
| gpu_baseline | LR | 0.999950 | 99.8140 | 3.0859 |
| gpu_baseline | RF | 0.999992 | 99.9691 | 2.4940 |
| holdout_gafgyt | IF | 0.924033 | 14.8433 | 4.8829 |
| holdout_gafgyt | LR | 0.997921 | 82.5867 | 2.3169 |
| holdout_gafgyt | RF | 0.998426 | 83.1079 | 1.8370 |
| holdout_mirai | IF | 0.974181 | 49.0737 | 6.2756 |
| holdout_mirai | LR | 0.962614 | 55.0548 | 2.2818 |
| holdout_mirai | RF | 0.999584 | 97.3165 | 5.7919 |
| no_longest | IF | 0.963913 | 29.0562 | 4.3537 |
| no_longest | LR | 0.999919 | 99.7467 | 2.4398 |
| no_longest | RF | 0.999990 | 99.9449 | 3.0463 |
| random_row | IF | 0.983546 | 6.7140 | 0.8493 |
| random_row | LR | 0.999984 | 99.9726 | 1.3769 |
| random_row | RF | 0.999996 | 99.9916 | 1.1527 |
| retain_overlap | IF | 0.967401 | 29.2644 | 4.6064 |
| retain_overlap | LR | 0.999952 | 99.9070 | 1.7661 |
| retain_overlap | RF | 0.999997 | 99.9828 | 2.8161 |

### Aynı test ailesi üzerindeki RF karşılaştırması

| Test ailesi | Aileyi gören ana GPU RF recall % | Aile dışlanan RF recall % |
|---|---:|---:|
| mirai | 99.9995 | 97.3165 |
| gafgyt | 99.9554 | 83.1079 |

Bu tabloda test satırları eşleştirilmiştir; yine de aile dışlama sabit C/depth kullanırken ana model kaynak içi seçilmiş ayarlar kullanır. Fark yalnız eğitim ailesinin nedensel etkisi olarak yorumlanmaz.

## Bulguların yorumu

1. Kalibrasyon taşınabilirliği zayıf: RF FPR %2.494 düzeyinden alternatif kalibrasyonda %5.238 düzeyine çıktı. Bu varyant eğitim cihazı kümesini ve kaynak içi model seçimini de değiştirir; fark yalnız eşik cihazının nedensel etkisi değildir.
2. En uzun decay grubunu çıkarmak bu RF ayarlarında iyileşme göstermedi: recall %99.945, FPR %3.046. Daha az özellik otomatik kalite artışı sağlamadı; bunu tüm özellik seçimi yöntemlerine genellemek doğru olmaz.
3. Eğitimde bulunmayan saldırı ailesi daha zor: RF Gafgyt dışlamada %83.11, Mirai dışlamada %97.32 recall verdi. LR Mirai dışlamada %55.05 düzeyinde kaldı. Ana deneydeki tavana yakın LR/RF eşitliği bu daha zor koşulda korunmadı. Bu aile düzeyinde keşifsel aktarım testidir, gerçek zero-day kanıtı değildir.
4. Random-row RF recall %99.992, FPR %1.153. Aynı cihazların eğitim/testte görülmesi ve çok cihazlı benign kalibrasyon daha kolay bir koşul oluşturabilir. AP zaten tavana yakın olduğundan sadece AP farkı bu ayrımı yeterince göstermez; tüm fark sızıntı miktarı değildir.
5. Tam örtüşmeleri tutan RF referansında AP 0.999997, FPR %2.816. Örtüşme temizliğinin etkisi her metrikte aynı yönde değildir; test örneği tekrarlarının ağırlığını ayrıca incelemek gerekir.
6. Mevcut veride en güçlü sonraki bilimsel katkı kalibrasyon sınırlarını göstermek ve ayrı bir dış veri pilotuyla ortam değişimini test etmektir. Testte daha iyi görünen eşik veya model ana protokolün yerine geçirilmez.

## Tasarım ve doğrulama

- 468 koşul kaydı: en uzun decay grubunu çıkarma (81), alternatif kalibrasyon (81), tam örtüşmeleri tutma (81), Mirai dışlama (63), Gafgyt dışlama (81), random-row cihaz sonuçları (81). Random-row aynı seed/model için aynı örnekleri ve parametreleri kullanır; dokuz kayıt bağımsız deney replikası değildir.
- Alternatif kalibrasyon offset=2 için üç iç cihaz-grup katında yalnız kaynak cihazlarda yeni hiperparametre seçimi. Diğer kayıtlı varyantlarda kaynakta seçilen eski ayarlar sabit; yeni nested model araması iddiası yok.
- Aile dışlamada C=0.1 / RF depth=12 baştan sabit: dışlanan aile eski hiperparametre seçimi üzerinden geri sızdırılmaz. IF yalnız benign kullanır; IF için aile dışlama yeni eğitim bilgisi avantajı yaratmaz.
- Random-row ilk ataması %60/%20/%20; ardından test korunarak diğer rollerden tam vektör örtüşmeleri çıkarılır. Son kullanılabilir havuz oranları ilk atama oranlarıyla aynı değildir. Benign kalibrasyon çok cihazlıdır; fark yalnız split etkisini izole etmez.
- %0.1/%1/%5 kaynak eşikleri ve benzersiz vektör metrikleri kayıtlı skorlardan yeniden hesaplandı; ana eşik değiştirilmedi.
- GPU metrikleri yerelde sklearn ile 1e-12 toleransta yeniden oluşturuldu. Gerçek örnek kimlikleri, cihaz/hash ayrılığı, IF benign-only ve dışlanan saldırı ailesinin eğitimde bulunmaması kontrol edildi.
- Treelite sürüm uyumluluk uyarıları loglarda korundu. Altı varyanttan cihaz1/seed17 için 18 model, eşleşen 50k çıkarım partisiyle yeniden yüklendi ve skor kontrolünü geçti. Bu bütün modellerin her parti boyutunda ayrı test edildiği iddiası değildir.

## Tekrar ve açıklama analizi

7,062,606 satırda 2,482,676 benzersiz vektör; 4,579,930 tekrar. İkili etiket çelişkisi olan vektör sayısı 0. Alt tip dökümü duplicates_by_subtype.csv, cihaz çifti ortaklığı device_vector_overlap.csv içinde.
Cihaz içi tekrar toplamı yalnız 157,779 satır (%2.234). Global %64.85 tekrarın büyük kısmı cihazlar arası ortaklıktır; bunu tamamen ardışık pencere tekrarı diye yorumlamak doğru değildir.
Sınıf bazında yalnız 3 benign benzersiz vektör çok cihazlıdır; saldırıda bu sayı 1,871,050. Yüksek ortaklık normal cihaz davranışlarının genel benzerliğinden çok saldırı vektörlerinde yoğunlaşır. Ayrıntı: duplicates_by_binary_label.csv ve docs/LOCAL_DATA_DIAGNOSTICS.md.

81 kayıtlı CPU modelinde 128 sabit uniform test örneği açıklandı. RF path-dependent TreeSHAP eğitim yaprak sayımlarını referans alır; LR katkıları logit uzayında yeniden oluşturulur; IF için yalnız benign referans sapması raporlanır, SHAP iddiası yok.
İlk interventional RF açıklaması 1e-5 yeniden oluşturma kontrolünü geçmedi (cihaz 1/seed17 azami fark 2.57e-4); bu sonuç kullanılmadı. Eğitim yaprak sayımlarına dayanan yöntemle kontrol yeniden yapıldı. SHAP/katsayılar nedensel kanıt değildir. Açıklama örnekleri iyi sonuçlara göre seçilmedi.
Özellik ailesi katkıları, üye özelliklerin ortalama mutlak katkılarının toplamıdır; aileler farklı sayıda ve ilişkili özellikler içerir. Bu toplamlar grup-koalisyon SHAP değeri veya bağımsız nedensel önem olarak okunmamalıdır.

Benzersiz vektör ve ortak alt tip sonuçları ana satır-ağırlıklı metriklerin yerine geçmez. Benzersiz vektör ağırlığı, trafik olaylarının gerçek önemini de garanti etmez.

## Kanıt dosyaları

- reports/robustness/gpu_verification.json ve local_verification.json
- reports/robustness/comparison.csv, gpu_threshold_summary.csv, cpu_unique_summary.csv, common_subtype_summary.csv
- reports/robustness/feature_contributions.csv, feature_family_contributions.csv, explanation_stability.csv
- artifacts/robustness/: her koşulda örnek/test/kalibrasyon kimlikleri, skorlar, GPU model ve sonuç JSON
- artifacts/explanations/: açıklama örnekleri, yerel katkılar ve eğitim referans kimlikleri

## Kapsam sınırı

Bu ek analizler çekirdek sonuçlar görüldükten sonra yapılmıştır. Marka/model grubunu birlikte dışlama ayrı bir sonraki keşifsel uzantıdır; bu deneyde uygulanmadı. Bağımsız ağ/veri seti ve gerçek zaman doğrulaması yoktur. T18 mühendislik ölçek deneyi ve final belge/sunum kapanışı bu çalışmanın parçası değildir.
