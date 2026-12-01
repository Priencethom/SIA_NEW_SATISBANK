"""Read-only, reproducible D012-D018 audit of the preserved workbook snapshot."""
import collections,datetime,hashlib,json,re,math,calendar,urllib.parse
from pathlib import Path
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
BACKUP=ROOT/"datasets/06_Backup/Phase_01_Audit"
ASOF=datetime.date(2026,11,28)
BSP="https://www.bsp.gov.ph/SitePages/FinancialStability/BSPVerifier.aspx"
PDIC="https://chs.pdic.gov.ph/hc/en-us/articles/47917909910937-List-of-Insured-Banks"
SHEETS={}
wb=load_workbook(BACKUP/"E_Services & products_ORIGINAL_BACKUP.xlsx",read_only=True,data_only=False)
for ws in wb:
 rows=list(ws.values);headers=[str(v or "") for v in rows[0]]
 SHEETS[ws.title]=[dict(sheet=ws.title,row=i,values=dict(zip(headers,r))) for i,r in enumerate(rows[1:],2) if any(v is not None for v in r)]
wb.close()
mw=load_workbook(BACKUP/"B_Bank master & scope_REFERENCE_BACKUP.xlsx",read_only=True,data_only=False)
rows=list(mw["Bank Master"].values);headers=list(rows[0])
BANKS={r[0]:dict(zip(headers,r)) for r in rows[1:] if r[0]}
mw.close()
assert len(BANKS)==49 and set(BANKS)=={"SB-"+str(n).zfill(3) for n in range(1,50)}
REQ={"Service Availability":"D012","Loan Types":"D013","Loan Product Details":"D013","Product Catalog":"D014","Interest Rates":"D015","Fees and Balances":"D016","Source Provenance":"D017","Validation":"D018"}
PROFILES={
 "Service Availability":["Pangasinan Availability","Deposits","Loans","Credit Cards","Debit Cards","Remittance","Digital Banking","Mobile Banking","Online Banking","Trust and Investments","Insurance","Microfinance","Other Banking Services","Official Service Source URL","Last Verification Date"],
 "Loan Types":["Personal Loan","Salary Loan","Pension Loan","Teacher's Loan","Auto Loan","Motorcycle Loan","Housing or Home Loan","Secured Loan","Business Loan","Agricultural Loan","Microfinance Loan","OFW Loan","SME Loan","Commercial Loan","Educational Loan","Emergency Loan","Trade Finance","Credit Card Cash Installment","Official Source URL","Last Verification Date"],
 "Loan Product Details":["Loan Category","Official Loan Product Name","Minimum Loan Amount","Maximum Loan Amount","Minimum Loan Term","Maximum Loan Term","Interest Rate","Interest Rate Type","Eligibility","Documentary Requirements","Collateral Requirements","Processing Fees","Official Source URL","Effective Date","Last Verification Date"],
 "Product Catalog":["Service Type","Product Category","Official Product Name","Product Description","Target Customer","Minimum Age","Eligibility Requirements","Documentary Requirements","Minimum Opening Deposit","Maintaining Balance","Interest Rate","Applicable Fees","Currency","Application Method","Online Application Availability","Pangasinan Availability","Official Product URL","Last Verification Date"],
 "Interest Rates":["Product ID","Product Category","Product Name","Currency","Published Interest Rate","Published Rate Period","Rate Type","Term / Balance Tier","Minimum Deposit Amount","Effective Date","Official Source URL","Access Date"],
 "Fees and Balances":["Product ID","Product Name","Fee Category","Fee Name","Fee Amount / Schedule","Currency","Charging Frequency","Fee Conditions","Minimum Opening Deposit","Maintaining Balance","Minimum Balance to Earn Interest","Effective Date","Official Source URL","Access Date"],
 "Source Provenance":["Bank ID","Product ID","Related Record ID","Dataset Requirement ID","Product Name","Source Title","Source URL","Source Type","Published Date","Effective Date","Access Date","Relevant Page or Section","Supporting Evidence"],
 "Validation":["Requirement ID","Affected Field","Issue Type","Issue Description","Original Value","Corrected Value","Severity","Resolution","Source URL","Verification Date","Validation Status"]}
KEYS={"Service Availability":"Bank ID","Loan Types":"Bank ID","Loan Product Details":"Loan ID","Product Catalog":"Unique Product ID","Interest Rates":"Unique Rate ID","Fees and Balances":"Unique Fee ID","Source Provenance":"Unique Source ID","Validation":"Validation ID","Change Log":"Change ID","Historical Offers":"Historical ID","Newly Collected Raw Data":"Collection ID","Pangasinan LGU Matrix":"Branch Link ID"}
GENERATED=set(KEYS.values())-{"Bank ID"}
def text(v):return "" if v is None else str(v).strip()
def norm(v):return re.sub("[^a-z0-9]+","",text(v).casefold())
def urls(value):
 result=[]
 for candidate in re.findall(r"https?://[^\s;<>\"|]+",text(value)):
  candidate=candidate.rstrip(".,)")
  u=urllib.parse.urlsplit(candidate)
  if u.scheme in ("http","https") and u.hostname and "." in u.hostname:result.append(candidate)
 return list(dict.fromkeys(result))
def clean_url(v):return bool(urls(v)) and text(v)==urls(v)[0]
def host(v):
 try:return urllib.parse.urlsplit(v).hostname.lower().removeprefix("www.")
 except (ValueError,AttributeError):return ""
def official_candidate(bank):
 vals=urls(BANKS.get(bank,{}).get("Official Website",""))
 return vals[0] if vals else ""
