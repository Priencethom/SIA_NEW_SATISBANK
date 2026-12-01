"""Professional Phase 10 Excel outputs and explicit-denominator completeness measurements."""
import ast,collections,csv,datetime,json,math,re,sys
from pathlib import Path
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Alignment,Font,PatternFill
from openpyxl.formatting.rule import FormulaRule,ColorScaleRule
from openpyxl.utils import get_column_letter
from evidence_audit import APP,OUT,TABLE,DATA,BANKS,TAX,VERSIONS,LIVE_PRODUCTS,OWNED,CLAIMS,FETCH,ASOF,read,write,number,assert_operational_gate,source_fields
def csvwrite(p,rows,headers=None):
 headers=headers or list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=headers,lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:'' if r.get(k) is None else json.dumps(r[k],ensure_ascii=False,default=str) if isinstance(r[k],(dict,list)) else str(r[k]) for k in headers})
def clean(name):return read(OUT/'cleaned'/(name+'.json'))
def percentage(a,b):return a/b if b else None
def nice(w):
 for s in w:
  s.freeze_panes='A2';s.auto_filter.ref=s.dimensions;s.sheet_view.showGridLines=False;s.print_title_rows='1:1';s.row_dimensions[1].height=32
  s.sheet_properties.tabColor='155E93'
  for c in s[1]:
   c.font=Font(name='Calibri',bold=True,color='FFFFFF',size=11);c.fill=PatternFill('solid',fgColor='174A7E');c.alignment=Alignment(wrap_text=True,vertical='center')
  for col in range(1,s.max_column+1):
   header=str(s.cell(1,col).value or '');letter=get_column_letter(col)
   width=56 if any(x in header.casefold() for x in ['reason','evidence','url','requirements','context','conditions','notes','caveat','locator']) else 24
   s.column_dimensions[letter].width=width
   if any(x in header for x in ['Rate','Completeness','Percentage']) and header.endswith(('Rate','Completeness','Percentage')):
    # Fractions only in explicit metric columns, never percentage-point interest fields.
    if header in {'Bank Coverage Rate','Field Completeness','Phase8 Field Completeness','Phase9 Field Completeness','Phase10 Field Completeness','Mapping Rate','Source Verification Rate','Current Financial Validity Rate','Operational Release Readiness'}:
     for row in range(2,s.max_row+1):s.cell(row,col).number_format='0.00%'
     s.conditional_formatting.add(f'{letter}2:{letter}{s.max_row}',ColorScaleRule(start_type='num',start_value=0,start_color='FDE8E8',end_type='num',end_value=1,end_color='D7EEE7'))
   if any(x in header for x in ['Status','Decision','Confidence']):
    for word,color in [('Rejected','FDE8E8'),('Conflicting','FDE8E8'),('Requires','FFF2CC'),('Pending','FFF2CC'),('Ready','D7EEE7')]:
     s.conditional_formatting.add(f'{letter}2:{letter}{s.max_row}',FormulaRule(formula=[f'ISNUMBER(SEARCH("{word}",{letter}2))'],fill=PatternFill('solid',fgColor=color),stopIfTrue=True))
  for row in s.iter_rows(min_row=2):
   s.row_dimensions[row[0].row].height=42
   for c in row:
    c.font=Font(name='Calibri',size=10,color='24364B');c.alignment=Alignment(wrap_text=True,vertical='top')
    if isinstance(c.value,(datetime.datetime,datetime.date)):c.number_format='yyyy-mm-dd'
    elif isinstance(c.value,(int,float)) and not isinstance(c.value,bool) and c.number_format=='General':c.number_format='0.######'
    if c.data_type=='f':c.data_type='s'
