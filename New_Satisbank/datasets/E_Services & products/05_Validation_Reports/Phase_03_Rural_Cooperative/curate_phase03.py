"""Resume Phase 3 offline from preserved sources. Reuses stable local PRD IDs."""
from phase03_model import *
# Mangaldan: product detail pages contain product-scoped opening amounts and documents.
names={'RSA':('Regular Savings Account','Savings'),'BDA':('Basic Deposit Account','Basic Deposit Account'),
'PSD':('Premium Savings Deposit','Savings'),'DSA':('Diamond Savings Account','Savings'),
'YSC':('Youngster Savers Club','Savings'),'SSD':('Super Savings Deposit','Savings'),
'DD':('Demand Deposit','Checking'),'CTD':('Certificate Time Deposit','Time Deposit'),
'SL':('Salary Loan','Salary Loan'),'CL':('Car Loan','Vehicle Loan'),'ML':('Motorcycle Loan','Vehicle Loan'),
'EBL':('E-Bike Loan','Vehicle Loan'),'PL':('Personal Loan','Personal Loan'),
'BUVL':('Business Utility Vehicle Loan','Vehicle Loan'),'BL':('Business Loan','Business Loan'),
'AL':('Agricultural Loan','Agricultural Loan'),'MSL':('Moneyshop Loan','Other Loan')}
for code,(name,cat) in names.items():
 src='https://www.rbmangaldaninc.com/ProductDetail/'+code
 end=next(i-1 for i,t in lines(src) if i>14 and t=='HOME')
 p=product('SB-039',name,cat,src,block(src,14,end),f'content C14–C{end}')
 next(c for c in reversed(claims) if c['Product ID']==p['Unique Product ID'] and c['Field']=='Official Product Name')['Evidence Locator']='Original extracted page text L18'
 if code in ['RSA','BDA','PSD','DSA','YSC','SSD','DD','CTD']:
  initial=next(i for i,t in lines(src) if t.startswith('Initial Deposit'))
  balance=next(i for i,t in lines(src) if t.startswith('Maintaining Balance'))
  req=next(i for i,t in lines(src) if t=='REQUIREMENTS')
  setfield(p,'Minimum Opening Deposit',src,initial);setfield(p,'Maintaining Balance',src,balance);setfield(p,'Documentary Requirements',src,req+1,end-1)
 else:
  setfield(p,'Application Process',src,15,18)
  req=next(i for i,t in lines(src) if t=='REQUIREMENTS')
  real=[(i,t) for i,t in lines(src) if req<i<=end and t not in ['Borrower','Comaker','Contact us now']]
  if real:setfield(p,'Documentary Requirements',src,real[0][0],real[-1][0])
 if code=='BDA':
  p['Review Flags']='BDA_MAINTAINING_BALANCE_CONFLICT_WITH_BSP_CATEGORY_DEFINITION'
  issue('P3-BDA-MANGALDAN','SB-039','Bank page lists PHP100 maintaining balance for Basic Deposit Account; BSP BDA category definition says no maintaining balance.','Retain source wording; Requires Direct Bank Inquiry; no resolved tariff.',src)

# Bayanihan: decode public JSON used by the product modals. Never execute page JS.
for src,var,kind in [('https://bayanihanbank.com/loans','loanData','loan'),('https://bayanihanbank.com/savings','savingsData','deposit')]:
 for script in html(src).find_all('script'):
  t=script.get_text();m=re.search(r'const\s+'+var+r'\s*=\s*(\{)',t)
  if not m:continue
  data,_=json.JSONDecoder().raw_decode(t[m.start(1):])
  dump(RAW/(source(src)['Source_ID']+'_'+var+'.json'),data)
  for key,item in data.items():
   name=item['title'];lower=(name+' '+item.get('desc','')).casefold()
   if kind=='deposit':cat='Time Deposit' if 'time' in lower else 'Savings'
   else:
    cat={'balikatan':'Microfinance Loan','agricultural':'Agricultural Loan','palengke':'Business Loan','barangay':'Salary Loan','pension':'Pension Loan','teachers':'Salary Loan','sme':'Business Loan','motorcycle':'Vehicle Loan','home':'Housing Loan','transportation':'Vehicle Loan','jewelry':'Other Loan'}.get(key,'Other Loan')
   p=product('SB-005',name,cat,src,item.get('desc'),f'public JavaScript {var}[{key!r}]')
   req='\n'.join(section.get('heading','')+'\n'+'\n'.join(section.get('items',[])) for section in item.get('requirements',[]))
   if req:claim(p,'Documentary Requirements',req,src,f'public JSON {var}.{key}.requirements')
   if item.get('desc'):claim(p,'Eligibility Requirements',item['desc'],src,f'public JSON {var}.{key}.desc — purpose/target population, not exhaustive eligibility')
   for sect in item.get('requirements',[]):
    for v in sect.get('items',[]):
     if re.search('minimum deposit',v,re.I):claim(p,'Minimum Opening Deposit',v,src,f'public JSON {var}.{key}.requirements')
   if item.get('application_form'):claim(p,'Application Form Link',item['application_form'],src,f'public JSON {var}.{key}.application_form')
   if key=='balikatan':claim(p,'Eligibility Requirements',req,src,'public JSON loanData.balikatan.requirements — group size')
# CSFirst: product-specific body, not related posts/sidebar dates.
for slug,name,cat in [
('deposits/regular-savings-account/','Regular Savings Account','Savings'),
('deposits/green-savings-account/','Green Savings Account','Savings'),
('deposits/special-savings-account/','Special Savings Account','Savings'),
('deposits/regular-current-account/','Regular Current Account','Checking'),
('deposits/certificate-of-time-deposit/','Certificate of Time Deposit','Time Deposit'),
('loans/green-solar-loan/','Green Solar Loan','Other Loan'),('loans/pumv-loan/','Motorcycle Loan','Vehicle Loan'),
('loans/auto-loans/','Car Loan','Vehicle Loan'),('loans/agricultural-loans/','Agri/Agra Loan','Agricultural Loan'),
('loans/small-and-medium-enterprise-loans-sme/','SME Loan','Business Loan'),
('loans/personal-loans/','Personal Loan','Personal Loan'),('loans/246-2/','Housing Loan','Housing Loan')]:
 src='https://csfirstbank.com/'+slug
 end=next((i-1 for i,t in lines(src) if i>=7 and t.casefold() in ['apply now','*deposits are insured by pdic up to ₱1,000,000.00 per depositor.']),8 if slug.startswith('deposits/') else 25)
 p=product('SB-015',name,cat,src,block(src,6,end),f'content C6–C{end}')
 classify(p,src,7,end)
 if cat=='Checking':
  setfield(p,'Minimum Opening Deposit',src,7);setfield(p,'Maintaining Balance',src,7)
  claim(p,'Interest Rate',block(src,7),src,'C7; explicitly non-interest-bearing; ATA conditions retained')
 reqline=next((i for i,t in lines(src) if 'Minimum Requirements' in t),None)
 if reqline:setfield(p,'Documentary Requirements',src,reqline,end)
