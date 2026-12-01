"""Serve this checkout locally without a debugger or reloader."""
import argparse,sys
from pathlib import Path
APP=Path(__file__).resolve().parents[4];sys.path.insert(0,str(APP))
from app import app
assert "data-nearby-banks" in app.jinja_env.loader.get_source(app.jinja_env,"5-bankInfo/nearbyBanks.html")[0]
parser=argparse.ArgumentParser();parser.add_argument("--port",type=int,default=5000)
print("Nearby Banks checkout verified:",app.root_path,flush=True)
app.run(host="127.0.0.1",port=parser.parse_args().port,debug=False,use_reloader=False)
