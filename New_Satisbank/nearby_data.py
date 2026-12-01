"""Nearby Banks uses released branch facts only; precise user positions never reach Flask."""
from collections import defaultdict
from datetime import date
from flask import abort,current_app,render_template,url_for
import json
import math
from urllib.parse import urlencode,urlsplit
import module_data as data
from bank_profile_data import directory,research
from dashboard_data import logo_catalog
from recommendation_engine import evidence_valid,day,number

DESCRIPTION="Find and explore bank branches near your location in Pangasinan."
OVERVIEW=dict(center=[15.91667,120.33333],zoom=9,
    source="https://digital.library.unt.edu/explore/locations/p18791/",
    note="Verified province reference point; an overview only, not a branch, user position or boundary.")
RADII=("1","3","5","10","20")
SORTS=(("nearest","Nearest First"),("farthest","Farthest First"),("az","Bank Name A–Z"),("za","Bank Name Z–A"))

def coordinates(latitude,longitude):
    a,b=number(latitude),number(longitude)
    return None if a is None or b is None or not -90<=a<=90 or not -180<=b<=180 else (float(a),float(b))

def released_branches(conn,batch_size=200):
    """Keyset all rows from the approved view; never a fixed map display sample."""
    if not 1<=batch_size<=1000:raise ValueError("Invalid branch batch size")
    result=[];last=None
    while True:
        records=data.rows(conn,"""SELECT m.*,b.official_name,l.locality_name,l.province,
            t.map_release,t.facility_type,t.current_operating_status,t.coordinate_status,
            t.verified_on AS branch_verified_on,t.valid_until AS branch_valid_until,
            o.evidence_id,o.evidence_scope,o.verification_status AS evidence_status,
            o.verified_on,o.valid_until,o.subject_bank_id,
            c.evidence_id AS coordinate_evidence_id,c.evidence_scope AS coordinate_scope,
            c.verification_status AS coordinate_status_proof,c.verified_on AS coordinate_verified_on,
            c.valid_until AS coordinate_valid_until,c.subject_bank_id AS coordinate_bank_id
            FROM sb_confirmed_map_locations m
            JOIN sb_operational_branches t ON t.branch_id=m.branch_id AND t.bank_id=m.bank_id AND t.lgu_id=m.lgu_id
            JOIN sb_bank_identities b ON b.bank_id=m.bank_id
            JOIN sb_localities l ON l.lgu_id=m.lgu_id AND l.province=%s
            JOIN sb_source_evidence o ON o.evidence_id=t.evidence_id
            JOIN sb_source_evidence c ON c.evidence_id=t.coordinate_evidence_id"""+
            (" WHERE m.branch_id>%s" if last is not None else "")+" ORDER BY m.branch_id LIMIT %s",
            ("Pangasinan",last,batch_size) if last is not None else ("Pangasinan",batch_size))
        if not records:break
        keys=[r["branch_id"] for r in records]
        if len(set(keys))!=len(keys) or keys!=sorted(keys) or (last is not None and keys[0]<=last):
            raise RuntimeError("Incomplete or duplicate branch retrieval")
        result.extend(records);last=keys[-1]
    return result

