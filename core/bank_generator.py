"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  🏦 BANK ACCOUNT GENERATOR — ABA Routing Numbers + Account Numbers         ║
║                                                                             ║
║  Genera routing numbers validos segun el algoritmo ABA checksum.           ║
║                                                                             ║
║  ABA Routing Number Structure:                                              ║
║  • 9 digitos: XXXX YYYY C                                                  ║
║  • Digitos 1-4: Federal Reserve Routing Symbol                             ║
║  • Digitos 5-8: ABA Institution Identifier                                ║
║  • Digito 9: Check digit                                                   ║
║                                                                             ║
║  Checksum Algorithm:                                                        ║
║  (3*d1 + 7*d2 + 1*d3 + 3*d4 + 7*d5 + 1*d6 + 3*d7 + 7*d8 + 1*d9) % 10 = 0 ║
║                                                                             ║
║  Fed Districts: 01=Boston, 02=NY, 03=Phila, 04=Cleveland, 05=Richmond,     ║
║  06=Atlanta, 07=Chicago, 08=St. Louis, 09=Minneapolis, 10=Kansas City,     ║
║  11=Dallas, 12=San Francisco                                               ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import random
from typing import Optional, List


# ─── ABA Weights for checksum ───────────────────────────────────────────────
ABA_WEIGHTS = [3, 7, 1, 3, 7, 1, 3, 7, 1]

# ─── Federal Reserve Districts ──────────────────────────────────────────────
FED_DISTRICTS = {
    1: "Boston",
    2: "New York",
    3: "Philadelphia",
    4: "Cleveland",
    5: "Richmond",
    6: "Atlanta",
    7: "Chicago",
    8: "St. Louis",
    9: "Minneapolis",
    10: "Kansas City",
    11: "Dallas",
    12: "San Francisco",
}

FED_DISTRICT_CODES = list(range(1, 13))  # 1-12


# ─── Bank Database ──────────────────────────────────────────────────────────
# Known ABA routing numbers for major US banks (public info)
# These are real routing numbers in use — we use them as prefix references
BANK_ROUTING_DATABASE = {
    "chase": {
        "name": "Chase",
        "routings": [
            "021000021", "021202337", "044000037", "071000013",
            "073000545", "083000137", "102001017", "111000614",
            "121000248", "122100024", "267084131", "322271627",
        ],
        "fed_district": 2,  # New York
    },
    "bofa": {
        "name": "Bank of America",
        "routings": [
            "026009593", "121000358", "021000322", "051000017",
            "081000032", "101000040", "111000025", "113000023",
            "114000314", "123103729", "125000024",
        ],
        "fed_district": 2,  # New York
    },
    "wells_fargo": {
        "name": "Wells Fargo",
        "routings": [
            "121000248", "021200025", "041000124", "051400549",
            "053000219", "063107513", "073000228", "091000019",
            "091101455", "102000076", "111900659", "121042882",
        ],
        "fed_district": 12,  # San Francisco
    },
    "citi": {
        "name": "Citibank",
        "routings": [
            "021000089", "021272655", "031100209", "041000029",
            "091408807", "093105157", "113100421", "124107175",
            "226070074", "271070801", "322271724",
        ],
        "fed_district": 2,  # New York
    },
    "us_bank": {
        "name": "U.S. Bank",
        "routings": [
            "091000022", "075000019", "102000021", "042000013",
            "081000210", "091300023", "101000187", "103102734",
            "123000220", "211272849",
        ],
        "fed_district": 9,  # Minneapolis
    },
    "td_bank": {
        "name": "TD Bank",
        "routings": [
            "031201360", "054001725", "211370545", "026013576",
            "051402722", "067014822", "211274119", "236074178",
        ],
        "fed_district": 2,  # New York
    },
    "capital_one": {
        "name": "Capital One",
        "routings": [
            "051405515", "031176110", "044070094", "065306998",
            "021407712", "052101609", "056000518", "101102351",
        ],
        "fed_district": 5,  # Richmond
    },
    "pnc": {
        "name": "PNC Bank",
        "routings": [
            "043000096", "031000053", "021202225", "267084199",
            "041000124", "051408528", "071000152", "083009080",
            "043002363",
        ],
        "fed_district": 4,  # Cleveland
    },
    "truist": {
        "name": "Truist (BB&T / SunTrust)",
        "routings": [
            "061000104", "053100300", "054000030", "063100277",
            "061100564", "055002707", "053000349", "254070116",
        ],
        "fed_district": 6,  # Atlanta
    },
}

