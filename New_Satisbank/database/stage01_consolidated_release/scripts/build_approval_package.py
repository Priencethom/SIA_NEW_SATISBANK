"""Immutable Stage1 proposal package and one record-specific decision workbook."""
import collections,csv,json,sys
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from stage1_common import APP,OUT,A,read,write,sha,jhash
def clean(n):return read(A/'cleaned'/(n+'.json'))
def bindings(value):
 result={}
 def walk(v):
  if isinstance(v,dict):
   if v.get('Archive File') and v.get('Archive SHA256'):result[v['Archive File']]=v['Archive SHA256']
   for child in v.values():walk(child)
  elif isinstance(v,list):
   for child in v:walk(child)
 walk(value);return result
def summary(kind,p):
 if kind=='BANK':return {'update':'sb_bank_identities.current_operating_status','before':'UNKNOWN','after':p['Proposed Operating Status'],'insert':'sb_operational_banks','evidence_scope':'CURRENT_BANK_OPERATION'}
 if kind=='PROFILE':return {'insert':'sb_operational_profiles','profile_json':p['Proposed Profile JSON'],'evidence_scope':'PROFILE_INFORMATION'}
 if kind=='PRODUCT':return {'insert':'sb_operational_products','product_id':p['Product ID'],'product_name':p['Official Product Name'],'service_id':p['Service Category ID'],'stage_id':p['Source Stage ID'],'evidence_scope':'PRODUCT_TERMS','financial_values_approved':False,'category_scope_note':'Existing published canonical category can support an operational product while an original legacy stage category remains NULL; no extra legacy overwrite is implied.'}
 if kind=='SERVICE':return {'insert':'sb_operational_services','bank_id':p['Bank ID'],'service_id':p['Service ID'],'availability':'Available','stage_id':p['Source Stage ID'],'evidence_scope':'SERVICE_AVAILABILITY'}
 if kind=='RATE':return {'insert':'sb_operational_rates','rate_id':p['Record ID'],'annual_rate':p['Value'],'currency':p['Currency'],'period':p['Rate Period'],'tier':p['Amount Or Balance Tier'],'conditions':p['Conditions'],'effective_date':p['Supported Effective Date'],'expiration_date':p.get('Supported Expiration Date'),'retained_staged_effective_date':p.get('Stored Effective Date'),'source_stage_id':p['Source Stage ID'],'evidence_scope':'RATE_TERMS','date_reconciliation':p.get('Effective Date Reconciliation')}
 if kind=='FEE':return {'decision':'HOLD: no operational insert supported','fee_or_balance_disclosure':p.get('Published Terms'),'value':p.get('Value'),'currency':p.get('Currency'),'missing':p.get('Missing Requirements')}
 if kind=='RATE_DATE':return {'approval_only':True,'bank_id':'SB-045','product_id':'PRD-0032','retained_staged_effective_date':p['Stored Effective Date'],'proposed_operational_effective_date':p['Supported Effective Date'],'scope':'Maya Savings regular base rate only; separate explicit date-correction decision, not a staged-row overwrite'}
 if kind=='MAPPING':return {'updates':['sb_stage_products.service_id','sb_sp_product_versions.service_id'],'product_id':p['Product ID'],'before_canonical':p['Existing Canonical Product Service ID'],'before_publication':p['Existing Publication Service ID'],'proposed':p['Proposed Category ID'],'raw_payload_or_history_overwritten':False,'financial_values_approved':False}
 if kind=='CLASSIFICATION':return {'update':'sb_bank_identities.bank_classification','bank_id':p['Bank ID'],'before':p['Existing Classification'],'after':p['Proposed Classification'],'legal_name_or_identity_changed':False}
 raise ValueError(kind)
