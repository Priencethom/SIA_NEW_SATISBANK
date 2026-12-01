"""Read-only grouping of the accepted manifest; no approvals or source values are changed."""
import collections,json,sys
from pathlib import Path
from stage1_common import APP,OUT,read,write,jhash,sha
EXPECTED='1de18b2707ae03fc7217ea6bca2bb3fd70cfa902f6eefaa6a69e6529fa7baf6e'
def clean(s):return str(s or '').replace('|',' / ').replace('\n',' ').replace('\r',' ').strip()
def main():
 manifest=read(OUT/'PROPOSED_RELEASE_MANIFEST.json');given=manifest.pop('package_sha256')
 if given!=EXPECTED or jhash(manifest)!=EXPECTED:raise RuntimeError('Reviewed manifest differs')
 nodes=manifest['nodes'];groups=[
 ('G1','Operating banks',34,lambda n:n['kind']=='BANK'),
 ('G2','Bank profiles',34,lambda n:n['kind']=='PROFILE'),
 ('G3','Banking products',54,lambda n:n['kind']=='PRODUCT'),
 ('G4','Banking services',33,lambda n:n['kind']=='SERVICE'),
 ('G5','Interest rates',6,lambda n:n['kind']=='RATE'),
 ('G6','High-confidence category mappings',32,lambda n:n['kind']=='MAPPING' and n['payload']['Mapping Confidence']=='High'),
 ('G7','Medium-confidence category mappings',8,lambda n:n['kind']=='MAPPING' and n['payload']['Mapping Confidence']=='Medium'),
 ('G8','Bank classification corrections',4,lambda n:n['kind']=='CLASSIFICATION'),
 ('G9','Separate Maya Savings effective-date correction',1,lambda n:n['kind']=='RATE_DATE')]
 limitations={
 'G1':'Current national operating-activity evidence supports human review. It does not certify present-day local branch activity or solvency. Each approval includes the explicit canonical UNKNOWN → CONFIRMED_ACTIVE update.',
 'G2':'Regulator-derived profile facts only; no customer rating, local-operation guarantee or safety score. Each profile also needs its approved operating-bank parent.',
 'G3':'Approval covers the named product, category, eligibility/application scope and sources. It does not approve rates or fees. Seven product dependencies need separate category approvals. No Pangasinan-specific availability is inferred.',
 'G4':'Availability is scoped to the linked named products and approved categories. No new service category is created; unsupported product/category relationships remain held.',
 'G5':'Regular/base terms only; exact currency, annual/monthly basis, tiers, tenors, conditions and effective dates remain distinct. Tonik bonuses are not folded into base rates. Maya also needs the separate G9 decision. Six rows across savings and TD do not establish a comparable cross-bank financial scoring group.',
 'G6':'Existing-category proposals only; product subtypes and raw/historical values are preserved. Category approval does not verify prices.',
 'G7':'These are broader parent-grouping judgments requiring explicit consideration. They may be withheld without blocking unrelated approved records; no forced mapping is applied.',
 'G8':'Current BSP subtype2 supports Universal Bank proposals for the same institution IDs. Previous Commercial Bank values/history are retained in rollback evidence. This does not change bank names or independently approve operation.',
 'G9':'Approve or withhold the proposed operational effective date 2026-05-01 for Maya Savings regular3% annual base. The imported staged2026-04-01 value remains unchanged. This is a separate decision from approval of the rate amount.'}
 lines=['# Grouped Final Human Review — Stage 1','',
 'This guide groups the existing supported proposals only. It records **no human approval** and does not change the accepted manifest or original approval workbook.',
 '',f'**Reviewed manifest package SHA-256:** {EXPECTED}','',
 '| Group | Scope | Decisions |','| --- | --- | ---: |']
 membership=[]
 for gid,title,count,predicate in groups:
  selected=[n for n in nodes if predicate(n)]
  if len(selected)!=count:raise RuntimeError('Group count differs: '+gid)
  membership.append({'group':gid,'title':title,'count':count,'decision_ids':[n['id'] for n in selected]})
  lines.append(f'| {gid} | [{title}](#{gid.lower()}) | {count} |')
 lines+=['','## How to give genuine decisions','',
 'You may approve a named group only after actually reviewing every included record; otherwise identify approved/excluded IDs. Each group decision will be expanded to its exact record IDs, preserving record-specific decisions. State G9 separately; approving G1–G8 alone does not approve Maya’s date correction.',
 '',
 'Supply the actual human reviewer identity and completed review date. For operational records G1–G5, choose approved valid-until dates or explicit validity intervals. Proposed policy for consideration: **30 calendar days after the actual review date for G1–G4; seven calendar days for G5**, capped by any earlier explicitly disclosed expiry. These are engineering recheck proposals, not approvals or bank-certified validity periods. They are not populated in the workbook.',
 '',
 'G6–G9 require a real decision/reviewer/review date; they do not independently create an operational validity horizon. All158 unsupported scopes remain pending and excluded. Actual subset counts are calculated only after your decisions, with dependency holds applied record by record.',
 '',
 'Example reply format (placeholders only):',
 '',
 '- Approved groups or IDs: ...; excluded/held IDs: ...',
 '- Reviewer identity: ...',
 '- Actual completed review date (YYYY-MM-DD): ...',
 '- Approved validity for G1–G4 and G5 (interval or end date): ...',
 '- G9 Maya effective-date correction: Approve / Hold / Reject',
 '',
 'Record-level approval is separate from final authorization to modify the live database. No live release, demo-mode activation or Stage2 work occurs from this guide.']
 for (gid,title,count,predicate),m in zip(groups,membership):
  lines+=['',f'<a id="{gid.lower()}"></a>',f'## {gid} — {title} ({count})','',limitations[gid],'',
   '| Exact decision ID | Bank / product identity | Proposed change | Official source | Important record-specific limits |',
   '| --- | --- | --- | --- | --- |']
  for n in nodes:
   if not predicate(n):continue
   p=n['payload'];kind=n['kind'];identity=' / '.join(str(v) for v in [p.get('Bank ID'),p.get('Product ID'),p.get('Official Product Name') or p.get('Product Name') or p.get('Canonical Bank Name') or p.get('Proposed Profile JSON',{}).get('official_name') or p.get('Record ID')] if v)
   if kind=='BANK':change='Canonical status UNKNOWN → CONFIRMED_ACTIVE; insert operating-bank record. Dated activity: '+str(p.get('Operating Evidence As Of'))
   elif kind=='PROFILE':change=json.dumps(p['Proposed Profile JSON'],ensure_ascii=False)
   elif kind=='PRODUCT':change='Publish '+p['Official Product Name']+' under '+str(p['Service Category ID'])+'; retain product-specific eligibility and application requirements.'
   elif kind=='SERVICE':change='Available: '+p['Service ID']+'; supporting products '+', '.join(p['Supporting Product IDs'])
   elif kind=='RATE':change=f"{p['Record ID']}: {p['Value']} percentage points; {p['Currency']} / {p['Rate Period']}; type {p.get('Rate Type')}; tier/tenor {p.get('Amount Or Balance Tier')}; effective {p.get('Supported Effective Date')}; expiry {p.get('Supported Expiration Date') or 'not explicitly disclosed'}; conditions {p.get('Conditions')}"
   elif kind=='MAPPING':change='Typed category '+str(p['Existing Canonical Product Service ID'])+' and publication '+str(p['Existing Publication Service ID'])+' → '+p['Proposed Category ID']+'; '+p['Reason for Decision']
   elif kind=='CLASSIFICATION':change=p['Existing Classification']+' → '+p['Proposed Classification']+'; BSP institution '+str(p['BSP Institution ID'])
   else:change='Operational effective date2026-05-01; preserve staged2026-04-01; amount approval remains separate.'
   urls=list(dict.fromkeys(u for u in [p.get('Official Source URL'),p.get('Current BSP Source URL'),p.get('BSP Registration Evidence URL'),p.get('Classification Dictionary URL'),p.get('Supporting Bank Source',{}).get('Official Source URL')]+p.get('Additional Evidence URLs',[]) if u))
   sources='; '.join('[official source'+(' '+str(i+1) if len(urls)>1 else '')+']('+u+')' for i,u in enumerate(urls))
   limit=p.get('Missing Requirements') or p.get('Reason for Decision') or p.get('Root Cause Assessment') or ''
   if kind=='PRODUCT':
    limit+=' | Eligibility: '+str(p.get('Eligibility Requirements') or 'not stated')+' | Application: '+str(p.get('Application Requirements') or 'not stated')
   lines.append('| '+clean(n['id'])+' | '+clean(identity)+' | '+clean(change)+' | '+sources+' | '+clean(limit)+' |')
 lines+=['','Full pinned evidence, before/proposed values and immutable record hashes remain in PROPOSED_RELEASE_MANIFEST.json and the existing CONSOLIDATED_APPROVAL_REVIEW.xlsx. This grouping does not silently approve any of them.']
 (OUT/'GROUPED_FINAL_HUMAN_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 write(OUT/'validation/GROUP_APPROVAL_MEMBERSHIP.json',{'manifest_package_sha256':EXPECTED,'groups':membership,'supported_decisions':sum(m['count'] for m in membership),'actual_approvals':0,'suggested_validity_days_only':{'G1':30,'G2':30,'G3':30,'G4':30,'G5':7}})
 print(json.dumps({'Groups':len(groups),'SupportedDecisions':sum(m['count'] for m in membership),'ManifestUnchanged':True,'ApprovalsFilled':False}))
if __name__=='__main__':main()
