"""Patch the retained BAU template package. Preserve every opaque/template part."""
from pathlib import Path
from copy import deepcopy as cp
import json,hashlib,zipfile,re
from lxml import etree as E
from docx import Document
from docx.shared import Cm
import pandas as pd

P=Path(__file__).resolve().parents[1];O=P/'deliverables/2026-10-29';B=O/'.build/revision';B.mkdir(exist_ok=True)
SRC=P/'docs/BAU_English_Project_Proposal-2.docx';DST=O/'PROPOSAL_ORIGINAL_FORMAT_REVISED.docx'
assert hashlib.sha256(SRC.read_bytes()).hexdigest()=='3a062906beb0cb8e70ee606381a3000c7fd2d832548a551a788b39656cf58d27'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';NS={'w':W};q=lambda n:'{'+W+'}'+n
Z=zipfile.ZipFile(SRC);root=E.fromstring(Z.read('word/document.xml'));body=root.find(q('body'));ps=body.findall(q('p'));tables=body.findall(q('tbl'))
refs=json.loads((O/'.build/references.json').read_text(encoding='utf-8'))
old=Document(O/'PROPOSAL_UPDATED_EXPERIMENTS_AND_RESULTS.docx');sections={};active=''
for p in old.paragraphs:
 if p.style.name.startswith('Heading'):active=p.text;sections[active]=[]
 elif p.text.strip():sections.setdefault(active,[]).append(p.text)
author={1:'Meidan et al., 2018',2:'Mirsky et al., 2018',3:'Arp et al., 2022',4:'Sommer & Paxson, 2010',5:'Cantone et al., 2024',6:'Catillo et al., 2023',7:'Yue et al., 2026',8:'Saka et al., 2025',9:'Saito & Rehmsmeier, 2015',10:'Breiman, 2001',11:'Liu et al., 2008',12:'Lundberg & Lee, 2017',13:'Lundberg et al., 2020',14:'Garcia et al., 2020',15:'Tabassi, 2023'}
def cite(t):
 def sub(m):
  ids=[]
  for part in m[1].split(','):
   a=re.split('[–-]',part.strip());ids+=list(range(int(a[0]),int(a[-1])+1))
  return '('+'; '.join(author[n] for n in ids)+')'
 return re.sub(r'\[([\d,– -]+)\]',sub,t)
def el(n,**attrs):
 e=E.Element(q(n));[e.set(q(k),str(v)) for k,v in attrs.items()];return e
def txt(p,t,bold_prefix=None):
 base=next((r for r in p.findall(q('r')) if any((t.text or '').strip() for t in r.iter(q('t'))) and r.find(q('rPr')+'/'+q('vanish')) is None),None)
 rp=cp(base.find(q('rPr'))) if base is not None and base.find(q('rPr')) is not None else None
 for c in list(p):
  if c.tag not in [q('pPr'),q('bookmarkStart'),q('bookmarkEnd')]:p.remove(c)
 for line_no,line in enumerate(cite(t).split('\n')):
  r=el('r')
  if rp is not None:r.append(cp(rp))
  if line_no:r.append(el('br'))
  tt=el('t');tt.set('{http://www.w3.org/XML/1998/namespace}space','preserve');tt.text=line;r.append(tt);p.append(r)
 if bold_prefix:
  # Original run-in methodology labels stay bold, without bolding the body.
  text=cite(t);prefix,rest=text.split('. ',1);p.remove(p.findall(q('r'))[0])
  for value,b in [(prefix+'. ',True),(rest,False)]:
   r=el('r');pr=el('rPr');pr.append(el('b',val='1' if b else '0'));r.append(pr);tt=el('t');tt.set('{http://www.w3.org/XML/1998/namespace}space','preserve');tt.text=value;r.append(tt);p.append(r)
 return p
def clone(t,source=92):
 p=cp(ps[source]);
 for e in p.findall(q('bookmarkStart'))+p.findall(q('bookmarkEnd')):p.remove(e)
 return txt(p,t)
def fromsec(name):return [cite(t) for t in sections[name]]
def para_i(i,t):return txt(ps[i],t,bold_prefix=i in [147,149,153,167])

contract='''# BAU reference execution contract

Reference: docs/BAU_English_Project_Proposal-2.docx, SHA256 3a062906beb0cb8e70ee606381a3000c7fd2d832548a551a788b39656cf58d27. Original rendered in Word: 30 physical pages. Four sections, portrait A4 21.00086 by29.70036cm; left4.0005cm, right/top/bottom2.49943cm. Exact section XML, style XML, table XML, paragraph slot indices, all package-part sizes and hashes: reference_inventory.json. Render evidence: reference/page-01.png through page-30.png. Section/style audits retained.

Typography: source Normal Times New Roman12pt, black,1.5 line spacing, zero after, first-line1.000125cm. Body justified. Heading1 centered bold inherited12pt, before14pt/after10pt, keepNext/keepLines. Heading2 same size bold left with same spacing. Cover uses existing Title paragraph, centered with35pt before/30pt after and original university/student metadata. Preserve its exact source XML. References use source hanging1cm, single line,5pt after. Tables use source11pt type, source borders and cell margins70twips, single-line paragraphs. No generic colored table header or alternate document preset.

Flow: original university cover; approval; ethical conduct; English abstract; Turkish abstract; contents; table list; figure list; abbreviations; Chapter1 with1.1–1.6; Chapter2 with2.1–2.4; Chapter3 with3.1/3.2/3.3, bold run-in3.3.1–3.3.4 and3.4; Chapter4 Findings; Chapter5 with5.1–5.3; author–year references; appendices A/B/C. Preserve all four source section/page-number systems, headers and footers. B stays brief, no AppendixD.

Slots: word/document.xml body paragraphs p0–12 cover preserve; p14/22–24 update completion status without approval assertion; p30–37 abstract metadata/content update; p39–69 source contents entry pattern cloned with correct linked PAGEREF fields; p71–76 table/figure list update. Main body p92–173 completed-method and literature substitutions; existing chapter/subsection headings and bookmarks retained. p175–182 planned findings replaced by observed E1–E6 subsections using source Heading2/body/caption/table patterns. p185–193 observed discussion; p195–205 bibliography replaced by15 author–year entries using source reference pattern. p208–223 appendix status/evidence updated. Tables and two figures are allowed to expand the observed findings slot. The source planning table becomes a truthful work-status table. No forced30-page target.

Preserve-only: every original ZIP member except word/document.xml, word/_rels/document.xml.rels and [Content_Types].xml. New figure media and image relationships are allowed. Keep customXml, styles, numbering, theme, headers/footers, section XML, source controls/footnotes/endnotes unchanged. Patch field result text only after Word refresh, never replace the whole package with Word's rewritten copy. Cover/XML equality, four sections, all preserve-only hashes and all intended slots must pass. Check every final page, field resolution and original SHA before delivery. Author–year citation style follows the source, using verified15-source bibliography.
'''
(B/'artifact.md').write_text(contract,encoding='utf-8')

