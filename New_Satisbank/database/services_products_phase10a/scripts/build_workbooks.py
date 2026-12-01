"""Phase 10A reviewer workbooks, clean CSVs and explicit-denominator metrics."""
import collections,csv,datetime,json,sys
from pathlib import Path
from openpyxl import Workbook,load_workbook
from openpyxl.styles import PatternFill,Font
from openpyxl.worksheet.datavalidation import DataValidation
from build_dataset import APP,OUT,P10,PRIORITY,read,write,save,old,SOURCES
sys.path.insert(0,str(P10/'scripts'))
from build_workbooks import add_sheet,nice
def clean(n):return read(OUT/'cleaned'/(n+'.json'))
def populated(v):return v is not None and v!='' and v!=[] and v!={}
def metrics():
 products=clean('products');services=clean('services');rates=clean('rates');fees=clean('fees');banks=clean('bank_verification');candidates=clean('candidates')
 prior=read(P10/'cleaned/COMPLETENESS_METRICS.json')
 fixed=[]
 for r in prior['fixed_profiles']:
  fixed.append({'Requirement':r['Requirement'],'Fixed Cells':r['Profile Cell Denominator'],'Populated Cells':r['Populated Profile Cells'],'Phase10 Field Completeness':r['Phase10 Field Completeness'],'Phase10A Field Completeness':r['Phase10 Field Completeness'],'Meaning':'Frozen original overall field profile unchanged; targeted research never overwrites Phase8 workbook/live data.'})
 sets=[
 ('D012',services,['Bank ID','Service ID','Proposed Availability','Evidence Summary','Source Stage ID','Geographic Scope','Official Source URL','Archive SHA256','Source Access UTC']),
 ('D013',[r for r in products if r['Specific Subtype'].startswith('LOAN')],['Bank ID','Product ID','Service Category ID','Product Description','Eligibility Requirements','Application Requirements','Loan Amount Disclosure','Loan Term Disclosure','Official Source URL','Archive SHA256','Source Access UTC']),
 ('D014',products,['Product ID','Bank ID','Official Product Name','Service Category ID','Product Description','Eligibility Requirements','Application Requirements','Product Availability','Geographic Scope','Official Source URL','Archive SHA256','Source Access UTC']),
 ('D015',rates,['Bank ID','Product ID','Value','Currency','Rate Period','Rate Type','Amount Or Balance Tier','Conditions','Supported Effective Date','Official Source URL','Archive SHA256','Source Access UTC']),
 ('D016',fees,['Bank ID','Product ID','Published Terms','Conditions','Currency','Supported Effective Date','Official Source URL','Archive SHA256','Source Access UTC']),
 ('D017',clean('research_log'),['Relevant Bank or Product ID','Supported Claim','Official Source URL','Source Access UTC','Archive File','Archive SHA256']),
 ('D018',candidates,['Candidate ID','Entity Type','Bank ID','Review Status','Missing Requirements','Official Source URL','Archive SHA256','Conditional Operational Eligibility','Actual Operational Eligibility'])]
 field=[];bankcoverage=[]
 for req,rs,keys in sets:
  num=sum(populated(r.get(k)) for r in rs for k in keys);den=len(rs)*len(keys)
  field.append({'Requirement':req,'Phase10A Cohort Rows':len(rs),'Required Field Names':keys,'Substantive Cells':num,'Cell Denominator':den,'Phase10A Field Completeness':num/den if den else 0,'Meaning':'New targeted-cohort field population; different denominator from frozen overall profile. No review/verification approval implied.'})
  bids={r.get('Bank ID') for r in rs if r.get('Bank ID') in old.BANKS}
  if req=='D017':
   # Log contains both product IDs and record IDs; source support is measured per-claim separately.
   bids={r['Bank ID'] for r in banks}
  bankcoverage.append({'Requirement':req,'Banks With Targeted Records':len(bids),'Canonical Bank Denominator':49,'Coverage Percentage':len(bids)/49,'Meaning':'Record/evidence presence only; not verified financial operation or branch availability.'})
 readiness=[]
 p10counts={'BANK':0,'PROFILE':0,'PRODUCT':54,'SERVICE':0,'RATE':5,'FEE':0}
 for kind in ['BANK','PROFILE','PRODUCT','SERVICE','RATE','FEE']:
  rs=[r for r in candidates if r['Entity Type']==kind]
  readiness.append({'Entity Type':kind,'Phase10 Human Review Ready':p10counts[kind],'Phase10 Conditional Complete Graph':0,
   'Phase10A Targeted Candidate Rows':len(rs),'Phase10A Human Review Ready':sum(r['Review Status']=='Ready for Human Review' for r in rs),
   'Phase10A Conditional Dependency Ready':sum(r['Conditional Operational Eligibility'] for r in rs),'Phase10A Actual Operational Eligible':0,
   'Actual Operational Eligibility Percentage':0,'Meaning':'Conditional on every missing genuine source/reviewer/date/category/canonical-status approval; no synthetic VERIFIED promotion or live writer.'})
 mapping=[
 {'Measure':'Publication category links — live','Numerator':456,'Denominator':517,'Percentage':456/517,'Phase10':456/517,'Meaning':'Live unchanged; 61 publication categories remain NULL.'},
 {'Measure':'Publication category links — proposal','Numerator':496,'Denominator':517,'Percentage':496/517,'Phase10':496/517,'Meaning':'40 existing-category proposals pending; no invented increase. 32 High,8 Medium,21 unresolved.'},
 {'Measure':'All live rate product links','Numerator':120,'Denominator':455,'Percentage':120/455,'Phase10':120/455,'Meaning':'No legacy mapping writes.'},
 {'Measure':'All live fee product links','Numerator':385,'Denominator':558,'Percentage':385/558,'Phase10':385/558,'Meaning':'109 bank/rail/channel rows have no applicable product ID; applicable denominator449.'},
 {'Measure':'Targeted product IDs with same-bank native identities','Numerator':len(products),'Denominator':len(products),'Percentage':1,'Phase10':None,'Meaning':'All59 are existing IDs, not invented products.'},
 {'Measure':'Targeted rate product identity links','Numerator':sum(r.get('Product ID') in old.LIVE_PRODUCTS for r in rates),'Denominator':len(rates),'Percentage':sum(r.get('Product ID') in old.LIVE_PRODUCTS for r in rates)/len(rates),'Phase10':None,'Meaning':'Identity linkage does not verify terms/dates.'}]
 source=[
 {'Measure':'Legacy original observations traceable','Phase10 Numerator':0,'Phase10A Numerator':13,'Denominator':13,'Phase10A Percentage':1,'Meaning':'Byte-identical original file recovered; URL/summary/source row matched. No status upgrade.'},
 {'Measure':'All inherited source evidence files locatable by pinned crosswalk','Phase10 Numerator':1943,'Phase10A Numerator':1956,'Denominator':1956,'Phase10A Percentage':1,'Meaning':'Recovery crosswalk resolves relocated file; stored live path not rewritten.'},
 {'Measure':'Source-supported current national operation packages','Phase10 Numerator':0,'Phase10A Numerator':34,'Denominator':49,'Phase10A Percentage':34/49,'Meaning':'Phase9A findings reused/rechecked and connected; not34 newly discovered banks or human approvals.'},
 {'Measure':'Priority operation packages','Phase10 Numerator':0,'Phase10A Numerator':17,'Denominator':18,'Phase10A Percentage':17/18,'Meaning':'GM Bank remains without sufficiently recent dated banking activity.'},
 {'Measure':'Dated PDIC membership-name matches','Phase10 Numerator':None,'Phase10A Numerator':49,'Denominator':49,'Phase10A Percentage':1,'Meaning':'15April2026 listing; not a current solvency/branch-operation guarantee.'},
 {'Measure':'Human VERIFIED native source records','Phase10 Numerator':0,'Phase10A Numerator':0,'Denominator':1956,'Phase10A Percentage':0,'Meaning':'No actual reviewer/source/validity approvals invented.'},
 {'Measure':'Targeted URLs parseable','Phase10 Numerator':None,'Phase10A Numerator':sum(r.get('Fetch_Result')=='HTTP_200_PARSEABLE' for r in SOURCES.values()),'Denominator':len(SOURCES),'Phase10A Percentage':sum(r.get('Fetch_Result')=='HTTP_200_PARSEABLE' for r in SOURCES.values())/len(SOURCES),'Meaning':'Capture/extraction success only, not current financial verification.'}]
 financial=[
 {'Dataset':'Rates','Rows':len(rates),'Review Ready Complete Terms':sum(r['Financial Release Fields Supported'] for r in rates),'Review-Ready Percentage':sum(r['Financial Release Fields Supported'] for r in rates)/len(rates),'Current Human-Approved Financial Validity':0,'Actual Eligibility':0},
 {'Dataset':'Fees and Balances','Rows':len(fees),'Review Ready Complete Terms':sum(r['Financial Release Fields Supported'] for r in fees),'Review-Ready Percentage':0,'Current Human-Approved Financial Validity':0,'Actual Eligibility':0}]
 metrics={'fixed_overall_profiles':fixed,'targeted_field_profiles':field,'bank_coverage':bankcoverage,'mapping':mapping,'source_support':source,'readiness':readiness,'financial':financial}
 write(OUT/'cleaned/COMPLETENESS_METRICS.json',metrics)
 for n,rows in metrics.items():save('metrics_'+n,rows)
 return metrics
