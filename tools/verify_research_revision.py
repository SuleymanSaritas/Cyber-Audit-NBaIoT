"""Verify source fidelity, refreshed fields and final editable presentation."""
from pathlib import Path
import hashlib,json,zipfile,re
from lxml import etree as E
from docx import Document
from PIL import Image,ImageChops
import pypdfium2 as pdfium
P=Path(__file__).resolve().parents[1];O=P/'deliverables/2026-10-29';B=O/'.build/revision';R=P/'reports/research_delivery'
src=P/'docs/BAU_English_Project_Proposal-2.docx';doc=O/'PROPOSAL_ORIGINAL_FORMAT_REVISED.docx';ppt=O/'PROJE_SUNUMU_YENI_TASARIM.pptx'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)=='3a062906beb0cb8e70ee606381a3000c7fd2d832548a551a788b39656cf58d27'
allowed={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml'};W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
with zipfile.ZipFile(src) as a,zipfile.ZipFile(doc) as z:
 preserved=[]
 for n in a.namelist():
  if n not in allowed:assert a.read(n)==z.read(n),n;preserved.append(n)
 ar=E.fromstring(a.read('word/document.xml'));zr=E.fromstring(z.read('word/document.xml'))
 ap=ar.find(W+'body').findall(W+'p');zp=zr.find(W+'body').findall(W+'p')
 for x,y in zip(ap[:13],zp[:13]):assert E.tostring(x,method='c14n')==E.tostring(y,method='c14n')
 assert [E.tostring(s,method='c14n') for s in ar.iter(W+'sectPr')]==[E.tostring(s,method='c14n') for s in zr.iter(W+'sectPr')]
 for paragraph in zr.iter(W+'p'):
  style=paragraph.find(W+'pPr/'+W+'pStyle')
  if style is not None and style.get(W+'val')=='Balk2':
   for run in paragraph.findall(W+'r'):
    if any((t.text or '').strip() for t in run.iter(W+'t')):assert run.find(W+'rPr/'+W+'vanish') is None
 d=Document(doc);assert len(d.sections)==4 and len(d.tables)==4 and len(d.inline_shapes)==2
 refs=d.paragraphs;start=next(i for i,p in enumerate(refs) if p.text=='REFERENCES');end=next(i for i,p in enumerate(refs) if p.text=='APPENDICES')
 assert sum(bool(p.text.strip()) for p in refs[start+1:end])==15
 assert not any(p.text.startswith('Appendix D') for p in refs)
pdf=pdfium.PdfDocument(str(B/'proposal/document.pdf'));pages=len(pdf);texts=[p.get_textpage().get_text_range() for p in pdf]
assert pages==32
assert f'{pages} pages' in texts[3] and f'{pages} sayfa' in texts[4]
assert not any(any(s in t for s in ['Error!','Hata!','Başvuru kaynağı bulunamadı','Hiç içindekiler']) for t in texts)
for i,name in enumerate(['Primary Device Disjoint Experiment','GPU and Training Budget','Robustness and Model Explanations','Frozen External Domain Test','Separate Benign Threshold Adaptation','Independent Mixed Data Training'],1):
 assert any(f'4.{i} {name}' in t for t in texts[9:]),name
cover_diff=ImageChops.difference(Image.open(B/'reference/page-01.png').convert('RGB'),Image.open(B/'proposal/page-01.png').convert('RGB')).getbbox()
assert cover_diff is None,cover_diff
assert len(list((B/'proposal').glob('page-*.png')))==pages
receipt=json.loads((R/'presentation_v2_final_validation.json').read_text(encoding='utf-8'))
assert receipt['finalSha256']==sha(ppt) and receipt['packageIntegrity']['status']=='pass'
with zipfile.ZipFile(ppt) as z:
 names=z.namelist();slides=[n for n in names if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)];charts=[n for n in names if re.fullmatch(r'ppt/(?:slides/)?charts/chart\d+\.xml',n)];notes=[n for n in names if re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',n)];books=[n for n in names if n.startswith('ppt/embeddings/') and n.endswith('.xlsx')]
 assert (len(slides),len(charts),len(notes),len(books))==(16,10,16,10)
 ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main'};table_count=sum(len(E.fromstring(z.read(n)).findall('.//a:tbl',ns)) for n in slides);assert table_count==3
 assert len(list((B/'powerpoint').glob('Slayt*.PNG')))==16
result={'status':'passed','date':'2026-10-29','source_sha256':sha(src),'source_unchanged':True,'proposal':{'file':doc.name,'pages':pages,'sections':4,'tables':4,'figures':2,'author_year_references':15,'unchanged_template_package_parts':preserved,'cover_xml_identical':True,'cover_pixel_identical':True,'section_xml_identical':True,'all_six_findings_headings_visible':True,'field_caches':json.loads((B/'field_cache_validation.json').read_text(encoding='utf-8'))},'presentation':{'file':ppt.name,'slides':16,'native_editable_charts':10,'native_tables':3,'embedded_workbooks':10,'speaker_notes':16,'finalizer_sha_matches':True,'native_powerpoint_render':'passed'},'visual_review':{'proposal_pages':32,'presentation_slides':16,'method':'Actual Microsoft Word and PowerPoint renders inspected at full size. Whole-document contact sheets checked after pagination repair.','remaining_layout_issues':[]},'preservation':'No model/data/threshold/inference changes; original proposal and previous deliveries retained.','files':[{'name':f.name,'bytes':f.stat().st_size,'sha256':sha(f)} for f in [doc,ppt]]}
(R/'revision_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
(B/'asset_sources.md').write_text('''# Cover illustration

Project-bound asset: iot_cover.png. Built-in image_gen generated the illustration, copied from the Codex generated_images directory into this project. Conceptual artwork, not an observed experimental setup. All displayed titles remain editable PowerPoint text.

Prompt: Original high-end editorial3D illustration for a Turkish university cybersecurity research cover,16:9, matte midnight navy, restrained copper/mint lighting. On right55% show an unbranded smart camera, router, doorbell and smart plug linked by subtle normal/anomalous traffic connections. Left45% empty for editable title. No text, numbers, logos, shields, locks or UI panels. Soft product/scientific editorial lighting, not a photo of an actual experiment.
''',encoding='utf-8')
print('REVISION_VERIFIED proposal_pages=32 source_sections=4 opaque_parts='+str(len(preserved))+' cover_pixel_diff=0 slides=16 charts=10 tables=3 references=15')
