"""Public job discovery only. No account, candidate data, or application requests."""
import concurrent.futures as cf, datetime as dt, hashlib, json, re, csv, os, time
from urllib.request import urlopen
from pathlib import Path
from fast_apply import key,url,history
root=Path(__file__).resolve().parent
store=root/'results'/'discovery'
boards=json.loads((root/'boards.json').read_text(encoding='utf-8-sig'))
endpoints={'greenhouse':'https://boards-api.greenhouse.io/v1/boards/{}/jobs','lever':'https://api.lever.co/v0/postings/{}?mode=json'}
endpoints.update(ashby='https://api.ashbyhq.com/posting-api/job-board/{}?includeCompensation=true',
 smart='https://api.smartrecruiters.com/v1/companies/{}/postings?country=ca&limit=100')
areas=r'\b(toronto|oakville|brampton|mississauga|markham|scarborough|vaughan|north york|etobicoke|richmond hill|ajax|pickering|oshawa|whitby|milton|burlington|concord|newmarket|thornhill|aurora|halton|caledon|georgina|gta|stouffville|uxbridge|clarington|scugog|brock|king city|woodbridge|maple, on|downsview|york region|halton hills|georgetown|bowmanville|east gwillimbury)\b'
patterns=[
 ('Network',r'\bnetwork (?:support|infrastructure|deployment|operations technician|services technician)|infrastructure (?:support|technician|analyst)|lan administrator'),
 ('Helpdesk',r'\b(?:it operations associate|user support technician|support technician|pc support analyst|hardware support|information technology specialist)|\b(?:end.user computing|deskside|service support|technology support|workplace technology|tech support|it operations|ict technician|it service|it systems|computer technician)|\b(?:technical|customer|it|systems?|product|desktop|application|end.user) support|support (?:engineer|specialist|analyst|technician)|service desk|help ?desk|\bit (?:analyst|specialist|technician|administrator)'),
 ('NOC',r'\bnoc\b|network operations'),
 ('SOC',r'\bsoc\b|cyber.?security analyst|security operations|security analyst|it security'),
 ('Network',r'network (?:admin|technician|engineer|support|specialist|analyst)|systems? administrator'),
 ('Field',r'data cent(?:re|er) (?:operations|tech|support|hardware)|low.voltage|structured cabling|telecom(?:munications)? technician|it asset|field (?:service|tech)|cabling|fibre|fiber technician'),
 ('ICAT',r'network deployment coordinator|project specialist - security|implementation coord|project (?:admin|coord|assistant)|assistant project manager|deployment coord|icat\b'),
 ('Systems',r'building automation|alarm technician|cctv|access control|security systems technician'),
 ('Dispatch',r'dispatch|communications operator'),
 ('Operations',r'by.?law officer|rail (?:operator|maintenance)|water operator|waste collection|ramp agent|ground handler|letter carrier|bus operator|postal clerk|parking enforcement|track protection|flagperson|transit operator|public works|apprentice|railway labourer|utility worker|station attendant')]
def fetch(pair):
 # Retry slow public reads once. Never retry HTTP denials or rate limits.
 from urllib.error import URLError
 try:return fetch_once(pair)
 except (TimeoutError,URLError) as ex:
  if not isinstance(getattr(ex,'reason',ex),TimeoutError):raise
  time.sleep(1)
  return fetch_once(pair)

def fetch_once(pair):
 kind,employer=pair
 with urlopen(endpoints[kind].format(employer),timeout=8) as r:data=json.load(r)
 if kind=='smart':
  rows=data['content']
  while len(rows)<data['totalFound']:
   with urlopen(endpoints[kind].format(employer)+'&offset='+str(len(rows)),timeout=8) as r:page=json.load(r)['content']
   if not page or page[0]['id']==rows[0]['id']:raise ValueError('Incomplete pagination')
   rows.extend(page)
  return rows
 if kind=='lever' and not isinstance(data,list):raise ValueError('Unexpected response')
 return data if kind=='lever' else data['jobs']
