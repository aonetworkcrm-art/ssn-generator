/* ══════════════════════════════════════════════════════════════════════════
   🔢 SSN GENERATOR — Frontend Application Logic
   ══════════════════════════════════════════════════════════════════════════ */

// ─── State ────────────────────────────────────────────────────────────────
const state = {
    generatedSSNs: [],
    darkMode: true,
};

// ─── DOM References ───────────────────────────────────────────────────────
const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

const DOM = {
    generateBtn: $('#generateBtn'),
    clearBtn: $('#clearBtn'),
    countInput: $('#countInput'),
    countRange: $('#countRange'),
    modeSelect: $('#modeSelect'),
    stateSelect: $('#stateSelectSsn'),
    dobCheck: $('#dobCheck'),
    resultsPanel: $('#resultsPanel'),
    resultsBody: $('#resultsBody'),
    resultCount: $('#resultCount'),
    copyBtn: $('#copyBtn'),
    exportBtn: $('#exportBtn'),
    exportMenu: $('#exportMenu'),
    validateInput: $('#validateInput'),
    validateBtn: $('#validateBtn'),
    validateResult: $('#validateResult'),
    stateSearchInput: $('#stateSearchInput'),
    statesList: $('#statesList'),
    statesCount: $('#statesCount'),
    themeToggle: $('#themeToggle'),
    toastContainer: $('#toastContainer'),
    statHistorical: $('#statHistorical'),
    statRandomized: $('#statRandomized'),
    statStates: $('#statStates'),
    statSession: $('#statSession'),
    // Identity panels
    identityCount: $('#identityCount'),
    identityCountRange: $('#identityCountRange'),
    stateSelectIdentity: $('#stateSelectIdentity'),
    ageMinInput: $('#ageMinInput'),
    ageMaxInput: $('#ageMaxInput'),
    generateIdentityBtn: $('#generateIdentityBtn'),
    identityResultsPanel: $('#identityResultsPanel'),
    identityResultsBody: $('#identityResultsBody'),
    identityResultCount: $('#identityResultCount'),
    // Survey panels
    surveyCount: $('#surveyCount'),
    surveyCountRange: $('#surveyCountRange'),
    stateSelectSurvey: $('#stateSelectSurvey'),
    minScoreRange: $('#minScoreRange'),
    minScoreValue: $('#minScoreValue'),
    generateSurveyBtn: $('#generateSurveyBtn'),
    surveyResultsPanel: $('#surveyResultsPanel'),
    surveyResultsBody: $('#surveyResultsBody'),
    surveyResultCount: $('#surveyResultCount'),
    // CC panels
    ccCount: $('#ccCount'),
    ccCountRange: $('#ccCountRange'),
    ccIssuer: $('#ccIssuer'),
    ccBank: $('#ccBank'),
    generateCcBtn: $('#generateCcBtn'),
    ccResultsPanel: $('#ccResultsPanel'),
    ccResultsBody: $('#ccResultsBody'),
    ccResultCount: $('#ccResultCount'),
    // Bank panels
    bankCount: $('#bankCount'),
    bankCountRange: $('#bankCountRange'),
    bankSelect: $('#bankSelect'),
    bankDistrict: $('#bankDistrict'),
    bankAcctLength: $('#bankAcctLength'),
    generateBankBtn: $('#generateBankBtn'),
    bankResultsPanel: $('#bankResultsPanel'),
    bankResultsBody: $('#bankResultsBody'),
    bankResultCount: $('#bankResultCount'),
    // Enrichment panels
    enrichCount: $('#enrichCount'),
    enrichCountRange: $('#enrichCountRange'),
    stateSelectEnrich: $('#stateSelectEnrich'),
    enrichAgeMin: $('#enrichAgeMin'),
    enrichAgeMax: $('#enrichAgeMax'),
    generateEnrichBtn: $('#generateEnrichBtn'),
    enrichResultsPanel: $('#enrichResultsPanel'),
    enrichResultsBody: $('#enrichResultsBody'),
    enrichResultCount: $('#enrichResultCount'),
    enrichDetailPanel: $('#enrichDetailPanel'),
    enrichDetailContent: $('#enrichDetailContent'),
    // US Map
    usMapSvg: $('#usMapSvg'),
    selectedStateBadge: $('#selectedStateBadge'),
    mapStateSelect: $('#mapStateSelect'),
    generateFromMapBtn: $('#generateFromMapBtn'),
    // Pattern Analyzer
    patternSsnInput: $('#patternSsnInput'),
    patternSsnBtn: $('#patternSsnBtn'),
    patternSsnResult: $('#patternSsnResult'),
    patternAgeInput: $('#patternAgeInput'),
    patternStateInput: $('#patternStateInput'),
    patternDemoBtn: $('#patternDemoBtn'),
    patternDemoResult: $('#patternDemoResult'),
    patternNameInput: $('#patternNameInput'),
    patternNameState: $('#patternNameState'),
    patternNameBtn: $('#patternNameBtn'),
    patternNameResult: $('#patternNameResult'),
    // Full Profile
    profileCount: $('#profileCount'),
    profileCountRange: $('#profileCountRange'),
    stateSelectProfile: $('#stateSelectProfile'),
    profileAgeMin: $('#profileAgeMin'),
    profileAgeMax: $('#profileAgeMax'),
    profileCcCheck: $('#profileCcCheck'),
    profileBankCheck: $('#profileBankCheck'),
    generateProfileBtn: $('#generateProfileBtn'),
    profileResultsPanel: $('#profileResultsPanel'),
    profileResultsBody: $('#profileResultsBody'),
    profileResultCount: $('#profileResultCount'),
    profileDetailPanel: $('#profileDetailPanel'),
    profileDetailContent: $('#profileDetailContent'),
};

// ─── Sync count input with range ──────────────────────────────────────────
DOM.countRange.addEventListener('input', () => {
    DOM.countInput.value = DOM.countRange.value;
});
DOM.countInput.addEventListener('input', () => {
    const val = Math.min(Math.max(parseInt(DOM.countInput.value) || 1, 1), 1000);
    DOM.countInput.value = val;
    DOM.countRange.value = Math.min(val, 100);
});

// ─── Theme Toggle ─────────────────────────────────────────────────────────
DOM.themeToggle.addEventListener('click', () => {
    state.darkMode = !state.darkMode;
    document.documentElement.setAttribute('data-theme', state.darkMode ? 'dark' : 'light');
    DOM.themeToggle.textContent = state.darkMode ? '🌙' : '☀️';
    localStorage.setItem('ssn-theme', state.darkMode ? 'dark' : 'light');
});

// Restore theme
const savedTheme = localStorage.getItem('ssn-theme');
if (savedTheme) {
    state.darkMode = savedTheme === 'dark';
    document.documentElement.setAttribute('data-theme', savedTheme);
    DOM.themeToggle.textContent = state.darkMode ? '🌙' : '☀️';
}

// ─── Toast System ─────────────────────────────────────────────────────────
function toast(message, type = 'info') {
    const el = document.createElement('div');
    el.className = `toast toast-${type}`;
    el.textContent = message;
    DOM.toastContainer.appendChild(el);
    setTimeout(() => {
        el.style.opacity = '0';
        el.style.transform = 'translateX(100px)';
        el.style.transition = 'all 0.3s ease';
        setTimeout(() => el.remove(), 300);
    }, 3000);
}

// ─── API Calls ────────────────────────────────────────────────────────────
async function api(endpoint, options = {}) {
    const url = `/api${endpoint}`;
    const config = {
        headers: { 'Content-Type': 'application/json' },
        ...options,
    };
    
    try {
        const res = await fetch(url, config);
        const data = await res.json();
        if (!data.success) {
            throw new Error(data.error || 'API error');
        }
        return data;
    } catch (err) {
        throw new Error(`API Error: ${err.message}`);
    }
}

// ─── Generate SSNs ────────────────────────────────────────────────────────
async function generateSSNs() {
    const count = parseInt(DOM.countInput.value) || 5;
    const mode = DOM.modeSelect.value;
    const state = DOM.stateSelect.value;
    const withDob = DOM.dobCheck.checked;
    
    DOM.generateBtn.disabled = true;
    DOM.generateBtn.innerHTML = '<span class="btn-icon">⏳</span> Generating...';
    
    try {
        const params = new URLSearchParams({ count, mode, with_dob: withDob });
        if (state) params.set('state', state);
        
        const data = await api(`/generate?${params}`);
        state.generatedSSNs = data.ssns;
        renderResults(data.ssns);
        updateSessionStats(data.ssns.length);
        
        const stateLabel = state ? ` for ${state}` : '';
        toast(`✅ Generated ${data.ssns.length} SSN${data.ssns.length > 1 ? 's' : ''}${stateLabel}`, 'success');
    } catch (err) {
        toast(`❌ ${err.message}`, 'error');
        console.error(err);
    } finally {
        DOM.generateBtn.disabled = false;
        DOM.generateBtn.innerHTML = '<span class="btn-icon">⚡</span> Generar SSNs';
    }
}

// ─── Render Results ───────────────────────────────────────────────────────
function renderResults(ssns) {
    DOM.resultsPanel.style.display = 'block';
    DOM.resultCount.textContent = `${ssns.length} SSN${ssns.length > 1 ? 's' : ''}`;
    
    DOM.resultsBody.innerHTML = ssns.map((s, i) => `
        <tr>
            <td>${i + 1}</td>
            <td class="ssn-cell">${s.ssn}</td>
            <td>${s.area}</td>
            <td>${String(s.group).padStart(2, '0')}</td>
            <td>${String(s.serial).padStart(4, '0')}</td>
            <td class="state-cell">${s.state || '-'}</td>
            <td class="mode-cell">${s.mode || '-'}</td>
            <td>${s.dob || '-'}</td>
        </tr>
    `).join('');
    
    // Smooth scroll to results
    DOM.resultsPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ─── Copy to Clipboard ────────────────────────────────────────────────────
DOM.copyBtn.addEventListener('click', () => {
    if (!state.generatedSSNs.length) {
        toast('No SSNs to copy', 'error');
        return;
    }
    
    const text = state.generatedSSNs.map(s => s.ssn).join('\n');
    navigator.clipboard.writeText(text).then(() => {
        toast(`📋 Copied ${state.generatedSSNs.length} SSNs to clipboard`, 'success');
    }).catch(() => {
        toast('Failed to copy', 'error');
    });
});

// ─── Export Dropdown ──────────────────────────────────────────────────────
DOM.exportBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    DOM.exportMenu.classList.toggle('active');
});

document.addEventListener('click', () => {
    DOM.exportMenu.classList.remove('active');
});

DOM.exportMenu.querySelectorAll('.dropdown-item').forEach(item => {
    item.addEventListener('click', async () => {
        DOM.exportMenu.classList.remove('active');
        const format = item.dataset.format;
        
        if (!state.generatedSSNs.length) {
            toast('No SSNs to export. Generate some first!', 'error');
            return;
        }
        
        try {
            const data = await api('/export', {
                method: 'POST',
                body: JSON.stringify({ format, ssns: state.generatedSSNs }),
            });
            
            // Trigger download
            const a = document.createElement('a');
            a.href = `/api/download/${data.filename}`;
            a.download = data.filename;
            a.click();
            
            toast(`💾 Exported ${data.count} SSNs as ${format.toUpperCase()}`, 'success');
        } catch (err) {
            toast(`❌ Export failed: ${err.message}`, 'error');
        }
    });
});

// ─── Clear ────────────────────────────────────────────────────────────────
DOM.clearBtn.addEventListener('click', () => {
    state.generatedSSNs = [];
    DOM.resultsPanel.style.display = 'none';
    DOM.resultsBody.innerHTML = '';
    DOM.resultCount.textContent = '0 SSNs';
    updateSessionStats(0);
    toast('🗑️ Results cleared', 'info');
});

// ─── Validate SSN ─────────────────────────────────────────────────────────
DOM.validateBtn.addEventListener('click', validateSSN);
DOM.validateInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') validateSSN();
});

