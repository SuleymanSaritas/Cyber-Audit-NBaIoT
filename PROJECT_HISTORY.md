# Devam noktası

## Ara teslim — kısa İngilizce ilerleme raporu (23 Kasım 2026)

Ödev ekranındaki kısa ilerleme ve sonraki adımlar isteği için P/deliverables/2026-11-23/Project_Progress_Report_and_Next_Steps.docx hazırlandı. Dokuz cihazlı ana değerlendirme, dış trafik bulguları ve planlanan işlere odaklanan tek sayfalık ayrı teslimdir. Salt okunur Word çıktısı `WORD_RENDER_OK 1 page`; sayfa görsel olarak kontrol edildi. Sisteme dosya yüklenmedi.

Tek sonraki adım: öğrencinin kısa raporu ilgili ödev ekranından teslim etmesi.

## Son teslim — İngilizce sunum (29 Ekim 2026)

Kullanıcının yalnızca sunumu İngilizce hazırlama isteği tamamlandı. Güncel sunum: P/deliverables/2026-10-29/IOT_INTRUSION_DETECTION_PRESENTATION_EN.pptx. Yeniden tasarlanan Türkçe sürümün 16 slaytı, 10 düzenlenebilir grafiği, 3 tablosu, kapak görseli ve yerleşimi korundu. Başlıklar, açıklamalar, tablo/grafik etiketleri, gömülü veri kitaplarının metin etiketleri ve 16 konuşmacı notu İngilizce. Kaynak adları ve deney sayıları korunur; kişi/üniversite özel isimleri özgün yazılışındadır.

Kanıt: tools/translate_deck_english.py ve tools/finalize_english_deck.mjs; reports/research_delivery/english_translation_validation.json ve english_presentation_finalization.json. Paket/veri/yerleşim/font ve Artifact Tool yeniden import kontrolleri passed; gerçek PowerPoint üzerinden 1280×720 görüntülenen 16 slayt tek tek görsel incelendi, taşma görülmedi. Grafiklerin sayısal önbellekleri ve medya kaynakla aynı. Türkçe sunum, proposal, modeller ve ham veri değiştirilmedi; yeni deney yapılmadı.

Tek sonraki adım: kullanıcının İngilizce sunum üzerindeki somut içerik veya tasarım geri bildirimini işlemek.

Güncelleme: 29 Ekim 2026 · Aşama: ÖZGÜN BAU FORMATINDA PROPOSAL VE YENİDEN TASARLANMIŞ SUNUM HAZIR.

## Güncel revizyon — özgün proposal biçimi ve yeni sunum

Kullanıcı ilk proposal çıktısının verdiği formata uymadığını ve sunumu zayıf bulduğunu belirtti. İki teslim yeniden hazırlandı; aşağıdaki önceki teslim bölümü tarihsel sürümdür. Güncel dosyalar P/deliverables/2026-10-29/PROPOSAL_ORIGINAL_FORMAT_REVISED.docx ve PROJE_SUNUMU_YENI_TASARIM.pptx. Genel Türkçe rapor önceki sürümüyle geçerli.

Proposal özgün docs/BAU_English_Project_Proposal-2.docx paketinin kopyası üzerinden düzenlendi. Kapak piksel/XML olarak aynı; 4 section, A4, sol4cm/diğer2,5cm, Times New Roman12/1,5 satır, asılı kaynakça, kaynak başlık/tablo stilleri ve Roma/Arap sayfa sistemi korundu. Onay/etik, iki dilde özet, içindekiler, tablo/şekil listesi, kısaltmalar, beş ana bölüm ve A/B/C ekleri mevcut. Altı gözlenmiş deney Chapter4 altında; B kısa, D yok. Atıflar özgün dosya gibi yazar–yıl, 15 kaynak alfabetik. Son belge32 fiziksel sayfa,4 tablo,2 şekil. Kaynağın22 değiştirilmeyen paket parçası SHA/içerik olarak aynı; özgün SHA değişmedi.

Sunum16 slayt olarak yeniden tasarlandı: özgün IoT kapak illüstrasyonu, lacivert/kırık beyaz–yeşil/bakır tipografi, 7/1/1 rolleri, bölünmüş recall/FPR ölçekleri, yatay aile karşılaştırması, büyük bulgu sayıları, dış etiket kapsamı, eşik ve karma panel karşılaştırmaları.10 yerel düzenlenebilir grafik,3 tablo,16 kaynaklı konuşmacı notu ve10 gömülü grafik veri kitabı var. Pooled etiketi görünür metinde birleşik eşik olarak açıklandı. Görsel gerçek deney fotoğrafı diye sunulmadı.

Kontroller: inspect_proposal_template.py; revise_proposal_original_format.py; refresh_proposal_fields.ps1 + patch_proposal_field_cache.py (45 alan); render_revision.ps1 -Final/-Deck ve render_revision_pages.py. Şablondaki boş gizli run biçiminin yeni başlıklara taşınması ile şekil/caption ayrılması görsel kontrolde yakalanıp düzeltildi; tablo/metin sonundaki iki satırlık taşıma sayfaları metin tekrarları kısaltılarak giderildi. Gerçek Word32 sayfa ve PowerPoint16 slayt görsel kontrolü tamam. Sunum finalizer paket/yerleşim/font/veri/yeniden import passed. verify_research_revision.py sonucu REVISION_VERIFIED proposal_pages=32 source_sections=4 opaque_parts=22 cover_pixel_diff=0 slides=16 charts=10 tables=3 references=15. Kanıt P/reports/research_delivery/revision_validation.json ve presentation_v2_final_validation.json; özel şablon sözleşmesi/eşleme/QA P/deliverables/2026-10-29/.build/revision içinde.

