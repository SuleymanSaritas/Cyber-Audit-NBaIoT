"""Verify transported GPU results, grouped inputs and immutable prior artifacts."""
import json,hashlib,tarfile
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from cyber_audit.common import ROOT,REPORTS,ARTIFACTS,digest,save_json,stamp
from cyber_audit.models import metrics
NAME='mixed_experiment_v1';base=ARTIFACTS/NAME;report=REPORTS/NAME;cfg=json.loads((ROOT/'config'/f'{NAME}.json').read_text());ph=digest(ROOT/'config'/f'{NAME}.json')
assert json.loads((report/'input_independent_checks.json').read_text())['status']=='passed'
download=base/'download';archive=download/'gpu_results.tar.gz';manifest=json.loads((download/'download_manifest.json').read_text())
assert archive.stat().st_size==manifest['bytes'] and digest(archive)==manifest['sha256']
with tarfile.open(archive) as tar:
    assert all(m.name.startswith(NAME+'/gpu') for m in tar.getmembers());tar.extractall(ARTIFACTS,filter='data')
gpu=base/'gpu';complete=json.loads((gpu/'completion.json').read_text());assert complete['complete'] and complete['fits']==18 and complete['records']==216 and complete['profile_sha256']==ph
assert len(complete['reload_checks'])==18 and max(r['max_abs_error'] for r in complete['reload_checks'])<1e-12
names=json.loads((report/'split_verification.json').read_text())['feature_order'];split=[]
for scenario,spec in cfg['scenarios'].items():
    assert set(spec['fit']).isdisjoint([spec['calibration'],*spec['test']])
    for which in ['source','external']:
        meta=pd.read_parquet(base/'input'/scenario/f'cal_{which}_meta.parquet');assert (meta.y==0).all()
        assert set(meta.origin)==({spec['calibration']} if which=='external' else {'nbaiot_device2'})
    for seed in cfg['seeds']:
        for group in ['supervised','benign']:
            stem=base/'input'/scenario/f'seed_{seed}'/group
            meta=pd.read_parquet(stem.with_name(group+'_meta.parquet'));frame=pd.read_parquet(stem.with_suffix('.parquet'))
            assert len(meta)==len(frame)==25000 and frame.columns.tolist()==names and np.isfinite(frame.to_numpy()).all()
            assert set(meta.origin).issubset(set(spec['fit'])|{'nbaiot_device'+str(i) for i in range(3,10)})
            assert all(int(meta.origin.str.startswith(f).sum())==q for f,q in cfg['family_quotas'].items())
            if group=='benign':assert (meta.y==0).all()
            else:assert set(meta.y)=={0,1}
            split.append({'scenario':scenario,'seed':seed,'group':group,'rows':len(meta)})
    for seed in cfg['seeds']:
        for kind in cfg['models']:
            folder=gpu/scenario/'mixed'/f'seed_{seed}'/kind
            with np.load(folder/'calibration_scores.npz') as c:
                a=c['source'];e=c['external'];assert len(a)==len(e) and np.isfinite(a).all() and np.isfinite(e).all()
                expected={'source_only':float(np.sort(a)[int(np.ceil((len(a)-1)*.99))]),'pooled_benign':float(np.sort(np.concatenate([a,e]))[int(np.ceil((len(a)+len(e)-1)*.99))])}
            saved=json.loads((folder/'calibration.json').read_text());assert saved['thresholds']==expected
