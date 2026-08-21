"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  📍 ADDRESS INTELLIGENCE — Location-Based Identity Engine                  ║
║                                                                             ║
║  Integra datos de ubicaciones reales con el generador de perfiles:          ║
║                                                                             ║
║  1. Geocoding (Nominatim/OSM) → address ↔ coordinates                      ║
║  2. Demographic overlay → Census data for any location                     ║
║  3. Property simulation → realistic property records                       ║
║  4. Resident simulation → plausible current/past residents                 ║
║  5. Profile generation → perfiles basados en ubicacion real                ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import json
import random
import time
import os
from urllib.request import urlopen, Request
from urllib.parse import urlencode
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Tuple

# ─── STATE DEMOGRAPHIC DATA ─────────────────────────────────────────────────
# Built-in demographic profiles by state (fallback cuando Census API no responde)
# Fuente: US Census Bureau American Community Survey 2023 (aproximado)

STATE_DEMOGRAPHICS = {
    "CA": {"population": 39_538_223, "median_age": 37, "median_income": 84_097, "home_value": 659_300, "pct_white": 36.5, "pct_hispanic": 39.4, "pct_asian": 15.5, "pct_black": 6.5, "top_occupations": ["Technology", "Entertainment", "Healthcare", "Agriculture", "Education"]},
    "NY": {"population": 19_835_913, "median_age": 39, "median_income": 75_157, "home_value": 420_100, "pct_white": 52.5, "pct_hispanic": 19.5, "pct_black": 15.5, "pct_asian": 9.0, "top_occupations": ["Finance", "Healthcare", "Education", "Technology", "Legal"]},
    "TX": {"population": 30_029_572, "median_age": 35, "median_income": 67_321, "home_value": 297_300, "pct_white": 39.7, "pct_hispanic": 40.2, "pct_black": 12.9, "pct_asian": 5.5, "top_occupations": ["Energy", "Healthcare", "Technology", "Manufacturing", "Education"]},
    "FL": {"population": 22_244_823, "median_age": 43, "median_income": 61_777, "home_value": 348_900, "pct_white": 51.5, "pct_hispanic": 26.6, "pct_black": 16.8, "pct_asian": 3.0, "top_occupations": ["Tourism", "Healthcare", "Real Estate", "Agriculture", "Construction"]},
    "IL": {"population": 12_582_032, "median_age": 38, "median_income": 72_208, "home_value": 248_700, "pct_white": 59.5, "pct_hispanic": 18.2, "pct_black": 14.1, "pct_asian": 6.0, "top_occupations": ["Finance", "Manufacturing", "Healthcare", "Education", "Transportation"]},
    "PA": {"population": 12_972_008, "median_age": 41, "median_income": 67_587, "home_value": 219_400, "pct_white": 73.5, "pct_hispanic": 8.2, "pct_black": 11.8, "pct_asian": 4.0, "top_occupations": ["Healthcare", "Education", "Manufacturing", "Finance", "Logistics"]},
    "OH": {"population": 11_780_017, "median_age": 40, "median_income": 61_938, "home_value": 179_700, "pct_white": 76.9, "pct_hispanic": 4.5, "pct_black": 12.8, "pct_asian": 2.8, "top_occupations": ["Manufacturing", "Healthcare", "Education", "Insurance", "Retail"]},
    "GA": {"population": 10_912_876, "median_age": 37, "median_income": 66_559, "home_value": 273_900, "pct_white": 50.4, "pct_hispanic": 10.5, "pct_black": 32.6, "pct_asian": 4.8, "top_occupations": ["Healthcare", "Logistics", "Media", "Manufacturing", "Finance"]},
    "NC": {"population": 10_698_973, "median_age": 39, "median_income": 61_972, "home_value": 264_900, "pct_white": 62.2, "pct_hispanic": 10.0, "pct_black": 21.7, "pct_asian": 3.4, "top_occupations": ["Healthcare", "Education", "Technology", "Finance", "Manufacturing"]},
    "MI": {"population": 10_050_811, "median_age": 40, "median_income": 61_278, "home_value": 182_200, "pct_white": 73.9, "pct_hispanic": 5.5, "pct_black": 14.1, "pct_asian": 3.5, "top_occupations": ["Automotive", "Healthcare", "Insurance", "Manufacturing", "Technology"]},
    "NJ": {"population": 9_290_841, "median_age": 40, "median_income": 89_703, "home_value": 393_000, "pct_white": 52.0, "pct_hispanic": 21.6, "pct_black": 13.3, "pct_asian": 10.2, "top_occupations": ["Finance", "Pharmaceuticals", "Healthcare", "Education", "Technology"]},
    "VA": {"population": 8_683_619, "median_age": 39, "median_income": 80_615, "home_value": 349_800, "pct_white": 59.6, "pct_hispanic": 10.0, "pct_black": 19.4, "pct_asian": 7.2, "top_occupations": ["Government", "Technology", "Military", "Healthcare", "Education"]},
    "WA": {"population": 7_812_880, "median_age": 38, "median_income": 82_400, "home_value": 514_800, "pct_white": 63.8, "pct_hispanic": 13.5, "pct_asian": 10.0, "pct_black": 4.1, "top_occupations": ["Technology", "Aerospace", "Healthcare", "Retail", "Brewing"]},
    "AZ": {"population": 7_359_197, "median_age": 38, "median_income": 65_913, "home_value": 358_200, "pct_white": 52.8, "pct_hispanic": 32.3, "pct_black": 4.8, "pct_asian": 3.7, "top_occupations": ["Healthcare", "Technology", "Hospitality", "Mining", "Aerospace"]},
    "MA": {"population": 7_029_917, "median_age": 40, "median_income": 89_026, "home_value": 496_100, "pct_white": 66.6, "pct_hispanic": 12.4, "pct_black": 8.2, "pct_asian": 7.2, "top_occupations": ["Education", "Healthcare", "Technology", "Finance", "Biotechnology"]},
    "CO": {"population": 5_845_526, "median_age": 37, "median_income": 80_184, "home_value": 498_500, "pct_white": 65.2, "pct_hispanic": 22.0, "pct_black": 4.5, "pct_asian": 3.6, "top_occupations": ["Technology", "Healthcare", "Outdoor Recreation", "Energy", "Aerospace"]},
    "PR": {"population": 3_285_874, "median_age": 44, "median_income": 24_315, "home_value": 128_500, "pct_white": 0.0, "pct_hispanic": 99.0, "pct_asian": 0.2, "pct_black": 0.0, "top_occupations": ["Healthcare", "Tourism", "Pharmaceuticals", "Finance", "Education"]},
}