def source_role(url,bank):
 h=host(url);bh=host(official_candidate(bank))
 if bh and (h==bh or h.endswith("."+bh)):return "Candidate bank-owned domain (master; not independently verified)"
 if h.endswith(".gov.ph") or h=="bsp.gov.ph" or h=="pdic.gov.ph":return "Government/regulator domain; claim-specific scope still required"
 return "Other/secondary domain; ownership and scope require review"
def state(v,field=""):
 s=text(v);low=s.casefold()
 if not s:return "Blank"
 if isinstance(v,(int,float)) and not isinstance(v,bool):return "Known value" if math.isfinite(v) else "Invalid numeric"
 if low in ("n/a","n.a.","na","none","null","nan","-","--","all","unspecified","unmatched","unknown","not applicable"):return "Unknown / unscoped placeholder"
 if low in ("no","false","0","zero") or low.startswith("no "+chr(8212)):return "Known negative/zero claim"
 if re.match(r"^(not verified|not publicly disclosed|not disclosed|not published|not opened|not accessed|not retrieved|not retrievable|not shown|not independently verified|not corrected|not stated|not available|not collected|not yet|not mapped|pending|unresolved|to be collected|tbd|tbc|requires manual review|unknown|unverified|insufficient|no published|no data|no official|not found|unnamed|unspecified|as disclosed|see |none reported)",low):return "Unknown / undisclosed / unverified"
 if low in ("reference / secondary","missing source"):return "Secondary/missing source classification"
 if "(category disclosure)" in low:return "Category label; specific product uncollected"
 if field=="Supporting Evidence" and re.match(r"^(retained from|preserved from|existing .* sheet)",low):return "Legacy metadata pointer; no claim-specific evidence"
 if field=="Corrected Value" and re.match(r"^(retained|preserved|pending|not corrected|unresolved)",low):return "Correction pending; original merely retained"
 if field=="Product Description" and re.match(r"^(page opened|not opened|not shown|check .*page)",low):return "Collection note; product description not supplied"

 if field=="Term / Balance Tier" and all(x.strip().casefold() in ("n/a","n.a.","na","") for x in s.split("|")):return "Unknown / unscoped placeholder"
 if ("URL" in field or "Website" in field or field in ("source_url","services_source","status_source","loan_types_source")) and not clean_url(v):return "Missing or non-atomic source URL"
 if field in ("Product ID","Unique Product ID") and not re.fullmatch(r"PRD-\d{4}",s):return "Unmapped product reference"
 return "Known value"
def known(v,field=""):return state(v,field).startswith("Known")
def numeric(v):
 if isinstance(v,bool):return None
 if isinstance(v,(int,float)) and math.isfinite(v):return float(v)
 if re.fullmatch(r"-?\d+(?:\.\d+)?%?",text(v)):return float(text(v).rstrip("%"))
 return None
def date_info(v):
 if isinstance(v,datetime.datetime):return v.date(),v.date(),"day"
 if isinstance(v,datetime.date):return v,v,"day"
 s=text(v)
 if not s or re.match(r"^(not|n/a|n.a.)",s,re.I):return None,None,"unknown"
 iso=re.findall(r"\b(20\d{2}-\d{2}-\d{2})\b",s)
 if iso:
  try:ds=[datetime.date.fromisoformat(x) for x in iso];return min(ds),max(ds),"day" if len(ds)==1 else "range"
  except ValueError:return None,None,"invalid"
 months={m[:3].casefold():i for i,m in enumerate(calendar.month_name) if m}
 mm=re.search(r"\b([A-Za-z]{3,9})\s+(\d{1,2})\s*[-\u2013]\s*(?:([A-Za-z]{3,9})\s+)?(\d{1,2}),?\s+(20\d{2})",s)
 if mm and mm[1][:3].casefold() in months:
  try:return datetime.date(int(mm[5]),months[mm[1][:3].casefold()],int(mm[2])),datetime.date(int(mm[5]),months[(mm[3] or mm[1])[:3].casefold()],int(mm[4])),"range"
  except ValueError:return None,None,"invalid"
 for pattern,fmt in [(r"[A-Za-z]{3,9}\s+\d{1,2},?\s+20\d{2}","monthday"),(r"[A-Za-z]{3,9}\s+20\d{2}","month")]:
  m=re.search(pattern,s)
  if m:
   clean=m[0].replace(",","")
   try:
    if fmt=="monthday":
     tokens=clean.split();d=datetime.date(int(tokens[2]),months[tokens[0][:3].casefold()],int(tokens[1]));return d,d,"day"
    tokens=clean.split();y=int(tokens[1]);mo=months[tokens[0][:3].casefold()]
    return datetime.date(y,mo,1),datetime.date(y,mo,calendar.monthrange(y,mo)[1]),"month"
   except (ValueError,KeyError):pass
 return None,None,"unparsed"
def bankid(rec):return text(rec["values"].get("Bank ID",rec["values"].get("Master Bank ID","")))
def recordid(rec):return text(rec["values"].get(KEYS.get(rec["sheet"],""),"")) or rec["sheet"]+"!"+str(rec["row"])
def req_for(rec):
 if rec["sheet"] in REQ:return REQ[rec["sheet"]]
 if "Rates" in rec["sheet"]:return "D015"
 if "Services" in rec["sheet"]:return "D012/D013"
 return "D018 (supporting/control)"
