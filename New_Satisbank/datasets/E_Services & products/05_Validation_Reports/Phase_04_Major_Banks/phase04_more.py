"""Remaining canonical-bank curation, including dated and inaccessible-source qualifications."""
from phase04_curate import *

# AUB: public card tariff downloaded; deposits/home loan only available as official indexed excerpts.
sid='S4-900E7EEBA4E8'
for name in ['AUB Easy MasterCard','AUB Classic MasterCard','AUB Gold MasterCard','AUB Platinum MasterCard']:
 p=P('SB-002',name,'Credit Card',sid,publication='2026-05-01')
 F(p,'Annual Credit Card Fee','Principal membership waived for life',needle='WAIVED for life',basis='ANNUAL_MEMBERSHIP')
 F(p,'Interest Rate','3% monthly finance charge on unpaid balances; installment add-on1% monthly is separate',needle='3% monthly',basis='MONTHLY_CARD_FINANCE_AND_ADD_ON_DISTINCT')
 F(p,'Processing Fees','In-house installment processing PHP250 per transaction',needle='In-house Installment Processing',locator='C39-C44')
sid=web('https://www.aub.com.ph/deposit/savings','OFFICIAL_INDEXED_EXCERPT')
for name,opening,maint,earn,rate in [
 ('Preferred Peso Savings','N.A. as published; not assumed zero','PHP5,000','PHP500,000','0.100% p.a.'),
 ('Preferred Peso Savings Plus','Minimum placement PHP100,000',None,None,'Market-based; numerical quote not published'),
 ('Starter Savings','N.A. as published; not assumed zero','None','PHP1,000','0.100% p.a.')]:
 p=dep('SB-002',name,sid,opening,maint,earn,rate,locator='Official indexed savings page; '+name+' Details/Terms matrix',notes='Direct503; browser timed out. Indexed official information requires fresh bank confirmation.')
 if name=='Starter Savings':F(p,'Transaction Fees','ATM card processing/replacement PHP150; first2monthly AUB ATM withdrawals free thenPHP5; OTC withdrawalPHP100; other ATM owner fee applies',locator='Official indexed Starter Savings Charges/Fees',verification='OFFICIAL_INDEXED_EXCERPT_ONLY_NOT_CURRENTLY_VERIFIED')
sid=web('https://www.aub.com.ph/deposit/current','OFFICIAL_INDEXED_EXCERPT')
dep('SB-002','Preferred Peso Checking',sid,'N.A. as published; not assumed zero','Personal PHP10,000; Corporate PHP15,000','PHP500,000','0.100% p.a.',locator='Official indexed Preferred Peso Checking Details/Terms',cat='Checking')
sid=web('https://www.aub.com.ph/loans/home','OFFICIAL_INDEXED_EXCERPT')
p=P('SB-002',"AUB's Preferred Home Loan",'Housing Loan',sid,needle='Preferred Home Loan')
for f,v in [('Loan Amount','Minimum PHP1million; up to80% appraisal'),('Loan Term','Up to20years'),('Documentary Requirements','Application; two IDs borrower/co-borrower; marriage/CENOMAR; title/tax/map; employed COE,3months payslips and ITR; self-employed registration,3months statements and2years financials/ITRs')]:
 F(p,f,v,locator='Official indexed home-loan Features / Requirements',verification='OFFICIAL_INDEXED_EXCERPT_ONLY_NOT_CURRENTLY_VERIFIED')
issue('SB-002','503 / indexed-only deposit and housing evidence','Card tariff archived. Main-site deposit and housing details returned503/timeouts; indexed official excerpts are quarantined from current verification metrics.','P1')

# BDO Network Bank is canonical SB-006 (thrift); never inherit parent BDO products.
sid=web('https://www.bdo.com.ph/bdonetworkbank/deposits','WEB_PAGE_EXCERPT')
for name,cat in [('Regular Savings Passbook','Savings'),('Young PeraSavers','Savings'),('Optimum Savings','Savings'),('Kabayan Peso Savings','Savings'),('Pinoy Savings','Savings'),('Primo Savings','Savings'),('Payroll Zero','Savings'),('Regular Checking Account','Checking'),('Automatic Transfer Account','Checking'),('Regular Time Deposit','Time Deposit'),('2-Year Time Deposit','Time Deposit')]:
 p=P('SB-006',name,cat,sid,status='OFFICIAL_PRODUCT_LISTING_TERMS_REQUIRE_DETAIL_CHECK')
 if name=='Pinoy Savings':F(p,'Maintaining Balance','PHP100 as published on product index',needle='P100')
p=next(p for p in PRODUCTS if p['Bank ID']=='SB-006' and p['Official Product Name']=='2-Year Time Deposit')
si=web('https://www.bdo.com.ph/bdonetworkbank/deposits/two-year-time-deposit','OFFICIAL_INDEXED_EXCERPT')
F(p,'Minimum Opening Deposit','Minimum placement PHP500,000',si,needle='500,000',effective='2026-06-01',verification='OFFICIAL_INDEXED_EXCERPT_ONLY_NOT_CURRENTLY_VERIFIED')
F(p,'Deposit Placement Term','730days',si,needle='730 days',verification='OFFICIAL_INDEXED_EXCERPT_ONLY_NOT_CURRENTLY_VERIFIED')
F(p,'Interest Rate','Tiered; obtain current rate from branch',si,needle='Tiered',verification='REQUIRES_DIRECT_BANK_INQUIRY',basis='PER_ANNUM_QUOTE_UNDISCLOSED')
sid=web('https://www.bdo.com.ph/bdonetworkbank/loans','WEB_PAGE_EXCERPT')
for name,cat in [('Salary Loan','Salary Loan'),('Negosyante Loan','Business Loan'),('Kabayan Loan','Personal Loan'),('Pabahay Loan','Housing Loan')]:P('SB-006',name,cat,sid)
sid=web('https://www.bdo.com.ph/bdonetworkbank/about-us/news-and-advisories','WEB_PAGE_EXCERPT')
p=P('SB-006','Personal Online Banking (POB)','Digital Banking',sid,needle='Deactivation of Personal Online Banking',status='DEACTIVATED_EFFECTIVE_2026_08_03',effective='2026-08-03',notes='Retained as deactivated service history; excluded from positive current availability.')
F(p,'Digital Banking Availability','POB deactivation announced2026-08-03; do not offer legacy POB as current',needle='August 3, 2026',kind='DEACTIVATED_SERVICE')
issue('SB-006','Legacy digital-service and TD terms','POB deactivated Aug3,2026.2-year TD rate requires branch quote; minimum placement update is June1,2026. Parent BDO data is not applied to this bank.','P1')

# BDO Unibank: public fallback financial sections and archived card disclosure.
sid=web('https://www.bdo.com.ph/personal/accounts/savings/peso-savings/atm-savings','WEB_PAGE_EXCERPT')
p=dep('SB-007','ATM Savings',sid,'PHP2,000','PHP2,000','PHP5,000','0.0625% per annum',locator='L831-L845 financial details',notes='Full original HTML download timed out; official page excerpt archived.')
F(p,'Transaction Fees','Early close within30days PHP300; belowMADB2consecutive months PHP300; dormancyPHP30 under stated conditions',locator='L846-L870 fees and footnotes')
F(p,'Documentary Requirements','Valid government ID; online identity verification or branch requirements apply',locator='L878-L970 account opening and accepted-ID sections')
for url,name,cat in [
 ('https://www.bdo.com.ph/personal/loans/personal-loan','BDO Personal Loan','Personal Loan'),
 ('https://www.bdo.com.ph/personal/loans/home-loan','BDO Home Loan','Housing Loan'),
 ('https://www.bdo.com.ph/personal/loans/auto-loan','BDO Auto Loan','Auto Loan')]:
 sid=web(url,'WEB_PAGE_EXCERPT');p=P('SB-007',name,cat,sid)
 if cat=='Personal Loan':
  sf=web(url,'WEB_PAGE_EXCERPT')
  # The financial-fee excerpt is a different saved block from the same official page.
  hit=next(x for x in WEB if x['Requested_URL']==url and 'Processing Fee -' in x['Block_Text'])
  F(p,'Processing Fees','PHP1,300 deducted from proceeds',hit['Source_ID'],needle='Processing Fee -')
  F(p,'Documentary Requirements','Completed form, IDs and income proof; exact eligibility on linked checklist',sid,needle='required IDs',locator='Application-process section')
