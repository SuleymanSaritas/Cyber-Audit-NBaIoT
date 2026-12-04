# Ayrı deney: mixed_experiment_v1

Bu çalışma eski modelin üzerine yazılmaz. Eski ana CPU/GPU, sağlamlık, dış test ve eşik uyarlama artifact dosyaları yerinde kalır. `reports/mixed_experiment_v1/protection_before.json` başlangıç SHA256/byte kaydıdır; son doğrulayıcı bunları yeniden kontrol eder. Eski raporlar bu yeni deneyle yeniden üretilmez.

- Profil: `config/mixed_experiment_v1.json`.
- Yeni eğitim/test girdisi: `artifacts/mixed_experiment_v1/input/`.
- Yeni modeller ve skorlar: `artifacts/mixed_experiment_v1/gpu/`.
- İndirme ve aktarım: `artifacts/mixed_experiment_v1/download/`, `public_bundle.tar`, `transfer_manifest.json`.
- Yeni doğrulama ve tablolar: `reports/mixed_experiment_v1/`.
- Yeni sonuç raporu: `docs/MIXED_EXPERIMENT_V1_RESULTS.md` (yalnız doğrulama tamamlanınca).
- Kalıcı yerel Colab notebook: `notebooks/mixed_experiment_v1.ipynb`. Colab'a notebook olarak yüklenebilir, ardından Drive'a kopyası kaydedilebilir. Drive'a otomatik kaydedilmedi.

Bu deneyde ilk dış skorlar zaten görülmüştür. Eğitim/test capture ayrımı korunur; bağımsız kör doğrulama iddiası yoktur. Yeni öğrenilen karma modeller ayrı model ailesi olarak kalır; iyi sonuç görülmesi otomatik olarak eski modeli değiştirmez.

İki sabit senaryo ve iki yeni kalibrasyon politikası birlikte raporlanır. Testler yakalama başına en fazla100k uniform satırdır. Orijinal referansın 25k GPU modelleri aynı örneklerde sabit eşikle skorlanır. Yeni source calibration10k limiti orijinal tam13113 normal satırdan farklıdır; sonuç farkı yalnız eğitim bileşimine nedensel atfedilmez. Yeni model başına toplam eğitim25k tutulur; karma modelde eski kaynak payı8334'e düşer. Bu, ek veriyle bütçeyi büyütme deneyi değildir.

Üretim/denetim betikleri: `prepare_mixed_experiment.py`, `audit_mixed_inputs.py`, `colab/mixed_gpu_runner.py`, `verify_mixed_experiment.py`. Bu betikleri yalnız yeni deney yollarıyla çalıştırın; tamamlanan eğitimleri sırf rapor üretmek için yeniden başlatmayın.

İlk GPU denemesi model kurulum çağrısında eksik seed nedeniyle ilk yeni fit öncesi durdu. Hata `reports/mixed_experiment_v1/first_attempt_gpu.log` içinde korunur. Parametre çağrısı düzeltildi; veri/split/profil/eğitim ayarları değiştirilmedi. Sonuç doğrulaması tüm18 fit ve216 koşulu zorunlu tutar.
