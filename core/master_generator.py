"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  🚀 MASTER GENERATOR — Unified All-in-One Profile Engine                   ║
║                                                                             ║
║  Genera un perfil COMPLETO con todos los parametros visibles:               ║
║                                                                             ║
║  ┌─────────────────────────────────────────────────────────────┐           ║
║  │  🚀 MASTER GENERATOR                                          │           ║
║  │  ├── Modo SSN: randomized / strict                           │           ║
║  │  ├── CC Issuer: visa / mc / amex / discover / random         │           ║
║  │  ├── CC Bank: chase / bofa / wells_fargo / random            │           ║
║  │  ├── Bank: chase / td_bank / random                          │           ║
║  │  ├── Fed District: 1-12 / random                             │           ║
║  │  ├── Account Length: 8-17                                    │           ║
║  │  ├── Include SSN? CC? Bank? Enrichment?                      │           ║
║  │  ├── State, Age Range, Count                                 │           ║
║  │  └── → Genera TODO en uno                                    │           ║
║  └─────────────────────────────────────────────────────────────┘           ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import random
from typing import Optional, List
from datetime import datetime


def generate_master_profile(
    count: int = 1,
    state: Optional[str] = None,
    age_range: tuple = (18, 80),
    include_ssn: bool = True,
    include_cc: bool = True,
    include_bank: bool = True,
    include_enrichment: bool = True,
    ssn_mode: str = "randomized",
    cc_issuer: Optional[str] = None,
    cc_bank: Optional[str] = None,
    bank_code: Optional[str] = None,
    fed_district: Optional[int] = None,
    account_length: int = 10,
    num_cards: int = 2,
    num_accounts: int = 1,
) -> dict:
    """
    Generate ONE complete master profile with ALL configuration options.
    
    This is the ultimate unified generator combining:
    - SSN Generator (with mode: randomized/strict)
    - Identity Generator
    - CC Generator (with issuer + bank selection)
    - Bank Account Generator (with bank + district + account length)
    - Enrichment Engine (education, occupation, income, credit, housing, vehicle)
    - Pattern Analysis
    
    Args:
        count: Number of profiles (1-10)
        state: Two-letter state code
        age_range: (min_age, max_age)
        include_ssn: Include SSN
        include_cc: Include credit cards
        include_bank: Include bank accounts
        include_enrichment: Include enrichment data
        ssn_mode: 'randomized' or 'strict'
        cc_issuer: 'visa', 'mastercard', 'amex', 'discover', or None for random
        cc_bank: Bank code for CC or None for random
        bank_code: Bank code for bank account or None for random
        fed_district: Fed district 1-12 or None for random
        account_length: Account number length 8-17
        num_cards: Number of credit cards per profile (1-3)
        num_accounts: Number of bank accounts per profile (1-2)
    
    Returns:
        Dict with complete profile data
    """
    from .enrichment import generate_enriched_identity
    
    age_min, age_max = age_range
    
    # ─── 1. Generate core identity (with SSN and enrichment) ────────────────
    base = generate_enriched_identity(
        state=state,
        age_range=age_range,
        include_ssn=include_ssn,
    )
    
    profile = {
        "generated_at": datetime.now().isoformat(),
        "version": "2.0",
        "config": {
            "ssn_mode": ssn_mode,
            "include_ssn": include_ssn,
            "include_cc": include_cc,
            "include_bank": include_bank,
            "include_enrichment": include_enrichment,
            "cc_issuer": cc_issuer or "random",
            "cc_bank": cc_bank or "random",
            "bank_code": bank_code or "random",
            "fed_district": fed_district or "random",
            "account_length": account_length,
        },
    }
    
    # ─── 2. Identity Block ──────────────────────────────────────────────────
    addr = base.get("address", {})
    identity = {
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
    
    if include_ssn:
        # Regenerate SSN with the specified mode
        from .ssn_generator import generate_ssn
        new_ssn = generate_ssn(randomized=(ssn_mode == "randomized"), state=state)
        identity["ssn"] = new_ssn["ssn"]
        identity["ssn_data"] = new_ssn
    
    profile["identity"] = identity
    
    # ─── 3. Enrichment Block ────────────────────────────────────────────────
    if include_enrichment:
        from .enrichment import enrich_identity
        enriched = enrich_identity(identity)
        
        employment = {
            "education": enriched.get("education", ""),
            "occupation": enriched.get("occupation", ""),
            "occupation_category": enriched.get("occupation_category", ""),
            "company": enriched.get("company", ""),
            "industry": enriched.get("industry", ""),
            "income": enriched.get("income", 0),
            "income_formatted": enriched.get("income_formatted", f"${enriched.get('income', 0):,}/year"),
        }
        profile["employment"] = employment
        
        financial_enrich = {
            "credit_score": enriched.get("credit_score", 0),
            "credit_category": enriched.get("credit_category", ""),
            "credit_label": enriched.get("credit_label", ""),
            "housing": enriched.get("housing", ""),
            "housing_type": enriched.get("housing_type", ""),
            "housing_status": enriched.get("housing_status", ""),
            "vehicle": enriched.get("vehicle", ""),
        }
    else:
        employment = {
            "education": "", "occupation": "", "company": "", "industry": "",
            "income": 0, "income_formatted": "$0/year",
        }
        profile["employment"] = employment
        financial_enrich = {
            "credit_score": 0, "credit_category": "", "housing": "", "vehicle": "",
        }
    
    # ─── 4. Financial Block ─────────────────────────────────────────────────
    financial = dict(financial_enrich)
    
    # Credit Cards
    if include_cc:
        from .cc_generator import generate_cc_batch
        
        # Build issuer pool
        if cc_issuer:
            issuers = [cc_issuer]
        else:
            issuers = ["visa", "mastercard", "amex", "discover"]
        
        # Build bank pool for CC
        if cc_bank:
            cc_bank_pool = [cc_bank]
        else:
            income = employment.get("income", 50000)
            if income > 120000:
                cc_bank_pool = ["chase", "citi", "amex", "capital_one"]
            elif income > 70000:
                cc_bank_pool = ["chase", "bofa", "citi", "capital_one", "wells_fargo"]
            else:
                cc_bank_pool = ["chase", "bofa", "wells_fargo", "us_bank", "td_bank"]
        
        cards = []
        issuers_used = set()
        for _ in range(min(max(num_cards, 1), 3)):
            available = [i for i in issuers if i not in issuers_used] or issuers
            issuer = random.choice(available)
            issuers_used.add(issuer)
            bank = random.choice(cc_bank_pool)
            
            from .cc_generator import generate_cc
            card = generate_cc(issuer=issuer, bank=bank)
            cards.append({
                "cc_formatted": card["cc_formatted"],
                "issuer": card["issuer_name"],
                "issuer_code": card["issuer"],
                "expiry": card["expiry"],
                "cvv": card["cvv"],
                "cardholder": identity.get("full_name", ""),
                "bank": card.get("bank_name", ""),
                "luhn_valid": card["luhn_valid"],
            })
        financial["credit_cards"] = cards
    
    # Bank Accounts
    if include_bank:
        from .bank_generator import generate_bank_account
        
        accounts = []
        for _ in range(min(max(num_accounts, 1), 2)):
            ba = generate_bank_account(
                bank_code=bank_code,
                fed_district=fed_district,
                account_length=account_length,
            )
            accounts.append({
                "routing": ba["routing_formatted"],
                "routing_raw": ba.get("routing", ""),
                "account": ba["account"],
                "account_masked": f"••••{ba['account'][-4:]}",
                "bank_name": ba["bank_name"],
                "bank_code": ba.get("bank_code", ""),
                "fed_district": ba.get("fed_district", ""),
                "fed_district_name": ba.get("fed_district_name", ""),
                "aba_valid": ba["aba_valid"],
                "aba_detail": ba.get("aba_detail", ""),
            })
        financial["bank_accounts"] = accounts
    
    profile["financial"] = financial
    
    # ─── 5. Analysis ────────────────────────────────────────────────────────
    from .pattern_engine import analyze_ssn_coherence, calculate_profile_completeness
    
    ssn_analysis = analyze_ssn_coherence(
        identity.get("ssn", ""),
        addr.get("state", ""),
    )
    completeness = calculate_profile_completeness(identity)
    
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
        "age": identity.get("age", 0),
        "income": employment.get("income", 0),
        "income_bracket": "Low" if employment.get("income", 0) < 40000
                         else "Lower-Middle" if employment.get("income", 0) < 70000
                         else "Middle" if employment.get("income", 0) < 100000
                         else "Upper-Middle" if employment.get("income", 0) < 150000
                         else "High",
        "has_ssn": include_ssn,
        "has_cc": include_cc and len(financial.get("credit_cards", [])) > 0,
        "has_bank": include_bank and len(financial.get("bank_accounts", [])) > 0,
        "has_enrichment": include_enrichment,
        "quality": quality,
    }
    
    return profile


