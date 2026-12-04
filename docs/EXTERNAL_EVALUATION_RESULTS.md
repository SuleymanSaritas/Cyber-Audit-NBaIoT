# Bağımsız dış veri CPU / Colab GPU pilotu

29 Ekim 2026. Önce özellik/etiket eşlemesi, ardından donmuş kaynak modelleriyle dış değerlendirme. Yeni estimator eğitimi ve hedefe göre model/eşik seçimi yok.

## Kapsam ve eşleme

Kaynak ilk leksikografik dış kat (device_1), üç seed ve LR/RF/IF: her backend için 9 sabit model × 7 yakalama = 63 kayıt; toplam 126. Bu pilot tüm dokuz kaynak katını kapsamaz. CPU sklearn ve GPU cuML kaynak modelleri farklı uygulamalardır; zamanlar saf donanım etkisi sayılmaz.

115 sütunu yeniden isimlendirmekle yetinilmedi. Özgün Kitsune OS Scan PCAP üzerinde ilk 1.000 paket geliştirme, sonraki 20.000 paket doğrulama için ayrıldı. 115 özelliğin tamamı rtol=1e-5/atol=1e-5 içinde eşleşti. Yeni özellik çıkarıcı sabit AfterImage sürümüne dayanır: H grubu, çift-kapsamlı HH/HpHp, standart sapma ve magnitude/radius sırası, sıfır başlangıçlı jitter, zaman birimi ve özgün paket uzunluğu sözleşmesi doğrulandı. Bu fixture tüm olası paket türlerinin veya özgün N-BaIoT üretim PCAP verisinin bağımsız yeniden üretimi değildir.

IoT-23 paket etiketleri iki yönlü tuple ve akış zaman aralığıyla eşlendi. Eşleşmeyen paketler benign yapılmadı. Ek paket-destek QA ilk CPU çıkarımından sonra bazı akışlarda sayım aşımı buldu; bu akışların tüm etiketleri v2 için belirsiz yapıldı. Karar model skorlarına göre verilmedi; özellikler ve model skorları değişmedi, CPU metrikleri v2 etiketlerle yeniden hesaplandı. GPU ilk kez v2 etiketlerle değerlendirildi. İlk CPU kayıtları external_cpu altında, yayımlanan son kayıtlar external_cpu_v2 altında korunur.

Torii ve Mirai başta olmak üzere etiket kapsamı kaybı önemlidir. Bildirilen oranlar yalnız destek-denetimli, etiketi bilinen paketler üzerindedir; bütün trafiğin kesin başarısı olarak yorumlanamaz. Bütün paketler özellik geçmişinde ve skor dosyalarında korunmuştur.

## Sonuçlar — seed ortalaması

Capture kodları: 4-1 Hue; 5-1 Echo; 8-1 Hakai; 20-1 Torii; 34-1 Mirai. AP, saldırı prevalansına duyarlıdır; bilinen etiketlerdeki saldırı payı aşağıdadır.