FINDINGS=[];issues=collections.defaultdict(list)
def add(rec,field,category,priority,required,detail="",value=None):
 b=bankid(rec);kind="Current focus" if rec["sheet"] in REQ else "Historical/raw support" if rec["sheet"].startswith("Raw ") or rec["sheet"]=="Historical Offers" else "Supporting/control"
 row=dict(Finding_ID="AUD-"+str(len(FINDINGS)+1).zfill(6),Requirement=req_for(rec),Scope=kind,Bank_ID=b,Bank_Name=BANKS.get(b,{}).get("Official Bank Name","Aggregate/unresolved"),Worksheet=rec["sheet"],Excel_Row=rec["row"],Record_ID=recordid(rec),Field=field,Issue=category,Existing_Value=rec["values"].get(field) if value is None else value,Required_Value=required,Priority=priority,Suggested_Official_Source=official_candidate(b) or BSP,Regulatory_Identity_Check=PDIC,Collection_Instruction=detail or "Collect an exact bank/product/period-specific disclosure; preserve unknown until supported. Do not invent a replacement.",Verified_By_Audit="No; collection or documented reconciliation required")
 FINDINGS.append(row);issues[(rec["sheet"],rec["row"])].append(row["Finding_ID"])
def target(field):
 if "Product ID" in field:return "Valid catalog PRD ID owned by this bank and the same actual product, or documented non-applicability; no guessed mapping."
 if "URL" in field or "Website" in field:return "Direct claim-specific official bank disclosure URL; confirm bank ownership. A directory/search snippet is not product evidence."
 if "Date" in field:return "Dated source publication/effective/review context; explicit validity/expiry if disclosed. Never invent a date."
 if "Name" in field and "Product" in field:return "Exact officially disclosed product name, or evidence-backed non-offer; a category label is insufficient."
 if "Rate" in field:return "Published rate or range with currency, period, type, tier/term and dates, or documented absence of disclosure."
 if "Balance" in field or "Deposit" in field or "Fee" in field:return "Amount/schedule including confirmed zero where applicable, currency, basis/frequency, conditions and dated official evidence."
 return "A substantive, applicable value with bank/product-specific evidence, or a justified documented non-applicability."
# Complete cell and record inspection, including all historical/control worksheets.
FIELD_METRICS=[];RECORDS=[]
for sheet,recs in SHEETS.items():
 headers=list(recs[0]["values"]) if recs else []
 for field in headers:
  counts=collections.Counter(state(r["values"].get(field),field) for r in recs)
  FIELD_METRICS.append(dict(Worksheet=sheet,Requirement=REQ.get(sheet,"Supporting/raw"),Field=field,Records=len(recs),Nonblank=sum(bool(text(r["values"].get(field))) for r in recs),Substantive_Values=sum(known(r["values"].get(field),field) for r in recs),Denominator=len(recs),Completeness=sum(known(r["values"].get(field),field) for r in recs)/len(recs) if recs else None,Classification_Counts=json.dumps(counts),In_Primary_Profile=field in PROFILES.get(sheet,[])))
 for rec in recs:
  v=rec["values"];b=bankid(rec)
  for field,value in v.items():
   st=state(value,field)
   if not known(value,field):
    p="P1" if sheet in REQ and field in PROFILES[sheet] else "P3"
    add(rec,field,st,p,target(field))
  if b and b not in BANKS and "Bank ID" in v and not re.search(r"\b(all|multiple)\b|\.\.| to ",b,re.I):
   add(rec,"Bank ID","Unknown canonical bank ID","P0","A listed canonical bank ID, or explicitly scoped aggregate reference.")
  if b in BANKS:
   for nf in ["Official Bank Name","Bank Name","bank"]:
    if nf in v and known(v[nf],nf):
     allowed={norm(BANKS[b]["Official Bank Name"]),norm(BANKS[b]["Registered/Legal Bank Name"])}
     if norm(v[nf]) not in allowed:add(rec,nf,"Name/alias differs from canonical master","P2","Document the alias/rename against the same legal bank; do not replace the ID automatically.")
  # Supplied matrix claims remain distinct from fully supported service/loan evidence.
  if sheet in ("Service Availability","Loan Types") and text(v.get("Verification Status")).casefold()!="verified":
   decision_fields=PROFILES[sheet][1:12] if sheet=="Service Availability" else PROFILES[sheet][:18]
   for field in decision_fields:
    claim=text(v.get(field)).casefold()
    if claim in ("yes","no","true","false","0","1") or claim.startswith("yes ") or claim.startswith("no "):
     add(rec,field,"Recorded decision claim pending full source verification","P1","Dated bank-specific official evidence for this exact offer/non-offer and channel/local scope; retain the claim as unverified until reviewed.")
  for field in ["Verification Status","Product Status"]:
   if field in v and text(v[field]).casefold() not in ("verified","fully verified","verified - official source"):
    add(rec,field,"Not fully verified (recorded status)","P1" if sheet in REQ else "P3","Record-specific official evidence, reviewer, date and verification decision; partial labels are not full verification.")
  for field,value in v.items():
   if "Date" in field or field in ("date_accessed","rate_effective_or_as_of","Recorded Date","Date of Change"):
    start,end,precision=date_info(value)
    if precision=="invalid":add(rec,field,"Invalid calendar date","P1","A valid dated source context; preserve original text in history.")
    elif start:
     if start>ASOF:add(rec,field,"Future-dated entry","P1","Confirm whether this is a future-effective disclosure versus an erroneous access/verification date.")
     if precision=="range" and end<ASOF:add(rec,field,"Historical quotation window ended","P1" if sheet in REQ else "P3","Current replacement disclosure or keep this historical window separate; do not assert the product itself expired.")
     elif (ASOF-end).days>365:add(rec,field,"Old dated context; freshness review","P2" if sheet in REQ else "P3","Recheck current official terms. The 365-day audit triage threshold does not prove expiration.")
   if field in ("Expiration Date",) and known(value,field):
    start,end,_=date_info(value)
    if end and end<ASOF:add(rec,field,"Explicit expiry before audit date","P0","Current disclosure or mark as expired/historical; do not reuse as current.")
  joined=" ".join(text(x) for x in v.values())
  if re.search(r"promo[^.]{0,130}(?:2025|ended|expired)",joined,re.I):
   add(rec,"Notes" if "Notes" in v else "Disclosure Notes","Ended/old promotional terms require separation","P1" if sheet in REQ else "P3","Dated current standard/promo terms; retain old promotion as history.",value=joined[:1500])
  RECORDS.append(dict(Worksheet=sheet,Excel_Row=rec["row"],Requirement=req_for(rec),Bank_ID=b,Record_ID=recordid(rec),Scope="Focus" if sheet in REQ else "Supporting/raw",Recorded_Status=text(v.get("Verification Status",v.get("Product Status",v.get("Validation Status","")))),Existing_Values_JSON=json.dumps(v,ensure_ascii=False,default=str)))
