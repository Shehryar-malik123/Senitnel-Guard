// Index page filters script — updates combined logs table and stat cards
document.addEventListener('DOMContentLoaded', function() {
    const STORAGE_KEY = 'indexLogsFilters_v1';

    function loadSaved() {
        try {
            const raw = localStorage.getItem(STORAGE_KEY);
            if (!raw) return;
            const obj = JSON.parse(raw);
            if (obj.filterEmail !== undefined) document.getElementById('filterEmail').checked = !!obj.filterEmail;
            if (obj.filterURL !== undefined) document.getElementById('filterURL').checked = !!obj.filterURL;
            if (obj.filterMalware !== undefined) document.getElementById('filterMalware').checked = !!obj.filterMalware;
            if (obj.filterFrom !== undefined) document.getElementById('filterFrom').value = obj.filterFrom || '';
            if (obj.filterTo !== undefined) document.getElementById('filterTo').value = obj.filterTo || '';
        } catch (e) { console.warn('Failed to load saved index filters', e); }
    }

    function saveFilters() {
        try {
            const obj = {
                filterEmail: document.getElementById('filterEmail')?.checked,
                filterURL: document.getElementById('filterURL')?.checked,
                filterMalware: document.getElementById('filterMalware')?.checked,
                filterFrom: document.getElementById('filterFrom')?.value || '',
                filterTo: document.getElementById('filterTo')?.value || ''
            };
            localStorage.setItem(STORAGE_KEY, JSON.stringify(obj));
        } catch (e) { console.warn('Failed to save index filters', e); }
    }

    // restore saved state first
    try { loadSaved(); } catch(e){}

    function buildParams() {
        const types = [];
        const email = document.getElementById('filterEmail');
        const url = document.getElementById('filterURL');
        const malware = document.getElementById('filterMalware');
        if (email && email.checked) types.push('email');
        if (url && url.checked) types.push('url');
        if (malware && malware.checked) types.push('malware');
        const params = new URLSearchParams();
        if (types.length) params.set('types', types.join(','));
        const from = document.getElementById('filterFrom')?.value;
        const to = document.getElementById('filterTo')?.value;
        if (from) params.set('from', from);
        if (to) params.set('to', to);
        params.set('severity', 'all');
        return params;
    }

    function renderLogsTable(logs) {
        const table = document.getElementById('combined-logs-table');
        if (!table) return;
        // show spinner while rendering
        const spinner = document.getElementById('filters-spinner');
        if (spinner) spinner.style.display = 'block';
        saveFilters();
        let tbody = table.querySelector('tbody');
        if (!tbody) {
            tbody = document.createElement('tbody');
            table.appendChild(tbody);
        }
        tbody.innerHTML = '';
        logs.forEach(item => {
            const tr = document.createElement('tr');
            const ts = (item.timestamp || '').replace('T',' ');
            tr.innerHTML = `
                <td>${ts}</td>
                <td>${(item.type||'').toUpperCase()}</td>
                <td>${item.source || ''}</td>
                <td>${(item.risk||'').toUpperCase()}</td>
            `;
            tbody.appendChild(tr);
        });
        if (spinner) spinner.style.display = 'none';
    }

    function updateStats(logs) {
        const critical = logs.filter(l => (l.risk||'').toLowerCase() === 'critical').length;
        const warnings = logs.filter(l => ['high','medium'].includes((l.risk||'').toLowerCase())).length;
        const safe = logs.filter(l => ['low','safe'].includes((l.risk||'').toLowerCase())).length;
        const blocked = logs.filter(l => (l.type||'').toLowerCase() === 'url').length;
        const sCrit = document.getElementById('stat-critical');
        const sWarn = document.getElementById('stat-warnings');
        const sSafe = document.getElementById('stat-safe');
        const sBlocked = document.getElementById('stat-blocked');
        if (sCrit) sCrit.textContent = critical;
        if (sWarn) sWarn.textContent = warnings;
        if (sSafe) sSafe.textContent = safe;
        if (sBlocked) sBlocked.textContent = blocked;
    }

    async function applyFilters() {
        const params = buildParams();
        try {
            let resp = await fetch(`/api/logs?${params.toString()}`, { credentials: 'same-origin' });
            if (!resp.ok) {
                // fallback to public debug endpoint
                resp = await fetch(`/api/logs/public?${params.toString()}`);
            }
            const data = await resp.json();
            if (data && data.logs) {
                renderLogsTable(data.logs);
                updateStats(data.logs);
                updateBadges(data.logs);
            }
        } catch (err) {
            console.error('Error fetching combined logs', err);
        }
    }

    function updateBadges(logs) {
        try {
            const e = logs.filter(l => (l.type||'').toLowerCase() === 'email').length;
            const u = logs.filter(l => (l.type||'').toLowerCase() === 'url').length;
            const m = logs.filter(l => (l.type||'').toLowerCase() === 'malware').length;
            const be = document.getElementById('badge-email');
            const bu = document.getElementById('badge-url');
            const bm = document.getElementById('badge-malware');
            if (be) be.textContent = e;
            if (bu) bu.textContent = u;
            if (bm) bm.textContent = m;
        } catch (err) { console.warn('Failed to update badges', err); }
    }

    document.addEventListener('click', function(e){
        if (e.target && e.target.id === 'applyFiltersBtnSmall') {
            e.preventDefault();
            applyFilters();
        }
        if (e.target && e.target.id === 'clearFiltersBtnSmall') {
            e.preventDefault();
            // reset to defaults (all checked)
            const email = document.getElementById('filterEmail');
            const url = document.getElementById('filterURL');
            const malware = document.getElementById('filterMalware');
            if (email) email.checked = true;
            if (url) url.checked = true;
            if (malware) malware.checked = true;
            const from = document.getElementById('filterFrom');
            const to = document.getElementById('filterTo');
            if (from) from.value = '';
            if (to) to.value = '';
            applyFilters();
        }
    });

    // On page load, apply default filters to refresh data
    setTimeout(() => { try { applyFilters(); } catch(e){} }, 300);
});
// Index page filters script — updates combined logs table and stat cards
document.addEventListener('DOMContentLoaded', function() {
    const STORAGE_KEY = 'indexLogsFilters_v1';

    function loadSaved() {
        try {
            const raw = localStorage.getItem(STORAGE_KEY);
            if (!raw) return;
            const obj = JSON.parse(raw);
            if (obj.filterEmail !== undefined) document.getElementById('filterEmail').checked = !!obj.filterEmail;
            if (obj.filterURL !== undefined) document.getElementById('filterURL').checked = !!obj.filterURL;
            if (obj.filterMalware !== undefined) document.getElementById('filterMalware').checked = !!obj.filterMalware;
            if (obj.filterFrom !== undefined) document.getElementById('filterFrom').value = obj.filterFrom || '';
            if (obj.filterTo !== undefined) document.getElementById('filterTo').value = obj.filterTo || '';
        } catch (e) { console.warn('Failed to load saved index filters', e); }
    }

    function saveFilters() {
        try {
            const obj = {
                filterEmail: document.getElementById('filterEmail')?.checked,
                filterURL: document.getElementById('filterURL')?.checked,
                filterMalware: document.getElementById('filterMalware')?.checked,
                filterFrom: document.getElementById('filterFrom')?.value || '',
                filterTo: document.getElementById('filterTo')?.value || ''
            };
            localStorage.setItem(STORAGE_KEY, JSON.stringify(obj));
        } catch (e) { console.warn('Failed to save index filters', e); }
    }

    // restore saved state first
    try { loadSaved(); } catch(e){}

    function buildParams() {
        const types = [];
        const email = document.getElementById('filterEmail');
        const url = document.getElementById('filterURL');
        const malware = document.getElementById('filterMalware');
        if (email && email.checked) types.push('email');
        if (url && url.checked) types.push('url');
        if (malware && malware.checked) types.push('malware');
        const params = new URLSearchParams();
        if (types.length) params.set('types', types.join(','));
        const from = document.getElementById('filterFrom')?.value;
        const to = document.getElementById('filterTo')?.value;
        if (from) params.set('from', from);
        if (to) params.set('to', to);
        params.set('severity', 'all');
        return params;
    }

    function renderLogsTable(logs) {
        const table = document.getElementById('combined-logs-table');
        if (!table) return;
        // show spinner while rendering
        const spinner = document.getElementById('filters-spinner');
        if (spinner) spinner.style.display = 'block';
        saveFilters();
        let tbody = table.querySelector('tbody');
        if (!tbody) {
            tbody = document.createElement('tbody');
            table.appendChild(tbody);
        }
        tbody.innerHTML = '';
        logs.forEach(item => {
            const tr = document.createElement('tr');
            const ts = (item.timestamp || '').replace('T',' ');
            tr.innerHTML = `
                <td>${ts}</td>
                <td>${(item.type||'').toUpperCase()}</td>
                <td>${item.source || ''}</td>
                <td>${(item.risk||'').toUpperCase()}</td>
            `;
            tbody.appendChild(tr);
        });
        if (spinner) spinner.style.display = 'none';
    }

    function updateStats(logs) {
        const critical = logs.filter(l => (l.risk||'').toLowerCase() === 'critical').length;
        const warnings = logs.filter(l => ['high','medium'].includes((l.risk||'').toLowerCase())).length;
        const safe = logs.filter(l => ['low','safe'].includes((l.risk||'').toLowerCase())).length;
        const blocked = logs.filter(l => (l.type||'').toLowerCase() === 'url').length;
        const sCrit = document.getElementById('stat-critical');
        const sWarn = document.getElementById('stat-warnings');
        const sSafe = document.getElementById('stat-safe');
        const sBlocked = document.getElementById('stat-blocked');
        if (sCrit) sCrit.textContent = critical;
        if (sWarn) sWarn.textContent = warnings;
        if (sSafe) sSafe.textContent = safe;
        if (sBlocked) sBlocked.textContent = blocked;
    }

    async function applyFilters() {
        const params = buildParams();
        try {
            let resp = await fetch(`/api/logs?${params.toString()}`, { credentials: 'same-origin' });
            if (!resp.ok) {
                // fallback to public debug endpoint
                resp = await fetch(`/api/logs/public?${params.toString()}`);
            }
            const data = await resp.json();
            if (data && data.logs) {
                renderLogsTable(data.logs);
                updateStats(data.logs);
                updateBadges(data.logs);
            }
        } catch (err) {
            console.error('Error fetching combined logs', err);
        }
    }

    function updateBadges(logs) {
        try {
            const e = logs.filter(l => (l.type||'').toLowerCase() === 'email').length;
            const u = logs.filter(l => (l.type||'').toLowerCase() === 'url').length;
            const m = logs.filter(l => (l.type||'').toLowerCase() === 'malware').length;
            const be = document.getElementById('badge-email');
            const bu = document.getElementById('badge-url');
            const bm = document.getElementById('badge-malware');
            if (be) be.textContent = e;
            if (bu) bu.textContent = u;
            if (bm) bm.textContent = m;
        } catch (err) { console.warn('Failed to update badges', err); }
    }

    document.addEventListener('click', function(e){
        if (e.target && e.target.id === 'applyFiltersBtnSmall') {
            e.preventDefault();
            applyFilters();
        }
        if (e.target && e.target.id === 'clearFiltersBtnSmall') {
            e.preventDefault();
            // reset to defaults (all checked)
            const email = document.getElementById('filterEmail');
            const url = document.getElementById('filterURL');
            const malware = document.getElementById('filterMalware');
            if (email) email.checked = true;
            if (url) url.checked = true;
            if (malware) malware.checked = true;
            const from = document.getElementById('filterFrom');
            const to = document.getElementById('filterTo');
            if (from) from.value = '';
            if (to) to.value = '';
            applyFilters();
        }
    });

    // On page load, apply default filters to refresh data
    setTimeout(() => { try { applyFilters(); } catch(e){} }, 300);
});
