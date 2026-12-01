"""Rebuild Phase 5 research outputs from archived public evidence. No application/DB access."""
import csv, hashlib, json, re, zipfile
from collections import Counter
from pathlib import Path
from bs4 import BeautifulSoup
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT=Path(__file__).resolve().parents[3]
OFF=ROOT/'datasets/01_Official_Sources/Phase_05_Digital_Banks'
RAW=ROOT/'datasets/02_Raw_Extracted_Data/Phase_05_Digital_Banks'
CLEAN=ROOT/'datasets/03_Cleaned_Data/Phase_05_Digital_Banks'
VER=ROOT/'datasets/04_Verified_Data/Phase_05_Digital_Banks'
OUT=Path(__file__).parent
DATE='2026-11-29'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return re.sub('[^a-z0-9]','',s.lower())
def hid(prefix,*parts):return prefix+hashlib.sha256('|'.join(map(str,parts)).encode()).hexdigest()[:12].upper()
def plain(s):return BeautifulSoup(s,'html.parser').get_text(' ',strip=True)
sources=read(OFF/'SOURCE_MANIFEST.json')+read(OFF/'PUBLIC_FAQ_MANIFEST.json')
for sid,url,file in [
 ('W5-UNO-SAV','https://www.uno.bank/savings-account/','WEB_007_uno_details_fees_loans.txt'),
 ('W5-UNO-TD','https://www.uno.bank/time-deposit/','WEB_005_uno_official_pages.txt'),
 ('W5-UNO-BONUS','https://www.uno.bank/1-percent-bonus/','WEB_007_uno_details_fees_loans.txt'),
 ('W5-UNO-LOAN','https://www.uno.bank/loans/','WEB_009_uno_loans_and_fees.txt'),
 ('W5-UNO-FAQ','https://www.uno.bank/FAQs/','WEB_012_fee_conflict_and_goal_schedule.txt')]:
 p=RAW/file
 sources.append({'Source_ID':sid,'Bank_ID':'SB-049','Requested_URL':url,'Resolved_URL':url,
 'Access_Date':DATE,'Status':'BROWSER_EXCERPTS_NOT_FULL_ORIGINAL','File':p.relative_to(ROOT).as_posix(),
 'Bytes':p.stat().st_size,'SHA256':sha(p),'Evidence_Mode':'Official page excerpts via web; direct GET blocked/timed out; bundle may contain other pages'})
SM={s['Source_ID']:s for s in sources}
segments=read(RAW/'STRUCTURED_SEGMENTS.json')
def ev(sid,needle=None,locator=None):
 assert sid in SM,sid
 s=SM[sid]
 if locator:return {'Source_ID':sid,'Source_URL':s.get('Public_Page_URL',s['Requested_URL']),'Evidence_Locator':locator}
 assert needle
 hits=[x for x in segments if x['Source_ID']==sid and needle.lower() in x['Text'].lower()]
 if hits:loc=hits[0]['Locator']
 else:
  paths=[RAW/(sid+'_content.txt'),RAW/(sid+'_full.txt'),RAW/(sid+'_pages.json'),ROOT/s['File']]
  loc=None
  for p in paths:
   if not p.exists():continue
   if p.suffix in ['.pdf','.bin']:continue
   for i,line in enumerate(p.read_text(encoding='utf-8',errors='replace').splitlines(),1):
    if needle.lower() in line.lower():
     # Content files retain C/L labels; browser bundle use physical line + source URL.
     loc=p.relative_to(ROOT).as_posix()+f':{i}';break
   if loc:break
  assert loc, (sid,needle)
 return {'Source_ID':sid,'Source_URL':s.get('Public_Page_URL',s['Requested_URL']),'Evidence_Locator':loc}
master=load_workbook(ROOT/'datasets/06_Backup/Phase_01_Audit/B_Bank master & scope_REFERENCE_BACKUP.xlsx',read_only=True,data_only=True)
rr=list(master['Bank Master'].values);mh=list(rr[0]);banks=[dict(zip(mh,r)) for r in rr[1:] if r[0] in [f'SB-0{i}' for i in range(44,50)]];master.close()
assert len(banks)==6
original=load_workbook(ROOT/'datasets/E_Services & products.xlsx',read_only=True,data_only=True)
rr=list(original['Product Catalog'].values);oh=list(rr[0]);legacy=[dict(zip(oh,r)) for r in rr[1:] if r[1] in {b['Bank ID'] for b in banks}]
registry=read(ROOT/'datasets/03_Cleaned_Data/Phase_04_Major_Banks/PRODUCT_ID_REGISTRY.json')
prior_registry=dict(registry)
# Reserve every original ID without changing the prior registry file.
for r in rr[1:]:
 if r[0] and r[1] and r[6]:
  key=r[1]+'|'+norm(r[6])
  if key not in registry:registry[key]=r[0]
original.close()
nextid=max(int(v.split('-')[1]) for v in registry.values())+1
products=[];P={};facts=[];rates=[];fees=[];services=[];conflicts=[]
def product(key,bid,name,category,sid,needle,status='PUBLISHED_SUBJECT_TO_ELIGIBILITY',reuse=None,customer='Individuals',notes=''):
 global nextid
 k=bid+'|'+norm(name)
 if reuse:
  assert any(r['Unique Product ID']==reuse and r['Bank ID']==bid for r in legacy),(key,reuse)
  registry[k]=reuse
 elif k not in registry:
  registry[k]=f'PRD-{nextid:04d}';nextid+=1
 p={'Product_ID':registry[k],'Bank_ID':bid,'Official_Product_Name':name,'Category':category,'Currency':'USD' if key=='gtd' else 'PHP',
 'Customer_Type':customer,'Availability_Status':status,'Product_Effective_Date':None,'Effective_Date_Status':'Not Publicly Disclosed',
 'Access_Date':DATE,'Verification_Status':'Official publication observed; actual eligibility/offer requires bank confirmation',
 'Pangasinan_Scope':'Digital/national publication; not confirmation of local branch availability','Notes':notes,**ev(sid,needle)}
 products.append(p);P[key]=p;return p
def fact(key,field,value,sid,needle=None,status='OFFICIAL_PUBLISHED',numeric=None,unit=None,effective=None,locator=None):
 p=P[key]
 row={'Fact_ID':hid('F5-',p['Product_ID'],field,value,sid),'Bank_ID':p['Bank_ID'],'Product_ID':p['Product_ID'],'Field':field,
 'Value':value,'Numeric_Value':numeric,'Unit':unit,'Verification_Status':status,'Effective_Date':effective,
 'Date_Status':'Disclosed' if effective else 'Not Publicly Disclosed','Access_Date':DATE,**ev(sid,needle,locator)}
 facts.append(row);return row
def rate(key,value,sid,needle=None,basis='PUBLISHED_ANNUAL_PERCENT',lo=None,hi=None,tenor=None,application='WHOLE_ELIGIBLE_BALANCE',cap=None,effective=None,kind='REGULAR',status='OFFICIAL_PUBLISHED',condition='',start=None,end=None,locator=None):
 p=P[key]
 current=kind=='REGULAR' and status=='OFFICIAL_PUBLISHED'
 row={'Rate_ID':hid('R5-',p['Product_ID'],value,basis,lo,hi,tenor,kind,condition,sid),
 'Bank_ID':p['Bank_ID'],'Product_ID':p['Product_ID'],'Rate_Percent':value,'Rate_Basis':basis,'Rate_Kind':kind,
 'Currency':p['Currency'],'Customer_Type':p['Customer_Type'],'Gross_Or_Net':'GROSS_EXPLICIT' if basis.startswith('GROSS_') else 'SEE_SOURCE_TAX_TERMS_NOT_ASSUMED','Balance_From':lo,'Balance_To':hi,'Eligible_Balance_Cap':cap,
 'Tenor':tenor,'Tier_Application':application,'Conditions':condition,'Effective_Date':effective,'Promo_Start':start,'Promo_End':end,
 'Date_Status':'Disclosed' if effective or start else 'Not Publicly Disclosed','Access_Date':DATE,
 'Verification_Status':status,'Current_Regular_Candidate':current,**ev(sid,needle,locator)}
 rates.append(row);return row
def fee(key,kind,value,sid,needle=None,unit='PHP_PER_TRANSACTION',channel=None,status='OFFICIAL_PUBLISHED',condition='',effective=None,locator=None):
 p=P[key];fees.append({'Fee_ID':hid('FE5-',p['Product_ID'],kind,value,condition,sid),'Bank_ID':p['Bank_ID'],'Product_ID':p['Product_ID'],
 'Fee_Type':kind,'Value':value,'Unit':unit,'Channel':channel,'Conditions':condition,'Effective_Date':effective,
 'Access_Date':DATE,'Verification_Status':status,**ev(sid,needle,locator)})
def service(key,kind,sid,needle=None,status='PUBLISHED_AVAILABLE_SUBJECT_TO_ELIGIBILITY',notes='',locator=None):
 p=P[key];services.append({'Service_ID':hid('SV5-',p['Product_ID'],kind,status),'Bank_ID':p['Bank_ID'],'Product_ID':p['Product_ID'],
 'Service':kind,'Availability_Status':status,'Scope':'Digital/national; no branch-level inference','Notes':notes,'Access_Date':DATE,**ev(sid,needle,locator)})
def conflict(bid,field,issue,decision,sids):
 conflicts.append({'Issue_ID':f'ISS5-{len(conflicts)+1:03d}','Bank_ID':bid,'Field':field,'Finding':issue,'Treatment':decision,
 'Source_IDs':'; '.join(sids),'Status':'REQUIRES_RECONCILIATION'})

product('gdep','SB-044','GoTyme Bank Deposit Account','Transaction savings','S5-9E17BF140332','non-interest')
product('gs','SB-044','GoalSave','Savings','S5-FAQ-1ACB3D94F0','What is GoalSave?',notes='Original Go Save PRD-0031 retained as legacy; explicit rename continuity not established.')
product('gtd','SB-044','Multi-Currency Time Deposit','Time deposit','S5-95CD1B75B424','Multi-Currency')
product('gmt','SB-044','MoreTyme','Digital credit','S5-7A2AC46DB087','early access',status='EARLY_ACCESS_SELECTED_USERS')

product('ms','SB-045','Maya Savings','Savings','S5-45FF198AF1E5','Maya Savings',reuse='PRD-0032')
product('mtd','SB-045','Time Deposit Plus','Time deposit','S5-1AADDAF59192','Time Deposit',reuse='PRD-0033')
product('mpg','SB-045','Personal Goals','Goal savings','S5-371199A5958B','Personal Goals',reuse='PRD-0034')
product('mbd','SB-045','Maya Business Deposit','Business savings','S5-AEA437C8466B','Business Deposit',customer='Businesses')
product('mec','SB-045','Maya Easy Credit','Digital credit','S5-67BCFF4610C3','Maya Easy Credit',status='EARLY_ACCESS_SELECTED_USERS')
product('mpl','SB-045','Maya Personal Loan','Personal loan','S5-0DEB0F8B2F57','Maya Personal Loan',status='EARLY_ACCESS_SELECTED_USERS')
product('mfl','SB-045','Maya Flexi Loan','Business credit','S5-ABC4326E8386','Maya Flexi Loan',customer='Businesses')
product('mss','SB-045','Maya Suki Credit — Samsung Galaxy A Series loan','Merchant installment loan','S5-1FA7F3D63185','Samsung Galaxy',status='SELECTED_USERS_UNDATED_OFFER')
product('msl','SB-045','Maya Suki Credit — Landers Product Loan','Merchant installment loan','S5-CB4A05FC4488','Landers Product Loan',status='LIMITED_TIME_OFFER_VALIDITY_UNRESOLVED')

product('ov','SB-046','OFBank Visa Debit Card','Peso savings','S5-260253888C0A','OFBank Visa Debit Card',notes='Official product label; savings with Visa debit, not standalone credit card. Original PRD-0041 aggregates Visa/Regular; retained separately.')
product('or','SB-046','OFBank Regular Debit Card','Minor beneficiary savings','S5-CDDBC16357FD','Regular Debit Card')
product('oy','SB-046','OFBank YaniSaver','Premium savings','S5-95DDDF5FEA47','YaniSaver')

