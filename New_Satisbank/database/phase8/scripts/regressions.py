"""Load earlier test definitions without editing their files or report directories."""
import os
from pathlib import Path
import sys
import types

APP=Path(__file__).resolve().parents[3]
PHASE=APP/"database/phase8"
sys.path.insert(0,str(APP))
sys.path.append(str(APP/"database/phase7/scripts"))

def load(name,path,replacements=()):
    source=(APP/path).read_text(encoding="utf-8-sig")
    for old,new in replacements:
        source=source.replace(old,new)
    module=types.ModuleType(name)
    # Prior tests compute their output directory from __file__. Route it into Phase 8.
    module.__file__=str(PHASE/"scripts"/(name+".py"))
    sys.modules[name]=module
    exec(compile(source,str(APP/path),"exec"),module.__dict__)
    return module

def suites(database):
    os.environ["SATISBANK_PHASE5_TEST_DB"]=database
    os.environ["SATISBANK_PHASE6_TEST_DB"]=database
    os.environ["SATISBANK_PHASE7_TEST_DB"]=database
    load("phase5_browser","database/phase5/scripts/browser_check.py")
    load("phase6_browser","database/phase6/scripts/browser_check.py",[
        ('result["Coordinate plot"]=js', 'result["Permission granted distance"]=js("Object.defineProperty(navigator,\'geolocation\',{value:{getCurrentPosition:(yes,no)=>yes({coords:{latitude:16.1,longitude:120.2}})},configurable:true});document.getElementById(\'locate-me\').click();document.querySelector(\'[data-distance]\').textContent.includes(\'0.00 km\')")\n                    result["Distance calculation"]=js("Math.abs(distanceKm(0,0,0,1)-111.1949)<.001")\n                    result["Geolocation unavailable"]=js("Object.defineProperty(navigator,\'geolocation\',{value:undefined,configurable:true});document.getElementById(\'locate-me\').click();document.getElementById(\'location-status\').textContent.includes(\'unavailable\')")\n                    result["Coordinate plot"]=js')
    ])
    load("phase7_browser","database/phase7/scripts/browser_check.py")
    fifth=load("phase5_regression","database/phase5/scripts/survey_tests.py",[
        ("satisbank_p5_test_","satisbank_p8_test_"),("from browser_check import run_browser","from phase5_browser import run_browser"),
        ('OUT/"browser_results.json"','OUT/"phase5_browser_results.json"')])
    sixth=load("phase6_regression","database/phase6/scripts/module_tests.py",[
        ("satisbank_p6_test_","satisbank_p8_test_"),("from browser_check import check_modules","from phase6_browser import check_modules"),
        ('PHASE/"validation/browser_results.json"','PHASE/"validation/phase6_browser_results.json"')])
    seventh=load("phase7_regression","database/phase7/scripts/integration_tests.py",[
        ("satisbank_p7_test_","satisbank_p8_test_"),("from browser_check import check_pages","from phase7_browser import check_pages"),
        ('/"validation/browser_results.json"','/"validation/phase7_browser_results.json"')])
    import app
    app.DB_CONFIG["database"]=database
    import engine_tests,test_auth
    return [fifth.SurveyTests,sixth.Modules,seventh.IntegrationScenarios,engine_tests.EngineScenarios,test_auth.AuthIntegration]

