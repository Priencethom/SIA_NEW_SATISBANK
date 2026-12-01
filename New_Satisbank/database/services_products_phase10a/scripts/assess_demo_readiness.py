"""Read-only feasibility check of existing demo/secondary/branch sources. No mode activation."""
import json,sys
from pathlib import Path
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/services_products_phase10a'
sys.path.insert(0,str(APP/'database/services_products_phase09/scripts'));sys.path.insert(0,str(APP))
from common import connect,readonly,query,write,fingerprint
import module_data
def main():
 results=[]
 def check(name,ok):results.append({'check':name,'result':'PASS' if ok else 'FAIL'})
 with connect() as c:
  readonly(c);before=fingerprint(c)
  demo=module_data.demo_analytics(c);bank=module_data.demo_analytics(c,bank='SB-047')
  no_service=module_data.demo_analytics(c,service='SVC_SAVINGS');no_year=module_data.demo_analytics(c,year=2026)
  actual=module_data.satisfaction(c);locations=module_data.confirmed_locations(c)
  labels={n:query(c,'SELECT data_label,data_class,COUNT(*) FROM '+n+' GROUP BY data_label,data_class') for n in ['sb_demo_responses','sb_demo_metrics','sb_demo_reviews']}
  dimension_checks=query(c,'SELECT COUNT(*),SUM(service_quality IS NULL OR trust_security IS NULL OR digital_banking IS NULL OR loyalty IS NULL),MIN(service_quality),MAX(service_quality),MIN(trust_security),MAX(trust_security),MIN(digital_banking),MAX(digital_banking),MIN(loyalty),MAX(loyalty) FROM sb_demo_metrics')[0]
  check('Synthetic records explicitly labelled DEMO ONLY and SYNTHETIC',all(all(row[0]=='DEMO ONLY' and row[1]=='SYNTHETIC' for row in rs) for rs in labels.values()))
  check('Existing demo analytics yields stored aggregates',bool(demo['metrics']) and bool(demo['distribution']))
  check('Existing demo bank filter yields scoped results',bool(bank['metrics']) and bank['metrics'][0]['respondents']>0)
  check('Unsupported demo service filter returns explanatory empty results',not no_service['metrics'] and bool(no_service['notice']))
  check('Unsupported demo year filter returns explanatory empty results',not no_year['metrics'] and bool(no_year['notice']))
  check('Synthetic metrics do not enter verified satisfaction reader',not actual)
  check('Unverified branch addresses do not become confirmed map points',not locations)
  check('Synthetic nonmissing dimensions stay within1to5 and missingness is explicitly measured',dimension_checks[0]==150 and int(dimension_checks[1])==55 and all(1<=float(x)<=5 for x in dimension_checks[2:]))
  check('Read-only mode-feasibility probe preserves every live object',fingerprint(c)==before)
  c.rollback()
 write(OUT/'validation/ACADEMIC_MODE_FEASIBILITY.json',{'labels':labels,'demo_aggregate_group_count':len(demo['metrics']),'demo_distribution_groups':len(demo['distribution']),'demo_sentiment_groups':len(demo['sentiment']),'verified_satisfaction_records':len(actual),'confirmed_map_points':len(locations),'metric_range_checks':dimension_checks,'mode_implemented':False,'mode_activated':False,'results':results,'passed':sum(r['result']=='PASS' for r in results),'failed':sum(r['result']=='FAIL' for r in results)})
 print(json.dumps({'passed':sum(r['result']=='PASS' for r in results),'failed':sum(r['result']=='FAIL' for r in results),'modeActivated':False}))
 if any(r['result']=='FAIL' for r in results):raise SystemExit(1)
if __name__=='__main__':main()
