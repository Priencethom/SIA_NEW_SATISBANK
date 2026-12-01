/* Public instructional tour: no protected pages, API requests or account data. */
(() => {
 "use strict";
 const dialog=document.querySelector("[data-quick-tour]"),open=document.querySelector("[data-tour-open]");
 if(!dialog || !open)return;
 const steps=[
 ["Dashboard","ri-home-5-line","Get an overview of eligible satisfaction research, rankings and personal matches when available.","Start by exploring the available information. Create an account when you want to save your preferences."],
 ["Comparison","ri-scales-3-line","Choose two or three different banks and compare available services, products, financial disclosures and research side by side.","Use the Service Category filter to narrow the comparison. Signed-in users can save their selections."],
 ["Analytics","ri-bar-chart-line","Explore available satisfaction, trust, service quality, digital banking and feedback evidence.","Verified sources and explicitly labelled synthetic demonstrations are kept separate."],
 ["Recommendations","ri-focus-3-line","Find preference-based bank matches supported by sufficient verified evidence.","Create your account and answer the existing eight-question questionnaire about your needs, services and priorities. Personal matches appear only when evidence meets eligibility rules."],
 ["Bank Profile","ri-bank-line","Browse bank identities and review eligible services, products, research and confirmed branch information where available.","Catalog listings alone do not establish current bank operation, safety or local branch presence."],
 ["Nearby Banks","ri-map-pin-line","Use explicit browser location permission or select a Pangasinan city or municipality to explore confirmed branches.","Distances are straight-line estimates. You can decline location access and use manual selection."],
 ["Save Banks","ri-bookmark-line","Revisit your saved banks and saved two-bank or three-bank comparisons from Bookmarks.","Sign in to save items. Reopening a comparison uses current eligible information and your latest preferences."],
 ["Profile","ri-user-line","Manage your personal information, banking questionnaire and account password.","Your account details stay private. This public tour does not open protected account screens."],
 ["How It Works","ri-information-line","Learn how the system uses sources, verification, customer research, preference matching and evidence coverage.","Register and set your preferences when ready, then explore and compare banks. SatisBank is an academic information system; confirm current banking terms directly with the bank."]
 ];
 let step=0;
 function paint() {
  const [title,icon,text,tip]=steps[step];
  dialog.querySelector("#tour-title").textContent=title;dialog.querySelector("[data-tour-icon]").className=icon;
  dialog.querySelector("#tour-description").textContent=text;dialog.querySelector("[data-tour-tip]").textContent=tip;
  dialog.querySelector("[data-tour-progress]").textContent="Step "+(step+1)+" of "+steps.length;
  dialog.querySelector("[data-tour-previous]").disabled=step===0;
  dialog.querySelector("[data-tour-next]").hidden=step===steps.length-1;
  dialog.querySelector("[data-tour-finish]").hidden=step!==steps.length-1;
 }
 function close(){dialog.close();open.focus();}
 open.addEventListener("click",()=>{step=0;paint();dialog.showModal();});
 dialog.querySelectorAll("[data-tour-exit],[data-tour-finish]").forEach(b=>b.addEventListener("click",close));
 dialog.querySelector("[data-tour-next]").addEventListener("click",()=>{step=Math.min(step+1,steps.length-1);paint();if(step===steps.length-1)dialog.querySelector("[data-tour-finish]").focus();});
 dialog.querySelector("[data-tour-previous]").addEventListener("click",()=>{step=Math.max(step-1,0);paint();if(step===0)dialog.querySelector("[data-tour-next]").focus();});
 dialog.addEventListener("close",()=>open.focus());
})();
