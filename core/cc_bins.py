"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  CC BINS — Bank Identification Number Database                             ║
║                                                                             ║
║  BIN = primeros 6 digitos de una tarjeta, identifican al emisor.           ║
║  Datos publicos segun ISO/IEC 7812.                                        ║
║                                                                             ║
║  Estructura:                                                                ║
║  Visa:      empieza con 4 (16 digitos)                                     ║
║  Mastercard: 51-55, 2221-2720 (16 digitos)                                 ║
║  Amex:       34, 37 (15 digitos)                                           ║
║  Discover:   6011, 644-649, 65 (16 digitos)                                ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

from typing import List, Dict, Optional
import random

# ─── Issuer Types ────────────────────────────────────────────────────────────

ISSUERS = {
    "visa": {
        "name": "Visa",
        "prefixes": ["4"],
        "length": 16,
        "cvv_length": 3,
    },
    "mastercard": {
        "name": "Mastercard",
        "prefixes": ["51", "52", "53", "54", "55"],
        # Range 2221-2720 (2-series BINs, introduced later)
        "prefixes_ext": [str(i) for i in range(2221, 2721)],
        "length": 16,
        "cvv_length": 3,
    },
    "amex": {
        "name": "American Express",
        "prefixes": ["34", "37"],
        "length": 15,
        "cvv_length": 4,
    },
    "discover": {
        "name": "Discover",
        "prefixes": ["6011", "65"],
        "prefixes_ext": ["644", "645", "646", "647", "648", "649"],
        "length": 16,
        "cvv_length": 3,
    },
}

# ─── Issuer codes list ──────────────────────────────────────────────────────
ISSUER_CODES = list(ISSUERS.keys())

# ─── Sample BINs for popular banks (public info) ────────────────────────────

POPULAR_BINS = {
    "visa": {
        "chase": ["414720", "414709", "440293", "440294", "414734"],
        "bofa": ["480011", "480013", "471601", "471602", "448532"],
        "wells_fargo": ["448944", "448945", "480017", "480018", "476108"],
        "citi": ["431274", "431275", "470182", "470183", "425628"],
        "us_bank": ["471629", "471630", "448727", "448728", "414955"],
        "td_bank": ["448964", "448965", "471635", "471636", "476110"],
        "capital_one": ["480020", "480021", "476112", "476113", "449394"],
    },
    "mastercard": {
        "chase": ["547369", "547370", "556490", "556491", "552220"],
        "bofa": ["549838", "549839", "555720", "555721", "558540"],
        "wells_fargo": ["553131", "553132", "556305", "556306", "550034"],
        "citi": ["546616", "546617", "552288", "552289", "558542"],
        "us_bank": ["547261", "547262", "550489", "550490", "558544"],
        "td_bank": ["549762", "549763", "556308", "556309", "550037"],
        "capital_one": ["549400", "549401", "551234", "551235", "558546"],
    },
    "amex": {
        "amex": ["371449", "371450", "340000", "340001", "378282"],
        "chase": ["371677", "371678", "340088", "340089", "378734"],
    },
    "discover": {
        "discover": ["601100", "601101", "601102", "601103", "601104"],
        "chase": ["601105", "601106", "650700", "650701", "650702"],
    },
}

# ─── Bank display names ─────────────────────────────────────────────────────
BANK_NAMES = {
    "chase": "Chase",
    "bofa": "Bank of America",
    "wells_fargo": "Wells Fargo",
    "citi": "Citibank",
    "us_bank": "U.S. Bank",
    "td_bank": "TD Bank",
    "capital_one": "Capital One",
    "amex": "American Express",
    "discover": "Discover",
}


def get_issuer_info(issuer_code: str) -> Optional[dict]:
    """Get issuer details by code ('visa', 'mastercard', 'amex', 'discover')."""
    return ISSUERS.get(issuer_code)


def get_prefix_for_issuer(issuer_code: str) -> str:
    """
    Generate a random valid prefix for the given issuer.
    
    Args:
        issuer_code: 'visa', 'mastercard', 'amex', or 'discover'
    
    Returns:
        str: A valid prefix (e.g., '4', '51', '34', '6011')
    """
    issuer = ISSUERS.get(issuer_code)
    if not issuer:
        issuer = random.choice(list(ISSUERS.values()))
    
    # Prefer main prefixes, sometimes use extended
    prefixes = issuer.get("prefixes_ext", [])
    if prefixes and random.random() < 0.3:
        return random.choice(prefixes)
    return random.choice(issuer["prefixes"])


def get_bin_for_bank(issuer_code: str, bank_code: Optional[str] = None) -> str:
    """
    Get a BIN for a specific issuer and optionally a specific bank.
    
    Args:
        issuer_code: 'visa', 'mastercard', 'amex', 'discover'
        bank_code: Optional bank code ('chase', 'bofa', etc.)
    
    Returns:
        str: A 6-digit BIN string
    """
    if bank_code:
        bank_bins = POPULAR_BINS.get(issuer_code, {}).get(bank_code)
        if bank_bins:
            return random.choice(bank_bins)
    
    # Fallback: generate a random BIN from prefix
    prefix = get_prefix_for_issuer(issuer_code)
    issuer = ISSUERS[issuer_code]
    
    # Pad prefix to 6 digits
    bin_str = prefix
    while len(bin_str) < 6:
        bin_str += str(random.randint(0, 9))
    
    return bin_str


def get_random_issuer() -> str:
    """Get a random issuer code."""
    return random.choice(ISSUER_CODES)


def get_random_bank() -> str:
    """Get a random bank code."""
    return random.choice(list(BANK_NAMES.keys()))


def get_all_issuers() -> List[dict]:
    """Get list of all issuers with their info."""
    return [
        {"code": code, "name": info["name"], "length": info["length"], "cvv_length": info["cvv_length"]}
        for code, info in ISSUERS.items()
    ]


def get_all_banks() -> List[dict]:
    """Get list of all banks with their codes."""
    return [
        {"code": code, "name": name}
        for code, name in BANK_NAMES.items()
    ]
