/* Progressive Recommendations interactions; scores always come from Phase 7. */
(() => {
    "use strict";
    const root = document.querySelector("[data-recommendations]");
    if (!root) return;
    let requestController, sequence = 0, bankOptions = [];
    const selected = new Map();
    const query = selector => root.querySelector(selector);
    function announce(message, visible=false) {
        const node = query("[data-rec-status]");node.textContent = message;
        node.toggleAttribute("data-visible",visible);
    }
    function closeHelp() {
        root.querySelectorAll("[data-rec-help]").forEach(button => {
            button.setAttribute("aria-expanded","false");
            document.getElementById(button.getAttribute("aria-controls")).hidden = true;
        });
    }
    function showHelp(button) {
        closeHelp();button.setAttribute("aria-expanded","true");
        document.getElementById(button.getAttribute("aria-controls")).hidden = false;
    }
    function initialize() {
        bankOptions = [...query("#rec-bank").children].map(node => node.cloneNode(true));
        paintSelection();
    }
    function searchOptions() {
        const term = query("#rec-search").value.trim().toLocaleLowerCase();
        const select = query("#rec-bank"), value = select.value;
        const matches = option => !option.value || option.value === value ||
            (option.dataset.search || option.textContent).toLocaleLowerCase().includes(term);
        const options = bankOptions.map(node => {
            const clone = node.cloneNode(true);
            if (clone.tagName === "OPTGROUP") {
                [...clone.children].forEach(option => { if (!matches(option)) option.remove(); });
                return clone.children.length ? clone : null;
            }
            return matches(clone) ? clone : null;
        }).filter(Boolean);
        select.replaceChildren(...options);select.value = value;
    }
    function paintSelection() {
        const bar = query("[data-rec-comparison]"), list = query("[data-rec-selections]");
        list.replaceChildren();bar.hidden = selected.size === 0;
        selected.forEach((name,id) => {
            const row = document.createElement("li"), label = document.createElement("span"), button = document.createElement("button");
            label.textContent = name;button.type = "button";button.textContent = "×";
            button.dataset.recRemove = id;button.setAttribute("aria-label","Remove "+name+" from comparison");
            row.append(label,button);list.append(row);
        });
        query("[data-rec-selection-count]").textContent = selected.size;
        const link = query("[data-rec-compare-selected]"), url = new URL(link.getAttribute("href"),location.origin);
        url.search = "";selected.forEach((name,id) => url.searchParams.append("bank",id));
        link.href = url;link.setAttribute("aria-disabled",String(selected.size < 2));
        root.querySelectorAll("[data-rec-compare]").forEach(link => {
            const active = selected.has(link.closest("[data-rec-bank]").dataset.recBank);
            link.textContent = active ? "Remove from Comparison" : "Add to Comparison";
            link.setAttribute("aria-pressed",String(active));
        });
    }
    function filtersChanged() {
        requestController?.abort();sequence++;
        query("[data-rec-results]").hidden = true;
        const button = query("[data-rec-filters] button[type=submit]");
        button.disabled = false;button.textContent = "Apply Filters";
        announce("Filters changed. Apply Filters to update recommendations.");
    }
    function destination() {
        const form = query("[data-rec-filters]"), url = new URL(form.getAttribute("action"),location.origin);
        new FormData(form).forEach((value,key) => { if (value) url.searchParams.append(key,value); });
        return url;
    }
    async function load(url,push=true,form=null) {
        requestController?.abort();requestController = new AbortController();
        const serial = ++sequence;
        const bookmarkAction = form?.querySelector('[name=action]').value;
        const button = form?.querySelector("button[type=submit]") || query("[data-rec-filters] button[type=submit]");
        button.disabled = true;
        query("[data-rec-results]").setAttribute("aria-busy","true");
        announce(form ? "Saving bookmark." : "Loading recommendations.");
        try {
            const response = await fetch(url,{method:form ? "POST" : "GET",body:form ? new FormData(form) : undefined,
                credentials:"same-origin",signal:requestController.signal});
            const html = new DOMParser().parseFromString(await response.text(),"text/html"), next = html.querySelector("[data-recommendations]");
            if (serial !== sequence) return;
            if (!response.ok && response.status !== 503) throw new Error("Recommendations could not be loaded. Check your filters or retry.");
            if (!next) throw new Error("Please sign in again or reload Recommendations.");
            if (root.dataset.recOwner !== next.dataset.recOwner) selected.clear();
            root.dataset.recOwner = next.dataset.recOwner;root.innerHTML = next.innerHTML;
            if (push) history.pushState({},"",response.url || url);
            initialize();
            if (form) announce(response.ok ? (bookmarkAction === "remove" ? "Bank removed from your bookmarks." : "Bank added to your bookmarks.") : "Unable to update the bookmark. Retry.",true);
            else announce(response.ok ? "Recommendations updated using your saved preferences." : "Unable to load Recommendations. Retry.",!response.ok);
        } catch (error) {
            if (error.name !== "AbortError" && serial === sequence) announce(error.message,true);
        } finally {
            if (serial === sequence) {
                query("[data-rec-results]").setAttribute("aria-busy","false");
                const submit = query("[data-rec-filters] button[type=submit]");
                submit.disabled = query("#rec-bank").disabled;
                if (button.isConnected && form) button.disabled = false;
            }
        }
    }
    root.addEventListener("input",event => {
        if (event.target.matches("#rec-search")) { searchOptions();filtersChanged(); }
    });
    root.addEventListener("change",event => {
        if (event.target.closest("[data-rec-filters]")) filtersChanged();
    });
    let bookmarkPending=false;
    root.addEventListener("submit",async event => {
        if (event.target.matches("[data-rec-filters]")) { event.preventDefault();load(destination()); }
        else if (event.target.matches("[data-rec-bookmark]")) { event.preventDefault();if(bookmarkPending)return;bookmarkPending=true;await load(event.target.getAttribute("action"),false,event.target);bookmarkPending=false; }
    });
    root.addEventListener("click",event => {
        const clear = event.target.closest("[data-rec-clear]");
        if (clear) { query("#rec-search").value="";searchOptions();filtersChanged();query("#rec-search").focus();return; }
        const link = event.target.closest("[data-rec-reset],[data-rec-page]");
        if (link && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey && event.button===0) {
            event.preventDefault();load(link.href);return;
        }
        const add = event.target.closest("[data-rec-compare]");
        if (add && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey && event.button===0) {
            event.preventDefault();
            const card = add.closest("[data-rec-bank]"), id = card.dataset.recBank;
            if (selected.has(id)) selected.delete(id);
            else if (selected.size < 3) selected.set(id,card.dataset.recBankName);
            else { query("[data-rec-comparison-status]").textContent="You can compare up to three banks at a time.";return; }
            query("[data-rec-comparison-status]").textContent="";paintSelection();return;
        }
        const remove = event.target.closest("[data-rec-remove]");
        if (remove) { selected.delete(remove.dataset.recRemove);paintSelection();return; }
        if (event.target.closest("[data-rec-compare-selected][aria-disabled=true]")) event.preventDefault();
    });
    root.addEventListener("mouseover",event => {
        const button = event.target.closest("[data-rec-help]");if (button) showHelp(button);
    });
    root.addEventListener("mouseout",event => {
        if (event.target.closest("[data-rec-help]") && !event.relatedTarget?.closest?.("[data-rec-help]") &&
            !document.activeElement?.matches("[data-rec-help]")) closeHelp();
    });
    root.addEventListener("focusin",event => {
        if (event.target.matches("[data-rec-help]")) showHelp(event.target);else closeHelp();
    });
    document.addEventListener("click",event => {
        const button = event.target.closest("[data-rec-help]");if (button && root.contains(button)) showHelp(button);else closeHelp();
    });
    document.addEventListener("keydown",event => { if (event.key==="Escape") closeHelp(); });
    addEventListener("popstate",() => load(location.href,false));
    initialize();
})();

/* Refresh persisted saved states when returning through the browser cache. */
addEventListener("pageshow",event=>{if(event.persisted)location.reload();});
