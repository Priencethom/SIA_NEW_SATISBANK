"""Read-only evidence evaluation helpers for Phase 10. Publication support != release approval."""
import collections,datetime,functools,hashlib,html,json,math,re,sys,unicodedata
from pathlib import Path
from urllib.parse import urlsplit,unquote,parse_qsl,urlencode
from bs4 import BeautifulSoup
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/services_products_phase10';ASOF=datetime.date(2026,11,29)
sys.path.insert(0,str(APP/'datasets/05_Validation_Reports/Phase_07_Validation'))
import evidence_phase07 as prior
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def raw(n):return read(OUT/'raw'/(n+'.json'))
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
def norm(v):return re.sub(r'\s+',' ',html.unescape(unicodedata.normalize('NFKC',str(v or ''))).replace('\ufeff','')).strip().casefold()
def words(v):return re.sub(r'[^\w%]+',' ',norm(v)).strip()
def day(v):
 try:return datetime.date.fromisoformat(str(v)) if re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(v or '')) else None
 except ValueError:return None
def number(v):
 if v is None or isinstance(v,bool):return None
 try:
  n=float(v);return n if math.isfinite(n) else None
 except (ValueError,TypeError):return None
TABLE={n:raw(n) for n in ['sb_stage_products','sb_sp_product_versions','sb_stage_rates','sb_stage_fees','sb_stage_service_evidence','sb_stage_bank_evidence','sb_source_evidence','sb_source_files','sb_stage_records','sb_bank_identities','sb_service_categories','sb_sp_import_objects']}
STAGE={r['stage_id']:r for r in TABLE['sb_stage_records']}
DATA={sid:json.loads(r['raw_payload']) for sid,r in STAGE.items()}
EVIDENCE={r['evidence_id']:r for r in TABLE['sb_source_evidence']};FILES={r['source_file_id']:r for r in TABLE['sb_source_files']}
BANKS={r['bank_id']:r for r in TABLE['sb_bank_identities']};TAX={r['service_id']:r for r in TABLE['sb_service_categories']}
LIVE_PRODUCTS={r['product_id']:r for r in TABLE['sb_stage_products'] if r['product_id']}
VERSIONS={r['product_id']:r for r in TABLE['sb_sp_product_versions']}
OWNED=collections.defaultdict(set)
for r in TABLE['sb_sp_import_objects']:OWNED[r['table_name']].add(str(r['object_id']))
CLAIMS=read(APP/'datasets/03_Cleaned_Data/Phase_07_Validation/Claims_Reviewed.json')
CLAIM_BY={r['Record_ID']:r for r in CLAIMS};BY_ORIGINAL=collections.defaultdict(list)
for r in CLAIMS:
 if r['Phase']=='BASE':BY_ORIGINAL[r['Original_Record_ID']].append(r)
PRODUCTS={r['Product_ID']:r for r in read(APP/'datasets/03_Cleaned_Data/Phase_07_Validation/Products_Reviewed.json')}
ADEQUACY={r['Record_ID']:r for r in read(APP/'datasets/03_Cleaned_Data/Phase_07_Validation/Evidence_Adequacy.json')}
SOURCES={r['Source_Key']:r for r in read(APP/'datasets/03_Cleaned_Data/Phase_06_Standardization/Sources.json')}
FETCH={r['URL']:r for r in read(OUT/'evidence/SOURCE_FETCH_RESULTS.json')}
def canonical_url(url):
 if not isinstance(url,str):return None
 try:
  p=urlsplit(url);return (p.scheme.lower(),p.netloc.lower(),unquote(p.path),tuple(sorted(parse_qsl(p.query,keep_blank_values=True))))
 except ValueError:return None
fetch_alias={canonical_url(url):row for url,row in FETCH.items()}
for url in [s.get('Official_URL') for s in SOURCES.values()]+[r.get('source_url') for r in EVIDENCE.values()]:
 if url not in FETCH and canonical_url(url) in fetch_alias:FETCH[url]=fetch_alias[canonical_url(url)]
OVERRIDES={r['Product_ID']:r['Current_Official_URL'] for r in read(OUT/'evidence/DISCOVERED_OFFICIAL_LINKS.json')}
OVERRIDES['PRD-0483']='https://www.bdo.com.ph/bdonetworkbank/loans/kabayan'
PUBLISHED_BY=collections.defaultdict(list)
for r in CLAIMS:
 if r['Phase7_Status']=='VERIFIED' and not r.get('Duplicate_Of') and r.get('Product_ID'):PUBLISHED_BY[r['Product_ID']].append(r)
URL_PRODUCT_COUNTS=collections.Counter()
for pid,p in PRODUCTS.items():
 if p['Phase7_Identity_Result']=='SUPPORTED_PUBLISHED_IDENTITY':
  key=p['Identity_Reason'].split(' | ')[-1]
  if key in SOURCES:URL_PRODUCT_COUNTS[OVERRIDES.get(pid,SOURCES[key]['Official_URL'])]+=1
