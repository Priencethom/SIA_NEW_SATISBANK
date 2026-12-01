"""Analyst category proposals. These are never applied to live taxonomy or product rows."""
from pathlib import Path
import json
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/services_products_phase10'
# Canonical category IDs are unchanged. Broader consumer/business groupings remain proposals.
PERSONAL={
'PRD-0037':('Medium','In-store financing for individual purchases of household goods; propose the broader personal-loan category while retaining the installment subtype.'),
'PRD-0038':('Medium','Consumer cash-credit/credit-building product for individual borrowers; broader personal-loan grouping proposed, not a credit-card mapping.'),
'PRD-0211':('High','The named teachers program funds educational, medical, housing, travel and emergency expenses of individual borrowers.'),
'PRD-0248':('High','The bank places this teachers salary product under its consumer-loan section for individuals.'),
'PRD-0249':('High','The bank lists this teachers bonus product under consumer loans for individuals; bonus tenor remains a distinct subtype.'),
'PRD-0252':('High','The named LGU salary facility is in the consumer section and is restricted to employees of selected LGUs.'),
'PRD-0253':('High','The cash-secured facility appears in the bank consumer-loan section; deposit collateral is retained and does not make it a savings product.'),
'PRD-0377':('Medium','An individual DepEd employee payroll-deduction lending program supports a broader personal-loan grouping.'),
'PRD-0378':('High','The pensioner facility lends to individual GSIS/SSS pension recipients, with separate GSIS/SSS terms retained.'),
'PRD-0391':('Medium','The salary facility uses individual gross monthly salary and salary deductions; company payroll accreditation is an employer condition.'),
'PRD-0412':('High','The named program has an employee-borrower application and individual employment eligibility; employer accreditation is separate.'),
'PRD-0419':('Medium','The named salary product provides cash repaid through employee salary deductions; broader personal-loan grouping proposed.'),
'PRD-0421':('Medium','The named teacher lending program targets individual educators; preserve the teacher-specific subtype and seek final grouping approval.'),
'PRD-0481':('High','The subsidiary bank describes its salary loan as additional family funds, distinct from its separately named business-loan product.'),
'PRD-0483':('High','The subsidiary-specific Kabayan page describes unsecured credit for individual OFW borrowers; do not copy parent-bank terms.'),
'PRD-0512':('High','Employee borrowing through accredited employers is described on the specific salary-loan page; corporate accreditation documents are not employee documents.'),
'PRD-0513':('High','The specific APDS page identifies a multipurpose, non-collateral employee salary-deduction facility and its borrower requirements.'),
'PRD-0649':('High','The bank navigation and named program place salary loans in its personal-loan family; retain payroll-specific conditions.'),
'PRD-0694':('Medium','MoreTyme is individual purchase/cash installment credit, not a card; a broad personal-loan grouping needs explicit taxonomy approval.'),
'PRD-0696':('Medium','The Maya Bank agreement defines individual revolving credit; the proposed broad personal-credit grouping does not reclassify an e-wallet as a bank.'),
'PRD-0710':('High','The parent bank annual disclosure explicitly describes the subsidiary UD Loans product as personal loans for invited salaried customers; current subsidiary fees page confirms the product name.'),
'PRD-0711':('High','The official UNO page explicitly calls the named UNOnow product a personal loan.')
}
BUSINESS={
'PRD-0179':'The product description explicitly targets agribusiness production; propose a broad business-loan category, retaining the agricultural subtype.',
'PRD-0181':'The named facility bridges working capital tied to receivables of seed-growing agribusinesses.',
'PRD-0186':'The named machinery facility explicitly finances development of a farm business and its equipment.',
'PRD-0190':'The named truck facility explicitly finances acquisition to start or expand a trucking business; do not relabel it a retail auto loan.',
'PRD-0427':'The named agri facility expressly finances working capital/equipment of agri-based businesses; retain agricultural eligibility restrictions.'
}
SAVINGS={
'PRD-0203':'The product-specific section explicitly identifies an interest-bearing savings account.',
'PRD-0236':'The named basic deposit is listed in the official savings-deposit product table; its terms remain separate from regular savings.',
'PRD-0502':'The current specific product URL is under the bank savings-account hierarchy and describes an individual basic deposit account.',
'PRD-0543':'The named PISO product appears in the official deposit information document savings section, not the checking section.'
}
OTHER={
'PRD-0192':'The bank identifies an inter-branch cash-deposit service; use the existing Other Banking Services umbrella without inferring digital delivery.',
'PRD-0193':'The bank identifies inter-branch cash withdrawal; retain the service subtype under Other Banking Services.',
'PRD-0194':'The named inter-branch loan-payment service is a payment channel, not a newly offered loan product.',
'PRD-0195':'The named inter-branch funds-transfer service remains Other Banking Services; no digital-only availability is inferred.',
'PRD-0196':'The named ECPay service is bills/loan payment, not a financial fee amount or a distinct deposit account.',
'PRD-0256':'The official page describes ECPay bill payment through bank branches; use Other Banking Services.',
'PRD-0258':'The bank describes employer payroll-crediting services, not a salary-loan product; use Other Banking Services.',
'PRD-0516':'A standby letter of credit is a contingent bank undertaking, not an ordinary funded business loan; use Other Banking Services.'
}
SPECIAL={
'PRD-0197':('SVC_REMITTANCE','High','The official product description identifies domestic money transfer to recipient commercial banks, supporting the remittance-services umbrella.')
}
UNRESOLVED_REASONS={
'PRD-0026':'Current evidence lists a salary-loan contact but does not establish a substantive current product description or borrower scope.',
'PRD-0165':'The family covers cars, trucks and assembled vehicles for personal/business use; a single Auto Loans mapping would hide product scope. Bank-confirmed variant grouping is required.',
'PRD-0169':'The description supports liquid interest-bearing deposits but does not explicitly classify the product as savings; do not infer a subtype solely from a BDA name.',
'PRD-0182':'The jewelry facility supports productive and providential purposes; source does not establish one personal/business parent category.',
'PRD-0183':'The multipurpose facility expressly mixes business, housing and personal consumption purposes; a single specific parent would be misleading.',
'PRD-0266':'A homepage/menu mention confirms the name but not sufficient product-specific category evidence.',
'PRD-0379':'Motorcycle finance must not be silently mapped to a car/auto category; both household and business borrowers are mentioned.',
'PRD-0390':'Jewelry collateral and cash access do not by themselves determine personal versus business purpose.',
'PRD-0392':'Deposit-backed multipurpose borrowing can serve different borrower/purpose groups; the official definition does not establish one parent.',
'PRD-0406':'Motorcycle borrowing serves individuals and business customers; the existing taxonomy has no explicit motorcycle category.',
'PRD-0408':'Individual borrower documentation alone does not establish the intended loan-purpose parent for this jewelry facility.',
'PRD-0709':'A digital cash-loan name and app-channel availability are insufficient to assign a specific personal/business category without clearer scoped product-purpose evidence.'
}
def build():
 evidence=json.loads((OUT/'cleaned/mapping_evidence61.json').read_text(encoding='utf-8'))
 fetches={r['URL']:r for r in json.loads((OUT/'evidence/SOURCE_FETCH_RESULTS.json').read_text(encoding='utf-8'))}
 tax={r['service_id']:r['service_name'] for r in json.loads((OUT/'raw/sb_service_categories.json').read_text(encoding='utf-8'))}
 banks={r['bank_id']:r['official_name'] for r in json.loads((OUT/'raw/sb_bank_identities.json').read_text(encoding='utf-8'))}
 live={r['product_id']:r for r in json.loads((OUT/'raw/sb_stage_products.json').read_text(encoding='utf-8')) if r['product_id']}
 overrides={
 'PRD-0483':'https://www.bdo.com.ph/bdonetworkbank/loans/kabayan',
 'PRD-0710':'https://www.unionbankph.com/sites/default/files/2025-04/UB-2024-AR-04-24-2025.pdf'}
 result=[]
 for r in evidence:
  pid=r['Product_ID'];proposed=None;confidence='Insufficient';reason=UNRESOLVED_REASONS.get(pid)
  if pid in PERSONAL:proposed='SVC_PERSONAL_LOAN';confidence,reason=PERSONAL[pid]
  elif pid in BUSINESS:proposed='SVC_BUSINESS_LOAN';confidence='High';reason=BUSINESS[pid]
  elif pid in SAVINGS:proposed='SVC_SAVINGS';confidence='High';reason=SAVINGS[pid]
  elif pid in OTHER:proposed='SVC_OTHER';confidence='High';reason=OTHER[pid]
  elif pid in SPECIAL:proposed,confidence,reason=SPECIAL[pid]
  if not reason:reason='The source identifies a distinct agricultural product; the existing taxonomy lacks Agriculture. Do not force it into an unrelated category without an approved broader grouping.'
  url=overrides.get(pid,r['URL']);source=fetches.get(url,{})
  if proposed and source.get('Fetch_Result')!='HTTP_200_PARSEABLE':
   reason+=' Current supporting source is unavailable; proposal withheld.';proposed=None;confidence='Insufficient'
  if proposed not in tax and proposed is not None:raise RuntimeError('Unapproved canonical service ID')
  result.append({'Bank ID':r['Bank_ID'],'Bank Name':banks[r['Bank_ID']],'Product ID':pid,'Product Name':r['Product_Name'],
    'Existing Category':r['Existing_Category'],'Existing Publication Service ID':None,'Existing Canonical Product Service ID':live[pid]['service_id'],
    'Proposed Category ID':proposed,'Proposed Category':tax.get(proposed),
    'Supporting Evidence':reason,'Official Source URL':url,'Evidence ID':source.get('Evidence_ID'),
    'Archive File':source.get('Archive_File'),'Archive SHA256':source.get('Archive_SHA256'),
    'Evidence Locator':'UD Loans / UnionDigital product discussion in the 2024 annual disclosure; category evidence only, not current financial terms' if pid=='PRD-0710' else 'Named product section / official product hierarchy',
    'Mapping Confidence':confidence,'Review Status':'Proposed — Pending Explicit Approval' if proposed else 'Requires Additional Evidence',
    'Reason for Decision':reason,'Current Fetch Result':source.get('Fetch_Result'),
    'Live Mapping Changed':False,'Mapping Is Financial Verification':False,
    'Scope Caveat':'Broader category proposal only; retain original product/subtype and eligibility. No recommendation eligibility inferred.'})
 if len(result)!=61 or len({r['Product ID'] for r in result})!=61:raise RuntimeError('Unresolved cohort mismatch')
 return result
if __name__=='__main__':
 result=build();(OUT/'cleaned/category_mapping_review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'reviewed':len(result),'proposed':sum(bool(r['Proposed Category ID']) for r in result),'unresolved':sum(not r['Proposed Category ID'] for r in result)}))