# Bank display names and codes list
BANK_NAMES = {code: info["name"] for code, info in BANK_ROUTING_DATABASE.items()}
BANK_CODES = list(BANK_ROUTING_DATABASE.keys())

# Known good routing prefixes by Fed district (for synthetic generation)
# These are valid first 4 digits for each district
FED_ROUTING_PREFIXES = {
    1:  ["0110", "0111", "0112", "0113", "0114", "0115", "0116"],
    2:  ["0210", "0211", "0212", "0213", "0214", "0215", "0216", "0218", "0219", "0220"],
    3:  ["0310", "0311", "0312", "0313", "0314"],
    4:  ["0410", "0412", "0430", "0440"],
    5:  ["0510", "0514", "0515", "0520", "0531"],
    6:  ["0610", "0611", "0612", "0613", "0620", "0631"],
    7:  ["0710", "0711", "0712", "0719", "0730", "0740"],
    8:  ["0810", "0815", "0819", "0820", "0830"],
    9:  ["0910", "0911", "0912", "0913", "0914", "0915", "0918", "0919"],
    10: ["1010", "1011", "1012", "1019", "1020", "1021", "1022", "1023"],
    11: ["1110", "1113", "1119", "1120", "1122", "1130"],
    12: ["1210", "1211", "1212", "1214", "1220", "1221", "1222", "1224"],
}

# Thrifts: district + 20
# Processors: district + 60
THRIFT_PREFIXES = {d: f"{d+20:02d}" for d in range(1, 13)}
PROCESSOR_PREFIXES = {d: f"{d+60:02d}" for d in range(1, 13)}


# ─── ABA CHECKSUM ALGORITHM ─────────────────────────────────────────────────

def aba_checksum(routing_number: str) -> bool:
    """
    Validate an ABA routing number using the official checksum algorithm.
    
    The algorithm multiplies each digit by its weight (3,7,1,3,7,1,3,7,1)
    and sums the products. The sum must be divisible by 10.
    
    Args:
        routing_number: 9-digit routing number string
    
    Returns:
        bool: True if the checksum is valid
    """
    clean = "".join(c for c in routing_number if c.isdigit())
    if len(clean) != 9:
        return False
    
    total = 0
    for i, digit in enumerate(clean):
        total += int(digit) * ABA_WEIGHTS[i]
    
    return total % 10 == 0


def aba_calculate_check_digit(prefix_8: str) -> int:
    """
    Calculate the 9th check digit for an 8-digit routing prefix.
    
    The check digit makes the weighted sum divisible by 10.
    
    Args:
        prefix_8: First 8 digits of the routing number
    
    Returns:
        int: The check digit (0-9)
    """
    clean = "".join(c for c in prefix_8 if c.isdigit())
    if len(clean) != 8:
        raise ValueError(f"Need exactly 8 digits, got {len(clean)}")
    
    total = 0
    for i, digit in enumerate(clean):
        total += int(digit) * ABA_WEIGHTS[i]
    
    # The 9th digit must satisfy: (total + check * 1) % 10 == 0
    # So: check = (10 - (total % 10)) % 10
    check = (10 - (total % 10)) % 10
    return check


# ─── ROUTING NUMBER GENERATION ──────────────────────────────────────────────

