#!/usr/bin/env python
"""Add Master Generator and Live Map JavaScript to script.js"""

import os

js_path = os.path.join(os.path.dirname(__file__), 'static', 'script.js')

with open(js_path, 'r', encoding='utf-8') as f:
    js = f.read()

# Check if already added
if "MASTER GENERATOR" in js and "LIVE MAP" in js:
    print("JS already updated, skipping")
    exit(0)

new_js = r"""

// ══════════════════════════════════════════════════════════════════════════
//  MASTER GENERATOR — All-in-One Profile Engine
// ══════════════════════════════════════════════════════════════════════════

const MASTER = {
    count: document.getElementById('masterCount'),
    countRange: document.getElementById('masterCountRange'),
    state: document.getElementById('masterState'),
    ageMin: document.getElementById('masterAgeMin'),
    ageMax: document.getElementById('masterAgeMax'),
    includeSsn: document.getElementById('masterIncludeSsn'),
    includeCc: document.getElementById('masterIncludeCc'),
    includeBank: document.getElementById('masterIncludeBank'),
    includeEnrich: document.getElementById('masterIncludeEnrich'),
    ssnMode: document.getElementById('masterSsnMode'),
    ccIssuer: document.getElementById('masterCcIssuer'),
    ccBank: document.getElementById('masterCcBank'),
    bank: document.getElementById('masterBank'),
    fedDistrict: document.getElementById('masterFedDistrict'),
    acctLength: document.getElementById('masterAcctLength'),
    generateBtn: document.getElementById('generateMasterBtn'),
    clearBtn: document.getElementById('clearMasterBtn'),
    resultsPanel: document.getElementById('masterResultsPanel'),
    resultsBody: document.getElementById('masterResultsBody'),
    resultCount: document.getElementById('masterResultCount'),
    detailPanel: document.getElementById('masterDetailPanel'),
    detailContent: document.getElementById('masterDetailContent'),
    resultsTable: document.getElementById('masterResultsTable'),
};

if (MASTER.countRange) {
    MASTER.countRange.addEventListener('input', () => { MASTER.count.value = MASTER.countRange.value; });
}
if (MASTER.count) {
    MASTER.count.addEventListener('input', () => {
        const val = Math.min(Math.max(parseInt(MASTER.count.value) || 1, 1), 10);
        MASTER.count.value = val;
        if (MASTER.countRange) MASTER.countRange.value = val;
    });
}

async function populateMasterStates() {
    if (!MASTER.state || MASTER.state.options.length > 1) return;
    try {
        const data = await api('/states');
        data.states.forEach(s => {
            const opt = document.createElement('option');
            opt.value = s.code;
            opt.textContent = s.code + ' \u2014 ' + s.name;
            MASTER.state.appendChild(opt);
        });
    } catch(e) { console.log('States loaded via main loader'); }
}

async function generateMaster() {
    const count = parseInt(MASTER.count.value) || 1;
    const params = new URLSearchParams({
        count: count,
        age_min: parseInt(MASTER.ageMin.value) || 25,
        age_max: parseInt(MASTER.ageMax.value) || 55,
        include_ssn: MASTER.includeSsn ? MASTER.includeSsn.checked : true,
        include_cc: MASTER.includeCc ? MASTER.includeCc.checked : true,
        include_bank: MASTER.includeBank ? MASTER.includeBank.checked : true,
        include_enrichment: MASTER.includeEnrich ? MASTER.includeEnrich.checked : true,
        ssn_mode: MASTER.ssnMode ? MASTER.ssnMode.value : 'randomized',
        account_length: parseInt(MASTER.acctLength ? MASTER.acctLength.value : 10) || 10,
    });
    if (MASTER.state && MASTER.state.value) params.set('state', MASTER.state.value);
    if (MASTER.ccIssuer && MASTER.ccIssuer.value) params.set('cc_issuer', MASTER.ccIssuer.value);
    if (MASTER.ccBank && MASTER.ccBank.value) params.set('cc_bank', MASTER.ccBank.value);
    if (MASTER.bank && MASTER.bank.value) params.set('bank_code', MASTER.bank.value);
    if (MASTER.fedDistrict && MASTER.fedDistrict.value) params.set('fed_district', MASTER.fedDistrict.value);

    if (MASTER.generateBtn) {
        MASTER.generateBtn.disabled = true;
        MASTER.generateBtn.innerHTML = '<span class="btn-icon">⏳</span> Generating...';
    }

    try {
        const data = await api('/master?' + params.toString());
        renderMasterResults(data.profiles);
        toast('Generated ' + data.count + ' master profile' + (data.count > 1 ? 's' : ''), 'success');
    } catch (err) {
        toast('Error: ' + err.message, 'error');
    } finally {
        if (MASTER.generateBtn) {
            MASTER.generateBtn.disabled = false;
            MASTER.generateBtn.innerHTML = '<span class="btn-icon">🚀</span> Generate MASTER Profile';
        }
    }
}

function renderMasterResults(profiles) {
    if (!MASTER.resultsPanel || !MASTER.resultsBody) return;
    MASTER.resultsPanel.style.display = 'block';
    if (MASTER.detailPanel) MASTER.detailPanel.style.display = 'none';
    if (MASTER.resultCount) MASTER.resultCount.textContent = profiles.length + ' perfil' + (profiles.length > 1 ? 'es' : '');

    MASTER.resultsBody.innerHTML = profiles.map((p, i) => {
        const id = p.identity || {};
        const emp = p.employment || {};
        const fin = p.financial || {};
        const an = p.analysis || {};
        const ccCount = (fin.credit_cards || []).length;
        const bankCount = (fin.bank_accounts || []).length;
        const qScore = an.quality_score || 0;
        const qClass = qScore >= 90 ? 'score-excellent' : qScore >= 75 ? 'score-good' : qScore >= 50 ? 'score-fair' : 'score-low';
        const state = (id.address && id.address.state) || '-';
        return '<tr class="master-row" data-idx="' + i + '" style="cursor:pointer;">' +
            '<td>' + (i+1) + '</td>' +
            '<td><strong>' + (id.full_name || '') + '</strong></td>' +
            '<td>' + (id.age || '-') + '</td>' +
            '<td class="ssn-cell">' + (id.ssn || '-') + '</td>' +
            '<td class="enrich-occ">' + (emp.occupation || '-') + '</td>' +
            '<td class="enrich-income">' + (emp.income_formatted || '-') + '</td>' +
            '<td>' + (ccCount > 0 ? '<span style="color:var(--accent-success)">' + ccCount + '</span>' : '<span style="color:var(--text-muted)">0</span>') + '</td>' +
            '<td>' + (bankCount > 0 ? '<span style="color:var(--accent-success)">' + bankCount + '</span>' : '<span style="color:var(--text-muted)">0</span>') + '</td>' +
            '<td><span class="score-badge ' + qClass + '">' + (an.quality_label || '-') + '</span></td>' +
            '<td class="state-cell">' + state + '</td></tr>';
    }).join('');

    MASTER.resultsBody.querySelectorAll('.master-row').forEach(row => {
        row.addEventListener('click', () => {
            const idx = parseInt(row.dataset.idx);
            showMasterDetail(profiles[idx]);
        });
    });

    MASTER.resultsPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function showMasterDetail(profile) {
    if (!MASTER.detailPanel || !MASTER.detailContent) return;
    MASTER.detailPanel.style.display = 'block';
    const id = profile.identity || {};
    const emp = profile.employment || {};
    const fin = profile.financial || {};
    const an = profile.analysis || {};
    const addr = id.address || {};
    const cards = fin.credit_cards || [];
    const accounts = fin.bank_accounts || [];

    let html = '<div class="enrich-detail-grid" style="margin-bottom:16px;">' +
        '<div class="enrich-detail-card"><h4>Identity</h4>' +
        '<div class="detail-item"><label>Name</label><span>' + (id.full_name || '-') + '</span></div>' +
        '<div class="detail-item"><label>Age</label><span>' + (id.age || '-') + '</span></div>' +
        '<div class="detail-item"><label>SSN</label><span class="ssn-cell">' + (id.ssn || '-') + '</span></div>' +
        '<div class="detail-item"><label>Phone</label><span>' + (id.phone || '-') + '</span></div>' +
        '<div class="detail-item"><label>Email</label><span>' + (id.email || '-') + '</span></div></div>' +
        '<div class="enrich-detail-card"><h4>Location</h4>' +
        '<div class="detail-item"><label>Street</label><span>' + (addr.street || '-') + '</span></div>' +
        '<div class="detail-item"><label>City</label><span>' + (addr.city || '-') + '</span></div>' +
        '<div class="detail-item"><label>State</label><span>' + (addr.state || '-') + '</span></div>' +
        '<div class="detail-item"><label>ZIP</label><span>' + (addr.zip || '-') + '</span></div></div>' +
        '<div class="enrich-detail-card"><h4>Employment</h4>' +
        '<div class="detail-item"><label>Education</label><span>' + (emp.education || '-') + '</span></div>' +
        '<div class="detail-item"><label>Occupation</label><span>' + (emp.occupation || '-') + '</span></div>' +
        '<div class="detail-item"><label>Company</label><span>' + (emp.company || '-') + '</span></div>' +
        '<div class="detail-item"><label>Income</label><span class="enrich-income">' + (emp.income_formatted || '-') + '</span></div></div>' +
        '<div class="enrich-detail-card"><h4>Financial</h4>' +
        '<div class="detail-item"><label>Credit</label><span>' + (fin.credit_score || '-') + '</span></div>' +
        '<div class="detail-item"><label>Housing</label><span>' + (fin.housing || '-') + '</span></div>' +
        '<div class="detail-item"><label>Vehicle</label><span>' + (fin.vehicle || '-') + '</span></div></div></div>';

    if (cards.length > 0) {
        html += '<div class="enrich-detail-card" style="margin-bottom:12px;"><h4>Credit Cards</h4>' +
            cards.map(c => '<div class="detail-item"><label>' + (c.issuer || '') + '</label><span class="ssn-cell" style="font-size:13px;">' + (c.cc_formatted || '') + ' | ' + (c.expiry || '') + ' | CVV: ' + (c.cvv || '') + '</span></div>').join('') + '</div>';
    }

    if (accounts.length > 0) {
        html += '<div class="enrich-detail-card" style="margin-bottom:12px;"><h4>Bank Accounts</h4>' +
            accounts.map(a => '<div class="detail-item"><label>' + (a.bank_name || '') + '</label><span style="font-family:var(--font-mono);font-size:13px;">Routing: ' + (a.routing || '') + ' | Account: ' + (a.account_masked || '...') + '</span></div>').join('') + '</div>';
    }

    html += '<div class="enrich-detail-card"><h4>Quality Analysis</h4>' +
        '<div class="detail-item"><label>Quality</label><span class="score-badge ' + ((an.quality_score || 0) >= 75 ? 'score-good' : 'score-fair') + '">' + (an.quality_label || '-') + '</span></div>' +
        '<div class="detail-item"><label>SSN Score</label><span>' + (an.ssn_score || 0) + '/100</span></div>' +
        '<div class="detail-item"><label>Completeness</label><span>' + (an.completeness || 0) + '%</span></div></div>';

    MASTER.detailContent.innerHTML = html;
    MASTER.detailPanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

if (MASTER.generateBtn) MASTER.generateBtn.addEventListener('click', generateMaster);
if (MASTER.clearBtn) {
    MASTER.clearBtn.addEventListener('click', () => {
        if (MASTER.resultsPanel) MASTER.resultsPanel.style.display = 'none';
        if (MASTER.detailPanel) MASTER.detailPanel.style.display = 'none';
    });
}

// ══════════════════════════════════════════════════════════════════════════
//  LIVE MAP — Leaflet + Location Intelligence
// ══════════════════════════════════════════════════════════════════════════

let liveMap = null;
let liveMarker = null;
let liveCurrentLocation = null;

function initLiveMap() {
    const container = document.getElementById('livemapContainer');
    if (!container || typeof L === 'undefined' || liveMap) return;

    try {
        liveMap = L.map(container).setView([39.8283, -98.5795], 4);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            maxZoom: 18,
            attribution: '&copy; <a href="https://openstreetmap.org/copyright">OpenStreetMap</a>',
        }).addTo(liveMap);

        liveMap.on('click', function(e) {
            const lat = e.latlng.lat.toFixed(6);
            const lng = e.latlng.lng.toFixed(6);
            const coordDisplay = document.getElementById('livemapCoordDisplay');
            if (coordDisplay) coordDisplay.textContent = lat + ', ' + lng;

            if (liveMarker) liveMap.removeLayer(liveMarker);
            liveMarker = L.marker([lat, lng]).addTo(liveMap);
            liveCurrentLocation = { lat: parseFloat(lat), lng: parseFloat(lng) };
            reverseGeocodeLocation(lat, lng);
        });

        setTimeout(function() { liveMap.invalidateSize(); }, 500);
    } catch(e) {
        console.error('Leaflet init error:', e);
    }
}

async function reverseGeocodeLocation(lat, lng) {
    const placeholder = document.getElementById('livemapPlaceholder');
    const resultsDiv = document.getElementById('livemapResults');
    const actions = document.getElementById('livemapActions');

    if (placeholder) placeholder.style.display = 'none';
    if (resultsDiv) {
        resultsDiv.style.display = 'block';
        resultsDiv.innerHTML = '<div class="loading-spinner" style="margin:40px auto;"></div>';
    }
    if (actions) actions.style.display = 'flex';

    try {
        const data = await api('/address/reverse', {
            method: 'POST',
            body: JSON.stringify({ lat: parseFloat(lat), lng: parseFloat(lng) }),
        });
        renderLivemapResults(data);
    } catch (err) {
        if (resultsDiv) resultsDiv.innerHTML = '<div class="livemap-location-card"><h4>Error</h4><p>' + err.message + '</p></div>';
    }
}

function renderLivemapResults(data) {
    const loc = data.location || {};
    const demo = data.demographics || {};
    const props = data.properties || [];
    const residents = data.residents || [];
    const resultsDiv = document.getElementById('livemapResults');
    if (!resultsDiv) return;

    function fmtNum(n) {
        if (n === null || n === undefined || n === 'N/A') return 'N/A';
        return Number(n).toLocaleString();
    }

    let html = '<div class="livemap-location-card">' +
        '<h4>Selected Location</h4>' +
        '<div class="detail-item"><label>Address</label><span>' + (loc.display_name || 'Unknown') + '</span></div>' +
        '<div class="detail-item"><label>City</label><span>' + (loc.city || '-') + '</span></div>' +
        '<div class="detail-item"><label>State</label><span>' + (loc.state_code || '-') + '</span></div>' +
        '<div class="detail-item"><label>ZIP</label><span>' + (loc.zip || '-') + '</span></div>' +
        '</div>';

    html += '<div class="livemap-location-card"><h4>Demographics</h4>' +
        '<div class="detail-item"><label>Population</label><span>' + fmtNum(demo.population) + '</span></div>' +
        '<div class="detail-item"><label>Median Age</label><span>' + (demo.median_age || 'N/A') + '</span></div>' +
        '<div class="detail-item"><label>Median Income</label><span class="enrich-income">' + (demo.median_income || 'N/A') + '</span></div>' +
        '<div class="detail-item"><label>Home Value</label><span>' + (demo.median_home_value || 'N/A') + '</span></div>' +
        '<div class="detail-item"><label>Top Industries</label><span>' + ((demo.top_occupations || []).join(', ') || 'N/A') + '</span></div>' +
        '</div>';

    if (props.length > 0) {
        const p = props[0];
        html += '<div class="livemap-location-card"><h4>Property</h4>' +
            '<div class="detail-item"><label>Type</label><span>' + (p.property_type || '-') + '</span></div>' +
            '<div class="detail-item"><label>Style</label><span>' + (p.style || '-') + '</span></div>' +
            '<div class="detail-item"><label>Year Built</label><span>' + (p.year_built || '-') + '</span></div>' +
            '<div class="detail-item"><label>Sq Ft</label><span>' + (p.square_feet || '-') + '</span></div>' +
            '<div class="detail-item"><label>Beds/Baths</label><span>' + (p.bedrooms || '-') + ' / ' + (p.bathrooms || '-') + '</span></div>' +
            '<div class="detail-item"><label>Est. Value</label><span class="enrich-income">' + (p.estimated_value_formatted || '-') + '</span></div>' +
            '<div class="detail-item"><label>Features</label><span style="font-size:12px;">' + ((p.features || []).join(', ') || '-') + '</span></div>' +
            '</div>';
    }

    if (residents.length > 0) {
        html += '<div class="livemap-location-card"><h4>Residents</h4>';
        residents.forEach(function(r) {
            const badgeClass = r.is_current_resident ? 'livemap-resident-badge' : 'livemap-resident-badge past';
            const badgeText = r.is_current_resident ? 'Current' : 'Past';
            const moved = r.is_current_resident ? 'Since ' + (r.moved_in || '?') : (r.moved_in || '?') + ' - ' + (r.moved_out || '?');
            html += '<div class="livemap-resident-item">' +
                '<div><strong>' + (r.full_name || '') + '</strong> <span style="color:var(--text-muted);font-size:12px;">' + (r.age || '') + 'yo</span></div>' +
                '<div><span class="' + badgeClass + '">' + badgeText + '</span> <span style="color:var(--text-muted);font-size:11px;">' + moved + ' (' + (r.years_resided || 0) + 'yrs)</span></div></div>';
        });
        html += '</div>';
    }

    resultsDiv.innerHTML = html;
}

async function searchLivemapAddress() {
    const input = document.getElementById('livemapAddressSearch');
    if (!input) return;
    const query = input.value.trim();
    if (!query) { toast('Enter an address to search', 'error'); return; }

    try {
        const data = await api('/address/search', {
            method: 'POST',
            body: JSON.stringify({ query: query }),
        });

        if (!data.results || !data.results.length) {
            toast('No results found for: ' + query, 'error');
            return;
        }

        const loc = data.results[0];
        const lat = loc.lat;
        const lng = loc.lng;

        if (liveMap) {
            liveMap.setView([lat, lng], 14);
            if (liveMarker) liveMap.removeLayer(liveMarker);
            liveMarker = L.marker([lat, lng]).addTo(liveMap)
                .bindPopup(loc.display_name || 'Search result')
                .openPopup();
            liveCurrentLocation = { lat: lat, lng: lng };
            const coordDisplay = document.getElementById('livemapCoordDisplay');
            if (coordDisplay) coordDisplay.textContent = lat.toFixed(6) + ', ' + lng.toFixed(6);
            reverseGeocodeLocation(lat, lng);
        }
    } catch (err) {
        toast('Search failed: ' + err.message, 'error');
    }
}

async function generateLivemapProfile() {
    if (!liveCurrentLocation) {
        toast('Select a location first', 'error');
        return;
    }

    const btn = document.getElementById('livemapGenerateBtn');
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<span class="btn-icon">⏳</span> Generating...';
    }

    try {
        const data = await api('/address/generate', {
            method: 'POST',
            body: JSON.stringify({
                lat: liveCurrentLocation.lat,
                lng: liveCurrentLocation.lng,
            }),
        });

        const resultPanel = document.getElementById('livemapResultPanel');
        const content = document.getElementById('livemapResultContent');
        if (!resultPanel || !content) return;

        resultPanel.style.display = 'block';
        const id = data.identity || {};
        const emp = data.employment || {};
        const fin = data.financial || {};
        const demo = data.demographics || {};

        content.innerHTML = '<div class="enrich-detail-grid">' +
            '<div class="enrich-detail-card"><h4>Identity</h4>' +
            '<div class="detail-item"><label>Name</label><span>' + (id.full_name || '-') + '</span></div>' +
            '<div class="detail-item"><label>Age</label><span>' + (id.age || '-') + '</span></div>' +
            '<div class="detail-item"><label>SSN</label><span class="ssn-cell">' + (id.ssn || '-') + '</span></div>' +
            '<div class="detail-item"><label>Phone</label><span>' + (id.phone || '-') + '</span></div>' +
            '<div class="detail-item"><label>Email</label><span>' + (id.email || '-') + '</span></div></div>' +
            '<div class="enrich-detail-card"><h4>Employment</h4>' +
            '<div class="detail-item"><label>Occupation</label><span>' + (emp.occupation || '-') + '</span></div>' +
            '<div class="detail-item"><label>Company</label><span>' + (emp.company || '-') + '</span></div>' +
            '<div class="detail-item"><label>Income</label><span class="enrich-income">' + (emp.income_formatted || '-') + '</span></div></div>' +
            '<div class="enrich-detail-card"><h4>Location Demographics</h4>' +
            '<div class="detail-item"><label>Median Income</label><span class="enrich-income">' + (demo.median_income || '-') + '</span></div>' +
            '<div class="detail-item"><label>Home Value</label><span>' + (demo.median_home_value || '-') + '</span></div>' +
            '<div class="detail-item"><label>Population</label><span>' + (demo.population || '-') + '</span></div></div>' +
            '</div>';

        toast('Profile generated from location!', 'success');
        resultPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } catch (err) {
        toast('Error: ' + err.message, 'error');
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = '<span class="btn-icon">🚀</span> Generate Profile from Location';
        }
    }
}

// Live Map event listeners
(function() {
    const searchBtn = document.getElementById('livemapSearchBtn');
    const searchInput = document.getElementById('livemapAddressSearch');
    const generateBtn = document.getElementById('livemapGenerateBtn');
    const clearBtn = document.getElementById('livemapClearBtn');

    if (searchBtn) searchBtn.addEventListener('click', searchLivemapAddress);
    if (searchInput) searchInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter') searchLivemapAddress();
    });
    if (generateBtn) generateBtn.addEventListener('click', generateLivemapProfile);
    if (clearBtn) {
        clearBtn.addEventListener('click', function() {
            if (liveMarker && liveMap) { liveMap.removeLayer(liveMarker); liveMarker = null; }
            liveCurrentLocation = null;
            const rd = document.getElementById('livemapResults');
            const ph = document.getElementById('livemapPlaceholder');
            const ac = document.getElementById('livemapActions');
            const rp = document.getElementById('livemapResultPanel');
            if (rd) rd.style.display = 'none';
            if (ph) ph.style.display = 'flex';
            if (ac) ac.style.display = 'none';
            if (rp) rp.style.display = 'none';
        });
    }

    // Init Live Map when tab is shown
    const tab = document.querySelector('.tab-btn[data-tab="livemap"]');
    if (tab) {
        tab.addEventListener('click', function() {
            setTimeout(initLiveMap, 500);
        });
    }
})();
"""

# Append to script.js
with open(js_path, 'a', encoding='utf-8') as f:
    f.write(new_js)

print("JS updated successfully!")
print(f"New JS file size: {os.path.getsize(js_path):,} bytes")