| Backend | Yakalama | Model | AP | Recall % | FPR % | Etiket kapsamı % | Saldırı payı % |
|---|---|---|---:|---:|---:|---:|---:|
| cpu | iot23_CTU-Honeypot-Capture-4-1 | IF | NA | NA | 2.06 | 77.30 | 0.00 |
| cpu | iot23_CTU-Honeypot-Capture-4-1 | LR | NA | NA | 0.98 | 77.30 | 0.00 |
| cpu | iot23_CTU-Honeypot-Capture-4-1 | RF | NA | NA | 9.90 | 77.30 | 0.00 |
| cpu | iot23_CTU-Honeypot-Capture-5-1 | IF | NA | NA | 97.55 | 99.58 | 0.00 |
| cpu | iot23_CTU-Honeypot-Capture-5-1 | LR | NA | NA | 90.52 | 99.58 | 0.00 |
| cpu | iot23_CTU-Honeypot-Capture-5-1 | RF | NA | NA | 96.47 | 99.58 | 0.00 |
| cpu | iot23_CTU-IoT-Malware-Capture-20-1 | IF | 0.86376 | 0.06 | 0.00 | 45.89 | 73.94 |
| cpu | iot23_CTU-IoT-Malware-Capture-20-1 | LR | 0.58011 | 0.05 | 8.59 | 45.89 | 73.94 |
| cpu | iot23_CTU-IoT-Malware-Capture-20-1 | RF | 0.87154 | 52.48 | 15.27 | 45.89 | 73.94 |
| cpu | iot23_CTU-IoT-Malware-Capture-34-1 | IF | 0.85232 | 72.59 | 86.21 | 68.77 | 83.69 |
| cpu | iot23_CTU-IoT-Malware-Capture-34-1 | LR | 0.91867 | 71.95 | 81.19 | 68.77 | 83.69 |
| cpu | iot23_CTU-IoT-Malware-Capture-34-1 | RF | 0.88129 | 74.33 | 86.19 | 68.77 | 83.69 |
| cpu | iot23_CTU-IoT-Malware-Capture-8-1 | IF | 0.60801 | 0.00 | 0.00 | 70.60 | 73.96 |
| cpu | iot23_CTU-IoT-Malware-Capture-8-1 | LR | 0.58466 | 0.13 | 3.58 | 70.60 | 73.96 |
| cpu | iot23_CTU-IoT-Malware-Capture-8-1 | RF | 0.97755 | 81.88 | 7.00 | 70.60 | 73.96 |
| cpu | kitsune_fuzzing | IF | 0.20471 | 99.72 | 99.83 | 100.00 | 19.29 |
| cpu | kitsune_fuzzing | LR | 0.11013 | 73.52 | 95.54 | 100.00 | 19.29 |
| cpu | kitsune_fuzzing | RF | 0.29243 | 99.98 | 100.00 | 100.00 | 19.29 |
| cpu | kitsune_os_scan | IF | 0.02078 | 40.75 | 97.54 | 100.00 | 3.87 |
| cpu | kitsune_os_scan | LR | 0.47224 | 99.81 | 43.91 | 100.00 | 3.87 |
| cpu | kitsune_os_scan | RF | 0.58068 | 99.93 | 99.99 | 100.00 | 3.87 |
| gpu | iot23_CTU-Honeypot-Capture-4-1 | IF | NA | NA | 2.15 | 77.30 | 0.00 |
| gpu | iot23_CTU-Honeypot-Capture-4-1 | LR | NA | NA | 0.99 | 77.30 | 0.00 |
| gpu | iot23_CTU-Honeypot-Capture-4-1 | RF | NA | NA | 8.28 | 77.30 | 0.00 |
| gpu | iot23_CTU-Honeypot-Capture-5-1 | IF | NA | NA | 97.60 | 99.58 | 0.00 |
| gpu | iot23_CTU-Honeypot-Capture-5-1 | LR | NA | NA | 90.41 | 99.58 | 0.00 |
| gpu | iot23_CTU-Honeypot-Capture-5-1 | RF | NA | NA | 96.70 | 99.58 | 0.00 |
| gpu | iot23_CTU-IoT-Malware-Capture-20-1 | IF | 0.89845 | 0.06 | 0.00 | 45.89 | 73.94 |
| gpu | iot23_CTU-IoT-Malware-Capture-20-1 | LR | 0.57835 | 0.05 | 8.53 | 45.89 | 73.94 |
| gpu | iot23_CTU-IoT-Malware-Capture-20-1 | RF | 0.85075 | 31.04 | 10.91 | 45.89 | 73.94 |
| gpu | iot23_CTU-IoT-Malware-Capture-34-1 | IF | 0.84526 | 72.56 | 86.32 | 68.77 | 83.69 |
| gpu | iot23_CTU-IoT-Malware-Capture-34-1 | LR | 0.91863 | 72.00 | 81.20 | 68.77 | 83.69 |
| gpu | iot23_CTU-IoT-Malware-Capture-34-1 | RF | 0.88258 | 73.95 | 86.30 | 68.77 | 83.69 |
| gpu | iot23_CTU-IoT-Malware-Capture-8-1 | IF | 0.61325 | 0.00 | 0.00 | 70.60 | 73.96 |
| gpu | iot23_CTU-IoT-Malware-Capture-8-1 | LR | 0.58535 | 0.13 | 3.56 | 70.60 | 73.96 |
| gpu | iot23_CTU-IoT-Malware-Capture-8-1 | RF | 0.99259 | 73.53 | 0.98 | 70.60 | 73.96 |
| gpu | kitsune_fuzzing | IF | 0.20837 | 99.72 | 99.82 | 100.00 | 19.29 |
| gpu | kitsune_fuzzing | LR | 0.10992 | 66.02 | 91.62 | 100.00 | 19.29 |
| gpu | kitsune_fuzzing | RF | 0.31193 | 100.00 | 100.00 | 100.00 | 19.29 |
| gpu | kitsune_os_scan | IF | 0.02099 | 34.75 | 97.05 | 100.00 | 3.87 |
| gpu | kitsune_os_scan | LR | 0.47353 | 99.81 | 40.18 | 100.00 | 3.87 |
| gpu | kitsune_os_scan | RF | 0.50035 | 99.93 | 100.00 | 100.00 | 3.87 |

## Etiket desteği

| Yakalama | Tüm skorlanan paket/satır | Bilinen etiket | Bilinmeyen |
|---|---:|---:|---:|
| iot23_CTU-Honeypot-Capture-4-1 | 21664 | 16747 | 4917 |
| iot23_CTU-Honeypot-Capture-5-1 | 398312 | 396638 | 1674 |
| iot23_CTU-IoT-Malware-Capture-20-1 | 50156 | 23016 | 27140 |
| iot23_CTU-IoT-Malware-Capture-34-1 | 233865 | 160824 | 73041 |
| iot23_CTU-IoT-Malware-Capture-8-1 | 23623 | 16677 | 6946 |
| kitsune_fuzzing | 2244139 | 2244139 | 0 |
| kitsune_os_scan | 1697851 | 1697851 | 0 |

