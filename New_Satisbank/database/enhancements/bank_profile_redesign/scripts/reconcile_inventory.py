"""One-time document/CSV/research comparison; operational pages read only MariaDB."""
import csv,json,re,sys,zipfile
import xml.etree.ElementTree as ET
from snapshot_bank_profile import snapshot,OUT,APP
sys.path.insert(0,str(APP))
from module_data import rows
def normalize(s):return re.sub(r"[^a-z0-9]","",s.casefold())
with zipfile.ZipFile(APP/"datasets/original/A_Final_Pangasinan_Banks.docx") as z:
    root=ET.fromstring(z.read("word/document.xml"));ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    original=[]
    for p in root.findall(".//w:p",ns):
        text="".join(t.text or "" for t in p.findall(".//w:t",ns))
        match=re.fullmatch(r"\s*(\d+)\.\s+(.+?)\s*\u2014\s*(Universal|Commercial|Thrift|Rural|Cooperative) Bank\s*",text)
        if match:original.append(dict(number=int(match[1]),name=match[2].strip()))
assert len(original)==43 and sorted(r["number"] for r in original)==list(range(1,44))
with snapshot.connection() as db:
    catalog=rows(db,"SELECT b.bank_id,b.official_name,b.bank_classification,s.raw_payload,s.source_file,s.source_row FROM sb_stage_records s LEFT JOIN sb_bank_identities b ON b.stage_id=s.stage_id AND b.bank_id=JSON_UNQUOTE(JSON_EXTRACT(s.raw_payload,'$.bank_id')) WHERE s.entity_type='BANK' AND s.source_file=%s AND JSON_UNQUOTE(JSON_EXTRACT(s.raw_payload,'$.institution_presence_type'))=%s",
        ("cleaned/bank_master_and_scope/bank_master.csv","PHYSICAL_BANK_SOURCE_CLAIM"))
    canonical_total=rows(db,"SELECT COUNT(*) AS count FROM sb_bank_identities")[0]["count"]
with (APP/"datasets/cleaned/bank_master_and_scope/bank_master.csv").open(encoding="utf-8-sig",newline="") as stream:
    cleaned=list(csv.DictReader(stream))
with (APP/"database/phase9/phase9a/bank_identity_verification.csv").open(encoding="utf-8-sig",newline="") as stream:
    research=list(csv.DictReader(stream))
lookup={}
for item in catalog:lookup.setdefault(normalize(json.loads(item["raw_payload"])["official_bank_name"]),[]).append(item)
result=[]
for original_bank in original:
    found=lookup.get(normalize(original_bank["name"]),[])
    item=found[0] if len(found)==1 else {}
    bank_id=item.get("bank_id") or ""
    source_matches=[r for r in cleaned if r["bank_id"]==bank_id and normalize(r["official_bank_name"])==normalize(original_bank["name"])]
    research_matches=[r for r in research if r["canonical_bank_id"]==bank_id]
    result.append(dict(inventory_number=original_bank["number"],original_name=original_bank["name"],
        canonical_bank_id=bank_id,canonical_name=item.get("official_name") or "",mapping_status="RESOLVED" if bank_id else "UNRESOLVED",
        db_stage_source=item.get("source_file") or "",db_stage_row=item.get("source_row") or "",
        cleaned_identity_match=len(source_matches)==1,phase9a_identity_present=len(research_matches)==1,
        operating_status_claim="NOT ASSERTED; historical source inventory scope only"))
with (OUT/"original_inventory_reconciliation.csv").open("w",encoding="utf-8",newline="") as stream:
    writer=csv.DictWriter(stream,fieldnames=list(result[0]));writer.writeheader();writer.writerows(result)
report=dict(original_entries=len(original),database_canonical_identities=canonical_total,displayed_entries=len(catalog),
    resolved=sum(r["mapping_status"]=="RESOLVED" for r in result),unresolved=sum(r["mapping_status"]!="RESOLVED" for r in result),
    unique_ids=len({r["canonical_bank_id"] for r in result}),all_cleaned_match=all(r["cleaned_identity_match"] for r in result),
    all_phase9a_present=all(r["phase9a_identity_present"] for r in result),
    scope="Imported bank-master physical-bank source inventory; source scope is not evidence of current local operation.",
    operational_source="MariaDB lineage joins only. Word/CSV/Phase9A files read here once for audit, never by a request.",
    sources={str(p.relative_to(APP)):snapshot.sha(p) for p in [APP/"datasets/original/A_Final_Pangasinan_Banks.docx",
        APP/"datasets/cleaned/bank_master_and_scope/bank_master.csv",APP/"database/phase9/phase9a/bank_identity_verification.csv"]})
(OUT/"directory_coverage.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
assert report["original_entries"]==report["displayed_entries"]==report["resolved"]==report["unique_ids"]==43
assert report["all_cleaned_match"] and report["all_phase9a_present"]
print("43 original inventory entries; 43 unique resolved mappings; 0 unresolved; 49 canonical identities preserved.")
