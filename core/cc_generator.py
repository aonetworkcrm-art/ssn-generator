"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  CC GENERATOR — Credit Card Generator + Luhn Validator                     ║
║                                                                             ║
║  Genera numeros de tarjeta que PASAN la validacion Luhn (ISO/IEC 7812).    ║
║                                                                             ║
║  Algoritmo Luhn:                                                            ║
║  1. De derecha a izquierda, duplicar cada segundo digito                   ║
║  2. Si al duplicar es > 9, restar 9                                        ║
║  3. Sumar todos los digitos                                                 ║
║  4. Si suma % 10 == 0 → valido                                             ║
║                                                                             ║
║  BIN support: Visa (4), MC (51-55, 2221-2720), Amex (34,37), Disc (6011)  ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import random
from datetime import datetime, timedelta
from typing import Optional, List

from .cc_bins import (
    get_issuer_info,
    get_prefix_for_issuer,
    get_bin_for_bank,
    get_random_issuer,
    get_random_bank,
    BANK_NAMES,
)


# ─── LUHN ALGORITHM ─────────────────────────────────────────────────────────

def luhn_checksum(card_number: str) -> int:
    """
    Calculate the Luhn checksum digit for a card number.
    
    The Luhn algorithm (mod 10) is a simple checksum formula
    used to validate a variety of identification numbers.
    
    Args:
        card_number: Card number string WITHOUT the check digit
    
    Returns:
        int: The check digit (0-9)
    """
    digits = [int(d) for d in card_number]
    digits.reverse()
    
    total = 0
    for i, d in enumerate(digits):
        if i % 2 == 0:  # Every second digit from the right (1-indexed: odd positions)
            d *= 2
            if d > 9:
                d -= 9
        total += d
    
    # The check digit is the number needed to make total divisible by 10
    check_digit = (10 - (total % 10)) % 10
    return check_digit


def validate_luhn(card_number: str) -> bool:
    """
    Validate a card number using the Luhn algorithm.
    
    Args:
        card_number: Full card number string
    
    Returns:
        bool: True if the card number passes Luhn validation
    """
    # Remove any non-digit characters
    clean = "".join(c for c in card_number if c.isdigit())
    if len(clean) < 2:
        return False
    
    check_digit = int(clean[-1])
    body = clean[:-1]
    
    return luhn_checksum(body) == check_digit


# ─── CC GENERATION ──────────────────────────────────────────────────────────

def generate_cc(
    issuer: Optional[str] = None,
    bank: Optional[str] = None,
    bin_prefix: Optional[str] = None,
    include_details: bool = True,
) -> dict:
    """
    Generate a credit card number that passes Luhn validation.
    
    Args:
        issuer: Card network ('visa', 'mastercard', 'amex', 'discover').
                If None, random issuer.
        bank: Bank code ('chase', 'bofa', etc.). If None, random bank.
        bin_prefix: Custom BIN prefix (e.g., '414720'). Overrides issuer/bank.
        include_details: Include CVV, expiry, and issuer info.
    
    Returns:
        dict with card details
    """
    # Determine issuer
    if not issuer:
        issuer = get_random_issuer()
    issuer = issuer.lower()
    
    # Get issuer info
    issuer_info = get_issuer_info(issuer)
    if not issuer_info:
        # Default to visa if issuer not found
        issuer = "visa"
        issuer_info = get_issuer_info("visa")
    
    card_length = issuer_info["length"]
    cvv_length = issuer_info["cvv_length"]
    
    # Generate or use BIN
    if bin_prefix:
        bin_str = bin_prefix[:6].zfill(6)  # Take first 6 chars, pad if needed
    elif bank:
        bin_str = get_bin_for_bank(issuer, bank)
    else:
        prefix = get_prefix_for_issuer(issuer)
        bin_str = prefix
        # Pad to 6 digits
        while len(bin_str) < 6:
            bin_str += str(random.randint(0, 9))
    
    # Generate account number (card_length - len(bin) - 1 for check digit)
    account_length = card_length - len(bin_str) - 1
    account = "".join(str(random.randint(0, 9)) for _ in range(account_length))
    
    # Body = BIN + account (without check digit)
    body = bin_str + account
    
    # Calculate check digit
    check_digit = luhn_checksum(body)
    full_number = body + str(check_digit)
    
    # Verify Luhn
    is_valid = validate_luhn(full_number)
    
    result = {
        "cc": full_number,
        "cc_formatted": format_cc(full_number),
        "bin": bin_str,
        "issuer": issuer,
        "issuer_name": issuer_info["name"],
        "length": card_length,
        "luhn_valid": is_valid,
    }
    
    if include_details:
        # Generate expiry (1-5 years from now)
        now = datetime.now()
        exp_years = random.randint(1, 5)
        exp_month = random.randint(1, 12)
        exp_year = (now.year + exp_years) % 100  # 2-digit year
        result["expiry"] = f"{exp_month:02d}/{exp_year:02d}"
        result["expiry_full"] = f"{exp_year + 2000:04d}-{exp_month:02d}"
        
        # Generate CVV
        cvv = "".join(str(random.randint(0, 9)) for _ in range(cvv_length))
        result["cvv"] = cvv
        result["cvv_length"] = cvv_length
        
        # Bank info
        if bank:
            result["bank"] = bank
            result["bank_name"] = BANK_NAMES.get(bank, bank)
        
        # Cardholder name
        from .identity_db import get_random_first_name, get_random_last_name
        result["cardholder"] = f"{get_random_first_name()} {get_random_last_name()}"
    
    return result