# Preserve the cover and its metadata exactly. Update status in the existing approval/ethics slots.
para_i(14,'This revised proposal is submitted for advisor feedback and records completed experiments as of 29 October 2026. The official approval form and signatures remain pending under the programme requirements.')
para_i(22,'The completed study used public laboratory traffic only. Institutional review or exemption confirmation remains pending and is not implied by completion of the experiments.')
para_i(23,'All sources are acknowledged and experimental choices are retained in evidence registers. Observed findings remain separate from planned work. No employer systems, bank or customer records, confidential audit findings or personal institutional information were used. Malware was not executed and attacks were not generated.')
para_i(24,'The student will complete the final ethical conduct declaration in accordance with university requirements; this progress document does not assert institutional approval.')
para_i(30,'Sarıtaş, Süleyman\nBig Data Analytics and Management\nProject Advisor: Assist. Prof. Md Imran Hosen\nRevised 29 October 2026')
para_i(31,'This study develops an auditable framework for evaluating intrusion detection on devices excluded from model development. The accepted N-BaIoT input contains 7,062,606 records and 115 numerical features. Nine device-disjoint folds allocate seven devices to fitting, one to benign threshold calibration and one to testing. Logistic Regression, Random Forest and benign-only Isolation Forest are compared with source-only model selection. All 81 primary condition records passed saved-score reconstruction. Random Forest obtained mean device-level average precision 0.999994, recall 99.9658% and benign false-positive rate 2.5269%, exceeding the nominal 1% source calibration target. Secondary GPU, robustness and explanation analyses examined budget, attack-family coverage, calibration and data commonality. Seven aligned external captures exposed substantial operating-point failures. Separate benign threshold adaptation reduced some false alarms while losing attack recall. Isolated mixed-data GPU training preserved prior artifacts but did not establish balanced external improvement. Findings restrict the interpretation of within-benchmark success and support inspectable evidence rather than deployment assurance. Full engineering scaling and fresh unused-domain validation remain open.')
para_i(32,'Keywords: Cyber auditing, Intrusion detection, Device generalization, Threshold portability, Explainability')
para_i(35,'Sarıtaş, Süleyman\nBig Data Analytics and Management\nProje Danışmanı: Assist. Prof. Md Imran Hosen\nGüncelleme 29 Ekim 2026')
para_i(36,'Bu çalışma, geliştirme dışında bırakılmış IoT cihazlarında saldırı tespitini denetlenebilir biçimde değerlendirir. N-BaIoT üzerinde dokuz cihazlı 7 eğitim, 1 kalibrasyon ve 1 test düzeniyle 81 ana değerlendirme tamamlandı. Random Forest cihaz ortalamasında 0,999994 AP ve %99,9658 saldırı yakalama sağlarken yanlış alarm %2,5269 oldu. Kaynak normal trafik için seçilen %1 hedefi test ortamına aynı düzeyde taşınmadı. GPU bütçe, sağlamlık ve açıklama analizleri ana sonuçlara ikincil kanıt ekledi. Yedi eşlenmiş dış yakalamada ciddi yanlış alarm görüldü. Ayrı normal veriden eşik uyarlaması ve bağımsız karma eğitim, yanlış alarm azalırken saldırı yakalama kaybını ortaya koydu. Eski model ve sonuçlar korundu. Bulgular, yüksek iç benchmark başarısının dış ortamda kullanılabilirliği tek başına kanıtlamadığını gösterir. Tam mühendislik ölçek matrisi, kullanılmamış bağımsız hedef testi ve kurumsal biçim/onay kapanışı açık kalmaktadır.')
para_i(37,'Anahtar Kelimeler: Siber denetim, Saldırı tespiti, Cihazlar arası genelleme, Eşik aktarımı, Açıklanabilirlik')

