"""Measured local browser and performance assessments; no external banking data."""
import json
import os
from pathlib import Path
import platform
import statistics
from time import perf_counter
import unittest
from unittest.mock import patch
import mysql.connector.connection_cext
from stabilization_tests import StabilizationTests
from responsive_browser import check_pages
import app as application
import module_data
from recommendation_engine import evaluate
from engine_tests import fixture,proof,TODAY

OUT=Path(__file__).resolve().parents[1]/"validation"

class AssessmentTests(StabilizationTests):
    # Include only assessment methods in run_tests.py, so inherited security checks run once.
    def test_responsive_installed_browsers(self):
        candidates={
            "Microsoft Edge":Path(os.environ["ProgramFiles(x86)"])/"Microsoft/Edge/Application/msedge.exe",
            "Google Chrome":Path(os.environ["ProgramFiles(x86)"])/"Google/Chrome/Application/chrome.exe",
            "Firefox":Path(os.environ["ProgramFiles"])/"Mozilla Firefox/firefox.exe"}
        self.complete()
        result={}
        for label,path in candidates.items():
            if path.exists():
                result[label]=dict(status="tested",checks=check_pages(application.app,self.client,browser_path=str(path)))
            else:
                result[label]=dict(status="unavailable",reason="Browser executable is not installed at the standard local path")
        (OUT/"responsive_results.json").write_text(json.dumps(result,indent=2),encoding="utf8")

    def test_header_notification_dialog(self):
        self.complete()
        result={}
        for label,path in [("Edge",Path(os.environ["ProgramFiles(x86)"])/"Microsoft/Edge/Application/msedge.exe"),
                           ("Chrome",Path(os.environ["ProgramFiles(x86)"])/"Google/Chrome/Application/chrome.exe")]:
            if path.exists():
                result[label]=check_pages(application.app,self.client,browser_path=str(path),dialog_only=True)
        (OUT/"dialog_results.json").write_text(json.dumps(result,indent=2),encoding="utf8")

    def test_measured_local_performance(self):
        self.complete()
        results=[]
        original=mysql.connector.connection_cext.CMySQLConnection.cmd_query
        count=0
        def counted(conn,*args,**kwargs):
            nonlocal count
            count+=1
            return original(conn,*args,**kwargs)
        def measure(label,action,iterations=3):
            nonlocal count
            times=[];queries=[]
            for _ in range(iterations):
                count=0
                with patch.object(mysql.connector.connection_cext.CMySQLConnection,"cmd_query",counted):
                    started=perf_counter()
                    response=action()
                    elapsed=(perf_counter()-started)*1000
                if hasattr(response,"status_code"):
                    self.assertIn(response.status_code,(200,302))
                times.append(elapsed);queries.append(count)
            results.append(dict(operation=label,iterations=iterations,minimum_ms=min(times),median_ms=statistics.median(times),
                maximum_ms=max(times),mean_ms=statistics.mean(times),queries=queries))
        for label,path in [
            ("Onboarding page","/survey"),("Dashboard","/dashboard"),("Comparison 3 banks","/comparison?bank=SB-001&bank=SB-002&bank=SB-003"),
            ("Analytics verified","/analytics"),("Analytics synthetic","/analytics?classification=synthetic"),
            ("Bank Profile","/bank-profile?bank=SB-001"),("Recommendations","/recommendations"),("Nearby Banks","/nearby-banks")]:
            measure(label,lambda path=path:self.client.get(path))
        measure("Preference submission",lambda:self.post("/survey",self.answers))
        def login():
            client=application.app.test_client();client.get("/login")
            with client.session_transaction() as state:
                token=state["csrf_token"]
            return client.post("/login",data=dict(csrf_token=token,email=self.email,password=self.password))
        measure("Login including CSRF page",login)
        def retrieval():
            with application.get_db_connection() as conn:
                return module_data.recommendation_inputs(conn,self.user)
        measure("Recommendation input retrieval including connection",retrieval)
        x=fixture()
        x["banks"]=[proof("CURRENT_BANK_OPERATION",f"F-{i:04d}",official_name=f"Fictional {i}") for i in range(1000)]
        x["satisfaction"]=[];x["services"]=[]
        measure("Algorithm 1000 fictional candidates",lambda:evaluate(x,today=TODAY))
        (OUT/"performance_results.json").write_text(json.dumps(dict(platform=platform.system()+" "+platform.release(),
            python=platform.python_version(),transport="Flask in-process client and local MariaDB; sequential iterations",
            measurements=results),indent=2),encoding="utf8")

    def test_representative_palette_contrast(self):
        def luminance(color):
            rgb=[int(color[i:i+2],16)/255 for i in (1,3,5)]
            linear=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
            return sum(a*b for a,b in zip(linear,[.2126,.7152,.0722]))
        pairs=[("#111827","#ffffff"),("#ffffff","#0647c8"),("#53647c","#f5f7fb"),("#556984","#f0f4fa")]
        records=[]
        for foreground,background in pairs:
            values=sorted([luminance(foreground),luminance(background)])
            ratio=(values[1]+.05)/(values[0]+.05)
            records.append(dict(foreground=foreground,background=background,contrast_ratio=ratio,passes_normal_text=ratio>=4.5))
            self.assertGreaterEqual(ratio,4.5)
        (OUT/"contrast_results.json").write_text(json.dumps(records,indent=2),encoding="utf8")