product('ta','SB-047','Tonik Account','Savings','S5-9F01A0ED69CF','Tonik Account',notes='Original PRD-0035 aggregates account and Stashes; retained as legacy, split products get new IDs.')
product('ts','SB-047','Solo Stash','Goal savings','S5-5DA9584D936B','Stash')
product('tg','SB-047','Group Stash','Group savings','S5-D7A96F60D40C','Group Stash')
product('ttd','SB-047','Tonik Time Deposit','Time deposit','S5-2966EF25AA53','Time Deposit',reuse='PRD-0036')
product('tcb','SB-047','Tonik Credit Builder Loan','Personal loan','S5-A2FC6C33AEDC','Credit Builder',reuse='PRD-0038')
product('tsi','SB-047','Tonik Shop Installment Loan','Merchant installment loan','S5-66A4FAAE6589','Shop Installment',reuse='PRD-0037')

product('us','SB-048','UD Save Account','Savings','S5-38B4F5C4CC73','UD Save Account',reuse='PRD-0039')
product('utd','SB-048','UD Time Deposit','Time deposit','S5-8647CBB9D1B2','Time Deposit',reuse='PRD-0040')
product('ucs','SB-048','Savings Account (Corporate)','Corporate savings','S5-67CD59A6401A','Savings Account (Corporate)',customer='Corporate')
product('uct','SB-048','Time Deposit (Corporate)','Corporate time deposit','S5-67CD59A6401A','Time Deposit (Corporate)',customer='Corporate')
product('ucl','SB-048','UD Cash Loans','Digital credit','S5-2ED3B4D4EC7F','UD Cash Loans',status='ACCOUNT_HOLDER_ELIGIBILITY_REQUIRED')
product('ul','SB-048','UD Loans','Digital loan','S5-67CD59A6401A','Rates for UD Loans',status='TERMS_PUBLISHED_ACTUAL_OFFER_REQUIRES_CONFIRMATION')

product('ns','SB-049','#UNOready','Savings','W5-UNO-SAV','#UNOready',reuse='PRD-0042')
product('ntb','SB-049','#UNOboost','Time deposit','W5-UNO-TD','#UNOboost',reuse='PRD-0043')
product('nte','SB-049','#UNOearn','Time deposit monthly payout','W5-UNO-TD','#UNOearn',reuse='PRD-0044')
product('nl','SB-049','#UNOnow','Personal loan','W5-UNO-LOAN','#UNOnow')

# GoTyme: the bank account is distinct from the interest-bearing GoalSave pockets.
rate('gdep',0,'S5-9E17BF140332','non-interest',condition='Non-interest-bearing transaction account')
rate('gs',3,'S5-FAQ-1ACB3D94F0','3% interest annually',condition='No mission/spend requirement; no savings limit published')
for fld in ['Minimum opening deposit','Maintaining balance']:
 fact('gs',fld,'None required','S5-FAQ-1ACB3D94F0','no minimum deposit',numeric=0,unit='PHP')
fact('gs','Maximum eligible balance','No savings limit to earn interest','S5-FAQ-1ACB3D94F0','no minimum balance, spend requirement, or savings limit')
fact('gs','Interest crediting','Public help says daily; account terms say first of month','S5-FAQ-1ACB3D94F0','interest added to your balance every day',status='CONFLICT_REQUIRES_CONFIRMATION')
fact('gs','Mobile features','Up to five savings goals; Auto Save, Save the Change, Savings Target','S5-95CD1B75B424','Auto',status='OFFICIAL_PUBLISHED')
fact('gtd','Minimum opening deposit','Starts at USD 1','S5-95CD1B75B424','as low as $1',numeric=1,unit='USD')
fact('gtd','Currencies','Currently USD only; other currencies planned','S5-FAQ-F5D0970DE7','USD is the only currency')
fact('gtd','Interest rate','Shown in app for selected tenor; 2.5% example is not a current rate offer','S5-FAQ-F5D0970DE7','2.5%',status='NOT_PUBLICLY_DISCLOSED_CURRENT_SCHEDULE')
fact('gdep','Account opening requirements','App identity review, valid accepted ID and selfie; foreign residents have additional document and nationality rules','S5-FAQ-2DE5095F3A','uploaded your valid ID and selfie')
fact('gdep','Foreign eligibility','App-only onboarding; nationality must be supported; accepted passport/ACR/diplomatic documents, validity and residency checks apply','S5-FAQ-2DE5095F3A','foreign nationals can only open')
fee('gdep','Outgoing InstaPay',0,'S5-FAQ-C6A80B7652','20 FREE InstaPay',condition='First 20 transfers per calendar month',channel='InstaPay')
fee('gdep','Outgoing InstaPay',9,'S5-FAQ-C6A80B7652','₱9 fee',condition='After monthly quota of 20; rewards points may cover fee',channel='InstaPay')
fee('gdep','Outgoing PESONet',0,'S5-FAQ-C6A80B7652','PESONet transfers are also free',channel='PESONet')
fee('gdep','Intrabank transfer',0,'S5-FAQ-C6A80B7652','GoTyme Bank to GoTyme Bank')
fee('gdep','Partner store cash deposit',0,'S5-FAQ-C6A80B7652','Deposits are FREE up to 2x',condition='First two monthly Robinsons Retail partner deposits')
fee('gdep','Partner store cash deposit',0.5,'S5-FAQ-C6A80B7652','0.5% fee',unit='PERCENT_OF_DEPOSIT',condition='Subsequent partner deposits after free quota')
fact('gmt','Loan terms','Early access; up to 12 installments, first is downpayment; personalized revolving limit, Get Cash option','S5-FAQ-926B368A11','exclusive early access')
fact('gmt','Minimum loan transaction','PHP 500 Pay-in-2; PHP 1,500 Pay-in-4/6/12; upper limit depends on offer','S5-FAQ-926B368A11','minimum of Php 500')
fact('gmt','Interest and fee schedule','Monthly fee personalized in app; no universal percentage established','S5-FAQ-926B368A11','monthly fee',status='NOT_PUBLICLY_DISCLOSED_UNIVERSAL_RATE')
for key,kind,sid,needle in [('gs','Digital savings','S5-FAQ-1ACB3D94F0','GoalSave'),('gtd','Time deposits (USD)','S5-95CD1B75B424','Multi-Currency'),('gdep','Mobile payments/transfers','S5-47AD26AB0EB6','pay'),('gmt','Digital installment credit','S5-7A2AC46DB087','early access')]:
 service(key,kind,sid,needle,status='EARLY_ACCESS' if key=='gmt' else 'PUBLISHED_AVAILABLE_SUBJECT_TO_ELIGIBILITY')
conflict('SB-044','Product identity','Original Go Save URL returns 404; current GoalSave name lacks explicit rename proof.','Do not overwrite PRD-0031; maintain legacy identity and new GoalSave ID.',['S5-791F44A88E43','S5-FAQ-1ACB3D94F0'])
conflict('SB-044','Interest crediting','GoalSave public FAQ says daily interest addition; account T&C says first day of month.','Rate 3% supported; crediting cadence unresolved.',['S5-FAQ-1ACB3D94F0','S5-9E17BF140332'])

# Maya savings: base vs activity/offer-dependent boosts.
rate('ms',3,'S5-324BE2516455','starting April 1, 2026',effective='2026-04-01',condition='Base rate; accounts inactive for two years have separate terms')
for val,cond in [(5,'Spend PHP 250 on qualifying payments/load/investments'),(6,'Spend PHP 1,000 on qualifying categories'),(7,'Spend PHP 3,000 with Easy Credit eligible QR/Shop payments'),(8,'Five qualifying physical Maya wallet card purchases'),(10,'Spend PHP 25,000'),(12,'Spend PHP 35,000'),(13,'Selected approved Personal Loan users'),(15,'Selected card-approved/payroll users or eligible new-user offer; distinct mechanics apply')]:
 rate('ms',val,'S5-324BE2516455',f'{val}%',kind='PROMOTIONAL_TOTAL',cap=100000,status='UNDATED_CONDITIONAL_OFFER_RECONFIRM',condition=cond+'; total advertised rate, do not add separate totals')
fact('ms','Minimum opening deposit','No minimum starting amount stated in FAQ','S5-324BE2516455','No. You can deposit as little',numeric=0,unit='PHP')
fact('ms','Account opening requirements','Upgraded Maya account; verified ID(s), personal details/address/email/source of funds, signature and biometric/consents','S5-324BE2516455','source of funds')
fact('ms','Maximum eligible bonus balance','PHP 100,000; base applies separately to full eligible savings balance','S5-324BE2516455','100,000',numeric=100000,unit='PHP_BONUS_CAP')
fee('ms','Outgoing InstaPay',15,'S5-45FF198AF1E5','₱15 fee',channel='InstaPay',status='CONFLICT_REQUIRES_CONFIRMATION',condition='Savings page lists PHP15; TD page shared transfer copy lists PHP10')
fee('ms','Outgoing PESONet',0,'S5-45FF198AF1E5','PESONet transfers are free',channel='PESONet',condition='Until further notice')
rate('mtd',3.5,'S5-1AADDAF59192','guaranteed 3.5%',cap=1000000,condition='Base; boosted tier schedule conflicts elsewhere on same page')
for val,t in [(5.5,'3 months'),(6,'6 months'),(5.75,'12 months')]:
 rate('mtd',val,'S5-1AADDAF59192',f'{val:.1f}%' if val!=5.75 else '5.75%',tenor=t,cap=1000000,kind='BOOSTED_CANDIDATE',effective='2026-10-01',status='CONFLICT_REQUIRES_CONFIRMATION',condition='Hero table contradicts page body maximum 5.50%; goal conditions apply')
rate('mtd',5.5,'S5-1AADDAF59192','up to 5.50%',kind='BOOSTED_UP_TO',cap=1000000,effective='2026-10-01',status='CONFLICT_REQUIRES_CONFIRMATION',condition='No reliable tenor-specific matrix; boost starts after goal reached, not retrospectively')
fact('mtd','Minimum opening deposit','No minimum balance; PHP5,000 is goal amount for boost, not minimum opening deposit','S5-1AADDAF59192','no minimum balance',numeric=0,unit='PHP')
fact('mtd','Boost goal amount','At least PHP 5,000','S5-1AADDAF59192','P5,000',numeric=5000,unit='PHP_GOAL')
fact('mtd','Maximum eligible balance','PHP1 million per account; five active accounts; excess earns no interest','S5-1AADDAF59192','₱1 Million',numeric=1000000,unit='PHP_PER_ACCOUNT')
fact('mtd','Account opening requirements','Upgraded Maya account and updated customer information','S5-1AADDAF59192','upgraded Maya account')
fee('mtd','Early cancellation',1,'S5-1AADDAF59192','1% cancellation fee',unit='PERCENT_ENDING_BALANCE',condition='Page also cites pre-April30 0.5%; year unspecified, verify booking terms',status='BOOKING_DATE_DEPENDENT_RECONFIRM')
# Official bank link redirects to official dated campaign mechanics, which controls the campaign interpretation.
for lo,hi,val in [(0.01,20000,4),(20000.01,40000,4.5),(40000.01,60000,5),(60000.01,80000,6.5),(80000.01,100000,8)]:
 rate('mpg',val,'S5-FE1CDE7D0C09','Interest is earned per tier',lo=lo,hi=hi,cap=100000,
 application='MARGINAL_PORTION_ONLY',kind='PROMOTIONAL',status='DATED_CONDITIONAL_PROMOTION',
 start='2026-10-01',end='2026-12-31',condition='Open eligible Personal Goal in promo period; upgraded consumer account + Savings, up to five goals. Not 8% on whole balance.')