# Listed parent products from parent-page navigation remain limited listing evidence, no financial facts inferred.
sid=web('https://www.bdo.com.ph/personal/loans/personal-loan','WEB_PAGE_EXCERPT')
for name,cat,needle in [('Peso Time Deposit','Time Deposit','View Peso Time Deposit Accounts'),('Peso Checking Accounts','Checking','View Peso Checking Accounts'),('Smart Checking Accounts','Checking','View Smart Checking Accounts'),('BDO Online Mobile App','Digital Banking','View BDO Online Mobile App'),('BDO Pay Mobile App','Digital Banking','View BDO Pay Mobile App')]:
 P('SB-007',name,cat,sid,needle=needle,status='OFFICIAL_NAVIGATION_LISTING_DETAIL_NOT_VERIFIED')
sid='S4-00F58F64FC20'
for name,fee in [('ShopMore Mastercard','PHP150/month'),('Bench Mastercard','PHP200/month'),('Diners Club International','PHP250/month')]:
 p=P('SB-007',name,'Credit Card',sid,locator='PDF page1, top card-column / principal membership row',publication='2026-09',notes='Revised September2026. Monthly membership fee is not an annual charge; supplementary and first-year conditions retained in PDF.')
 F(p,'Annual Credit Card Fee',fee,locator='PDF page1, Principal Card Membership Fee matrix',basis='MONTHLY_MEMBERSHIP_DO_NOT_ANNUALIZE')
 F(p,'Interest Rate','3.00% monthly retail/cash-advance finance charge',locator='PDF page1 Monthly Interest Rate row',basis='MONTHLY_CARD_FINANCE_CHARGE')
issue('SB-007','Product listing / numerical detail gaps','Deposit/checking/digital listing records without full product details remain detail-unverified; no assumed current fees or TD rates.','P2')

# CBS: ASP.NET form wraps the page body. Use full text, not stripped form content.
sid='S4-62F84A1EFA47'
p=dep('SB-011','Easi-Save Basic',sid,'No initial deposit; PHP100 one-time opening fee is a separate charge',None,'PHP1,000','0.125% per annum',locator='Original full-text Easi-Save Basic features / opening requirements')
F(p,'Transaction Fees','PHP100 one-time opening fee',locator='Original full-text Easi-Save Basic feature list; fee not a deposit')
F(p,'Documentary Requirements','Customer form;1x1 ID photo; original valid ID and photo/signature photocopy',locator='Original full-text What are the basic requirements?')
sid=web('https://www.cbs.com.ph/Deposit_Products.aspx','WEB_PAGE_EXCERPT')
for name,cat in [('Easi-Save ATM','Savings'),('CBS My First Million','Savings'),('Easi-Save for Kids','Savings'),('US Dollar Savings','Savings'),('Basic Deposit','Basic Deposit Account'),('APD Savings','Savings'),('Easi-Checking Basic','Checking'),('Easi-Checking','Checking'),('CheckMate','Checking'),('US Dollar Time Deposit','Time Deposit')]:
 P('SB-011',name,cat,sid,status='OFFICIAL_PRODUCT_LISTING_DETAIL_NOT_VERIFIED',notes='Index savings rate table is explicitly as of June1,2021; not promoted as a current rate.')
sid='S4-2F564E0AB447';p=P('SB-011','Easi-Earn Time Deposit','Time Deposit',sid)
labelled_rows(p)
sid=web('https://www.cbs.com.ph/personal/deposit_products/savings_accounts/Easi_Save_ATM.aspx','WEB_PAGE_EXCERPT')
p=next(p for p in PRODUCTS if p['Bank ID']=='SB-011' and p['Official Product Name']=='Easi-Save ATM')
F(p,'Maintaining Balance','PHP500',sid,needle='500')
F(p,'Minimum Balance to Earn Interest','PHP1,000',sid,needle='1,000')
F(p,'Interest Rate','0.125% per annum; source effective date not disclosed; CBS index also has dated2021 rate table',sid,needle='0.125',kind='UNDATED_WITH_HISTORICAL_INDEX_CONTEXT',basis='PER_ANNUM')
sid=web('https://www.cbs.com.ph/Loan_Products.aspx','WEB_PAGE_EXCERPT')
for name,cat in [('Easi-Funds Personal Loan','Personal Loan'),("Easi-Livin' Home Loan",'Housing Loan'),("Easi-Drivin' Auto Loan",'Auto Loan'),('Easi-Funds Salary Loan','Salary Loan'),('Easi-APDS Loan','Salary Loan')]:P('SB-011',name,cat,sid,needle=name.replace("'","’") if name=="Easi-Livin' Home Loan" else name)
p=next(p for p in PRODUCTS if p['Bank ID']=='SB-011' and p['Official Product Name']=='Easi-Funds Personal Loan')
sid=web('https://www.cbs.com.ph/personal/loan_products/consumer_loans/Easi_Funds_Personal_Loan.aspx','WEB_PAGE_EXCERPT')
F(p,'Loan Amount','Maximum PHP1million',sid,needle='1 Million maximum')
F(p,'Eligibility Requirements','Filipino; locally permanently employed;21–60 at application; principal credit card; monthly incomePHP30,000; checking account for postdated checks',sid,locator='L55-L62 qualifications')
F(p,'Documentary Requirements','Application; company/government ID; COE;3months payslips; credit-card statement; verification authority. Self-employed checklist separately published but conflicts with locally-employed eligibility.',sid,locator='L63-L78 applicant-type requirements')
issue('SB-011','Eligibility inconsistency','Easi-Funds Personal Loan states locally employed eligibility but also includes self-employed documentation. Do not infer self-employed acceptance without bank confirmation.','P1',p['Product ID'])
for name,sid in [('Check Discounting Line','S4-93210C9E0BC8'),('Invoice Financing','S4-60A302455CC0'),('Domestic Standby Letter of Credit','S4-0C7B077BF956'),('Project Financing / Development Loan','S4-9DFA8FF3BC9C'),('CTS Receivables Financing with Recourse','S4-6228FB00702B')]:
 P('SB-011',name,'Business Loan' if 'Letter of Credit' not in name else 'Trade Finance',sid)
issue('SB-011','Dated CBS savings rates and inaccessible pages','Index rate table says June1,2021; no assumption of currentness. Several product pages timed out; form-stripped text was empty but original full text retained.','P1')

# Chinabank parent, independent of CBS subsidiary.
sid=web('https://www.chinabank.ph/accounts','WEB_PAGE_EXCERPT')
for name,opening,maint,earn,rate in [
 ('CBC ATM Savings','PHP2,000','PHP2,000','PHP10,000','0.125% p.a.'),
 ('CBC Passbook Savings','PHP5,000','PHP5,000','PHP10,000','0.125% p.a.'),
 ('CBC Young Savers','PHP100','PHP100','PHP2,000','0.125% p.a.'),
 ('CBC MoneyPlus Savings','PHP20,000','PHP20,000','PHP50,000','0.125% p.a. regular rate if more than2withdrawals/month; tier/withdrawal-dependent pricing requires branch inquiry'),
 ('CBC Premium Savings Account','PHP50,000','PHP50,000','PHP50,000','Tier/withdrawal-dependent; numerical quote requires bank/RM inquiry')]:
 dep('SB-012',name,sid,opening,maint,earn,rate,locator='Official accounts page '+name+' product block',notes='20% withholding on peso interest is a tax, not the deposit rate.')
sid=web('https://www.chinabank.ph/accounts-peso-checking','WEB_PAGE_EXCERPT')
dep('SB-012','CBC Check Plus',sid,'PHP5,000','PHP5,000','PHP50,000','0.125% p.a.',locator='L43-L49 CBC Check Plus',cat='Checking')
sid=web('https://www.chinabank.ph/accounts-peso-term','WEB_PAGE_EXCERPT')
for name,amount,term in [('CBC Regular Time Deposit','PHP5,000','Minimum90days'),('CBC Diamond Savings','PHP5,000 for90days or PHP50,000 for30days','30or90days as placement tier')]:
 p=dep('SB-012',name,sid,amount,None,None,None,locator='Official peso-term page '+name+' block',cat='Time Deposit')
 F(p,'Deposit Placement Term',term,locator=p['Evidence Locator'])
 F(p,'Interest Rate','Prevailing annual rate; branch confirmation required',locator=p['Evidence Locator'],verification='REQUIRES_DIRECT_BANK_INQUIRY',basis='PER_ANNUM_NUMERICAL_QUOTE_UNDISCLOSED')