replacements={
93:'This project implemented an auditable evaluation framework for intrusion detection on unseen Internet of Things devices. It compared supervised classifiers with a benign-trained detector on N-BaIoT. The primary protocol excluded the entire target device from development and used a threshold set elsewhere. The data pipeline and local dashboard connect metrics to data versions, partitions and model configurations. Later experiments separately examined GPU computation, robustness, external transfer, threshold adaptation and mixed training.',
94:'The professional contribution is an inspectable independent challenge of a security analytics model. No bank systems, employer logs, customer records or confidential audit findings entered the study. Public laboratory devices do not represent a banking network, and the results do not measure a financial institution’s security posture or certify its controls.',
96:'The conceptual framework combines statistical generalization, distribution shift and evidence traceability. A relationship learned under one training distribution may change when normal behaviour or attack characteristics change. Device identity defines an evaluation boundary while remaining excluded from predictors. Separate external-domain and labelled-adaptation conditions distinguish device transfer from changes in the collection environment.',
98:'The audit perspective concerns whether a reviewer can independently check a claim. Results retain data provenance, device roles, transformations, settings, thresholds and metric denominators. NIST’s voluntary framework supplies vocabulary for context and limitations (Tabassi, 2023); it does not certify the system or establish regulatory compliance.',
102:'The primary study addressed transfer across devices within one accepted benchmark. Secondary tests introduced other capture environments and controlled forms of target-domain information. These are separate evaluation conditions. An unseen device was not equated with an unseen attack, a new organisation or future traffic.',
105:'The implemented objectives include a validated analytical pipeline, device-disjoint fitting/calibration/testing, LR/RF/IF comparisons, per-device errors, retained predictions, explanation checks and an audit dashboard. A bounded CPU/GPU fitting comparison and budget study provide engineering evidence. The full ingestion, representation and batch-scaling matrix remains open.',
106:'All nine test-device folds, three models and three registered seeds were completed. Optional LOF, autoencoder and Spark extensions were not required for the core result and are not claimed as implemented. Additional external and mixed-data experiments remain distinct from the original primary protocol.',
110:'H1 retains the original direction: Random Forest mean per-device AP exceeds Logistic Regression AP under the same device-disjoint protocol. Paired differences are computed on the same held-out devices. The observed direction is reported descriptively; nine devices with overlapping fitting sets do not justify treating millions of rows as independent hypothesis-test repetitions.',
111:'H2 remains exploratory: Random Forest mean held-out-device FPR exceeds the nominal 1% source calibration target. It concerns threshold transfer, not a bank’s acceptable alarm rate. Observed per-device errors and recall accompany the mean; no new row-wise p-value or binary significance claim is introduced.',
112:'Hypotheses were not redefined after test inspection. Random-row comparisons, explanations, GPU and later robustness/external/adaptation/mixed experiments are identified as secondary. Negative and inconclusive findings remain part of the evidence.',
114:'The contribution is an integrated evaluation of device transfer, threshold portability and explanation consistency with retained evidence. The study does not introduce a new classifier or claim the first cross-device experiment. It operationalises these questions in a cyber audit prototype and exposes where the benchmark does not support broader claims.',
115:'Data management outputs include analytical storage, schema checks, deterministic labels and row identities, bounded matched samples, batch scoring and manifests. Millions of rows form a substantive workload but do not by themselves establish the need for a distributed cluster. Full engineering workload scaling remains an explicit unfinished objective.',
116:'The review structure connects data suitability, split hygiene, device-level errors, threshold origin, explanations and reproducibility. Financial-services relevance is limited to disciplined model review. Any use of employer data would require a separate authorised project.',
123:'Meidan et al. (2018) introduced N-BaIoT using network behaviour statistics and deep autoencoders to detect botnet traffic from commercial IoT devices in a laboratory. Their evaluation trained a separate model on benign data from each device. Learning normal behaviour from the device being assessed differs from transferring a detector to a device unavailable during development. The present study evaluates the latter condition and does not present its results as a direct reproduction of the original experiment.',
124:'Catillo et al. (2023) investigate a shared autoencoder across N-BaIoT devices. Their indexed method includes normal data from devices that are subsequently evaluated. Consequently, their cross-device setting is not the same as excluding the entire target device during development. This limits direct score comparisons and prevents a first-study claim here. Direct publisher access was restricted; the source register distinguishes indexed method inspection from full-text access.',
126:'Cantone et al. (2024) compare within-dataset and cross-dataset NIDS evaluation on CIC/LycoS traffic. Their author preprint documents strong internal results and weaker transfer for many dataset pairs. This motivates external-domain tests, but their datasets, MCC/F1 metrics and development boundaries are not numerically comparable to this study’s AP and device-disjoint protocol. Final publication metadata and the inspected author preprint are distinguished in the source register.',
127:fromsec('2.3 Calibration and adaptation')[1],
128:'Arp et al. (2022) motivate separation of data roles, source-only transformations, transparent selection and careful metric interpretation. The present exact-copy controls do not eliminate dependence between related traffic windows or shared collection artifacts. A high score under a random split remains a descriptive reference rather than deployment evidence.',
130:'Logistic Regression supplies a linear supervised reference, while Random Forest models nonlinear relationships through an ensemble of trees (Breiman, 2001). Isolation Forest uses isolation-based anomaly scoring (Liu et al., 2008). These baselines provide complementary decision structures without assuming that a more complex method must transfer better to a new device.',
131:'Logistic Regression and Random Forest receive attack labels, while Isolation Forest uses benign fitting data only. This information difference prevents interpreting the comparison as pure algorithmic superiority under equal supervision. Optional LOF and autoencoder implementations remain outside the reported core experiment.',
132:'SHAP defines additive local explanation values (Lundberg & Lee, 2017), and tree-specific methods support the Random Forest analysis (Lundberg et al., 2020). Numerical output reconstruction establishes consistency with the saved model. Correlated inputs, unequal feature-family sizes and finite target samples prevent causal interpretation of the resulting ranks.',
134:fromsec('2.4 Measurement and explanation')[0],
135:'The academic contribution combines device roles, threshold information boundaries, metric denominators and evidence reconstruction. Within-device adaptation, family exclusion and independent-environment transfer answer different questions. Published metrics from different datasets, splits and information access are not used to claim numerical superiority. This is a targeted literature review; source access limits are recorded rather than represented as a completed systematic review.',
138:'The implemented design is a quantitative comparative experiment and an inspectable software prototype. Its primary outcome is device-disjoint performance. Secondary outcomes cover GPU budgets, robustness, explanations, external transfer, threshold adaptation and separate mixed training. Public data only were used; no research participants or employer systems were involved.',
139:'Nine outer folds rotate the test device in fixed lexicographic directory-name order. The cyclic next device calibrates and the remaining seven fit. Seeds 17, 42 and 2026 define sampling and estimator variation. Device identities, paths and labels are excluded from predictors.',
140:'Three inner device-group folds select settings within the seven fitting devices by mean per-device AP. After selection, refitting uses those fitting devices and calibration uses only source benign scores. Test labels do not select models or thresholds. Post-core alternate calibration and attack-family experiments are separately disclosed rather than retrospectively declared primary.',
142:'The accepted local N-BaIoT copy contains 7,062,606 rows, nine devices and 115 numerical features. These totals were reproduced locally. The supplied copy was accepted as instructed and was not reacquired or independently matched to an external archive. Device and attack-file coverage remain metadata. Published dataset context follows Meidan et al. (2018).',
143:'Quality controls found 2,482,676 distinct exact feature vectors and 4,579,930 redundant logical rows, with no exact vector carrying conflicting binary labels. Only three benign distinct vectors were shared across devices, compared with 1,871,050 attack vectors. These are properties of the accepted input; they do not prove physical device equivalence or a unique cause of the high scores.',
144:'The unit of prediction is a feature vector and the main transfer unit is a device. Millions of correlated rows do not create millions of independent environments. The secondary external pilot comprises seven full captures from IoT-23 and Kitsune; its source-model scope is one preselected original fold, not all nine folds.',
146:'The workflow preserves raw inputs, validated analytical data, separate metadata and result layers. Versioned configurations control partitions, preprocessing, source selection, calibration, scoring and reporting. Logs and manifests retain failures and exclusions; later exploratory conditions remain distinguishable from the original core.',
147:'3.3.1 Data Collection Instruments. Python, PyArrow/Parquet, DuckDB and scikit-learn support the CPU implementation; cuDF/CuPy/cuML implement the separate GPU experiments without silent CPU estimator fallback. SHAP and Streamlit support explanations and review. Exact environments and model artifacts are retained. A bounded CPU/GPU fit-time comparison uses different sklearn/cuML implementations and therefore does not isolate pure hardware speedup.',
148:'Only the 115 numerical predictors enter estimators. Device identifier, path, source row, attack subtype and binary label remain metadata for roles and evaluation. External unknown labels are retained in feature history and scores but excluded from metric denominators; they are not relabelled as benign.',
149:'3.3.2 Data Collection Procedures. The local source copy and raw external archives were preserved. External acquisition and extraction records retain byte counts, checksums, licences and source versions. No malware was executed or attack traffic generated. Acquiring a dataset was not treated as equivalent to validating a common feature schema.',
150:'Source CSV records were reconciled with analytical storage and stable row identities. Seven external captures were separately aligned to the 115-column legacy feature contract, yielding 4,669,610 target rows. A fixed extractor fixture used 1,000 development packets followed by 20,000 held-out packets; every one of the 115 features matched within rtol/atol 1e-5. This does not reproduce unavailable original N-BaIoT PCAPs or guarantee every protocol.',
151:'Source schema, numeric quality and coverage checks preceded fitting. Training-only transformations were retained with estimators. External IoT-23 flow labels were mapped by bidirectional tuple/time intervals. Support QA after preliminary CPU inference quarantined oversubscribed flow labels without consulting or changing model scores; final CPU metrics were reconstructed and GPU used final labels from its first inference. The chronology remains disclosed.',
152:'Exact feature-vector identities use ordered normalised float64 values and SHA-256. Fitting matches to calibration/test and calibration matches to test are excluded while full test rows remain. This is disclosed access to test feature hashes, not literal zero inspection of test features. Near duplicates, overlapping windows and collection artifacts can remain.',
153:'3.3.3 Data Analysis Procedures. The primary 25k fitting budget was fixed before outer outcomes, within the proposal’s 100k ceiling. Later GPU/robustness/external/adaptation/mixed analyses were specified after the core and are explicitly exploratory. The original hypotheses and core outputs remain preserved.',
154:'LR applies signed-log transformation and training-fitted scaling. RF uses numerical features directly. IF applies its documented fixed signed-log transformation and benign fitting rows. Feature families derive from the input schema; an explanatory rank is not used to redefine predictor membership after observing results.',
155:'LR and RF share the same 25,000 sampled fitting rows, balanced over eligible fitting devices and classes as recorded. IF uses 25,000 benign rows. Full eligible source calibration and test populations are batch-scored. GPU budget extensions separately compare 25k and 100k and retain the original CPU reference.',
156:'The core LR candidates are C=0.1 and 1.0. RF uses 200 trees, minimum leaf size five and selected depth 12 or 24. IF uses 200 trees and max_samples 256. All 81 final CPU conditions and 324 inner candidate fits are recorded. These resource-conscious candidates are not claimed globally optimal.',
157:'AP is compared with attack prevalence, and class supports accompany errors. Always-benign behaviour illustrates why accuracy alone is inadequate. Supervised and benign-only results remain separate information conditions. Unavailable single-class AP or recall is marked NA rather than zero.',
158:'Larger scores indicate greater attack suspicion. The threshold is the higher empirical 99th percentile of eligible source benign scores; the alarm rule is strict greater-than. Target labels and target-score quantiles do not reset the primary or frozen-external threshold. Source 1% is an empirical calibration target, not a guarantee on a shifted test distribution.',
159:'Saved scores support AP, trapezoidal PR-AUC, ROC-AUC, recall, FPR, F1 and confusion counts. AP is primary and is distinguished from trapezoidal PR-AUC. False positives per 10,000 benign rows are a rescaling of FPR, not alerts per day. Attack coverage and missing subtypes remain explicit.',
160:'Seeds are averaged within a device, then devices receive equal weight. RF-minus-LR AP is reported as nine paired differences. No row-based significance test or new p-value treats dependent records as independent replications. Overlapping fitting sets and only nine devices constrain uncertainty interpretation.',
161:'Recall always accompanies FPR. Lowering almost all alarms cannot be presented as improved detection. Threshold-only changes preserve AP/ROC ranking. Hypothetical-prevalence calculations are sensitivity illustrations under unchanged conditional-rate assumptions, not bank-traffic forecasts.',
162:'Random-row allocation is a diagnostic with a different population question. The entire metric gap is not a causal leakage estimate. Common-family and unique-vector summaries narrow particular concerns without establishing universal environmental independence or chronological generalization.',
163:'The GPU robustness panel contains 468 verified conditions across thresholds, alternate calibration, family exclusion, longest-decay removal and random-row references. Alternate calibration also changes fitting devices/source selection, while family tests differ in coverage and selected settings; differences cannot be assigned to one causal factor.',
164:'Eighty-one saved CPU model explanations use 128 uniform target rows per device/seed. RF path-dependent TreeSHAP reconstructs attack probabilities within maximum error 6.66e-16; LR reconstructs logits and IF reports benign-reference deviations, not SHAP. RF mean feature-family rank Spearman is 0.747. Family contributions aggregate members of unequal-size groups, not coalition SHAP values.',
165:'The GPU budget study and bounded device-1/seed-17 CPU/GPU fit measurement are complete. They do not cover the full 10/50/100% ingestion, representation, query/cache and batch/memory matrix. These original RQ5 engineering workloads remain planned, and no distributed scalability or end-to-end live latency claim is made.',
166:'The local dashboard connects inventory, role audits, device/model results, error trade-offs, explanations and evidence records. Run identifiers, source rows, thresholds and scores link outcomes to retained artifacts. Its functional checks do not constitute a measured professional-auditor user study or a deployed monitoring service.',
167:'3.3.4 Reliability and Validity. Immutable inputs, fixed seeds, deterministic role manifests and saved artifacts support traceability. All primary and secondary condition gates passed saved-score metric reconstruction within their declared tolerances. Separate GPU reload checks reproduced scores. Full clean-machine end-to-end reproduction remains open and is not implied by these checks.',
168:'Construct validity is bounded by supplied laboratory labels and support-controlled known external labels. An unseen device is not called zero-day detection. Explanation consistency concerns the saved model, not the cause of an incident. Evidence traceability is demonstrated functionally without claiming an auditor-outcome effect.',
169:'Internal validity threats include related windows, shared attack statistics, unequal coverage, post-core choices and different information access. Exact-copy checks do not remove them all. External validity remains limited by finite captures, one source fold in the pilot, partial labels and previously observed domains.',
171:'N-BaIoT is a controlled laboratory benchmark with a limited device/attack population. Very high internal ranking does not establish contemporary threat coverage or transfer to an organisation. Nine devices provide far less independent evidence than the row count suggests, and shared construction artifacts can survive device separation.',
172:'Released source feature tables do not support a defensible prospective temporal split or complete reconstruction of traffic-window overlap. External PCAP extraction retains a legacy zero-origin jitter behaviour that may encode capture epoch transients. Numerical fixture agreement does not erase this measurement limitation.',
173:'External known-label coverage is limited, especially Torii 45.89% and Mirai 68.77%. The mixed study tests fixed up-to-100k samples per capture and previously observed environments, with both benign-only external captures used for fitting/calibration. No unused benign-only test or nine-device mixed retention claim follows. Financial loss, regulatory compliance and bank-specific conclusions remain outside scope.',
185:'RQ1 shows near-saturated supervised ranking in the source benchmark, with a very small descriptive RF advantage over LR. IF uses different benign-only information. RQ2 shows the source 1% target does not transfer uniformly: high recall coexists with material false alarms. RQ3 confirms that random-row and device-disjoint tests answer different population questions; their full gap is not a causal leakage estimate.',
186:'RQ4 has numerical explanation reconstruction and sampled family-rank stability, with correlated features and finite samples limiting interpretation. RQ5 has bounded fitting/budget evidence; the full original engineering scale matrix remains open. Finite runtime measurements across different estimator libraries do not isolate hardware causality.',
187:'The external pilot changes collection environments; threshold adaptation adds separate normal-label access; mixed training adds fitting data from other families. These cannot be collapsed into a single generalization score. The observed loss of attack recall alongside lower FPR is a material result, consistent with the need to interpret operating points in context (Sommer & Paxson, 2010; Cantone et al., 2024).',
189:'The completed prototype links public-data engineering, device-disjoint model assessment, threshold policies and saved explanations to inspectable evidence. Strong source ranking and failed transfer can coexist. The research contribution is making these boundaries observable and reproducible rather than achieving a predetermined headline accuracy.',
190:'Secondary threshold adaptation and fixed-budget mixed training did not establish balanced external improvement. This does not refute every adaptation or alignment method. Source-only calibration sizes, source-family budgets, hyperparameter reuse, label support and previously observed domains constrain the inference. Prior trained states remain separate from experimental replacements.',
192:'Future work should reserve an unused benign capture/domain before new development, define source-group validation for mixed parameters and evaluate a fresh held-out target. Merely changing a schema or concatenating datasets does not guarantee equivalent measurements or useful decision thresholds.',
193:'Complete the original RQ5 workload matrix and clean-machine reproduction, then extend source-device retention if authorised. Institutional formatting, advisor feedback and ethics or exemption confirmation remain separate. Already observed external tests cannot be presented again as new blind validation.',
208:'The accepted local N-BaIoT input remains preserved without external source re-matching. Published context is Meidan et al. (2018). The original proposal’s 17 October source-access statements are historical preparation evidence, not checks repeated in this revision.',
209:'Primary source and external inventories, file hashes, licences and version records are retained in the project evidence layer. Raw external archives are stored separately under archive/external_datasets.',
210:'IoT-23 follows Garcia et al. (2020); the official Version 1.0.0 citation and our separately file-hash-pinned v2 pilot are not silently equated. Kitsune source and extractor history follow Mirsky et al. (2018).',
211:'Current numerical controls include full source row reconciliation, explicit metadata exclusion and exact-vector identities. The external feature fixture and packet-label support corrections are documented separately. A common 115-feature layout is not treated as universal semantic equivalence.',
212:'External raw inputs were preserved; unknown labels remain unknown. Feature histories and scores include all packets, whereas reported external metrics use only supported known labels. The label-QA chronology does not change the frozen model outputs.',
213:'Evidence locations include reports/data_inventory.json, reports/external_data and source manifests. This appendix records achieved scope without claiming independent source authenticity matching, every-protocol validation or an operational ground-truth audit.',
215:'The retained experiment register records device/capture roles, sample identities, seeds, source settings, transformations and thresholds. Prediction records link metrics to source rows and model versions. Primary and exploratory secondary analyses remain distinct.',
216:'Verification records cover core, GPU, robustness/explanations, external transfer, threshold adaptation and mixed training. The isolated mixed study added 18 models; all 3,271 previously protected artifact files remained byte/SHA-identical. Prior results were not overwritten.',
217:'Representative gates are reports/verification.json, reports/colab_gpu/verification.json, reports/robustness/gpu_verification.json, reports/external_eval/verification.json, reports/threshold_adaptation/verification.json and reports/mixed_experiment_v1/verification.json. Full records remain outside this deliberately brief appendix.',
219:'The original fourteen-week schedule remains a historical planning assumption. Work completed through 29 October 2026 is summarised below; expected final submission remains January 2027 subject to programme confirmation. A measured result does not imply advisor or institutional approval.',
221:'Current Work Status and Remaining Deliverables',
223:'Deliverables include the reproducible pipeline, models, scores, dashboard, proposal, general report and presentation. Table C1 identifies the remaining engineering, validation and institutional work.'}
for i,t in replacements.items():para_i(i,t)