src='https://csfirstbank.com/client-advisory-deposit-transactions-made-through-other-banks-service-fee/'
claim(None,'Bank-level Transaction Fee',block(src,7,8),src,'content C7–C8; deposits through depository banks, not a fee on all deposits',effective='2026-01-30')
# Central Pangasinan: source page sections keep different customer and amount scopes.
src='https://rbcentralpangasinan.com/services';ls=lines(src)
sections=[('Regular Savings Deposit','Savings'),('Premium Savings Deposit','Savings'),('Basic Deposit Account','Basic Deposit Account'),
('Time Deposit','Time Deposit'),('Checking Account','Checking'),('Agricultural and Agrarian Loans','Agricultural Loan'),
('Small Medium Enterprise Loans','Business Loan'),('Housing Loans','Housing Loan'),('Auto Loans','Vehicle Loan')]
for idx,(name,cat) in enumerate(sections):
 a=next(i for i,t in ls if t==name);nextnames={n for n,c in sections[idx+1:]}
 b=next((i-1 for i,t in ls if i>a and t in nextnames),next((i-1 for i,t in ls if i>a and t=='Home'),ls[-1][0]))
 p=product('SB-038',name,cat,src,block(src,a,b),f'content C{a}–C{b}');classify(p,src,a,b)
 if cat=='Checking':claim(p,'Maintaining Balance',block(src,a,b),src,f'C{a}–C{b}; personal/corporate amounts distinct')
 if name=='Basic Deposit Account':p['Review Flags']='OPENING_AMOUNT_CAP_NOT_EXACT_MINIMUM'
# BHF: use specific named BDA subclasses rather than inventing a generic parent product.
src='https://www.bhfruralbank.com/products/deposits/'
for name,cat in [('BHF Junior Saver','Basic Deposit Account'),('BHF Saver','Basic Deposit Account'),('Regular Savings','Savings'),('Time Deposit','Time Deposit')]:
 a=next(i for i,t in lines(src) if t==name);endnames={'BHF Junior Saver','BHF Saver','Regular Savings','Time Deposit','A member of'}
 b=next((i-1 for i,t in lines(src) if i>a and t in endnames),lines(src)[-1][0])
 p=product('SB-008',name,cat,src,block(src,a,b),f'C{a}–C{b}');classify(p,src,a,b)
 if cat=='Basic Deposit Account':
  quote=next(t for i,t in lines(src) if t.startswith('With no maintaining balance'))
  claim(p,'Maintaining Balance',quote,src,'Deposit page BDA parent definition explicitly governs these two subclasses')
  claim(p,'Transaction Fees',quote,src,'Deposit page BDA parent no-dormancy statement')
src='https://www.bhfruralbank.com/products/loans/'
seq=[('Agri / Agra Loans','Agricultural Loan'),('Housing Loans','Housing Loan'),('SME Loans','Business Loan'),('Auto Loans','Vehicle Loan'),('OFW Loans','Other Loan'),('Teachers Loans','Salary Loan'),('Pension Loans','Pension Loan')]
for ix,(name,cat) in enumerate(seq):
 a=next(i for i,t in lines(src) if t==name);endnames={n for n,c in seq[ix+1:]}|{'A member of'}
 b=next((i-1 for i,t in lines(src) if i>a and t in endnames),lines(src)[-1][0])
 p=product('SB-008',name,cat,src,block(src,a,b),f'C{a}–C{b}');classify(p,src,a,b)
# Pangasinan Bank: names are source's own labels, not inferred offerings.
src='https://www.pangasinanbank.com/products-and-services/'
for name,cat in [('REGULAR SAVINGS DEPOSIT','Savings'),('SUPER SAVINGS DEPOSIT','Savings'),('BASIC DEPOSIT ACCOUNT','Basic Deposit Account'),
('HOLD-OUT DEPOSIT','Other Loan'),('AGRICULTURAL LOAN','Agricultural Loan'),('AGRARIAN REFORM LOAN','Agricultural Loan'),
('REAL ESTATE LOAN','Housing Loan'),('COMMERCIAL LOAN','Business Loan'),('CONSUMPTION LOAN','Personal Loan'),('OFW LOAN','Other Loan'),
('AUTO LOAN','Vehicle Loan'),('AGRI-MACHINERY LOAN','Agricultural Loan'),('TRAVEL ASSISTANCE/SHOW-MONEY LOAN','Other Loan'),
('ECPAY','Payment Service'),('RCBC ATM GO','Digital Banking Service')]:
 p=product('SB-024',name,cat,src,locator='Official Products and Services list / WE ACCEPT, WE GRANT or OTHER SERVICES')
 if name=='AUTO LOAN':
  ls=lines(src);a=next(i for i,t in ls if t=='Brand New');b=next(i for i,t in ls if t.startswith('AUTO LOAN') and i>a)
  text=block(src,a,b);claim(p,'Loan Amount',text,src,f'C{a}–C{b}; percentages of selling/appraised price, not absolute loan amounts')
  claim(p,'Loan Term',text,src,f'C{a}–C{b}; brand-new and model-year-specific pre-owned variants')
  p['Review Flags']='PREOWNED_MODEL_YEAR_BANDS_2015_2022_UNDATED_RECONFIRM; FINANCING_PERCENTAGE_NOT_ABSOLUTE_LOAN_AMOUNT'
 for i,t in lines(src):
  if t.startswith(name+' –') or t.startswith(name+' –') or (name=='BASIC DEPOSIT ACCOUNT' and 'financial inclusion' in t):
   claim(p,'Published Product Details',t,src,'C'+str(i))
