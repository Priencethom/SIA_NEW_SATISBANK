/* Dependency-free shared comboboxes, Flask flash toasts and preference dialogs. */
(() => {
  "use strict";
  const UI = window.SatisBankUI = window.SatisBankUI || {};
  const combos = new Set();
  let serial = 0, openCombo = null;
  const region = () => document.querySelector("[data-toast-region]");
  function prepareToast(node) {
    if (node.dataset.toastReady) return;
    node.dataset.toastReady = "true";
    let timer;
    const pause = () => clearTimeout(timer);
    const resume = () => { pause();timer=setTimeout(() => node.remove(),5000); };
    node.querySelector("[data-toast-close]").addEventListener("click",() => {pause();node.remove();});
    node.addEventListener("mouseenter",pause);node.addEventListener("mouseleave",resume);
    node.addEventListener("focusin",pause);node.addEventListener("focusout",resume);
    resume();
  }
  UI.toast = (message,kind="info") => {
    if (!message || !region()) return;
    const icons={success:"checkbox-circle",error:"error-warning",warning:"alert",info:"information"};
    if (!Object.hasOwn(icons,kind)) kind="info";
    const node=document.createElement("article"),icon=document.createElement("i"),text=document.createElement("p"),close=document.createElement("button");
    node.className="ui-toast ui-toast-"+kind;node.dataset.toast="";node.dataset.kind=kind;
    node.setAttribute("role",kind==="error"?"alert":"status");
    icon.className="ri-"+icons[kind]+"-line";icon.setAttribute("aria-hidden","true");
    text.dataset.toastMessage="";text.textContent=message;
    close.type="button";close.dataset.toastClose="";close.setAttribute("aria-label","Dismiss notification");close.textContent="\u00d7";
    node.append(icon,text,close);region().append(node);prepareToast(node);
  };
  UI.consumeToasts = page => page.querySelectorAll("[data-toast]").forEach(node => UI.toast(node.querySelector("[data-toast-message]").textContent,node.dataset.kind));
  function enhance(select) {
    if (select._satisCombo || select.multiple) return;
    const labels=[...select.labels],wrap=document.createElement("div"),input=document.createElement("input"),list=document.createElement("ul");
    const id="ui-combo-"+(++serial);
    wrap.className="ui-combobox";input.id=id;input.type="text";input.autocomplete="off";input.spellcheck=false;
    input.setAttribute("role","combobox");input.setAttribute("aria-autocomplete","list");
    input.setAttribute("aria-expanded","false");input.setAttribute("aria-controls",id+"-list");
    if (select.getAttribute("aria-describedby")) input.setAttribute("aria-describedby",select.getAttribute("aria-describedby"));
    input.setAttribute("aria-required",String(select.required));
    input.setAttribute("aria-label",select.getAttribute("aria-label") || labels.map(l => l.textContent.trim()).join(" ") || "Select an option");
    list.id=id+"-list";list.className="ui-combobox-list";list.setAttribute("role","listbox");list.hidden=true;
    list.setAttribute("aria-label",input.getAttribute("aria-label")+" options");
    select.before(wrap);wrap.append(select,input);document.body.append(list);
    select.classList.add("ui-native-select");select.tabIndex=-1;select.setAttribute("aria-hidden","true");
    labels.forEach(label => label.htmlFor=id);
    let matches=[],active=-1;
    const combo={select,wrap,input,list,close,sync,position,observer:null};
    select._satisCombo=combo;combos.add(combo);
    function sync() {
      input.disabled=select.disabled;input.setAttribute("aria-required",String(select.required));
      if (list.hidden) input.value=select.selectedOptions[0]?.textContent.trim() || "";
      if (select.disabled) close();
      if (!list.hidden) render(input.value);
    }
    function position() {
      if (list.hidden) return;
      const r=input.getBoundingClientRect();
      if (r.bottom<0 || r.top>innerHeight || !input.getClientRects().length) return close();
      list.style.width=r.width+"px";list.style.left=Math.max(8,Math.min(r.left,innerWidth-r.width-8))+"px";
      const below=innerHeight-r.bottom-8,above=r.top-8;
      const height=Math.min(250,Math.max(below,above));
      list.style.maxHeight=Math.max(44,height)+"px";
      list.style.top=(below>=Math.min(250,list.scrollHeight) || below>=above?r.bottom+4:Math.max(8,r.top-Math.min(height,list.scrollHeight)-4))+"px";
    }
    function close() {
      list.hidden=true;input.setAttribute("aria-expanded","false");input.removeAttribute("aria-activedescendant");
      input.value=select.selectedOptions[0]?.textContent.trim() || "";active=-1;
      if (openCombo===combo) openCombo=null;
    }
    function paintActive() {
      [...list.querySelectorAll("[role=option]")].forEach((node,i) => node.toggleAttribute("data-active",i===active));
      const item=list.querySelector("[data-active]");
      if (item) {input.setAttribute("aria-activedescendant",item.id);item.scrollIntoView({block:"nearest"});}
      else input.removeAttribute("aria-activedescendant");
    }
    function render(term) {
      const needle=term.trim().toLocaleLowerCase();
      matches=[...select.options].filter(o => !o.hidden && (o.dataset.search || o.textContent).toLocaleLowerCase().includes(needle));
      list.replaceChildren();active=-1;input.removeAttribute("aria-activedescendant");
      matches.forEach((option,i) => {
        const node=document.createElement("li");
        node.id=id+"-option-"+i;node.setAttribute("role","option");
        node.setAttribute("aria-selected",String(option.selected));node.setAttribute("aria-disabled",String(option.disabled || option.parentElement.disabled));
        node.textContent=option.textContent;node.dataset.index=i;list.append(node);
      });
      if (!matches.length) {const node=document.createElement("li");node.className="ui-combobox-empty";node.setAttribute("role","status");node.textContent="No results found";list.append(node);}
      position();
    }
    function open() {
      if (select.disabled) return;
      if (openCombo && openCombo!==combo) openCombo.close();
      list.hidden=false;openCombo=combo;input.setAttribute("aria-expanded","true");render("");
    }
    function choose(index) {
      const option=matches[index];
      if (!option || option.disabled || option.parentElement.disabled) return;
      select.value=option.value;close();
      select.dispatchEvent(new Event("input",{bubbles:true}));select.dispatchEvent(new Event("change",{bubbles:true}));
      input.focus({preventScroll:true});
    }
    input.addEventListener("focus",() => {input.select();});
    input.addEventListener("click",() => {if(list.hidden)open();});
    input.addEventListener("input",() => {if(list.hidden)open();render(input.value);});
    input.addEventListener("keydown",event => {
      if (event.key==="Escape") {if(!list.hidden){event.preventDefault();event.stopPropagation();close();}return;}
      if (event.key==="Tab") {close();return;}
      if (event.key==="ArrowDown" || event.key==="ArrowUp") {
        event.preventDefault();if(list.hidden)open();
        const step=event.key==="ArrowDown"?1:-1;
        let next=active;
        for(let i=0;i<matches.length;i++) {
          next=(next+step+matches.length)%matches.length;
          if (!matches[next].disabled && !matches[next].parentElement.disabled) {active=next;break;}
        }
        paintActive();
      } else if(event.key==="Enter" && !list.hidden) {event.preventDefault();if(active>=0)choose(active);}
    });
    list.addEventListener("pointerdown",event => event.preventDefault());
    list.addEventListener("click",event => {const node=event.target.closest("[data-index]");if(node)choose(Number(node.dataset.index));});
    select.addEventListener("change",sync);
    select.addEventListener("invalid",event => {event.preventDefault();input.focus();input.setAttribute("aria-invalid","true");UI.toast(select.validationMessage,"warning");});
    select.addEventListener("change",() => input.removeAttribute("aria-invalid"));
    select.form?.addEventListener("reset",() => queueMicrotask(() => {close();sync();}));
    combo.observer=new MutationObserver(sync);
    combo.observer.observe(select,{attributes:true,childList:true,subtree:true,attributeFilter:["disabled","selected","required","label"]});
    sync();
  }
  UI.refresh = (root=document) => {
    root.querySelectorAll("select[data-searchable]").forEach(enhance);
    root.querySelectorAll("[data-toast]").forEach(prepareToast);
    combos.forEach(combo => {if(!combo.select.isConnected){combo.list.remove();combo.observer.disconnect();combos.delete(combo);if(openCombo===combo)openCombo=null;}else combo.sync();});
  };
  document.addEventListener("pointerdown",event => {if(openCombo && !openCombo.wrap.contains(event.target) && !openCombo.list.contains(event.target))openCombo.close();});
  document.addEventListener("focusin",event => {if(openCombo && !openCombo.wrap.contains(event.target) && !openCombo.list.contains(event.target))openCombo.close();});
  document.addEventListener("scroll",() => openCombo?.position(),true);
  addEventListener("resize",() => openCombo?.position());
  const pendingObserver=new MutationObserver(records => {
    if(records.some(r => !r.target.closest?.(".ui-combobox-list") && [...r.addedNodes,...r.removedNodes].some(n => n.nodeType===1)))UI.refresh();
  });
  UI.refresh();pendingObserver.observe(document.body,{childList:true,subtree:true});
  /* Fetch the existing server-rendered questionnaire; existing validation and saving are unchanged. */
  const dialog=document.querySelector("[data-preferences-dialog]");
  let opener=null,saving=false,loading=false,loadNumber=0;
  function preferenceStatus(message,error=false) {
    const node=dialog.querySelector("[data-preferences-status]");node.textContent=message;node.toggleAttribute("data-error",error);
  }
  function mountQuestionnaire(page) {
    const form=page.querySelector("#survey-form");
    if(!form)throw new Error("Your questionnaire could not be loaded. Please sign in again or retry.");
    const host=dialog.querySelector("[data-preferences-content]");
    host.replaceChildren(document.importNode(form,true));
    window.initializeBankingQuestionnaire(host);
    host.querySelector("#submit-preferences").textContent="Save Changes";
  }
  async function openPreferences(link) {
    if(loading || saving)return;
    opener=link;loading=true;const request=++loadNumber;
    dialog.querySelector("[data-preferences-content]").replaceChildren();
    dialog.showModal();preferenceStatus("Loading your saved preferences...");
    try {
      const response=await fetch(link.href,{credentials:"same-origin",cache:"no-store"});
      const page=new DOMParser().parseFromString(await response.text(),"text/html");
      if(request!==loadNumber || !dialog.open)return;
      if(!response.ok)throw new Error("Your questionnaire could not be loaded. Please retry.");
      mountQuestionnaire(page);preferenceStatus("");
      dialog.querySelector("input:not([type=hidden])")?.focus({preventScroll:true});
    } catch(error) {if(request===loadNumber && dialog.open){preferenceStatus(error.message,true);UI.toast(error.message,"error");}}
    finally {if(request===loadNumber)loading=false;}
  }
  function closePreferences() {if(saving)return;loadNumber++;loading=false;dialog.close();opener?.focus({preventScroll:true});}
  document.addEventListener("click",event => {
    const link=event.target.closest("[data-preferences-open]");
    if(link && dialog && !event.ctrlKey && !event.metaKey && event.button===0){event.preventDefault();openPreferences(link);}
    if(event.target.closest("[data-preferences-close]") && dialog)closePreferences();
  });
  dialog?.addEventListener("cancel",event => {if(saving)event.preventDefault();else{loadNumber++;loading=false;}});
  dialog?.addEventListener("close",() => (opener?.isConnected?opener:document.querySelector("[data-preferences-open]"))?.focus({preventScroll:true}));
  dialog?.addEventListener("submit",async event => {
    const form=event.target;
    if(!form.matches("#survey-form") || event.defaultPrevented)return;
    event.preventDefault();if(saving)return;saving=true;
    const body=new FormData(form);
    dialog.querySelectorAll("button").forEach(b=>b.disabled=true);
    preferenceStatus("Saving your banking preferences...");
    try {
      const response=await fetch(form.action,{method:"POST",body,credentials:"same-origin",cache:"no-store"});
      const page=new DOMParser().parseFromString(await response.text(),"text/html");
      if(response.redirected && response.ok && ["/profile","/recommendations","/dashboard"].includes(new URL(response.url).pathname)) {
        /* Use the returned page to update preferences/results without another request or private browser storage. */
        const selector=document.querySelector("[data-recommendations]")?"[data-recommendations]":"[data-profile]";
        const current=document.querySelector(selector),next=page.querySelector(selector);
        if(current && next) {
          if(selector==="[data-recommendations]") {
            current.dispatchEvent(new CustomEvent("preferences:saved",{bubbles:true,detail:{page:next}}));
          } else {
            current.querySelector('[data-profile-section="preferences"]').replaceWith(document.importNode(next.querySelector('[data-profile-section="preferences"]'),true));
          }
          dialog.close();UI.consumeToasts(page);preferenceStatus("");
          if(!page.querySelector("[data-toast]"))UI.toast("Your banking preferences have been saved.","success");
          return;
        }
        location.reload();return;
      }
      if(response.status===422 && page.querySelector("#survey-form")) {
        mountQuestionnaire(page);preferenceStatus("Please correct the highlighted questionnaire answers.",true);UI.toast("Please review your banking preferences.","warning");
      } else throw new Error(response.status===400?"The form expired. Close and reopen it before trying again.":"Preferences could not be saved. Please retry or sign in again.");
    } catch(error) {preferenceStatus(error.message,true);UI.toast(error.message,"error");}
    finally {saving=false;dialog.querySelectorAll("button").forEach(b=>b.disabled=false);}
  });
})();
