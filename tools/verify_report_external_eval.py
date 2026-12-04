import json,tarfile
from pathlib import Path
import numpy as np
import pandas as pd
from cyber_audit.common import ROOT,ARTIFACTS,REPORTS,save_json,digest
from cyber_audit.models import metrics
out=REPORTS/'external_eval';out.mkdir(exist_ok=True)
assert json.loads((REPORTS/'external_data/alignment_independent_checks.json').read_text())['status']=='passed'
assert json.loads((REPORTS/'external_data/feature_fixture_probe.json').read_text())['heldout_validation']['mismatched_values']==0
ph=digest(ROOT/'config/external_eval_v2.json');rows=[]
for backend,base in [('cpu',ARTIFACTS/'external_cpu_v2'),('gpu',ARTIFACTS/'external_gpu')]:
    files=sorted(base.glob('*/seed_*/*/result.json'));assert len(files)==63,(backend,len(files))
    for p in files:
        r=json.loads(p.read_text());assert r['profile_sha256']==ph
        meta=pd.read_parquet(ROOT/'data/external_aligned'/r['capture_id']/'metadata.parquet');y=meta.binary_target.to_numpy();known=y>=0
        with np.load(p.parent/'predictions.npz') as pred:
            assert np.array_equal(y,pred['y']);s=pred['score'];assert len(s)==len(y) and np.isfinite(s).all()
            source=(ARTIFACTS/'core/device_1'/f'seed_{r["seed"]}'/r['model'] if backend=='cpu' else ARTIFACTS/'gpu_extension/budget_25000/device_1'/f'seed_{r["seed"]}'/r['model'])
            sr=json.loads((source/'result.json').read_text());assert sr['threshold']==r['threshold']
            m=metrics(y[known],s[known],r['threshold'])
            for key in ['ap','roc_auc','pr_auc','recall','fpr','tn','fp','fn','tp']:
                if m[key] is None:assert r[key] is None
                else:assert abs(m[key]-r[key])<1e-12,(backend,str(p),key)
            assert r['unknown_rows']==int((~known).sum()) and r['scored_rows']==len(y)
            if backend=='gpu':assert not r['cpu_fallback'] and r['gpu_class'].startswith('cuml.')
        rows.append({**r,'attack_prevalence_known':float(y[known].mean()),'known_rows':int(known.sum()),'label_coverage':float(known.mean())})
        print('EXTERNAL_VERIFIED',len(rows),backend,r['capture_id'],r['seed'],r['model'],flush=True)