def eligible_branches(records,identities,localities,released,today=None):
    today=today or date.today();groups=defaultdict(list);clean=[]
    approved={r["bank_id"] for r in released if evidence_valid(r,"CURRENT_BANK_OPERATION",today)
        and "DIGITAL_ONLY" not in str(r.get("institution_presence","")).upper().replace("-","_")}
    for row in records:
        key=row.get("branch_id")
        if isinstance(key,int) and not isinstance(key,bool) and key>0:key=str(key)
        if isinstance(key,str) and key.strip():groups[key].append(row)
    for key,group in groups.items():
        signatures={json.dumps(r,sort_keys=True,default=str) for r in group}
        if len(signatures)!=1:continue
        row=group[0];point=coordinates(row.get("latitude"),row.get("longitude"))
        coordinate_proof=dict(evidence_id=row.get("coordinate_evidence_id"),evidence_scope=row.get("coordinate_scope"),
            evidence_status=row.get("coordinate_status_proof"),verified_on=row.get("coordinate_verified_on"),valid_until=row.get("coordinate_valid_until"))
        start,end=day(row.get("branch_verified_on")),day(row.get("branch_valid_until"))
        if (row.get("bank_id") not in identities or row["bank_id"] not in approved or row.get("lgu_id") not in localities
            or row.get("province")!="Pangasinan" or point is None or not row.get("branch_name") or not row.get("street_address")
            or row.get("map_release")!="APPROVED" or row.get("facility_type")!="BRANCH"
            or row.get("current_operating_status")!="CONFIRMED_ACTIVE" or row.get("coordinate_status")!="VERIFIED"
            or row.get("subject_bank_id")!=row["bank_id"] or row.get("coordinate_bank_id")!=row["bank_id"]
            or not evidence_valid(row,"CURRENT_BRANCH_OPERATION",today) or not evidence_valid(coordinate_proof,"COORDINATES",today)
            or not start or not end or not start<=today<=end):continue
        clean.append(dict(branch_id=key,bank_id=row["bank_id"],bank_name=identities[row["bank_id"]]["official_name"],
            branch_name=row["branch_name"],address=row["street_address"],locality_id=row["lgu_id"],
            locality=localities[row["lgu_id"]]["locality_name"],latitude=point[0],longitude=point[1]))
    return sorted(clean,key=lambda r:(r["bank_name"].casefold(),r["branch_name"].casefold(),r["branch_id"]))

def filters(args,identities,localities):
    keys=("bank","locality","branch","q","mode","radius","sort")
    if any(len(args.getlist(k))>1 for k in keys):abort(400,"Choose one value per Nearby Banks filter.")
    result={k:args.get(k,"") for k in keys};result["q"]=result["q"].strip()
    result["mode"]=result["mode"] or "current";result["sort"]=result["sort"] or "az"
    if result["bank"] and result["bank"] not in identities:abort(400,"Choose a listed bank.")
    if result["locality"] and result["locality"] not in localities:abort(400,"Choose an approved Pangasinan locality.")
    if result["mode"] not in ("current","manual") or result["radius"] not in ("",*RADII) or result["sort"] not in dict(SORTS):
        abort(400,"Choose listed location and filter options.")
    if len(result["q"])>100 or any(ord(c)<32 or ord(c)==127 for c in result["q"]):abort(400,"Use a search of up to 100 characters.")
    if len(result["branch"])>80:abort(400,"Choose a valid branch.")
    return result

def tile_config():
    url=current_app.config.get("NEARBY_TILE_URL","https://tile.openstreetmap.org/{z}/{x}/{y}.png")
    parsed=urlsplit(url)
    if not (url.startswith("/") and not url.startswith("//") or parsed.scheme=="https" and parsed.hostname and not parsed.username):
        raise RuntimeError("Unsupported tile provider URL")
    if any("{"+k+"}" not in url for k in ("z","x","y")):raise RuntimeError("Invalid tile URL template")
    return dict(url=url,attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        max_zoom=19)

def failure_context():
    return dict(ready=False,entries=[],linked=None,localities=[],branches=[],visible=[],count=None,total=None,
        filters=dict(bank="",locality="",branch="",q="",mode="current",radius="",sort="az"),
        radius_options=RADII,sort_options=SORTS,overview=OVERVIEW,tile=tile_config(),selected=None,
        heading="Unable to Load Bank Branches",message="We could not retrieve bank branch information. Please try again.",
        notices=[],bank_branch_count=None)

def failure_response(username="Guest"):
    return render_template("5-bankInfo/nearbyBanks.html",nearby=failure_context(),page_title="Nearby Banks",
        page_description=DESCRIPTION,username=username),503

