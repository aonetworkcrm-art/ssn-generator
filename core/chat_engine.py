"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  💬 AI CHAT ENGINE — Natural Language Profile Assistant                    ║
║                                                                             ║
║  Interpreta comandos en lenguaje natural y los enruta a los generadores     ║
║  correspondientes.                                                          ║
║                                                                             ║
║  Ejemplos:                                                                  ║
║    "Give me 5 profiles in California" → generate_full_profile_batch()       ║
║    "Dame 3 tarjetas de crédito visa"  → generate_cc_batch()                 ║
║    "Generate an identity for a 30yo male in TX" → generate_identity()       ║
║    "Analyze SSN 123-45-6789" → analyze_ssn_coherence()                      ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import re
import random
from typing import Optional, List, Dict, Any


# ─── Known entities ─────────────────────────────────────────────────────────

STATE_ALIASES = {
    "alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR",
    "california": "CA", "colorado": "CO", "connecticut": "CT",
    "delaware": "DE", "district of columbia": "DC", "washington dc": "DC",
    "florida": "FL", "georgia": "GA", "hawaii": "HI", "idaho": "ID",
    "illinois": "IL", "indiana": "IN", "iowa": "IA", "kansas": "KS",
    "kentucky": "KY", "louisiana": "LA", "maine": "ME", "maryland": "MD",
    "massachusetts": "MA", "michigan": "MI", "minnesota": "MN",
    "mississippi": "MS", "missouri": "MO", "montana": "MT", "nebraska": "NE",
    "nevada": "NV", "new hampshire": "NH", "new jersey": "NJ",
    "new mexico": "NM", "new york": "NY", "north carolina": "NC",
    "north dakota": "ND", "ohio": "OH", "oklahoma": "OK", "oregon": "OR",
    "pennsylvania": "PA", "rhode island": "RI", "south carolina": "SC",
    "south dakota": "SD", "tennessee": "TN", "texas": "TX", "utah": "UT",
    "vermont": "VT", "virginia": "VA", "washington": "WA",
    "west virginia": "WV", "wisconsin": "WI", "wyoming": "WY",
    "puerto rico": "PR", "guam": "GU",
}

INTENT_PATTERNS = [
    # ── Analysis (MUST come before SSN/Profile — "analyze SSN" should not match SSN) ──
    (r"\b(analyz|analiz|check|verific|validate|valida)", "analyze"),
    (r"\b(pattern|patron|coherencia)", "analyze"),

    # ── Enrichment (MUST come before Profile — "enrich a profile" should not match Profile) ──
    (r"\b(enrich|enriquec)", "enrich"),
    (r"\b(employment|ocupacion|trabajo|salario)", "enrich"),

    # ── Survey ──
    (r"\b(survey|encuesta|proof|antifiltro)", "survey"),

    # ── Credit Cards (specific issuers first) ──
    (r"\b(visa|mastercard|amex|discover)", "cc"),
    (r"\b(credit\s*card|cc|tarjeta|credito)", "cc"),
    (r"\btarjetas?\s*(de\s*)?credito", "cc"),

    # ── Bank Accounts ──
    (r"\b(bank\s*account|cuenta\s*bancaria|routing)", "bank"),
    (r"\b(cuenta|banco)", "bank"),
    (r"\bbank\b", "bank"),

    # ── Identities ──
    (r"\bidentit(y|ies|ad|ades)", "identity"),
    (r"\b(id|ids)\b", "identity"),
    (r"\bdame\s*(una\s*)?persona|crea?\s*una?\s*identidad", "identity"),

    # ── Profiles (Full Profile) — comes after more specific intents ──
    (r"\b(full\s*)?profile|perfil\s*(completo|completo)", "profile"),
    (r"\bcomplete\s*(profile|identity)", "profile"),
    (r"\btodo\s*(en\s*uno|completo)", "profile"),
    (r"\bgenerate\s*(a\s*)?person|crea?\s*(una\s*)?persona", "profile"),

    # ── SSNs (comes after analyze, so "analyze SSN" doesn't match SSN first) ──
    (r"\b(ssn|social\s*security)", "ssn"),
    (r"\bnumero\s*(de\s*)?seguro\s*(social)?", "ssn"),
    (r"\bvalid\s*(ssn|numero)", "ssn"),

    # ── Help ──
    (r"\b(help|ayuda|comandos|que\s*puedes?\s*hacer)", "help"),

    # ── Greeting ──
    (r"\b(hola|hello|hi|buenas|saludos)", "greeting"),
]


