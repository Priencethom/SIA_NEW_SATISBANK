const filter = document.querySelector('[data-filter-banks]');
filter?.addEventListener('input', () => {
    const term = filter.value.trim().toLowerCase();
    document.querySelectorAll('[data-bank-name]').forEach(row => { row.hidden = !row.dataset.bankName.includes(term); });
});
document.querySelectorAll('.comparison-picker').forEach(form => {
    form.addEventListener('submit', event => {
        const count = form.querySelectorAll('[name=bank]:checked').length;
        if (count < 2 || count > 3) {
            event.preventDefault();
            const input = form.querySelector('[name=bank]');
            input.setCustomValidity('Choose two or three banks.');
            input.reportValidity();
        }
    });
    form.addEventListener('change', () => form.querySelectorAll('input').forEach(input => input.setCustomValidity('')));
});
document.querySelectorAll('[data-add-comparison]').forEach(link => {
    link.addEventListener('click', event => {
        try {
            let selected = JSON.parse(sessionStorage.getItem('comparisonBanks') || '[]');
            if (!Array.isArray(selected)) selected = [];
            selected = [...new Set([...selected, link.dataset.addComparison])].slice(-3);
            sessionStorage.setItem('comparisonBanks', JSON.stringify(selected));
            const params = new URLSearchParams();
            selected.forEach(bank => params.append('bank', bank));
            link.href = selected.length === 1 ? '/comparison?candidate=' + encodeURIComponent(selected[0]) : '/comparison?' + params.toString();
        } catch {
            // The link still opens the bank picker when browser storage is unavailable.
        }
    });
});
const locate = document.getElementById('locate-me');
const status = document.getElementById('location-status');
const branches = [...document.querySelectorAll('[data-lat][data-lon]')];
function locationDenied() {
    status.textContent = 'Location access is unavailable. Choose a bank or locality and use a branch directions link.';
}
function distanceKm(lat1, lon1, lat2, lon2) {
    const radians = value => value * Math.PI / 180;
    const a = Math.sin(radians(lat2 - lat1) / 2) ** 2 +
        Math.cos(radians(lat1)) * Math.cos(radians(lat2)) * Math.sin(radians(lon2 - lon1) / 2) ** 2;
    return 6371 * 2 * Math.asin(Math.sqrt(Math.min(1, a)));
}
locate?.addEventListener('click', () => {
    if (!navigator.geolocation) return locationDenied();
    navigator.geolocation.getCurrentPosition(position => {
        status.textContent = 'Straight-line distances shown in kilometres. Your location stays in this page.';
        branches.forEach(branch => {
            const distance = distanceKm(position.coords.latitude, position.coords.longitude,
                Number(branch.dataset.lat), Number(branch.dataset.lon));
            branch.querySelector('[data-distance]').textContent = distance.toFixed(2) + ' km straight-line distance';
        });
    }, locationDenied, {timeout:10000, maximumAge:60000});
});
if (branches.length) {
    const namespace = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(namespace, 'svg');
    svg.setAttribute('viewBox', '0 0 600 280');
    const latitudes = branches.map(b => Number(b.dataset.lat));
    const longitudes = branches.map(b => Number(b.dataset.lon));
    const minLat = Math.min(...latitudes), maxLat = Math.max(...latitudes);
    const minLon = Math.min(...longitudes), maxLon = Math.max(...longitudes);
    branches.forEach(branch => {
        const dot = document.createElementNS(namespace, 'circle');
        dot.setAttribute('cx', 30 + (Number(branch.dataset.lon) - minLon) / (maxLon - minLon || 1) * 540);
        dot.setAttribute('cy', 240 - (Number(branch.dataset.lat) - minLat) / (maxLat - minLat || 1) * 200);
        dot.setAttribute('r', '7');
        dot.setAttribute('fill', '#0647c8');
        const title = document.createElementNS(namespace, 'title');
        title.textContent = branch.querySelector('h3').textContent;
        dot.append(title);
        svg.append(dot);
    });
    const caption = document.createElementNS(namespace, 'text');
    caption.setAttribute('x', '18'); caption.setAttribute('y', '270');
    caption.textContent = 'Confirmed coordinates · North ↑ · Longitude →';
    svg.append(caption);
    document.querySelector('#branch-map').append(svg);
}