Bilimsel sonuçlar, modeller, veriler ve eşikler değiştirilmedi; yeni fit/inference/Colab yok. Tam RQ5/temiz tekrar/kullanılmamış hedef ve kurumsal biçim/onay açık sınırları sürüyor. Önceki genel düzenli proposal ve14 slaytlık sunum güncel teslim değildir; geçmiş olarak korundu.

Tek sonraki adım: kullanıcının bu özgün şablonlu proposal ve yeniden tasarlanmış sunum üzerinde vereceği somut içerik/tasarım revizyonlarını işlemek.

## Güncel teslim — deneyler ve sonuçlar, akademik güçlendirme (29 Ekim)

Kullanıcının tüm çalışmaları birleştiren rapor, özgünden ayrı proposal ve anlaşılır görsel sunum isteği tamamlandı. Bu üst blok güncel durumdur; aşağıdaki oturumlar tarihsel kayıtlardır. P = Cyber_Audit_Codex_Project/Cyber_Audit_Codex.

P/deliverables/2026-10-29: GENEL_RAPOR_DENEYLER_VE_SONUCLAR.docx (Türkçe, 11 sayfa, 3 şekil); PROPOSAL_UPDATED_EXPERIMENTS_AND_RESULTS.docx (İngilizce + Türkçe öz, 16 sayfa, 15 kaynak, kısa Appendix B, Appendix D yok); PROJE_SUNUMU_DENEYLER_VE_SONUCLAR.pptx (14 slayt, 9 yerel düzenlenebilir grafik, 4 tablo, 14 konuşmacı notu, 9 gömülü grafik veri kitabı). Altı deney ailesini kapsamak için yaklaşık 10–12 slayt önerisi 14'e genişledi. Dosyalar gönderilmedi/yayınlanmadı. Özgün proposal SHA256 3a062906beb0cb8e70ee606381a3000c7fd2d832548a551a788b39656cf58d27 ile aynı. Model/veri/eşik/skor değişikliği, yeni fit veya inference yok; Colab açılmadı.

E1 ana CPU (81), E2 GPU/bütçe (162), E3 sağlamlık (468) ve açıklamalar (81), E4 eşleme/dış test (126), E5 eşik uyarlaması (36 eşik/216 çift), E6 ayrı karma eğitim (18 fit/216 koşul) deney–sonuç düzeninde birleştirildi. Kayıtlar bağımsız bilimsel tekrar veya eğitim sayısı diye toplanmaz. RF–LR AP farkı küçük ve betimleyicidir. İç yüksek recall dış ortamda düşük FPR garantisi değildir; eşik/karma veride yanlış alarm ile recall ödünleşimi ve negatif bulgular korunur. Karma deney eski ana sonuçların yerine geçirilmedi.

15 kaynak için hedefli birincil yayıncı/yazar araştırması; tam metin, indeksli yöntem ve yalnız özet/metadata erişimi ayrı kaydedildi. P/docs/ACADEMIC_SYNTHESIS_2026-10-29.md, LITERATURE_MATRIX son bölümü ve P/reports/research_delivery/source_register.json güncel. Kaynak numaraları bütün çıktılarda aynı. Sistematik derleme, yeni algoritma, ilk çalışma, yayınlar arası doğrudan üstünlük veya banka/sıfır-gün uygulama başarısı iddiası yok.

Kontrol: tools/build_research_delivery.py, plot_research_delivery.py, build_project_deck.mjs, export_project_deck.mjs; render_delivery_word.ps1 ve render_delivery_ppt.ps1 ile gerçek Word/PowerPoint'ten salt okunur görüntüler. Toplam 27 belge sayfası ve 14 slayt görsel incelendi. LibreOffice olmadığından DOCX için kurulu Word kullanıldı. Sunum finalizer paket/veri/font/yerleşim ve yeniden import passed. tools/finalize_research_delivery.py: DELIVERY_VALIDATION_PASSED documents=2 pages=27 slides=14 charts=9 tables=4 references=15 original_preserved=true. P/reports/research_delivery/delivery_validation.json SHA, atıf, sayfa/grafik/not ve giriş manifestini içerir. PDF/PNG yalnız özel QA ara çıktıları; istenen teslimler DOCX/PPTX.

Açık: tam T18/RQ5 ingestion/temsil/batch ölçek matrisi, temiz makine tekrar üretimi ve kullanılmamış normal hedef testi. T06 geniş sistematik/tüm tarihsel atıf kontrolü tamamlanmış sayılmaz. Kurumsal biçim/danışman/etik veya muafiyet teyidi bekler; mevcut raporlama teslimi bunların yerine geçmez.

Tek sonraki adım: bu üç çıktıyı program/danışman biçim gereklilikleriyle T01 kapsamında kontrol etmek ve somut revizyonları belirlemek.

## Tamamlandı — bağımsız karma veri GPU deneyi v1 (29 Ekim)