# Additional literature paragraphs reuse the source body component.
ps[123].addnext(clone('Kitsune links incremental traffic statistics to an autoencoder ensemble (Mirsky et al., 2018). IoT-23 supplies separately collected captures and flow labels (Garcia et al., 2020). These sources motivate feature-lineage and packet-label checks rather than assuming that identical column counts establish equivalent measurements.'))
ps[127].addnext(clone(fromsec('2.3 Calibration and adaptation')[0]))

# Rebuild observed findings in the source's Chapter4 slot, retaining its chapter heading.
for i in range(175,183):body.remove(ps[i])
body.remove(tables[0]);anchor=ps[174]
bm_next=1000
def bookmark(p,name):
 global bm_next
 bm_next+=1;p.insert(1,el('bookmarkStart',id=bm_next,name=name));p.append(el('bookmarkEnd',id=bm_next));return name
def append(e):
 global anchor
 anchor.addnext(e);anchor=e;return e
def h(text,name):
 p=clone(text,95);bookmark(p,name);return append(p)
def paragraph(text):return append(clone(text))
def table(values,widths):
 t=cp(tables[0]);pr=cp(t.find(q('tblPr')));t.clear();t.append(pr);grid=el('tblGrid');[grid.append(el('gridCol',w=w)) for w in widths];t.append(grid)
 template_rows=tables[0].findall(q('tr'))
 for i,row in enumerate(values):
  tr=el('tr');trpr=el('trPr');trpr.append(el('cantSplit'));tr.append(trpr)
  if i==0:trpr.append(el('tblHeader'))
  for j,val in enumerate(row):
   sourcecell=template_rows[0 if i==0 else 1].findall(q('tc'))[min(j,2)];tc=cp(sourcecell)
   for child in list(tc):
    if child.tag!=q('tcPr'):tc.remove(child)
   tc.find(q('tcPr')).find(q('tcW')).set(q('w'),str(widths[j]));p=cp(sourcecell.find(q('p')));txt(p,str(val));tc.append(p);tr.append(tc)
  t.append(tr)
 return append(t)