rows=[];checks=[]
for p in sorted(gpu.glob('*/*/seed_*/*/*/result_*.json')):
    r=json.loads(p.read_text());assert r['profile_sha256']==ph and not r['cpu_fallback'] and r['gpu_class'].startswith('cuml.')
    assert r['capture_id'] in ['nbaiot_device1',*cfg['scenarios'][r['scenario']]['test']]
    meta=pd.read_parquet(base/'input/tests'/(r['capture_id']+'_meta.parquet'));y=meta.y.to_numpy();known=y>=0
    with np.load(p.parent/'predictions.npz') as pred:
        assert np.array_equal(y,pred['y']);s=pred['score'];assert len(s)==len(y) and np.isfinite(s).all()
        m=metrics(y[known],s[known],r['threshold'])
    for key in ['ap','roc_auc','pr_auc','recall','fpr','tn','fp','fn','tp']:
        if m[key] is None:assert r[key] is None
        else:assert abs(r[key]-m[key])<1e-12,(str(p),key)
    assert r['scored_rows']==len(y) and r['unknown_rows']==int((~known).sum())
    if r['condition']=='reference':
        src=ARTIFACTS/'gpu_extension/budget_25000/device_1'/f'seed_{r["seed"]}'/r['model']
        original=json.loads((src/'result.json').read_text());assert original['threshold']==r['threshold']
        assert digest(src/'gpu_model.pkl')==digest(base/'input/reference'/f'seed_{r["seed"]}'/r['model']/'gpu_model.pkl')
    else:
        cal=json.loads((p.parent.parent/'calibration.json').read_text());assert cal['thresholds'][r['calibration_policy']]==r['threshold']
    rows.append({**r,'label_coverage':float(known.mean()),'attack_prevalence_known':float(y[known].mean())})
assert len(rows)==216
for p in sorted(gpu.glob('*/mixed/seed_*/*/gpu_model.pkl')):checks.append({'path':str(p.relative_to(ROOT)),'sha256':digest(p)})
assert len(checks)==18
old=json.loads((report/'protection_before.json').read_text());unchanged=[]
for item in old['files']:
    p=ROOT/item['path'];assert p.is_file() and p.stat().st_size==item['bytes'] and digest(p)==item['sha256'],item['path']
    unchanged.append(item['path'])
