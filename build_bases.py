import json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics as m
from reportlab.pdfbase.ttfonts import TTFont
import pypdf, pypdfium2
from fast_apply import R, F, digest, slug

navy='#153150';teal='#006B68';body='#24394C'
def build(data,role,dest):
 title,summary,skills=role['title'],role['summary'],role['skills']
 dates=[j['dates'] for j in data['jobs']]
 jobs=[(j['title'],j['company'],*j['bullets']) for j in data['jobs']]
 c=Canvas(str(dest),pagesize=(612,792));c.setTitle(data['name']+' | '+title)
 def txt(x,h,s,size=10,font='R',color=body):
  assert x+m.stringWidth(s,font,size)<=579,(s,x)
  c.setFont(font,size);c.setFillColor(color);c.drawString(x,h,s)
 def sec(s):
  nonlocal y
  y-=9
  txt(36,y,s,10,'B',teal);c.setStrokeColor('#AAC9CA');c.setLineWidth(.6);c.line(45+m.stringWidth(s,'B',10),y+3,576,y+3);y-=17
 def para(s,b=False):
  nonlocal y
  if b:c.setFillColor(teal);c.circle(39,y+3,1.65,fill=1,stroke=0)
  for line in simpleSplit(s,'R',10,528 if b else 540):
   txt(48 if b else 36,y,line);y-=14.3
  y-=2
 c.setFillColor(navy);c.rect(0,704,612,88,stroke=0,fill=1);c.setFillColor(teal);c.rect(0,701,612,3,stroke=0,fill=1)
 txt(36,759,data['name'],23,'B','#FFFFFF')
 txt(36,737,title,min(12.2,537/m.stringWidth(title,'B',1)),'B','#A6E6E1')
 txt(36,717,data['contact'],9.6,'R','#FFFFFF')
 y=688;sec('PROFESSIONAL PROFILE');para(summary);sec('CORE SKILLS')
 for k,v in skills:txt(36,y,k,10,'B',navy);txt(133,y,v);y-=16
 sec('PROFESSIONAL EXPERIENCE')
 for (role,co,b1,b2),date in zip(jobs,dates):
  txt(36,y,role,11,'B',navy);txt(576-m.stringWidth(date,'B',9.4),y,date,9.4,'B',navy);y-=14
  txt(36,y,co,9.6,'R',teal);y-=17
  para(b1,True);para(b2,True);y-=5

 for label,lines in data['sections'].items():
  sec(label)
  for item in lines:para(item)
 if y<20:raise ValueError('Shorten content to fit one page')
 c.save()

def main():
 src=R/'private/profile.json'
 data=json.loads(src.read_text(encoding='utf-8-sig'))
 for f,n in [('R','segoeui'),('B','segoeuib')]:
  m.registerFont(TTFont(f,'C:/Windows/Fonts/'+n+'.ttf'))
 F.mkdir(exist_ok=True)
 required=[data['name'],data['contact']]+[j['dates'] for j in data['jobs']]
 manifest=dict(required=required,sources={'private/profile.json':digest(src)},files={})
 if (R/'private/template.pdf').exists():
  manifest['sources']['private/template.pdf']=digest(R/'private/template.pdf')
 for key,role in data['roles'].items():
  out=F/('Resume_'+slug(key)+'.pdf')
  if key.lower()=='bilingual':continue
  if (R/'private/template.pdf').exists():
   from OriginalLayout import render
   render(R/'private/template.pdf',out,role['summary'],data.get('phone',''))
  else:build(data,role,out)
  doc=pypdf.PdfReader(out)
  if len(doc.pages)!=1 or not all(v in doc.pages[0].extract_text() for v in required):raise ValueError(key)
  with pypdfium2.PdfDocument(str(out)) as rendered:
   rendered[0].render(scale=1.2).to_pil().save(out.with_suffix('.png'))
  manifest['files'][key]=dict(file=out.name,sha256=digest(out),title=role['title'])
 (F/'verified.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
 print('Review all PDF previews before use.')
if __name__=='__main__':main()