@functools.lru_cache(None)
def fresh_text(url):
 h=FETCH.get(url,{})
 return (APP/h['Text_File']).read_text(encoding='utf-8') if h.get('Text_File') else ''
@functools.lru_cache(None)
def fresh_words(url):return words(fresh_text(url))
def owned(table,key):return str(key) in OWNED[table]
def source_for_stage(sid):
 d=DATA[sid];s=STAGE[sid];key=d.get('Source_Key')
 if key in SOURCES:return SOURCES[key]['Official_URL'],key
 eid=s.get('source_evidence_id')
 if eid in EVIDENCE and EVIDENCE[eid].get('source_url'):return EVIDENCE[eid]['source_url'],None
 return next((d[k] for k in ['official_source_url','official_product_url','Source_URL'] if d.get(k)),None),None
def product_url(pid):
 p=PRODUCTS.get(pid,{})
 key=p.get('Identity_Reason','').split(' | ')[-1]
 if key not in SOURCES:key=p.get('Source_Key')
 return OVERRIDES.get(pid,SOURCES.get(key,{}).get('Official_URL')),key
def claim_for_stage(sid,record_id):
 d=DATA[sid]
 if d.get('Record_ID') in CLAIM_BY:return CLAIM_BY[d['Record_ID']]
 cs=BY_ORIGINAL.get(record_id,[])
 return cs[0] if cs else None
@functools.lru_cache(None)
def claim_context(cid):
 try:return prior.locate(CLAIM_BY[cid])[0]
 except Exception:return ''
@functools.lru_cache(None)
def claim_fresh_support(cid):
 c=CLAIM_BY[cid];s=SOURCES.get(c.get('Source_Key'),{});url=s.get('Official_URL');h=FETCH.get(url,{})
 if not ADEQUACY.get(cid,{}).get('Adequate_Traceable_Support'):return False,'PRIOR_SUPPORT_INADEQUATE'
 if h.get('Fetch_Result')!='HTTP_200_PARSEABLE':return False,h.get('Fetch_Result','NO_CURRENT_CAPTURE')
 if h.get('Archive_SHA256')==s.get('Archive_SHA256'):return True,'IDENTICAL_OFFICIAL_ARCHIVE_AND_PRIOR_SCOPED_PROOF'
 ctx=claim_context(cid);needle=words(ctx)
 if len(needle)>=40 and needle in fresh_words(url):return True,'PRIOR_BOUNDED_CONTEXT_RECONFIRMED'
 return False,'CURRENT_PAGE_REACHABLE_BUT_EXACT_BOUNDARY_NOT_RECONFIRMED'
def source_fields(url):
 h=FETCH.get(url,{})
 return {'Official Source URL':url,'Actual Capture URL':h.get('URL'),'Current Fetch Result':h.get('Fetch_Result','NO_CURRENT_CAPTURE'),'Evidence ID':h.get('Evidence_ID'),'Archive File':h.get('Archive_File'),'Archive SHA256':h.get('Archive_SHA256'),'Access UTC':h.get('Access_UTC')}
def explicit_date_support(c,date_value):
 d=day(date_value)
 if not d or not c:return False
 ctx=norm(claim_context(c['Record_ID']))
 # A source as-of/access/publication date is explicitly not an effective date.
 variants=[d.isoformat(),d.strftime('%B ')+str(d.day)+', '+str(d.year),str(d.day)+' '+d.strftime('%B %Y'),d.strftime('%b ')+str(d.day)+', '+str(d.year)]
 for v in variants:
  for m in re.finditer(re.escape(norm(v)),ctx):
   before=ctx[max(0,m.start()-110):m.start()]
   if re.search(r'effective|takes? effect|applicable from|valid from|starting on|commencing',before):return True
 return False
def identity_support(pid):
 p=PRODUCTS.get(pid)
 if not p:return False,False,None,False
 url,key=product_url(pid);h=FETCH.get(url,{})
 original=p['Phase7_Identity_Result']=='SUPPORTED_PUBLISHED_IDENTITY'
 present=bool(original and h.get('Fetch_Result')=='HTTP_200_PARSEABLE' and words(p['Official_Product_Name']) in fresh_words(url))
 path=urlsplit(url or '').path.lower()
 dedicated=bool(present and URL_PRODUCT_COUNTS[url]<=1 and path not in ['', '/', '/loans','/loans/','/products','/products/','/index.html'] and not path.endswith('.pdf'))
 # These references are a menu/contact-only identity, not a current offering proof.
 if pid in {'PRD-0026','PRD-0266'}:dedicated=False
 return original,present,url,dedicated
