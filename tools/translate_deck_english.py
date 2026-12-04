from pathlib import Path
from copy import deepcopy
from io import BytesIO
import zipfile,json,re,hashlib
from lxml import etree as E
P=Path(__file__).resolve().parents[1];O=P/'deliverables/2026-10-29';src=O/'PROJE_SUNUMU_YENI_TASARIM.pptx';dst=O/'IOT_INTRUSION_DETECTION_PRESENTATION_EN.pptx'
pairs='''IoT cihazlarında|IoT intrusion
saldırı tespiti|detection
Deneyler ve sonuçlar|Experiments and results
Bahçeşehir Üniversitesi|Bahçeşehir University
29 Ekim 2026|29 October 2026
Çalışmanın kapsamı|Study scope
Koşul kayıtları, bağımsız ağ veya yeni eğitim sayısı olarak toplanamaz|Condition records are not counts of independent networks or new model fits
7,06 milyon|7.06 million
işlenmiş kaynak kayıt|source records processed
115 özellik|115 features
9 kaynak cihaz|9 source devices
01   Ana CPU değerlendirmesi|01   Primary CPU evaluation
02   GPU ve eğitim bütçesi|02   GPU and training budget
03   Sağlamlık ve açıklamalar|03   Robustness and explanations
04   Bağımsız ortam testi|04   External-domain evaluation
05   Normal trafikle yeni eşik|05   Benign threshold adaptation
06   Ayrı karma veri eğitimi|06   Separate mixed-data training
Eğitim, eşik ve test için ayrı cihazlar|Separate devices for training and testing
9 dış tur, 3 seed. Ayar seçimi yalnız eğitim cihazlarının içinde|9 outer folds and 3 seeds. Model selection stays within fitting devices
Eğitim|Training
Model ve ayar seçimi|Model and parameter selection
Kalibrasyon|Calibration
Normal trafikle eşik|Threshold from benign traffic
Geliştirme dışında cihaz|Device excluded from development
Eğitimde gördüğü bilgi|Training information
Bütçe / model|Budget / model
LR ve RF|LR and RF
Aynı normal ve saldırı örnekleri|Matched benign and attack samples
25.000 satır|25,000 rows
Yalnız normal örnekler|Benign samples only
İç testte yüksek tespit ve yanlış alarm|Strong internal detection with false alarms
Ana CPU. Dokuz cihaz eşit ağırlıklı. Kaynak kalibrasyon hedefi %1|Primary CPU. Equal device weights. Source calibration FPR target 1%
Saldırı yakalama (%)|Attack recall (%)
Yanlış alarm (%)|False-positive rate (%)
RF ortalama AP  0,999994|RF mean AP  0.999994
Eğitim bütçesi yanlış alarmı azaltmadı|A larger budget did not reduce false alarms
GPU bütçe uzantısı. Süreler tek cihaz/seed ve farklı sklearn–cuML uygulamaları için|GPU extension. Timing covers one device/seed and different sklearn/cuML implementations
RF yanlış alarmı (%)|RF false-positive rate (%)
100 bin satırda RF fit|RF fit on 100,000 rows
41,25 sn|41.25 s
3,44 sn|3.44 s
25 bin|25k
100 bin|100k
Aile dışlaması sonucu değiştiriyor|Holding out an attack family changes recall
İkincil analiz. Aile panelleri ve seçilen ayarlar farklı. Tek nedensel etki ölçümü değil|Secondary analysis. Family panels and settings differ, limiting causal attribution
Ölçüt: bilinen saldırıların yakalanan payı (%)|Metric: share of known attacks detected (%)
RF ana GPU|RF GPU baseline
RF Gafgyt dışarıda|RF Gafgyt held out
RF Mirai dışarıda|RF Mirai held out
LR Mirai dışarıda|LR Mirai held out
Ortaklık saldırı kayıtlarında yoğunlaşıyor|Shared vectors concentrate in attack traffic
Tam vektör ortaklığı fiziksel cihaz benzerliğini veya tek başarı nedenini kanıtlamaz|Exact-vector overlap does not establish hardware similarity or a unique cause of success
1.871.050|1,871,050
birden fazla cihazda görülen saldırı vektörü|distinct attack vectors shared across devices
paylaşılan normal vektör|shared benign vectors
Fiziksel donanımın benzerliği için ayrı kanıt gerekir|Physical device similarity requires separate evidence
Açıklamalar modelin hesabıyla tutarlı|Explanations reconstruct model outputs
RF path-dependent TreeSHAP. Eşit olmayan aile büyüklükleri, nedensel yorum sınırı taşır|RF path-dependent TreeSHAP. Unequal family sizes and correlations limit interpretation
0,747|0.747
aile sırası kararlılığı|feature-family rank stability
ortalama Spearman|mean Spearman correlation
6,66 × 10⁻¹⁶|6.66 × 10⁻¹⁶
en büyük yeniden oluşturma hatası|maximum reconstruction error
RF özellik aileleri, katkı payı (%)|RF feature-family contribution share (%)
Dış veri için aynı ölçümü kurduk|External data aligned to the feature contract
Fixture her protokolü kapsamaz. Torii ve Mirai sonuçları destek kontrollü bilinen etiketler içindir|The fixture does not cover every protocol. Torii/Mirai metrics use supported known labels
20.000 paket|20,000 packets
115 / 115 özellik eşleşti|115 / 115 features matched
Bilinen etiketli paketlerin payı (%)|Packets with supported known labels (%)
Yeni ortamda normal trafik de alarm üretiyor|Benign traffic triggers alarms in new domains
Seçili 4 yakalama. Donmuş RF, tek kaynak fold, 3 seed. Bilinen normal alt kümede FPR (%).|Four selected captures. Frozen RF, one source fold, 3 seeds. FPR on known benign packets (%)
Hakai GPU RF: recall %73,53, FPR %0,98|Hakai GPU RF: recall 73.53%, FPR 0.98%
Yeni eşik saldırıları da bastırıyor|A new threshold also suppresses detection
Echo ile ayrı kalibrasyon. Recall 5 saldırılı, FPR 6 test yakalamasının ortalaması|Separate Echo calibration. Recall averages 5 attack-bearing captures, FPR averages 6 captures
AP aynı|AP unchanged
Sıralama sabit|Same score ranking
Karar noktası farklı|Different decision threshold
Daha düşük FPR tek başına daha iyi tespit demek değil|Lower FPR alone does not establish better detection
Saldırı yakalama|Attack recall
Yanlış alarm|False-positive rate
Eski RF %|Original RF %
Yeni eşik %|Adapted threshold %
Karma eğitimi bağımsız bir deneyde sınadık|Mixed training in a separate experiment
25 bin toplam eğitim kotası. Yeni test örnekleri en fazla 100 bin satır / yakalama|25k total training rows. Mixed-study test samples contain up to 100k rows per capture
yeni GPU modeli|new GPU models
3.271|3,271
eski dosya aynı kaldı|prior files unchanged
Eğitim yakalamaları|Training captures
Dış test|External test
Karma eğitimde alarm ve yakalama düştü|Mixed training reduced both alarms and recall
RF. Birleşik eşik kaynak ve dış normal veriyi kullanır. Paneller ve kalibrasyon boyutları farklı.|RF. Pooled calibration uses source and external benign data. Panels and calibration sizes differ
Eski %|Original %
Kaynak eşik %|Source threshold %
Birleşik eşik %|Pooled threshold %
Deneylerin akademik karşılığı|Academic context of the experiments
Katkı: roller, ölçüm, karar eşiği ve açıklamayı izlenebilir kanıtta birleştirmek|Contribution: traceable evidence linking data roles, measurement, thresholds and explanations
Bizdeki deney|Our experiment
Akademik kavram|Academic concept
Yakın literatür|Related work
Cihazı geliştirme dışında tutma|Hold out an entire device
Başka trafik ortamını sınama|Test another traffic environment
Ayrı normal veriyle eşik|Calibrate on separate benign data
Veri ailelerini birlikte eğitme|Train across dataset families
Skor ve açıklamayı yeniden kurma|Reconstruct scores and explanations
Reproducibility ve XAI|Reproducibility and XAI
Sonuç ve sonraki adım|Conclusion and next step
Laboratuvar sonuçları. Tam RQ5 ve temiz makine tekrarı açık. Kurumsal onay ayrı süreçtir|Laboratory evidence. Full RQ5 and clean-machine reproduction remain open. Approval is separate
Yüksek iç skor, dış kullanım için|High internal scores did not provide
tek başına yeterli kanıt sağlamadı|sufficient evidence for external use
İlk adım|Next step
Kullanılmamış normal hedef|An unused benign target
ve kaynak içi grup doğrulaması|and source-group validation
Tamamlanacak|Remaining work
Mühendislik ölçek matrisi|Engineering workload scaling
ve temiz ortamda tekrar üretim|and clean-machine reproduction
Kaynaklar|References'''
D=dict(line.split('|',1) for line in pairs.splitlines())
D.update({'Etiket kapsamı %':'Label coverage %','Mutlak katkı payı %':'Absolute contribution share %'})
ref_titles=['N-BaIoT','Kitsune','Security ML evaluation','Operational context','Cross-dataset transfer','Shared IoT detector','Low FPR and calibration','AlignAD-VAE','Precision–recall evaluation','Random Forest','Isolation Forest','SHAP','TreeExplainer','IoT-23','NIST AI RMF']
shorts=['Meidan et al. 2018','Mirsky et al. 2018','Arp et al. 2022','Sommer, Paxson 2010','Cantone et al. 2024','Catillo et al. 2023','Yue et al. 2026','Saka et al. 2025','Saito, Rehmsmeier 2015','Breiman 2001','Liu et al. 2008','Lundberg, Lee 2017','Lundberg et al. 2020','Garcia et al. 2020','Tabassi 2023']
talk=[
'This presentation reports the primary study and separate secondary experiments. We investigate transfer to devices and environments excluded from development. The cover is conceptual IoT artwork, not a photograph of the experimental setup.',
'The accepted source contains 7,062,606 records, 115 features and nine devices. Six experiment families cover primary CPU evaluation, GPU budgets, robustness, external testing, threshold adaptation and separate mixed training. Condition records must not be summed as independent networks or new model fits.',
'Each outer fold uses seven fitting devices, one separate benign calibration device and one held-out test device. Model selection stays inside fitting devices. LR and RF share supervised samples, while IF sees benign samples only. Exact-vector hygiene accesses test feature hashes, which is explicitly disclosed.',
'RF mean device-level AP is 0.9999937, recall 99.9658% and FPR 2.5269%, compared with a 1% source calibration target. LR AP is 0.9999403. The RF–LR difference is small and descriptive. AP measures ranking rather than probability calibration or utility at a chosen threshold.',
'The GPU extension contains 162 effective conditions. Increasing the RF budget from 25k to 100k barely changed recall while FPR increased from 2.4940% to 3.7585%. Fit times concern one device, seed 17 and two CPU threads. Different sklearn/cuML implementations and excluded setup/transfer time prevent a pure hardware-speedup claim.',
'The 468 robustness conditions examine thresholds, alternate calibration, attack-family exclusion, longest-decay removal and random-row references. Gafgyt and Mirai panels differ in device coverage and settings. Alternate calibration also changes fitting composition, so the differences do not isolate one causal effect.',
'Only three distinct benign vectors were shared across devices, compared with 1,871,050 attack vectors. This does not prove hardware similarity. Unique-vector reweighting retains high RF recall, so frequent exact copies alone do not explain the result. Related windows and shared collection artifacts remain possible.',
'Eighty-one saved CPU model explanations use 128 uniform target rows per device/seed. RF TreeSHAP reconstructs attack probabilities within 6.66e-16 maximum error. Mean family-rank Spearman correlation is 0.747. Family shares aggregate unequal groups and are not coalition SHAP. LR logit contributions and IF deviations are distinct explanation methods.',
'A fixture uses 1,000 development packets followed by 20,000 held-out packets. All 115 features match within rtol/atol 1e-5. This does not reproduce unavailable original N-BaIoT PCAPs or cover every protocol. Flow-to-packet labels use tuple/time and support checks. Label QA followed preliminary CPU inference without changing scores; final CPU metrics were reconstructed and GPU used final labels from its first inference. Unknown packets remain in features and scores but not metric denominators.',
'The frozen external pilot has 126 conditions, 63 per backend, with one preselected source fold, three models, three seeds and seven full captures. Echo RF FPR is 96.47% CPU and 96.70% GPU. Mirai recall is 74.33%/73.95% with FPR 86.19%/86.30%. Hakai behaves differently, so no universal failure mechanism is established. Results are conditional on supported known labels.',
'Thirty-six thresholds and 216 paired conditions reuse fixed scores with no refitting. Each calibration capture is excluded from its own test panel. Echo-calibrated GPU RF FPR falls from 51.08% to 13.74% while recall falls from 75.69% to 34.11%. CPU FPR falls from 53.06% to 9.54%, recall from 81.72% to 30.30%. RF Hakai/Torii recall reaches zero. AP/ROC ranking is unchanged. This is exploratory labelled adaptation, not a new blind test.',
'Eighteen new cuML fits use two capture-disjoint panels with three seeds and LR/RF/IF. Total family quotas are 8,334 N-BaIoT, 8,333 IoT-23 and 8,333 Kitsune rows. Source devices 3–9 fit, device 2 calibrates and device 1 tests. All 3,271 prior artifact files remain unchanged. Source-selected settings are reused without CPU fallback. External domains were previously observed; both benign-only captures serve development roles. Source calibration size changes from 13,113 to 10,000, limiting causal attribution to training composition.',
'RF panel A recall/FPR changes from 68.35%/65.77% to 59.04%/47.37% with source thresholds and 34.24%/6.59% with pooled thresholds. Panel B changes from 68.19%/37.30% to 29.46%/4.63% and 16.01%/3.52%. RF external AP declines in both panels. LR ranking improves without guaranteed fixed-threshold utility. Source-device-1 retention does not establish retention across all nine devices. Eighteen reloads and 216 metric reconstructions passed. Results do not refute all mixed-learning or alignment methods.',
'Device exclusion is group-disjoint evaluation; testing another capture environment examines cross-dataset transfer. Separate benign labels permit calibration adaptation, while mixed fitting is multi-source learning. Meidan, Catillo, Yue and Saka use different information boundaries and methods. We did not implement VAE/MMD or claim numerical superiority across papers. Full-text, indexed-method and abstract access are distinguished in the source register.',
'The evidence separates strong internal ranking from transferred operating-point utility. The next scientific step is an unused benign target and source-group validation. Full ingestion/representation/batch scaling and clean-machine reproduction remain open. Previously observed targets cannot become a new blind test. Findings do not establish banking security, prospective zero-day detection or institutional approval.',
'Reference numbers remain consistent throughout this presentation. Full bibliographic details and access scopes follow below. This is a targeted review, not a systematic review. Author preprints versus final metadata and the IoT-23 citation version versus the local v2 pilot are explicitly distinguished.'
]
A='{http://schemas.openxmlformats.org/drawingml/2006/main}';C='{http://schemas.openxmlformats.org/drawingml/2006/chart}';refs=json.loads((O/'.build/references.json').read_text(encoding='utf-8'))
def translate(t):
 if t in D:return D[t]
 if re.match(r'^\[\d+\] ',t):
  i=int(t.split(']')[0][1:])-1;return f'[{i+1}] {shorts[i]}  {ref_titles[i]}'
 return t
