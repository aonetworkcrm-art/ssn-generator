"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  STATE DATA — Historical SSN Area Numbers by State                         ║
║                                                                             ║
║  NOTA: Since June 25, 2011, SSNs are assigned via RANDOMIZATION             ║
║  and are NO LONGER tied to geographic location.                             ║
║                                                                             ║
║  Estos datos son HISTORICOS (pre-2011) pero se usan para                    ║
║  generar SSNs con apariencia mas realista si se requiere                    ║
║  un estado especifico.                                                      ║
║                                                                             ║
║  Fuente: SSA Pub. No. 05-10633 / SSA History                                ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

# ─── Historical Area Numbers by State (pre-2011) ────────────────────────────
# Formato: { "state_code": [ (start, end), ... ] }
# Incluye solo areas que fueron emitidas (001-772, excluyendo 666)

STATE_AREAS = {
    "AL": [(416, 424)],                          # Alabama
    "AK": [(574, 574)],                          # Alaska
    "AZ": [(526, 527), (600, 601)],              # Arizona
    "AR": [(429, 432)],                          # Arkansas
    "CA": [(545, 573), (602, 626)],              # California
    "CO": [(521, 524)],                          # Colorado
    "CT": [(40, 49)],                          # Connecticut
    "DE": [(221, 222)],                          # Delaware
    "DC": [(577, 579)],                          # District of Columbia
    "FL": [(261, 267), (589, 595), (766, 772)],  # Florida
    "GA": [(252, 260), (667, 675)],              # Georgia
    "HI": [(575, 576)],                          # Hawaii
    "ID": [(518, 519)],                          # Idaho
    "IL": [(318, 361)],                          # Illinois
    "IN": [(303, 317)],                          # Indiana
    "IA": [(478, 485)],                          # Iowa
    "KS": [(509, 515)],                          # Kansas
    "KY": [(400, 402)],                          # Kentucky
    "LA": [(433, 439)],                          # Louisiana
    "ME": [(4, 7)],                          # Maine
    "MD": [(212, 220)],                          # Maryland
    "MA": [(10, 34)],                          # Massachusetts
    "MI": [(362, 386)],                          # Michigan
    "MN": [(468, 477)],                          # Minnesota
    "MS": [(425, 428), (587, 588)],              # Mississippi
    "MO": [(486, 500)],                          # Missouri
    "MT": [(516, 517)],                          # Montana
    "NE": [(505, 508)],                          # Nebraska
    "NV": [(530, 530)],                          # Nevada
    "NH": [(1, 3)],                          # New Hampshire
    "NJ": [(135, 158)],                          # New Jersey
    "NM": [(525, 525), (585, 585)],              # New Mexico
    "NY": [(1, 3), (50, 134)],              # New York (tiene areas de NH)
    "NC": [(237, 246), (681, 690)],              # North Carolina
    "ND": [(501, 502)],                          # North Dakota
    "OH": [(268, 302)],                          # Ohio
    "OK": [(440, 448)],                          # Oklahoma
    "OR": [(540, 544)],                          # Oregon
    "PA": [(159, 211)],                          # Pennsylvania
    "RI": [(35, 39)],                          # Rhode Island
    "SC": [(247, 251), (654, 658)],              # South Carolina
    "SD": [(503, 504)],                          # South Dakota
    "TN": [(408, 415), (756, 765)],              # Tennessee
    "TX": [(449, 467), (627, 645)],              # Texas
    "UT": [(528, 529)],                          # Utah
    "VT": [(8, 9)],                          # Vermont
    "VA": [(223, 231), (691, 699)],              # Virginia
    "WA": [(531, 539)],                          # Washington
    "WV": [(232, 236)],                          # West Virginia
    "WI": [(387, 399)],                          # Wisconsin
    "WY": [(520, 520)],                          # Wyoming
    # US Territories (pre-2011)
    "PR": [(580, 584), (596, 599)],              # Puerto Rico
    "GU": [(586, 586)],                          # Guam
    "VI": [(580, 581)],                          # US Virgin Islands
    "AS": [(586, 586)],                          # American Samoa
    "MP": [(586, 586)],                          # Northern Mariana Islands
    # Military / Special (overseas)
    "MIL": [(700, 728)],                         # Military (overseas)
}

# ─── Expanded area number pool for randomization mode ──────────────────────
# Post-2011 randomization uses all available numbers except:
# 000, 666, 900-999

def get_valid_areas_flat():
    """
    Returns flat list of ALL individually valid area numbers (001-772, 773-899).
    Excludes: 000, 666, 900-999.
    
    For STRICT mode (historical): 001-772 excluding 666
    For RANDOMIZED mode (post-2011): 001-899 excluding 000, 666, 900-999
    """
    areas = []
    # Historical range: 001-772 (excluye 666)
    for a in range(1, 773):
        if a != 666:
            areas.append(a)
    return areas


def get_state_for_area(area: int) -> str:
    """
    Look up which state an area number was historically assigned to.
    
    Args:
        area: 3-digit area number (1-772, no leading zeros in int form)
    
    Returns:
        str: State code (e.g., 'CA', 'NY') or 'UNKNOWN'
    """
    for state, ranges in STATE_AREAS.items():
        for start, end in ranges:
            if start <= area <= end:
                return state
    return "UNKNOWN"


def get_area_ranges_for_state(state_code: str) -> list:
    """
    Get all area number ranges assigned to a state.
    
    Args:
        state_code: Two-letter state code (e.g., 'CA', 'NY')
    
    Returns:
        list of (start, end) tuples or empty list if state not found
    """
    return STATE_AREAS.get(state_code.upper(), [])


def format_ssn(area: int, group: int, serial: int) -> str:
    """Format SSN components into standard XXX-XX-XXXX format."""
    return f"{area:03d}-{group:02d}-{serial:04d}"
