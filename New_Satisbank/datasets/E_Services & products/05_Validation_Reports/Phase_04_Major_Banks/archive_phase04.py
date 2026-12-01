"""Cache public official Phase 4 sources. No app/DB access or authenticated bank sessions."""
import concurrent.futures,hashlib,json,re
from pathlib import Path
from urllib.parse import urljoin,urlsplit,urldefrag
import requests,openpyxl
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[3];TAG='Phase_04_Major_Banks';SRC=ROOT/'datasets/01_Official_Sources'/TAG;RAW=ROOT/'datasets/02_Raw_Extracted_Data'/TAG
MANIFEST=SRC/'SOURCE_MANIFEST.json'
UA={'User-Agent':'SatisBank-Academic-Research/4.0 (public banking product disclosure audit)'}
def load():return json.loads(MANIFEST.read_text(encoding='utf-8')) if MANIFEST.exists() else []
def save(d):MANIFEST.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def key(u):
 p=urlsplit(u);return p.netloc.lower().removeprefix('www.')+p.path.rstrip('/')+('?'+p.query if p.query else '')
def fetch(bid,url):
 sid='S4-'+hashlib.sha256(url.encode()).hexdigest()[:12].upper()
 r={'Source_ID':sid,'Bank_ID':bid,'Requested_URL':url,'Access_Date':'2026-11-29','Access_Timezone':'Asia/Taipei'}
 try:
  q=requests.get(url,headers=UA,timeout=(12,28));b=q.content;ct=q.headers.get('Content-Type','')
  ext='.pdf' if b.startswith(b'%PDF-') else '.html' if 'html' in ct or b.lstrip().startswith(b'<') else '.bin'
  p=SRC/(sid+ext);p.write_bytes(b);r.update(HTTP_Status=q.status_code,Resolved_URL=q.url,Content_Type=ct,File=p.relative_to(ROOT).as_posix(),Bytes=len(b),SHA256=hashlib.sha256(b).hexdigest(),HTTP_Last_Modified=q.headers.get('Last-Modified'),Status='ARCHIVED' if q.status_code==200 else 'HTTP_ERROR',Links=[])
  if q.status_code==200 and ext=='.html':
   soup=BeautifulSoup(b,'html.parser');r['Title']=soup.title.get_text(' ',strip=True) if soup.title else None
   pub=soup.find('meta',attrs={'property':'article:published_time'});r['Publication_Date']=pub.get('content') if pub else None
   r['Links']=[{'text':a.get_text(' ',strip=True) or (a.find('img').get('alt','') if a.find('img') else ''),'url':urldefrag(urljoin(q.url,a['href']))[0]} for a in soup.find_all('a',href=True)]
   for n in soup(['script','style','noscript']):n.decompose()
   full=[t.strip() for t in soup.get_text('\n').splitlines() if t.strip()]
   textpath=RAW/(sid+'_full.txt');textpath.write_text('\n'.join('L'+str(i)+': '+t for i,t in enumerate(full,1)),encoding='utf-8');r['Full_Text_File']=textpath.relative_to(ROOT).as_posix()
   for n in soup(['nav','header','footer','form','select']):n.decompose()
   main=soup.find('main') or soup
   lines=[t.strip() for t in main.get_text('\n').splitlines() if t.strip()]
   tp=RAW/(sid+'_content.txt');tp.write_text('\n'.join('C'+str(i)+': '+t for i,t in enumerate(lines,1)),encoding='utf-8');r['Content_File']=tp.relative_to(ROOT).as_posix()
   tables=[]
   for i,t in enumerate(main.find_all('table'),1):
    h=t.find_previous(['h1','h2','h3','h4','h5','h6'])
    tables.append({'Table':i,'Heading':h.get_text(' ',strip=True) if h else None,'Rows':[[c.get_text(' ',strip=True) for c in row.find_all(['th','td'])] for row in t.find_all('tr')]})
   tb=RAW/(sid+'_tables.json');tb.write_text(json.dumps(tables,ensure_ascii=False,indent=2),encoding='utf-8');r['Tables_File']=tb.relative_to(ROOT).as_posix()
 except Exception as e:r.update(Status='REQUEST_FAILED',Error=str(e))
 return r
def batch(items):
 old=load();done={key(s['Requested_URL']) for s in old};pending=[]
 for bid,u in items:
  if key(u) not in done:pending.append((bid,u));done.add(key(u))
 groups={}
 for item in pending:groups.setdefault(urlsplit(item[1]).netloc,[]).append(item)
 def host(items):return [fetch(*x) for x in items]
 print('Pending',len(pending),'on',len(groups),'hosts',flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
  for part in pool.map(host,groups.values()):
   old.extend(part);save(old)
   for s in part:print(s['Bank_ID'],s['Source_ID'],s['Requested_URL'],s['Status'],s.get('HTTP_Status'),flush=True)
 return old
if __name__=='__main__':
 w=openpyxl.load_workbook(ROOT/'datasets/06_Backup/Phase_01_Audit/B_Bank master & scope_REFERENCE_BACKUP.xlsx',read_only=True,data_only=True)
 d=list(w['Bank Master'].values);master=[dict(zip(d[0],r)) for r in d[1:] if r[0]]
 seeds=[(b['Bank ID'],b['Official Website']) for b in master if b['Bank Type'] in ['Universal Bank','Commercial Bank','Thrift Bank'] and b['Bank ID']!='SB-028']
 seeds.extend([
 ('SB-009','https://www.bpi.com.ph/personal/bank/deposits/deposit-rates-savings-and-checking'),
 ('SB-009','https://www.bpi.com.ph/personal/bank/savings-accounts/regular-savings'),
 ('SB-007','https://www.bdo.com.ph/personal/accounts/savings/peso-savings/atm-savings'),
 ('SB-023','https://www.metrobank.com.ph/personal/accounts/savings'),
 ('SB-041','https://www.securitybank.com/personal/accounts/fees-charges/'),
 ('SB-041','https://www.securitybank.com/personal/accounts/savings-checking/easy-savings/'),
 ('SB-012','https://www.chinabank.ph/accounts'),('SB-012','https://www.chinabank.ph/accounts-fees-and-charges'),
 ('SB-031','https://www.rcbc.com/fees-charges'),
 ('SB-031','https://www.rcbc.com/changes-to-rcbcs-checking-and-savings-account-interest-rate'),
 ('SB-026','https://www.pnb.com.ph/storage/asset-libraries/vlvOeA1XGMLOBhZfFoKv2TKwK26xuYiqjRduTZE0.pdf'),
 ('SB-020','https://www.landbank.com/storage/uploads/files/library/deposit-account-informationpdf/deposit-account-informationpdf-2025-10-02-7c53c01a.pdf')])
 batch(seeds)