def unpack(kind,j):
 if kind=='greenhouse':
  return j['title'],j['location']['name'],j['absolute_url'],j.get('first_published'),j.get('updated_at'),'Verify'
 if kind=='smart':
  loc=j['location']
  return j['name'],', '.join(filter(None,[loc.get('city'),loc.get('region'),'Canada' if loc.get('country','').lower()=='ca' else loc.get('country'),'Remote' if loc.get('remote') else ''])), 'https://jobs.smartrecruiters.com/'+j['company']['identifier']+'/'+str(j['id']),j['releasedDate'],j.get('ref'),j.get('typeOfEmployment',{}).get('label','Verify')
 if kind=='ashby':
  loc=' | '.join([j['location']]+[a['location'] for a in j.get('secondaryLocations',[])])
  return j['title'],loc+(' Remote' if j.get('isRemote') else ''),j['jobUrl'],j.get('publishedAt'),j.get('descriptionPlain'),j.get('employmentType','Verify')
 c=j['categories']
 return j['text'],' | '.join(c.get('allLocations') or [c.get('location','')])+' '+j.get('workplaceType',''),j['hostedUrl'],None,j.get('createdAt'),c.get('commitment','Verify')
def safe(v):
 v=str(v or '').strip()
 return "'"+v if v[:1] in ('=','+','-','@') else v
def details(board,ident):
 import html
 if board not in boards['greenhouse'] or not ident.isdigit():raise ValueError('Unrecognized board or job')
 with urlopen(endpoints['greenhouse'].format(board)+'/'+ident+'?questions=true',timeout=8) as f:j=json.load(f)
 body=html.unescape(re.sub('<[^>]+>',' ',html.unescape(j.get('content',''))))
 amounts=re.findall(r'\$\s?[\d,]+(?:\.\d+)?',body)
 questions=[str(q.get('label',''))[:110] for q in j.get('questions',[]) if q.get('required')]
 flags=[q for q in questions if re.search(r'consent|privacy|family|relative|former|previously employed|partner|conflict|restrict|signature|attest|fluent|reseller',q,re.I)]
 money=[int(float(x.replace('$','').replace(',',''))) for x in amounts if re.search(r'\d',x)]
 annual=[x for x in money if x>=10000]
 pay='Check pay below saved minimum' if annual and max(annual)<60000 else 'Verify pay'
 hours='Full-time wording found' if re.search(r'full.time.{0,50}(hours?|position|job|role)|(?:type|position).{0,10}full.time',body,re.I) else 'Verify hours'
 return [pay, ' / '.join(amounts[:6]),hours,str(len(questions)), ' | '.join(flags)]
