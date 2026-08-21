/* ══════════════════════════════════════════════════════════════════════════
   🗺️  US MAP — Interactive State Tile Data
   Each state is positioned in a grid approximating US geography.
   Rows 1-8 (North to South), Columns 1-14 (West to East)
   ══════════════════════════════════════════════════════════════════════════ */

const US_STATE_TILES = {
    // Row 1: Pacific NW + Northern Border
    WA: { row: 1, col: 1, name: "Washington" },
    OR: { row: 2, col: 1, name: "Oregon" },
    CA: { row: 3, col: 1, name: "California" },
    AK: { row: 1, col: 0, name: "Alaska" },
    HI: { row: 4, col: 0, name: "Hawaii" },
    
    ID: { row: 1, col: 2, name: "Idaho" },
    NV: { row: 3, col: 2, name: "Nevada" },
    UT: { row: 3, col: 3, name: "Utah" },
    AZ: { row: 4, col: 2, name: "Arizona" },
    
    MT: { row: 1, col: 3, name: "Montana" },
    WY: { row: 2, col: 3, name: "Wyoming" },
    CO: { row: 3, col: 4, name: "Colorado" },
    NM: { row: 4, col: 3, name: "New Mexico" },
    
    ND: { row: 1, col: 4, name: "North Dakota" },
    SD: { row: 2, col: 4, name: "South Dakota" },
    NE: { row: 3, col: 5, name: "Nebraska" },
    KS: { row: 4, col: 5, name: "Kansas" },
    OK: { row: 5, col: 5, name: "Oklahoma" },
    TX: { row: 6, col: 4, name: "Texas" },
    
    MN: { row: 1, col: 5, name: "Minnesota" },
    IA: { row: 2, col: 5, name: "Iowa" },
    MO: { row: 3, col: 6, name: "Missouri" },
    AR: { row: 5, col: 6, name: "Arkansas" },
    LA: { row: 6, col: 6, name: "Louisiana" },
    
    WI: { row: 1, col: 6, name: "Wisconsin" },
    IL: { row: 2, col: 6, name: "Illinois" },
    KY: { row: 4, col: 7, name: "Kentucky" },
    TN: { row: 4, col: 8, name: "Tennessee" },
    MS: { row: 6, col: 7, name: "Mississippi" },
    AL: { row: 5, col: 8, name: "Alabama" },
    GA: { row: 5, col: 9, name: "Georgia" },
    FL: { row: 6, col: 9, name: "Florida" },
    SC: { row: 5, col: 10, name: "South Carolina" },
    
    MI: { row: 1, col: 7, name: "Michigan" },
    IN: { row: 3, col: 7, name: "Indiana" },
    OH: { row: 2, col: 7, name: "Ohio" },
    WV: { row: 3, col: 8, name: "West Virginia" },
    VA: { row: 3, col: 9, name: "Virginia" },
    NC: { row: 4, col: 9, name: "North Carolina" },
    MD: { row: 2, col: 9, name: "Maryland" },
    DE: { row: 3, col: 10, name: "Delaware" },
    DC: { row: 3, col: 9.5, name: "District of Columbia" },
    
    NY: { row: 1, col: 8, name: "New York" },
    PA: { row: 2, col: 8, name: "Pennsylvania" },
    NJ: { row: 2, col: 10, name: "New Jersey" },
    CT: { row: 1, col: 9, name: "Connecticut" },
    RI: { row: 1, col: 10, name: "Rhode Island" },
    MA: { row: 1, col: 11, name: "Massachusetts" },
    VT: { row: 1, col: 12, name: "Vermont" },
    NH: { row: 1, col: 13, name: "New Hampshire" },
    ME: { row: 1, col: 14, name: "Maine" },
    
    // ── Territories ──
    PR: { row: 7, col: 7, name: "Puerto Rico" },
    GU: { row: 5, col: 0, name: "Guam" },
    VI: { row: 8, col: 7, name: "U.S. Virgin Islands" },
};

