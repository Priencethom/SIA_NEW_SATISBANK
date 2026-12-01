"""Essential MariaDB + actual browser checks. Data-changing tests use a restored isolated DB."""
import json,os,sys,time,traceback,secrets
from pathlib import Path
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/dataset_integration';sys.path.insert(0,str(APP));sys.path.insert(0,str(APP/'database/stage01_consolidated_release/scripts'))
from integrate_datasets import integrate
import final_release_support as support
support.PRIVATE=APP/'.local-backups/dataset_integration'
from stage1_common import read,write,sha,fingerprint,query,scalar,connect
import app as application
from academic_data import responses,measurements,banks,summary,branch_directory,secondary,published_products,published_rates
from recommendation_engine import recommend,evidence_valid
RESULTS=[]
def check(name,ok,detail=None):
 RESULTS.append({'test':name,'status':'PASS' if ok else 'FAIL','detail':detail})
 if not ok:raise AssertionError(name)
def post(client,path,data):
 client.get(path)
 with client.session_transaction() as s:token=s['csrf_token']
 return client.post(path,data={'csrf_token':token,**data})
def scores(user):
 with application.app.test_request_context('/recommendations'),application.get_db_connection() as c:return recommend(c,user)
def main(browser_check=True):
 app=application.app;app.config.update(TESTING=True,ACADEMIC_DEMO_MODE=True)
 selected=read(OUT/'CHECKPOINT_REFERENCE.json');path=APP/selected['baseline_file'];prior_database=application.DB_CONFIG['database']
 try:
  with support.restored_checkpoint(path) as database,connect(database) as c:
   baseline=fingerprint(c);c.rollback()
   check('Protected pre-integration checkpoint restores46objects',len(baseline)==46)
   result=integrate(c,False);check('Full dry-run rolls back every original fingerprint',fingerprint(c)==baseline);c.rollback()
   result=integrate(c,True);applied=fingerprint(c);c.rollback()
   repeat=integrate(c,True);check('Repeated import is duplicate-free and preserves all fingerprints',fingerprint(c)==applied and all(r['inserted']==0 for r in repeat['datasets'].values()));c.rollback()
   check('All97foreign keys pass;canonical tables preserved',result['foreign_keys_checked']==97 and result['protected_records_unchanged'])
   application.DB_CONFIG['database']=database
   with app.test_request_context('/dashboard'),application.get_db_connection() as db:
    raw=responses(db);metrics=measurements(db);overview=summary(metrics,banks(db));branches=branch_directory(db)
    check('Only latest500respondents active;350existing150prospective',len(raw)==500 and sum(r['client_status']=='Existing' for r in raw)==350)
    check('CS08core cohort345;digital cohort247',overview['cards'][0]['count']==345 and overview['cards'][3]['count']==247)
    check('34rank-eligible banks;exact tie retained',sum(r['dimension']=='overall_satisfaction' and r['rank_eligible'] for r in metrics)==34 and [(r['bank_id'],r['rank']) for r in overview['top_banks'][:2]]==[('SB-023',1),('SB-029',1)])
    check('All109branches;50suppliedpins;59address-only',len(branches)==109 and sum(r['demo_pin'] for r in branches)==50 and sum(r['latitude'] is None for r in branches)==59)
    check('81officialsecondaryobservationsseparatefromratings',len(secondary(db))==81 and all(r.get('data_origin')=='SYNTHETIC_DEMO' for r in metrics))
    check('Published42mappedproductsand5rates;no inventedverification',len(published_products(db))==42 and len(published_rates(db))==5 and not any(evidence_valid(r,'RATE_TERMS',__import__('datetime').date.today()) for r in published_rates(db)))
   with app.test_client() as client:
    check('Registration and login pages load',client.get('/register').status_code==200 and client.get('/login').status_code==200)
    check('MissingCSRFrefused',client.post('/guest').status_code==400)
    password='Isolated-test-Password123!';email='dataset-test-'+secrets.token_hex(6)+'@example.invalid'
    response=post(client,'/register',{'full_name':'Isolated Dataset Tester','address':'Fictional test address','email':email,'password':password,'confirm_password':password,'terms':'on'})
    check('Isolatedregistrationredirectstosurvey',response.status_code==302 and response.location.endswith('/survey'))
    from onboarding import load_catalog,ACCESS
    with application.get_db_connection() as db:catalog=load_catalog(db)
    answers={'intent':'save','client_type':'existing','current_banks':['SB-023'],'services':['SVC_SAVINGS'],'preferences':[next(iter(catalog.priorities))],'service_quality':'5','trust_security':'2','digital_banking':'1','accessibility':[ACCESS[0]]}
    response=post(client,'/survey',answers)
    check('Onboardingsavesactualaccountpreferences',response.status_code==302 and response.location.endswith('/dashboard'))
    with client.session_transaction() as s:user=s['user_id']
    result=scores(user);check('Personalizeddemorecommendationsavailable',result['state']=='available' and bool(result['results']),{'recommendations':len(result['results'])})
    before={r['bank_id']:str(r['score']) for r in result['evaluated']}
    check('Unverifiedfinancialcriteriahavenonumericalmatches',all(c['value'] is None for r in result['evaluated'] for c in r['criteria'] if c['kind']=='financial'))
    response=post(client,'/survey',{**answers,'service_quality':'1','trust_security':'1','digital_banking':'5'})
    updated=scores(user);check('Changingimportanceweightschangesrecommendations',response.status_code==302 and before!={r['bank_id']:str(r['score']) for r in updated['evaluated']})
    for url in ['/dashboard','/comparison?bank=SB-023&bank=SB-007','/comparison?bank=SB-023&bank=SB-007&bank=SB-029&service=SVC_SAVINGS','/analytics','/analytics?bank=SB-023&service=SVC_SAVINGS&respondent=Existing','/analytics?classification=secondary&source=bsp','/recommendations','/bank-profile?bank=SB-023','/bank-profile?bank=SB-047','/nearby-banks','/nearby-banks?mode=manual&locality=LGU-25','/save-banks','/profile','/how-it-works']:
     r=client.get(url);check('Serverpage '+url,r.status_code==200,{'bytes':len(r.data)})
    r=client.get('/analytics?classification=verified&source=survey')
    check('Verifiedresearchviewdoesnotleaksyntheticratings',r.status_code==200 and b'345 valid observations' not in r.data and b'500</strong>' not in r.data)
    check('Invalidcanonicalfilterrefused',client.get('/comparison?bank=INVALID&bank=SB-023').status_code==400)
    r=post(client,'/recommendations',{'action':'save','bank':'SB-023'});check('Savebankworksforisolatedaccount',r.status_code==302)
    r=post(client,'/comparison',{'comparison_action':'save','bank':['SB-023','SB-007'],'comparison_name':'Isolated dataset comparison','service':'SVC_SAVINGS'});check('Savecomparisonworks',r.status_code==302)
    post(client,'/comparison',{'comparison_action':'save','bank':['SB-007','SB-023'],'comparison_name':'Same isolated comparison','service':'SVC_SAVINGS'})
    with application.get_db_connection() as db:check('Repeatedcomparisoncreatesonedistinctsavedrecord',scalar(db,'SELECT COUNT(*) FROM sb_saved_comparisons WHERE user_id=%s',(user,))==1)
    r=post(client,'/profile',{'profile_action':'edit_profile','full_name':'Updated Isolated Tester','address':'Updated fictional address','email':email});check('Editprofileworks',r.status_code==302)
    r=post(client,'/profile',{'profile_action':'change_password','current_password':password,'new_password':password+'X','confirm_new_password':password+'X'});check('Changepasswordworks',r.status_code==302)
    client.get('/logout');r=post(client,'/login',{'email':email,'password':password+'X'});check('Loginwithchangedpasswordworks',r.status_code==302)
    if browser_check:run_browser(app,client)
    r=post(client,'/save-banks',{'kind':'bank','record':'SB-023','action':'remove','confirm':'yes','tab':'banks'});check('Removebankworks',r.status_code==302)
   app.config['ACADEMIC_DEMO_MODE']=False
   with app.test_request_context('/dashboard'),application.get_db_connection() as db:
    import module_data
    check('Verifiedmodeevidencegatesremainintact',not module_data.satisfaction(db) and not module_data.recommendation_rows(db,'sb_public_banks'))
   app.config['ACADEMIC_DEMO_MODE']=True
  application.DB_CONFIG['database']=prior_database
  with connect() as live:
   current=fingerprint(live);live.rollback()
  protected=['users','user_preferences','sb_saved_banks','sb_saved_comparisons','sb_bank_identities','sb_localities','sb_service_categories','sb_source_evidence','sb_operational_banks','sb_operational_profiles','sb_operational_products','sb_operational_services','sb_operational_rates','sb_operational_fees']
  check('Liveoriginalusersandoperationaldataunchanged',all(current[t]==read(path)['objects'][t] for t in protected))
 except Exception as e:
  RESULTS.append({'test':'Unexpected test failure','status':'FAIL','detail':{'type':type(e).__name__,'message':str(e)[:160],'frames':[(Path(f.filename).name,f.lineno,f.name) for f in traceback.extract_tb(e.__traceback__)]}})
 finally:application.DB_CONFIG['database']=prior_database
 result={'passed':sum(r['status']=='PASS' for r in RESULTS),'failed':sum(r['status']=='FAIL' for r in RESULTS),'results':RESULTS,'data_modification_tests':'RESTORED_ISOLATED_DATABASE','browser_requested':browser_check}
 write(OUT/'FUNCTIONALITY_TEST_RESULTS.json',result);print(json.dumps(result))
 if result['failed']:raise SystemExit(1)

