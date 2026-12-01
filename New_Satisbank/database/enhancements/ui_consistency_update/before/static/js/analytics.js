/* Progressive Analytics filtering. Native server-rendered form remains functional. */
(() => {
    "use strict";
    const root = document.querySelector("[data-analytics]");
    if (!root) return;
    let options = [];
    let controller;
    let sequence = 0;
    function announce(text,error=false) {
        const node = root.querySelector("[data-analytics-status]");
        node.textContent = text;
        error ? node.setAttribute("data-error","") : node.removeAttribute("data-error");
    }
    function metric() {
        const key = root.querySelector("[data-bank-metric-select]").value;
        root.querySelectorAll("[data-bank-metric]").forEach(panel => { panel.hidden = panel.dataset.bankMetric !== key; });
    }
    function initialize() {
        options = [...root.querySelector("#analytics-bank").options].map(option => option.cloneNode(true));
        metric();
    }
    function destination() {
        const form = root.querySelector("[data-analytics-filters]");
        const url = new URL(form.getAttribute("action"),location.origin);
        new FormData(form).forEach((value,key) => { if (value) url.searchParams.append(key,value); });
        return url;
    }
    async function load(url,push=false,reset=false) {
        controller?.abort();controller = new AbortController();
        const current = ++sequence;
        const previous = root.querySelector("[data-bank-metric-select]").value;
        root.querySelector("[data-analytics-results]").setAttribute("aria-busy","true");
        const button = root.querySelector("[data-analytics-filters] button[type=submit]");
        button.disabled = true;button.textContent = "Applying…";
        announce("Loading Analytics.");
        try {
            const response = await fetch(url,{credentials:"same-origin",signal:controller.signal});
            if (!response.ok) throw new Error("Analytics could not be loaded. Check your filters or try again.");
            const page = new DOMParser().parseFromString(await response.text(),"text/html");
            const next = page.querySelector("[data-analytics]");
            if (!next) throw new Error("Please sign in again or reload Analytics.");
            if (current !== sequence) return;
            root.innerHTML = next.innerHTML;
            if (push) history.pushState({},"",response.url || url);
            initialize();
            if (!reset) { root.querySelector("[data-bank-metric-select]").value = previous;metric(); }
            announce("Analytics filters applied. Research sources remain separate.");
        } catch (error) {
            if (error.name !== "AbortError" && current === sequence) announce(error.message,true);
        } finally {
            if (current === sequence) {
                root.querySelector("[data-analytics-results]").setAttribute("aria-busy","false");
                const button = root.querySelector("[data-analytics-filters] button[type=submit]");
                button.disabled = false;button.textContent = "Apply Filters";
            }
        }
    }
    root.addEventListener("input",event => {
        if (!event.target.matches("[data-analytics-bank-search]")) return;
        const select = root.querySelector("#analytics-bank"),current = select.value;
        const term = event.target.value.trim().toLocaleLowerCase();
        select.replaceChildren(...options.filter(option => !option.value || option.value === current ||
            (option.dataset.search || option.textContent).toLocaleLowerCase().includes(term)).map(option => option.cloneNode(true)));
        select.value = current;
    });
    root.addEventListener("change",event => {
        if (event.target.matches("[data-bank-metric-select]")) { metric();return; }
        if (!event.target.closest("[data-analytics-filters]")) return;
        controller?.abort();sequence++;
        root.querySelector("[data-analytics-results]").hidden = true;
        const button = root.querySelector("[data-analytics-filters] button[type=submit]");
        button.disabled = false;button.textContent = "Apply Filters";
        announce("Filters changed. Apply Filters to update the analysis.");
    });
    root.addEventListener("submit",event => {
        if (!event.target.matches("[data-analytics-filters]")) return;
        event.preventDefault();load(destination(),true);
    });
    root.addEventListener("click",event => {
        const link = event.target.closest("[data-reset-analytics],[data-analytics-link]");
        if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
        event.preventDefault();load(link.href,true,link.hasAttribute("data-reset-analytics"));
    });
    addEventListener("popstate",() => load(location.href));
    initialize();
})();