for sh in ("Service Availability","Interest Rates","Fees and Balances","Source Provenance"):
 for rec in SHEETS[sh]:
  for field,value in rec["values"].items():
   if "URL" in field and any(("bsp.gov.ph" in u or "pdic.gov.ph" in u) and re.search(r"director|dirbank|bank%20directory",u,re.I) for u in urls(value)):
    add(rec,field,"Identity-directory URL is not service/rate/fee disclosure proof","P1","A claim-specific official product, service, rate or tariff disclosure; retain identity evidence for identity scope only.")
# Product mapping is a foreign-key and bank-ownership check, not an evidence endorsement.
catalog={text(r["values"]["Unique Product ID"]):r for r in SHEETS["Product Catalog"]}
MAPPINGS=[]
for sheet in ("Interest Rates","Fees and Balances","Source Provenance"):
 for rec in SHEETS[sheet]:
  pid=text(rec["values"]["Product ID"]);product=catalog.get(pid);b=bankid(rec)
  status="Valid ID and same bank" if product and bankid(product)==b else "Cross-bank ID mismatch" if product else "Not mapped" if not re.fullmatch("PRD-\\d{4}",pid) else "Missing referenced catalog ID"
  item=dict(Worksheet=sheet,Excel_Row=rec["row"],Record_ID=recordid(rec),Bank_ID=b,Existing_Product_ID=pid,Mapping_Result=status,Catalog_Bank_ID=bankid(product) if product else "",Record_Product_Name=rec["values"].get("Product Name"),Catalog_Product_Name=product["values"]["Official Product Name"] if product else "",Source_Verified=False)
  MAPPINGS.append(item)
  if status!="Valid ID and same bank":add(rec,"Product ID",status,"P0" if status=="Cross-bank ID mismatch" else "P1",target("Product ID"))
  elif norm(item["Record_Product_Name"])!=norm(item["Catalog_Product_Name"]):
   add(rec,"Product ID","Mapped product name differs; alias/scope review","P2","Confirm the same product, variant, term and official naming; a valid foreign key alone does not prove semantic correctness.")
# Explicit record-level provenance links; legacy REC IDs are not silently renumbered to RT IDs.
index={recordid(r):r for sh in REQ if sh not in ("Source Provenance","Validation") for r in SHEETS[sh] if sh not in ("Service Availability","Loan Types")}
LINKS=[];evidence=collections.defaultdict(list)
for rec in SHEETS["Source Provenance"]:
 tokens=re.findall(r"(?:REC|RT|FEE|LN|PRD)-\d+",text(rec["values"].get("Related Record ID")))
 for token in tokens or [""]:
  dest=index.get(token)
  status="Resolved same-bank explicit record link" if dest and bankid(dest)==bankid(rec) else "Cross-bank related-record link" if dest else "Unresolved legacy/missing related-record ID"
  LINKS.append(dict(Source_ID=recordid(rec),Source_Excel_Row=rec["row"],Bank_ID=bankid(rec),Existing_Related_Record_ID=rec["values"].get("Related Record ID"),Parsed_ID=token,Result=status,Target_Worksheet=dest["sheet"] if dest else "",Target_Row=dest["row"] if dest else None,Recorded_Source_Status=rec["values"].get("Verification Status")))
  if status.startswith("Resolved"):evidence[(dest["sheet"],dest["row"])].append(recordid(rec))
  else:add(rec,"Related Record ID",status,"P0" if status.startswith("Cross") else "P1","Explicit existing LN/PRD/RT/FEE record ID(s) for this bank and claim; do not infer REC-to-RT ordinal links.")
# Numerical consistency and contextual ambiguity.
NUMERIC=[]
for rec in SHEETS["Interest Rates"]:
 v=rec["values"];annual=numeric(v["Annual Interest Rate (%)"]);lo=numeric(v["Minimum Interest Rate (%)"]);hi=numeric(v["Maximum Interest Rate (%)"])
 failures=[]
 for f,n in [("Annual Interest Rate (%)",annual),("Minimum Interest Rate (%)",lo),("Maximum Interest Rate (%)",hi)]:
  if n is not None and n<0:failures.append(f+" negative; confirm product convention")
 if lo is not None and hi is not None and lo>hi:failures.append("Minimum exceeds maximum")
 if annual is not None and lo is not None and hi is not None and not lo<=annual<=hi:failures.append("Annual rate outside recorded range")
 pub=numeric(v["Published Interest Rate"])
 if pub is not None and annual is not None and "annum" in text(v["Published Rate Period"]).casefold() and abs(pub-annual)>1e-8:failures.append("Published scalar and annual value differ")
 if re.search(r"\bloan\b",text(v["Minimum Deposit Amount"]),re.I):failures.append("Loan amount stored in deposit-amount field")
 NUMERIC.append(dict(Record_ID=recordid(rec),Excel_Row=rec["row"],Bank_ID=bankid(rec),Published_Value=v["Published Interest Rate"],Period=v["Published Rate Period"],Annual=annual,Minimum=lo,Maximum=hi,Has_Numeric_Value=any(n is not None for n in (annual,lo,hi)),Issues="; ".join(failures),Evidence_Status=v["Verification Status"]))
 for fail in failures:add(rec,"Annual Interest Rate (%)" if "rate" in fail.lower() else "Minimum Deposit Amount",fail,"P1","Reconcile equivalent official rate convention, period, currency, product, tier and date; do not recalculate an unsupported replacement.")