fact('mpg','Maximum eligible balance','PHP100,000 per goal under Oct-Dec2026 campaign; excess earns no interest','S5-FE1CDE7D0C09','any balance beyond',numeric=100000,unit='PHP_PER_GOAL_PROMO')
fact('mpg','Account opening requirements','Upgraded Maya consumer account and Maya Savings; merchant/Business accounts excluded from campaign','S5-FE1CDE7D0C09','upgraded your Maya account')
fact('mpg','Minimum opening deposit','Campaign deposit range begins PHP0.01; not represented as a general account opening minimum','S5-FE1CDE7D0C09','₱0.01',status='CAMPAIGN_CONDITION_ONLY')
rate('mbd',2.5,'S5-AEA437C8466B','2.5% p.a.',cap=750000000,condition='Business customers; accrued daily credited next month')
fact('mbd','Maintaining balance','Marketing says no minimum; generic terms reserve ADB requirements; confirm contractual conditions','S5-AEA437C8466B','No minimum balance',status='TERMS_REQUIRE_CONFIRMATION')
fee('mbd','Outgoing PESONet',0,'S5-AEA437C8466B','FREE transfers via PesoNet',channel='PESONet')
fact('mpl','Loan amount','PHP10,000–400,000; subject to credit evaluation','S5-0DEB0F8B2F57','P10,000 to P400,000')
fact('mpl','Eligibility requirements','21–65; Filipino resident; upgraded account; selected early-access users','S5-0DEB0F8B2F57','21 to 65')
rate('mpl',0.83,'S5-0DEB0F8B2F57','0.83%',basis='MONTHLY_ADD_ON_PERCENT',application='LOAN_PRINCIPAL',condition='As low as; personalized approval')
rate('mpl',1.4,'S5-0DEB0F8B2F57','1.40%',basis='MONTHLY_EFFECTIVE_PERCENT',application='PUBLISHED_LOAN_EIR',condition='Published monthly EIR for advertised offer; not annual')
fact('mec','Credit limit','PHP200–50,000; personalized selected-user offer','S5-67BCFF4610C3','Php200')
fact('mec','Eligibility requirements','21–65; actively used and upgraded verified Maya account; early-access evaluation','S5-67BCFF4610C3','21 years')
fee('mec','Service fee',3.99,'S5-67BCFF4610C3','as low as 3.99%',unit='PERCENT_USED_CREDIT',condition='As low as; not an annual interest rate; personalized, DST additional')
fact('mfl','Loan amount','Credit line up to PHP2 million, subject to offer','S5-ABC4326E8386','P2,000,000')
fact('mfl','Eligibility requirements','Business merchant credit assessment; eligibility tool requires PHP25,000 monthly Maya sales and three months activity','S5-ABC4326E8386','₱25,000')
fee('mfl','Admin fee',1,'S5-ABC4326E8386','one-time 1% admin',unit='PERCENT_LOAN_DRAW',condition='DST additional; personalized monthly service charge, remaining service fees still due on early payoff')
fee('mfl','Late payment',0.17,'S5-ABC4326E8386','0.17%',unit='PERCENT_OVERDUE_PRINCIPAL_PER_DAY')
fact('mss','Loan terms','Selected Samsung SKUs, PHP5,000–35,000, 3/6/9 months; current campaign duration not disclosed','S5-1FA7F3D63185','PHP 5,000 to PHP 35,000',status='UNDATED_CONDITIONAL_OFFER_RECONFIRM')
rate('mss',0,'S5-1FA7F3D63185','0%','OFFER_PERCENT_UNSPECIFIED_PERIOD',kind='MERCHANT_OFFER',status='UNDATED_CONDITIONAL_OFFER_RECONFIRM',condition='Selected-user Samsung installment offer, 3/6/9 months')
fee('mss','Processing',0,'S5-1FA7F3D63185','no processing',status='UNDATED_CONDITIONAL_OFFER_RECONFIRM')
fact('msl','Loan terms','Selected users, PHP1,000–5,000, three monthly installments; limited-time validity undisclosed','S5-CB4A05FC4488','PHP 1,000 to PHP 5,000',status='UNDATED_CONDITIONAL_OFFER_RECONFIRM')
rate('msl',1.99,'S5-CB4A05FC4488','1.99% - 3.99%',basis='INTEREST_PERCENT_PERIOD_NOT_DISCLOSED',kind='MERCHANT_OFFER_RANGE_MIN',status='NOT_VERIFIED_RATE_PERIOD',condition='Published range 1.99–3.99%; no annual/monthly assumption')
rate('msl',3.99,'S5-CB4A05FC4488','1.99% - 3.99%',basis='INTEREST_PERCENT_PERIOD_NOT_DISCLOSED',kind='MERCHANT_OFFER_RANGE_MAX',status='NOT_VERIFIED_RATE_PERIOD',condition='Published range endpoint')
for k in ['ms','mtd','mpg','mbd','mec','mpl','mfl','mss','msl']:
 service(k,P[k]['Category'],P[k]['Source_ID'],locator=P[k]['Evidence_Locator'],status=P[k]['Availability_Status'])
conflict('SB-045','TD boosted rates','Hero: 5.5/6/5.75% at 3/6/12 months; body/FAQ: up to5.50%. Both claim Oct1,2026 applicability.','Keep all candidates; no boosted TD rate enters current regular view.',['S5-1AADDAF59192'])
conflict('SB-045','Savings InstaPay fee','Savings page PHP15 vs TD page shared transfer copy PHP10; linked help renders Loading/CSS error.','Keep PHP15 and alternative PHP10 with conflict flag; verify app fee before import.',['S5-45FF198AF1E5','S5-1AADDAF59192','S5-1F0566FEB784'])
fee('ms','Outgoing InstaPay',10,'S5-1AADDAF59192','₱10 fee',channel='InstaPay',status='CONFLICT_REQUIRES_CONFIRMATION',condition='Alternative shared transfer copy, not confirmed Savings fee')
conflict('SB-045','Personal Goals rates/cap','Generic page/Annex retain older4%/1M and Sep2025 wording; bank TieredPersonalGoals link resolves to Oct-Dec2026 dated promo, marginal tiers to100k.','Use dated campaign only as promotional, not permanent regular8%. Retain older terms in evidence, reconcile base/after-promo rules.',['S5-371199A5958B','S5-FE1CDE7D0C09'])
conflict('SB-045','Savings base rate date','Original dataset says May1,2026; current official highinterest page says April1,2026, while calculator retains3.5% copy.','Keep observed3% base and disclosedApril1 source date; retain legacy unchanged, calculator conflict noted.',['S5-324BE2516455'])

# OFBank deposit products. Referrals to LANDBANK are not OFBank-originated digital loans.
for key,sid in [('ov','S5-260253888C0A'),('or','S5-CDDBC16357FD')]:
 rate(key,0.05,sid,'0.05',lo=500,condition='Minimum balance to earn interest PHP500')
 fact(key,'Minimum opening deposit','None required',sid,'No minimum initial',numeric=0,unit='PHP')
 fact(key,'Maintaining balance','None required',sid,'No maintaining',numeric=0,unit='PHP')
 fact(key,'Minimum balance to earn interest','PHP500',sid,'500',numeric=500,unit='PHP')
 fee(key,'Outgoing InstaPay',15,sid,'15.00',channel='InstaPay')
 fee(key,'Below ADB',0,sid,'ADB')
 fee(key,'Dormancy',0,sid,'Dormancy')
 fact(key,'Account opening requirements','Official onboarding: valid ID, active email/mobile; ID photo and selfie, customer information review','S5-6D8538F7A474','selfie')
 service(key,'Digital savings with debit card',sid,'savings account')
 service(key,'InstaPay/PESONet transfers',sid,'PESONet',notes='Sending fees apply; only InstaPay amount verified on product table')
fact('ov','Eligibility requirements','OF/OFW adults age18+, able to read/write, legal capacity, credible identification; FAQ also lists adult beneficiary Visa variant','S5-260253888C0A','At least 18')
fact('ov','Beneficiary variant','FAQ distinguishes adult beneficiary Visa account from OF/OFW Visa account; shared product-family record, not assumed identical eligibility','S5-6D8538F7A474','Beneficiaries')
fact('or','Eligibility requirements','OF/OFW beneficiaries age7 to below18','S5-CDDBC16357FD','7')
fact('oy','Eligibility requirements','Existing OFBank account holder who is OF, OFW or beneficiary','S5-95DDDF5FEA47','Existing')
for lo,hi,val in [(50000,499999.99,.05),(500000,999999.99,1),(1000000,2999999.99,2),(3000000,4999999.99,2.5),(5000000,6999999.99,3),(7000000,8999999.99,3.5),(9000000,9999999.99,3.75),(10000000,None,4)]:
 rate('oy',val,'S5-95DDDF5FEA47','Interest Rate',lo=lo,hi=hi,application='PUBLISHED_ADB_TIER_RECONFIRM_METHOD',condition='Published ADB bracket; do not infer minimum opening deposit from first interest tier')
fact('oy','Interest crediting','Calculated daily, credited monthly','S5-95DDDF5FEA47','daily')
fact('oy','Mobile features','Open through MBA after login; balances, history, transfers, bills and scheduled crediting','S5-95DDDF5FEA47','POST LOGIN')
for typ,val,needle in [('Below ADB',200,'200'),('Early close within30days',300,'300'),('Dormancy',30,'Php 30 per month')]:
 fee('oy',typ,val,'S5-95DDDF5FEA47',needle,unit='PHP_MONTHLY' if typ!='Early close within30days' else 'PHP_PER_CLOSURE')
service('oy','Premium savings','S5-95DDDF5FEA47','YaniSaver')
# Bank-level availability findings do not create fictitious loan or TD catalog products.
service('ov','Own digital loan','S5-7A7F4874DCDE','soon launch',status='PLANNED_NOT_CONFIRMED_ACTIVE',notes='Parent LANDBANK lending referrals are separately supplied products.')
service('ov','Mobile/internet banking','S5-5C58D9490F2E','Mobile')
fact('ov','Time deposit availability','No OFBank-owned TD offering established in reviewed official sources','S5-6D8538F7A474','account',status='NOT_VERIFIED_NOT_NEGATIVE_AVAILABILITY')
conflict('SB-046','Own loan availability','Multi-purpose-loan page says own loan will launch soon and refers customers to parent LANDBANK meanwhile.','No active OFBank digital loan product fabricated; preserve referral/planned status.',['S5-7A7F4874DCDE','S5-47A5D5C49D27'])

# Tonik: August2026 rate table supersedes February2026 campaign FAQ.
for key,val in [('ta',.1),('ts',3.25),('tg',3.25)]:
 rate(key,val,'S5-5B3B17457691','0.1%' if key=='ta' else '3.25%',condition='Group Stash base when contributor condition not satisfied' if key=='tg' else '')
rate('tg',3.75,'S5-5B3B17457691','3.75%',kind='CONDITIONAL_UPLIFT_TOTAL',status='CONDITIONAL_ONGOING_RECONFIRM',condition='Owner plus at least two contributors, not unconditional base3.75%')
for tenor,val in [(6,4),(9,3.5),(12,3.5),(18,3.5),(24,3.5)]:
 rate('ttd',val,'S5-5B3B17457691','August 24, 2026',tenor=f'{tenor} months',cap=100000,effective='2026-08-24',condition='New/renewed bookings; existing contracted deposits retain booking rate')
 rate('ttd',1,'S5-5B3B17457691','10,000',tenor=f'{tenor} months',kind='CONDITIONAL_BONUS_INCREMENT',status='CONDITIONAL_ONGOING_RECONFIRM',
 effective='2026-08-24',condition='Additional percentage point p.a. at maturity only if MAIN Tonik account ADB PHP10,000 every month throughout tenor; do not add twice')
rate('ttd',6,'S5-B1B9B8A0772B','February 14, 2026',tenor='6 months',effective='2026-02-14',kind='HISTORICAL',status='SUPERSEDED',condition='Older FAQ; not current booking rate after Aug24')
fact('ttd','Minimum opening deposit','PHP5,000','S5-DEB0F7219C96','5,000',numeric=5000,unit='PHP')
fact('ttd','Maximum placement','PHP100,000 per TD; up to five TDs','S5-DEB0F7219C96','100,000',numeric=100000,unit='PHP_PER_TD')
fact('ttd','Account opening requirements','Fund from existing Tonik account in app; select term and confirm placement','S5-DEB0F7219C96','Tonik account')
fact('ta','Maintaining balance','No minimum maintaining balance; no account maintenance charge','S5-DEB0F7219C96','maintaining',numeric=0,unit='PHP')
for key in ['ts','tg']:
 fact(key,'Minimum opening deposit','No minimum savings amount for Stashes','S5-DEB0F7219C96','No minimum amount',numeric=0,unit='PHP')
 fact(key,'Maintaining balance','No Stash maintaining balance requirement','S5-DEB0F7219C96','maintaining',numeric=0,unit='PHP')
for typ,val,needle,ch in [('Outgoing InstaPay',8,'8','InstaPay'),('Outgoing PESONet',8,'8','PESONet'),('Intrabank transfer',0,'FREE','Tonik'),('Debit card issuance/replacement',300,'300','Card')]:
 fee('ta',typ,val,'S5-A5571FEF1588',needle,channel=ch)
for typ in ['Below ADB','Dormancy','Account closure','Account maintenance']:
 fee('ta',typ,0,'S5-A5571FEF1588','Waived',condition='Published waived-fee table; bank may revise schedule')
