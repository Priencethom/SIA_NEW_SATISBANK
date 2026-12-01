"""Read-only dataset version comparison; never imports application or runs ETL."""
import ast,collections,csv,datetime,hashlib,io,json,os,re,sys,zipfile
from pathlib import Path
import mysql.connector
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/"database/dataset_folder_investigation"
FOLDERS={"current_import_source":ROOT/"datasets/datasets","updated_1":ROOT/"datasets_updated_1","updated_2":ROOT/"datasets_updated_2"}
BASE=ROOT/"database/enhancements/ui_consistency_update/integrity_before.json"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def config():
 node=next(n.value for n in ast.parse((ROOT/"app.py").read_bytes()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="DB_CONFIG" for t in n.targets))
 def val(n):
  if isinstance(n,ast.Constant):return n.value
  return os.environ.get(val(n.args[0]),val(n.args[1]))
 return {val(k):val(v) for k,v in zip(node.keys,node.values)}
def rowkey(row):return tuple("" if v is None else str(v) for v in row)
def kind(v):
 if v is None or str(v).strip()=="":return "empty"
 if isinstance(v,bool):return "boolean"
 if isinstance(v,(datetime.date,datetime.datetime)):return "date/time"
 if isinstance(v,int) or re.fullmatch(r"0|-?[1-9]\d*",str(v)):return "integer-like"
 if isinstance(v,float) or re.fullmatch(r"-?\d+\.\d+",str(v)):return "decimal-like"
 return "text"
cache={};counters={};tables=[];files=[];errors=[]
def tabular(path,filehash):
 if filehash in cache:return cache[filehash]
 result=[]
 try:
  if path.suffix.lower()==".csv":
   raw=path.read_bytes()
   try:text=raw.decode("utf-8-sig");encoding="UTF-8"
   except UnicodeDecodeError:text=raw.decode("cp1252");encoding="Windows-1252 fallback"
   rows=list(csv.reader(io.StringIO(text,newline="")))
   sources=[("CSV",rows,encoding)]
  elif path.suffix.lower()==".xlsx" and not path.name.startswith("~$"):
   book=load_workbook(path,read_only=True,data_only=False)
   sources=[(sheet.title,list(sheet.values),"Excel values/formulas; not recalculated") for sheet in book]
   book.close()
  else:return []
  for sheet,rows,encoding in sources:
   nonempty=[tuple(r) for r in rows if any(v is not None and str(v).strip() for v in r)]
   header=list(rowkey(nonempty[0])) if nonempty else []
   data=nonempty[1:]
   count=collections.Counter(rowkey(r) for r in data)
   types=[sorted({kind(r[i]) if i<len(r) else "empty" for r in data}) for i in range(len(header))]
   entry=dict(sheet=sheet,encoding=encoding,headers=header,observed_types=types,records=len(data),columns=len(header),duplicate_records=sum(n-1 for n in count.values() if n>1),duplicate_groups=sum(n>1 for n in count.values()),ragged_rows=sum(len(r)!=len(header) for r in data),duplicate_headers=len(header)-len(set(header)))
   result.append(entry)
   counters[(filehash,sheet)]=count
 except Exception as error:errors.append(dict(path=str(path.relative_to(ROOT)),issue=type(error).__name__+": "+str(error)));return []
 cache[filehash]=result
 return result
snapshots={}
for label,folder in FOLDERS.items():
 current={}
 if not folder.exists():continue
 for p in sorted(folder.rglob("*")):
  if not p.is_file():continue
  relative=p.relative_to(folder).as_posix()
  if "__pycache__" in p.parts or p.name.startswith("~$"):
   files.append(dict(folder=label,path=relative,sha256="",bytes=p.stat().st_size,state="Cache/Office lock file; not a dataset"));continue
  try:filehash=sha(p)
  except (OSError,PermissionError) as e:errors.append(dict(path=str(p.relative_to(ROOT)),issue=type(e).__name__));continue
  current[relative]=dict(sha256=filehash,bytes=p.stat().st_size)
  files.append(dict(folder=label,path=relative,sha256=filehash,bytes=p.stat().st_size,state="Inspected"))
  for table in tabular(p,filehash):tables.append(dict(folder=label,path=relative,sha256=filehash,**table))
 snapshots[label]=current
baseline=json.loads(BASE.read_text(encoding="utf8"))
old={k.split("/",1)[1]:v for k,v in baseline["files"].items() if k.startswith("datasets_Updated/")}
legacy_matches=sum(k in snapshots["updated_1"] and v["sha256"]==snapshots["updated_1"][k]["sha256"] for k,v in old.items() if "__pycache__" not in k)
legacy_cached=sum("__pycache__" in k for k in old)
comparison=[]
one=snapshots["updated_1"];two=snapshots["updated_2"]
for relative in sorted(set(one)|set(two)):
 a=one.get(relative);b=two.get(relative)
 status="Added in updated_2" if a is None else "Missing from updated_2" if b is None else "Unchanged" if a["sha256"]==b["sha256"] else "Modified"
 entries=[t for t in tables if t["folder"] in ("updated_1","updated_2") and t["path"]==relative]
 a_tables={t["sheet"]:t for t in entries if t["folder"]=="updated_1"};b_tables={t["sheet"]:t for t in entries if t["folder"]=="updated_2"}
 sheetdiff=[]
 for sheet in sorted(set(a_tables)|set(b_tables)):
  ta=a_tables.get(sheet);tb=b_tables.get(sheet)
  compatible=bool(ta and tb and ta["headers"]==tb["headers"])
  item=dict(sheet=sheet,records_1=ta["records"] if ta else None,records_2=tb["records"] if tb else None,schema_identical=compatible,headers_1=ta["headers"] if ta else [],headers_2=tb["headers"] if tb else [])
  if compatible:
   ac=counters[(ta["sha256"],sheet)];bc=counters[(tb["sha256"],sheet)]
   item.update(rows_added=sum((bc-ac).values()),rows_removed=sum((ac-bc).values()),shared_rows=sum((ac & bc).values()))
  sheetdiff.append(item)
 comparison.append(dict(path=relative,status=status,sha256_1=a["sha256"] if a else None,sha256_2=b["sha256"] if b else None,tables=sheetdiff))
