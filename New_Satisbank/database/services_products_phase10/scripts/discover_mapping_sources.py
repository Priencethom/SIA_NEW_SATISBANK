"""Follow current official CBS navigation links for three unresolved product pages."""
import json,sys,re
from pathlib import Path
import collect_official_sources as collector
APP=collector.APP;OUT=collector.OUT
discoveries=[
('PRD-0502','https://www.cbs.com.ph/Deposit_Products.aspx','https://www.cbs.com.ph/personal/deposit_products/savings_accounts/Basic_Deposit.aspx','Basic Deposit'),
('PRD-0512','https://www.cbs.com.ph/Loan_Products.aspx','https://www.cbs.com.ph/personal/loan_products/consumer_loans/Easi_Funds_Salary_Loan.aspx','Easi-Funds Salary Loan'),
('PRD-0513','https://www.cbs.com.ph/Loan_Products.aspx','https://www.cbs.com.ph/personal/loan_products/Easi_APDS_Loans.aspx','Easi-APDS Loan')]
results=collector.read(OUT/'evidence/SOURCE_FETCH_RESULTS.json');existing={r['URL'] for r in results};links=[]
for pid,old,url,label in discoveries:
 row={'URL':url,'Bank_IDs':['SB-011'],'Source_Keys':[],'Purposes':['OFFICIAL_NAVIGATION_PRODUCT_DISCOVERY'],'Previous_Archive_SHA256s':[]}
 result=collector.fetch(row)
 if url not in existing:results.append(result);existing.add(url)
 links.append({'Product_ID':pid,'Bank_ID':'SB-011','Old_URL':old,'Current_Official_URL':url,'Anchor_Text':label,'Discovered_On':'https://www.cbs.com.ph/business/sme_biz_loan/Domestic_Standby_LoC.aspx','Evidence_ID':result['Evidence_ID'],'Fetch_Result':result['Fetch_Result']})
collector.write(OUT/'evidence/SOURCE_FETCH_RESULTS.json',results);collector.write(OUT/'evidence/DISCOVERED_OFFICIAL_LINKS.json',links)
reviews=collector.read(OUT/'cleaned/mapping_evidence61.json');byurl={r['URL']:r for r in results};overrides={r['Product_ID']:r['Current_Official_URL'] for r in links}
for r in reviews:
 r['Original_URL']=r['URL'];r['URL']=overrides.get(r['Product_ID'],r['URL']);h=byurl.get(r['URL'],{})
 r.update(Fresh_Result=h.get('Fetch_Result'),Evidence_ID=h.get('Evidence_ID'),Archive_File=h.get('Archive_File'),Archive_SHA256=h.get('Archive_SHA256'))
 text=(APP/h['Text_File']).read_text(encoding='utf-8') if h.get('Text_File') else ''
 contexts=[]
 for m in list(re.finditer(re.escape(r['Product_Name']),text,re.I))[-5:]:
  contexts.append(re.sub(r'\s+',' ',text[max(0,m.start()-80):m.end()+1500]))
 r['Fresh_Context_Review_Only']=list(dict.fromkeys(contexts))
collector.write(OUT/'cleaned/mapping_evidence61.json',reviews)
for r in reviews:
 if r['Product_ID'] in overrides:print(r['Product_ID'],r['Fresh_Result'],str(r['Fresh_Context_Review_Only'][-1:])[:1600])
print('Official source registry',len(results))
