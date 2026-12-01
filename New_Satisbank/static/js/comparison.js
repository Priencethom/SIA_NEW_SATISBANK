/* Comparison progressive enhancement: canonical GET/POST fallbacks remain usable. */
(() => {
    "use strict";
    const root = document.querySelector("[data-comparison]");
    if (!root) return;
    let submittedBanks = [];
    let controller;
    let sequence = 0;
    let tooltip = null;
    let flag = null;
    let mutationPending=false;
    let pinned = false;
    const selectors = () => [...root.querySelectorAll("[data-bank-select]")];
    const chosen = () => selectors().map(s => s.value).filter(Boolean);
    const message = text => { root.querySelector("[data-comparison-status]").textContent = text; };
    function valid() {
        const fields = selectors(), values = chosen();
        return !!fields[0].value && !!fields[1].value && values.length >= 2 && values.length <= 3 && new Set(values).size === values.length;
    }
    function updateOptions() {
        const values = chosen();
        selectors().forEach(select => {
            [...select.options].forEach(option => {
                option.disabled = option.dataset.unresolved === "true" || !!option.value && option.value !== select.value && values.includes(option.value);
            });
        });
        root.querySelector("[data-compare-button]").disabled = !valid();
        root.querySelector("#comp-selection-status").textContent = valid() ?
            values.length + " different banks selected." : "Select at least two different banks. Each selection must be different.";
    }
    function initialize() {
        selectors().forEach(select => {
            [...select.options].forEach(option => {
                if (option.disabled && !option.value) option.dataset.unresolved = "true";
            });
        });
        submittedBanks = [...root.querySelectorAll("[data-comp-bank-card]")].map(e => e.dataset.compBankCard);
        root.querySelectorAll("[data-flag]").forEach(button => {
            button.addEventListener("focus",() => showTooltip(button));
            button.addEventListener("blur",() => { if (flag === button) hideTooltip(); });
        });
        updateOptions();
        window.SatisBankUI?.refresh(root);
    }
    function urlForSelection() {
        const url = new URL(root.querySelector("[data-comparison-form]").getAttribute("action"),location.origin);
        chosen().forEach(bank => url.searchParams.append("bank",bank));
        const service = root.querySelector("#comparison-service").value;
        if (service) url.searchParams.set("service",service);
        return url;
    }
    function hideTooltip() {
        if (tooltip) tooltip.hidden = true;
        flag?.setAttribute("aria-expanded","false");
        tooltip = null; flag = null; pinned = false;
    }
    function showTooltip(button,pin=false) {
        if (flag !== button) hideTooltip();
        flag = button; pinned = pin;
        tooltip = root.querySelector("#" + CSS.escape(button.getAttribute("aria-describedby")));
        tooltip.style.left = "8px";
        tooltip.style.top = "8px";
        tooltip.hidden = false;
        flag.setAttribute("aria-expanded","true");
        const target = button.getBoundingClientRect();
        const size = tooltip.getBoundingClientRect();
        tooltip.style.left = Math.max(8,Math.min(target.right-size.width,innerWidth-size.width-8)) + "px";
        tooltip.style.top = Math.max(8,Math.min(target.bottom+8,innerHeight-size.height-8)) + "px";
    }
    async function load(url,options={}) {
        if(options.method==="POST" && mutationPending)return;
        const mutationButtons=options.method==="POST"?[...root.querySelectorAll("[data-comparison-mutation] button[type=submit]")].map(e=>[e,e.disabled]):[];
        if(options.method==="POST"){mutationPending=true;mutationButtons.forEach(([e])=>e.disabled=true);}
        controller?.abort();
        controller = new AbortController();
        const current = ++sequence;
        hideTooltip();
        root.querySelector("[data-comparison-results]").setAttribute("aria-busy","true");
        message(options.method === "POST" ? "Updating saved comparison…" : "");
        try {
            const response = await fetch(url,{credentials:"same-origin",signal:controller.signal,...options});
            if (!response.ok) throw new Error("Unable to update this comparison. Check your selections or try again.");
            const html = new DOMParser().parseFromString(await response.text(),"text/html");
            const next = html.querySelector("[data-comparison]");
            if (!next) throw new Error("This action could not be completed. Please sign in or reload the page.");
            if (current !== sequence) return;
            root.innerHTML = next.innerHTML;
            root.style.setProperty("--comparison-columns",next.style.getPropertyValue("--comparison-columns"));
            root.dataset.feedback = next.dataset.feedback || "";
            if (options.push || options.method === "POST") history.pushState({},"",response.url || url);
            initialize();
            if(options.method === "POST")window.SatisBankUI?.consumeToasts(html);
            message("");
        } catch (error) {
            if (error.name !== "AbortError" && current === sequence) message(error.message);
        } finally {
            if(options.method==="POST"){mutationPending=false;mutationButtons.forEach(([e,disabled])=>{if(e.isConnected)e.disabled=disabled;});}
            if (current === sequence) root.querySelector("[data-comparison-results]").setAttribute("aria-busy","false");
        }
    }
    root.addEventListener("change",event => {
        if (event.target.matches("[data-bank-select]")) {
            updateOptions();
            if (submittedBanks.length && JSON.stringify(chosen()) !== JSON.stringify(submittedBanks)) {
                root.querySelector("[data-comparison-results]").hidden = true;
                root.querySelector("#comp-selection-status").textContent = "Select Compare Banks to update your new bank selections.";
                message("");
            }
        }
        if (event.target.id === "comparison-service" && valid() && submittedBanks.length &&
            JSON.stringify(chosen()) === JSON.stringify(submittedBanks)) load(urlForSelection(),{push:true});
    });
    root.addEventListener("submit",event => {
        const form = event.target;
        if (form.matches("[data-comparison-form]")) {
            event.preventDefault();
            if (!valid()) { updateOptions(); return; }
            load(urlForSelection(),{push:true});
        } else if (form.matches("[data-comparison-mutation]")) {
            event.preventDefault();
            load(form.getAttribute("action"),{method:"POST",body:new URLSearchParams(new FormData(form))});
        }
    });
    root.addEventListener("click",event => {
        const reset = event.target.closest("[data-reset-comparison]");
        const opening = event.target.closest("[data-open-comparison]");
        if ((reset || opening) && !event.ctrlKey && !event.metaKey && !event.shiftKey && event.button === 0) {
            event.preventDefault(); load((reset || opening).href,{push:true}); return;
        }
        const button = event.target.closest("[data-flag]");
        if (button) {
            if (flag === button && pinned) hideTooltip();
            else showTooltip(button,true);
        }
    });
    root.addEventListener("mouseover",event => {
        const button = event.target.closest("[data-flag]");
        if (button && !pinned) showTooltip(button);
    });
    root.addEventListener("mouseout",event => {
        if (flag && event.target.closest("[data-flag]") === flag && !flag.contains(event.relatedTarget) && !pinned && document.activeElement !== flag) hideTooltip();
    });
    document.addEventListener("click",event => {
        if (flag && !event.target.closest("[data-flag]") && !tooltip?.contains(event.target)) hideTooltip();
    });
    document.addEventListener("keydown",event => {
        if (event.key === "Escape" && tooltip) { hideTooltip(); event.stopPropagation(); }
    },true);
    addEventListener("resize",() => {
        if (flag && document.activeElement === flag) showTooltip(flag,pinned);
        else hideTooltip();
    });
    addEventListener("popstate",() => load(location.href));
    initialize();
})();

/* Refresh persisted saved states when returning through the browser cache. */
addEventListener("pageshow",event=>{if(event.persisted)location.reload();});
