"""Fetch only pinned Leaflet distribution assets; verify published JS/CSS hashes."""
import base64,hashlib,json,urllib.request
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2];TARGET=APP/"static/vendor/leaflet-1.9.4"
FILES={"leaflet.js":"dist/leaflet.js","leaflet.css":"dist/leaflet.css","LICENSE":"LICENSE",
    **{"images/"+n:"dist/images/"+n for n in ["layers.png","layers-2x.png","marker-icon.png","marker-icon-2x.png","marker-shadow.png"]}}
EXPECTED={"leaflet.js":"20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=","leaflet.css":"p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY="}
manifest=[]
for name,remote in FILES.items():
    url="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/"+remote
    raw=urllib.request.urlopen(url,timeout=25).read()
    digest=hashlib.sha256(raw).digest()
    if name in EXPECTED:assert base64.b64encode(digest).decode()==EXPECTED[name],name
    if name.endswith(".png"):assert raw.startswith(bytes.fromhex("89504e470d0a1a0a"))
    path=TARGET/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    manifest.append(dict(path=path.relative_to(APP).as_posix(),source=url,sha256=digest.hex(),bytes=len(raw)))
    print("Pinned asset verified:",name,len(raw))
(OUT/"leaflet_asset_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