for name,cat,url in [('Chinabank HomePlus','Housing Loan','https://www.chinabank.ph/loans-homeplus'),('Chinabank AutoPlus','Auto Loan','https://www.chinabank.ph/loans-autoplus'),('Chinabank SalaryPlus','Salary Loan','https://www.chinabank.ph/loans-salaryplus')]:
 sid=web(url,'WEB_PAGE_EXCERPT');p=P('SB-012',name,cat,sid,needle='HomePlus' if cat=='Housing Loan' else 'AutoPlus' if cat=='Auto Loan' else 'SalaryPlus')
 if cat=='Housing Loan':F(p,'Rate Conditions','Rate fixing options1,3or5years; numerical interest not published here',needle='one, three, and five years')
 if cat=='Auto Loan':F(p,'Loan Amount','Up to80% brand-new vehicle selling price or70% preowned appraisal',needle='80%')
 if cat=='Salary Loan':F(p,'Eligibility Requirements','Employees of partner companies; application through company HR',needle='company HR')
sid=web('https://www.chinabank.ph/accounts','WEB_PAGE_EXCERPT')
for name in ['Chinabank World Mastercard','Chinabank Cash Rewards Mastercard','Chinabank Platinum Mastercard','Chinabank Freedom Mastercard','Chinabank Prime Mastercard']:
 P('SB-012',name,'Credit Card',sid,status='OFFICIAL_NAVIGATION_LISTING_DETAIL_NOT_VERIFIED')
for name in ['My CBC App','My CBC Online']:P('SB-012',name,'Digital Banking',sid,status='OFFICIAL_NAVIGATION_LISTING_DETAIL_NOT_VERIFIED')

# LANDBANK: dated official deposit schedule, not sample calculation rates on page3.
sid='S4-906015F94F58'
for name,cat,opening,maint,earn,rate,loc in [
 ('REGULAR CURRENT ACCOUNT','Checking','Individual PHP5,000; Corporate PHP10,000','Individual PHP5,000; Corporate PHP10,000','Not Applicable','Not Applicable','PDF page1A regular current row'),
 ('CURRENT ACCOUNT with ATM Access','Checking','PHP5,000','PHP5,000','Not Applicable','Not Applicable','PDF page1A current ATM row'),
 ('Peso E.A.S.Y Check','Checking','Individual PHP10,000; Corporate privatePHP20,000/governmentPHP30,000','Individual PHP10,000; Corporate privatePHP20,000/governmentPHP30,000','Same as client opening requirements','0.05% p.a.; effective2020-08-19','PDF page1A EASY Check row and page3 footnote1'),
 ('Peso E.A.S.Y Check with ATM Access','Checking','PHP10,000','PHP10,000','PHP10,000','0.05% p.a.; effective2020-08-19','PDF page1A EASY ATM row'),
 ('REGULAR PASSBOOK SAVINGS ACCOUNT','Savings','PHP10,000','PHP10,000','PHP10,000','0.05% p.a.; effective2020-08-01','PDF page1B passbook row and page3 footnote2'),
 ('SAVINGS ACCOUNT with ATM Access','Savings','PHP500','PHP500','PHP2,000','0.05% p.a.; effective2020-08-01','PDF page1B savings ATM row'),
 ('US DOLLAR SAVINGS ACCOUNT','Savings','Individual USD100; Corporate USD1,000','Individual USD100; Corporate USD1,000','Individual USD500; Corporate USD1,000','0.025% p.a.; effective2021-07-01','PDF page1B USD row and page3 footnote3'),
 ('EURO SAVINGS ACCOUNT','Savings','EUR500','EUR500','None','0.00% p.a.','PDF page1B EUR row; offered in select branches'),
 ('LANDBANK PISO ACCOUNT','Basic Deposit Account','PHP1','None','PHP2,000','0.05% p.a.','PDF page1B PISO row; outstanding/monthly-credit caps PHP50,000'),
 ('Peso Time Deposit','Time Deposit','PHP1,000',None,None,'Bank posted rate depends on term and amount','PDF page1C Peso TD row'),
 ('US Dollar Time Deposit','Time Deposit','USD1,000',None,None,'Bank posted rate depends on term and amount','PDF page1C USD TD row'),
 ('High-Yield US Dollar Time Deposit (HYUSDTD)','Time Deposit','USD2,000–9,999.99 for2years; USD10,000 for3years',None,None,'0.40% p.a.2year tier;0.50% p.a.3year tier; compounded annually','PDF page1C HYUSDTD rows'),
 ('LANDBANK GreenGrowth Deposit','Time Deposit','PHP50,000',None,None,'PHP50k–<500k:2.25%;500k–<5M:3.25%;5M+:4.25% p.a.','PDF page1C GreenGrowth row'),
 ('EASY Savings Plus (ESP)','Savings','Individual PHP20,000; Institutional PHP1million','Individual PHP20,000; Institutional PHP1million','Individual PHP10,000; Institutional PHP1million','Individual10k–<20k:0.05% p.a.;20k+:TD-posted tiered rate; Institutional0.50% p.a.','PDF page2D ESP rows'),
 ('LANDBANK OptiSaver','Savings','PHP50,000','PHP50,000','PHP50,000','50k–<500k:0.05% p.a.;500k+:tiered1–4% p.a.','PDF page2D OptiSaver row'),
 ('High-Yield Savings Account (HYSA)','Time Deposit','PHP1million',None,None,'Posted bank rates vary by term/amount','PDF page2D HYSA row')]:
 p=dep('SB-020',name,sid,opening,maint,earn,rate,locator=loc,cat=cat,publication='2025-07-01',status='DATED_OFFICIAL_SCHEDULE_CURRENT_TERMS_RECONFIRM',notes='Document says as of July1,2025; file upload date is not product effective date. MOA accounts may have different terms.')
 if name in ['Peso Time Deposit','US Dollar Time Deposit','High-Yield Savings Account (HYSA)']:F(p,'Deposit Placement Term','Minimum30days',locator=loc)
 if name=='LANDBANK GreenGrowth Deposit':F(p,'Deposit Placement Term','1year',locator=loc)
 if cat=='Checking' or name in ['REGULAR PASSBOOK SAVINGS ACCOUNT','SAVINGS ACCOUNT with ATM Access','EASY Savings Plus (ESP)','LANDBANK OptiSaver']:
  F(p,'Transaction Fees','BelowADB PHP200/month after2consecutive month-ends; dormancyPHP30 under5year collection rule; early closePHP300 within30days',locator=loc+'; fee columns and page3 footnotes5–6')
sid=web('https://www.landbank.com/landbank-personal-loan','OFFICIAL_INDEXED_EXCERPT')
p=P('SB-020','LANDBANK Personal Loan','Personal Loan',sid,notes='Direct website/reader returns JS shell; official indexed excerpt retained, not current independently verified.')
for f,v in [('Loan Amount','PHP20,000 to PHP2million'),('Loan Term','12/18/24/36months subject to repayment; seafarer minimum90days tied to contract'),('Eligibility Requirements','No existing bank Salary/PeER loan; Filipino21 to65 at maturity or70 if self-employed; Philippine resident; nondepositor checking/card; employed2years andPHP15,000 gross monthly or business2years with permits')]:
 F(p,f,v,locator='Official indexed LANDBANK Personal Loan Loan Features',verification='OFFICIAL_INDEXED_EXCERPT_ONLY_NOT_CURRENTLY_VERIFIED')
sid=web('https://www.landbank.com/personal/personal-smart-banking','OFFICIAL_INDEXED_EXCERPT')
for name in ['Mobile Banking App (MBA)','Digital Onboarding System (DOBS)','Electronic Salary Loan (eSL)']:
 P('SB-020',name,'Digital Banking',sid,needle=name,notes='Published official smart-banking index excerpt; no branch-specific applicability inferred.')
issue('SB-020','Dated deposit schedule / interactive site','Schedule as of July1,2025; page3 hypothetical0.20% TD sample excluded from tariff claims. Current site shell cannot independently verify loan values.2026 citizen-charter fees also archived for comparison.','P1')