Kullanıcının eski eğitilmiş hali koruyarak ayrı deneysel karma eğitim/test isteği tamamlandı. Profil P/config/mixed_experiment_v1.json; P/artifacts/mixed_experiment_v1/gpu altında18 yeni cuML model,216 doğrulanmış koşul. Eski core/gpu_extension/robustness/external CPU-GPU/threshold artifact dosyalarının3.271 tanesi başlangıç SHA256/byte kaydıyla aynı. P/reports/mixed_experiment_v1/preservation_verification.json passed. Eski modeller/eşikler/skorlar ve ana akademik rapor/dashboards sonuçları bu deneyle değiştirilmedi.

İki önceden sabit capture-disjoint senaryo, fold1×3seed×LR/RF/IF;25k/model toplam kota8334N-BaIoT+8333IoT-23+8333Kitsune. A fitHue/Hakai/Fuzzing,calEcho,testTorii/Mirai/OS Scan. B fitEcho/Mirai/OS Scan,calHue,testHakai/Torii/Fuzzing. N-BaIoT cihaz3..9fit,cihaz2cal,cihaz1test. LR/RF aynı örnekler, IF benign-only. Parametreler orijinal kaynak seçimine göre sabit; yeni estimator CPU fallback yok. Eski9donmuşGPU25kmodel aynı test girdilerinde referans. Yeni source-only ve pooled-normal eşikler ayrı rapor; higher%99 strict >. Yeni sourcecal10k ile eski tam13113kalibrasyon farklı olduğundan fark yalnız eğitime nedensel atfedilmez.

Her test capture uniform sabit seed2701 ile en fazla100k satır; bilinmeyenler skorda korunur, metrik paydasından çıkarılır. Bu tamcapture metriği değil. Eğitim/cal ile tamtestyakalamaları arasındaki orijinal float64 kopyalar dışlandı. Bağımsız input_independent_checks.json:row/etiket kimliği, tamcapture hash ayrımı ve testörnekleme rekonstrüksiyonu passed. Önceki dış sonuçlar görüldüğü için keşifsel, yeni kör dış doğrulama iddiası yok. Hue/Echo eğitim/cal rolünde; ayrı görülmemiş benign-only testcapture yok.

Sonuç: RF A dış recall/FPR referans%68,35/%65,77→karma source_only%59,04/%47,37→pooled%34,24/%6,59. B%68,19/%37,30→%29,46/%4,63→%16,01/%3,52. Yanlış alarm düşerken saldırı yakalama da düşüyor. RF dışAP A0,74448→0,63609 ve B0,71780→0,67596. LRAP artışı sabit eşikte otomatik iyileşme sağlamadı. N-BaIoT cihaz1örneğinde karma source_onlyRF recallA%99,99/B%99,98, FPRA%0,47/B%0,86; donmuşreferans yaklaşık%100/%0,52. Tüm9cihaz korunum sonucu değildir. Yeni deney eski modelin yerine geçirilmedi.

Kanıt: P/reports/mixed_experiment_v1 verification.json216records+18fits, metrik1e-12;18reload maxskorfarkı0; split_verification/input_independent_checks/protection_before/preservation_verification. Komutlar prepare_mixed_experiment.py, audit_mixed_inputs.py, colab/mixed_gpu_runner.py, verify_mixed_experiment.py. İlk eksikseedçağrısı fitöncesi düzeltildi; first_attempt_gpu.log korundu. SonlogLRconvergence/line-search/Traceback0;Treelite referans uyumluluk uyarıları logda. pytest6 passed.

Teslim: P/docs/MIXED_EXPERIMENT_V1_RESULTS.md ve MIXED_EXPERIMENT_V1_README.md; yeni tablolar/figür P/reports/mixed_experiment_v1. Ayrı kalıcı yerel notebook P/notebooks/mixed_experiment_v1.ipynb; Colab'a açılabilir, Drive'a otomatik kaydedilmedi. public_bundle.tar392.642.560byte SHA de43c1820eba9b74fbac5688cd93e73fc35066174575ff95307e179b561239e5; çıktı42.846.853byte SHA de36c902e6923bbe244a9ae669aa0a09c499c827e6f04bc1f815338a1cfc1852.

Colab cyber-audit-mixed-v1 T4 durduruldu. Sunucuda0aktifoturum/atama, kullanım0,00birim/saat; runtime_closed.json. Token/şifre okunmadı. Ana akademik rapor/sunum/T18 kapanışı ayrı duruyor.

Tek sonraki bilimsel adım: yeni kör iddia için kullanılmamış normal testcapture ve grup-validasyon tasarımını belirlemek; v1 negatif sonuçlarına bakıp aynı testi kör diye yeniden sunma. Kullanıcı yeni ayar/eğitim yönü verene kadar bu deney ve eski referans korunur.

## Tamamlandı — ayrı normal trafikle eşik uyarlaması (29 Ekim)

