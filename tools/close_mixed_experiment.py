"""Close the isolated experiment, retaining the old report/model state."""
import json,re
from cyber_audit.common import ROOT,REPORTS,WORKSPACE,save_json,stamp
folder=REPORTS/'mixed_experiment_v1'
v=json.loads((folder/'verification.json').read_text());assert v['status']=='passed' and v['records']==216 and v['old_artifact_files_unchanged']==3271
preserve=json.loads((folder/'preservation_verification.json').read_text());assert preserve['status']=='passed'
save_json(folder/'runtime_closed.json',{'checked_utc':stamp(),'session':'cyber-audit-mixed-v1','stopped':True,'active_assignments':0,'usage_units_per_hour':0,'evidence':'CLI stop Session terminated; sessions No active sessions found on server; usage0.00/hr, active assignments0'})
report=ROOT/'docs/MIXED_EXPERIMENT_V1_RESULTS.md';text=report.read_text(encoding='utf-8')
text=re.sub(r'<!-- MIXED_CONCLUSION_BEGIN -->.*?<!-- MIXED_CONCLUSION_END -->','',text,flags=re.S)
text+='''

<!-- MIXED_CONCLUSION_BEGIN -->
## Sonuçların değerlendirmesi

Eski eğitilmiş hal korundu:3.271 artifact dosyasının tamamı başlangıç SHA256/byte kaydıyla aynı.18 yeni model yalnız ayrı mixed_experiment_v1/gpu dizinindedir. Bu çalışma eski modelin yerine geçirilmedi. Colab T4 sonuçlar indirildikten sonra kapatıldı; aktif atama0, kullanım0,00birim/saat.

RF dış-test ortalamaları A panelinde eski recall/FPR%68,35/%65,77; karma source_only%59,04/%47,37; karma pooled_benign%34,24/%6,59 oldu. B panelinde eski%68,19/%37,30; karma source_only%29,46/%4,63; karma pooled_benign%16,01/%3,52. Her panel3 dış capture eşit ağırlığıdır, üç seed capture içinde ortalanır. Paneller farklı hedefleri içerir; birbirlerine üstünlük testi değildir.

Yanlış alarmı azaltmak tek başına yeterli düzelme sağlamadı; saldırı yakalama kaybı büyük. RF dış AP de A panelinde0,74448→0,63609 ve B panelinde0,71780→0,67596 oldu. LR AP yükseldi (A0,65569→0,70897; B0,42437→0,56807), fakat seçili eşikte recall/FPR dengesi otomatik düzelmedi. IF normal eğitimin kapsamına duyarlı ve sabit eşikte çok düşük recall üretti. Bu pilotta evrensel kazanan veya çözüldü iddiası yoktur.

Eski N-BaIoT cihaz1 test örneğinde karma source_only RF recall A%99,99/B%99,98; FPR A%0,47/B%0,86. Sabit referans aynı örnekte yaklaşık%100 recall/%0,52FPR. Bu, tek kaynak cihazı ve100k örnek için sınırlı korunum bulgusudur; tüm dokuz cihazda korunum ölçülmedi.

Bu v1 eski kaynakta seçilmiş ayarları ve25k toplam eğitim bütçesini kullanır. Karma modelde N-BaIoT payı8334'e iner; daha fazla veriyi daha büyük toplam bütçeyle ekleme deneyi değildir. Yeni dağılıma uygun kaynak içi grup seçimi, yeni bağımsız normal capture ve özellik artefaktları ayrı araştırma gerektirir. Bu sonuç bütün karma eğitim stratejilerinin başarısız olduğunu göstermez. Görülen test sonuçlarına göre bu oturumda yeniden ayar/örnek/kalibratör seçimi yapılmadı.

İlk çalıştırma eksik seed çağrısıyla ilk yeni fit öncesi durdu; ilk hata logu korundu, çağrı düzeltildi. Son216 kayıt ve18 fit tam doğrulandı;18 model reload eşleşmesi maksimum skor farkı0. Son logda LR line-search/convergence veya Traceback eşleşmesi yok; eski referans model yüklemesinin Treelite sürüm uyarıları korunur. Mevcut yöntem testleri6 passed.

Kalıcı yerel notebook: notebooks/mixed_experiment_v1.ipynb. Colab'a notebook olarak açılıp Drive'a kopyası kaydedilebilir; Google Drive'a otomatik kaydedilmedi. Notebook kod hücreleri sözdizimi kontrolünden geçti; gerçek CLI çalıştırması ve çıktı kanıtları rapor klasöründedir. Grafik: reports/mixed_experiment_v1/mixed_rf_operating_points.png.
<!-- MIXED_CONCLUSION_END -->
'''
report.write_text(text,encoding='utf-8')
dev=WORKSPACE/'DEVAM.md';old=dev.read_text(encoding='utf-8')
begin='## Devam eden — bağımsız karma veri GPU eğitimi';end='## Tamamlandı — ayrı normal trafikle eşik uyarlaması (29 Ekim)'
assert begin in old and end in old
new='''## Tamamlandı — bağımsız karma veri GPU deneyi v1 (29 Ekim)

Kullanıcının eski eğitilmiş hali koruyarak ayrı deneysel karma eğitim/test isteği tamamlandı. Profil P/config/mixed_experiment_v1.json; P/artifacts/mixed_experiment_v1/gpu altında18 yeni cuML model,216 doğrulanmış koşul. Eski core/gpu_extension/robustness/external CPU-GPU/threshold artifact dosyalarının3.271 tanesi başlangıç SHA256/byte kaydıyla aynı. P/reports/mixed_experiment_v1/preservation_verification.json passed. Eski modeller/eşikler/skorlar ve ana akademik rapor/dashboards sonuçları bu deneyle değiştirilmedi.

İki önceden sabit capture-disjoint senaryo, fold1×3seed×LR/RF/IF;25k/model toplam kota8334N-BaIoT+8333IoT-23+8333Kitsune. A fitHue/Hakai/Fuzzing,calEcho,testTorii/Mirai/OS Scan. B fitEcho/Mirai/OS Scan,calHue,testHakai/Torii/Fuzzing. N-BaIoT cihaz3..9fit,cihaz2cal,cihaz1test. LR/RF aynı örnekler, IF benign-only. Parametreler orijinal kaynak seçimine göre sabit; yeni estimator CPU fallback yok. Eski9donmuşGPU25kmodel aynı test girdilerinde referans. Yeni source-only ve pooled-normal eşikler ayrı rapor; higher%99 strict >. Yeni sourcecal10k ile eski tam13113kalibrasyon farklı olduğundan fark yalnız eğitime nedensel atfedilmez.

Her test capture uniform sabit seed2701 ile en fazla100k satır; bilinmeyenler skorda korunur, metrik paydasından çıkarılır. Bu tamcapture metriği değil. Eğitim/cal ile tamtestyakalamaları arasındaki orijinal float64 kopyalar dışlandı. Bağımsız input_independent_checks.json:row/etiket kimliği, tamcapture hash ayrımı ve testörnekleme rekonstrüksiyonu passed. Önceki dış sonuçlar görüldüğü için keşifsel, yeni kör dış doğrulama iddiası yok. Hue/Echo eğitim/cal rolünde; ayrı görülmemiş benign-only testcapture yok.

Sonuç: RF A dış recall/FPR referans%68,35/%65,77→karma source_only%59,04/%47,37→pooled%34,24/%6,59. B%68,19/%37,30→%29,46/%4,63→%16,01/%3,52. Yanlış alarm düşerken saldırı yakalama da düşüyor. RF dışAP A0,74448→0,63609 ve B0,71780→0,67596. LRAP artışı sabit eşikte otomatik iyileşme sağlamadı. N-BaIoT cihaz1örneğinde karma source_onlyRF recallA%99,99/B%99,98, FPRA%0,47/B%0,86; donmuşreferans yaklaşık%100/%0,52. Tüm9cihaz korunum sonucu değildir. Yeni deney eski modelin yerine geçirilmedi.

Kanıt: P/reports/mixed_experiment_v1 verification.json216records+18fits, metrik1e-12;18reload maxskorfarkı0; split_verification/input_independent_checks/protection_before/preservation_verification. Komutlar prepare_mixed_experiment.py, audit_mixed_inputs.py, colab/mixed_gpu_runner.py, verify_mixed_experiment.py. İlk eksikseedçağrısı fitöncesi düzeltildi; first_attempt_gpu.log korundu. SonlogLRconvergence/line-search/Traceback0;Treelite referans uyumluluk uyarıları logda. pytest6 passed.

Teslim: P/docs/MIXED_EXPERIMENT_V1_RESULTS.md ve MIXED_EXPERIMENT_V1_README.md; yeni tablolar/figür P/reports/mixed_experiment_v1. Ayrı kalıcı yerel notebook P/notebooks/mixed_experiment_v1.ipynb; Colab'a açılabilir, Drive'a otomatik kaydedilmedi. public_bundle.tar392.642.560byte SHA de43c1820eba9b74fbac5688cd93e73fc35066174575ff95307e179b561239e5; çıktı42.846.853byte SHA de36c902e6923bbe244a9ae669aa0a09c499c827e6f04bc1f815338a1cfc1852.

Colab cyber-audit-mixed-v1 T4 durduruldu. Sunucuda0aktifoturum/atama, kullanım0,00birim/saat; runtime_closed.json. Token/şifre okunmadı. Ana akademik rapor/sunum/T18 kapanışı ayrı duruyor.

Tek sonraki bilimsel adım: yeni kör iddia için kullanılmamış normal testcapture ve grup-validasyon tasarımını belirlemek; v1 negatif sonuçlarına bakıp aynı testi kör diye yeniden sunma. Kullanıcı yeni ayar/eğitim yönü verene kadar bu deney ve eski referans korunur.

'''
a=old.index(begin);b=old.index(end,a);dev.write_text(old[:a]+new+old[b:],encoding='utf-8')
log=ROOT/'docs/DECISION_LOG.md';t=log.read_text(encoding='utf-8')
title='### Mixed v1 observed completion and preservation'
assert title not in t
t+='''

### Mixed v1 observed completion and preservation

All18 new GPU fits,216 condition metric reconstructions at1e-12 and18 matching-batch model reload checks passed (maximum score error0). Independent original-row label/uniform sample/group role/full-capture exact-hash checks passed. All3,271 previously recorded artifact files remain byte/SHA-identical. New models are only under artifacts/mixed_experiment_v1/gpu; old trained states and original main academic results are retained. First new fit was initially blocked by a missing seed argument, corrected without changing scientific settings; original error log preserved. Final log has no LR convergence/line-search/Traceback matches, while reference Treelite compatibility warnings remain. Existing six method tests passed.

External RF recall/FPR panel A: reference68.35%/65.77%, mixed source-only59.04%/47.37%, mixed pooled34.24%/6.59%. Panel B:68.19%/37.30%,29.46%/4.63%,16.01%/3.52%. RF external AP declined0.74448→0.63609(A),0.71780→0.67596(B). LR AP improved but fixed-threshold utility did not automatically improve. RF retained near99.99%/99.98% recall on the original-device1 sampled test under source-only calibration, FPR0.47%/0.86%, compared with frozen reference near100%/0.52%. No nine-device retention claim. Mixed total budget25k reduces original-family share to8334; different normal calibration size and reused source-selected parameters preclude a pure causal training-composition claim. The two benign-only external captures serve fit/cal roles; unseen benign-only-device transfer is untested. Existing partial-label/legacy-feature and previously observed-domain limits remain. No result-driven model/settings/threshold selection after v1.

Separate results/readme, full tables, plot and importable local Colab notebook prepared. Notebook was not automatically saved to Drive. All42,846,853byte results downloaded and SHA-verified before runtime stopped; server has0 active assignments and0.00 units/hour. New v1 remains experimental. Further changes require a fresh grouped development/test design; these observed panels cannot become a new blind external test.
'''
log.write_text(t,encoding='utf-8');print('MIXED_EXPERIMENT_CLOSED')
