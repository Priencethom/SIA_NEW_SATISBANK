"""Conservative local-evidence checks; file existence/populated cells do not verify a claim."""
import hashlib,html,json,re,unicodedata
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[3]
P6=ROOT/'datasets/03_Cleaned_Data/Phase_06_Standardization'
def rd(p):return json.loads(p.read_text(encoding='utf-8'))
SOURCES={r['Source_Key']:r for r in rd(P6/'Sources.json')}
PRODUCTS={r['Product_ID']:r for r in rd(P6/'Products.json')}
RAW={r['Raw_Ref']:json.loads(r['Raw_Values_JSON']) for r in rd(P6/'Raw_Records.json')}
BANKS={r['Bank_ID']:r for r in rd(P6/'Bank_Master.json')}
PRODUCT_SOURCES={pid:{p['Source_Key']} for pid,p in PRODUCTS.items()}
for r in rd(P6/'Claims_All.json'):
 if r['Product_ID'] in PRODUCT_SOURCES:PRODUCT_SOURCES[r['Product_ID']].add(r['Source_Key'])
def norm(v):
 return re.sub(r'\s+',' ',html.unescape(unicodedata.normalize('NFKC',str(v or ''))).replace('\ufeff','')).strip().casefold()
def compact(v):return re.sub(r'[^a-z0-9]','',norm(v))
def host(u):
 try:return (urlsplit(str(u)).hostname or '').lower().removeprefix('www.')
 except ValueError:return ''
def atomic_url(u):
 try:
  p=urlsplit(str(u));return p.scheme in ['https','http'] and bool(p.hostname and '.' in p.hostname) and not any(x.isspace() for x in str(u)) and not any(x in str(u) for x in ['<','>','|'])
 except ValueError:return False
OFFICIAL={'bsp.gov.ph','pdic.gov.ph','mayabank.ph','maya.ph','support.mayabank.ph','online.aub.ph','rcbccredit.com','pnb.com.ph',
 'bdo.com.ph','bpi.com.ph','bankcom.com.ph','chinabank.ph','cbs.com.ph','chinabanksavings.com.ph','ofbank.com.ph','tonikbank.com',
 'uniondigitalbank.io','uno.bank','gotyme.com.ph','producersbank.com.ph','ficobank.com','ichooseiccb.com','csfirstbank.com',
 'gmbank.com.ph','rba.com.ph','rbmangaldaninc.com','pangasinanbank.com','rbcentralpangasinan.com','ruralbankofrosariolu.com'}
for b in BANKS.values():
 h=host(b.get('Official_Website'))
 if h:OFFICIAL.add(h)
BANK_DOMAINS={bid:{host(b.get('Official_Website'))} for bid,b in BANKS.items()}
for bid,extra in {'SB-002':['aub.com.ph','online.aub.ph'],'SB-011':['cbs.com.ph','chinabanksavings.com.ph'],
 'SB-031':['rcbc.com','rcbccredit.com'],'SB-034':['rba.com.ph'],'SB-045':['maya.ph','mayabank.ph'],
 'SB-049':['uno.bank']}.items():BANK_DOMAINS[bid].update(extra)
def official(u,bid=None):
 h=host(u)
 if not h:return False
 if h in ['bsp.gov.ph','pdic.gov.ph'] or h.endswith('.pdic.gov.ph'):return True
 allowed=BANK_DOMAINS.get(bid,set()) if bid else OFFICIAL
 if bid=='SB-006' and h=='bdo.com.ph':return bool(re.search(r'bdo-network-bank|networkbank',str(u),re.I))
 return any(v and (h==v or h.endswith('.'+v)) for v in allowed)
def rawdir(source):
 return ROOT/'datasets/02_Raw_Extracted_Data'/{
 'P3':'Phase_03_Rural_Cooperative','P4':'Phase_04_Major_Banks','P5':'Phase_05_Digital_Banks','P6':'Phase_06_Standardization','P2':'Phase_02_BSP'
 }.get(source['Source_Phase'],'Phase_01_Audit')
@lru_cache(None)
def archive_ok(sk):
 s=SOURCES[sk];f=s.get('Archive_File')
 if not f:return False
 p=ROOT/f
 return p.is_file() and bool(s.get('Archive_SHA256')) and hashlib.sha256(p.read_bytes()).hexdigest()==s['Archive_SHA256']
