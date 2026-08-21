"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  VALIDATOR — SSN Validation Engine                                        ║
║                                                                             ║
║  Verifica SSNs contra las reglas oficiales del SSA:                        ║
║  - Formato: XXX-XX-XXXX                                                    ║
║  - Area: 001-899 (NUNCA 000, 666, 900-999)                                ║
║  - Group: 01-99 (NUNCA 00)                                                 ║
║  - Serial: 0001-9999 (NUNCA 0000)                                          ║
║  - Advertising range: 987-65-4320 a 987-65-4329 (INVALIDOS)               ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import re
from typing import Optional, Tuple


# ─── Constants ──────────────────────────────────────────────────────────────

SSN_PATTERN = re.compile(r"^(\d{3})-?(\d{2})-?(\d{4})$")
SSN_DISPLAY = re.compile(r"^\d{3}-\d{2}-\d{4}$")

# Áreas NUNCA válidas
BLOCKED_AREAS = {0, 666}  # 0 (como 000) y 666
RESERVED_AREAS = set(range(900, 1000))  # 900-999 para ITINs, etc.

# Rango publicitario famoso (nunca emitido)
ADS_RANGE_START = 987654320
ADS_RANGE_END = 987654329

# Rango de área válido histórico (pre-2011)
HISTORICAL_AREA_MAX = 772

# Rango de área válido post-randomización
RANDOM_AREA_MAX = 899


# ─── Validation Functions ───────────────────────────────────────────────────

def validate_ssn(ssn: str, strict: bool = False) -> dict:
    """
    Valida un SSN contra todas las reglas oficiales del SSA.
    
    Args:
        ssn: SSN string en formato 'XXX-XX-XXXX' o 'XXXXXXXXX'
        strict: Si True, valida contra reglas pre-2011 (areas historicas)
    
    Returns:
        dict con:
            - valid: bool
            - errors: list[str] — lista de errores encontrados
            - parsed: tuple (area, group, serial) o None
            - formatted: str o None
    """
    result = {
        "valid": False,
        "errors": [],
        "parsed": None,
        "formatted": None,
    }
    
    # ─── Formato ───────────────────────────────────────────────
    match = SSN_PATTERN.match(ssn.strip())
    if not match:
        result["errors"].append(
            "Formato invalido. Use: NNN-NN-NNNN o NNNNNNNNN (9 digitos)"
        )
        return result
    
    area = int(match.group(1))
    group = int(match.group(2))
    serial = int(match.group(3))
    
    result["parsed"] = (area, group, serial)
    result["formatted"] = f"{area:03d}-{group:02d}-{serial:04d}"
    
    # ─── Reglas de Validacion ──────────────────────────────────
    
    # 1. Area Number: nunca 000
    if area == 0:
        result["errors"].append("Area 000: Nunca emitido por el SSA")
    
    # 2. Area Number: nunca 666
    if area == 666:
        result["errors"].append("Area 666: Nunca emitido por el SSA")
    
    # 3. Area Number: nunca 900-999
    if 900 <= area <= 999:
        result["errors"].append(
            f"Area {area}: 900-999 son reservados para ITINs, nunca para SSNs"
        )
    
    # 4. Strict mode: area debe estar dentro del rango historico
    if strict and area > HISTORICAL_AREA_MAX and area < 900:
        result["errors"].append(
            f"Area {area}: Fuera del rango historico pre-2011 (001-{HISTORICAL_AREA_MAX})"
        )
    
    # 5. Group Number: nunca 00
    if group == 0:
        result["errors"].append("Group 00: Nunca emitido por el SSA")
    
    # 6. Serial Number: nunca 0000
    if serial == 0:
        result["errors"].append("Serial 0000: Nunca emitido por el SSA")
    
    # 7. Advertising range: 987-65-4320 a 987-65-4329
    ssn_num = area * 1000000 + group * 10000 + serial
    if ADS_RANGE_START <= ssn_num <= ADS_RANGE_END:
        result["errors"].append(
            f"{result['formatted']}: Rango publicitario (987-65-4320 a 987-65-4329)"
        )
    
    # ─── Determinar resultado ──────────────────────────────────
    if not result["errors"]:
        result["valid"] = True
    
    return result


def is_valid_ssn(ssn: str, strict: bool = False) -> bool:
    """Check if an SSN is valid. Returns True/False."""
    return validate_ssn(ssn, strict)["valid"]


def explain_errors(ssn: str) -> str:
    """
    Validate an SSN and return a human-readable explanation.
    Useful for CLI / interactive use.
    """
    result = validate_ssn(ssn)
    if result["valid"]:
        return f"✅ {result['formatted']} — SSN VALIDO (cumple todas las reglas del SSA)"
    
    lines = [f"❌ {result['formatted'] or ssn} — SSN INVALIDO:"]
    for err in result["errors"]:
        lines.append(f"   • {err}")
    return "\n".join(lines)


def parse_ssn(ssn: str) -> Optional[Tuple[int, int, int]]:
    """
    Parse an SSN string into components.
    Returns (area, group, serial) or None if format is invalid.
    """
    match = SSN_PATTERN.match(ssn.strip())
    if not match:
        return None
    return (int(match.group(1)), int(match.group(2)), int(match.group(3)))