Kullanıcı yalnız ilk adımı bu gece bitirmeyi, karma veri eğitimini yarına bırakmayı istedi. P/config/external_threshold_adaptation_v1.json uyarlanmış sonuçlar hesaplanmadan önce yazıldı. Dış ilk sonuçlar zaten görüldüğünden keşifsel etiketli uyarlama; kör bağımsız test değildir. İki ayrı senaryo: Hue-only ve Echo-only bilinen normal etiketlerle higher%99 eşik, strict >. Her birinde diğer6 tam yakalama test; kalibrasyon yakalaması kendi testine girmez. Bu, farklı cihaz/yakalama kalibrasyonu olup aynı hedef cihazın yeni normal trafiğine eşdeğer sayılmaz. İyi görünen kalibratör seçilmedi. Model/ölçekleyici/sıralama sabit, yeni fit0 ve inference0; mevcut CPU/GPU skorları kullanıldı, Colab açılmadı.

36 eşik +216 baseline/uyarlama eşleştirilmiş koşul tamamlandı. P/reports/threshold_adaptation/verification.json sorted quantile + bağımsız sklearn confusion kontrolleri passed;126 giriş skor dosyası SHA doğrulandı. Hue16.747 ve Echo396.638 destek kontrollü normal paket kalibrasyona girdi, belirsizler dışarıda. Kaynak fold1×3seed×LR/RF/IF×2backend kapsamı korunur. AP/ROC sıralaması değişmez; yalnız işletim noktası değişir. Koşullar/seed/paketler bağımsız ağ sayısı değildir.

Sonuç: Echo kalibrasyonu RF CPU6-yakalama ortalama FPR%53,06→%9,54 ve5 saldırılı-yakalama recall%81,72→%30,30; GPU FPR%51,08→%13,74, recall%75,69→%34,11. Hakai/Torii RF recall her iki backend%0; Fuzzing recall CPU%0,03/GPU%0,12. Hue kalibrasyonu CPU FPR%67,49→%63,16, recall%81,72→%59,04; GPU FPR%65,82→%62,65, recall%75,69→%55,66. İki senaryonun panelleri farklı; ortalamalar kalibratör üstünlük testi değil. Yalnız eşik aktarımı bu pilotta dengeli düzelme sağlamadı, tüm aynı-cihaz kalibrasyonlarının başarısızlığı kanıtlanmadı. Torii/Mirai etiket kapsamı ve legacy özellik sınırları devam eder.

Teslim: P/docs/THRESHOLD_ADAPTATION_RESULTS.md; P/artifacts/threshold_adaptation thresholds/conditions/input_manifest.json; P/reports/threshold_adaptation paired_conditions/capture_means/descriptive_macro/thresholds.csv. Komutlar evaluate_threshold_adaptation.py ve verify_report_threshold_adaptation.py. Akademik üretici yeni threshold_writeup.py üzerinden §4.4 ekler; idempotent üretim +8 sekmeli dolu AppTest passed, pytest6 passed. Ana modeller/eşikler/dış skorlar değiştirilmedi. Bilimsel karar DECISION_LOG içinde.

Tek sonraki adım (kullanıcının yarına bıraktığı iş): karma veriyle GPU-native yeniden eğitim için cihaz/yakalama bazlı eğitim–kalibrasyon–test ayrımını ve eşit bütçeli karşılaştırma profilini hazırlamak. Görülmüş dış veriler geliştirme kanıtıdır; yeni kör başarı iddiasına kullanılmamış hedef gerekir. Bu gece karma veri eğitimi başlatılmasın.

## Tamamlandı — 29 Ekim dış veri eşleme ve CPU/Colab pilotu

Kullanıcının önce yeni veriyi mevcut test sözleşmesine eşleme, sonra CPU ve Colab test/rapor isteği tamamlandı. P/data/external_aligned altında 7 tam yakalama, 4.669.610 satır, kaynakla aynı ad/sırada 115 özellik ve ayrı metadata mevcut. Kaynak ham veri ve özgün ana CPU/GPU deneyleri korundu; yeni estimator fit sayısı 0.

Eşleme: P/tools/check_external_feature_fixture.py ve sabit AfterImage sürümü; özgün Kitsune OS Scan PCAP ilk1.000 geliştirme + sonraki20.000 held-out paket, 115 özellik rtol/atol1e-5 içinde mismatch0. H grubu, çift-kapsamlı HH/HpHp, std/magnitude/radius, frame uzunluğu ve sıfır başlangıçlı jitter sözleşmesi doğrulandı. Jitter capture epoch artefaktı sınırı açık; fixture her protokolün veya özgün N-BaIoT PCAP üretiminin doğrulaması değildir. Kaynak kod/lisans/commit P/sources/extractor_history altında.

IoT-23 etiketleri çift yönlü tuple/zaman aralığıyla bağlandı. Ek paket-destek QA ilk CPU çıkarımı sonrası sayım aşımı buldu; aşan flow etiketlerinin tamamı belirsiz yapıldı (Hue32/Torii18.190/Mirai15.131 paket). Model skorları kullanılmadı/değişmedi, ilk etiket/skor kayıtları korundu. Final CPU metrikleri v2 etiketlerle yeniden hesaplandı; GPU ilk kez v2 ile skorlandı. Bilinen etiket: Hue16.747/21.664; Echo396.638/398.312; Hakai16.677/23.623; Torii23.016/50.156; Mirai160.824/233.865. Kitsune3.941.990/3.941.990. Sonuçlar yalnız destek kontrollü bilinen alt küme için; belirsizler benign yapılmadı. Tüm paketler özellik geçmişinde ve skorlarda korundu.

