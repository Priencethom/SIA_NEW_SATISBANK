"""Explicit, reviewable Phase 4 curation recipes. Run with phase04_build.py."""
from phase04_model import *
def A(b,name,cat,sid,fields=None,**kw):
 p=P(b,name,cat,sid,**kw)
 for f,spec in (fields or {}).items():
  if isinstance(spec,tuple):F(p,f,spec[0],needle=spec[1],locator=spec[2] if len(spec)>2 else None)
  else:F(p,f,spec,needle=name,locator=p['Evidence Locator']+'; product section and labelled field')
 return p
def dep(b,name,sid,opening,maint,earn,rate,locator=None,**kw):
 p=P(b,name,kw.pop('cat','Savings'),sid,locator=locator,**kw)
 for f,v in [('Minimum Opening Deposit',opening),('Maintaining Balance',maint),('Minimum Balance to Earn Interest',earn),('Interest Rate',rate)]:
  if v is not None:F(p,f,v,locator=locator or p['Evidence Locator']+'; labelled product financial details',basis='p.a. only if expressly stated in value; no annualization')
 return p

# Bank of Commerce: eight separate deposit products; no numerical rate inferred from a link.
sid='S4-F563EDADC782'
names=['Savings Account Plus','Savings Account with Passbook','Savings Account with ATM Debit Card','SikapPinoy','Junior Smart Savers','US Dollar Savings Account','Euro Savings Account','Yuan Savings Account']
for i,name in enumerate(names,1):
 rows=table(sid,i);p=P('SB-004',name,'Savings',sid)
 for j,row in enumerate(rows,1):
  V(p,sid,'Published deposit conditions',[row[0]],[row[1]],f'HTML table {i}, row {j}')
  if 'Initial deposit' in row[0]:
   for f in ['Minimum Opening Deposit','Maintaining Balance']:F(p,f,row[1],locator=f'HTML table {i}, row {j}')
  elif 'earn interest' in row[0]:F(p,'Minimum Balance to Earn Interest',row[1],locator=f'HTML table {i}, row {j}')
  elif row[0]=='Interest rate':F(p,'Interest Rate','Rate not stated on product page; follow Rates and Fees / inquire bank',locator=f'HTML table {i}, row {j}',verification='REQUIRES_DIRECT_BANK_INQUIRY')
p=A('SB-004','Mastercard EMV Debit Card','Debit Card','S4-8787795A1536',needle='Debit Card')
F(p,'Debit Card Availability','Published Mastercard EMV debit-card service',needle='Debit Card')
for name in ['Auto Loan','Home Loan','Salary Loan']:
 A('SB-004',name,'Auto Loan' if name=='Auto Loan' else 'Housing Loan' if name=='Home Loan' else 'Salary Loan','S4-0CE7C94ED0C8')
sid='S4-F290E33CB2E5'
for name,fee in [('BankCom Classic Mastercard','PHP 1,500 annually'),('BankCom Gold Mastercard','PHP 3,000 annually'),('BankCom Platinum Mastercard','PHP 4,000; starred PHP 5,000'),('BankCom World Mastercard','PHP 5,000; starred PHP 6,000'),('Cash Installment Card','PHP 2,400 billed PHP 200 monthly over 12 months')]:
 needle='CLASSIC' if 'Classic' in name else 'GOLD' if 'Gold' in name else 'PLATINUM' if 'Platinum' in name else 'WORLD' if 'World' in name else 'CASH INSTALLMENT CARD'
 p=P('SB-004',name,'Credit Card',sid,needle=needle,notes='Fee table includes starred alternative principal fees; effective qualification must be checked in full source. Do not assume a uniform current amount.')
 F(p,'Annual Credit Card Fee',fee,locator='HTML table 1, Annual Membership Fee / Principal Card row; retain asterisk qualifications',kind='PUBLISHED_WITH_QUALIFICATION')
 F(p,'Interest Rate','3% per month',locator='HTML table 1 Finance Charge / Interest Rate Per Month',basis='MONTHLY_CARD_FINANCE_CHARGE')
 for t in [1,2]:
  rows=table(sid,t)
  for j,row in enumerate(rows):
   if j<2:continue
   if t==1 and j>5:continue
   V(p,sid,'Card fee matrix; use original product columns',rows[1] if t==1 and len(rows[1])==len(row) else [str(x) for x in range(len(row))],row,f'HTML table {t}, row {j+1}',notes='Matrix is evidence, not an assumed allocation of merged cells.')
issue('SB-004','Starred credit-card fee alternatives','Platinum/World tariff has starred alternatives; current applicable fee and footnote timing require bank confirmation.','P1')

