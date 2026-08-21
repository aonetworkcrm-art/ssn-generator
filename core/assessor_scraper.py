"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  🏛️ COUNTY ASSESSOR SCRAPER — Public Property Records                      ║
║                                                                             ║
║  Extrae DATOS REALES de dueños de propiedades desde sitios web de          ║
║  assessors de condados de EE.UU.                                           ║
║                                                                             ║
║  Fuentes:                                                                   ║
║    1. QPublic (Schneider Corp) — usado por cientos de condados             ║
║    2. County-specific assessor portals                                     ║
║    3. State-wide property databases                                        ║
║                                                                             ║
║  Los datos de propiedad son PÚBLICOS (registros gubernamentales).           ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import json
import re
import time
import random
from urllib.request import urlopen, Request
from urllib.parse import quote, urlencode
from typing import Optional, List, Dict
from html.parser import HTMLParser

# ─── County State Mapping (lat/lng → county) ───────────────────────────────
# Simplified mapping of major US cities/counties by coordinates
# In production, use a proper reverse geocoder for county detection

MAJOR_COUNTIES = {
    # State: [(lat_range, lng_range, county, state_code, assessor_url_pattern)]
    "CA": [
        {"name": "Los Angeles County", "pattern": "qpublic", "state": "CA", "url_key": "lacounty"},
        {"name": "Orange County", "pattern": "qpublic", "state": "CA", "url_key": "orangecounty"},
        {"name": "San Diego County", "pattern": "qpublic", "state": "CA", "url_key": "sandiegocounty"},
        {"name": "Santa Clara County", "pattern": "direct", "state": "CA", "url_key": "sccgov"},
        {"name": "Alameda County", "pattern": "qpublic", "state": "CA", "url_key": "alameda"},
        {"name": "Sacramento County", "pattern": "qpublic", "state": "CA", "url_key": "sacramento"},
        {"name": "Riverside County", "pattern": "qpublic", "state": "CA", "url_key": "riverside"},
        {"name": "San Bernardino County", "pattern": "qpublic", "state": "CA", "url_key": "sanbernardino"},
        {"name": "San Francisco County", "pattern": "direct", "state": "CA", "url_key": "sfgov"},
        {"name": "Fresno County", "pattern": "qpublic", "state": "CA", "url_key": "fresno"},
    ],
    "NY": [
        {"name": "New York County (Manhattan)", "pattern": "direct", "state": "NY", "url_key": "nyc"},
        {"name": "Kings County (Brooklyn)", "pattern": "direct", "state": "NY", "url_key": "nyc"},
        {"name": "Queens County", "pattern": "direct", "state": "NY", "url_key": "nyc"},
        {"name": "Bronx County", "pattern": "direct", "state": "NY", "url_key": "nyc"},
        {"name": "Richmond County (Staten Island)", "pattern": "direct", "state": "NY", "url_key": "nyc"},
        {"name": "Nassau County", "pattern": "direct", "state": "NY", "url_key": "nassau"},
        {"name": "Suffolk County", "pattern": "direct", "state": "NY", "url_key": "suffolk"},
        {"name": "Westchester County", "pattern": "direct", "state": "NY", "url_key": "westchester"},
    ],
    "TX": [
        {"name": "Harris County", "pattern": "direct", "state": "TX", "url_key": "hcad"},
        {"name": "Dallas County", "pattern": "direct", "state": "TX", "url_key": "dallascad"},
        {"name": "Tarrant County", "pattern": "qpublic", "state": "TX", "url_key": "tarrant"},
        {"name": "Bexar County", "pattern": "direct", "state": "TX", "url_key": "bcad"},
        {"name": "Travis County", "pattern": "direct", "state": "TX", "url_key": "traviscad"},
        {"name": "Collin County", "pattern": "direct", "state": "TX", "url_key": "collincad"},
    ],
    "FL": [
        {"name": "Miami-Dade County", "pattern": "direct", "state": "FL", "url_key": "miamidade"},
        {"name": "Broward County", "pattern": "direct", "state": "FL", "url_key": "broward"},
        {"name": "Palm Beach County", "pattern": "direct", "state": "FL", "url_key": "palmbeach"},
        {"name": "Hillsborough County", "pattern": "direct", "state": "FL", "url_key": "hillsborough"},
        {"name": "Orange County", "pattern": "direct", "state": "FL", "url_key": "ocpafl"},
    ],
    "IL": [
        {"name": "Cook County", "pattern": "direct", "state": "IL", "url_key": "cookcounty"},
    ],
    "PA": [
        {"name": "Philadelphia County", "pattern": "direct", "state": "PA", "url_key": "philadelphia"},
        {"name": "Allegheny County", "pattern": "direct", "state": "PA", "url_key": "allegheny"},
    ],
    "MI": [
        {"name": "Wayne County", "pattern": "direct", "state": "MI", "url_key": "wayne"},
        {"name": "Oakland County", "pattern": "direct", "state": "MI", "url_key": "oakland"},
    ],
    "GA": [
        {"name": "Fulton County", "pattern": "qpublic", "state": "GA", "url_key": "fulton"},
        {"name": "Gwinnett County", "pattern": "direct", "state": "GA", "url_key": "gwinnett"},
    ],
    "WA": [
        {"name": "King County", "pattern": "direct", "state": "WA", "url_key": "kingcounty"},
    ],
    "AZ": [
        {"name": "Maricopa County", "pattern": "direct", "state": "AZ", "url_key": "maricopa"},
    ],
    "MA": [
        {"name": "Suffolk County", "pattern": "direct", "state": "MA", "url_key": "suffolkma"},
    ],
    "NJ": [
        {"name": "Essex County", "pattern": "direct", "state": "NJ", "url_key": "essex"},
        {"name": "Bergen County", "pattern": "direct", "state": "NJ", "url_key": "bergen"},
    ],
}


