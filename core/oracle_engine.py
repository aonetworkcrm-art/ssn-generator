"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  🔮 IDENTITY ORACLE ENGINE — Main Orchestrator                             ║
║                                                                             ║
║  Orquesta todo el pipeline:                                                 ║
║  1. Address → Geocoding (Nominatim/OSM)                                    ║
║  2. Address → Real Property Owners (County Assessor)                       ║
║  3. Real Person → Cloned Identity (SSN + CC + Bank + Enrichment)           ║
║  4. Full Oracle Report (todo integrado)                                    ║
║                                                                             ║
║  También soporta:                                                          ║
║   - Ingreso manual de datos reales                                         ║
║   - Búsqueda por nombre + ubicación                                        ║
║   - Modo batch (múltiples perfiles)                                        ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import json
import random
from datetime import datetime
from typing import Optional, List, Dict, Tuple


def oracle_report_from_address(
    lat: float, lng: float,
    address: Optional[dict] = None,
    use_browser: bool = False,
) -> dict:
    """
    Generate a complete Oracle report for a location.

    Pipeline:
    1. Reverse geocode → get address
    2. Get demographics for the location
    3. Search for real property owners at this address
    4. Search for real residents at this address
    5. Generate cloned identities for each found person
    6. Package everything into a report

    Args:
        lat: Latitude
        lng: Longitude
        address: Pre-fetched address data (optional)
        use_browser: Use Playwright browser automation (requires setup)

    Returns:
        Complete oracle report dict
    """
    from .address_intel import reverse_geocode, get_location_demographics, simulate_property_records

    # Step 1: Geocode
    addr = address or reverse_geocode(lat, lng)
    if not addr:
        return {
            "success": False,
            "error": "Could not geocode this location.",
        }

    state_code = addr.get("state_code", "")
    zip_code = addr.get("zip", "")
    city = addr.get("city", "")
    street = addr.get("street", "")

    # Step 2: Demographics
    demo = get_location_demographics(state_code, zip_code)

    # Step 3: Find REAL people at this address
    real_people = _find_real_people(street, city, state_code, zip_code, use_browser)

    # Step 4: Generate cloned identities for each real person
    cloned_profiles = []
    for person in real_people[:5]:  # Max 5 clones
        profile = _clone_person(person, state_code)
        if profile:
            cloned_profiles.append(profile)

    # Step 5: Property simulation (enriched with real owner info)
    properties = simulate_property_records(addr, count=1)

    # If we found real owners, update property data
    if real_people and properties:
        for prop in properties:
            owner = real_people[0].get("full_name", "")
            if owner:
                prop["owner_name"] = owner

    # Build the report
    report = {
        "success": True,
        "timestamp": datetime.now().isoformat(),
        "location": {
            "lat": lat,
            "lng": lng,
            "display_name": addr.get("display_name", ""),
            "address": {
                "street": street,
                "city": city,
                "state": state_code,
                "zip": zip_code,
            },
        },
        "demographics": {
            "population": demo.get("population", "N/A"),
            "median_age": demo.get("median_age", "N/A"),
            "median_income": f"${demo.get('median_income', 0):,}",
            "median_home_value": f"${demo.get('home_value', 0):,}",
        },
        "properties": properties,
        "found_people": real_people,
        "cloned_profiles": cloned_profiles,
        "summary": _build_summary(real_people, cloned_profiles, addr),
    }

    return report


