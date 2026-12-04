import json
from pathlib import Path
import pypdfium2 as pdfium
from PIL import Image,ImageOps,ImageDraw
ROOT=Path(__file__).resolve().parents[1];qa=ROOT/'deliverables/2026-10-29/.build/qa';counts={}
for pdf in qa.glob('*/*.pdf'):
    doc=pdfium.PdfDocument(str(pdf));counts[pdf.stem]=len(doc);thumbs=[]
    for i in range(len(doc)):
        page=doc[i];im=page.render(scale=1.5).to_pil();im.save(pdf.parent/f'page-{i+1:02d}.png')
        thumb=im.copy();thumb.thumbnail((260,375));canvas=Image.new('RGB',(280,410),'#d9dfe3');canvas.paste(thumb,((280-thumb.width)//2,8));ImageDraw.Draw(canvas).text((12,390),str(i+1),fill='black');thumbs.append(canvas)
    for start in range(0,len(thumbs),12):
        batch=thumbs[start:start+12];sheet=Image.new('RGB',(280*4,410*((len(batch)+3)//4)),'white')
        for j,t in enumerate(batch):sheet.paste(t,((j%4)*280,(j//4)*410))
        sheet.save(pdf.parent/f'contact-{start//12+1}.png')
(qa/'page_counts.json').write_text(json.dumps(counts,indent=2));print(counts)
