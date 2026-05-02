/* jQuery-based filters script for the classic templates */
$(document).ready(function() {
    // Load saved filters from localStorage
    const STORAGE_KEY = 'logsFilters_v1';
    function loadSaved() {
        try {
            const raw = localStorage.getItem(STORAGE_KEY);
            if (!raw) return;
            const obj = JSON.parse(raw);
            if (obj.filterEmail !== undefined) $('#filterEmail').prop('checked', !!obj.filterEmail);
            if (obj.filterURL !== undefined) $('#filterURL').prop('checked', !!obj.filterURL);
            if (obj.filterMalware !== undefined) $('#filterMalware').prop('checked', !!obj.filterMalware);
            if (obj.filterFrom !== undefined) $('#filterFrom').val(obj.filterFrom || '');
            if (obj.filterTo !== undefined) $('#filterTo').val(obj.filterTo || '');
        } catch (e) { console.warn('Failed to load saved filters', e); }
    }
    function saveFilters() {
        try {
            const obj = {
                filterEmail: $('#filterEmail').is(':checked'),
                filterURL: $('#filterURL').is(':checked'),
                filterMalware: $('#filterMalware').is(':checked'),
                filterFrom: $('#filterFrom').val() || '',
                filterTo: $('#filterTo').val() || ''
            };
            localStorage.setItem(STORAGE_KEY, JSON.stringify(obj));
        } catch (e) { console.warn('Failed to save filters', e); }
    }

    // apply previously saved filter state on load
    loadSaved();
    function buildParams() {
        const types = [];
        if ($('#filterEmail').length && $('#filterEmail').is(':checked')) types.push('email');
        if ($('#filterURL').length && $('#filterURL').is(':checked')) types.push('url');
        if ($('#filterMalware').length && $('#filterMalware').is(':checked')) types.push('malware');
        const params = {};
        if (types.length) params.types = types.join(',');
        const from = $('#filterFrom').val();
        const to = $('#filterTo').val();
        if (from) params.from = from;
        if (to) params.to = to;
        // severity is optional in these pages; use 'all'
        params.severity = 'all';
        return params;
    }

    function renderTableRows(logs) {
        // Find the first table in the page and replace tbody
        const $table = $('table').first();
        if (!$table.length) return;
        let $tbody = $table.find('tbody');
        if (!$tbody.length) {
            $tbody = $('<tbody></tbody>').appendTo($table);
        }
        $tbody.empty();
        logs.forEach(item => {
            // Create a row with a generic layout to avoid breaking existing columns
            const row = $('<tr></tr>');
            // Simple heuristic: if table has many columns, fill basic columns
            const colCount = $table.find('thead th').length;
            const ts = (item.timestamp || '').replace('T', ' ');
            const source = item.source || item.url || '';
            if (colCount === 5) {
                row.append(`<td>${ts}</td>`);
                row.append(`<td>${source}</td>`);
                row.append(`<td>${(item.risk||'').toUpperCase()}</td>`);
                row.append(`<td>${item.risk_score || ''}</td>`);
                row.append(`<td>${item.type || ''}</td>`);
            } else {
                // Fallback: push three cells
                row.append(`<td>${ts}</td>`);
                row.append(`<td>${source}</td>`);
                row.append(`<td>${(item.risk||'').toUpperCase()}</td>`);
            }
            $tbody.append(row);
        });
    }

    function applyFiltersHandler() {
        const params = buildParams();
        const qs = $.param(params);
        // show spinner
        $('#filters-spinner').show();
        saveFilters();
        $.ajax({
            url: `/api/logs?${qs}`,
            method: 'GET',
            xhrFields: { withCredentials: true },
        }).done(function(data, textStatus, jqXHR) {
            if (data && data.logs) {
                renderTableRows(data.logs);
                updateBadges(data.logs);
            }
        }).fail(function(jqXHR) {
            console.warn('/api/logs failed, trying public demo endpoint');
            // Try public demo endpoint when available (debug)
            $.ajax({
                url: `/api/logs/public?${qs}`,
                method: 'GET'
            }).done(function(data) {
                if (data && data.logs) {
                    renderTableRows(data.logs);
                    updateBadges(data.logs);
                }
            }).fail(function(err) {
                console.error('Error fetching logs', err.responseText || err.statusText || err);
            }).always(function(){ $('#filters-spinner').hide(); });
        }).always(function(){ $('#filters-spinner').hide(); });
    }

    // Attach handlers for small buttons (used in classic templates)
    $(document).on('click', '#applyFiltersBtnSmall', function(e) {
        e.preventDefault();
        applyFiltersHandler();
    });
    $(document).on('click', '#clearFiltersBtnSmall', function(e) {
        e.preventDefault();
        $('#filterEmail').prop('checked', true);
        $('#filterURL').prop('checked', true);
        $('#filterMalware').prop('checked', true);
        $('#filterFrom').val('');
        $('#filterTo').val('');
        saveFilters();
        applyFiltersHandler();
    });
    
    function updateBadges(logs) {
        try {
            const e = logs.filter(l => (l.type||'').toLowerCase() === 'email').length;
            const u = logs.filter(l => (l.type||'').toLowerCase() === 'url').length;
            const m = logs.filter(l => (l.type||'').toLowerCase() === 'malware').length;
            $('#badge-email').text(e);
            $('#badge-url').text(u);
            $('#badge-malware').text(m);
        } catch (err) { console.warn('Failed to update badges', err); }
    }
});
/* jQuery-based filters script for the classic templates */
$(document).ready(function() {
    // Load saved filters from localStorage
    const STORAGE_KEY = 'logsFilters_v1';
    function loadSaved() {
        try {
            const raw = localStorage.getItem(STORAGE_KEY);
            if (!raw) return;
            const obj = JSON.parse(raw);
            if (obj.filterEmail !== undefined) $('#filterEmail').prop('checked', !!obj.filterEmail);
            if (obj.filterURL !== undefined) $('#filterURL').prop('checked', !!obj.filterURL);
            if (obj.filterMalware !== undefined) $('#filterMalware').prop('checked', !!obj.filterMalware);
            if (obj.filterFrom !== undefined) $('#filterFrom').val(obj.filterFrom || '');
            if (obj.filterTo !== undefined) $('#filterTo').val(obj.filterTo || '');
        } catch (e) { console.warn('Failed to load saved filters', e); }
    }
    function saveFilters() {
        try {
            const obj = {
                filterEmail: $('#filterEmail').is(':checked'),
                filterURL: $('#filterURL').is(':checked'),
                filterMalware: $('#filterMalware').is(':checked'),
                filterFrom: $('#filterFrom').val() || '',
                filterTo: $('#filterTo').val() || ''
            };
            localStorage.setItem(STORAGE_KEY, JSON.stringify(obj));
        } catch (e) { console.warn('Failed to save filters', e); }
    }

    // apply previously saved filter state on load
    loadSaved();
    function buildParams() {
        const types = [];
        if ($('#filterEmail').length && $('#filterEmail').is(':checked')) types.push('email');
        if ($('#filterURL').length && $('#filterURL').is(':checked')) types.push('url');
        if ($('#filterMalware').length && $('#filterMalware').is(':checked')) types.push('malware');
        const params = {};
        if (types.length) params.types = types.join(',');
        const from = $('#filterFrom').val();
        const to = $('#filterTo').val();
        if (from) params.from = from;
        if (to) params.to = to;
        // severity is optional in these pages; use 'all'
        params.severity = 'all';
        return params;
    }

    function renderTableRows(logs) {
        // Find the first table in the page and replace tbody
        const $table = $('table').first();
        if (!$table.length) return;
        let $tbody = $table.find('tbody');
        if (!$tbody.length) {
            $tbody = $('<tbody></tbody>').appendTo($table);
        }
        $tbody.empty();
        logs.forEach(item => {
            // Create a row with a generic layout to avoid breaking existing columns
            const row = $('<tr></tr>');
            // Simple heuristic: if table has many columns, fill basic columns
            const colCount = $table.find('thead th').length;
            const ts = (item.timestamp || '').replace('T', ' ');
            const source = item.source || item.url || '';
            if (colCount === 5) {
                row.append(`<td>${ts}</td>`);
                row.append(`<td>${source}</td>`);
                row.append(`<td>${(item.risk||'').toUpperCase()}</td>`);
                row.append(`<td>${item.risk_score || ''}</td>`);
                row.append(`<td>${item.type || ''}</td>`);
            } else {
                // Fallback: push three cells
                row.append(`<td>${ts}</td>`);
                row.append(`<td>${source}</td>`);
                row.append(`<td>${(item.risk||'').toUpperCase()}</td>`);
            }
            $tbody.append(row);
        });
    }

    function applyFiltersHandler() {
        const params = buildParams();
        const qs = $.param(params);
        // show spinner
        $('#filters-spinner').show();
        saveFilters();
        $.ajax({
            url: `/api/logs?${qs}`,
            method: 'GET',
            xhrFields: { withCredentials: true },
        }).done(function(data, textStatus, jqXHR) {
            if (data && data.logs) {
                renderTableRows(data.logs);
                updateBadges(data.logs);
            }
        }).fail(function(jqXHR) {
            console.warn('/api/logs failed, trying public demo endpoint');
            // Try public demo endpoint when available (debug)
            $.ajax({
                url: `/api/logs/public?${qs}`,
                method: 'GET'
            }).done(function(data) {
                if (data && data.logs) {
                    renderTableRows(data.logs);
                    updateBadges(data.logs);
                }
            }).fail(function(err) {
                console.error('Error fetching logs', err.responseText || err.statusText || err);
            }).always(function(){ $('#filters-spinner').hide(); });
        }).always(function(){ $('#filters-spinner').hide(); });
    }

    // Attach handlers for small buttons (used in classic templates)
    $(document).on('click', '#applyFiltersBtnSmall', function(e) {
        e.preventDefault();
        applyFiltersHandler();
    });
    $(document).on('click', '#clearFiltersBtnSmall', function(e) {
        e.preventDefault();
        $('#filterEmail').prop('checked', true);
        $('#filterURL').prop('checked', true);
        $('#filterMalware').prop('checked', true);
        $('#filterFrom').val('');
        $('#filterTo').val('');
        saveFilters();
        applyFiltersHandler();
    });
    
    function updateBadges(logs) {
        try {
            const e = logs.filter(l => (l.type||'').toLowerCase() === 'email').length;
            const u = logs.filter(l => (l.type||'').toLowerCase() === 'url').length;
            const m = logs.filter(l => (l.type||'').toLowerCase() === 'malware').length;
            $('#badge-email').text(e);
            $('#badge-url').text(u);
            $('#badge-malware').text(m);
        } catch (err) { console.warn('Failed to update badges', err); }
    }
});
