/* Existing bookmark form only: prevent repeat submission until navigation. */
document.querySelectorAll("[data-dash-bookmark]").forEach(form=>form.addEventListener("submit",event=>{if(form.dataset.pending){event.preventDefault();return;}form.dataset.pending="true";const button=form.querySelector("button");button.disabled=true;button.textContent="Saving...";}));

/* Refresh persisted saved states when returning through the browser cache. */
addEventListener("pageshow",event=>{if(event.persisted)location.reload();});