def generate_routing_number(
    bank_code: Optional[str] = None,
    fed_district: Optional[int] = None,
) -> str:
    """
    Generate a valid ABA routing number.
    
    Args:
        bank_code: Optional bank code ('chase', 'bofa', etc.) for realistic prefix
        fed_district: Optional Fed district (1-12) for geographic targeting
    
    Returns:
        str: 9-digit routing number that passes ABA checksum
    """
    if bank_code and bank_code in BANK_ROUTING_DATABASE:
        # Use a real routing number from the bank's database
        bank_info = BANK_ROUTING_DATABASE[bank_code]
        real_routing = random.choice(bank_info["routings"])
        # Use first 4 digits as prefix, randomize the rest
        prefix_4 = real_routing[:4]
        institution = "".join(str(random.randint(0, 9)) for _ in range(4))
        prefix_8 = prefix_4 + institution
    elif fed_district and fed_district in FED_ROUTING_PREFIXES:
        # Use the Fed district to generate a prefix
        prefix_2 = f"{fed_district:02d}"
        routing_prefixes = FED_ROUTING_PREFIXES.get(fed_district, ["0210"])
        prefix_4 = random.choice(routing_prefixes)
        institution = "".join(str(random.randint(0, 9)) for _ in range(4))
        prefix_8 = prefix_4 + institution
    else:
        # Random: pick a random Fed district
        district = random.choice(FED_DISTRICT_CODES)
        # 80% normal bank, 15% thrift, 5% processor
        rand = random.random()
        if rand < 0.80:
            routing_prefixes = FED_ROUTING_PREFIXES.get(district, ["0210"])
            prefix_4 = random.choice(routing_prefixes)
        elif rand < 0.95:
            # Thrift: district + 20
            prefix_2 = f"{district + 20:02d}"
            prefix_4 = prefix_2 + "".join(str(random.randint(0, 9)) for _ in range(2))
        else:
            # Processor: district + 60
            prefix_2 = f"{district + 60:02d}"
            prefix_4 = prefix_2 + "".join(str(random.randint(0, 9)) for _ in range(2))
        
        institution = "".join(str(random.randint(0, 9)) for _ in range(4))
        prefix_8 = prefix_4 + institution
    
    # Calculate check digit
    check_digit = aba_calculate_check_digit(prefix_8)
    
    return prefix_8 + str(check_digit)


def validate_aba(routing_number: str) -> dict:
    """
    Validate an ABA routing number and return detailed info.
    
    Args:
        routing_number: 9-digit routing number
    
    Returns:
        dict with validation results
    """
    clean = "".join(c for c in routing_number if c.isdigit())
    
    result = {
        "input": routing_number,
        "formatted": f"{clean[:4]}-{clean[4:8]}-{clean[8:]}" if len(clean) == 9 else clean,
        "valid": False,
        "errors": [],
        "aba_length": len(clean),
        "fed_district": None,
        "fed_district_name": None,
    }
    
    if len(clean) != 9:
        result["errors"].append(f"ABA routing numbers must be 9 digits (got {len(clean)})")
        return result
    
    if not clean.isdigit():
        result["errors"].append("Must contain only digits")
        return result
    
    # Check checksum
    checksum_valid = aba_checksum(clean)
    if not checksum_valid:
        result["errors"].append("Checksum failed — invalid routing number")
    
    # Identify Fed district
    first_two = int(clean[:2])
    if 1 <= first_two <= 12:
        result["fed_district"] = first_two
        result["fed_district_name"] = FED_DISTRICTS.get(first_two)
    elif 21 <= first_two <= 32:
        result["fed_district"] = first_two - 20
        result["fed_district_name"] = f"{FED_DISTRICTS.get(first_two - 20, 'Unknown')} (Thrift)"
    elif 61 <= first_two <= 72:
        result["fed_district"] = first_two - 60
        result["fed_district_name"] = f"{FED_DISTRICTS.get(first_two - 60, 'Unknown')} (Processor)"
    else:
        result["errors"].append(f"Unknown Fed district code: {first_two}")
    
    result["valid"] = checksum_valid and len(result["errors"]) == 0
    return result


# ─── ACCOUNT NUMBER GENERATION ─────────────────────────────────────────────

def generate_account_number(length: int = 10) -> str:
    """
    Generate a synthetic bank account number.
    
    Real account numbers are typically 8-17 digits.
    This generates a number that looks realistic:
    - Never starts with 0
    - Has realistic patterns
    
    Args:
        length: Length of account number (8-17, default 10)
    
    Returns:
        str: Account number string
    """
    length = max(8, min(length, 17))
    
    # First digit: 1-9 (never 0)
    first = str(random.randint(1, 9))
    
    # Middle digits
    remaining = length - 2
    middle = "".join(str(random.randint(0, 9)) for _ in range(remaining))
    
    # Last digit: add variety
    last = str(random.randint(0, 9))
    
    # Add some realistic patterns occasionally
    pattern_roll = random.random()
    if pattern_roll < 0.15:
        # Repeating pattern (like 123123)
        base = "".join(str(random.randint(0, 9)) for _ in range(random.randint(2, 4)))
        repeats = length // len(base)
        account = (base * repeats)[:length]
        # Ensure first digit is not 0
        while account[0] == '0':
            account = str(random.randint(1, 9)) + account[1:]
    elif pattern_roll < 0.25:
        # Palindrome-ish (like 12344321)
        half_len = length // 2
        half = "".join(str(random.randint(0, 9)) for _ in range(half_len))
        while half[0] == '0':
            half = str(random.randint(1, 9)) + half[1:]
        if length % 2 == 0:
            account = half + half[::-1]
        else:
            # Odd length: use palindrome but add middle digit
            mid = str(random.randint(0, 9))
            account = half + mid + half[::-1]
    else:
        account = first + middle + last
    
    # Pad if shorter than expected (safety net)
    while len(account) < length:
        account += str(random.randint(0, 9))
    
    return account[:length]