# Maybank Philippines: current-looking MP1 page and dated2025 rate sheet conflict is retained.
p=dep('SB-022','MP1 Savings Account','S4-8BE88D591A28','PHP20,000','PHP20,000','PHP100,000',None)
sid='S4-8BE88D591A28'
for ti,t in enumerate(read(ROOT/source(sid)['Tables_File']),1):
 rows=t['Rows']
 for ri,row in enumerate(rows,1):
  if len(row)==7 and any('%' in x for x in row):
   V(p,sid,'Individual and Non-individual; withdrawal counts',['Balance band','Non-individual2+withdrawals','Non-individual1withdrawal','Non-individual0withdrawals','Individual2+withdrawals','Individual1withdrawal','Individual0withdrawals'],row,f'HTML table {ti}, row {ri}',basis='GROSS_PER_ANNUM_CONDITIONAL_WITHDRAWAL_COUNT',kind='CONDITIONAL_RATE_UNDATED_PAGE')
F(p,'Interest Rate','Up to3.25% gross p.a.; exact balance/withdrawal/client matrix retained',needle='3.25%',basis='GROSS_PA_CONDITIONAL_NOT_UNIVERSAL')
F(p,'Transaction Fees','Visa debit request free atPHP100,000 balance;PHP150 fee belowPHP100,000 at request',needle='A fee of',locator='C76-C80')
p=dep('SB-022','EzySave+','S4-16A839CC3ECD','None','None','PHP0.01','0.1875% p.a.')
F(p,'Eligibility Requirements','Filipino18–80; verifiedGCash; valid government ID; no existingEzySave+',locator='C28-C33')
F(p,'Transaction Fees','Free wallet funding and domesticBancNet withdrawals; no annual fee; debit-card request requiresPHP10,000 deposit',locator='C19-C25; C55-C63')
sid='S4-CAE9243ED8EA'
for name,cat in [('Classic Savings Account','Savings'),("Save'n Protect Savings Account",'Savings'),('US Dollar Savings Account','Savings'),('Yippie & ImTeen Savings Account','Savings'),('Classic Checking Account','Checking'),('Business Checking Account','Checking'),('Classic Time Deposit','Time Deposit'),('Special Savings Account','Time Deposit'),('ADDvantage Flex','Time Deposit'),('ADDvantage Fixed / Plus','Time Deposit')]:
 P('SB-022',name,cat,sid,needle=name,publication='2025-02',status='DATED_2025_RATE_SHEET_NOT_CURRENTLY_VERIFIED')
# Preserve all financial tables from the dated sheet as raw evidence; numerical current rates not promoted.
for name,cat,sid in [('Auto Loan','Auto Loan','S4-D10DD2AA699F'),('MaxiHome Loan','Housing Loan','S4-6DFC68A0F8E2'),('Personal Loan','Personal Loan','S4-3AAD4AFEC5F2')]:
 p=P('SB-022',name,cat,sid)
 labelled_rows(p)
p=next(p for p in PRODUCTS if p['Bank ID']=='SB-022' and p['Official Product Name']=='Personal Loan')
for f,v,loc in [
 ('Loan Amount','Up toPHP1million','C5-C7'),('Loan Term','12 to36months','C5-C7'),
 ('Interest Rate','1.3% add-on per month; separate from annual contractual/EIR','C8; C61-C62; rate-sheet C43-C49'),
 ('Processing Fees','LuzonMetroManila PHP2,000; otherLuzon areasPHP3,000. Regional fee table retained; branch service-region approval still required.','C25-C60'),
 ('Eligibility Requirements','Filipino23 to65 at maturity; home/business in service region; landline/mobile; employed2years andPHP25,000salary; self-employed3years,2profitable years,PHP200,000average monthly income','C19-C24'),
 ('Documentary Requirements','Application;2government IDs/specimen signatures; employedCOE,ITR,billing and employment-verification authority; businessregistration,2yearfinancials/ITRs,3monthstatements,trade references and bank-check authority','C63-C89')]:
 F(p,f,v,locator=loc,basis='MONTHLY_ADD_ON' if f=='Interest Rate' else 'AS_LABELLED')
sid='S4-C63B27A9F085';rows=table(sid,1)
for i,name in enumerate(['Classic','Gold','Platinum','Visa Infinite'],1):
 p=P('SB-022',name,'Credit Card',sid,needle=name)
 F(p,'Annual Credit Card Fee',rows[1][i],locator='HTML table1 Principal row column '+str(i+1),basis='ANNUAL_MEMBERSHIP',kind='CONDITIONAL_WAIVER' if '*' in rows[1][i] else 'REGULAR_AS_PUBLISHED')
 F(p,'Interest Rate',rows[3][i],locator='HTML table1 Retail/Cash Interest row; periodicity must be confirmed in terms',basis='PERIOD_NOT_EXPLICIT_IN_TABLE')
issue('SB-022','Conflicting MP1 rate schedules','Undated MP1 dedicated page advertises up to3.25% gross p.a.; general rate sheet is datedFeb2025 with different tiers. Retain both; do not silently pick a current quotation. Dec5,2026 daily-transfer limit announcements are future as ofNov29.','P1')

# PNB account-conversion notice: actual FROM/TO direction checked visually in six rendered pages.
sid='S4-A5977D764193'
for name,cat,opening,maint,earn,rate,loc in [
 ('REGULAR CHECKING CORPORATE','Checking','PHP10,000','PHP10,000','Not Applicable','Not Applicable','PDF page2 TO; page4 TO column6'),
 ('REGULAR CHECKING INDIVIDUAL','Checking','PHP10,000','PHP10,000','Not Applicable','Not Applicable','PDF page4 TO column4'),
 ('PRIORITY CHECKING CORPORATE','Checking','PHP50,000','PHP50,000','PHP50,000','0.10%; period not explicitly labelled','PDF page3 TO; page4 FROM column1'),
 ('PRIORITY CHECKING INDIVIDUAL','Checking','PHP25,000','PHP25,000','PHP25,000','0.10%; period not explicitly labelled','PDF page3 FROM; page4 TO column2'),
 ('PASSBOOK SAVINGS CORPORATE','Savings','PHP10,000','PHP10,000','PHP10,000','0.10%; period not explicitly labelled','PDF page5 TO'),
 ('USD PAYROLL SAVINGS PASSBOOK','Savings','None','None','USD500','0.025%; period not explicitly labelled','PDF page6 TO column4'),
 ('USD SAVINGS CORPORATE','Savings','USD500','USD500','USD500','0.025%; period not explicitly labelled','PDF page6 TO column5'),
 ('PASSBOOK SA REGULAR INDIVIDUAL','Savings','PHP10,000','PHP10,000','PHP10,000','0.10%; period not explicitly labelled','PDF page7 TO column2'),
 ('TOP SAVER CORPORATE','Savings','PHP30,000','PHP30,000','PHP30,000','Tiered; numerical tiers not disclosed in this notice','PDF page6 TO column2; page7 FROM column3'),
 ('TOP SAVER INDIVIDUAL','Savings','PHP30,000','PHP30,000','PHP30,000','Tiered; numerical tiers not disclosed in this notice','PDF page6 FROM column1; page7 TO column4')]:
 p=dep('SB-026',name,sid,opening,maint,earn,rate,locator=loc,cat=cat,publication='2025-06-13',effective='2025-08-15',status='DATED_ACCOUNT_CONVERSION_NOTICE_CURRENT_AVAILABILITY_NOT_VERIFIED',notes='Affected account migrations only; FROM values are historical and must not be treated as general current offers. Notice can show opposite migrations for different affected groups.')
# Preserve historical FROM-only products as reference variants, not new current product records.
notice_migrations=[
 (2,'PAYROLL CHECKING ACCOUNT / REGULAR CHECKING INDIVIDUAL / BUDGET CHECKING','REGULAR CHECKING CORPORATE'),
 (3,'PRIORITY CHECKING INDIVIDUAL','PRIORITY CHECKING CORPORATE'),
 (4,'PRIORITY CHECKING CORPORATE','PRIORITY CHECKING INDIVIDUAL'),
 (4,'REGULAR CHECKING CORPORATE','REGULAR CHECKING INDIVIDUAL'),
 (4,'EGOV CHECKING','REGULAR CHECKING CORPORATE'),
 (5,'PASSBOOK SA REG INDIVIDUAL / DEBIT SAVINGS / PAYROLL DEBIT SAVINGS / OFW PESO SAVINGS / SSS PENSIONER SAVINGS','PASSBOOK SAVINGS CORPORATE'),
 (6,'TOP SAVER INDIVIDUAL','TOP SAVER CORPORATE'),
 (6,'OFW USD SAVINGS','USD PAYROLL SAVINGS PASSBOOK / USD SAVINGS CORPORATE'),
 (7,'PASSBOOK SA REGULAR CORPORATE','PASSBOOK SA REGULAR INDIVIDUAL'),
 (7,'TOP SAVER CORPORATE','TOP SAVER INDIVIDUAL')]
