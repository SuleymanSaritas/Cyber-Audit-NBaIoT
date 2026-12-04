import json
import numpy as np
import pandas as pd
from cyber_audit.common import ROOT,REPORTS,ARTIFACTS,save_json
from cyber_audit.models import metrics

out=REPORTS/'robustness'
assert json.loads((out/'gpu_verification.json').read_text())['verified_records']==468
assert json.loads((out/'local_verification.json').read_text())['status']=='passed'
assert json.loads((out/'matched_supervised_verification.json').read_text())['verified_lr_rf_pairs']==156
summary=pd.read_csv(out/'gpu_summary.csv')
baseline=pd.read_csv(REPORTS/'colab_gpu/gpu_summary.csv');baseline=baseline[baseline.budget==25000].copy();baseline['variant']='gpu_baseline'
compare=pd.concat([baseline,summary],ignore_index=True)
compare.to_csv(out/'comparison.csv',index=False)
cpu_unique=pd.read_csv(out/'unique_vector_metrics.csv')
cpu_unique.groupby(['device_id','model'])[['ap','recall','fpr']].mean().groupby('model').mean().to_csv(out/'cpu_unique_summary.csv')
common=[]
for p in sorted((ARTIFACTS/'core').glob('device_*/seed_*/*/result.json')):
    r=json.loads(p.read_text());pred=pd.read_parquet(p.parent/'predictions.parquet')
    keep=(pred.binary_target==0)|pred.subtype.isin([1,2,3,4,5])
    m=metrics(pred.binary_target[keep].to_numpy(),pred.score[keep].to_numpy(),r['threshold'])
    common.append({'device_id':r['device_id'],'seed':r['seed'],'model':r['model'],**m})
common=pd.DataFrame(common);common.to_csv(out/'common_subtype_metrics.csv',index=False)
common.groupby(['device_id','model'])[['ap','recall','fpr']].mean().groupby('model').mean().to_csv(out/'common_subtype_summary.csv')
matched=[];baseline_thresholds=[]
for p in sorted((ARTIFACTS/'gpu_extension/budget_25000').glob('device_*/seed_*/*/result.json')):
    r=json.loads(p.read_text());pred=pd.read_parquet(p.parent/'predictions.parquet')
    with np.load(p.parent/'calibration.npz') as calibration: cs=calibration['score']
    yy=pred.binary_target.to_numpy();ss=pred.score.to_numpy()
    for target in [.001,.01,.05]:
        cut=float(np.quantile(cs,1-target,method='higher'));flag=ss>cut
        baseline_thresholds.append({'variant':'gpu_baseline','device_id':r['device_id'],'seed':r['seed'],'model':r['model'],'source_target_fpr':target,'recall':float(flag[yy==1].mean()),'fpr':float(flag[yy==0].mean())})
    for family,types in [('mirai',[6,7,8,9,10]),('gafgyt',[1,2,3,4,5])]:
        attack=pred.subtype.isin(types).to_numpy();benign=pred.binary_target.to_numpy()==0
        if not attack.any(): continue
        flagged=pred.score.to_numpy()>r['threshold']
        matched.append({'family':family,'device_id':r['device_id'],'seed':r['seed'],'model':r['model'],
            'recall':float(flagged[attack].mean()),'fpr':float(flagged[benign].mean())})
matched=pd.DataFrame(matched);matched.to_csv(out/'family_matched_baseline.csv',index=False)
matched_summary=matched.groupby(['family','device_id','model'])[['recall','fpr']].mean().groupby(['family','model']).mean()
matched_summary.to_csv(out/'family_matched_baseline_summary.csv')
pd.DataFrame(baseline_thresholds).groupby(['variant','device_id','model','source_target_fpr'])[['recall','fpr']].mean().groupby(['variant','model','source_target_fpr']).mean().to_csv(out/'baseline_gpu_threshold_summary.csv')
lines=['# Mevcut veri geliştirmeleri — sonuç ve sınırlar','','28 Ekim 2026. Ana CPU protokolü ve 81 koşu korundu. Yeni eğitimler T4 üzerinde cuML ile, yerel tanı ve açıklamalar kayıtlı CPU modelleriyle yapıldı. Yeni dış veri eklenmedi.','',
'## GPU karşılaştırması','','Seed ortalaması cihaz içinde; ardından eşit cihaz ağırlığı. Aile dışlama deneylerinde yalnız ilgili aileyi içeren cihazlar yer alır. Random-row satırları tam test cihazı deneyleriyle aynı gözlemler değildir; farkın tamamı sızıntı etkisi sayılmaz.','',
'| Koşul | Model | AP | Recall % | FPR % |','|---|---|---:|---:|---:|']
for r in compare.sort_values(['variant','model']).itertuples():
    lines.append(f'| {r.variant} | {r.model.upper()} | {r.ap:.6f} | {100*r.recall:.4f} | {100*r.fpr:.4f} |')
