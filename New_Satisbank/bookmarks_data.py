"""Private Bookmarks view: existing canonical identities, ownership and evidence gates."""
from datetime import date,datetime,timezone,timedelta
from flask import abort,render_template,url_for
import module_data as data
import comparison_store as store
from bank_profile_data import research
from dashboard_data import logo_catalog
from recommendation_engine import evidence_valid
DESCRIPTION="Access your favorite banks and saved bank comparisons."
LOCAL=timezone(timedelta(hours=8))
def saved_date(value,epoch=None):
    if epoch is not None:
        try:value=datetime.fromtimestamp(float(epoch),timezone.utc)
        except (TypeError,ValueError,OverflowError,OSError):return "Date unavailable"
    if not isinstance(value,datetime):return "Date unavailable"
    return value.replace(tzinfo=timezone.utc).astimezone(LOCAL).strftime("%B %d, %Y, %H:%M UTC+08:00")
def tab_from(args):
    if any(k in args for k in ("user_id","owner_id","user")):abort(400,"The signed-in account owns these bookmarks.")
    if len(args.getlist("tab"))>1 or args.get("tab","banks") not in ("banks","comparisons"):abort(400,"Choose a Bookmarks tab.")
    return args.get("tab","banks")
def context(conn,user,args):
    tab=tab_from(args)
    banks=data.saved_banks(conn,user)
    comparison_ready=store.ready(conn)
    comparisons=store.list_saved(conn,user)
    identities={r["bank_id"]:r for r in data.bank_identities(conn)}
    categories={r["service_id"]:r for r in data.service_categories(conn)}
    released=data.recommendation_rows(conn,"sb_public_banks") if banks else []
    measurements=data.satisfaction(conn) if banks else []
    approved={r["bank_id"]:r for r in released if evidence_valid(r,"CURRENT_BANK_OPERATION",date.today())}
    aliases={}
    for r in data.rows(conn,"SELECT bank_id,alias_value FROM sb_bank_aliases WHERE mapping_status='RESOLVED'"):
        aliases.setdefault(r["bank_id"],[]).append(r["alias_value"])
    logos=logo_catalog()
    def identity(bank):
        row=identities.get(bank)
        return dict(bank_id=bank,name=row["official_name"] if row else "Bank unavailable ("+bank+")",
            logo=logos.get(bank),available=bool(row))
    for bank in banks:
        key=bank["bank_id"];bank.update(identity(key))
        rating=research(measurements,released,key)["cards"][0]
        bank.update(classification=approved.get(key,{}).get("bank_classification") or None,
            rating=rating,saved_display=saved_date(bank.get("created_at"),bank.get("saved_epoch")),
            aliases=aliases.get(key,[]))
        bank["search"]=" ".join([bank["name"],bank["classification"] or "",*bank["aliases"]]).casefold()
    for comparison in comparisons:
        members=[identity(key) for key in comparison["banks"]]
        category=comparison["service_id"]
        issues=[m["name"] for m in members if not m["available"]]
        if category and category not in categories:issues.append("Service category unavailable ("+category+")")
        if len(members) not in (2,3) or len({m["bank_id"] for m in members})!=len(members):issues.append("Saved bank selection is unavailable.")
        comparison.update(members=members,display_name=comparison["comparison_name"] or " vs ".join(m["name"] for m in members),
            category=categories[category]["service_name"] if category in categories else "All Services" if not category else "Unavailable category ("+category+")",
            saved_display=saved_date(comparison.get("created_at")),issues=issues,
            open_url=url_for("comparison",open=comparison["comparison_id"]))
    return dict(ready=True,tab=tab,banks=banks,comparisons=comparisons,bank_count=len(banks),comparison_count=len(comparisons) if comparison_ready else None,
        comparison_ready=comparison_ready)
def failure_response(username=""):
    return render_template("6-general/saveBanks.html",username=username,page_title="Bookmarks",page_description=DESCRIPTION,
        bookmarks=dict(ready=False,tab="banks",banks=[],comparisons=[],bank_count=None,comparison_count=None,comparison_ready=False)),503
