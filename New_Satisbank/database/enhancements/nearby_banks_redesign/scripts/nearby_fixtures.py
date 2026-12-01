"""Clearly fictional in-memory branch and tile fixtures. No live inserts or OSM sweeps."""
from contextlib import contextmanager,ExitStack
from copy import deepcopy
from unittest.mock import patch
from werkzeug.wrappers import Response
import module_data as data

def proof(scope,bank,**extra):
    return dict(bank_id=bank,evidence_id="FICTIONAL-"+scope+"-"+bank,evidence_scope=scope,evidence_status="VERIFIED",
        verified_on="2020-01-01",valid_until="2099-12-31",source_url="https://example.invalid/fictional-fixture",**extra)

def branch_rows():
    locations=[
        ("NB-TEST-1","SB-001","LGU-02",16.040,120.330),
        ("NB-TEST-2","SB-001","LGU-02",16.045,120.330),
        ("NB-TEST-3","SB-002","LGU-02",16.070,120.330),
        ("NB-TEST-4","SB-002","LGU-04",15.970,120.570),
        ("NB-TEST-5","SB-006","LGU-01",16.150,120.000),
        ("NB-TEST-6","SB-007","LGU-03",15.930,120.350)]
    result=[]
    for i,(branch,bank,lgu,lat,lon) in enumerate(locations,1):
        result.append(dict(proof("CURRENT_BRANCH_OPERATION",bank),branch_id=branch,lgu_id=lgu,branch_name="FICTIONAL TEST BRANCH "+str(i),
            street_address="Fictional Test Avenue "+str(i),province="Pangasinan",latitude=lat,longitude=lon,
            map_release="APPROVED",facility_type="BRANCH",current_operating_status="CONFIRMED_ACTIVE",coordinate_status="VERIFIED",
            branch_verified_on="2020-01-01",branch_valid_until="2099-12-31",subject_bank_id=bank,
            coordinate_evidence_id="FICTIONAL-COORD-"+str(i),coordinate_scope="COORDINATES",coordinate_status_proof="VERIFIED",
            coordinate_verified_on="2020-01-01",coordinate_valid_until="2099-12-31",coordinate_bank_id=bank))
    return result

def bank_rows():
    return [proof("CURRENT_BANK_OPERATION",bank,official_name="Fictional fixture bank",institution_presence="UNKNOWN") for bank in ("SB-001","SB-002","SB-006","SB-007")]

def measurements(demo=False):
    return [dict(proof("MEASUREMENT_OVERALL_SATISFACTION",bank),dimension="overall_satisfaction",value=value,scale_min=1,scale_max=5,
        sample_count=25,comparable=True,instrument="FICTIONAL TEST INSTRUMENT",population="Fictional cohort",period="Fictional test period",
        data_label="DEMO ONLY" if demo else "FICTIONAL TEST CONTRACT") for bank,value in [("SB-001",4.5),("SB-002",4.2)]]

@contextmanager
def populated(ratings=False,demo_ratings=False):
    original=data.recommendation_rows
    with ExitStack() as stack:
        stack.enter_context(patch("nearby_data.released_branches",return_value=deepcopy(branch_rows())))
        stack.enter_context(patch.object(data,"recommendation_rows",side_effect=lambda conn,view,batch_size=200:
            deepcopy(bank_rows()) if view=="sb_public_banks" else original(conn,view,batch_size)))
        stack.enter_context(patch.object(data,"satisfaction",return_value=measurements(demo_ratings) if ratings else []))
        yield

@contextmanager
def tiles(app,fail=False):
    original=app.wsgi_app;old=app.config.get("NEARBY_TILE_URL")
    app.config["NEARBY_TILE_URL"]="/__nearby_test_tiles/{z}/{x}/{y}.svg"
    def wrapped(environ,start_response):
        if environ.get("PATH_INFO","").startswith("/__nearby_test_tiles/"):
            if fail:return Response("Deliberate test tile failure",status=503)(environ,start_response)
            svg='<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"><rect width="256" height="256" fill="#f4f6fa"/><path d="M0 128H256M128 0V256" stroke="#ccd7e7"/><text x="15" y="115" font-family="sans-serif" font-size="12" fill="#556984">LOCAL TEST TILE FIXTURE</text><text x="15" y="145" font-family="sans-serif" font-size="10" fill="#556984">NOT A GEOGRAPHIC BASEMAP</text></svg>'
            return Response(svg,content_type="image/svg+xml",headers={"Cache-Control":"public, max-age=3600"})(environ,start_response)
        return original(environ,start_response)
    app.wsgi_app=wrapped
    try:yield
    finally:
        app.wsgi_app=original
        if old is None:app.config.pop("NEARBY_TILE_URL",None)
        else:app.config["NEARBY_TILE_URL"]=old
