from snapshot_bookmarks import APP
def edit(path,old,new,count=1):
    p=APP/path;b=p.read_text(encoding="utf-8");assert b.count(old)==count,(path,old[:50],b.count(old));p.write_text(b.replace(old,new),encoding="utf-8")
edit("comparison_data.py",'    return dict(entries=entries,directory_count=len(entries),','    saved=store.list_saved(conn,user)\n    already_saved=any(set(r["banks"])==set(selected) and r["service_id"]==(service or None) for r in saved) if selected else False\n    return dict(entries=entries,directory_count=len(entries),')
edit("comparison_data.py",'saved=store.list_saved(conn,user),','saved=saved,already_saved=already_saved,')
p=APP/"templates/2-comparison/comparison.html";b=p.read_text(encoding="utf-8")
old='<i class="ri-bookmark-line" aria-hidden="true"></i>Save Comparison</a>'
new='<i class="{{ \'ri-bookmark-fill\' if comparison.already_saved else \'ri-bookmark-line\' }}" aria-hidden="true"></i>{{ \'Comparison Saved\' if comparison.already_saved else \'Save Comparison\' }}</a>'
# Two anchors: authenticated and guest. Only first authenticated action has saved state.
assert old in b;b=b.replace(old,new,1)
b=b.replace('{% else %}<button class="comp-button comp-secondary comp-selector-save" type="button" disabled title="Compare two or three banks first"><i class="ri-bookmark-line" aria-hidden="true"></i>Save Comparison</button>{% endif %}','{% endif %}')
old='<button class="comp-button comp-secondary" type="submit"><i class="ri-bookmark-line" aria-hidden="true"></i>Save Comparison</button>'
new='<button class="comp-button comp-secondary" type="submit" {% if comparison.already_saved %}disabled{% endif %}><i class="{{ \'ri-bookmark-fill\' if comparison.already_saved else \'ri-bookmark-line\' }}" aria-hidden="true"></i>{{ \'Comparison Saved\' if comparison.already_saved else \'Save Comparison\' }}</button>'
assert old in b;b=b.replace(old,new)
b=b.replace('</div></form></section>\n    {% endif %}','</div></form><a class="comp-link" href="{{ url_for(\'saveBanks\',tab=\'comparisons\') }}">View Bookmarks</a></section>\n    {% endif %}',1)
p.write_text(b,encoding="utf-8")
edit("static/js/comparison.js",'    let flag = null;','    let flag = null;\n    let mutationPending=false;')
edit("static/js/comparison.js",'    async function load(url,options={}) {','    async function load(url,options={}) {\n        if(options.method==="POST" && mutationPending)return;\n        const mutationButtons=options.method==="POST"?[...root.querySelectorAll("[data-comparison-mutation] button[type=submit]")].map(e=>[e,e.disabled]):[];\n        if(options.method==="POST"){mutationPending=true;mutationButtons.forEach(([e])=>e.disabled=true);}')
edit("static/js/comparison.js",'        } finally {\n            if (current === sequence)','        } finally {\n            if(options.method==="POST"){mutationPending=false;mutationButtons.forEach(([e,disabled])=>{if(e.isConnected)e.disabled=disabled;});}\n            if (current === sequence)')
edit("templates/5-bankInfo/_profile_panel.html",'type="submit" data-bookmark-button aria-pressed=','type="submit" data-bookmark-button title="{{ \'Remove from Bookmarks\' if bank.bookmarked else \'Save Bank\' }}" aria-label="{{ \'Remove from Bookmarks\' if bank.bookmarked else \'Save Bank\' }}" aria-pressed=')
edit("templates/5-bankInfo/_profile_panel.html",'{{ \'Bookmarked\' if bank.bookmarked else \'Bookmark Bank\' }}</button>','{{ \'Bookmarked\' if bank.bookmarked else \'Save Bank\' }}</button>')
edit("templates/5-bankInfo/_profile_panel.html",'            </form>\n            {% else %}','            </form><p class="bp-subtitle" role="status" data-bookmark-status></p>\n            {% else %}')
edit("static/js/bank_profile.js",'    let requestNumber = 0;','    let requestNumber = 0;\n    let bookmarkPending=false;')
edit("static/js/bank_profile.js",'    root.addEventListener("submit", event => {','    root.addEventListener("submit", async event => {')
old='''        load(form.getAttribute("action"), {
            method: "POST",
            body: new URLSearchParams(new FormData(form))
        });'''