async function validateSSN() {
    const input = DOM.validateInput.value.trim();
    if (!input) {
        toast('Please enter an SSN', 'error');
        return;
    }
    
    try {
        const data = await api('/validate', {
            method: 'POST',
            body: JSON.stringify({ ssns: [input] }),
        });
        
        const result = data.results[0];
        const el = DOM.validateResult;
        
        if (result.valid) {
            el.className = 'validate-result validate-valid';
            el.innerHTML = `
                <div>
                    <strong>✅ ${result.formatted} — SSN VÁLIDO</strong>
                    <div class="validate-detail">Cumple con todas las reglas del SSA</div>
                </div>
            `;
            toast('✅ SSN is valid!', 'success');
        } else {
            el.className = 'validate-result validate-invalid';
            el.innerHTML = `
                <div>
                    <strong>❌ ${result.formatted || result.input} — SSN INVÁLIDO</strong>
                    ${result.errors.map(e => `<div class="validate-detail">• ${e}</div>`).join('')}
                </div>
            `;
            toast('❌ SSN is invalid', 'error');
        }
    } catch (err) {
        toast(`❌ ${err.message}`, 'error');
    }
}

// ─── Tab Navigation ──────────────────────────────────────────────────────
$$('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        $$('.tab-btn').forEach(b => b.classList.remove('active'));
        $$('.tab-panel').forEach(p => p.classList.remove('active'));
        btn.classList.add('active');
        const tab = btn.dataset.tab;
        const panel = document.getElementById(`panel${tab.charAt(0).toUpperCase() + tab.slice(1)}`);
        if (panel) panel.classList.add('active');
    });
});

// ─── US Map State ─────────────────────────────────────────────────────────
let selectedMapState = '';

function renderUSMap() {
    const svg = DOM.usMapSvg;
    const dims = getMapDimensions();
    svg.setAttribute('viewBox', `0 0 ${dims.width} ${dims.height}`);
    svg.setAttribute('width', '100%');
    svg.setAttribute('height', '100%');
    
    // Sort states: row then column for proper z-ordering
    const states = Object.entries(US_STATE_TILES)
        .map(([code, tile]) => ({ code, ...tile, pos: getStatePosition(code) }))
        .sort((a, b) => a.row - b.row || a.col - b.col);
    
    // Find region for each state
    function getRegion(code) {
        for (const [region, st] of Object.entries(STATE_REGIONS)) {
            if (st.includes(code)) return region;
        }
        return 'Midwest';
    }
    
    const tw = US_MAP_CONFIG.tileWidth;
    const th = US_MAP_CONFIG.tileHeight;
    const br = US_MAP_CONFIG.borderRadius;
    
    svg.innerHTML = states.map(s => {
        const region = getRegion(s.code);
        const color = REGION_COLORS[region];
        
        return `
            <g class="us-state-tile" data-state="${s.code}" data-name="${s.name}" data-region="${region}" 
               transform="translate(${s.pos.x}, ${s.pos.y})">
                <rect width="${tw}" height="${th}" rx="${br}" ry="${br}"
                      class="us-state-rect" />
                <text x="${tw/2}" y="${th/2}" text-anchor="middle" dominant-baseline="central"
                      class="us-state-code">${s.code}</text>
                <title>${s.name} (${s.code})</title>
            </g>
        `;
    }).join('');
    
    // Add event listeners
    svg.querySelectorAll('.us-state-tile').forEach(g => {
        g.addEventListener('click', () => {
            const code = g.dataset.state;
            selectMapState(code);
        });
    });
    
    // Populate map state select
    const select = DOM.mapStateSelect;
    states.forEach(s => {
        const opt = document.createElement('option');
        opt.value = s.code;
        opt.textContent = `${s.code} — ${s.name}`;
        select.appendChild(opt);
    });
    
    // Also populate the map select for the pattern tab's state prefix
    populateMapStateSelects();
    
    // Populate sub-region filter
    populateSubRegionFilter();
}

function populateMapStateSelects() {
    const states = Object.entries(US_STATE_TILES).map(([code, tile]) => ({ code, name: tile.name }));
    // This is already done in renderUSMap, but also add to any other selects
}

function selectMapState(code) {
    selectedMapState = code;
    
    // Update badge
    const tile = US_STATE_TILES[code];
    DOM.selectedStateBadge.textContent = `📍 ${code} — ${tile.name}`;
    DOM.selectedStateBadge.style.color = 'var(--accent-primary)';
    
    // Update SVG tiles
    DOM.usMapSvg.querySelectorAll('.us-state-tile').forEach(g => {
        g.classList.toggle('selected', g.dataset.state === code);
    });
    
    // Update select dropdown
    DOM.mapStateSelect.value = code;
    
    // Populate the SSN tab state selector
    if (DOM.stateSelect) DOM.stateSelect.value = code;
    if (DOM.stateSelectIdentity) DOM.stateSelectIdentity.value = code;
    if (DOM.stateSelectEnrich) DOM.stateSelectEnrich.value = code;
    
    // Show territory info if applicable
    const terrInfo = document.getElementById('territoryInfo');
    const terrContent = document.getElementById('territoryInfoContent');
    const terr = TERRITORY_INFO[code];
    if (terr && terrInfo) {
        terrInfo.style.display = 'block';
        terrContent.innerHTML = `
            <div class="territory-info-header">🏝️ ${terr.name}</div>
            <div class="territory-info-detail">
                <span>👥 Population: ${terr.population}</span>
                <span>🏛️ Capital: ${terr.capital}</span>
            </div>
        `;
    } else if (terrInfo) {
        terrInfo.style.display = 'none';
    }
    
    // Update sub-region filter availability
    updateSubRegionFilter(code);
    
    toast(`🗺️ Selected ${tile.name} (${code})`, 'info');
}

// ─── Generate from Map ────────────────────────────────────────────────────
DOM.generateFromMapBtn.addEventListener('click', async () => {
    if (!selectedMapState) {
        toast('❌ Click a state on the map first!', 'error');
        return;
    }
    // Set the state in the SSN tab and trigger generation
    if (DOM.stateSelect) DOM.stateSelect.value = selectedMapState;
    // Switch to SSN tab
    const ssnTab = document.querySelector('.tab-btn[data-tab="ssn"]');
    if (ssnTab) ssnTab.click();
    // Short delay then generate
    setTimeout(() => {
        if (DOM.generateBtn) DOM.generateBtn.click();
        toast(`⚡ Generating SSNs for ${selectedMapState}...`, 'info');
    }, 300);
});

DOM.enrichFromMapBtn = document.getElementById('enrichFromMapBtn');
DOM.enrichFromMapBtn.addEventListener('click', async () => {
    if (!selectedMapState) {
        toast('❌ Click a state on the map first!', 'error');
        return;
    }
    // Set the state in Enrichment tab
    if (DOM.stateSelectEnrich) DOM.stateSelectEnrich.value = selectedMapState;
    // Switch to Enrichment tab
    const enrichTab = document.querySelector('.tab-btn[data-tab="enrich"]');
    if (enrichTab) enrichTab.click();
    // Short delay then generate
    setTimeout(() => {
        if (DOM.generateEnrichBtn) DOM.generateEnrichBtn.click();
        toast(`📊 Generating enriched profile for ${selectedMapState}...`, 'info');
    }, 300);
});

// ─── Sub-Region Filter ────────────────────────────────────────────────────
function populateSubRegionFilter() {
    const select = document.getElementById('subRegionSelect');
    if (!select) return;
    
    // Clear existing options (keep the first "All" option)
    while (select.options.length > 1) {
        select.remove(1);
    }
    
    // Add sub-regions grouped by state
    const sortedStates = Object.entries(STATE_SUBREGIONS).sort((a, b) => a[0].localeCompare(b[0]));
    for (const [stateCode, subregions] of sortedStates) {
        for (const sr of subregions) {
            const opt = document.createElement('option');
            opt.value = `${stateCode}:${sr.code}`;
            opt.textContent = `${stateCode} — ${sr.name}`;
            opt.dataset.stateCode = stateCode;
            select.appendChild(opt);
        }
    }
    
    // Handle selection
    select.addEventListener('change', () => {
        const val = select.value;
        if (!val) {
            // Deselect all
            DOM.usMapSvg.querySelectorAll('.us-state-tile.selected').forEach(g => g.classList.remove('selected'));
            document.getElementById('selectedStateBadge').textContent = 'No state selected';
            selectedMapState = '';
            return;
        }
        const stateCode = val.split(':')[0];
        selectMapState(stateCode);
    });
}

function updateSubRegionFilter(stateCode) {
    const select = document.getElementById('subRegionSelect');
    if (!select) return;
    
    const subregions = STATE_SUBREGIONS[stateCode];
    if (!subregions) {
        // No sub-regions for this state, clear selection if one was set
        select.value = '';
        return;
    }
    
    // Don't auto-select, just leave the filter as-is
    // The sub-region is for informational purposes on the map
}

// ─── Map State Select ──────────────────────────────────────────────────────
DOM.mapStateSelect.addEventListener('change', () => {
    if (DOM.mapStateSelect.value) {
        selectMapState(DOM.mapStateSelect.value);
    }
});


// ─── Pattern Analyzer Tabs ────────────────────────────────────────────────
$$('.pattern-tab').forEach(tab => {
    tab.addEventListener('click', () => {
        $$('.pattern-tab').forEach(t => t.classList.remove('active'));
        $$('.pattern-content').forEach(c => c.classList.remove('active'));
        tab.classList.add('active');
        const target = document.getElementById(`pattern${tab.dataset.pattern.charAt(0).toUpperCase() + tab.dataset.pattern.slice(1).replace(/-([a-z])/g, (g) => g[1].toUpperCase())}`);
        if (target) target.classList.add('active');
    });
});

// ─── Analyze SSN ──────────────────────────────────────────────────────────
DOM.patternSsnBtn.addEventListener('click', analyzePatternSSN);
DOM.patternSsnInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') analyzePatternSSN();
});

async function analyzePatternSSN() {
    const ssn = DOM.patternSsnInput.value.trim();
    if (!ssn) {
        toast('Enter an SSN to analyze', 'error');
        return;
    }
    
    DOM.patternSsnBtn.disabled = true;
    DOM.patternSsnBtn.innerHTML = '<span class="btn-icon">⏳</span> Analyzing...';
    
    try {
        const data = await api('/patterns/analyze-ssn', {
            method: 'POST',
            body: JSON.stringify({ ssn, state: selectedMapState || null }),
        });
        
        const result = DOM.patternSsnResult;
        const scoreClass = data.score >= 90 ? 'score-excellent' : data.score >= 75 ? 'score-good' : data.score >= 50 ? 'score-fair' : 'score-low';
        
        result.innerHTML = `
            <div class="pattern-ssn-result">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
                    <div>
                        <strong style="font-family:var(--font-mono);font-size:18px;">${data.formatted}</strong>
                        <span class="score-badge ${scoreClass}" style="margin-left:12px;">${data.score}/100 — ${data.coherence}</span>
                    </div>
                </div>
                <div class="pattern-details">
                    ${data.reasons ? data.reasons.map(r => `<div class="pattern-reason">${r}</div>`).join('') : '<div class="pattern-reason">No analysis details available</div>'}
                </div>
            </div>
        `;
        
        DOM.patternSsnResult.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    } catch (err) {
        DOM.patternSsnResult.innerHTML = `<div class="pattern-error">❌ ${err.message}</div>`;
    } finally {
        DOM.patternSsnBtn.disabled = false;
        DOM.patternSsnBtn.innerHTML = '<span class="btn-icon">🔍</span> Analyze SSN';
    }
}

// ─── Demographic Match ────────────────────────────────────────────────────
DOM.patternDemoBtn.addEventListener('click', findDemographicMatch);
DOM.patternAgeInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') findDemographicMatch();
});