fact('ta','Mobile features','Main account, Stashes, group savings, time deposits, payments and loan management through Tonik app','S5-9F01A0ED69CF','Tonik')
fact('tcb','Loan amount','Up to PHP50,000;6/9/12 months','S5-A2FC6C33AEDC','50,000')
fact('tcb','Eligibility requirements','Filipino PH resident age23–58; Tonik account; TIN for employed/self-employed','S5-A2FC6C33AEDC','23')
fact('tcb','Documentary requirements','One valid ID; further checks/credit approval apply','S5-A2FC6C33AEDC','ID')
rate('tcb',4.2,'S5-A2FC6C33AEDC','4.20%',basis='MONTHLY_ADD_ON_PERCENT',application='LOAN_PRINCIPAL',condition='As low as; approval-specific')
fee('tcb','Early termination',0,'S5-A2FC6C33AEDC','termination')
fact('tsi','Loan amount','PHP5,000–50,000,3/6/9/12 months; partner merchant and approval required','S5-66A4FAAE6589','5,000')
fact('tsi','Eligibility requirements','Filipino adult age18+, employed resident, valid government ID; eligible partner-store/app purchase','S5-66A4FAAE6589','18')
fact('tsi','Downpayment','At least10%','S5-66A4FAAE6589','10%',numeric=10,unit='PERCENT_PURCHASE')
rate('tsi',4.5,'S5-66A4FAAE6589','4.5%',basis='PUBLISHED_MONTHLY_PERCENT',application='LOAN_CONTRACT',condition='Do not equate to annual savings/APR')
rate('tsi',54,'S5-66A4FAAE6589','54%',basis='PUBLISHED_ANNUAL_APR_PERCENT',application='LOAN_CONTRACT',condition='APR explicitly disclosed by bank, not analyst conversion')
fee('tsi','Processing',0,'S5-66A4FAAE6589','processing')
fee('tsi','Early termination',0,'S5-66A4FAAE6589','Want to pay earlier')
for key in ['ta','ts','tg','ttd','tcb','tsi']:
 service(key,P[key]['Category'],P[key]['Source_ID'],locator=P[key]['Evidence_Locator'])
conflict('SB-047','TD historical offer and early withdrawal','February6% FAQ remains accessible; current dated Aug24schedule4%+conditional1% or3.5%+conditional1%. Marketing also says early withdrawal1% while account rate table0.1%.','Use dated new-booking table; retain historical6% separately and confirm early-withdrawal contract.',['S5-5B3B17457691','S5-B1B9B8A0772B','S5-2966EF25AA53'])

# UnionDigital: public Next.js page payloads supply rates despite nearly empty static HTML.
for key,threshold,low,high,eff in [('us',5000000,3,3.25,'2026-02-25'),('ucs',100000000,1.75,2,'2026-08-13')]:
 rate(key,low,'S5-67CD59A6401A','Below P5 Million' if key=='us' else 'Below P100 Million',lo=.01,hi=threshold-.01,effective=eff,condition='End-of-day balance, credited monthly')
 rate(key,high,'S5-67CD59A6401A','Below P5 Million' if key=='us' else 'Below P100 Million',lo=threshold,effective=eff,condition='End-of-day balance, credited monthly')
for ri,(tenor,vals) in enumerate([('30–59 days',[3.15]*4),('60–89 days',[3.1,3.1,3.125,3.125]),('90–119 days',[3,3,3.1,3.1]),('120–179 days',[2.75,2.75,2.8,2.8])]):
 for j,(lo,hi) in enumerate([(1000,999999.99),(1000000,4999999.99),(5000000,9999999.99),(10000000,None)]):
  rate('utd',vals[j],'S5-67CD59A6401A',lo=lo,hi=hi,tenor=tenor,effective='2025-09-05',locator='$.props.pageProps.pageData.pageContents[1].tabsWithContent[1].body / table row'+str(ri+3)+' amount column'+str(j+2),condition='Individual customer placement; contract certificate controls')
for ri,(tenor,vals) in enumerate([('30–59 days',[2.3,2.35]),('60–89 days',[2.3,2.35]),('90–119 days',[2.5,2.55]),('120–179 days',[2.5,2.55])]):
 for j,(lo,hi) in enumerate([(10000000,99999999.99),(100000000,None)]):
  rate('uct',vals[j],'S5-67CD59A6401A',lo=lo,hi=hi,tenor=tenor,effective='2026-08-14',
  locator='$.props.pageProps.pageData.pageContents[2].tabsWithContent[1].body / table row'+str(ri+3)+' amount column'+str(j+2),condition='Corporate placement')
fact('us','Minimum opening deposit','None required','S5-2ED3B4D4EC7F','no required account opening',numeric=0,unit='PHP')
fact('us','Maintaining balance','None required','S5-2ED3B4D4EC7F','no required account opening',numeric=0,unit='PHP')
fact('us','Eligibility requirements','Filipino citizen18+; in Philippines, PH present/permanent address and mobile; not US person/FATCA subject','S5-2ED3B4D4EC7F','At least 18 years')
fact('us','Account opening requirements','Mobile verification, password and one valid ID in app','S5-2ED3B4D4EC7F','just one valid ID')
fact('utd','Minimum opening deposit','PHP1,000','S5-67CD59A6401A','Php 1,000',numeric=1000,unit='PHP')
fact('uct','Minimum opening deposit','Corporate published rate bands start PHP10 million; actual eligibility/placement contract needs confirmation','S5-67CD59A6401A','Php 10M',status='RATE_BAND_NOT_ASSUMED_OPENING_MINIMUM')
fee('us','Outgoing InstaPay',10,'S5-67CD59A6401A','P 10.00',channel='InstaPay',effective='2023-06-01',condition='Current public table; limited waivers may exist, confirm app')
fee('us','Outgoing PESONet',0,'S5-67CD59A6401A','Other banks and e-wallets PESONet FREE',channel='PESONet',effective='2023-06-01')
fee('us','Intrabank transfer',0,'S5-67CD59A6401A','Other UD Accounts')
fact('us','Mobile features','Transfers, bills, individual savings/TD, loan management; daily outflow limit PHP10 million is not interest cap','S5-67CD59A6401A','Total Daily Limit')
rate('ucl',7.5,'S5-67CD59A6401A','7.50% per month',basis='PUBLISHED_MONTHLY_PERCENT',application='LOAN_CONTRACT',condition='Do not label annual; bank does not specify add-on in this table')
rate('ul',29,'S5-67CD59A6401A','29% to 72%',basis='PUBLISHED_ANNUAL_PERCENT',application='LOAN_CONTRACT',condition='Range minimum, offer-specific; maximum72% separate record')
rate('ul',72,'S5-67CD59A6401A','29% to 72%',basis='PUBLISHED_ANNUAL_PERCENT',application='LOAN_CONTRACT',condition='Range maximum, offer-specific')
fact('ucl','Eligibility requirements','Active UD Save account holder; ongoing app activity and credit eligibility review','S5-2ED3B4D4EC7F','active UD Save account holder')
fact('ucl','Account opening requirements','Loan credited to UD Save; automatic-debit enrollment; personal disclosure statement controls','S5-2ED3B4D4EC7F','automatically enrolled')
fee('ucl','Processing cap',10,'S5-67CD59A6401A','shall not exceed ten percent',unit='MAX_PERCENT_APPROVED_LOAN',condition='Rate/fee page conflicts with separate FAQ tier schedule; confirm loan disclosure',status='CONFLICT_REQUIRES_CONFIRMATION')
fee('ucl','Late payment',3,'S5-67CD59A6401A','3% of total outstanding',unit='PERCENT_OUTSTANDING_DUE_PER_MONTH')
fee('ul','E-statement request',100,'S5-67CD59A6401A','E-Statement Request Fee')
fee('ul','Late payment',36,'S5-67CD59A6401A','36% per annum',unit='PERCENT_OUTSTANDING_DUE_PER_ANNUM')
fact('ul','Processing fee schedule','Published amount bands, fixed/percent whichever higher; generally10%, capPHP10,000, shorter loans may reach20%; exact disclosure controls','S5-67CD59A6401A','For shorter-term loans')
for key in ['us','utd','ucs','uct','ucl','ul']:
 service(key,P[key]['Category'],P[key]['Source_ID'],locator=P[key]['Evidence_Locator'],status=P[key]['Availability_Status'])
service('us','SSS Loan Lite platform','S5-2ED3B4D4EC7F','SSS Micro Loan',status='THIRD_PARTY_PROGRAM_BETA_ELIGIBILITY',notes='SSS program via UD platform, not automatically bank-originated loan; beta notice Aug10,2026')
conflict('SB-048','Integration status','Official advisory describes board-approved UnionBank integration plan subject to BSP and other approvals; channels said to operate as usual.','Retain bank identity and pending integration advisory; do not mark closed/merged.',['S5-67CD59A6401A'])
conflict('SB-048','Loan fees and waiver eligibility','Cash-loan rates page maximum10% processing vs different FAQ tier schedule; BSP Aug2026 bulletin includes UD in zero-InstaPay list while bank table listsPHP10.','Preserve scoped channel/date evidence; do not apply loan-repayment UPAY fees to deposit transfers; confirm current waiver/contract.',['S5-67CD59A6401A','S5-2ED3B4D4EC7F','S5-224725CF4FC1'])
conflict('SB-048','Savings naming','Current savings page UD Save Account; TD footnote says UbehSave.','Reuse original UD Save ID with explicit alias/source inconsistency; no second savings identity inferred.',['S5-38B4F5C4CC73','S5-67CD59A6401A'])

# UNO: product page tiers apply to the complete end-of-day savings balance.
for lo,hi,val in [(.01,4999.99,3),(5000,4999999.99,3.5),(5000000,None,1)]:
 rate('ns',val,'W5-UNO-SAV','Gross interest rate is applied to the total',basis='GROSS_ANNUAL_PERCENT',lo=lo,hi=hi,condition='Daily credit, total end-of-day savings balance; rate effective date not disclosed')
fact('ns','Minimum opening deposit','None required','W5-UNO-SAV','no initial deposit',numeric=0,unit='PHP')
fact('ns','Maintaining balance','None required','W5-UNO-SAV','no maintaining balance',numeric=0,unit='PHP')
fact('ns','Eligibility requirements','Resident Filipino citizen18+, PH address/mobile, email, one valid governmentID; not FATCA subject','W5-UNO-SAV','A resident citizen')
fact('ns','Account opening requirements','App onboarding, one accepted ID and selfie/KYC; virtual card activation separately needsPHP500','W5-UNO-SAV','One (1) valid government')
fact('ns','Virtual card activation deposit','PHP500; effective July5,2026; not minimum account opening deposit','W5-UNO-SAV','Effective July 5, 2026',numeric=500,unit='PHP_CARD_ACTIVATION',effective='2026-07-05')
fact('ns','Mobile features','Savings, TD, send money QRPh/InstaPay/PESONet, bills and card access; cash-in/Get Cash suspension separately recorded','W5-UNO-SAV','QRPH')
for key,terms in [('ntb',[(5,'3–5 months'),(5.25,'6–11 months'),(5.5,'12 months')]),('nte',[(5.25,'12 months'),(5.5,'24 months')])]:
 for val,tenor in terms:
  rate(key,val,'W5-UNO-TD',f'{val:.2f}%',basis='GROSS_ANNUAL_PERCENT',tenor=tenor,condition='Gross p.a.; booking offer/certificate controls. Maximum placement conflict kept separate.')
 fact(key,'Minimum opening deposit','PHP5,000','W5-UNO-TD','5,000',numeric=5000,unit='PHP')
 fact(key,'Maximum placement','Product page/calculator reachesPHP1M vs FAQPHP500k; five bookings; actual accepted ceiling unresolved','W5-UNO-TD','1,000,000',status='CONFLICT_REQUIRES_CONFIRMATION')
 fact(key,'Account opening requirements','Existing UNOready account funds in-app TD placement','W5-UNO-TD','#UNOready')
