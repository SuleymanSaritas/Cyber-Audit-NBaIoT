# Devam noktası — 4 Aralık 2026

Bu klasör, özgün ProjectMaster projesinin kaynak ve sonuç özeti aktarım kopyasıdır. Güncel durum `PROJECT_STATUS.md`, geçmiş `PROJECT_HISTORY.md`, görev kabul ölçütleri `PROJE_PLANI.md` içindedir. Ham veri, modeller ve büyük skor dosyaları özgün ProjectMaster klasöründe korunur.

Bugünkü kontrol: 81 model SHA256, 27 LR/RF örnek çifti, cihaz rolleri, eğitim örneği etiketleri, benign-only IF, higher %99 kalibrasyonu, strict > kararı ve özet metrik aritmetiği doğrulandı. Karışıklık matrisi metrik farkı sıfır. Bu yeni fit veya tam Parquet skor yeniden hesaplaması değildir.

Taşınabilir DATA/CACHE/ARTIFACTS ortam değişkenleri ve eksik tahmin dosyası için dashboard bildirimi eklendi. İki yol testi geçti. Tam ML testleri, yeni fit ve Word görsel kontrolü bu oturumun çalıştırma/erişim sınırları nedeniyle yapılmadı.

Sonraki bilimsel adım: çalışan yetkili ortamda T18/RQ5 ölçüm matrisi ve T21 kontrollü tekrar; ardından gerçek final raporu/sunum ve görsel doğrulama. Referans belgeleri final diye yeniden adlandırma. Ana CPU deneyini gereksiz yeniden başlatma; yeni eğitim GPU-native kurallarına bağlıdır.

## 7 Aralık 2026 — BAU rapor revizyonu

Güncel Word ve PDF sürümleri `deliverables/2026-12-07/` içinde. RQ5, bu raporda geriye dönük olarak ölçülmüş CPU/GPU eğitim süreleri ve 25.000/100.000 satırlık GPU eğitim bütçeleriyle sınırlandı. Yukarıdaki 4 Aralık kaydı, o tarihteki kapsamı korur. Cihaz tablosu arşivlenmiş envanterden alındı. README, doğrudan izlenen dosyalar ile ZIP içi yolları ayırır.

`pytest` sekiz testi, `python -m unittest discover -s tests -p test_portable_paths.py` iki yol testini geçti. Çalıştırma ortamı Python 3.12.16 idi. PDF'de ön bölüm ve ana metin sayfa geçişleri, Word'de tablo ve şekil numaraları ve iki özetteki sayfa toplamı kontrol edildi. Tarihsel veri, model ve deney çıktıları korunmuştur.

Teslimden önce danışmanla kapak sırası, varsa özgeçmiş ve ana metin uzunluğu şartı, onay formu ve imza usulü teyit edilmeli.

## 7 Aralık 2026 — v3 teslim kopyası

Kapak sırası ve onay sayfası düzeltildi. Başlıklar, seri virgüller ve ekler gözden geçirildi. Word dosyasından alınan PDF 32 sayfadır (ix + 22 ve dış kapak). Önceki sürümle karşılaştırmada iki özet, beş tablonun içeriği, 15 kaynak ve dizinlerdeki sayfa numaraları eşleşti. `pytest` sekiz testi, `python -m unittest discover -s tests -p test_portable_paths.py` iki yol testini geçti. Sonraki adım, teslim için imza ve tarih alanlarını yetkili kişilerle tamamlamaktır.