# Default for states not in the dict
DEFAULT_DEMOGRAPHICS = {
    "population": 4_500_000, "median_age": 38, "median_income": 62_000, "home_value": 250_000,
    "pct_white": 70.0, "pct_hispanic": 10.0, "pct_black": 11.0, "pct_asian": 3.0,
    "top_occupations": ["Healthcare", "Education", "Manufacturing", "Retail", "Finance"]
}

# ─── ZIP CODE → STATE MAP (first 3 digits approximate) ──────────────────────
ZIP_STATE_PREFIXES = {
    "0": "PR", "01": "MA", "02": "MA", "03": "NH", "04": "ME", "05": "VT", "06": "CT",
    "07": "NJ", "08": "NJ", "10": "NY", "11": "NY", "12": "NY", "13": "NY", "14": "NY",
    "15": "PA", "16": "PA", "17": "PA", "18": "PA", "19": "PA", "20": "DC",
    "21": "MD", "22": "VA", "23": "VA", "24": "VA", "25": "WV", "26": "WV",
    "27": "NC", "28": "NC", "29": "SC", "30": "GA", "31": "GA",
    "32": "FL", "33": "FL", "34": "FL", "35": "AL", "36": "AL",
    "37": "TN", "38": "TN", "39": "MS", "40": "KY", "41": "KY",
    "42": "KY", "43": "OH", "44": "OH", "45": "OH", "46": "IN",
    "47": "IN", "48": "MI", "49": "MI", "50": "IA",
    "51": "IA", "52": "IA", "53": "WI", "54": "WI",
    "55": "MN", "56": "MN", "57": "SD", "58": "ND",
    "59": "MT", "60": "IL", "61": "IL", "62": "IL",
    "63": "MO", "64": "MO", "65": "MO", "66": "KS",
    "67": "KS", "68": "NE", "69": "NE",
    "70": "LA", "71": "LA", "72": "AR", "73": "OK",
    "74": "OK", "75": "TX", "76": "TX", "77": "TX", "78": "TX",
    "79": "TX", "80": "CO", "81": "CO", "82": "WY",
    "83": "ID", "84": "UT", "85": "AZ", "86": "AZ",
    "87": "NM", "88": "NV", "89": "NV",
    "90": "CA", "91": "CA", "92": "CA", "93": "CA", "94": "CA",
    "95": "CA", "96": "CA", "97": "OR", "98": "WA",
    "99": "WA", "995": "AK", "996": "AK", "997": "AK", "998": "AK", "999": "AK",
    "967": "HI", "968": "HI", "969": "GU",
    "006": "PR", "007": "PR", "009": "PR",
    "008": "VI",
}