## Yorum ve sınırlılıklar

Bu dış pilot, iç benchmark skorlarının bağımsız trafik ortamına otomatik taşınmadığını gösterir. Yüksek recall ile yüksek FPR birlikte okunmalıdır: neredeyse tüm normal trafiği saldırı sayan bir modelin yüksek recall değeri başarı kanıtı değildir. Benign-only yakalamalarda AP/recall NA; bu satırlar sıfır değildir.

RF için belirgin bulgular: Echo benign FPR CPU %96,47 / GPU %96,70; Kitsune Fuzzing ve OS Scan benign FPR her iki tarafta yaklaşık %100. Bu koşullardaki yaklaşık %100 recall tek başına yararlı bir dedektör anlamına gelmez. Mirai için CPU/GPU recall %74,33/%73,95 iken FPR %86,19/%86,30; saldırı payı %83,69 olduğu için yüksek AP ayrıca bu prevalansla birlikte değerlendirilir.

Hakai görece olumlu ama sınırlı örnektir: RF CPU recall/FPR %81,88/%7,00; GPU %73,53/%0,98. Etiket kapsamı %70,60. Torii RF recall CPU %52,48 / GPU %31,04; ancak etiket kapsamı yalnız %45,89. Her yakalamada aynı yönde bir başarısızlık veya tek bir evrensel model üstünlüğü yoktur.

Sonuçlar normal trafik dağılımı ve kaynak eşik taşınabilirliği sorunlarıyla uyumludur; cihazların fiziksel olarak benzer olması veya tek bir sızıntı sebebi kanıtlanmış değildir. Tüm 4.669.610 hedef satırında kaynakla tam float64 vektör ortaklığı 0 bulundu. Bu kontrol yakın tekrarları veya ortak çıkarıcı kökenini dışlamaz.

CPU/GPU farkları, iki donmuş eğitim uygulaması, kaynak eşikleri ve GPU float32 taşıma hassasiyetini birlikte içerir. GPU LR, kaydedilen kaynak bundle sözleşmesine göre float64 hesaplar; CPU native hedef float64 kullanır. Kaynakta yaklaşık %1 FPR sağlayan eşik hedefte yeniden ayarlanmadı.

Eşleme, tarihsel ölçüm tanımını yeniden üretir. Özellikle sıfır başlangıçlı jitter ilk aralıkta capture başlangıç epoch bilgisini taşıyabilir. Bunu hedef skoru iyileştirmek için değiştirmek kaynak sözleşmesini bozar; olası toplama artefaktı olarak açıklanır. Ham timestamp/kimlikler predictor olarak eklenmedi, ancak türetilmiş özellikler koleksiyon bağlamından tamamen arınmış sayılmaz.

Kitsune aynı araştırma/çıkarıcı kökenini paylaşır; IoT-23 bağımsız toplayıcıdan gelir fakat cihaz/sınıf ve akıştan paket etiketi sınırlılıkları taşır. 7 capture × 3 seed bağımsız ağ sayısı değildir. Model/split/etiket kapsamı farkları yüzünden eski ve yeni AP farklarına tek başına nedensel yorum yapılmaz.

## Kanıtlar

- reports/external_data/feature_fixture_probe.json, alignment_verification.json, alignment_independent_checks.json, label_support_corrections.json, exact_overlap.csv
- config/external_eval_v1.json ve external_eval_v2.json: düzeltme geçmişi ve sabit değerlendirme kapsamı
- reports/external_eval/runs.csv, capture_means.csv, dataset_means.csv, verification.json
- artifacts/external_cpu (ilk etiket), external_cpu_v2 (nihai CPU), external_gpu (nihai GPU): tüm hedef skorları ve metadata
- Ana CPU/GPU kaynak modelleri ve ana deney sonuçları değişmedi.

GPU modelleri her yakalama/seed/model için yeniden yüklendi; ilk min(50.000, capture satırı) aynı partiyle yeniden skorlandı. 63 kontrolün tamamında en büyük skor farkı 0. Treelite sürüm uyumluluk uyarıları loglarda korunur; bu örnek kontrolü tüm ortam/sürüm kombinasyonlarına güvence sayılmaz.

## Sonraki bilimsel adım

Öncelik, mevcut ayarları değiştirmeden diğer sekiz kaynak fold ile kapsamı genişletmek ve etiket kaybının etkisini ayrı analiz etmektir. Yeni model/temsil geliştirmesi yapılırsa bu dış yakalamalar artık görülmüş geliştirme kanıtıdır; yeni başarı iddiası için ayrı, henüz kullanılmamış dış test ayrılmalıdır. Buradaki kötü sonuçlara bakıp hedef eşiğini ayarlayarak aynı testi bağımsız doğrulama diye yeniden sunmak uygun değildir. Bu oturumda bu ilave eğitim veya eşik ayarı yapılmadı.
