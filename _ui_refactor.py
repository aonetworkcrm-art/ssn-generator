"""
UI Refactor: Replace horizontal tab-nav with a sidebar + hamburger menu
"""
import os

base = os.path.dirname(__file__)

# ─── Step 1: Update index.html ─────────────────────────────────────────────
html_path = os.path.join(base, 'templates', 'index.html')
with open(html_path, 'r', encoding='utf-8') as f:
    html = f.read()

# 1a. Replace navbar to include hamburger button
old_navbar = '''    <nav class="navbar">
        <div class="nav-content">
            <div class="nav-brand">
                <span class="brand-icon">🔢</span>
                <span class="brand-text">SSN Generator</span>
                <span class="brand-badge">v1.0</span>
            </div>
            <div class="nav-controls">
                <div class="connection-status" id="connectionStatus">
                    <span class="status-dot"></span>
                    <span class="status-text">Connected</span>
                </div>
                <button class="theme-toggle" id="themeToggle" title="Toggle theme">🌙</button>
            </div>
        </div>
    </nav>'''

new_navbar = '''    <nav class="navbar">
        <div class="nav-content">
            <button class="hamburger-btn" id="hamburgerBtn" title="Toggle menu">☰</button>
            <div class="nav-brand">
                <span class="brand-icon">🔢</span>
                <span class="brand-text">SSN Generator</span>
                <span class="brand-badge">v2.0</span>
            </div>
            <div class="nav-controls">
                <div class="connection-status" id="connectionStatus">
                    <span class="status-dot"></span>
                    <span class="status-text">Connected</span>
                </div>
                <button class="theme-toggle" id="themeToggle" title="Toggle theme">🌙</button>
            </div>
        </div>
    </nav>'''

html = html.replace(old_navbar, new_navbar)

# 1b. Replace tab-nav with sidebar
old_tabnav_start = '            <!-- ═══ TAB NAV ═══ -->\n            <div class="tab-nav" id="tabNav">'
old_tabnav_end = '            </div>'

# Find the exact tab-nav HTML
tabnav_start = html.find('<!-- ═══ TAB NAV ═══ -->')
tabnav_end = html.find('<!-- ═══ GENERATE SSNs PANEL ═══ -->')

if tabnav_start > 0 and tabnav_end > tabnav_start:
    old_tabnav = html[tabnav_start:tabnav_end]
    
    sidebar_html = '''            <!-- ═══ SIDEBAR ═══ -->
            <aside class="sidebar" id="sidebar">
                <div class="sidebar-header">
                    <span class="sidebar-title">Navigation</span>
                    <button class="sidebar-close" id="sidebarClose">✕</button>
                </div>
                <div class="sidebar-section">
                    <div class="sidebar-section-title">Generators</div>
                    <button class="sidebar-btn active" data-tab="ssn">🎲 SSNs</button>
                    <button class="sidebar-btn" data-tab="identity">👤 Identidades</button>
                    <button class="sidebar-btn" data-tab="survey">🛡️ Survey-Proof</button>
                    <button class="sidebar-btn" data-tab="cc">💳 CC Generator</button>
                    <button class="sidebar-btn" data-tab="bank">🏦 Bank Accounts</button>
                </div>
                <div class="sidebar-section">
                    <div class="sidebar-section-title">Enrichment</div>
                    <button class="sidebar-btn" data-tab="enrich">📊 Enrichment</button>
                    <button class="sidebar-btn" data-tab="profile">🏆 Full Profile</button>
                    <button class="sidebar-btn" data-tab="master">🚀 Master</button>
                </div>
                <div class="sidebar-section">
                    <div class="sidebar-section-title">Maps & Analysis</div>
                    <button class="sidebar-btn" data-tab="usmap">🗺️ US Map</button>
                    <button class="sidebar-btn" data-tab="livemap">🗺️ Live Map</button>
                    <button class="sidebar-btn" data-tab="analyzer">🧬 Pattern Analyzer</button>
                </div>
                <div class="sidebar-section">
                    <div class="sidebar-section-title">AI</div>
                    <button class="sidebar-btn" data-tab="chat">💬 AI Chat</button>
                </div>
            </aside>
            <div class="sidebar-overlay" id="sidebarOverlay"></div>
'''

    html = html.replace(old_tabnav, sidebar_html)
    print("✅ Replaced tab-nav with sidebar")

# 1c. Add sidebar-open class and sidebar styling to body
html = html.replace('<body>', '<body class="sidebar-open">')

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html)
print(f"✅ HTML updated ({len(html):,} bytes)")