def row(node):
 p=node['payload'];kind=node['kind']
 return {'Decision ID':node['id'],'Entity Type':kind,'Bank ID':p.get('Bank ID'),'Product ID':p.get('Product ID'),
 'Mapping Confidence':p.get('Mapping Confidence'),'Review Status':p.get('Review Status'),
 'Record Name':('Maya Savings: separate operational effective-date correction' if kind=='RATE_DATE' else p.get('Official Product Name') or p.get('Product Name') or p.get('Canonical Bank Name') or p.get('Bank Name') or p.get('Proposed Profile JSON',{}).get('official_name') or p.get('Record ID')),
 'Supported Release Scope':node['eligible'],'Proposed Database Changes':json.dumps(node['changes'],ensure_ascii=False,sort_keys=True,default=str),
 'Source URL':p.get('Official Source URL') or p.get('Current BSP Source URL'),
 'Evidence Summary':p.get('Operating Evidence Summary') or p.get('Product Description') or p.get('Evidence Summary') or p.get('Published Terms') or p.get('Supporting Evidence') or p.get('Root Cause Assessment') or json.dumps(p.get('Proposed Profile JSON'),ensure_ascii=False),
 'Evidence Archive Checksums':json.dumps(node['sources'],sort_keys=True),
 'Missing Requirements':p.get('Missing Requirements') or p.get('Reason for Decision') or p.get('Root Cause Assessment'),
 'Validity Decision Required':kind in {'BANK','PROFILE','PRODUCT','SERVICE','RATE'},'Proposal SHA256':node['sha256'],
 'Review Decision':None,'Reviewer Identity':None,'Actual Verification Date':None,'Approved Valid Until':None,'Reviewer Remarks':None}