Kapsam dış skorlar öncesi seçilen ilk leksikografik kaynak fold device_1 × 3seed × LR/RF/IF = 9 donmuş model/backend × 7 hedef: CPU63 + GPU63 =126 passed. Tüm9 kaynak fold paneli değildir. Profil P/config/external_eval_v2.json SHA256 b9a4ff38bd489c812a37604dc2a74f2c44a5f7b59e04bc746ed175e14ad19f0b; v1/düzeltme tarihi korunur. Hedef scaler/eşik/model seçimi yok; kaynak strict > eşikleri sabit. CPU float64 ve GPU float32 taşıma/orijinal LR float64; farklı sklearn/cuML fit'leri saf donanım karşılaştırması değildir.

Kanıtlar P/reports/external_eval/verification.json:126 kayıt metrik yeniden oluşturma1e-12, etiket/satır/eşik/GPU-native kontrolü passed; gpu_reload_verification.json:63 ilk min(50k,capture) parti yeniden yükleme karşılaştırması maksimum fark0. Treelite sürüm uyarıları logda korunur. evidence_manifest.json kaynak model/özellik/etiket/skor hash zinciri, aktarım modelleri özgün kaynakla eşit; delivery_checks.json akademik üretim idempotent + dashboard8 sekme passed; pytest6 passed. P/reports/external_data feature_fixture_probe/alignment_independent_checks/label_support_corrections/exact_overlap kanıtları mevcut. 4.669.610 hedef vektöründe kaynakla tam float64 ortaklık0; yakın tekrar bağımsızlığı kanıtı değildir.

Sonuç: RF Echo benign FPR CPU%96,47 / GPU%96,70; Kitsune Fuzzing/OS Scan yaklaşık%100. Mirai RF recall%74,33/%73,95, FPR%86,19/%86,30. Hakai RF recall/FPR CPU%81,88/%7,00 ve GPU%73,53/%0,98; Torii recall%52,48/%31,04 fakat etiket kapsamı%45,89. İç yüksek benchmark başarıları yeni ortamda evrensel başarı sayılmaz; yüksek recall+yüksekFPR başarısız işletim noktasıdır. Tek nedensel açıklama veya fiziksel cihaz benzerliği kanıtlanmadı.

Teslimler: P/docs/EXTERNAL_EVALUATION_RESULTS.md; P/reports/external_eval capture_means/runs/dataset_means.csv, external_operating_points.png. P/docs/PROPOSAL_CONTINUATION.md §4.3 ve akademik tartışma üretici üzerinden güncellendi; MODEL_LIMITATIONS, EXTERNAL_DATASET_PLAN ve interim final_validity_review güncel. Final DOCX/sunum ve tam T18/RQ5 hâlâ ayrı iştir. Son skorlar P/artifacts/external_cpu_v2 ve external_gpu; ilk CPU etiket kayıtları external_cpu altında.

Colab cyber-audit-external T4 durduruldu; sunucuda0 aktif oturum/atama, kullanım0,00birim/saat doğrulandı. İndirilen 116.738.644byte sonuç arşivi SHA256 31cb0ed6f333f70a5ff08ffe6bc9bbf1a0aefa413108962c5c7c0375274b0d57. runtime_closed.json kanıtı mevcut. Token/şifre içerikleri okunmadı.

Tek sonraki bilimsel adım: aynı donmuş ayarlarla diğer8 kaynak fold panelini genişletmek için ayrı kapsam/profil hazırlamak. Yeni geliştirmede bu görülen dış verileri yeniden kör test diye kullanma; ayrı kullanılmamış hedef gerekir. Ana deneyi yeniden eğitme.

## Son oturum — dış veri pilotları ve akademik güçlendirme tamam