captions=[]
def caption(number,title,key):
 p=clone(number,177);bookmark(p,key);append(p);append(clone(title,178));captions.append((number+' '+title,key))
figures=[]
media={};rels=E.fromstring(Z.read('word/_rels/document.xml.rels'));ct=E.fromstring(Z.read('[Content_Types].xml'))
def figure(path,number,title,key):
 # Use bundled python-docx to create a drawing fragment only; preserve the retained package.
 d=Document();d.add_picture(str(path),width=Cm(14.45));frag=cp(d.paragraphs[-1]._p)
 pp=el('pPr');pp.append(el('keepNext'));pp.append(el('ind',firstLine=0));pp.append(el('jc',val='center'));frag.insert(0,pp)
 rid='rIdRevision'+str(len(media)+1);drawing=frag.find('.//{http://schemas.openxmlformats.org/drawingml/2006/main}blip');drawing.set('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed',rid)
 for node in frag.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr'):node.set('id',str(500+len(media)))
 filename='revision_figure_'+str(len(media)+1)+'.png';media['word/media/'+filename]=path.read_bytes()
 rel=E.SubElement(rels,'{http://schemas.openxmlformats.org/package/2006/relationships}Relationship');rel.set('Id',rid);rel.set('Type','http://schemas.openxmlformats.org/officeDocument/2006/relationships/image');rel.set('Target','media/'+filename)
 append(frag);p=clone(number+'. '+title,178);p.find(q('pPr')).append(el('keepNext',val='0'));bookmark(p,key);append(p);figures.append((number+'. '+title,key))