fact('nte','Interest crediting','Monthly payout to UNOready; principal at maturity','W5-UNO-TD','monthly')
fee('ns','Outgoing InstaPay',5,'W5-UNO-FAQ','PHP 5.00',channel='InstaPay',status='CONFLICT_REQUIRES_CONFIRMATION',condition='Undated current FAQ vs March2025 PDFPHP8')
fee('ns','Outgoing InstaPay',8,'S5-07AC88D3ABF7',channel='InstaPay',status='HISTORICAL_SCHEDULE_CONFLICT',effective='2025-03-03',locator='PDF page1 / Send Money table',condition='Dated schedule disagrees with FAQPHP5; not selected as current')
fee('ns','Outgoing PESONet',0,'W5-UNO-FAQ','PESONet  | FREE',channel='PESONet')
fee('ns','Intrabank transfer',0,'W5-UNO-FAQ','Intrabank  | FREE')
for typ,val,needle in [('Physical debit card issuance/replacement',300,'300'),('Virtual card replacement',50,'50')]:
 fee('ns',typ,val,'W5-UNO-SAV',needle,effective='2026-07-05',condition='Card section only; not rate effective date')
rate('ns',1,'W5-UNO-BONUS','October 11 to 31, 2026',kind='PROMOTIONAL_BONUS_INCREMENT',status='EXPIRED',
 start='2026-10-11',end='2026-10-31',condition='One percentage point p.a. on eligible combined savings+TD daily balances, without double counting transfers; not current regular rate')
fact('nl','Loan amount','PHP15,000–250,000;6–36 months','W5-UNO-LOAN','PHP 15,000 to PHP 250,000')
fact('nl','Eligibility requirements','Filipino21+, no older than65 at maturity; accepted residence/work location; gross incomePHP20k/month; employed6months or self-employed2years','W5-UNO-LOAN','At least 21')
fact('nl','Documentary requirements','Valid ID and income/credit evidence per employment status; selfie/liveness; personal/employment declarations','W5-UNO-LOAN','Employed Requirements')
rate('nl',1.79,'W5-UNO-LOAN','1.79%',basis='MONTHLY_ADD_ON_PERCENT',application='LOAN_PRINCIPAL',condition='As low as; subject to credit approval')
for tenor,apr,eir in [(6,35.94,57.22),(12,37.54,52.87),(18,37.45,50.32),(24,36.98,48.38),(36,35.78,45.42)]:
 for val,basis in [(apr,'PUBLISHED_ANNUAL_APR_PERCENT'),(eir,'PUBLISHED_ANNUAL_EIR_PERCENT')]:
  rate('nl',val,'W5-UNO-LOAN','APR (P.A)',basis=basis,tenor=f'{tenor} months',application='ILLUSTRATIVE_LOAN',kind='ILLUSTRATION',status='ILLUSTRATIVE_NOT_UNIVERSAL_OFFER',condition='Published PHP100,000 loan and PHP3,000 processing-fee illustration; page example repayment arithmetic inconsistent, do not recompute offers')
fee('nl','Processing',3,'W5-UNO-LOAN','Processing Fee – 3%',unit='PERCENT_LOAN',condition='Or PHP500 whichever higher, deducted from proceeds')
fee('nl','Late payment',5,'W5-UNO-LOAN','Late Payment Fee – 5%',unit='PERCENT_UNPAID_INSTALLMENT',condition='Or PHP500 whichever higher')
fee('nl','Pretermination',3,'W5-UNO-LOAN','Loan Pre-termination',unit='PERCENT_UNBILLED',condition='Or PHP300 whichever higher; timing rules in contract, page distinguishes loans over/under30days')
fee('nl','Documentary stamp tax',1.5,'W5-UNO-LOAN','PHP 1.50 for every PHP 200',unit='PHP_PER_200_OR_FRACTION',condition='When applicable, deducted before release')
for key in ['ns','ntb','nte','nl']:
 service(key,P[key]['Category'],P[key]['Source_ID'],locator=P[key]['Evidence_Locator'])
for kind in ['Add Money In-App and Over-the-Counter','Get Cash']:
 service('ns',kind,'W5-UNO-SAV','temporarily unavailable',status='TEMPORARILY_UNAVAILABLE',notes='Do not infer availability from older no-fees advertising/PDF schedule')
service('ns','External funding via QRPh/InstaPay/PESONet','W5-UNO-SAV','you can still transfer',notes='Sender bank fees may apply')
conflict('SB-049','TD placement ceiling','Current product calculator/page references1M while FAQ states500k per deposit.','Retain both, no verified maximum imported until bank confirms.',['W5-UNO-TD','W5-UNO-FAQ'])
conflict('SB-049','InstaPay fee','Current undated FAQPHP5 vs official March3,2025 schedulePHP8; fees page times out.','Keep fee candidates flagged; PESONetfree supported by both.',['W5-UNO-FAQ','S5-07AC88D3ABF7'])
conflict('SB-049','Loan illustrations','Page monthly add-on example lists inconsistent repayment figures; APR/EIR table expressly illustrative.','Do not use examples as personalized amortization calculator; preserve published bases separately.',['W5-UNO-LOAN'])
conflict('SB-049','Old promotion','1percentage-point bonus applies Oct11–31,2026 only; posting deadlineNov15.','Expired, excluded from regular/current-rate candidates.',['W5-UNO-BONUS'])
conflict('BSP','Digital-bank count','Aug2026 bulletin says6authorized banks but enumerates7; Oct2026 RTGS table lists7 including MariBank with rural legal-name parenthetical.','Fixed canonical six investigated; no national-count/extra bank-master changes inferred.',['S5-224725CF4FC1','S5-32E830DE96A4'])

# Additional onboarding and campaign evidence obtained from official linked pages.
fact('ta','Eligibility requirements','Filipino18+; PH residence, email, active PH mobile; not US FATCA classified','S5-6FB1CF7E0DAE','At least 18 years')
fact('ta','Account opening requirements','App face scan and verification; valid government ID for full access; no-ID limited account separately constrained','S5-6FB1CF7E0DAE','valid government-issued ID')
fact('ta','Limited KYC account','FAQ permits skipping ID with PHP50k balance/PHP100k aggregate credit limit and12month validity; not full-access eligibility','S5-6FB1CF7E0DAE','12-month validity')
fact('ms','Maintaining balance','Marketing states no minimum balance; general terms reserve ADB requirements and fees','S5-45FF198AF1E5','no minimum balance',status='TERMS_REQUIRE_CONFIRMATION')
rate('ms',1,'S5-6781783DFB9B','1% Savings Interest Boost',kind='PROMOTIONAL_BONUS_INCREMENT',cap=100000,
 status='CONFLICT_REQUIRES_CONFIRMATION',start='2026-11-01',end='2026-11-30',
 condition='Targeted notification, approval, acceptance and loan disbursement required; page says3month boost, but required SMS quotesOct31deadline; confirm recipient-specific validity. Not regular interest.')
conflict('SB-045','Loan-linked savings campaign','Highinterest page link labels2months; Nov2026 campaign states3months but required notification quotesOct31deadline.','Preserve bonus and conflicting periods; not assumed currently available to all users.',['S5-324BE2516455','S5-6781783DFB9B'])
for key in ['ov','or']:
 fee(key,'Outgoing InstaPay',0,'S5-224725CF4FC1',channel='InstaPay',status='REGULATOR_SUMMARY_WAIVER_CONDITIONS_UNDISCLOSED',effective='2026-08-31',locator='PDF page15 / zero-peso InstaPay fee institutions / Overseas Filipino Bank',condition='Regulatory summary does not establish current channel/eligibility waiver mechanics; product page saysPHP15')
for f in fees:
 if f['Bank_ID']=='SB-046' and f['Fee_Type']=='Outgoing InstaPay' and f['Value']==15:
  f['Verification_Status']='CONFLICT_REQUIRES_CONFIRMATION'
  f['Conditions']='Product tablePHP15; BSPAug2026zero-fee summary also listsOFBank, exact waiver scope/current fee unresolved'
conflict('SB-046','InstaPay waiver scope','OFBank product tables listPHP15 while BSPAug2026summary listsOFBank among zero-InstaPay institutions.','Preserve both as channel/eligibility/date-dependent candidates; request current fee/waiver confirmation.',['S5-260253888C0A','S5-CDDBC16357FD','S5-224725CF4FC1'])
# Evidence locators for numeric table cells must point to their actual scope.
for f in fees:
 if f['Source_ID']=='S5-A5571FEF1588':
  f['Evidence_Locator']='Content C22–85 / Withdrawal Channels or Account Related Charges table; '+f['Fee_Type']
for r in rates:
 if r['Source_ID']=='S5-5B3B17457691':
  r['Evidence_Locator']='Archived official Deposit Interest Rates table / '+P[next(k for k,p in P.items() if p['Product_ID']==r['Product_ID'])]['Official_Product_Name']+((' / '+r['Tenor']) if r['Tenor'] else '')
# A waived fee does not prove a zero contractual minimum balance.
for f in facts:
 if f['Product_ID']==P['ta']['Product_ID'] and f['Field']=='Maintaining balance':
  f.update(Value='No account maintenance fee; numeric maintaining-balance requirement not established in reviewed account FAQ',
           Numeric_Value=None,Unit=None,Verification_Status='NOT_VERIFIED_BALANCE_FEE_DISTINCTION')
# Regulatory identity evidence; direct archived source content, not search snippets.
pdic=read(RAW/'S5-693FA8DCD017_pages.json')[0]['Text']
rtgs=read(RAW/'S5-32E830DE96A4_pages.json')[6]['Text']
bankrows=[]
for b in banks:
 bid=b['Bank ID']
 name=b['Official Bank Name']
 needle={'SB-044':'GOTYME BANK CORPORATION','SB-045':'MAYA BANK, INC.',
 'SB-046':'OVERSEAS FILIPINO BANK, INC.','SB-047':'TONIK DIGITAL BANK, INC.',
 'SB-048':'UNIONDIGITAL BANK, INC.','SB-049':'UNOBANK, INC.'}[bid]
 assert needle in rtgs
 bankrows.append({'Bank_ID':bid,'Canonical_Bank_Name':name,'Canonical_Classification':b.get('Bank Type'),
 'BSP_Listed_Name':needle,'Match_Method':'Exact legal name after case/punctuation/line-break normalization; explicit alias for Union Digital',
 'BSP_Classification':'Digital Banks (RTGS participant table)','Operating_Status':'Listed operational participant as of2026-10-31; official product information observed2026-11-29',
 'Status_Limit':'Participant listing and bank publications do not prove uninterrupted channel availability or independently supply a fresh license certificate.',
 'Regulatory_As_Of':'2026-10-31','Classification_Source_ID':'S5-32E830DE96A4','Classification_Page':'PDF7; cover datePDF1',
 'Authorization_Source_ID':'S5-224725CF4FC1','Authorization_Page':'PDF17; cover dataasofAug2026; count/list discrepancy noted',
 'PDIC_Source_ID':'S5-693FA8DCD017','PDIC_As_Of':'2026-04-15','PDIC_Page':1,
 'Access_Date':DATE,'Advisory':'Proposed UnionBank integration subject to BSP/other approvals; no immediate service impact stated' if bid=='SB-048' else 'No closure inferred from inaccessible page or missing payment-rail listing',
 'Wallet_Distinction':'Maya Bank Inc. is bank; Maya Philippines Inc. is separate EMI-NBFI' if bid=='SB-045' else 'Bank identity independently matched; distribution apps/wallets are not separate digital-bank identities'})

# Product mapping decisions are explicit; old aggregate products remain reference-only.
mapping=[]
for l in legacy:
 same=[p for p in products if p['Product_ID']==l['Unique Product ID']]
 mapping.append({'Original_Product_ID':l['Unique Product ID'],'Bank_ID':l['Bank ID'],'Original_Name':l['Official Product Name'],
 'Phase5_Product_ID':same[0]['Product_ID'] if same else None,
 'Decision':'REUSE_SAME_PRODUCT_ID_OFFICIAL_ALIAS' if same else 'RETAIN_ORIGINAL_REFERENCE_ONLY_DO_NOT_OVERWRITE',
 'Notes':'Aggregate original record split into distinct current products or rename not proved' if not same else 'Original row preserved; Phase5 evidence is a separate revision candidate'})
for p in products:
 if not any(x['Unique Product ID']==p['Product_ID'] for x in legacy):
  mapping.append({'Original_Product_ID':None,'Bank_ID':p['Bank_ID'],'Original_Name':None,'Phase5_Product_ID':p['Product_ID'],
  'Decision':'NEW_RESERVED_PRODUCT_ID','Notes':p['Official_Product_Name']})