def detect_county(state_code: str, city: str = "") -> Optional[dict]:
    """
    Detect which county a location is in based on state and city.

    Args:
        state_code: Two-letter state code
        city: City name (optional, helps narrow down)

    Returns:
        County info dict or None
    """
    counties = MAJOR_COUNTIES.get(state_code.upper(), [])
    if not counties:
        return None

    if city:
        city_lower = city.lower()
        # Try to match city to county
        for c in counties:
            if city_lower in c["name"].lower():
                return c

    # Return first county as default
    return counties[0]


def scrape_qpublic_county(county_key: str, street: str, city: str, state: str, zip_code: str) -> List[dict]:
    """
    Scrape property records from a QPublic-based county assessor.

    QPublic URL format:
    https://qpublic.schneidercorp.com/Application.aspx?AppID={county_key}&Layer=PAR&PageType=SEARCHRESULTS&SearchType=QUICK&SearchTerm={address}

    Args:
        county_key: County key for QPublic URL
        street: Street address
        city: City name
        state: State code
        zip_code: ZIP code

    Returns:
        List of property records with owner names
    """
    # Simplified search term (use first part of street)
    search_term = quote(street.split(",")[0].strip()[:30])

    urls_to_try = [
        f"https://qpublic.schneidercorp.com/Application.aspx?AppID={county_key}&Layer=PAR&PageType=SEARCHRESULTS&SearchType=QUICK&SearchTerm={search_term}",
        f"https://qpublic5.qpublic.net/{county_key}/search.php?searchType=quick&searchTerm={search_term}",
    ]

    results = []
    for url in urls_to_try:
        try:
            req = Request(url)
            req.add_header("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            req.add_header("Accept", "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8")

            time.sleep(random.uniform(1.0, 2.0))
            resp = urlopen(req, timeout=15)
            html = resp.read().decode("utf-8", errors="replace")

            # Try to extract owner name from HTML
            owners = _extract_owners_from_html(html, street)
            if owners:
                results.extend(owners)
                break  # Found results, stop trying

        except Exception as e:
            continue

    return results


def _extract_owners_from_html(html: str, search_address: str) -> List[dict]:
    """
    Extract owner names and property details from assessor HTML.

    This is a best-effort parser that looks for common patterns in
    county assessor HTML output. Each county has different HTML structure,
    so this uses multiple regex patterns.

    Args:
        html: HTML content from assessor page
        search_address: The address we're looking for

    Returns:
        List of dicts with owner info
    """
    owners = []
    search_lower = search_address.lower()

    # Pattern 1: Look for table rows with owner name + property address
    # Common QPublic format: <td>Owner Name</td><td>Property Address</td>

    # Look for "Owner Name" or "Taxpayer" patterns
    owner_name = None
    property_address = None

    # Try to find owner in common HTML patterns
    patterns = [
        # Pattern: <td>OWNER NAME:</td><td>John Doe</td>
        r'OWNER[:\s]*NAME[:\s]*<[^>]*>[^<]*<[^>]*>\s*([A-Za-z\s\.,\-]+?)\s*(?:<|&)',
        # Pattern: <th>Owner</th><td>John Doe</td>
        r'<t[dh][^>]*>\s*Owner\s*</t[dh]>\s*<t[dh][^>]*>\s*([A-Za-z\s\.,\-]+?)\s*<',
        # Pattern: <div class="owner-name">John Doe</div>
        r'class="[^"]*owner[^"]*"[^>]*>\s*([A-Za-z\s\.,\-]{3,50}?)\s*<',
        # Pattern: <span id="...OwnerName...">John Doe</span>
        r'OwnerName[^>]*>\s*([A-Za-z\s\.,\-]{3,50}?)\s*<',
    ]

    for pattern in patterns:
        match = re.search(pattern, html, re.IGNORECASE)
        if match:
            name = match.group(1).strip()
            if len(name.split()) >= 2:  # Must have at least first + last
                owner_name = name
                break

    # Try to find property address
    addr_patterns = [
        r'PROPERTY[:\s]*ADDRESS[:\s]*<[^>]*>[^<]*<[^>]*>\s*([A-Za-z0-9\s\.,#\-]+?)\s*(?:<|&)',
        r'<t[dh][^>]*>\s*(?:Property|Location|Site)\s*Address\s*</t[dh]>\s*<t[dh][^>]*>\s*([A-Za-z0-9\s\.,#\-]+?)\s*<',
        r'class="[^"]*address[^"]*"[^>]*>\s*([A-Za-z0-9\s\.,#\-]{5,80}?)\s*<',
    ]

    for pattern in addr_patterns:
        match = re.search(pattern, html, re.IGNORECASE)
        if match:
            addr = match.group(1).strip()
            # Check if it matches our search
            if any(word in addr.lower() for word in search_lower.split()):
                property_address = addr
                break

    if owner_name:
        # Also try to find additional details
        assessed_value = None
        av_match = re.search(r'(?:Assessed|Market|Appraised)\s*Value[^$]*\$?([0-9,]+)', html, re.IGNORECASE)
        if av_match:
            assessed_value = av_match.group(1)

        parcel_id = None
        pid_match = re.search(r'(?:Parcel|PIN|APN|Parcel\s*#)[^0-9]*(\d{3,15})', html, re.IGNORECASE)
        if pid_match:
            parcel_id = pid_match.group(1)

        owners.append({
            "owner_name": owner_name,
            "property_address": property_address or search_address,
            "assessed_value": assessed_value,
            "parcel_id": parcel_id,
            "source": "qpublic",
            "confidence": "medium" if property_address else "low",
        })

    return owners


def search_by_address(street: str, city: str, state_code: str, zip_code: str) -> List[dict]:
    """
    Search for property owner at a specific address across multiple data sources.

    Args:
        street: Street address
        city: City
        state_code: Two-letter state code
        zip_code: ZIP code

    Returns:
        List of property records with owner names
    """
    results = []

    # Step 1: Try county-specific sources
    county = detect_county(state_code, city)
    if county:
        if county["pattern"] == "qpublic":
            county_results = scrape_qpublic_county(
                county["url_key"], street, city, state_code, zip_code
            )
            results.extend(county_results)

        elif county["pattern"] == "direct":
            # Try direct county assessor API/URL
            direct_results = scrape_direct_county(county, street, city, state_code, zip_code)
            results.extend(direct_results)

    # Step 2: Try generic state-wide search
    if not results:
        generic_results = scrape_generic_assessor(street, city, state_code, zip_code)
        results.extend(generic_results)

    return results


def scrape_direct_county(county_info: dict, street: str, city: str, state: str, zip_code: str) -> List[dict]:
    """
    Scrape from a county with direct URL pattern (non-QPublic).

    Args:
        county_info: County info dict
        street: Street address
        city: City
        state: State code
        zip_code: ZIP code

    Returns:
        List of owner records
    """
    url_key = county_info["url_key"]
    search_street = quote(street.split(",")[0].strip()[:30])

    # Known county assessor URL patterns
    known_urls = {
        "hcad": f"https://www.hcad.org/records/?address={search_street}",
        "dallascad": f"https://www.dallascad.org/Search.aspx?searchType=address&searchValue={search_street}",
        "maricopa": f"https://mcassessor.maricopa.gov/search/?q={search_street}",
        "kingcounty": f"https://blue.kingcounty.com/assessor/eSearch/search.aspx?searchValue={search_street}",
        "nyc": f"https://a836-acris.nyc.gov/CP/",  # NYC ACRIS
        "sccgov": f"https://www.sccassessor.org/Search?q={search_street}",
        "sfgov": f"https://propertysearch.sfassessor.org/AddressSearch.aspx?text={search_street}",
    }

    url = known_urls.get(url_key)
    if not url:
        return []

    try:
        req = Request(url)
        req.add_header("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        time.sleep(random.uniform(1.0, 2.0))
        resp = urlopen(req, timeout=15)
        html = resp.read().decode("utf-8", errors="replace")

        owners = _extract_owners_from_html(html, street)
        for o in owners:
            o["source"] = f"direct_{url_key}"
        return owners

    except Exception as e:
        return []


def scrape_generic_assessor(street: str, city: str, state: str, zip_code: str) -> List[dict]:
    """
    Try generic search patterns for assessor data.

    Tries common state/county assessor URL patterns.

    Args:
        street: Street address
        city: City
        state: State code
        zip_code: ZIP code

    Returns:
        List of owner records
    """
    results = []
    encoded_street = quote(street.split(",")[0].strip()[:25])

    # Try state-wide property search URLs
    generic_urls = [
        # Some states have state-wide search
        f"https://propertysearch.{state.lower()}assessor.com/search?q={encoded_street}",
        f"https://{state.lower()}.propertyrecords.com/search?address={encoded_street}",
    ]

    for url in generic_urls:
        try:
            req = Request(url)
            req.add_header("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
            time.sleep(random.uniform(1.5, 3.0))
            resp = urlopen(req, timeout=10)
            html = resp.read().decode("utf-8", errors="replace")

            owners = _extract_owners_from_html(html, street)
            if owners:
                results.extend(owners)
                break
        except Exception:
            continue

    return results


def format_owner_result(owner_data: dict) -> dict:
    """
    Format a raw owner result into a standardized person record.

    Args:
        owner_data: Raw owner dict from scraping

    Returns:
        Standardized person record
    """
    name = owner_data.get("owner_name", "")
    address = owner_data.get("property_address", "")

    # Parse name
    parts = name.strip().split()
    first_name = parts[0] if parts else ""
    last_name = parts[-1] if len(parts) > 1 else ""

    return {
        "full_name": name,
        "first_name": first_name,
        "last_name": last_name,
        "address_raw": address,
        "assessed_value": owner_data.get("assessed_value"),
        "parcel_id": owner_data.get("parcel_id"),
        "source": owner_data.get("source", "unknown"),
        "confidence": owner_data.get("confidence", "low"),
        "data_type": "property_owner",
        "record_type": "assessor",
    }