# ─── FULL BANK ACCOUNT GENERATION ──────────────────────────────────────────

def generate_bank_account(
    bank_code: Optional[str] = None,
    fed_district: Optional[int] = None,
    account_length: int = 10,
    include_details: bool = True,
) -> dict:
    """
    Generate a complete bank account (routing number + account number).
    
    Args:
        bank_code: Optional bank code for realistic routing
        fed_district: Optional Fed district
        account_length: Length of account number (8-17)
        include_details: Include bank name and Fed district info
    
    Returns:
        dict with account details
    """
    routing = generate_routing_number(bank_code=bank_code, fed_district=fed_district)
    account = generate_account_number(length=account_length)
    
    # Validate routing
    routing_info = validate_aba(routing)
    
    result = {
        "routing": routing,
        "routing_formatted": f"{routing[:4]}-{routing[4:8]}-{routing[8:]}",
        "account": account,
        "account_length": len(account),
        "aba_valid": routing_info["valid"],
    }
    
    if include_details:
        # Bank info
        bank_name = None
        if bank_code:
            binfo = BANK_ROUTING_DATABASE.get(bank_code)
            if binfo:
                bank_name = binfo["name"]
        else:
            # Try to match the routing to a known bank by exact routing match
            for code, binfo in BANK_ROUTING_DATABASE.items():
                if routing in binfo["routings"]:
                    bank_name = binfo["name"]
                    bank_code = code
                    break
        
        result["bank_code"] = bank_code or "random"
        result["bank_name"] = bank_name or "Unknown"
        result["fed_district"] = routing_info["fed_district"]
        result["fed_district_name"] = routing_info["fed_district_name"]
        
        # Generate combined identifier
        result["combined"] = f"{routing} | {account}"
        result["aba_check"] = routing[-1]
    
    return result


def generate_bank_account_batch(
    count: int = 10,
    bank_code: Optional[str] = None,
    fed_district: Optional[int] = None,
    account_length: int = 10,
    unique: bool = True,
) -> List[dict]:
    """
    Generate multiple bank accounts.
    
    Args:
        count: Number of accounts
        bank_code: Optional bank code
        fed_district: Optional Fed district
        account_length: Account number length 8-17
        unique: Ensure unique routing+account combinations
    
    Returns:
        List of account dicts
    """
    results = []
    seen = set()
    max_attempts = count * 20
    
    attempts = 0
    while len(results) < count and attempts < max_attempts:
        attempts += 1
        account = generate_bank_account(
            bank_code=bank_code,
            fed_district=fed_district,
            account_length=account_length,
        )
        
        if unique:
            key = f"{account['routing']}:{account['account']}"
            if key not in seen:
                seen.add(key)
                results.append(account)
        else:
            results.append(account)
    
    return results


# ─── HELPERS ────────────────────────────────────────────────────────────────

def get_all_banks() -> List[dict]:
    """Get list of all banks with their codes and routing count."""
    banks = []
    for code, info in BANK_ROUTING_DATABASE.items():
        banks.append({
            "code": code,
            "name": info["name"],
            "routing_count": len(info["routings"]),
            "fed_district": info["fed_district"],
            "fed_district_name": FED_DISTRICTS.get(info["fed_district"]),
        })
    return sorted(banks, key=lambda b: b["name"])


def get_fed_districts() -> List[dict]:
    """Get list of all Fed districts."""
    return [
        {"code": code, "name": name}
        for code, name in FED_DISTRICTS.items()
    ]


def format_routing(routing_number: str) -> str:
    """Format a routing number as XXXX-XXXX-X."""
    clean = "".join(c for c in routing_number if c.isdigit())
    if len(clean) == 9:
        return f"{clean[:4]}-{clean[4:8]}-{clean[8:]}"
    return clean


def format_account(account_number: str) -> str:
    """Format an account number with grouping (for display)."""
    clean = "".join(c for c in account_number if c.isdigit())
    # Group in 4s
    groups = []
    for i in range(0, len(clean), 4):
        groups.append(clean[i:i+4])
    return " ".join(groups)
