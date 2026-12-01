"""Narrow integration edits against inspected source. No schema mutation."""
from snapshot_bookmarks import APP
def edit(path,old,new):
    p=APP/path;body=p.read_text(encoding="utf-8")
    assert body.count(old)==1,(path,old[:60],body.count(old))
    p.write_text(body.replace(old,new),encoding="utf-8")
edit("module_data.py","SELECT b.bank_id,b.official_name FROM sb_saved_banks s\n        JOIN sb_bank_identities b USING(bank_id) WHERE s.user_id=%s ORDER BY b.official_name",
 "SELECT s.bank_id,b.official_name,s.created_at,UNIX_TIMESTAMP(s.created_at) AS saved_epoch FROM sb_saved_banks s\n        LEFT JOIN sb_bank_identities b USING(bank_id) WHERE s.user_id=%s ORDER BY s.created_at DESC,s.bank_id")
edit("comparison_store.py","ORDER BY updated_at DESC,comparison_id DESC","ORDER BY created_at DESC,comparison_id DESC")
edit("comparison_store.py",'row["updated_at"].replace(tzinfo=timezone.utc)','row["created_at"].replace(tzinfo=timezone.utc)')
edit("comparison_store.py","def save(conn,user,banks,service,name):","def save(conn,user,banks,service,name,with_status=False):")
edit("comparison_store.py","comparison_id=LAST_INSERT_ID(comparison_id),\n            bank_1=VALUES(bank_1),bank_2=VALUES(bank_2),bank_3=VALUES(bank_3),\n            comparison_name=VALUES(comparison_name),updated_at=UTC_TIMESTAMP()",
 "comparison_id=LAST_INSERT_ID(comparison_id)")
edit("comparison_store.py","        result=cur.lastrowid\n    conn.commit()\n    return result","        result=cur.lastrowid;duplicate=cur.rowcount!=1\n    conn.commit()\n    return (result,duplicate) if with_status else result")
edit("modules.py","from nearby_data import context as nearby_context, failure_response as nearby_failure, DESCRIPTION as NEARBY_DESCRIPTION",
"from nearby_data import context as nearby_context, failure_response as nearby_failure, DESCRIPTION as NEARBY_DESCRIPTION\nfrom bookmarks_data import context as bookmarks_context, failure_response as bookmarks_failure, DESCRIPTION as BOOKMARKS_DESCRIPTION")
# Both connection and query failure branches, scoped to saveBanks only.
p=APP/"modules.py";body=p.read_text(encoding="utf-8");needle='                if request.endpoint=="nearbyBanks":return nearby_failure(session.get("user","Guest"))'
assert body.count(needle)==2
body=body.replace(needle,needle+'\n                if request.endpoint=="saveBanks":return bookmarks_failure(session.get("user",""))')
body=body.replace('{"dashboard","recommendations","analytics","nearbyBanks"}','{"dashboard","recommendations","analytics","nearbyBanks","saveBanks"} and request.method=="GET"')
# Add anti-tampering to mutations in the common wrapper; session owns records.
body=body.replace('            conn=connect()','            if request.method=="POST" and any(k in request.form for k in ("user_id","owner_id","user")):\n                abort(400,"The signed-in account owns this action.")\n            conn=connect()')
body=body.replace('                    comparison_store.save(conn,user,chosen,category,request.form.get("comparison_name",""))\n                    flash("Comparison saved.","success")','                    if len(request.form.getlist("service"))>1 or len(request.form.getlist("comparison_action"))!=1:abort(400,"Choose one comparison action and category.")\n                    _,duplicate=comparison_store.save(conn,user,chosen,category,request.form.get("comparison_name",""),with_status=True)\n                    flash("This comparison is already saved." if duplicate else "Comparison added to your bookmarks.","info" if duplicate else "success")')
body=body.replace('flash("Saved comparison deleted.","success")','flash("Comparison removed from your bookmarks.","success")')
body=body.replace('            return redirect(url_for("comparison",bank=selected,service=service))','            try:comparison_store.validate(conn,selected,service)\n            except comparison_store.ComparisonInputError as error:\n                return page("6-general/bookmark_unavailable.html","Comparison",saved_banks=selected,saved_service=service,reason=str(error)),409\n            return redirect(url_for("comparison",bank=selected,service=service))')
body=body.replace('flash("Bookmark removed." if request.form["action"]=="remove" else "Bank bookmarked.","success")','flash("Bank removed from your bookmarks." if request.form["action"]=="remove" else "Bank added to your bookmarks.","success")')
body=body.replace('flash("Bank removed from Saved Banks." if action=="remove" else "Bank added to Saved Banks.","success")','flash("Bank removed from your bookmarks." if action=="remove" else "Bank added to your bookmarks.","success")')
old='''        if request.method=="POST":
            bank=request.form.get("bank","")
            if request.form.get("action") not in ("save","remove") or not any(r["bank_id"]==bank for r in data.bank_identities(conn)):
                abort(400,"Choose a listed bank and bookmark action.")
            data.change_saved_bank(conn,session["user_id"],bank,request.form["action"]=="remove")
            flash("Saved bank updated.","success")
            return redirect(url_for("saveBanks"))
        return page("6-general/saveBanks.html","Saved Banks",saved=data.saved_banks(conn,session["user_id"]),**catalogs(conn))'''
