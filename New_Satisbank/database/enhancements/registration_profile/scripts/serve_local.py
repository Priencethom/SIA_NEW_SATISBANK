"""Run the deployed local application without a debugger or reloader."""
from pathlib import Path
import sys
APP=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(APP))
from app import app
app.run(host="127.0.0.1",port=5000,debug=False,use_reloader=False)