new='''        if(bookmarkPending)return;
        bookmarkPending=true;const button=form.querySelector("button"),action=form.elements.action.value;
        button.disabled=true;
        const ok=await load(form.getAttribute("action"), {
            method: "POST",
            body: new URLSearchParams(new FormData(form))
        });
        bookmarkPending=false;if(button.isConnected)button.disabled=false;
        const status=panel.querySelector("[data-bookmark-status]");
        if(status)status.textContent=ok?(action==="remove"?"Bank removed from your bookmarks.":"Bank added to your bookmarks."):(action==="remove"?"Unable to remove this item. Please try again.":"Unable to save this item. Please try again.");'''
edit("static/js/bank_profile.js",old,new)
edit("templates/4-recommendations/recommendations.html",'''title="{{ 'Remove bookmark' if bank.saved else 'Bookmark Bank' }}"''','''title="{{ 'Remove from Bookmarks' if bank.saved else 'Save Bank' }}"''')
edit("static/js/recommendations.js",'    root.addEventListener("submit",event => {','    let bookmarkPending=false;\n    root.addEventListener("submit",async event => {')
edit("static/js/recommendations.js",'else if (event.target.matches("[data-rec-bookmark]")) { event.preventDefault();load(event.target.getAttribute("action"),false,event.target); }','else if (event.target.matches("[data-rec-bookmark]")) { event.preventDefault();if(bookmarkPending)return;bookmarkPending=true;await load(event.target.getAttribute("action"),false,event.target);bookmarkPending=false; }')
edit("static/js/recommendations.js",'"Bank removed from Saved Banks." : "Bank added to Saved Banks."','"Bank removed from your bookmarks." : "Bank added to your bookmarks."')
edit("dashboard_data.py",'    result["first_name"]=None','    result["saved_bank_ids"]={r["bank_id"] for r in data.saved_banks(conn,user_id)} if user_id else set()\n    result["first_name"]=None')
edit("templates/1-dashboard/dashboard.html",'''{% if session.get('user_id') %}<form action="{{ url_for('saveBanks') }}" method="post"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><input type="hidden" name="bank" value="{{ bank.bank_id }}"><input type="hidden" name="action" value="save"><button class="dash-button dash-secondary" type="submit">Save Bank</button></form>{% endif %}''','''{% if session.get('user_id') %}{% if bank.bank_id in dashboard.saved_bank_ids %}<a class="dash-button dash-secondary" href="{{ url_for('saveBanks') }}" title="Remove from Bookmarks"><i class="ri-bookmark-fill" aria-hidden="true"></i>Bookmarked</a>{% else %}<form action="{{ url_for('saveBanks') }}" method="post" data-dash-bookmark><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><input type="hidden" name="bank" value="{{ bank.bank_id }}"><input type="hidden" name="action" value="save"><button class="dash-button dash-secondary" type="submit" title="Save Bank"><i class="ri-bookmark-line" aria-hidden="true"></i>Save Bank</button></form>{% endif %}{% endif %}''')
# A small independent listener added to existing Dashboard JS, preserving chart/picker behavior.
p=APP/"static/js/dashboard.js";b=p.read_text(encoding="utf-8");b+='\n/* Existing bookmark form only: prevent repeat submission until navigation. */\ndocument.querySelectorAll("[data-dash-bookmark]").forEach(form=>form.addEventListener("submit",event=>{if(form.dataset.pending){event.preventDefault();return;}form.dataset.pending="true";const button=form.querySelector("button");button.disabled=true;button.textContent="Saving...";}));\n'
p.write_text(b,encoding="utf-8")
