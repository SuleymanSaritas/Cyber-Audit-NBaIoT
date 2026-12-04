import json,hashlib,zipfile
from pathlib import Path
from docx import Document
from lxml import etree as E
P=Path(__file__).resolve().parents[1]; B=P/'deliverables/2026-10-29/.build/revision';B.mkdir(parents=True,exist_ok=True)
ref=P/'docs/BAU_English_Project_Proposal-2.docx';d=Document(ref)
data={'sha256':hashlib.sha256(ref.read_bytes()).hexdigest(),'sections':[s._sectPr.xml for s in d.sections],'styles':{s.name:s.element.xml for s in d.styles},'paragraphs':[{'i':i,'style':p.style.name,'text':p.text,'pPr':p._p.pPr.xml if p._p.pPr is not None else None,'runs':[r._r.xml for r in p.runs]} for i,p in enumerate(d.paragraphs)],'tables':[t._tbl.xml for t in d.tables],'parts':[]}
with zipfile.ZipFile(ref) as z:
    for n in z.namelist():data['parts'].append({'path':n,'bytes':len(z.read(n)),'sha256':hashlib.sha256(z.read(n)).hexdigest(),'policy':'editable' if n in ['word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml'] else 'preserve'})
(B/'reference_inventory.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('REFERENCE',data['sha256'],'sections',len(d.sections),'paragraphs',len(d.paragraphs),'tables',len(d.tables))
for n in ['Normal','Heading 1','Heading 2']:
    s=d.styles[n];print(n,'font',s.font.name,'size',s.font.size.pt if s.font.size else 'inherited','line',s.paragraph_format.line_spacing,'first_indent',s.paragraph_format.first_line_indent.cm if s.paragraph_format.first_line_indent else 0)
for i in [0,1,4,5,13,91,95,146,147,153,167,177,178,195]:
    p=d.paragraphs[i];print(i,p.text[:100],E.tostring(p._p.pPr).decode()[-650:] if p._p.pPr is not None else '',[(r.text[:18],r.font.size.pt if r.font.size else None,r.bold) for r in p.runs[:3]])