# BPI deposit-rate tables. Rowspan/tier continuations preserved in evidence variants.
sid='S4-181390D26788'
sp=BeautifulSoup((ROOT/source(sid)['File']).read_bytes(),'html.parser')
for i,t in enumerate(sp.find_all('table')[:12],1):
 name=next(h.get_text(' ',strip=True) for h in t.find_all_previous(['h2','h3','h4']) if h.get_text(strip=True))
 if name=='Maxi Saver':name='Maxi-Saver' # currency variant of the same named family
 p=P('SB-009',name,'Checking' if i in [6,7] else 'Savings',sid,needle=name if name!='Maxi-Saver' or i==5 else 'Maxi Saver',notes='Currency, document form, balance tier and withdrawal conditions are retained in Rate Balance Variants. No parent/child identity inferred.')
 rows=table(sid,i);form='Not specified';prev=None
 for j,row in enumerate(rows[1:],2):
  if len(row)==1:
   if '%' not in row[0]:form=row[0]
   else:F(p,'Rate Conditions',row[0],locator=f'HTML table {i}, row {j}',kind='CONDITIONAL_BONUS')
   continue
  if len(row)>=4:
   values=row[:3]+[row[-1]]
   cols=['Opening deposit','Minimum monthly ADB','Daily balance to earn interest','Annual interest rate']
   prev=values[:3]
   V(p,sid,form+(' / '+row[-2] if len(row)>4 else ''),cols,values,f'HTML table {i}, row {j}',basis='GROSS_DEPOSIT_RATE_PA; see source footnotes',notes='^Maintaining balance waiver and remittance / withdrawal conditions remain applicable.')
   for f,v in zip(['Minimum Opening Deposit','Maintaining Balance','Minimum Balance to Earn Interest','Interest Rate'],values):
    F(p,f,v,locator=f'HTML table {i}, row {j}',variant=form,basis='PER_ANNUM_AS_LABELLED',kind='REGULAR_WITH_SOURCE_FOOTNOTES')
  elif len(row)==2 and prev:
   V(p,sid,form+' / tier continuation',['Balance tier','Annual interest rate'],row,f'HTML table {i}, row {j}',basis='PER_ANNUM',notes='Opening / maintaining thresholds inherited only from same explicit rowspan group.')
   F(p,'Interest Rate',row[0]+': '+row[1],locator=f'HTML table {i}, row {j}',variant=form,basis='PER_ANNUM')
p=dep('SB-009','Regular Savings','S4-82AD3F1E5225','PHP 3,000','PHP 3,000','PHP 5,000','0.0625% p.a.',needle='Regular Savings')
for name,cat,sid,needle in [
 ('BPI Personal Loan','Personal Loan','S4-BAC6D489E0A9','Personal Loan'),
 ('BPI Auto Loan','Auto Loan','S4-FF4B8AE7FE22','Auto Loan'),
 ('BPI Housing Loan','Housing Loan','S4-97F258284CB8','Housing Loan')]:P('SB-009',name,cat,sid,needle=needle)
p=next(p for p in PRODUCTS if p['Bank ID']=='SB-009' and p['Official Product Name']=='BPI Personal Loan')
F(p,'Interest Rate','Maximum ACR 28.67% annually',needle='maximum annual contractual',basis='ANNUAL_CONTRACTUAL_RATE_MAXIMUM')
F(p,'Processing Fees','PHP 1,500 deducted from proceeds',needle='one-time processing fee')
F(p,'Loan Term','12 to 36 months',needle='12 to 36 months')
sid='S4-A01E4CB86CBF'
cardnames=['BPI Visa Signature Card','BPI Robinsons Cashback Card','BPI Platinum Rewards Card','BPI Gold Rewards Card','BPI Amore Cashback Card','BPI Rewards Card','BPI Petron Card','BPI Edge Card','BPI Family Credit Card','BPI Corporate Card','BPI eCredit Card','BPI Omni Card','BPI Free+ Card']
rows=table(sid,1)
for j,row in enumerate(rows[1:],2):
 if j-2>=len(cardnames):break
 name=row[0];p=P('SB-009',name,'Credit Card',sid,needle=row[0],publication='2026-07',notes='Source updated July 2026. Fees may be yearly or monthly; first-year and supplementary waivers apply as published.')
 V(p,sid,'Principal and supplementary tariff',rows[0],row,f'HTML table 1, row {j}',basis='PER_YEAR_OR_MONTH_AS_SOURCE_LABELLED')
 F(p,'Annual Credit Card Fee',row[1],locator=f'HTML table 1, row {j}, principal fee',basis='MONTHLY_MEMBERSHIP' if 'month' in row[1].lower() else 'ANNUAL_MEMBERSHIP_AS_LABELLED')
# Debit and digital service existence is separate from deposit balance requirements.
p=P('SB-009','BPI Debit Mastercard','Debit Card','S4-00A93D29016C',needle='Debit')
F(p,'Debit Card Availability','Official debit-card service publication',needle='Debit')

# EastWest: all deposit rows, with explicit account/client/currency qualifiers.
sid='S4-25DDEE637FDF'
ewproducts={}
for ti in range(1,5):
 rows=table(sid,ti)
 for j,row in enumerate(rows[1:],2):
  if len(row)!=5:continue
  name=row[0];p=P('SB-016',name,'Checking' if ti==2 else 'Savings',sid,needle=name,notes='Bonus rates require stated withdrawal conditions. Individual/corporate and foreign currency requirements remain distinct.')
  ewproducts[name]=p
  V(p,sid,'Product/client/currency conditions',rows[0],row,f'HTML table {ti}, row {j}',basis='PER_ANNUM_DEPOSIT',notes='Do not treat bonus-rate eligibility as automatic.')
  for f,v in zip(['Minimum Opening Deposit','Maintaining Balance','Minimum Balance to Earn Interest','Interest Rate'],row[1:]):F(p,f,v,locator=f'HTML table {ti}, row {j}',basis='PER_ANNUM_DEPOSIT' if f=='Interest Rate' else 'ORIGINAL_DENOMINATION',kind='CONDITIONAL_BONUS_OR_BASE' if 'bonus' in v.lower() else 'REGULAR_AS_PUBLISHED')