Kullanıcı bağımsız veri araştırma/indirme ve akademik güçlendirmeyi açıkça yetkilendirdi. Mevcut N-BaIoT kopyası yeniden indirilmedi/eşlenmedi. archive/external_datasets içine IoT-23 resmi v2'den 5 tam yakalama (523.594.863 byte), Kitsune yazarının kamu Kaggle yayınından tam OS Scan/Fuzzing özellik+etiket ZIP'leri (3.162.148.798 byte) indirildi. Toplam 25 manifest dosyası, 3.685.743.661 byte. SHA-256/byte ve ZIP CRC kontrolü geçti. Büyük Somfy yakalaması zaman aşımıyla pilot dışı; yarım aktarımlar temizlendi. CICIoT2023 aday, resmi form/sunucu hatası nedeniyle indirilmedi; kişisel bilgi gönderilmedi.
Native katman P/data/external: IoT-23 38.583 flow etiketi ve 727.620 paketli PCAP; Kitsune 3.941.990 satır × 115 numeric özellik, ayrı metadata/etiket dosyaları. P/reports/external_data/verification.json 7 senaryoda edinim/native hazırlık passed. Kitsune nonfinite 0, özellik/etiket satır sayıları eşleşti. Torii'de yalnız 16 malicious flow var; bütün malware capture saldırı sayılmaz. Sonuç/skor temelli seçim yapılmadı.
Önemli teknik kapı: Kitsune headerless 115 sütunun semantik sırası kaynakla henüz doğrulanmadı; güncel Kitsune netStat kodu 100 özellik döndürüyor. IoT-23 native14 flow özelliği 115 paket istatistiği değildir; PCAP'tan sabit sürüm çıkarım + zaman/5tuple etiket hizası gerekiyor. P/config/external_pilot_draft_v1.json allow_external_inference=false. Dış model skoru/eğitim yok; indirme dış test tamamlandı anlamına gelmez.
Akademik P/docs/PROPOSAL_CONTINUATION.md güçlendirildi: §4.2 doğrulanmış 468 kayıt, AP/karar eşiği ayrımı, en kötü cihaz, RQ1–RQ5 yanıtları, katkı/literatür ve geçerlilik sınırları. src/cyber_audit/academic_writeup.py üretir; report.py tekrar üretimde korur. Yakın Catillo 2023 / Cantone 2024 / Yue 2026 / etiket harmonizasyonu 2026 çalışmaları matrise eklendi; doğrudan 429/403 ve indeksli metin erişimleri açık. İlk-kez iddiası yok. T06 sistematik/tüm atıf kontrolü hâlâ tam kapanmış değil.
Belgeler: P/docs/EXTERNAL_DATASET_PLAN.md, MODEL_LIMITATIONS.md, P/reports/final_validity_review.md (interim, final akademik onay değil). Orijinal DOCX/ana protokol/sonuçlar korunur. Komutlar: download_external_pilots.py, download_kitsune_author.py; stage_external_pilots.py iot/kitsune; verify_external_staging.py geçti. Akademik bölüm tekrar üretim kontrolü geçti, pytest 6 passed. Yeni GPU oturumu açılmadı, yeni estimator fit'i 0.
Tek sonraki adım: 115-özellik semantik sözleşmesini sabit sürüm/fixture ile doğrulamak ve IoT-23 paket–flow etiket eşlemesini hazırlamak; bundan önce dış model testi başlatılmasın.

## Tamamlandı — mevcut veri sağlamlık geliştirmeleri

Kullanıcının yerel ve GCP/Colab geliştirme isteği tamamlandı; yeni dış veri eklenmedi. Ayrı Colab T4 / cuML 26.10 profilinde 468/468 koşul kaydı indirildi ve yerelde doğrulandı. Ana CPU ve önceki GPU referansları korundu. Profil: P/config/robust_profile_v1.json. Sonuçlar çekirdek deney görüldükten sonra belirlenmiş ikincil/keşifsel analizlerdir.
T15 random-row 60/20/20 ilk atama + test korunarak hash temizliği; T16 uzun decay çıkarma, alternatif kalibrasyonda yeni kaynak içi seçim, tam örtüşme referansı, %0,1/%1/%5 kaynak eşikleri, ortak alt tip ve önceki 25k/100k karşılaştırması tamam. Yeni Mirai/Gafgyt aile dışlama uzantıları ayrı etiketli. T17 mevcut 81 CPU referans modelinde RF path-dependent TreeSHAP, LR logit katkıları ve IF benign sapmaları/kararlılık analizleri tamam; IF SHAP diye sunulmaz. Yeni CPU estimator fit'i 0.
Kanıtlar: P/reports/robustness/gpu_verification.json 468 passed (1e-12 metrik yeniden oluşturma, gerçek örnek/etiket/cihaz/hash kontrolleri); matched_supervised_verification.json 156 LR/RF çifti passed; local_verification.json 81 açıklama/81 benzersiz-vektör metriği passed. RF SHAP yeniden oluşturma azami hata 6,66e-16. 18 GPU model yeniden yükleme kontrolü passed (eşleşen 50k partiler). pytest 6 passed; son dolu dashboard AppTest 7 sekme passed; grafik görsel olarak kontrol edildi.
Ana bulgular: çok cihazlı benzersiz vektörler benign 3, saldırı 1.871.050; ikili etiket çelişkisi 0. GPU RF ana recall/FPR %99,9691/%2,4940; alternatif kalibrasyon %99,9808/%5,2376; uzun decay çıkarma %99,9449/%3,0463. Gafgyt eğitimden çıkarılınca RF recall %83,1079; Mirai çıkarılınca %97,3165, LR %55,0548. Aynı test ailesi için ana RF recall sırasıyla %99,9554 ve %99,9995. Aile uzantısı sabit C/depth kullandığından fark yalnız aile etkisi diye sunulmaz. GPU kaynak %0,1 eşik senaryosunda RF recall %99,9461/FPR %0,5553; ana eşik değiştirilmedi.
Teslimler: P/docs/ROBUSTNESS_RESULTS.md, LOCAL_DATA_DIAGNOSTICS.md; CSV ve grafikler P/reports/robustness; modeller/örnekler/skorlar P/artifacts/robustness; arşiv P/artifacts/robust_download (SHA256 29e5502981ec1bc5ef02eb29767072af07df8b9eb5edf46b3794dd30d662111d). İlk JSON int64 kayıt hatası düzeltildi; ilk 81 sonuç korunarak devam edildi, ilk hata ve log arşivde. Treelite uyumluluk uyarıları korundu, LR line-search/convergence uyarısı 0. İlk interventional RF SHAP kontrolü geçmeyince raporlanmadı; doğrulanan path-dependent yöntem kullanıldı.
Colab cyber-audit-robust durduruldu: 0 aktif atama, 0,00 birim/saat. Token/şifre okunmadı veya aktarılmadı. Bilimsel kararlar P/docs/DECISION_LOG.md içinde.
Tek sonraki adım: bağımsız dış veri pilotunun özellik/etiket eşleme ve değerlendirme protokolünü tasarlamak. Dış veri indirilmedi. Marka/model grubu dışlama ayrıca yapılmadı; T18 ve final akademik belge/sunum kapanışı ayrı duruyor. Ana deney yeniden başlatılmasın.