READ_ME=[
 {'Topic':'Scope','Guidance':'Phase10A research and minimum viable review package only. No live data, application, taxonomy, thresholds or earlier deliverables changed.'},
 {'Topic':'Ready for Human Review','Guidance':'Source fact package ready for a real decision; not VERIFIED, released or an automatically eligible recommendation input.'},
 {'Topic':'Conditional readiness','Guidance':'Dependency/evidence feasibility after actual record-specific approvals, canonical status/category/date decisions and approved validity; actual eligibility remains zero.'},
 {'Topic':'Review cells','Guidance':'Reviewer approval, identity, actual verification date, proposed/approved validity and remarks are intentionally blank. Do not bulk approve different scopes.'},
 {'Topic':'Dates','Guidance':'Actual capture/publication/as-of/last-update/document-version and financial effective/expiry dates are distinct. Missing dates stay blank.'},
 {'Topic':'Financial units','Guidance':'Rates are percentage points; currencies, annual/monthly/add-on/EIR, tiers, terms, tax and bonus conditions remain separate. Missing is not zero.'},
 {'Topic':'Geography','Guidance':'National/digital activity or a dated branch/address listing never establishes current Pangasinan branch operation or local product availability.'},
 {'Topic':'Human review','Guidance':'Review record-specific evidence and missing requirements. A bank approval does not approve every product, rate, fee or category.'}]