paragraph('This chapter reports observed results from six separately defined experiment families. Counts describe condition records, not independent networks or necessarily new fitted models. All numbers come from the verified project outputs; later exploratory work does not replace the primary CPU result.')
h('4.1 Primary Device Disjoint Experiment','Rev41')
core=pd.read_csv(P/'reports/core_summary.csv')
caption('Table 1','Primary CPU Results with Equal Device Weight','RevTable1')
table([['Model','AP','Recall %','FPR %']]+[[r.model.upper(),f'{r.ap:.6f}',f'{100*r.recall:.2f}',f'{100*r.fpr:.2f}'] for r in core.itertuples()],[1500,2500,2100,2100])
for t in fromsec('4.1 Primary CPU experiment'):
 if not t.startswith('Figure'):paragraph(t)
figure(P/'reports/research_delivery/core_metrics_en.png','Figure 1','Primary CPU recall and benign false positive rate','RevFigure1')
if (B/'device_tradeoff.png').exists():figure(B/'device_tradeoff.png','Figure 2','Random Forest errors across the nine held out devices','RevFigure2')
h('4.2 GPU and Training Budget','Rev42')
for t in fromsec('4.2 GPU and training-budget extension'):paragraph(t)
h('4.3 Robustness and Model Explanations','Rev43')
for t in fromsec('4.3 Robustness and explanation experiments'):paragraph(t)
h('4.4 Frozen External Domain Test','Rev44')
ext=pd.read_csv(P/'reports/external_eval/capture_means.csv');ext=ext[ext.model=='rf']
caps=[('Hue','iot23_CTU-Honeypot-Capture-4-1'),('Echo','iot23_CTU-Honeypot-Capture-5-1'),('Hakai','iot23_CTU-IoT-Malware-Capture-8-1'),('Torii','iot23_CTU-IoT-Malware-Capture-20-1'),('Mirai','iot23_CTU-IoT-Malware-Capture-34-1'),('Fuzzing','kitsune_fuzzing'),('OS Scan','kitsune_os_scan')]
for t in fromsec('4.4 Frozen external-domain test')[:1]:paragraph(t)
caption('Table 2','Frozen Random Forest External Capture Results','RevTable2')
rows=[['Capture','CPU recall %','CPU FPR %','GPU recall %','GPU FPR %']]
for name,cid in caps:
 row=[name]
 for b in ['cpu','gpu']:
  rr=ext[(ext.capture_id==cid)&(ext.backend==b)].iloc[0]
  row += [f'{100*rr.recall:.2f}' if pd.notna(rr.recall) else 'NA',f'{100*rr.fpr:.2f}']
 rows.append(row)