f=pd.DataFrame(rows);f.to_csv(out/'runs.csv',index=False)
cols=['ap','roc_auc','recall','fpr','precision','predict_seconds','label_coverage','attack_prevalence_known']
capture=f.groupby(['backend','capture_id','model'])[cols].mean();capture.to_csv(out/'capture_means.csv')
reset=capture.reset_index();reset['dataset']=reset.capture_id.str.split('_').str[0]
reset.groupby(['backend','dataset','model'])[cols].mean().to_csv(out/'dataset_means.csv')
save_json(out/'verification.json',{'status':'passed','records':len(rows),'per_backend':63,'source_fold':1,'profile_sha256':ph,'metric_tolerance':1e-12,'new_estimator_fits':0,'checks':['115-feature held-out packet fixture','flow support label checks','full row preservation','saved original source thresholds','saved-score metrics reconstruction','CPU/GPU target label identity','unknown labels excluded only from denominators','GPU native outputs and model modules']})
lines=['# Bağımsız dış veri CPU / Colab GPU pilotu','','29 Ekim 2026. Önce özellik/etiket eşlemesi, ardından donmuş kaynak modelleriyle dış değerlendirme. Yeni estimator eğitimi ve hedefe göre model/eşik seçimi yok.','',
'## Kapsam ve eşleme','',
'Kaynak ilk leksikografik dış kat (device_1), üç seed ve LR/RF/IF: her backend için 9 sabit model × 7 yakalama = 63 kayıt; toplam 126. Bu pilot tüm dokuz kaynak katını kapsamaz. CPU sklearn ve GPU cuML kaynak modelleri farklı uygulamalardır; zamanlar saf donanım etkisi sayılmaz.',
'', '115 sütunu yeniden isimlendirmekle yetinilmedi. Özgün Kitsune OS Scan PCAP üzerinde ilk 1.000 paket geliştirme, sonraki 20.000 paket doğrulama için ayrıldı. 115 özelliğin tamamı rtol=1e-5/atol=1e-5 içinde eşleşti. Yeni özellik çıkarıcı sabit AfterImage sürümüne dayanır: H grubu, çift-kapsamlı HH/HpHp, standart sapma ve magnitude/radius sırası, sıfır başlangıçlı jitter, zaman birimi ve özgün paket uzunluğu sözleşmesi doğrulandı. Bu fixture tüm olası paket türlerinin veya özgün N-BaIoT üretim PCAP verisinin bağımsız yeniden üretimi değildir.',
'', 'IoT-23 paket etiketleri iki yönlü tuple ve akış zaman aralığıyla eşlendi. Eşleşmeyen paketler benign yapılmadı. Ek paket-destek QA ilk CPU çıkarımından sonra bazı akışlarda sayım aşımı buldu; bu akışların tüm etiketleri v2 için belirsiz yapıldı. Karar model skorlarına göre verilmedi; özellikler ve model skorları değişmedi, CPU metrikleri v2 etiketlerle yeniden hesaplandı. GPU ilk kez v2 etiketlerle değerlendirildi. İlk CPU kayıtları external_cpu altında, yayımlanan son kayıtlar external_cpu_v2 altında korunur.',
'', 'Torii ve Mirai başta olmak üzere etiket kapsamı kaybı önemlidir. Bildirilen oranlar yalnız destek-denetimli, etiketi bilinen paketler üzerindedir; bütün trafiğin kesin başarısı olarak yorumlanamaz. Bütün paketler özellik geçmişinde ve skor dosyalarında korunmuştur.',
'','## Sonuçlar — seed ortalaması','', 'Capture kodları: 4-1 Hue; 5-1 Echo; 8-1 Hakai; 20-1 Torii; 34-1 Mirai. AP, saldırı prevalansına duyarlıdır; bilinen etiketlerdeki saldırı payı aşağıdadır.','', '| Backend | Yakalama | Model | AP | Recall % | FPR % | Etiket kapsamı % | Saldırı payı % |','|---|---|---|---:|---:|---:|---:|---:|']
for r in capture.reset_index().itertuples():
    ap='NA' if pd.isna(r.ap) else f'{r.ap:.5f}';rec='NA' if pd.isna(r.recall) else f'{100*r.recall:.2f}'
    lines.append(f'| {r.backend} | {r.capture_id} | {r.model.upper()} | {ap} | {rec} | {100*r.fpr:.2f} | {100*r.label_coverage:.2f} | {100*r.attack_prevalence_known:.2f} |')
lines+=['','## Etiket desteği','', '| Yakalama | Tüm skorlanan paket/satır | Bilinen etiket | Bilinmeyen |','|---|---:|---:|---:|']
for cap,part in f.groupby('capture_id'):
    r=part.iloc[0];lines.append(f'| {cap} | {r.scored_rows} | {r.known_rows} | {r.unknown_rows} |')