# Matrix: evidence capture is not a claim of complete banking information.
requirements=[
 ('Digital savings accounts',lambda b:any(p['Bank_ID']==b and 'savings' in p['Category'].lower() for p in products)),
 ('Time deposits',lambda b:any(p['Bank_ID']==b and 'time deposit' in p['Category'].lower() for p in products)),
 ('Regular interest rates',lambda b:any(r['Bank_ID']==b and r['Current_Regular_Candidate'] for r in rates)),
 ('Promotional savings rates',lambda b:any(r['Bank_ID']==b and ('PROMO' in r['Rate_Kind'] or 'BONUS' in r['Rate_Kind']) for r in rates)),
 ('Interest tiers',lambda b:any(r['Bank_ID']==b and (r['Balance_From'] is not None or r['Tenor']) for r in rates)),
 ('Maximum eligible balances',lambda b:any(f['Bank_ID']==b and ('Maximum' in f['Field']) for f in facts)),
 ('Minimum opening deposits',lambda b:any(f['Bank_ID']==b and f['Field']=='Minimum opening deposit' for f in facts)),
 ('Maintaining balances',lambda b:any(f['Bank_ID']==b and f['Field']=='Maintaining balance' for f in facts)),
 ('Transaction/InstaPay/PESONet fees',lambda b:any(f['Bank_ID']==b and f['Channel'] in ['InstaPay','PESONet'] for f in fees)),
 ('Account opening requirements',lambda b:any(f['Bank_ID']==b and f['Field']=='Account opening requirements' for f in facts)),
 ('Eligibility requirements',lambda b:any(f['Bank_ID']==b and 'Eligibility' in f['Field'] for f in facts)),
 ('Digital loan products',lambda b:any(p['Bank_ID']==b and any(t in p['Category'].lower() for t in ['loan','credit']) for p in products)),
 ('Mobile banking features',lambda b:any(f['Bank_ID']==b and f['Field']=='Mobile features' for f in facts)),
 ('Promotional conditions',lambda b:any(r['Bank_ID']==b and r['Rate_Kind']!='REGULAR' and r['Conditions'] for r in rates)),
 ('Product/rate effective dates',lambda b:any(r['Bank_ID']==b and r['Effective_Date'] for r in rates))]
coverage=[]
for b in bankrows:
 for req,fun in requirements:
  ok=fun(b['Bank_ID'])
  coverage.append({'Bank_ID':b['Bank_ID'],'Requirement':req,
  'Capture_Status':'EVIDENCE_CAPTURED_MAY_BE_CONDITIONAL_OR_CONFLICTED' if ok else 'NOT_ESTABLISHED_IN_REVIEWED_SOURCES',
  'Gap_Action':'Read record-level status; reconcile conflicts before any import' if ok else 'Request official current schedule/terms; do not invent or infer nonavailability'})
# Explicit missing product-level fields. Blank numeric/date fields mean unknown, not zero.
gaps=[]
deposit_fields=['Minimum opening deposit','Maintaining balance','Maximum eligible balance','Account opening requirements','Eligibility requirements']
loan_fields=['Loan amount','Eligibility requirements','Documentary requirements']
for p in products:
 fs={f['Field'] for f in facts if f['Product_ID']==p['Product_ID'] and f['Verification_Status']=='OFFICIAL_PUBLISHED'}
 wanted=loan_fields if any(t in p['Category'].lower() for t in ['loan','credit']) else deposit_fields
 for field in wanted:
  if field not in fs:
   related=[f for f in facts if f['Product_ID']==p['Product_ID'] and f['Field']==field]
   gaps.append({'Gap_ID':hid('G5-',p['Product_ID'],field),'Bank_ID':p['Bank_ID'],'Product_ID':p['Product_ID'],'Field':field,
   'Status':related[0]['Verification_Status'] if related else 'NOT_ESTABLISHED_IN_REVIEWED_SOURCES',
   'Action':'Review conditional/conflicted fact and request bank confirmation' if related else 'Obtain product-specific official terms; parent-account eligibility not inherited automatically',
   'Priority':'High' if field in ['Maximum eligible balance','Eligibility requirements'] else 'Medium','Suggested_Official_URL':p['Source_URL']})
 for field in ['Product effective date']:
  gaps.append({'Gap_ID':hid('G5-',p['Product_ID'],field),'Bank_ID':p['Bank_ID'],'Product_ID':p['Product_ID'],'Field':field,
  'Status':'NOT_PUBLICLY_DISCLOSED','Action':'Request product effective date; do not substitute web access/upload date or a card/rate date','Priority':'Medium','Suggested_Official_URL':p['Source_URL']})

# Preserve all extracted HTML tables, including older/conflicting schedules, as raw evidence.
published=[]
for file in sorted(RAW.glob('*_tables.json')):
 sid=file.name.split('_tables')[0]
 data=read(file)
 # Store raw row arrays, not inferred merged-cell associations.
 for ti,t in enumerate(data):
  published.append({'Source_ID':sid,'Evidence_Locator':file.relative_to(ROOT).as_posix()+f' / table[{ti}]',
  'Table_JSON':json.dumps(t,ensure_ascii=False),'Interpretation':'RAW_EVIDENCE_NOT_CURRENT_VALIDATED_RECORD'})
for file in sorted(RAW.glob('*_embedded.json')):
 sid=file.name.split('_embedded')[0];d=read(file)
 def walk_tables(x,path='$'):
  if isinstance(x,dict):
   for k,v in x.items():walk_tables(v,path+'.'+k)
  elif isinstance(x,list):
   for i,v in enumerate(x):walk_tables(v,path+f'[{i}]')
  elif isinstance(x,str) and '<table' in x.lower():
   soup=BeautifulSoup(x,'html.parser')
   for ti,t in enumerate(soup.find_all('table')):
    rows=[[c.get_text(' ',strip=True) for c in row.find_all(['td','th'])] for row in t.find_all('tr')]
    published.append({'Source_ID':sid,'Evidence_Locator':path+f' / table[{ti}]','Table_JSON':json.dumps(rows,ensure_ascii=False),'Interpretation':'RAW_EVIDENCE_PRESERVE_SPANS_IN_ORIGINAL_HTML'})
 # Restrict to pageData to avoid unrelated navigation/sidebar content.
 walk_tables(d.get('props',{}).get('pageProps',{}).get('pageData'),'$.props.pageProps.pageData')

source_dates={'S5-32E830DE96A4':('2026-10-31','Cover PDF1; digital banksPDF7'),
'S5-224725CF4FC1':('2026-08','Cover dataasofAugust2026; internal dates vary'),
'S5-693FA8DCD017':('2026-04-15','Directory headerPDF1'),
'S5-70FF80512541':('2026-06-30','FCDU authority only; not standalone license proof'),
'S5-07AC88D3ABF7':('2025-03-03','Fee schedule asof date, not confirmed current')}
used={x['Source_ID'] for x in products+facts+rates+fees+services}
used.update(['S5-32E830DE96A4','S5-224725CF4FC1','S5-693FA8DCD017'])
source_rows=[]
for s in sources:
 sid=s['Source_ID'];date,reason=source_dates.get(sid,(None,'Not independently disclosed/established; see record-specific effective date'))
 source_rows.append({'Source_ID':sid,'Bank_ID':s.get('Bank_ID'),'Official_Source_URL':s.get('Public_Page_URL',s['Requested_URL']),
 'Request_URL':s['Requested_URL'],'Resolved_URL':s.get('Resolved_URL'),'HTTP_Status':s.get('HTTP_Status'),
 'Capture_Status':s['Status'],'Used_For_Curated_Record':sid in used,'Publication_Or_AsOf_Date':date,'Date_Notes':reason,
 'Access_Date':s.get('Access_Date',DATE),'Access_Timezone':'Asia/Taipei','HTTP_Last_Modified':s.get('HTTP_Last_Modified'),
 'Evidence_Mode':s.get('Evidence_Mode',s.get('Method','DIRECT_PUBLIC_GET')),
 'Request_Body':json.dumps(s.get('Request_Body'),ensure_ascii=False) if s.get('Request_Body') else None,
 'Archived_File':s.get('File'),'Bytes':s.get('Bytes'),'SHA256':s.get('SHA256'),
 'Verification_Limit':'HTTP200 may be shell/JS or historical; capture status is not claim verification. Numeric dates retained only where supported.'})
current=[r for r in rates if r['Current_Regular_Candidate']]
promotions=[r for r in rates if r['Rate_Kind']!='REGULAR']
summary=[{'Bank_ID':b['Bank_ID'],'Bank_Name':b['Canonical_Bank_Name'],'Product_Count':sum(p['Bank_ID']==b['Bank_ID'] for p in products),
'Rate_Count':sum(r['Bank_ID']==b['Bank_ID'] for r in rates),'Fee_Count':sum(r['Bank_ID']==b['Bank_ID'] for r in fees),
'Requirement_Cells_Captured':sum(c['Bank_ID']==b['Bank_ID'] and c['Capture_Status'].startswith('EVIDENCE') for c in coverage),
'Requirement_Denominator':len(requirements),'Capture_Not_Completeness':'Includes historical, conditional and conflicted evidence; not a verification score'} for b in bankrows]
readme=[
 {'Item':'Scope','Meaning':'Phase5 only: six canonical digital-bank identities SB-044–SB-049, reviewed2026-11-29 Asia/Taipei. No DB/app changes or import.'},
 {'Item':'Current_Regular_Candidates','Meaning':'Official unexpired regular numeric records observed on public pages; a research candidate view, not assurance rates remain offered. Dates may be undisclosed. Read product/channel/term/conditions.'},
 {'Item':'Promotions_And_History','Meaning':'Never mix promotional totals, bonus increments, examples, expired/superseded values with ordinary regular rates. Do not add advertised total tiers.'},
 {'Item':'Tier semantics','Meaning':'UNOready whole end-of-day balance; Maya Goals campaign marginal portions. OFBank YaniSaver ADB brackets need method confirmation. TD balance/tenor tiers are booking-specific.'},
 {'Item':'Null values','Meaning':'Blank numeric/date fields mean not established/not disclosed, never zero. Zero is populated only for an explicit no-minimum/no-fee claim.'},
 {'Item':'Product date','Meaning':'No product launch/effective date inferred from rate/card/fee dates, website dates or PDF upload paths. Effective dates are record-specific.'},
 {'Item':'Source evidence','Meaning':'Local archives/SHA256 and locator accompany claims; structured JSON locators reference original public payload. Browser-excerpt bundles are partial evidence, not original HTML.'},
 {'Item':'National vs local','Meaning':'Digital/national availability does not prove Pangasinan branch availability, universal customer eligibility or uninterrupted service.'},
 {'Item':'Official limits','Meaning':'Wallets are distinct from banks. Parent LANDBANK referrals and SSS programs are not attributed as the digital bank own loan products.'},
 {'Item':'ID reservations','Meaning':'Prior Phase4 registry and original catalog IDs preserved; new product IDs allocated above PRD-0690. Aggregates and unproven renames remain legacy references.'},
 {'Item':'Tables evidence','Meaning':'Published_Tables are raw archived evidence. They can contain obsolete rows/merged-cell ambiguities and must not be imported as validated current offers.'},
 {'Item':'Conflicts and gaps','Meaning':'Conflicts and Product_Field_Gaps explicitly retain unresolved terms; absence of a located offer is not a declaration the bank does not offer it.'}]
tables={'Read_Me':readme,'Bank_Status':bankrows,'Bank_Summary':summary,'Products':products,'Product_Facts':facts,
'Regular_Rate_Candidates':current,'All_Rate_Records':rates,'Promotions_And_History':promotions,'Fee_Records':fees,'Service_Availability':services,
'Sources':source_rows,'Conflicts':conflicts,'Requirement_Coverage':coverage,'Product_Field_Gaps':gaps,'Product_ID_Mapping':mapping,
'Legacy_Product_References':legacy,'Published_Tables':published}
def write_csv(path,rows):
 if not rows:return
 keys=list(dict.fromkeys(k for r in rows for k in r))
 with path.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
for name,rows in tables.items():
 dump(CLEAN/(name+'.json'),rows)
 if name not in ['Published_Tables','Legacy_Product_References']:write_csv(CLEAN/(name+'.csv'),rows)
dump(CLEAN/'PRODUCT_ID_REGISTRY.json',registry)
dump(VER/'REGULAR_RATE_CANDIDATES.json',current)
dump(VER/'BANK_IDENTITY_VERIFICATION.json',bankrows)
dump(CLEAN/'PHASE05_MODEL.json',tables)