# Rosario services: published named deposit/remittance/payment facilities.
src='https://ruralbankofrosariolu.com/services/'
for name,cat in [('Savings Account','Savings'),('Savings Account (SSS Pensioners)','Savings'),('Basic Deposit Account','Basic Deposit Account'),
('Kiddie Savings Account','Savings'),('Regular Checking','Checking'),('Check Plus (Current Account with Interest)','Checking'),
('Time Deposit','Time Deposit'),('Special Savings Deposit','Savings'),('PERAHub','Remittance'),
('WESTERN UNION MONEY TRANSFER','Remittance'),('GCASH MONEY TRANSFER','Remittance'),('BAYAD CENTER','Payment Service'),
('Cebuana Lhuillier','Remittance'),('ATM Services','Digital Banking Service')]:
 p=product('SB-040',name,cat,src,locator='DEPOSIT SERVICES or OTHER SERVICES official list')
src='https://ruralbankofrosariolu.com/loans/'
seq=[('Agricultural Loan','Agricultural Loan'),('MSME Loan','Business Loan'),('Industrial Loan','Business Loan'),('Real Estate Loan','Housing Loan'),
('Motor Vehicle Loan','Vehicle Loan'),('Salary Loan','Salary Loan'),('Other Loan Options','Personal Loan')]
for ix,(name,cat) in enumerate(seq):
 a=next(i for i,t in lines(src) if t==name);endnames={n for n,c in seq[ix+1:]}
 b=next((i-1 for i,t in lines(src) if i>a and t in endnames),lines(src)[-1][0])
 p=product('SB-040',name,cat,src,block(src,a,b),f'C{a}–C{b}');classify(p,src,a,b)
 if name=='Salary Loan':claim(p,'Eligibility Requirements',block(src,a,b),src,f'C{a}–C{b}; government/private employees and specified pensioners')

# GM Bank: parse only the first (page's own) deposit block. Related products share pages.
gm_deposits=[
('deposit-details-easy-savings/','Easy Savings','Basic Deposit Account'),
('deps-details-agri-production-loan/','Regular Savings','Savings'),
('deposit-details-silver-savings/','Silver Savings','Savings'),
('deposit-details-microfinance-savings/','Microfinance Savings','Savings'),
('deposit-details-regular-checking/','Regular Checking','Checking'),
('deposit-details-combo-checking/','Combo Checking','Checking'),
('deposit-details-gold-checking/','Gold Checking','Checking'),
('deposit-details-time-deposit-account/','Time Deposit Account','Time Deposit')]
for slug,name,cat in gm_deposits:
 src='https://www.gmbank.com.ph/'+slug;ls=lines(src);ff=[i for i,t in ls if t=='Deposit General Features']
 a=ff[0]-1;b=ff[1]-2 if len(ff)>1 else ls[-1][0]
 p=product('SB-018',name,cat,src,block(src,a,b),f'Own product content C{a}–C{b}, related products excluded')
 data=[(i,t) for i,t in ls if a<=i<=b]
 for k,(i,t) in enumerate(data):
  if t=='Initial Deposit' and [v for n,v in data[k:k+4]]==['Initial Deposit','Maintaining Balance','Interest Rate','Average Daily Balance']:
   client=data[k-1][1];vals=data[k+4:k+8];labels=['Minimum Opening Deposit','Maintaining Balance','Interest Rate','Minimum Balance to Earn Interest']
   for field,(n,v) in zip(labels,vals):claim(p,field,client+' — '+v,src,f'C{i}–C{vals[-1][0]}; four labels then four values; {client}')
   terms.append({'Product ID':p['Unique Product ID'],'Bank ID':'SB-018','Source ID':source(src)['Source_ID'],'Variant':client,'Cells Original':json.dumps([v for n,v in data[k:k+8]],ensure_ascii=False),'Evidence':f'C{i}–C{vals[-1][0]}'})
 p['Rate Period Note']='Not stated for displayed deposit percentages; no annualization inferred'
 if name=='Silver Savings':p['Review Flags']='SOURCE_SAYS_NOT_MORE_THAN_PHP500000_OPENING_CAP_NOT_MINIMUM'
gm_loans=[
('loan-rates-agribusiness-loan/','Agricultural Financing','Agricultural Loan',18,55),
('loan-rates-agribusiness-loan/','Capital Investment or Expansion','Agricultural Loan',56,121),
('loan-rates-agribusiness-loan/','Tulong sa Magsasaka Program (TMP)','Microfinance Loan',122,148),
('loan-details-agrimachinery-loan/','Agricultural Machinery','Agricultural Loan',5,None),
('loan-details-poultry-farm-loan/','Livestock Loan','Agricultural Loan',8,49),
('loan-details-poultry-farm-loan/','Climate Control System (Poultry Broiler)','Agricultural Loan',50,131),
('loan-details-business-loan/','Business / Negosyo Loan','Business Loan',9,50),
('loan-details-business-loan/','Alalay Sa Ating Pag-unlad Loan (ASAP)','Microfinance Loan',51,80),
('loan-details-business-loan/','ASENSO Plus Program','Microfinance Loan',81,108),
('loan-details-multi-purpose-loan/','Multi-Purpose Loan','Business Loan',5,None),
('loan-details-motor-vehicle-loan/','Motor-Vehicle Loan','Vehicle Loan',5,None),
('loan-details-housing-loan/','Housing Loan','Housing Loan',5,None)]
for slug,name,cat,a,b in gm_loans:
 src='https://www.gmbank.com.ph/'+slug;ls=lines(src)
 if b is None:b=next((i-1 for i,t in ls if i>a and t.startswith('Find out more')),ls[-1][0])
 p=product('SB-018',name,cat,src,block(src,a,b),f'Own tab C{a}–C{b}; no other product tab inherited');classify(p,src,a,b)
 req=next((i for i,t in ls if a<=i<=b and t=='Loan Processing Requirements'),None)
 elig=next((i for i,t in ls if a<=i<=b and t=='Eligibility Criteria'),None)
 if req:setfield(p,'Documentary Requirements',src,req+1,(elig-1 if elig else b))
 if elig:setfield(p,'Eligibility Requirements',src,elig+1,next((i-1 for i,t in ls if i>elig and i<=b and t=='Loan Rates'),b))
 if name=='Capital Investment or Expansion':
  setfield(p,'Interest Rate',src,99,121)
  for ti,t,rr in table_data(src):tableclaims(p,src,ti,rr,variant='Capital Investment or Expansion, table position within its tab; source raw scope retained')
 if name=='Alalay Sa Ating Pag-unlad Loan (ASAP)':setfield(p,'Interest Rate',src,77,80)
 if name=='ASENSO Plus Program':setfield(p,'Interest Rate',src,107,108)
 if name=='Housing Loan':
  p['Review Flags']='PAGE_INTRO_COPIES_MOTOR_VEHICLE_TEXT_AND_TAB_SAYS_BUSINESS_LOAN; HOUSING_PURPOSES_PRESERVED_REQUIRES_CONFIRMATION'
  issue('P3-GM-HOUSING','SB-018','Housing page includes a copied motor-vehicle introductory paragraph and Business Loan tab labels.','Keep housing-specific purpose/documents only; current product details require direct confirmation.',src)