for page,old,new in notice_migrations:
 p=next(x for x in PRODUCTS if x['Bank ID']=='SB-026' and x['Official Product Name']==new.split(' / ')[0])
 V(p,sid,'Affected account conversion',['FROM','TO'],[old,new],'PDF page'+str(page)+'; visual FROM/TO column inspection',kind='DATED_MIGRATION_NOTICE',effective='2025-08-15',notes='Not a statement that every individual account is converted or discontinued.')
sid='S4-6FB55E81A794'
cards=[('Visa Classic','PHP300/year'),('Visa Gold','PHP600/year'),('Mabuhay Miles NOW Mastercard','PHP1,000/year; first3years free'),('Essentials Mastercard','PHP1,200/year'),('Alturas Visa','PHP1,200/year'),('Cashback Titanium Mastercard','PHP2,500/year principal'),('Platinum Mastercard','PHP3,000/year'),('Mabuhay Miles Platinum Mastercard','PHP3,000/year'),('Diamond UnionPay','PHP3,000/year'),('LSGHAA Platinum Mastercard','PHP3,000/year'),('Mabuhay Miles World Mastercard','PHP6,000/year'),('World Elite Mastercard','PHP50,000/year principal; PHP25,000/year supplementary'),('Ze-Lo Mastercard','No annual fee for life'),('Cart Mastercard','No annual fee for life')]
for name,fee in cards:
 p=P('SB-026',name,'Credit Card',sid,locator='PDF page1 Annual Membership Fee product list',publication='2025-07',status='DATED_OFFICIAL_CARD_TARIFF_CURRENT_AVAILABILITY_RECONFIRM')
 F(p,'Annual Credit Card Fee',fee,locator='PDF page1 Annual Membership Fee; first-year waivers and exceptions apply',basis='ANNUAL_MEMBERSHIP',kind='DATED_2025_TARIFF')
F(p,'Processing Fees','Installment processing PHP250 for approved balance transfer/conversion/convert-to-cash/transaction conversion',locator='PDF page2 Installment Processing Fee',kind='DATED_2025_TARIFF')
issue('SB-026','Account conversion and dated card tariffs','FROM/TO directions preserved, affected groups can migrate both ways. Card tariff footerJuly2025; not a fresh availability confirmation. No contradictory conversion columns merged into a uniform current requirement.','P1')

# Philtrust: original blocked; official page excerpts give deposit conditions and business-loan fees.
sid=web('https://www.philtrustbank.com/services/savings-and-deposits?qt-requirements=0','WEB_PAGE_EXCERPT')
for name,cat,opening,maint,earn,loc in [
 ('PESO CHECKING ACCOUNTS','Checking','Individual/partnership/sole proprietor PHP10,000; CorporatePHP15,000','IndividualPHP10,000; CorporatePHP15,000',None,'L35-L59'),
 ('PESO SAVINGS ACCOUNTS','Savings','PHP2,000','PHP2,000','PHP5,000','L61-L78'),
 ('PESO SAVINGS ATM ACCOUNTS','Savings','PHP500','PHP500','PHP5,000','L79-L108'),
 ('PESO TIME DEPOSIT','Time Deposit','PHP5,000',None,None,'L111-L122')]:
 p=dep('SB-027',name,sid,opening,maint,earn,None,locator=loc,cat=cat)
 if cat=='Savings':F(p,'Transaction Fees','PHP300 below-required-balance fee after2consecutive months; early closewithin30daysPHP200',locator=loc)
 if name=='PESO SAVINGS ATM ACCOUNTS':F(p,'Transaction Fees','IBFTPHP25; acquirer inquiryPHP2; acquirer withdrawalPHP15; other source conditions apply',locator='L99-L108')
sid=web('https://www.philtrustbank.com/services/loans?qt-requirements_for_loans=1','WEB_PAGE_EXCERPT')
p=P('SB-027','Business Loans','Business Loan',sid,needle='business loans')
F(p,'Transaction Fees','Service fee2%p.a. on outstanding principal in addition to contracted loan interest; defaultpenalty2%monthly; commitmentfee0.25% orPHP2,500whichever higher',locator='L88-L99',basis='SERVICE_FEE_ANNUAL_VS_PENALTY_MONTHLY_NOT_INTEREST_QUOTE')
F(p,'Processing Fees','Real estateappraisalPHP2,500MetroManila orPHP5,000outside, pluspublished additional-title/location/travel charges',locator='L53-L79')
F(p,'Documentary Requirements','Creditapplication,customerform,photos,2governmentphotoIDs,COE,ITR,DTI(ifsoleproprietor),assets/liabilities,financialstatements; realestate/deposit collateral checklists separate',locator='L100-L139')
sid=web('https://www.philtrustbank.com/services/philtrust-online','WEB_PAGE_EXCERPT')
p=P('SB-027','Philtrust Online','Digital Banking',sid)
F(p,'Digital Banking Availability','Bank-published browser-based internet banking',needle='browser-based')
issue('SB-027','Legacy standalone personal loan not reverified','Original PRD-0029 Personal Loans is preserved as an original reference. Current reviewed page describes business loans; not relabelled as an unsecured retail personal loan. Direct403 and obsolete annual-report404 recorded.','P1')

# PSBank current product page and dated application form provide distinct rate bases.
p=P('SB-029','PSBank Flexi Personal Loan with Prime Rebate','Personal Loan','S4-517F71FB0916',needle='Flexi')
for f,v,loc,basis in [
 ('Interest Rate','Revolving2.5% monthly; term1.75% monthly add-on; annualEIR revolving34.49%(12months),term42.88%(24months),41.29%(36months)','C124-C131','MONTHLY_REVOLVING_MONTHLY_ADD_ON_ANNUAL_EIR_DISTINCT'),
 ('Documentary Requirements','Completed application and1primaryID or2secondaryIDs; additional terms/checks apply','C238-C242','NOT_A_RATE'),
 ('Processing Fees','See original booking-fee matrix and March2026 application form; first-year annual servicefeePHP1,500or1%creditline whichever higher; renewalPHP1,500','Original page booking fees; application PDF page2 Fees and Charges','LOAN_SERVICE_FEE_NOT_CREDIT_CARD_ANNUAL_FEE')]:
 F(p,f,v,locator=loc,basis=basis)
sid='S4-C507E3CD09F1'
F(p,'Interest Rate','EIR34.49%p.a.revolving12months;42.88%p.a.term24months;41.29%p.a.term36months',sid,locator='PDF form March2026 Fees and Charges Finance Charge',publication='2026-03',basis='ANNUAL_EFFECTIVE_RATE')
p=dep('SB-029','PSBank Peso Time Deposit','S4-D60B9A056966','PHP10,000',None,None,None,needle='Peso Time')
F(p,'Deposit Placement Term','30,60or90days',needle='90')
F(p,'Interest Rate','Prevailing bank rate; product page links rate schedule',needle='prevailing interest',verification='REQUIRES_DIRECT_BANK_INQUIRY')
p=P('SB-029','PSBank Online','Digital Banking','S4-6CC1B45C63DA')
F(p,'Digital Banking Availability','Official online banking terms/service page',needle='PSBank Online')
for sid,cat in [('S4-5ADA19875201','Savings'),('S4-3A5830025DCE','Checking')]:
 s=source(sid);sp=BeautifulSoup((ROOT/s['File']).read_bytes(),'html.parser')
 # Index card headings only; do not treat the global navigation as separate offerings.
 for h in sp.find_all(['h2','h3','h4']):
  name=h.get_text(' ',strip=True)
  if name.startswith('PSBank') and not any(z in name for z in ['Application','Portal','Prime Rebate','Live','Queue','Contact']):
   P('SB-029',name,cat,sid,needle=name,status='OFFICIAL_PRODUCT_LISTING_DETAIL_NOT_VERIFIED')
issue('SB-029','Rates-page extraction limitation','Rate landing page exposes tab labels without numerical tables. Do not manufacture figures from the tab names; Flexi product and March2026 form are separately evidenced.','P2')