new='''        if request.method=="POST":
            tab=request.form.get("tab","banks")
            if tab not in ("banks","comparisons"):abort(400,"Choose a Bookmarks tab.")
            for key in ("kind","record","bank","action","tab","confirm"):
                if len(request.form.getlist(key))>1:abort(400,"Choose one bookmark action.")
            kind=request.form.get("kind","bank");action=request.form.get("action","")
            record=request.form.get("record",request.form.get("bank",""))
            if kind=="comparison":
                if action!="remove" or request.form.get("confirm")!="yes" or not record.isascii() or not record.isdigit() or not 0<int(record)<2**64:
                    abort(400,"Confirm removal of a valid saved comparison.")
                try:comparison_store.delete(conn,session["user_id"],int(record))
                except comparison_store.ComparisonNotFound:abort(404,"Saved comparison unavailable.")
                flash("Comparison removed from your bookmarks.","success")
            elif kind=="bank":
                if action not in ("save","remove") or record not in {r["bank_id"] for r in data.bank_identities(conn)}:
                    abort(400,"Choose a listed bank and bookmark action.")
                if action=="remove":
                    if request.form.get("confirm")!="yes":abort(400,"Confirm removal of this saved bank.")
                    if record not in {r["bank_id"] for r in data.saved_banks(conn,session["user_id"])}:abort(404,"Saved bank unavailable.")
                data.change_saved_bank(conn,session["user_id"],record,action=="remove")
                flash("Bank removed from your bookmarks." if action=="remove" else "Bank added to your bookmarks.","success")
            else:abort(400,"Choose a valid bookmark kind.")
            return redirect(url_for("saveBanks",tab=tab))
        return page("6-general/saveBanks.html","Bookmarks",bookmarks=bookmarks_context(conn,session["user_id"],request.args),
                    page_description=BOOKMARKS_DESCRIPTION)'''
assert old in body;body=body.replace(old,new)
# Existing Bank Profile mutation must reject repeated identifiers too.
body=body.replace('            if not bank or request.form.get("bank")!=bank or request.form.get("action") not in {"save","remove"}:',
 '            if len(request.form.getlist("bank"))!=1 or len(request.form.getlist("action"))!=1 or not bank or request.form.get("bank")!=bank or request.form.get("action") not in {"save","remove"}:')
p.write_text(body,encoding="utf-8")
# Auth guard has two early database failure branches before module route handling.
p=APP/"auth.py";body=p.read_text(encoding="utf-8");needle="                if request.endpoint=='nearbyBanks':\n                    from nearby_data import failure_response\n                    return failure_response(session.get('user','Guest'))"
assert body.count(needle)==2
body=body.replace(needle,needle+"\n                if request.endpoint=='saveBanks':\n                    from bookmarks_data import failure_response\n                    return failure_response(session.get('user',''))")
p.write_text(body,encoding="utf-8")
