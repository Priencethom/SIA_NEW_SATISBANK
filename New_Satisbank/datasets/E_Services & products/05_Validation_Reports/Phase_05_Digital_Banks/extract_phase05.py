"""Extract public structured evidence without changing source archives."""
import json, re
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[3]
OFF=ROOT/'datasets/01_Official_Sources/Phase_05_Digital_Banks'
RAW=ROOT/'datasets/02_Raw_Extracted_Data/Phase_05_Digital_Banks'
def plain(s): return BeautifulSoup(s,'html.parser').get_text(' ',strip=True)
def run():
    segments=[]
    def walk(x,sid,path='$'):
        if isinstance(x,dict):
            for k,v in x.items(): walk(v,sid,path+'.'+k)
        elif isinstance(x,list):
            for i,v in enumerate(x): walk(v,sid,path+f'[{i}]')
        elif isinstance(x,str) and len(x)>20:
            segments.append({'Source_ID':sid,'Locator':path,'Text':plain(x)})
    manifest=json.loads((OFF/'SOURCE_MANIFEST.json').read_text(encoding='utf-8'))
    for s in manifest:
        if s.get('HTTP_Status')!=200 or not s.get('File','').endswith('.html'):continue
        soup=BeautifulSoup((ROOT/s['File']).read_bytes(),'html.parser')
        node=soup.find('script',id='__NEXT_DATA__')
        if node:
            d=json.loads(node.string or node.get_text())
            (RAW/(s['Source_ID']+'_embedded.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
            pp=d.get('props',{}).get('pageProps',{})
            for k in ['pageData','siteMessagesData']:
                if k in pp:walk(pp[k],s['Source_ID'],'$.props.pageProps.'+k)
    for s in json.loads((OFF/'PUBLIC_FAQ_MANIFEST.json').read_text(encoding='utf-8')):
        walk(json.loads((ROOT/s['File']).read_text(encoding='utf-8')),s['Source_ID'])
    (RAW/'STRUCTURED_SEGMENTS.json').write_text(json.dumps(segments,ensure_ascii=False,indent=2),encoding='utf-8')
    return segments
if __name__=='__main__':print('Structured segments:',len(run()))

