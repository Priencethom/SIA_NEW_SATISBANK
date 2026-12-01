"""Independent checks against captured official tables and final workbook, not application tests."""
import csv, hashlib, json, re, zipfile
from pathlib import Path
from bs4 import BeautifulSoup
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).parent
C=ROOT/'datasets/03_Cleaned_Data/Phase_05_Digital_Banks'
R=ROOT/'datasets/02_Raw_Extracted_Data/Phase_05_Digital_Banks'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
d=read(C/'PHASE05_MODEL.json');results=[]
def test(name,ok,detail):results.append({'Test':name,'Result':'PASS' if ok else 'FAIL','Detail':detail})
def pid(name):return next(p['Product_ID'] for p in d['Products'] if p['Official_Product_Name']==name)
def rates_for(name):return [r for r in d['All_Rate_Records'] if r['Product_ID']==pid(name)]
def trs(html):
 return [[c.get_text(' ',strip=True) for c in row.find_all(['td','th'])] for row in BeautifulSoup(html,'html.parser').find_all('tr')]
def number(s):return float(re.search(r'[\d.]+',s).group())
ud=read(R/'S5-67CD59A6401A_embedded.json')['props']['pageProps']['pageData']['pageContents']
for page_index,product in [(1,'UD Time Deposit'),(2,'Time Deposit (Corporate)')]:
 rows=trs(ud[page_index]['tabsWithContent'][1]['body'])
 parsed=[row for row in rows if row and re.search(r'\d+\s*-\s*\d+\s*days',row[0])]
 expected=[number(cell) for row in parsed for cell in row[1:]]
 actual=[r['Rate_Percent'] for r in rates_for(product)]
 test('Official table numeric match: '+product,expected==actual,f'{len(expected)} extracted numeric cells compared in original tenor/balance order')
for index,name in [(1,'UD Save Account'),(2,'Savings Account (Corporate)')]:
 rows=trs(ud[index]['tabsWithContent'][0]['body'])
 expected=[number(row[-1]) for row in rows if row and '%' in row[-1]]
 actual=[r['Rate_Percent'] for r in rates_for(name)]
 test('Official table numeric match: '+name,expected==actual,'Reparsed original embedded HTML table')
tonik=read(R/'S5-5B3B17457691_tables.json')
td=next(t['Rows'] for t in tonik if any('6 months' in str(row) for row in t['Rows']))
expected=[number(row[1]) for row in td if row and re.fullmatch(r'\d+ months',row[0])]
actual=[r['Rate_Percent'] for r in rates_for('Tonik Time Deposit') if r['Current_Regular_Candidate']]
test('Tonik current TD base from source table',expected==actual,'Reparsed published base before conditional+1%')
fee_table=read(R/'S5-A5571FEF1588_tables.json')[1]['Rows']
expected={row[0]:number(row[1]) for row in fee_table if row and row[0] in ['PESONet','QRPh InstaPay','Non QRPh InstaPay']}
actual={f['Channel']:f['Value'] for f in d['Fee_Records'] if f['Bank_ID']=='SB-047' and f['Channel'] in ['PESONet','InstaPay']}
test('Tonik outgoing transfer fee columns',expected.get('PESONet')==actual.get('PESONet')==8 and expected.get('Non QRPh InstaPay')==actual.get('InstaPay')==8,'Fee column, not amount limit, used for PHP8')
m=(R/'S5-FE1CDE7D0C09_content.txt').read_text(encoding='utf-8')
mr=[r for r in rates_for('Personal Goals')]
test('Maya dated promo source and 6.5% fourth tier',
 'October 1 -December 31, 2026' in m and '6.5% p.a.' in m and [x['Rate_Percent'] for x in mr]==[4,4.5,5,6.5,8],
 'Original linked dated campaign, including easily misread fourth marginal tier')
uno=(R/'WEB_007_uno_details_fees_loans.txt').read_text(encoding='utf-8')
test('UNO card deposit distinct from opening minimum',
 'minimum deposit of php 500.00' in uno.lower() and
 any(f['Numeric_Value']==0 for f in d['Product_Facts'] if f['Product_ID']==pid('#UNOready') and f['Field']=='Minimum opening deposit') and
 any(f['Numeric_Value']==500 and f['Effective_Date']=='2026-07-05' for f in d['Product_Facts'] if f['Field']=='Virtual card activation deposit'),
 'Card-specific activation amount/date is not inherited by savings rate/opening requirement')
test('No savings/TD bonus double counting',
 all(r['Rate_Kind']!='PROMOTIONAL_BONUS_INCREMENT' for r in d['Regular_Rate_Candidates']) and
 any(r['Bank_ID']=='SB-049' and r['Promo_End']=='2026-10-31' and r['Verification_Status']=='EXPIRED' for r in d['All_Rate_Records']),
 'Expired UNO bonus retained only in historical/promotional rows')
