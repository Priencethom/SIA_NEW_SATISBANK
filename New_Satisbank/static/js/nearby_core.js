/* Pure geographic/filter helpers. No geolocation calls, storage or network access. */
((scope) => {
    "use strict";
    function validCoordinates(lat,lon) {
        return typeof lat==="number" && typeof lon==="number" && Number.isFinite(lat) && Number.isFinite(lon) &&
            lat>=-90 && lat<=90 && lon>=-180 && lon<=180;
    }
    function distance(lat1,lon1,lat2,lon2) {
        if (!validCoordinates(lat1,lon1) || !validCoordinates(lat2,lon2)) return null;
        const radians = value => value*Math.PI/180;
        const a = Math.sin(radians(lat2-lat1)/2)**2 +
            Math.cos(radians(lat1))*Math.cos(radians(lat2))*Math.sin(radians(lon2-lon1)/2)**2;
        const clamped = Math.max(0,Math.min(1,a));
        return 6371*2*Math.atan2(Math.sqrt(clamped),Math.sqrt(1-clamped));
    }
    function distanceLabel(km) {
        if (typeof km!=="number" || !Number.isFinite(km) || km<0) return "Distance unavailable";
        return km<1 ? Math.round(km*1000)+" m away" : km.toFixed(1)+" km away";
    }
    function directionURL(lat,lon) {
        if (!validCoordinates(lat,lon)) return null;
        return "https://www.google.com/maps/dir/?api=1&destination="+encodeURIComponent(lat+","+lon);
    }
    function select(branches,filters,position) {
        const located = filters.mode==="current" && position && validCoordinates(position.latitude,position.longitude);
        const q = filters.q.trim().toLocaleLowerCase();
        let result = branches
            .filter(branch => !filters.bank || branch.bank_id===filters.bank)
            .filter(branch => !filters.locality || branch.locality_id===filters.locality)
            .filter(branch => !q || [branch.bank_name,branch.branch_name,branch.address,branch.locality,...(Array.isArray(branch.aliases)?branch.aliases:[])].join(" ").toLocaleLowerCase().includes(q))
            .map(branch => ({...branch,distance:located && validCoordinates(branch.latitude,branch.longitude) ? distance(position.latitude,position.longitude,branch.latitude,branch.longitude) : null}));
        if (filters.mode==="manual" && !filters.locality) result=[];
        if (located && filters.radius) result=result.filter(branch => branch.distance!==null && branch.distance<=Number(filters.radius));
        const alphabetic = (a,b) => a.bank_name.localeCompare(b.bank_name) || a.branch_name.localeCompare(b.branch_name) || a.branch_id.localeCompare(b.branch_id);
        if (located && filters.sort==="nearest") result.sort((a,b)=>(a.distance===null?Infinity:a.distance)-(b.distance===null?Infinity:b.distance) || alphabetic(a,b));
        else if (located && filters.sort==="farthest") result.sort((a,b)=>(a.distance===null?Infinity:-a.distance)-(b.distance===null?Infinity:-b.distance) || alphabetic(a,b));
        else result.sort(filters.sort==="za" ? (a,b)=>alphabetic(b,a) : alphabetic);
        return result;
    }
    const api=Object.freeze({validCoordinates,distance,distanceLabel,directionURL,select});
    scope.SatisNearbyCore=api;
    if (typeof module!=="undefined" && module.exports) module.exports=api;
})(typeof window!=="undefined" ? window : globalThis);
