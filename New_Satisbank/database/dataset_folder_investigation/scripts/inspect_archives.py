"""Additional read-only archive, workbook and sentiment split comparison."""
import collections,csv,hashlib,io,json,zipfile
from pathlib import Path
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/"database/dataset_folder_investigation"
archive_rows=[]
for rel in ["original/philippine_fintech_app_statistics/archive.zip","original/world_bank/PHL_2021_FINDEX_v02_M_csv.zip"]:
 with zipfile.ZipFile(ROOT/"datasets_updated_2"/rel) as z:
  for item in z.infolist():
   if not item.filename.lower().endswith(".csv"):continue
   raw=z.read(item);text=raw.decode("utf-8-sig")
   values=list(csv.reader(io.StringIO(text,newline="")));headers=values[0];rows=[tuple(r) for r in values[1:] if any(v.strip() for v in r)]
   count=collections.Counter(rows)
   archive_rows.append(dict(archive=rel,member=item.filename,bytes=item.file_size,sha256=hashlib.sha256(raw).hexdigest(),columns=len(headers),headers=headers,records=len(rows),duplicate_records=sum(n-1 for n in count.values()),ragged_rows=sum(len(r)!=len(headers) for r in rows)))
workbooks=[]
for rel in ["original/B_Bank master & scope.xlsx","original/E_Services & products.xlsx"]:
 a=ROOT/"datasets_updated_1"/rel;b=ROOT/"datasets_updated_2"/rel
 with zipfile.ZipFile(a) as za,zipfile.ZipFile(b) as zb:
  an=set(za.namelist());bn=set(zb.namelist())
  changed=[n for n in sorted(an&bn) if za.read(n)!=zb.read(n)]
  item=dict(path=rel,members_1=len(an),members_2=len(bn),removed_members=sorted(an-bn),added_members=sorted(bn-an),changed_xml_members=changed,charts_1=sum(n.startswith("xl/charts/") and n.endswith(".xml") for n in an),charts_2=sum(n.startswith("xl/charts/") and n.endswith(".xml") for n in bn))
 for data_only,label in [(False,"formula_and_typed_value_differences"),(True,"cached_value_differences")]:
  def cells(p):
   w=load_workbook(p,read_only=True,data_only=data_only)
   result={}
   for sheet in w:
    for row in sheet:
     for cell in row:
      if cell.value is not None:result[(sheet.title,cell.coordinate)]=(cell.data_type,type(cell.value).__name__,repr(cell.value))
   w.close();return result
  ca=cells(a);cb=cells(b)
  item[label]=sum(ca.get(k)!=cb.get(k) for k in set(ca)|set(cb))
 workbooks.append(item)
def reviews(relative):
 with (ROOT/"datasets_updated_2"/relative).open(encoding="utf-8-sig",newline="") as f:
  r=csv.DictReader(f);fields=r.fieldnames;rows=list(r)
 text=next((k for k in fields if k.casefold() in ("review","text")),None)
 label=next((k for k in fields if k.casefold()=="label"),None)
 return set((row[text],row[label]) for row in rows) if text and label else None
train=reviews("original/firecs/FiReCS_train_set.csv");test=reviews("original/firecs/FiReCS_test_set.csv")
clean_train=reviews("cleaned/sentiment_training/firecs_train.csv");clean_test=reviews("cleaned/sentiment_training/firecs_test.csv")
split=dict(raw_train_test_exact_pair_overlap=len(train&test) if train is not None and test is not None else None,cleaned_train_test_exact_pair_overlap=len(clean_train&clean_test) if clean_train is not None and clean_test is not None else None,method="Exact text plus label only; no near-duplicate, model, licensing or banking-domain validation.")
with (OUT/"ARCHIVE_TABLE_COUNTS.csv").open("w",newline="",encoding="utf8") as f:
 writer=csv.DictWriter(f,fieldnames=list(archive_rows[0]));writer.writeheader()
 for row in archive_rows:writer.writerow({k:json.dumps(v) if isinstance(v,list) else v for k,v in row.items()})
(OUT/"WORKBOOK_DIFFERENCES.json").write_text(json.dumps(workbooks,indent=2),encoding="utf8")
(OUT/"SENTIMENT_DUPLICATE_CHECKS.json").write_text(json.dumps(split,indent=2),encoding="utf8")
print(json.dumps(dict(archive_csv_tables=len(archive_rows),archive_records={rel:sum(x["records"] for x in archive_rows if x["archive"]==rel) for rel in set(x["archive"] for x in archive_rows)},workbooks=workbooks,sentiment=split),indent=2))