for rec in SHEETS["Fees and Balances"]:
 v=rec["values"]
 if re.search(r"unclear|likely|possibly|verify|unconfirmed",text(v["Fee Amount / Schedule"]),re.I):
  add(rec,"Fee Amount / Schedule","Ambiguous fee labels/conditions","P1","A labelled official fee schedule linking each amount to its actual fee event, basis and frequency.")
# Exact rows and duplicate payloads remain distinct from potentially conflicting financial keys.
DUPLICATES=[];CONFLICTS=[]
for sheet,recs in SHEETS.items():
 full=collections.defaultdict(list);payload=collections.defaultdict(list)
 for rec in recs:
  v=rec["values"];full[json.dumps(v,sort_keys=True,default=str)].append(rec)
  payload[json.dumps({k:x for k,x in v.items() if k not in GENERATED},sort_keys=True,default=str)].append(rec)
 for kind,groups in [("Exact full row including IDs",full),("Identical payload excluding generated ID",payload)]:
  for group in groups.values():
   if len(group)>1:
    DUPLICATES.append(dict(Worksheet=sheet,Type=kind,Rows=";".join(str(r["row"]) for r in group),Record_IDs=";".join(recordid(r) for r in group),Count=len(group),Excess=len(group)-1,Bank_IDs=";".join(sorted({bankid(r) for r in group})),Action="Review provenance and retention; do not automatically delete any row."))
    for rec in group:add(rec,KEYS.get(sheet,""),kind,"P2" if sheet in REQ else "P3","Review the full row and provenance before any separately approved deduplication.",value="Rows "+",".join(str(r["row"]) for r in group))
groups=collections.defaultdict(list)
for rec in SHEETS["Interest Rates"]:
 v=rec["values"]
 key=tuple(text(v[f]).casefold() for f in ["Bank ID","Product Name","Currency","Published Rate Period","Term / Balance Tier"])
 if known(v["Product Name"],"Product Name") and known(v["Currency"],"Currency"):groups[key].append(rec)
for key,group in groups.items():
 values={tuple(text(r["values"][f]) for f in ["Annual Interest Rate (%)","Minimum Interest Rate (%)","Maximum Interest Rate (%)"]) for r in group}
 if len(group)>1 and len(values)>1:
  row=dict(Bank_ID=key[0].upper(),Product=group[0]["values"]["Product Name"],Rows=";".join(str(r["row"]) for r in group),Record_IDs=";".join(recordid(r) for r in group),Values=json.dumps([{f:r["values"][f] for f in ["Unique Rate ID","Annual Interest Rate (%)","Minimum Interest Rate (%)","Maximum Interest Rate (%)","Effective Date","Official Source URL"]} for r in group],default=str),Conclusion="Potential conflict; dates/source basis may differ. Not a confirmed simultaneous contradiction.")
  CONFLICTS.append(row)
  for rec in group:add(rec,"Published Interest Rate","Potential conflicting values for similar product/tier","P1","Compare same product, currency, period, tier, gross/net/add-on basis and overlapping effective dates before resolving.")
# Cross-sheet comparisons are candidate lineage, not proof that historical changes are errors.
LINEAGE=[]
raw_indexes={}
for raw in ["Raw Earlier Rates","Raw Updated Rates"]:
 idx=collections.defaultdict(list)
 for rec in SHEETS[raw]:
  v=rec["values"]
  key=(bankid(rec),norm(v.get("product_name")),text(v.get("currency")).casefold(),norm(text(v.get("term"))+"|"+text(v.get("balance_tier"))))
  idx[key].append(rec)
 raw_indexes[raw]=idx
for rec in SHEETS["Interest Rates"]:
 v=rec["values"]
 key=(bankid(rec),norm(v.get("Product Name")),text(v.get("Currency")).casefold(),norm(v.get("Term / Balance Tier")))
 old=raw_indexes["Raw Earlier Rates"].get(key,[]);new=raw_indexes["Raw Updated Rates"].get(key,[])
 oldvals=[r["values"].get("interest_rate_pa_percent") for r in old];newvals=[r["values"].get("interest_rate_pa_percent") for r in new]
 current=numeric(v.get("Annual Interest Rate (%)"))
 mismatch=bool(len(new)==1 and numeric(newvals[0]) is not None and current is not None and abs(numeric(newvals[0])-current)>1e-8)
 LINEAGE.append(dict(Record_ID=recordid(rec),Excel_Row=rec["row"],Bank_ID=bankid(rec),Product=v.get("Product Name"),Currency=v.get("Currency"),Term_Tier=v.get("Term / Balance Tier"),Earlier_Rows=";".join(str(x["row"]) for x in old),Updated_Rows=";".join(str(x["row"]) for x in new),Earlier_Values=json.dumps(oldvals,default=str),Updated_Values=json.dumps(newvals,default=str),Current_Annual=current,Current_Min=v.get("Minimum Interest Rate (%)"),Current_Max=v.get("Maximum Interest Rate (%)"),Scalar_Transformation_Difference=mismatch,Status="Candidate exact-context lineage only; source/time equivalence not independently verified" if old or new else "No same-context raw-row candidate; may be newly collected or renamed"))
 if mismatch:add(rec,"Annual Interest Rate (%)","Raw-updated scalar differs from current annual field","P1","Review documented unit/basis/date transformation before correction; retain both originals.",value=str(newvals[0])+" -> "+str(current))
