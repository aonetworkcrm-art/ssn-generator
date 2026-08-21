"""
Update script: Add Master Generator panel, Live Map panel, and Leaflet JS to index.html
"""
import os

html_path = os.path.join(os.path.dirname(__file__), 'templates', 'index.html')

with open(html_path, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Add Leaflet JS after existing scripts
old_scripts = '    <script src="/static/us-map-data.js"></script>\n    <script src="/static/script.js"></script>'
new_scripts = '    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>\n    <script src="/static/us-map-data.js"></script>\n    <script src="/static/script.js"></script>'
if old_scripts in html:
    html = html.replace(old_scripts, new_scripts)
    print("Added Leaflet JS")
else:
    print("Could not find scripts section - searching...")
    # Try to find it
    idx = html.find('<script src="/static/us-map-data.js">')
    if idx > 0:
        print(f"Found at position {idx}")
        html = html.replace(
            html[idx:idx + len('<script src="/static/us-map-data.js"></script>\n    <script src="/static/script.js"></script>')],
            new_scripts
        )
        print("Replaced successfully")
    else:
        idx2 = html.find('<script src="/static/script.js">')
        if idx2 > 0:
            html = html[:idx2] + new_scripts + html[idx2 + len('<script src="/static/script.js"></script>'):]
            print("Replaced via script.js")

# 2. Read the master/livemap panel HTML from separate file
master_panels_path = os.path.join(os.path.dirname(__file__), 'templates', '_master_livemap_panels.html')

# Generate the panel HTML
panel_html = '''
            <!-- ═══ MASTER GENERATOR PANEL ═══ -->
            <section class="panel panel-primary tab-panel" id="panelMaster">
                <div class="panel-header">
                    <div class="panel-title">
                        <span class="panel-icon">🚀</span>
                        <h2>Master Generator — All-in-One Profile Engine</h2>
                    </div>
                    <span class="panel-badge">v2.0 Ultimate</span>
                </div>
                <div class="panel-body">
                    <p style="color:var(--text-muted);font-size:13px;margin-bottom:16px;">
                        <strong>🚀 MASTER GENERATOR</strong> — Todos los módulos en UN solo panel. 
                        Configura cada detalle y genera perfiles completos con SSN, CC, Bank, 
                        Identidad y Enriquecimiento. Todo coherente y validado.
                    </p>
                    <div class="master-grid">
                        <div class="master-col">
                            <h4 class="master-col-title">📋 Configuración Base</h4>
                            <div class="form-group">
                                <label for="masterCount">Cantidad de perfiles</label>
                                <div class="input-with-range">
                                    <input type="range" id="masterCountRange" min="1" max="10" value="1" class="range-input" aria-label="Cantidad master">
                                    <input type="number" id="masterCount" value="1" min="1" max="10" class="form-input small-input">
                                </div>
                            </div>
                            <div class="form-group">
                                <label for="masterState">Estado (opcional)</label>
                                <select id="masterState" class="form-select">
                                    <option value="">— Aleatorio —</option>
                                </select>
                            </div>
                            <div class="form-row">
                                <div class="form-group">
                                    <label for="masterAgeMin">Edad mín</label>
                                    <input type="number" id="masterAgeMin" value="25" min="18" max="80" class="form-input small-input">
                                </div>
                                <div class="form-group">
                                    <label for="masterAgeMax">Edad máx</label>
                                    <input type="number" id="masterAgeMax" value="55" min="18" max="80" class="form-input small-input">
                                </div>
                            </div>
                            <div class="form-group master-includes">
                                <label class="master-check">
                                    <input type="checkbox" id="masterIncludeSsn" checked>
                                    <span class="checkbox-custom"></span>
                                    Include SSN
                                </label>
                                <label class="master-check">
                                    <input type="checkbox" id="masterIncludeCc" checked>
                                    <span class="checkbox-custom"></span>
                                    Include CC
                                </label>
                                <label class="master-check">
                                    <input type="checkbox" id="masterIncludeBank" checked>
                                    <span class="checkbox-custom"></span>
                                    Include Bank
                                </label>
                                <label class="master-check">
                                    <input type="checkbox" id="masterIncludeEnrich" checked>
                                    <span class="checkbox-custom"></span>
                                    Include Enrichment
                                </label>
                            </div>
                        </div>
                        <div class="master-col">
                            <h4 class="master-col-title">🔢 SSN &amp; 💳 CC</h4>
                            <div class="form-group">
                                <label for="masterSsnMode">SSN Mode</label>
                                <select id="masterSsnMode" class="form-select">
                                    <option value="randomized">Randomized (post-2011)</option>
                                    <option value="strict">Strict (pre-2011)</option>
                                </select>
                            </div>
                            <div class="form-group">
                                <label for="masterCcIssuer">CC Issuer</label>
                                <select id="masterCcIssuer" class="form-select">
                                    <option value="">— Aleatorio —</option>
                                    <option value="visa">Visa</option>
                                    <option value="mastercard">Mastercard</option>
                                    <option value="amex">American Express</option>
                                    <option value="discover">Discover</option>
                                </select>
                            </div>
                            <div class="form-group">
                                <label for="masterCcBank">CC Bank</label>
                                <select id="masterCcBank" class="form-select">
                                    <option value="">— Aleatorio —</option>
                                    <option value="chase">Chase</option>
                                    <option value="bofa">Bank of America</option>
                                    <option value="wells_fargo">Wells Fargo</option>
                                    <option value="citi">Citibank</option>
                                    <option value="capital_one">Capital One</option>
                                </select>
                            </div>
                        </div>
                        <div class="master-col">
                            <h4 class="master-col-title">🏦 Bank Account</h4>
                            <div class="form-group">
                                <label for="masterBank">Bank Code</label>
                                <select id="masterBank" class="form-select">
                                    <option value="">— Aleatorio —</option>
                                    <option value="chase">Chase</option>
                                    <option value="bofa">Bank of America</option>
                                    <option value="wells_fargo">Wells Fargo</option>
                                    <option value="td_bank">TD Bank</option>
                                    <option value="capital_one">Capital One</option>
                                    <option value="citi">Citibank</option>
                                    <option value="us_bank">U.S. Bank</option>
                                    <option value="pnc">PNC Bank</option>
                                </select>
                            </div>
                            <div class="form-group">
                                <label for="masterFedDistrict">Fed District</label>
                                <select id="masterFedDistrict" class="form-select">
                                    <option value="">— Aleatorio —</option>
                                    <option value="1">01 — Boston</option>
                                    <option value="2">02 — New York</option>
                                    <option value="3">03 — Philadelphia</option>
                                    <option value="4">04 — Cleveland</option>
                                    <option value="5">05 — Richmond</option>
                                    <option value="6">06 — Atlanta</option>
                                    <option value="7">07 — Chicago</option>
                                    <option value="8">08 — St. Louis</option>
                                    <option value="9">09 — Minneapolis</option>
                                    <option value="10">10 — Kansas City</option>
                                    <option value="11">11 — Dallas</option>
                                    <option value="12">12 — San Francisco</option>
                                </select>
                            </div>
                            <div class="form-group">
                                <label for="masterAcctLength">Account Length</label>
                                <select id="masterAcctLength" class="form-select">
                                    <option value="10">10 dig</option>
                                    <option value="8">8 dig</option>
                                    <option value="9">9 dig</option>
                                    <option value="11">11 dig</option>
                                    <option value="12">12 dig</option>
                                    <option value="13">13 dig</option>
                                    <option value="14">14 dig</option>
                                    <option value="15">15 dig</option>
                                    <option value="16">16 dig</option>
                                    <option value="17">17 dig</option>
                                </select>
                            </div>
                        </div>
                    </div>
                    <div class="form-actions" style="margin-top:20px;">
                        <button class="btn btn-primary btn-large" id="generateMasterBtn">
                            <span class="btn-icon">🚀</span>
                            Generate MASTER Profile
                        </button>
                        <button class="btn btn-secondary" id="clearMasterBtn">
                            <span class="btn-icon">🗑️</span>
                            Clear
                        </button>
                    </div>
                </div>
            </section>

            <!-- ═══ MASTER RESULTS ═══ -->
            <section class="panel" id="masterResultsPanel" style="display:none;">
                <div class="panel-header">
                    <div class="panel-title">
                        <span class="panel-icon">🚀</span>
                        <h2>Master Profiles Generated</h2>
                    </div>
                    <span class="result-count" id="masterResultCount">0 perfiles</span>
                </div>
                <div class="panel-body">
                    <div class="table-wrapper">
                        <table class="results-table" id="masterResultsTable">
                            <thead>
                                <tr>
                                    <th>#</th>
                                    <th>Name</th>
                                    <th>Age</th>
                                    <th>SSN</th>
                                    <th>Occupation</th>
                                    <th>Income</th>
                                    <th>CC</th>
                                    <th>Bank</th>
                                    <th>Quality</th>
                                    <th>State</th>
                                </tr>
                            </thead>
                            <tbody id="masterResultsBody"></tbody>
                        </table>
                    </div>
                </div>
                <div class="panel-body" id="masterDetailPanel" style="border-top:1px solid var(--border-color);padding-top:16px;display:none;">
                    <h3 style="font-size:14px;font-weight:600;color:var(--accent-gold);margin-bottom:12px;">🚀 Master Profile Detail</h3>
                    <div id="masterDetailContent"></div>
                </div>
            </section>

            <!-- ═══ LIVE MAP PANEL ═══ -->
            <section class="panel panel-primary tab-panel" id="panelLivemap">
                <div class="panel-header">
                    <div class="panel-title">
                        <span class="panel-icon">🗺️</span>
                        <h2>Live Map — Real Location Intelligence</h2>
                    </div>
                    <span class="panel-badge">Leaflet + OSM</span>
                </div>
                <div class="panel-body">
                    <p style="color:var(--text-muted);font-size:13px;margin-bottom:12px;">
                        🌍 <strong>Live Map</strong> — Busca direcciones reales en USA, explora datos demograficos, 
                        propiedades y genera perfiles completos basados en ubicaciones reales.
                    </p>
                    <div class="livemap-search">
                        <input type="text" id="livemapAddressSearch" 
                               placeholder="Busca una direccion en USA (ej: 350 Fifth Ave, New York)" 
                               class="form-input">
                        <button class="btn btn-primary" id="livemapSearchBtn">🔍 Search</button>
                    </div>
                    <div class="livemap-grid">
                        <div class="livemap-map-col">
                            <div id="livemapContainer" class="livemap-container"></div>
                            <div class="livemap-coords">
                                <span id="livemapCoordDisplay">Click on the map to select a location</span>
                            </div>
                        </div>
                        <div class="livemap-info-col" id="livemapInfoCol">
                            <div class="livemap-placeholder" id="livemapPlaceholder">
                                <div class="livemap-placeholder-icon">📍</div>
                                <h4>Select a Location</h4>
                                <p>Search an address or click on the map to see demographics, 
                                   property info, and generate profiles.</p>
                            </div>
                            <div id="livemapResults" style="display:none;"></div>
                        </div>
                    </div>
                    <div class="form-actions" style="margin-top:16px;display:none;" id="livemapActions">
                        <button class="btn btn-primary" id="livemapGenerateBtn">
                            <span class="btn-icon">🚀</span>
                            Generate Profile from Location
                        </button>
                        <button class="btn btn-secondary" id="livemapClearBtn">
                            <span class="btn-icon">🗑️</span>
                            Clear
                        </button>
                    </div>
                </div>
            </section>

            <!-- ═══ LIVE MAP RESULT ═══ -->
            <section class="panel" id="livemapResultPanel" style="display:none;">
                <div class="panel-header">
                    <div class="panel-title">
                        <span class="panel-icon">📍</span>
                        <h2>Location Profile Generated</h2>
                    </div>
                </div>
                <div class="panel-body" id="livemapResultContent"></div>
            </section>
'''

# Insert before SURVEY results
insert_point = '            <!-- ═══ RESULTS: SURVEY ═══ -->'
if insert_point in html:
    html = html.replace(insert_point, panel_html + insert_point)
    print("Added Master Generator + Live Map panels")
else:
    print("Could not find SURVEY results marker")

# Write back
with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html)

print("index.html updated successfully")
print(f"File size: {len(html):,} bytes")