groups=collections.defaultdict(list)
for f in files:
 if f["sha256"]:groups[f["sha256"]].append(f["folder"]+"/"+f["path"])
duplicates=[dict(sha256=h,files=paths) for h,paths in groups.items() if len(paths)>1]
# Compare public source metadata and import history using only SELECT in a read-only transaction.
db=mysql.connector.connect(**config())
try:
 with db.cursor(dictionary=True) as c:
  c.execute("START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY")
  c.execute("SELECT source_file,source_sha256,source_kind FROM sb_source_files ORDER BY source_file");source_files=c.fetchall()
  c.execute("SELECT dataset_id,source_path,source_sha256,readiness_status,data_class,expected_rows FROM sb_dataset_registry ORDER BY source_path");registry=c.fetchall()
  c.execute("SELECT batch_status,target_layer,COUNT(*) batches,SUM(records_accepted) accepted,SUM(records_rejected) rejected FROM sb_import_batches GROUP BY batch_status,target_layer");batches=c.fetchall()
  table_counts={}
  for table in ["sb_stage_records","sb_stage_bank_evidence","sb_stage_branch_candidates","sb_stage_service_evidence","sb_operational_banks","sb_operational_branches","sb_operational_services","sb_operational_products","sb_operational_rates","sb_operational_fees","sb_operational_profiles","sb_public_banks","sb_confirmed_map_locations"]:
   c.execute("SELECT COUNT(*) n FROM `"+table+"`");table_counts[table]=c.fetchone()["n"]
finally:db.rollback();db.close()
connections=[]
for kind,records,pathfield in [("source file",source_files,"source_file"),("registry",registry,"source_path")]:
 for r in records:
  matches={}
  for label,contents in snapshots.items():matches[label]=[p for p,v in contents.items() if v["sha256"]==r["source_sha256"]]
  connections.append(dict(kind=kind,recorded_path=r[pathfield],recorded_sha256=r["source_sha256"],dataset_id=r.get("dataset_id"),readiness_status=r.get("readiness_status"),data_class=r.get("data_class"),expected_rows=r.get("expected_rows"),matching_files=matches))
# Do not conflate inherited financial/research records with new verified facts.
unstable=[]
for label,contents in snapshots.items():
 folder=FOLDERS[label]
 for relative,meta in contents.items():
  p=folder/relative
  try:now=sha(p)
  except OSError:now=None
  if now!=meta["sha256"]:unstable.append(label+"/"+relative)
summary=dict(date="2026-11-28 Asia/Taipei",former_folder_exists=(ROOT/"datasets_Updated").exists(),former_noncache_files=len(old)-legacy_cached,former_noncache_matches_updated_1=legacy_matches,former_cache_files=legacy_cached,folder_files={k:len(v) for k,v in snapshots.items()},comparison_statuses=dict(collections.Counter(x["status"] for x in comparison)),tabular_tables=len(tables),exact_duplicate_file_groups=len(duplicates),tables_with_internal_duplicates=sum(t["duplicate_records"]>0 for t in tables),duplicate_rows_by_folder={k:sum(t["duplicate_records"] for t in tables if t["folder"]==k) for k in FOLDERS},source_hash_matches={label:sum(bool(x["matching_files"][label]) for x in connections if x["kind"]=="source file") for label in FOLDERS},registry_hash_matches={label:sum(bool(x["matching_files"][label]) for x in connections if x["kind"]=="registry") for label in FOLDERS},source_records=len(source_files),registry_records=len(registry),table_counts=table_counts,import_batches=batches,unstable_files=unstable,read_limits=errors)
OUT.mkdir(parents=True,exist_ok=True)
def writecsv(name,rows,columns):
 with (OUT/name).open("w",newline="",encoding="utf8") as f:
  writer=csv.DictWriter(f,fieldnames=columns);writer.writeheader()
  for row in rows:writer.writerow({k:json.dumps(v,ensure_ascii=True,default=str) if isinstance(v,(dict,list)) else v for k,v in row.items()})
writecsv("FILE_INVENTORY.csv",files,["folder","path","sha256","bytes","state"])
writecsv("TABULAR_SCHEMA_AND_COUNTS.csv",tables,["folder","path","sha256","sheet","encoding","headers","observed_types","records","columns","duplicate_records","duplicate_groups","ragged_rows","duplicate_headers"])
writecsv("FILE_DIFFERENCES.csv",comparison,["path","status","sha256_1","sha256_2","tables"])
writecsv("EXACT_DUPLICATE_FILES.csv",duplicates,["sha256","files"])
writecsv("DATABASE_SOURCE_CONNECTIONS.csv",connections,["kind","recorded_path","recorded_sha256","dataset_id","readiness_status","data_class","expected_rows","matching_files"])
(OUT/"comparison_summary.json").write_text(json.dumps(summary,indent=2,default=str),encoding="utf8")
print(json.dumps(summary,indent=2,default=str))
