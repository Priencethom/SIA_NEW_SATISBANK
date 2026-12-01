"""Write the requested audit workbook/report without saving any source workbook."""
import collections,datetime,hashlib,json,re,zipfile,ast
from pathlib import Path
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.worksheet.table import Table,TableStyleInfo
from openpyxl.formatting.rule import DataBarRule
from openpyxl.utils import get_column_letter
def render(root,out,backup,r):
 def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
 def scalar(v):
  if isinstance(v,(dict,list,tuple)):return json.dumps(v,ensure_ascii=False,default=str)
  return v
 book=Workbook();book.remove(book.active)
 datasets=[]
 def sheet(name,rows,headers=None):
  ws=book.create_sheet(name)
  keys=headers or list(rows[0]) if rows else headers or ["Result"]
  ws.append(keys)
  for row in rows:
   ws.append([scalar(row.get(k)) for k in keys])
  for row in ws:
   for c in row:
    if isinstance(c.value,str):
     assert len(c.value)<=32767,(name,c.coordinate,"Excel text limit")
     c.data_type="s" # Source text/formula strings remain literal; no executable formulas.
    c.alignment=Alignment(vertical="top",wrap_text=True)
  for cell in ws[1]:
   cell.font=Font(name="Calibri",size=11,bold=True,color="FFFFFF")
   cell.fill=PatternFill("solid",fgColor="123B72")
   cell.alignment=Alignment(vertical="center",wrap_text=True)
  ws.row_dimensions[1].height=42
  ws.freeze_panes="C2" if len(keys)>6 else "A2"
  ws.auto_filter.ref=ws.dimensions
  for i,key in enumerate(keys,1):
   label=key.casefold()
   width=16 if any(x in label for x in ["denominator","records","count","excel_row","numerator","cells"]) else 22
   if any(x in label for x in ["existing_value","required_value","instruction","missing_or","description","references","json","interpretation","conclusion","profile_definition","scope"]):width=65
   if any(x in label for x in ["url","source_path","website"]):width=48
   if label in ("worksheet","dataset","bank_name","canonical_bank_name","field","issue","collection_target"):width=32
   ws.column_dimensions[get_column_letter(i)].width=width
   if label in ("completeness","bank_coverage","field_completeness","mapping_rate","verified_label_rate","nonblank_rate","percentage","named_bank_coverage"):
    for rownum in range(2,ws.max_row+1):ws.cell(rownum,i).number_format="0.00%"
    if ws.max_row>1:ws.conditional_formatting.add(get_column_letter(i)+"2:"+get_column_letter(i)+str(ws.max_row),DataBarRule(start_type="num",start_value=0,end_type="num",end_value=1,color="4A88D2"))
  if rows:
   t=Table(displayName="AuditTable"+str(len(book.worksheets)),ref=ws.dimensions)
   t.tableStyleInfo=TableStyleInfo(name="TableStyleMedium2",showRowStripes=True)
   ws.add_table(t)
  ws.sheet_view.zoomScale=85
  ws.print_options.horizontalCentered=True
  ws.sheet_properties.pageSetUpPr.fitToPage=True
  ws.page_setup.orientation="landscape";ws.page_setup.paperSize=ws.PAPERSIZE_A3
  ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0
  ws.print_title_rows="1:1"
  for rownum in range(2,ws.max_row+1):
   ws.row_dimensions[rownum].height=40 if name not in ("Read_Me","Bank_Requirements_343","Missing_Field_Register") else 68
  for row in ws.iter_rows(min_row=2):
   for c in row:
    if isinstance(c.value,str) and re.fullmatch(r"https?://[^\s;]+",c.value) and len(c.value)<2048:
     c.hyperlink=c.value;c.font=Font(name="Calibri",size=11,color="0052CC",underline="single")
    elif c.value in ("P0","P1","FAIL","Not mapped","Cross-bank ID mismatch"):
     c.fill=PatternFill("solid",fgColor="FCE4D6")
  return ws
 methods=[
 ("Scope","D012-D018; all 21 worksheets and every nonempty data row of the primary E workbook; 49 canonical banks from Bank Master. No database access or application initialization."),
 ("Primary source","datasets/E_Services & products.xlsx. Analysis uses its byte-identical backup snapshot; all other available E copies and Bank Master copies are compared."),
 ("Audit date","2026-11-28, Asia/Taipei."),
 ("Bank coverage","Distinct canonical Bank IDs with at least one row / 49. This is inventory presence, not proof of current operation, service offering or complete product coverage."),
 ("Field completeness","Known substantive cells in explicitly listed primary profiles / (records x profile field count). Blank, unknown, undisclosed, unmapped, unsupported N/A and category-disclosure placeholder product names are not complete. A value is not thereby verified or current. Absent schema concepts are listed separately and do not enlarge the existing-column profile denominator."),
 ("Nonblank coverage","Nonempty cells / same profile denominator. Kept separately to show the misleading effect of filled placeholder strings."),
 ("Product mapping","Product ID exists in Product Catalog and belongs to the same canonical bank / records in the mapped dataset. Name/variant compatibility and official verification remain separate."),
 ("Verification labels","Rows whose detailed Verification Status/Product Status equals Verified / dataset rows. For D018 this is validation-log closure labels, not verified bank facts. Partially Verified never means fully verified."),
 ("Fresh verification","No bank/product/rate claim was independently reverified. Zero independently verified financial records by this audit is not a claim that all source facts are false. Only regulator reference portals were checked online."),
 ("Provenance","Explicit Related Record ID references must resolve to existing LN/PRD/RT/FEE IDs for the same bank. REC placeholders are not silently renamed. URL/domain/same-bank matches alone are not a verified link."),
 ("Catalog completeness","Total products/rate tiers/fees offered by each bank remains unknown until an official scoped catalog is enumerated. No fabricated exhaustive-catalog completion percentage."),
 ("Zero and applicability","Numeric zero and explicit negative claims are preserved. Unknown/Not Publicly Disclosed/None reported/N.A. do not establish zero or non-offer. No applicability exclusions were assumed without evidence."),
 ("Date/currentness","Explicit expired dates, ended dated quotation windows, and old contexts are separate. Effective dates older than 365 days trigger review only, not assumed expiry. Historical/raw sheets are not summed into current completeness."),
 ("Duplicates and conflicts","Exact rows, identical payloads without generated IDs, reused sources and potential rate-key conflicts have different meanings. Different source/effective dates may explain rate changes. No deduplication or correction was applied."),
 ("Required values","Collection targets describe the evidence/value needed, not invented banking terms. Website candidates copied from master are unverified; regulator pages are identity entry points, not product proof."),
 ("Priorities","P0 canonical/ownership contradictions or identity blockers; P1 missing current disclosures, mapping/provenance and unverified focus data; P2 reconciliation/freshness review; P3 historical/supporting context. Audit priorities do not change the recommendation algorithm."),
 ("Finding totals","Multiple issue types can concern the same cell/record. Finding counts are not missing-cell denominators."),
 ("Formulas/data safety","Calculated metrics are written as numeric audit results with definitions; source formula-like strings are literal text. No source sheet is re-saved, no macros/SQL/import scripts are run."),
 ("Evidence navigation","Use Worksheet + Excel_Row + Record_ID to open the original backup. All_Record_Audit preserves all original row values in JSON. Missing bank-level records use Excel_Row=0, never a fabricated original row."),
 ("Backup","datasets/06_Backup/Phase_01_Audit/E_Services & products_ORIGINAL_BACKUP.xlsx (exact copied bytes); canonical-master reference backup also preserved."),
 ("Primary profiles",r["profiles"])]
 sheet("Read_Me",[{"Topic":k,"Definition":v} for k,v in methods])
 sheet("Completion_Summary",r["metrics"])
 sheet("Bank_Gaps_49",r["bank_coverage"])
 sheet("Bank_Requirements_343",r["bank_requirements"])
 sheet("Missing_Field_Register",r["findings"])
 sheet("Unverified_Records",[x for x in r["source_checks"] if str(x["Recorded_Verification_Label"]).casefold()!="verified"])
 sheet("Product_Mapping",r["mappings"])
 sheet("Loan_Category_Coverage",r["loan_coverage"])
 sheet("Existing_Validation_Log",r["original_validation"])
 sheet("Provenance_Links",r["links"])
 sheet("Source_Verification",r["source_checks"])
 sheet("Duplicates",r["duplicates"],["Worksheet","Type","Rows","Record_IDs","Count","Excess","Bank_IDs","Action"])
 sheet("Rate_Conflicts",r["conflicts"],["Bank_ID","Product","Rows","Record_IDs","Values","Conclusion"])
 sheet("Numeric_Checks",r["numeric"])
 dateissues=[x for x in r["findings"] if any(t in x["Issue"] for t in ["date","window","promotional","calendar"])]
 sheet("Date_Review",dateissues,list(r["findings"][0]))
 sheet("Field_Completeness",r["field_metrics"])
 inventory=[]
 for sh,n in r["sheets"].items():
  subset=[x for x in r["records"] if x["Worksheet"]==sh]
  inventory.append(dict(Worksheet=sh,Nonempty_Data_Rows=n,Rows_Examined=len(subset),Fields_Examined=sum(1 for x in r["field_metrics"] if x["Worksheet"]==sh),Role="Current focus" if sh in r["profiles"] else "Historical/raw" if sh.startswith("Raw ") or sh=="Historical Offers" else "Supporting/control",Finding_Rows=sum(x["Worksheet"]==sh for x in r["findings"])))
 sheet("Worksheet_Inventory",inventory)
 sheet("Completion_Reconciliation",r["claims"])
 sheet("Source_Candidates",r["sources"])
 sheet("All_Record_Audit",r["records"])
 sheet("Canonical_Bank_Master",[{"Canonical_ID":bid,**bank} for bid,bank in r["banks"].items()])
 sheet("Source_Versions",r["variants"],["Source_Path","Bytes","SHA256","Role","Different_Data_Rows","Worksheet_Count","Canonical_Master_Differences"])
 sheet("Rate_Raw_Lineage",r["lineage"])
 sheet("Service_Claim_Changes",r["service_changes"],["Bank_ID","Service","Raw_Sheet","Raw_Row","Raw_Value","Current_Row","Current_Value","Transition","Interpretation"])
 # Additional matrix measures distinguish knowing a decision from merely having a bank row.
 decisions=[]
 for sh,exclude in [("Service Availability",{"Pangasinan Availability","Other Banking Services","Official Service Source URL","Last Verification Date"}),("Loan Types",{"Official Source URL","Last Verification Date"})]:
  fields=[f for f in r["profiles"][sh] if f not in exclude]
  data=[json.loads(x["Existing_Values_JSON"]) for x in r["records"] if x["Worksheet"]==sh]
  def decision(v):
   s=str(v or "").strip().casefold()
   return s in ("true","false","yes","no","0","1") or s.startswith("yes ") or s.startswith("no ")
  n=sum(decision(row.get(f)) for row in data for f in fields)
  decisions.append(dict(Dataset=sh,Banks=len(data),Decision_Fields=len(fields),Known_Decision_Claims=n,Denominator=len(data)*len(fields),Percentage=n/(len(data)*len(fields)),Verified_By_This_Audit=False))
 sheet("Decision_Completeness",decisions)
 baseline=json.loads((out/"SOURCE_INTEGRITY_BASELINE.json").read_text())
 integrity=[]
 for name,meta in baseline.items():
  if name=="audit_context":continue
  now=digest(root/name)
  integrity.append(dict(Source=name,Before_SHA256=meta["sha256"],After_SHA256=now,Unchanged=now==meta["sha256"]))
 for name,original in [("E_Services & products_ORIGINAL_BACKUP.xlsx","datasets/E_Services & products.xlsx"),("B_Bank master & scope_REFERENCE_BACKUP.xlsx","datasets_updated_2/original/B_Bank master & scope.xlsx")]:
  integrity.append(dict(Source=str((backup/name).relative_to(root)),Before_SHA256=baseline[original]["sha256"],After_SHA256=digest(backup/name),Unchanged=digest(backup/name)==baseline[original]["sha256"]))
 sheet("Audit_Integrity",integrity)
 checks=[]
 def check(name,actual,expected):
  checks.append(dict(Check=name,Expected=str(expected),Actual=str(actual),Result="PASS" if actual==expected else "FAIL"))
 check("All source worksheets inspected",len(r["sheets"]),21)
 check("All source records inspected",len(r["records"]),sum(r["sheets"].values()))
 check("Canonical banks",len(r["banks"]),49)
 check("Every bank-requirement pair exactly once",len({(x["Requirement"],x["Bank_ID"]) for x in r["bank_requirements"]}),343)
 check("Every required bank-requirement row present",len(r["bank_requirements"]),343)
 check("All original sources/backups unchanged",all(x["Unchanged"] for x in integrity),True)
 check("All E copies have the same data rows",all(v.get("Different_Data_Rows",0)==0 for v in r["variants"]),True)
 check("All master copies match canonical master",all(v.get("Canonical_Master_Differences",0)==0 for v in r["variants"]),True)
 check("Unique audit finding IDs",len({x["Finding_ID"] for x in r["findings"]}),len(r["findings"]))
 check("Mapping census",len(r["mappings"]),362+96+205)
 check("Numerical rate census",len(r["numeric"]),362)
 check("Every bank and loan category reconciled",len(r["loan_coverage"]),49*18)
 check("All existing validation rows retained",len(r["original_validation"]),166)
 check("Explicit Not Mapped rate references",sum(x["Worksheet"]=="Interest Rates" and x["Existing_Product_ID"]=="Not Mapped" for x in r["mappings"]),335)
 check("Explicit Not Mapped fee references",sum(x["Worksheet"]=="Fees and Balances" and x["Existing_Product_ID"]=="Not Mapped" for x in r["mappings"]),64)
 check("Source label rates/counts bounded",all(0<=m["Fully_Verified_Labels"]<=m["Records"] and 0<=m["Substantive_Cells"]<=m["Profile_Cell_Denominator"] for m in r["metrics"]),True)
 zeros=sum(x["Annual"]==0 for x in r["numeric"])
 check("Explicit zero annual rates retained",zeros,8)
 # No application or database modules imported/executed.
 imported=set()
 for p in [out/"audit_workbook.py",out/"render_audit.py"]:
  for node in ast.walk(ast.parse(p.read_text(encoding="utf8"))):
   if isinstance(node,ast.Import):imported.update(n.name.split(".")[0] for n in node.names)
   elif isinstance(node,ast.ImportFrom):imported.add((node.module or "").split(".")[0])
 check("No database/app integration imported",not (imported&{"mysql","sqlalchemy","app","modules","auth"}),True)
 check("No generated Excel formula cells",sum(c.data_type=="f" for ws in book for row in ws for c in row),0)
 validation_sheet=sheet("Validation_Checks",checks)
 book.properties.title="SatisBank D012-D018 Phase 01 Dataset Audit"
 book.properties.subject="Read-only completeness, mapping, provenance and missing-data audit"
 book.properties.creator="SatisBank dataset audit"
 target=out/"PHASE_01_DATASET_AUDIT.xlsx"
 book.save(target)
 with zipfile.ZipFile(target) as z:assert z.testzip() is None
 verified=load_workbook(target,read_only=True,data_only=False)
 check("Generated workbook is readable",len(verified.sheetnames),len(book.sheetnames))
 check("All missing requirements exported",verified["Bank_Requirements_343"].max_row-1,343)
 check("All source records exported",verified["All_Record_Audit"].max_row-1,len(r["records"]))
 check("All detailed findings exported",verified["Missing_Field_Register"].max_row-1,len(r["findings"]))
 check("All field metrics exported",verified["Field_Completeness"].max_row-1,len(r["field_metrics"]))
 check("No accidental executable formulas after reopen",sum(c.data_type=="f" for ws in verified for row in ws for c in row),0)
 verified.close()
 # Persist the post-save checks in the deliverable itself and verify final ZIP again.
 for row in list(validation_sheet.iter_rows(min_row=2)):
  for cell in row:cell.value=None
 for i,item in enumerate(checks,2):
  for j,key in enumerate(["Check","Expected","Actual","Result"],1):
   validation_sheet.cell(i,j,item[key]).alignment=Alignment(wrap_text=True,vertical="top")
 validation_sheet.auto_filter.ref=validation_sheet.dimensions
 for t in validation_sheet.tables.values():
  t.ref=validation_sheet.dimensions
  if t.autoFilter is not None:t.autoFilter.ref=t.ref
 book.save(target);book.close()
 with zipfile.ZipFile(target) as z:assert z.testzip() is None
 assert all(x["Result"]=="PASS" for x in checks),[x for x in checks if x["Result"]!="PASS"]
 # Produce the concise audit report from measured results.
 def pct(v):return "N/A" if v is None else f"{100*v:.2f}%"
 def md(headers,rows):return "| "+" | ".join(headers)+" |\n| "+" | ".join(["---"]*len(headers))+" |\n"+"\n".join("| "+" | ".join(str(v).replace("|","/") for v in row)+" |" for row in rows)+"\n"
 report=["# Phase 01 - Services and products dataset audit (D012-D018)","",
 "Audit date: 2026-11-28 (Asia/Taipei). Primary workbook: datasets/E_Services & products.xlsx. Canonical bank reference: datasets_updated_2/original/B_Bank master & scope.xlsx, Bank Master. All 49 bank IDs are preserved. No database connection, SQL, import, application initialization, bank-data correction or source-workbook save occurred.","",
 "## Scope and backup","",
 "The original workbook was copied byte-for-byte to [E_Services & products_ORIGINAL_BACKUP.xlsx](../../06_Backup/Phase_01_Audit/E_Services%20%26%20products_ORIGINAL_BACKUP.xlsx). Its ZIP CRC and SHA-256 were checked; the original chart/format/formula package was not re-saved. The master reference was separately backed up. SOURCE_INTEGRITY_BASELINE.json and the Audit_Integrity tab record the original and backup hashes.","",
 "Primary SHA-256: "+baseline["datasets/E_Services & products.xlsx"]["sha256"]+". All four available E copies have identical inspected worksheet data despite different binary packages; all three master copies agree on the canonical master. The current primary is byte-identical to the updated_2 copy. No folder was renamed or selected as a new import source.","",
 f"All {len(r['sheets'])} worksheets, {len(r['records']):,} nonempty data rows and {len(r['field_metrics'])} worksheet/field combinations were inspected. Historical/raw and supporting rows are retained in the audit record index but are not counted as additional current products/rates. Every canonical bank has exactly seven requirement assessments (343 rows).","",
 "## Current completeness: separate dimensions","",
 "Bank coverage means a bank has a row, including a placeholder row. Field completeness means substantive supplied values in the explicitly listed audit profile, excluding unknown/unmapped/undisclosed/non-atomic URL/category-name placeholders. It is not a currentness or truth score. Mapping requires an existing same-bank PRD ID, not merely an ID-shaped string. Fully verified labels are taken from the detailed rows; no bank-specific financial claim was independently reverified.","",
 md(["Requirement / dataset","Rows","Banks / 49","Bank coverage","Known cells / profile cells","Field completeness","Valid product mapping","Full verified label rate"],[[m["Requirement"]+" / "+m["Dataset"],m["Records"],str(m["Banks_Covered"])+"/49",pct(m["Bank_Coverage"]),str(m["Substantive_Cells"])+"/"+str(m["Profile_Cell_Denominator"]),pct(m["Field_Completeness"]),"N/A" if m["Mapping_Denominator"] is None else str(m["Same_Bank_Valid_Product_Links"])+"/"+str(m["Mapping_Denominator"])+" ("+pct(m["Mapping_Rate"])+")",str(m["Fully_Verified_Labels"])+"/"+str(m["Records"])+" ("+pct(m["Verified_Label_Rate"])+")"] for m in r["metrics"]]),
 md(["Dataset","Rows with substantive product name","Banks with a substantive name / 49","Named-content bank coverage"],[[m["Dataset"],m["Named_Content_Rows"],str(m["Banks_With_Named_Content"])+"/49",pct(m["Named_Bank_Coverage"])] for m in r["metrics"] if m["Named_Content_Rows"] is not None]),
 "Named content is a local specificity measure, not verification. Loan category placeholders do not count as specific loan products, and No published rates found does not count as a rate-bearing product.",
 "D018's Verified labels describe validation-log closure only. They are not verified banking facts or an overall 1.8% system-completion score. The total offered product/rate-tier/fee universe is unknown, so exhaustive catalog completion is not computable from row counts; N/A is used rather than an invented denominator.","",
 md(["Matrix","Known yes/no claims","Decision denominator","Decision completeness"],[[x["Dataset"],x["Known_Decision_Claims"],x["Denominator"],pct(x["Percentage"])] for x in decisions]),
 "The Read_Me and Field_Completeness tabs document the exact field profiles and classification counts. Nonblank percentages are provided separately; placeholder-filled cells do not count as complete. Explicit numeric zero and negative/zero service claims are retained. N/A is not automatically assumed to mean a justified non-applicable product.","",
 "## Principal findings","",
 "- D012: bank-row coverage is complete, but many service decisions and local availability statements lack verified bank-specific evidence. The detailed rows contain no fully Verified service records. Government identity directories cannot substantiate individual service offerings.",
 "- D013: the 69 detail rows cover 22 banks and are category-disclosure records; all specific loan-name placeholders and missing term/amount/eligibility/document/collateral/processing disclosures are itemized. Currency and an explicit loan-to-catalog product key are absent schema concepts, separately flagged without modifying the source schema. The remaining banks require an applicability/offer check, not an assumption that loans exist.",
 f"- D013 cross-sheet gap: {sum(x['Decision']=='Yes claim' and not x['Detail_Count'] for x in r['loan_coverage'])} affirmative loan-category claims have no detail row; all are Commercial Loan in the current snapshot. Loan_Category_Coverage assesses all 882 bank/category pairs without assuming an offer for unknown cells.",
 "- D014: the catalog contains 47 rows, with incomplete official names/descriptions, eligibility, application and financial details. Unique PRD identifiers alone do not establish genuine products or an exhaustive bank catalog.",
 "- D015: unmapped products, incomplete rate basis/date/tier context and dated quotation windows prevent safe current comparisons. Annual, minimum and maximum numerical rates are audited independently; zero is retained. A historical date is not silently treated as an expired product.",
 "- D016: published fee schedules are incomplete, frequency often says only As Disclosed, and maintaining-balance information is unresolved. None reported is not a confirmed zero maintaining balance. Ambiguous fee labels and ended promotional terms require exact current official disclosure.",
 "- D017: legacy REC references do not automatically resolve to current RT/FEE/PRD/LN IDs; explicit ID links and same-bank ownership are checked. A source URL or medium-confidence/Partially Verified label is not proof of the referenced claim.",
 "- D018: validation remains mostly manual-review work. The Loan ID dictionary entry points to Loan Types although that matrix has no Loan ID column; the actual IDs are in Loan Product Details. The nine dictionary rows do not constitute a complete column-level dictionary for 21 worksheets. Existing_Validation_Log retains all 166 original issues and proposed corrections as recorded assertions; they are not newly verified fixes.","",
 "### Recorded summary discrepancies","",
 md(["Requirement","Claimed verified","Detailed fully Verified labels","Interpretation"],[[c["Requirement"],c["Reported_Verified"],c["Observed_Fully_Verified_Status"],c["Interpretation"]] for c in r["claims"]]),
 "The D012/D013 completion claims count partial/collected evidence differently from the detailed full-verification labels. Existing missing counts in Completion also mix different concepts (undisclosed rates, blank fee schedules, missing sources), so they are not a single overall completeness denominator. Original summaries are preserved, not corrected in place.","",
 "### Duplicates, conflicts and dates",""]
 fullgroups=[x for x in r["duplicates"] if x["Type"].startswith("Exact")]
 payloadgroups=[x for x in r["duplicates"] if x["Type"].startswith("Identical")]
 old=[x for x in r["findings"] if x["Issue"]=="Old dated context; freshness review"]
 windows=[x for x in r["findings"] if x["Issue"]=="Historical quotation window ended"]
 report += [
 f"Exact full-row duplicate groups: {len(fullgroups)}; identical payload groups excluding generated IDs: {len(payloadgroups)}. The two views can overlap and must not be summed as distinct duplicate records. Every affected sheet/row is in Duplicates. No row was deleted.",
 f"Potential similar-product/tier rate conflict groups: {len(r['conflicts'])}. Different dates, sources or rate bases may explain these; no current rate was guessed. Rate_Raw_Lineage compares all 362 current rate rows with candidate historical rows, and Service_Claim_Changes records changed/unknown service claims across source snapshots.",
 f"Dated-window findings: {len(windows)}; old-context review findings: {len(old)}. These counts span focus and historical/supporting records, can repeat one row across date fields, and are not counts of confirmed expired products. Date_Review provides record references and original date text. The 365-day freshness threshold is an audit triage choice, not a source validity standard.","",
 "## Missing information for every bank","",
 "Bank_Gaps_49 provides one row per canonical bank. Bank_Requirements_343 provides D012-D018 for each bank, existing record references, missing fields, required collection targets, priorities and suggested sources. Missing_Field_Register includes exact current values, source worksheet/row, required-value descriptions and source candidates. A row number of zero denotes an absent bank-level record, not an invented workbook row.","",
 "All_Record_Audit preserves every inspected original row as literal JSON. Existing record identifiers and names are retained; requested values are collection specifications rather than fabricated rates, balances, products or availability. P0 identity blockers are collected before product facts; P1 covers missing core disclosures, mapping and provenance; P2 reconciliation/freshness; P3 historical/supporting work.","",
 "## Suggested official sources and verification boundaries","",
 "Start with the [BSP Verifier](https://www.bsp.gov.ph/SitePages/FinancialStability/BSPVerifier.aspx) for institution identity and [PDIC's official insured-bank reference](https://chs.pdic.gov.ph/hc/en-us/articles/47917909910937-List-of-Insured-Banks) for the insured-bank listing pointer. These official portals were checked during this audit. They do not verify the workbook's service, rate or fee claims.",
 "The [BSP financial-products reference](https://www.bsp.gov.ph/Pages/InclusiveFinance/FinancialProductsServices.aspx) is a collection-navigation aid. Bank-specific product pages, loan key fact sheets, dated deposit rate sheets and tariff/terms PDFs must supply actual product conditions. Bank website candidates in the master are retained as unverified suggestions; bank ownership/current status and each exact page require confirmation before acceptance.",
 "Source_Candidates lists all 49 banks and regulatory entry points. Existing record URLs are preserved in Source_Verification, not silently promoted to valid/current evidence. No new bank financial values were collected, and no live banking claims were independently certified.","",
 "## Prioritized collection and reconciliation plan","",
 "1. Resolve canonical identity/operating-status blockers and verify candidate site ownership through official references. Keep all inventory IDs until an approved identity decision.",
 "2. Establish applicable services and named product/loan inventories for every bank; document verified non-offers rather than guess. Preserve nationwide digital versus physical/local availability.",
 "3. Collect current dated rates, fees and all three minimum-balance concepts with currency, basis, tier/term, frequency, conditions and source quotes. Separate historical/promotional terms.",
 "4. Map each actual product to a same-bank PRD ID. Link exact LN/PRD/RT/FEE records to source IDs, sections, evidence and dated reviewer decisions; reconcile legacy REC IDs explicitly.",
 "5. Resolve duplicate/conflict candidates after provenance review and rerun validation. Update completion documentation only after collecting supported values. No changes or imports are authorized by this audit.","",
 "## Validation and integrity","",
 f"{len(checks)} artifact/count/reconciliation checks passed, zero failed. The output archive is valid/readable, has no executable source-formula cells, retains all original records, and contains all 343 bank-requirement rows and {len(r['findings']):,} detailed findings. Formula-like source text is stored as literal text; the audit percentages are numeric results with explicit denominators.",
 "All seven original workbook files and both requested/reference backups retain their recorded SHA-256 checksums. No source workbook, dataset, application file or database record was edited. No database connection or SQL was used. The analysis is tied to the preserved snapshot and cannot prevent later user edits.",
 "Supporting reproducibility files: audit_workbook.py, render_audit.py, SOURCE_INTEGRITY_BASELINE.json and AUDIT_VALIDATION.json. The original workbook is not replaced by the audit output.",""]
 (out/"PHASE_01_REPORT.md").write_text("\n".join(report),encoding="utf8")
 summary={"asof":r["asof"],"source_sheets":r["sheets"],"total_records":len(r["records"]),"canonical_banks":49,"bank_requirement_rows":343,"metrics":r["metrics"],"decision_metrics":decisions,"findings":len(r["findings"]),"findings_by_priority":dict(collections.Counter(f["Priority"] for f in r["findings"])),"duplicate_groups":len(r["duplicates"]),"potential_rate_conflict_groups":len(r["conflicts"]),"validation":checks,"source_integrity":integrity,"audit_sha256":digest(target),"report_sha256":digest(out/"PHASE_01_REPORT.md"),"database_access":"None"}
 (out/"AUDIT_VALIDATION.json").write_text(json.dumps(summary,indent=2,default=str),encoding="utf8")
 print(json.dumps({"sheets":len(r["sheets"]),"records":len(r["records"]),"banks":49,"findings":len(r["findings"]),"audit_sheets":len(load_workbook(target,read_only=True).sheetnames),"checks":len(checks),"failed":sum(c["Result"]!="PASS" for c in checks),"metrics":[{k:m[k] for k in ["Dataset","Records","Banks_Covered","Field_Completeness","Mapping_Rate","Fully_Verified_Labels"]} for m in r["metrics"]]},indent=2))
