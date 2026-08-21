"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  SSN GENERATOR — Social Security Number Generator                          ║
║                                                                             ║
║  Genera SSNs validos segun las reglas oficiales del SSA:                    ║
║                                                                             ║
║  Reglas SSA:                                                                ║
║  ✓ Formato: AAA-GG-SSSS (3-2-4 digitos)                                   ║
║  ✓ Area:   001-899 (NUNCA 000, 666, 900-999)                               ║
║  ✓ Group:  01-99 (NUNCA 00)                                                 ║
║  ✓ Serial: 0001-9999 (NUNCA 0000)                                           ║
║  ✓ NUNCA: 987-65-4320 a 987-65-4329 (rango publicitario)                  ║
║                                                                             ║
║  Modos:                                                                     ║
║  • RANDOMIZED (post-2011): areas 001-899 (reparto aleatorio)              ║
║  • STRICT (pre-2011): areas 001-772 (asignacion geografica)                ║
║  • STATE: genera SSN con area de un estado especifico                      ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import random
import json
import os
from datetime import datetime
from typing import Optional, List, Tuple

from .validator import validate_ssn, parse_ssn
from .state_data import (
    get_valid_areas_flat,
    get_area_ranges_for_state,
    get_state_for_area,
    STATE_AREAS,
    format_ssn,
)


# ─── Constants ──────────────────────────────────────────────────────────────

HISTORICAL_MAX_AREA = 772
RANDOM_MAX_AREA = 899
MIN_AREA = 1

# Rango publicitario (nunca emitir)
ADS_START = 987654320
ADS_END = 987654329

# Estados disponibles
US_STATES = sorted(STATE_AREAS.keys())


# ─── Generation Functions ───────────────────────────────────────────────────

def generate_area(randomized: bool = True, state: Optional[str] = None) -> int:
    """
    Generate a valid Area Number (first 3 digits).
    
    Args:
        randomized: If True, uses post-2011 randomization pool (001-899).
                    If False, uses historical pool (001-772).
        state: If provided, generates area from the specified state.
    
    Returns:
        int: Valid area number (1-899)
    """
    if state:
        return _generate_area_for_state(state)
    
    max_area = RANDOM_MAX_AREA if randomized else HISTORICAL_MAX_AREA
    
    while True:
        area = random.randint(MIN_AREA, max_area)
        # Excluir 666 (nunca emitido)
        if area == 666:
            continue
        return area


def _generate_area_for_state(state: str) -> int:
    """
    Generate an area number from a specific state's historical range.
    
    Args:
        state: Two-letter state code (e.g., 'CA', 'NY')
    
    Returns:
        int: Valid area number for the state
    
    Raises:
        ValueError: If state code is invalid
    """
    ranges = get_area_ranges_for_state(state)
    if not ranges:
        valid_states = ", ".join(sorted(STATE_AREAS.keys()))
        raise ValueError(
            f"Estado '{state}' no encontrado. Estados validos: {valid_states}"
        )
    
    # Elegir un rango aleatorio de los disponibles para el estado
    start, end = random.choice(ranges)
    area = random.randint(start, end)
    # Verificar que no sea 666
    if area == 666:
        area = random.randint(start, end)
    return area


def generate_group() -> int:
    """
    Generate a valid Group Number (middle 2 digits).
    Range: 01-99 (nunca 00)
    """
    return random.randint(1, 99)


def generate_serial() -> int:
    """
    Generate a valid Serial Number (last 4 digits).
    Range: 0001-9999 (nunca 0000)
    """
    return random.randint(1, 9999)


def generate_ssn(
    randomized: bool = True,
    state: Optional[str] = None,
) -> dict:
    """
    Generate a SINGLE valid SSN.
    
    Args:
        randomized: If True (default), uses post-2011 randomization.
                    If False, uses historical pre-2011 ranges.
        state: Optional two-letter state code for area generation.
    
    Returns:
        dict with:
            - ssn: str (formatted: XXX-XX-XXXX)
            - area: int
            - group: int
            - serial: int
            - state: str or None
            - mode: str ('randomized', 'strict', or 'state')
            - generated_at: str (ISO timestamp)
    """
    area = generate_area(randomized=randomized, state=state)
    group = generate_group()
    serial = generate_serial()
    
    ssn_str = format_ssn(area, group, serial)
    ssn_num = area * 1000000 + group * 10000 + serial
    
    # Verificar que no caiga en rango publicitario
    while ADS_START <= ssn_num <= ADS_END:
        area = generate_area(randomized=randomized, state=state)
        group = generate_group()
        serial = generate_serial()
        ssn_str = format_ssn(area, group, serial)
        ssn_num = area * 1000000 + group * 10000 + serial
    
    # Determinar estado (si aplica)
    detected_state = state or get_state_for_area(area)
    if detected_state == "UNKNOWN" and randomized:
        detected_state = None  # Post-2011, no hay geolocalizacion confiable
    
    # Determinar modo
    if state:
        mode = f"state:{state}"
    elif randomized:
        mode = "randomized"
    else:
        mode = "strict"
    
    return {
        "ssn": ssn_str,
        "area": area,
        "group": group,
        "serial": serial,
        "state": detected_state,
        "mode": mode,
        "generated_at": datetime.now().isoformat(),
    }


