import csv, sqlite3, json
from pathlib import Path
from stage_cs10 import ROOT,SCHEMA,VIEWS,stage,read_data,table
checks=[]
def ck(name,ok,detail=''):checks.append({'check':name,'status':'PASS' if ok else 'FAIL','detail':str(detail)})
c=sqlite3.connect(':memory:');c.execute('PRAGMA foreign_keys=ON');counts=stage(c,'sqlite')
for s in SCHEMA:
 n=c.execute('SELECT COUNT(*) FROM '+table(s['name'])).fetchone()[0];ck(s['name']+' staged row count',n==s['rows'],n)
ck('all staged foreign keys valid',not c.execute('PRAGMA foreign_key_check').fetchall());ck('SQLite integrity',c.execute('PRAGMA integrity_check').fetchone()[0]=='ok')
for v,n in [('cs10_demo_bank_profile',49),('cs10_demo_rankings',34),('cs10_official_context',81),('cs10_demo_existing_satisfaction',345),('cs10_demo_reviews',392),('cs10_demo_preferences',500)]:
 actual=c.execute('SELECT COUNT(*) FROM '+v).fetchone()[0];ck(v+' view count',actual==n,actual)
ck('all 49 demo banks accessible',c.execute('SELECT COUNT(DISTINCT bank_id) FROM cs10_demo_bank_profile').fetchone()[0]==49)
ck('comparison query supports selected IDs',c.execute("SELECT COUNT(*) FROM cs10_demo_bank_profile WHERE bank_id IN ('SB-007','SB-024')").fetchone()[0]==2)
ck('prospective excluded from satisfaction',c.execute("SELECT COUNT(*) FROM cs10_demo_existing_satisfaction WHERE client_status<>'Existing'").fetchone()[0]==0)
ck('no operational recommendation data',c.execute('SELECT SUM(recommendation_eligible) FROM cs10_bank_rankings').fetchone()[0]==0 and c.execute('SELECT SUM(recommendation_eligible) FROM cs10_official_context').fetchone()[0]==0)
ck('secondary facts not joinable as customer banks',not any(x['name']=='bank_id' for s in SCHEMA if s['name']=='bsp_secondary_data' for x in s['fields']))
ck('unverified records absent from stage',all('unverified' not in s['name'] and 'verified_bank' not in s['name'] for s in SCHEMA))
# exercise rollback and FK rejection inside temporary transactions
before=c.execute('SELECT COUNT(*) FROM cs10_respondent_service_links').fetchone()[0]
try:
 c.execute('BEGIN');c.execute("INSERT INTO cs10_respondent_service_links VALUES ('INVALID','SVC-01','Savings accounts','PREFERRED','SYNTHETIC_DEMO')");c.commit();ok=False
except sqlite3.IntegrityError:c.rollback();ok=True
ck('invalid respondent FK rejected',ok);ck('rollback preserves links',c.execute('SELECT COUNT(*) FROM cs10_respondent_service_links').fetchone()[0]==before)
try:stage(c,'sqlite');ok=False
except RuntimeError:ok=True
ck('second import blocked (no duplication)',ok);ck('second attempt preserves survey rows',c.execute('SELECT COUNT(*) FROM cs10_synthetic_customer_survey_responses').fetchone()[0]==500)
# run destructive-looking change only inside rollback on in-memory DB
c.execute('BEGIN');c.execute('DELETE FROM cs10_bank_rankings');c.rollback();ck('transaction rollback restores ranks',c.execute('SELECT COUNT(*) FROM cs10_bank_rankings').fetchone()[0]==34)
# verify staged NULL remains unknown, not zero
ck('missing digital ratings remain NULL',c.execute('SELECT COUNT(*) FROM cs10_customer_satisfaction_metrics WHERE digital_banking_score IS NULL').fetchone()[0]>0)
c.close()
with (ROOT/'validation/staging_checks.csv').open('w',encoding='utf8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['check','status','detail']);w.writeheader();w.writerows(checks)
print(json.dumps({'pass':sum(x['status']=='PASS' for x in checks),'fail':sum(x['status']=='FAIL' for x in checks),'rows':sum(counts.values())}));assert all(x['status']=='PASS' for x in checks)