# FICOBank: body features, not inconsistent page metadata or legacy sidebar navigation.
fico_deps=[
('osa.htm','Ordinary Savings Account','Savings'),('sawat.htm','Savings Account with Auto-Transfer','Savings'),
('bda.htm','Basic Deposit Account','Basic Deposit Account'),('tda.htm','Time Deposit Account','Time Deposit'),
('ssa.htm','Smart Savings Account','Savings'),('pca.htm','Checking Account','Checking'),
('cawat.htm','Checking Account with Auto-Transfer','Checking'),('btsa.htm','Bigtime Savings Account','Savings'),
('h5ptda.htm','High-5 Plus Time Deposit Account','Time Deposit'),('hvfsa.htm','High-Value Flex Savings Account','Savings'),
('psa.htm','Pangarap Savings Account','Savings')]
fico_loans=[
('agricultural_loan.htm','Agricultural Loan','Agricultural Loan'),('agribusiness.htm','Todo Ani Loan','Agricultural Loan'),
('BF-Onion_Traders.htm','Bridge Financing for Onion Farmers and Traders','Agricultural Loan'),
('BF-Seed_Grower.htm','Bridge Financing for Seed Growers','Agricultural Loan'),
('jewelry.htm','Jewelry Loan','Other Loan'),('mpl.htm','Multi-Purpose Loan','Personal Loan'),
('commercial_loan.htm','Commercial Loan','Business Loan'),('tnl.htm','Todo Negosyo Loan','Business Loan'),
('farMachinery.htm','Farm Machinery Financing','Agricultural Loan'),('scl.htm','Standby Credit Line','Business Loan'),
('crl.htm','Check Rediscounting Line','Business Loan'),('kabayanenterprise.htm','Kabayan Enterprise Loan','Business Loan'),
('truck_financing.htm','Truck Financing','Vehicle Loan'),('profloan.htm','Professional Loan','Business Loan')]
for folder,specs in [('DepositProducts',fico_deps),('LoanProducts',fico_loans)]:
 for slug,name,cat in specs:
  src='https://www.ficobank.com/'+folder+'/'+slug;ls=lines(src)
  click=next((i for i,t in ls if t=='Click here'),20);a=click+1
  b=next((i-1 for i,t in ls if i>a and (t.startswith('Apply now') or t.startswith('Open an account') or t=='Call')),ls[-1][0])
  p=product('SB-017',name,cat,src,block(src,a,b),f'Product body C{a}–C{b}; navigation and metadata excluded')
  classify(p,src,a,b)
  if slug=='bda.htm':p['Review Flags']='OPENING_PHRASE_PHP100_BUT_NOT_MORE_THAN_PHP50000_KEEP_QUALIFIER'
  if slug=='h5ptda.htm':p['Review Flags']='MANDATORY_PREFERRED_C_SHARE_PLACEMENT_AND_ACCOUNT_LIMIT_APPLY'
  if slug=='hvfsa.htm':p['Review Flags']='PREFERRED_C_SHARE_AND_TIN_TAX_CONDITION_PUBLISHED_NOT_LEGAL_TAX_ADVICE'
  if slug=='tnl.htm':
   p['Review Flags']='HTML_TITLE_PURCHASE_OF_RECEIVABLE_BODY_TODO_NEGOSYO'
   issue('P3-FICO-METADATA','SB-017','tnl.htm metadata title disagrees with Todo Negosyo product body.','Use explicit product body name; preserve metadata conflict.',src)
for slug,name in [('interbranch.htm','Inter-Branch Cash Deposit'),('interbranch_withdraw.htm','Inter-Branch Cash Withdrawal'),
('interbranch_loan_payment.htm','Inter-Branch Loan Payment'),('interbranch_fund_transfer.htm','Inter-Branch Fund Transfer'),
('ECPay.htm','ECPay Payment Services'),('online.htm','Online Money Transfer'),('western.htm','Western Union Money Transfer'),
('gcash.htm','GCash Money Transfer'),('i2i.htm','Project i2i')]:
 src='https://www.ficobank.com/OtherServices/'+slug;r=source(src)
 if r.get('HTTP_Status')!=200:continue
 ls=lines(src);a=next((i+1 for i,t in ls if t=='Click here'),25);b=next((i-1 for i,t in ls if i>a and t=='Call'),min(a+20,ls[-1][0]))
 p=product('SB-017',name,'Remittance' if slug in ['western.htm','gcash.htm','i2i.htm'] else 'Payment Service',src,block(src,a,b),f'Official service body C{a}–C{b}');classify(p,src,a,b)
src='https://www.ficobank.com/Ficonnect/fnnect.htm'
issue('P3-FICONNECT-NOT-BANKING','SB-017','FICOnnect is a newsletter issue archive, not a digital banking application.','Excluded from product catalog. Any previously reserved PRD ID remains reserved, never reused.',src)