def generate_cc_batch(
    count: int = 10,
    issuer: Optional[str] = None,
    bank: Optional[str] = None,
    bin_prefix: Optional[str] = None,
    unique: bool = True,
) -> List[dict]:
    """
    Generate multiple credit cards.
    
    Args:
        count: Number of cards to generate
        issuer: Card network filter
        bank: Bank filter
        bin_prefix: Custom BIN prefix
        unique: Ensure unique card numbers
    
    Returns:
        List of card dicts
    """
    results = []
    seen = set()
    max_attempts = count * 20
    
    attempts = 0
    while len(results) < count and attempts < max_attempts:
        attempts += 1
        card = generate_cc(issuer=issuer, bank=bank, bin_prefix=bin_prefix)
        
        if unique:
            if card["cc"] not in seen:
                seen.add(card["cc"])
                results.append(card)
        else:
            results.append(card)
    
    return results


def format_cc(card_number: str) -> str:
    """Format a card number for display (e.g., '4111 1111 1111 1111')."""
    clean = "".join(c for c in card_number if c.isdigit())
    groups = []
    for i in range(0, len(clean), 4):
        groups.append(clean[i:i+4])
    return " ".join(groups)


def explain_luhn(card_number: str) -> dict:
    """
    Explain step-by-step how the Luhn validation works for a card number.
    Useful for educational/UI purposes.
    
    Returns dict with step-by-step breakdown.
    """
    clean = "".join(c for c in card_number if c.isdigit())
    if len(clean) < 2:
        return {"valid": False, "error": "Number too short"}
    
    digits = [int(d) for d in clean]
    check_digit = digits[-1]
    body_digits = digits[:-1]
    reversed_body = list(reversed(body_digits))
    
    steps = []
    total = 0
    
    for i, d in enumerate(reversed_body):
        if i % 2 == 0:  # Every second from right
            doubled = d * 2
            adjusted = doubled - 9 if doubled > 9 else doubled
            steps.append({
                "position": len(body_digits) - i,
                "digit": d,
                "action": f"×2 = {doubled}",
                "adjusted": adjusted,
            })
            total += adjusted
        else:
            steps.append({
                "position": len(body_digits) - i,
                "digit": d,
                "action": "unchanged",
                "adjusted": d,
            })
            total += d
    
    body_str = "".join(str(d) for d in body_digits)
    expected_check = luhn_checksum(body_str)
    valid = expected_check == check_digit
    
    return {
        "card_number": clean,
        "formatted": format_cc(clean),
        "body": "".join(str(d) for d in body_digits),
        "check_digit": check_digit,
        "expected_check_digit": expected_check,
        "sum": total,
        "sum_mod_10": total % 10,
        "valid": valid,
        "steps": steps,
        "steps_count": len(steps),
    }
