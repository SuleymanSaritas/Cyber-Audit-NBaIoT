from pathlib import Path
from copy import deepcopy
import zipfile,json,re
from lxml import etree as E
P=Path(__file__).resolve().parents[1];O=P/'deliverables/2026-10-29';B=O/'.build/revision'
dst=O/'PROPOSAL_ORIGINAL_FORMAT_REVISED.docx';W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def fields(root):
 found=[]
 for p in root.iter(W+'p'):
  st=[]
  for e in p.iter():
   if e.tag==W+'fldChar':
    k=e.get(W+'fldCharType')
    if k=='begin':st.append({'code':'','nodes':[],'result':False})
    elif k=='separate' and st:st[-1]['result']=True
    elif k=='end' and st:found.append(st.pop())
   elif e.tag==W+'instrText' and st:st[-1]['code']+=e.text or ''
   elif e.tag==W+'t' and st and st[-1]['result']:st[-1]['nodes'].append(e)
 return found
def key(f):
 toks=f['code'].split();return ' '.join(toks[:2] if toks and toks[0]=='PAGEREF' else toks[:1])
with zipfile.ZipFile(B/'word_fields_refreshed.docx') as z:r=E.fromstring(z.read('word/document.xml'))
values={key(f):''.join(n.text or '' for n in f['nodes']) for f in fields(r)}
with zipfile.ZipFile(dst) as z:infos=z.infolist();data={n:z.read(n) for n in z.namelist()}
r=E.fromstring(data['word/document.xml']);changed=0
for f in fields(r):
 k=key(f)
 if k in values and f['nodes']:
  assert not any(x in values[k] for x in ['Error!','Hata!','Başvuru']),values[k]
  f['nodes'][0].text=values[k]
  for n in f['nodes'][1:]:n.text=''
  changed+=1
data['word/document.xml']=E.tostring(r,xml_declaration=True,encoding='UTF-8',standalone=True)
tmp=B/'field_cache_patched.docx'
with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
 for i in infos:z.writestr(deepcopy(i),data[i.filename])
dst.write_bytes(tmp.read_bytes())
(B/'field_cache_validation.json').write_text(json.dumps({'status':'passed','field_caches_refreshed':changed,'NUMPAGES':values.get('NUMPAGES'),'method':'Only original package document.xml field-result text patched from Word refreshed copy; all opaque parts untouched.'},indent=2),encoding='utf-8')
print('FIELD_CACHES_UPDATED',changed,'PAGES',values.get('NUMPAGES'))
