"""Final semantic review and conservative extraction of explicit label/value facts."""
from phase04_more import *
# Extract only labelled financial values, not calculator defaults or FAQ hypothetical amounts.
for p in PRODUCTS:
 if p['Bank ID']!='SB-023' or not any(z in p['Product Category'] for z in ['Savings','Checking']):continue
 ls=lines(p['Source ID']);section='Original product page'
 for i,l in enumerate(ls):
  text=re.sub(r'^[LC]\d+:\s*','',l)
  if text in ['Peso','US Dollar','Dollar','PHP','USD']:section=text
  for field,pat in [('Minimum Opening Deposit',r'^Initial Deposit\s*:?\s*(.*)$'),('Maintaining Balance',r'^Maintaining Balance\s*:?\s*(.*)$'),('Minimum Balance to Earn Interest',r'^Minimum to Earn Interest\s*:?\s*(.*)$'),('Interest Rate',r'^\*?Interest Rate\s*:?\s*(.*)$')]:
   match=re.match(pat,text,re.I)
   if not match:continue
   value=match.group(1).strip()
   if not value and i+1<len(ls):value=re.sub(r'^[LC]\d+:\s*','',ls[i+1]).strip()
   if not value or re.match(r'^(Initial|Maintaining|Minimum|Interest|See|Visit|Want)\b',value,re.I):continue
   if not re.search(r'\d|N/?A|None|zero',value,re.I):continue
   if field=='Maintaining Balance' and p['Official Product Name']=='Spark Savings Account':value+='; starts in12thmonth; converts toregular atage22'
   status='OFFICIALLY_PUBLISHED_SEE_CONDITIONS'
   if field=='Interest Rate' and re.search(r'\d+\.\d+\.\d+',value):status='MALFORMED_OFFICIAL_VALUE_NOT_NUMERICALLY_VERIFIED'
   F(p,field,value,locator=l.split(':')[0]+(' and following value' if not match.group(1).strip() else ''),basis='PERIOD_NOT_ASSUMED_ANNUAL' if field=='Interest Rate' else 'ORIGINAL_DENOMINATION_AND_CONDITIONS',verification=status,variant=section)
   if status.startswith('MALFORMED'):issue('SB-023','Malformed SSS pensioner interest rate','Official page prints0.0.625%; other passages also conflict on maintaining-balance wording. Preserve original text; do not silently normalize to0.0625%.','P1',p['Product ID'])
for p in PRODUCTS:
 if p['Bank ID']=='SB-009' and p['Product Category']=='Credit Card':
  free='Free+' in p['Official Product Name']
  F(p,'Interest Rate','Retail nominal2.5%/monthlyEIR2.25%;cash nominal2.5%/monthlyEIR2.65%' if free else 'Retail nominal3%/monthlyEIR2.73%;cash nominal3%/monthlyEIR3.16%',sid='S4-A01E4CB86CBF',locator='HTML table2 product-group rows and explicit monthly EIR header',basis='MONTHLY_NOMINAL_AND_MONTHLY_EIR_DISTINCT')
p=next(p for p in PRODUCTS if p['Bank ID']=='SB-009' and p['Official Product Name']=='#SaveUp')
F(p,'Transaction Fees','BPI Debit Mastercard requestPHP200',sid='S4-8C59773B54C4',needle='only Php 200')
F(p,'Digital Banking Availability','All-digital account opening, transfers, bills and eCard loading viaBPIapp',sid='S4-8C59773B54C4',locator='C23-C32')
# A quotation request is not a numerical interest-rate disclosure.
for c in CLAIMS:
 if c['Field']=='Annual Credit Card Fee' and '/month' in str(c['Value']).lower() and c['Rate / Fee Basis']=='Not stated / see source':
  c['Rate / Fee Basis']='PUBLISHED_ANNUAL_OR_MONTHLY_PAYMENT_OPTIONS_SEE_FOOTNOTES'
 if c['Field']=='Interest Rate' and '%' not in str(c['Value']) and any(z in str(c['Value']).lower() for z in ['prevailing','posted rate','board rate','not stated','not published','quote required']):
  c['Verification Status']='REQUIRES_DIRECT_BANK_INQUIRY'
# Keep malformed published values visible but outside numeric/source-supported completeness.