def extract_count(text: str) -> Optional[int]:
    """Extract a count from text. Returns None if not found."""
    # Pattern: "5 profiles", "10 identities", "3 SSNs", "3 credit cards"
    patterns = [
        r"(\d+)\s*\w*\s*(profiles?|perfiles?|identit|ssns?|cards?|tarjetas?|cuentas?|accounts?)",
        r"(profiles?|perfiles?|identit|ssns?|cards?|tarjetas?|cuentas?|accounts?)\s*(\d+)",
        r"(\d+)\s*$",
        r"make\s*(\d+)|give\s*me\s*(\d+)|dame\s*(\d+)|crea?\s*(\d+)",
        r"(\d+)\s*(de|new|random|more)",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            for g in m.groups():
                if g and g.isdigit():
                    val = int(g)
                    return max(1, min(val, 50))
    return None


def extract_state(text: str) -> Optional[str]:
    """Extract a US state from text. Returns two-letter code or None."""
    # Direct two-letter code
    m = re.search(r"\b([A-Z]{2})\b", text)
    if m:
        code = m.group(1).upper()
        if code in STATE_ALIASES.values():
            return code

    # Full state name
    text_lower = text.lower()
    for name, code in STATE_ALIASES.items():
        if name in text_lower:
            return code

    # Patterns like "in California", "de Texas", "for NY"
    m = re.search(r"(?:in|for|de|en|from)\s+([A-Za-z\s]+?)(?:\s|$|,|\.)", text)
    if m:
        candidate = m.group(1).strip().lower()
        if candidate in STATE_ALIASES:
            return STATE_ALIASES[candidate]

    return None


def extract_age_range(text: str) -> Optional[tuple]:
    """Extract age range from text. Returns (min, max) or None."""
    # "between 25 and 35" / "25-35" / "ages 25 to 35"
    m = re.search(r"(?:between|ages?|aged?|de\s*)?\s*(\d+)\s*(?:-|to|and|a|y)\s*(\d+)", text, re.IGNORECASE)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return (min(a, b), max(a, b))

    # "young" / "joven" → 18-30
    if re.search(r"\b(young|joven|student|estudiante)", text, re.IGNORECASE):
        return (18, 30)

    # "old" / "mayor" / "senior" → 50-75
    if re.search(r"\b(old|mayor|senior|elder|anciano)", text, re.IGNORECASE):
        return (50, 75)

    # "middle" / "adult" / "adulto" → 30-50
    if re.search(r"\b(middle|adult|adulto|mid)", text, re.IGNORECASE):
        return (30, 50)

    return None


def extract_gender(text: str) -> Optional[str]:
    """Extract gender preference."""
    if re.search(r"\b(male|hombre|man|masculino|chico)", text, re.IGNORECASE):
        return "male"
    if re.search(r"\b(female|mujer|woman|femenino|chica)", text, re.IGNORECASE):
        return "female"
    return None


def extract_issuer(text: str) -> Optional[str]:
    """Extract card issuer."""
    if re.search(r"\bvisa\b", text, re.IGNORECASE):
        return "visa"
    if re.search(r"\bmastercard\b", text, re.IGNORECASE):
        return "mastercard"
    if re.search(r"\b(amex|american\s*express)\b", text, re.IGNORECASE):
        return "amex"
    if re.search(r"\bdiscover\b", text, re.IGNORECASE):
        return "discover"
    return None


def extract_bank(text: str) -> Optional[str]:
    """Extract bank name."""
    if re.search(r"\bchase\b", text, re.IGNORECASE):
        return "chase"
    if re.search(r"\b(bank\s*of\s*america|bofa|b\.?o\.?a\.?)\b", text, re.IGNORECASE):
        return "bofa"
    if re.search(r"\bwells\s*fargo\b", text, re.IGNORECASE):
        return "wells_fargo"
    if re.search(r"\bcit(i|bank)\b", text, re.IGNORECASE):
        return "citi"
    if re.search(r"\btd\s*bank\b", text, re.IGNORECASE):
        return "td_bank"
    if re.search(r"\bcapital\s*one\b", text, re.IGNORECASE):
        return "capital_one"
    if re.search(r"\bus\s*bank\b", text, re.IGNORECASE):
        return "us_bank"
    if re.search(r"\bpnc\b", text, re.IGNORECASE):
        return "pnc"
    return None


def extract_idea(text: str) -> Optional[str]:
    """Extract 'with CC' / 'with bank' / 'without CC' ideas."""
    has_cc = None
    has_bank = None

    if re.search(r"(?:with|con|include|incluye)\s*(?:cc|credit\s*card|tarjeta)", text, re.IGNORECASE):
        has_cc = True
    if re.search(r"(?:without|sin|no|exclude|excluye)\s*(?:cc|credit\s*card|tarjeta)", text, re.IGNORECASE):
        has_cc = False
    if re.search(r"(?:with|con|include|incluye)\s*(?:bank|cuenta)", text, re.IGNORECASE):
        has_bank = True
    if re.search(r"(?:without|sin|no|exclude|excluye)\s*(?:bank|cuenta)", text, re.IGNORECASE):
        has_bank = False

    return has_cc, has_bank


def classify_intent(text: str) -> str:
    """Classify the user's intent from natural language text."""
    text_lower = text.lower().strip()

    for pattern, intent in INTENT_PATTERNS:
        if re.search(pattern, text_lower):
            return intent

    return "unknown"


def generate_presets() -> List[Dict[str, str]]:
    """Generate quick-action presets for the chat UI."""
    return [
        {"label": "🏆 Full Profile", "text": "Generate a complete full profile in California"},
        {"label": "👤 Identity + SSN", "text": "Give me 5 identities with SSN in Texas"},
        {"label": "💳 Visa Cards", "text": "Generate 3 Visa credit cards"},
        {"label": "🏦 Chase Account", "text": "Create a Chase bank account"},
        {"label": "📊 Enriched 30yo", "text": "Enrich a profile for a 30 year old in NY"},
        {"label": "🎲 5 SSNs", "text": "Generate 5 SSNs for Florida"},
        {"label": "🔍 Analyze 078-05-1120", "text": "Analyze SSN 078-05-1120"},
        {"label": "🛡️ Survey SSNs", "text": "Generate 3 survey-proof SSNs"},
        {"label": "🧑‍💼 Executive", "text": "Full profile for a 45 year old male executive in NY with CC and bank"},
        {"label": "👩‍🎓 Young Female", "text": "Profile for a young female student in California"},
    ]


def process_message(text: str) -> Dict[str, Any]:
    """
    Process a chat message and generate a response.
    
    Args:
        text: The user's message in natural language.
    
    Returns:
        dict with:
            - action: the intent type
            - message: friendly response text
            - params: parameters for the generator
            - preview: optional preview data
    """
    text_clean = text.strip()
    intent = classify_intent(text_clean)

    count = extract_count(text_clean) or 1
    state = extract_state(text_clean)
    age_range = extract_age_range(text_clean)
    gender = extract_gender(text_clean)
    issuer = extract_issuer(text_clean)
    bank = extract_bank(text_clean)
    has_cc, has_bank = extract_idea(text_clean)

    state_str = f" in **{state}**" if state else ""
    count_str = f" **{count}**" if count > 1 else " **1**"
    age_str = f" aged {age_range[0]}-{age_range[1]}" if age_range else ""
    gender_str = f" {gender}" if gender else ""

    # ── Route to generators ──
    if intent == "profile":
        return _handle_profile(count, state, age_range, has_cc, has_bank)

    elif intent == "ssn":
        return _handle_ssn(count, state)

    elif intent == "identity":
        return _handle_identity(count, state, age_range, gender)

    elif intent == "cc":
        return _handle_cc(count, issuer, bank)

    elif intent == "bank":
        return _handle_bank(count, bank)

    elif intent == "enrich":
        return _handle_enrich(count, state, age_range)

    elif intent == "survey":
        return _handle_survey(count, state)

    elif intent == "analyze":
        return _handle_analyze(text_clean)

    elif intent == "help":
        return _handle_help()

    elif intent == "greeting":
        return _handle_greeting()

    else:
        return _handle_unknown()


def _handle_profile(count, state, age_range, has_cc, has_bank):
    """Route to Full Profile Generator."""
    from .profile_generator import generate_full_profile_batch

    if age_range is None:
        age_range = (25, 55)

    if has_cc is None:
        has_cc = True
    if has_bank is None:
        has_bank = True

    profiles = generate_full_profile_batch(
        count=count,
        state=state,
        age_range=age_range,
        include_cc=has_cc,
        include_bank=has_bank,
    )

    names = [p.get("identity", {}).get("full_name", "N/A") for p in profiles]
    names_str = ", ".join(names[:3])
    if len(names) > 3:
        names_str += f" and {len(names) - 3} more"

    state_str = f" in **{state}**" if state else ""
    age_str = f" aged {age_range[0]}-{age_range[1]}" if age_range != (25, 55) else ""

    msg = (
        f"✅ Generated **{len(profiles)}** complete profile{'s' if len(profiles) > 1 else ''}"
        f"{state_str}{age_str}!\n\n"
        f"**Profiles:** {names_str}\n\n"
        f"📊 Avg quality: **{sum(p['analysis']['quality_score'] for p in profiles) // len(profiles)}/100**\n"
        f"{'💳 With credit cards' if has_cc else '💳 No credit cards'} · "
        f"{'🏦 With bank accounts' if has_bank else '🏦 No bank accounts'}\n\n"
        f"*Click the profile row to see full detail (SSN, CC, Bank, Employment, etc.)*"
    )

    return {
        "action": "profile",
        "message": msg,
        "params": {
            "count": count,
            "state": state,
            "age_range": age_range,
            "include_cc": has_cc,
            "include_bank": has_bank,
        },
        "data": profiles,
    }


def _handle_ssn(count, state):
    """Route to SSN Generator."""
    from .ssn_generator import generate_batch

    ssns = generate_batch(count=count, randomized=True, state=state)

    ssn_str = "\n".join(f"  `{s['ssn']}`" for s in ssns[:10])
    if len(ssns) > 10:
        ssn_str += f"\n  ... and {len(ssns) - 10} more"

    state_str = f" for **{state}**" if state else ""

    msg = (
        f"✅ Generated **{len(ssns)}** SSN{'s' if len(ssns) > 1 else ''}{state_str}:\n\n"
        f"{ssn_str}\n\n"
        f"*All SSNs follow SSA rules and are randomized (post-2011 format)*"
    )

    return {
        "action": "ssn",
        "message": msg,
        "params": {"count": count, "state": state},
        "data": ssns,
    }


def _handle_identity(count, state, age_range, gender):
    """Route to Identity Generator."""
    from .identity_generator import generate_identity_batch

    if age_range is None:
        age_range = (18, 65)

    identities = generate_identity_batch(
        count=count,
        state=state,
        include_ssn=True,
        age_range=age_range,
    )

    names = [id_.get("full_name", "N/A") for id_ in identities]
    names_str = ", ".join(names[:5])
    if len(names) > 5:
        names_str += f" and {len(names) - 5} more"

    state_str = f" in **{state}**" if state else ""
    gender_str = f" ({gender})" if gender else ""
    age_str = f" aged {age_range[0]}-{age_range[1]}" if age_range != (18, 65) else ""

    msg = (
        f"👤 Generated **{len(identities)}** identit{'ies' if len(identities) > 1 else 'y'}"
        f"{state_str}{age_str}{gender_str}:\n\n"
        f"**{names_str}**\n\n"
        f"*Each identity includes: Name, SSN, DOB, Address, Phone, Email*"
    )

    return {
        "action": "identity",
        "message": msg,
        "params": {"count": count, "state": state, "age_range": age_range, "gender": gender},
        "data": identities,
    }


def _handle_cc(count, issuer, bank):
    """Route to CC Generator."""
    from .cc_generator import generate_cc_batch

    cards = generate_cc_batch(
        count=count,
        issuer=issuer,
        bank=bank,
        unique=True,
    )

    card_str = "\n".join(
        f"  `{c['cc_formatted']}` | {c['issuer_name']} | Exp: {c['expiry']} | CVV: {c['cvv']}"
        for c in cards[:5]
    )
    if len(cards) > 5:
        card_str += f"\n  ... and {len(cards) - 5} more"

    issuer_str = f" ({issuer.upper()})" if issuer else ""
    bank_str = f" from **{bank.replace('_', ' ').title()}**" if bank else ""

    msg = (
        f"💳 Generated **{len(cards)}** credit card{'s' if len(cards) > 1 else ''}"
        f"{issuer_str}{bank_str}:\n\n"
        f"{card_str}\n\n"
        f"*All cards pass Luhn validation ✅*"
    )

    return {
        "action": "cc",
        "message": msg,
        "params": {"count": count, "issuer": issuer, "bank": bank},
        "data": cards,
    }


def _handle_bank(count, bank):
    """Route to Bank Account Generator."""
    from .bank_generator import generate_bank_account_batch

    accounts = generate_bank_account_batch(
        count=count,
        bank_code=bank,
        unique=True,
    )

    acct_str = "\n".join(
        f"  `{a['routing_formatted']}` | ••••{a['account'][-4:]} | {a['bank_name']}"
        for a in accounts[:5]
    )
    if len(accounts) > 5:
        acct_str += f"\n  ... and {len(accounts) - 5} more"

    bank_str = f" from **{bank.replace('_', ' ').title()}**" if bank else ""
    valid_count = sum(1 for a in accounts if a["aba_valid"])

    msg = (
        f"🏦 Generated **{len(accounts)}** bank account{'s' if len(accounts) > 1 else ''}"
        f"{bank_str}:\n\n"
        f"{acct_str}\n\n"
        f"*ABA valid: {valid_count}/{len(accounts)} ✅*"
    )

    return {
        "action": "bank",
        "message": msg,
        "params": {"count": count, "bank": bank},
        "data": accounts,
    }


def _handle_enrich(count, state, age_range):
    """Route to Enrichment Engine."""
    from .enrichment import generate_enriched_batch

    if age_range is None:
        age_range = (18, 65)

    profiles = generate_enriched_batch(
        count=count,
        state=state,
        age_range=age_range,
        include_ssn=True,
        unique=True,
    )

    names = [p.get("full_name", "N/A") for p in profiles[:3]]
    names_str = ", ".join(names)
    if len(profiles) > 3:
        names_str += f" and {len(profiles) - 3} more"

    state_str = f" in **{state}**" if state else ""
    age_str = f" aged {age_range[0]}-{age_range[1]}" if age_range != (18, 65) else ""

    msg = (
        f"📊 Generated **{len(profiles)}** enriched profile{'s' if len(profiles) > 1 else ''}"
        f"{state_str}{age_str}:\n\n"
        f"**{names_str}**\n\n"
        f"*Each profile includes: Education, Occupation, Income, Credit Score, Housing & Vehicle*\n"
        f"*Click for full detail view*"
    )

    return {
        "action": "enrich",
        "message": msg,
        "params": {"count": count, "state": state, "age_range": age_range},
        "data": profiles,
    }


def _handle_survey(count, state):
    """Route to Survey-Proof SSN Generator."""
    from .survey_mode import generate_survey_batch

    ssns = generate_survey_batch(
        count=count,
        state=state,
        min_score=60,
    )

    ssn_str = "\n".join(f"  `{s['ssn']}` (score: {s['score']})" for s in ssns[:10])
    if len(ssns) > 10:
        ssn_str += f"\n  ... and {len(ssns) - 10} more"

    avg_score = sum(s.get("score", 0) for s in ssns) / len(ssns) if ssns else 0
    state_str = f" for **{state}**" if state else ""

    msg = (
        f"🛡️ Generated **{len(ssns)}** survey-proof SSN{'s' if len(ssns) > 1 else ''}{state_str}:\n\n"
        f"{ssn_str}\n\n"
        f"*Average score: **{avg_score:.1f}/100** — Higher score = better against filters*"
    )

    return {
        "action": "survey",
        "message": msg,
        "params": {"count": count, "state": state},
        "data": ssns,
    }


def _handle_analyze(text):
    """Route to Pattern Analyzer."""
    from .pattern_engine import analyze_ssn_coherence

    # Extract SSN from text
    m = re.search(r"\b(\d{3}[-\s]?\d{2}[-\s]?\d{4})\b", text)
    if not m:
        return {
            "action": "analyze",
            "message": (
                "🔍 I couldn't find an SSN in your message.\n\n"
                "Try something like:\n"
                "  • `Analyze SSN 078-05-1120`\n"
                "  • `Check 123-45-6789`\n"
                "  • `Validate SSN 987-65-4321`"
            ),
            "params": {},
            "data": None,
        }

    # Clean SSN: remove spaces and hyphens
    ssn_raw = m.group(1)
    ssn_clean = ssn_raw.replace(" ", "").replace("-", "")
    result = analyze_ssn_coherence(ssn_clean)

    if "error" in result:
        msg = f"❌ **{result['error']}**"
    else:
        score = result.get("score", 0)
        score_icon = "🟢" if score >= 75 else "🔵" if score >= 50 else "🟡" if score >= 25 else "🔴"
        coherence = result.get("coherence", "Unknown")
        reasons = result.get("reasons", [])

        reasons_str = "\n".join(f"  • {r}" for r in reasons) if reasons else "  • No specific issues found"

        msg = (
            f"{score_icon} **SSN Analysis:** `{result.get('formatted', ssn_raw)}`\n\n"
            f"**Score:** {score}/100 — **{coherence}**\n\n"
            f"**Details:**\n{reasons_str}\n\n"
            f"*Tip: Click the US Map tab to see demographic data by state*"
        )

    return {
        "action": "analyze",
        "message": msg,
        "params": {"ssn": ssn_raw},
        "data": result,
    }


def _handle_help():
    msg = (
        "🤖 **AI Assistant — Comandos Disponibles**\n\n"
        "Puedes pedirme en **inglés** o **español**:\n\n"
        "**Perfiles Completos:**\n"
        "  • `Give me 5 full profiles in California`\n"
        "  • `Dame un perfil completo en Texas`\n"
        "  • `Profile for a 45yo executive in NY with CC and bank`\n\n"
        "**SSNs:**\n"
        "  • `Generate 10 SSNs`\n"
        "  • `5 SSNs for Florida`\n\n"
        "**Identidades:**\n"
        "  • `Create 3 identities in TX`\n"
        "  • `Dame una identidad de California`\n\n"
        "**Tarjetas de Crédito:**\n"
        "  • `Generate 5 Visa cards`\n"
        "  • `3 Mastercard from Chase`\n\n"
        "**Cuentas Bancarias:**\n"
        "  • `Create a bank account`\n"
        "  • `Generate 3 Chase accounts`\n\n"
        "**Análisis:**\n"
        "  • `Analyze SSN 078-05-1120`\n"
        "  • `Check SSN 123-45-6789`\n\n"
        "**Edades:** young/joven (18-30), adult (30-50), old/mayor (50-75)\n"
        "**Género:** male/hombre, female/mujer\n\n"
        "🎤 **Voice input supported!** Click the microphone button to speak."
    )
    return {"action": "help", "message": msg, "params": {}, "data": None}


def _handle_greeting():
    greetings = [
        "¡Hola! 👋 Soy tu asistente de generación de perfiles. ¿Qué necesitas crear hoy?\n\n*Prueba: \"Give me a profile in California\" o \"Dame 5 SSNs para Texas\"*",
        "Hey there! 🔥 Ready to generate some profiles. Just tell me what you need:\n\n*Try: \"Create a 30yo professional in NY with CC and bank\"*",
        "¡Listo y preparado! 🚀 Puedes pedirme perfiles, SSNs, tarjetas o cuentas bancarias.\n\n*Ejemplo: \"Generate 3 Visa cards from Chase\"*",
        "¿Qué vamos a crear hoy? 💪\n\n*Tips: usa los botones de abajo para acciones rápidas, o escribe tu propio comando.*",
    ]
    return {"action": "greeting", "message": random.choice(greetings), "params": {}, "data": None}


def _handle_unknown():
    msg = (
        "🤔 No entendí completamente tu petición.\n\n"
        "Intenta con uno de estos formatos:\n"
        "  • **Perfil:** `Full profile in California`\n"
        "  • **SSN:** `5 SSNs for Texas`\n"
        "  • **Tarjeta:** `Generate a Visa card`\n"
        "  • **Cuenta:** `Create a bank account`\n"
        "  • **Ayuda:** `help` / `ayuda`\n\n"
        "O usa los botones de **acciones rápidas** abajo 👇"
    )
    return {"action": "unknown", "message": msg, "params": {}, "data": None}
