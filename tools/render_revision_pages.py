from pathlib import Path
import pypdfium2 as pdfium
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]/'deliverables/2026-10-29/.build/revision'
for pdf in P.glob('*/document.pdf'):
 d=pdfium.PdfDocument(str(pdf));thumbs=[]
 for old in pdf.parent.glob('page-*.png'):
  if int(old.stem.split('-')[-1])>len(d):
   assert P.resolve() in old.resolve().parents
   old.unlink()
 for i,page in enumerate(d):
  im=page.render(scale=1.5).to_pil();im.save(pdf.parent/f'page-{i+1:02d}.png');im.thumbnail((210,300));c=Image.new('RGB',(230,330),'#dce1e4');c.paste(im,((230-im.width)//2,5));ImageDraw.Draw(c).text((10,310),str(i+1),fill='black');thumbs.append(c)
 for start in range(0,len(thumbs),12):
  batch=thumbs[start:start+12];sheet=Image.new('RGB',(230*4,330*((len(batch)+3)//4)),'white')
  for j,t in enumerate(batch):sheet.paste(t,((j%4)*230,(j//4)*330))
  sheet.save(pdf.parent/f'contact-{start//12+1}.png')
 print(pdf.parent.name,len(d))
