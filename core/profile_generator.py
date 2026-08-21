"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  🏆 FULL PROFILE GENERATOR — Master Integration Engine                     ║
║                                                                             ║
║  Integra TODOS los modulos en un unico perfil completo:                     ║
║                                                                             ║
║  ┌───────────┐  ┌──────────┐  ┌──────────┐  ┌───────────┐                  ║
║  │  👤 SSN   │  │  💳 CC   │  │  🏦 Bank  │  │  📊 Enrich │                 ║
║  │  Gen     │→│  Gen     │→│  Gen     │→│  + Pattern│                 ║
║  └───────────┘  └──────────┘  └──────────┘  └───────────┘                  ║
║       │              │              │              │                        ║
║       └──────────────┴──────────────┴──────────────┘                        ║
║                              │                                              ║
║                              ▼                                              ║
║                   ┌──────────────────────┐                                  ║
║                   │   🏆 FULL PROFILE    │                                  ║
║                   │   (perfil unico con  │                                  ║
║                   │    todos los datos)  │                                  ║
║                   └──────────────────────┘                                  ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import random
from typing import Optional, List
from datetime import datetime


def generate_full_profile(
    state: Optional[str] = None,
    age_range: tuple = (18, 80),
    include_cc: bool = True,
    include_bank: bool = True,
    num_cards: int = 2,
    num_accounts: int = 1,
) -> dict:
    """
    Generate a COMPLETE profile integrating ALL modules.
    
    This is the master function that orchestrates:
    1. Identity Generation (name, DOB, address, phone, email)
    2. SSN Generation (valid, state-coherent)
    3. Enrichment (education, occupation, income, company, credit, housing, vehicle)
    4. Credit Cards (Luhn-valid, aligned with income/state)
    5. Bank Accounts (ABA-valid routing + account numbers)
    6. Pattern Analysis (SSN coherence, profile completeness)
    7. Summary metrics
    
    Args:
        state: Two-letter state code. If None, random state.
        age_range: Tuple of (min_age, max_age).
        include_cc: Include credit cards in profile.
        include_bank: Include bank accounts in profile.
        num_cards: Number of credit cards (1-3).
        num_accounts: Number of bank accounts (1-2).
    
    Returns:
        dict: Complete profile with all data organized in categories.
    """
    # ─── 1. Generate Identity + SSN + Enrichment ────────────────────────────
    from .enrichment import generate_enriched_identity
    base = generate_enriched_identity(
        state=state,
        age_range=age_range,
        include_ssn=True,
    )
    
    profile = {
        "generated_at": datetime.now().isoformat(),
        "version": "1.0",
    }
    
    # ─── 2. Identity Block ──────────────────────────────────────────────────
    addr = base.get("address", {})
    profile["identity"] = {
        "full_name": base.get("full_name", ""),
        "first_name": base.get("first_name", ""),
        "last_name": base.get("last_name", ""),
        "gender": base.get("gender", ""),
        "age": base.get("age", 0),
        "dob": base.get("dob", ""),
        "ssn": base.get("ssn", ""),
        "phone": base.get("phone", ""),
        "email": base.get("email", ""),
        "address": {
            "street": addr.get("street", ""),
            "city": addr.get("city", ""),
            "state": addr.get("state", ""),
            "zip": addr.get("zip", ""),
        },
    }
    
    # ─── 3. Employment & Education Block ────────────────────────────────────
    profile["employment"] = {
        "education": base.get("education", ""),
        "occupation": base.get("occupation", ""),
        "occupation_category": base.get("occupation_category", ""),
        "company": base.get("company", ""),
        "industry": base.get("industry", ""),
        "income": base.get("income", 0),
        "income_formatted": f"${base.get('income', 0):,}/year",
    }
    
    # ─── 4. Financial Block ─────────────────────────────────────────────────
    financial = {
        "credit_score": base.get("credit_score", 0),
        "credit_category": base.get("credit_category", ""),
        "credit_label": base.get("credit_label", ""),
    }
    
    # Credit Cards
    if include_cc:
        from .cc_generator import generate_cc
        
        # Pick banks that align with the person's income level
        income = base.get("income", 50000)
        if income > 120000:
            bank_pool = ["chase", "citi", "amex", "capital_one"]
        elif income > 70000:
            bank_pool = ["chase", "bofa", "citi", "capital_one", "wells_fargo"]
        else:
            bank_pool = ["chase", "bofa", "wells_fargo", "us_bank", "td_bank"]
        
        cards = []
        issuers_used = set()
        for _ in range(min(max(num_cards, 1), 3)):
            # Prefer different issuers for variety
            available = ["visa", "mastercard", "amex", "discover"]
            available = [i for i in available if i not in issuers_used] or available
            issuer = random.choice(available)
            issuers_used.add(issuer)
            
            bank = random.choice(bank_pool)
            card = generate_cc(issuer=issuer, bank=bank)
            cards.append({
                "cc_formatted": card["cc_formatted"],
                "issuer": card["issuer_name"],
                "expiry": card["expiry"],
                "cvv": card["cvv"],
                "cardholder": base.get("full_name", ""),
                "bank": card.get("bank_name", ""),
                "luhn_valid": card["luhn_valid"],
            })
        financial["credit_cards"] = cards
    
    # Bank Accounts
    if include_bank:
        from .bank_generator import generate_bank_account
        
        # Pick a bank that makes sense for the state
        state_code = addr.get("state", "").upper()
        state_bank_map = {
            "NY": "chase", "NJ": "chase", "CT": "chase",
            "CA": "wells_fargo", "WA": "wells_fargo", "OR": "wells_fargo",
            "NC": "bofa", "SC": "bofa", "GA": "bofa",
            "TX": "bofa", "FL": "bofa",
            "IL": "chase", "MI": "chase",
            "PA": "pnc",
            "MN": "us_bank", "WI": "us_bank", "IA": "us_bank",
            "MA": "td_bank", "ME": "td_bank", "NH": "td_bank",
            "VA": "capital_one", "MD": "capital_one",
            # Ohio: balance between Chase (regional) and PNC (neighboring)
        }
        oh_banks = ["chase", "pnc"]
        # Handle Ohio specially (maps to both Chase and PNC)
        if state_code == "OH":
            preferred_bank = random.choice(oh_banks)
        else:
            preferred_bank = state_bank_map.get(state_code)
        
        accounts = []
        for _ in range(min(max(num_accounts, 1), 2)):
            if preferred_bank and random.random() < 0.6:
                bank_code = preferred_bank
            else:
                bank_code = random.choice(["chase", "bofa", "wells_fargo", "td_bank", "capital_one"])
            
            ba = generate_bank_account(bank_code=bank_code)
            accounts.append({
                "routing": ba["routing_formatted"],
                "account": ba["account"],
                "bank_name": ba["bank_name"],
                "aba_valid": ba["aba_valid"],
            })
        financial["bank_accounts"] = accounts
    
    # Housing & Vehicle
    financial["housing"] = base.get("housing", "")
    financial["housing_type"] = base.get("housing_type", "")
    financial["housing_status"] = base.get("housing_status", "")
    financial["vehicle"] = base.get("vehicle", "")
    
    profile["financial"] = financial
    
    # ─── 5. Coherence & Pattern Analysis ────────────────────────────────────
    from .pattern_engine import analyze_ssn_coherence, calculate_profile_completeness
    
    ssn_analysis = analyze_ssn_coherence(
        base.get("ssn", ""),
        addr.get("state", ""),
    )
    
    completeness = calculate_profile_completeness(base)
    
    # Calculate overall quality score
    if isinstance(ssn_analysis, dict) and "error" not in ssn_analysis:
        ssn_score = ssn_analysis.get("score", 0)
    else:
        ssn_score = 50
    completeness_score = completeness.get("score", 0)
    
    quality_score = int(ssn_score * 0.3 + completeness_score * 0.7)
    if quality_score >= 90:
        quality = "🏆 Premium"
    elif quality_score >= 75:
        quality = "✅ High Quality"
    elif quality_score >= 50:
        quality = "⚠️ Standard"
    else:
        quality = "❌ Low Quality"
    
    profile["analysis"] = {
        "ssn_coherence": ssn_analysis.get("coherence", "N/A"),
        "ssn_score": ssn_score,
        "completeness": completeness_score,
        "quality_score": quality_score,
        "quality_label": quality,
        "completed_fields": completeness.get("present", 0),
        "total_fields": completeness.get("total_fields", 0),
        "missing_fields": completeness.get("missing_fields", []),
    }
    
    # ─── 6. Summary ─────────────────────────────────────────────────────────
    profile["summary"] = {
        "state": addr.get("state", ""),
        "age_group": "18-24" if base.get("age", 0) < 25 
                    else "25-34" if base.get("age", 0) < 35
                    else "35-44" if base.get("age", 0) < 45
                    else "45-54" if base.get("age", 0) < 55
                    else "55-64" if base.get("age", 0) < 65
                    else "65+",
        "income_bracket": "Low" if base.get("income", 0) < 40000
                         else "Lower-Middle" if base.get("income", 0) < 70000
                         else "Middle" if base.get("income", 0) < 100000
                         else "Upper-Middle" if base.get("income", 0) < 150000
                         else "High" if base.get("income", 0) < 250000
                         else "Very High",
        "credit_tier": base.get("credit_category", ""),
        "has_cc": include_cc and len(financial.get("credit_cards", [])) > 0,
        "has_bank": include_bank and len(financial.get("bank_accounts", [])) > 0,
    }
    
    return profile


def generate_full_profile_batch(
    count: int = 5,
    state: Optional[str] = None,
    age_range: tuple = (18, 80),
    include_cc: bool = True,
    include_bank: bool = True,
) -> List[dict]:
    """
    Generate multiple complete profiles.
    
    Args:
        count: Number of profiles.
        state: Optional state filter.
        age_range: Age range tuple.
        include_cc: Include credit cards.
        include_bank: Include bank accounts.
    
    Returns:
        List of profile dicts.
    """
    results = []
    seen_names = set()
    attempts = 0
    max_attempts = count * 20
    
    while len(results) < count and attempts < max_attempts:
        attempts += 1
        
        profile = generate_full_profile(
            state=state,
            age_range=age_range,
            include_cc=include_cc,
            include_bank=include_bank,
        )
        
        name = profile.get("identity", {}).get("full_name", "")
        if name not in seen_names:
            seen_names.add(name)
            results.append(profile)
    
    return results
