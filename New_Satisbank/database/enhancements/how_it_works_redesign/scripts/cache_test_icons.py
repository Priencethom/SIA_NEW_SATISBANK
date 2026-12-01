"""Cache the EXISTING pinned icon library only for repeatable browser validation."""
import json,hashlib
from urllib.request import urlopen,Request
from snapshot_how import OUT
folder=OUT/"test_assets";folder.mkdir(exist_ok=True)
sources={"remixicon.css":"https://cdn.jsdelivr.net/npm/remixicon@4.6.0/fonts/remixicon.css",
"remixicon.woff2":"https://cdn.jsdelivr.net/npm/remixicon@4.6.0/fonts/remixicon.woff2",
"LICENSE-2.0.txt":"https://www.apache.org/licenses/LICENSE-2.0.txt"}
manifest=[]
for name,url in sources.items():
    with urlopen(Request(url,headers={"User-Agent":"SatisBank-Local-UI-Validation"}),timeout=30) as r:raw=r.read()
    if name.endswith("woff2"):assert raw.startswith(b"wOF2")
    if name.endswith("css"):assert b"Remix Icon v4.6.0" in raw
    (folder/name).write_bytes(raw)
    manifest.append(dict(file=name,url=url,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),scope="Existing pinned 4.6.0 assets cached for tests only, not live source changes"))
(OUT/"validation").mkdir(exist_ok=True)
(OUT/"validation/icon_asset_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
print("Existing icon test assets verified:",len(manifest))