def flag(value):
 s=text(value).casefold()
 if s in ("1","true","yes") or s.startswith("yes "):return "Yes claim"
 if s in ("0","false","no") or s.startswith("no "):return "No claim"
 return "Unknown"
SERVICE_CHANGES=[]
service_map={"Deposits":"deposits","Loans":"loans","Credit Cards":"credit_cards","Remittance":"remittance","Digital Banking":"digital_banking","Trust and Investments":"trust_investments","Insurance":"insurance","Microfinance":"microfinance"}
for raw in ["Raw Earlier Services","Raw Updated Services"]:
 bybank={bankid(r):r for r in SHEETS[raw]}
 for rec in SHEETS["Service Availability"]:
  source=bybank.get(bankid(rec))
  if not source:continue
  for currentfield,rawfield in service_map.items():
   before=flag(source["values"].get(rawfield));after=flag(rec["values"].get(currentfield))
   if before!=after:
    SERVICE_CHANGES.append(dict(Bank_ID=bankid(rec),Service=currentfield,Raw_Sheet=raw,Raw_Row=source["row"],Raw_Value=source["values"].get(rawfield),Current_Row=rec["row"],Current_Value=rec["values"].get(currentfield),Transition=before+" -> "+after,Interpretation="Different snapshots/unknown-to-claim transition; reconcile dated official evidence, not an automatic contradiction."))

# Missing schema concepts and cross-currency cues are audited without adding source columns.
for rec in SHEETS["Loan Product Details"]:
 for field in ["Currency (schema absent)","Product ID (schema absent)"]:
  add(rec,field,"Missing comparison/mapping schema concept","P1","Explicit currency for monetary values and an evidence-backed catalog link for the named loan product, after schema/collection approval.",value="Column absent from Loan Product Details")
for sh,fields in [("Interest Rates",["Minimum Deposit Amount","Term / Balance Tier"]),("Fees and Balances",["Fee Amount / Schedule","Minimum Opening Deposit","Maintaining Balance","Minimum Balance to Earn Interest"])]:
 for rec in SHEETS[sh]:
  currency=text(rec["values"].get("Currency")).upper()
  if currency not in ("PHP","USD","EUR","GBP","AUD","SGD","HKD","JPY"):continue
  for field in fields:
   cues={x.upper() for x in re.findall(r"\b(?:PHP|USD|EUR|GBP|AUD|SGD|HKD|JPY)\b",text(rec["values"].get(field)),re.I)}
   if cues-{currency}:
    add(rec,field,"Currency cue differs from row currency; scope review","P1","Confirm whether the schedule legitimately contains multiple currencies, then identify the currency for each amount; do not silently convert.",value=rec["values"].get(field))

# Reconcile all offered loan categories with the loan-detail worksheet.
LOAN_COVERAGE=[]
for rec in SHEETS["Loan Types"]:
 for category in PROFILES["Loan Types"][:18]:
  value=rec["values"].get(category)
  claim="Yes claim" if text(value).casefold().startswith("yes") else "No claim" if text(value).casefold()=="no" or text(value).casefold().startswith("no ") else "Unknown"
  details=[x for x in SHEETS["Loan Product Details"] if bankid(x)==bankid(rec) and norm(x["values"].get("Loan Category"))==norm(category)]
  LOAN_COVERAGE.append(dict(Bank_ID=bankid(rec),Bank_Name=BANKS.get(bankid(rec),{}).get("Official Bank Name",""),Matrix_Excel_Row=rec["row"],Loan_Category=category,Existing_Matrix_Value=value,Decision=claim,Detail_Rows=";".join(str(x["row"]) for x in details),Detail_Count=len(details),Specific_Named_Products=sum(known(x["values"].get("Official Loan Product Name"),"Official Loan Product Name") for x in details),Gap="Affirmative matrix claim has no detail row" if claim=="Yes claim" and not details else "Only category-level detail; named terms still needed" if details else "Offer/non-offer remains to be established" if claim=="Unknown" else "Recorded non-offer still needs evidence"))
  if claim=="Yes claim" and not details:add(rec,category,"Affirmative loan category missing a detail row","P1","Confirm the offer and collect specific named product terms; do not manufacture a generic loan-detail row.")
for rec in SHEETS["Validation"]:
 if text(rec["values"].get("Validation Status")).casefold()!="verified":
  add(rec,"Validation Status","Existing validation issue remains open","P1","Resolve/reproduce this original check with exact dated evidence; preserve its original proposed correction as an unverified assertion.",value=json.dumps({k:rec["values"].get(k) for k in ["Issue Type","Issue Description","Original Value","Corrected Value","Validation Status"]},ensure_ascii=False))

# Documentation structural and completion-claim reconciliation.
dictionary={(text(r["values"]["Worksheet Name"]),text(r["values"]["Column Name"])) for r in SHEETS["Data Dictionary"]}
if ("Loan Types","Loan ID") in dictionary and "Loan ID" not in SHEETS["Loan Types"][0]["values"]:
 add(SHEETS["Data Dictionary"][2],"Worksheet Name","Dictionary points Loan ID at matrix without that column","P2","Document Loan ID under Loan Product Details and cover the actual column schemas.")