def get_state_from_zip(zip_code: str) -> Optional[str]:
    """Estimate state from ZIP code prefix."""
    zip_str = str(zip_code).strip()[:5]
    if not zip_str:
        return None
    
    # Try full 3-digit prefix first, then 2-digit
    for length in [5, 3, 2, 1]:
        prefix = zip_str[:length]
        if prefix in ZIP_STATE_PREFIXES:
            return ZIP_STATE_PREFIXES[prefix]
    return None


# ─── NOMINATIM GEOCODING ───────────────────────────────────────────────────

NOMINATIM_URL = "https://nominatim.openstreetmap.org"

def _nominatim_request(path: str, params: dict) -> Optional[dict]:
    """
    Make a request to Nominatim API with rate limiting and user-agent.
    
    Args:
        path: API path (e.g., '/search', '/reverse')
        params: Query parameters dict
    
    Returns:
        Parsed JSON response or None on failure
    """
    query = urlencode(params)
    url = f"{NOMINATIM_URL}{path}?{query}&format=jsonv2"
    
    req = Request(url)
    req.add_header("User-Agent", "SSNProfileGenerator/1.0")
    req.add_header("Accept", "application/json")
    
    try:
        time.sleep(1.1)  # Rate limit: max 1 req/sec
        with urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return None


def geocode_address(address: str) -> Optional[dict]:
    """
    Forward geocode: Convert an address string to coordinates.
    
    Args:
        address: Full address string (e.g., "1600 Amphitheatre Parkway, Mountain View, CA")
    
    Returns:
        dict with lat, lng, display_name, address_components, or None
    """
    result = _nominatim_request("/search", {"q": address, "addressdetails": 1, "limit": 1})
    
    if not result or len(result) == 0:
        return None
    
    loc = result[0]
    addr_components = loc.get("address", {})
    
    return {
        "lat": float(loc["lat"]),
        "lng": float(loc["lon"]),
        "display_name": loc.get("display_name", ""),
        "street": addr_components.get("road") or addr_components.get("house_number", ""),
        "city": addr_components.get("city") or addr_components.get("town") or addr_components.get("village", ""),
        "state_code": addr_components.get("ISO3166-2-lvl4", "").replace("US-", ""),
        "state_name": addr_components.get("state", ""),
        "zip": addr_components.get("postcode", ""),
        "country": addr_components.get("country", ""),
        "raw_address": addr_components,
    }


def reverse_geocode(lat: float, lng: float) -> Optional[dict]:
    """
    Reverse geocode: Convert coordinates to an address.
    
    Args:
        lat: Latitude
        lng: Longitude
    
    Returns:
        dict with address components or None
    """
    result = _nominatim_request(
        "/reverse", {"lat": lat, "lon": lng, "addressdetails": 1}
    )
    
    if not result or "error" in result:
        return None
    
    addr_components = result.get("address", {})
    
    return {
        "lat": float(result["lat"]),
        "lng": float(result["lon"]),
        "display_name": result.get("display_name", ""),
        "street": addr_components.get("road") or addr_components.get("house_number", ""),
        "city": addr_components.get("city") or addr_components.get("town") or addr_components.get("village", ""),
        "state_code": addr_components.get("ISO3166-2-lvl4", "").replace("US-", ""),
        "state_name": addr_components.get("state", ""),
        "zip": addr_components.get("postcode", ""),
        "country": addr_components.get("country", ""),
        "raw_address": addr_components,
    }


