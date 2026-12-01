/* Bank Profile progressive enhancement */
(() => {
    "use strict";

    const root = document.querySelector("[data-bank-profile]");
    if (!root) return;

    let searchQuery = new URL(location.href).searchParams.get("q") || "";
    const classification = root.querySelector("#bp-classification");
    const rows = [...root.querySelectorAll("[data-directory-entry]")];
    const panel = root.querySelector("[data-profile-panel]");
    const count = root.querySelector("[data-result-count]");

    let controller;
    let requestNumber = 0;
    let bookmarkPending=false;

    const normalized = value => value.trim().toLocaleLowerCase();
    const selection = () => new URL(location.href).searchParams;

    function filter() {
        const term = normalized(searchQuery);
        const category = classification.value;

        let matches = 0;

        rows.forEach(row => {
            const link = row.querySelector("[data-bank-link]");

            const match =
                normalized(row.dataset.search).includes(term) &&
                (!category || row.dataset.classification === category);

            if (match) matches++;

            row.hidden =
                !match &&
                link.getAttribute("aria-current") !== "true";

            const url = new URL(link.href);

            term
                ? url.searchParams.set("q", searchQuery.trim())
                : url.searchParams.delete("q");

            category
                ? url.searchParams.set("classification", category)
                : url.searchParams.delete("classification");

            link.href = url.href;
        });

        root.querySelector("[data-search-empty]").hidden = matches > 0;

        count.textContent =
            term || category ? matches + " matching banks" : "";
    }

    function updateSelected(url) {
        const params = new URL(url).searchParams;

        rows.forEach(row => {
            const link = row.querySelector("[data-bank-link]");

            const active =
                (
                    !!params.get("bank") &&
                    link.dataset.bankId === params.get("bank")
                ) ||
                (
                    !!params.get("inventory") &&
                    link.dataset.inventoryKey === params.get("inventory")
                );

            active
                ? link.setAttribute("aria-current", "true")
                : link.removeAttribute("aria-current");
        });

        filter();

        const selected = root.querySelector(
            '[data-bank-link][aria-current="true"]'
        );

        const list = root.querySelector("[data-bank-list]");

        if (selected && list) {
            const item = selected.getBoundingClientRect();
            const bounds = list.getBoundingClientRect();

            if (item.top < bounds.top) {
                list.scrollTop += item.top - bounds.top;
            } else if (item.bottom > bounds.bottom) {
                list.scrollTop += item.bottom - bounds.bottom;
            }
        }
    }

    async function load(url, options = {}) {
        controller?.abort();
        controller = new AbortController();

        const number = ++requestNumber;

        panel.setAttribute("aria-busy", "true");

        try {
            const response = await fetch(url, {
                credentials: "same-origin",
                signal: controller.signal,
                ...options
            });

            if (!response.ok) return false;

            const documentResult = new DOMParser().parseFromString(
                await response.text(),
                "text/html"
            );

            const next = documentResult.querySelector(
                "[data-profile-panel]"
            );

            if (!next || number !== requestNumber) {
                return false;
            }

            panel.innerHTML = next.innerHTML;
            if(options.method==="POST")window.SatisBankUI?.consumeToasts(documentResult);

            const destination = new URL(response.url || url);

            if (options.method !== "POST" && options.push) {
                history.pushState({}, "", destination);
            }

            updateSelected(destination);

            const selected = panel.querySelector("#bp-selected-name");

            if (options.focus) {
                selected?.focus({ preventScroll: true });
            }

            return true;

        } catch {
            return false;

        } finally {
            if (number === requestNumber) {
                panel.setAttribute("aria-busy", "false");
            }
        }
    }

    function clear() {
        searchQuery = "";
        classification.value = "";

        filter();
        classification._satisCombo?.input.focus();
        window.SatisBankUI?.refresh(root);
    }


    classification.addEventListener("change", filter);

    root.querySelector("[data-clear-search]")?.addEventListener("click", clear);

    root.querySelector("[data-clear-empty]")
        .addEventListener("click", clear);

    root.querySelector(".bp-directory-search")
        .addEventListener("submit", event => {
            event.preventDefault();
            filter();
        });

    root.addEventListener("click", event => {
        const link = event.target.closest("[data-bank-link]");

        if (
            !link ||
            event.button !== 0 ||
            event.ctrlKey ||
            event.metaKey ||
            event.shiftKey ||
            event.altKey
        ) {
            return;
        }

        event.preventDefault();

        const current = new URL(location.href);

        searchQuery.trim()
            ? current.searchParams.set("q", searchQuery.trim())
            : current.searchParams.delete("q");

        classification.value
            ? current.searchParams.set(
                "classification",
                classification.value
            )
            : current.searchParams.delete("classification");

        history.replaceState({}, "", current);

        load(link.href, {
            push: true,
            focus: true
        });
    });

    root.addEventListener("submit", async event => {
        const form = event.target.closest("[data-bookmark-form]");

        if (!form) return;

        event.preventDefault();

        if(bookmarkPending)return;
        bookmarkPending=true;const button=form.querySelector("button"),action=form.elements.action.value;
        button.disabled=true;
        const ok=await load(form.getAttribute("action"), {
            method: "POST",
            body: new URLSearchParams(new FormData(form))
        });
        bookmarkPending=false;if(button.isConnected)button.disabled=false;
        const status=panel.querySelector("[data-bookmark-status]");
        if(status)status.textContent=ok?"":(action==="remove"?"Unable to remove this item. Please try again.":"Unable to save this item. Please try again.");
    });

    addEventListener("popstate", () => {
        const params = selection();

        searchQuery = params.get("q") || "";
        classification.value = params.get("classification") || "";

        load(location.href);
    });

    filter();
    updateSelected(location.href);

})();
/* Refresh persisted saved states when returning through the browser cache. */
addEventListener("pageshow",event=>{if(event.persisted)location.reload();});
