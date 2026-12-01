"""Serve the current local application without debug/reload or DB writes at startup."""
from pathlib import Path
import sys
APP=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(APP))
from app import app
import argparse
assert "data-dashboard" in app.jinja_env.loader.get_source(app.jinja_env,"1-dashboard/dashboard.html")[0]
print("Dashboard startup verified:", app.root_path, flush=True)
options=argparse.ArgumentParser(description="Start the tested SatisBank checkout locally")
options.add_argument("--port",type=int,default=5001)
app.run(host="127.0.0.1",port=options.parse_args().port,debug=False,use_reloader=False)
