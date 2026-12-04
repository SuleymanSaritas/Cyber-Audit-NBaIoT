"""Close the bounded external pilot after evidence, delivery and runtime checks."""
import json
from cyber_audit.common import ROOT,WORKSPACE,REPORTS,save_json,stamp
folder=REPORTS/'external_eval'
for name in ['verification.json','gpu_reload_verification.json','delivery_checks.json','evidence_manifest.json']:
    assert json.loads((folder/name).read_text())['status']=='passed',name
save_json(folder/'runtime_closed.json',{'checked_utc':stamp(),'session':'cyber-audit-external','stopped':True,'active_assignments':0,'usage_units_per_hour':0,'evidence':'colab stop: Session terminated; colab sessions: No active sessions found on server; colab usage: 0 active assignments, 0.00/hr'})
devam=WORKSPACE/'DEVAM.md';text=devam.read_text(encoding='utf-8')
start='## Devam eden — 29 Ekim dış CPU/Colab testi'
end='## Son oturum — dış veri pilotları ve akademik güçlendirme tamam'
block='''## Tamamlandı — 29 Ekim dış veri eşleme ve CPU/Colab pilotu

Kullanıcının önce yeni veriyi mevcut test sözleşmesine eşleme, sonra CPU ve Colab test/rapor isteği tamamlandı. P/data/external_aligned altında 7 tam yakalama, 4.669.610 satır, kaynakla aynı ad/sırada 115 özellik ve ayrı metadata mevcut. Kaynak ham veri ve özgün ana CPU/GPU deneyleri korundu; yeni estimator fit sayısı 0.

Eşleme: P/tools/check_external_feature_fixture.py ve sabit AfterImage sürümü; özgün Kitsune OS Scan PCAP ilk1.000 geliştirme + sonraki20.000 held-out paket, 115 özellik rtol/atol1e-5 içinde mismatch0. H grubu, çift-kapsamlı HH/HpHp, std/magnitude/radius, frame uzunluğu ve sıfır başlangıçlı jitter sözleşmesi doğrulandı. Jitter capture epoch artefaktı sınırı açık; fixture her protokolün veya özgün N-BaIoT PCAP üretiminin doğrulaması değildir. Kaynak kod/lisans/commit P/sources/extractor_history altında.

IoT-23 etiketleri çift yönlü tuple/zaman aralığıyla bağlandı. Ek paket-destek QA ilk CPU çıkarımı sonrası sayım aşımı buldu; aşan flow etiketlerinin tamamı belirsiz yapıldı (Hue32/Torii18.190/Mirai15.131 paket). Model skorları kullanılmadı/değişmedi, ilk etiket/skor kayıtları korundu. Final CPU metrikleri v2 etiketlerle yeniden hesaplandı; GPU ilk kez v2 ile skorlandı. Bilinen etiket: Hue16.747/21.664; Echo396.638/398.312; Hakai16.677/23.623; Torii23.016/50.156; Mirai160.824/233.865. Kitsune3.941.990/3.941.990. Sonuçlar yalnız destek kontrollü bilinen alt küme için; belirsizler benign yapılmadı. Tüm paketler özellik geçmişinde ve skorlarda korundu.

Kapsam dış skorlar öncesi seçilen ilk leksikografik kaynak fold device_1 × 3seed × LR/RF/IF = 9 donmuş model/backend × 7 hedef: CPU63 + GPU63 =126 passed. Tüm9 kaynak fold paneli değildir. Profil P/config/external_eval_v2.json SHA256 b9a4ff38bd489c812a37604dc2a74f2c44a5f7b59e04bc746ed175e14ad19f0b; v1/düzeltme tarihi korunur. Hedef scaler/eşik/model seçimi yok; kaynak strict > eşikleri sabit. CPU float64 ve GPU float32 taşıma/orijinal LR float64; farklı sklearn/cuML fit'leri saf donanım karşılaştırması değildir.

Kanıtlar P/reports/external_eval/verification.json:126 kayıt metrik yeniden oluşturma1e-12, etiket/satır/eşik/GPU-native kontrolü passed; gpu_reload_verification.json:63 ilk min(50k,capture) parti yeniden yükleme karşılaştırması maksimum fark0. Treelite sürüm uyarıları logda korunur. evidence_manifest.json kaynak model/özellik/etiket/skor hash zinciri, aktarım modelleri özgün kaynakla eşit; delivery_checks.json akademik üretim idempotent + dashboard8 sekme passed; pytest6 passed. P/reports/external_data feature_fixture_probe/alignment_independent_checks/label_support_corrections/exact_overlap kanıtları mevcut. 4.669.610 hedef vektöründe kaynakla tam float64 ortaklık0; yakın tekrar bağımsızlığı kanıtı değildir.

Sonuç: RF Echo benign FPR CPU%96,47 / GPU%96,70; Kitsune Fuzzing/OS Scan yaklaşık%100. Mirai RF recall%74,33/%73,95, FPR%86,19/%86,30. Hakai RF recall/FPR CPU%81,88/%7,00 ve GPU%73,53/%0,98; Torii recall%52,48/%31,04 fakat etiket kapsamı%45,89. İç yüksek benchmark başarıları yeni ortamda evrensel başarı sayılmaz; yüksek recall+yüksekFPR başarısız işletim noktasıdır. Tek nedensel açıklama veya fiziksel cihaz benzerliği kanıtlanmadı.

Teslimler: P/docs/EXTERNAL_EVALUATION_RESULTS.md; P/reports/external_eval capture_means/runs/dataset_means.csv, external_operating_points.png. P/docs/PROPOSAL_CONTINUATION.md §4.3 ve akademik tartışma üretici üzerinden güncellendi; MODEL_LIMITATIONS, EXTERNAL_DATASET_PLAN ve interim final_validity_review güncel. Final DOCX/sunum ve tam T18/RQ5 hâlâ ayrı iştir. Son skorlar P/artifacts/external_cpu_v2 ve external_gpu; ilk CPU etiket kayıtları external_cpu altında.

Colab cyber-audit-external T4 durduruldu; sunucuda0 aktif oturum/atama, kullanım0,00birim/saat doğrulandı. İndirilen 116.738.644byte sonuç arşivi SHA256 31cb0ed6f333f70a5ff08ffe6bc9bbf1a0aefa413108962c5c7c0375274b0d57. runtime_closed.json kanıtı mevcut. Token/şifre içerikleri okunmadı.

Tek sonraki bilimsel adım: aynı donmuş ayarlarla diğer8 kaynak fold panelini genişletmek için ayrı kapsam/profil hazırlamak. Yeni geliştirmede bu görülen dış verileri yeniden kör test diye kullanma; ayrı kullanılmamış hedef gerekir. Ana deneyi yeniden eğitme.

'''
assert start in text and end in text
a=text.index(start);b=text.index(end,a);text=text[:a]+block+text[b:]
text=text.replace('Güncelleme: 28 Ekim 2026 · Aşama: ANA DENEY TAMAMLANDI.','Güncelleme: 29 Ekim 2026 · Aşama: ANA DENEY VE SINIRLI DIŞ CPU/COLAB PİLOTU TAMAMLANDI.',1)
devam.write_text(text,encoding='utf-8')
log=ROOT/'docs/DECISION_LOG.md';s=log.read_text(encoding='utf-8')
title='## 29 October 2026 — aligned external CPU/Colab pilot completed'
assert title not in s
decision='''

## 29 October 2026 — aligned external CPU/Colab pilot completed

User authorised mapping new external data to the existing test contract before CPU and Colab tests. Seven full captures and 4,669,610 rows were retained. The legacy 115-feature adapter was reconstructed with the author's paired OS Scan packet/features: first 1,000 packets for development, next 20,000 held out; zero mismatches at rtol/atol 1e-5. Pinned AfterImage primitives, commit and licence are retained. Scalar H, channel/socket pair scopes, standard deviation, magnitude/radius order, original frame size and zero-origin jitter were reconciled. This is a bounded numerical contract check, not universal protocol validation or a reconstruction of the original N-BaIoT PCAP. Zero-origin jitter may encode capture-epoch transients; it was disclosed rather than changed after scores.

Before external scores, selected the first lexicographic source fold device_1, three seeds and LR/RF/IF, reusing nine frozen models per backend. Seven targets give 63 CPU + 63 GPU conditions, not all nine source folds. No estimator fitting, target scaling, model selection or threshold recalibration. CPU uses native float64; GPU transport is float32 with the original LR bundle's float64 computation. Different sklearn/cuML source fits preclude a pure causal hardware comparison.

Packet labels were aligned with bidirectional tuple/time intervals. Additional flow packet-support QA after preliminary CPU inference found oversubscription; all labels in affected flows were made unknown without consulting predictions (Hue32, Torii18,190, Mirai15,131 packets). Original labels/scores remain archived; CPU final metrics were reconstructed from unchanged scores and GPU used final labels from its first run. This chronology and the conditional denominators are explicit. Torii 45.89% and Mirai 68.77% label coverage particularly limit whole-capture inference. Unknown labels are never silently benign; all rows remain in state history and saved scores.

All126 final records passed independent saved-score metric reconstruction at1e-12, original threshold/label/row checks and native GPU module/output checks. All63 GPU first matching batches reproduced saved scores after model reload with maximum error0. Treelite version warnings remain recorded. Original float64 exact-vector comparison found zero source matches among4,669,610 target rows; no target deletion or source refit. Near duplicates and extraction lineage are not ruled out. Source-model/feature/metadata/prediction hashes and transfer archive checks are sealed in reports/external_eval/evidence_manifest.json.

RF benign Echo FPR CPU96.47%/GPU96.70%, Kitsune Fuzzing/OS Scan FPR approximately100%, and Mirai FPR86.19%/86.30% show poor transfer of the frozen operating point. Hakai RF is comparatively better (CPU recall81.88%/FPR7.00%; GPU73.53%/0.98%), so no uniform failure mechanism or universal winner is claimed. Mirai high attack prevalence and incomplete labels constrain AP interpretation. High recall with near-total false alarms is not useful detection. Outcomes narrow internal benchmark claims and support external-validity discussion; they do not prove physical device similarity, a unique leakage cause or operational readiness.

EXTERNAL_EVALUATION_RESULTS.md, academic continuation section4.3, limitations, interim validity review and the eighth dashboard tab are updated. Academic regeneration is idempotent, populated dashboard AppTest passed, six existing research tests passed. Final academic formatting/presentation and full RQ5 engineering remain open. All scores/logs were downloaded and SHA-verified before cyber-audit-external was stopped; active assignments0, usage0.00/hr. Credentials remained private.

Further tuning would treat these now-observed captures as development evidence and require an unused external test for a new blind claim. Extending the frozen evaluation to the other eight source folds is a separate next scope; it was not silently claimed complete here.
'''
log.write_text(s.rstrip()+decision+'\n',encoding='utf-8')
print('EXTERNAL_DOCUMENTS_CLOSED')