def context(conn,args):
    entries=directory(conn)
    identities={r["bank_id"]:r for r in data.rows(conn,"SELECT bank_id,official_name FROM sb_bank_identities ORDER BY official_name")}
    localities=data.rows(conn,"SELECT lgu_id,locality_name,locality_type FROM sb_localities WHERE province=%s ORDER BY locality_name",("Pangasinan",))
    places={r["lgu_id"]:r for r in localities}
    selected=filters(args,identities,places)
    released=data.recommendation_rows(conn,"sb_public_banks")
    if data.academic_demo():
        from academic_data import branch_directory
        records=branch_directory(conn)
    else:records=eligible_branches(released_branches(conn),identities,places,released)
    if selected["branch"]:
        branch=next((b for b in records if b["branch_id"]==selected["branch"]),None)
        if not branch or (selected["bank"] and branch["bank_id"]!=selected["bank"]) or (selected["locality"] and branch["locality_id"]!=selected["locality"]):abort(400,"Choose an eligible branch belonging to the selected bank and locality.")
        selected["bank"]=branch["bank_id"];selected["locality"]=branch["locality_id"]
    logos=logo_catalog();measurements=data.satisfaction(conn);ratings={}
    aliases={r["bank_id"]:r["aliases"] for r in entries if r["resolved"]}
    for branch in records:
        bank=branch["bank_id"]
        if bank not in ratings:
            card=research(measurements,released,bank)["cards"][0]
            ratings[bank]=dict(value=float(card["value"]) if card["value"] is not None else None,
                low=float(card["low"]) if card["value"] is not None else None,
                high=float(card["high"]) if card["value"] is not None else None,
                n=card.get("count"))
        branch.update(bank_name=identities[bank]['official_name'],logo=url_for("static",filename=logos[bank]) if bank in logos else None,rating=ratings[bank],aliases=aliases.get(bank,[]),
            profile_url=url_for("bankProfile",bank=bank),
            directions_url=branch.get('directions_url') or "https://www.google.com/maps/dir/?"+urlencode(dict(api=1,destination=f"{branch['latitude']},{branch['longitude']}")))
    visible=[b for b in records if (not selected["bank"] or b["bank_id"]==selected["bank"])
        and (not selected["locality"] or b["locality_id"]==selected["locality"])
        and (not selected["q"] or selected["q"].casefold() in " ".join([b["bank_name"],b["branch_name"],b["address"],b["locality"],*b["aliases"]]).casefold())]
    if selected["sort"]=="za":visible=list(reversed(visible))
    if selected["mode"]=="manual" and not selected["locality"]:visible=[]
    notices=[]
    if selected["radius"] or selected["sort"] in ("nearest","farthest"):
        notices.append("Detect your current location in this browser to apply distance filters or distance sorting. No user coordinates are sent to the server.")
        selected["radius"]=""
        if selected["sort"] in ("nearest","farthest"):selected["sort"]="az"
    if selected["mode"]=="manual":
        selected["radius"]="";selected["sort"]="za" if selected["sort"]=="za" else "az"
    if selected["bank"] and not any(b["bank_id"]==selected["bank"] for b in records):
        heading,message="No Verified Branch Locations","No verified branch locations are currently available for this bank."
    elif selected["mode"]=="manual" and selected["locality"] and not any(b["locality_id"]==selected["locality"] for b in records):
        heading,message="No Branches Available in This Area","No verified bank branch locations are currently available for the selected municipality."
    elif not records:heading,message="Branch Information Pending","Verified bank branch locations will appear once sufficient location information is available."
    elif not visible:heading,message="No Matching Bank Branches","Try adjusting your search or filters."
    else:heading,message="",""
    known={r["bank_id"] for r in entries if r["resolved"]}
    return dict(failure_context(),ready=True,entries=entries,linked=identities.get(selected["bank"]) if selected["bank"] and selected["bank"] not in known else None,
        localities=localities,branches=records,visible=visible,count=len(visible),total=len(records),filters=selected,
        selected=selected["branch"] or None,notices=notices,heading=heading,message=message,
        bank_branch_count=sum(b["bank_id"]==selected["bank"] for b in records) if selected["bank"] else None)
