"""Analytics output structure, encoding, escaping and source-boundary checks."""
import ast,json,re
from pathlib import Path
from unittest.mock import patch
from bs4 import BeautifulSoup
from analytics_fixtures import populated,review_rows
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
FILES=["modules.py","analytics_data.py","analytics_sources.py","analytics_statistics.py",
    "templates/3-analytics/analytics.html","static/css/3-analytics/analytics.css",
    "static/css/3-analytics/bootstrap-grid.scoped.css","static/js/analytics.js"]

def validate_structure(app,client):
    checks={}
    for path in FILES:
        raw=(APP/path).read_bytes();text=raw.decode("utf-8")
        checks["UTF8 no BOM "+path]=not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in text and "\u00ef\u00bb\u00bf" not in text
        if path.endswith(".py"):
            ast.parse(text);checks["Python AST "+path]=True
    for path in ["/analytics","/analytics?classification=synthetic","/analytics?source=bsp"]:
        response=client.get(path);html=response.get_data(as_text=True);soup=BeautifulSoup(html,"html.parser")
        ids=[e["id"] for e in soup.select("[id]")]
        checks[path+" no duplicate ids"]=len(ids)==len(set(ids))
        checks[path+" correct inheritance"]=len(soup.select("html"))==1 and len(soup.select("body"))==1 and len(soup.select(".top-header"))==1 and len(soup.select(".sidebar"))==1
        checks[path+" no rendered template fragments"]="{{" not in html and "{%" not in html
        checks[path+" inputs labelled"]=all(soup.select_one(f'label[for="{e["id"]}"]') or e.get("aria-label") for e in soup.select("[data-analytics] select,[data-analytics] input:not([type=hidden])"))
        checks[path+" native GET filter fallback"]=soup.select_one("form[data-analytics-filters]").get("method")=="get"
        checks[path+" safe external links"]=all(a.get("rel") and "noopener" in a["rel"] and a.get("href","").startswith(("http://","https://")) for a in soup.select("[data-analytics] a[target=_blank]"))
    dangerous=review_rows()
    dangerous[0].update(app_name='<script>alert("fixture")</script>',method='<img src=x onerror=alert(1)>',source_url="javascript:alert(1)")
    with populated(),patch("analytics_sources.reviews",return_value=dict(available=True,records=dangerous,supports_service=True,supports_year=True)):
        soup=BeautifulSoup(client.get("/analytics").data,"html.parser")
        checks["research text escaped not executed"]=not soup.select("[data-analytics] script,[data-analytics] img[onerror]")
        checks["unsafe research URL rejected by eligibility"]=not any(a.get("href","").startswith("javascript:") for a in soup.select("[data-analytics] a"))
    source=(APP/"analytics_sources.py").read_text(encoding="utf-8")
    checks["no private account or onboarding query in Analytics retrieval"]=not re.search(r"\b(?:FROM|JOIN)\s+(?:users|user_preferences|sb_saved_banks|sb_saved_comparisons)\b",source,re.I)
    checks["no quarantined research files loaded"]="restricted_review" not in source and "read_csv" not in source
    checks["no sample truncation in research retrieval"]=not re.search(r"\bLIMIT\s+\d+",source,re.I)
    checks["no new sentiment model or external runtime chart dependency"]="sentiment_verified=True" in source and "Chart(" not in (APP/"static/js/analytics.js").read_text()
    result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks)
    (OUT/"validation/structural_security_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print("Structural/security",result["passed"],"passed;",result["failed"],"failed",flush=True)
    if result["failed"]:raise AssertionError([n for n,v in checks.items() if not v])