for ti,name in [(5,'Peso Time Deposit'),(6,'Online Peso Time Deposit'),(7,'Long Term PhP Time Deposit'),(8,'USD Time Deposit')]:
 rows=table(sid,ti);p=P('SB-016',name,'Time Deposit',sid,needle='Online Peso Time Deposit' if ti==6 else name)
 for j,row in enumerate(rows,1):
  if not any('%' in v for v in row):continue
  cols=rows[1] if ti==6 else rows[0]
  if len(cols)==len(row):V(p,sid,'Amount range and placement tenor',cols,row,f'HTML table {ti}, row {j}',basis='RATE_PERIODICITY_CONFIRM_WITH_BANK',kind='ONLINE_BONUS_INCLUDED' if ti==6 else 'REGULAR_AS_PUBLISHED',notes='Online table explicitly includes 0.25% bonus; do not add it a second time.')
 F(p,'Interest Rate','Published amount/tenor matrix; see Rate Balance Variants',locator=f'HTML table {ti}',basis='SOURCE_TABLE_NO_CONVERSION',kind='ONLINE_BONUS_INCLUDED' if ti==6 else 'REGULAR_AS_PUBLISHED')
for name,cat,sid in [
 ('Personal Loan','Personal Loan','S4-42C1E9CA796A'),('Auto Loan','Auto Loan','S4-6B92330CF217'),('Home Loan','Housing Loan','S4-BC926CC3B19E'),
 ('Platinum Mastercard','Credit Card','S4-3CC614FEF5EF'),('Priority Visa Infinite','Credit Card','S4-E63196859810'),('foodpanda Visa','Credit Card','S4-1B4E8577DFD8'),
 ('Visa Platinum','Credit Card','S4-B8EF4BDFE431'),('EveryDay Titanium Mastercard','Credit Card','S4-96064CB2653F'),('JCB Gold','Credit Card','S4-DF9FD44E0562'),
 ('Dolce Vita Titanium Mastercard','Credit Card','S4-1C092DA1FFF1'),('EastWest Puregold Always Panalo Visa','Credit Card','S4-13D5FDE9B559'),
 ('Visa Debit Card','Debit Card','S4-FA01632F3EC8'),('Visa Infinite Debit Card','Debit Card','S4-F5A0BA68646A'),('Visa Platinum Debit Card','Debit Card','S4-235E18C125F7')]:
 P('SB-016',name,cat,sid,needle='foodpanda' if 'foodpanda' in name else name)
p=next(p for p in PRODUCTS if p['Bank ID']=='SB-016' and p['Official Product Name']=='Personal Loan')
F(p,'Loan Amount','PHP 25,000 to PHP 3,000,000',needle='3,000,000')
F(p,'Loan Term','12 to 60 months',needle='60 Months')
F(p,'Interest Rate','Monthly add-on from 1.79%; stated EIR 39.79% p.a.; depends on borrower and loan',needle='Monthly add-on',basis='MONTHLY_ADD_ON_AND_ANNUAL_EIR_SEPARATE')
F(p,'Eligibility Requirements','Philippine citizen or permanent-resident foreigner; age 21 at application to 65 at maturity; PHP25,000 monthly or PHP300,000 annual basic income; landline and mobile required',needle='Applicant must:',locator='C61-C65')
F(p,'Documentary Requirements','Online application and valid digitized photo/signature ID; see additional bank requirements',needle='Completely filled-out')
for p in [p for p in PRODUCTS if p['Bank ID']=='SB-016' and p['Product Category']=='Credit Card']:
 ls=lines(p['Source ID'])
 for i,l in enumerate(ls):
  if 'annual' in l.lower() and any(z in l.lower() for z in ['fee','membership']):
   val='; '.join(re.sub(r'^C\d+: ','',x) for x in ls[i:i+3])
   if len(val)<350 and any(z in val.lower() for z in ['free','waiv','php','₱','fee']):F(p,'Annual Credit Card Fee',val,locator=l.split(':')[0]+' and next two lines',kind='PUBLISHED_WITH_CONDITIONS');break

# Metrobank single-product pages; retain card-versus-deposit identities.
for name,cat,sid,needle in [
 ('eSavings','Savings','S4-E9104A5FDC0C','eSavings'),
 ('Regular Savings Account with Debit Card','Savings','S4-7DDA7EA71805','Regular Savings'),
 ('Regular Savings Account with Passbook','Savings','S4-625A4C5C7D04','Regular Savings'),
 ('Spark Savings Account','Savings','S4-B695AB238AE5','Spark'),
 ('Fun Savers Club','Savings','S4-5A66C51FBE11','Fun Savers Club'),
 ('US Pensioner Savings Account','Savings','S4-7AD3E4F5FE8E','Pensioner'),
 ('SSS Pensioner Savings Account','Savings','S4-50688628E7A4','Pensioner'),
 ('OFW Savings Account','Savings','S4-037B27234CBC','OFW'),
 ('USD Savings Account','Savings','S4-CCDEF6CCE63B','Savings'),
 ('Checking Account','Checking','S4-31C60C8AE093','Checking'),
 ('Time Deposit Account','Time Deposit','S4-F0858AE01F86','Time Deposit'),
 ('Metrobank Debit Mastercard','Debit Card','S4-BDCD05DC94D5','Debit'),
 ('Home Loan','Housing Loan','S4-90BD1E48C898','Home Loan'),('Car Loan','Auto Loan','S4-AC01A87D3F2A','Car Loan'),
 ('Personal Loan','Personal Loan','S4-56EFF6F53616','Personal Loan')]:P('SB-023',name,cat,sid,needle=needle)