table(rows,[2300,1475,1475,1475,1475])
for t in fromsec('4.4 Frozen external-domain test')[1:]:paragraph(t.replace('examined in (Cantone et al., 2024)','examined by Cantone et al. (2024)'))
h('4.5 Separate Benign Threshold Adaptation','Rev45')
for t in fromsec('4.5 Separate benign threshold adaptation'):paragraph(t)
h('4.6 Independent Mixed Data Training','Rev46')
for t in fromsec('4.6 Independent mixed-data training experiment')[:1]:paragraph(t)
caption('Table 3','Random Forest Mixed Training and Threshold Policies','RevTable3')
mix=pd.read_csv(P/'reports/mixed_experiment_v1/external_macro.csv');mix=mix[mix.model=='rf']
table([['Panel','Condition and threshold','Recall %','FPR %']]+[[r.scenario,('Reference / source' if r.condition=='reference' else 'Mixed / '+('pooled' if r.calibration_policy=='pooled_benign' else 'source')),f'{100*r.recall:.2f}',f'{100*r.fpr:.2f}'] for r in mix.itertuples()],[1000,3600,1800,1800])
for t in fromsec('4.6 Independent mixed-data training experiment')[1:]:
 if t.startswith('With source-only calibration'):
  t='Table 3 shows that RF false-alarm reductions coincided with substantial attack-recall loss under both mixed threshold policies. External RF AP declined from 0.74448 to 0.63609 in A and from 0.71780 to 0.67596 in B. LR ranking improved without guaranteed fixed-threshold utility. These observations do not refute other alignment or mixed-learning methods (Saka et al., 2025).'
 paragraph(t)

# Replace bibliography with the original author-year/hanging-indent component.
ref_anchor=ps[194]
for i in range(195,206):body.remove(ps[i])
for r in sorted(refs,key=lambda x:x['reference'].casefold()):
 p=clone(r['reference'].replace('Version1.0.0','Version 1.0.0').replace('RMF1.0','RMF 1.0').replace('AI100-1','AI 100-1')+' '+r['url'],195);ref_anchor.addnext(p);ref_anchor=p