save_json(report/'preservation_verification.json',{'status':'passed','unchanged_old_files':len(unchanged),'checked_utc':stamp(),'models_and_scores_not_overwritten':True})
f=pd.DataFrame(rows);f.to_csv(report/'runs.csv',index=False)
cols=['ap','recall','fpr','label_coverage','attack_prevalence_known']
means=f.groupby(['scenario','condition','calibration_policy','capture_id','model'])[cols].mean().reset_index();means.to_csv(report/'capture_means.csv',index=False)
external=means[means.capture_id!='nbaiot_device1'].groupby(['scenario','condition','calibration_policy','model'])[cols].mean().reset_index();external.to_csv(report/'external_macro.csv',index=False)
save_json(report/'verification.json',{'status':'passed','records':216,'new_gpu_fits':18,'new_model_reload_checks':18,'metric_tolerance':1e-12,'old_artifact_files_unchanged':len(unchanged),'profile_sha256':ph,'source_fold':1,'test_sample_limit':100000,'model_hashes':checks,'input_group_checks':split,'archive_sha256':manifest['sha256']})
lines=['# Bağımsız karma veri GPU deneyi — v1','','29 Ekim 2026. Kullanıcının isteğiyle eski modeller korunarak ayrı18 yeni model eğitildi.216 koşul kaydı doğrulandı. Eski artifact dosyalarının '+str(len(unchanged))+' tanesi SHA256/byte kontrolünde değişmeden kaldı.','',
'## Deney düzeni','',
'Kaynak fold1, üç seed ve LR/RF/IF; toplam25k eğitim satırı/model. Karma eğitim ailesi kotası8334N-BaIoT +8333IoT-23 +8333Kitsune; LR/RF aynı satırlar ve aile içinde yaklaşık eşit sınıf, IF yalnız normal trafik. Parametreler eski kaynak seçimine göre sabit; yeni hiperparametre taraması veya iyi görünen model/kalibratör seçimi yok. GPU cuML/CuPy/cuDF, estimator CPU fallback yok. Yeni eğitimler artifacts/mixed_experiment_v1/gpu altında; eski modellerin yerine geçirilmedi.',
'', 'A: Hue/Hakai/Fuzzing eğitim; Echo normal kalibrasyon; Torii/Mirai/OS Scan test. B: Echo/Mirai/OS Scan eğitim; Hue normal kalibrasyon; Hakai/Torii/Fuzzing test. N-BaIoT cihaz3..9 eğitim, cihaz2 normal kalibrasyon, cihaz1 her iki senaryoda test. İki senaryo ayrı keşifsel paneldir, bağımsız ağ tekrarı değildir.',
'', 'Her test yakalamasından sabit seed2701 ile uniform en fazla100k satır seçildi; aynı örnek bütün modeller/seed/koşullarda korunur. Bilinmeyen etiketler skorlanır, metrik paydasından çıkarılır. Bu sonuçlar tam yakalama metrikleri değildir. Önceki dış veri/etiket ve legacy feature artefaktı sınırları devam eder. İlk dış sonuçlar görüldüğü için yeni kör dış doğrulama iddiası yok.',
'', 'Orijinal float64 hash ile tüm kalibrasyon/test yakalamaları fittingden ayrıldı, kalibrasyonun tüm testlerle tam ortaklığı dışlandı. Bu disclosed test-feature access kontrolüdür; yakın tekrar ve ortak capture etkilerini ortadan kaldırmaz. Cihaz/yakalama kimliği predictor değildir.',
'', 'Karşılaştırma: eski9 donmuş25kGPU model ve kendi orijinal kaynak eşikleri; yeni karma model için source_only ve pooled_benign eşikleri ayrı. Yeni kalibrasyon her alanda en fazla10k bilinen normal satırdır; orijinal referans tam13113 kaynak normal satır kullanmıştı. Bu fark nedeniyle baseline→mixed değişimi yalnız eğitim kompozisyonunun nedensel etkisi sayılmaz. Pooled eşik ayrıca dış normal etiket erişimi kullanır. Higher%99 ve strict > sabit. Kaynak eğitimden öğrenilen LR dönüşümü yeni karma fit içinde yalnız eğitimden öğrenilir.',
'', '## Dış test yakalamaları — eşit yakalama ortalaması','', '| Senaryo | Koşul | Eşik | Model | AP | Recall % | FPR % |','|---|---|---|---|---:|---:|---:|']
for r in external.itertuples():lines.append(f'| {r.scenario} | {r.condition} | {r.calibration_policy} | {r.model.upper()} | {r.ap:.5f} | {100*r.recall:.2f} | {100*r.fpr:.2f} |')
lines+=['','## Eski kaynak cihazında korunan başarı — seed ortalaması','', '| Senaryo | Koşul | Eşik | Model | AP | Recall % | FPR % |','|---|---|---|---|---:|---:|---:|']
for r in means[means.capture_id=='nbaiot_device1'].itertuples():lines.append(f'| {r.scenario} | {r.condition} | {r.calibration_policy} | {r.model.upper()} | {r.ap:.5f} | {100*r.recall:.2f} | {100*r.fpr:.2f} |')
lines+=['','## Kanıt ve yorum sınırı','',
'216/216 saved-score metrik hesabı1e-12 toleransta geçti;18/18 yeni model aynı50k partide yeniden yüklendi. Kalibrasyon eşikleri sıralı skorlarla bağımsız yeniden oluşturuldu. Eski bütün kayıtlı artifact dosyaları değişmeden kaldı. Ayrı dizin deneysel bağımsızlık sağlar; veri kaynaklarının istatistiksel bağımsızlığını veya yeni ortamlara evrensel genellemeyi kanıtlamaz.',
'', 'Eldeki iki benign-only dış capture Hue/Echo bu senaryolarda eğitim veya kalibrasyon rolündedir; üçüncü bağımsız benign-only dış capture test edilmedi. Dış FPR, testte kalan saldırılı yakalamalardaki destek kontrollü normal paketlerden hesaplanır. Dolayısıyla Echo gibi tamamen normal yeni bir cihazda iyileşme kanıtlanmış sayılmaz. Bunun için kullanılmamış ayrı normal capture gerekir.',
'', 'Yeni veride iyileşme, eski cihazdaki bozulma, FPR ve recall birlikte değerlendirilmelidir. Dış testler yalnız üç capture/senaryo ve tek kaynak fold içerir; saldırı prevalansı ve bilinen etiket kapsamı AP yorumunda önemlidir. Tam capture tabloları capture_means.csv,216 kayıt runs.csv; bölümler split_verification.json, eski korunma preservation_verification.json, modeller ve GPU logları bu deney klasöründedir. Ana akademik rapor ve eski sonuçlar bu deneyle değiştirilmedi.']
(ROOT/'docs/MIXED_EXPERIMENT_V1_RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(external.to_string(index=False));print('MIXED_EXPERIMENT_VERIFIED',len(rows),'OLD_FILES_UNCHANGED',len(unchanged),flush=True)
