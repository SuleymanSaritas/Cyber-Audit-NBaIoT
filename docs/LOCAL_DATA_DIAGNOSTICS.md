# Yerel veri ve kayıtlı model tanıları

28 Ekim 2026. Yeni eğitim yok; mevcut CPU referans modelleri ve test skorları kullanıldı.

## Tekrarların yeri

Global 4,579,930 tekrarın yanında cihaz içinde toplam yalnız 157,779 tekrar var (%2.234). Dolayısıyla global tekrarı yalnız ardışık trafik pencereleriyle açıklamak desteklenmiyor. Aynı vektörün zıt ikili etiket taşıdığı kimlik sayısı 0.

| Cihaz A | Cihaz B | Ortak benzersiz vektör | A benzersizlerinin ortak payı | Jaccard |
|---|---|---:|---:|---:|
| Ecobee_Thermostat | SimpleHome_XCS7_1002_WHT_Security_Camera | 785,272 | %95.40 | 0.8874 |
| Ecobee_Thermostat | SimpleHome_XCS7_1003_WHT_Security_Camera | 771,512 | %93.73 | 0.8689 |
| SimpleHome_XCS7_1002_WHT_Security_Camera | SimpleHome_XCS7_1003_WHT_Security_Camera | 775,717 | %91.58 | 0.8546 |
| Provision_PT_737E_Security_Camera | Provision_PT_838_Security_Camera | 718,026 | %88.88 | 0.7892 |
| Danmini_Doorbell | Philips_B120N10_Baby_Monitor | 902,163 | %90.53 | 0.7709 |
| Ennio_Doorbell | Samsung_SNH_1011_N_Webcam | 297,723 | %87.93 | 0.7439 |

Bu, mevcut tablonun özellik düzeyindeki ortaklığıdır; fiziksel cihazların aynı olduğu, etiketlerin yanlış olduğu veya kaynağın nasıl oluştuğu hakkında sonuç çıkarılmaz. Eğitim/test tam vektör temizliği ana deneyde zaten uygulanmıştır.

## Testte benzersiz vektörlere eşit ağırlık

Her cihaz içinde her özgün float64 vektör kimliğinin ilk temsilcisi alınır. Bu ikincil hesap, özgün test kayıtlarını veya ana sonuçları değiştirmez. Seed sonra cihaz ortalaması kullanılır.

| Model | Ana recall % | Benzersiz recall % | Ana FPR % | Benzersiz FPR % |
|---|---:|---:|---:|---:|
| IF | 30.1306 | 30.4185 | 4.8298 | 3.9867 |
| LR | 99.8275 | 99.8210 | 2.9666 | 2.3668 |
| RF | 99.9658 | 99.9646 | 2.5269 | 1.8294 |

RF/LR recall yüksekliği testte sık tekrarlanan vektörlere ağırlık verilmesine tek başına bağlanamaz. FPR ağırlıklandırmaya daha duyarlıdır. Bu analiz yakın vektörleri veya ortak toplama ortamını ortadan kaldırmaz.

## Modelin kullandığı özellik aileleri

RF path-dependent TreeSHAP katkıları, üye özelliklerdeki mutlak katkılar toplanarak ve her model içinde normalize edilerek özetlendi. Eğitim yaprak sayımları referanstır. Aileler farklı büyüklüktedir; bu tablo grup-koalisyon SHAP değeri değildir.

| RF özellik ailesi | Ortalama mutlak katkı payı % |
|---|---:|
| H | 25.74 |
| HH_jit | 25.65 |
| MI_dir | 25.12 |
| HH | 11.92 |
| HpHp | 11.57 |

| Model | Aile sıralaması ortalama Spearman | En düşük çift |
|---|---:|---:|
| LR | 0.7652 | 0.1000 |
| RF | 0.7470 | 0.5000 |
| IF | 0.9472 | 0.6842 |

## Ortaklık normal trafikte mi saldırıda mı?

| Etiket | Benzersiz vektör | Birden çok cihazda bulunan benzersiz vektör | Cihazlar arası ek tekrar satırı |
|---|---:|---:|---:|
| benign | 513,497 | 3 | 3 |
| attack | 1,969,179 | 1,871,050 | 4,422,148 |

Benign tarafta yalnız 3, saldırı tarafında 1,871,050 benzersiz vektör birden çok cihazda bulunuyor. Ortaklık esas olarak saldırı trafiğinde yoğunlaşıyor; tüm cihazların normal davranışlarının birbirine benzediği sonucu desteklenmiyor. Bu, yüksek saldırı ayırımı ile değişken yanlış alarmın birlikte görülmesini açıklayan güçlü bir veri içi gözlemdir; nedenin donanım, saldırı üretimi veya toplama süreci olduğu burada ayrıştırılmadı.

81 model kaydında 128 uniform test örneği kullanıldı. RF olasılık yeniden oluşturma azami hatası 6.66e-16. LR açıklamaları logit katkılarıdır; IF değerleri benign referans sapmalarıdır, SHAP değildir. IF için daha yüksek sıralama kararlılığı daha iyi saldırı tespiti anlamına gelmez.

İlk interventional RF SHAP denemesi yeniden oluşturma kontrolünü geçmedi ve raporlanan açıklama olarak kullanılmadı; eğitim yapraklarına dayanan yöntemin kontrolü geçti. SHAP dağılımı model davranışını açıklar; saldırı nedenini veya gerçek dünyada geçerliliği kanıtlamaz.
