"""Vendor only the requested Bootstrap grid, scoped to this page."""
from urllib.request import urlopen
import hashlib,json,re
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
url="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap-grid.min.css"
with urlopen(url,timeout=25) as response:source=response.read()
text=source.decode("utf-8")
rules=[]
for original in [".row",".row>*",".col-12"]:
    match=re.search(re.escape(original)+r"\{([^}]+)\}",text);assert match,original
    rules.append(".bankProfile-content "+original+"{"+match[1]+"}")
large=[]
for original in [".col-lg-3",".col-lg-9"]:
    match=re.search(re.escape(original)+r"\{([^}]+)\}",text);assert match
    large.append(".bankProfile-content "+original+"{"+match[1]+"}")
css="/* Bootstrap 5.3.3 grid excerpt. Copyright 2011-2024 The Bootstrap Authors. MIT license: https://github.com/twbs/bootstrap/blob/v5.3.3/LICENSE */\n"+"\n".join(rules)+"\n@media(min-width:992px){"+ "".join(large)+"}\n"
(APP/"static/css/5-bankInfo/bootstrap-grid.scoped.css").write_text(css,encoding="utf-8")
(OUT/"bootstrap_source.json").write_text(json.dumps(dict(url=url,version="5.3.3",
    source_sha256=hashlib.sha256(source).hexdigest(),policy="Only five grid selectors vendored and prefixed to Bank Profile. No global reset or runtime CDN dependency."),indent=2),encoding="utf-8")
print("Scoped Bootstrap grid excerpt saved.")
