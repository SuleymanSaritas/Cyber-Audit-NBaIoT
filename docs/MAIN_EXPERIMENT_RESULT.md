# Ana deney tamamlanma kaydı

28 Ekim 2026

Ana deney tamamlandı: **9 cihaz × 3 model × 3 seed = 81/81** son değerlendirme.
LR/RF için toplam 324 iç aday fit'i ve 81 son fit; pilot ve yeniden üretim koşuları bunlara ek.
7.062.606 özgün satırın tamamı test cihazı olduğunda korundu.
Modeller/seed'ler boyunca toplam 63.563.454 test skoru kaydedildi.

Eğitim bütçesi sonuçlar görülmeden 25.000 olarak donduruldu; kalibrasyon ve test küçültülmedi.
Kaynak veriler kullanıcının sağladığı Kaggle kopyasıdır. Dış kaynak doğrulaması/yeniden indirme yapılmadı.

## Cihazlara eşit ağırlıklı sonuçlar

Seed ortalamaları önce cihaz içinde, sonra dokuz cihaz üzerinde alındı.

| Model | AP | Saldırı recall | Yanlış pozitif oranı |
|---|---:|---:|---:|
| Logistic Regression | 0,999940 | %99,8275 | %2,9666 |
| Random Forest | 0,999994 | %99,9658 | %2,5269 |
| Isolation Forest | 0,968532 | %30,1306 | %4,8298 |

RF ile LR arasındaki ortalama AP farkı yaklaşık 0,00005345: RF lehine,
ama mutlak fark çok küçük. RF'nin test FPR ortalaması, %1 kaynak kalibrasyon hedefinin üstünde.
Bu değerler betimseldir; istatistiksel anlamlılık veya operasyonel banka performansı iddiası değildir.
IF'nin yüksek AP'sine rağmen sabit eşikte recall düşüktür; IF benign-only eğitim koşulunda raporlanır.

## Yapılan kontroller

- İlk 6 yöntem testi geçti; kurulu bağımlılıklarda pip check hatası yok.
- 81 koşunun metrikleri kayıtlı tahminlerden yeniden üretildi.
- Tüm test satırları, etiketleri, alt tipleri ve kaynak satır kimlikleri korunmuş.
- Fit/calibration/test hash ayrılığı; LR/RF örnek eşitliği; IF benign-only ve bütçeler kontrol edildi.
- 81 iç fold için cihaz/hash ayrılığı kontrol edildi.
- İlk cihazın 9 son modeli yeniden fit edildi; en büyük skor farkı yaklaşık 3,33×10⁻¹⁶.
- Streamlit ekranı AppTest'te hatasız; yerel sunucu sağlık yanıtı HTTP 200.
- Dört sonuç grafiği görsel olarak incelendi.

## Dosyalar

- [Proposal devamı için İngilizce ana deney metni](PROPOSAL_CONTINUATION.md)
- [Adım adım VS Code kılavuzu](ADIM_ADIM.md)
- [Ana sonuç özeti](../reports/core_summary.csv)
- [81 koşu tablosu](../reports/core_runs.csv)
- [Tamamlanma kanıtı](../reports/core_completion.json)
- [Yeniden doğrulama](../reports/verification.json)
- [Bağımsız refit kaydı](../reports/refit_reproduction.json)
- [Ön kayıt](../config/protocol_v1.json)

Çalışan sonuç ekranı: [yerel dashboard](http://127.0.0.1:8501).
Ana komut tamamlandı; tekrar başlatılırsa tamamlanmış koşuları atlar.

## Takip işleri

Random-row referansı, diğer sağlamlık analizleri, SHAP/kararlılık ve kapsamlı mühendislik
karşılaştırmaları ayrıca yapılacak. İngilizce devam metni ana sonuç taslağıdır;
tam akademik raporun son biçimi ve proje sunumu bu sonraki aşamalarla tamamlanacaktır.
Savunma/savunma soru paketi kapsam dışıdır.