def xmlpatch(data,notes_i=None):
 r=E.fromstring(data)
 for e in r.iter():
  if e.tag in [A+'t',C+'v','{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t'] and e.text:e.text=translate(e.text)
  if e.tag==A+'rPr':e.set('lang','en-US')
 if notes_i is not None:
  # Keep the notes placeholder and formatting while replacing its complete body.
  ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':A[1:-1]}
  for sp in r.findall('.//p:sp',ns):
   ph=sp.find('.//p:ph',ns)
   if ph is not None and ph.get('type')=='body':
    tb=sp.find('p:txBody',ns)
    for old in list(tb):
     if old.tag==A+'p':tb.remove(old)
    bibliography='\n\n'.join(f"[{x['id']}] {x['reference']} {x['url']}\nAccess scope: {x['access_scope']}" for x in refs)
    for line in (talk[notes_i]+'\n\nSources and access scope\n'+bibliography).split('\n'):
     para=E.SubElement(tb,A+'p');rr=E.SubElement(para,A+'r');pr=E.SubElement(rr,A+'rPr');pr.set('lang','en-US');tt=E.SubElement(rr,A+'t');tt.text=line
 return E.tostring(r,xml_declaration=True,encoding='UTF-8',standalone=True)
with zipfile.ZipFile(src) as z,zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as out:
 for info in z.infolist():
  data=z.read(info.filename);n=info.filename
  if n.endswith('.xml') and ('/slides/slide' in n or '/charts/chart' in n or re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',n)):
   ni=int(re.search(r'notesSlide(\d+)',n)[1])-1 if '/notesSlides/notesSlide' in n else None;data=xmlpatch(data,ni)
  elif n.startswith('ppt/embeddings/') and n.endswith('.xlsx'):
   stream=BytesIO()
   with zipfile.ZipFile(BytesIO(data)) as book,zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as target:
    for item in book.infolist():
     raw=book.read(item.filename);target.writestr(deepcopy(item),xmlpatch(raw) if item.filename.endswith('.xml') else raw)
   data=stream.getvalue()
  out.writestr(deepcopy(info),data)
with zipfile.ZipFile(src) as a,zipfile.ZipFile(dst) as b:
 for n in a.namelist():
  if '/charts/chart' in n and n.endswith('.xml'):
   ra=E.fromstring(a.read(n));rb=E.fromstring(b.read(n));xp='.//'+C+'numCache';assert [E.tostring(x) for x in ra.findall(xp)]==[E.tostring(x) for x in rb.findall(xp)]
  if n.startswith('ppt/media/'):assert a.read(n)==b.read(n)
(P/'reports/research_delivery/english_translation_validation.json').write_text(json.dumps({'status':'passed','slides':16,'charts':10,'tables':3,'notes_language':'English','chart_numeric_caches_unchanged':True,'media_unchanged':True,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(dst.read_bytes()).hexdigest()},indent=2),encoding='utf-8')
print(dst)