def search_addresses(query: str, limit: int = 5) -> List[dict]:
    """
    Search for addresses matching a query string.
    
    Args:
        query: Search string
        limit: Max results
    
    Returns:
        List of address dicts
    """
    result = _nominatim_request(
        "/search", {"q": query, "addressdetails": 1, "limit": limit}
    )
    
    if not result:
        return []
    
    addresses = []
    for loc in result:
        addr = loc.get("address", {})
        addresses.append({
            "lat": float(loc["lat"]),
            "lng": float(loc["lon"]),
            "display_name": loc.get("display_name", ""),
            "type": loc.get("type", ""),
            "class": loc.get("class", ""),
            "street": addr.get("road"),
            "city": addr.get("city") or addr.get("town") or addr.get("village", ""),
            "state_code": addr.get("ISO3166-2-lvl4", "").replace("US-", ""),
            "state_name": addr.get("state", ""),
            "zip": addr.get("postcode", ""),
        })
    
    return addresses


# ─── DEMOGRAPHIC DATA ───────────────────────────────────────────────────────

def get_location_demographics(state_code: str, zip_code: str = "") -> dict:
    """
    Get demographic data for a location.
    
    Uses built-in state demographic data (Census ACS).
    Can be extended to call the Census API with a key.
    
    Args:
        state_code: Two-letter state code
        zip_code: Optional ZIP code for more granular data
    
    Returns:
        Dict with demographic profile
    """
    base = STATE_DEMOGRAPHICS.get(state_code.upper(), DEFAULT_DEMOGRAPHICS)
    
    # Add some variation based on zip (if available)
    result = dict(base)
    result["state_code"] = state_code.upper()
    result["zip_code"] = zip_code
    
    # Slight variation by zip code
    if zip_code:
        zip_seed = sum(ord(c) for c in str(zip_code))
        rng = random.Random(zip_seed)
        result["median_income"] = int(base["median_income"] * rng.uniform(0.7, 1.3))
        result["home_value"] = int(base["home_value"] * rng.uniform(0.6, 1.4))
        result["median_age"] = max(25, min(55, int(base["median_age"] * rng.uniform(0.85, 1.15))))
    
    # Generate population estimate for the ZIP
    if zip_code and result.get("population"):
        # Average ~40k people per ZIP, but varies
        zip_pop = random.Random(str(zip_code)).randint(5_000, 120_000)
        result["population"] = zip_pop
    
    return result


# ─── PROPERTY SIMULATION ────────────────────────────────────────────────────
# NOTA: No existen APIs gratuitas de datos de propiedad. 
# Esta función genera registros de propiedad SINTÉTICOS pero realistas
# basados en datos demográficos de la ubicación.

PROPERTY_TYPES = [
    "Single Family Home", "Condo", "Townhouse", "Multi-Family", "Apartment Building", "Duplex"
]

PROPERTY_STYLES = [
    "Ranch", "Colonial", "Victorian", "Contemporary", "Craftsman", "Tudor", "Cape Cod",
    "Mediterranean", "Modern", "Bungalow", "Split-Level", "Mid-Century Modern"
]

PROPERTY_FEATURES = [
    "Hardwood Floors", "Granite Countertops", "Stainless Steel Appliances", "Central AC",
    "Fireplace", "Swimming Pool", "Finished Basement", "Walk-in Closet", "Deck/Patio",
    "Energy Efficient Windows", "Smart Home System", "Solar Panels", "EV Charger",
    "Home Office", "Updated Kitchen", "Master Suite", "In-Law Suite", "Fenced Yard"
]