async function findDemographicMatch() {
    const age = parseInt(DOM.patternAgeInput.value) || 35;
    const state = DOM.patternStateInput.value.trim().toUpperCase() || null;
    
    DOM.patternDemoBtn.disabled = true;
    DOM.patternDemoBtn.innerHTML = '<span class="btn-icon">⏳</span> Finding...';
    
    try {
        const params = new URLSearchParams({ age });
        if (state) params.set('state', state);
        
        const data = await api(`/patterns/demographic?${params}`);
        
        const result = DOM.patternDemoResult;
        result.innerHTML = `
            <div style="margin-bottom:12px;">
                <strong>Age: ${data.age}</strong> (Group: ${data.age_group}) 
                ${data.state ? `| State: ${data.state}` : ''}
            </div>
            <div class="pattern-details">
                <div style="font-size:14px;font-weight:600;color:var(--text-secondary);margin-bottom:8px;">
                    Top 10 Best Matching States:
                </div>
                ${data.best_matches.slice(0, 10).map((m, i) => `
                    <div class="pattern-reason ${selectedMapState === m.state ? 'pattern-active' : ''}" 
                         style="cursor:pointer;" onclick="selectMapState('${m.state}')">
                        <strong>#${i+1}</strong> ${m.state} — ${m.name}
                        <span style="color:var(--text-muted);float:right;">
                            Median Age: ${m.median_age} | ${m.age_group_pct}% in group
                        </span>
                    </div>
                `).join('')}
            </div>
        `;
    } catch (err) {
        DOM.patternDemoResult.innerHTML = `<div class="pattern-error">❌ ${err.message}</div>`;
    } finally {
        DOM.patternDemoBtn.disabled = false;
        DOM.patternDemoBtn.innerHTML = '<span class="btn-icon">📊</span> Find Match';
    }
}

// ─── Suggest for Name ─────────────────────────────────────────────────────
DOM.patternNameBtn.addEventListener('click', suggestForName);
DOM.patternNameInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') suggestForName();
});

async function suggestForName() {
    const lastName = DOM.patternNameInput.value.trim();
    const state = DOM.patternNameState.value.trim().toUpperCase() || null;
    
    if (!lastName) {
        toast('Enter a last name', 'error');
        return;
    }
    
    DOM.patternNameBtn.disabled = true;
    DOM.patternNameBtn.innerHTML = '<span class="btn-icon">⏳</span> Suggesting...';
    
    try {
        const params = new URLSearchParams({ last_name: lastName });
        if (state) params.set('state', state);
        
        const data = await api(`/patterns/suggest?${params}`);
        
        const result = DOM.patternNameResult;
        result.innerHTML = `
            <div style="margin-bottom:12px;">
                <strong>Last name: ${data.last_name}</strong>
                <span style="color:var(--text-muted);margin-left:12px;">
                    Found in ${data.total_matching_states} states
                    ${data.primary_state ? `| Primary: ${data.primary_state}` : ''}
                </span>
            </div>
            ${data.found_in_states && data.found_in_states.length > 0 ? `
            <div class="pattern-details" style="margin-bottom:12px;">
                <div style="font-size:13px;color:var(--text-muted);margin-bottom:4px;">Top states where this surname appears:</div>
                <div style="display:flex;flex-wrap:wrap;gap:4px;">
                    ${data.found_in_states.slice(0, 10).map(s => 
                        `<span class="state-chip" onclick="selectMapState('${s}')" style="cursor:pointer;">${s}</span>`
                    ).join('')}
                </div>
            </div>
            ` : ''}
            ${data.suggested_ssns && data.suggested_ssns.length > 0 ? `
            <div class="pattern-details">
                <div style="font-size:14px;font-weight:600;color:var(--accent-gold);margin-bottom:8px;">
                    💡 Suggested SSNs:
                </div>
                ${data.suggested_ssns.map((s, i) => `
                    <div class="pattern-reason">
                        <strong style="font-family:var(--font-mono);font-size:16px;">${s}</strong>
                        <span class="score-badge ${data.coherence[i] === 'Excellent' ? 'score-excellent' : data.coherence[i] === 'Good' ? 'score-good' : 'score-fair'}">
                            ${data.coherence[i]}
                        </span>
                    </div>
                `).join('')}
            </div>
            ` : ''}
        `;
    } catch (err) {
        DOM.patternNameResult.innerHTML = `<div class="pattern-error">❌ ${err.message}</div>`;
    } finally {
        DOM.patternNameBtn.disabled = false;
        DOM.patternNameBtn.innerHTML = '<span class="btn-icon">💡</span> Suggest SSNs';
    }
}

// ─── Load States (populate all state selects) ──────────────────────────────
async function loadStates() {
    try {
        const data = await api('/states');
        const states = data.states;
        
        // Populate all state selects
        const selects = [DOM.stateSelect, DOM.stateSelectIdentity, DOM.stateSelectSurvey, DOM.stateSelectEnrich, DOM.stateSelectProfile, document.getElementById('masterState')];
        selects.forEach(select => {
            if (!select) return;
            states.forEach(s => {
                const opt = document.createElement('option');
                opt.value = s.code;
                opt.textContent = `${s.code} — ${s.name}`;
                select.appendChild(opt);
            });
        });
        
        // Populate list
        DOM.statesCount.textContent = `${states.length} estados`;
        renderStates(states);
    } catch (err) {
        console.error('Failed to load states:', err);
    }
}

function renderStates(states) {
    DOM.statesList.innerHTML = states.map(s => {
        const rangesStr = s.ranges.map(r => `${String(r.start).padStart(3, '0')}-${String(r.end).padStart(3, '0')}`).join(', ');
        return `
            <div class="state-item">
                <span class="state-code">${s.code}</span>
                <span class="state-name">${s.name}</span>
                <span class="state-ranges">${rangesStr}</span>
            </div>
        `;
    }).join('');
}

// ─── Filter States ────────────────────────────────────────────────────────
DOM.stateSearchInput.addEventListener('input', async () => {
    const q = DOM.stateSearchInput.value.toLowerCase();
    try {
        const data = await api('/states');
        const filtered = data.states.filter(s => 
            s.code.toLowerCase().includes(q) || 
            s.name.toLowerCase().includes(q)
        );
        renderStates(filtered);
    } catch (err) {
        console.error(err);
    }
});

// ══════════════════════════════════════════════════════════════════════════
//  🔮 IDENTITY ORACLE — Real People Cloning Engine
// ══════════════════════════════════════════════════════════════════════════

// Oracle tab switching
const oracleTabs = document.querySelectorAll('.oracle-tab');
oracleTabs.forEach(function(tab) {
    tab.addEventListener('click', function() {
        oracleTabs.forEach(function(t) { t.classList.remove('active'); });
        this.classList.add('active');
        const contents = document.querySelectorAll('.oracle-content');
        contents.forEach(function(c) { c.classList.remove('active'); });
        const target = document.getElementById('oracle' + this.dataset.otab.charAt(0).toUpperCase() + this.dataset.otab.slice(1));
        if (target) target.classList.add('active');
    });
});

// Oracle: Batch Clone
const oracleBatchBtn = document.getElementById('oracleBatchBtn');
if (oracleBatchBtn) {
    oracleBatchBtn.addEventListener('click', oracleBatchClone);
}

async function oracleBatchClone() {
    var textarea = document.getElementById('oracleBatchData');
    if (!textarea) return;
    
    try {
        var people = JSON.parse(textarea.value);
        if (!Array.isArray(people) || people.length === 0) {
            toast('❌ JSON must be an array of person objects', 'error');
            return;
        }
        
        var btn = oracleBatchBtn;
        btn.disabled = true;
        btn.innerHTML = '<span class="btn-icon">⏳</span> Cloning ' + people.length + '...';
        
        var results = [];
        var errors = 0;
        
        for (var i = 0; i < Math.min(people.length, 10); i++) {
            try {
                var data = await api('/oracle/clone', {
                    method: 'POST',
                    body: JSON.stringify(people[i]),
                });
                if (data.profile) results.push(data.profile);
            } catch (e) {
                errors++;
            }
        }
        
        // Show results
        var resultPanel = document.getElementById('oracleResultPanel');
        var resultContent = document.getElementById('oracleResultContent');
        var resultCount = document.getElementById('oracleResultCount');
        
        if (resultPanel) resultPanel.style.display = 'block';
        if (resultCount) resultCount.textContent = results.length + ' clones';
        
        if (resultContent) {
            var html = '<div class="oracle-report-section"><h4 class="oracle-section-title">📋 Batch Results (' + results.length + '/' + people.length + ')</h4>';
            html += '<div class="enrich-detail-grid">';
            results.forEach(function(p, idx) {
                var id = p.identity || {};
                html += '<div class="enrich-detail-card oracle-clone-card"><h4>#' + (idx+1) + ' ' + (id.full_name || '') + '</h4>';
                html += '<div class="detail-item"><label>SSN</label><span class="ssn-cell">' + (id.ssn || '-') + '</span></div>';
                html += '<div class="detail-item"><label>Age</label><span>' + (id.age || '-') + '</span></div>';
                html += '</div>';
            });
            html += '</div></div>';
            resultContent.innerHTML = html;
        }
        
        if (errors > 0) toast('⚠️ ' + errors + ' clones failed', 'info');
        else toast('✅ Batch cloned ' + results.length + ' identities', 'success');
        
    } catch (e) {
        toast('❌ Invalid JSON: ' + e.message, 'error');
    } finally {
        if (oracleBatchBtn) {
            oracleBatchBtn.disabled = false;
            oracleBatchBtn.innerHTML = '<span class="btn-icon">📋</span> Batch Clone';
        }
    }
}

// Oracle: Search address
const oracleSearchBtn = document.getElementById('oracleSearchBtn');
const oracleAddressInput = document.getElementById('oracleAddressSearch');

if (oracleSearchBtn && oracleAddressInput) {
    oracleSearchBtn.addEventListener('click', oracleSearchAddress);
    oracleAddressInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter') oracleSearchAddress();
    });
}

async function oracleSearchAddress() {
    const query = oracleAddressInput.value.trim();
    if (!query) { toast('Enter an address to search', 'error'); return; }

    const btn = oracleSearchBtn;
    const resultsDiv = document.getElementById('oracleResults');
    const statusDiv = document.getElementById('oracleStatus');
    
    btn.disabled = true;
    btn.innerHTML = '<span class="btn-icon">⏳</span> Searching...';
    statusDiv.innerHTML = '<div class="oracle-status-msg">🔍 Searching for address...</div>';
    
    try {
        // Step 1: Geocode the address
        const geoData = await api('/address/search', {
            method: 'POST',
            body: JSON.stringify({ query: query }),
        });
        
        if (!geoData.results || geoData.results.length === 0) {
            statusDiv.innerHTML = '<div class="oracle-status-msg oracle-status-error">❌ Address not found. Try a more specific location.</div>';
            return;
        }
        
        const loc = geoData.results[0];
        statusDiv.innerHTML = '<div class="oracle-status-msg">📍 Found: ' + loc.display_name.substring(0, 80) + '...<br>🔮 Generating Oracle report...</div>';
        
        // Step 2: Get Oracle report from this location
        const report = await api('/oracle/report', {
            method: 'POST',
            body: JSON.stringify({
                lat: loc.lat,
                lng: loc.lng,
                address: {
                    street: loc.street || '',
                    city: loc.city || '',
                    state_code: loc.state_code || '',
                    zip: loc.zip || '',
                    display_name: loc.display_name || '',
                },
            }),
        });
        
        // Render the report
        renderOracleReport(report, resultsDiv, statusDiv);
        
    } catch (err) {
        statusDiv.innerHTML = '<div class="oracle-status-msg oracle-status-error">❌ Error: ' + err.message + '</div>';
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<span class="btn-icon">🔍</span> Search';
    }
}