def workbook(name,sheets):
 w=Workbook();w.remove(w.active);add_sheet(w,'Read Me',READ_ME)
 for title,rows in sheets:
  # Avoid Excel coercion of percentages into multiplied values.
  normalized=[]
  for r in rows:
   r=dict(r)
   for k in ['Value','Opening Deposit','Maintaining Balance','Minimum Balance To Earn Interest']:
    if r.get(k) is not None and old.number(r[k]) is not None:r[k]=old.number(r[k])
   normalized.append(r)
  add_sheet(w,title,normalized)
 nice(w)
 for s in w:
  headers={c.value:i for i,c in enumerate(s[1],1)}
  for key,col in headers.items():
   if str(key).endswith(('Percentage','Completeness')) or key=='Percentage':
    for row in range(2,s.max_row+1):
     cell=s.cell(row,col)
     if isinstance(cell.value,(int,float)) and not isinstance(cell.value,bool):cell.number_format='0.00%'
   if key in ['Reviewer Approval','Reviewer Identity','Actual Verification Date','Proposed Valid From','Proposed Valid Until','Proposed Validity Period','Validity Approval','Actual Validity Approval','Reviewer Remarks']:
    for row in range(2,s.max_row+1):s.cell(row,col).fill=PatternFill('solid',fgColor='EAF4FF')
   if key in ['Reviewer Approval','Validity Approval','Actual Validity Approval']:
    dv=DataValidation(type='list',formula1='"Approve,Reject,Requires Evidence"',allow_blank=True);dv.errorTitle='Choose a review decision';dv.error='Only record a genuine human decision.';dv.showErrorMessage=True;s.add_data_validation(dv);dv.add(f'{s.cell(2,col).column_letter}2:{s.cell(s.max_row,col).column_letter}{s.max_row}')
  for key in ['Official Source URL','Operating Source URL','Current BSP Source URL']:
   if key in headers:
    for row in range(2,s.max_row+1):
     c=s.cell(row,headers[key])
     if isinstance(c.value,str) and c.value.startswith(('https://','http://')):c.hyperlink=c.value;c.font=Font(name='Calibri',size=10,color='155E93',underline='single')
 path=OUT/name;w.save(path)
 return {'File':name,'Sheets':{s.title:s.max_row-1 for s in w}}