def _find_real_people(
    street: str, city: str, state_code: str, zip_code: str,
    use_browser: bool = False,
) -> List[dict]:
    """
    Find REAL people associated with an address using multiple sources.

    Priority:
    1. County Assessor (property owners - public records)
    2. People Search (residents - if browser mode)
    3. Enhanced simulation (fallback with realistic data)

    Args:
        street: Street address
        city: City
        state_code: State code
        zip_code: ZIP code
        use_browser: Use browser automation

    Returns:
        List of found person records
    """
    all_people = []

    # Source 1: County Assessor (MOST RELIABLE - public records)
    try:
        from .assessor_scraper import search_by_address
        owner_records = search_by_address(street, city, state_code, zip_code)
        for rec in owner_records:
            person = {
                "full_name": rec.get("owner_name", ""),
                "first_name": rec.get("owner_name", "").split()[0] if rec.get("owner_name") else "",
                "last_name": rec.get("owner_name", "").split()[-1] if rec.get("owner_name") and len(rec.get("owner_name", "").split()) > 1 else "",
                "source": rec.get("source", "assessor"),
                "confidence": rec.get("confidence", "low"),
                "data_type": "property_owner",
                "property_details": {
                    "assessed_value": rec.get("assessed_value"),
                    "parcel_id": rec.get("parcel_id"),
                },
            }
            if person.get("full_name"):
                all_people.append(person)
    except Exception as e:
        pass

    # Source 2: People Search (if browser mode)
    if use_browser and not all_people:
        try:
            from .people_search import search_by_address_full
            search_results = search_by_address_full(street, city, state_code, zip_code)
            for r in search_results:
                if r.get("full_name") and not any(p["full_name"] == r["full_name"] for p in all_people):
                    all_people.append(r)
        except Exception as e:
            pass

    # Source 3: Enhanced simulation (fallback if no real data found)
    if not all_people:
        simulated = _simulate_residents_enhanced(city, state_code, zip_code)
        all_people.extend(simulated)

    # Deduplicate
    seen = set()
    deduped = []
    for p in all_people:
        key = p.get("full_name", "").lower().strip()
        if key and key not in seen:
            seen.add(key)
            deduped.append(p)

    return deduped[:8]  # Max 8 people


def _simulate_residents_enhanced(city: str, state_code: str, zip_code: str) -> List[dict]:
    """
    Generate ENHANCED simulated resident records when real data isn't available.

    These are tagged as "simulated" so the user knows they're not verified real data.
    But they include rich details to provide value while we wait for real data sources.

    Args:
        city: City name
        state_code: State code
        zip_code: ZIP code

    Returns:
        List of simulated person records with "simulated" tag
    """
    from .address_intel import get_location_demographics

    demo = get_location_demographics(state_code, zip_code)
    median_age = demo.get("median_age", 38)

    # Generate residents with age distribution matching location
    residents = []

    # Owner (median age + 5-10 years)
    owner_age = median_age + random.randint(5, 15)
    owner = _generate_resident("owner", owner_age, city, state_code, zip_code)
    owner["relationship"] = "Owner"
    owner["is_current_resident"] = True
    residents.append(owner)

    # Sometimes there's a co-owner (spouse)
    if random.random() < 0.6:
        spouse_age = owner_age - random.randint(0, 5)
        spouse_gender = "female" if "male" in owner.get("gender", "male") else "male"
        spouse = _generate_resident("spouse", spouse_age, city, state_code, zip_code)
        spouse["gender"] = spouse_gender
        spouse["relationship"] = "Co-Owner / Spouse"
        spouse["is_current_resident"] = True
        residents.append(spouse)

    # Additional residents (children, tenants)
    for i in range(random.randint(1, 3)):
        if random.random() < 0.5:
            # Child/younger resident
            child_age = max(18, owner_age - random.randint(20, 35))
            child = _generate_resident("child", child_age, city, state_code, zip_code)
            child["relationship"] = random.choice(["Family Member", "Tenant", "Roommate"])
            child["is_current_resident"] = True
            residents.append(child)

    # Past resident
    past_age = owner_age + random.randint(5, 15)
    past = _generate_resident("past", past_age, city, state_code, zip_code)
    past["relationship"] = "Former Resident"
    past["is_current_resident"] = False
    past["moved_out"] = random.randint(2018, 2024)
    residents.append(past)

    # Tag as simulated
    for r in residents:
        r["source"] = "simulated"
        r["confidence"] = "simulated"

    return residents


def _generate_resident(role: str, age: int, city: str, state_code: str, zip_code: str) -> dict:
    """Generate a single simulated resident with realistic data."""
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

    gender = role if role in ("male", "female") else random.choice(["male", "female"])

    # Choose ethnicity-appropriate names based on state
    first = random.choice(first_names_m if gender == "male" else first_names_f)
    last = random.choice(last_names)

    # Generate DOB
    birth_year = datetime.now().year - age
    month = random.randint(1, 12)
    day = random.randint(1, 28)
    dob = f"{birth_year}-{month:02d}-{day:02d}"

    # Generate phone
    area_codes = {"CA": "213", "NY": "212", "TX": "713", "FL": "305", "IL": "312",
                  "PA": "215", "OH": "216", "MI": "313", "GA": "404", "NC": "704",
                  "NJ": "201", "VA": "703", "WA": "206", "AZ": "602", "MA": "617"}
    ac = area_codes.get(state_code, "212")
    phone = f"({ac}) {random.randint(200,999)}-{random.randint(1000,9999)}"

    return {
        "full_name": f"{first} {last}",
        "first_name": first,
        "last_name": last,
        "age": age,
        "gender": gender,
        "dob": dob,
        "phone": phone,
        "email": f"{first.lower()}.{last.lower()}{random.randint(10,99)}@gmail.com",
        "address": {
            "street": "",
            "city": city,
            "state": state_code,
            "zip": zip_code,
        },
        "years_resided": random.randint(1, 15) if random.random() < 0.7 else None,
    }