p=next(p for p in PRODUCTS if p['Bank ID']=='SB-023' and p['Official Product Name']=='Personal Loan')
F(p,'Loan Amount','PHP20,000 to PHP2 million, subject to credit approval',needle='2M')
F(p,'Loan Term','12 to 36 months',needle='repayment period')
F(p,'Processing Fees','PHP1,500 disbursement fee; 0.75% DST when loan exceeds PHP250,000',needle='Disbursement Fee')
F(p,'Interest Rate','APR 30.516% to 33.317% as published; 1.25% monthly add-on in worked example is illustrative',needle='Minimum APR',basis='ANNUAL_APR; EXAMPLE_ADD_ON_NOT_GENERAL_RATE')
F(p,'Eligibility Requirements','Filipino; age21 at application to65 at maturity; annual gross income PHP250,000; credit card; regular employment1year or business2years; subject to credit evaluation',needle='eligibility criteria')
F(p,'Documentary Requirements','One valid ID in published application flow; bank may request more',needle='just 1 valid ID')
# Candidate product pages may contain label/value tables. Only semantic two-cell rows are promoted.
def labelled_rows(p):
 s=source(p['Source ID'])
 if not s.get('Tables_File'):return
 patterns=[('Minimum Opening Deposit',r'initial deposit|opening balance|initial placement'),('Maintaining Balance',r'maintaining balance|minimum.*ADB'),('Minimum Balance to Earn Interest',r'balance to earn interest'),('Interest Rate',r'interest rate'),('Loan Term',r'loan term|payment term'),('Processing Fees',r'processing fee|disbursement fee')]
 for t in read(ROOT/s['Tables_File']):
  for j,row in enumerate(t['Rows'],1):
   if len(row)!=2 or not row[1] or not re.search(r'\d|none|free|waive|prevailing|branch',row[1],re.I):continue
   for f,pat in patterns:
    if re.search(pat,row[0],re.I):
     F(p,f,row[1],locator=f"HTML table {t['Table']}, row {j}",basis='AS_LABELLED_NO_CONVERSION')
for p in list(PRODUCTS):
 if p['Bank ID']=='SB-023' and p['Product Category'] in ['Savings','Checking','Time Deposit','Housing Loan','Auto Loan']:labelled_rows(p)

# Embedded public JSON: the server HTML includes Metrobank's disclosure accordion tables.
sid='S4-64B2BC752B4A'
d=read(RAW/(sid+'_embedded.json'))
base=d['props']['pageProps']['data']['articleDetailsPageV2']['articleDetailsPageV2']['pageContent']
for bi,component in enumerate(base):
 for ai,item in enumerate(component.get('accordionItems',[])):
  name=item.get('title') or item.get('heading') or item.get('accordionTitle')
  if not name:raise ValueError('Unnamed card accordion '+str(item.keys()))
  name=BeautifulSoup(name,'html.parser').get_text(' ',strip=True)
  if name.startswith('PSBank'):
   issue('SB-029','Co-branded issuer identity','Metrobank tariff includes PSBank Credit Mastercard. Kept in issuer SB-023 evidence; not represented as a PSBank-issued credit product.','P1')
  p=P('SB-023',name,'Credit Card',sid,locator=f'__NEXT_DATA__ pageContent[{bi}].accordionItems[{ai}].title',publication='2026-10-23')
  body=BeautifulSoup(item.get('body',''),'html.parser')
  for ti,t in enumerate(body.find_all('table'),1):
   for ri,tr in enumerate(t.find_all('tr'),1):
    cells=[c.get_text(' ',strip=True) for c in tr.find_all(['th','td'])]
    if len(cells)!=2:continue
    label,value=cells;loc=f'__NEXT_DATA__ pageContent[{bi}].accordionItems[{ai}].body table {ti} row {ri}'
    if 'Annual Fee' in label and ('Primary' in label or 'Principal' in label):
     F(p,'Annual Credit Card Fee',value,locator=loc,basis='ANNUAL_MEMBERSHIP')
    elif 'Interest Rate' in label or 'Finance Charge' in label:
     F(p,'Interest Rate',value,locator=loc,basis='SOURCE_MONTHLY_AND_ANNUAL_LABELS_RETAINED')
    elif 'Fee' in label or 'Charge' in label:
     F(p,'Transaction Fees',label+': '+value,locator=loc,basis='PER_TRANSACTION_OR_CONDITIONAL_AS_LABELLED')
sid='S4-E26CF5534076';d=read(RAW/(sid+'_embedded.json'))
p=next(p for p in PRODUCTS if p['Bank ID']=='SB-023' and p['Official Product Name']=='Personal Loan')
for bi,c in enumerate(d['props']['pageProps']['data']['articleDetailsPageV2']['articleDetailsPageV2']['pageContent']):
 if not c.get('bodyText'):continue
 soup=BeautifulSoup(c['bodyText'],'html.parser')
 for ti,t in enumerate(soup.find_all('table'),1):
  rows=[[x.get_text(' ',strip=True) for x in r.find_all(['th','td'])] for r in t.find_all('tr')]
  for ri,row in enumerate(rows[1:],2):
   if len(row)!=len(rows[0]):continue
   V(p,sid,'Regular personal loan tenor',rows[0],row,f'__NEXT_DATA__ pageContent[{bi}].bodyText table {ti} row {ri}',basis='MONTHLY_ADD_ON_SEPARATE_FROM_ANNUAL_CONTRACTUAL',notes='Article publication 2026-06-30; no multiplication or inferred EIR.')
   F(p,'Interest Rate',' / '.join(row),sid,locator=f'__NEXT_DATA__ pageContent[{bi}].bodyText table {ti} row {ri}',basis='TENOR_MONTHLY_ADD_ON_ANNUAL_ACR_DISTINCT',publication='2026-06-30',variant=row[0])