def owned_page_text(pid):
 ok,present,url,dedicated=identity_support(pid)
 if not dedicated:return ''
 h=FETCH[url]
 path=APP/h['Archive_File']
 if path.suffix not in {'.html','.jsonbody'}:return fresh_text(url)
 soup=BeautifulSoup(path.read_bytes(),'html.parser');main=soup.find('main')
 if main:return main.get_text(' ',strip=True)
 name=words(PRODUCTS[pid]['Official_Product_Name'])
 for heading in soup.find_all(['h1','h2','h3']):
  if name in words(heading.get_text()):
   pieces=[heading.get_text(' ',strip=True)]
   for node in heading.next_elements:
    if getattr(node,'name',None)=='footer':break
    if getattr(node,'name',None) in {'p','li','h2','h3','h4','td','th'}:pieces.append(node.get_text(' ',strip=True))
   return ' '.join(pieces)
 return fresh_text(url)
def product_requirements(pid):
 cs=PUBLISHED_BY[pid]
 eligibility=any(c['Attribute']=='ELIGIBILITY' and claim_fresh_support(c['Record_ID'])[0] for c in cs)
 docs=any(c['Attribute']=='DOCUMENTARY_REQUIREMENTS' and claim_fresh_support(c['Record_ID'])[0] for c in cs)
 page=norm(owned_page_text(pid))
 if page:
  eligibility=eligibility or bool(re.search(r'years old|filipino citizen|who can apply|eligibility|eligible|government employee|department of education',page))
  docs=docs or bool(re.search(r'valid (?:government.?issued )?id|passport|documentary requirements|application form|payslip',page))
 # Employer accreditation requirements are not automatically employee-borrower documents.
 if pid=='PRD-0512':docs=False
 return eligibility,docs
def node_status(statuses,expired=False):
 if expired:return 'Expired'
 if 'CONFLICTING' in statuses:return 'Conflicting Information'
 if 'HISTORICAL' in statuses:return 'Historical'
 if statuses and set(statuses)=={'NOT_APPLICABLE'}:return 'Not Applicable'
 return 'Requires Additional Evidence'
ALLOWED={'Ready for Review','Requires Additional Evidence','Conflicting Information','Historical','Expired','Not Publicly Disclosed','Not Applicable','Rejected'}
def candidate(cid,kind,bid,pid,stageid,status,missing,**extra):
 if status not in ALLOWED:raise ValueError('Unapproved candidate status')
 return {'Candidate ID':cid,'Entity Type':kind,'Bank ID':bid,'Product ID':pid,'Source Stage ID':stageid,
 'Candidate Status':status,'Missing Operational Requirements':' | '.join(dict.fromkeys(missing)),
 'Evidence Status':'UNVERIFIED','Reviewer Identity':None,'Reviewer Approval':None,'Verified On':None,'Valid Until':None,
 'Current Operating Bank Proof':False,'Operational Insert Eligible':False,'Personalized Recommendation Eligible':False,
 'Geographic Applicability':'National/digital publication or unspecified scope; confirmed Pangasinan product availability not established',
 'Live Record Changed':False,**extra}
def assert_operational_gate(r):
 # The separate approval/review fields are deliberately required, even for Ready for Review.
 if r.get('Candidate Status')!='Ready for Review' or r.get('Evidence Status')!='VERIFIED':return False
 if not isinstance(r.get('Reviewer Identity'),str) or not r['Reviewer Identity'].strip() or r.get('Reviewer Approval') is not True:return False
 if r.get('Missing Operational Requirements') or r.get('Category Mapping Requires Approval') or r.get('Name Reconciliation Required'):return False
 if r.get('Parent Dependencies Approved') is not True or r.get('Source Scope Approved') is not True:return False
 if r.get('Bank ID') not in BANKS:return False
 pid=r.get('Product ID')
 if pid and (pid not in LIVE_PRODUCTS or LIVE_PRODUCTS[pid]['bank_id']!=r['Bank ID']):return False
 category=r.get('Proposed Category ID')
 if category and category not in TAX:return False
 start,end=day(r.get('Verified On')),day(r.get('Valid Until'))
 if not start or not end or start>end or not start<=ASOF<=end or r.get('Current Operating Bank Proof') is not True:return False
 if r.get('Entity Type') in {'RATE','FEE'}:
  effective=day(r.get('Verified Effective Date'));expiry=day(r.get('Expiration Date'))
  if r.get('Expiration Date') and not expiry:return False
  if not effective or effective>ASOF or (expiry and (expiry<ASOF or expiry<effective)) or r.get('Scoped Current Value Supported') is not True:return False
  if not re.fullmatch('[A-Z]{3}',str(r.get('Currency') or '')):return False
  if r.get('Financial Terms Complete For Human Review') is not True or not r.get('Conditions'):return False
  if r.get('Entity Type')=='RATE':
   if not pid or r.get('Rate Period') not in {'ANNUAL','MONTHLY'} or r.get('Rate Unit')!='PERCENTAGE_POINTS' or not r.get('Rate Type') or not r.get('Balance Tier Or Tenor'):return False
   if number(r.get('Numeric Value')) is None:return False
  elif not any(number(r.get(k)) is not None for k in ['Numeric Value','Opening Deposit','Maintaining Balance','Minimum Balance To Earn Interest']):return False
 return True
