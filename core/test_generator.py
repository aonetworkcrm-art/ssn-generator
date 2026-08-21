"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  TESTS — SSN Generator Unit Tests                                         ║
║  Ejecutar: python -m core.test_generator                                   ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.validator import validate_ssn, is_valid_ssn, explain_errors
from core.ssn_generator import (
    generate_ssn,
    generate_batch,
    generate_with_details,
    generate_area,
    generate_group,
    generate_serial,
)
from core.state_data import get_state_for_area, format_ssn

# ─── Colors for test output ─────────────────────────────────────────────────
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
END = "\033[0m"

passed = 0
failed = 0


def assert_test(name, condition, detail=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"  {GREEN}✅ PASS{END} {name}")
    else:
        failed += 1
        print(f"  {RED}❌ FAIL{END} {name} — {detail}")


def run_tests():
    """Run all tests."""
    global passed, failed
    
    print(f"\n  {YELLOW}═══ SSN GENERATOR TESTS ═══{END}\n")
    
    # ─── VALIDATION TESTS ─────────────────────────────────────
    print(f"  {YELLOW}--- Validation Tests ---{END}")
    
    # Valid SSN
    r = validate_ssn("123-45-6789")
    assert_test("Valid SSN format passes", r["valid"])
    
    # Invalid area 000
    r = validate_ssn("000-45-6789")
    assert_test("Area 000 is invalid", not r["valid"])
    
    # Invalid area 666
    r = validate_ssn("666-45-6789")
    assert_test("Area 666 is invalid", not r["valid"])
    
    # Invalid area 900
    r = validate_ssn("900-45-6789")
    assert_test("Area 900 is invalid", not r["valid"])
    
    # Invalid group 00
    r = validate_ssn("123-00-6789")
    assert_test("Group 00 is invalid", not r["valid"])
    
    # Invalid serial 0000
    r = validate_ssn("123-45-0000")
    assert_test("Serial 0000 is invalid", not r["valid"])
    
    # Advertising range
    r = validate_ssn("987-65-4320")
    assert_test("987-65-4320 is advertising range", not r["valid"])
    
    # Advertising range upper
    r = validate_ssn("987-65-4329")
    assert_test("987-65-4329 is advertising range", not r["valid"])
    
    # Invalid format
    r = validate_ssn("12-34-5678")
    assert_test("Invalid format (too short)", not r["valid"])
    
    r = validate_ssn("1234-56-7890")
    assert_test("Invalid format (too long)", not r["valid"])
    
    r = validate_ssn("abc-def-ghij")
    assert_test("Invalid format (letters)", not r["valid"])
    
    # Compact format
    r = validate_ssn("123456789")
    assert_test("Compact format (123456789) is valid", r["valid"])
    
    # is_valid_ssn helper
    assert_test("is_valid_ssn helper works", is_valid_ssn("123-45-6789"))
    assert_test("is_valid_ssn detects invalid", not is_valid_ssn("666-45-6789"))
    
    # explain_errors
    err_msg = explain_errors("666-45-6789")
    assert_test("explain_errors returns string for invalid", "INVALIDO" in err_msg)
    err_msg = explain_errors("123-45-6789")
    assert_test("explain_errors returns string for valid", "VALIDO" in err_msg)
    
    # ─── GENERATION TESTS ──────────────────────────────────────
    print(f"\n  {YELLOW}--- Generation Tests ---{END}")
    
    # Single SSN
    ssn = generate_ssn()
    assert_test(f"Generated SSN valid: {ssn['ssn']}", is_valid_ssn(ssn['ssn']))
    assert_test("SSN has area", 1 <= ssn['area'] <= 899)
    assert_test("SSN has group", 1 <= ssn['group'] <= 99)
    assert_test("SSN has serial", 1 <= ssn['serial'] <= 9999)
    assert_test("SSN formatted correctly", len(ssn['ssn']) == 11)  # XXX-XX-XXXX
    
    # Strict mode
    ssn_strict = generate_ssn(randomized=False)
    assert_test(f"Strict SSN valid: {ssn_strict['ssn']}", is_valid_ssn(ssn_strict['ssn']))
    assert_test("Strict area ≤ 772", ssn_strict['area'] <= 772)
    
    # State mode
    ssn_state = generate_ssn(state="CA")
    assert_test(f"California SSN valid: {ssn_state['ssn']}", is_valid_ssn(ssn_state['ssn']))
    # Area should be in California range
    ca_area = ssn_state['area']
    california_ranges = [(545, 573), (602, 626)]
    in_range = any(start <= ca_area <= end for start, end in california_ranges)
    assert_test(f"California area {ca_area} in CA range", in_range)
    
    # Batch generation
    batch = generate_batch(count=50)
    assert_test(f"Batch of 50 generated {len(batch)}", len(batch) == 50)
    all_valid = all(is_valid_ssn(s['ssn']) for s in batch)
    assert_test("All batch SSNs valid", all_valid)
    all_unique = len(set(s['ssn'] for s in batch)) == 50
    assert_test("All batch SSNs unique", all_unique)
    
    # Batch with state
    batch_state = generate_batch(count=10, state="NY")
    assert_test(f"NY batch: {len(batch_state)} generated", len(batch_state) == 10)
    all_valid_ny = all(is_valid_ssn(s['ssn']) for s in batch_state)
    assert_test("All NY SSNs valid", all_valid_ny)
    
    # With DOB
    with_dob = generate_with_details(count=5, include_dob=True)
    assert_test(f"DOB batch: {len(with_dob)} generated", len(with_dob) == 5)
    all_have_dob = all('dob' in s for s in with_dob)
    assert_test("All have DOB field", all_have_dob)
    
    # ─── STATISTICS TESTS ──────────────────────────────────────
    print(f"\n  {YELLOW}--- Statistics Tests ---{END}")
    
    from core.ssn_generator import get_stats
    stats = get_stats()
    assert_test("Stats has historical count", stats['total_possible_ssns_historical'] > 0)
    assert_test("Stats has randomized count", stats['total_possible_ssns_randomized'] > 0)
    assert_test("Stats has states count", stats['states_available'] > 0)
    
    # ─── EDGE CASES ────────────────────────────────────────────
    print(f"\n  {YELLOW}--- Edge Cases ---{END}")
    
    # Generate many and check no invalid
    many_ssns = generate_batch(count=500, randomized=True)
    invalid = [s for s in many_ssns if not is_valid_ssn(s['ssn'])]
    assert_test(f"0 invalid in 500 random SSNs", len(invalid) == 0, f"Found {len(invalid)} invalid")
    
    # Check no 666 in many iterations
    has_666 = any(s['area'] == 666 for s in many_ssns)
    assert_test("No area 666 generated", not has_666)
    
    # Check no advertising range
    has_ad = any(s['ssn'] == "987-65-4320" for s in many_ssns)
    assert_test("No advertising SSN generated", not has_ad)
    
    # Check state lookup
    state = get_state_for_area(545)
    assert_test(f"Area 545 → California", state == "CA", f"Got {state}")
    state = get_state_for_area(1)
    assert_test(f"Area 001 → New Hampshire or New York", state in ("NH", "NY"), f"Got {state}")
    state = get_state_for_area(900)
    assert_test(f"Area 900 → UNKNOWN", state == "UNKNOWN")
    
    # ─── RESULTS ───────────────────────────────────────────────
    total = passed + failed
    print(f"\n  {'═' * 40}")
    print(f"  Resultados: {GREEN}{passed} passed{END} / {RED}{failed} failed{END} / {total} total")
    print(f"  {'═' * 40}\n")
    
    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
