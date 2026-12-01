"""Serve the intended checkout locally without debug or automatic reload."""
import argparse,sys
from pathlib import Path
APP=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(APP))
from app import app
assert "data-bank-profile" in app.jinja_env.loader.get_source(app.jinja_env,"5-bankInfo/bankProfile.html")[0]
options=argparse.ArgumentParser(description="Run the current local SatisBank checkout")
options.add_argument("--port",type=int,default=5001)
print("Bank Profile startup verified:",app.root_path,flush=True)
app.run(host="127.0.0.1",port=options.parse_args().port,debug=False,use_reloader=False)