def simulate_property_records(address_data: dict, count: int = 1) -> List[dict]:
    """
    Generate simulated property records based on location data.
    
    Since there are no free property data APIs, this creates realistic
    but synthetic property records that match the location demographics.
    
    Args:
        address_data: Dict with lat, lng, state_code, zip, city
        count: Number of properties to simulate
    
    Returns:
        List of property record dicts
    """
    state = address_data.get("state_code", "CA")
    zip_code = address_data.get("zip", "90001")
    city = address_data.get("city", "Unknown")
    lat = address_data.get("lat", 34.0)
    lng = address_data.get("lng", -118.0)
    
    demo = get_location_demographics(state, zip_code)
    rng = random.Random(f"{lat}{lng}{zip_code}")
    
    properties = []
    for i in range(count):
        property_id = f"PROP-{rng.randint(100000, 999999)}"
        
        # Estimate home value based on location
        base_value = demo.get("home_value", demo["home_value"])
        home_value = int(base_value * rng.uniform(0.8, 1.5))
        home_value = round(home_value / 1000) * 1000
        
        # Property age
        year_built = rng.randint(1950, 2023)
        
        # Square footage
        sqft = rng.randint(1000, 5000)
        sqft = round(sqft / 100) * 100
        
        # Bedrooms / bathrooms
        bedrooms = rng.randint(2, 6)
        bathrooms = rng.randint(1, 4)
        
        # Lot size
        lot_sqft = rng.randint(3000, 50000)
        
        # Nearby street names for variety
        street_names = ["Oak", "Maple", "Cedar", "Pine", "Elm", "Birch", "Main", "Park", 
                        "Highland", "Lake", "Sunset", "River", "Hill", "Valley", "Forest"]
        street_type = rng.choice(["St", "Ave", "Blvd", "Dr", "Ln", "Way", "Ct", "Rd"])
        
        records = [
            f"{rng.randint(100, 9999)} {rng.choice(street_names)} {street_type}",
        ]
        
        record = {
            "property_id": property_id,
            "address": f"{rng.randint(100, 9999)} {rng.choice(street_names)} {street_type}",
            "city": city,
            "state": state,
            "zip": zip_code,
            "property_type": rng.choice(PROPERTY_TYPES),
            "style": rng.choice(PROPERTY_STYLES),
            "year_built": year_built,
            "square_feet": sqft,
            "bedrooms": bedrooms,
            "bathrooms": bathrooms,
            "lot_sqft": lot_sqft,
            "estimated_value": home_value,
            "estimated_value_formatted": f"${home_value:,}",
            "features": rng.sample(PROPERTY_FEATURES, rng.randint(3, 7)),
            "last_sold_year": rng.randint(2010, 2024),
            "last_sold_price": int(home_value * rng.uniform(0.6, 1.1)),
            "property_tax": int(home_value * rng.uniform(0.008, 0.015)),
            "lat": round(lat + rng.uniform(-0.01, 0.01), 6),
            "lng": round(lng + rng.uniform(-0.01, 0.01), 6),
        }
        properties.append(record)
    
    return properties


# ─── RESIDENT SIMULATION ────────────────────────────────────────────────────

