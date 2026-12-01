/* Native keyboard-accessible selects; the existing Comparison route validates again. */
(() => {
    "use strict";
    const root = document.querySelector("[data-dashboard]");
    const form = root?.querySelector("[data-quick-comparison]");
    if (!form) return;
    const selects = [...form.querySelectorAll("select[name=bank]")];
    const button = form.querySelector("[data-compare-button]");
    const help = root.querySelector("#dash-compare-help");
    function update() {
        const chosen = selects.map(select => select.value).filter(Boolean);
        const unique = new Set(chosen).size === chosen.length;
        selects.forEach(select => {
            select.setCustomValidity("");
            [...select.options].forEach(option => {
                option.disabled = !!option.value && option.value !== select.value && chosen.includes(option.value);
            });
        });
        const valid = !!selects[0].value && !!selects[1].value && unique && chosen.length >= 2 && chosen.length <= 3;
        button.disabled = !valid;
        help.textContent = !unique ? "Choose different banks for each selection." :
            valid ? chosen.length + " different banks selected. Ready to compare." : "Select at least two different banks.";
        return valid;
    }
    selects.forEach(select => select.addEventListener("change", update));
    form.addEventListener("submit", event => {
        if (!update()) {
            event.preventDefault();
            help.textContent = "Choose two or three different banks before comparing.";
            selects.find(select => !select.value)?.focus();
            return;
        }
        // Omit the optional blank bank from GET parameters; keep form controls intact.
        const destination = new URL(form.action, location.origin);
        selects.filter(select => select.value).forEach(select => destination.searchParams.append("bank",select.value));
        event.preventDefault();
        button.disabled = true;
        button.textContent = "Opening comparison…";
        location.assign(destination);
    });
    addEventListener("pageshow", () => { button.innerHTML = 'Compare Banks <i class="ri-arrow-right-line" aria-hidden="true"></i>'; update(); });
    update();
})();

/* Existing bookmark form only: prevent repeat submission until navigation. */
document.querySelectorAll("[data-dash-bookmark]").forEach(form=>form.addEventListener("submit",event=>{if(form.dataset.pending){event.preventDefault();return;}form.dataset.pending="true";const button=form.querySelector("button");button.disabled=true;button.textContent="Saving...";}));

/* Refresh persisted saved states when returning through the browser cache. */
addEventListener("pageshow",event=>{if(event.persisted)location.reload();});
