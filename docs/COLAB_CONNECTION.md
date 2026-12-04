# Colab CLI bağlantısı

28 Ekim 2026 — Google OAuth tamamlandı, uzak kod çalıştırma doğrulandı.

## Kurulan ortam

- Windows üzerinde WSL2 / Ubuntu-24.04 kuruldu; CLI'nin resmî Windows desteği yok.
- Ayrı Linux kullanıcısı: colab-agent.
- Ayrı CLI ortamı: /opt/colab-cli; google-colab-cli sürümü 0.7.5.
- CLI ortamı Python 3.12 kullanır. Mevcut yerel proje Python 3.11 ortamından bağımsızdır.
- Google OAuth kullanıcı tarafından tamamlandı. Kimlik bilgileri Linux kullanıcısının özel yapılandırma alanında; proje klasörüne token kopyalanmadı. Token dosyası erişimi 600 olarak sınırlandı.

## Gerçek bağlantı testi

cyber-audit-smoke adlı T4 çalışma zamanı açıldı. Yereldeki tools/colab/remote_probe.py,
CLI exec ile uzak Colab çekirdeğinde çalıştırıldı.

| Alan | Gözlenen değer |
|---|---|
| Uzak GPU | Tesla T4 |
| GPU belleği | 15.360 MiB |
| Uzak Python | 3.13.16 |
| Uzak mantıksal CPU | 2 |
| Sonuç | connected=true |

JSON sonucu [reports/colab_connection.json](../reports/colab_connection.json) içine indirildi.
Tekrar çalıştırılabilir oturum kaydı [reports/colab_connection.ipynb](../reports/colab_connection.ipynb).
Test sonunda oturum durduruldu. Son kontrol: 0 aktif çalışma zamanı, 0,00 birim/saat.
Bu dosyadaki “bağlantı başarılı” ifadesi doğrulanmış testi anlatır; GPU şu an açık bırakılmış değildir.

## PowerShell kullanımı

Uygulama klasörü Cyber_Audit_Codex_Project/Cyber_Audit_Codex içinden:

```powershell
.\tools\colab\colab.ps1 version
.\tools\colab\colab.ps1 sessions
.\tools\colab\colab.ps1 usage
.\tools\colab\colab.ps1 new -s cyber-audit --gpu T4
```

CLI Linux'ta çalıştığı için yerel dosya yollarını Linux biçiminde ver:

```powershell
.\tools\colab\colab.ps1 exec -s cyber-audit -f /mnt/c/Users/Suleyman/Desktop/ProjectMaster/Cyber_Audit_Codex_Project/Cyber_Audit_Codex/tools/colab/remote_probe.py
.\tools\colab\colab.ps1 stop -s cyber-audit
```

CLI bağlantı yetkisi hazırdır; yeni çalışma zamanı açılırken aynı Linux kullanıcısı kullanılır.
OAuth yenilemesi gerekirse Google girişini kullanıcı tamamlar; şifre/kod/token sohbet veya kaynak dosyalarına yazılmaz.

## Projede sonraki kullanım

Bu oturumda yalnız bağlantı/donanım testi yapıldı. Veriler henüz Colab'a taşınmadı;
ana deney Colab'da tekrar eğitilmedi ve GPU hızlanması ölçülmedi.
Mevcut yerel 81 koşu ve donmuş ana protokol korundu.

Önerilen sonraki iş, ayrı bir Colab deney profili hazırlamak: veri/cache yollarını
uzak ortama uyarlamak, uygun bağımlılıkları kurmak ve kayıtlı 100k eğitim karşılaştırmasını çalıştırmak.
CPU scikit-learn kodu T4 seçilince kendiliğinden GPU kullanmaz.
GPU karşılaştırması için desteklenen cuML uygulaması ve ayrı hız/doğruluk ölçümü gerekir.
Gözlenen uzak makinede yalnız 2 CPU bulunduğundan CPU işlerinin mevcut 16 mantıksal işlemcili
bilgisayardan hızlı olacağı varsayılmaz.

Kaynaklar: [Google CLI duyurusu](https://developers.googleblog.com/introducing-the-google-colab-cli/),
[resmî CLI deposu](https://github.com/googlecolab/google-colab-cli),
[kullanılan operatör yönergesi](https://github.com/googlecolab/google-colab-cli/blob/main/skills/colab-operator/SKILL.md).