checks=[]
def check(name,ok,detail):
 checks.append({'Test':name,'Result':'PASS' if ok else 'FAIL','Detail':detail})
check('Exactly canonical six', {b['Bank_ID'] for b in bankrows}=={f'SB-0{i}' for i in range(44,50)},'SB-044–SB-049, no extra bank added')
check('BSP identity matches',all(b['BSP_Listed_Name'] in rtgs for b in bankrows),'All six literal legal names in archivedBSPPDF7')
check('PDIC independent matches',all(norm(b['BSP_Listed_Name'].split(',')[0]) in norm(pdic) for b in bankrows),'Directory asof15April2026')
check('No duplicate product IDs',len({p['Product_ID'] for p in products})==len(products),'Aggregates retained only as legacy')
check('No duplicate bank/product names',len({(p['Bank_ID'],norm(p['Official_Product_Name'])) for p in products})==len(products),'Distinct family/variants')
check('Prior ID registry preserved',all(registry.get(k)==v for k,v in prior_registry.items()),'Phase4 reservations unchanged in copied registry')
check('New IDs above prior maximum',all(int(p['Product_ID'].split('-')[1])>690 for p in products if not any(l['Unique Product ID']==p['Product_ID'] for l in legacy)),'Original IDs reused; new allocation>=691')
check('Canonical product FKs',all(x['Bank_ID'] in {b['Bank_ID'] for b in bankrows} for x in products+facts+rates+fees+services),'No orphan bank')
check('Product record FKs',all(x['Product_ID'] in {p['Product_ID'] for p in products} for x in facts+rates+fees+services),'All facts/rates/fees/services join catalog')
check('All sources and locators',all(x.get('Source_ID') in SM and x.get('Evidence_Locator') for x in products+facts+rates+fees+services),'Evidence references required')
for nm,rs,key in [('facts',facts,'Fact_ID'),('rates',rates,'Rate_ID'),('fees',fees,'Fee_ID'),('services',services,'Service_ID')]:
 check('Unique '+nm+' IDs',len({x[key] for x in rs})==len(rs),key)
check('Source archive SHA256',all((ROOT/s['File']).exists() and sha(ROOT/s['File'])==s['SHA256'] for s in sources if s.get('File') and s.get('SHA256')),'Full direct archives and partial browser bundles verified')
check('No expired promo in regular view',all(r['Rate_Kind']=='REGULAR' and not r['Promo_End'] for r in current),'UNOOct31expiry excluded')
check('No unresolved rates in regular view',all(r['Verification_Status']=='OFFICIAL_PUBLISHED' for r in current),'Conflicted boostedMaya/illustrations/conditional bonus excluded')
check('No annual/monthly conflation',all(r['Rate_Basis'].startswith('MONTHLY') for r in rates if r['Product_ID']==P['mpl']['Product_ID']),'Maya0.83monthlyadd-on and1.4monthlyEIR')
check('UNO whole balance tiers',all(r['Tier_Application']=='WHOLE_ELIGIBLE_BALANCE' for r in current if r['Product_ID']==P['ns']['Product_ID']),'3/3.5/1% tier selection applies entire balance')
check('Maya Goals marginal dated promo',all(r['Tier_Application']=='MARGINAL_PORTION_ONLY' and r['Promo_End']=='2026-12-31' and not r['Current_Regular_Candidate'] for r in rates if r['Product_ID']==P['mpg']['Product_ID']),'4/4.5/5/6.5/8% per portion, not8% whole account')
check('Tonik supersession and bonus separation',all(r['Rate_Percent'] in [4,3.5] for r in current if r['Product_ID']==P['ttd']['Product_ID']),'Aug24base schedule only; conditional1pp not unconditional5%')
check('OFBank planned loan preserved',any(s['Bank_ID']=='SB-046' and s['Availability_Status']=='PLANNED_NOT_CONFIRMED_ACTIVE' for s in services),'No OFBank own-loan product invented')
check('UNO temporary suspensions preserved',sum(s['Availability_Status']=='TEMPORARILY_UNAVAILABLE' for s in services)==2,'Cash-in and GetCash')
check('UnionDigital pending integration', 'subject' in next(b['Advisory'] for b in bankrows if b['Bank_ID']=='SB-048'),'No completed merger/closure assertion')
check('Wallet and bank distinction','separate EMI' in next(b['Wallet_Distinction'] for b in bankrows if b['Bank_ID']=='SB-045'),'MayaBank vs MayaPhilippines; GCash not new bank')
baseline=read(OUT/'INPUT_BASELINE.json');integrity=[]
for file,old in baseline.items():
 p=ROOT/file;h=sha(p);integrity.append({'File':file,'Before_SHA256':old['SHA256'],'After_SHA256':h,'Result':'UNCHANGED' if h==old['SHA256'] else 'CHANGED'})
check('Protected input baseline',all(r['Result']=='UNCHANGED' for r in integrity),'Original workbook, canonical backup, Phase4registry/workbook/report')
tables['Input_Integrity']=integrity;dump(OUT/'INPUT_INTEGRITY_RESULTS.json',integrity)
dump(CLEAN/'PHASE05_MODEL.json',tables)

wb=Workbook();wb.remove(wb.active)
def excel_sheet(name,rows):
 ws=wb.create_sheet(name)
 keys=list(dict.fromkeys(k for r in rows for k in r)) if rows else ['Status']
 ws.append(keys)
 for r in rows:
  vals=[r.get(k) for k in keys]
  ws.append([v if not isinstance(v,(dict,list,tuple)) else json.dumps(v,ensure_ascii=False) for v in vals])
 # All copied text is literal, preventing workbook formula injection.
 for row in ws:
  for c in row:
   if isinstance(c.value,str):c.data_type='s'
   c.alignment=Alignment(vertical='top',wrap_text=True)
 for c in ws[1]:c.font=Font(color='FFFFFF',bold=True);c.fill=PatternFill('solid',fgColor='153E75')
 ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
 for i,k in enumerate(keys,1):ws.column_dimensions[ws.cell(1,i).column_letter].width=20 if k.endswith('_ID') else min(65,max(22,len(k)+4))
 for i in range(2,ws.max_row+1):ws.row_dimensions[i].height=44
 return ws
