/* Profile only: native white dialogs, independent password controls and protected submits. */
(() => {
    "use strict";
    const root=document.querySelector("[data-profile]");
    if(!root||root.dataset.profileInitialized)return;
    root.dataset.profileInitialized="true";
    const $=s=>root.querySelector(s);
    let opener=null,pending=false;
    const dialog=kind=>$(kind==="edit"?"[data-profile-edit]":"[data-profile-password-dialog]");
    const account=()=>JSON.parse($("#profile-account-data")?.textContent||"{}");
    function clearPasswords(form) {
        form?.querySelectorAll("input[type=password],input[data-profile-sensitive]").forEach(e=>{e.value="";e.type="password";e.setCustomValidity("");});
        form?.querySelectorAll("[data-profile-password]").forEach(e=>{e.setAttribute("aria-pressed","false");e.setAttribute("aria-label","Show "+document.getElementById(e.dataset.profilePassword).labels[0].textContent.toLowerCase());e.querySelector("i").className="ri-eye-line";});
    }
    function clearErrors(form) {
        form.querySelectorAll("[aria-invalid]").forEach(e=>e.removeAttribute("aria-invalid"));
        form.querySelectorAll("[data-profile-field-error]").forEach(e=>{e.textContent="";e.hidden=true;});
        const alert=form.querySelector("[data-profile-form-errors]");alert.textContent="";alert.hidden=true;
    }
    function syncEmail() {
        const form=$('[data-profile-form="edit"]');if(!form)return;
        const changed=form.elements.email.value.trim().toLowerCase()!==(account().email||"").toLowerCase();
        $("[data-profile-email-verification]").hidden=!changed;form.elements.current_password.required=changed;
        if(!changed)clearPasswords(form);
    }
    function initialize() {
        const status=$("[data-profile-status]"),messages=new Set(["Your profile has been updated successfully.","Your password has been changed successfully.","Your banking preferences have been updated successfully."]);
        const feedback=[...document.querySelectorAll(".main-content > p[role=status]")].filter(e=>messages.has(e.textContent.trim()));
        if(status&&feedback.length){status.textContent=feedback.map(e=>e.textContent.trim()).join(" ");status.dataset.error="false";feedback.forEach(e=>e.remove());}
        root.querySelectorAll("[data-profile-password]").forEach(e=>document.getElementById(e.dataset.profilePassword).dataset.profileSensitive="true");
        syncEmail();
        const kind=root.dataset.profileDialog;
        if(kind){const modal=dialog(kind);modal.showModal();(modal.querySelector("[aria-invalid=true]")||modal.querySelector("input:not([type=hidden])")).focus();}
    }
    function open(kind) {
        opener=document.activeElement;const modal=dialog(kind),form=modal.querySelector("form");
        form.reset();clearPasswords(form);clearErrors(form);
        if(kind==="edit"){const original=account();for(const key of ["full_name","email","address"])form.elements[key].value=original[key]||"";syncEmail();}
        modal.showModal();form.querySelector("input:not([type=hidden])")?.focus();
    }
    function close(modal) {
        if(pending)return;
        const form=modal.querySelector("form");clearPasswords(form);form.reset();clearErrors(form);modal.close();
        const url=new URL(location.href);url.searchParams.delete("edit");url.searchParams.delete("password");history.replaceState({},"",url);
        const fallback=$(modal.matches("[data-profile-edit]")?'[data-profile-open="edit"]':'[data-profile-open="password"]');
        (opener?.isConnected?opener:fallback)?.focus();
    }
    root.addEventListener("click",event=>{
        const opening=event.target.closest("[data-profile-open]");
        if(opening&&!event.ctrlKey&&!event.metaKey&&!event.shiftKey&&event.button===0){event.preventDefault();if(!pending)open(opening.dataset.profileOpen);return;}
        if(event.target.closest("[data-profile-cancel]")){close(event.target.closest("dialog"));return;}
        const toggle=event.target.closest("[data-profile-password]");
        if(toggle){
            const input=document.getElementById(toggle.dataset.profilePassword),show=input.type==="password";
            input.type=show?"text":"password";toggle.setAttribute("aria-pressed",String(show));
            toggle.setAttribute("aria-label",(show?"Hide ":"Show ")+input.labels[0].textContent.toLowerCase());
            toggle.querySelector("i").className=show?"ri-eye-off-line":"ri-eye-line";
        }
    });
    root.addEventListener("cancel",event=>{if(event.target.matches("dialog")){event.preventDefault();close(event.target);}},true);
    root.addEventListener("input",event=>{
        if(event.target.name==="email")syncEmail();
        const form=event.target.closest('[data-profile-form="password"]');
        if(form){const confirm=form.elements.confirm_new_password;confirm.setCustomValidity(confirm.value&&confirm.value!==form.elements.new_password.value?"New passwords do not match.":"");}
    });
    root.addEventListener("submit",async event=>{
        const form=event.target.closest("[data-profile-form]");if(!form)return;
        event.preventDefault();if(pending||!form.reportValidity())return;
        const body=new URLSearchParams(new FormData(form)),kind=form.dataset.profileForm,label=kind==="edit"?"Saving your changes...":"Updating password...";
        pending=true;form.setAttribute("aria-busy","true");const controls=[...form.querySelectorAll("button")].map(e=>[e,e.disabled,e.textContent]);
        controls.forEach(([e])=>e.disabled=true);const submit=form.querySelector('[type=submit]');submit.textContent=label;
        try{
            const response=await fetch(form.getAttribute("action"),{method:"POST",body,credentials:"same-origin"});
            const html=new DOMParser().parseFromString(await response.text(),"text/html"),next=html.querySelector("[data-profile]");
            if(!next||next.dataset.profileOwner!==root.dataset.profileOwner||(!response.ok&&response.status!==422))throw new Error(kind==="edit"?"Unable to update your profile. Please try again.":"Unable to change your password. Please try again.");
            root.querySelectorAll("dialog[open]").forEach(e=>e.close());root.innerHTML=next.innerHTML;root.dataset.profileDialog=next.dataset.profileDialog;root.dataset.profileFeedback=next.dataset.profileFeedback;
            // Existing header receives only the server-rendered account label from its unchanged component.
            const currentName=document.querySelector(".top-header .profile-chip span"),newName=html.querySelector(".top-header .profile-chip span");
            if(currentName&&newName)currentName.textContent=newName.textContent;
            initialize();
            if(response.ok){
                const status=$("[data-profile-status]");status.textContent=next.dataset.profileFeedback;status.dataset.error="false";
                root.querySelector(kind==="edit"?"[data-edit-profile]":'[data-profile-open="password"]').focus();
                const url=new URL(location.href);url.searchParams.delete("edit");url.searchParams.delete("password");history.replaceState({},"",url);

            }
        }catch(error){
            const alert=form.querySelector("[data-profile-form-errors]");alert.textContent=error.message;alert.hidden=false;
            clearPasswords(form);
        }finally{pending=false;if(form.isConnected){form.removeAttribute("aria-busy");controls.forEach(([e,disabled,text])=>{e.disabled=disabled;if(e===submit)e.textContent=text;});}}
    });
    addEventListener("pagehide",()=>root.querySelectorAll("[data-profile-form]").forEach(clearPasswords));
    addEventListener("pageshow",event=>{if(event.persisted)location.reload();});
    initialize();
})();