# ─── Step 2: Update CSS ────────────────────────────────────────────────────
css_path = os.path.join(base, 'static', 'style.css')
new_css = '''
/* ─── SIDEBAR ──────────────────────────────────────────────────────────── */
.hamburger-btn {
    background: none;
    border: none;
    color: var(--text-primary);
    font-size: 22px;
    cursor: pointer;
    padding: 4px 8px;
    border-radius: var(--radius-sm);
    transition: var(--transition);
    display: flex;
    align-items: center;
    margin-right: 8px;
}

.hamburger-btn:hover {
    background: var(--bg-card-hover);
    color: var(--accent-primary);
}

.sidebar {
    position: fixed;
    top: 64px;
    left: 0;
    bottom: 0;
    width: 240px;
    background: var(--bg-secondary);
    border-right: 1px solid var(--border-color);
    overflow-y: auto;
    z-index: 900;
    padding: 16px 0;
    transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.sidebar-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0 16px 12px;
    border-bottom: 1px solid var(--border-color);
    margin-bottom: 8px;
}

.sidebar-title {
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: var(--text-muted);
}

.sidebar-close {
    background: none;
    border: none;
    color: var(--text-muted);
    font-size: 16px;
    cursor: pointer;
    display: none;
    padding: 4px;
}

.sidebar-close:hover {
    color: var(--accent-primary);
}

.sidebar-section {
    margin-bottom: 4px;
}

.sidebar-section-title {
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: var(--text-muted);
    padding: 8px 16px 4px;
    opacity: 0.6;
}

.sidebar-btn {
    display: flex;
    align-items: center;
    gap: 10px;
    width: 100%;
    padding: 10px 16px;
    background: none;
    border: none;
    border-left: 3px solid transparent;
    color: var(--text-secondary);
    font-family: var(--font-sans);
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: var(--transition);
    text-align: left;
}

.sidebar-btn:hover {
    background: var(--bg-card);
    color: var(--text-primary);
    border-left-color: var(--accent-primary-dim);
}

.sidebar-btn.active {
    background: var(--accent-primary-dim);
    color: var(--accent-primary);
    border-left-color: var(--accent-primary);
    font-weight: 600;
}

.sidebar-overlay {
    display: none;
    position: fixed;
    top: 64px;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: 899;
}

/* Sidebar closed state */
body:not(.sidebar-open) .sidebar {
    transform: translateX(-100%);
}

/* Responsive: close sidebar by default on mobile */
@media (max-width: 768px) {
    .sidebar {
        transform: translateX(-100%);
    }
    body.sidebar-open .sidebar {
        transform: translateX(0);
    }
    body.sidebar-open .sidebar-overlay {
        display: block;
    }
    .sidebar-close {
        display: block;
    }
    .hamburger-btn {
        display: flex !important;
    }
}

@media (min-width: 769px) {
    .hamburger-btn {
        display: flex;
    }
    body:not(.sidebar-open) .sidebar {
        transform: translateX(-100%);
    }
    body.sidebar-open .sidebar {
        transform: translateX(0);
    }
}

/* Shift main content when sidebar is open */
body.sidebar-open .main-content {
    margin-left: 240px;
    transition: margin-left 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

body:not(.sidebar-open) .main-content {
    margin-left: 0;
    transition: margin-left 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

@media (max-width: 768px) {
    body.sidebar-open .main-content {
        margin-left: 0;
    }
}

/* ─── Remove old tab-nav styles ─────────────────────────────────────────── */
.tab-nav {
    display: none !important;
}

.tab-panel {
    border-radius: var(--radius-lg);
    margin-top: 0;
}
'''

# Add new CSS at the end
with open(css_path, 'r', encoding='utf-8') as f:
    css = f.read()

if '/* ─── SIDEBAR' not in css:
    css += new_css
    with open(css_path, 'w', encoding='utf-8') as f:
        f.write(css)
    print(f"✅ CSS updated ({len(css):,} bytes)")
else:
    print("⚠️ Sidebar CSS already exists")


# ─── Step 3: Update JS ─────────────────────────────────────────────────────
js_path = os.path.join(base, 'static', 'script.js')
with open(js_path, 'r', encoding='utf-8') as f:
    js = f.read()

# Add sidebar toggle JS if not present
if 'hamburgerBtn' not in js:
    sidebar_js = '''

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
'''

    js += sidebar_js
    with open(js_path, 'w', encoding='utf-8') as f:
        f.write(js)
    print(f"✅ JS updated ({len(js):,} bytes)")
else:
    print("⚠️ Sidebar JS already exists")

print("\n🎉 UI Refactor complete! Restart Flask to see changes.")