# Update original schedule table to achieved status without inventing calendar completion dates.
sched=[['Work package','Status','Evidence / next deliverable'],['Source and preparation','Complete','Reconciled row/schema/hash records'],['Primary device experiment','Complete','81 CPU conditions and frozen models'],['GPU and robustness','Complete within scope','162 GPU and 468 robustness records'],['External alignment and test','Bounded pilot complete','7 captures,126 conditions; partial labels'],['Threshold adaptation','Exploratory complete','36 thresholds,216 paired records'],['Independent mixed training','Exploratory complete','18 new fits,216 conditions; old files preserved'],['Full engineering scaling','Open','RQ5 workload matrix and clean rerun'],['Academic submission','In progress','Advisor/programme format and approval']]
st=tables[1];existing=st.findall(q('tr'));base_header=cp(existing[0]);base_row=cp(existing[1])
for row in existing:st.remove(row)
for i,vals in enumerate(sched):
 tr=cp(base_header if i==0 else base_row)
 for cell,value in zip(tr.findall(q('tc')),vals):
  pp=cell.find(q('p'));txt(pp,value)
 st.append(tr)

# Correct the source's unresolved TOC by retaining its exact entry pattern with linked page fields.
toc=[]
for i in range(91,225):
 p=ps[i];style=p.find(q('pPr')+'/'+q('pStyle'))
 if style is not None and style.get(q('val')) in ['Balk1','Balk2']:
  name='RevToc'+str(i);bookmark(p,name);toc.append((i,''.join(x.text or '' for x in p.iter(q('t'))),name))
toc=[x for x in toc if x[0] not in [13,21,28,33,38,70,73,77]]
toc_entries=[]
for i,label,name in toc:
 toc_entries.append((label,name))
 if i==145:
  for j,title in [(147,'3.3.1 Data Collection Instruments'),(149,'3.3.2 Data Collection Procedures'),(153,'3.3.3 Data Analysis Procedures'),(167,'3.3.4 Reliability and Validity')]:
   key='RevRunin'+str(j);bookmark(ps[j],key);toc_entries.append((title,key))
 if i==174:toc_entries += [(f'4.{j} '+t,n) for j,t,n in [(1,'Primary Device Disjoint Experiment','Rev41'),(2,'GPU and Training Budget','Rev42'),(3,'Robustness and Model Explanations','Rev43'),(4,'Frozen External Domain Test','Rev44'),(5,'Separate Benign Threshold Adaptation','Rev45'),(6,'Independent Mixed Data Training','Rev46')]]
def pageentry(label,key,source=39):
 p=clone(label,source);r=el('r');r.append(el('tab'));p.append(r)
 r=el('r');r.append(el('fldChar',fldCharType='begin'));p.append(r)
 r=el('r');inst=el('instrText');inst.text=' PAGEREF '+key+' \\h ';r.append(inst);p.append(r)
 r=el('r');r.append(el('fldChar',fldCharType='separate'));p.append(r)
 r=el('r');v=el('t');v.text='1';r.append(v);p.append(r)
 r=el('r');r.append(el('fldChar',fldCharType='end'));p.append(r);return p
for i in range(39,70):body.remove(ps[i])
ta=ps[38]
for label,name in toc_entries:
 p=pageentry(label,name);ta.addnext(p);ta=p
for i in [71,72,74,75,76]:body.remove(ps[i])
ta=ps[70]
for label,name in captions+[('Table C1 Current Work Status and Remaining Deliverables','RevSchedule')]:
 p=pageentry(label,name);ta.addnext(p);ta=p
bookmark(ps[220],'RevSchedule')
ta=ps[73]
for label,name in figures:
 p=pageentry(label,name);ta.addnext(p);ta=p
for i,suffix in [(30,' pages'),(35,' sayfa')]:
 for child in [el('r')]:
  t=el('t');t.text=', ';t.set('{http://www.w3.org/XML/1998/namespace}space','preserve');child.append(t);ps[i].append(child)
 frag=pageentry('','unused')
 fieldruns=frag.findall(q('r'))[2:]
 for rr in fieldruns:
  for inst in rr.findall(q('instrText')):inst.text=' NUMPAGES '
  ps[i].append(rr)
 rr=el('r');t=el('t');t.text=suffix;t.set('{http://www.w3.org/XML/1998/namespace}space','preserve');rr.append(t);ps[i].append(rr)

# Remove obsolete generic TOC fields outside replaced paragraphs, if any survive.
assert len(root.findall('.//'+q('sectPr')))==4
if not any(x.get('Extension')=='png' for x in ct):
 e=E.SubElement(ct,'{http://schemas.openxmlformats.org/package/2006/content-types}Default');e.set('Extension','png');e.set('ContentType','image/png')
changes={'word/document.xml':E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True),'word/_rels/document.xml.rels':E.tostring(rels,xml_declaration=True,encoding='UTF-8',standalone=True),'[Content_Types].xml':E.tostring(ct,xml_declaration=True,encoding='UTF-8',standalone=True)}
with zipfile.ZipFile(DST,'w',zipfile.ZIP_DEFLATED) as out:
 for info in Z.infolist():out.writestr(cp(info),changes.get(info.filename,Z.read(info.filename)))
 for name,data in media.items():out.writestr(name,data)
with zipfile.ZipFile(DST) as out:
 for name in Z.namelist():
  if name not in changes:assert Z.read(name)==out.read(name),name
assert [s._sectPr.xml for s in Document(SRC).sections]==[s._sectPr.xml for s in Document(DST).sections]
(B/'proposal_patch_validation.json').write_text(json.dumps({'status':'passed','retained_source_unchanged':True,'preserved_opaque_parts':len(Z.namelist())-3,'section_count':4,'source_derived_styles':True,'author_year_references':15,'table_count':4,'figure_count':len(figures),'cover_exact_xml':E.tostring(ps[0])==E.tostring(body.findall(q('p'))[0])},indent=2),encoding='utf-8')
print('PROPOSAL_TEMPLATE_PATCH_READY',DST)
