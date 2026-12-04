"""Create the current research report from the retained BAU document package.

Preserves the source and all styles, figures, tables and section definitions.
The report date does not alter the dates of recorded experiments.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from copy import deepcopy
from lxml import etree as E
import json, hashlib

P=Path(__file__).resolve().parents[1]
source=P/'reference-deliverables/PROPOSAL_ORIGINAL_FORMAT_REVISED.docx'
dest=P/'deliverables/2026-12-04/PROJECT_REPORT_2026-12-04.docx'
dest.parent.mkdir(parents=True,exist_ok=True)
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
q=lambda t:'{'+ns['w']+'}'+t
with ZipFile(source) as z:
 parts={n:z.read(n) for n in z.namelist()}
root=E.fromstring(parts['word/document.xml']);body=root.find(q('body'))
ps=body.findall(q('p'))
edits={
5:"NON-THESIS MASTER'S PROJECT REPORT",
10:'Report completed on 4 December 2026',
11:'ISTANBUL 2026',
14:'This project report consolidates the completed research and its limitations as of 4 December 2026. Experiments recorded on 28–29 October retain their original dates. Official approval and signatures are subject to programme requirements.',
24:'This report records the public-data study and acknowledges its sources. The student declaration and any required institutional review or exemption must be confirmed separately; the report does not assert institutional approval.',
30:'Sarıtaş, Süleyman\nBig Data Analytics and Management\nProject Advisor: Assist. Prof. Md Imran Hosen\nReport dated 4 December 2026',
31:'This study implemented an auditable framework for evaluating intrusion detection on devices excluded from model development. The accepted N-BaIoT input contains 7,062,606 records and 115 numerical features. Nine device-disjoint folds allocate seven devices to fitting, one to benign threshold calibration and one to testing. Logistic Regression, Random Forest and benign-only Isolation Forest were compared using source-only model selection. The 81 primary conditions passed historical saved-score reconstruction. Random Forest obtained mean device-level average precision 0.999994, recall 99.9658% and benign false-positive rate 2.5269%, above the nominal 1% source target. Secondary GPU, robustness and explanation analyses examined budget, attack-family coverage and calibration. Seven aligned external captures exposed severe operating-point failures. Separate benign threshold adaptation and mixed-data training reduced some false alarms at substantial attack-recall cost. An integrity review on 4 December verified all 81 core model checksums, matched supervised samples and recorded confusion arithmetic; it did not repeat model inference. The results support inspectable, bounded model assessment, not deployment assurance. Full representation and batch-scaling measurements and clean-environment reproduction remain uncompleted objectives.',
35:'Sarıtaş, Süleyman\nBig Data Analytics and Management\nProje Danışmanı: Assist. Prof. Md Imran Hosen\nRapor tarihi 4 Aralık 2026',
36:'Bu çalışma, geliştirme dışında bırakılan IoT cihazlarında saldırı tespitini denetlenebilir biçimde değerlendirdi. N-BaIoT üzerinde dokuz cihazlı 7 eğitim, 1 kalibrasyon ve 1 test düzeniyle 81 ana değerlendirme tamamlandı. Random Forest cihaz ortalamasında 0,999994 AP, %99,9658 saldırı yakalama ve %2,5269 yanlış alarm oranı verdi. Kaynak normal trafikteki %1 kalibrasyon hedefi yeni cihaza aynı düzeyde taşınmadı. GPU, sağlamlık ve açıklama analizleri ana sonuçları genişletti. Yedi eşlenmiş dış yakalamada ciddi yanlış alarmlar görüldü. Ayrı normal veriyle eşik uyarlaması ve karma eğitim, yanlış alarm azalırken saldırı yakalamanın da azalabildiğini gösterdi. 4 Aralık bütünlük kontrolü 81 modelin özet değerlerini, eşlenmiş eğitim örneklerini ve kayıtlı hata hesabını doğruladı; yeni model çıkarımı yapılmadı. Deneylerin 28–29 Ekim tarihleri korundu. Bulgular, yüksek iç benchmark başarısının dış ortamda kullanılabilirliği kanıtlamadığını gösterir. Tam veri gösterimi ve batch ölçek ölçümleri ile temiz ortam tekrarı tamamlanmamış hedeflerdir.',
111:'The study designed and evaluated a reproducible framework for assessing generalization, false alarm burden and explainability of intrusion detection models on unseen IoT devices using public data.',
174:'The GPU budget study and bounded device-1/seed-17 CPU/GPU fit measurement were completed in October. They do not answer the full RQ5 question about 10/50/100% ingestion, CSV/Parquet query/cache conditions and scoring batch/memory effects. Those workloads were not completed by the report date. No distributed scalability or end-to-end live latency claim is made.',
176:'3.3.4 Reliability and Validity. Immutable inputs, fixed seeds, role manifests and saved artifacts support traceability. Historical primary and secondary checks reconstructed metrics from saved scores within declared tolerances; representative GPU reloads reproduced scores. The 4 December review separately verified 81 core model hashes, 27 matched LR/RF sample pairs, labels, device roles, thresholds and confusion arithmetic. It did not deserialize models, rerun inference or repeat the full pipeline in a clean environment.',
184:'This chapter reports six experiment families completed and recorded on 28–29 October 2026. Counts denote condition records, not independent networks or necessarily new fits. Later exploratory work does not replace the primary CPU result. The report was consolidated on 4 December; its integrity checks are documented in Appendix B and are separate from the original experiments.',
220:'RQ4 is supported by numerical explanation reconstruction and sampled family-rank stability; correlated features and finite samples limit interpretation. RQ5 is only partially addressed: fitting and budget measurements exist, but data-representation, ingestion and batch/memory scaling were not fully measured. Accordingly, the report does not conclude that Parquet, a particular batch size or distributed processing is faster. Different estimator libraries also prevent a pure hardware-causality claim.',
223:'The project delivered an evidence-linked prototype for public-data engineering, device-disjoint model assessment, threshold analysis and explanation review. The primary findings are high internal supervised ranking, imperfect source-threshold transfer and severe failures on several external captures. These findings answer the model-evaluation questions within the observed populations. They do not establish operational readiness, and the original RQ5 engineering matrix remains an unmet objective.',
227:'The remaining engineering evaluation should measure the original RQ5 workloads and repeat the pipeline in a clean environment. A new external study should reserve unused normal and attack captures before development. Advisor feedback, institutional formatting and formal approval are separate submission requirements. Previously inspected external captures cannot become a new blind test by rerunning them.',
253:'The experiment register retains device/capture roles, source samples, seeds, settings, transformations and thresholds. Primary and exploratory analyses remain distinct. Historical verification files cover all six experiment families; the isolated mixed study preserved 3,271 prior artifact files and added 18 models.',
254:'On 4 December 2026, an independent integrity pass verified 81 core model SHA256 digests, 27 matched supervised sample pairs, retained labels, benign-only IF samples, 7/1/1 roles and strict source-quantile calibration. Recorded confusion metrics and macro summaries reconciled with zero maximum arithmetic difference. This check was not a new training run or saved-Parquet-score reconstruction.',
255:'Evidence: reports/verification.json and the colab_gpu, robustness, external_eval, threshold_adaptation and mixed_experiment_v1 verification records. The dated integrity result is reports/release_evidence_audit_2026-12-04.json. The private repository contains code and summaries; large raw data, model binaries and row-level scores remain in the preserved local ProjectMaster archive.',
257:'The research experiments retain their recorded 28–29 October 2026 dates. This report and the accompanying presentation consolidate the evidence on 4 December 2026. The original fourteen-week schedule and expected January 2027 submission remain historical planning assumptions, not statements of institutional approval.',
259:'Work Status at the Report Date',
261:'The current deliverables are the project report, updated presentation, pipeline source, configurations and evidence summaries. Historical reports are retained separately. Large data and fitted artifacts remain local and are referenced by manifests. The table distinguishes delivered research from uncompleted engineering and formal submission requirements.'
}
def set_text(p,t):
 r0=next((r for r in p.findall(q('r')) if r.find(q('t')) is not None),None)
 pr=deepcopy(r0.find(q('rPr'))) if r0 is not None and r0.find(q('rPr')) is not None else None
 for c in list(p):
  if c.tag not in (q('pPr'),q('bookmarkStart'),q('bookmarkEnd')):p.remove(c)
 for i,line in enumerate(t.split('\n')):
  r=E.SubElement(p,q('r'))
  if pr is not None:r.append(deepcopy(pr))
  if i:E.SubElement(r,q('br'))
  v=E.SubElement(r,q('t'));v.set('{http://www.w3.org/XML/1998/namespace}space','preserve');v.text=line
for i,t in edits.items():set_text(ps[i],t)
# Preserve the table layout and historical results; clarify delivery status only.
table=body.findall(q('tbl'))[-1]
rows=table.findall(q('tr'))
for i,values in {7:['Full engineering scaling','Not completed','RQ5 workload matrix and clean-environment reproduction'],8:['Report and presentation','Updated 4 December','Current research report; formal approval separate']}.items():
 for cell,value in zip(rows[i].findall(q('tc')),values):set_text(cell.find(q('p')),value)
parts['word/document.xml']=E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
# Ask Word to update fields; the visual finalization refreshes their cached values.
settings=E.fromstring(parts['word/settings.xml']);update=settings.find(q('updateFields'))
if update is None:update=E.SubElement(settings,q('updateFields'))
update.set(q('val'),'true');parts['word/settings.xml']=E.tostring(settings,xml_declaration=True,encoding='UTF-8',standalone=True)
with ZipFile(dest,'w',ZIP_DEFLATED) as z:
 for name,data in parts.items():z.writestr(name,data)
record={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'date':'2026-12-04','paragraphs_updated':list(edits),'sections':len(root.findall('.//'+q('sectPr'))),'tables':len(body.findall(q('tbl'))),'experimental_result_tables_unchanged':True,'render_status':'pending'}
(P/'reports/report_revision_2026-12-04.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(record))
