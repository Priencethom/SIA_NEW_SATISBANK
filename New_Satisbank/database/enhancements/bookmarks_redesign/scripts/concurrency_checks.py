"""Concurrent real DB duplicate checks, only within an isolated restore."""
import sys,json,io,unittest
from concurrent.futures import ThreadPoolExecutor
from snapshot_bookmarks import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from fixtures import create
import module_data as data
import comparison_store as store
checks={}
with snapshot.isolated() as name:
    user,_=create(name)
    def bank(_):
        with snapshot.connection(name) as db:data.change_saved_bank(db,user,"SB-001")
    def comparison(i):
        with snapshot.connection(name) as db:return store.save(db,user,["SB-007","SB-009"] if i%2 else ["SB-009","SB-007"],None,"Fictional concurrent "+str(i),with_status=True)
    with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(bank,range(8)))
    with snapshot.connection(name) as db:checks["eight simultaneous bank saves yield one relationship"]=len(data.saved_banks(db,user))==1
    with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(comparison,range(8)))
    checks["eight comparison saves same returned ID"]=len({r[0] for r in results})==1
    checks["exactly one new comparison, seven duplicate outcomes"]=sum(not r[1] for r in results)==1
    with snapshot.connection(name) as db:
        saved=store.list_saved(db,user);checks["one comparison persisted without partial membership"]=len(saved)==1 and len(saved[0]["banks"])==2
        name_index=int(saved[0]["comparison_name"].rsplit(" ",1)[1])
        checks["winning original order/name preserved"]=saved[0]["banks"]==(["SB-007","SB-009"] if name_index%2 else ["SB-009","SB-007"])
result=dict(passed=sum(checks.values()),failed=sum(not x for x in checks.values()),checks=checks,scope="8 parallel calls per operation, 4 workers, disposable test database only.")
(OUT/"validation/concurrency_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Concurrency",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise AssertionError([n for n,v in checks.items() if not v])
import test_template_encoding
stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(test_template_encoding))
(OUT/"validation/encoding_output.txt").write_text(stream.getvalue(),encoding="utf-8")
(OUT/"validation/encoding_results.json").write_text(json.dumps(dict(tests=r.testsRun,passed=r.testsRun-len(r.errors)-len(r.failures),failed=len(r.errors)+len(r.failures)),indent=2),encoding="utf-8")
print("Encoding",r.testsRun,"tests",r.wasSuccessful())
if not r.wasSuccessful():raise SystemExit(1)