# Rural Bank of Angeles: retain all distinct responsive table versions; exact repeats deduplicated.
src='https://rba.com.ph/products-deposits/';seen=set();rba_dep={}
for ti,t,rr in table_data(src):
 signature=json.dumps(rr,ensure_ascii=False)
 h=t.find_previous(['h1','h2','h3','h4','h5']);heading=h.get_text(' ',strip=True) if h else ''
 if signature in seen:
  duplicates.append({'Source ID':source(src)['Source_ID'],'Table':ti,'Action':'EXACT_RESPONSIVE_TABLE_REPEAT_NOT_NEW_PRODUCT','Heading':heading});continue
 seen.add(signature)
 if ti in [1,2,7,8,16,17,19,20,22,24,26,29,33]:
  name='REGULAR SAVINGS ACCOUNT' if ti==1 else 'BASIC DEPOSIT' if ti==2 else 'CHECKING ACCOUNT - PERSONAL' if ti==7 else 'CHECKING ACCOUNT - CORPORATE' if ti==8 else 'REGULAR TIME DEPOSIT' if ti in [16,19,22] else '5 YEAR TIME DEPOSIT' if ti in [17,20,24] else 'Special Savings Deposit (SSA)'
  cat='Basic Deposit Account' if ti==2 else 'Checking' if ti in [7,8] else 'Time Deposit' if ti in [16,17,19,20,22,24] else 'Savings'
  p=rba_dep.setdefault(name,product('SB-034',name,cat,src,locator=f'HTML table {ti}; associated product heading'))
  kvtable(p,src,ti,rr)
 elif ti in [18,21,23,25]:tableclaims(rba_dep.get('5 YEAR TIME DEPOSIT'),src,ti,rr,'Pre-Termination Policy; source responsive scope retained')
 elif ti in [28,31,32,35,36]:
  p=rba_dep.get('Special Savings Deposit (SSA)') or product('SB-034','Special Savings Deposit (SSA)','Savings',src,locator='HTML savings rate table heading')
  tableclaims(p,src,ti,rr,'Source rate matrix; row/column orientations preserved')
  claim(p,'Interest Rate',signature,src,f'HTML table {ti}; source term/amount matrix; no single headline rate')
  p['Review Flags']='DUPLICATED_181_360_TENOR_WITH_DIFFERENT_RATES_VS_TRANSPOSED_OVER360; REQUIRES_BANK_INQUIRY'
 else:tableclaims(None,src,ti,rr,heading)
src='https://rba.com.ph/products-loans/';seen=set();rba_loans={}
for ti,t,rr in table_data(src):
 signature=json.dumps(rr,ensure_ascii=False)
 if signature in seen:
  duplicates.append({'Source ID':source(src)['Source_ID'],'Table':ti,'Action':'EXACT_RESPONSIVE_TABLE_REPEAT_NOT_NEW_PRODUCT'});continue
 seen.add(signature)
 name=rr[0][1] if rr and len(rr[0])==2 and rr[0][0]=='Loan Type' else None
 if not name:tableclaims(None,src,ti,rr);continue
 canonical='Microfinance Loans' if name=='Microfinance Loan' else name
 cat={'Agricultural Loan':'Agricultural Loan','Agricultural Farm Machinery Loan':'Agricultural Loan',"Teachers' Salary Loan":'Salary Loan','Microfinance Loans':'Microfinance Loan','Commercial Loans':'Business Loan'}.get(canonical,'Other Loan')
 p=rba_loans.setdefault(canonical,product('SB-034',canonical,cat,src,locator=f'HTML table {ti} Loan Type'))
 kvtable(p,src,ti,rr)
 # Eligibility list belongs to the section immediately before this table.
 nodes=[]
 for previous in t.find_all_previous(limit=25):
  if previous.name=='ol':nodes=previous.find_all('li');break
  if previous.name=='table':break
 if nodes:claim(p,'Eligibility Requirements','\n'.join(x.get_text(' ',strip=True) for x in nodes),src,f'Borrower Eligibility Criteria list immediately before HTML table {ti}')
 if canonical=='Microfinance Loans':p['Review Flags']='RESPONSIVE_VERSIONS_REPORT_51_50_PA_VS_48_54_PA_AND_EIR60_10_69_59; PRESERVE_VARIANTS_RECONFIRM'
issue('P3-RBA-MICROFINANCE','SB-034','Distinct responsive microfinance tables display differing nominal rate/service-charge details and EIR.','Preserve all distinct tables and rate basis; no single current rate chosen.',src)
issue('P3-RBA-SAVINGS-TENOR','SB-034','SSA table repeats 181-360 with different rates; transposed version says over360 for final band.','Rate matrix held for direct bank inquiry; no silent tenor correction.','https://rba.com.ph/products-deposits/')
p=product('SB-034','RBA Mobile App','Digital Banking Service','https://rba.com.ph/',locator='Homepage ENJOY BANKING ON-THE-GO / RBA MOBILE APP banner')
# ICCB source deposit tiers and product-specific pages.
src='https://ichooseiccb.com/deposits/'
for name,cat,a,b in [('Regular Savings','Savings',48,52),('Basic Savings','Basic Deposit Account',55,61),
('REGULAR TIME DEPOSIT','Time Deposit',65,97),('5 YEARS + 1 DAY','Time Deposit',98,103)]:
 p=product('SB-019',name,cat,src,block(src,a,b),f'Deposit content C{a}–C{b}')
 classify(p,src,a,b)
 if name=='Regular Savings':setfield(p,'Minimum Opening Deposit',src,50);setfield(p,'Interest Rate',src,49)
 if name=='Basic Savings':setfield(p,'Interest Rate',src,56);setfield(p,'Minimum Opening Deposit',src,57);setfield(p,'Maintaining Balance',src,58);setfield(p,'Transaction Fees',src,59)
 if name=='REGULAR TIME DEPOSIT':
  setfield(p,'Interest Rate',src,67,97);setfield(p,'Loan Term',src,67,97)
  terms.append({'Product ID':p['Unique Product ID'],'Bank ID':'SB-019','Source ID':source(src)['Source_ID'],'Variant':'Grid: amounts 5000–49999; 50000–199999; 200000–499999; 500000+; term rows 30–90 /180 /360 /540 /730','Cells Original':block(src,67,97)})
 if name=='5 YEARS + 1 DAY':setfield(p,'Interest Rate',src,98,103)
 setfield(p,'Documentary Requirements',src,131,135)
 faq='https://ichooseiccb.com/faqs/'
 setfield(p,'Documentary Requirements',faq,44,48)
 p['Review Flags']='FAQ_3_COPIES_2X2_VS_DEPOSIT_PAGE_2PCS_1X1; REQUIRE_BANK_CONFIRMATION; UNDATED_SOURCE'