def wait(js,code,seconds=10):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  if js(code):return True
  time.sleep(.1)
 return False

def run_browser(app,client):
 sys.path.insert(0,str(APP/'database/enhancements/nearby_banks_redesign/scripts'))
 from browser_driver import browser
 with browser(app,client,online=True) as (command,js,nav):
  command('Page.enable')
  command('Page.addScriptToEvaluateOnNewDocument',source="window.integrationErrors=[];addEventListener('error',e=>{if(e.message)integrationErrors.push(e.message)});addEventListener('unhandledrejection',e=>integrationErrors.push(String(e.reason)))")
  for url,selector in [('/dashboard','.dash-rating-number'),('/comparison?bank=SB-023&bank=SB-007&service=SVC_SAVINGS','[data-satisfaction-cell]'),('/analytics','[data-analytics]'),('/recommendations','[data-recommendations]'),('/bank-profile?bank=SB-023','[data-bp-rating]'),('/profile','body'),('/save-banks','body'),('/how-it-works','#how-active-demo')]:
   nav(url);check('Browserpage '+url,js('!document.body.innerText.includes("Internal Server Error") && document.querySelector(".academic-data-notice")!==null'))
   check('NoJavaScriptexception '+url,js('integrationErrors.length===0'),js('integrationErrors'))
  nav('/analytics');js("document.querySelector('#analytics-bank').value='SB-023';document.querySelector('#analytics-bank').dispatchEvent(new Event('change',{bubbles:true}));document.querySelector('[data-analytics-filters]').requestSubmit()")
  check('BrowseranalyticsAJAXfilterupdatesresults',wait(js,"location.search.includes('bank=SB-023') && document.querySelector('[data-analytics-results]').getAttribute('aria-busy')==='false'"))
  nav('/nearby-banks');check('Leafletinitializeswith50actualsuppliedmarkers',wait(js,"document.querySelectorAll('.nb-branch-marker').length===50"),js("document.querySelectorAll('.nb-branch-marker').length"))
  check('Browserdirectoryshows109branchesincludingaddress-only',js("document.querySelectorAll('[data-nb-branch-list] [data-nb-branch]').length===109"))
  check('OSMattributionretained',js("!!document.querySelector('.leaflet-control-attribution a[href*=openstreetmap]')"))
  command('Browser.grantPermissions',permissions=['geolocation'],origin=js('location.origin'));command('Emulation.setGeolocationOverride',latitude=16.02,longitude=120.23,accuracy=20)
  js("document.querySelector('[data-nb-detect]').click()")
  check('BrowsergeolocationandHaversinedistanceswork',wait(js,"document.querySelector('[data-nb-location-status-title]').textContent==='Location Detected' && document.querySelector('[data-nb-sort-label]').textContent==='Nearest First'"))
  check('Address-onlybranchesretaindistanceunavailable',js("[...document.querySelectorAll('[data-nb-distance]')].filter(n=>n.textContent.includes('location not mapped')).length===59"))
  nav('/nearby-banks');js("Object.defineProperty(navigator,'geolocation',{configurable:true,value:{getCurrentPosition:(success,failure)=>failure({code:1})}});document.querySelector('[data-nb-detect]').click()")
  check('Browserlocationdenialhandledwithoutservercoordinates',wait(js,"document.querySelector('[data-nb-location-status-title]').textContent==='Location Access Denied'"))
  nav('/nearby-banks?mode=manual&locality=LGU-25');check('Browsermunicipalityfilterworks',js("[...document.querySelectorAll('[data-nb-branch-list] .nb-locality')].every(n=>n.textContent==='Lingayen') && document.querySelectorAll('[data-nb-branch-list] .nb-locality').length>0"))
  for width,height in [(1366,768),(390,844)]:
   command('Emulation.setDeviceMetricsOverride',width=width,height=height,deviceScaleFactor=1,mobile=width<600)
   for url in ['/dashboard','/comparison?bank=SB-023&bank=SB-007','/analytics','/bank-profile?bank=SB-023','/nearby-banks','/recommendations']:
    nav(url);check('Responsive '+str(width)+' '+url,js('document.documentElement.scrollWidth<=innerWidth+2 && integrationErrors.length===0'))
  write(OUT/'BROWSER_TEST_ENVIRONMENT.json',{'browser':js('navigator.userAgent'),'viewports':[1366,390],'actual_MariaDB_data':True,'schema_scope':'ISOLATED','geolocation':'GRANTED_AND_DENIED_TESTED'})
if __name__=='__main__':main('--no-browser' not in sys.argv)
