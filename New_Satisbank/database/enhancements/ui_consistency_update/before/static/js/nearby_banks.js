/* Nearby Banks: one map, two location methods, in-memory GPS only. */
(() => {
    "use strict";
    const root=document.querySelector("[data-nearby-banks]"), Core=window.SatisNearbyCore;
    if (!root || !Core || root.dataset.nbInitialized) return;
    root.dataset.nbInitialized="true";
    const data=JSON.parse(document.getElementById("nb-data").textContent);
    const $=selector=>root.querySelector(selector);
    const state={mode:data.filters.mode,position:null,pending:false,request:0,selected:data.selected,visible:[],
        filters:{...data.filters},manualLocality:data.filters.mode==="manual" ? data.filters.locality : "",expanded:false,touchDrag:false};
    let map=null,branchLayer=null,userMarker=null,accuracyCircle=null,tileLayer=null,resizeFrame;
    const markers=new Map(),cards=new Map();
    const localityOptions=[...$("#nb-location-locality").options].map(option=>option.cloneNode(true));
    const sortNames={nearest:"Nearest First",farthest:"Farthest First",az:"Bank Name A–Z",za:"Bank Name Z–A"};
    function element(tag,className,text) {
        const node=document.createElement(tag);
        if (className) node.className=className;
        if (text!==undefined) node.textContent=text;
        return node;
    }
    function button(text,className="nb-button nb-secondary") {
        const node=element("button",className,text);node.type="button";return node;
    }
    function link(text,url,className="nb-button") {
        const node=element("a",className,text);node.href=url;return node;
    }
    function status(title,message,kind="info") {
        $("[data-nb-location-status-title]").textContent=title;
        $("[data-nb-location-status-message]").textContent=message;
        $("[data-nb-location-status]").dataset.kind=kind;
    }
    function clearPosition() {
        state.position=null;
        if (userMarker) {userMarker.remove();userMarker=null;}
        if (accuracyCircle) {accuracyCircle.remove();accuracyCircle=null;}
        $("[data-nb-location-info]").hidden=true;
        $("[data-nb-user-legend]").hidden=true;
        $("[data-nb-recenter]").disabled=true;
    }
    function setManualLocality(value) {
        const select=$("#nb-location-locality");
        if (![...select.options].some(option=>option.value===value)) {
            select.replaceChildren(...localityOptions.map(option=>option.cloneNode(true)));
            $("[data-nb-locality-search]").value="";
        }
        state.manualLocality=value;select.value=value;$("#nb-filter-locality").value=value;
    }
    function synchronizeControls() {
        const located=state.mode==="current" && state.position!==null;
        $("#nb-location-locality").disabled=state.mode!=="manual" || !data.ready;
        $("#nb-location-locality").required=state.mode==="manual";
        $("[data-nb-manual]").hidden=state.mode!=="manual";
        $("#nb-radius").disabled=!located || !data.ready;
        $("#nb-filter-locality").options[0].disabled=state.mode==="manual";
        [...$("#nb-sort").options].forEach(option=>{
            option.disabled=!data.ready || (!located && ["nearest","farthest"].includes(option.value));
        });
        if (!located) {
            $("#nb-radius").value="";state.filters.radius="";
            if (["nearest","farthest"].includes($("#nb-sort").value)) $("#nb-sort").value="az";
        }
        $("#nb-detect").type=state.mode==="manual" ? "submit" : "button";
        $("#nb-detect").textContent=state.pending ? "Detecting..." : state.mode==="manual" ? "Find Banks" : "Detect My Location";
        $("#nb-detect").disabled=state.pending || !data.ready;
        $("[data-nb-refresh]").disabled=state.pending || !data.ready;
        $("[data-nb-location-retry]").disabled=state.pending || !data.ready;
        $("[data-nb-filters] [name=mode]").value=state.mode;
        $("[data-nb-recenter]").disabled=!located || !map;
        $("[data-nb-user-legend]").hidden=!located || !map;
    }
    function chooseMode(mode) {
        state.mode=mode;state.request++;state.pending=false;clearPosition();
        root.querySelectorAll("input[type=radio][name=mode]").forEach(input=>{input.checked=input.value===mode;});
        state.filters.mode=mode;$("#nb-sort").value="az";$("#nb-radius").value="";
        $("[data-nb-location-retry]").hidden=true;$("[data-nb-manual-switch]").hidden=true;
        if (mode==="manual") {
            state.manualLocality=$("#nb-location-locality").value || $("#nb-filter-locality").value;
            setManualLocality(state.manualLocality);
            status("Select a City or Municipality","Explore verified branches in the selected area. No location permission is required.");
        } else status("Find Banks Near You","Choose Detect My Location to request a one-time position.");
        synchronizeControls();applyFilters(true);
    }
    function showLocationError(code) {
        clearPosition();state.pending=false;synchronizeControls();
        const messages={
            denied:["Location Access Denied","Allow location access or select a city or municipality to continue exploring bank branches."],
            timeout:["Unable to Detect Your Location","Location detection timed out. Try again or select a city or municipality."],
            unavailable:["Unable to Detect Your Location","Your current location could not be detected. Try again or select a city or municipality."],
            unsupported:["Unable to Detect Your Location","Location detection is not supported by your browser. Select a city or municipality instead."],
            invalid:["Unable to Detect Your Location","The browser returned invalid coordinates. Try again or select a city or municipality."],
            insecure:["Unable to Detect Your Location","Use localhost, 127.0.0.1 or a secure connection for browser geolocation, or select a city or municipality."]
        };
        status(...messages[code] || messages.unavailable,"error");
        $("[data-nb-location-retry]").hidden=false;$("[data-nb-manual-switch]").hidden=false;
        applyFilters();
    }
    function detectLocation() {
        if (state.pending || state.mode!=="current" || !data.ready) return;
        if (!window.isSecureContext) {showLocationError("insecure");return;}
        if (!navigator.geolocation) {showLocationError("unsupported");return;}
        state.pending=true;const request=++state.request;synchronizeControls();
        status("Detecting Your Location","Detecting your current location...");
        $("[data-nb-location-retry]").hidden=true;$("[data-nb-manual-switch]").hidden=true;
        try {
            navigator.geolocation.getCurrentPosition(position=>{
                if (request!==state.request || state.mode!=="current") return;
                const {latitude,longitude,accuracy}=position.coords || {};
                if (!Core.validCoordinates(latitude,longitude)) {showLocationError("invalid");return;}
                state.pending=false;state.position={latitude,longitude,accuracy:typeof accuracy==="number"&&Number.isFinite(accuracy)&&accuracy>=0?accuracy:null};
                $("[data-nb-location-info]").hidden=false;
                $("[data-nb-detected-message]").textContent="Current location detected.";
                $("[data-nb-accuracy]").textContent=state.position.accuracy===null ? "Accuracy was not reported by your browser." :
                    "Browser-reported accuracy: ±"+Math.round(accuracy).toLocaleString()+" m";
                const low=state.position.accuracy!==null && state.position.accuracy>1000;
                status("Location Detected",low ? "Location accuracy is low. Distances are approximate; refresh or select a municipality if needed." :
                    "Your current location is available temporarily in this page.",low ? "warning" : "success");
                $("#nb-sort").value="nearest";synchronizeControls();updateUserMarker();applyFilters();
                if (map) map.setView([latitude,longitude],low?11:14,{animate:false});
            },error=>{
                if (request!==state.request || state.mode!=="current") return;
                showLocationError(error.code===1?"denied":error.code===3?"timeout":"unavailable");
            },{enableHighAccuracy:true,timeout:15000,maximumAge:0});
        } catch {showLocationError("unavailable");}
    }
    function updateUserMarker() {
        if (!map || !state.position || state.mode!=="current") return;
        const point=[state.position.latitude,state.position.longitude];
        if (userMarker) userMarker.setLatLng(point);
        else userMarker=L.circleMarker(point,{radius:8,color:"#fff",weight:3,fillColor:"#0052cc",fillOpacity:1})
            .bindPopup(element("strong",null,"Your Current Location")).addTo(map);
        if (state.position.accuracy!==null) {
            if (accuracyCircle) accuracyCircle.setLatLng(point).setRadius(state.position.accuracy);
            else accuracyCircle=L.circle(point,{radius:state.position.accuracy,color:"#0052cc",weight:1,fillOpacity:.08,interactive:false}).addTo(map);
        } else if (accuracyCircle) {accuracyCircle.remove();accuracyCircle=null;}
    }
    function ratingText(branch) {
        return branch.rating.value===null ? "Bank Satisfaction: N/A" :
            "Bank Satisfaction: "+Number(branch.rating.value).toFixed(2)+" / "+branch.rating.high;
    }
    function branchContent(branch,popup=false) {
        const container=element(popup?"div":"article",popup?"nb-popup":"nb-branch-card");
        if (!popup) {container.dataset.nbCard="";container.dataset.nbBranch=branch.branch_id;container.id="nb-branch-"+branch.branch_id;}
        const heading=element("div","nb-bank-heading"),title=element("div");
        if (branch.logo) {
            const image=element("img","nb-bank-logo");image.src=branch.logo;image.alt=branch.bank_name+" logo";image.width=42;image.height=42;heading.append(image);
        } else {const fallback=element("span","nb-bank-logo nb-logo-fallback","⌂");fallback.setAttribute("role","img");fallback.setAttribute("aria-label","Bank logo unavailable");heading.append(fallback);}
        title.append(element("h3",null,branch.bank_name),element("p",null,branch.branch_name));heading.append(title);
        container.append(heading,element("p","nb-address",branch.address),element("p","nb-locality",branch.locality));
        const distance=element("p","nb-distance",branch.distance!==null ? Core.distanceLabel(branch.distance) :
            state.mode==="manual" ? "Distance not applicable in manual mode" : "Detect your location to calculate distance");
        distance.dataset.nbDistance="";container.append(distance);
        const rating=element("p","nb-rating",ratingText(branch));
        rating.append(element("small",null,branch.rating.value===null ? "No verified customer satisfaction rating is currently available." :
            "Scale "+branch.rating.low+"–"+branch.rating.high+" · "+branch.rating.n+" valid observations · Bank-level research"));
        container.append(rating);
        if (!popup) {const show=button("Show on Map","nb-map-select");show.dataset.nbSelect=branch.branch_id;container.append(show);}
        const actions=element("div","nb-branch-actions"),url=Core.directionURL(branch.latitude,branch.longitude);
        if (url) {const directions=link("Get Directions",url);directions.target="_blank";directions.rel="noopener noreferrer";actions.append(directions);}
        else {const disabled=button("Directions Unavailable");disabled.disabled=true;actions.append(disabled);}
        actions.append(link("View Bank Profile",branch.profile_url,"nb-button nb-secondary"));container.append(actions);
        return container;
    }
    function branchIcon(selected) {
        return L.divIcon({className:"nb-branch-marker"+(selected?" nb-marker-selected":""),html:'<span class="nb-pin" aria-hidden="true"></span>',iconSize:[24,30],iconAnchor:[12,26],popupAnchor:[0,-25]});
    }
    function selectBranch(id,fromMap=false) {
        const branch=state.visible.find(row=>row.branch_id===id);
        if (!branch) return;
        state.selected=id;
        cards.forEach((node,key)=>{
            const active=key===id;node.classList.toggle("nb-selected",active);
            node.querySelector("[data-nb-select]").setAttribute("aria-pressed",String(active));
            node.querySelector("[data-nb-select]").textContent=active?"Selected on Map":"Show on Map";
        });
        markers.forEach((marker,key)=>marker.setIcon(branchIcon(key===id)));
        const marker=markers.get(id);
        if (marker && map) {
            if (!fromMap) map.setView([branch.latitude,branch.longitude],Math.max(map.getZoom(),15),{animate:false});
            marker.openPopup();
        }
        if (fromMap) {
            const card=cards.get(id),list=$("[data-nb-branch-list]");
            const a=card.getBoundingClientRect(),b=list.getBoundingClientRect();
            if (a.top<b.top || a.bottom>b.bottom) list.scrollTop+=a.top-b.top-5;
        }
    }
    function emptyMessage() {
        if (!data.ready) return ["Unable to Load Bank Branches","We could not retrieve bank branch information. Please try again."];
        if (state.mode==="manual" && !state.filters.locality) return ["Select a City or Municipality","Choose an approved Pangasinan locality to explore its verified branches."];
        if (state.filters.bank && !data.branches.some(b=>b.bank_id===state.filters.bank))
            return ["No Verified Branch Locations","No verified branch locations are currently available for this bank."];
        if (state.mode==="manual" && !data.branches.some(b=>b.locality_id===state.filters.locality))
            return ["No Branches Available in This Area","No verified bank branch locations are currently available for the selected municipality."];
        if (!data.branches.length) return ["Branch Information Pending","Verified bank branch locations will appear once sufficient location information is available."];
        if (state.position && state.filters.radius) return ["No Nearby Branches Found","Try increasing your search distance or adjusting your filters."];
        return ["No Matching Bank Branches","Try adjusting your search or filters."];
    }
    function applyFilters(fit=false) {
        state.filters={mode:state.mode,q:$("#nb-search").value.trim(),bank:$("#nb-bank").value,
            locality:$("#nb-filter-locality").value,radius:$("#nb-radius").disabled?"":$("#nb-radius").value,sort:$("#nb-sort").value};
        state.visible=Core.select(data.branches,state.filters,state.position);
        if (!state.visible.some(row=>row.branch_id===state.selected)) {state.selected=null;if (map) map.closePopup();}
        const list=$("[data-nb-branch-list]");list.replaceChildren();cards.clear();
        if (branchLayer) branchLayer.clearLayers();markers.clear();
        state.visible.forEach(branch=>{
            const card=branchContent(branch);cards.set(branch.branch_id,card);list.append(card);
            if (map) {
                const marker=L.marker([branch.latitude,branch.longitude],{icon:branchIcon(state.selected===branch.branch_id),
                    title:branch.bank_name+" · "+branch.branch_name,alt:branch.branch_name,keyboard:true})
                    .bindPopup(branchContent(branch,true),{maxWidth:270,minWidth:180,autoPanPadding:[12,12]})
                    .on("click",()=>selectBranch(branch.branch_id,true)).addTo(branchLayer);
                markers.set(branch.branch_id,marker);
            }
        });
        if (state.selected) selectBranch(state.selected,true);
        const name=data.localities.find(l=>l.lgu_id===state.filters.locality)?.locality_name;
        $("#nb-directory-title").textContent=state.mode==="manual" ? "Bank Branches in "+(name || "Selected Area") : "Nearest Bank Branches";
        $("[data-nb-directory-description]").textContent=state.mode==="manual" ? "Explore available bank branches in this area." :
            state.position && state.filters.sort==="nearest" ? "Sorted by distance from your current location." :
            state.position ? "Explore Pangasinan branches using the selected display order." : "Detect your current location to sort by distance.";
        $("[data-nb-result-count]").textContent=(data.ready?state.visible.length:"N/A")+" matching branches";
        $("[data-nb-sort-label]").textContent=sortNames[state.filters.sort];
        const empty=$("[data-nb-empty]");empty.hidden=state.visible.length>0;
        if (!empty.hidden) {
            const [title,message]=emptyMessage();$("[data-nb-empty-title]").textContent=title;$("[data-nb-empty-message]").textContent=message;
        }
        $("[data-nb-fit]").disabled=!map || !state.visible.length;
        if (fit && map) {
            if (state.visible.length) fitBranches();else map.setView(data.overview.center,window.innerWidth<=600?8:data.overview.zoom,{animate:false});
        }
    }
    function fitBranches() {
        if (map && state.visible.length) map.fitBounds(state.visible.map(b=>[b.latitude,b.longitude]),{padding:[25,25],maxZoom:15,animate:false});
    }
    function initMap() {
        if (map) return;
        if (!window.L) {$("[data-nb-map-error]").hidden=false;return;}
        try {
            map=L.map("nb-map",{scrollWheelZoom:false,zoomAnimation:false,fadeAnimation:false,markerZoomAnimation:false,
                dragging:window.innerWidth>600,tap:false}).setView(data.overview.center,window.innerWidth<=600?8:data.overview.zoom);
            branchLayer=L.layerGroup().addTo(map);
            tileLayer=L.tileLayer(data.tile.url,{attribution:data.tile.attribution,maxZoom:data.tile.max_zoom,
                updateWhenIdle:true,updateWhenZooming:false,keepBuffer:0}).addTo(map);
            let errors=0,loaded=0;
            tileLayer.on("loading",()=>{errors=0;loaded=0;})
                .on("tileerror",()=>{errors++;})
                .on("tileload",()=>{loaded++;$("[data-nb-map-error]").hidden=true;})
                .on("load",()=>{$("[data-nb-map-error]").hidden=loaded>0 || errors===0;});
            const zoom=$("#nb-map .leaflet-control-zoom");
            if (zoom) {zoom.querySelector(".leaflet-control-zoom-in").setAttribute("aria-label","Zoom in");zoom.querySelector(".leaflet-control-zoom-out").setAttribute("aria-label","Zoom out");}
            updateUserMarker();synchronizeControls();
        } catch {
            if (map) map.remove();map=null;branchLayer=null;
            $("[data-nb-map-error]").hidden=false;
        }
    }
    function resizeMap() {
        if (!map) return;
        cancelAnimationFrame(resizeFrame);
        resizeFrame=requestAnimationFrame(()=>{
            map.invalidateSize({pan:false});
            const allowDrag=window.innerWidth>600 || state.touchDrag;
            allowDrag?map.dragging.enable():map.dragging.disable();
            $("#nb-map").style.touchAction=allowDrag?"none":"pan-y";
        });
    }
    function expandMap(expand) {
        state.expanded=expand;
        const card=$(".nb-map-card");card.toggleAttribute("data-expanded",expand);
        const control=$("[data-nb-expand]");control.textContent=expand?"Collapse Map":"Expand Map";control.setAttribute("aria-pressed",String(expand));
        if (expand) {card.setAttribute("role","dialog");card.setAttribute("aria-modal","true");}
        else {card.removeAttribute("role");card.removeAttribute("aria-modal");}
        resizeMap();control.focus();
    }
    root.addEventListener("change",event=>{
        if (event.target.matches("input[type=radio][name=mode]")) {chooseMode(event.target.value);return;}
        if (event.target.matches("#nb-location-locality")) {
            state.manualLocality=event.target.value;$("#nb-filter-locality").value=event.target.value;
            applyFilters(true);return;
        }
        if (event.target.matches("#nb-filter-locality") && state.mode==="manual") {
            setManualLocality(event.target.value);
            applyFilters(true);return;
        }
        if (event.target.closest("[data-nb-filters]")) applyFilters();
    });
    let searchTimer;
    root.addEventListener("input",event=>{
        if (event.target.matches("#nb-search")) {clearTimeout(searchTimer);searchTimer=setTimeout(()=>applyFilters(),120);}
        if (event.target.matches("[data-nb-locality-search]")) {
            const select=$("#nb-location-locality"),value=select.value,term=event.target.value.trim().toLocaleLowerCase();
            select.replaceChildren(...localityOptions.filter(option=>!option.value || option.value===value || option.textContent.toLocaleLowerCase().includes(term)).map(option=>option.cloneNode(true)));
            select.value=value;
        }
    });
    root.addEventListener("submit",event=>{
        if (event.target.matches("[data-nb-location-form]")) {
            event.preventDefault();
            if (state.mode==="current") detectLocation();
            else {state.manualLocality=$("#nb-location-locality").value;$("#nb-filter-locality").value=state.manualLocality;applyFilters(true);}
        }
        if (event.target.matches("[data-nb-filters]")) {event.preventDefault();clearTimeout(searchTimer);applyFilters(true);}
    });
    root.addEventListener("click",event=>{
        const select=event.target.closest("[data-nb-select]");
        if (select) {selectBranch(select.dataset.nbSelect);return;}
        if (event.target.closest("[data-nb-detect]") && state.mode==="current" ||
            event.target.closest("[data-nb-refresh],[data-nb-location-retry]")) {detectLocation();return;}
        if (event.target.closest("[data-nb-change-method],[data-nb-manual-switch]")) {chooseMode("manual");$("#nb-location-locality").focus();return;}
        if (event.target.closest("[data-nb-clear]")) {$("#nb-search").value="";applyFilters();$("#nb-search").focus();return;}
        if (event.target.closest("[data-nb-reset]")) {
            event.preventDefault();$("#nb-search").value="";$("#nb-bank").value="";$("#nb-radius").value="";
            $("#nb-filter-locality").value=state.mode==="manual"?state.manualLocality:"";
            $("#nb-sort").value=state.mode==="current" && state.position?"nearest":"az";
            synchronizeControls();applyFilters(true);return;
        }
        if (event.target.closest("[data-nb-fit]")) {fitBranches();return;}
        if (event.target.closest("[data-nb-recenter]") && map && state.position) {map.setView([state.position.latitude,state.position.longitude],14,{animate:false});return;}
        if (event.target.closest("[data-nb-expand]")) {expandMap(!state.expanded);return;}
        if (event.target.closest("[data-nb-drag]") && map) {
            state.touchDrag=!state.touchDrag;const button=$("[data-nb-drag]");
            button.setAttribute("aria-pressed",String(state.touchDrag));button.textContent=state.touchDrag?"Disable Map Dragging":"Enable Map Dragging";resizeMap();return;
        }
        if (event.target.closest("[data-nb-tile-retry]")) {if (tileLayer) tileLayer.redraw();else {initMap();applyFilters();}return;}
    });
    document.addEventListener("keydown",event=>{
        if (event.key==="Escape" && state.expanded) expandMap(false);
        if (event.key==="Tab" && state.expanded) {
            const items=[...$(".nb-map-card").querySelectorAll("button:not(:disabled),a[href],[tabindex='0']")].filter(e=>e.getClientRects().length);
            const first=items[0],last=items[items.length-1];
            if (event.shiftKey && document.activeElement===first) {event.preventDefault();last.focus();}
            else if (!event.shiftKey && document.activeElement===last) {event.preventDefault();first.focus();}
        }
    });
    window.addEventListener("pagehide",()=>{state.request++;state.pending=false;clearPosition();synchronizeControls();applyFilters();});
    if (window.ResizeObserver) new ResizeObserver(resizeMap).observe($(".nb-map-card"));else addEventListener("resize",resizeMap);
    synchronizeControls();initMap();applyFilters();resizeMap();
    if (state.selected) selectBranch(state.selected);
    else if (state.filters.bank || state.mode==="manual" && state.filters.locality) fitBranches();
})();
