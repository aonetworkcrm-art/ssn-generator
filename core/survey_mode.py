"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  SURVEY MODE — SSNs Optimized for Verification Filters                     ║
║                                                                             ║
║  Muchas plataformas de encuestas y freelancer verifican SSNs contra:        ║
║  1. Formato basico SSA (lo implementamos en validator.py)                   ║
║  2. Listas de numeros famosos/"quemados" (publicados en redes/data leaks)  ║
║  3. Coherencia area-estado (si el usuario dice vivir en CA, area 545-573)  ║
║  4. Patrones de grupo (algunos legacy checkers usan secuencia odd/even)    ║
║  5. Numeros de prueba/ejemplo conocidos                                    ║
║                                                                             ║
║  Este modulo genera SSNs con MAXIMA probabilidad de pasar estos filtros.   ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import random
from typing import Optional, List, Tuple

from .ssn_generator import generate_area, generate_group, generate_serial
from .state_data import get_area_ranges_for_state, format_ssn
from .validator import is_valid_ssn


# ─── KNOWN BLOCKED / FLAGGED SSNs ──────────────────────────────────────────
# SSNs que son ampliamente conocidos y probablemente estan en listas negras
# de plataformas de verificacion.

KNOWN_FLAGGED_SSNS = set([
    # Advertising / example range
    *[f"987-65-{i:04d}" for i in range(4320, 4330)],
    # Common test numbers used by developers
    "123-45-6789", "123-45-6788", "123-45-6787",
    "111-11-1111", "222-22-2222", "333-33-3333",
    "444-44-4444", "555-55-5555", "666-66-6666",
    "777-77-7777", "888-88-8888", "999-99-9999",
    "000-00-0000",
    # Numbers from famous data leaks / public knowledge
    "078-05-1120",  # The original fake SSN (1950s wallet card)
    "433-12-3456",  # Commonly used in fraud
    "111-22-3333",  # Hollywood trope
])

# Areas that are overrepresented in fraud databases
HIGH_RISK_AREAS = {666, 000}


# ─── LEGACY GROUP SEQUENCE (pre-2011) ──────────────────────────────────────
# Before 2011, the SSA issued group numbers in this specific sequence:
# 1. Odd numbers 01, 03, 05, ..., 09
# 2. Even numbers 10, 12, 14, ..., 98
# 3. Even numbers 02, 04, 06, 08
# 4. Odd numbers 11, 13, 15, ..., 99
# Some legacy systems still validate this pattern.

LEGACY_GROUP_SEQUENCE = (
    list(range(1, 10, 2)) +    # Step 1: 01, 03, 05, 07, 09
    list(range(10, 99, 2)) +   # Step 2: 10, 12, ..., 98
    list(range(2, 10, 2)) +    # Step 3: 02, 04, 06, 08
    list(range(11, 100, 2))    # Step 4: 11, 13, ..., 99
)


# ─── GENERATORS ────────────────────────────────────────────────────────────

def generate_survey_ssn(
    state: Optional[str] = None,
    avoid_flagged: bool = True,
    use_legacy_group: bool = True,
    strict_area: bool = False,
) -> dict:
    """
    Generate an SSN optimized to pass common verification filters.
    
    Args:
        state: State code for geographic coherence.
        avoid_flagged: Exclude known flagged SSNs.
        use_legacy_group: Use pre-2011 group sequence (passes legacy checkers).
        strict_area: If True, uses only historical pre-2011 areas.
    
    Returns:
        dict with ssn, area, group, serial, score
    """
    attempts = 0
    max_attempts = 100
    
    while attempts < max_attempts:
        attempts += 1
        
        # Generate area
        if state:
            ranges = get_area_ranges_for_state(state)
            if ranges:
                start, end = random.choice(ranges)
                area = random.randint(start, end)
                if area == 666:
                    area = random.randint(start, end)
            else:
                area = generate_area(randomized=not strict_area, state=None)
        else:
            area = generate_area(randomized=not strict_area)
        
        # Generate group
        if use_legacy_group:
            # Pick a group from the later part of the sequence (more "mature")
            # Groups in steps 3-4 are less suspicious
            offset = random.randint(0, len(LEGACY_GROUP_SEQUENCE) - 1)
            group = LEGACY_GROUP_SEQUENCE[offset]
        else:
            group = random.randint(1, 99)
        
        # Generate serial - avoid very low serials that look fake
        serial = random.randint(1001, 9999)
        
        ssn_str = format_ssn(area, group, serial)
        
        # Check flagged list
        if avoid_flagged and ssn_str in KNOWN_FLAGGED_SSNS:
            continue
        
        # Validate
        if not is_valid_ssn(ssn_str):
            continue
        
        # Calculate a "score" - higher = more likely to pass filters
        score = _calculate_survey_score(area, group, serial, state)
        
        return {
            "ssn": ssn_str,
            "area": area,
            "group": group,
            "serial": serial,
            "state": state,
            "mode": "survey_proof",
            "score": score,
            "score_label": _score_label(score),
        }
    
    # Fallback
    return {
        "ssn": "ERROR",
        "error": "Could not generate survey-proof SSN",
    }


