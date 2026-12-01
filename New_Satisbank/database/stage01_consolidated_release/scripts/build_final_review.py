"""Record actual owner decisions while preserving original proposal fields and evidence."""
import collections,csv,datetime,json,shutil
from openpyxl import load_workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.worksheet.table import Table,TableStyleInfo
from final_release import *

def table(w,title,rows):
 if title in w:del w[title]
 s=w.create_sheet(title)
 if not rows:return s
 headers=list(dict.fromkeys(k for row in rows for k in row));s.append(headers)
 for row in rows:
  s.append([json.dumps(row.get(k),ensure_ascii=False,default=str) if isinstance(row.get(k),(dict,list)) else row.get(k) for k in headers])
 s.freeze_panes='A2';s.auto_filter.ref=s.dimensions
 for cell in s[1]:cell.fill=PatternFill('solid',fgColor='173E78');cell.font=Font(color='FFFFFF',bold=True)
 for column in s.columns:
  s.column_dimensions[column[0].column_letter].width=min(80,max(18,max(len(str(c.value or '')) for c in column[:15])+2))
 for row in s.iter_rows(min_row=2):
  for cell in row:cell.alignment=Alignment(vertical='top',wrap_text=True)
 for row in range(2,s.max_row+1):s.row_dimensions[row].height=50
 return s

def main():
 m=validate_manifest();path=OUT/'CONSOLIDATED_APPROVAL_REVIEW.xlsx';snapshot=ROOT/'ORIGINAL_CONSOLIDATED_APPROVAL_REVIEW.xlsx'
 if not snapshot.exists():shutil.copy2(path,snapshot)
 # Always rebuild from the preserved original, so repeated generation cannot multiply sheets/decisions.
 w=load_workbook(snapshot);s=w['Record Decisions'];heads={c.value:c.column for c in s[1]}
 nodes={n['id']:n for n in m['nodes']};held={n['Decision ID']:n for n in m['excluded_supported_records']}
 for row in range(2,s.max_row+1):
  id=s.cell(row,heads['Decision ID']).value
  if id in nodes:
   n=nodes[id];a=n['approval'];values={'Review Decision':'Approve','Reviewer Identity':a['reviewer'],'Actual Verification Date':a['review_date'],'Approved Valid Until':a['valid_until'],'Reviewer Remarks':'Actual conditional group/scope approval supplied by owner. Original proposal fields are retained as history. Only corrected final manifest '+m['manifest_sha256']+' is proposed for deployment; material corrections and deployment await explicit final approval.'}
  elif id in held:
   values={'Review Decision':'Pending','Reviewer Identity':'Priencethom','Actual Verification Date':'2026-11-29','Approved Valid Until':None,'Reviewer Remarks':'HOLD / excluded after applying actual owner conditions: '+held[id]['Reason']}
  else:
   values={'Review Decision':'Pending','Reviewer Identity':None,'Actual Verification Date':None,'Approved Valid Until':None,'Reviewer Remarks':'Original unsupported scope remains pending; no reviewer approval or validity invented.'}
  for key,value in values.items():s.cell(row,heads[key]).value=value
 w['Instructions'].append(['Final owner review date','2026-11-29 supplied by the actual user; reviewer Priencethom'])
 w['Instructions'].append(['Final proposed manifest SHA256',m['manifest_sha256']])
 w['Instructions'].append(['Deployment status','NOT AUTHORIZED. Original proposal columns are historical. Review Final Scope and Material Corrections before final deployment approval.'])
 finalrows=[]
 for n in m['nodes']:
  p=n['payload'];a=n['approval'];finalrows.append({'Decision ID':n['id'],'Type':n['kind'],'Bank ID':p.get('Bank ID'),'Product ID':p.get('Product ID'),'Name':p.get('Official Product Name') or p.get('Canonical Bank Name') or p.get('Product Name') or p.get('Service ID'),'Official Source URL':p.get('Official Source URL') or p.get('BSP Registration Evidence URL'),'Proposed Changes':n['changes'],'Final Payload':p,'Reviewer':a['reviewer'],'Actual Review Date':a['review_date'],'Approved Until':a['valid_until'],'Approval Scope':'Owner conditional scope approval; final material changes/deployment approval pending','Final Node SHA256':n['sha256']})
 table(w,'Final Scope',finalrows);table(w,'Material Corrections',m['material_changes_for_final_approval']);table(w,'New Holds',m['excluded_supported_records']);table(w,'Held Category Proposal',m['held_correction_proposals'])
 table(w,'Release Summary',[{'Item':k,'Value':v} for k,v in {'Original Package SHA256':m['original_reviewed_package_sha256'],'Final Manifest SHA256':m['manifest_sha256'],'Reviewer':'Priencethom','Actual Review Date':'2026-11-29','Final Deployment Approved':False,'Operational Records':153,'Executable Decisions':197,'Original Unsupported Pending':158,'Additional Supported Holds':9,'Expected Counts':EXPECTED,'BDO Classification':m['bdo_network_classification_reconciliation'],'Tonik Source Recheck':m['tonik_recheck']}.items()])
 w.save(path);w.close();shutil.copy2(path,ROOT/'FINAL_CONSOLIDATED_APPROVAL_REVIEW.xlsx')
 checkbook=load_workbook(path,read_only=True,data_only=False)
 try:
  counts=collections.Counter(row[heads['Review Decision']-1] for row in checkbook['Record Decisions'].iter_rows(min_row=2,values_only=True))
  assert counts=={'Approve':197,'Pending':167}
  assert checkbook['Final Scope'].max_row==198 and checkbook['Material Corrections'].max_row==50
 finally:checkbook.close()
 write(VALIDATION/'OWNER_WORKBOOK_VALIDATION.json',{'actual_reviewer':'Priencethom','actual_review_date':'2026-11-29','conditional_scope_approved':197,'held_or_pending':167,'source_snapshot_sha256':sha(snapshot),'updated_workbook_sha256':sha(path),'final_manifest_sha256':m['manifest_sha256'],'material_corrections_requiring_final_approval':49,'workbook_readable':True,'original_proposal_fields_retained':True,'deployment_permission':False})
 print(json.dumps({'Workbook':path.relative_to(APP).as_posix(),'Approved':197,'Pending':167,'MaterialCorrections':49}))
if __name__=='__main__':main()
