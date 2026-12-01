"""Phase 4 research model. Offline; never imports the app or opens a database."""
import csv,hashlib,json,re,unicodedata
from pathlib import Path
from urllib.parse import urlsplit
import openpyxl
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[3]; TAG='Phase_04_Major_Banks'
SRC=ROOT/'datasets/01_Official_Sources'/TAG; RAW=ROOT/'datasets/02_Raw_Extracted_Data'/TAG
CLEAN=ROOT/'datasets/03_Cleaned_Data'/TAG; VERIFIED=ROOT/'datasets/04_Verified_Data'/TAG
REPORT=ROOT/'datasets/05_Validation_Reports'/TAG
DAY='2026-11-29'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def dump(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def norm(t):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',str(t)).encode('ascii','ignore').decode().lower())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def excel_records(path,sheet):
 w=openpyxl.load_workbook(path,read_only=True,data_only=True);rows=list(w[sheet].values);w.close()
 return [dict(zip(rows[0],r)) for r in rows[1:] if r and r[0] is not None]
MASTER=excel_records(ROOT/'datasets/06_Backup/Phase_01_Audit/B_Bank master & scope_REFERENCE_BACKUP.xlsx','Bank Master')
BANKS={r['Bank ID']:r for r in MASTER if r['Bank Type'] in ['Universal Bank','Commercial Bank','Thrift Bank']}
SOURCES={r['Source_ID']:r for r in read(SRC/'SOURCE_MANIFEST.json')}
if (SRC/'EXTRA_SOURCE_MANIFEST.json').exists():
 SOURCES.update({r['Source_ID']:r for r in read(SRC/'EXTRA_SOURCE_MANIFEST.json')})
# Preserve browser output exactly; index excerpts separately from retrieved page content.
WEB=[]
for f in sorted(RAW.glob('WEB_*.txt')):
 txt=f.read_text(encoding='utf-8')
 for block in txt.split('--------------------------------------------------------------------------------'):
  match=re.search(r'^(.+?) \((https?://[^\n]+)\)\s*\n',block,re.M)
  if not match:continue
  title,url=match.groups()
  sid='W4-'+hashlib.sha256((f.name+'|'+url+'|'+str(len(WEB))).encode()).hexdigest()[:12].upper()
  item={'Source_ID':sid,'Bank_ID':None,'Requested_URL':url,'Resolved_URL':url,'Title':title,
        'Access_Date':DAY,'Access_Timezone':'Asia/Taipei','File':f.relative_to(ROOT).as_posix(),
        'SHA256':digest(f),'Status':'WEB_PAGE_EXCERPT' if re.search(r'^L\d+:',block,re.M) else 'OFFICIAL_INDEXED_EXCERPT',
        'Retrieval_Note':'Browser excerpt; may be partial or indexed. Full original not implied.',
        'Block_Text':block}
  WEB.append(item);SOURCES[sid]=item
def web(url,kind=None):
 hits=[r for r in WEB if r['Requested_URL'].rstrip('/')==url.rstrip('/') and (kind is None or r['Status']==kind)]
 if not hits:raise ValueError('No archived web evidence '+url)
 chosen=kind or ('WEB_PAGE_EXCERPT' if any(r['Status']=='WEB_PAGE_EXCERPT' for r in hits) else 'OFFICIAL_INDEXED_EXCERPT')
 hits=[r for r in hits if r['Status']==chosen]
 sid='W4B-'+hashlib.sha256((url+chosen).encode()).hexdigest()[:12].upper()
 body='\n\n'.join('EVIDENCE FILE: '+r['File']+' SHA256: '+r['SHA256']+'\n'+r['Block_Text'] for r in hits)
 path=RAW/(sid+'.txt');path.write_text(body,encoding='utf-8')
 SOURCES[sid]={'Source_ID':sid,'Bank_ID':None,'Requested_URL':url,'Resolved_URL':url,'Title':hits[0]['Title'],'Access_Date':DAY,'Access_Timezone':'Asia/Taipei','File':path.relative_to(ROOT).as_posix(),'SHA256':digest(path),'Status':chosen,'Block_Text':body,'Evidence_Files':list(dict.fromkeys(r['File'] for r in hits)),'Retrieval_Note':'Bundled excerpts of the same official URL; each constituent file and hash retained. Browser content can be partial/indexed.'}
 return sid
def source(sid):return SOURCES[sid]
def lines(sid):
 s=source(sid)
 if s.get('Block_Text'):return s['Block_Text'].splitlines()
 for field in ['Content_File','Full_Text_File']:
  if s.get(field):
   content=(ROOT/s[field]).read_text(encoding='utf-8')
   if field=='Content_File' and len(content)<150 and s.get('Full_Text_File'):continue
   return content.splitlines()
 p=RAW/(sid+'_pdf.txt')
 return p.read_text(encoding='utf-8').splitlines() if p.exists() else []
def evidence(sid,needle=None,locator=None):
 ls=lines(sid);found=[]
 if needle:
  cleaned=lambda t:re.sub(r'\s+',' ',t).casefold()
  found=[(i,l) for i,l in enumerate(ls) if cleaned(needle) in cleaned(l)]
 if locator:return locator
 if found:return ' | '.join(l.split(':',1)[0] if re.match(r'[LC]\d+:',l) else 'text line '+str(i+1) for i,l in found[:6])
 if source(sid).get('Content_Type','').startswith('image/'):return 'Visual transcription of archived official image; row label '+str(needle)
 raise ValueError('Evidence text missing: '+sid+' '+str(needle))
PRODUCTS=[];CLAIMS=[];VARIANTS=[];ISSUES=[];MAPPING=[];RAW_TABLES=[];CURATION_NOTES=[]
# Exact mappings only. Original generic/unnamed records are retained as unresolved references.
ALIASES={
 ('SB-007','Peso Time Deposit'):'PRD-0047',
 ('SB-006','2-Year Time Deposit'):'PRD-0045',
 ('SB-009','#SaveUp'):'PRD-0007',('SB-009','BPI Personal Loan'):'PRD-0008',('SB-009','BPI Rewards Card'):'PRD-0009',
 ('SB-023','Regular Savings Account with Debit Card'):'PRD-0004',('SB-023','Personal Loan'):'PRD-0005',('SB-023','Metrobank M Free Card'):'PRD-0006',
 ('SB-026','PNB Personal Loan'):'PRD-0011',('SB-026','Visa Classic'):'PRD-0012',
 ('SB-020','SAVINGS ACCOUNT with ATM Access'):'PRD-0013',('SB-020','LANDBANK Classic Credit Card'):'PRD-0015',
 ('SB-031','RCBC Basic Savings'):'PRD-0016',('SB-031','Personal Loan'):'PRD-0017',
 ('SB-041','Easy Savings Account'):'PRD-0019',('SB-041','Wave Mastercard'):'PRD-0021',
 ('SB-012','CBC ATM Savings'):'PRD-0022',
 ('SB-004','Savings Account with ATM Debit Card'):'PRD-0025',('SB-004','Salary Loan'):'PRD-0026',('SB-004','BankCom Classic Mastercard'):'PRD-0027',
 ('SB-027','Personal Loans'):'PRD-0029',('SB-013','Power Savings'):'PRD-0046'}
ALIASES={(b,norm(n)):v for (b,n),v in ALIASES.items()}
REG=read(ROOT/'datasets/03_Cleaned_Data/Phase_03_Rural_Cooperative/PRODUCT_ID_REGISTRY.json')
REG.update({b+'|'+n:v for (b,n),v in ALIASES.items()})
REGPATH=CLEAN/'PRODUCT_ID_REGISTRY.json'
if REGPATH.exists():REG.update(read(REGPATH))
next_id=max([267]+[int(v.split('-')[1]) for v in REG.values()])+1
FIELDS=['Minimum Opening Deposit','Maintaining Balance','Minimum Balance to Earn Interest','Interest Rate',
 'Loan Amount','Loan Term','Deposit Placement Term','Eligibility Requirements','Documentary Requirements',
 'Transaction Fees','Annual Credit Card Fee','Processing Fees','Debit Card Availability','Digital Banking Availability']
def P(b,name,cat,sid,needle=None,locator=None,status=None,notes='',currency='See published denomination / variant',effective=None,publication=None):
 global next_id
 assert b in BANKS
 k=b+'|'+norm(name)
 existing=next((p for p in PRODUCTS if p['Registry Key']==k),None)
 if existing:
  if sid not in existing['Additional Source IDs']:existing['Additional Source IDs'].append(sid)
  return existing
 ident=REG.get(k)
 if ident is None:ident='PRD-'+str(next_id).zfill(4);next_id+=1;REG[k]=ident
 s=source(sid);s['Bank_ID']=s.get('Bank_ID') or b
 e=evidence(sid,needle or name,locator)
 quality='OFFICIAL_INDEXED_EXCERPT_ONLY_NOT_CURRENTLY_VERIFIED' if s['Status']=='OFFICIAL_INDEXED_EXCERPT' else 'OFFICIAL_PUBLISHED_EVIDENCE_CURRENT_TERMS_NOT_INDEPENDENTLY_CONFIRMED'
 p={'Product ID':ident,'Bank ID':b,'Bank Name':BANKS[b]['Official Bank Name'],'Canonical Classification':BANKS[b]['Bank Type'],
 'Official Product Name':name,'Product Category':cat,'Registry Key':k,'Source ID':sid,'Source URL':s['Requested_URL'],
 'Evidence Locator':e,'Additional Source IDs':[],'Access Date':s['Access_Date'],'Publication Date':publication or s.get('Publication_Date'),
 'Effective Date':effective,'Product Status':status or quality,'National Availability':'Official publication only; subject to eligibility and current bank confirmation',
 'Pangasinan Availability':'Requires Direct Bank Inquiry; national publication does not prove local branch availability',
 'Currency':currency,'Terms Notes':notes,'Release Status':'RESEARCH_ONLY_NOT_IMPORTED'}
 for f in FIELDS:p[f]='Not Reviewed / Not Verified';p[f+' Status']='Not Verified'
 PRODUCTS.append(p)
 MAPPING.append({'Bank ID':b,'Official Product Name':name,'Product ID':ident,'Registry Key':k,
 'Mapping Basis':'Existing exact or explicitly documented name alias' if (b,norm(name)) in ALIASES else 'Phase 3 identity reused' if int(ident.split('-')[1])<268 else 'Phase 4 exact bank/name identity',
 'Prior Generic Records':'Unmatched aggregates / unnamed records remain unmodified in Original References'})
 F(p,'Official Product Name',name,sid,needle or name,locator=locator,verification=quality)
 return p
def F(p,field,value,sid=None,needle=None,locator=None,verification=None,effective=None,publication=None,kind='REGULAR_AS_PUBLISHED',basis='Not stated / see source',variant='General'):
 sid=sid or p['Source ID'];s=source(sid)
 if not value or not str(value).strip():raise ValueError('Empty claim')
 loc=evidence(sid,needle or str(value),locator)
 ver=verification or ('OFFICIAL_INDEXED_EXCERPT_ONLY_NOT_CURRENTLY_VERIFIED' if s['Status']=='OFFICIAL_INDEXED_EXCERPT' else 'OFFICIALLY_PUBLISHED_SEE_CONDITIONS')
 row={'Claim ID':'P4C-'+str(len(CLAIMS)+1).zfill(6),'Product ID':p['Product ID'],'Bank ID':p['Bank ID'],
 'Official Product Name':p['Official Product Name'],'Field':field,'Value':value,'Variant / Conditions':variant,
 'Rate / Fee Basis':basis,'Offer / Temporal Kind':kind,'Source ID':sid,'Source URL':s['Requested_URL'],
 'Source File':s.get('File'),'Source SHA256':s.get('SHA256'),'Evidence Locator':loc,'Access Date':s['Access_Date'],
 'Publication Date':publication or (p['Publication Date'] if sid==p['Source ID'] else s.get('Publication_Date')),'Effective Date':effective or (p['Effective Date'] if sid==p['Source ID'] else None),
 'Verification Status':ver,'Local Availability':'Not inferred'}
 if not any(all(c[k]==row[k] for k in ['Product ID','Field','Value','Source ID','Variant / Conditions']) for c in CLAIMS):CLAIMS.append(row)
 if field in FIELDS:
  if p[field]=='Not Reviewed / Not Verified':p[field]=str(value)
  elif str(value) not in p[field].split('\n'):p[field]+='\n'+str(value)
  p[field+' Status']=ver
 return row
def V(p,sid,variant,cols,values,locator,basis='As explicitly labelled; periodicity not inferred',kind='REGULAR_AS_PUBLISHED',effective=None,notes=''):
 assert len(cols)==len(values),(cols,values)
 row={'Variant ID':'P4V-'+str(len(VARIANTS)+1).zfill(6),'Product ID':p['Product ID'],'Bank ID':p['Bank ID'],
 'Official Product Name':p['Official Product Name'],'Variant':variant,'Columns':json.dumps(cols,ensure_ascii=False),
 'Values':json.dumps(values,ensure_ascii=False),'Rate / Fee Basis':basis,'Offer / Temporal Kind':kind,
 'Source ID':sid,'Source URL':source(sid)['Requested_URL'],'Evidence Locator':locator,'Access Date':DAY,
 'Effective Date':effective,'Terms Notes':notes}
 VARIANTS.append(row);return row
def table(sid,num):
 return read(ROOT/source(sid)['Tables_File'])[num-1]['Rows']
def issue(b,topic,detail,priority='P2',product=None):
 ISSUES.append({'Issue ID':'P4I-'+str(len(ISSUES)+1).zfill(5),'Bank ID':b,'Product ID':product,'Topic':topic,'Status':'OPEN','Priority':priority,'Details':detail})
def csvjson(name,data):
 dump(CLEAN/(name+'.json'),data)
 if data:
  keys=list(dict.fromkeys(k for r in data for k in r))
  with (CLEAN/(name+'.csv')).open('w',encoding='utf-8',newline='') as h:
   w=csv.DictWriter(h,fieldnames=keys);w.writeheader()
   for r in data:
    w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else ("'"+str(v) if isinstance(v,str) and v.startswith(('=','+','-','@')) else v) for k,v in r.items()})
