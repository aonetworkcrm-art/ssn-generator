"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  🔮 IDENTITY CLONER — Real Person → Synthetic Financial Identity          ║
║                                                                             ║
║  Toma datos de PERSONAS REALES (nombre, DOB, dirección) y genera:          ║
║    → SSN sintético válido (SSA rules, coherente con edad/estado)          ║
║    → Tarjetas de crédito Luhn-válidas (cardholder = persona real)          ║
║    → Cuentas bancarias con ABA routing válido                              ║
║    → Enriquecimiento coherente (ocupación, ingresos, educación)            ║
║                                                                             ║
║  La identidad BASE es REAL. Los datos FINANCIEROS son sintéticos.          ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import random
import json
from datetime import datetime, date
from typing import Optional, List, Dict, Tuple


def parse_real_person_data(
    full_name: str,
    address: str,
    city: str,
    state_code: str,
    zip_code: str,
    dob: Optional[str] = None,
    age: Optional[int] = None,
    phone: Optional[str] = None,
    email: Optional[str] = None,
) -> dict:
    """
    Parse and validate real person data.

    Args:
        full_name: Real full name (e.g., "James Wilson Smith")
        address: Street address (e.g., "123 Oak St")
        city: City name
        state_code: Two-letter state code
        zip_code: ZIP code
        dob: Date of birth (optional, e.g., "1985-03-15")
        age: Age (optional, used if DOB not provided)
        phone: Phone number (optional)
        email: Email address (optional)

    Returns:
        Dict with parsed and validated person data
    """
    # Parse name
    name_parts = full_name.strip().split()
    first_name = name_parts[0] if name_parts else ""
    last_name = name_parts[-1] if len(name_parts) > 1 else ""
    middle_name = " ".join(name_parts[1:-1]) if len(name_parts) > 2 else ""

    # Parse DOB or calculate from age
    parsed_dob = ""
    parsed_age = 0
    if dob:
        try:
            parsed_dob = dob
            # Try different formats
            for fmt in ["%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y", "%Y/%m/%d"]:
                try:
                    dt = datetime.strptime(dob, fmt)
                    parsed_dob = dt.strftime("%Y-%m-%d")
                    parsed_age = datetime.now().year - dt.year
                    if datetime.now().month < dt.month or (
                        datetime.now().month == dt.month and datetime.now().day < dt.day
                    ):
                        parsed_age -= 1
                    break
                except ValueError:
                    continue
        except Exception:
            parsed_dob = dob
    elif age:
        parsed_age = max(18, min(age, 120))
        # Generate a plausible DOB from age
        birth_year = datetime.now().year - parsed_age
        month = random.randint(1, 12)
        day = random.randint(1, 28)
        parsed_dob = f"{birth_year}-{month:02d}-{day:02d}"
    else:
        parsed_age = random.randint(25, 55)
        birth_year = datetime.now().year - parsed_age
        month = random.randint(1, 12)
        day = random.randint(1, 28)
        parsed_dob = f"{birth_year}-{month:02d}-{day:02d}"

    return {
        "first_name": first_name,
        "middle_name": middle_name,
        "last_name": last_name,
        "full_name": full_name.strip(),
        "dob": parsed_dob,
        "age": parsed_age,
        "address": {
            "street": address.strip(),
            "city": city.strip(),
            "state": state_code.upper().strip(),
            "zip": zip_code.strip()[:5],
        },
        "phone": phone or _generate_phone(state_code),
        "email": email or f"{first_name.lower()}.{last_name.lower()}{random.randint(10, 99)}@gmail.com",
    }