# City Savings: explicitly published local checking branch list includes Pangasinan.
p=dep('SB-013','Savings Account','S4-1552355F729F','PHP3,000','PHP3,000','PHP3,000','0.10% per annum')
F(p,'Documentary Requirements','Two valid IDs and opening deposit',needle='2 valid IDs')
F(p,'Transaction Fees','PHP150 replacement of damaged/lost ATM card or passbook; loss requires affidavit',needle='150.00')
p=dep('SB-013','Checking Account','S4-93E29020C72A','Personal PHP5,000; Corporate PHP10,000','Personal PHP5,000; Corporate PHP10,000','Not Applicable','Non-interest bearing')
F(p,'Eligibility Requirements','Savings account with bank maintained for at least six months',needle='6 months')
F(p,'Documentary Requirements','Two valid government IDs and opening deposit',needle='2 valid government IDs')
F(p,'Transaction Fees','PHP550 per checkbook',needle='550.00')
p['Pangasinan Availability']='Official product-page branch list includes Alaminos, Dagupan and Urdaneta; current branch/product access still reconfirm'
F(p,'Pangasinan Product Evidence','Checking-page full-branch list names Alaminos, Dagupan and Urdaneta',needle='Alaminos Branch',locator='C33-C82',verification='OFFICIAL_LOCAL_PRODUCT_LISTING_NOT_BRANCH_VISIT')
sid='S4-2E2BFD3072B6'
for name in ['Fixed Rate Time Deposit Account','Floating Rate Time Deposit Account']:
 p=P('SB-013',name,'Time Deposit',sid)
 ts=read(ROOT/source(sid)['Tables_File'])
 # Table headings repeat on desktop; select tables by row text / position and retain row conditions.
 for t in ts:
  rows=t['Rows']
  if not rows:continue
  text=' '.join(' '.join(r) for r in rows)
  if '30 - 59 days' in text and name.startswith('Fixed'):
   for ri,row in enumerate(rows,1):
    if any('%' in x for x in row):V(p,sid,'Placement balance and tenor',rows[0] if len(rows[0])==len(row) else [str(i) for i in range(len(row))],row,f"HTML table {t['Table']}, row {ri}",basis='DEPOSIT_RATE; SOURCE_TENOR_AND_TAX_CONDITIONS',notes='Fixed table effective date not separately disclosed.')
  if name.startswith('Floating') and '5.7500%' in text:
   for ri,row in enumerate(rows,1):
    if any('%' in x for x in row):V(p,sid,'Floating rate placement',rows[0] if len(rows[0])==len(row) else [str(i) for i in range(len(row))],row,f"HTML table {t['Table']}, row {ri}",basis='ANNUAL_FLOATING; RRP_PLUS_0.25_PA',effective='2026-11-03')
 if name.startswith('Floating'):
  F(p,'Interest Rate','5.7500% published floating matrix; bank formula RRP target policy rate plus0.25% p.a.',needle='5.7500%',effective='2026-11-03',basis='FLOATING_RATE_NOT_FIXED_PROMISE')
 else:F(p,'Interest Rate','Published balance/tenor table retained in variants; rates subject to change',needle='Fixed Rate Time Deposit Account',basis='NO_INFERRED_ANNUALIZATION')
for name,cat,sid,needle in [
 ("Teachers' Salary Loan",'Salary Loan','S4-DBC78D997525',"Teachers"),
 ('GSIS and SSS Pensionado Loan','Pension Loan','S4-BAC8BB8217B9','Pensionado'),
 ('Motorcycle Loan','Vehicle Loan','S4-11470AB77B3E','Motorcycle'),
 ('CitySavings Mobile App','Digital Banking','S4-C66C9B9B753A','Mobile')]:P('SB-013',name,cat,sid,needle=needle)
p=P('SB-013','Power Savings','Savings','S4-A99B1A196B87',status='TITLE_ONLY_DETAIL_NOT_VERIFIED',notes='Fetched page exposes title only. Original PRD-0046 preserved; no fresh financial claims.')
issue('SB-013','Power Savings incomplete page','Title is retrievable but product details are empty; no original terms overwritten.','P2',p['Product ID'])

# Citystate official product sections.
sid='S4-110764C44E48'
for name,opening,maint,earn,loc in [
 ('Peso Passbook Savings Account','Individual PHP500; Corporate PHP5,000','Individual PHP500; Corporate PHP5,000','Individual PHP1,000; Corporate PHP20,000','C7-C23'),
 ('Peso ATM Savings Account','PHP500','PHP500','PHP1,000','C24-C43'),
 ('Students Savers Beginners Club','PHP100',None,'PHP500','C48-C55'),
 ('Student Savers Teen Card','PHP200',None,'PHP1,000','C56-C70'),
 ('Dollar Savings Account','Individual USD100; Corporate USD500','Individual USD100; Corporate USD500','Individual USD200; Corporate USD1,000','C71-C89')]:
 dep('SB-014',name,sid,opening,maint,earn,None,locator=loc)