@lru_cache(None)
def source_text(sk):
 s=SOURCES[sk];d=rawdir(s);sid=str(s['Original_Source_ID'])
 for suffix in ['_full.txt','.txt','_pdf.txt','_content.txt']:
  p=d/(sid+suffix)
  if p.exists():
   extra=d/(sid+'_embedded.json')
   return p.read_text(encoding='utf-8',errors='replace')+('\n'+html.unescape(extra.read_text(encoding='utf-8')) if extra.exists() else '')
 p=ROOT/s['Archive_File'] if s.get('Archive_File') else None
 if not p or not p.exists():return ''
 if p.suffix=='.json':return html.unescape(p.read_text(encoding='utf-8',errors='replace'))
 if p.suffix in ['.txt','.html','.bin']:
  prefix=p.read_bytes()[:20].lstrip()
  if prefix.startswith((b'%PDF',b'\x89PNG',b'\xff\xd8')):return ''
  if p.suffix=='.bin' and not prefix.startswith(b'<'):return ''
  soup=BeautifulSoup(p.read_bytes(),'html.parser')
  node=soup.find('script',id='__NEXT_DATA__')
  embedded=node.get_text() if node else ''
  for n in soup(['script','style','noscript']):n.decompose()
  return soup.get_text('\n',strip=True)+'\n'+html.unescape(embedded)
 return ''
@lru_cache(None)
def source_json(sk):
 s=SOURCES[sk];sid=str(s['Original_Source_ID']);d=rawdir(s)
 p=d/(sid+'_embedded.json')
 if p.exists():return rd(p)
 p=ROOT/s['Archive_File'] if s.get('Archive_File') else None
 if p and p.suffix=='.json':
  try:return rd(p)
  except ValueError:return None
 return None
def json_path(data,path):
 bits=re.findall(r'\.([^.\[\]]+)|\[(\d+)\]',path.removeprefix('$'))
 for k,i in bits:
  if data is None:return None
  try:data=data[int(i)] if i else data[k]
  except (KeyError,IndexError,TypeError):return None
 return data
@lru_cache(None)
def tables(sk):
 s=SOURCES[sk];p=rawdir(s)/(str(s['Original_Source_ID'])+'_tables.json')
 return rd(p) if p.exists() else []
def locate(r):
 """Return bounded context and whether the original locator actually resolved."""
 s=SOURCES[r['Source_Key']];loc=str(r.get('Evidence_Locator') or '');sid=str(s['Original_Source_ID']);d=rawdir(s)
 if r['Phase']=='P2':
  rv=RAW.get(r['Raw_Ref'],{});p=d/'TRANSFER_raw_rows.json'
  if rv.get('Source')=='TRANSFER' and p.exists():
   row=next((x for x in rd(p) if x['Page']==rv.get('Page') and x['Table']==rv.get('Table') and x['Row']==rv.get('Table_Row')),None)
   if row:
    cells=json.loads(row['Cells']);col=int(rv.get('PDF_Column') or 0)-1
    if 0<=col<len(cells) and compact(rv.get('Source_Bank')) in compact(cells[0]):
     return str(cells[0])+' | '+str(cells[col]),True,'BSP_EXACT_BANK_ROW_COLUMN'
 # Exact public JSON field or embedded page field.
 if loc.startswith('$.'):
  path=loc.split(' / ')[0];v=json_path(source_json(r['Source_Key']),path)
  if v is not None:
   soup=BeautifulSoup(str(v),'html.parser');cells=re.search(r'table row(\d+) amount column(\d+)',loc)
   if cells:
    rows=soup.find_all('tr');ri,ci=int(cells[1])-1,int(cells[2])-1
    if 0<=ri<len(rows):
     cs=rows[ri].find_all(['td','th'])
     if 0<=ci<len(cs):return rows[0].get_text(' ',strip=True)+' '+cs[0].get_text(' ',strip=True)+' '+cs[ci].get_text(' ',strip=True),True,'JSON_TABLE_EXACT_RATE_CELL'
   return soup.get_text(' ',strip=True),True,'JSON_FIELD'
 # HTML table row: include the complete labelled table to retain currency/customer/footnotes.
 mt=re.search(r'(?:HTML )?table\s*(\d+)(?:,\s*row\s*(\d+))?',loc,re.I)
 if mt and not re.search(r'PDF',loc,re.I):
  ts=tables(r['Source_Key']);ti=int(mt[1])-1
  if 0<=ti<len(ts):
   t=ts[ti];rows=t.get('Rows',[]) if isinstance(t,dict) else t
   if mt[2] and not 0<=int(mt[2])-1<len(rows):return '',False,'TABLE_ROW_OUT_OF_RANGE'
   selected=rows if not mt[2] else [rows[0],rows[int(mt[2])-1]]
   heading=str(t.get('Heading') or '') if isinstance(t,dict) else ''
   archive=ROOT/s['Archive_File'] if s.get('Archive_File') else None
   if not heading and archive and archive.suffix=='.html':
    soup=BeautifulSoup(archive.read_bytes(),'html.parser');tabs=soup.find_all('table')
    if ti<len(tabs):
     heading=next((h.get_text(' ',strip=True) for h in tabs[ti].find_all_previous(['h1','h2','h3','h4','h5']) if h.get_text(strip=True)),heading)
   return heading+' '+ ' '.join(' | '.join(map(str,row)) for row in selected),True,'LABELLED_HTML_TABLE'
 # Phase5 physical evidence-file line, with neighbouring labels/values.
 mf=re.match(r'(datasets/[^:]+):(\d+)',loc)
 if mf:
  p=ROOT/mf[1]
  if p.exists():
   ls=p.read_text(encoding='utf-8',errors='replace').splitlines();n=int(mf[2])-1
   if 0<=n<len(ls):return '\n'.join(ls[max(0,n-2):n+7]),True,'EXTRACTED_FILE_LINE'
 # Original numbered content/full-text line.
 ml=re.search(r'\b([CL])(\d+)',loc)
 if ml:
  prefix,n=ml[1],int(ml[2]);suffixes=['_content.txt'] if prefix=='C' else ['_full.txt','.txt']
  for su in suffixes:
   p=d/(sid+su)
   if not p.exists():continue
   ls=p.read_text(encoding='utf-8',errors='replace').splitlines()
   ix=next((i for i,line in enumerate(ls) if re.match(r'^'+prefix+str(n)+r':',line)),None)
   if ix is not None:return '\n'.join(ls[max(0,ix-2):ix+9]),True,'NUMBERED_SOURCE_LINES'
 # PDF page locator, preserving page rather than confusing page number with maturity term.
 mp=re.search(r'PDF page\s*(\d+)',loc,re.I)
 if mp:
  p=d/(sid+'_pages.json')
  if p.exists():
   pages=rd(p);n=int(mp[1])-1
   if 0<=n<len(pages):return str(pages[n].get('Text','')),True,'PDF_PAGE_SCOPE_REQUIRES_CONTEXT'
 # Some Phase5 table locators explicitly identify a named product/tenor.
 if 'Archived official Deposit Interest Rates table' in loc:
  return source_text(r['Source_Key']),True,'NAMED_RATE_SCHEDULE'
 if 'Content C22' in loc:return source_text(r['Source_Key']),True,'NAMED_FEE_SCHEDULE'
 # Explicit historical/raw references are traceable but are not original official claim evidence.
 return '',False,'LOCATOR_REQUIRES_SEMANTIC_OR_VISUAL_REVIEW'