def _generate_synthetic_name(gender: Optional[str] = None) -> tuple:
    """Generate a synthetic but realistic full name."""
    first_names_m = ["James", "Robert", "John", "Michael", "David", "William", "Richard", "Joseph",
                     "Thomas", "Christopher", "Daniel", "Matthew", "Anthony", "Mark", "Donald",
                     "Steven", "Andrew", "Paul", "Joshua", "Kenneth", "Kevin", "Brian", "George",
                     "Timothy", "Ronald", "Edward", "Jason", "Jeffrey", "Ryan", "Jacob", "Gary",
                     "Nicholas", "Eric", "Jonathan", "Stephen", "Larry", "Justin", "Scott", "Brandon",
                     "Benjamin", "Samuel", "Raymond", "Gregory", "Frank", "Alexander", "Patrick",
                     "Jack", "Dennis", "Jerry", "Tyler"]
    
    first_names_f = ["Mary", "Patricia", "Jennifer", "Linda", "Barbara", "Elizabeth", "Susan",
                     "Jessica", "Sarah", "Karen", "Lisa", "Nancy", "Betty", "Margaret", "Sandra",
                     "Ashley", "Dorothy", "Kimberly", "Emily", "Donna", "Michelle", "Carol", "Amanda",
                     "Melissa", "Deborah", "Stephanie", "Rebecca", "Sharon", "Laura", "Cynthia",
                     "Kathleen", "Amy", "Angela", "Shirley", "Anna", "Brenda", "Pamela", "Emma",
                     "Nicole", "Helen", "Samantha", "Katherine", "Christine", "Debra", "Rachel",
                     "Carolyn", "Janet", "Catherine", "Maria", "Heather"]
    
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
                  "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
                  "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
                  "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
                  "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores",
                  "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter"]
    
    if gender is None:
        gender = random.choice(["male", "female"])
    
    first = random.choice(first_names_m if gender == "male" else first_names_f)
    last = random.choice(last_names)
    
    return first, last


def simulate_residents(address_data: dict, count: int = 3) -> List[dict]:
    """
    Generate simulated current and past residents for a property.
    
    Since resident history data is protected by FCRA privacy laws,
    this creates synthetic but realistic resident records.
    
    Args:
        address_data: Location data dict
        count: Number of resident records
    
    Returns:
        List of resident record dicts
    """
    state = address_data.get("state_code", "CA")
    rng = random.Random(f"{address_data.get('lat', 0)}{address_data.get('lng', 0)}residents")
    
    # Sort by likelihood based on state demographics
    is_hispanic = state in ("CA", "TX", "FL", "AZ", "NM", "PR")
    is_black = state in ("GA", "AL", "MS", "LA", "MD", "DC", "SC")
    
    residents = []
    current_year = datetime.now().year
    
    for i in range(count):
        gender = rng.choice(["male", "female"])
        first, last = _generate_synthetic_name(gender)
        
        # Determine if current or past resident
        is_current = i == 0  # First one is current
        if is_current:
            years_resided = rng.randint(1, 15)
            moved_in = current_year - years_resided
            moved_out = None
        else:
            years_resided = rng.randint(1, 10)
            moved_in = current_year - rng.randint(years_resided + 2, 30)
            moved_out = moved_in + years_resided
        
        age = rng.randint(22, 85)
        dob_year = current_year - age
        
        # Generate phone
        area_code = rng.randint(200, 999)
        prefix = rng.randint(200, 999)
        line = rng.randint(1000, 9999)
        phone = f"({area_code}) {prefix}-{line}"
        
        residents.append({
            "full_name": f"{first} {last}",
            "first_name": first,
            "last_name": last,
            "age": age,
            "gender": gender,
            "phone": phone,
            "is_current_resident": is_current,
            "moved_in": moved_in,
            "moved_out": moved_out,
            "years_resided": years_resided,
            "relationship": rng.choice(["Owner", "Tenant", "Family Member", "Roommate"]) if is_current else "Former Resident",
        })
    
    # Sort current first, then by move-in date
    residents.sort(key=lambda r: (0 if r["is_current_resident"] else 1, -(r["moved_in"] or 0)))
    
    return residents


# ─── FULL PROFILE FROM LOCATION ─────────────────────────────────────────────