sid='S4-30A7D32364BF'
for name,cat,term,amount,needle in [
 ('Auto Loan','Auto Loan','1 to5 years','Minimum downpayment20% of vehicle price','Auto Loan'),
 ('Truck/Heavy Equipment Loan','Business Loan','1 to3 years','Minimum downpayment30% of vehicle price','Truck/Heavy Equipment'),
 ('Home Loan','Housing Loan','Up to15 years','Minimum PHP500,000; up to80% contract price accredited developer or70% appraised value direct applicant','Home Loan'),
 ('Commercial Loan','Business Loan',None,None,'Commercial Loan'),
 ('Jewelry Loan','Secured Personal Loan','120-day contract; flexible up to12months',None,'Jewelry Loan'),
 ('Salary Loan','Salary Loan','12 to36 months','Up to3x gross monthly salary','Salary Loan'),
 ('Back-To-Back Loan','Secured Personal Loan',None,None,'Back-To-Back')]:
 p=P('SB-014',name,cat,sid,needle=needle)
 if term:F(p,'Loan Term',term,needle=needle,locator=p['Evidence Locator']+'; matching loan section')
 if amount:F(p,'Loan Amount',amount,needle=needle,locator=p['Evidence Locator']+'; loan amount / downpayment labels')
 if name=='Jewelry Loan':F(p,'Interest Rate','2% per month; no penalty within120-day contract',needle='2% per month',basis='MONTHLY_LOAN_RATE')
 if name=='Salary Loan':F(p,'Eligibility Requirements','Employer must have payroll account with bank; salary-deduction repayment',needle='payroll accounts')
p=P('SB-014','CITY CASH ATM card','Debit Card','S4-110764C44E48',needle='CITY CASH ATM')
F(p,'Debit Card Availability','ATM card and cashless BancNet payment facility',needle='Cashless shopping')
p=P('SB-014','BancNet Online','Digital Banking','S4-F39B6DA6F157',needle='Bancnet')
F(p,'Digital Banking Availability','Official electronic-services publication',needle='Bancnet')

# Malayan: curated deposit variants and published loan documentation.
sid='S4-B4FBC51BC495'
for name,opening,maint,earn,rate,loc,cat in [
 ('MSB Kabuhayan Saver Account','PHP100','None','PHP2,500','0.1%; period not expressly labelled in this section','C20-C37','Savings'),
 ('MSB Junior Saver Account','PHP100','None','PHP2,500','0.1%; period not expressly labelled in this section','C38-C55','Savings'),
 ('MSB Preferred Peso Checking Account','PHP3,000','PHP3,000',None,None,'C56-C70','Checking'),
 ('MSB Preferred Peso Saver Account','PHP1,000','PHP1,000','Without automatic transfer PHP5,000; with automatic transfer PHP10,000','0.25%; period not expressly labelled','C71-C96','Savings'),
 ('MSB US Dollar Saver Account','USD100','USD100','Not Applicable','0%; period not expressly labelled','C97-C109','Savings')]:
 p=dep('SB-021',name,sid,opening,maint,earn,rate,locator=loc,cat=cat)
 F(p,'Documentary Requirements','Account form, two recent1x1 photos and one government photo ID',locator='C110-C119')
sid='S4-8E7EBDD5B7CF'
for name,opening,term,loc in [
 ('Flexi Time Deposit','Below1year PHP5,000; one year/up PHP100,000','Below1year or1year/up','C7-C24'),
 ('High-Five Time Deposit','PHP100,000','5 years','C25-C37'),
 ('Advanced Saver','PHP50,000',None,'C38-C50'),
 ('Maxi Saver','PHP50,000',None,'C51-C63'),
 ('Dollar Time Deposit','USD2,000','30/60/90/180days or1year','C64-C79')]:
 p=dep('SB-021',name,sid,opening,None,None,None,locator=loc,cat='Time Deposit')
 F(p,'Interest Rate','Board rates apply; obtain current quotation',locator=loc,verification='REQUIRES_DIRECT_BANK_INQUIRY')
 if term:F(p,'Deposit Placement Term',term,locator=loc)
for name,cat,sid in [
 ('Personal Loan','Personal Loan','S4-F3E83B33EF9C'),('Motorcycle Loan','Vehicle Loan','S4-1AA1B87502A1'),
 ('Auto Loan','Auto Loan','S4-9A3D7436D399'),('Jewelry Loan','Secured Personal Loan','S4-01D341B18E92'),
 ('Housing Loan','Housing Loan','S4-C1C3924060A9'),('Business Loan','Business Loan','S4-00E52DAC6BE4'),
 ('Transport Loan','Business Loan','S4-F7C687D75BE7'),('Group Salary Loan','Salary Loan','S4-F661AF3C95E4'),
 ('MSB Mobile Banking','Digital Banking','S4-933726C33B8C')]:
 p=P('SB-021',name,cat,sid,needle='Mobile Banking' if 'Mobile' in name else name)
 if 'Loan' in cat:
  ls=lines(sid)
  # Only the product's main body before the repeated site footer is eligible.
  end=next((i for i,l in enumerate(ls) if re.match(r'C\d+: HOME$',l)),len(ls));body=ls[:end]
  for field,tag in [('Documentary Requirements','What to prepare?'),('Eligibility Requirements','Who can apply')]:
   idx=next((i for i,l in enumerate(body) if tag.lower() in l.lower()),None)
   # These headings follow their lists on this site. Do not use the following footer as requirements.
   if idx is not None:
    F(p,field,'Published product-specific checklist; see archived source section preceding '+tag,locator=body[idx].split(':')[0]+'; preceding checklist',verification='REFERENCE_ONLY_CHECKLIST_NOT_NORMALIZED')