def numbers(v):
 vals=set()
 text=re.sub(r'(?m)^[CL]\d+(?:@P\d+)?:\s*','',str(v))
 for x in re.findall(r'(?<![A-Za-z0-9])\d[\d,]*(?:\.\d+)?',text):
  try:vals.add(float(x.replace(',','')))
  except ValueError:pass
 return vals
def value_support(r,context):
 raw=r.get('Raw_Value');v=norm(raw);c=norm(context)
 if not v or not c:return False,'NO_BOUNDED_VALUE_CONTEXT'
 if r['Attribute']=='INTEREST_RATE' and r.get('Numeric_Value') is not None:
  quoted={float(n.replace(',','')) for n in re.findall(r'(?<![A-Za-z0-9])([0-9][0-9,]*(?:\.[0-9]+)?)\s*%',context)}
  header=re.search(r'(?:rate|interest)[^\n]{0,30}\(%\)',context,re.I)
  if float(r['Numeric_Value']) not in quoted and not (header and float(r['Numeric_Value']) in numbers(context)):
   return False,'SCALAR_RATE_NOT_SUPPORTED_AS_PERCENT_IN_CONTEXT'
 if len(v)>=4 and re.search(r'(?<![a-z0-9])'+re.escape(v)+r'(?![a-z0-9])',c):return True,'EXACT_PUBLISHED_TEXT'
 if isinstance(raw,(int,float)):
  if float(raw) in numbers(context):return True,'NUMERIC_VALUE_IN_SCOPED_CONTEXT'
  return False,'NUMERIC_NOT_FOUND_IN_LOCATOR'
 # Explicit “none required” is not inferred from a blank or “N/A”.
 if r.get('Numeric_Value')==0 and re.search(r'\bnone required\b|no minimum|free|waived',v):
  if re.search(r'\bno minimum\b|\bfree\b|\bwaived\b|no maintaining|no initial',c):return True,'EXPLICIT_ZERO_WORDING_IN_CONTEXT'
 if r.get('Numeric_Value') is not None:
  if float(r['Numeric_Value']) in numbers(context):
   if '%' in str(raw) or r['Attribute']=='INTEREST_RATE':
    if '%' in context:return True,'EXPLICIT_PERCENT_IN_SCOPED_CONTEXT'
   if r.get('Currency') and r['Attribute'] in ['OPENING_BALANCE','MAINTAINING_BALANCE','FEE','MIN_EARNING_BALANCE']:
    return True,'EXPLICIT_AMOUNT_IN_SCOPED_CONTEXT'
 # Composite wording cannot be verified by finding only one of its numbers.
 ns=numbers(raw)
 if ns and ns<=numbers(context):
  keywords={w for w in re.findall(r'[a-z]{4,}',v) if w not in {'interest','amount','balance','deposit','monthly','annum','published','account','minimum'}}
  shared=keywords & set(re.findall(r'[a-z]{4,}',c))
  if keywords and len(shared)>=max(2,int(len(keywords)*.65)):return True,'COMPOSITE_NUMBERS_AND_QUALIFIERS_SUPPORTED'
 return False,'PARAPHRASE_OR_SCOPE_NEEDS_REVIEW'