def generate_profile_from_location(
    lat: float, lng: float, address: Optional[dict] = None,
    target_name: Optional[str] = None,
    target_age: Optional[int] = None,
) -> dict:
    """
    Generate a complete identity profile based on a real location.
    
    1. Reverse geocode to get address
    2. Get demographic data for the location
    3. Generate a profile matching the location's demographics
    4. If target_name provided, generate identity matching that name
    5. Include simulated property and resident records
    
    Args:
        lat: Latitude
        lng: Longitude
        address: Pre-fetched address data (optional, saves an API call)
        target_name: Optional name override (e.g., "James Smith")
        target_age: Optional age override
    
    Returns:
        Dict with profile + location data + property + residents
    """
    # Step 1: Get address if not provided
    addr = address or reverse_geocode(lat, lng)
    if not addr:
        return {
            "success": False,
            "error": "Could not geocode this location. Try a different area.",
        }
    
    state_code = addr.get("state_code", "")
    zip_code = addr.get("zip", "")
    
    # Step 2: Get demographics
    demo = get_location_demographics(state_code, zip_code)
    
    # Step 3: Generate property records
    properties = simulate_property_records(addr, count=1)
    
    # Step 4: Generate residents
    residents = simulate_residents(addr, count=4)
    
    # Step 5: Generate full profile matching demographics
    from .enrichment import generate_enriched_identity
    
    # Use target_age if provided, otherwise location's median
    ref_age = target_age if target_age else demo.get("median_age", 38)
    age_range = (max(18, ref_age - 10), min(80, ref_age + 10))
    
    if target_name and " " in target_name:
        # If a resident name was clicked, use it directly
        parts = target_name.strip().split(None, 1)
        from .identity_generator import generate_identity
        from .enrichment import enrich_identity
        
        base_identity = generate_identity(
            state=state_code,
            age_range=(ref_age - 2, ref_age + 2),
            include_ssn=False,  # Fresh SSN generated below
        )
        # Override with target name
        base_identity["first_name"] = parts[0]
        base_identity["last_name"] = parts[1] if len(parts) > 1 else base_identity["last_name"]
        base_identity["full_name"] = f"{parts[0]} {parts[1] if len(parts) > 1 else parts[0]}"
        base_identity["age"] = ref_age or base_identity["age"]
        
        profile = enrich_identity(base_identity)
        
        # Also get a fresh SSN for the profile
        from .ssn_generator import generate_ssn
        new_ssn = generate_ssn(randomized=True, state=state_code)
        profile["ssn"] = new_ssn["ssn"]
        profile["ssn_data"] = new_ssn
    else:
        profile = generate_enriched_identity(
            state=state_code,
            age_range=age_range,
            include_ssn=True,
        )
    
    # Step 6: Add credit cards and bank accounts
    from .profile_generator import generate_full_profile
    full = generate_full_profile(
        state=state_code,
        age_range=age_range,
        include_cc=True,
        include_bank=True,
    )
    
    financial = full.get("financial", {})
    
    # Step 7: Package everything
    result = {
        "success": True,
        "location": {
            "lat": lat,
            "lng": lng,
            "display_name": addr.get("display_name", ""),
            "address": {
                "street": addr.get("street", ""),
                "city": addr.get("city", ""),
                "state": state_code,
                "zip": zip_code,
            },
        },
        "demographics": {
            "population": demo.get("population", "N/A"),
            "median_age": demo.get("median_age", "N/A"),
            "median_income": f"${demo.get('median_income', 0):,}",
            "median_home_value": f"${demo.get('home_value', 0):,}",
            "top_occupations": demo.get("top_occupations", []),
        },
        "identity": {
            "full_name": profile.get("full_name", ""),
            "first_name": profile.get("first_name", ""),
            "last_name": profile.get("last_name", ""),
            "age": profile.get("age", 0),
            "dob": profile.get("dob", ""),
            "ssn": profile.get("ssn", ""),
            "phone": profile.get("phone", ""),
            "email": profile.get("email", ""),
            "address": {
                "street": profile.get("address", {}).get("street", addr.get("street", "")),
                "city": profile.get("address", {}).get("city", addr.get("city", "")),
                "state": profile.get("address", {}).get("state", state_code),
                "zip": profile.get("address", {}).get("zip", zip_code),
            },
        },
        "employment": {
            "occupation": profile.get("occupation", ""),
            "company": profile.get("company", ""),
            "industry": profile.get("industry", ""),
            "income": profile.get("income", 0),
            "income_formatted": profile.get("income_formatted", ""),
            "education": profile.get("education", ""),
        },
        "financial": {
            "credit_score": financial.get("credit_score", profile.get("credit_score", 0)),
            "credit_cards": financial.get("credit_cards", []),
            "bank_accounts": financial.get("bank_accounts", []),
        },
        "property": properties[0] if properties else None,
        "residents": residents,
    }
    
    return result