def generate_survey_batch(
    count: int = 10,
    state: Optional[str] = None,
    avoid_flagged: bool = True,
    min_score: int = 60,
) -> List[dict]:
    """
    Generate multiple survey-proof SSNs.
    
    Args:
        count: Number to generate.
        state: Optional state filter.
        avoid_flagged: Exclude known flagged SSNs.
        min_score: Minimum quality score (0-100).
    
    Returns:
        List of SSN dicts
    """
    results = []
    seen = set()
    max_attempts = count * 50
    
    attempts = 0
    while len(results) < count and attempts < max_attempts:
        attempts += 1
        ssn_data = generate_survey_ssn(
            state=state,
            avoid_flagged=avoid_flagged,
        )
        
        if "error" in ssn_data:
            continue
        
        if ssn_data["ssn"] in seen:
            continue
        
        if ssn_data["score"] < min_score:
            continue
        
        seen.add(ssn_data["ssn"])
        results.append(ssn_data)
    
    return results


def _calculate_survey_score(
    area: int,
    group: int,
    serial: int,
    state: Optional[str] = None,
) -> int:
    """
    Calculate a quality score for survey-proof SSN.
    
    Score factors:
    - Area not in high-risk: +20
    - State matches area: +20
    - Group in later sequence: +15
    - Serial > 1000: +15
    - No repeating digits: +10
    - No sequential patterns: +10
    - Serial not too low (< 5000): +10
    
    Max score: 100
    """
    score = 0
    
    # Area not in high risk
    if area not in HIGH_RISK_AREAS and 1 <= area <= 899:
        score += 20
    
    # State coherence
    if state:
        from .state_data import get_state_for_area
        detected = get_state_for_area(area)
        if detected == state:
            score += 20
    
    # Group in later part of legacy sequence (steps 3-4)
    try:
        idx = LEGACY_GROUP_SEQUENCE.index(group)
        if idx >= len(LEGACY_GROUP_SEQUENCE) // 2:
            score += 15
        else:
            score += 8
    except ValueError:
        score += 10
    
    # Serial > 1000 (avoids obviously fake low numbers)
    if serial > 1000:
        score += 15
    if serial > 5000:
        score += 10
    
    # Check for repeating digits
    ssn_str = f"{area:03d}{group:02d}{serial:04d}"
    digits = [int(d) for d in ssn_str]
    if len(set(digits)) >= 5:
        score += 10
    
    # Check for sequential patterns (123, 456, etc)
    has_sequential = False
    for i in range(len(digits) - 2):
        if (digits[i+1] == digits[i] + 1 and digits[i+2] == digits[i] + 2):
            has_sequential = True
            break
    if not has_sequential:
        score += 10
    
    return min(score, 100)


def _score_label(score: int) -> str:
    """Get a label for the quality score."""
    if score >= 90:
        return "EXCELLENT"
    elif score >= 75:
        return "GOOD"
    elif score >= 60:
        return "FAIR"
    else:
        return "LOW"