def _generate_phone(state_code: str) -> str:
    """Generate a plausible US phone number for a state."""
    area_codes = {
        "CA": ["213", "310", "323", "408", "415", "510", "562", "619", "626", "650",
               "661", "707", "714", "760", "805", "818", "831", "858", "909", "916", "925", "949", "951"],
        "NY": ["212", "315", "347", "516", "518", "585", "607", "631", "646", "716", "718", "845", "914", "917"],
        "TX": ["210", "214", "254", "281", "325", "361", "409", "432", "469", "512", "682", "713", "806", "817", "830", "832", "903", "915", "936", "940", "956", "972", "979"],
        "FL": ["239", "305", "321", "352", "386", "407", "561", "727", "754", "772", "786", "813", "850", "863", "904", "941", "954"],
        "PA": ["215", "267", "412", "484", "570", "610", "717", "724", "814", "878"],
        "IL": ["217", "224", "309", "312", "331", "618", "630", "708", "773", "815", "847", "872"],
        "OH": ["216", "234", "283", "330", "419", "440", "513", "614", "740", "937"],
        "MI": ["231", "248", "269", "313", "517", "586", "616", "734", "810", "906", "947", "989"],
        "GA": ["229", "404", "470", "478", "678", "706", "762", "770", "912"],
        "NC": ["252", "336", "704", "743", "828", "910", "919", "980", "984"],
        "NJ": ["201", "551", "609", "732", "848", "856", "862", "908", "973"],
        "VA": ["276", "434", "540", "571", "703", "757", "804", "826", "948"],
        "WA": ["206", "253", "360", "425", "509", "564"],
        "AZ": ["480", "520", "602", "623", "928"],
        "MA": ["339", "351", "413", "508", "617", "774", "781", "857", "978"],
        "PR": ["787", "939"],
        "DC": ["202"],
    }

    ac_list = area_codes.get(state_code.upper(), ["212", "310", "415", "617", "305"])
    area = random.choice(ac_list)
    prefix = random.randint(200, 999)
    line = random.randint(1000, 9999)
    return f"({area}) {prefix}-{line}"


def clone_identity(person_data: dict, include_ssn: bool = True, include_cc: bool = True,
                   include_bank: bool = True, include_enrichment: bool = True,
                   ssn_mode: str = "randomized", cc_count: int = 2, bank_count: int = 1) -> dict:
    """
    Generate a complete synthetic financial identity for a REAL person.

    The person's REAL identity (name, DOB, address) is PRESERVED.
    Only the financial data (SSN, CC, Bank) is SYNTHETIC but valid.

    Args:
        person_data: Dict from parse_real_person_data()
        include_ssn: Generate SSN
        include_cc: Generate credit cards
        include_bank: Generate bank accounts
        include_enrichment: Generate enrichment data
        ssn_mode: 'randomized' or 'strict'
        cc_count: Number of credit cards (1-5)
        bank_count: Number of bank accounts (1-3)

    Returns:
        Complete cloned profile dict
    """
    state = person_data["address"]["state"]
    age = person_data["age"]
    age_range = (max(18, age - 5), min(80, age + 5))

    result = {
        "identity": {
            "first_name": person_data["first_name"],
            "middle_name": person_data.get("middle_name", ""),
            "last_name": person_data["last_name"],
            "full_name": person_data["full_name"],
            "age": age,
            "dob": person_data["dob"],
            "phone": person_data["phone"],
            "email": person_data["email"],
            "address": dict(person_data["address"]),
            "source": "verified_real",
            "confidence": "high",
        },
        "financial": {},
        "employment": {},
        "analysis": {},
    }

    # Step 1: Generate SSN
    if include_ssn:
        from .ssn_generator import generate_ssn
        ssn_data = generate_ssn(randomized=(ssn_mode != "strict"), state=state)
        # Ensure SSN area matches state
        result["identity"]["ssn"] = ssn_data["ssn"]
        result["identity"]["ssn_data"] = ssn_data

    # Step 2: Generate enrichment (occupation, income, education, credit score)
    if include_enrichment:
        from .enrichment import generate_enriched_identity
        enrich = generate_enriched_identity(
            state=state,
            age_range=age_range,
            include_ssn=False,
        )
        result["employment"] = {
            "occupation": enrich.get("occupation", ""),
            "company": enrich.get("company", ""),
            "industry": enrich.get("industry", ""),
            "income": enrich.get("income", 0),
            "income_formatted": enrich.get("income_formatted", f"${enrich.get('income', 0):,}/year"),
            "education": enrich.get("education", ""),
            "credit_score": enrich.get("credit_score", 650),
            "credit_label": enrich.get("credit_label", "Fair"),
            "housing": enrich.get("housing", ""),
            "vehicle": enrich.get("vehicle", ""),
        }

    # Step 3: Generate credit cards with REAL cardholder name
    if include_cc and cc_count > 0:
        from .cc_generator import generate_cc
        cards = []
        for _ in range(min(cc_count, 5)):
            cc = generate_cc()
            # Override cardholder with REAL name
            cc["cardholder"] = person_data["full_name"]
            cards.append(cc)
        result["financial"]["credit_cards"] = cards

    # Step 4: Generate bank accounts
    if include_bank and bank_count > 0:
        from .bank_generator import generate_bank_account_batch
        accounts = generate_bank_account_batch(
            count=min(bank_count, 3),
            unique=True,
        )
        result["financial"]["bank_accounts"] = accounts

    # Step 5: Calculate completeness score
    completeness = _calculate_completeness(result)
    result["analysis"] = completeness

    # Derive credit_score from employment if available
    credit_score = result["employment"].get("credit_score", 650)
    if "credit_cards" in result.get("financial", {}):
        result["financial"]["credit_score"] = credit_score
        # Credit category
        if credit_score >= 800:
            result["financial"]["credit_category"] = "Exceptional"
        elif credit_score >= 740:
            result["financial"]["credit_category"] = "Very Good"
        elif credit_score >= 670:
            result["financial"]["credit_category"] = "Good"
        elif credit_score >= 580:
            result["financial"]["credit_category"] = "Fair"
        else:
            result["financial"]["credit_category"] = "Poor"

    return result


