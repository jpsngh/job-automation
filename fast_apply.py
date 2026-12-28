from pathlib import Path
from datetime import datetime
import csv, json, statistics, hashlib, re, sys
from urllib.parse import urlsplit,parse_qs
R=Path(__file__).resolve().parent
F=R/'Base-Resumes'
D=R/'results'
def read(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(p,rows,fields):
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)
def key(s):return re.sub('[^a-z0-9]','',s.lower())
def url(s):
 u=urlsplit(s.strip());q=parse_qs(u.query)
 if not u.hostname:return ''
 if u.hostname.endswith('linkedin.com') and '/jobs/view/' in u.path:return 'linkedin:'+u.path.rstrip('/').split('/')[-1].split('-')[-1]
 if u.hostname.endswith('indeed.com') and ('jk' in q or 'vjk' in q):return 'indeed:'+str((q.get('jk') or q['vjk'])[0])
 if 'currentJobId' in q:return 'linkedin:'+q['currentJobId'][0]
 return u.hostname.removeprefix('www.')+u.path.rstrip('/')+str([(k,v) for k,v in sorted(q.items()) if not k.startswith('utm_') and k.lower() not in ('source','ref','trk')])
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def slug(x):
 if not re.fullmatch('[A-Za-z0-9_-]+',x):raise ValueError('Invalid identifier')
 return x
def history():
 a=read(D/'applications.csv');b=read(D/'application-history.csv')
 return a+b
def check(company,code,link,title):
 a=history();u=url(link)

 for r in a:
  if (u and url(r['URL'])==u) or (code and code.lower()==r['ID'].lower() and key(company)==key(r['Employer'])):return 'BLOCK '+r['Employer']+' '+r['Status']
 if title and any(key(r['Role'])==key(title) and key(r['Employer'])==key(company) for r in a):return 'REVIEW similar title'
 return 'No exact tracker hit. Check board history and cross-posts.'
def log(run,job,stage):
 p=D/slug(run);p.mkdir(parents=True,exist_ok=True);f=p/'timings.csv';fresh=not f.exists()
 with f.open('a',encoding='utf-8',newline='') as h:
  w=csv.writer(h)
  if fresh:w.writerow(['Time','Job','Stage'])
  w.writerow([datetime.now().astimezone().isoformat(),slug(job),slug(stage)])
def summary():
 b=read(D/'application-history.csv');pending={};elapsed=[]
 for r in b:
  k=(r['Employer'],r['ID']);t=datetime.fromisoformat(r['Timestamp'])
  if r['Status']=='Pending':pending[k]=t
  elif k in pending and r['Status'] in ('Confirmed','Submitted','Sent'):elapsed.append((t-pending.pop(k)).total_seconds())
 print('Paired outcomes',len(elapsed),'median seconds',round(statistics.median(elapsed),1) if elapsed else 'n/a')
 a=read(D/'applications.csv');print('Current',len(a),'unique',len({(x['Employer'],x['ID']) for x in a}))
def prepare(run,job,base,employer,code,link,title):
 if base.lower()=='bilingual' or re.search(r'\b(?:bi[- ]?lingu\w*|french|fran[cç]ais)\b',title,re.I):raise ValueError('Excluded language-specific vacancy')
 status=check(employer,code,link,title)
 if not status.startswith('No exact'):raise ValueError(status)
 import pypdf
 manifest=json.loads((F/'verified.json').read_text())
 for item,h in manifest['sources'].items():
  if digest(R/item)!=h:raise ValueError('Recheck updated source '+item)
 src=F/manifest['files'][base]['file'];data=src.read_bytes()
 if digest(src)!=manifest['files'][base]['sha256']:raise ValueError('Check changed PDF')
 pdf=pypdf.PdfReader(src);assert len(pdf.pages)==1
 text=pdf.pages[0].extract_text();assert all(x in text for x in manifest['required'])
 dest=R/'drafts'/slug(run);dest.mkdir(parents=True,exist_ok=True);p=dest/('Resume_'+slug(job)+'_'+slug(base)+'.pdf')
 with p.open('xb') as f:f.write(data)
 assert digest(p)==digest(src)
 log(run,job,'resume_ready');print(p)
if __name__=='__main__':
 args=sys.argv[1:]
 if not args:summary()
 elif args[0]=='check':print(check(*args[1:]))
 elif args[0]=='mark':log(*args[1:])
 elif args[0]=='prepare':prepare(*args[1:])
 else:raise SystemExit('Use check, mark or prepare')
