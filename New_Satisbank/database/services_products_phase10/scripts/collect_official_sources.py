"""Public official-source recapture, cached per URL. No credentials or personal rows are sent."""
import concurrent.futures,datetime,hashlib,html,io,json,re,sys,time,urllib.parse,urllib.request,urllib.error
from pathlib import Path
from bs4 import BeautifulSoup,MarkupResemblesLocatorWarning
import warnings
warnings.filterwarnings('ignore',category=MarkupResemblesLocatorWarning)
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/services_products_phase10'
sys.path.insert(0,str(APP/'datasets/05_Validation_Reports/Phase_07_Validation'))
import evidence_phase07 as prior
sys.path.insert(0,str(OUT/'tools/vendor'))
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
def digest(b):return hashlib.sha256(b).hexdigest()
SOURCES=read(APP/'datasets/03_Cleaned_Data/Phase_06_Standardization/Sources.json')
bykey={s['Source_Key']:s for s in SOURCES}
public={n:read(OUT/'raw'/(n+'.json')) for n in ['sb_stage_records','sb_sp_product_versions','sb_bank_identities']}
plan={}
def add(url,bid=None,key=None,why='STAGED_RECORD'):
 if not prior.atomic_url(url):return
 host=prior.host(url)
 if not (prior.official(url,bid) or host=='bsp.gov.ph' or host.endswith('.bsp.gov.ph')):return
 row=plan.setdefault(url,{'URL':url,'Bank_IDs':set(),'Source_Keys':set(),'Purposes':set(),'Previous_Archive_SHA256s':set()})
 if bid:row['Bank_IDs'].add(bid)
 if key:row['Source_Keys'].add(key)
 row['Purposes'].add(why)
 if key and bykey[key].get('Archive_SHA256'):row['Previous_Archive_SHA256s'].add(bykey[key]['Archive_SHA256'])
for r in public['sb_stage_records']:
 data=json.loads(r['raw_payload']);bid=data.get('Bank_ID') or data.get('bank_id')
 key=data.get('Source_Key')
 if key in bykey:add(bykey[key]['Official_URL'],bid,key)
 for k in ['official_product_url','official_source_url','Source_URL','Official_Source_URL']:
  if data.get(k):add(data[k],bid,why='LEGACY_STAGED_URL')
for p in public['sb_sp_product_versions']:
 if p['source_key'] in bykey:add(bykey[p['source_key']]['Official_URL'],p['bank_id'],p['source_key'],'PUBLICATION_VERSION')
for b in read(APP/'datasets/03_Cleaned_Data/Phase_06_Standardization/Bank_Master.json'):
 add(b.get('Official_Website'),b['Bank_ID'],why='BANK_HOME_CURRENT_CHECK')
extra=[
'https://www.bdo.com.ph/bdonetworkbank/loans/kabayan',
'https://www.unionbankph.com/sites/default/files/2025-04/UB-2024-AR-04-24-2025.pdf',
"https://www.bsp.gov.ph/_api/web/lists/getbytitle('Financial%20Institution')/items?%24select=Title%2CCode&%24top=5000",
'https://www.bsp.gov.ph/SitePages/FinancialStability/DirBanksFIList.aspx',
"https://www.bsp.gov.ph/_api/web/lists/getbytitle('Institutions')/items?$select=Id,Title,InstitutionTypeID,InstitutionTypeID2,InstitutionTypeID3,Address,Website,Modified&$top=5000",
'https://www.bsp.gov.ph/Regulations/Issuances/2022/CL-2022-077.pdf',
'https://www.bsp.gov.ph/Regulations/Issuances/2012/cl063.pdf',
'https://www.bsp.gov.ph/Lists/Report%20on%20the%20Philippine%20Financial%20System/Attachments/8/StatRep_2Sem2012.pdf',
'https://www.bsp.gov.ph/Lists/Factbook%20The%20Philippine%20Banking%20System/Attachments/21/FACTBOOK_2021V1.pdf',
'https://www.bsp.gov.ph/Lists/Directories/Attachments/5/fcdu.pdf',
'https://www.bsp.gov.ph/Lists/Directories/Attachments/3/trust1.pdf',
'https://www.philtrustbank.com/sites/default/files/company-disclosure/2026_Definitive__Information_Statement.pdf',
'https://www.bankcom.com.ph/news/smcs-bankcom-officially-conferred-universal-banking-authority/',
'https://www.aub.com.ph/investorRelationsServlet?fileDir=%2Faubph%2FInvestorRelations%2FAnnualReports%2F&fileName=aub_annualreport2012.pdf']
for u in extra:
 bid='SB-027' if 'philtrustbank.com' in u else 'SB-004' if 'bankcom.com.ph' in u else 'SB-002' if 'aub.com.ph' in u else 'SB-006' if 'bdonetworkbank' in u else None
 add(u,bid,why='CLASSIFICATION_OR_REGULATORY_REVIEW')
saved_results=OUT/'evidence/SOURCE_FETCH_RESULTS.json'
if saved_results.exists():
 for saved in read(saved_results):
  url=saved['URL'];bids=saved.get('Bank_IDs') or [None]
  for bid in bids:
   if prior.official(url,bid):add(url,bid,why='PREVIOUSLY_DISCOVERED_OFFICIAL_SOURCE')