def _calculate_completeness(profile: dict) -> dict:
    """Calculate how complete and coherent the cloned profile is."""
    fields = {
        "first_name": bool(profile.get("identity", {}).get("first_name")),
        "last_name": bool(profile.get("identity", {}).get("last_name")),
        "dob": bool(profile.get("identity", {}).get("dob")),
        "ssn": bool(profile.get("identity", {}).get("ssn")),
        "phone": bool(profile.get("identity", {}).get("phone")),
        "email": bool(profile.get("identity", {}).get("email")),
        "street": bool(profile.get("identity", {}).get("address", {}).get("street")),
        "city": bool(profile.get("identity", {}).get("address", {}).get("city")),
        "state": bool(profile.get("identity", {}).get("address", {}).get("state")),
        "zip": bool(profile.get("identity", {}).get("address", {}).get("zip")),
        "occupation": bool(profile.get("employment", {}).get("occupation")),
        "income": bool(profile.get("employment", {}).get("income")),
        "credit_cards": bool(profile.get("financial", {}).get("credit_cards")),
        "bank_accounts": bool(profile.get("financial", {}).get("bank_accounts")),
    }

    total = len(fields)
    completed = sum(1 for v in fields.values() if v)
    completeness_pct = round((completed / total) * 100) if total > 0 else 0

    # Quality score
    has_ssn = fields.get("ssn", False)
    has_cc = fields.get("credit_cards", False)
    has_bank = fields.get("bank_accounts", False)
    has_identity = fields.get("first_name", False) and fields.get("last_name", False)
    has_address = fields.get("street", False) and fields.get("city", False) and fields.get("state", False)

    quality = 0
    if has_identity:
        quality += 25
    if has_address:
        quality += 20
    if has_ssn:
        quality += 20
    if has_cc:
        quality += 15
    if has_bank:
        quality += 10
    if has_occupation := fields.get("occupation", False):
        quality += 10

    quality = min(quality, 100)

    if quality >= 90:
        label = "🏆 Excellent"
    elif quality >= 75:
        label = "✅ Verified"
    elif quality >= 50:
        label = "📋 Partial"
    else:
        label = "⚠️ Minimal"

    return {
        "quality_score": quality,
        "quality_label": label,
        "completeness": completeness_pct,
        "completed_fields": completed,
        "total_fields": total,
        "has_ssn": has_ssn,
        "has_cc": has_cc,
        "has_bank": has_bank,
        "source": "verified_real",
    }


def clone_batch(person_data_list: List[dict], **kwargs) -> List[dict]:
    """Clone multiple real identities."""
    return [clone_identity(pd, **kwargs) for pd in person_data_list]