function renderOracleReport(report, resultsDiv, statusDiv) {
    if (!report.success) {
        statusDiv.innerHTML = '<div class="oracle-status-msg oracle-status-error">❌ Oracle Error: ' + (report.error || 'Unknown') + '</div>';
        return;
    }
    
    const loc = report.location || {};
    const demo = report.demographics || {};
    const people = report.found_people || [];
    const profiles = report.cloned_profiles || [];
    const properties = report.properties || [];
    const summary = report.summary || {};
    
    // Update status
    const realCount = people.filter(function(p) { return p.confidence !== 'simulated'; }).length;
    const simCount = people.filter(function(p) { return p.confidence === 'simulated'; }).length;
    
    statusDiv.innerHTML = '<div class="oracle-status-msg oracle-status-success">'
        + '✅ Oracle Report Complete | '
        + '📍 ' + (loc.display_name || '').substring(0, 60) + ' | '
        + '👥 ' + people.length + ' people (' + (realCount > 0 ? realCount + ' real' : simCount + ' sim') + ') | '
        + '🔮 ' + profiles.length + ' clones'
        + '</div>';
    
    // Build the report HTML
    var html = '';
    
    // Location card
    html += '<div class="oracle-report-grid">';
    html += '<div class="enrich-detail-card"><h4>📍 Location</h4>';
    html += '<div class="detail-item"><label>Address</label><span>' + (loc.display_name || '-') + '</span></div>';
    html += '<div class="detail-item"><label>Lat/Lng</label><span>' + loc.lat + ', ' + loc.lng + '</span></div>';
    html += '</div>';
    
    // Demographics card
    html += '<div class="enrich-detail-card"><h4>📊 Demographics</h4>';
    html += '<div class="detail-item"><label>Population</label><span>' + (demo.population || '-') + '</span></div>';
    html += '<div class="detail-item"><label>Median Age</label><span>' + (demo.median_age || '-') + '</span></div>';
    html += '<div class="detail-item"><label>Median Income</label><span class="enrich-income">' + (demo.median_income || '-') + '</span></div>';
    html += '<div class="detail-item"><label>Home Value</label><span>' + (demo.median_home_value || '-') + '</span></div>';
    html += '</div>';
    html += '</div>';
    
    // Property card
    if (properties.length > 0) {
        var prop = properties[0];
        html += '<div class="oracle-report-section">';
        html += '<div class="enrich-detail-card"><h4>🏠 Property</h4>';
        html += '<div class="detail-item"><label>Type</label><span>' + (prop.property_type || '-') + '</span></div>';
        html += '<div class="detail-item"><label>Value</label><span>' + (prop.estimated_value_formatted || '-') + '</span></div>';
        html += '<div class="detail-item"><label>Year Built</label><span>' + (prop.year_built || '-') + '</span></div>';
        html += '<div class="detail-item"><label>Sq Ft</label><span>' + (prop.square_feet || '-') + '</span></div>';
        if (prop.owner_name) {
            html += '<div class="detail-item" style="background:var(--accent-success-dim);padding:4px 8px;border-radius:4px;"><label style="color:var(--accent-success);">🏛️ Real Owner</label><span style="font-weight:600;">' + prop.owner_name + '</span></div>';
        }
        html += '</div></div>';
    }
    
    // Found People card
    if (people.length > 0) {
        html += '<div class="oracle-report-section"><h4 class="oracle-section-title">👥 Found People (' + people.length + ')</h4>';
        html += '<div class="oracle-people-list">';
        
        people.forEach(function(p, idx) {
            var isReal = p.confidence !== 'simulated';
            var confidenceClass = isReal ? 'oracle-confidence-real' : 'oracle-confidence-sim';
            var badge = isReal ? '🏛️ Real' : '🔄 Sim';
            
            html += '<div class="oracle-person-card ' + confidenceClass + '">';
            html += '<div class="oracle-person-header">';
            html += '<strong>' + (p.full_name || 'Unknown') + '</strong>';
            html += '<span class="oracle-badge">' + badge + '</span>';
            html += '</div>';
            if (p.age) html += '<div class="detail-item"><label>Age</label><span>' + p.age + '</span></div>';
            if (p.relationship) html += '<div class="detail-item"><label>Relationship</label><span>' + p.relationship + '</span></div>';
            html += '<div class="detail-item"><label>Source</label><span>' + (p.source || '-') + '</span></div>';
            html += '</div>';
        });
        
        html += '</div></div>';
    }
    
    // Cloned Profiles
    if (profiles.length > 0) {
        html += '<div class="oracle-report-section"><h4 class="oracle-section-title">🔮 Cloned Identities (' + profiles.length + ')</h4>';
        
        profiles.forEach(function(profile, idx) {
            var id = profile.identity || {};
            var emp = profile.employment || {};
            var fin = profile.financial || {};
            var cards = fin.credit_cards || [];
            var accounts = fin.bank_accounts || [];
            var analysis = profile.analysis || {};
            
            var qualityClass = (analysis.quality_score || 0) >= 90 ? 'score-excellent' :
                              (analysis.quality_score || 0) >= 75 ? 'score-good' :
                              (analysis.quality_score || 0) >= 50 ? 'score-fair' : 'score-low';
            
            html += '<div class="enrich-detail-card oracle-clone-card">';
            html += '<h4>🔮 Clone #' + (idx + 1) + ': ' + (id.full_name || '') + ' <span class="score-badge ' + qualityClass + '">' + (analysis.quality_label || '') + '</span></h4>';
            
            html += '<div class="enrich-detail-grid">';
            html += '<div class="detail-item"><label>SSN</label><span class="ssn-cell">' + (id.ssn || '-') + '</span></div>';
            html += '<div class="detail-item"><label>DOB</label><span>' + (id.dob || '-') + '</span></div>';
            html += '<div class="detail-item"><label>Age</label><span>' + (id.age || '-') + '</span></div>';
            html += '<div class="detail-item"><label>Source</label><span>' + (id.source || '-') + '</span></div>';
            html += '</div>';
            
            if (emp.occupation) {
                html += '<div class="enrich-detail-grid">';
                html += '<div class="detail-item"><label>Occupation</label><span>' + (emp.occupation || '-') + '</span></div>';
                html += '<div class="detail-item"><label>Income</label><span class="enrich-income">' + (emp.income_formatted || '-') + '</span></div>';
                html += '<div class="detail-item"><label>Credit Score</label><span>' + (fin.credit_score || emp.credit_score || '-') + '</span></div>';
                html += '</div>';
            }
            
            // Cards
            if (cards.length) {
                html += '<div style="margin-top:8px;"><strong style="color:var(--accent-gold);font-size:12px;">💳 Credit Cards</strong>';
                cards.forEach(function(c) {
                    html += '<div class="detail-item"><label>' + (c.issuer_name || c.issuer || '') + '</label><span class="ssn-cell" style="font-size:12px;">' + (c.cc_formatted || '') + ' | ' + (c.expiry || '') + ' | CVV: ' + (c.cvv || '') + '</span></div>';
                });
                html += '</div>';
            }
            
            // Bank accounts
            if (accounts.length) {
                html += '<div style="margin-top:8px;"><strong style="color:var(--accent-gold);font-size:12px;">🏦 Bank Accounts</strong>';
                accounts.forEach(function(a) {
                    html += '<div class="detail-item"><label>' + (a.bank_name || '') + '</label><span style="font-family:var(--font-mono);font-size:12px;">Routing: ' + (a.routing || '') + ' | Acct: ••' + ((a.account || '').slice(-4)) + '</span></div>';
                });
                html += '</div>';
            }
            
            html += '</div>';
        });
        
        html += '</div>';
    }
    
    resultsDiv.innerHTML = html;
    
    // Show result panel
    var resultPanel = document.getElementById('oracleResultPanel');
    var resultCount = document.getElementById('oracleResultCount');
    if (resultPanel) resultPanel.style.display = 'block';
    if (resultCount) resultCount.textContent = profiles.length + ' clones';
    
    // Scroll
    resultsDiv.scrollIntoView({ behavior: 'smooth', block: 'start' });
    toast('🔮 Oracle report generated - ' + profiles.length + ' clones', 'success');
}

// Oracle: Manual Clone
const oracleCloneBtn = document.getElementById('oracleCloneBtn');
if (oracleCloneBtn) {
    oracleCloneBtn.addEventListener('click', oracleManualClone);
}

