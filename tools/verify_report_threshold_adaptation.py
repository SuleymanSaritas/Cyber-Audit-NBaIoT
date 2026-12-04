"""Independently reconstruct quantiles/counts and report every calibration scenario."""
import json,math
from functools import lru_cache
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix
from cyber_audit.common import ROOT,REPORTS,ARTIFACTS,digest,save_json
base=ARTIFACTS/'threshold_adaptation';out=REPORTS/'threshold_adaptation';out.mkdir(exist_ok=True)
profile=ROOT/'config/external_threshold_adaptation_v1.json';ph=digest(profile)
cfg=json.loads(profile.read_text());rows=json.loads((base/'conditions.json').read_text());cuts=json.loads((base/'thresholds.json').read_text())
manifest=json.loads((base/'input_manifest.json').read_text());assert manifest['profile_sha256']==ph
assert len(rows)==216 and len(cuts)==36 and len(manifest['score_files'])==126
for p,h in manifest['score_files'].items():assert digest(ROOT/p)==h
@lru_cache(maxsize=8)
def read(ref):
    with np.load(ROOT/ref) as p:return p['y'],p['score']
lookup={}
for c in cuts:
    assert c['profile_sha256']==ph
    y,s=read(c['score_reference']);assert not np.any(y==1)
    v=np.sort(s[y==0]);expected=float(v[math.ceil((len(v)-1)*.99)])
    assert c['threshold']==expected and c['calibration_rows']==len(v)
    fpr=float(np.mean(v>expected));assert fpr==c['calibration_fpr'] and fpr<=.01+1e-12
    lookup[(c['backend'],c['seed'],c['model'],c['calibration_capture'])]=c
ids=set()
for r in rows:
    assert r['profile_sha256']==ph and r['calibration_capture']!=r['evaluation_capture']
    key=(r['backend'],r['seed'],r['model'],r['calibration_capture']);c=lookup[key]
    assert r['adapted_threshold']==c['threshold']
    identity=key+(r['evaluation_capture'],);assert identity not in ids;ids.add(identity)
    y,s=read(r['score_reference']);known=y>=0;y,s=y[known],s[known]
    original=json.loads((ROOT/r['score_reference']).with_name('result.json').read_text())
    assert original['threshold']==r['source_threshold'] and original['ap']==r['ap']
    assert len(y)==r['known_rows']
    for prefix,cut in [('baseline',r['source_threshold']),('adapted',r['adapted_threshold'])]:
        tn,fp,fn,tp=map(int,confusion_matrix(y,s>cut,labels=[0,1]).ravel())
        for name,value in zip(['tn','fp','fn','tp'],[tn,fp,fn,tp]):assert r[f'{prefix}_{name}']==value
        for name,value in [('recall',tp/(tp+fn) if tp+fn else None),('fpr',fp/(fp+tn) if fp+tn else None)]:
            assert r[f'{prefix}_{name}']==value
