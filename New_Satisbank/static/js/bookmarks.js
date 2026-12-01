/* Private current-account tabs, search and confirmed removal. */
(() => {
    "use strict";
    const root=document.querySelector("[data-bookmarks]");
    if(!root||root.dataset.bmInitialized)return;
    root.dataset.bmInitialized="true";
    let opener=null,pending=false;
    const $=s=>root.querySelector(s);
    function tab(key,historyUpdate=true) {
        if(!["banks","comparisons"].includes(key))key="banks";
        root.querySelectorAll("[data-bm-tab]").forEach(e=>{
            const active=e.dataset.bmTab===key;e.setAttribute("aria-selected",String(active));e.tabIndex=active?0:-1;
        });
        root.querySelectorAll("[data-bm-panel]").forEach(e=>e.hidden=e.dataset.bmPanel!==key);
        if($("[name=tab]"))$("[name=tab]").value=key;
        if(historyUpdate){const url=new URL(location.href);url.searchParams.set("tab",key);history.replaceState({},"",url);}
    }
    function search() {
        const term=$("#bm-search")?.value.trim().toLocaleLowerCase()||"";
        let n=0;root.querySelectorAll("[data-bm-bank]").forEach(e=>{const match=e.dataset.bmSearch.toLocaleLowerCase().includes(term);e.hidden=!match;if(match)n++;});
        if($("[data-bm-matching]"))$("[data-bm-matching]").textContent=n+" matching saved banks";
        if($("[data-bm-no-match]"))$("[data-bm-no-match]").hidden=n>0;
    }
    function close() {
        if(pending)return;
        $("[data-bm-dialog]")?.close();opener?.focus();
    }
    root.addEventListener("click",event=>{
        const link=event.target.closest("[data-bm-tab]");
        if(link&&event.button===0&&!event.ctrlKey&&!event.metaKey&&!event.shiftKey&&!event.altKey){event.preventDefault();tab(link.dataset.bmTab);return;}
        if(event.target.closest("[data-bm-clear]")){if($("#bm-search")){$("#bm-search").value="";search();$("#bm-search").focus();}return;}
        if(event.target.closest("[data-bm-cancel]")){close();return;}
        const trigger=event.target.closest("[data-bm-remove]");
        if(!trigger||pending)return;
        opener=trigger;
        const bank=trigger.dataset.bmKind==="bank",form=$("[data-bm-remove-form]");
        form.elements.kind.value=trigger.dataset.bmKind;form.elements.record.value=trigger.dataset.bmId;
        $("#bm-dialog-title").textContent=bank?"Remove Saved Bank?":"Remove Saved Comparison?";
        $("#bm-dialog-description").textContent=bank?"Are you sure you want to remove "+trigger.dataset.bmName+" from your bookmarks?":"Are you sure you want to remove this saved bank comparison from your bookmarks?";
        $("[data-bm-dialog-names]").textContent=bank?"":trigger.dataset.bmName;
        $("[data-bm-confirm]").textContent=bank?"Remove Bank":"Remove Comparison";
        $("[data-bm-dialog-error]").textContent="";
        $("[data-bm-dialog]").showModal();
    });
    root.addEventListener("input",event=>{if(event.target.id==="bm-search")search();});
    root.addEventListener("keydown",event=>{
        const active=event.target.closest("[data-bm-tab]");
        if(active&&["ArrowLeft","ArrowRight","Home","End"].includes(event.key)){
            event.preventDefault();const tabs=[...root.querySelectorAll("[data-bm-tab]")];
            const next=event.key==="Home"?tabs[0]:event.key==="End"?tabs[1]:tabs[1-tabs.indexOf(active)];
            tab(next.dataset.bmTab);next.focus();
        }
        if(event.key==="Escape"&&$("[data-bm-dialog]")?.open){event.preventDefault();close();}
    });
    root.addEventListener("submit",async event=>{
        if(event.target.matches("[data-bm-search-form]")){event.preventDefault();search();return;}
        const form=event.target.closest("[data-bm-remove-form]");
        if(!form)return;
        event.preventDefault();if(pending)return;pending=true;
        const confirm=$("[data-bm-confirm]"),label=confirm.textContent,q=$("#bm-search")?.value||"";
        confirm.disabled=true;confirm.textContent="Removing...";
        form.querySelectorAll("[data-bm-cancel]").forEach(e=>e.disabled=true);
        try{
            const response=await fetch(form.getAttribute("action"),{method:"POST",body:new URLSearchParams(new FormData(form)),credentials:"same-origin"});
            const html=new DOMParser().parseFromString(await response.text(),"text/html"),next=html.querySelector("[data-bookmarks]");
            if(!response.ok||!next||next.dataset.bmOwner!==root.dataset.bmOwner)throw new Error("Unable to remove this item. Please try again.");
            const current=form.elements.tab.value,message=next.dataset.bmFeedback;
            $("[data-bm-dialog]").close();root.innerHTML=next.innerHTML;root.dataset.bmFeedback=message;
            tab(current);if($("#bm-search")){$("#bm-search").value=q;search();}
            $("[data-bm-status]").textContent=message;root.querySelector('[data-bm-tab][aria-selected=true]').focus();
        }catch(error){$("[data-bm-dialog-error]").textContent=error.message;}
        finally{pending=false;if(confirm.isConnected){confirm.disabled=false;confirm.textContent=label;form.querySelectorAll("[data-bm-cancel]").forEach(e=>e.disabled=false);}}
    });
    // Native dialog cancel does not bubble through a delegated click handler.
    root.addEventListener("cancel",event=>{if(event.target.matches("[data-bm-dialog]")){event.preventDefault();close();}},true);
    addEventListener("popstate",()=>tab(new URL(location.href).searchParams.get("tab")||"banks",false));
    addEventListener("pageshow",event=>{if(event.persisted)location.reload();});
    search();
})();