@lru_cache(None)
def product_identity(pid):
 p=PRODUCTS[pid];sk=p['Source_Key'];s=SOURCES.get(sk)
 name=p['Official_Product_Name']
 if re.search(r'unnamed|unspecified|not yet collected',name,re.I):return False,'LEGACY_PLACEHOLDER_NOT_PRODUCT'
 variants=[compact(name)]
 # Exact bank branding removal is an alias candidate, not a fuzzy best-match decision.
 stem=name
 for bankword in ['PSBank ','BPI ','CBC ','CBS ','Tonik ','Maya ','OFBank ','RCBC ','LANDBANK ','AUB’s ',"AUB's ",'GoTyme Bank ']:
  if stem.lower().startswith(bankword.lower()):stem=stem[len(bankword):];break
 variants.append(compact(stem))
 if '(' in stem:variants.append(compact(stem.split('(')[0]))
 acronyms=re.findall(r'\(([A-Z]{3,})\)',name);variants.extend(map(compact,acronyms))
 for candidate in [sk]+sorted(PRODUCT_SOURCES[pid]-{sk}):
  sr=SOURCES.get(candidate)
  if not sr or not official(sr.get('Official_URL'),p['Bank_ID']) or not archive_ok(candidate):continue
  text=compact(source_text(candidate))
  if any(len(n)>=5 and n in text for n in variants):return True,'OFFICIAL_NAMED_PRODUCT_CONTEXT | '+candidate
 return False,'OFFICIAL_NAME_OR_VARIANT_REQUIRES_REVIEW'
def adequacy(r):
 s=SOURCES[r['Source_Key']];url=s.get('Official_URL')
 arc=archive_ok(r['Source_Key']);dom=official(url,r['Bank_ID'])
 ctx,resolved,kind=locate(r);support,how=value_support(r,ctx)
 identity,why=product_identity(r['Product_ID']) if r['Product_ID'] else (r['Record_Scope']!='PRODUCT','BANK_SCOPE_NOT_PRODUCT_INFERENCE')
 adequate=bool(atomic_url(url) and dom and arc and resolved and support and identity)
 cp=norm(ctx)
 annual=bool(re.search(r'per annum|p\.?\s*a\.?\b|annual|apr|eir\s*\(p',cp))
 monthly=bool(re.search(r'per month|monthly|p\.?\s*m\.?\b|/mo\b',cp))
 period_ok=r['Attribute']!='INTEREST_RATE' or (r.get('Rate_Period')=='PER_ANNUM' and annual) or (r.get('Rate_Period')=='PER_MONTH' and monthly)
 if r['Attribute']=='INTEREST_RATE' and not period_ok:adequate=False;how='RATE_VALUE_PERIOD_NOT_SUFFICIENTLY_SCOPED'
 if kind=='PDF_PAGE_SCOPE_REQUIRES_CONTEXT' and r['Attribute'] in ['FEE','INTEREST_RATE'] and re.search(r'card|column|matrix',str(r.get('Evidence_Locator')),re.I):
  adequate=False;how='PDF_MATRIX_COLUMN_ALIGNMENT_REQUIRES_REVIEW'
 return {'Record_ID':r['Record_ID'],'Bank_ID':r['Bank_ID'],'Product_ID':r['Product_ID'],'Original_State':r['Value_State'],
 'Source_Key':r['Source_Key'],'Official_URL':url,'Official_Domain_Recognized':dom,'Archive_Hash_Valid':arc,
 'Locator_Resolved':resolved,'Context_Type':kind,'Value_Support':how,'Rate_Period_Supported':period_ok,'Product_Identity_Supported':identity,
 'Identity_Assessment':why,'Adequate_Traceable_Support':adequate,'Context_SHA256':hashlib.sha256(ctx.encode()).hexdigest() if ctx else None,
 'Evidence_Locator':r['Evidence_Locator'],'Scope_Caution':'Publication support only; no current offer/operational approval inferred'}