def add_sheet(w,name,rows,headers=None):
 s=w.create_sheet(name[:31]);headers=headers or list(dict.fromkeys(k for r in rows for k in r)) or ['Status','Explanation']
 s.append(headers)
 if not rows:rows=[{'Status':'No rows','Explanation':'No issue found within the stated exact-scope rule; unknowns are not treated as duplicate values.'}]
 numeric={'annual_rate','monthly_rate','minimum_rate','maximum_rate','minimum_deposit','fee_amount','maintaining_balance','initial_deposit','balance_to_earn_interest','Numeric Value','Opening Deposit','Maintaining Balance','Minimum Balance To Earn Interest'}
 for r in rows:
  values=[]
  for key in headers:
   value=r.get(key)
   if isinstance(value,(dict,list)):value=json.dumps(value,ensure_ascii=False,default=str)
   if key in numeric and value is not None and number(value) is not None:value=number(value)
   if isinstance(value,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',value) and any(x in key.lower() for x in ['date','verified on','valid until']):value=datetime.date.fromisoformat(value)
   if isinstance(value,str) and len(value)>32767:raise ValueError('Excel cell too long; full source must stay in separate evidence')
   values.append(value)
  s.append(values)
 return s
README=[
 {'Topic':'Scope','Definition':'Phase 10 investigation and proposals only. Live records, taxonomy, operational tables and application files are unchanged.'},
 {'Topic':'Ready for Review','Definition':'A fact package is sufficiently supported for human review; it is not approved, operationally VERIFIED, or automatically eligible for recommendations.'},
 {'Topic':'Evidence dates','Definition':'Actual HTTP capture times, regulator maintenance dates, source publication/as-of dates and financial effective dates are separate. Missing effective/expiry dates remain NULL.'},
 {'Topic':'Zero and missing','Definition':'Genuine explicit zeros remain numeric zero. Missing/unverified values remain blank or carry an explicit status; percentage fees are not currency amounts.'},
 {'Topic':'Geography','Definition':'National/digital or unspecified publication scope never establishes a particular Pangasinan branch product offer.'},
 {'Topic':'Approval','Definition':'Reviewer identity/approval and operational verified-on/valid-until fields are not invented. No CORROBORATED proof is promoted to VERIFIED.'},
 {'Topic':'History','Definition':'Source/legacy/history records are preserved; 12 supported historical claims remain separately archived in Phase 8 and are not in this current-publication staging batch.'},
 {'Topic':'Interest units','Definition':'Annual/monthly/add-on/APR/EIR and tier conditions are retained. Numeric rate values are percentage points, not Excel fractional percentages.'}]
def workbook(name,sheets):
 w=Workbook();w.remove(w.active);add_sheet(w,'Read Me',README)
 for title,rows in sheets:add_sheet(w,title,rows)
 nice(w);p=OUT/name;w.save(p);return {'File':name,'Sheets':{s.title:s.max_row-1 for s in w}}
def metrics():
 p8=read(APP/'datasets/05_Validation_Reports/Phase_08_Final_Integration/METRICS.json')
 candidates=clean('candidates');rates=clean('interest_rates');fees=clean('fees_balances');products=clean('products')
 frozen=[]
 for req in ['D012','D013','D014','D015','D016','D017','D018']:
  ms=[m for m in p8 if m['Requirement']==req];den=sum(m['After Denominator'] for m in ms);n=sum(m['After Substantive Cells'] for m in ms)
  frozen.append({'Requirement':req,'Profile Cell Denominator':den,'Populated Profile Cells':n,'Phase8 Field Completeness':n/den,'Phase9 Field Completeness':n/den,'Phase10 Field Completeness':n/den,
   'Source-Supported Publication Cells (Phase8 Scope)':sum(m['Source Supported Profile Cells'] for m in ms),
   'Live Operationally Verified Records':0,'Current Financial Validity Rate':0,'Operational Release Readiness':0,
   'Interpretation':'Frozen Phase8 profile reapplied: source workbook/live data unchanged. This measures substantive field population, not current verification. New research/proposals are separate.'})
 banks=[]
 groups=[('D012','Service Evidence',TABLE['sb_stage_service_evidence']),('D013','Named Loan Versions and Category References',
   [v for pid,v in VERSIONS.items() if str(next((p['Service_Category'] for p in read(APP/'datasets/03_Cleaned_Data/Phase_07_Validation/Products_Reviewed.json') if p['Product_ID']==pid),'')).startswith('LOAN_')]+[p for p in TABLE['sb_stage_products'] if p['product_id'] is None]),
   ('D014','Staged Products',TABLE['sb_stage_products']),('D014','Named Product IDs',[p for p in TABLE['sb_stage_products'] if p['product_id']]),
   ('D014','Supported Publication Versions',TABLE['sb_sp_product_versions']),('D015','Staged Rates',TABLE['sb_stage_rates']),('D016','Staged Fee-Balance Records',TABLE['sb_stage_fees']),('D017','Source Evidence',TABLE['sb_source_evidence'])]
 for req,label,rs in groups:
  field='subject_bank_id' if label=='Source Evidence' else 'bank_id';bids={r.get(field) for r in rs if r.get(field) in BANKS}
  banks.append({'Requirement':req,'Dataset':label,'Rows':len(rs),'Banks With Records':len(bids),'Bank Denominator':49,'Bank Coverage Rate':len(bids)/49,'Caveat':'Row presence is not verified service/product/financial availability. Category-reference loan rows are not named contracts.'})
 maps=clean('legacy_mapping_proposals');map_by={r['Record ID']:r for r in maps}
 mapping=[]
 for kind,rs,base_n,p8struct,p8support in [('RATE',TABLE['sb_stage_rates'],362,299,295),('FEE',TABLE['sb_stage_fees'],96,77,66)]:
  idfield='rate_id' if kind=='RATE' else 'fee_id'
  legacy=[r for r in rs if str(r['stage_id']) not in OWNED['sb_stage_records']]
  assert len(legacy)==base_n
  actual=sum(bool(r['product_id']) for r in legacy);proposed=sum(bool(map_by[r[idfield]]['Proposed Product ID']) for r in legacy)
  mapping.append({'Cohort':f'Original {kind} records','Fixed Denominator':base_n,'Phase8 Cleaned Structural Links':p8struct,'Phase8 Identity-Supported Links':p8support,
    'Phase9 Live Structural Links':actual,'Phase10 Live Structural Links':actual,'Phase10 Supported Mapping Proposals':proposed,
    'Mapping Rate':proposed/base_n,'Interpretation':'Same record-ID cohort; Phase8 cleaned mappings were proposals not applied to immutable legacy rows in Phase9. Phase10 has not applied links or verified prices.'})
 for kind,rs in [('All Rates',TABLE['sb_stage_rates']),('All Fees',TABLE['sb_stage_fees'])]:
  mapped=sum(bool(r['product_id']) for r in rs);na=sum(r.get('product_mapping_status')=='NOT_APPLICABLE' for r in rs)
  mapping.append({'Cohort':kind,'Fixed Denominator':len(rs),'Phase9 Live Structural Links':mapped,'Phase10 Live Structural Links':mapped,'Mapping Rate':mapped/len(rs),'Not Applicable Bank-Rail Rows':na,
    'Applicable-Or-Unresolved Denominator':len(rs)-na,'Applicable Mapping Rate':mapped/(len(rs)-na),
    'Interpretation':'Bank/rail/client/channel fees can legitimately have NULL product IDs. Applicability is not inferred from classification.'})
 mr=clean('mapping_review')
 mapping.append({'Cohort':'517 publication-version category mappings','Fixed Denominator':517,'Phase9 Live Structural Links':456,'Phase10 Live Structural Links':456,'Phase10 Supported Mapping Proposals':456+sum(bool(r['Proposed Category ID']) for r in mr),'Mapping Rate':(456+sum(bool(r['Proposed Category ID']) for r in mr))/517,'Live Unresolved':61,'Proposal Unresolved':sum(not r['Proposed Category ID'] for r in mr),'Interpretation':'Category proposals are pending approval and are not financial value verification.'})
 source=[
 {'Measure':'Existing evidence rows','Numerator':len(TABLE['sb_source_evidence']),'Denominator':len(TABLE['sb_source_evidence']),'Meaning':'Registry population only'},
 {'Measure':'Operational VERIFIED evidence','Numerator':sum(r['verification_status']=='VERIFIED' for r in TABLE['sb_source_evidence']),'Denominator':1956,'Source Verification Rate':0,'Meaning':'No reviewer/validity metadata invented'},
 {'Measure':'Archive-source file hashes valid','Numerator':sum(r['Source File SHA256 Valid'] for r in clean('source_evidence')),'Denominator':1956,'Meaning':'A valid file hash does not independently verify a financial claim'},
 {'Measure':'Current official URL captures parseable','Numerator':sum(r['Fetch_Result']=='HTTP_200_PARSEABLE' for r in read(OUT/'evidence/SOURCE_FETCH_RESULTS.json')),'Denominator':len(read(OUT/'evidence/SOURCE_FETCH_RESULTS.json')),'Meaning':'Reachability/extraction, not offer/effective-date certification'},
 {'Measure':'Current regulator identity matches','Numerator':sum(r['Current Identity Matched'] for r in clean('bank_identity_review')),'Denominator':49,'Meaning':'Identity/classification list, not current-operation release authority'}]
 financial=[]
 for label,rows in [('Rates',rates),('Fees and Balances',fees)]:
  financial.append({'Dataset':label,'Rows':len(rows),'Stored Effective Dates':sum(bool(r['Stored Effective Date']) for r in rows),
   'Explicit Effective-Date Semantics Supported':sum(r['Effective Date Semantics Verified'] for r in rows),
   'Current Scoped Value Reconfirmed':sum(r['Scoped Current Value Supported'] for r in rows),
   'Fact Packages Ready For Review':sum(r['Phase10 Status']=='Ready for Review' for r in rows),
   'Current Operational Financial Validity Confirmed':0,'Current Financial Validity Rate':0,
   'Operationally Released':0,'Meaning':'Dated/current source-term support remains distinct from human operational review and approved validity.'})
 readiness=[]
 for kind in ['BANK','PROFILE','PRODUCT','SERVICE','RATE','FEE']:
  rows=[r for r in candidates if r['Entity Type']==kind]
  readiness.append({'Entity Type':kind,'Audited Candidate Rows':len(rows),'Fact Packages Ready For Review':sum(r['Candidate Status']=='Ready for Review' for r in rows),
    'Operational Insert Eligible Now':sum(assert_operational_gate(r) for r in rows),'Would Be Eligible After Approval Of Currently Complete Packages':0,
    'Operational Release Readiness':0,'Missing Parent/Approval Caveat':'No complete current-operation bank package or real reviewer/verification/validity approvals; a Ready for Review leaf is not a releasable graph.'})
 status=[]
 for kind in ['BANK','PROFILE','PRODUCT','SERVICE','RATE','FEE']:
  cs=collections.Counter(r['Candidate Status'] for r in candidates if r['Entity Type']==kind)
  for state,n in cs.items():status.append({'Entity Type':kind,'Candidate Status':state,'Rows':n})
 missing=collections.Counter()
 for r in candidates:
  for issue in r['Missing Operational Requirements'].split(' | '):missing[issue]+=1
 gaps=[{'Unresolved Requirement':k,'Affected Candidate Rows':v,'Denominator':len(candidates)} for k,v in missing.most_common()]
 bankgap=[]
 for bid,b in BANKS.items():
  bankgap.append({'Bank ID':bid,'Bank Name':b['official_name'],'Staged Product Rows':sum(r['bank_id']==bid for r in TABLE['sb_stage_products']),
    'Publication Versions':sum(r['bank_id']==bid for r in TABLE['sb_sp_product_versions']),
    'Rate Rows':sum(r['bank_id']==bid for r in TABLE['sb_stage_rates']),'Fee Rows':sum(r['bank_id']==bid for r in TABLE['sb_stage_fees']),
    'Ready Fact Packages':sum(r['Bank ID']==bid and r['Candidate Status']=='Ready for Review' for r in candidates),
    'Operational Eligible':0,'Current Operation Parent Missing':True,'Confirmed Pangasinan Product Availability':False})
 data={'fixed_profiles':frozen,'bank_coverage':banks,'mapping_comparison':mapping,'source_quality':source,'financial_validity':financial,'release_readiness':readiness,'candidate_statuses':status,'missing_requirements':gaps,'bank_gaps':bankgap,
  'audit_coverage':[{'Table':name,'Expected':count,'Audited':len(clean(key)),'Audit Coverage':1.0,'Operational Release Is Not Inferred':True} for name,count,key in [('sb_stage_products',605,'products'),('sb_sp_product_versions',517,'publication_versions'),('sb_stage_rates',455,'interest_rates'),('sb_stage_fees',558,'fees_balances'),('sb_stage_service_evidence',1615,'services'),('sb_stage_bank_evidence',251,'banks'),('sb_source_evidence',1956,'source_evidence')]]}
 for name,rows in data.items():write(OUT/'cleaned'/('metrics_'+name+'.json'),rows);csvwrite(OUT/'cleaned'/('metrics_'+name+'.csv'),rows)
 write(OUT/'cleaned/COMPLETENESS_METRICS.json',data);return data
def build():
 data=metrics();candidates=clean('candidates');mapping=clean('mapping_review');classes=clean('classification_review')
 fetch=read(OUT/'evidence/SOURCE_FETCH_RESULTS.json')
 fetched=[{k:r.get(k) for k in ['Evidence_ID','URL','HTTP_Status','Fetch_Result','Access_UTC','Archive_File','Archive_SHA256','Text_File','Text_SHA256','Current_Offer_Certified']} for r in fetch]
 inventories=[]
 inventories.append(workbook('PRODUCT_CATEGORY_MAPPING_REVIEW.xlsx',[('61 Mapping Decisions',mapping),('Canonical 17 Categories',TABLE['sb_service_categories']),('Bank Identity Reference',clean('bank_identity_review')),('Legacy Product Link Proposals',clean('legacy_mapping_proposals')),('Source Registry',fetched)]))
 inventories.append(workbook('BANK_CLASSIFICATION_CONFLICT_REVIEW.xlsx',[('Four Proposed Corrections',classes),('All 49 Identity Matches',clean('bank_identity_review')),('Source Registry',fetched)]))
 inventories.append(workbook('OPERATIONAL_RELEASE_CANDIDATES.xlsx',[('Release Candidates',candidates),('Readiness Counts',data['release_readiness']),('Candidate Statuses',data['candidate_statuses']),('Missing Requirements',data['missing_requirements']),('605 Product Audit',clean('products')),('517 Publication Versions',clean('publication_versions')),('1615 Service Audit',clean('services')),('251 Bank Evidence',clean('banks')),('1956 Source Evidence',clean('source_evidence')),('Duplicates And Conflicts',clean('duplicate_review'))]))
 inventories.append(workbook('INTEREST_RATE_VERIFICATION_REPORT.xlsx',[('455 Rate Audits',clean('interest_rates')),('Legacy Mapping Review',[r for r in clean('legacy_mapping_proposals') if r['Dataset']=='Interest Rates']),('Source Registry',fetched),('Financial Validity',data['financial_validity'])]))
 inventories.append(workbook('FEE_AND_BALANCE_VERIFICATION_REPORT.xlsx',[('558 Fee Balance Audits',clean('fees_balances')),('Legacy Mapping Review',[r for r in clean('legacy_mapping_proposals') if r['Dataset']=='Fees and Balances']),('Source Registry',fetched),('Financial Validity',data['financial_validity'])]))
 inventories.append(workbook('UPDATED_COMPLETENESS_REPORT.xlsx',[
 ('D012-D018 Fixed Profiles',data['fixed_profiles']),('Live Bank Coverage',data['bank_coverage']),('Mapping Comparisons',data['mapping_comparison']),
 ('Source Verification',data['source_quality']),('Financial Validity',data['financial_validity']),('Release Readiness',data['release_readiness']),
 ('All 49 Bank Gaps',data['bank_gaps']),('Missing Requirements',data['missing_requirements']),('Audit Coverage',data['audit_coverage']),('Candidate Statuses',data['candidate_statuses'])]))
 write(OUT/'validation/WORKBOOK_INVENTORY.json',inventories)
 print(json.dumps({'Workbooks':len(inventories),'Candidates':len(candidates),'Category_Proposals':sum(bool(r['Proposed Category ID']) for r in mapping),'Live_Operational_Eligible':0}))
if __name__=='__main__':build()