issue('P3-ICCB-DOCS','SB-019','Account-opening page requires two 1x1 photos and address proof; FAQ lists three 2x2 photos and one ID.','Preserve both lists; requires direct bank inquiry. No merged invented checklist.',src)
iccb=[
('agricultural-loan-page/','Agricultural Loan','Agricultural Loan'),
('business-loan-page/','Business Loan','Business Loan'),('car-loan-page/','Car Loan','Vehicle Loan'),
('commercial-loan-page/','Commercial Loan','Business Loan'),('housing-loan-page/','Housing Loan','Housing Loan'),
('motorcycle-loan-page/','Motorcycle Loan','Vehicle Loan'),('ofw-loan-page/','OFW Loan','Other Loan'),
('salary-loan-page/','Salary Loan','Salary Loan'),('sustainable-financing-page/','Sustainable Financing','Other Loan'),
('loans/pension','Pension Loan (PVAO)','Pension Loan')]
for slug,name,cat in iccb:
 src='https://ichooseiccb.com/'+slug;ls=lines(src);endwords=['Other Loan Products','Other Loans','Explore Other Loans','Explore Other Loans']
 b=next((i-1 for i,t in ls if t in endwords),ls[-1][0])
 p=product('SB-019',name,cat,src,block(src,3,b),f'Own product C3–C{b}, recommendation carousel excluded')
 classify(p,src,3,b)
 req=next((i for i,t in ls if t in ['Requirements','Eligibility & Requirements','Basic Requirements']),None)
 if req:
  end=next((i-1 for i,t in ls if i>req and t in ['Loan Summary','How to Apply']),min(req+12,b))
  setfield(p,'Documentary Requirements',src,req,end)
 if name in ['Agricultural Loan','Housing Loan','Sustainable Financing']:setfield(p,'Loan Term',src,11,12)
 if name in ['Car Loan','Motorcycle Loan']:setfield(p,'Loan Term',src,11,12)
 p['Review Flags']='UNDATED_PRODUCT_PAGE_WITH_PLACEHOLDER_FORM_LINKS_IN_SITE; RATE_TERMS_REQUIRE_BANK_CONFIRMATION'
issue('P3-ICCB-TEMPLATES','SB-019','Site links contain YOUR_FORM_URL_HERE.pdf (404) alongside detailed undated loan pages.','Retain officially published names/wording, flag template quality and current terms for bank inquiry. Never treat unlabeled crop 0% graphics as zero-interest loans.','https://ichooseiccb.com/agricultural-loan-page/')
src='https://ichooseiccb.com/agricultural-loan/'
for name,a,b in [('Crop Production Loan',41,64),('Livestock, Poultry & Fisheries Loan',65,83),('Facility Loan',84,105)]:
 p=product('SB-019',name,'Agricultural Loan',src,block(src,a,b),f'Original agriculture product section C{a}–C{b}')
 p['Review Flags']='UNLABELED_CROP_PERCENT_GRAPHICS_NOT_INTEREST_RATES; SOURCE_FAMILY_SUBPRODUCT'
 # Unlabeled graphical percentages are retained in raw details, never assigned to Interest Rate.

# Producers is included because explicitly requested, retaining its canonical thrift type.
src='https://www.producersbank.com.ph/deposit-2/'
tab={i:rr for i,t,rr in table_data(src)}
for ti in [1,2]:
 rr=tab[ti];heads=rr[0]
 for ri,row in enumerate(rr[1:],2):
  name=row[0];cat='Checking' if ti==1 else 'Basic Deposit Account' if name=='Basic Deposit Account' else 'Savings'
  p=product('SB-028',name,cat,src,locator=f'HTML table {ti}, row {ri}; table section disambiguates Corporate')
  if name=='Corporate':p['Product Name Basis']='Exact row label Corporate within Regular Savings Deposit; not an institution-wide product label'
  for h,v in zip(heads[1:],row[1:]):
   f={'Opening Amount':'Minimum Opening Deposit','Required Maintaining Balance':'Maintaining Balance','Minimum Balance to Earn Interest':'Minimum Balance to Earn Interest','Interest Rate':'Interest Rate'}.get(h,h)
   claim(p,f,h+': '+v,src,f'HTML table {ti}, row {ri}, header {h}',effective='2026-02-24')
  p['Effective Date']='2026-02-24'
  if name=='Basic Deposit Account':p['Review Flags']='PHP100_MAINTAINING_BALANCE_VS_BSP_BDA_CATEGORY_DEFINITION; REQUIRES_DIRECT_INQUIRY'
p=product('SB-028','Tiered Savings Deposit','Savings',src,block(src,123,151),'C123–C151')
setfield(p,'Minimum Opening Deposit',src,128,129);setfield(p,'Maintaining Balance',src,130,131)
setfield(p,'Interest Rate',src,134,151);p['Effective Date']='2026-02-24'
for name,cat,a,b,ti in [('Premium Peso Time Deposit','Time Deposit',153,174,3),('5½ Year Time Deposit','Time Deposit',175,184,None),
('Special Time Deposit Account','Time Deposit',185,194,4),('FCDU Savings Deposit','Savings',195,211,5),('FCDU Time Deposit','Time Deposit',212,221,6)]:
 p=product('SB-028',name,cat,src,block(src,a,b),f'C{a}–C{b}');classify(p,src,a,b);p['Effective Date']='2026-02-24'
 if ti:
  tableclaims(p,src,ti,tab[ti],name)
  claim(p,'Interest Rate',json.dumps(tab[ti],ensure_ascii=False),src,f'HTML table {ti}; rates by amount/term, per-annum statement C227',effective='2026-02-24')
  if ti in [3,6]:claim(p,'Loan Term',json.dumps(tab[ti],ensure_ascii=False),src,f'HTML table {ti}; deposit placement term, not a loan')
 if ti==5:
  setfield(p,'Minimum Opening Deposit',src,207);setfield(p,'Transaction Fees',src,197,199)
  setfield(p,'Interest Rate',src,209)
 if name=='5½ Year Time Deposit':setfield(p,'Minimum Opening Deposit',src,177,178);setfield(p,'Interest Rate',src,179,184);setfield(p,'Loan Term',src,176)
