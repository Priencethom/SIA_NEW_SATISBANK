"""Cache public official evidence; reuse accepted archives before new HTTP GETs."""
import concurrent.futures,datetime,hashlib,io,json,re,sys
from pathlib import Path
from urllib.parse import urlsplit
import requests
from bs4 import BeautifulSoup
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/services_products_phase10a';P10=APP/'database/services_products_phase10'
sys.path.insert(0,str(P10/'tools/vendor'))
import pypdf
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8',newline='\n')
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 prior={r['URL']:r for r in read(P10/'evidence/SOURCE_FETCH_RESULTS.json')}
 candidates=read(P10/'cleaned/candidates.json')
 urls={r['Official Source URL'] for r in candidates if r['Candidate Status']=='Ready for Review' and r.get('Official Source URL')}
 urls.update([r['Current BSP Source URL'] for r in read(P10/'cleaned/classification_review.json')])
 urls.add(read(P10/'cleaned/classification_review.json')[0]['Classification Dictionary URL'])
 urls.update([
 'https://www.bsp.gov.ph/PaymentAndSettlement/Instapay%20Participants.pdf?grab_external=true',
 'https://www.bsp.gov.ph/PaymentAndSettlement/PESONet%20Participants.pdf',
 'https://www.pdic.gov.ph/files/BSDStats/Bank%20Directory_KB%20_website.pdf',
 'https://www.pdic.gov.ph/files/BSDStats/Bank%20Directory_DB%20_website.pdf',
 'https://www.pdic.gov.ph/files/BSDStats/Bank%20Directory_RB%20_website.pdf',
 'https://www.pdic.gov.ph/files/BSDStats/Bank%20Directory_TB%20_website.pdf',
 'https://www.gmbank.com.ph/advisories-news/',
 'https://psa.gov.ph/content/psa-integrates-landbank-bank-national-id-streamlines-digital-bank-account-opening',
 'https://tonikbank.com/faq/accounts','https://tonikbank.com/faq/tonik-app',
 'https://tonikbank.com/faq/account-opening','https://tonikbank.com/savings-cards/time-deposit',
 'https://tonikbank.com/savings-cards/tonik-account','https://tonikbank.com/deposit-interest-rates/',
 'https://tonikbank.com/fees-and-charges/',
 'https://www.uno.bank/savings-account/','https://www.uno.bank/time-deposit/',
 'https://www.mayabank.ph/savings/','https://www.mayabank.ph/highinterestsavings/',
 'https://www.psbank.com.ph/rates',
 'https://www.eastwestbanker.com/help-and-support-center/deposit/interest-rates',
 'https://www.maybank.com.ph/iwov-resources/maybank-ph/img/ph/en/announcements/2026_MAYBANK_Online%20Time%20Deposit%20Account%20via%20Maybank2u%20PH_v3.pdf'])
 # Reuse additional prior sources with useful attributes rather than redownload.
 urls.update(r['URL'] for r in prior.values() if any(d in r['URL'] for d in ['tonikbank.com','mayabank.ph','uno.bank']) and r['Fetch_Result']=='HTTP_200_PARSEABLE')
 planpath=OUT/'evidence/SOURCE_PLAN.json'
 previous=read(planpath) if planpath.exists() else []
 urls.update(previous)
 write(planpath,sorted(urls))
 def collect(url):
  eid='A10-'+sha(url.encode())[:16].upper();meta=OUT/'evidence/http'/(eid+'.json')
  if meta.exists():return read(meta)
  if url in prior:
   r={**prior[url],'Reuse':'UNCHANGED_PHASE10_CAPTURE','Original Evidence ID':prior[url]['Evidence_ID'],'Evidence_ID':eid,'Original Phase10 URL':url}
   write(meta,r);return r
  access=datetime.datetime.now(datetime.timezone.utc).isoformat()
  r={'URL':url,'Evidence_ID':eid,'Access_UTC':access,'Reuse':'NEW_OFFICIAL_CAPTURE','Source_Publication_Date':None,'Source_Effective_Date':None,'Current_Offer_Certified':False}
  try:
   resp=requests.get(url,timeout=25,headers={'User-Agent':'SatisBank-Academic-Evidence-Review/10A'},stream=True)
   r.update(HTTP_Status=resp.status_code,Final_URL=resp.url,Content_Type=resp.headers.get('Content-Type',''),HTTP_Last_Modified=resp.headers.get('Last-Modified'))
   resp.raise_for_status();raw=b''.join(resp.iter_content(65536))
   if len(raw)>25000000:raise ValueError('Source exceeds review size cap')
   pdf=raw.startswith(b'%PDF');suffix='.pdf' if pdf else '.html'
   fp=OUT/'evidence/http'/(eid+suffix);fp.write_bytes(raw)
   pages=[]
   if pdf:
    reader=pypdf.PdfReader(io.BytesIO(raw))
    for i,page in enumerate(reader.pages):pages.append({'Page':i+1,'Text':page.extract_text(extraction_mode='layout')})
    text='\n\n'.join('PAGE '+str(p['Page'])+'\n'+p['Text'] for p in pages)
    write(OUT/'evidence/http'/(eid+'.pages.json'),pages)
   else:
    soup=BeautifulSoup(raw,'html.parser')
    for x in soup(['script','style','noscript']):x.decompose()
    text=soup.get_text('\n',strip=True)
   tp=OUT/'evidence/http'/(eid+'.txt');tp.write_text(text,encoding='utf-8',newline='\n')
   r.update(Archive_File=fp.relative_to(APP).as_posix(),Archive_SHA256=sha(raw),Text_File=tp.relative_to(APP).as_posix(),Text_SHA256=sha(tp.read_bytes()),Bytes=len(raw),Fetch_Result='HTTP_200_PARSEABLE' if len(text.strip())>100 else 'INSUFFICIENT_TEXT',PDF_Pages=len(pages))
  except Exception as e:r.update(Fetch_Result='HTTP_'+str(r.get('HTTP_Status'))+'_UNAVAILABLE' if r.get('HTTP_Status') not in [None,200] else 'NETWORK_OR_PARSE_FAILURE',Error_Type=type(e).__name__)
  write(meta,r);return r
 with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:results=list(pool.map(collect,sorted(urls)))
 write(OUT/'evidence/SOURCE_RESULTS.json',results)
 print(json.dumps({'Sources':len(results),'Reused':sum(r['Reuse'].startswith('UNCHANGED') for r in results),'Parseable':sum(r.get('Fetch_Result')=='HTTP_200_PARSEABLE' for r in results),'New':[(r['URL'],r.get('Fetch_Result')) for r in results if r['Reuse']=='NEW_OFFICIAL_CAPTURE']}))
if __name__=='__main__':main()