## Son oturum — yüksek başarının eleştirel incelenmesi

Kullanıcının isteğiyle mevcut CPU/GPU raporları, örnekleme/hash kodu ve hedefli birincil internet kaynakları incelendi. P/docs/CRITICAL_RESULTS_REVIEW.md ve kısmi P/docs/LITERATURE_MATRIX.md eklendi; bilimsel yorum P/docs/DECISION_LOG.md'ye kaydedildi. T06 tümüyle tamamlanmadı. Eğitim, ham veri, ana protokol ve ana rapor sonuçları değiştirilmedi.
Kanıt: PowerShell ile data_inventory/core_device_means/baseline_reference/partition_exclusions/threshold_sensitivity özetleri hesaplandı. Tekrar satırı %64,8476; benzersiz vektörlerin %75,3644'ü çok cihazlı. RF ortalama FPR %2,5269, cihaz 6 %9,5986. Kayıtlı %0,1 kaynak hedefinde RF test FPR yaklaşık %0,64, recall %99,95; ana eşik test sonucuna göre değiştirilmez. Meidan 2018 ve Arp 2022 birincil metinlerinin ilgili bölümleri okundu; diğer kaynakların kısmi/403 erişimi matriste işaretli. Yerel Kaggle kaynak eşlemesi veya yeniden indirme yapılmadı. Yeni test/eğitim yok; mevcut verification.json 81/81 ve 81 iç fold passed kaydı incelendi.
Tek sonraki teknik adım: kayıtlı T15 random-row referansını ayrı GPU-native profil/çıktı alanıyla uygulamak; devamında T16 eşik taşınabilirliği ve özellik duyarlılığı. Ana deney tekrar başlatılmasın.

## Rapor güncellemesi

Kullanıcının isteğiyle GPU hız/kalite ve 25k–100k bütçe karşılaştırması deneysel bulgu olarak ana İngilizce proje devamına eklendi: P/docs/PROPOSAL_CONTINUATION.md §4.1, Tablo 4.1/4.2 ve Bölüm 5 tartışması.
Metin doğrulanmış CSV/JSON'dan src/cyber_audit/gpu_writeup.py ile üretilir; CPU veya GPU raporu tekrar üretildiğinde korunur. Türetilmiş farklar P/reports/colab_gpu/training_budget_changes.csv içinde.
RF recall farkı +0,0057 yüzde puan, FPR farkı +1,2645 yüzde puan. Süreler tek cihaz/seed sınırlı sklearn/cuML karşılaştırmasıdır; genel hız veya GPU kaynaklı yanlış alarm nedenselliği iddiası yok.

## Tamamlandı — Colab GPU uzantısı

Kullanıcı şifre kontrolü ve GPU odaklı test istedi. Proje dosyalarında aday şifre/Google token biçimi yok (54 dosya); Google şifresi görülmedi/kaydedilmedi. OAuth token dosyasının yalnız izinleri kontrol edildi: 600; içeriğini okuma.
Colab oturumu cyber-audit-gpu test sonunda durduruldu; son aktif atama 0, kullanım 0 birim/saat. Tesla T4, izole ortam /content/cyber_gpu_clean, cuML 26.10.00 kullanıldı.
Son profil config/gpu_profile_v2.json: 25k/100k × 9 cihaz × 3 seed × 3 model = 162 doğrulanmış koşul. İlk v1 162 GPU koşusu tamamlandı; v2'de LR için 54 koşu GPU float64/tol1e-4 ile düzeltildi, 108 RF/IF sonucu değişmeden kaynak hash'leriyle alındı. V2 LR uyarısı 0.
Kompakt kamu verisi 737 MB; tüm 7.062.606 satır eşlemelerle korunur, GPU özellik dtype float32.
Tüm sonuçlar indirildi: P/artifacts/gpu_extension; 162 kayıt metrik/satır/ayrım kontrolü geçti. 25k GPU örneklerinin 81'i CPU referansıyla eşleşiyor. Tepe GPU kullanımı %99, bellek 2899 MiB. Örnek 3 model aynı parti boyutunda yüklenince skor farkı 0.
Özet/kanıt: P/reports/colab_gpu/; rapor P/docs/COLAB_GPU_RESULTS.md. Ekranda Colab GPU sekmesi var, AppTest geçti, HTTP sağlık 200.
100k sınırlı aynı-Colab CPU/GPU fit ölçümleri: LR 1,956/0,179 sn; RF 41,253/3,442 sn; IF 0,681/0,039 sn. Bunlar iki CPU iş parçacıklı referans ve farklı sklearn/cuML uygulamalarının iş akışı karşılaştırması; genel donanım hız garantisi değil.
Gelecek eğitimler kullanıcı yönüyle GPU odaklı. CPU dosya/metadata/doğrulama ve açıkça sınırlı benchmark için kullanılabilir; estimator fallback yasak. Ana CPU protokolü ve dosyaları korunur.

## Colab bağlantısı — son ek

