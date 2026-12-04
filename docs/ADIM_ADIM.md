# Projeyi VS Code'da adım adım çalıştırma

## 1. Proje ve ortam

VS Code çalışma alanı: ProjectMaster. Uygulama klasörü:
`Cyber_Audit_Codex_Project/Cyber_Audit_Codex`.
Yorumlayıcı: bu klasördeki `.venv/Scripts/python.exe`.
Python 3.11 ve gerekli paketler kuruldu; sürümler `requirements.lock.txt` içinde.
PowerShell terminalinde aşağıdaki komutlar uygulama klasöründen çalıştırılır.

Yeni bir bilgisayarda:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
.\.venv\Scripts\python.exe -m pip install -e . --no-deps --no-build-isolation
```

## 2. Yöntem testleri

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Kontroller: signed-log dönüşümü, strict eşik ve ties, metrik paydaları,
hash normalizasyonu, eğitim içinde ölçekleme, model kaydet/yükle ve eşleşen örnekleme.

## 3. Mevcut veriyi hazırlama

```powershell
.\.venv\Scripts\python.exe -m cyber_audit.cli prepare
```

Mevcut Kaggle CSV'leri okunur, yeniden indirme yapılmaz.
Parquet + disk üstü NumPy cache, kaynak satır eşlemesi ve tam vektör hash indeksi oluşturulur.
Tamamlanan cihazlar yeniden işlenmez.
Sonuç envanteri: `reports/data_inventory.json`.
Ham veriler değiştirilmez.

## 4. Pilot ve ön kayıt

```powershell
.\.venv\Scripts\python.exe -m cyber_audit.cli pilot
.\.venv\Scripts\python.exe -m cyber_audit.cli freeze
```

Pilot yalnız fitting cihazlarında süre/bellek fizibilitesini ölçer; dış test başarısını değerlendirmez.
Donmuş `config/protocol_v1.json` varsa üzerine yazılmaz.
Ana koşu başladığında ayar değiştirilmez.

## 5. Ana deney

```powershell
.\.venv\Scripts\python.exe run_main.py
```

Bu komut hazırlık/pilot/ön kayıt tamamlandıysa bunları kullanır.
9 test cihazı × 3 seed × 3 model = 81 son değerlendirme çalışır.
LR/RF için üç iç cihaz-grup katında aday seçimi yapılır.
Eğitim 25.000 satırla sınırlıdır; kalibrasyon ve testin uygun satırlarının tamamı işlenir.
Bir seed bittiğinde `reports/progress.json` güncellenir.
Kesinti sonrası aynı komut tamamlanmış koşuları atlar.
İkinci kopyayı aynı anda çalıştırmayın.

## 6. Sonuçları üretme ve doğrulama

```powershell
.\.venv\Scripts\python.exe -m cyber_audit.cli report
.\.venv\Scripts\python.exe -m cyber_audit.cli verify
```

Her tahmin kaydından metrikler yeniden hesaplanır; eğitim/test hash ayrılığı,
LR/RF örnek eşitliği ve model/config checksum'ları kontrol edilir.
`reports/core_completion.json` ve `reports/verification.json` tamamlanma kanıtıdır.
Ana tablolar `reports/core_*.csv`; şekiller `reports/figures/`.
Proposal devamının gözlenmiş sonuç metni `docs/PROPOSAL_CONTINUATION.md`.

## 7. Sonuç ekranı

```powershell
.\.venv\Scripts\python.exe -m streamlit run src/cyber_audit/dashboard.py --server.address 127.0.0.1
```

Yerel adres: http://127.0.0.1:8501.
Ekran mevcut kayıtları okur; kendiliğinden eğitim başlatmaz.

## 8. Proje çıktıları

Bu uygulama ana deneyi, kayıtları ve proposal devamına temel sonuçları üretir.
Proje sunumu bu sonuçlar ve daha sonraki tamamlanan analizlerle hazırlanır.
Savunma/savunma soru paketi yoktur. SHAP, random-row ve diğer sağlamlık analizlerinin
tamamlanma durumu kendi çıktılarına göre ayrıca izlenir.
