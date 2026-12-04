import json
import pandas as pd
from cyber_audit.common import ROOT,REPORTS
p=REPORTS/'robustness';inv=json.loads((REPORTS/'data_inventory.json').read_text())
names={d['device_id']:d['name'] for d in inv['devices']}
audit=json.loads((p/'duplicate_audit.json').read_text());dup=pd.read_csv(p/'duplicates_by_subtype.csv')
binary=pd.read_csv(p/'duplicates_by_binary_label.csv')
pair=pd.read_csv(p/'device_vector_overlap.csv');pair=pair[pair.device_a<pair.device_b].sort_values('jaccard',ascending=False)
u=pd.read_csv(p/'unique_vector_metrics.csv').groupby(['device_id','model'])[['ap','recall','fpr']].mean().groupby('model').mean()
u.to_csv(p/'cpu_unique_summary.csv')
base=pd.read_csv(REPORTS/'core_summary.csv').set_index('model')
fam=pd.read_csv(p/'feature_family_contributions.csv')
stable=pd.read_csv(p/'explanation_stability.csv')
v=json.loads((p/'local_verification.json').read_text())
lines=['# Yerel veri ve kayıtlı model tanıları','','28 Ekim 2026. Yeni eğitim yok; mevcut CPU referans modelleri ve test skorları kullanıldı.','',
'## Tekrarların yeri','',
f"Global {audit['redundant_rows']:,} tekrarın yanında cihaz içinde toplam yalnız {int(dup.redundant_rows.sum()):,} tekrar var (%{100*dup.redundant_rows.sum()/dup.rows.sum():.3f}). Dolayısıyla global tekrarı yalnız ardışık trafik pencereleriyle açıklamak desteklenmiyor. Aynı vektörün zıt ikili etiket taşıdığı kimlik sayısı {audit['binary_label_conflicting_vectors']}.",
'','| Cihaz A | Cihaz B | Ortak benzersiz vektör | A benzersizlerinin ortak payı | Jaccard |','|---|---|---:|---:|---:|']
for r in pair.head(6).itertuples(): lines.append(f'| {names[r.device_a]} | {names[r.device_b]} | {r.shared_unique_vectors:,} | %{100*r.fraction_of_a_unique:.2f} | {r.jaccard:.4f} |')
lines+=['','Bu, mevcut tablonun özellik düzeyindeki ortaklığıdır; fiziksel cihazların aynı olduğu, etiketlerin yanlış olduğu veya kaynağın nasıl oluştuğu hakkında sonuç çıkarılmaz. Eğitim/test tam vektör temizliği ana deneyde zaten uygulanmıştır.','',
'## Testte benzersiz vektörlere eşit ağırlık','',
'Her cihaz içinde her özgün float64 vektör kimliğinin ilk temsilcisi alınır. Bu ikincil hesap, özgün test kayıtlarını veya ana sonuçları değiştirmez. Seed sonra cihaz ortalaması kullanılır.','',
'| Model | Ana recall % | Benzersiz recall % | Ana FPR % | Benzersiz FPR % |','|---|---:|---:|---:|---:|']
for kind,r in u.iterrows():lines.append(f'| {kind.upper()} | {100*base.loc[kind,"recall"]:.4f} | {100*r.recall:.4f} | {100*base.loc[kind,"fpr"]:.4f} | {100*r.fpr:.4f} |')
lines+=['','RF/LR recall yüksekliği testte sık tekrarlanan vektörlere ağırlık verilmesine tek başına bağlanamaz. FPR ağırlıklandırmaya daha duyarlıdır. Bu analiz yakın vektörleri veya ortak toplama ortamını ortadan kaldırmaz.','',
'## Modelin kullandığı özellik aileleri','',
'RF path-dependent TreeSHAP katkıları, üye özelliklerdeki mutlak katkılar toplanarak ve her model içinde normalize edilerek özetlendi. Eğitim yaprak sayımları referanstır. Aileler farklı büyüklüktedir; bu tablo grup-koalisyon SHAP değeri değildir.','',
'| RF özellik ailesi | Ortalama mutlak katkı payı % |','|---|---:|']
for family,share in fam[fam.model=='rf'].groupby('family').share.mean().sort_values(ascending=False).items():lines.append(f'| {family} | {100*share:.2f} |')
lines+=['','| Model | Aile sıralaması ortalama Spearman | En düşük çift |','|---|---:|---:|']
for r in stable.itertuples():lines.append(f'| {r.model.upper()} | {r.mean_pairwise_family_rank_spearman:.4f} | {r.minimum:.4f} |')
lines+=['','## Ortaklık normal trafikte mi saldırıda mı?','','| Etiket | Benzersiz vektör | Birden çok cihazda bulunan benzersiz vektör | Cihazlar arası ek tekrar satırı |','|---|---:|---:|---:|']
for r in binary.itertuples(): lines.append(f'| {r.label} | {r.unique_vectors:,} | {r.unique_vectors_present_on_multiple_devices:,} | {r.additional_cross_device_redundant_rows:,} |')
lines+=['','Benign tarafta yalnız 3, saldırı tarafında 1,871,050 benzersiz vektör birden çok cihazda bulunuyor. Ortaklık esas olarak saldırı trafiğinde yoğunlaşıyor; tüm cihazların normal davranışlarının birbirine benzediği sonucu desteklenmiyor. Bu, yüksek saldırı ayırımı ile değişken yanlış alarmın birlikte görülmesini açıklayan güçlü bir veri içi gözlemdir; nedenin donanım, saldırı üretimi veya toplama süreci olduğu burada ayrıştırılmadı.']
err=max(r['reconstruction_max_error'] for r in v['explanations'] if r['model']=='rf')
lines+=['',f'81 model kaydında 128 uniform test örneği kullanıldı. RF olasılık yeniden oluşturma azami hatası {err:.3g}. LR açıklamaları logit katkılarıdır; IF değerleri benign referans sapmalarıdır, SHAP değildir. IF için daha yüksek sıralama kararlılığı daha iyi saldırı tespiti anlamına gelmez.',
'','İlk interventional RF SHAP denemesi yeniden oluşturma kontrolünü geçmedi ve raporlanan açıklama olarak kullanılmadı; eğitim yapraklarına dayanan yöntemin kontrolü geçti. SHAP dağılımı model davranışını açıklar; saldırı nedenini veya gerçek dünyada geçerliliği kanıtlamaz.']
(ROOT/'docs/LOCAL_DATA_DIAGNOSTICS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('LOCAL_DIAGNOSTICS_REPORT_READY')
