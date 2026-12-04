# Devam noktası — 4 Aralık 2026

Bu klasör, özgün ProjectMaster projesinin kaynak ve sonuç özeti aktarım kopyasıdır. Güncel durum `PROJECT_STATUS.md`, geçmiş `PROJECT_HISTORY.md`, görev kabul ölçütleri `PROJE_PLANI.md` içindedir. Ham veri, modeller ve büyük skor dosyaları özgün ProjectMaster klasöründe korunur.

Bugünkü kontrol: 81 model SHA256, 27 LR/RF örnek çifti, cihaz rolleri, eğitim örneği etiketleri, benign-only IF, higher %99 kalibrasyonu, strict > kararı ve özet metrik aritmetiği doğrulandı. Karışıklık matrisi metrik farkı sıfır. Bu yeni fit veya tam Parquet skor yeniden hesaplaması değildir.

Taşınabilir DATA/CACHE/ARTIFACTS ortam değişkenleri ve eksik tahmin dosyası için dashboard bildirimi eklendi. İki yol testi geçti. Tam ML testleri, yeni fit ve Word görsel kontrolü bu oturumun çalıştırma/erişim sınırları nedeniyle yapılmadı.

Devam oturumunda kod, yapılandırma, sonuç özetleri ve grafikler özel `SuleymanSaritas/Cyber-Audit-NBaIoT` deposunun `delivery/2026-12-04` dalına aktarıldı. `main` dalı değiştirilmedi. Ham veri, modeller, büyük tahmin dosyaları ve eski referans DOCX/PPTX dosyaları aktarım dışında kaldı.

Güncel belgeler `deliverables/2026-12-04/` içinde. Rapor mevcut bulguları ve tamamlanmamış hedefleri açıklar; özgün sonuç tabloları, şekiller ve stiller korundu. Word sayfa düzeni/içindekiler kontrolü tamamlanamadı. Sunum 16 slayt; tüm slayt önizlemeleri incelendi, özgün düzenlenebilir grafikler ve Excel veri kitapları korundu. 4 Aralık belge güncelleme tarihidir; deney tarihleri Ekim olarak kaldı. Yeni eğitim yapılmadı.

Kontrol komutları: `python tools/update_presentation_package_2026_12_04.py` (özgün yerel referans sunumunu gerektirir); `python tools/validate_delivery_2026_12_04.py`. Paket ve görsel kontrol kayıtları `reports/presentation_validation_2026-12-04.json` ve `reports/delivery_validation_2026-12-04.json` içindedir.

Sonraki adım: çalışan yetkili Word ortamında güncel raporun alanlarını yenileyip her sayfayı görsel doğrula. Bilimsel olarak T18/RQ5 ölçüm matrisi ve T21 temiz ortam tekrarı açık. Ana CPU deneyini gereksiz yeniden başlatma; yeni eğitim GPU-native kurallarına bağlıdır.