plan=[{k:sorted(v) if isinstance(v,set) else v for k,v in r.items()} for r in plan.values()]
write(OUT/'evidence/SOURCE_FETCH_PLAN.json',plan)
def htmltext(raw):
 soup=BeautifulSoup(raw,'html.parser')
 embedded=[]
 for tag in soup.find_all('script'):
  typ=tag.get('type','')
  if tag.get('id')=='__NEXT_DATA__' or 'json' in typ:
   try:
    obj=json.loads(tag.get_text());stack=[obj]
    while stack:
     item=stack.pop()
     if isinstance(item,dict):stack.extend(item.values())
     elif isinstance(item,list):stack.extend(item)
     elif isinstance(item,str):embedded.append(BeautifulSoup(item,'html.parser').get_text(' ',strip=True))
   except ValueError:pass
 for tag in soup(['script','style','noscript']):tag.decompose()
 return soup.get_text('\n',strip=True)+'\n'+'\n'.join(embedded)
def extract(raw,content_type):
 if raw.lstrip().startswith(b'%PDF'):
  try:
   import fitz
   doc=fitz.open(stream=raw,filetype='pdf')
   return '\n'.join(f'PAGE {i+1}\n'+page.get_text() for i,page in enumerate(doc))
  except Exception:
   try:
    from pypdf import PdfReader
    return '\n'.join(f'PAGE {i+1}\n'+(p.extract_text() or '') for i,p in enumerate(PdfReader(io.BytesIO(raw)).pages))
   except Exception:return ''
 if 'json' in content_type:
  try:
   obj=json.loads(raw);stack=[obj];parts=[]
   while stack:
    item=stack.pop()
    if isinstance(item,dict):stack.extend(item.values())
    elif isinstance(item,list):stack.extend(item)
    elif isinstance(item,str):parts.append(BeautifulSoup(item,'html.parser').get_text(' ',strip=True))
   return '\n'.join(parts)
  except ValueError:pass
 return htmltext(raw)
def fetch(r):
 key='HTTP10-'+digest(r['URL'].encode())[:16].upper();folder=OUT/'evidence/http';folder.mkdir(parents=True,exist_ok=True)
 meta=folder/(key+'.json')
 if meta.exists():
  saved=read(meta)
  if saved.get('Completed') and (not saved.get('Archive_File') or digest((APP/saved['Archive_File']).read_bytes())==saved.get('Archive_SHA256')):return saved
 result={**r,'Evidence_ID':key,'Access_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'Completed':True,'HTTP_Status':None,'Final_URL':None,'Source_Publication_Date':None,'Source_Effective_Date':None,'Current_Offer_Certified':False}
 try:
  request=urllib.request.Request(r['URL'],headers={'User-Agent':'SatisBankDatasetAudit/1.0','Accept':'text/html,application/pdf,application/json;q=0.9,*/*;q=0.5'})
  with urllib.request.urlopen(request,timeout=22) as response:
   raw=response.read(25*1024*1024+1)
   result.update(HTTP_Status=response.status,Final_URL=response.url,Content_Type=response.headers.get('Content-Type',''),HTTP_Last_Modified=response.headers.get('Last-Modified'),HTTP_ETag=response.headers.get('ETag'))
   if len(raw)>25*1024*1024:result['Fetch_Result']='TOO_LARGE_NOT_ARCHIVED';write(meta,result);return result
  suffix='.pdf' if raw.lstrip().startswith(b'%PDF') else '.jsonbody' if 'json' in result['Content_Type'] else '.html'
  path=folder/(key+suffix);path.write_bytes(raw)
  text=extract(raw,result['Content_Type']);textpath=folder/(key+'.txt');textpath.write_text(text,encoding='utf-8',newline='\n')
  result.update(Archive_File=path.relative_to(APP).as_posix(),Archive_SHA256=digest(raw),Text_File=textpath.relative_to(APP).as_posix(),Text_SHA256=digest(text.encode()),Bytes=len(raw),Text_Characters=len(text),Matches_Previous_Archive=digest(raw) in r['Previous_Archive_SHA256s'])
  low=text.casefold()
  block=(len(text)<6000 and any(x in low for x in ['verify you are human','just a moment','access denied','checking your browser','enable javascript and cookies to continue']))
  result['Fetch_Result']='HTTP_200_BLOCK_PAGE_NOT_EVIDENCE' if block else 'HTTP_200_PARSEABLE' if len(text.strip())>80 else 'HTTP_200_INSUFFICIENT_TEXT'
 except urllib.error.HTTPError as e:
  result.update(HTTP_Status=e.code,Fetch_Result='HTTP_'+str(e.code)+'_UNAVAILABLE',Final_URL=e.url)
 except Exception as e:result.update(Fetch_Result='NETWORK_OR_PARSE_FAILURE',Error_Type=type(e).__name__)
 write(meta,result);return result
if __name__=='__main__':
 results=[];start=time.monotonic()
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
  for i,r in enumerate(pool.map(fetch,plan),1):
   results.append(r)
   if i%25==0:print(json.dumps({'Fetched_or_Cached':i,'Total':len(plan)}),flush=True)
 write(OUT/'evidence/SOURCE_FETCH_RESULTS.json',results)
 from collections import Counter
 print(json.dumps({'Source_URLs':len(plan),'Fetch_Results':dict(Counter(r['Fetch_Result'] for r in results)),'Seconds':round(time.monotonic()-start,1)}),flush=True)