for nm,rs in tables.items():excel_sheet(nm,rs)
xf=OUT/'PHASE_05_DIGITAL_BANKS.xlsx'
wb.save(xf)
with zipfile.ZipFile(xf) as z:check('Workbook ZIP CRC',z.testzip() is None,'All XLSX members readable')
rv=load_workbook(xf,read_only=True,data_only=False)
check('Workbook row counts',all(rv[nm].max_row==len(rs)+1 for nm,rs in tables.items()),'Every output table read back')
check('Workbook contains no formulas',all(c.data_type!='f' for sh in rv for row in sh for c in row),'Literal source text only, no macros/external links')
rv.close()
excel_sheet('Validation_Results',checks)
wb.save(xf);wb.close()
dump(OUT/'VALIDATION_RESULTS.json',checks);write_csv(OUT/'VALIDATION_RESULTS.csv',checks)
dump(OUT/'RECORD_COUNTS.json',{k:len(v) for k,v in tables.items()})
assert all(x['Result']=='PASS' for x in checks),[x for x in checks if x['Result']!='PASS']
report=f"""# Phase 05 — Digital Banks Dataset Research

Review date: **{DATE}, Asia/Taipei**. Phase5 research and deliverables complete; unresolved official-source conflicts and missing fields remain explicitly flagged. This is a separate research dataset, **not a live database import**.

## Deliverables and scope

- Workbook: [PHASE_05_DIGITAL_BANKS.xlsx](PHASE_05_DIGITAL_BANKS.xlsx)
- {len(bankrows)} canonical banks; {len(products)} distinct product records; {len(facts)} product facts; {len(rates)} rate records; {len(fees)} fee records; {len(services)} service records.
- {len(current)} regular-rate research candidates; other rates remain separately typed as promotions, conditional increments, historical records, conflicting candidates or illustrations.
- {len(conflicts)} conflict/qualification issues and {len(gaps)} missing or unresolved product-field/date items.
- {len(sources)} source capture/attempt records, including blocked sources, public help responses and clearly labelled partial browser evidence.
- All six bank IDs retained. Existing exact products retain their IDs. New IDs start abovePRD-0690; prior reservations retained in copied registry. Original aggregate products and unproved renames remain reference-only.

## Bank coverage

| Bank ID | Canonical bank | Products | Rates | Fees | Requirement cells with evidence |
|---|---|---:|---:|---:|---:|
"""
for s in summary:report+=f"| {s['Bank_ID']} | {s['Bank_Name']} | {s['Product_Count']} | {s['Rate_Count']} | {s['Fee_Count']} | {s['Requirement_Cells_Captured']}/{len(requirements)} |\n"
report+=f"""
Evidence capture is not field completeness or verification. A captured cell can contain an expired or conflicting claim. The workbook includes a complete {len(coverage)}-cell requirement matrix and product-specific missing-field register; unknowns are not filled with invented numbers. All six have catalog, rates, fees and source evidence; OFBank time deposits and its own active digital loans were not established.

## BSP identity, classification and status

[BSP RTGS participant directory](https://www.bsp.gov.ph/PaymentAndSettlement/PhilPaSSParticipants.pdf), cover dated31October2026, PDFpage7, independently lists each requested canonical identity under Digital Banks. The page was extracted and visually inspected; a rendered evidence image is retained in the raw folder. The duplicated old footer does not replace the cover's asofdate. Official bank product information was observed on the review date. A listing does not guarantee continuous service or constitute a newly issued license certificate.

[BSP Payments Bulletin](https://www.bsp.gov.ph/PaymentAndSettlement/PPDD_Payments_Bulletin.pdf), cover dataasofAugust2026, PDFpage17, lists the six names but says six authorized banks while enumerating seven, including MariBank. The October participant table also includes MariBank under Digital Banks, with its rural-bank legal-name parenthetical. This conflict is recorded; the scope remains the canonical six and no master classifications/counts were changed. [PDIC directory](https://www.pdic.gov.ph/files/BSDStats/Bank%20Directory_DB%20_website.pdf), asof15April2026, provides supplementary identity evidence.

MayaBankInc is independently matched as a bank. MayaPhilippinesInc is separately identified as EMI-NBFI in BSP evidence; an e-wallet is not licensed as a bank merely because the same application distributes banking services. GCash/SSS and LANDBANK referral/platform relationships do not create bank-owned products.

## Material findings and treatment

### GoTyme — SB-044

The [current public GoalSave help](https://www.gotyme.com.ph/help/goalsave/how-to-start-saving-with-goalsave) supports3%p.a., no minimum deposit/maintaining balance and no savings limit. Transaction Deposit Account is separately non-interest-bearing. GoalSave was not silently substituted into the old GoSave ID because explicit rename continuity was not established. FAQ daily crediting conflicts with monthly wording in account terms.

[Transfer help](https://www.gotyme.com.ph/help/send-transfer/fees-free-transfers) publishes20freeInstaPay transfers per calendar month, thenPHP9; PESONetfree. Older weekly/POFO models are not current. [Multi-Currency TD](https://www.gotyme.com.ph/save-and-invest/) starts atUSD1, presentlyUSDonly; tenor rates are shown in app, and a2.5% worked example is not a current offer. MoreTyme remains selected-user early access; personalized fees/limits are not fabricated.

### Maya — SB-045

[Highinterest page](https://www.mayabank.ph/highinterestsavings/) supports3%base with disclosedApril1,2026 start; advertised5–15% totals depend on qualifying activity/targeted offers and bonus eligibility up toPHP100k. Stale3.5% calculator copy and older dataset date remain explicit conflicts. Savings/TD pages disagree on InstaPayPHP15vsPHP10; linked support returns aLoading/CSSerrorshell.

[TDPlus](https://www.mayabank.ph/time-deposit-plus/) has internally inconsistent boosted maxima and tenor figures despite matchingOctober1,2026 date claims. The3.5%base is separately recorded; conflicting boosted figures are excluded from regular-rate candidates. PHP5k is a goal threshold, not minimum opening deposit.

The bank's [TieredPersonalGoals link](https://www.mayabank.ph/TieredPersonalGoals) resolves to dated official campaign mechanics: October1–December31,2026, eligible newly opened consumer goals, marginal20kportions at4/4.5/5/6.5/8%p.a., maximumPHP100kpergoal. This is a promotion, not permanent8% on the whole balance. Older generic terms are retained as conflicting evidence. A separate [loan-linked bonus](https://www.maya.ph/deals/mplboostedinterest) has contradictory notification dates/duration and is flagged.

Loan records distinguish monthly add-on, monthlyEIR and service-fee percentages. Business Deposit/FlexiLoan and selected-user merchant installment offers have separate customer/eligibility scopes. Undated limited-time offers are not assumed active for everyone.

### OFBank — SB-046

[Visa savings](https://www.ofbank.com.ph/products-services/deposits/ofbank-visa-debit-card) and regular minor-beneficiary account sources support0.05%p.a., PHP500toearninterest, no initial/maintaining balance and InstaPayPHP15. Adult beneficiary Visa eligibility is retained as a variant, not confused with minor accounts. YaniSaver is a flexible premium savings product with ADB brackets up to4%, not a TD. Its first50kinterestbracket is not assumed to be an opening minimum.

The own multi-purpose-loan page says forthcoming and directs users to parentLANDBANK offerings. No OFBank-originated active digital loan or TD was invented. PESONet availability is supported; precise sending fee remains unresolved.

### Tonik — SB-047

[Official rate schedule](https://tonikbank.com/deposit-interest-rates/) supports account0.1%, SoloStash3.25%, GroupStash3.25%base/3.75%conditional. TD new-booking base effectiveAugust24,2026 is4% at6months and3.5% at9/12/18/24months. Additional1percentagepoint requires MAINaccountPHP10kADB every month throughout tenor, paid at maturity. It is not unconditional5% and the oldFebruary6%FAQ is superseded.

[Fees](https://tonikbank.com/fees-and-charges) show outgoingInstaPay/PESONetPHP8; incoming fees depend on sender. TD minimumPHP5k/maxPHP100kperplacement/five accounts is supported by account FAQ. Account eligibility and limited-KYC restrictions are recorded separately from loan ages. CreditBuilder and ShopInstallment retain original IDs; monthly loan percentages are not compared as annual savings rates. Early-withdrawal wording requires contract confirmation.

### UnionDigital — SB-048

Public page HTML is mostly a client-rendered shell, but embeddedpublicNext.js JSON contains the [rate/fee tables](https://uniondigitalbank.io/en/rates-fees). IndividualUDSave3/3.25% hasFebruary25,2026 applicability; individualTD16tenor/balancecells haveSeptember5,2025 applicability. Corporate savings andTD records have separateAugust2026dates/customer types. Transfers table publishesInstaPayPHP10/PESONetfree; BSPwaiver evidence and product loan-fee differences are retained for reconciliation.

The official advisory describes proposed UnionBank integration subject to BSP/other approvals, with no immediate impact. No completed merger/closure is inferred. UD Cash Loans/UDLoans are separated;7.5%monthly and29–72%annual are distinct bases. SSSLoanLite is identified as anSSSprogram distributed through the platform, not silently attributed as a UnionDigital-originated loan.

### UNO — SB-049

[UNOready](https://www.uno.bank/savings-account/) applies3/3.5/1% to the wholeendofdaybalance forbelow5k/5k–below5M/5M+, respectively, credited daily. No opening/maintaining balance; PHP500 is a card-activation requirement effectiveJuly5,2026, not account-opening minimum or rate effective date. In-app/OTCcash-in andGetCash are temporarily unavailable despite older fee advertising.

[TDpage](https://www.uno.bank/time-deposit/) supportsUNOboost5/5.25/5.5% by3–5/6–11/12months andUNOearn5.25/5.5% for12/24months. PHP5kminimum is supported; max1Mproduct wording vs500kFAQ is unresolved. [FAQ](https://www.uno.bank/FAQs/) InstaPayPHP5 conflicts with [March2025schedule](https://www.uno.bank/wp-content/uploads/2025/02/ScheduleOfFeesAndCharges_March2025.pdf) PHP8; both remain flagged. PESONetfree agrees.

[October bonus](https://www.uno.bank/1-percent-bonus/) endedOctober31,2026 and is excluded from current regular candidates. [UNOnow](https://www.uno.bank/loans/) retains monthlyadd-on vs annualAPR/EIR distinctions, lending eligibility and explicit fees; inconsistent illustrative repayment arithmetic is not used as a calculator.

## Files and evidence organization

- Official source byte archives and direct/publicFAQ manifests: ../../01_Official_Sources/Phase_05_Digital_Banks/
- Numbered extracted text, PDFpages, tables, publicJSON payload extraction, browser evidence and BSPpage7image: ../../02_Raw_Extracted_Data/Phase_05_Digital_Banks/
- Normalized JSON/CSV tables, copied+extended IDregistry, complete model: ../../03_Cleaned_Data/Phase_05_Digital_Banks/
- Identity verification and regular-rate research candidate views: ../../04_Verified_Data/Phase_05_Digital_Banks/
- Workbook, this report, collection/extraction/build scripts, test and integrity evidence: current folder.
- Sources sheet retains original request/redirect URLs, declared/asofdates where established, HTTPstatus, accessdate/timezone, local path, bytecount, SHA256, capture mode and publichelp request payload. HTTP200 alone is not verification; shell errors are explicitly recorded.

## Validation and preservation

**{len(checks)}/{len(checks)} checks passed.** Actual results: [VALIDATION_RESULTS.json](VALIDATION_RESULTS.json), [CSV](VALIDATION_RESULTS.csv), workbookValidation_Results. Checks cover identity match, IDs/FKs, source hashes, input integrity, rate semantics, promo expiry, planned/suspended services, XLSXZIPCRC, readback counts and absence of executable formulas. These validate the research artifacts and handling rules, not missing real-world facts.

All five pre-existing protected input hashes match the recorded baseline: originalservicesworkbook, canonicalmasterreference, Phase4registry/workbook/report. [Before/after results](INPUT_INTEGRITY_RESULTS.json) are retained. Earlier application modifications were not reverted. No application/DBconnection code, credentials, schema changes, SQLwrite/import commands or dataset replacement were used. The live database was not queried; no new liveDBintegrity snapshot is claimed. Changes created for this phase are confined to its five new datasetstagefolders.

## Remaining limitations and next decision

Official sources contain unresolved contradictions, undisclosed producteffective dates and individualized loan/offer limits. Some pages block directGET or return client-rendered shells; UNO claims use clearly marked partial officialbrowser evidence and archived PDFs. Publicavailability is not a guarantee of eligibility, physicalPangasinanbranch service or uninterrupted bankchannel access. No fabricated blanks, promotional-to-regular conversion, inferred monetary caps or unsourced loan availability were introduced.

The workbook is ready for review as a sourced Phase5 research deliverable. Resolve Conflicts and Product_Field_Gaps with official bank confirmation before any data import. **No following phase or live import was started.**
"""
# Use exact archived OFBank URL rather than constructing a slug.
report=report.replace('https://www.ofbank.com.ph/products-services/deposits/ofbank-visa-debit-card',SM['S5-260253888C0A']['Requested_URL'])
report=report.replace('https://uniondigitalbank.io/en/rates-fees',SM['S5-67CD59A6401A']['Requested_URL'])
report=report.replace('InstaPayPHP15.', 'InstaPay PHP15 in product tables; BSP zero-fee summary creates an unresolved waiver-scope discrepancy.')
for old,new in {
 'Phase5':'Phase 5','Phase4':'Phase 4','phase5':'phase 5','PRD-0690':'PRD-0690',
 'bank-master':'bank master','dataasof':'data as of ','cover\'s asofdate':'cover\'s as-of date',
 'asof15April2026':'as of 15 April 2026','dated31October2026':'dated 31 October 2026',
 'PDFpage7':'PDF page 7','PDFpage17':'PDF page 17','BSPpage7':'BSP page 7',
 'cover dataasofAugust2026':'cover data as of August 2026','bankchannel':'bank channel',
 'liveDBintegrity':'live database integrity','liveDB':'live database','DBconnection':'database connection',
 'SQLwrite':'SQL write','datasetstagefolders':'dataset stage folders','producteffective':'product effective',
 'Pangasinanbranch':'Pangasinan branch','fullendofdaybalance':'full end-of-day balance',
 'wholeendofdaybalance':'whole end-of-day balance','account-opening':'account opening',
 'rateeffective':'rate effective','InstaPayfree':'InstaPay free','PESONetfree':'PESONet free',
 'minimumPHP':'minimum PHP','effectiveAugust':'effective August','September5,2025':'September 5, 2025',
 'August24,2026':'August 24, 2026','October1,2026':'October 1, 2026','October31,2026':'October 31, 2026',
 'July5,2026':'July 5, 2026','February25,2026':'February 25, 2026','April1,2026':'April 1, 2026',
 'October1–December31,2026':'October 1–December 31, 2026','October1–December31':'October 1–December 31',
 '20kportions':'PHP20,000 portions','100kpergoal':'100,000 per goal','50kinterestbracket':'PHP50,000 interest bracket',
 'sixauthorized':'six authorized','PDF7':'PDF 7','PDF1':'PDF 1','GetCash':'Get Cash',
 'InstaPayPHP':'InstaPay PHP','PESONetPHP':'PESONet PHP','TD16tenor':'TD 16 tenor',
 '3%base':'3% base','4%base':'4% base','3.25%base':'3.25% base','3.75%conditional':'3.75% conditional',
 '3.5%base':'3.5% base','PHP100kperplacement':'PHP100,000 per placement','PHP10kADB':'PHP10,000 ADB',
 'MAINaccount':'main account ','1percentagepoint':'1 percentage point','SSSprogram':'SSS program',
 'LANDBANK offerings':'LANDBANK offerings','PHP5kminimum':'PHP5,000 minimum','PHP500toearninterest':'PHP500 to earn interest',
 'onboarding':'onboarding','MayaBankInc':'Maya Bank, Inc.','MayaPhilippinesInc':'Maya Philippines, Inc.',
 'client-rendered':'client rendered','embeddedpublicNext.js':'embedded public Next.js','publicJSON':'public JSON',
 'HTTP200':'HTTP 200','directGET':'direct GET','Loading/CSSerrorshell':'Loading/CSS error shell',
 'regular/current-rate':'regular or current rate','monthlyadd-on':'monthly add-on','monthlyEIR':'monthly EIR',
 'annualAPR/EIR':'annual APR/EIR','BSPwaiver':'BSP waiver','publicbrowser':'public browser',
 'partial officialbrowser':'partial official browser','first50kinterestbracket':'first PHP50,000 interest bracket',
 'originalservicesworkbook':'original services workbook','canonicalmasterreference':'canonical master reference',
 'registry/workbook/report':'registry, workbook and report','workbookValidation_Results':'workbook Validation_Results',
 'XLSXZIPCRC':'XLSX ZIP CRC','namedGoSave':'named Go Save','old GoSave':'old Go Save',
 'regular8%':'regular 8%','percalendar':'per calendar','highinterest':'high interest',
}.items():report=report.replace(old,new)
bank_table='| Bank ID | Canonical bank | Products | Rates | Fees | Evidence topics /15 |\n|---|---|---:|---:|---:|---:|\n'
for s in summary:
 bank_table+=f"| {s['Bank_ID']} | {s['Bank_Name']} | {s['Product_Count']} | {s['Rate_Count']} | {s['Fee_Count']} | {s['Requirement_Cells_Captured']}/15 |\n"
report=(OUT/'REPORT_TEMPLATE.md').read_text(encoding='utf-8')
report=report.replace('@COUNTS@',f'{len(bankrows)} banks; {len(products)} products; {len(facts)} product facts; {len(rates)} rate records; {len(fees)} fee records; {len(services)} service records.')
report=report.replace('@OTHER_COUNTS@',f'{len(current)} regular-rate research candidates; {len(sources)} source capture/attempt records; {len(conflicts)} conflict issues; {len(gaps)} missing or unresolved product-field/date items.')
report=report.replace('@BANK_TABLE@',bank_table).replace('@OF_VISA_URL@',SM['S5-260253888C0A']['Requested_URL']).replace('@UD_RATES_URL@',SM['S5-67CD59A6401A']['Requested_URL'])
(OUT/'PHASE_05_REPORT.md').write_text(report,encoding='utf-8')
# Final readable archive validation after adding results.
with zipfile.ZipFile(xf) as z:assert z.testzip() is None
print(json.dumps({'Workbook':str(xf),'Products':len(products),'Facts':len(facts),'Rates':len(rates),'Fees':len(fees),'Services':len(services),'Sources':len(sources),'Checks':len(checks),'Conflicts':len(conflicts)},indent=2))



