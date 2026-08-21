"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  IDENTITY GENERATOR — Full Synthetic Identity Creation                     ║
║                                                                             ║
║  Genera identidades completas y coherentes:                                 ║
║  - Nombre + Apellido + SSN + DOB + Direccion + Telefono + Email            ║
║  - Todos los datos son coherentes por estado                               ║
║  - Opcion de incluir SSN validado                                           ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import random
from datetime import datetime, timedelta
from typing import Optional, List

from .identity_db import (
    get_random_first_name,
    get_random_last_name,
    get_random_address,
    get_random_phone,
    get_random_email,
)
from .ssn_generator import generate_ssn


def generate_identity(
    state: Optional[str] = None,
    include_ssn: bool = True,
    age_range: tuple = (18, 80),
    male: Optional[bool] = None,
    randomized_ssn: bool = True,
) -> dict:
    """
    Generate a complete synthetic identity with coherent data.
    
    Args:
        state: Two-letter state code. If None, random state.
        include_ssn: If True, generates a valid SSN.
        age_range: Tuple of (min_age, max_age).
        male: If True, male name. If False, female. If None, random.
        randomized_ssn: If True, post-2011 SSN. If False, historical.
    
    Returns:
        dict with full identity data
    """
    # Determine state
    if not state:
        from .ssn_generator import US_STATES
        state = random.choice(US_STATES)
    
    # Generate name
    first_name = get_random_first_name(male=male)
    last_name = get_random_last_name()
    gender = "Male" if male or (male is None and random.random() < 0.5) else "Female"
    
    # Generate DOB
    min_age, max_age = age_range
    days_in_range = max_age * 365 - min_age * 365
    random_days = random.randint(0, days_in_range)
    dob = datetime.now() - timedelta(days=(min_age * 365 + random_days))
    dob_str = dob.strftime("%Y-%m-%d")
    
    # Generate address
    address = get_random_address(state)
    
    # Generate phone
    phone = get_random_phone(state)
    
    # Generate email
    email = get_random_email(first_name, last_name)
    
    # Generate SSN
    ssn_data = None
    if include_ssn:
        ssn_data = generate_ssn(randomized=randomized_ssn, state=state)
    
    # Build result
    identity = {
        "first_name": first_name,
        "last_name": last_name,
        "full_name": f"{first_name} {last_name}",
        "gender": gender,
        "dob": dob_str,
        "age": datetime.now().year - dob.year - ((datetime.now().month, datetime.now().day) < (dob.month, dob.day)),
        "address": address,
        "phone": phone,
        "email": email,
    }
    
    if ssn_data:
        identity["ssn"] = ssn_data["ssn"]
        identity["ssn_data"] = ssn_data
    
    return identity


def generate_identity_batch(
    count: int = 10,
    state: Optional[str] = None,
    include_ssn: bool = True,
    age_range: tuple = (18, 80),
    unique: bool = True,
) -> List[dict]:
    """
    Generate multiple identities.
    
    Args:
        count: Number of identities to generate.
        state: Optional state filter.
        include_ssn: Include SSN with each identity.
        age_range: Age range.
        unique: Ensure unique identities.
    
    Returns:
        List of identity dicts
    """
    results = []
    seen_names = set()
    max_attempts = count * 20
    
    attempts = 0
    while len(results) < count and attempts < max_attempts:
        attempts += 1
        
        # Vary state if not specified to get diversity
        current_state = state
        if not current_state and len(results) > 0:
            from .ssn_generator import US_STATES
            current_state = random.choice(US_STATES)
        
        identity = generate_identity(
            state=current_state,
            include_ssn=include_ssn,
            age_range=age_range,
        )
        
        if unique:
            name_key = identity["full_name"].lower()
            ssn_key = identity.get("ssn", "")
            if name_key not in seen_names or (ssn_key and ssn_key not in seen_names):
                seen_names.add(name_key)
                if ssn_key:
                    seen_names.add(ssn_key)
                results.append(identity)
        else:
            results.append(identity)
    
    return results