f=pd.DataFrame(rows);f['delta_fpr_pp']=100*(f.adapted_fpr-f.baseline_fpr);f['delta_recall_pp']=100*(f.adapted_recall-f.baseline_recall)
f.to_csv(out/'paired_conditions.csv',index=False);pd.DataFrame(cuts).to_csv(out/'thresholds.csv',index=False)
cols=['baseline_recall','adapted_recall','baseline_fpr','adapted_fpr','delta_recall_pp','delta_fpr_pp','label_coverage']
means=f.groupby(['backend','calibration_capture','evaluation_capture','model'])[cols].mean().reset_index();means.to_csv(out/'capture_means.csv',index=False)
macro=means.groupby(['backend','calibration_capture','model'])[cols].mean().reset_index();macro.to_csv(out/'descriptive_macro.csv',index=False)
save_json(out/'verification.json',{'status':'passed','thresholds':36,'paired_conditions':216,'input_score_files_sha256_verified':126,'profile_sha256':ph,'new_fits':0,'new_inference':0,'independent_sorted_quantile_and_confusion_checks':True,'capture_disjoint_calibration_test':True,'source_fold':1,'exploratory_after_external_results':True})
short=lambda c: {'iot23_CTU-Honeypot-Capture-4-1':'Hue','iot23_CTU-Honeypot-Capture-5-1':'Echo','iot23_CTU-IoT-Malware-Capture-8-1':'Hakai','iot23_CTU-IoT-Malware-Capture-20-1':'Torii','iot23_CTU-IoT-Malware-Capture-34-1':'Mirai','kitsune_fuzzing':'Fuzzing','kitsune_os_scan':'OS Scan'}[c]
pct=lambda v:'NA' if pd.isna(v) else f'{100*v:.2f}'
lines=['# Ayrı normal trafikle eşik uyarlaması','', '29 Ekim 2026. Kullanıcının ilk adım isteği tamamlandı; karma veriyle yeniden eğitim yapılmadı. 36 eşik ve 216 eşleştirilmiş koşul doğrulandı.','',
'## Tasarım ve sınırlar','',
'Sabit kaynak fold device_1, üç seed, LR/RF/IF ve mevcut CPU/GPU modellerinin doğrulanmış skorları kullanıldı. İki ayrı senaryo: yalnız Hue normal trafiğiyle eşik belirleme ve yalnız Echo normal trafiğiyle eşik belirleme. Her senaryo diğer altı tam yakalamada test edilir. Kendi kalibrasyon yakalaması kendi testine girmez. Daha iyi görünen kalibrasyon sonradan seçilmez. Hue/Echo farklı cihaz/yakalamalardır; bu, aynı cihazdan yeni normal trafik edinmenin tam karşılığı değildir.',
'', 'Yalnız destek kontrollü y=0 kayıtları kullanılır; Hue16.747 ve Echo396.638 normal paket. Belirsiz etiketler kalibrasyona katılmaz. Eşik, sıralı skorların ceil(0,99×(n−1)) konumudur (higher); karar strict >. Hedef saldırı etiketleri eşik seçimine girmez. İstatistikler, ölçekleyici ve model ağırlıkları sabittir. Yeni fit0, yeni inference0; Colab açılmadı. GPU skorları cuML deneyinden gelir, yerel CPU yalnız eşik/metrik hesaplar.',
'', 'Bu deney ilk dış sonuçlar görüldükten sonra tasarlandı. Önceki kaynak-only sıfır uyarlama deneyi korunur; yeni koşul etiketli normal trafik erişimi kullanan keşifsel uyarlamadır. AP/ROC sıralaması değişmez; yalnız karar noktası değişir. Kalibrasyondaki en fazla%1 yanlış alarm test ortamı garantisi değildir. Satır/seed sayıları bağımsız ağ sayısı sayılmaz. Aynı test paketleri iki senaryoda tekrarlandığı için216 koşul bağımsız216 deney değildir.',
'', '## RF karşılaştırması — üç seed ortalaması','', '| Eşik normal kaynağı | Test | Backend | Önce recall % | Sonra recall % | Önce FPR % | Sonra FPR % |','|---|---|---|---:|---:|---:|---:|']
for r in means[means.model=='rf'].itertuples():lines.append(f'| {short(r.calibration_capture)} | {short(r.evaluation_capture)} | {r.backend} | {pct(r.baseline_recall)} | {pct(r.adapted_recall)} | {pct(r.baseline_fpr)} | {pct(r.adapted_fpr)} |')
lines+=['','## Bütün modeller — betimsel yakalama ortalamaları','', 'Her senaryoda6 test yakalaması eşit ağırlıklıdır; recall yalnız saldırı içeren5 yakalamada tanımlıdır. Bu iki farklı test panelinin ortalaması kalibratörler arası üstünlük testi değildir. Tam LR/RF/IF yakalama sonuçları capture_means.csv içindedir.','', '| Kalibrasyon | Backend | Model | Önce recall % | Sonra recall % | Önce FPR % | Sonra FPR % |','|---|---|---|---:|---:|---:|---:|']
for r in macro.itertuples():lines.append(f'| {short(r.calibration_capture)} | {r.backend} | {r.model.upper()} | {pct(r.baseline_recall)} | {pct(r.adapted_recall)} | {pct(r.baseline_fpr)} | {pct(r.adapted_fpr)} |')
lines+=['','## Etiket ve eşik sınırları','',
'Torii etiket kapsamı%45,89, Mirai%68,77; oranlar yalnız destek kontrollü bilinen etiket alt kümesinde. Kaynak ve hedef özellik sözleşmesi önceki20.000 paket fixture ile sınanmıştır; her protokolün veya özgün N-BaIoT PCAP üretiminin evrensel doğrulaması değildir. Legacy jitter epoch artefaktı ve veri toplama farkları devam eder.',
'', 'RF gibi sınırlı skor üreten modellerde higher yüzdelik en yüksek skora ulaşabilir. Strict > ile hiçbir paket alarm üretmeyebilir; FPR düşüşünü recall ve eşik bağları olmadan başarı saymak hatalıdır. thresholds.csv maksimum skor ve eşikte bağlı kalibrasyon paketlerini kaydeder.',
'', 'Kanıt: config/external_threshold_adaptation_v1.json; artifacts/threshold_adaptation thresholds/conditions/input_manifest.json; reports/threshold_adaptation verification/thresholds/paired_conditions/capture_means/descriptive_macro. Orijinal skorlar kopyalanmadı veya değiştirilmedi; referansları ve126 SHA-256 kaydı korunur.']
lines+=['','## Bulguların yorumu','',
'Echo normal trafiğiyle kalibrasyon, RF yanlış alarmlarını belirgin azaltırken saldırı yakalamayı da düşürdü. CPU RF için kendi6 yakalamalı panelinde ortalama FPR%53,06→%9,54; saldırı içeren5 yakalamada recall%81,72→%30,30. GPU RF için FPR%51,08→%13,74; recall%75,69→%34,11. Bu, tek başına başarılı bir düzeltme değildir.',
'', 'Aynı Echo kalibrasyonuyla Hakai ve Torii bilinen saldırılarında RF recall her iki backend için%0 oldu. Kitsune Fuzzing recall CPU yaklaşık%99,98→%0,03, GPU yaklaşık%100→%0,12. Eşik yükselmesi bazı hatalı alarmlarla birlikte gerçek saldırıları da bastırıyor.',
'', 'Hue normal trafiğiyle kalibrasyon RF panelinde daha az FPR değişimi yarattı: CPU%67,49→%63,16 ve GPU%65,82→%62,65. Recall ise CPU%81,72→%59,04 ve GPU%75,69→%55,66 oldu. İki senaryonun test panelleri farklıdır; bu ortalamalarla birini evrensel olarak daha iyi seçmiyoruz.',
'', 'Bu sınırlı çalışmada yalnız ayrı normal yakalamadan eşik aktarmak dengeli dış performans sağlamadı. Modelin normal/saldırı sıralaması ve farklı trafik dağılımları da incelenmeli. Bu sonuç bütün olası aynı-cihaz kalibrasyonlarının başarısız olduğunu kanıtlamaz. Yarın düşünülen karma veriyle eğitim ayrı deney olarak ele alınmalı; mevcut kaynak-only ve bu uyarlama referansları korunmalı, veri ayrımı eğitimden önce cihaz/yakalama bazında sabitlenmelidir.']
(ROOT/'docs/THRESHOLD_ADAPTATION_RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(macro.to_string(index=False));print('THRESHOLD_ADAPTATION_VERIFIED',len(rows))
