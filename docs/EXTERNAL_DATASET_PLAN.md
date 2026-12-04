# Bağımsız dış test adayları ve veri sözleşmesi

29 Ekim 2026 güncellemesi: eşleme ve sınırlı dış CPU/Colab pilotu tamamlandı; 126 kayıt doğrulandı. Güncel sonuç: [EXTERNAL_EVALUATION_RESULTS.md](EXTERNAL_EVALUATION_RESULTS.md). Aşağıdaki 28 Ekim edinim/taslak bölümleri karar geçmişidir; güncel değerlendirme yetkisi config/external_eval_v2.json ve reports/external_eval/verification.json içindedir. Eski draft_v1 inference=false kaydı tarihsel olarak korunur.

115 özellik, 1.000 geliştirme + 20.000 held-out özgün paket/özellik fixture ile eşlendi. IoT-23 paket–flow hizası ve paket-destek kontrolü geçti; kapsam kayıpları raporda. Yeni estimator fit sayısı 0. Mevcut N-BaIoT kopyası yeniden indirilmedi veya dış kaynakla eşlenmedi.

## 28 Ekim edinim ve değerlendirme öncesi taslak — tarihsel kayıt

Kullanıcı yeni dış veri araştırma/indirmesini açıkça yetkilendirdi. Aşağıdaki durum cümleleri o tarihteki hazırlık aşamasını açıklar.

## Seçilen kaynaklar