/* ─── Sub-regions within states ───────────────────────────────────────── */
const STATE_SUBREGIONS = {
    CA: [
        { code: "NORCAL", name: "Northern CA", region: "West" },
        { code: "SOCAL", name: "Southern CA", region: "West" },
    ],
    NY: [
        { code: "NYC", name: "NYC Metro", region: "Northeast" },
        { code: "UPSTATE", name: "Upstate NY", region: "Northeast" },
    ],
    FL: [
        { code: "NFL", name: "North Florida", region: "South" },
        { code: "CFL", name: "Central Florida", region: "South" },
        { code: "SFL", name: "South Florida", region: "South" },
    ],
    TX: [
        { code: "NTX", name: "North Texas", region: "South" },
        { code: "STX", name: "South Texas", region: "South" },
        { code: "ETX", name: "East Texas", region: "South" },
        { code: "WTX", name: "West Texas", region: "South" },
    ],
    IL: [
        { code: "CHI", name: "Chicago Area", region: "Midwest" },
        { code: "DIL", name: "Downstate IL", region: "Midwest" },
    ],
    OH: [
        { code: "NOH", name: "Northern OH", region: "Midwest" },
        { code: "SOH", name: "Southern OH", region: "Midwest" },
    ],
    MI: [
        { code: "LP", name: "Lower Peninsula", region: "Midwest" },
        { code: "UP", name: "Upper Peninsula", region: "Midwest" },
    ],
    PA: [
        { code: "EPA", name: "Eastern PA", region: "Northeast" },
        { code: "WPA", name: "Western PA", region: "Northeast" },
    ],
    CO: [
        { code: "FRONT", name: "Front Range", region: "Mountain" },
        { code: "WCO", name: "Western CO", region: "Mountain" },
    ],
};

/* ─── Territory info for UI ───────────────────────────────────────────── */
const TERRITORY_INFO = {
    PR: { name: "Puerto Rico", region: "Territories", population: "3.3M", capital: "San Juan" },
    GU: { name: "Guam", region: "Territories", population: "170K", capital: "Hagåtña" },
    VI: { name: "U.S. Virgin Islands", region: "Territories", population: "105K", capital: "Charlotte Amalie" },
};

/* ─── Generate SVG viewBox from tile data ───────────────────────────────── */
const US_MAP_CONFIG = {
    tileWidth: 48,
    tileHeight: 36,
    tileGap: 4,
    padding: 16,
    borderRadius: 6,
    rows: 8,
    cols: 15,
};

function getStatePosition(stateCode) {
    const tile = US_STATE_TILES[stateCode];
    if (!tile) return null;
    return {
        x: (tile.col - 1) * (US_MAP_CONFIG.tileWidth + US_MAP_CONFIG.tileGap) + US_MAP_CONFIG.padding,
        y: (tile.row - 1) * (US_MAP_CONFIG.tileHeight + US_MAP_CONFIG.tileGap) + US_MAP_CONFIG.padding,
        name: tile.name,
    };
}

function getMapDimensions() {
    const cols = US_MAP_CONFIG.cols;
    const rows = US_MAP_CONFIG.rows;
    const tw = US_MAP_CONFIG.tileWidth;
    const th = US_MAP_CONFIG.tileHeight;
    const tg = US_MAP_CONFIG.tileGap;
    const p = US_MAP_CONFIG.padding;
    return {
        width: cols * (tw + tg) - tg + p * 2,
        height: rows * (th + tg) - tg + p * 2,
    };
}

/* ─── State color regions (for visual grouping) ───────────────────────── */
const STATE_REGIONS = {
    "West": ["WA", "OR", "CA", "AK", "HI"],
    "Mountain": ["ID", "MT", "WY", "NV", "UT", "CO", "AZ", "NM"],
    "Midwest": ["ND", "SD", "NE", "KS", "MN", "IA", "MO", "WI", "IL", "MI", "IN", "OH"],
    "South": ["OK", "TX", "AR", "LA", "KY", "TN", "MS", "AL", "GA", "FL", "SC", "NC", "VA", "WV"],
    "Northeast": ["NY", "PA", "NJ", "CT", "RI", "MA", "VT", "NH", "ME", "MD", "DE", "DC"],
    "Territories": ["PR", "GU", "VI"],
};

const REGION_COLORS = {
    "West": { hue: 200, sat: "50%" },
    "Mountain": { hue: 160, sat: "40%" },
    "Midwest": { hue: 45, sat: "50%" },
    "South": { hue: 350, sat: "45%" },
    "Northeast": { hue: 270, sat: "40%" },
    "Territories": { hue: 30, sat: "45%" },
};