CLAIMS=[]
for rec in SHEETS["Completion"]:
 req=text(rec["values"]["ID"]);sheet=next(sh for sh in REQ if REQ[sh]==req)
 actual=len(SHEETS[sheet]);statuscol="Product Status" if sheet=="Product Catalog" else "Validation Status" if sheet=="Validation" else "Verification Status"
 verified=sum(text(r["values"].get(statuscol)).casefold()=="verified" for r in SHEETS[sheet])
 claim=rec["values"].get("Total Verified Records")
 CLAIMS.append(dict(Requirement=req,Worksheet=sheet,Reported_Collected=rec["values"]["Total Collected Records"],Observed_Collected=actual,Reported_Verified=claim,Observed_Fully_Verified_Status=verified,Reported_Completion=rec["values"].get("Completion Percentage"),Reported_Missing=rec["values"].get("Total Missing Records"),Interpretation="Log closure labels only, not financial verification" if req=="D018" else "Do not equate collected rows or partial status with verified content"))
 if numeric(claim)!=verified:add(rec,"Total Verified Records","Completion summary disagrees with detailed full-verification labels","P1","Reconcile definition/numerator to actual detailed statuses; retain original claim as historical.",value=claim)
# Every canonical bank gets all seven requirement assessments, including absent datasets.
BANK_REQUIREMENTS=[];BANK_COVERAGE=[];METRICS=[]
SOURCE_CHECKS=[]
for sh in REQ:
 recs=SHEETS[sh];profile=PROFILES[sh]
 nknown=sum(known(r["values"].get(f),f) for r in recs for f in profile);den=len(recs)*len(profile)
 raw=sum(bool(text(r["values"].get(f))) for r in recs for f in profile)
 covered=set(bankid(r) for r in recs)&set(BANKS)
 scol="Product Status" if sh=="Product Catalog" else "Validation Status" if sh=="Validation" else "Verification Status"
 full=sum(text(r["values"].get(scol)).casefold()=="verified" for r in recs)
 mapping=[m for m in MAPPINGS if m["Worksheet"]==sh]
 namefield={"Loan Product Details":"Official Loan Product Name","Product Catalog":"Official Product Name","Interest Rates":"Product Name","Fees and Balances":"Product Name"}.get(sh)
 named=[x for x in recs if known(x["values"].get(namefield),namefield)] if namefield else []
 links=sum(bool(evidence[(r["sheet"],r["row"])]) for r in recs) if sh not in ("Source Provenance","Validation") else None
 METRICS.append(dict(Requirement=REQ[sh],Dataset=sh,Records=len(recs),Banks_Covered=len(covered),Bank_Denominator=49,Bank_Coverage=len(covered)/49,Profile_Fields=len(profile),Substantive_Cells=nknown,Profile_Cell_Denominator=den,Field_Completeness=nknown/den if den else None,Nonblank_Profile_Cells=raw,Nonblank_Rate=raw/den if den else None,Same_Bank_Valid_Product_Links=sum(m["Mapping_Result"]=="Valid ID and same bank" for m in mapping) if mapping else None,Mapping_Denominator=len(mapping) if mapping else None,Mapping_Rate=sum(m["Mapping_Result"]=="Valid ID and same bank" for m in mapping)/len(mapping) if mapping else None,Fully_Verified_Labels=full,Named_Content_Rows=len(named) if namefield else None,Banks_With_Named_Content=len({bankid(x) for x in named}&set(BANKS)) if namefield else None,Named_Bank_Coverage=len({bankid(x) for x in named}&set(BANKS))/49 if namefield else None,Label_Denominator=len(recs),Verified_Label_Rate=full/len(recs),Independently_Verified_Financial_Records=0,Explicit_Provenance_Linked_Records=links))
 for r in recs:
  vf=next((f for f in ("Official Source URL","Official Service Source URL","Official Product URL","Source URL") if f in r["values"]),"")
  u=urls(r["values"].get(vf,""));bid=bankid(r)
  SOURCE_CHECKS.append(dict(Requirement=REQ[sh],Worksheet=sh,Excel_Row=r["row"],Record_ID=recordid(r),Bank_ID=bid,Recorded_Verification_Label=r["values"].get(scol),Existing_Source_Value=r["values"].get(vf),Atomic_URL=clean_url(r["values"].get(vf)),Extracted_URLs="; ".join(u),URL_Roles="; ".join(sorted({source_role(x,bid) for x in u})),Explicit_Provenance_IDs="; ".join(evidence[(sh,r["row"])]),Fresh_Claim_Verification="Not performed; source collection/reverification required",Caution="URL syntax/domain is not proof of claim, currentness, local availability or product applicability."))