p=next(p for p in PRODUCTS if p['Bank ID']=='SB-021' and p['Official Product Name']=='Personal Loan')
for f,v,needle in [
 ('Loan Amount','PHP30,000 to PHP300,000','30,000.00'),('Loan Term','12 to36 months','12 to 36 months'),
 ('Interest Rate','Prevailing rate on loan approval; no numerical tariff published','Prevailing rate'),
 ('Eligibility Requirements','Filipino; age21–65; regular permanent employee at least1year; monthly salary PHP20,000','Filipino Citizen'),
 ('Documentary Requirements','MSB application/insurance forms; government and company IDs; latest monthly payslip or ITR/Form2316; billing proof','Personal Loan Application Form')]:
 F(p,f,v,needle=needle)

# PBB: public home rate block is explicitly for a past weekly window, not a current quote.
sid='S4-7B604ACFD024'
for ti,name,basis in [(1,'Peso Fixed Deposit','GROSS_RATE; PERIOD_NOT_EXPLICIT'),(2,'FCDU Rates','GROSS_RATE; CURRENCY_NOT_EXPLICIT'),(3,'Hi-5','NET_RATE; DO_NOT_COMPARE_AS_GROSS')]:
 p=P('SB-025',name,'Time Deposit',sid,needle='Hi-5 Rates' if ti==3 else name,status='DATED_WEEKLY_RATE_WINDOW_ENDED_RECONFIRM',notes='Posted week ended2026-11-27; access2026-11-29. Numeric rates not certified current.')
 for ri,row in enumerate(table(sid,ti),1):V(p,sid,'2026-11-23 to2026-11-27',['Amount band','Published rate / instruction'],row,f'HTML table {ti}, row {ri}',basis=basis,kind='EXPIRED_POSTED_WEEK',notes='Tenor/annual periodicity not invented. Call TSG is not a numeric rate.')
 F(p,'Interest Rate','Dated weekly matrix retained in variants; reconfirm with Treasury',needle='For the Week',kind='EXPIRED_POSTED_WEEK',verification='DATED_HISTORICAL_NOT_CURRENT_QUOTE',basis=basis)
p=P('SB-025','PBB Internet Banking','Digital Banking',sid)
F(p,'Digital Banking Availability','Official web and mobile banking publication',needle='PBB Mobile App')
F(p,'Transaction Fees','PESONet outgoing PHP25; incoming free',needle='Outgoing transfers',locator='C87-C93')
sid='S4-6FCE0301CA01'
for name,cat in [('Auto Loan','Auto Loan'),('Salary Loan','Salary Loan'),('Housing Loan','Housing Loan'),('Makaguro Loan','Salary Loan'),
 ('Bills Purchase Line','Business Loan'),('Discounting Line','Business Loan'),('Omnibus Line','Business Loan'),('Loan Line','Business Loan'),
 ('Term Loan','Business Loan'),('Agri Loan','Agricultural Loan'),('Franchise Financing','Business Loan'),('Project Financing','Business Loan'),('Real Estate Financing','Business Loan')]:
 p=P('SB-025',name,cat,sid)
 if cat in ['Business Loan','Agricultural Loan']:
  F(p,'Documentary Requirements','Business registration/permits, company profile,3years financial statements/ITRs and owners SALN; bank/credit details;12months statements; bank form; title/tax/map documents if real-estate collateral',needle='LOAN APPLICATION REQUIREMENTS',locator=p['Evidence Locator']+'; following product-specific LOAN APPLICATION REQUIREMENTS block')
issue('SB-025','Deposit-detail and weekly-rate limitations','Personal/Corporate deposit index has no complete terms in captured body. Weekly Nov23–27 rates cannot be treated as a Nov29 quote.','P1')

# Queenbank visual transcription. Original images, their hashes and row labels remain the evidence.
sid='S4-E0AD89D51E2D'
for name,opening,maint,earn,rate in [
 ('Regular Savings with Passbook','Individual PHP2,000; Corporate PHP10,000','Individual PHP2,000; Corporate PHP10,000','Individual PHP5,000; Corporate PHP10,000','0.0625% per annum'),
 ('Regular Savings with Passbook and ATM','PHP5,000 individual; corporate not applicable','PHP5,000','PHP5,000','0.0625% per annum'),
 ('Speed Card ATM','PHP2,000','PHP2,000','PHP3,000','0.0625% per annum'),
 ('Star Savers ATM','PHP600','PHP600','PHP10,000','0.0625% per annum'),
 ('SSS Pension','PHP100','PHP100','PHP10,000','0.0625% per annum'),
 ('Business Payroll','PHP100','PHP0','Not Applicable','Not Applicable')]:
 dep('SB-030',name,sid,opening,maint,earn,rate,locator='Official image psd.jpg; '+name+' row / Individual and Corporate columns',status='OFFICIAL_IMAGE_OBSERVED_UNDATED_CURRENT_TERMS_RECONFIRM')
sid='S4-62A6D19A5F3C'
for name,opening,earn,rate in [
 ('Business Checking with Statement','Individual PHP5,000; Corporate PHP10,000','Not Applicable','0.00% per annum'),
 ('Business CA with ATM','PHP10,000 individual; corporate not applicable','Not Applicable','0.00% per annum'),
 ('Business Interest Checking with Statement','PHP25,000 individual/corporate','PHP25,000','0.0625% per annum'),
 ('Business Interest Checking with Statement and ATM','PHP25,000 individual only','PHP25,000','0.0625% per annum'),
 ('Business Interest Checking with Passbook','PHP25,000 individual/corporate','PHP25,000','0.0625% per annum'),
 ('Business Interest Checking with Passbook and ATM','PHP25,000 individual only','PHP25,000','0.0625% per annum')]:
 dep('SB-030',name,sid,opening,opening,earn,rate,locator='Official image cap.jpg; '+name+' row; client columns',cat='Checking')