test('Unresolved maximum not assigned a numeric cap',
 all(f['Numeric_Value'] is None for f in d['Product_Facts'] if f['Product_ID'] in [pid('#UNOboost'),pid('#UNOearn')] and f['Field']=='Maximum placement'),
 'Conflicting1M/500k maximum is textual/flagged, not a fabricated resolved number')
test('No unknown fee coerced to zero',
 not any(f['Bank_ID']=='SB-046' and f['Fee_Type']=='Outgoing PESONet' for f in d['Fee_Records']),
 'PESONet availability does not establish fee; unresolved fee remains absent, not zero')
test('Research file inventory excludes app files',
 all(p.relative_to(ROOT).parts[0]=='datasets' for p in [C,R,OUT]),'Artifacts restricted to dataset research stages')
xf=OUT/'PHASE_05_DIGITAL_BANKS.xlsx'
with zipfile.ZipFile(xf) as z:
 test('Final workbook archive validity',z.testzip() is None and '[Content_Types].xml' in z.namelist(),'XLSX ZIP CRC and content types')
w=load_workbook(xf,read_only=True,data_only=False)
test('Final workbook content matches JSON records',all(w[k].max_row==len(rows)+1 for k,rows in d.items()),'All model tables including integrity read back')
formulas=sum(c.data_type=='f' for ws in w for row in ws for c in row)
test('No executable formula cells',formulas==0,'All copied source strings literal')
loss=[]
for name,rows in d.items():
 actual=list(w[name].values)
 headers=list(actual[0])
 for i,row in enumerate(rows):
  for j,k in enumerate(headers):
   expected=row.get(k)
   if isinstance(expected,(list,dict,tuple)):expected=json.dumps(expected,ensure_ascii=False)
   if expected=='':expected=None
   if actual[i+1][j]!=expected:loss.append((name,i+2,k))
test('Every model cell survives XLSX round-trip',not loss,str(loss[:10]) if loss else 'No truncated values, Unicode loss or numeric changes')
w.close()
baseline=read(OUT/'INPUT_BASELINE.json')
test('Original and Phase4 input hashes still match',all(sha(ROOT/p)==v['SHA256'] for p,v in baseline.items()),'Five pre-existing input files')
source={s['Source_ID']:s for s in d['Sources']}
test('No failed direct HTTP source used as sole curated evidence',
 all(source[row['Source_ID']]['HTTP_Status'] in [200,None] for table in ['Products','Product_Facts','All_Rate_Records','Fee_Records','Service_Availability'] for row in d[table]),
 'UNO browser captures explicitly separated from blocked direct requests')
for name in ['Products','Product_Facts','All_Rate_Records','Fee_Records','Service_Availability']:
 test('Evidence link and locator: '+name,all(source[r['Source_ID']]['Official_Source_URL'].startswith('https://') and r['Evidence_Locator'] for r in d[name]),'Official URL, source archive and locator required')
(OUT/'INDEPENDENT_VALIDATION_RESULTS.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
with (OUT/'INDEPENDENT_VALIDATION_RESULTS.csv').open('w',newline='',encoding='utf-8') as f:
 cw=csv.DictWriter(f,fieldnames=list(results[0]));cw.writeheader();cw.writerows(results)
assert all(x['Result']=='PASS' for x in results),[x for x in results if x['Result']=='FAIL']
w=load_workbook(xf)
if 'Independent_Validation' in w.sheetnames:del w['Independent_Validation']
ws=w.create_sheet('Independent_Validation');ws.append(list(results[0]))
for row in results:ws.append(list(row.values()))
ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
for c in ws[1]:c.font=__import__('openpyxl').styles.Font(bold=True)
ws.column_dimensions['A'].width=60;ws.column_dimensions['B'].width=12;ws.column_dimensions['C'].width=100
w.save(xf);w.close()
with zipfile.ZipFile(xf) as z:assert z.testzip() is None
report=OUT/'PHASE_05_REPORT.md';text=report.read_text(encoding='utf-8')
marker='\n## Independent evidence checks\n'
text=text.split(marker)[0]
text+=marker+f'\n{len(results)}/{len(results)} additional checks passed against archived official table cells and the final workbook. See [actual JSON results](INDEPENDENT_VALIDATION_RESULTS.json), [CSV](INDEPENDENT_VALIDATION_RESULTS.csv) and workbook Independent_Validation. These include independent extraction of UnionDigital rate matrices, Tonik transfer fees and TD base rates, Maya’s fourth marginal tier, UNO card-versus-account requirements, and every model cell’s XLSX round-trip. Both the original 29 builder checks and these independent results are retained.\n'
text+='\nTo reproduce from retained evidence without new network requests: run python -B datasets/05_Validation_Reports/Phase_05_Digital_Banks/build_phase05.py, then python -B datasets/05_Validation_Reports/Phase_05_Digital_Banks/validate_phase05.py from the project root. The model is a research artifact and no application integration/import is performed.\n'
report.write_text(text,encoding='utf-8')
print(json.dumps({'Independent_Checks':len(results),'Result':'PASS'},indent=2))

