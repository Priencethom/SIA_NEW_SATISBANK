"""Archive public research sources only; no application imports or DB access."""
import concurrent.futures,datetime,hashlib,json,re,sys
from pathlib import Path
from urllib.parse import urljoin,urlsplit,urldefrag
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[3];SRC=ROOT/'datasets/01_Official_Sources/Phase_03_Rural_Cooperative';RAW=ROOT/'datasets/02_Raw_Extracted_Data/Phase_03_Rural_Cooperative'
seed=[
('SB-039','https://www.rbmangaldaninc.com/Products'),('SB-024','https://www.pangasinanbank.com/products-and-services/'),
('SB-015','https://csfirstbank.com/'),('SB-038','https://rbcentralpangasinan.com/'),('SB-018','https://www.gmbank.com.ph/'),
('SB-017','https://www.ficobank.com/'),('SB-028','https://www.producersbank.com.ph/'),('SB-008','https://www.bhfruralbank.com/'),
('SB-034','https://rba.com.ph/'),('SB-019','https://ichooseiccb.com/'),('SB-040','https://ruralbankofrosariolu.com/'),
('SB-005','https://bayanihanbank.com/'),
('DIRECTORY','https://rbap.org/members/locate-rural-bank/luzon/region-1/pangasinan/'),
('DIRECTORY','https://rbap.org/members/locate-rural-bank/luzon/region-1/la-union/'),
('DIRECTORY','https://www.pdic.gov.ph/files/BSDStats/RB%20Bank%20Directory_website.pdf')]
UA={'User-Agent':'SatisBank-Academic-Research/3.0 (public product-disclosure audit)'}
def fetch(bid,url):
 sid='SRC-'+hashlib.sha256(url.encode()).hexdigest()[:12].upper();r=dict(Source_ID=sid,Bank_ID=bid,Requested_URL=url,Access_Date='2026-11-29',Access_Timezone='Asia/Taipei')
 try:
  response=requests.get(url,headers=UA,timeout=(12,28),allow_redirects=True)
  ct=response.headers.get('Content-Type','');data=response.content
  ext='.pdf' if data.startswith(b'%PDF-') else '.html' if 'html' in ct or data.lstrip().startswith(b'<') else '.bin'
  p=SRC/(sid+ext);p.write_bytes(data)
  r.update(HTTP_Status=response.status_code,Resolved_URL=response.url,Content_Type=ct,File=p.relative_to(ROOT).as_posix(),SHA256=hashlib.sha256(data).hexdigest(),Bytes=len(data),HTTP_Last_Modified=response.headers.get('Last-Modified'),Status='ARCHIVED' if response.status_code==200 else 'HTTP_ERROR',Links=[])
  if response.status_code==200 and ext=='.html':
   soup=BeautifulSoup(data,'html.parser');r['Title']=soup.title.get_text(' ',strip=True) if soup.title else ''
   for n in soup(['script','style','noscript']):n.decompose()
   lines=[x.strip() for x in soup.get_text('\n').splitlines() if x.strip()]
   (RAW/(sid+'.txt')).write_text('\n'.join(f'L{i+1}: {x}' for i,x in enumerate(lines)),encoding='utf-8')
   r['Text_File']=(RAW/(sid+'.txt')).relative_to(ROOT).as_posix()
   r['Links']=[{'text':a.get_text(' ',strip=True),'url':urldefrag(urljoin(response.url,a.get('href','')))[0]} for a in soup.find_all('a',href=True)]
   tables=[[[c.get_text(' ',strip=True) for c in row.find_all(['th','td'])] for row in t.find_all('tr')] for t in soup.find_all('table')]
   (RAW/(sid+'_tables.json')).write_text(json.dumps(tables,ensure_ascii=False,indent=2),encoding='utf-8')
 except Exception as e:r.update(Status='REQUEST_FAILED',Error=str(e))
 return r
def main():
 out=SRC/'SOURCE_MANIFEST.json';old=json.loads(out.read_text(encoding='utf-8')) if out.exists() else []
 done={r['Requested_URL'] for r in old}
 pending=[x for x in seed if x[1] not in done]
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
  for r in pool.map(lambda x:fetch(*x),pending):
   old.append(r);print(r['Bank_ID'],r['Requested_URL'],r['Status'],r.get('HTTP_Status'),r.get('Bytes'),flush=True)
   out.write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding='utf-8')
 print('TOTAL',len(old),flush=True)
if __name__=='__main__':main()
