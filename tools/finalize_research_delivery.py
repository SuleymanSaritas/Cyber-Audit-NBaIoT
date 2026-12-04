"""Verify and register the reporting delivery; never load or fit an estimator."""
import hashlib,json,re,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from docx import Document

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'deliverables/2026-10-29'; BUILD=OUT/'.build'; QA=BUILD/'qa'
REP=ROOT/'reports/research_delivery'; REP.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
refs=json.loads((BUILD/'references.json').read_text(encoding='utf-8'))
assert [r['id'] for r in refs]==list(range(1,16))
original=ROOT/'docs/BAU_English_Project_Proposal-2.docx'
assert sha(original)=='3a062906beb0cb8e70ee606381a3000c7fd2d832548a551a788b39656cf58d27'
counts=json.loads((QA/'page_counts.json').read_text(encoding='utf-8'))
doccheck={}
for name,expected in [('GENEL_RAPOR_DENEYLER_VE_SONUCLAR',11),('PROPOSAL_UPDATED_EXPERIMENTS_AND_RESULTS',16)]:
    doc=Document(OUT/(name+'.docx'))
    paragraphs=[p.text for p in doc.paragraphs]+[p.text for t in doc.tables for row in t.rows for cell in row.cells for p in cell.paragraphs]
    text='\n'.join(paragraphs)
    assert counts[name]==expected
    assert len(list((QA/name).glob('page-*.png')))==expected
    assert len(doc.inline_shapes)==(3 if name.startswith('GENEL') else 1)
    assert all('Appendix D' not in p.text for p in doc.paragraphs if p.style.name.startswith('Heading'))
    assert all(f'[{n}] ' in text for n in range(1,16))
    for tag in re.findall(r'\[([0-9,– -]+)\]',text):
        assert all(1<=int(n)<=15 for n in re.findall(r'\d+',tag)),tag
    if name.startswith('PROPOSAL'):
        assert 'reports/mixed_experiment_v1/verification.json' in text
        assert 'Student number 1803046' in text
    with zipfile.ZipFile(OUT/(name+'.docx')) as z:
        assert b'pBdr' not in z.read('word/styles.xml')
    doccheck[name]={'pages':expected,'figures':len(doc.inline_shapes),'bibliography_entries':15,'status':'passed'}