# RCBC deposit advisory: the TO column, not the previous0.150%, is the revised rate.
sid='S4-F5515866863E'
for name in ['Digital Savings','eWoman','RCBC GoSavers','RCBC Remittance','Regular Savings','SSS Pensioner']:
 p=P('SB-031',name,'Savings',sid,needle=name,effective='2026-07-01',notes='Advisory names these non-tiered products. Availability of new applications not inferred from rate notice.')
 F(p,'Interest Rate','0.125% p.a. revised rate; previous0.150% retained only as history',locator='HTML table1 non-tiered row TO column; advisory date',basis='PER_ANNUM',effective='2026-07-01',kind='DATED_RATE_CHANGE')
for name in ['RCBC OneAccount','Dragon Peso Savings']:
 # Avoid inventing an exact spelling: source heading/body is checked at runtime.
 actual='OneAccount' if 'OneAccount' in name else 'Dragon'
 if not any(actual.casefold() in l.casefold() for l in lines(sid)):continue
 p=P('SB-031',name,'Checking' if actual=='OneAccount' else 'Savings',sid,needle=actual,notes='Tiered advisory retained; no fabricated interpolation across tiers.')
 for ti in [2]:
  rows=table(sid,ti)
  for ri,row in enumerate(rows[1:],2):V(p,sid,'Tiered advisory FROM and TO retained',rows[0],row,f'HTML table{ti}, row{ri}',basis='PER_ANNUM',kind='DATED_RATE_CHANGE',effective='2026-07-01')
# RCBC card tariff has names as definition-like blocks, with client/currency variants.
sid='S4-EF8FFA752E6C';ls=lines(sid)
start=next(i for i,l in enumerate(ls) if l.endswith('Annual Membership Fees'))
end=next(i for i,l in enumerate(ls) if i>start and l.endswith('Interest Rates'))
for i in range(start+1,end,3):
 chunk=ls[i:i+3]
 if len(chunk)!=3:continue
 name=re.sub(r'^C\d+: ','',chunk[0]);principal=re.sub(r'^C\d+: ','',chunk[1]);supp=re.sub(r'^C\d+: ','',chunk[2])
 if not any(z in principal.lower() for z in ['year','month','free']):raise ValueError('RCBC card parsing drift '+str(chunk))
 p=P('SB-031',name,'Credit Card',sid,needle=name,notes='First-year membership waived as published. Currency and principal/supplementary conditions kept distinct; monthly fees never annualized.')
 F(p,'Annual Credit Card Fee',principal,locator=chunk[1].split(':')[0],basis='MONTHLY_MEMBERSHIP' if '/month' in principal else 'ANNUAL_MEMBERSHIP_OR_WAIVER')
 V(p,sid,'Membership schedule',['Principal','Supplementary'],[principal,supp],chunk[0].split(':')[0]+'-'+chunk[2].split(':')[0],basis='SOURCE_YEAR_OR_MONTH_LABELS')
 F(p,'Interest Rate','3.00% monthly; retail monthly EIR3.00%',locator='C179-C183',basis='MONTHLY_CARD_FINANCE_AND_MONTHLY_EIR')
 F(p,'Processing Fees','PulzUnli0% conversions belowPHP10kPHP100;10k–<20kPHP200;20k+1%; conversions viaPulz only from2026-10-30',sid='S4-82541C23F933',locator='C94-C125; HTML table1',effective='2026-10-30',publication='2026-07-31',kind='DATED_CURRENT_CHANNEL_CHANGE')
p=P('SB-031','Personal Loan','Personal Loan','S4-F5A7B73443F2',needle='RCBC Personal Loan')
for f,v,loc in [('Loan Amount','Up toPHP5million','C94-C99'),('Loan Term','6 to60months','C100-C103'),('Eligibility Requirements','Age21 to70at maturity; permanent employment; monthlygrossPHP15,000with credit history/PHP25,000new-to-credit; self-employed2profitable years andcredit history','C106-C120'),('Documentary Requirements','Application;governmentID;employedITR/COE/1monthpayslip;self-employedITR/AFS andregistration,bank/cardstatements','C121-C141'),('Processing Fees','Fee deducted from proceeds; amount not disclosed;0.75%DST when loan exceedsPHP250,000','C152-C160')]:
 F(p,f,v,locator=loc)
p=P('SB-031','Salary Loan','Salary Loan','S4-78E09DAC401A',needle='RCBC Salary Loan')
F(p,'Loan Amount','Up to6xmonthly salary orPHP2million',locator='C130-C135')
F(p,'Eligibility Requirements','Partnercompany at least3years operating/profitable and50regular employees; employee21to70at maturity,Filipino/permanentresident,2yearsemployment/1current,PHP10,000gross monthly',locator='C105-C122; C141-C149')
issue('SB-031','Rate notices and replaced card channels','RCBC Jul1,2026 TO-rate is distinguished from prior rate. Oct30,2026 advisory supersedes older hotline/web installment instructions; fees cannot be copied from2025 without this update.','P1')

# Security Bank bank-fee table and active/unavailable card status are distinct evidence.
sid=web('https://www.securitybank.com/personal/accounts/fees-charges/','WEB_PAGE_EXCERPT')
for name,cat,opening,maint,earn,rate,loc,eff in [
 ('All Access Account','Checking','No opening balance','PHP10,000','PHP100,000','0.05% p.a.','L209-L218','2026-07-31'),
 ('Easy Savings Account','Savings','No opening balance','PHP3,000','PHP100,000','0.05% p.a.','L212-L218','2026-05-01'),
 ('GoalSetter','Savings','PHP500','PHP0',None,'0.5000% to3.0000% p.a.;balance-dependent','L215-L219','2026-09-30')]:
 p=dep('SB-041',name,sid,opening,maint,earn,rate,locator=loc,cat=cat,effective=eff,notes='Account table has broad2024heading plus specific2026cell changes; cell-specific dates take precedence.')
 F(p,'Transaction Fees','InstaPayPHP10 from2026-01-11; GoldCircle/Wealthwaivers; PESONetPHP50 subject to clientwaivers',locator='L234-L243',effective='2026-01-11')
 if name!='GoalSetter':F(p,'Debit Card Availability','Free upon account opening; separate minimum for AllAccess passbook/checkbookfree',locator='L216-L218')
sid=web('https://www.securitybank.com/personal/credit-cards/','WEB_PAGE_EXCERPT')
for name,needle,st in [
 ('World Mastercard','World','OFFICIAL_PRODUCT_LISTING_CURRENT_TERMS_RECONFIRM'),
 ('Platinum Mastercard','Platinum','OFFICIAL_PRODUCT_LISTING_CURRENT_TERMS_RECONFIRM'),
 ('Complete Cashback Platinum Mastercard','Complete Cashback','OFFICIAL_PRODUCT_LISTING_CURRENT_TERMS_RECONFIRM'),
 ('Gold Mastercard','Gold','CURRENTLY_UNAVAILABLE_AS_PUBLISHED'),
 ('Wave Mastercard','Wave','CURRENTLY_UNAVAILABLE_AS_PUBLISHED')]:
 p=P('SB-041',name,'Credit Card',sid,needle=needle,status=st)
 if name=='Wave Mastercard':F(p,'Annual Credit Card Fee','No annualfee forever as published; new applications currently unavailable',needle='annual',locator='Official card index Wave card block',kind='UNAVAILABLE_PRODUCT_TERMS')
sid=web('https://www.securitybank.com/business/loans/sme-business-express/','WEB_PAGE_EXCERPT')
p=P('SB-041','Business Express Loan','Business Loan',sid)
for f,v,loc in [('Processing Fees','PHP3,000;notarialPHP400soleproprietor/PHP800partnership-corporation;DST0.75%','L234-L240'),('Loan Amount','PHP1million toPHP7.5million subject to conditions','L247-L257'),('Loan Term','12/18/24/36months;loanPHP3million+ canextend60months','L261-L265'),('Eligibility Requirements','Philippine registered business;operating3years;latest1yearprofitable;debt≤40%monthlycompanyincome','L274-L280')]:
 F(p,f,v,locator=loc)
for name,cat,url in [('Auto Loan','Auto Loan','https://www.securitybank.com/personal/loans/auto-loan-car-loan/'),('Home Loan','Housing Loan','https://www.securitybank.com/personal/loans/home-loan-housing-mortgage/')]:
 sid=web(url,'WEB_PAGE_EXCERPT');P('SB-041',name,cat,sid,needle='Car Loan' if cat=='Auto Loan' else 'Home Loan')
