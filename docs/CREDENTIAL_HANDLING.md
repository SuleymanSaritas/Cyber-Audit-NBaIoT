# Google giriş bilgisi kontrolü

28 Ekim 2026

Google şifresi kullanıcı tarafından Google giriş ekranında girildi; asistana iletilmedi.
Asistan şifreyi görmedi, proje dosyasına yazmadı ve şifreyi saklamak için kod oluşturmadı.
OAuth doğrulama kodu kullanıcı tarafından ayrı terminal akışına girildi; sohbete iletilmedi.

Resmî Colab CLI, bağlantının sürmesi için OAuth yetki bilgisini yerel WSL ortamında saklar.
Bu bilgi Google hesap şifresi değildir; Google'da kullanıcının onayladığı yetkiyi temsil eder.
Dosya /home/colab-agent/.config/colab-cli/token.json konumundadır.
İçeriği asistan tarafından açılıp raporlanmadı. Yalnız dosya izinleri kontrol edildi: 600.
Bu izin normal Linux dosya erişiminde dosya sahibine okuma/yazma hakkı verir;
sistem yöneticisi yetkilerine ilişkin bir erişilemezlik garantisi değildir.
Yetki dosyası GPU veri paketine, notebook'a veya proje kaynaklarına eklenmedi.

Proje kapsamındaki 54 metin/kod/kayıt dosyasında, değerleri yazdırmadan yapılan biçim
kontrolünde aday şifre ataması, Google erişim tokenı veya yenileme tokenı biçimi bulunmadı.
Kontrolün makinece okunur sonucu reports/credential_check.json içindedir.
Bu kontrol tüm bilgisayarı veya tarayıcı şifre yöneticisinin tercihlerini kapsamıyor.

Bağlantı için OAuth yetkisi saklanmaya devam eder. İstenirse Google hesabının üçüncü taraf
erişimlerinden iptal edilebilir ve CLI'nin yerel yetki kaydı kaldırılabilir; böyle bir iptal
GPU testinden önce yapılmadı, çünkü kullanıcı Colab üzerinden çalışmaya devam edilmesini istedi.
