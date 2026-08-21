"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  🧬 PATTERN ENGINE — Demographic Pattern Analysis & Profile Matching       ║
║                                                                             ║
║  Analiza patrones demograficos reales para generar sinteticos mas          ║
║  realistas. Basado en distribuciones del US Census Bureau.                 ║
║                                                                             ║
║  Componentes:                                                              ║
║  - Distribuciones de edad por estado                                       ║
║  - Patrones de nombres por estado/region                                   ║
║  - Distribuciones de ingresos por estado                                   ║
║  - Closest-match SSN analyzer                                              ║
║  - Demographic coherence scorer                                            ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import random
import math
from typing import Optional, List, Dict, Any


# ─── AGE DISTRIBUTIONS BY STATE (simplified census-based patterns) ────────
# [0-17, 18-24, 25-34, 35-44, 45-54, 55-64, 65+]
# Based on US Census Bureau public data patterns
STATE_AGE_DISTRIBUTIONS = {
    "CA": {"label": "California", "median_age": 37, "distribution": [22, 10, 15, 13, 12, 11, 17]},
    "TX": {"label": "Texas", "median_age": 35, "distribution": [25, 10, 15, 13, 12, 10, 15]},
    "NY": {"label": "New York", "median_age": 39, "distribution": [21, 9, 14, 13, 12, 12, 19]},
    "FL": {"label": "Florida", "median_age": 43, "distribution": [19, 8, 12, 12, 12, 13, 24]},
    "IL": {"label": "Illinois", "median_age": 38, "distribution": [23, 9, 14, 13, 12, 11, 18]},
    "PA": {"label": "Pennsylvania", "median_age": 41, "distribution": [21, 9, 13, 12, 12, 12, 21]},
    "OH": {"label": "Ohio", "median_age": 39, "distribution": [22, 9, 13, 12, 12, 12, 20]},
    "GA": {"label": "Georgia", "median_age": 37, "distribution": [24, 10, 14, 13, 12, 10, 17]},
    "NC": {"label": "North Carolina", "median_age": 39, "distribution": [22, 9, 13, 13, 13, 11, 19]},
    "MI": {"label": "Michigan", "median_age": 40, "distribution": [22, 9, 13, 12, 12, 12, 20]},
    "NJ": {"label": "New Jersey", "median_age": 40, "distribution": [22, 8, 13, 13, 13, 12, 19]},
    "VA": {"label": "Virginia", "median_age": 38, "distribution": [22, 10, 14, 13, 13, 11, 17]},
    "WA": {"label": "Washington", "median_age": 38, "distribution": [22, 9, 15, 13, 12, 11, 18]},
    "AZ": {"label": "Arizona", "median_age": 38, "distribution": [23, 9, 13, 12, 12, 11, 20]},
    "MA": {"label": "Massachusetts", "median_age": 40, "distribution": [20, 11, 15, 12, 12, 12, 18]},
    "TN": {"label": "Tennessee", "median_age": 39, "distribution": [22, 9, 13, 12, 12, 11, 21]},
    "IN": {"label": "Indiana", "median_age": 38, "distribution": [23, 9, 13, 12, 12, 11, 20]},
    "MO": {"label": "Missouri", "median_age": 39, "distribution": [22, 9, 13, 12, 12, 12, 20]},
    "MD": {"label": "Maryland", "median_age": 39, "distribution": [22, 9, 14, 13, 13, 11, 18]},
    "WI": {"label": "Wisconsin", "median_age": 40, "distribution": [22, 9, 13, 12, 12, 12, 20]},
    "CO": {"label": "Colorado", "median_age": 37, "distribution": [22, 10, 16, 14, 12, 10, 16]},
    "MN": {"label": "Minnesota", "median_age": 38, "distribution": [23, 9, 14, 13, 12, 11, 18]},
    "SC": {"label": "South Carolina", "median_age": 40, "distribution": [21, 9, 12, 12, 13, 12, 21]},
    "AL": {"label": "Alabama", "median_age": 39, "distribution": [22, 9, 12, 12, 12, 12, 21]},
    "LA": {"label": "Louisiana", "median_age": 38, "distribution": [23, 10, 13, 12, 12, 11, 19]},
    "KY": {"label": "Kentucky", "median_age": 39, "distribution": [22, 9, 12, 12, 12, 12, 21]},
    "OR": {"label": "Oregon", "median_age": 40, "distribution": [21, 8, 14, 13, 12, 12, 20]},
    "OK": {"label": "Oklahoma", "median_age": 37, "distribution": [23, 10, 13, 12, 11, 11, 20]},
    "CT": {"label": "Connecticut", "median_age": 41, "distribution": [21, 8, 13, 12, 13, 13, 20]},
    "UT": {"label": "Utah", "median_age": 31, "distribution": [28, 12, 15, 12, 10, 9, 14]},
    "IA": {"label": "Iowa", "median_age": 39, "distribution": [22, 9, 12, 11, 12, 12, 22]},
    "NV": {"label": "Nevada", "median_age": 38, "distribution": [23, 8, 14, 13, 12, 11, 19]},
    "KS": {"label": "Kansas", "median_age": 37, "distribution": [23, 10, 13, 12, 11, 11, 20]},
    "AR": {"label": "Arkansas", "median_age": 38, "distribution": [23, 9, 12, 12, 12, 12, 20]},
    "MS": {"label": "Mississippi", "median_age": 38, "distribution": [23, 10, 12, 12, 11, 11, 21]},
    "NE": {"label": "Nebraska", "median_age": 37, "distribution": [23, 10, 13, 12, 11, 11, 20]},
    "NM": {"label": "New Mexico", "median_age": 38, "distribution": [23, 9, 13, 12, 11, 11, 21]},
    "WV": {"label": "West Virginia", "median_age": 43, "distribution": [20, 8, 11, 11, 12, 14, 24]},
    "ID": {"label": "Idaho", "median_age": 37, "distribution": [24, 9, 13, 12, 11, 11, 20]},
    "NH": {"label": "New Hampshire", "median_age": 43, "distribution": [19, 8, 12, 12, 13, 14, 22]},
    "ME": {"label": "Maine", "median_age": 45, "distribution": [18, 7, 11, 11, 13, 14, 26]},
    "RI": {"label": "Rhode Island", "median_age": 40, "distribution": [20, 10, 13, 12, 12, 12, 21]},
    "MT": {"label": "Montana", "median_age": 40, "distribution": [21, 9, 12, 11, 12, 13, 22]},
    "DE": {"label": "Delaware", "median_age": 41, "distribution": [21, 8, 13, 12, 13, 12, 21]},
    "SD": {"label": "South Dakota", "median_age": 38, "distribution": [23, 9, 13, 11, 11, 12, 21]},
    "ND": {"label": "North Dakota", "median_age": 35, "distribution": [23, 12, 14, 11, 11, 11, 18]},
    "AK": {"label": "Alaska", "median_age": 35, "distribution": [24, 10, 15, 13, 12, 11, 15]},
    "VT": {"label": "Vermont", "median_age": 43, "distribution": [19, 8, 12, 11, 12, 14, 24]},
    "WY": {"label": "Wyoming", "median_age": 39, "distribution": [22, 9, 12, 11, 12, 12, 22]},
    "HI": {"label": "Hawaii", "median_age": 41, "distribution": [20, 8, 13, 12, 12, 13, 22]},
    "DC": {"label": "District of Columbia", "median_age": 34, "distribution": [17, 10, 22, 15, 12, 9, 15]},
    
    # ── Territories ──
    "PR": {"label": "Puerto Rico", "median_age": 44, "distribution": [20, 10, 12, 12, 12, 13, 21]},
    "GU": {"label": "Guam", "median_age": 31, "distribution": [26, 11, 14, 12, 11, 10, 16]},
    "VI": {"label": "U.S. Virgin Islands", "median_age": 43, "distribution": [21, 9, 11, 11, 12, 13, 23]},
}