def generate_master_batch(
    count: int = 1,
    state: Optional[str] = None,
    age_range: tuple = (18, 80),
    include_ssn: bool = True,
    include_cc: bool = True,
    include_bank: bool = True,
    include_enrichment: bool = True,
    ssn_mode: str = "randomized",
    cc_issuer: Optional[str] = None,
    cc_bank: Optional[str] = None,
    bank_code: Optional[str] = None,
    fed_district: Optional[int] = None,
    account_length: int = 10,
) -> List[dict]:
    """
    Generate MULTIPLE master profiles.
    
    Args:
        Same as generate_master_profile, plus count
        count: Number of profiles (1-10, default 1)
    
    Returns:
        List of profile dicts
    """
    results = []
    seen_names = set()
    attempts = 0
    max_attempts = count * 20
    
    while len(results) < min(count, 10) and attempts < max_attempts:
        attempts += 1
        
        # Vary state if not specified
        current_state = state
        if not current_state:
            from .ssn_generator import US_STATES
            current_state = random.choice(US_STATES)
        
        # Vary age within range
        if age_range:
            age_min, age_max = age_range
            age1 = random.randint(max(18, age_min), min(80, age_max))
            age2 = random.randint(max(18, age_min), min(80, age_max))
            profile_age = (min(age1, age2), max(age1, age2))
        else:
            profile_age = (18, 80)
        
        # Randomize some options for variety
        use_ssn = include_ssn
        cc_iss = cc_issuer
        if not cc_iss and include_cc:
            cc_iss = random.choice([None, "visa", "mastercard", "amex", "discover"])
            if cc_iss == "None":
                cc_iss = None
        
        profile = generate_master_profile(
            count=1,
            state=current_state,
            age_range=profile_age,
            include_ssn=use_ssn,
            include_cc=include_cc,
            include_bank=include_bank,
            include_enrichment=include_enrichment,
            ssn_mode=ssn_mode,
            cc_issuer=cc_iss or None,
            cc_bank=cc_bank,
            bank_code=bank_code,
            fed_district=fed_district,
            account_length=account_length,
        )
        
        name = profile.get("identity", {}).get("full_name", "")
        if name not in seen_names:
            seen_names.add(name)
            results.append(profile)
    
    return results