def main():
 start=time.perf_counter()
 store.mkdir(parents=True,exist_ok=True)
 state=store/'seen.json'
 old=json.loads(state.read_text()) if state.exists() else {}
 previous=history()
 ids={(key(x['Employer']),x['ID']) for x in previous}
 urls={url(x['URL']) for x in previous if url(x['URL'])}
 rows=[];errors=[];seen=set();counts=dict(total=0,relevant=0,tracked=0,unchanged=0)
 now=dt.datetime.now().astimezone()
 pairs=[(k,n) for k in boards for n in boards[k]]
 with cf.ThreadPoolExecutor(6) as pool:
  tasks={pool.submit(fetch,p):p for p in pairs}
  for future in cf.as_completed(tasks):
   kind,n=tasks[future]
   try:jobs=future.result()
   except Exception as e:errors.append([n,str(e)[:100]]);continue
   for j in jobs:
    counts['total']+=1
    try:
     title,loc,link,date,version,hours=unpack(kind,j)
     ident=str(j['jobUrl'].rstrip('/').split('/')[-1] if kind=='ashby' else j['id'])
     if j.get('isListed') is False or not link.startswith('https://'):continue
     role=next((name for name,pattern in patterns if re.search(pattern,title,re.I)),None)
     if re.search(r'\b(?:bi[- ]?lingu\w*|french|fran[cç]ais|english/fr|fr/en|archaeology)\b',title,re.I):continue
     if re.search(r'\b(?:illinois|delaware|vermont|north carolina|colorado|texas|california|massachusetts|united states)\b',loc,re.I) and not re.search(r'\b(?:ontario|canada|ON)\b',loc,re.I):continue
     if not role or not re.search(areas+r'|\bcanada\b|\bremote\b.{0,16}\b(?:can|ontario|north america|global|worldwide)\b|^remote$',loc,re.I):continue
     counts['relevant']+=1
     if url(link) in urls or (key(n),ident) in ids:counts['tracked']+=1;continue
     if url(link) in seen:continue
     seen.add(url(link))
     stamp=hashlib.sha256(json.dumps([title,loc,version,hours,link,j.get('descriptionPlain','')],ensure_ascii=True).encode()).hexdigest() if kind=='lever' else hashlib.sha256(json.dumps([title,loc,version,hours,link]).encode()).hexdigest()
     token='v3/'+kind+'/'+n+'/'+ident
     before=old.get(token,{})
     unchanged=stamp==before.get('stamp')
     if unchanged:counts['unchanged']+=1
     
     age=(now-dt.datetime.fromisoformat(date.replace('Z','+00:00'))).total_seconds()/86400 if date else None
     area='GTA' if re.search(areas,loc,re.I) else 'Check remote eligibility'
     lane='Check' if area=='GTA' or re.search('canada',loc,re.I) and re.search('remote',loc,re.I) else 'Review'
     if (not date and kind!='lever') or (age is not None and (age>30 or age<0)) or re.search(r'\b(senior|staff|sr|director|lead|principal|spanish)\b',title,re.I) or re.search(r'\bmanager\b',title,re.I) and not re.search('assistant project manager',title,re.I) or re.search('intern|part.time',hours+' '+title,re.I):lane='Review'
     if n=='jobgether':lane='Review'
     if age is not None and (age>30 or age<0):lane='Outside window'
     elif kind=='smart' and area!='GTA' and 'remote' not in loc.lower():lane='Outside area'
     extras=before.get('extras',[]) if unchanged else []
     if not unchanged or now.timestamp()-before.get('at',0)>=86400:
      if lane=='Check' and kind=='greenhouse':
       try:extras=details(n,ident)
       except Exception as e:errors.append([n+' details',str(e)[:80]])
      if extras or lane!='Check' or kind!='greenhouse':old[token]=dict(stamp=stamp,at=now.timestamp(),extras=extras)
     if lane=='Check' and extras and extras[0].startswith('Check pay'):lane='Review'
     if unchanged and before.get('park_until',0)>now.timestamp():lane='Parked'
     if before.get('stamp')==stamp and 'park_until' in before:old[token]['park_until']=before['park_until']
     rows.append([lane,'Cached' if unchanged else 'New/changed',date or 'Verify',n,title,role,area,loc,hours,ident,link]+(extras or ['']*5))
    except (ValueError,KeyError,TypeError,AttributeError) as e:errors.append([n,str(e)[:80]])
 if errors and (store/'queue.csv').exists():
  failed={n for n,_ in errors}
  with (store/'queue.csv').open(encoding='utf-8-sig',newline='') as f:
   for row in list(csv.reader(f))[1:]:
    if row[3] in failed and url(row[10]) not in seen|urls and (key(row[3]),row[9]) not in ids:
     rows.append(['Offline','Cached']+row[2:])
     counts['unchanged']+=1
 rows.sort(key=lambda x:(['Check','Review','Parked','Offline','Outside window','Outside area'].index(x[0]),x[1]=='Cached',x[2]=='Verify',-int(x[2][:10].replace('-','')) if x[2]!='Verify' else 0))
 priority=[x for x in rows if x[0]=='Check']
 for filename,subset in [('queue',rows),('priority',priority),('delta',[x for x in rows if x[1]!='Cached'])]:
  tmp=store/(filename+'.tmp')
  with tmp.open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f);w.writerow(['Lane','Change','Published','Board','Role','Base','Location check','Location','Hours','ID','URL','Compensation check','Published amounts','Hours check','Required fields','Review questions'])
   w.writerows([safe(v) for v in x] for x in subset)
  tmp.replace(store/(filename+'.csv'))
 tmp=store/'seen.tmp';tmp.write_text(json.dumps(old));tmp.replace(state)
 report=dict(checked=now.isoformat(),boards=len(pairs),errors=errors,**counts,queued=len(rows),priority=len(priority),delta=len(rows)-counts['unchanged'],seconds=round(time.perf_counter()-start,2))
 with (store/'runs.jsonl').open('a') as f:f.write(json.dumps(report)+'\n')
 print(json.dumps(report)[:500])
 for x in priority[:10]:print(x[3],x[4][:70],x[10])
def park(board,ident):
 state=store/'seen.json'
 saved=json.loads(state.read_text())
 matches=[v for k,v in saved.items() if k.startswith('v3/') and k.endswith('/'+board+'/'+ident)]
 if len(matches)!=1:raise ValueError('Expected one current listing')
 matches[0]['park_until']=time.time()+7*86400
 tmp=state.with_suffix('.tmp');tmp.write_text(json.dumps(saved));tmp.replace(state)
if __name__=='__main__':
 import sys
 if len(sys.argv)==1:main()
 elif len(sys.argv)==4 and sys.argv[1]=='park':park(*sys.argv[2:])
 else:raise SystemExit('Usage: discover_jobs.py [park BOARD ID]')