sid='S4-9742DA4F53F4'
dep('SB-030','Foreign Savings Account',sid,'Individual USD100; Corporate USD200','Individual USD100; Corporate USD200','USD500','0.050% per annum',locator='Official image fd.jpg top Foreign Savings Account matrix')
p=P('SB-030','Foreign Time Certificate of Deposits','Time Deposit',sid,locator='Official image fd.jpg lower matrix')
for i,(band,rates) in enumerate([('USD1,000–9,999.99',['1.0000%','1.0000%','1.0000%']),('USD10,000–49,999.99',['1.0000%','1.0000%','1.0000%']),('USD50,000–99,999.99',['1.0000%','1.0150%','1.0200%']),('USD100,000 and over',['1.1200%','1.1250%','1.1300%'])],1):
 V(p,sid,band,['30–59 days','60–89 days','90–95 days'],rates,'fd.jpg lower matrix row '+str(i),basis='RATE_PERIOD_NOT_EXPLICIT_IN_IMAGE',kind='UNDATED_IMAGE_RECONFIRM')
F(p,'Interest Rate','Official foreign-currency amount/tenor rate matrix; annual basis not inferred',locator='fd.jpg lower matrix',basis='NO_ANNUALIZATION')
sid='S4-79FC475F7C8C';p=P('SB-030','Peso Time Deposits','Time Deposit',sid,locator='ptd.jpg amount/tenor matrix')
for i,(band,rates) in enumerate([('PHP10,000–49,999.99',['0.150%']*4),('PHP50,000–99,999.99',['0.150%']*4),('PHP100,000–499,999.99',['0.230%','0.230%','0.230%','0.240%']),('PHP500,000–999,999.99',['0.280%','0.280%','0.280%','0.290%']),('PHP1million and over',['0.350%','0.350%','0.350%','0.375%'])],1):
 V(p,sid,band,['30–59 days','60–89 days','90–95 days','96–365 days'],rates,'ptd.jpg matrix row '+str(i),basis='RATE_PERIOD_NOT_EXPLICIT_IN_IMAGE',kind='UNDATED_IMAGE_RECONFIRM')
F(p,'Interest Rate','Official peso amount/tenor matrix; date not disclosed on image',locator='ptd.jpg matrix',basis='NO_ANNUALIZATION')
sid='S4-84B7E65C1F12'
for name,rate in [('CERTIFIED GOLD SAVINGS','PHP1million and over:1.25%'),('CERTIFIED GOLD SAVINGS FLEXI','PHP1–<2million:1.25%;2–<3million:1.30%;3–<5million:1.60%;5–<10million:2.15%;10million+:3.00%')]:
 p=P('SB-030',name,'Savings',sid);F(p,'Interest Rate',rate,needle=name,basis='RATE_PERIOD_NOT_EXPLICIT')
sid='S4-E0AD89D51E2D';p=P('SB-030','Maximizer with Passbook (MAX)','Savings / Checking',sid,locator='psd.jpg bottom matrix; same printed name also in cap.jpg')
for si,bands in [('S4-E0AD89D51E2D',['PHP35,000–99,999.99','PHP100,000–499,999.99','PHP500,000–999,999.99','PHP1million–2,499,999.99','PHP2.5million+']),('S4-62A6D19A5F3C',['PHP50,000–99,999.99','PHP100,000–499,999.99','PHP500,000–999,999.99','PHP1million–2,499,999.99','PHP2.5million+'])]:
 for band,rate in zip(bands,['0.200%','0.300%','0.400%','0.500%','0.600%']):V(p,si,'Savings image' if si==sid else 'Checking image',['Amount band','Published rate'],[band,rate],'Image bottom Maximizer matrix',basis='RATE_PERIOD_NOT_EXPLICIT')
F(p,'Interest Rate','Tiered published matrix; savings and checking images have different lowest tiers',locator='psd.jpg bottom matrix',basis='NO_INFERRED_SINGLE_OPENING_BALANCE')
sid='S4-000BD343E393'
for name,cat in [('Business Loan/Line','Business Loan'),('Business Equity Loan','Business Loan'),('Industrial Loan','Business Loan'),('Check Rediscounting','Business Loan'),('Standby Letters of Credit','Trade Finance'),('Term Loan','Business Loan'),('Real Estate Loan','Business Loan'),('Agricultural Loan','Agricultural Loan'),('Salary Loan','Salary Loan'),('Car Financing','Auto Loan'),('Housing Loan','Housing Loan'),('Multi-Purpose Loan','Personal Loan')]:
 p=P('SB-030',name,cat,sid,locator='prod2.jpg; Commercial / Special Lending / Retail package exact product label')
 if 'Loan' in cat or cat=='Auto Loan':
  F(p,'Documentary Requirements','Official supporting-documents PDF retained; individual/corporate and collateral checklists must be applied by applicant type',sid='S4-00A566ACE3E2',locator='PDF supporting-documents checklist; full pages preserved',verification='REFERENCE_ONLY_CHECKLIST_NOT_NORMALIZED')
sid='S4-3998FEBA6363'
p=P('SB-030','QUEENBANK MOBILE APP','Digital Banking',sid)
F(p,'Digital Banking Availability','Official mobile and inter-bank transfer service',needle='INTER-BANK FUND TRANSFER')
F(p,'Transaction Fees','InstaPay to other banks PHP10; intrabank free',sid='S4-84B7E65C1F12',needle='Fund transfer InstaPay',locator='C34-C40')
issue('SB-030','Image rate dates','Rates are visible in archived official images. URL year is not an effective date; current availability and tariff dates require bank inquiry.','P1')