issue('SB-041','Unavailable card / old combined personal-loan record','Gold andWave are currently unavailable on bank card index. OriginalPRD-0020 Personal Loan/ReadyCash is an ambiguous aggregate and is not replaced by an invented standalone loan.','P1')

# UnionBank content is indexed-only when live fetch returns403 or a JS shell.
sid=web('https://www.unionbankph.com/accounts/faq?report=1','OFFICIAL_INDEXED_EXCERPT')
p=dep('SB-043','Personal Savings Account',sid,'None','None',None,None,locator='Official indexed Digital Account Opening FAQ')
F(p,'Transaction Fees','Savings annualfeePHP350;firstyearwaived;subsequentwaiver atPHP10,000ADB. FAQ givesInstaPayPHP10/PESONetfree; currentchanneltariffneedsbankconfirmation.',locator='Official indexed annualfees and transfers FAQ',verification='OFFICIAL_INDEXED_EXCERPT_ONLY_NOT_CURRENTLY_VERIFIED')
sid=web('https://www.unionbankph.com/SSSQuickCard','OFFICIAL_INDEXED_EXCERPT')
dep('SB-043','SSS QUICK CARD',sid,'None','None','PHP10,000','0.10%; annualperiodnotexpresslystated',locator='Official indexed Features and Fees',notes='PHP350 annualfee waivedatADBPHP2,000or age60+; no generic deposit annualfee assumption.')
sid=web('https://www.unionbankph.com/personal-loan','OFFICIAL_INDEXED_EXCERPT')
p=P('SB-043','UnionBank Personal Loan','Personal Loan',sid)
for f,v in [('Loan Amount','Up toPHP2million'),('Loan Term','Up to5years'),('Eligibility Requirements','Age21–65;Filipino/localresidentforeignerwithPhilippinebilling;TIN;principalcreditcard;annualgrossPHP250,000'),('Documentary Requirements','Governmentphoto/signatureID;incomeevidencebyemployment;self-employedbusinessITR andAFS;foreignresidentadditionaldocuments')]:
 F(p,f,v,locator='Official indexed Eligibility / Requirements',verification='OFFICIAL_INDEXED_EXCERPT_ONLY_NOT_CURRENTLY_VERIFIED')
F(p,'Rate Illustration','26.9% averageACR used in example; not a universally offered rate',locator='Official indexed amortization example disclaimer',kind='ILLUSTRATION_EXCLUDED_FROM_REGULAR_RATE',basis='ANNUAL_CONTRACTUAL_EXAMPLE')
sid=web('https://www.unionbankph.com/homeloan','OFFICIAL_INDEXED_EXCERPT')
p=P('SB-043','Home Loan','Housing Loan',sid,needle='home')
for f,v in [('Loan Amount','MinimumPHP200,000;up to60%appraisal or90%accrediteddevelopercontract'),('Loan Term','Condo20years;house/lot orqualifieddeveloper25years'),('Interest Rate','Prevailingrateat release;fixing1–5years;no numericregularquote'),('Documentary Requirements','Application;ID;civilstatus/residency/billing;incomeevidencebyemployment;developer/property/title/tax/appraisalrequirements')]:
 F(p,f,v,locator='Official indexed Home Loan features and document lists',verification='OFFICIAL_INDEXED_EXCERPT_ONLY_NOT_CURRENTLY_VERIFIED')
sid=web('https://www.unionbankph.com/cards-fees','OFFICIAL_INDEXED_EXCERPT')
for name,fee in [('UnionBank Rewards Visa Platinum','PHP2,500'),('UnionBank Rewards Platinum Mastercard','PHP2,500'),('UnionBank Cash Back Visa Platinum','PHP4,500'),('UnionBank Cash Back Titanium Mastercard','PHP4,500'),('UnionBank Miles+ Visa Signature','PHP5,000'),('UnionBank Miles+ World Mastercard','PHP5,000'),('UnionBank Reserve Visa Infinite','PHP12,000'),('UnionBank Reserve World Elite Mastercard','PHP12,000'),('UnionBank S&R Visa Platinum','No Credit Card Annual Fee'),('UnionBank Shell Power Visa Gold','PHP2,500'),('UnionBank Shell Power Visa Platinum','PHP2,800'),('UnionBank Mercury Drug Visa Gold','PHP2,000'),('UnionBank Grab Platinum Mastercard','PHP2,500'),('UnionBank U Platinum Mastercard','No Credit Card Annual Fee'),('UnionBank U Visa Platinum','No Credit Card Annual Fee')]:
 p=P('SB-043',name,'Credit Card',sid,publication='2025-07',notes='July2025 tariff captured only through official indexed excerpt; current applicability not independently verified.')
 F(p,'Annual Credit Card Fee',fee+' primary/year as2025tariff',locator='Official indexed July2025 Annual Membership Fees table',verification='OFFICIAL_INDEXED_EXCERPT_ONLY_NOT_CURRENTLY_VERIFIED',kind='DATED_2025_TARIFF',basis='ANNUAL_MEMBERSHIP')
issue('SB-043','Indexed-only and inconsistent legacy FAQ','Live fetch403/JSshell. Indexed FAQ contains legacy products and transferfee statements that differ across FAQ sections. Only explicitly sourced records retained; no claim of current tariff verification.','P1')

# Producers: reuse all27 completed Phase3 records, IDs and claim evidence without refetch or mutation.
prior=ROOT/'datasets/03_Cleaned_Data/Phase_03_Rural_Cooperative'
prior_products=[p for p in read(prior/'product_catalog.json') if p['Bank ID']=='SB-028']
prior_claims=[c for c in read(prior/'claim_evidence.json') if c['Bank ID']=='SB-028']
for s in read(prior/'source_register.json'):
 if s['Bank_ID']=='SB-028':SOURCES[s['Source_ID']]=s
for old in prior_products:
 name=old['Official Product Name'];ident=old['Unique Product ID'];REG['SB-028|'+norm(name)]=ident
 p=P('SB-028',name,old['Product Category'],old['Source ID'],locator='Reused Phase3 product and claim evidence; original source locators retained',status='REUSED_PHASE3_OFFICIAL_EVIDENCE_CURRENT_TERMS_RECONFIRM',publication=old.get('Publication Date'),effective=old.get('Effective Date'),notes='Reused completed Phase3 Producers research; no duplicate bank/product creation.')
 assert p['Product ID']==ident
 for f in FIELDS:
  if f in old and old.get(f+' Status') not in ['Not Applicable','Not Publicly Disclosed','Not Verified']:
   F(p,f,old[f],locator='Phase3 product_catalog.json '+ident+' field '+f,verification='REUSED_PHASE3_PUBLISHED_EVIDENCE')
 for c in prior_claims:
  if c['Product ID']!=ident or c['Field']=='Official Product Name':continue
  F(p,c['Field'],c.get('Value Original') or c.get('Value'),sid=c['Source ID'],locator=c['Evidence Locator'],verification=c.get('Verification','REUSED_PHASE3_PUBLISHED_EVIDENCE'),effective=c.get('Effective Date'),publication=c.get('Publication Date'))
 for v in read(prior/'product_terms_variants.json'):
  if v['Product ID']==ident:
   VARIANTS.append({'Variant ID':'P4V-'+str(len(VARIANTS)+1).zfill(6),'Product ID':ident,'Bank ID':'SB-028','Official Product Name':name,'Variant':v['Variant'],'Source ID':v['Source ID'],'Source URL':source(v['Source ID'])['Requested_URL'],'Evidence Locator':v.get('Evidence','HTML table '+str(v.get('Table'))+' row '+str(v.get('Row'))),'Original Phase3 Cells':v['Cells Original'],'Access Date':DAY,'Reuse Note':'Exact Phase3 evidence; no new rate inference'})
issue('SB-028','Known Phase3 fee conflicts retained','Producers InstaPay bankPHP25 versus BSPPhase2PHP10; BDA maintaining balance conflict retained in Phase3 source/issue evidence. Current branch tariff requires confirmation.','P1')