# ─── TOP SURNAMES BY STATE (simplified, based on census patterns) ─────────
STATE_TOP_NAMES = {
    "CA": ["Garcia", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Smith", "Wilson", "Lee", "Johnson"],
    "TX": ["Garcia", "Smith", "Rodriguez", "Martinez", "Johnson", "Hernandez", "Lopez", "Gonzalez", "Jones", "Brown"],
    "NY": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Patel", "Rodriguez", "Cohen", "Miller", "Davis"],
    "FL": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Rodriguez", "Martinez", "Miller", "Davis"],
    "IL": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Miller", "Garcia", "Davis", "Rodriguez", "Martinez"],
    "PA": ["Smith", "Miller", "Johnson", "Williams", "Brown", "Jones", "Davis", "Wilson", "Taylor", "Thomas"],
    "OH": ["Smith", "Miller", "Johnson", "Williams", "Brown", "Jones", "Davis", "Wilson", "Baker", "Moore"],
    "GA": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Davis", "Miller", "Wilson", "Anderson", "Taylor"],
    "NC": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Davis", "Miller", "Wilson", "Anderson", "Thomas"],
    "MI": ["Smith", "Johnson", "Williams", "Brown", "Miller", "Jones", "Davis", "Wilson", "Moore", "Taylor"],
    "NJ": ["Smith", "Patel", "Johnson", "Williams", "Brown", "Jones", "Miller", "Davis", "Wilson", "Shah"],
    "VA": ["Smith", "Johnson", "Williams", "Jones", "Brown", "Davis", "Miller", "Wilson", "Anderson", "Taylor"],
    "WA": ["Smith", "Johnson", "Anderson", "Williams", "Brown", "Miller", "Jones", "Garcia", "Davis", "Wilson"],
    "AZ": ["Smith", "Johnson", "Garcia", "Williams", "Martinez", "Rodriguez", "Brown", "Jones", "Miller", "Davis"],
    "MA": ["Smith", "Johnson", "Brown", "Williams", "Miller", "Jones", "Davis", "Wilson", "Anderson", "Sullivan"],
    "TN": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Davis", "Wilson", "Miller", "Anderson", "Taylor"],
    "IN": ["Smith", "Miller", "Johnson", "Williams", "Brown", "Jones", "Davis", "Wilson", "Moore", "Taylor"],
    "MO": ["Smith", "Johnson", "Williams", "Brown", "Miller", "Jones", "Davis", "Wilson", "Moore", "Anderson"],
    "MD": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Miller", "Davis", "Wilson", "Taylor", "Thomas"],
    "WI": ["Smith", "Johnson", "Miller", "Williams", "Brown", "Jones", "Davis", "Anderson", "Wilson", "Moore"],
    "CO": ["Smith", "Johnson", "Williams", "Miller", "Garcia", "Brown", "Jones", "Davis", "Martinez", "Wilson"],
    "MN": ["Johnson", "Anderson", "Smith", "Nelson", "Peterson", "Miller", "Johnson", "Olson", "Williams", "Brown"],
    "SC": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Davis", "Miller", "Wilson", "Anderson", "Moore"],
    "AL": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Davis", "Miller", "Wilson", "Anderson", "Thomas"],
    "LA": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Wilson", "Thomas"],
    "KY": ["Smith", "Johnson", "Williams", "Miller", "Brown", "Jones", "Davis", "Wilson", "Thomas", "Taylor"],
    "OR": ["Smith", "Johnson", "Miller", "Williams", "Anderson", "Brown", "Jones", "Davis", "Wilson", "Taylor"],
    "OK": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Miller", "Davis", "Wilson", "Garcia", "Moore"],
    "CT": ["Smith", "Johnson", "Brown", "Miller", "Williams", "Jones", "Davis", "Patel", "Wilson", "Taylor"],
    "UT": ["Smith", "Johnson", "Miller", "Brown", "Williams", "Jones", "Davis", "Wilson", "Anderson", "Taylor"],
    "IA": ["Smith", "Johnson", "Miller", "Williams", "Brown", "Jones", "Anderson", "Davis", "Moore", "Nelson"],
    "NV": ["Smith", "Johnson", "Williams", "Garcia", "Jones", "Brown", "Miller", "Davis", "Martinez", "Wilson"],
    "KS": ["Smith", "Johnson", "Miller", "Williams", "Brown", "Jones", "Davis", "Wilson", "Moore", "Anderson"],
    "AR": ["Smith", "Johnson", "Williams", "Brown", "Jones", "Davis", "Miller", "Wilson", "Moore", "Taylor"],
    "MS": ["Smith", "Johnson", "Williams", "Jones", "Brown", "Davis", "Miller", "Wilson", "Anderson", "Thomas"],
    "NE": ["Smith", "Johnson", "Miller", "Williams", "Brown", "Jones", "Nelson", "Anderson", "Davis", "Wilson"],
    "NM": ["Garcia", "Martinez", "Rodriguez", "Smith", "Lopez", "Johnson", "Gonzalez", "Williams", "Brown", "Jones"],
    "WV": ["Smith", "Miller", "Johnson", "Williams", "Brown", "Jones", "Davis", "Wilson", "Moore", "Thomas"],
    "ID": ["Smith", "Johnson", "Miller", "Williams", "Anderson", "Brown", "Jones", "Davis", "Wilson", "Taylor"],
    "NH": ["Smith", "Johnson", "Brown", "Miller", "Williams", "Jones", "Davis", "Wilson", "Anderson", "Taylor"],
    "ME": ["Smith", "Johnson", "Brown", "Miller", "Williams", "Jones", "Davis", "Wilson", "Anderson", "Moore"],
    "RI": ["Smith", "Johnson", "Brown", "Miller", "Williams", "Jones", "Davis", "Souza", "Silva", "Wilson"],
    "MT": ["Smith", "Johnson", "Miller", "Anderson", "Williams", "Brown", "Jones", "Davis", "Nelson", "Wilson"],
    "DE": ["Smith", "Johnson", "Williams", "Brown", "Miller", "Jones", "Davis", "Wilson", "Moore", "Taylor"],
    "SD": ["Johnson", "Smith", "Anderson", "Miller", "Nelson", "Williams", "Brown", "Jones", "Peterson", "Davis"],
    "ND": ["Johnson", "Anderson", "Smith", "Olson", "Nelson", "Miller", "Peterson", "Williams", "Brown", "Hanson"],
    "AK": ["Smith", "Johnson", "Miller", "Williams", "Brown", "Jones", "Davis", "Wilson", "Moore", "Taylor"],
    "VT": ["Smith", "Johnson", "Brown", "Miller", "Williams", "Jones", "Davis", "Wilson", "Clark", "Taylor"],
    "WY": ["Smith", "Johnson", "Miller", "Brown", "Williams", "Anderson", "Jones", "Davis", "Wilson", "Moore"],
    "HI": ["Lee", "Wong", "Kim", "Smith", "Chang", "Yamamoto", "Johnson", "Tanaka", "Miller", "Suzuki"],
    "DC": ["Smith", "Williams", "Johnson", "Jones", "Brown", "Davis", "Miller", "Wilson", "Taylor", "Anderson"],
    
    # ── Territories ──
    "PR": ["Rivera", "Colón", "Santiago", "Torres", "Cruz", "Ortiz", "González", "Rodríguez", "Vázquez", "Maldonado"],
    "GU": ["Sanchez", "Cruz", "Mendiola", "Flores", "Santos", "Quitugua", "Leon Guerrero", "Torres", "Blas", "Aguon"],
    "VI": ["Smith", "Cruz", "Joseph", "Thomas", "Williams", "Brown", "Richards", "Hodge", "Ramos", "Francis"],
}

# ─── DEFAULT DISTRIBUTION (used for states not in our dataset) ────────────
_DEFAULT_AGE_DIST = {"median_age": 38, "distribution": [22, 9, 13, 12, 12, 12, 20]}
_DEFAULT_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Miller", "Davis", "Wilson", "Moore", "Taylor"]


# ─── PATTERN ANALYSIS FUNCTIONS ────────────────────────────────────────────

def get_state_profile(state_code: str) -> dict:
    """
    Get the demographic profile for a state.
    Returns age distribution, median age, and top surnames.
    """
    code = state_code.upper()
    age_data = STATE_AGE_DISTRIBUTIONS.get(code, _DEFAULT_AGE_DIST)
    names = STATE_TOP_NAMES.get(code, _DEFAULT_NAMES)
    
    return {
        "state": code,
        "name": age_data["label"],
        "median_age": age_data["median_age"],
        "age_groups": {
            "0-17": age_data["distribution"][0],
            "18-24": age_data["distribution"][1],
            "25-34": age_data["distribution"][2],
            "35-44": age_data["distribution"][3],
            "45-54": age_data["distribution"][4],
            "55-64": age_data["distribution"][5],
            "65+": age_data["distribution"][6],
        },
        "top_surnames": names,
    }


def get_all_state_profiles() -> List[dict]:
    """Get demographic profiles for all states."""
    states = []
    for code in sorted(STATE_AGE_DISTRIBUTIONS.keys()):
        states.append(get_state_profile(code))
    return states


def analyze_ssn_coherence(ssn: str, state_code: Optional[str] = None) -> dict:
    """
    Analyze how 'realistic' an SSN is based on state and demographic patterns.
    
    Returns a coherence score (0-100) and analysis details.
    """
    from .state_data import get_state_for_area
    
    clean = "".join(c for c in str(ssn) if c.isdigit())
    if len(clean) != 9:
        return {"error": "Invalid SSN length", "score": 0, "coherence": "Invalid"}
    
    area = int(clean[:3])
    group = int(clean[3:5])
    serial = int(clean[5:])
    
    reasons = []
    score = 100
    
    # 1. Area number validation
    found_state = get_state_for_area(area)
    if found_state and found_state != "UNKNOWN":
        reasons.append(f"Area {area:03d} maps to {found_state}")
        if state_code and found_state == state_code.upper():
            reasons.append("✅ Geographic match with state")
            score += 5
        elif state_code:
            reasons.append(f"⚠️ Area {area:03d} belongs to {found_state}, not {state_code}")
            score -= 15
    else:
        reasons.append(f"⚠️ Area {area:03d} not assigned to any state")
        score -= 20
    
    # 2. Group number validation (000 is invalid)
    if group == 0:
        reasons.append("❌ Group number 000 is invalid")
        score -= 30
    else:
        reasons.append(f"✅ Group {group:02d} is valid")
    
    # 3. Serial number validation (0000 is invalid)
    if serial == 0:
        reasons.append("❌ Serial number 0000 is invalid")
        score -= 30
    else:
        reasons.append(f"✅ Serial {serial:04d} is valid")
    
    # 4. No 666 prefix
    if area == 666:
        reasons.append("❌ Area 666 is never assigned")
        score -= 30
    
    # 5. No advertising numbers (987-65-432x)
    if area == 987 and group == 65:
        reasons.append("⚠️ Resembles advertising/test SSN")
        score -= 10
    
    # 6. Sequential patterns (less realistic)
    if 1000 < serial < 2000:
        reasons.append("⚠️ Low serial range (may be less common)")
        score -= 5
    elif serial > 9000:
        reasons.append("✅ High serial range matches newer issuance")
        score += 3
    
    # Clamp score
    score = max(0, min(100, score))
    
    # Determine coherence level
    if score >= 90:
        coherence = "Excellent"
    elif score >= 75:
        coherence = "Good"
    elif score >= 50:
        coherence = "Fair"
    else:
        coherence = "Poor"
    
    return {
        "ssn": clean,
        "formatted": f"{clean[:3]}-{clean[3:5]}-{clean[5:]}",
        "area": area,
        "group": group,
        "serial": serial,
        "score": score,
        "coherence": coherence,
        "reasons": reasons,
    }


def find_closest_demographic(age: int, state_code: Optional[str] = None) -> dict:
    """
    Given an age and optional state, find the closest demographic profile.
    Returns the state with the most similar age profile.
    """
    # Find the age group this age falls into
    if age < 18:
        age_group_idx = 0
    elif age < 25:
        age_group_idx = 1
    elif age < 35:
        age_group_idx = 2
    elif age < 45:
        age_group_idx = 3
    elif age < 55:
        age_group_idx = 4
    elif age < 65:
        age_group_idx = 5
    else:
        age_group_idx = 6
    
    profiles = []
    for code, data in STATE_AGE_DISTRIBUTIONS.items():
        dist = data["distribution"]
        pct = dist[age_group_idx]
        similarity = 100 - abs(pct - sum(dist) / 7)  # Simple similarity metric
        profiles.append({
            "state": code,
            "name": data["label"],
            "median_age": data["median_age"],
            "age_group_pct": pct,
            "top_names": STATE_TOP_NAMES.get(code, _DEFAULT_NAMES)[:5],
        })
    
    # Sort by how well the state matches this age
    profiles.sort(key=lambda p: abs(p["median_age"] - age) + abs(p["age_group_pct"] - (100 / 7)))
    
    return {
        "age": age,
        "state": state_code,
        "age_group": ["0-17", "18-24", "25-34", "35-44", "45-54", "55-64", "65+"][age_group_idx],
        "best_matches": profiles[:10],
        "total_states": len(profiles),
    }


def suggest_ssn_for_name(last_name: str, state_code: Optional[str] = None) -> dict:
    """
    Given a last name and optional state, suggest the most realistic SSN patterns.
    Uses surname distributions to find likely SSA area numbers.
    """
    from .ssn_generator import generate_ssn
    from .state_data import STATE_AREAS
    
    # Find which states have this name in their top list
    matching_states = []
    for code, names in STATE_TOP_NAMES.items():
        if any(last_name.lower() in n.lower() for n in names):
            matching_states.append(code)
    
    # If user specified a state, prioritize it
    primary_state = state_code or (matching_states[0] if matching_states else None)
    
    # Generate SSNs optimized for the best-matching state
    ssns = []
    states_to_try = matching_states[:3] if matching_states else [state_code or "NY"]
    if state_code and state_code not in states_to_try:
        states_to_try.insert(0, state_code)
    
    for s in states_to_try[:3]:
        ssns.append(generate_ssn(randomized=True, state=s))
    
    return {
        "last_name": last_name,
        "found_in_states": matching_states[:10],
        "total_matching_states": len(matching_states),
        "suggested_ssns": [s["ssn"] for s in ssns],
        "coherence": [analyze_ssn_coherence(s["ssn"], s.get("state"))["coherence"] for s in ssns],
        "primary_state": primary_state,
        "state_rank": matching_states.index(primary_state) + 1 if primary_state in matching_states else None,
    }


def calculate_profile_completeness(profile: dict) -> dict:
    """
    Analyze how complete and coherent a generated profile is.
    Returns completeness score and suggestions for improvement.
    """
    fields = [
        "first_name", "last_name", "full_name", "ssn", "dob", "age",
        "address", "phone", "email",
        "education", "occupation", "income", "company",
        "credit_score", "housing", "vehicle",
    ]
    
    present = []
    missing = []
    for field in fields:
        if field == "address":
            if isinstance(profile.get("address"), dict) and profile["address"].get("street"):
                present.append(field)
            else:
                missing.append(field)
        elif profile.get(field) and profile.get(field) not in (0, None, "N/A", "Unknown", "-"):
            present.append(field)
        else:
            missing.append(field)
    
    score = int((len(present) / len(fields)) * 100)
    
    return {
        "score": score,
        "total_fields": len(fields),
        "present": len(present),
        "missing": len(missing),
        "present_fields": present,
        "missing_fields": missing,
        "has_ssn": bool(profile.get("ssn")),
        "has_identity": bool(profile.get("first_name")),
        "has_contact": bool(profile.get("phone") or profile.get("email")),
        "has_employment": bool(profile.get("occupation") or profile.get("company")),
        "has_financial": bool(profile.get("credit_score") or profile.get("income")),
        "has_enrichment": bool(profile.get("education") or profile.get("housing")),
    }