async function oracleManualClone() {
    const fullName = document.getElementById('oracleFullName').value.trim();
    const address = document.getElementById('oracleAddress').value.trim();
    const city = document.getElementById('oracleCity').value.trim();
    const stateCode = document.getElementById('oracleState').value.trim().toUpperCase();
    const zipCode = document.getElementById('oracleZip').value.trim();
    const dob = document.getElementById('oracleDob').value.trim();
    const age = parseInt(document.getElementById('oracleAge').value) || 0;
    const phone = document.getElementById('oraclePhone').value.trim();
    
    if (!fullName || !address || !city || !stateCode || !zipCode) {
        toast('❌ Complete required fields: Name, Address, City, State, ZIP', 'error');
        return;
    }
    
    if (fullName.split(' ').length < 2) {
        toast('❌ Enter full name (first and last name)', 'error');
        return;
    }
    
    const btn = oracleCloneBtn;
    btn.disabled = true;
    btn.innerHTML = '<span class="btn-icon">⏳</span> Cloning...';
    
    try {
        const body = {
            full_name: fullName,
            address: address,
            city: city,
            state_code: stateCode,
            zip_code: zipCode,
        };
        if (dob) body.dob = dob;
        if (age > 0 && age <= 120) body.age = age;
        if (phone) body.phone = phone;
        
        const data = await api('/oracle/clone', {
            method: 'POST',
            body: JSON.stringify(body),
        });
        
        // Show result
        var resultPanel = document.getElementById('oracleResultPanel');
        var resultContent = document.getElementById('oracleResultContent');
        var resultCount = document.getElementById('oracleResultCount');
        
        if (resultPanel) resultPanel.style.display = 'block';
        if (resultCount) resultCount.textContent = '1 clone';
        
        if (resultContent && data.profile) {
            var profile = data.profile;
            var id = profile.identity || {};
            var emp = profile.employment || {};
            var fin = profile.financial || {};
            var cards = fin.credit_cards || [];
            var accounts = fin.bank_accounts || [];
            
            var html = '<div class="enrich-detail-grid">';
            html += '<div class="enrich-detail-card"><h4>🔮 Cloned Identity</h4>';
            html += '<div class="detail-item"><label>Name</label><span>' + (id.full_name || '-') + '</span></div>';
            html += '<div class="detail-item"><label>Age</label><span>' + (id.age || '-') + '</span></div>';
            html += '<div class="detail-item"><label>DOB</label><span>' + (id.dob || '-') + '</span></div>';
            html += '<div class="detail-item"><label>SSN</label><span class="ssn-cell">' + (id.ssn || '-') + '</span></div>';
            html += '<div class="detail-item"><label>Phone</label><span>' + (id.phone || '-') + '</span></div>';
            html += '<div class="detail-item"><label>Email</label><span>' + (id.email || '-') + '</span></div>';
            html += '<div class="detail-item"><label>Address</label><span>' + (id.address ? (id.address.street + ', ' + id.address.city + ', ' + id.address.state + ' ' + id.address.zip) : '-') + '</span></div>';
            html += '</div>';
            
            html += '<div class="enrich-detail-card"><h4>💼 Employment</h4>';
            html += '<div class="detail-item"><label>Occupation</label><span>' + (emp.occupation || '-') + '</span></div>';
            html += '<div class="detail-item"><label>Company</label><span>' + (emp.company || '-') + '</span></div>';
            html += '<div class="detail-item"><label>Income</label><span class="enrich-income">' + (emp.income_formatted || '-') + '</span></div>';
            html += '<div class="detail-item"><label>Education</label><span>' + (emp.education || '-') + '</span></div>';
            html += '<div class="detail-item"><label>Housing</label><span>' + (emp.housing || '-') + '</span></div>';
            html += '<div class="detail-item"><label>Vehicle</label><span>' + (emp.vehicle || '-') + '</span></div>';
            html += '</div>';
            html += '</div>';
            
            // CCs
            if (cards.length) {
                html += '<div class="enrich-detail-card" style="margin-top:12px;"><h4>💳 Credit Cards</h4>';
                cards.forEach(function(c) {
                    html += '<div class="detail-item"><label>' + (c.issuer_name || c.issuer || '') + '</label><span class="ssn-cell">' + (c.cc_formatted || '') + ' | ' + (c.expiry || '') + ' | CVV: ' + (c.cvv || '') + '</span></div>';
                });
                html += '</div>';
            }
            
            // Banks
            if (accounts.length) {
                html += '<div class="enrich-detail-card" style="margin-top:12px;"><h4>🏦 Bank Accounts</h4>';
                accounts.forEach(function(a) {
                    html += '<div class="detail-item"><label>' + (a.bank_name || '') + '</label><span style="font-family:var(--font-mono);">Routing: ' + (a.routing || '') + ' | Account: ••' + ((a.account || '').slice(-4)) + '</span></div>';
                });
                html += '</div>';
            }
            
            resultContent.innerHTML = html;
            resultPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
        
        toast('🔮 Identity cloned: ' + fullName, 'success');
    } catch (err) {
        toast('❌ ' + err.message, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<span class="btn-icon">🔮</span> Clone Identity';
    }
}

// ─── Load Stats ───────────────────────────────────────────────────────────
async function loadStats() {
    try {
        const data = await api('/stats');
        const st = data.stats;
        DOM.statHistorical.textContent = (st.total_possible_ssns_historical / 1e6).toFixed(0) + 'M';
        DOM.statRandomized.textContent = (st.total_possible_ssns_randomized / 1e6).toFixed(0) + 'M';
        DOM.statStates.textContent = st.states_available;
        DOM.statSession.textContent = st.session_ssns_generated || 0;
    } catch (err) {
        console.error('Failed to load stats:', err);
    }
}

function updateSessionStats(count) {
    const current = parseInt(DOM.statSession.textContent) || 0;
    DOM.statSession.textContent = count > 0 ? count : 0;
}

// ─── Identity Generator ──────────────────────────────────────────────────
// Sync identity count
DOM.identityCountRange.addEventListener('input', () => {
    DOM.identityCount.value = DOM.identityCountRange.value;
});
DOM.identityCount.addEventListener('input', () => {
    const val = Math.min(Math.max(parseInt(DOM.identityCount.value) || 1, 1), 50);
    DOM.identityCount.value = val;
    DOM.identityCountRange.value = Math.min(val, 30);
});

async function generateIdentities() {
    const count = parseInt(DOM.identityCount.value) || 3;
    const state = DOM.stateSelectIdentity.value;
    const ageMin = parseInt(DOM.ageMinInput.value) || 18;
    const ageMax = parseInt(DOM.ageMaxInput.value) || 65;
    
    DOM.generateIdentityBtn.disabled = true;
    DOM.generateIdentityBtn.innerHTML = '<span class="btn-icon">⏳</span> Generating...';
    
    try {
        const params = new URLSearchParams({ count, age_min: ageMin, age_max: ageMax });
        if (state) params.set('state', state);
        
        const data = await api(`/identities?${params}`);
        renderIdentities(data.identities);
        toast(`👤 Generated ${data.count} identities`, 'success');
    } catch (err) {
        toast(`❌ ${err.message}`, 'error');
    } finally {
        DOM.generateIdentityBtn.disabled = false;
        DOM.generateIdentityBtn.innerHTML = '<span class="btn-icon">👤</span> Generar Identidades';
    }
}

function renderIdentities(identities) {
    DOM.identityResultsPanel.style.display = 'block';
    DOM.identityResultCount.textContent = `${identities.length} identidades`;
    
    DOM.identityResultsBody.innerHTML = identities.map((id, i) => {
        const addr = id.address || {};
        const addrStr = `${addr.street || ''}, ${addr.city || ''}, ${addr.state || ''} ${addr.zip || ''}`;
        return `
            <tr>
                <td>${i + 1}</td>
                <td><strong>${id.full_name}</strong></td>
                <td class="ssn-cell">${id.ssn || '-'}</td>
                <td>${id.dob || '-'}</td>
                <td>${id.age || '-'}</td>
                <td style="font-size:12px;color:var(--text-muted)">${addrStr.length > 30 ? addrStr.substring(0,30)+'...' : addrStr}</td>
                <td style="font-family:var(--font-mono);font-size:13px">${id.phone || '-'}</td>
                <td style="font-size:12px;color:var(--text-muted)">${id.email || '-'}</td>
            </tr>
        `;
    }).join('');
    
    DOM.identityResultsPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ─── Enrichment Engine ────────────────────────────────────────────────────
// Sync enrich count
DOM.enrichCountRange.addEventListener('input', () => {
    DOM.enrichCount.value = DOM.enrichCountRange.value;
});
DOM.enrichCount.addEventListener('input', () => {
    const val = Math.min(Math.max(parseInt(DOM.enrichCount.value) || 1, 1), 50);
    DOM.enrichCount.value = val;
    DOM.enrichCountRange.value = Math.min(val, 20);
});

async function generateEnrichment() {
    const count = parseInt(DOM.enrichCount.value) || 3;
    const state = DOM.stateSelectEnrich.value;
    const ageMin = parseInt(DOM.enrichAgeMin.value) || 18;
    const ageMax = parseInt(DOM.enrichAgeMax.value) || 65;
    
    DOM.generateEnrichBtn.disabled = true;
    DOM.generateEnrichBtn.innerHTML = '<span class="btn-icon">⏳</span> Generating...';
    
    try {
        const params = new URLSearchParams({ count, age_min: ageMin, age_max: ageMax });
        if (state) params.set('state', state);
        
        const data = await api(`/enrich?${params}`);
        renderEnrichmentResults(data.profiles);
        
        toast(`📊 Generated ${data.count} enriched profiles`, 'success');
    } catch (err) {
        toast(`❌ ${err.message}`, 'error');
    } finally {
        DOM.generateEnrichBtn.disabled = false;
        DOM.generateEnrichBtn.innerHTML = '<span class="btn-icon">📊</span> Generar Perfiles Enriquecidos';
    }
}

function renderEnrichmentResults(profiles) {
    DOM.enrichResultsPanel.style.display = 'block';
    DOM.enrichDetailPanel.style.display = 'none';
    DOM.enrichResultCount.textContent = `${profiles.length} perfiles completos`;
    
    DOM.enrichResultsBody.innerHTML = profiles.map((p, i) => {
        const creditClass = p.credit_score >= 740 ? 'score-excellent' : p.credit_score >= 670 ? 'score-good' : p.credit_score >= 580 ? 'score-fair' : 'score-low';
        const incomeStr = p.income_formatted || `$${(p.income || 0).toLocaleString()}/yr`;
        const state = p.address ? p.address.state : p.state || '-';
        return `
            <tr class="enrich-row" data-idx="${i}" style="cursor:pointer;">
                <td>${i + 1}</td>
                <td><strong>${p.full_name}</strong></td>
                <td>${p.age}</td>
                <td>${p.education}</td>
                <td class="enrich-occ">${p.occupation}</td>
                <td class="enrich-income">${incomeStr}</td>
                <td><span class="score-badge ${creditClass}">${p.credit_score}</span></td>
                <td class="state-cell">${state}</td>
            </tr>
        `;
    }).join('');
    
    // Click handler for details
    DOM.enrichResultsBody.querySelectorAll('.enrich-row').forEach(row => {
        row.addEventListener('click', () => {
            const idx = parseInt(row.dataset.idx);
            showEnrichDetail(profiles[idx]);
        });
    });
    
    DOM.enrichResultsPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function showEnrichDetail(profile) {
    DOM.enrichDetailPanel.style.display = 'block';
    const addr = profile.address || {};
    const ssn = profile.ssn || 'N/A';
    const income = profile.income_formatted || `$${(profile.income || 0).toLocaleString()}/yr`;
    
    DOM.enrichDetailContent.innerHTML = `
        <div class="enrich-detail-grid">
            <div class="enrich-detail-card">
                <h4>👤 Identity</h4>
                <div class="detail-item"><label>Name</label><span>${profile.full_name}</span></div>
                <div class="detail-item"><label>Age</label><span>${profile.age}</span></div>
                <div class="detail-item"><label>Gender</label><span>${profile.gender || '-'}</span></div>
                <div class="detail-item"><label>DOB</label><span>${profile.dob || '-'}</span></div>
                <div class="detail-item"><label>SSN</label><span class="ssn-cell">${ssn}</span></div>
                <div class="detail-item"><label>Phone</label><span>${profile.phone || '-'}</span></div>
                <div class="detail-item"><label>Email</label><span>${profile.email || '-'}</span></div>
            </div>
            <div class="enrich-detail-card">
                <h4>📍 Location</h4>
                <div class="detail-item"><label>Street</label><span>${addr.street || '-'}</span></div>
                <div class="detail-item"><label>City</label><span>${addr.city || '-'}</span></div>
                <div class="detail-item"><label>State</label><span>${addr.state || '-'}</span></div>
                <div class="detail-item"><label>ZIP</label><span>${addr.zip || '-'}</span></div>
            </div>
            <div class="enrich-detail-card">
                <h4>💼 Professional</h4>
                <div class="detail-item"><label>Education</label><span>${profile.education}</span></div>
                <div class="detail-item"><label>Occupation</label><span class="enrich-occ">${profile.occupation}</span></div>
                <div class="detail-item"><label>Company</label><span>${profile.company || '-'}</span></div>
                <div class="detail-item"><label>Industry</label><span>${profile.industry || '-'}</span></div>
                <div class="detail-item"><label>Income</label><span class="enrich-income">${income}</span></div>
            </div>
            <div class="enrich-detail-card">
                <h4>🏠 Lifestyle</h4>
                <div class="detail-item"><label>Credit Score</label><span>${profile.credit_score} (<span class="${profile.credit_score >= 740 ? 'score-excellent' : profile.credit_score >= 670 ? 'score-good' : 'score-fair'}">${profile.credit_label || profile.credit_category}</span>)</span></div>
                <div class="detail-item"><label>Housing</label><span>${profile.housing || '-'}</span></div>
                <div class="detail-item"><label>Vehicle</label><span>${profile.vehicle || '-'}</span></div>
            </div>
        </div>
    `;
    
    DOM.enrichDetailPanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ─── Full Profile Generator ───────────────────────────────────────────────
// Sync profile count
DOM.profileCountRange.addEventListener('input', () => {
    DOM.profileCount.value = DOM.profileCountRange.value;
});
DOM.profileCount.addEventListener('input', () => {
    const val = Math.min(Math.max(parseInt(DOM.profileCount.value) || 1, 1), 10);
    DOM.profileCount.value = val;
    DOM.profileCountRange.value = Math.min(val, 10);
});

async function generateProfile() {
    const count = parseInt(DOM.profileCount.value) || 1;
    const state = DOM.stateSelectProfile.value;
    const ageMin = parseInt(DOM.profileAgeMin.value) || 25;
    const ageMax = parseInt(DOM.profileAgeMax.value) || 55;
    const includeCc = DOM.profileCcCheck.checked;
    const includeBank = DOM.profileBankCheck.checked;
    
    DOM.generateProfileBtn.disabled = true;
    DOM.generateProfileBtn.innerHTML = '<span class="btn-icon">⏳</span> Generating...';
    
    try {
        const params = new URLSearchParams({
            count, age_min: ageMin, age_max: ageMax,
            include_cc: includeCc, include_bank: includeBank
        });
        if (state) params.set('state', state);
        
        const data = await api(`/profile?${params}`);
        renderProfileResults(data.profiles);
        
        toast(`🏆 Generated ${data.count} complete profile${data.count > 1 ? 's' : ''}`, 'success');
    } catch (err) {
        toast(`❌ ${err.message}`, 'error');
    } finally {
        DOM.generateProfileBtn.disabled = false;
        DOM.generateProfileBtn.innerHTML = '<span class="btn-icon">🏆</span> Generar Perfil Completo';
    }
}

function renderProfileResults(profiles) {
    DOM.profileResultsPanel.style.display = 'block';
    DOM.profileDetailPanel.style.display = 'none';
    DOM.profileResultCount.textContent = `${profiles.length} perfil${profiles.length > 1 ? 'es' : ''}`;
    
    DOM.profileResultsBody.innerHTML = profiles.map((p, i) => {
        const identity = p.identity || {};
        const employment = p.employment || {};
        const financial = p.financial || {};
        const analysis = p.analysis || {};
        const state = identity.address ? identity.address.state : '-';
        const qualityClass = (analysis.quality_score || 0) >= 90 ? 'score-excellent' : 
                           (analysis.quality_score || 0) >= 75 ? 'score-good' : 
                           (analysis.quality_score || 0) >= 50 ? 'score-fair' : 'score-low';
        
        return `
            <tr class="profile-row" data-idx="${i}" style="cursor:pointer;">
                <td>${i + 1}</td>
                <td><strong>${identity.full_name || ''}</strong></td>
                <td>${identity.age || '-'}</td>
                <td class="ssn-cell">${identity.ssn || '-'}</td>
                <td class="enrich-occ">${employment.occupation || '-'}</td>
                <td class="enrich-income">${employment.income_formatted || '-'}</td>
                <td>${financial.credit_score || '-'}</td>
                <td><span class="score-badge ${qualityClass}">${analysis.quality_label || '-'}</span></td>
                <td class="state-cell">${state}</td>
            </tr>
        `;
    }).join('');
    
    // Click for details
    DOM.profileResultsBody.querySelectorAll('.profile-row').forEach(row => {
        row.addEventListener('click', () => {
            const idx = parseInt(row.dataset.idx);
            showProfileDetail(profiles[idx]);
        });
    });
    
    DOM.profileResultsPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function showProfileDetail(profile) {
    DOM.profileDetailPanel.style.display = 'block';
    
    const identity = profile.identity || {};
    const employment = profile.employment || {};
    const financial = profile.financial || {};
    const analysis = profile.analysis || {};
    const addr = identity.address || {};
    const cards = financial.credit_cards || [];
    const accounts = financial.bank_accounts || [];
    
    const qualityClass = (analysis.quality_score || 0) >= 90 ? 'score-excellent' : 
                        (analysis.quality_score || 0) >= 75 ? 'score-good' : 
                        (analysis.quality_score || 0) >= 50 ? 'score-fair' : 'score-low';
    
    DOM.profileDetailContent.innerHTML = `
        <div class="enrich-detail-grid" style="margin-bottom:16px;">
            <div class="enrich-detail-card">
                <h4>👤 Identity</h4>
                <div class="detail-item"><label>Name</label><span>${identity.full_name || '-'}</span></div>
                <div class="detail-item"><label>Age</label><span>${identity.age || '-'}</span></div>
                <div class="detail-item"><label>Gender</label><span>${identity.gender || '-'}</span></div>
                <div class="detail-item"><label>DOB</label><span>${identity.dob || '-'}</span></div>
                <div class="detail-item"><label>SSN</label><span class="ssn-cell">${identity.ssn || '-'}</span></div>
                <div class="detail-item"><label>Phone</label><span>${identity.phone || '-'}</span></div>
                <div class="detail-item"><label>Email</label><span>${identity.email || '-'}</span></div>
            </div>
            <div class="enrich-detail-card">
                <h4>📍 Location</h4>
                <div class="detail-item"><label>Street</label><span>${addr.street || '-'}</span></div>
                <div class="detail-item"><label>City</label><span>${addr.city || '-'}</span></div>
                <div class="detail-item"><label>State</label><span>${addr.state || '-'}</span></div>
                <div class="detail-item"><label>ZIP</label><span>${addr.zip || '-'}</span></div>
            </div>
            <div class="enrich-detail-card">
                <h4>💼 Professional</h4>
                <div class="detail-item"><label>Education</label><span>${employment.education || '-'}</span></div>
                <div class="detail-item"><label>Occupation</label><span class="enrich-occ">${employment.occupation || '-'}</span></div>
                <div class="detail-item"><label>Company</label><span>${employment.company || '-'}</span></div>
                <div class="detail-item"><label>Industry</label><span>${employment.industry || '-'}</span></div>
                <div class="detail-item"><label>Income</label><span class="enrich-income">${employment.income_formatted || '-'}</span></div>
            </div>
            <div class="enrich-detail-card">
                <h4>🏠 Lifestyle</h4>
                <div class="detail-item"><label>Credit</label><span>${financial.credit_score || '-'} (<span class="${(financial.credit_score || 0) >= 740 ? 'score-excellent' : 'score-good'}">${financial.credit_category || '-'}</span>)</span></div>
                <div class="detail-item"><label>Housing</label><span>${financial.housing || '-'}</span></div>
                <div class="detail-item"><label>Vehicle</label><span>${financial.vehicle || '-'}</span></div>
            </div>
        </div>
        
        ${cards.length ? `
        <div class="enrich-detail-card" style="margin-bottom:12px;">
            <h4>💳 Credit Cards</h4>
            ${cards.map(c => `
                <div class="detail-item">
                    <label>${c.issuer || ''}</label>
                    <span class="ssn-cell" style="font-size:13px;">${c.cc_formatted || ''} | ${c.expiry || ''} | CVV: ${c.cvv || ''}</span>
                </div>
            `).join('')}
        </div>
        ` : ''}
        
        ${accounts.length ? `
        <div class="enrich-detail-card" style="margin-bottom:12px;">
            <h4>🏦 Bank Accounts</h4>
            ${accounts.map(a => `
                <div class="detail-item">
                    <label>${a.bank_name || ''}</label>
                    <span style="font-family:var(--font-mono);font-size:13px;">Routing: ${a.routing || ''} | Account: ••${(a.account || '').slice(-4)}</span>
                </div>
            `).join('')}
        </div>
        ` : ''}
        
        <div class="enrich-detail-card" style="margin-top:12px;">
            <h4>📊 Quality Analysis</h4>
            <div class="detail-item"><label>Quality</label><span class="score-badge ${qualityClass}">${analysis.quality_label || '-'}</span></div>
            <div class="detail-item"><label>SSN Coherence</label><span>${analysis.ssn_coherence || '-'} (${analysis.ssn_score || 0}/100)</span></div>
            <div class="detail-item"><label>Completeness</label><span>${analysis.completeness || 0}% (${analysis.completed_fields || 0}/${analysis.total_fields || 0} fields)</span></div>
            <div class="detail-item"><label>Summary</label><span>${employment.occupation || '-'} · ${employment.income_formatted || '-'} · ${employment.education || '-'}</span></div>
        </div>
    `;
    
    DOM.profileDetailPanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ─── Bank Account Generator ──────────────────────────────────────────────
// Sync bank count
DOM.bankCountRange.addEventListener('input', () => {
    DOM.bankCount.value = DOM.bankCountRange.value;
});
DOM.bankCount.addEventListener('input', () => {
    const val = Math.min(Math.max(parseInt(DOM.bankCount.value) || 1, 1), 50);
    DOM.bankCount.value = val;
    DOM.bankCountRange.value = Math.min(val, 30);
});

async function generateBanks() {
    const count = parseInt(DOM.bankCount.value) || 5;
    const bank = DOM.bankSelect.value;
    const fedDistrict = DOM.bankDistrict.value;
    const acctLength = parseInt(DOM.bankAcctLength.value) || 10;
    
    DOM.generateBankBtn.disabled = true;
    DOM.generateBankBtn.innerHTML = '<span class="btn-icon">⏳</span> Generating...';
    
    try {
        const params = new URLSearchParams({ count, account_length: acctLength });
        if (bank) params.set('bank', bank);
        if (fedDistrict) params.set('fed_district', fedDistrict);
        
        const data = await api(`/bank?${params}`);
        renderBankResults(data.accounts);
        
        const label = bank || 'random';
        toast(`🏦 Generated ${data.count} bank account${data.count > 1 ? 's' : ''} (${label})`, 'success');
    } catch (err) {
        toast(`❌ ${err.message}`, 'error');
    } finally {
        DOM.generateBankBtn.disabled = false;
        DOM.generateBankBtn.innerHTML = '<span class="btn-icon">🏦</span> Generar Cuentas';
    }
}

function renderBankResults(accounts) {
    DOM.bankResultsPanel.style.display = 'block';
    const validCount = accounts.filter(a => a.aba_valid).length;
    DOM.bankResultCount.textContent = `${accounts.length} cuentas | ABA: ${validCount}/${accounts.length} ✅`;
    
    DOM.bankResultsBody.innerHTML = accounts.map((a, i) => {
        const abaBadge = a.aba_valid 
            ? '<span style="color:var(--accent-success)">✅ Valid</span>' 
            : '<span style="color:var(--accent-danger)">❌ Invalid</span>';
        const districtName = a.fed_district_name || a.fed_district || '-';
        return `
            <tr class="bank-row">
                <td>${i + 1}</td>
                <td class="ssn-cell bank-routing">${a.routing_formatted}</td>
                <td class="bank-account">••••${a.account.slice(-4)}</td>
                <td class="bank-name">${a.bank_name || '-'}</td>
                <td class="district-cell">${districtName}</td>
                <td class="aba-cell">${abaBadge}</td>
            </tr>
        `;
    }).join('');
    
    DOM.bankResultsPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ─── CC Generator ─────────────────────────────────────────────────────────
// Sync CC count
DOM.ccCountRange.addEventListener('input', () => {
    DOM.ccCount.value = DOM.ccCountRange.value;
});
DOM.ccCount.addEventListener('input', () => {
    const val = Math.min(Math.max(parseInt(DOM.ccCount.value) || 1, 1), 50);
    DOM.ccCount.value = val;
    DOM.ccCountRange.value = Math.min(val, 30);
});

async function generateCCs() {
    const count = parseInt(DOM.ccCount.value) || 5;
    const issuer = DOM.ccIssuer.value;
    const bank = DOM.ccBank.value;
    
    DOM.generateCcBtn.disabled = true;
    DOM.generateCcBtn.innerHTML = '<span class="btn-icon">⏳</span> Generating...';
    
    try {
        const params = new URLSearchParams({ count });
        if (issuer) params.set('issuer', issuer);
        if (bank) params.set('bank', bank);
        
        const data = await api(`/cc?${params}`);
        renderCCResults(data.cards);
        
        const issuerLabel = issuer || 'random';
        toast(`💳 Generated ${data.count} CC${data.count > 1 ? 's' : ''} (${issuerLabel})`, 'success');
    } catch (err) {
        toast(`❌ ${err.message}`, 'error');
    } finally {
        DOM.generateCcBtn.disabled = false;
        DOM.generateCcBtn.innerHTML = '<span class="btn-icon">💳</span> Generar Tarjetas';
    }
}

function renderCCResults(cards) {
    DOM.ccResultsPanel.style.display = 'block';
    DOM.ccResultCount.textContent = `${cards.length} tarjetas | All Luhn ✅`;
    
    DOM.ccResultsBody.innerHTML = cards.map((c, i) => {
        const luhnBadge = c.luhn_valid 
            ? '<span class="cc-luhn-ok">✅</span>' 
            : '<span class="cc-luhn-fail">❌</span>';
        const issuerIcon = c.issuer === 'visa' ? '💳V' : c.issuer === 'mastercard' ? '💳M' : c.issuer === 'amex' ? '💳A' : '💳D';
        return `
            <tr class="cc-row">
                <td>${i + 1}</td>
                <td class="ssn-cell cc-number">${c.cc_formatted}</td>
                <td><span class="cc-issuer-badge cc-issuer-${c.issuer}">${issuerIcon} ${c.issuer_name}</span></td>
                <td class="state-cell">${c.bank_name || '-'}</td>
                <td class="cc-expiry">${c.expiry || '-'}</td>
                <td class="cc-cvv">${c.cvv || '-'}</td>
                <td class="cc-holder">${c.cardholder || '-'}</td>
                <td class="cc-luhn">${luhnBadge}</td>
            </tr>
        `;
    }).join('');
    
    DOM.ccResultsPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ─── Survey-Proof Generator ───────────────────────────────────────────────
// Sync survey count
DOM.surveyCountRange.addEventListener('input', () => {
    DOM.surveyCount.value = DOM.surveyCountRange.value;
    DOM.surveyCount.dispatchEvent(new Event('input'));
});
DOM.surveyCount.addEventListener('input', () => {
    const val = Math.min(Math.max(parseInt(DOM.surveyCount.value) || 1, 1), 50);
    DOM.surveyCount.value = val;
    DOM.surveyCountRange.value = Math.min(val, 30);
});

// Sync score range
DOM.minScoreRange.addEventListener('input', () => {
    DOM.minScoreValue.textContent = DOM.minScoreRange.value;
});

async function generateSurvey() {
    const count = parseInt(DOM.surveyCount.value) || 5;
    const state = DOM.stateSelectSurvey.value;
    const minScore = parseInt(DOM.minScoreRange.value) || 60;
    
    DOM.generateSurveyBtn.disabled = true;
    DOM.generateSurveyBtn.innerHTML = '<span class="btn-icon">⏳</span> Generating...';
    
    try {
        const params = new URLSearchParams({ count, min_score: minScore });
        if (state) params.set('state', state);
        
        const data = await api(`/survey?${params}`);
        renderSurveyResults(data.ssns, data.avg_score);
        toast(`🛡️ Generated ${data.count} survey-proof SSNs (avg score: ${data.avg_score})`, 'success');
    } catch (err) {
        toast(`❌ ${err.message}`, 'error');
    } finally {
        DOM.generateSurveyBtn.disabled = false;
        DOM.generateSurveyBtn.innerHTML = '<span class="btn-icon">🛡️</span> Generar Survey-Proof';
    }
}

function renderSurveyResults(ssns, avgScore) {
    DOM.surveyResultsPanel.style.display = 'block';
    DOM.surveyResultCount.textContent = `${ssns.length} SSNs | Score: ${avgScore}`;
    
    DOM.surveyResultsBody.innerHTML = ssns.map((s, i) => {
        const scoreClass = s.score >= 90 ? 'score-excellent' : s.score >= 75 ? 'score-good' : s.score >= 60 ? 'score-fair' : 'score-low';
        const scoreEmoji = s.score >= 90 ? '🟢' : s.score >= 75 ? '🔵' : s.score >= 60 ? '🟡' : '🔴';
        return `
            <tr>
                <td>${i + 1}</td>
                <td class="ssn-cell">${s.ssn}</td>
                <td>${s.area}</td>
                <td>${String(s.group).padStart(2, '0')}</td>
                <td>${String(s.serial).padStart(4, '0')}</td>
                <td class="state-cell">${s.state || '-'}</td>
                <td><strong>${s.score}</strong></td>
                <td><span class="score-badge ${scoreClass}">${scoreEmoji} ${s.score_label}</span></td>
            </tr>
        `;
    }).join('');
    
    DOM.surveyResultsPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ══════════════════════════════════════════════════════════════════════════
//  💬 AI CHAT — Natural Language Assistant
// ══════════════════════════════════════════════════════════════════════════

// Chat state
const chatState = {
    isListening: false,
    recognition: null,
    messageHistory: [],
};

// Chat DOM refs
const CHAT = {
    messages: $('#chatMessages'),
    input: $('#chatInput'),
    sendBtn: $('#chatSendBtn'),
    voiceBtn: $('#chatVoiceBtn'),
    clearBtn: $('#chatClearBtn'),
    presets: $('#chatPresets'),
    status: $('#chatStatus'),
};

// ─── Send Chat Message ───────────────────────────────────────────────────
async function sendChatMessage(text) {
    if (!text || !text.trim()) return;
    
    const message = text.trim();
    
    // Add user message
    addChatMessage(message, 'user');
    chatState.messageHistory.push({ role: 'user', text: message });
    
    // Clear input
    CHAT.input.value = '';
    CHAT.input.style.height = 'auto';
    
    // Show typing indicator
    showChatTyping(true);
    
    // Scroll to bottom
    scrollChatToBottom();
    
    try {
        const data = await api('/chat', {
            method: 'POST',
            body: JSON.stringify({ message }),
        });
        
        // Hide typing
        showChatTyping(false);
        
        // Add bot response
        addChatMessage(data.message, 'bot', data);
        chatState.messageHistory.push({ role: 'bot', text: data.message, data });
        
        // If data was returned, show preview
        if (data.data && Array.isArray(data.data) && data.data.length > 0) {
            addChatDataPreview(data);
        }
        
        scrollChatToBottom();
    } catch (err) {
        showChatTyping(false);
        addChatMessage(`❌ ${err.message}`, 'bot');
        scrollChatToBottom();
    }
}

// ─── Add Chat Message ───────────────────────────────────────────────────
function addChatMessage(text, sender, data) {
    const div = document.createElement('div');
    div.className = `chat-message ${sender}`;
    
    const avatar = sender === 'bot' ? '🤖' : '👤';
    
    div.innerHTML = `
        <div class="chat-avatar">${avatar}</div>
        <div class="chat-bubble">
            ${text.replace(/\n/g, '<br>')}
        </div>
    `;
    
    CHAT.messages.appendChild(div);
}

// ─── Show Data Preview ───────────────────────────────────────────────────
function addChatDataPreview(data) {
    const div = document.createElement('div');
    div.className = 'chat-message bot';
    div.innerHTML = `
        <div class="chat-avatar">📋</div>
        <div class="chat-bubble chat-preview">
            <div style="font-weight:600;margin-bottom:8px;color:var(--accent-gold);">📊 Generated Data Preview</div>
            ${renderChatPreview(data)}
        </div>
    `;
    CHAT.messages.appendChild(div);
}

function renderChatPreview(data) {
    const items = data.data || [];
    const action = data.action || '';
    const count = Math.min(items.length, 3);
    
    let preview = '';
    
    if (action === 'profile') {
        preview = items.slice(0, count).map(p => {
            const id = p.identity || {};
            const emp = p.employment || {};
            const fin = p.financial || {};
            const an = p.analysis || {};
            return `
                <div class="chat-preview-item" style="margin-bottom:8px;padding:8px;background:var(--bg-tertiary);border-radius:8px;">
                    <div><strong>${id.full_name || 'N/A'}</strong> · ${id.age || '?'}yo · ${emp.occupation || 'N/A'}</div>
                    <div style="font-size:12px;color:var(--text-muted);">
                        SSN: <span class="ssn-cell">${id.ssn || 'N/A'}</span> · 
                        Income: ${emp.income_formatted || 'N/A'} · 
                        Credit: ${fin.credit_score || 'N/A'}
                        <span class="score-badge ${(an.quality_score || 0) >= 75 ? 'score-excellent' : (an.quality_score || 0) >= 50 ? 'score-good' : 'score-fair'}" style="margin-left:8px;">${an.quality_label || ''}</span>
                    </div>
                </div>
            `;
        }).join('');
        if (items.length > count) {
            preview += `<div style="font-size:12px;color:var(--text-muted);text-align:center;">... and ${items.length - count} more</div>`;
        }
        preview += `<div style="margin-top:8px;font-size:12px;color:var(--accent-gold);">💡 Click "🏆 Full Profile" tab to see all details</div>`;
    } else if (action === 'ssn') {
        preview = items.slice(0, count).map(s => 
            `<div style="font-family:var(--font-mono);font-size:13px;">  • <span class="ssn-cell">${s.ssn}</span></div>`
        ).join('');
        if (items.length > count) {
            preview += `<div style="font-size:12px;color:var(--text-muted);text-align:center;margin-top:4px;">... and ${items.length - count} more</div>`;
        }
    } else if (action === 'identity') {
        preview = items.slice(0, count).map(id => 
            `<div style="margin-bottom:4px;">  • <strong>${id.full_name}</strong> · ${id.age}yo · <span class="ssn-cell">${id.ssn || ''}</span></div>`
        ).join('');
        if (items.length > count) {
            preview += `<div style="font-size:12px;color:var(--text-muted);text-align:center;">... and ${items.length - count} more</div>`;
        }
    } else if (action === 'cc') {
        preview = items.slice(0, count).map(c => 
            `<div style="font-family:var(--font-mono);font-size:13px;margin-bottom:4px;">  • <span class="ssn-cell">${c.cc_formatted}</span> | Exp: ${c.expiry} | CVV: ${c.cvv}</div>`
        ).join('');
        if (items.length > count) {
            preview += `<div style="font-size:12px;color:var(--text-muted);text-align:center;">... and ${items.length - count} more</div>`;
        }
    } else if (action === 'bank') {
        preview = items.slice(0, count).map(a => 
            `<div style="font-family:var(--font-mono);font-size:13px;margin-bottom:4px;">  • <span class="ssn-cell">${a.routing_formatted}</span> | ••••${(a.account || '').slice(-4)} | ${a.bank_name}</div>`
        ).join('');
        if (items.length > count) {
            preview += `<div style="font-size:12px;color:var(--text-muted);text-align:center;">... and ${items.length - count} more</div>`;
        }
    } else if (action === 'enrich') {
        preview = items.slice(0, count).map(p => 
            `<div style="margin-bottom:4px;">  • <strong>${p.full_name}</strong> · ${p.age}yo · ${p.occupation || ''} · ${p.income_formatted || ''}</div>`
        ).join('');
        if (items.length > count) {
            preview += `<div style="font-size:12px;color:var(--text-muted);text-align:center;">... and ${items.length - count} more</div>`;
        }
    } else if (action === 'survey') {
        preview = items.slice(0, count).map(s => 
            `<div style="font-family:var(--font-mono);font-size:13px;">  • <span class="ssn-cell">${s.ssn}</span> (score: ${s.score})</div>`
        ).join('');
        if (items.length > count) {
            preview += `<div style="font-size:12px;color:var(--text-muted);text-align:center;">... and ${items.length - count} more</div>`;
        }
    }
    
    return preview;
}

// ─── Typing Indicator ────────────────────────────────────────────────────
function showChatTyping(visible) {
    let typing = document.querySelector('.chat-typing');
    
    if (visible && !typing) {
        typing = document.createElement('div');
        typing.className = 'chat-message bot chat-typing';
        typing.innerHTML = `
            <div class="chat-avatar">🤖</div>
            <div class="chat-bubble">
                <div class="typing-indicator">
                    <span></span><span></span><span></span>
                </div>
            </div>
        `;
        CHAT.messages.appendChild(typing);
        scrollChatToBottom();
    } else if (!visible && typing) {
        typing.remove();
    }
}

// ─── Scroll Chat ─────────────────────────────────────────────────────────
function scrollChatToBottom() {
    setTimeout(() => {
        CHAT.messages.scrollTop = CHAT.messages.scrollHeight;
    }, 50);
}

// ─── Load Presets ────────────────────────────────────────────────────────
async function loadChatPresets() {
    try {
        const data = await api('/chat/presets');
        CHAT.presets.innerHTML = data.presets.map(p => 
            `<button class="chat-preset-btn" data-text="${p.text.replace(/"/g, '&quot;')}">${p.label}</button>`
        ).join('');
        
        // Add click handlers
        CHAT.presets.querySelectorAll('.chat-preset-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const text = btn.dataset.text;
                sendChatMessage(text);
            });
        });
    } catch (err) {
        console.error('Failed to load presets:', err);
    }
}

// ─── Voice Input ─────────────────────────────────────────────────────────
function initVoiceInput() {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
        CHAT.voiceBtn.title = 'Voice input not supported in this browser';
        CHAT.voiceBtn.style.opacity = '0.3';
        return;
    }
    
    CHAT.voiceBtn.disabled = false;
    
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    chatState.recognition = new SpeechRecognition();
    chatState.recognition.continuous = false;
    chatState.recognition.interimResults = true;
    chatState.recognition.lang = 'en-US';
    
    chatState.recognition.onresult = (event) => {
        let finalTranscript = '';
        let interimTranscript = '';
        
        for (let i = event.resultIndex; i < event.results.length; i++) {
            const transcript = event.results[i][0].transcript;
            if (event.results[i].isFinal) {
                finalTranscript += transcript;
            } else {
                interimTranscript += transcript;
            }
        }
        
        if (finalTranscript) {
            CHAT.input.value = finalTranscript;
            CHAT.voiceBtn.textContent = '🎤';
            CHAT.voiceBtn.classList.remove('listening');
            chatState.isListening = false;
            CHAT.status.textContent = '';
            
            // Auto-send after voice input
            setTimeout(() => sendChatMessage(finalTranscript), 500);
        } else if (interimTranscript) {
            CHAT.input.value = interimTranscript;
            CHAT.status.textContent = '🎤 Listening...';
        }
    };
    
    chatState.recognition.onerror = (event) => {
        CHAT.voiceBtn.textContent = '🎤';
        CHAT.voiceBtn.classList.remove('listening');
        chatState.isListening = false;
        
        if (event.error !== 'no-speech' && event.error !== 'aborted') {
            CHAT.status.textContent = `❌ Voice error: ${event.error}`;
            setTimeout(() => { CHAT.status.textContent = ''; }, 3000);
        } else {
            CHAT.status.textContent = '';
        }
    };
    
    chatState.recognition.onend = () => {
        CHAT.voiceBtn.textContent = '🎤';
        CHAT.voiceBtn.classList.remove('listening');
        chatState.isListening = false;
        CHAT.status.textContent = '';
    };
}

function toggleVoiceInput() {
    if (chatState.isListening) {
        chatState.recognition.stop();
        CHAT.voiceBtn.textContent = '🎤';
        CHAT.voiceBtn.classList.remove('listening');
        chatState.isListening = false;
        CHAT.status.textContent = '';
        return;
    }
    
    try {
        chatState.recognition.start();
        CHAT.voiceBtn.textContent = '🔴';
        CHAT.voiceBtn.classList.add('listening');
        chatState.isListening = true;
        CHAT.status.textContent = '🎤 Listening... speak now';
        CHAT.input.placeholder = 'Listening...';
    } catch (err) {
        CHAT.status.textContent = `❌ ${err.message}`;
        setTimeout(() => { CHAT.status.textContent = ''; }, 3000);
    }
}

// ─── Chat Event Listeners ────────────────────────────────────────────────
CHAT.sendBtn.addEventListener('click', () => {
    sendChatMessage(CHAT.input.value);
});

CHAT.input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendChatMessage(CHAT.input.value);
    }
});

// Auto-resize input
CHAT.input.addEventListener('input', () => {
    CHAT.input.style.height = 'auto';
    CHAT.input.style.height = Math.min(CHAT.input.scrollHeight, 80) + 'px';
});

CHAT.voiceBtn.addEventListener('click', toggleVoiceInput);

CHAT.clearBtn.addEventListener('click', () => {
    CHAT.messages.innerHTML = '';
    chatState.messageHistory = [];
    // Re-add welcome message
    addChatMessage(
        'Chat cleared! 👋 Ask me anything:\n\n• "Full profile in California"\n• "5 SSNs for Texas"\n• "3 Visa credit cards"\n• "Help" for all commands',
        'bot'
    );
});

// ─── Event Listeners ─────────────────────────────────────────────────────
DOM.generateBtn.addEventListener('click', generateSSNs);
DOM.generateIdentityBtn.addEventListener('click', generateIdentities);
DOM.generateSurveyBtn.addEventListener('click', generateSurvey);
DOM.generateCcBtn.addEventListener('click', generateCCs);
DOM.generateBankBtn.addEventListener('click', generateBanks);
DOM.generateEnrichBtn.addEventListener('click', generateEnrichment);
DOM.generateProfileBtn.addEventListener('click', generateProfile);

// ─── Init ─────────────────────────────────────────────────────────────────
async function init() {
    await Promise.all([loadStates(), loadStats()]);
    renderUSMap();
    await loadChatPresets();
    initVoiceInput();
    toast('🔢 SSN Generator listo', 'info');
}

init();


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
    const emp = profile.employment || {};
    const fin = profile.financial || {};
    const an = profile.analysis || {};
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
        html += '<div class="livemap-location-card" id="livemapResidentsList"><h4>Residents <span style="font-size:11px;color:var(--text-muted);font-weight:400;">(click to generate profile)</span></h4>';
        residents.forEach(function(r) {
            const badgeClass = r.is_current_resident ? 'livemap-resident-badge' : 'livemap-resident-badge past';
            const badgeText = r.is_current_resident ? 'Current' : 'Past';
            const moved = r.is_current_resident ? 'Since ' + (r.moved_in || '?') : (r.moved_in || '?') + ' - ' + (r.moved_out || '?');
            html += '<div class="livemap-resident-item" style="cursor:pointer;" data-name="' + encodeURIComponent(r.full_name || '') + '" data-age="' + (r.age || 35) + '" title="Click to generate profile for this person">' +
                '<div><strong>' + (r.full_name || '') + '</strong> <span style="color:var(--text-muted);font-size:12px;">' + (r.age || '') + 'yo</span></div>' +
                '<div><span class="' + badgeClass + '">' + badgeText + '</span> <span style="color:var(--text-muted);font-size:11px;">' + moved + ' (' + (r.years_resided || 0) + 'yrs)</span></div></div>';
        });
        html += '</div>';
    }

    // Event delegation: clicking a resident generates profile matching their name
    setTimeout(function() {
        const list = document.getElementById('livemapResidentsList');
        if (list) {
            list.addEventListener('click', function(e) {
                const item = e.target.closest('.livemap-resident-item');
                if (item && item.dataset.name) {
                    const name = decodeURIComponent(item.dataset.name);
                    const age = parseInt(item.dataset.age) || 35;
                    if (window.liveCurrentLocation) {
                        generateProfileForResident(name, age, liveCurrentLocation.lat, liveCurrentLocation.lng);
                    }
                }
            });
        }
    }, 100);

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

        const cards = fin.credit_cards || [];
        const accounts = fin.bank_accounts || [];

        let financialHTML = '';
        if (cards.length) {
            financialHTML += '<div class="enrich-detail-card" style="margin-top:12px;"><h4>💳 Credit Cards</h4>' +
                cards.map(function(c) { return '<div class="detail-item"><label>' + (c.issuer_name || c.issuer || '') + '</label><span class="ssn-cell" style="font-size:13px;">' + (c.cc_formatted || '') + ' | ' + (c.expiry || '') + ' | CVV: ' + (c.cvv || '') + '</span></div>'; }).join('') +
                '</div>';
        }
        if (accounts.length) {
            financialHTML += '<div class="enrich-detail-card" style="margin-top:12px;"><h4>🏦 Bank Accounts</h4>' +
                accounts.map(function(a) { return '<div class="detail-item"><label>' + (a.bank_name || '') + '</label><span style="font-family:var(--font-mono);font-size:13px;">Routing: ' + (a.routing || '') + ' | Account: ••' + ((a.account || '').slice(-4)) + '</span></div>'; }).join('') +
                '</div>';
        }

        content.innerHTML = '<div class="enrich-detail-grid">' +
            '<div class="enrich-detail-card"><h4>Identity</h4>' +
            '<div class="detail-item"><label>Name</label><span>' + (id.full_name || '-') + '</span></div>' +
            '<div class="detail-item"><label>Age</label><span>' + (id.age || '-') + '</span></div>' +
            '<div class="detail-item"><label>SSN</label><span class="ssn-cell">' + (id.ssn || '-') + '</span></div>' +
            '<div class="detail-item"><label>Credit Score</label><span>' + (fin.credit_score || '-') + '</span></div>' +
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
            '</div>' +
            financialHTML;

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

// Generate a profile matching a specific resident by name (click handler)
async function generateProfileForResident(fullName, age, lat, lng) {
    if (!lat || !lng) { toast('Select a location first', 'error'); return; }
    const btn = document.getElementById('livemapGenerateBtn');
    if (btn) { btn.disabled = true; btn.innerHTML = '<span class="btn-icon">⏳</span> Generating for ' + fullName.split(' ')[0] + '...'; }
    try {
        const data = await api('/address/generate', {
            method: 'POST',
            body: JSON.stringify({ lat: lat, lng: lng, target_name: fullName, target_age: age }),
        });
        const rp = document.getElementById('livemapResultPanel');
        const content = document.getElementById('livemapResultContent');
        if (!rp || !content) return;
        rp.style.display = 'block';
        const id = data.identity || {};
        const emp = data.employment || {};
        const fin = data.financial || {};
        const cards = fin.credit_cards || [];
        const accounts = fin.bank_accounts || [];

        let finHTML = '';
        if (cards.length) {
            finHTML += '<div style="margin-top:12px;"><div class="livemap-location-card"><h4>💳 Credit Cards</h4>' +
                cards.map(function(c) { return '<div class="detail-item"><label>' + (c.issuer_name || c.issuer || '') + '</label><span class="ssn-cell" style="font-size:13px;">' + (c.cc_formatted || '') + ' | ' + (c.expiry || '') + ' | CVV: ' + (c.cvv || '') + '</span></div>'; }).join('') +
                '</div></div>';
        }
        if (accounts.length) {
            finHTML += '<div style="margin-top:12px;"><div class="livemap-location-card"><h4>🏦 Bank Accounts</h4>' +
                accounts.map(function(a) { return '<div class="detail-item"><label>' + (a.bank_name || '') + '</label><span style="font-family:var(--font-mono);font-size:13px;">Routing: ' + (a.routing || '') + ' | Account: ••' + ((a.account || '').slice(-4)) + '</span></div>'; }).join('') +
                '</div></div>';
        }

        content.innerHTML = '<div class="livemap-location-card"><h4>Profile for ' + (id.full_name || fullName) + '</h4>' +
            '<div class="detail-item"><label>Age</label><span>' + (id.age || '-') + '</span></div>' +
            '<div class="detail-item"><label>SSN</label><span class="ssn-cell" style="font-size:16px;">' + (id.ssn || '-') + '</span></div>' +
            '<div class="detail-item"><label>Credit Score</label><span>' + (fin.credit_score || '-') + '</span></div>' +
            '<div class="detail-item"><label>Phone</label><span>' + (id.phone || '-') + '</span></div>' +
            '<div class="detail-item"><label>Email</label><span>' + (id.email || '-') + '</span></div>' +
            '<div class="detail-item"><label>Occupation</label><span>' + (emp.occupation || '-') + '</span></div>' +
            '<div class="detail-item"><label>Company</label><span>' + (emp.company || '-') + '</span></div>' +
            '<div class="detail-item"><label>Income</label><span class="enrich-income">' + (emp.income_formatted || '-') + '</span></div>' +
            '<div style="margin-top:12px;padding:12px;background:var(--accent-success-dim);border-radius:8px;text-align:center;">' +
            '<span style="color:var(--accent-success);font-weight:600;">✅ Profile generated matching ' + fullName.split(' ')[0] + '\'s identity</span></div></div>' +
            finHTML;
        toast('Profile generated for ' + fullName.split(' ')[0] + '!', 'success');
        rp.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } catch (err) { toast('Error: ' + err.message, 'error'); }
    finally { if (btn) { btn.disabled = false; btn.innerHTML = '<span class="btn-icon">🚀</span> Generate Profile from Location'; } }
}


// ══════════════════════════════════════════════════════════════════════════
//  SIDEBAR NAVIGATION
// ══════════════════════════════════════════════════════════════════════════

const sidebarBtn = document.getElementById('hamburgerBtn');
const sidebarClose = document.getElementById('sidebarClose');
const sidebarOverlay = document.getElementById('sidebarOverlay');

function toggleSidebar() {
    document.body.classList.toggle('sidebar-open');
}

function closeSidebar() {
    document.body.classList.remove('sidebar-open');
}

if (sidebarBtn) sidebarBtn.addEventListener('click', toggleSidebar);
if (sidebarClose) sidebarClose.addEventListener('click', closeSidebar);
if (sidebarOverlay) sidebarOverlay.addEventListener('click', closeSidebar);

// Convert sidebar-btn clicks to tab switching
document.querySelectorAll('.sidebar-btn').forEach(function(btn) {
    btn.addEventListener('click', function() {
        const tab = this.dataset.tab;
        
        // Update sidebar buttons
        document.querySelectorAll('.sidebar-btn').forEach(function(b) {
            b.classList.remove('active');
        });
        this.classList.add('active');
        
        // Update panels
        document.querySelectorAll('.tab-panel').forEach(function(p) {
            p.classList.remove('active');
        });
        const panel = document.getElementById('panel' + tab.charAt(0).toUpperCase() + tab.slice(1));
        if (panel) panel.classList.add('active');
        
        // Close sidebar on mobile
        if (window.innerWidth <= 768) {
            closeSidebar();
        }
        
        // If Live Map tab, init map
        if (tab === 'livemap') {
            setTimeout(initLiveMap, 500);
        }
    });
});
