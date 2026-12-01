"""Finish local PDF extraction without re-downloading completed sources."""
import sys,json,hashlib
from pathlib import Path
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/services_products_phase10'
sys.path.insert(0,str(OUT/'tools/vendor'))
import pypdf
import collect_official_sources as fetcher
results=[]
for item in fetcher.plan:
 key='HTTP10-'+hashlib.sha256(item['URL'].encode()).hexdigest()[:16].upper()
 metadata=OUT/'evidence/http'/(key+'.json')
 if not metadata.exists():
  r=fetcher.fetch(item)
 else:r=fetcher.read(metadata)
 path=APP/r['Archive_File'] if r.get('Archive_File') else None
 if path and path.read_bytes()[:10].lstrip().startswith(b'%PDF'):
  raw=path.read_bytes();text=fetcher.extract(raw,'application/pdf')
  textpath=OUT/'evidence/http'/(key+'.txt');textpath.write_text(text,encoding='utf-8',newline='\n')
  r['Initial_Fetch_Result']=r.get('Initial_Fetch_Result',r['Fetch_Result'])
  r.update(Text_File=textpath.relative_to(APP).as_posix(),Text_SHA256=hashlib.sha256(text.encode()).hexdigest(),Text_Characters=len(text),PDF_Parser='pypdf '+pypdf.__version__,Fetch_Result='HTTP_200_PARSEABLE' if len(text.strip())>80 else 'PDF_SCANNED_OR_UNEXTRACTABLE_REQUIRES_VISUAL_REVIEW')
  fetcher.write(metadata,r)
 results.append(r)
fetcher.write(OUT/'evidence/SOURCE_FETCH_RESULTS.json',results)
fetcher.write(OUT/'validation/PDF_EXTRACTION.json',{'parser':'pypdf','version':pypdf.__version__,'scope':'Private Phase 10 tool directory; application requirements/environment unchanged','pdfs_processed':sum(bool(r.get('PDF_Parser')) for r in results)})
from collections import Counter
print(json.dumps({'sources':len(results),'statuses':dict(Counter(r['Fetch_Result'] for r in results)),'pdfs':sum(bool(r.get('PDF_Parser')) for r in results)}))
