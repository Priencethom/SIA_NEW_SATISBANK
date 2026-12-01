"""Verify the documented python app.py entry point on the local loopback interface."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import unittest
from urllib.request import urlopen

class StartupTests(unittest.TestCase):
    def test_python_app_py_entrypoint(self):
        database=os.environ["SATISBANK_PHASE8_TEST_DB"]
        if not database.startswith("satisbank_p8_test_"):
            raise RuntimeError("An isolated database is required")
        with socket.socket() as probe:
            try:
                probe.bind(("127.0.0.1",5000))
            except OSError:
                self.skipTest("Port 5000 already in use; preserve the existing process")
        root=Path(__file__).resolve().parents[3]
        env={**os.environ,"SATISBANK_DB_NAME":database,"SATISBANK_DEBUG":"0","PYTHONDONTWRITEBYTECODE":"1"}
        process=subprocess.Popen([sys.executable,"-B","app.py"],cwd=root,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                                 creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        try:
            ready=False
            for _ in range(50):
                if process.poll() is not None:
                    self.fail("python app.py exited before serving")
                try:
                    with urlopen("http://127.0.0.1:5000/login",timeout=1) as response:
                        ready=response.status==200 and b"csrf_token" in response.read()
                except OSError:
                    time.sleep(.1)
                if ready:
                    break
            self.assertTrue(ready)
        finally:
            process.terminate()
            process.wait(timeout=5)

