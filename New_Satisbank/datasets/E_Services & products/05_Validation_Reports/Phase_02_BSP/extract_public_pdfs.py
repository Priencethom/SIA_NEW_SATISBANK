"""Re-extract archived public BSP PDFs. No network, database or application imports.
Requires pdfplumber==0.11.8 in an isolated tool environment; do not install into app venv.
Usage: python -B extract_public_pdfs.py --tool-dir <isolated-directory>
Then run collect_phase02.py against the preserved output, not a fresh network version.
"""
import argparse,json,sys
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--tool-dir');args=ap.parse_args()
if args.tool_dir:sys.path.insert(0,args.tool_dir)
import pdfplumber
root=Path(__file__).resolve().parents[3]
src=root/'datasets/01_Official_Sources/Phase_02_BSP'
raw=root/'datasets/02_Raw_Extracted_Data/Phase_02_BSP'
metadata={}
for tag in ['BDA','DEMAND','TRANSFER']:
 pages=[]
 with pdfplumber.open(src/('BSP_'+tag+'.pdf')) as pdf:
  metadata[tag]=pdf.metadata
  for i,p in enumerate(pdf.pages,1):
   text=p.extract_text(x_tolerance=2,y_tolerance=3) or ''
   pages.append(dict(page=i,width=p.width,height=p.height,text=text,tables=p.extract_tables(),words=p.extract_words(x_tolerance=2,y_tolerance=3)))
   (raw/('BSP_'+tag+'_page_'+str(i)+'.txt')).write_text(text,encoding='utf-8')
   if tag=='TRANSFER' or (tag=='BDA' and i in [1,7]) or (tag=='DEMAND' and i==1):
    p.to_image(resolution=110).save(src/'page_images'/('BSP_'+tag+'_'+str(i)+'.png'))
 (raw/('BSP_'+tag+'_pages.json')).write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8')
(raw/'PDF_METADATA.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