for bid,b in BANKS.items():
 cov=dict(Bank_ID=bid,Canonical_Bank_Name=b["Official Bank Name"],Recorded_Operating_Status=b["Operating Status"],Candidate_Website=official_candidate(bid),Website_Ownership_Reverified=False)
 for sh in REQ:
  subset=[r for r in SHEETS[sh] if bankid(r)==bid];cov[sh]=len(subset)
  if not subset:
   synthetic=dict(sheet=sh,row=0,values={"Bank ID":bid})
   add(synthetic,"Missing bank-level record","No explicit bank row in this dataset","P1" if sh!="Validation" else "P2","Determine applicability and collect the bank-specific record/evidence; no assumption that every bank offers every product.")
 cov["Current_Focus_Findings"]=sum(f["Bank_ID"]==bid and f["Scope"]=="Current focus" for f in FINDINGS)
 BANK_COVERAGE.append(cov)
 for req in ["D012","D013","D014","D015","D016","D017","D018"]:
  shs=[s for s in REQ if REQ[s]==req];rs=[r for sh in shs for r in SHEETS[sh] if bankid(r)==bid]
  fs=[f for f in FINDINGS if f["Bank_ID"]==bid and f["Requirement"]==req]
  missing=sorted({f["Field"] for f in fs if f["Field"]})
  priority="P0" if "manual" in text(b["Operating Status"]).casefold() else min((f["Priority"] for f in fs),default="P2")
  BANK_REQUIREMENTS.append(dict(Requirement=req,Bank_ID=bid,Bank_Name=b["Official Bank Name"],Existing_Records=len(rs),Existing_Values_References="; ".join(r["sheet"]+"!"+str(r["row"])+":"+recordid(r) for r in rs),Missing_or_Unresolved_Fields="; ".join(missing),Issue_Count=len(fs),Required_Values="Collect applicable bank/product-specific missing disclosures and exact provenance; confirm non-offer/zero with evidence, never infer it.",Priority=priority,Suggested_Bank_Source=official_candidate(bid) or "No verified website recorded; start with regulator identity reference",Suggested_Regulatory_Source=BSP+" ; "+PDIC,Collection_Target={"D012":"Official services/product pages and local branch/channel applicability","D013":"Named loan pages and key fact sheets: amounts, terms, rates, eligibility, documents, collateral, processing fees","D014":"Dated complete product list and individual product disclosures; catalog total remains unknown until enumerated","D015":"Current dated rate sheet: product, currency, tier/term, period and rate basis","D016":"Current tariff/terms: fee name, amount, frequency, conditions and all minimum-balance types","D017":"Record-level source IDs, direct official URLs, exact sections/quotes, reviewer and date context","D018":"Reproduce checks, resolve findings with evidence and log accepted outcomes"}[req],Applicability="Must be established; bank inclusion does not imply every service/product is offered."))
# Updated issue counts and source candidates retain original values without visiting every URL.
for r in RECORDS:r["Finding_Count"]=len(issues[(r["Worksheet"],r["Excel_Row"])])
SOURCES=[dict(Bank_ID="",Bank_Name="BSP regulatory identity reference",URL=BSP,Role="Official portal checked during this audit; not product/rate evidence",Requirement="D012-D018",Fresh_Page_Check="2026-11-28; portal only"),dict(Bank_ID="",Bank_Name="PDIC insurance directory reference",URL=PDIC,Role="Official assistance page checked; points to insured-bank listing, not service/rate facts",Requirement="D012-D018",Fresh_Page_Check="2026-11-28; portal only")]
for bid,b in BANKS.items():
 SOURCES.append(dict(Bank_ID=bid,Bank_Name=b["Official Bank Name"],URL=official_candidate(bid) or BSP,Role="Candidate website copied from master; independently verify ownership/current operation before collection" if official_candidate(bid) else "No bank website recorded; confirm legal entity and obtain official channels through regulator",Requirement="D012-D018",Fresh_Page_Check="Bank-specific page not reverified"))
# Inspect exact all-sheet values across copies without resaving any original.
VARIANTS=[]
baseline=json.loads((OUT/"SOURCE_INTEGRITY_BASELINE.json").read_text())
for relative,meta in baseline.items():
 if relative=="audit_context":continue
 p=ROOT/relative
 variant=dict(Source_Path=relative,Bytes=meta["bytes"],SHA256=meta["sha256"],Role="Primary" if relative=="datasets/E_Services & products.xlsx" else "Bank master reference" if "B_Bank" in relative else "Workbook comparison copy")
 if "E_Services" in relative:
  other=load_workbook(p,read_only=True,data_only=False)
  diffs=0
  for sh in other.sheetnames:
   raw=list(other[sh].values)
   if sh not in SHEETS:diffs+=1;continue
   headers=[str(v or "") for v in raw[0]]
   rows=[dict(zip(headers,r)) for r in raw[1:] if any(v is not None for v in r)]
   diffs+=sum(a!=b["values"] for a,b in zip(rows,SHEETS[sh]))+abs(len(rows)-len(SHEETS[sh]))
  variant["Different_Data_Rows"]=diffs;variant["Worksheet_Count"]=len(other.sheetnames);other.close()
 else:
  other=load_workbook(p,read_only=True,data_only=False);raw=list(other["Bank Master"].values);h=list(raw[0])
  current={r[0]:dict(zip(h,r)) for r in raw[1:] if r[0]}
  variant["Canonical_Master_Differences"]=sum(current.get(k)!=v for k,v in BANKS.items())+len(set(current)-set(BANKS));other.close()
 VARIANTS.append(variant)
RESULT=dict(asof=str(ASOF),banks=BANKS,sheets={s:len(r) for s,r in SHEETS.items()},profiles=PROFILES,metrics=METRICS,field_metrics=FIELD_METRICS,bank_coverage=BANK_COVERAGE,bank_requirements=BANK_REQUIREMENTS,findings=FINDINGS,records=RECORDS,mappings=MAPPINGS,links=LINKS,source_checks=SOURCE_CHECKS,numeric=NUMERIC,duplicates=DUPLICATES,conflicts=CONFLICTS,claims=CLAIMS,sources=SOURCES,variants=VARIANTS,lineage=LINEAGE,service_changes=SERVICE_CHANGES,loan_coverage=LOAN_COVERAGE,original_validation=[dict(Excel_Row=x["row"],**x["values"]) for x in SHEETS["Validation"]])
from render_audit import render
render(ROOT,OUT,BACKUP,RESULT)