Kullanıcı terminalden Colab bağlantısı istedi; Google OAuth'u kendisi tamamladı.
WSL2 Ubuntu-24.04, Linux colab-agent kullanıcısı ve /opt/colab-cli ortamında google-colab-cli 0.7.5 kuruldu.
Yerel tools/colab/remote_probe.py, uzak Tesla T4 (15.360 MiB, Python 3.13.16, 2 CPU) üzerinde çalıştı.
JSON ve notebook kanıtları P/reports/colab_connection.*; kullanım P/docs/COLAB_CONNECTION.md.
Windows kısayolu P/tools/colab/colab.ps1. Tokenlar Linux özel dizininde; içeriklerini okuma/raporlama.
Test oturumu durduruldu; son kullanım 0 aktif atama ve 0 birim/saat. Veri aktarımı veya GPU eğitimi henüz yapılmadı.
Yeni Colab işi ayrı profil/çıktı alanıyla yapılmalı; yerel donmuş ana deneyin üstüne yazılmamalı.

## Güncel talimat ve yürütme

Kullanıcı Kaggle verisini doğru kabul ediyor: yeniden indirme/kaynak karşılaştırması yok. VS Code açıldı, Python 3.11 .venv ve paketler kuruldu. Kod P/src/cyber_audit içinde. Ana deney 81/81 bitti; ilk 6 yöntem testi ve son kayıt doğrulamaları geçti.

P içinde `.venv\Scripts\python.exe run_main.py` tamamlanan işleri atlayarak devam eder; şu an ana deney süreci bitti, yeniden eğitim gerekmiyor. Sonuç ekranı http://127.0.0.1:8501 üzerinde çalışıyor; PID P/reports/dashboard.pid içinde. Windows Store Python sandbox içinde engellenebilir; normal erişim yetkisi kullanıldı.

Güncel teslimler proposal devamı ve proje sunumudur; savunma yok. Eski takvim dikkate alınmaz. Ana deneyi bugün bitirme hedefi gerçekleşti.

## Yerler ve durum

- P = `Cyber_Audit_Codex_Project/Cyber_Audit_Codex/`; D = `archive/dataset/`.
- T00/T02 tamam; T03 dış kaynak işi kullanıcı yönüyle atlandı.
- T04/T05 teknik hazırlık tamam: 7.062.606 satır, 115 özellik, 89 trafik CSV; Parquet ve mmap cache hazır.
- T07–T12 ana deney için uygulandı: seed 17/42/2026, 25k fit bütçesi (pilot sonrası sonuçlardan önce), üç iç grup katı, signed-log, higher %99 ve strict >. Donmuş config P/config/protocol_v1.json.
- T13 tamam: 81/81 son değerlendirme, 324 iç aday fit'i. Toplam 63.563.454 test skoru kaydedildi.
- T14 ana betimsel tablolar hazır; P/reports/core_*.csv, h1_paired_device_ap.csv, subtype_recall.csv ve threshold_sensitivity.csv.
- İlk 6 yöntem testi başarılı, pip check temiz. Sonuç ekranı Streamlit AppTest ile hatasız açıldı.
- 81 kayıt metrik yeniden hesaplama + 81 iç kat ayrımı geçti. İlk cihazın 9 modeli refit edildi; en büyük skor farkı 3,33e-16. Temiz makine/ortamda tüm deneyi yeniden çalıştırma yapılmadı.
- Donanım: Ryzen 7 5800U, 8 çekirdek/16 mantıksal işlemci, yaklaşık 16 GB RAM; işler 4 thread ile sınırlı.
- T06 hedefli literatür, T15–T18 ek analiz/SHAP/tam mühendislik ve final belge/sunum henüz tamamlanmadı. Temel dashboard ve ana kanıt kayıtları hazır; tam T19–T22 kapanışı ek analizlere bağlı.
- T01 akademik tarih/onay bilgisi bilinmiyor; kullanıcı bu bilgiyi yürütme engeli yapmamayı istedi.

## Sonraki adım

Ana deney tekrar başlatılmasın. Önce P/docs/MAIN_EXPERIMENT_RESULT.md'yi oku.
P/docs/PROPOSAL_CONTINUATION.md İngilizce gözlenmiş ana sonuç taslağı ve ADIM_ADIM.md kılavuzu hazır.
Tamamlanma kanıtı P/reports/core_completion.json ve verification.json; ikisi başarılı.
Sıradaki teknik iş T15 kayıtlı random-row referansı, ardından T16/T17; sonuçlara göre ana protokol değiştirilmez.
Final akademik rapor biçimi ve proje sunumu daha sonra tamamlanacak.

## Yöntem sınırları

7 fit + 1 ayrı kalibrasyon + 1 test; üç iç cihaz-grup katı. Metadata modele girmez.
LR/RF aynı örnekler, IF benign-only. Öğrenilen dönüşümler eğitimde.
Test etiketiyle seçim veya test yüzdeliğiyle eşik ayarı yok. Hash hijyeni test satırlarını değiştirmez ve açıklanır.
AP birincil, cihazlar eşit ağırlıklı; FPR daima recall ile. Appendix D geri gelmez, B büyütülmez.
Plan kartı → gerekli kod/kaynak → kabul kontrolü → kısa durum kaydı. Yapılmayan işi tamamlandı yazma.
