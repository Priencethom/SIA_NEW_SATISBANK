/* Local Help Center only. Static DOM content is the single rendered search source. */
(() => {
    "use strict";
    const root = document.querySelector("[data-help-root]");
    if (!root || root.dataset.helpReady) return;
    root.dataset.helpReady = "true";
    const search = root.querySelector("[data-help-search]");
    const count = root.querySelector("[data-help-count]");
    const empty = root.querySelector("[data-help-empty]");
    const clearSearch = root.querySelector("[data-help-clear-search]");
    const categoryNames = new Map([...root.querySelectorAll("[data-help-category]")].map(e => [e.dataset.helpCategory, e.dataset.helpCategoryName]));
    const normalize = value => value.trim().replace(/\s+/g, " ").toLocaleLowerCase();
    const items = [...root.querySelectorAll("[data-help-faq]")].map(element => ({
        element,
        category: element.dataset.helpFaqCategory,
        text: normalize(element.textContent + " " + element.dataset.helpKeywords + " " + categoryNames.get(element.dataset.helpFaqCategory)),
        button: element.querySelector("[data-help-toggle]"),
        answer: element.querySelector(".hc-answer")
    }));
    let category = "all";
    function expand(item, open) {
        item.button.setAttribute("aria-expanded", String(open));
        item.answer.hidden = !open;
        item.button.querySelector("[data-help-chevron]").className = open ? "ri-arrow-up-s-line" : "ri-arrow-down-s-line";
    }
    function render() {
        const term = normalize(search.value);
        let matches = 0;
        items.forEach(item => {
            const visible = (category === "all" || category === item.category) && item.text.includes(term);
            item.element.hidden = !visible;
            if (!visible) expand(item, false);
            if (visible) matches += 1;
        });
        count.textContent = !term && category === "all" ? "Showing " + matches + " help topics" : matches + (matches === 1 ? " help topic found" : " help topics found");
        empty.hidden = matches !== 0;
        clearSearch.hidden = search.value.length === 0;
        root.querySelectorAll("[data-help-clear-filters]").forEach(e => {
            if (e.closest("[data-help-empty]")) return;
            e.hidden = !search.value && category === "all";
        });
        root.querySelectorAll("[data-help-filter]").forEach(e => e.setAttribute("aria-pressed", String(e.dataset.helpFilter === category)));
        root.querySelectorAll("[data-help-category]").forEach(e => e.setAttribute("aria-pressed", String(e.dataset.helpCategory === category)));
    }
    function selectCategory(next, scroll) {
        if (next !== "all" && !categoryNames.has(next)) return;
        category = next;
        render();
        if (scroll) {
            const section = root.querySelector("[data-help-section=faqs]");
            section.scrollIntoView({block: "start", behavior: "auto"});
            root.querySelector("[data-help-filter][aria-pressed=true]").focus({preventScroll: true});
        }
    }
    search.addEventListener("input", render);
    clearSearch.addEventListener("click", () => {search.value = ""; render(); search.focus();});
    root.querySelectorAll("[data-help-clear-filters]").forEach(e => e.addEventListener("click", () => {category = "all"; search.value = ""; render(); search.focus();}));
    root.querySelectorAll("[data-help-filter]").forEach(e => e.addEventListener("click", () => selectCategory(e.dataset.helpFilter, false)));
    root.querySelectorAll("[data-help-category]").forEach(e => e.addEventListener("click", () => selectCategory(e.dataset.helpCategory, true)));
    items.forEach(item => item.button.addEventListener("click", () => expand(item, item.button.getAttribute("aria-expanded") !== "true")));
    render();
})();