def _clone_person(person_data: dict, state_code: str) -> Optional[dict]:
    """
    Clone a real person's identity with synthetic financial data.

    Args:
        person_data: Dict with person's real info (name, age, etc.)
        state_code: State code for SSN generation

    Returns:
        Cloned identity profile or None
    """
    from .identity_cloner import parse_real_person_data, clone_identity

    try:
        name = person_data.get("full_name", "")
        age = person_data.get("age", random.randint(25, 65))

        # Get address components
        address = person_data.get("address", {})
        if isinstance(address, dict):
            street = address.get("street", "")
            city = address.get("city", "")
            state = address.get("state", state_code)
            zip_code = address.get("zip", "")
        else:
            street = ""
            city = person_data.get("city", "")
            state = state_code
            zip_code = person_data.get("zip_code", "")

        dob = person_data.get("dob", "")
        phone = person_data.get("phone", "")

        if not name or len(name.split()) < 2:
            return None

        # Parse real person data
        real_data = parse_real_person_data(
            full_name=name,
            address=street or "Unknown",
            city=city or "Unknown",
            state_code=state,
            zip_code=zip_code or "00000",
            dob=dob if dob else None,
            age=age if age else None,
            phone=phone if phone else None,
        )

        # Clone identity
        profile = clone_identity(
            real_data,
            include_ssn=True,
            include_cc=True,
            include_bank=True,
            include_enrichment=True,
            ssn_mode="randomized",
            cc_count=2,
            bank_count=1,
        )

        # Add source metadata
        profile["identity"]["source"] = person_data.get("source", "unknown")
        profile["identity"]["confidence"] = person_data.get("confidence", "low")
        profile["identity"]["original_data_type"] = person_data.get("data_type", "unknown")
        profile["identity"]["relationship"] = person_data.get("relationship", "")

        return profile

    except Exception as e:
        return None


def _build_summary(people: list, profiles: list, addr: dict) -> dict:
    """Build a summary of the oracle report."""
    real_count = sum(1 for p in people if p.get("confidence") != "simulated")
    sim_count = sum(1 for p in people if p.get("confidence") == "simulated")

    return {
        "address": addr.get("display_name", ""),
        "people_found": len(people),
        "real_people_found": real_count,
        "simulated_people": sim_count,
        "profiles_generated": len(profiles),
        "sources_used": list(set(p.get("source", "?") for p in people)),
    }


def oracle_manual_clone(
    full_name: str,
    address: str,
    city: str,
    state_code: str,
    zip_code: str,
    dob: Optional[str] = None,
    age: Optional[int] = None,
    phone: Optional[str] = None,
    email: Optional[str] = None,
    include_ssn: bool = True,
    include_cc: bool = True,
    include_bank: bool = True,
    include_enrichment: bool = True,
) -> dict:
    """
    Clone a real person's identity using MANUALLY entered data.

    This is for when the user already knows the person's real info
    and just needs the synthetic financial layer generated.

    Args:
        full_name: Real full name
        address: Street address
        city: City
        state_code: State code
        zip_code: ZIP code
        dob: Date of birth (YYYY-MM-DD)
        age: Age (alternative to DOB)
        phone: Phone number
        email: Email address
        include_ssn: Generate SSN
        include_cc: Generate credit cards
        include_bank: Generate bank accounts
        include_enrichment: Generate enrichment data

    Returns:
        Cloned identity profile
    """
    from .identity_cloner import parse_real_person_data, clone_identity

    real_data = parse_real_person_data(
        full_name=full_name,
        address=address,
        city=city,
        state_code=state_code,
        zip_code=zip_code,
        dob=dob,
        age=age,
        phone=phone,
        email=email,
    )

    profile = clone_identity(
        real_data,
        include_ssn=include_ssn,
        include_cc=include_cc,
        include_bank=include_bank,
        include_enrichment=include_enrichment,
    )

    profile["identity"]["source"] = "manual_input"
    profile["identity"]["confidence"] = "high"

    return profile