# Additional linked BPI/BANKCOM products whose detailed sources were collected after the first pass.
for name,sid,amount,term in [
 ('Auto Renew Time Deposit','S4-A2BCC0D9EAB7','PHP50,000','Minimum35days'),
 ('Plan Ahead Time Deposit','S4-F3FD462D15B3','PHP50,000','5years'),
 ('BPI Foreign Currency Time Deposit','S4-AEB12C220067',None,None)]:
 p=P('SB-009',name,'Time Deposit',sid,needle='Peso Auto Renew' if name.startswith('Auto Renew') else name)
 if amount:F(p,'Minimum Opening Deposit',amount,locator='C4-C13 explicit overview')
 if term:F(p,'Deposit Placement Term',term,locator='C4-C6 explicit overview')
 s=source(sid);ts=read(ROOT/s['Tables_File'])
 for t in ts:
  rows=t['Rows']
  for ri,row in enumerate(rows[1:],2):
   if len(row)==len(rows[0]) and any('%' in x for x in row):V(p,sid,'Currency/balance tier and placement tenor',rows[0],row,f"HTML table {t['Table']}, row {ri}",basis='PER_ANNUM_AS_PRODUCT_PAGE_LABELLED')
 if ts:F(p,'Interest Rate','Published balance/currency/tenor rate matrix; no cross-currency comparison assumed',locator='Product-page financial overview and rate tables',basis='PER_ANNUM')
 else:F(p,'Interest Rate','Rate available at branches; no numericalrate on page',needle='available in the branches',verification='REQUIRES_DIRECT_BANK_INQUIRY')
 if name=='Plan Ahead Time Deposit':issue('SB-009','Plan Ahead tax language requires reconfirmation','PlanAhead page uses tax-free marketing wording; no tax-exemption claim normalized as current. Consult bank for applicable present product terms; no legal assumption made.','P1',p['Product ID'])
for name,sid,amount,term in [
 ('Ka-Negosyo Credit Line','S4-E4D826FF9948','MinimumPHP1million','1yearrenewal validity'),
 ('Ka-Negosyo SME Loan','S4-4C477D5E5C45','MinimumPHP300,000','Maximum5years'),
 ('Ka-Negosyo Ready Loan','S4-0FFF2D9B47EC','MinimumPHP300,000','Maximum6months'),
 ('Ka-Negosyo SME Loan for Property Acquisition','S4-E6919CE70D4F','MinimumPHP1million','10years acquisition/construction/renovation')]:
 p=P('SB-009',name,'Business Loan',sid)
 F(p,'Loan Amount',amount,locator='C4-C10 overview')
 F(p,'Loan Term',term,locator='C4-C10 overview')
for name in ['One Passbook Investment Account (1PIA)','Future Secure Time Deposit','Regular Time Deposit','One-year Time Deposit','US Dollar Time Deposit','Euro Time Deposit']:
 p=P('SB-004',name,'Time Deposit','S4-9FF886CDAE40',needle='One Year Time Deposit' if name=='One-year Time Deposit' else name)
 if name=='Future Secure Time Deposit':
  F(p,'Minimum Opening Deposit','PHP50,000',needle='minimum placement of PHP50,000')
  F(p,'Deposit Placement Term','2,3or5years',needle='2, 3, and 5-year')
for name,sid,amount,term,docs in [
 ('Auto Loan','S4-C06B9B93A4E0','MinimumPHP100,000','12to60months','Application;ID;6monthsbankrecords;recentbilling;vehiclequotation;employedITR/COE/3monthspayslips;businessdocuments ifself-employed'),
 ('Home Loan','S4-134EB50811CC','MinimumPHP500,000','10to20years','Application;spouse/co-obligor photos;ID;3monthsbankrecords;civilstatus;incomeandproperty/collateral records according to applicanttype')]:
 p=P('SB-004',name,'Auto Loan' if name=='Auto Loan' else 'Housing Loan',sid,needle='Application Form',locator='Linked official '+name+' Loanable Amount / Term / Application Requirements')
 F(p,'Loan Amount',amount,locator='C3-C7 Loanable Amount')
 F(p,'Loan Term',term,locator='C5-C9 Term')
 F(p,'Documentary Requirements',docs,locator='Application Requirements General / Employed / Self-employed sections')

# Add explicit positive debit/digital publication claims only where the original text actually states the service.
for p in PRODUCTS:
 if p['Bank ID']=='SB-028':continue
 if p['Product Category']=='Debit Card' and p['Debit Card Availability Status']=='Not Verified':
  F(p,'Debit Card Availability','Officially listed debit-card product; current issuance terms require bankconfirmation',locator=p['Evidence Locator'])
 if p['Product Category']=='Digital Banking' and p['Digital Banking Availability Status']=='Not Verified' and 'DEACTIVATED' not in p['Product Status']:
  F(p,'Digital Banking Availability','Official service publication; current access/fees subject to bankconditions',locator=p['Evidence Locator'])
# PSBank product-card text uses paragraphs rather than heading tags.
for sid,cat,selected in [
 ('S4-5ADA19875201','Savings',['PSBank Kiddie and Teen Savings','PSBank Peso Personal ATM Savings','PSBank Peso Passbook Savings','PSBank USD Passbook Savings','PSBank Peso OFW ATM Savings']),
 ('S4-3A5830025DCE','Checking',['PSBank Regular Checking','PSBank Premium Checking'])]:
 for name in selected:
  if any(name in l for l in lines(sid)):P('SB-029',name,cat,sid,status='OFFICIAL_PRODUCT_LISTING_DETAIL_NOT_VERIFIED')
p=next(p for p in PRODUCTS if p['Bank ID']=='SB-029' and p['Official Product Name']=='PSBank Flexi Personal Loan with Prime Rebate')
F(p,'Eligibility Requirements','FilipinoPhilippineresident;22–54at application;employee2yearsregular/1current orbusiness3profitable years;monthlygrossPHP15,000employed/PHP30,000self-employed;contactdetailsrequired',locator='C230-C237')
F(p,'Processing Fees','BookinghandlingfeePHP1,500or1%approvedcreditlinewhicheverhigher;renewalPHP1,500',locator='C185-C187; C217-C218')
# Source-supported Security auto details, including distinct standard / advance-payment rate matrix.
p=next(p for p in PRODUCTS if p['Bank ID']=='SB-041' and p['Official Product Name']=='Auto Loan')
for f,v,loc in [
 ('Loan Amount','Up to80%brandnewpurchaseprice;70%secondhandappraisal','L244-L256'),
 ('Loan Term','Brandnew12–60months;secondhand12–48months;carage+tenor≤11years','L244-L256'),
 ('Eligibility Requirements','Age21–65at maturity;resident/OFW/foreignapplicantguarantorconditions;PHP100,000jointmonthlygross;employment2years;businessentity3yearsorstartupco-makerconditions','L291-L309'),
 ('Documentary Requirements','Signedcarloanform;borrower/spouse/co-makerID;dealerquote;incomeITR/payslips/COE;OFWcontract/remittances;businessAFS/registration/statements;used/importedvehiclepapers','L310-L338')]:F(p,f,v,locator=loc)
for term,standard,advance in [(12,'5.61%','4.80%'),(18,'8.44%','7.57%'),(24,'12.14%','11.19%'),(36,'18.18%','17.16%'),(48,'24.72%','23.61%'),(60,'32.52%','31.29%')]:
 V(p,p['Source ID'],'Brand-new vehicle; published term',['Term months','Standard','One month advance'],[term,standard,advance],'L257-L265 Brand New Car Loan Rates',basis='TENOR_RATE_PERIOD_NOT_LABELLED_AS_ANNUAL; NO_ANNUALIZATION',notes='Do not label a full-term add-on matrix as an annual interest rate.')
F(p,'Interest Rate','Standard versus one-month-advance tenor rate matrix retained; annualbasisnotinferred',locator='L257-L265',basis='TERM_SPECIFIC_RATE_NOT_ASSUMED_PA')

# Stable alias for the canonical Metrobank M Free card after exact issuer-name verification.
mfree=[p for p in PRODUCTS if p['Bank ID']=='SB-023' and norm(p['Official Product Name'])==norm('M Free Mastercard')]
if len(mfree)==1:
 p=mfree[0];oldid=p['Product ID'];p['Product ID']='PRD-0006';REG[p['Registry Key']]='PRD-0006'
 for rows in [CLAIMS,VARIANTS,MAPPING]:
  for row in rows:
   if row.get('Product ID')==oldid:row['Product ID']='PRD-0006'
 for row in MAPPING:
  if row['Product ID']=='PRD-0006':row['Mapping Basis']='Explicit alias: original Metrobank M Free Card = issuer M Free Mastercard'
 CURATION_NOTES.append('PRD-0006 reused for exact issuer M Free Mastercard; no new identity for a proven naming variant.')
