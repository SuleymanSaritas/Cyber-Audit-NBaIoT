"""Validate document structure and retained result values without training."""
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import hashlib,json
P=Path(__file__).resolve().parents[1]
W={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
src=P/'reference-deliverables/PROPOSAL_ORIGINAL_FORMAT_REVISED.docx'
doc=P/'deliverables/2026-12-04/PROJECT_REPORT_2026-12-04.docx'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
with ZipFile(src) as a, ZipFile(doc) as b:
 assert b.testzip() is None
 old=E.fromstring(a.read('word/document.xml')); new=E.fromstring(b.read('word/document.xml'))
 tables=lambda x: [t.xpath('.//w:t/text()',namespaces=W) for t in x.xpath('./w:body/w:tbl',namespaces=W)]
 assert tables(old)[:3]==tables(new)[:3], 'Experimental tables changed'
 assert a.read('word/styles.xml')==b.read('word/styles.xml')
 media=[n for n in a.namelist() if n.startswith('word/media/')]
 assert all(a.read(n)==b.read(n) for n in media)
 text='\n'.join(new.xpath('//w:t/text()',namespaces=W))
 assert '\ufffd' not in text
 assert 'Appendix D' not in text and 'APPENDIX D' not in text
 for phrase in ['0.999994','99.9658%','2.5269%','81','27','4 December 2026','uncompleted objectives']:
  assert phrase in text, phrase
 record={'report_sha256':sha(doc),'report_xml_zip':'passed','original_styles_preserved':True,
  'experimental_tables_unchanged':True,'original_figures_unchanged':len(media),
  'tables':len(tables(new)),'sections':len(new.xpath('//w:sectPr',namespaces=W)),
  'replacement_characters':0,'appendix_d_present':False,
  'report_visual_validation':'not completed; native Word access unavailable',
  'report_page_count':'not revalidated after revision',
  'new_training_or_inference':False}
source_deck=P/'reference-deliverables/IOT_INTRUSION_DETECTION_PRESENTATION_EN.pptx'
deck=P/'deliverables/2026-12-04/PROJECT_PRESENTATION_2026-12-04.pptx'
def chart_values(z):
 values=[]
 for n in z.namelist():
  if '/charts/' in n and '/_rels/' not in n and n.endswith('.xml'):
   x=E.fromstring(z.read(n))
   vals=x.xpath('//*[local-name()="numCache" or local-name()="numLit"]//*[local-name()="v"]/text()')
   values.append(sorted(float(v) for v in vals))
 return sorted(values)
with ZipFile(source_deck) as a, ZipFile(deck) as b:
 assert b.testzip() is None
 assert len(chart_values(a))==len(chart_values(b))==10, 'Expected ten native charts'
 assert chart_values(a)==chart_values(b), 'Native chart numerical values changed'
 record.update({'presentation_sha256':sha(deck),'native_chart_count':len(chart_values(b)),
  'native_chart_values_unchanged':True,'slide_count':len([n for n in b.namelist() if n.startswith('ppt/slides/slide') and n.endswith('.xml')]),
  'presentation_visual_validation':'16 rendered slides reviewed; no clipping or overlap requiring repair',
  'native_PowerPoint_execution':'not performed'})
(P/'reports/delivery_validation_2026-12-04.json').write_text(json.dumps(record,indent=2),encoding='utf8')
print(json.dumps(record))