lines+=['','### Aynı test ailesi üzerindeki RF karşılaştırması','','| Test ailesi | Aileyi gören ana GPU RF recall % | Aile dışlanan RF recall % |','|---|---:|---:|']
for family in ['mirai','gafgyt']:
    r=summary[(summary.variant=='holdout_'+family)&(summary.model=='rf')].iloc[0]
    lines.append(f'| {family} | {100*matched_summary.loc[(family,"rf"),"recall"]:.4f} | {100*r.recall:.4f} |')
lines+=['','Bu tabloda test satırları eşleştirilmiştir; yine de aile dışlama sabit C/depth kullanırken ana model kaynak içi seçilmiş ayarlar kullanır. Fark yalnız eğitim ailesinin nedensel etkisi olarak yorumlanmaz.']
def get(variant,model,column):
    return float(compare[(compare.variant==variant)&(compare.model==model)][column].iloc[0])
lines+=['','## Bulguların yorumu','',
f"1. Kalibrasyon taşınabilirliği zayıf: RF FPR %{100*get('gpu_baseline','rf','fpr'):.3f} düzeyinden alternatif kalibrasyonda %{100*get('alternate_calibration','rf','fpr'):.3f} düzeyine çıktı. Bu varyant eğitim cihazı kümesini ve kaynak içi model seçimini de değiştirir; fark yalnız eşik cihazının nedensel etkisi değildir.",
f"2. En uzun decay grubunu çıkarmak bu RF ayarlarında iyileşme göstermedi: recall %{100*get('no_longest','rf','recall'):.3f}, FPR %{100*get('no_longest','rf','fpr'):.3f}. Daha az özellik otomatik kalite artışı sağlamadı; bunu tüm özellik seçimi yöntemlerine genellemek doğru olmaz.",
f"3. Eğitimde bulunmayan saldırı ailesi daha zor: RF Gafgyt dışlamada %{100*get('holdout_gafgyt','rf','recall'):.2f}, Mirai dışlamada %{100*get('holdout_mirai','rf','recall'):.2f} recall verdi. LR Mirai dışlamada %{100*get('holdout_mirai','lr','recall'):.2f} düzeyinde kaldı. Ana deneydeki tavana yakın LR/RF eşitliği bu daha zor koşulda korunmadı. Bu aile düzeyinde keşifsel aktarım testidir, gerçek zero-day kanıtı değildir.",
f"4. Random-row RF recall %{100*get('random_row','rf','recall'):.3f}, FPR %{100*get('random_row','rf','fpr'):.3f}. Aynı cihazların eğitim/testte görülmesi ve çok cihazlı benign kalibrasyon daha kolay bir koşul oluşturabilir. AP zaten tavana yakın olduğundan sadece AP farkı bu ayrımı yeterince göstermez; tüm fark sızıntı miktarı değildir.",
f"5. Tam örtüşmeleri tutan RF referansında AP {get('retain_overlap','rf','ap'):.6f}, FPR %{100*get('retain_overlap','rf','fpr'):.3f}. Örtüşme temizliğinin etkisi her metrikte aynı yönde değildir; test örneği tekrarlarının ağırlığını ayrıca incelemek gerekir.",
'6. Mevcut veride en güçlü sonraki bilimsel katkı kalibrasyon sınırlarını göstermek ve ayrı bir dış veri pilotuyla ortam değişimini test etmektir. Testte daha iyi görünen eşik veya model ana protokolün yerine geçirilmez.']
lines+=['','## Tasarım ve doğrulama','',
'- 468 koşul kaydı: en uzun decay grubunu çıkarma (81), alternatif kalibrasyon (81), tam örtüşmeleri tutma (81), Mirai dışlama (63), Gafgyt dışlama (81), random-row cihaz sonuçları (81). Random-row aynı seed/model için aynı örnekleri ve parametreleri kullanır; dokuz kayıt bağımsız deney replikası değildir.',
'- Alternatif kalibrasyon offset=2 için üç iç cihaz-grup katında yalnız kaynak cihazlarda yeni hiperparametre seçimi. Diğer kayıtlı varyantlarda kaynakta seçilen eski ayarlar sabit; yeni nested model araması iddiası yok.',
'- Aile dışlamada C=0.1 / RF depth=12 baştan sabit: dışlanan aile eski hiperparametre seçimi üzerinden geri sızdırılmaz. IF yalnız benign kullanır; IF için aile dışlama yeni eğitim bilgisi avantajı yaratmaz.',
'- Random-row ilk ataması %60/%20/%20; ardından test korunarak diğer rollerden tam vektör örtüşmeleri çıkarılır. Son kullanılabilir havuz oranları ilk atama oranlarıyla aynı değildir. Benign kalibrasyon çok cihazlıdır; fark yalnız split etkisini izole etmez.',
'- %0.1/%1/%5 kaynak eşikleri ve benzersiz vektör metrikleri kayıtlı skorlardan yeniden hesaplandı; ana eşik değiştirilmedi.',
'- GPU metrikleri yerelde sklearn ile 1e-12 toleransta yeniden oluşturuldu. Gerçek örnek kimlikleri, cihaz/hash ayrılığı, IF benign-only ve dışlanan saldırı ailesinin eğitimde bulunmaması kontrol edildi.',
'- Treelite sürüm uyumluluk uyarıları loglarda korundu. Altı varyanttan cihaz1/seed17 için 18 model, eşleşen 50k çıkarım partisiyle yeniden yüklendi ve skor kontrolünü geçti. Bu bütün modellerin her parti boyutunda ayrı test edildiği iddiası değildir.',
'','## Tekrar ve açıklama analizi','']
audit=json.loads((out/'duplicate_audit.json').read_text())
lines.append(f"{audit['logical_rows']:,} satırda {audit['unique_vectors']:,} benzersiz vektör; {audit['redundant_rows']:,} tekrar. İkili etiket çelişkisi olan vektör sayısı {audit['binary_label_conflicting_vectors']}. Alt tip dökümü duplicates_by_subtype.csv, cihaz çifti ortaklığı device_vector_overlap.csv içinde.")
dup=pd.read_csv(out/'duplicates_by_subtype.csv')
lines.append(f"Cihaz içi tekrar toplamı yalnız {int(dup.redundant_rows.sum()):,} satır (%{100*dup.redundant_rows.sum()/dup.rows.sum():.3f}). Global %64.85 tekrarın büyük kısmı cihazlar arası ortaklıktır; bunu tamamen ardışık pencere tekrarı diye yorumlamak doğru değildir.")
lines.append('Sınıf bazında yalnız 3 benign benzersiz vektör çok cihazlıdır; saldırıda bu sayı 1,871,050. Yüksek ortaklık normal cihaz davranışlarının genel benzerliğinden çok saldırı vektörlerinde yoğunlaşır. Ayrıntı: duplicates_by_binary_label.csv ve docs/LOCAL_DATA_DIAGNOSTICS.md.')
local=json.loads((out/'local_verification.json').read_text())
lines+=['',f"{local['explanation_records']} kayıtlı CPU modelinde 128 sabit uniform test örneği açıklandı. RF path-dependent TreeSHAP eğitim yaprak sayımlarını referans alır; LR katkıları logit uzayında yeniden oluşturulur; IF için yalnız benign referans sapması raporlanır, SHAP iddiası yok.",
'İlk interventional RF açıklaması 1e-5 yeniden oluşturma kontrolünü geçmedi (cihaz 1/seed17 azami fark 2.57e-4); bu sonuç kullanılmadı. Eğitim yaprak sayımlarına dayanan yöntemle kontrol yeniden yapıldı. SHAP/katsayılar nedensel kanıt değildir. Açıklama örnekleri iyi sonuçlara göre seçilmedi.',
'Özellik ailesi katkıları, üye özelliklerin ortalama mutlak katkılarının toplamıdır; aileler farklı sayıda ve ilişkili özellikler içerir. Bu toplamlar grup-koalisyon SHAP değeri veya bağımsız nedensel önem olarak okunmamalıdır.',
'','Benzersiz vektör ve ortak alt tip sonuçları ana satır-ağırlıklı metriklerin yerine geçmez. Benzersiz vektör ağırlığı, trafik olaylarının gerçek önemini de garanti etmez.',
'','## Kanıt dosyaları','',
'- reports/robustness/gpu_verification.json ve local_verification.json',
'- reports/robustness/comparison.csv, gpu_threshold_summary.csv, cpu_unique_summary.csv, common_subtype_summary.csv',
'- reports/robustness/feature_contributions.csv, feature_family_contributions.csv, explanation_stability.csv',
'- artifacts/robustness/: her koşulda örnek/test/kalibrasyon kimlikleri, skorlar, GPU model ve sonuç JSON',
'- artifacts/explanations/: açıklama örnekleri, yerel katkılar ve eğitim referans kimlikleri',
'','## Kapsam sınırı','',
'Bu ek analizler çekirdek sonuçlar görüldükten sonra yapılmıştır. Marka/model grubunu birlikte dışlama ayrı bir sonraki keşifsel uzantıdır; bu deneyde uygulanmadı. Bağımsız ağ/veri seti ve gerçek zaman doğrulaması yoktur. T18 mühendislik ölçek deneyi ve final belge/sunum kapanışı bu çalışmanın parçası değildir.']
(ROOT/'docs/ROBUSTNESS_RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axes=plt.subplots(1,2,figsize=(13,5))
rf=compare[compare.model=='rf'].copy()
axes[0].barh(rf.variant,100*rf.recall,color='#247c94');axes[0].set_xlabel('Attack recall (%)')
axes[1].barh(rf.variant,100*rf.fpr,color='#ba5946');axes[1].set_xlabel('Benign false-positive rate (%)')
axes[0].set_xlim(0,101)
fig.suptitle('Random Forest: sensitivity and exploratory holdouts\nDifferent test populations; equal weight within each included device set')
fig.tight_layout();fig.savefig(out/'rf_comparison.png',dpi=160);plt.close(fig)
print(compare[['variant','model','ap','recall','fpr']].to_string(index=False))