lines+=['','## Yorum ve sınırlılıklar','',
'Bu dış pilot, iç benchmark skorlarının bağımsız trafik ortamına otomatik taşınmadığını gösterir. Yüksek recall ile yüksek FPR birlikte okunmalıdır: neredeyse tüm normal trafiği saldırı sayan bir modelin yüksek recall değeri başarı kanıtı değildir. Benign-only yakalamalarda AP/recall NA; bu satırlar sıfır değildir.',
'', 'RF için belirgin bulgular: Echo benign FPR CPU %96,47 / GPU %96,70; Kitsune Fuzzing ve OS Scan benign FPR her iki tarafta yaklaşık %100. Bu koşullardaki yaklaşık %100 recall tek başına yararlı bir dedektör anlamına gelmez. Mirai için CPU/GPU recall %74,33/%73,95 iken FPR %86,19/%86,30; saldırı payı %83,69 olduğu için yüksek AP ayrıca bu prevalansla birlikte değerlendirilir.',
'', 'Hakai görece olumlu ama sınırlı örnektir: RF CPU recall/FPR %81,88/%7,00; GPU %73,53/%0,98. Etiket kapsamı %70,60. Torii RF recall CPU %52,48 / GPU %31,04; ancak etiket kapsamı yalnız %45,89. Her yakalamada aynı yönde bir başarısızlık veya tek bir evrensel model üstünlüğü yoktur.',
'', 'Sonuçlar normal trafik dağılımı ve kaynak eşik taşınabilirliği sorunlarıyla uyumludur; cihazların fiziksel olarak benzer olması veya tek bir sızıntı sebebi kanıtlanmış değildir. Tüm 4.669.610 hedef satırında kaynakla tam float64 vektör ortaklığı 0 bulundu. Bu kontrol yakın tekrarları veya ortak çıkarıcı kökenini dışlamaz.',
'','CPU/GPU farkları, iki donmuş eğitim uygulaması, kaynak eşikleri ve GPU float32 taşıma hassasiyetini birlikte içerir. GPU LR, kaydedilen kaynak bundle sözleşmesine göre float64 hesaplar; CPU native hedef float64 kullanır. Kaynakta yaklaşık %1 FPR sağlayan eşik hedefte yeniden ayarlanmadı.',
'','Eşleme, tarihsel ölçüm tanımını yeniden üretir. Özellikle sıfır başlangıçlı jitter ilk aralıkta capture başlangıç epoch bilgisini taşıyabilir. Bunu hedef skoru iyileştirmek için değiştirmek kaynak sözleşmesini bozar; olası toplama artefaktı olarak açıklanır. Ham timestamp/kimlikler predictor olarak eklenmedi, ancak türetilmiş özellikler koleksiyon bağlamından tamamen arınmış sayılmaz.',
'','Kitsune aynı araştırma/çıkarıcı kökenini paylaşır; IoT-23 bağımsız toplayıcıdan gelir fakat cihaz/sınıf ve akıştan paket etiketi sınırlılıkları taşır. 7 capture × 3 seed bağımsız ağ sayısı değildir. Model/split/etiket kapsamı farkları yüzünden eski ve yeni AP farklarına tek başına nedensel yorum yapılmaz.',
'','## Kanıtlar','',
'- reports/external_data/feature_fixture_probe.json, alignment_verification.json, alignment_independent_checks.json, label_support_corrections.json, exact_overlap.csv',
'- config/external_eval_v1.json ve external_eval_v2.json: düzeltme geçmişi ve sabit değerlendirme kapsamı',
'- reports/external_eval/runs.csv, capture_means.csv, dataset_means.csv, verification.json',
'- artifacts/external_cpu (ilk etiket), external_cpu_v2 (nihai CPU), external_gpu (nihai GPU): tüm hedef skorları ve metadata',
'- Ana CPU/GPU kaynak modelleri ve ana deney sonuçları değişmedi.']
reload=out/'gpu_reload_verification.json'
if reload.exists():
    rv=json.loads(reload.read_text());assert rv['status']=='passed' and rv['records']==63
    lines+=['','GPU modelleri her yakalama/seed/model için yeniden yüklendi; ilk min(50.000, capture satırı) aynı partiyle yeniden skorlandı. 63 kontrolün tamamında en büyük skor farkı 0. Treelite sürüm uyumluluk uyarıları loglarda korunur; bu örnek kontrolü tüm ortam/sürüm kombinasyonlarına güvence sayılmaz.']
lines+=['','## Sonraki bilimsel adım','',
'Öncelik, mevcut ayarları değiştirmeden diğer sekiz kaynak fold ile kapsamı genişletmek ve etiket kaybının etkisini ayrı analiz etmektir. Yeni model/temsil geliştirmesi yapılırsa bu dış yakalamalar artık görülmüş geliştirme kanıtıdır; yeni başarı iddiası için ayrı, henüz kullanılmamış dış test ayrılmalıdır. Buradaki kötü sonuçlara bakıp hedef eşiğini ayarlayarak aynı testi bağımsız doğrulama diye yeniden sunmak uygun değildir. Bu oturumda bu ilave eğitim veya eşik ayarı yapılmadı.']
(ROOT/'docs/EXTERNAL_EVALUATION_RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(capture[['ap','recall','fpr']].to_string());print('EXTERNAL_FINAL_REPORT_READY',flush=True)