def main():
 sources={r['URL']:r for r in read(A/'evidence/SOURCE_RESULTS.json')}
 nodes=[]
 for p in clean('candidates'):
  kind=p['Entity Type'];nodes.append({'id':p['Candidate ID'],'kind':kind,'eligible':p['Conditional Operational Eligibility'],'payload':p})
 maya=next(p for p in clean('candidates') if p['Entity Type']=='RATE' and p.get('Record ID')=='REC6-7A16C98A3AEA7FB7')
 nodes.append({'id':'S1-DATE-MAYA-SAVINGS','kind':'RATE_DATE','eligible':True,'payload':maya})
 for p in clean('mapping_review'):nodes.append({'id':'S1-MAPPING-'+p['Product ID'],'kind':'MAPPING','eligible':bool(p['Proposed Category ID']),'payload':p})
 for p in clean('classification_corrections'):nodes.append({'id':'S1-CLASS-'+p['Bank ID'],'kind':'CLASSIFICATION','eligible':True,'payload':p})
 for n in nodes:
  n['changes']=summary(n['kind'],n['payload']);b=bindings(n['payload'])
  p=n['payload']
  urls=[p.get('BSP Registration Evidence URL'),p.get('Current BSP Source URL'),p.get('Classification Dictionary URL')]
  for url in urls:
   if url in sources:
    h=sources[url]
    if h.get('Archive_File'):b[h['Archive_File']]=h['Archive_SHA256']
  n['sources']=b;n['sha256']=jhash({k:v for k,v in n.items() if k!='sha256'})
  if n['eligible'] and not b:raise RuntimeError('Supported record lacks source pins: '+n['id'])
  for f,h in b.items():
   if sha(APP/f)!=h:raise RuntimeError('Source checksum mismatch')
 inputs={str(p.relative_to(APP)).replace('\\','/'):sha(p) for p in [A/'ARTIFACT_CHECKSUMS.json',A/'cleaned/candidates.json',A/'cleaned/mapping_review.json',A/'cleaned/classification_corrections.json',A/'evidence/SOURCE_RESULTS.json']}
 write(OUT/'validation/REVIEW_RECORDS.json',nodes)
 package={'stage':1,'live_writes_authorized':False,'schema_changes':False,'source_inputs':inputs,'nodes':[n for n in nodes if n['eligible']],
  'review_records_file':'validation/REVIEW_RECORDS.json','review_records_sha256':sha(OUT/'validation/REVIEW_RECORDS.json'),'held_record_count':sum(not n['eligible'] for n in nodes)}
 package['maximum_operational_rows']={'sb_operational_banks':34,'sb_operational_profiles':34,'sb_operational_products':54,'sb_operational_services':33,'sb_operational_rates':6,'sb_operational_fees':0}
 package['additional_required_decisions']={'category_mapping_proposals':40,'bank_classification_corrections':4,'separate_maya_date_correction':1}
 package['permanent_changes_require']='Genuine record-specific human review and subsequent explicit owner approval of this exact manifest; neither is prefilled.'
 package['package_sha256']=jhash(package)
 write(OUT/'PROPOSED_RELEASE_MANIFEST.json',package)
 rows=[row(n) for n in nodes]
 w=Workbook();s=w.active;s.title='Instructions'
 for r in [['Topic','Instruction'],['Package SHA256',package['package_sha256']],['Scope','364 decisions: 206 supported scopes,158 held; 161 potential operational records plus40 mappings and4 classifications. The additional supported scope is a separate Maya rate-date decision. No actual approvals are prefilled.'],['Genuine review','Read proposed values, sources and missing requirements. Fill only Review Decision, Reviewer Identity, Actual Verification Date, Approved Valid Until and Reviewer Remarks.'],['Approval semantics','Approve applies to this record and its displayed changes only. Product approval does not approve prices. Bank approval includes the canonical status update required by its FK.'],['Dates','Use actual completed review date. Choose and approve validity until for each operational record. Dates are never supplied from a source access timestamp.'],['Pending scopes','Unresolved categories and unsupported fees cannot be promoted with this unchanged package. They remain documented; do not block unrelated approved graphs.'],['Dependencies','A product needs an approved bank;7 selected products need their mapping. A service needs its bank and at least one supported approved product. Rates need bank/product/date approval.'],['Deployment','Record decisions are separate from final permission to write the live database. This package has no live execution enabled.'],['Existing histories','Category updates affect Phase9-owned rows; a later Phase9 staging rollback must refuse those changes/dependencies. Stage1 rollback uses protected before-images.'],['Security','Do not edit identity, source, proposed-change or checksum cells. No formulas/macros. Keep unsupported scopes Pending or Reject.']]:s.append(r)
 s=w.create_sheet('Record Decisions');headers=list(rows[0]);s.append(headers)
 for r in rows:s.append([r[k] for k in headers])
 for sheet in w:
  sheet.freeze_panes='A2';sheet.auto_filter.ref=sheet.dimensions;sheet.sheet_view.showGridLines=False
  for c in sheet[1]:c.fill=PatternFill('solid',fgColor='174A7E');c.font=Font(bold=True,color='FFFFFF');c.alignment=Alignment(wrap_text=True)
  for col in sheet.columns:
   letter=col[0].column_letter;sheet.column_dimensions[letter].width=56 if str(col[0].value) in {'Instruction','Proposed Database Changes','Evidence Summary','Missing Requirements','Evidence Archive Checksums'} else 26
   for c in col[1:]:
    c.alignment=Alignment(wrap_text=True,vertical='top')
    if c.data_type=='f':c.data_type='s'
  for i in range(2,sheet.max_row+1):sheet.row_dimensions[i].height=70
 editable=['Review Decision','Reviewer Identity','Actual Verification Date','Approved Valid Until','Reviewer Remarks']
 for key in editable:
  col=headers.index(key)+1
  for rownum in range(2,s.max_row+1):s.cell(rownum,col).fill=PatternFill('solid',fgColor='EAF4FF')
 col=headers.index('Review Decision')+1;letter=s.cell(1,col).column_letter
 dv=DataValidation(type='list',formula1='"Approve,Reject,Pending"',allow_blank=True);dv.showErrorMessage=True;s.add_data_validation(dv);dv.add(f'{letter}2:{letter}{s.max_row}')
 w.save(OUT/'CONSOLIDATED_APPROVAL_REVIEW.xlsx')
 counts=dict(collections.Counter(n['kind'] for n in nodes if n['eligible']))
 write(OUT/'validation/PACKAGE_SUMMARY.json',{'decisions':len(nodes),'supported_decisions':sum(n['eligible'] for n in nodes),'supported_by_type':counts,'pending':sum(not n['eligible'] for n in nodes),'genuine_approvals':0,'package_sha256':package['package_sha256']})
 print(json.dumps({'decisions':len(nodes),'supported':counts,'package_sha256':package['package_sha256'],'actualApprovals':0}))
if __name__=='__main__':main()