def generate_batch(
    count: int = 10,
    randomized: bool = True,
    state: Optional[str] = None,
    unique: bool = True,
) -> List[dict]:
    """
    Generate MULTIPLE valid SSNs.
    
    Args:
        count: Number of SSNs to generate (default: 10)
        randomized: Post-2011 randomization mode
        state: Optional state filter
        unique: If True, ensures all SSNs are unique (default: True)
    
    Returns:
        List[dict]: List of SSN result dicts
    """
    results = []
    seen = set()
    max_attempts = count * 10  # Safety limit
    
    attempts = 0
    while len(results) < count and attempts < max_attempts:
        attempts += 1
        ssn_data = generate_ssn(randomized=randomized, state=state)
        
        if unique:
            if ssn_data["ssn"] not in seen:
                seen.add(ssn_data["ssn"])
                results.append(ssn_data)
        else:
            results.append(ssn_data)
    
    return results


def generate_with_details(
    count: int = 1,
    randomized: bool = True,
    state: Optional[str] = None,
    include_dob: bool = False,
    dob_range: Tuple[int, int] = (1950, 2005),
) -> List[dict]:
    """
    Generate SSNs with optional additional synthetic details.
    
    Args:
        count: Number of SSNs to generate
        randomized: Post-2011 randomization mode
        state: Optional state filter
        include_dob: If True, includes a random date of birth
        dob_range: Tuple of (min_year, max_year) for DOB generation
    
    Returns:
        List[dict]: SSN data with optional additional fields
    """
    results = generate_batch(count=count, randomized=randomized, state=state)
    
    if include_dob:
        for item in results:
            year = random.randint(dob_range[0], dob_range[1])
            month = random.randint(1, 12)
            max_day = 28  # Safe for all months
            day = random.randint(1, max_day)
            item["dob"] = f"{year:04d}-{month:02d}-{day:02d}"
    
    return results


def save_to_file(
    ssns: List[dict],
    filepath: str = "data/ssns_generated.json",
    format: str = "json",
) -> str:
    """
    Save generated SSNs to a file.
    
    Args:
        ssns: List of SSN dicts from generate_batch()
        filepath: Output file path
        format: 'json', 'csv', or 'txt'
    
    Returns:
        str: Absolute path to saved file
    """
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    
    if format == "json":
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(ssns, f, indent=2, ensure_ascii=False)
    
    elif format == "csv":
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("ssn,area,group,serial,state,mode,generated_at\n")
            for s in ssns:
                state = s.get("state") or ""
                mode = s.get("mode") or ""
                f.write(f"{s['ssn']},{s['area']},{s['group']},{s['serial']},{state},{mode},{s['generated_at']}\n")
    
    elif format == "txt":
        with open(filepath, "w", encoding="utf-8") as f:
            for s in ssns:
                state_info = f" [{s.get('state', '?')}]" if s.get('state') else ""
                f.write(f"{s['ssn']}{state_info}\n")
    
    return os.path.abspath(filepath)


def get_stats() -> dict:
    """Get statistics about the generator's capabilities."""
    historical_areas = len(get_valid_areas_flat())
    randomized_areas = RANDOM_MAX_AREA - 1  # excluye 0
    # Restar 666 y 900-999
    randomized_valid = randomized_areas - 1 - 100  # -666 y -900..-999
    
    return {
        "valid_ssns_historical": historical_areas * 99 * 9999,
        "valid_ssns_randomized": randomized_valid * 99 * 9999,
        "historical_areas": historical_areas,
        "randomized_areas": randomized_valid,
        "states_available": len(US_STATES),
        "state_codes": US_STATES,
        "total_possible_ssns_historical": historical_areas * 99 * 9999,
        "total_possible_ssns_randomized": randomized_valid * 99 * 9999,
    }