def main():
 m=metrics();b=clean('bank_verification');p=clean('products');c=clean('candidates');log=clean('research_log')
 definitions=[
 ('PRIORITY_BANK_VERIFICATION.xlsx',[('Priority18',[r for r in b if r['Priority']]),('All49 Banks',b),('Research Log',log)]),
 ('BANK_OPERATING_STATUS_REVIEW.xlsx',[('All49 Operation',b),('Source Support',m['source_support']),('Research Log',log)]),
 ('BANK_CLASSIFICATION_CORRECTIONS.xlsx',[('Four Proposals',clean('classification_corrections')),('Current49 Registry',b)]),
 ('PRODUCT_CATEGORY_MAPPING_REVIEW.xlsx',[('All61 Decisions',clean('mapping_review')),('Canonical17 Categories',list(old.TAX.values())),('Mapping Metrics',m['mapping'])]),
 ('MINIMUM_VIABLE_PRODUCT_DATASET.xlsx',[('Selected59 Products',p),('Service35 Assertions',clean('services')),('Research Log',log)]),
 ('ESSENTIAL_INTEREST_RATES.xlsx',[('Rates31',clean('rates')),('Financial Readiness',m['financial']),('Research Log',log)]),
 ('ESSENTIAL_FEES_AND_BALANCES.xlsx',[('Fees75',clean('fees')),('Financial Readiness',m['financial']),('Research Log',log)]),
 ('OPERATIONAL_BANK_CANDIDATES.xlsx',[('Bank49 Candidates',[r for r in c if r['Entity Type']=='BANK']),('Profile49 Candidates',clean('profiles')),('Legacy13 Recovery',clean('legacy_recovery'))]),
 ('OPERATIONAL_RELEASE_CANDIDATES.xlsx',[('All298 Candidates',c),('Dependency Readiness',m['readiness']),('Service35 Assertions',clean('services')),('Research Log',log)]),
 ('CONSOLIDATED_HUMAN_REVIEW.xlsx',[('Record Specific Review',sorted(c,key=lambda r:(r['Bank ID'],r['Entity Type'],r['Candidate ID']))),('Bank Review Groups',b),('61 Category Decisions',clean('mapping_review')),('4 Class Corrections',clean('classification_corrections')),('Research Log',log)]),
 ('UPDATED_COMPLETENESS_REPORT.xlsx',[('Fixed Overall Profiles',m['fixed_overall_profiles']),('Targeted Field Population',m['targeted_field_profiles']),('Bank Coverage',m['bank_coverage']),('Category Identity Mapping',m['mapping']),('Source Support',m['source_support']),('Human Conditional Readiness',m['readiness']),('Financial Validity',m['financial'])])]
 inventory=[]
 for name,sheets in definitions:
  inventory.append(workbook(name,sheets))
  (OUT/'csv').mkdir(exist_ok=True)
  # Corresponding clean CSV for the principal sheet.
  rows=sheets[0][1];headers=list(dict.fromkeys(k for r in rows for k in r))
  with (OUT/'csv'/name.replace('.xlsx','.csv')).open('w',encoding='utf-8',newline='') as f:
   writer=csv.DictWriter(f,fieldnames=headers,lineterminator='\n');writer.writeheader()
   writer.writerows({k:'' if r.get(k) is None else json.dumps(r[k],ensure_ascii=False,default=str) if isinstance(r[k],(list,dict)) else r[k] for k in headers} for r in rows)
 write(OUT/'validation/WORKBOOK_INVENTORY.json',inventory)
 print(json.dumps({'Workbooks':len(inventory),'CleanCSVs':len(inventory),'Candidates':len(c),'TargetedFields':[(r['Requirement'],round(r['Phase10A Field Completeness']*100,2)) for r in m['targeted_field_profiles']]}))
if __name__=='__main__':main()