src='https://www.producersbank.com.ph/loans/'
producers_loans=[('Agricultural Loan','Agricultural Loan',63,88),('Angat Negosyo Loan — Commercial & SME','Business Loan',90,112),
('Teacher’s Salary Loan','Salary Loan',119,127),('Teacher’s Bonus Loan','Salary Loan',128,135),
('Auto Loan','Vehicle Loan',136,145),('Housing Loan','Housing Loan',146,153),
('LGU Salary Loan','Salary Loan',154,160),('Cash Secured Loan','Other Loan',161,166)]
for name,cat,a,b in producers_loans:
 p=product('SB-028',name,cat,src,block(src,a,b),f'Loan section C{a}–C{b}');classify(p,src,a,b);p['Effective Date']='2026-02-24'
 if name=='Agricultural Loan':
  setfield(p,'Interest Rate',src,63,87);setfield(p,'Loan Term',src,63,87)
 if name.startswith('Angat Negosyo'):
  setfield(p,'Interest Rate',src,90,108);setfield(p,'Loan Amount',src,106,108);setfield(p,'Documentary Requirements',src,196,218)
  setfield(p,'Processing Fees',src,205)
 if name=='Teacher’s Salary Loan':
  setfield(p,'Interest Rate',src,123,125);setfield(p,'Loan Term',src,121,122)
  claim(p,'Loan Amount','Up to ₱500,000', 'https://www.producersbank.com.ph/','Homepage Teacher salary featured panel, maximum loanable amount; not a deposit amount')
 if name=='Teacher’s Bonus Loan':setfield(p,'Interest Rate',src,128,135);setfield(p,'Loan Term',src,128,135)
 if name=='Auto Loan':
  setfield(p,'Interest Rate',src,138,140);setfield(p,'Loan Amount',src,141,143);setfield(p,'Documentary Requirements',src,186,195)
  p['Review Flags']='MAX80PERCENT_FINANCING_VS_EMPLOYEE_CHECKLIST30PERCENT_EQUITY; SCOPE_REQUIRES_CONFIRMATION'
 if name=='Housing Loan':
  setfield(p,'Interest Rate',src,146,153);setfield(p,'Loan Term',src,148);setfield(p,'Documentary Requirements',src,169,185);setfield(p,'Processing Fees',src,178)
  p['Review Flags']='DEVELOPER_MIN20PERCENT_VS_EMPLOYEE30PERCENT_EQUITY; DISTINCT_SCOPES_RETAINED'
 if name=='LGU Salary Loan':setfield(p,'Loan Term',src,156,157);setfield(p,'Interest Rate',src,158,160)
 if name=='Cash Secured Loan':setfield(p,'Loan Amount',src,161,162);setfield(p,'Interest Rate',src,165,166)
for ti,t,rr in table_data(src):tableclaims(None,src,ti,rr,'Agricultural / Angat Negosyo source table; complete source headings retained')
src='https://www.producersbank.com.ph/other-services/'
for name,cat,a,b in [('InstaPay','Digital Banking Service',52,72),('PESONet','Digital Banking Service',73,75),('ECPay','Payment Service',76,78),
('Western Union','Remittance',79,81),('Payroll Services','Payment Service',82,85)]:
 p=product('SB-028',name,cat,src,block(src,a,b),f'Official service section C{a}–C{b}; logo/name/description')
 if name=='InstaPay':
  setfield(p,'Transaction Fees',src,53,56)
  p['Review Flags']='BANK_UNDATED_PHP25_VS_BSP_2026_10_31_PHP10; SOURCE_CLIENT_CHANNEL_SCOPE_UNRESOLVED'
  issue('P3-PRODUCERS-INSTAPAY','SB-028','Official bank service page PHP25 differs from Phase 2 BSP PHP10 InstaPay cells.','Keep both dated/source scopes; no automatic replacement; requires direct bank inquiry.',src)
issue('P3-PRODUCERS-BDA','SB-028','Bank deposit table PHP100 maintaining balance for BDA differs from BSP category no-maintaining definition.','Preserve bank-specific disclosure and regulatory definition, hold reconciliation.','https://www.producersbank.com.ph/deposit-2/')
issue('P3-PRODUCERS-SITE-QUALITY','SB-028','Homepage includes test property and zero animated financial counters.','Do not collect placeholder/test values; retain dated product tables separately and require bank confirmation for exceptions.','https://www.producersbank.com.ph/')
# Reuse preserved BSP evidence rather than re-download mutable same-URL documents.
for tag,url,file in [('BDA','https://www.bsp.gov.ph/Lists/Directories/Attachments/18/BDA.pdf','BSP_BDA.pdf'),
('DEMAND','https://www.bsp.gov.ph/Lists/Directories/Attachments/6/demand.pdf','BSP_DEMAND.pdf'),
('TRANSFER','https://www.bsp.gov.ph/PaymentAndSettlement/Fees.pdf','BSP_TRANSFER.pdf')]:
 sid='PH2-CARRIED-'+tag;f=ROOT/'datasets/01_Official_Sources/Phase_02_BSP'/file
 rr={'Source_ID':sid,'Bank_ID':'REGULATOR','Requested_URL':url,'Resolved_URL':url,'Access_Date':'2026-11-28','Access_Timezone':'Asia/Taipei',
 'HTTP_Status':200,'File':f.relative_to(ROOT).as_posix(),'SHA256':sha(f),'Status':'CARRIED_FORWARD_IMMUTABLE_PHASE2_SOURCE','Bytes':f.stat().st_size}
 sources.append(rr);byid[sid]=rr
bdas=load(ROOT/'datasets/03_Cleaned_Data/Phase_02_BSP/bda_products.json')
for r in bdas:
 bid=r['Bank_ID']
 if bid not in scope:continue
 regulatory.append({'Bank ID':bid,'Evidence Type':'BSP NAMED BDA LIST','Product Name Original':r['Product_Name'],'Source URL':r['Source_URL'],'Page':r['Page'],'As Of':'Q2 2026','Access Date':'2026-11-28','Source File':r['Source_File'],'Source SHA256':r['Source_SHA256'],'Scope':'Dated list membership; no current bank-specific tariff inherited'})
 if bid in ['SB-010','SB-033','SB-035','SB-036']:
  p=product(bid,r['Product_Name'],'Basic Deposit Account','PH2-CARRIED-BDA',locator=f'BSP BDA page {r["Page"]}, source entry {r["Source_Number"]}')
  p['Product Status']='BSP_LISTED_AS_OF_Q2_2026_CURRENT_BANK_OFFER_NOT_RECONFIRMED'
  p['Review Flags']='NO_VERIFIED_PRODUCT_WEBSITE; REQUIRES_DIRECT_BANK_INQUIRY_FOR_TERMS'
  p['Source As Of']='Q2 2026'