ppt=OUT/'PROJE_SUNUMU_DENEYLER_VE_SONUCLAR.pptx'
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','c':'http://schemas.openxmlformats.org/drawingml/2006/chart'}
with zipfile.ZipFile(ppt) as z:
    names=z.namelist()
    slides=[n for n in names if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)]
    charts=[n for n in names if re.fullmatch(r'ppt/(?:slides/)?charts/chart\d+\.xml',n)]
    notes=[n for n in names if re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',n)]
    workbooks=[n for n in names if n.startswith('ppt/embeddings/') and n.endswith('.xlsx')]
    tables=sum(len(ET.fromstring(z.read(n)).findall('.//a:tbl',ns)) for n in slides)
    assert (len(slides),len(charts),len(notes),len(workbooks),tables)==(14,9,14,9,4)
    for n in notes:assert len(' '.join(ET.fromstring(z.read(n)).itertext()))>100
    for n in charts:
        for v in ET.fromstring(z.read(n)).findall('.//c:val//c:numCache/c:pt/c:v',ns):assert 0<=float(v.text)<=100.000001
assert len(list((BUILD/'powerpoint').glob('*.PNG')))==14
receipt=json.loads((REP/'presentation_validation.json').read_text(encoding='utf-8'))
assert receipt['finalSha256']==sha(ppt)
assert receipt['packageIntegrity']['status']=='pass'

inputs=['reports/core_summary.csv','reports/colab_gpu/gpu_summary.csv','reports/robustness/comparison.csv','reports/external_eval/capture_means.csv','reports/threshold_adaptation/descriptive_macro.csv','reports/mixed_experiment_v1/external_macro.csv','reports/mixed_experiment_v1/capture_means.csv','reports/robustness/feature_family_contributions.csv','reports/robustness/explanation_stability.csv','reports/robustness/unique_vector_metrics.csv','reports/data_inventory.json','reports/external_data/feature_fixture_probe.json','reports/external_data/inventory.csv','reports/external_data/alignment_independent_checks.json']
gates=['reports/verification.json','reports/colab_gpu/verification.json','reports/robustness/gpu_verification.json','reports/external_eval/verification.json','reports/threshold_adaptation/verification.json','reports/mixed_experiment_v1/verification.json','reports/mixed_experiment_v1/preservation_verification.json']
for p in gates:assert json.loads((ROOT/p).read_text(encoding='utf-8'))['status']=='passed'
manifest=[{'path':p,'bytes':(ROOT/p).stat().st_size,'sha256':sha(ROOT/p)} for p in inputs+gates]
files=[{'path':p.name,'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.suffix.lower() in ('.docx','.pptx')]
result={'status':'passed','date':'2026-10-29','original_proposal_sha256':sha(original),'original_proposal_unchanged':True,'documents':doccheck,'presentation':{'slides':14,'native_editable_charts':9,'native_editable_tables':4,'speaker_notes':14,'embedded_literal_workbooks':9,'powerpoint_native_render':'passed'},'visual_review':{'method':'All Word-rendered pages and all native PowerPoint-rendered slides inspected; full-size and contact-sheet review. Final cover/English figure/evidence paths rechecked.','docx_pages':27,'pptx_slides':14,'issues_remaining':[],'canonical_docx_renderer':'LibreOffice unavailable; installed Microsoft Word read-only COM export used, then pypdfium2 PNG rendering.'},'research_claim_boundary':'Targeted literature review, not systematic. No new fit or inference. Institutional approval, full RQ5 scaling and fresh unused-domain validation remain open.','files':files,'source_manifest':manifest}
(REP/'delivery_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
(REP/'source_register.json').write_text(json.dumps(refs,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# Akademik sentez ve kaynak erişim kaydı — 29 Ekim 2026','',
'Bu hedefli araştırma, güncellenen proposal ve genel rapordaki [1]–[15] numaralandırmasını kullanır. Sistematik derleme ya da literatürde ilk çalışma iddiası değildir. Tam metin, indeksli yöntem metni ve özet/metadata erişimleri aşağıda ayrı açıklanır.','',
'## Deneylerin akademik konumu','',
'| Deney | Akademik karşılığı | İlgili kaynak ve yorum sınırı |','|---|---|---|',
'| E1 cihaz ayrımı | Group-disjoint evaluation, device transfer | [1,6]: tüm hedef cihazını dışlamak, hedef normal verisine erişen AE tasarımıyla eşdeğer değildir. |',
'| E2 GPU/bütçe | Computational experiment, implementation comparison | Farklı sklearn/cuML uygulamaları ve sınırlı tek fit süresi saf donanım hızlandırması değildir. Tam RQ5 açık. |',
'| E3 aile dışlama/açıklama | Unseen-family evaluation, XAI consistency | [3,7,12,13]: kaynak koşulları farklı; açıklama yeniden oluşumu nedensellik kanıtı değildir. |',
'| E4 dış test/eşleme | Cross-dataset generalization, measurement alignment | [2,5,14]: 115 sütun eşitliği tek başına semantik eşitlik değildir; fixture ve etiket desteği koşulları gerekir. |',
'| E5 normal etiketle eşik | Labelled calibration adaptation | [7,9]: AP sabitken recall/FPR değişir; kaymış dağılım için koşulsuz FPR garantisi yok. |',
'| E6 karma eğitim | Multi-source learning, domain generalization study | [8]: VAE/MMD uygulanmadı. Sabit bütçeli temel model negatif sonucu tüm uyarlama yöntemlerini reddetmez. |','',
'Katkı yeni sınıflandırıcı değildir. Katkı; kaynak seçimi, ayrım, kalibrasyon, skor, metrik ve açıklamayı izlenebilir kanıtta birleştirmek ve yüksek iç sıralama başarısının işletim noktası/ortam aktarım sınırlarını deneylerle göstermektir. NIST [15] kavramsal izlenebilirlik çerçevesidir; uyum sertifikası değildir.','',
'RF yüksek iç AP/recall yanında %2,5269 ortalama FPR verdi. Donmuş dış testte bazı normal trafikler neredeyse tamamen alarmlandı. Eşik uyarlaması ve karma eğitimde yanlış alarm azalması saldırı yakalama kaybıyla birlikte değerlendirildi. Sonraki keşifsel deneyler birincil deneyin yerine geçirilmedi; eski artifact korunum kanıtı ayrı tutuldu.','',
'## Kaynak kayıtları','']
for r in refs:
    lines += [f"### [{r['id']}] {r['short']}",'',r['reference'],f"Yayın bağlantısı: {r['url']}",f"İncelenen erişim: {r['access_url']}",f"Erişim kapsamı: {r['access_scope']}",f"Kontrol tarihi: {r['checked_date']}",'']
lines += ['## Araştırma ve sonuç sınırı','',
'Cantone [5] için yazar ön baskısı incelendi; final IEEE yayın metadata’sı ayrı doğrulandı, metin eşitliği varsayılmadı. Catillo [6] ve Yue [7] için indeksli yöntem/özet ve resmi metadata kullanıldı; doğrudan yayıncı erişimi 429. Saka [8] üniversite metadata ve indeksli yazar özetiyle sınırlandırıldı (PDF 406). Bu nedenle yayınlar arasında sayısal üstünlük tablosu kurulmadı.','',
'Kitsune [2] DOI ve yazar sırası ayrıca resmi NDSS ilk sayfası ve Ben-Gurion yayın kaydıyla kontrol edildi: https://www.ndss-symposium.org/wp-content/uploads/2018/02/ndss2018_03A-3_Mirsky_paper.pdf ; https://cris.bgu.ac.il/en/publications/kitsune-an-ensemble-of-autoencoders-for-online-network-intrusion-/','',
'IoT-23 [14] resmi atıf Version 1.0.0’a aittir; kullanılan yerel v2 pilot dosyaları ayrı SHA-256 manifestiyle sabittir. Kullanılan N-BaIoT yeniden indirilmedi veya dış kaynakla eşlenmedi. Önceki matristeki 2026 etiket harmonizasyonu adayı ayrıntılı kural incelemesi yapılmadığı için bu 15 kaynaklık temel kaynakçaya alınmadı.','',
'Açık işler: kullanılmamış normal hedef yakalama/domain, kaynak içi karma model seçimi tasarımı, tam RQ5 mühendislik matrisi, temiz makine tekrar üretimi ve kurumsal biçim/danışman/onay kapanışı. Bu teslim mevcut deneyleri raporlar; bu açık işleri tamamlanmış saymaz.','']
(ROOT/'docs/ACADEMIC_SYNTHESIS_2026-10-29.md').write_text('\n'.join(lines),encoding='utf-8')
updates={
    'docs/LITERATURE_MATRIX.md':'''## 29 Ekim 2026 — tamamlanan deneylerin akademik sentezi

Güncel teslimde E1 ana cihaz ayrımı, E2 GPU/bütçe, E3 aile/kalibrasyon/özellik/tekrar/açıklama, E4 eşlenmiş dış test, E5 ayrı normal trafikle eşik ve E6 bağımsız karma eğitim tamamlanmış kendi kapsamlarıyla raporlandı. Önceki araştırma bölümündeki dış değerlendirme henüz yapılmadı anlamına gelebilen durum ifadeleri bu tarihte güncel değildir. Dış değerlendirme tamamlandı; bunun anlamı başarılı evrensel aktarım değildir. Görülen dış yakalamalar yeni kör test diye yeniden kullanılamaz.

Güncel numaralı 15 kaynak ve erişim kapsamı: ACADEMIC_SYNTHESIS_2026-10-29.md ve reports/research_delivery/source_register.json. Proposal, genel rapor ve sunum notlarında aynı numaralar kullanılır. Saka/Selis/Marshall 2025 AlignAD-VAE (10.1109/Trustcom66490.2025.00100), veri birleştirme ve MMD/VAE hizalama bağlamını güçlendirir; bizim temel karma fit deneyi bu yöntemi uygulamaz. Üniversite metadata ve indeksli yazar özetiyle sınırlı erişim nedeniyle yayınlar arası skor üstünlüğü kurulmaz. Cantone yazar ön baskısı/final yayın farkı, Catillo/Yue doğrudan yayıncı 429, Saka PDF 406 ve IoT-23 v1 atıf/yerel v2 manifest ayrımı kaynak kaydında korunur.

Akademik sonuç: AP ile seçili eşikteki recall/FPR ayrıdır. Cihaz transferi, aile transferi, bağımsız ortam ve etiketli uyarlama aynı test değildir. Katkı yeni algoritmadan ziyade ölçüm, roller, kaynak seçimi, skor/açıklama yeniden oluşturma ve negatif aktarım bulgularının izlenebilirliğidir. Yeni ilk-çalışma veya sistematik derleme iddiası yok. Tam RQ5 ve yeni kullanılmamış normal hedef, kurumsal biçim/onay ve geniş tarihsel atıf kontrolü açık kalır.
''',
    'docs/DECISION_LOG.md':'''## 29 October 2026 — evidence-linked reporting and academic claim boundary

At the user's request, consolidate all completed experiment families into a separate revised proposal, a Turkish general report and a visual project presentation. Preserve the original proposal and every trained state; this is reporting only, with no new fit or inference. Keep E1 primary CPU results distinct from post-core GPU/robustness, frozen external evaluation, labelled threshold adaptation and isolated mixed-data training. Do not aggregate condition records as independent replications or fitted models.

Use one numbered 15-source bibliography across outputs. A targeted primary-source search strengthens device/group-disjoint evaluation, cross-dataset transfer, calibration adaptation, multi-source learning, metric interpretation, XAI consistency and audit evidence lineage. Explicitly separate full-text inspection, indexed methods and abstract/metadata access. Do not claim a systematic review, first method, cross-paper numerical superiority, causal explanation, prospective zero-day performance or financial-institution effectiveness. NIST RMF is conceptual vocabulary, not certification. Author preprint/final metadata and IoT-23 citation/local-version distinctions remain disclosed.

Represent the observed RF–LR AP difference descriptively, without row-wise p-values. Preserve negative external and adaptation/mixed operating-point findings: fewer false alarms accompanied lower attack recall. Source-selected versus alternate calibration/fit composition, different normal calibration sizes, finite external label support and previously observed targets constrain causal and blind-test claims. Full RQ5 workload, a clean reproduction and fresh unused-domain evidence remain open.

Delivery: deliverables/2026-10-29 contains two DOCX documents (11 and16 pages) and a14-slide PPTX. All27 Word-rendered pages and14 native PowerPoint-rendered slides were visually reviewed. PPTX has9 editable native charts,4 native tables,14 speaker notes and9 literal embedded data workbooks. Original proposal SHA256 remains3a062906beb0cb8e70ee606381a3000c7fd2d832548a551a788b39656cf58d27. Structural/reference/hash checks and presentation package/layout/chart-data/import checks passed; records are in reports/research_delivery. Institutional formatting/advisor/ethics or exemption confirmation is not asserted by this reporting completion.
'''
}
for filename,entry in updates.items():
    target=ROOT/filename;previous=target.read_text(encoding='utf-8')
    if entry.splitlines()[0] not in previous:target.write_text(previous.rstrip()+'\n\n'+entry.strip()+'\n',encoding='utf-8')
print('DELIVERY_VALIDATION_PASSED documents=2 pages=27 slides=14 charts=9 tables=4 references=15 original_preserved=true')
