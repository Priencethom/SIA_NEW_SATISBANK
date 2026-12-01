"""Rerun unchanged Phase 10 checks; route new result files to Phase 10A only."""
import csv,importlib.util,json,sys,traceback
from pathlib import Path
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/services_products_phase10a'
P10=APP/'database/services_products_phase10'
sys.path.insert(0,str(P10/'scripts'));sys.path.insert(0,str(APP/'database/services_products_phase09/scripts'))
spec=importlib.util.spec_from_file_location('relevant_phase10_checks',P10/'scripts/validate_phase10.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
original=module.write
def redirected(path,value):
 path=Path(path)
 if path.is_relative_to(P10):path=OUT/'validation/relevant_phase10'/path.relative_to(P10)
 if not path.is_relative_to(OUT):raise RuntimeError('Prior phase output blocked')
 original(path,value)
module.write=redirected
try:module.audit();module.gates();module.workbooks();module.native();module.final_integrity()
except Exception as e:module.RESULTS.append({'check':'Unexpected rerun error','result':'FAIL','detail':{'type':type(e).__name__,'frames':[(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(e.__traceback__)]}})
results={'passed':sum(r['result']=='PASS' for r in module.RESULTS),'failed':sum(r['result']=='FAIL' for r in module.RESULTS),'results':module.RESULTS,'PriorPhaseFilesChanged':False}
target=OUT/'validation/relevant_phase10/AUTOMATED_TEST_RESULTS.json';original(target,results)
print(json.dumps({k:v for k,v in results.items() if k!='results'}),flush=True)
if results['failed']:raise SystemExit(1)