for typ,fn in [('DEMAND','demand_regulatory_listings'),('TRANSFER','transfer_fees')]:
 for r in load(ROOT/'datasets/03_Cleaned_Data/Phase_02_BSP'/(fn+'.json')):
  if r['Bank_ID'] not in scope:continue
  regulatory.append({'Bank ID':r['Bank_ID'],'Evidence Type':'BSP REGULATORY DEMAND LIST' if typ=='DEMAND' else 'BSP TRANSFER DISCLOSURE',
  'Source URL':r['Source_URL'],'Page':r['Page'],'As Of':r['Document_As_Of'],'Access Date':'2026-11-28','Source File':r['Source_File'],'Source SHA256':r['Source_SHA256'],
  'Rail':r.get('Rail'),'Client':r.get('Client'),'Fee Original':r.get('Fee_Original'),'Availability':r.get('Availability'),'Conditions':r.get('Conditions'),
  'Scope':'Demand authorization/list is not a named checking product; transfer fee stays client/rail specific'})
# PDIC identity-only row evidence, never product availability inferred from directory.
pdic=source('SRC-D91D48965CF2')
pdicpages=load(ROOT/pdic['PDF_Pages_File'])
identity_terms={
'SB-001':['Asenso Rural Bank of Bautista'],'SB-003':['Banco Sual'],'SB-005':['Bayanihan Bank'],
'SB-008':['BHF Rural Bank'],'SB-010':['Camiling Rural Bank'],'SB-015':['CSFirst Bank'],
'SB-017':['First Isabela Cooperative Bank'],'SB-018':['GM Bank of Luzon'],'SB-019':['Ilocos Consolidated Cooperative Bank'],
'SB-024':['Pangasinan Bank (A Rural Bank)'],'SB-032':['Rural Bank of Alaminos'],'SB-033':['Rural Bank of Anda'],
'SB-034':['Rural Bank of Angeles'],'SB-035':['Rural Bank of Balungao'],'SB-036':['Rural Bank of Bayambang'],
'SB-037':['Rural Bank of Bolinao'],'SB-038':['Rural Bank of Central Pangasinan'],'SB-039':['Rural Bank of Mangaldan'],
'SB-040':['Rural Bank of Rosario'],'SB-042':['Summit Bank (Rural Bank of Tublay']}
for bid,aliases_ in identity_terms.items():
 for page in pdicpages:
  for line in page['text'].splitlines():
   if any(alias.casefold() in line.casefold() for alias in aliases_):
    regulatory.append({'Bank ID':bid,'Evidence Type':'PDIC IDENTITY ONLY','Source URL':pdic['Requested_URL'],'Source File':pdic['File'],
    'Source SHA256':pdic['SHA256'],'Page':page['page'],'As Of':'2024-01-02','Access Date':'2026-11-29','Exact Evidence':line,
    'Scope':'Historical insured-bank directory identity evidence; not current operating-status or product proof'})

# Explicit additional source names: preserve family/variant granularity and currentness.
p=product('SB-008','OTHER PERSONAL CONSUMPTION LOANS','Personal Loan','https://www.bhfruralbank.com/products/',locator='Official WE GRANT list, final named loan category')
p['Product Granularity']='Published loan family; no invented individual loan program'
for name in ['Palengke Loan','Hold-Out Loan']:
 src='https://ruralbankofrosariolu.com/loans/'
 p=product('SB-040',name,'Business Loan' if name=='Palengke Loan' else 'Other Loan',src,locator='Official loan page named option within MSME / Other Loan Options')
 p['Product Granularity']='Source-listed option within a wider loan family; terms require inquiry'
p=product('SB-017','Salary Loan','Salary Loan','https://www.ficobank.com/',locator='Official home Loan Products entry; linked salary.htm returns 404')
p['Product Status']='OFFICIAL_NAVIGATION_NAME_ONLY_CURRENT_OFFER_NOT_VERIFIED'
p['Review Flags']='BROKEN_SALARY_DETAIL_LINK; REQUIRES_DIRECT_BANK_INQUIRY'
p=product('SB-017','Purchase of Receivables','Business Loan','https://www.ficobank.com/LoanProducts/commercial_loan.htm',locator='Official loan navigation label; linked Purchase.htm returns 404')
p['Product Status']='OFFICIAL_NAVIGATION_NAME_ONLY_CURRENT_OFFER_NOT_VERIFIED'
p['Review Flags']='BROKEN_PURCHASE_DETAIL_LINK; REQUIRES_DIRECT_BANK_INQUIRY'
issue('P3-FICO-BROKEN-PRODUCTS','SB-017','Salary Loan and Purchase of Receivables are named in official navigation but their detail links return 404.','Name-only candidates, not confirmed current offerings; no terms inferred.','https://www.ficobank.com/')
# Rosario links this bank-wide legacy identification guidance from its deposit services.
rosids='https://ruralbankofrosariolu.com/valid-identification-documents/'
for p in products:
 if p['Bank ID']=='SB-040' and p['Product Category'] in ['Savings','Basic Deposit Account','Checking','Time Deposit']:
  setfield(p,'Documentary Requirements',rosids,1,41)
  p['Review Flags']='BANK_WIDE_ID_GUIDANCE_CITES_2011_CIRCULAR; CURRENT_ACCEPTABLE_IDS_REQUIRE_BANK_CONFIRMATION'
issue('P3-ROSARIO-ID-GUIDANCE','SB-040','Deposit services link identification guidance citing Circular 706 (2011).','Keep bank-wide ID document list with its legacy scope; not a current regulatory compliance guarantee or exhaustive product-specific checklist.',rosids)
# Write only new Phase 3 outputs and preserve ID allocation for repeatable continuation.
dump(registryfile,registry)
dump(CLEAN/'product_catalog.json',products);dump(CLEAN/'claim_evidence.json',claims)
dump(CLEAN/'product_terms_variants.json',terms);dump(CLEAN/'regulatory_evidence.json',regulatory)
dump(CLEAN/'unresolved_issues.json',issues);dump(CLEAN/'responsive_table_duplicates.json',duplicates)
dump(CLEAN/'source_register.json',sources)
for name,data in [('product_catalog',products),('claim_evidence',claims),('product_terms_variants',terms),('regulatory_evidence',regulatory),('unresolved_issues',issues),('responsive_table_duplicates',duplicates)]:
 csvout(CLEAN/(name+'.csv'),data)
print(json.dumps({'products':len(products),'claims':len(claims),'terms':len(terms),'regulatory_rows':len(regulatory),'issues':len(issues),'banks_with_named_products':len({p['Bank ID'] for p in products}),'range':[min(p['Unique Product ID'] for p in products),max(p['Unique Product ID'] for p in products)]},indent=2))