| Kaynak | Pilot | Uygunluk | Sınır |
|---|---|---|---|
| [IoT-23, CTU/Stratosphere](https://mcfp.felk.cvut.cz/publicDatasets/IoT-23-Dataset-v2/) | Philips Hue ve Echo benign; Hakai, Torii ve Mirai yakalamaları | Bağımsız kurum/laboratuvar; PCAP + etiketli bağlantı kayıtları + etiket kuralları | Akış etiketi paket etiketi değildir. V2 resmen work-in-progress; dosya hash'leriyle sabitlenir. Malicious senaryolar Raspberry Pi, benign cihazlar farklıdır; cihaz/sınıf karışması mümkündür. |
| [Kitsune Network Attack, yazar yayını](https://www.kaggle.com/datasets/ymirsky/network-attack-dataset-kitsune), [UCI katalog](https://archive.ics.uci.edu/dataset/516/kitsune+network+attack+dataset) | Tam OS Scan ve Fuzzing özellik/etiket dosyaları | Veri dosyasında 115 sayısal sütun gözlendi; normal/saldırı etiketleri satır bazlı | Benzer araştırmacı ve özellik çıkarma kökeni; bağımsız ölçüm yöntemi diye sunulmaz. Headerless sütunların anlam/sırası ayrıca doğrulanmalı. |
| [CICIoT2023, UNB](https://www.unb.ca/cic/datasets/iotdataset-2023.html) | İleride benign + Mirai + farklı saldırı pilotu | Başka laboratuvar, 105 cihazlık topoloji ve 33 saldırı; PCAP mevcut | Hazır CSV özellikleri N-BaIoT ile aynı değildir. Resmi indirme sayfası kayıt formu ve sunucu hatası gösterdi; bu oturumda edinilmedi. |

Kitsune DOI: 10.24432/C5D90Q; UCI katalog lisansı CC BY 4.0. IoT-23 atfı: Garcia, Parmisano ve Erquiaga (2020), Stratosphere Laboratory; [asıl yayın açıklaması](https://www.stratosphereips.org/datasets-iot23). Dataset READMEs ve senaryo etiket kuralları özgün biçimde tutulur. Lisans/atıf dış veri manifestiyle birlikte taşınmalıdır.

## Dizinler

Ham dosyalar: çalışma alanı `archive/external_datasets/<dataset>/raw/`. Ana verinin `archive/dataset/` dizinine karıştırılmaz.

Her dış veri ailesinde `manifest.json`: kaynak URL, indirme zamanı, byte sayısı, SHA-256 ve pilot seçim kapsamı. Kitsune arşiv üyelerinde ZIP CRC kontrolü de yapılır. Yarım `.part` dosyaları tamamlanmış veri veya test girdisi değildir; manifest dışında kalır.

Uygulama veri katmanı: `data/external/<dataset>/<capture>/native_features.parquet`, `metadata.parquet`, `inventory.json`. Aile düzeyinde `schema_contract.json`, model girdisine dönüşümün durumunu açıklar. `native` adlandırması semantik eşdeğerliğin tamamlanmadığını belirtir.

## Boyut ve erişim kararları

IoT-23 ilk listesinde Somfy/CTU-Honeypot-Capture-7-1 de vardı. PCAP 1,281,760,120 byte ve etiket kaydı 940,133,712 byte büyüklüğünde; sınırlandırılmış aktarımda tekrar eden zaman aşımı nedeniyle pilot dışına çıkarıldı. Kalan beş tam yakalama 523,594,863 byte olarak edinildi. Seçim model skoru görülmeden yapıldı; tüm IoT-23'ü temsil ettiği iddia edilmez. PCAP'lar sırasıyla 21,664 / 398,312 / 23,623 / 50,156 / 233,865 paket içeriyor.

Kitsune UCI tekil dosya yolu başta veri döndürse de tam aktarım ilerlemedi. Aynı yazarın kamu Kaggle yayınının dosya bazlı arşivleri kullanıldı; kaynak değişikliği manifestte açık. Bu, kullanıcının daha önce kabul ettiği N-BaIoT kopyasını araştırmak değildir.

## 115 özellik uyumu için zorunlu geçiş

1. Yalnız sütun sayısı eşitliği yeterli değildir. Feature sırası, stream anahtarı, yön, paket boyutu tanımı, zaman birimi, decay faktörü, variance/std ayrımı ve başlangıç durumu doğrulanmalı.
2. [Güncel Kitsune netStat.py](https://github.com/ymirsky/Kitsune-py/blob/master/netStat.py) Hstat grubunu yorum satırına alıyor; dönüşte (3+7+3+7)×5 = 100 istatistik var. Katalog ve edinilen eski veri ise 115 sütun içeriyor. Güncel master otomatik olarak uyumlu çıkarıcı sayılamaz. Kullanılacak sürüm/commit sabitlenmeli; gerekirse eski 115-sütun sözleşmesi kontrollü uygulanmalı.
3. Kitsune headerless sütunları şimdilik `feature_000`…`feature_114` olarak saklanır. Doğrulama olmadan N-BaIoT adlarıyla yeniden isimlendirilmez. Boyut kontrolü ile semantik kontrol ayrı alanlardır.
4. IoT-23 Zeek flow özetleri, eksik paket geçmişini geri üretemez. PCAP'tan uyumlu çıkarım gerekir. Paketlere etiket aktarımı iki yönlü 5-tuple ve zaman aralığıyla yapılmalı; eşleşmeyen/çoklu eşleşen paketler raporlanmalı. Malware senaryosundaki her paket otomatik saldırı sayılamaz.
5. `Unknown`, belirsiz veya birleşik etiketler açık durum koduyla korunur; bilinmeyenler benign yapılmaz. Kaynak hedefimiz `binary_target=0/1`, çözümlenmemiş durum `-1`; kullanılan ve dışlanan paydalar raporlanır.

## Dış test protokolü — model skoru öncesi taslak

- Ana dış değerlendirmede mevcut kaynak modelleri, eğitimde öğrenilmiş dönüşümler ve kaynak benign eşikleri sabit kalır. Hedef etiketi, hedef yüzdeliği veya hedefte öğrenilmiş scaler kullanılmaz.
- Tek koşu yerine önceden seçili kaynak modellerinin device/seed sonuçları raporlanır; hedefte en iyi görünen kaynak model seçilmez. Mevcut 81 modelin hedef sonuçları bağımsız 81 ağ gibi sunulmaz.
- Benign yakalamalarda FPR, saldırı içeren yakalamalarda recall/FPR ve prevalansla birlikte AP/ROC-AUC; capture eşit ağırlıkları ve en kötü destekli grup. Benign-only capture için AP/recall yoktur; sıfır yazılmaz.
- Dönüşüm yalnız önceden tanımlanmış semantik eşlemeye dayanır. Etiketle iyi çalışan feature permütasyonu aramak yasaktır. Dış test verisiyle model seçimi/adaptasyon ayrı bir protokol gerektirir.
- Capture sınırında istatistik durumunun sıfırlanması, warm-up kuralı ve etiket hizası test skorlarından önce kaydedilmeli. Yakın vektör/özel ağ/clock farkları açıklanmalı.
- Tam vektör ortaklığı hedef feature çıkarımı sonrası yalnız tanı olarak hesaplanır; test kayıtları skor iyileştirmek için silinmez. Yeni dış veri kaynak eğitimini geriye dönük değiştirmez.

## Doğrulanmış edinim/hazırlama sonucu

İki ailede 25 manifest dosyası, toplam 3,685,743,661 byte ham indirme tamamlandı. SHA-256/byte kontrolleri geçti; Kitsune ZIP CRC kontrolleri geçti. Beş IoT-23 PCAP toplam 727,620 paket; akış etiketleri toplam 38,583 kayıttır. Kitsune OS Scan 1,697,851 ve Fuzzing 2,244,139 satırdır; toplam 3,941,990 adet 115-sütun satır, ayrı etiketleriyle tam eşleşti ve nonfinite değer bulunmadı. Bunlar model başarısı ölçümleri değildir.

Etiket envanteri özellikle Torii senaryosunda 3,209 akışın yalnız 16'sının malicious, 3,193'ünün benign olduğunu gösteriyor. Dolayısıyla “malware capture” etiketi bütün paket/akışlara saldırı etiketi vermeye yetmez. Az destekli Torii, destek paydası açık bir pilot/stres senaryosu olarak tutulur; başlıca aile genellemesi kanıtı sayılmaz. Etiket sayımları şema/hizalama denetimi amacıyla görüldü; bu test etiketlerinin hiç incelenmediği kör bir değerlendirme değildir. Kaynak modelleri/ayarları/eşikleri bunlardan önce sabittir; hedefte model skoru hesaplanmadı ve seçim yapılmadı.

Native IoT-23 tablosu 8 sayısal ve 6 kategorik flow özelliğini korur; 115 N-BaIoT paket-istatistiğine dönüştürülmüş diye sunulmaz. Kitsune'de 115 sayısal sütun doğrulanmış olsa da semantik sıra eşlemesi henüz doğrulanmış değildir. `config/external_pilot_draft_v1.json` bu nedenle `allow_external_inference=false` içerir. Bu, indirmeyi değil, yanlış şemayla model değerlendirmesini engelleyen somut teknik geçiştir.

Şu an edinim ve native veri katmanı tamam; özellik semantiği geçişi ve dış model değerlendirmesi tamamlanmış değildir. Yeni eğitim başlatılmadı. Gereken yeni estimator işleri kullanıcı talimatıyla GPU-native olmalıdır; CPU sessiz fallback yapılmaz. Doğrulama: reports/external_data/verification.json.
