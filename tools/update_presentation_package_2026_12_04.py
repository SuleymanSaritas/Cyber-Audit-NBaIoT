"""Apply reviewed text edits while preserving original native charts/workbooks.

Artifact Tool import/export dropped embedded chart-workbook relationships.
Preserve every original package part except the reviewed slides and notes.
"""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
import json,hashlib
P=Path(__file__).resolve().parents[1]
source=P/'reference-deliverables/IOT_INTRUSION_DETECTION_PRESENTATION_EN.pptx'
output=P.parent/'.task-tools/deck-review/candidate-preserved.pptx'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
N={'a':A,'p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
with ZipFile(source) as z: parts={n:z.read(n) for n in z.namelist()}
changes={
 'ppt/slides/slide1.xml':('29 October 2026','Updated 4 December 2026'),
 'ppt/slides/slide15.xml':('Laboratory evidence. Full RQ5 and clean-machine reproduction remain open. Approval is separate','Updated 4 December 2026. Full RQ5 and clean-environment reproduction remain open')}
for part,(before,after) in changes.items():
 root=E.fromstring(parts[part]);found=0
 for t in root.xpath('//a:t',namespaces=N):
  if t.text==before: t.text=after;found+=1
 assert found==1,(part,found)
 parts[part]=E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
notes={
 1:'The presentation was updated on 4 December 2026. Research experiments retain their recorded 28-29 October dates. This update does not represent new model training.',
 15:'The 4 December integrity review verified 81 core model SHA256 digests, 27 matched LR/RF sample pairs, saved labels, device roles, calibration thresholds and confusion arithmetic. Maximum confusion-metric difference was zero. This was not saved-score inference reconstruction or clean-environment reproduction. Evidence: reports/release_evidence_audit_2026-12-04.json.'}
for i,text in notes.items():
 part=f'ppt/notesSlides/notesSlide{i}.xml';root=E.fromstring(parts[part])
 body=root.xpath('//p:sp[p:nvSpPr/p:nvPr/p:ph[@type="body"]]/p:txBody',namespaces=N)
 assert len(body)==1
 para=E.SubElement(body[0],'{'+A+'}p');run=E.SubElement(para,'{'+A+'}r');E.SubElement(run,'{'+A+'}t').text=text
 parts[part]=E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
with ZipFile(output,'w',ZIP_DEFLATED) as z:
 for n,b in parts.items():z.writestr(n,b)
with ZipFile(source) as a,ZipFile(output) as b:
 changed=[n for n in a.namelist() if a.read(n)!=b.read(n)]
 assert sorted(changed)==sorted([*changes,'ppt/notesSlides/notesSlide1.xml','ppt/notesSlides/notesSlide15.xml'])
print(json.dumps({'changed_parts':changed,'original_chart_and_workbook_bytes_preserved':True,'output':str(output)}))
