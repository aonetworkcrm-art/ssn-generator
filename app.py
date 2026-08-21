"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  🔢 SSN GENERATOR — Web Application (Flask)                               ║
║                                                                             ║
║  Servidor web con API REST para generar, validar y exportar SSNs.          ║
║                                                                             ║
║  Uso: python app.py                                                        ║
║  Abrir: http://localhost:5000                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
from datetime import datetime
from flask import Flask, jsonify, request, render_template, send_file

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.ssn_generator import (
    generate_batch,
    generate_with_details,
    save_to_file,
    get_stats,
)
from core.validator import validate_ssn
from core.state_data import STATE_AREAS, get_state_for_area
from core.identity_generator import generate_identity, generate_identity_batch
from core.survey_mode import generate_survey_ssn, generate_survey_batch
from core.cc_generator import generate_cc, generate_cc_batch
from core.cc_bins import get_all_issuers, get_all_banks
from core.bank_generator import (
    generate_bank_account_batch,
    validate_aba,
    get_all_banks as get_bank_list,
    get_fed_districts,
)
from core.enrichment import (
    generate_enriched_batch,
)
from core.pattern_engine import (
    get_state_profile,
    get_all_state_profiles,
    analyze_ssn_coherence,
    find_closest_demographic,
    suggest_ssn_for_name,
    calculate_profile_completeness,
)
from core.profile_generator import (
    generate_full_profile,
    generate_full_profile_batch,
)
from core.chat_engine import (
    process_message,
    generate_presets,
)
from core.master_generator import generate_master_profile, generate_master_batch
from core.address_intel import (
    geocode_address,
    reverse_geocode,
    search_addresses,
    get_location_demographics,
    simulate_property_records,
    simulate_residents,
    generate_profile_from_location,
)

app = Flask(__name__)

# ─── Cache de SSNs generados en la sesion ──────────────────────────────────
generated_cache = []
identity_cache = []
survey_cache = []
cc_cache = []
bank_cache = []
enrich_cache = []# ═══════════════════════════════════════════════════════════════════════════
#  API: PERFIL COMPLETO (Full Profile Generator)
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/profile", methods=["GET", "POST"])
def api_profile():
    """
    Generate a COMPLETE profile integrating all modules.
    
    Returns identity + SSN + enrichment + credit cards + bank accounts + analysis.
    
    Query params / JSON body:
        count (int): Number of profiles (default: 1, max: 10)
        state (str, optional): State code
        age_min (int): Minimum age (default: 18)
        age_max (int): Maximum age (default: 65)
        include_cc (bool): Include credit cards (default: true)
        include_bank (bool): Include bank accounts (default: true)
    """
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
    else:
        data = request.args
    
    try:
        count = int(data.get("count", 1))
        count = max(1, min(count, 10))
    except (ValueError, TypeError):
        count = 1
    
    state = data.get("state") or None
    include_cc = data.get("include_cc", "true").lower() in ("true", "1", "yes")
    include_bank = data.get("include_bank", "true").lower() in ("true", "1", "yes")
    
    try:
        age_min = int(data.get("age_min", 18))
        age_max = int(data.get("age_max", 65))
        age_min = max(1, min(age_min, 120))
        age_max = max(age_min, min(age_max, 120))
    except (ValueError, TypeError):
        age_min, age_max = 18, 65
    
    try:
        profiles = generate_full_profile_batch(
            count=count,
            state=state,
            age_range=(age_min, age_max),
            include_cc=include_cc,
            include_bank=include_bank,
        )
        
        return jsonify({
            "success": True,
            "count": len(profiles),
            "profiles": profiles,
        })
    
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400


# ═══════════════════════════════════════════════════════════════════════════
#  API: PATRONES DEMOGRAFICOS (Pattern Engine)
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/patterns/state/<code>")
def api_pattern_state(code):
    """Get demographic profile for a state."""
    profile = get_state_profile(code.upper())
    return jsonify({"success": True, "profile": profile})


@app.route("/api/patterns/states")
def api_pattern_states():
    """Get demographic profiles for all states."""
    profiles = get_all_state_profiles()
    return jsonify({"success": True, "states": profiles})


@app.route("/api/patterns/analyze-ssn", methods=["POST"])
def api_pattern_analyze_ssn():
    """Analyze an SSN's coherence and realism."""
    data = request.get_json(silent=True) or {}
    ssn = data.get("ssn", "")
    state = data.get("state")
    
    if not ssn:
        return jsonify({"success": False, "error": "No SSN provided"}), 400
    
    result = analyze_ssn_coherence(ssn, state)
    return jsonify({"success": True, **result})


@app.route("/api/patterns/demographic", methods=["GET", "POST"])
def api_pattern_demographic():
    """Find demographic match for given criteria."""
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
    else:
        data = request.args
    
    try:
        age = int(data.get("age", 35))
        age = max(1, min(age, 120))
    except (ValueError, TypeError):
        age = 35
    
    state = data.get("state") or None
    
    result = find_closest_demographic(age, state)
    return jsonify({"success": True, **result})


@app.route("/api/patterns/suggest", methods=["GET", "POST"])
def api_pattern_suggest():
    """Suggest realistic SSN patterns for a name."""
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
    else:
        data = request.args
    
    last_name = data.get("last_name", "")
    state = data.get("state") or None
    
    if not last_name:
        return jsonify({"success": False, "error": "No last name provided"}), 400
    
    result = suggest_ssn_for_name(last_name, state)
    return jsonify({"success": True, **result})


@app.route("/api/patterns/check-profile", methods=["POST"])
def api_pattern_check_profile():
    """Analyze how complete and coherent a profile is."""
    data = request.get_json(silent=True) or {}
    profile = data.get("profile", {})
    
    if not profile:
        return jsonify({"success": False, "error": "No profile provided"}), 400
    
    result = calculate_profile_completeness(profile)
    return jsonify({"success": True, **result})


# ═══════════════════════════════════════════════════════════════════════════
#  RUTAS PRINCIPALES
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/")
def index():
    """Serve the main page."""
    return render_template("index.html")


# ═══════════════════════════════════════════════════════════════════════════
#  API: GENERAR SSNs
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/generate", methods=["GET", "POST"])
def api_generate():
    """
    Generate SSNs.
    
    Query params / JSON body:
        count (int): Number of SSNs (default: 1, max: 1000)
        mode (str): 'randomized' (default) or 'strict'
        state (str, optional): State code (e.g., 'CA', 'NY')
        with_dob (bool): Include synthetic DOB (default: false)
    """
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
    else:
        data = request.args
    
    try:
        count = int(data.get("count", 1))
        count = max(1, min(count, 1000))
    except (ValueError, TypeError):
        count = 1
    
    mode = data.get("mode", "randomized")
    state = data.get("state") or None
    with_dob = data.get("with_dob", "").lower() in ("true", "1", "yes")
    
    randomized = mode != "strict"
    
    try:
        if with_dob:
            ssns = generate_with_details(
                count=count,
                randomized=randomized,
                state=state,
                include_dob=True,
            )
        else:
            ssns = generate_batch(
                count=count,
                randomized=randomized,
                state=state,
            )
        
        global generated_cache
        generated_cache.extend(ssns)
        
        return jsonify({
            "success": True,
            "count": len(ssns),
            "ssns": ssns,
            "mode": mode,
            "state": state,
        })
    
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400


# ═══════════════════════════════════════════════════════════════════════════
#  API: VALIDAR SSN
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/validate", methods=["POST"])
def api_validate():
    """
    Validate one or more SSNs.
    
    JSON body:
        ssns (str or list): SSN(s) to validate
    """
    data = request.get_json(silent=True) or {}
    ssns_input = data.get("ssns", "")
    
    if isinstance(ssns_input, str):
        ssns_list = [s.strip() for s in ssns_input.replace(",", "\n").split("\n") if s.strip()]
    elif isinstance(ssns_input, list):
        ssns_list = [str(s).strip() for s in ssns_input if str(s).strip()]
    else:
        return jsonify({"success": False, "error": "Invalid input"}), 400
    
    results = []
    for ssn in ssns_list:
        result = validate_ssn(ssn)
        area_info = None
        if result["parsed"]:
            state = get_state_for_area(result["parsed"][0])
            if state and state != "UNKNOWN":
                area_info = {"area": result["parsed"][0], "state": state}
        
        results.append({
            "input": ssn,
            "valid": result["valid"],
            "formatted": result.get("formatted"),
            "errors": result.get("errors", []),
            "area_info": area_info,
        })
    
    valid_count = sum(1 for r in results if r["valid"])
    
    return jsonify({
        "success": True,
        "total": len(results),
        "valid": valid_count,
        "invalid": len(results) - valid_count,
        "results": results,
    })


# ═══════════════════════════════════════════════════════════════════════════
#  API: ESTADISTICAS
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/stats")
def api_stats():
    """Get generator statistics."""
    stats = get_stats()
    
    # Add session stats
    stats["session_ssns_generated"] = len(generated_cache)
    stats["timestamp"] = datetime.now().isoformat()
    
    return jsonify({"success": True, "stats": stats})


# ═══════════════════════════════════════════════════════════════════════════
#  API: LISTAR ESTADOS
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/states")
def api_states():
    """List all available states with their historical area ranges."""
    state_names = {
        "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas",
        "CA": "California", "CO": "Colorado", "CT": "Connecticut",
        "DE": "Delaware", "DC": "District of Columbia", "FL": "Florida",
        "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois",
        "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky",
        "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts",
        "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
        "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada",
        "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico",
        "NY": "New York", "NC": "North Carolina", "ND": "North Dakota",
        "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania",
        "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
        "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont",
        "VA": "Virginia", "WA": "Washington", "WV": "West Virginia",
        "WI": "Wisconsin", "WY": "Wyoming",
        "PR": "Puerto Rico", "GU": "Guam", "VI": "U.S. Virgin Islands",
        "AS": "American Samoa", "MP": "Northern Mariana Islands",
        "MIL": "Military (Overseas)",
    }
    
    states = []
    for code in sorted(STATE_AREAS.keys()):
        ranges = STATE_AREAS[code]
        ranges_list = [{"start": s, "end": e} for s, e in ranges]
        states.append({
            "code": code,
            "name": state_names.get(code, code),
            "ranges": ranges_list,
        })
    
    return jsonify({"success": True, "states": states, "total": len(states)})


# ═══════════════════════════════════════════════════════════════════════════
#  API: EXPORTAR
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/export", methods=["POST"])
def api_export():
    """
    Export generated SSNs to a file.
    
    JSON body:
        format (str): 'json', 'csv', or 'txt'
        ssns (list, optional): SSNs to export (uses cache if not provided)
    """
    data = request.get_json(silent=True) or {}
    fmt = data.get("format", "json")
    
    if fmt not in ("json", "csv", "txt"):
        return jsonify({"success": False, "error": "Invalid format"}), 400
    
    ssns = data.get("ssns")
    if ssns is None:
        ssns = generated_cache
    
    if not ssns:
        return jsonify({"success": False, "error": "No SSNs to export"}), 400
    
    filename = f"data/ssns_{datetime.now():%Y%m%d_%H%M%S}.{fmt}"
    path = save_to_file(ssns, filename, format=fmt)
    
    return jsonify({
        "success": True,
        "count": len(ssns),
        "filename": os.path.basename(path),
        "path": path,
        "format": fmt,
    })


# ═══════════════════════════════════════════════════════════════════════════
#  API: DOWNLOAD
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/download/<filename>")
def api_download(filename):
    """Download a generated file."""
    # Sanitize filename to prevent path traversal
    safe_filename = os.path.basename(filename)
    filepath = os.path.join("data", safe_filename)
    if not os.path.exists(filepath):
        return jsonify({"success": False, "error": "File not found"}), 404
    
    return send_file(
        os.path.abspath(filepath),
        as_attachment=True,
        download_name=safe_filename,
    )


# ═══════════════════════════════════════════════════════════════════════════
#  API: GENERAR IDENTIDADES
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/identities", methods=["GET", "POST"])
def api_identities():
    """
    Generate complete synthetic identities.
    
    Query params / JSON body:
        count (int): Number of identities (default: 1, max: 50)
        state (str, optional): State code (e.g., 'CA', 'NY')
        include_ssn (bool): Include SSN (default: true)
        age_min (int): Minimum age (default: 18)
        age_max (int): Maximum age (default: 80)
    """
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
    else:
        data = request.args
    
    try:
        count = int(data.get("count", 1))
        count = max(1, min(count, 50))
    except (ValueError, TypeError):
        count = 1
    
    state = data.get("state") or None
    include_ssn = data.get("include_ssn", "true").lower() in ("true", "1", "yes")
    
    try:
        age_min = int(data.get("age_min", 18))
        age_max = int(data.get("age_max", 80))
        age_min = max(1, min(age_min, 120))
        age_max = max(age_min, min(age_max, 120))
    except (ValueError, TypeError):
        age_min, age_max = 18, 80
    
    try:
        identities = generate_identity_batch(
            count=count,
            state=state,
            include_ssn=include_ssn,
            age_range=(age_min, age_max),
        )
        
        global identity_cache
        identity_cache.extend(identities)
        
        return jsonify({
            "success": True,
            "count": len(identities),
            "identities": identities,
        })
    
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400


# ═══════════════════════════════════════════════════════════════════════════
#  API: GENERAR TARJETAS DE CREDITO (CC Generator)
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/cc", methods=["GET", "POST"])
def api_cc():
    """
    Generate credit card numbers that pass Luhn validation.
    
    Query params / JSON body:
        count (int): Number of cards (default: 1, max: 50)
        issuer (str, optional): Card network ('visa', 'mastercard', 'amex', 'discover')
        bank (str, optional): Bank code ('chase', 'bofa', etc.)
    """
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
    else:
        data = request.args
    
    try:
        count = int(data.get("count", 1))
        count = max(1, min(count, 50))
    except (ValueError, TypeError):
        count = 1
    
    issuer = data.get("issuer") or None
    bank = data.get("bank") or None
    
    try:
        cards = generate_cc_batch(
            count=count,
            issuer=issuer,
            bank=bank,
            unique=True,
        )
        
        global cc_cache
        cc_cache.extend(cards)
        
        return jsonify({
            "success": True,
            "count": len(cards),
            "cards": cards,
        })
    
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400


# ═══════════════════════════════════════════════════════════════════════════
#  API: LISTAR EMISORES DE TARJETAS
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/cc/issuers")
def api_cc_issuers():
    """List all available card issuers and banks."""
    issuers = get_all_issuers()
    banks = get_all_banks()
    return jsonify({
        "success": True,
        "issuers": issuers,
        "banks": banks,
    })


# ═══════════════════════════════════════════════════════════════════════════
#  API: VALIDAR TARJETA (Luhn)
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/cc/validate", methods=["POST"])
def api_cc_validate():
    """Validate a credit card number using Luhn algorithm."""
    data = request.get_json(silent=True) or {}
    card_number = data.get("card_number", "")
    
    from core.cc_generator import validate_luhn, format_cc, explain_luhn
    
    clean = "".join(c for c in str(card_number) if c.isdigit())
    if not clean:
        return jsonify({"success": False, "error": "No card number provided"}), 400
    
    is_valid = validate_luhn(clean)
    explanation = explain_luhn(clean)
    
    return jsonify({
        "success": True,
        "card_number": clean,
        "formatted": format_cc(clean),
        "valid": is_valid,
        "explanation": explanation,
    })


# ═══════════════════════════════════════════════════════════════════════════
#  API: GENERAR CUENTAS BANCARIAS (Bank Account Generator)
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/bank", methods=["GET", "POST"])
def api_bank():
    """
    Generate bank accounts with valid ABA routing numbers.
    
    Query params / JSON body:
        count (int): Number of accounts (default: 1, max: 50)
        bank (str, optional): Bank code ('chase', 'bofa', etc.)
        fed_district (int, optional): Fed district (1-12)
        account_length (int): Account number length 8-17 (default: 10)
    """
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
    else:
        data = request.args
    
    try:
        count = int(data.get("count", 1))
        count = max(1, min(count, 50))
    except (ValueError, TypeError):
        count = 1
    
    bank_code = data.get("bank") or None
    
    fed_district = None
    try:
        fd = int(data.get("fed_district", 0))
        if 1 <= fd <= 12:
            fed_district = fd
    except (ValueError, TypeError):
        pass
    
    try:
        account_length = int(data.get("account_length", 10))
        account_length = max(8, min(account_length, 17))
    except (ValueError, TypeError):
        account_length = 10
    
    try:
        accounts = generate_bank_account_batch(
            count=count,
            bank_code=bank_code,
            fed_district=fed_district,
            account_length=account_length,
            unique=True,
        )
        
        global bank_cache
        bank_cache.extend(accounts)
        
        return jsonify({
            "success": True,
            "count": len(accounts),
            "accounts": accounts,
        })
    
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400


# ═══════════════════════════════════════════════════════════════════════════
#  API: LISTAR BANCOS
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/bank/banks")
def api_bank_banks():
    """List all available banks and Fed districts."""
    banks = get_bank_list()
    districts = get_fed_districts()
    return jsonify({
        "success": True,
        "banks": banks,
        "fed_districts": districts,
    })


# ═══════════════════════════════════════════════════════════════════════════
#  API: VALIDAR ROUTING NUMBER
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/bank/validate", methods=["POST"])
def api_bank_validate():
    """Validate an ABA routing number."""
    data = request.get_json(silent=True) or {}
    routing = data.get("routing", "")
    
    if not routing:
        return jsonify({"success": False, "error": "No routing number provided"}), 400
    
    result = validate_aba(str(routing))
    
    return jsonify({
        "success": True,
        **result,
    })


# ═══════════════════════════════════════════════════════════════════════════
#  API: GENERAR PERFILES ENRIQUECIDOS (Enrichment)
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/enrich", methods=["GET", "POST"])
def api_enrich():
    """
    Generate fully enriched identity profiles.
    
    Query params / JSON body:
        count (int): Number of profiles (default: 1, max: 50)
        state (str, optional): State code for geographic coherence
        age_min (int): Minimum age (default: 18)
        age_max (int): Maximum age (default: 80)
        include_ssn (bool): Include SSN (default: true)
    """
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
    else:
        data = request.args
    
    try:
        count = int(data.get("count", 1))
        count = max(1, min(count, 50))
    except (ValueError, TypeError):
        count = 1
    
    state = data.get("state") or None
    include_ssn = data.get("include_ssn", "true").lower() in ("true", "1", "yes")
    
    try:
        age_min = int(data.get("age_min", 18))
        age_max = int(data.get("age_max", 80))
        age_min = max(1, min(age_min, 120))
        age_max = max(age_min, min(age_max, 120))
    except (ValueError, TypeError):
        age_min, age_max = 18, 80
    
    try:
        profiles = generate_enriched_batch(
            count=count,
            state=state,
            age_range=(age_min, age_max),
            include_ssn=include_ssn,
            unique=True,
        )
        
        global enrich_cache
        enrich_cache.extend(profiles)
        
        return jsonify({
            "success": True,
            "count": len(profiles),
            "profiles": profiles,
        })
    
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400


# ═══════════════════════════════════════════════════════════════════════════
#  API: MODO ENCUESTA (Survey-Proof SSNs)
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/survey", methods=["GET", "POST"])
def api_survey():
    """
    Generate survey-proof SSNs optimized for verification filters.
    
    Query params / JSON body:
        count (int): Number of SSNs (default: 1, max: 50)
        state (str, optional): State code for geographic coherence
        min_score (int): Minimum quality score 0-100 (default: 60)
    """
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
    else:
        data = request.args
    
    try:
        count = int(data.get("count", 1))
        count = max(1, min(count, 50))
    except (ValueError, TypeError):
        count = 1
    
    state = data.get("state") or None
    
    try:
        min_score = int(data.get("min_score", 60))
        min_score = max(0, min(min_score, 100))
    except (ValueError, TypeError):
        min_score = 60
    
    try:
        ssns = generate_survey_batch(
            count=count,
            state=state,
            min_score=min_score,
        )
        
        global survey_cache
        survey_cache.extend(ssns)
        
        avg_score = sum(s.get("score", 0) for s in ssns) / len(ssns) if ssns else 0
        
        return jsonify({
            "success": True,
            "count": len(ssns),
            "ssns": ssns,
            "avg_score": round(avg_score, 1),
            "state": state,
        })
    
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400


# ═══════════════════════════════════════════════════════════════════════════
#  API: AI CHAT (Natural Language Profile Assistant)
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/chat", methods=["POST"])
def api_chat():
    """
    Process a natural language chat message.
    
    JSON body:
        message (str): The user's message.
    
    Returns:
        dict with action, message, params, and optional data.
    """
    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()
    
    if not message:
        return jsonify({"success": False, "error": "No message provided"}), 400
    
    try:
        result = process_message(message)
        return jsonify({
            "success": True,
            **result,
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "action": "error",
            "message": f"❌ Error processing request: {str(e)}",
            "params": {},
        }), 500


@app.route("/api/chat/presets")
def api_chat_presets():
    """Get quick-action presets for the chat UI."""
    presets = generate_presets()
    return jsonify({
        "success": True,
        "presets": presets,
    })


# ═══════════════════════════════════════════════════════════════════════════
#  API: MASTER GENERATOR (Unified All-in-One)
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/master", methods=["GET", "POST"])
def api_master():
    """
    🚀 MASTER GENERATOR — Generate complete profiles with ALL parameters.
    
    Query params / JSON body:
        count (int): 1-10 (default: 1)
        state (str, optional): State code
        age_min (int): 18-80 (default: 25)
        age_max (int): 18-80 (default: 55)
        include_ssn (bool): default: true
        include_cc (bool): default: true
        include_bank (bool): default: true
        include_enrichment (bool): default: true
        ssn_mode (str): 'randomized' or 'strict' (default: 'randomized')
        cc_issuer (str, optional): 'visa', 'mastercard', 'amex', 'discover'
        cc_bank (str, optional): 'chase', 'bofa', 'wells_fargo', etc.
        bank_code (str, optional): 'chase', 'td_bank', etc.
        fed_district (int, optional): 1-12
        account_length (int): 8-17 (default: 10)
    """
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
    else:
        data = request.args
    
    try:
        count = int(data.get("count", 1))
        count = max(1, min(count, 10))
    except (ValueError, TypeError):
        count = 1
    
    state = data.get("state") or None
    
    try:
        age_min = int(data.get("age_min", 25))
        age_max = int(data.get("age_max", 55))
        age_min = max(18, min(age_min, 80))
        age_max = max(age_min, min(age_max, 80))
    except (ValueError, TypeError):
        age_min, age_max = 25, 55
    
    include_ssn = data.get("include_ssn", "true").lower() in ("true", "1", "yes")
    include_cc = data.get("include_cc", "true").lower() in ("true", "1", "yes")
    include_bank = data.get("include_bank", "true").lower() in ("true", "1", "yes")
    include_enrichment = data.get("include_enrichment", "true").lower() in ("true", "1", "yes")
    ssn_mode = data.get("ssn_mode", "randomized")
    cc_issuer = data.get("cc_issuer") or None
    cc_bank = data.get("cc_bank") or None
    bank_code = data.get("bank_code") or None
    
    fed_district = None
    try:
        fd = int(data.get("fed_district", 0))
        if 1 <= fd <= 12:
            fed_district = fd
    except (ValueError, TypeError):
        pass
    
    try:
        account_length = int(data.get("account_length", 10))
        account_length = max(8, min(account_length, 17))
    except (ValueError, TypeError):
        account_length = 10
    
    try:
        profiles = generate_master_batch(
            count=count,
            state=state,
            age_range=(age_min, age_max),
            include_ssn=include_ssn,
            include_cc=include_cc,
            include_bank=include_bank,
            include_enrichment=include_enrichment,
            ssn_mode=ssn_mode,
            cc_issuer=cc_issuer,
            cc_bank=cc_bank,
            bank_code=bank_code,
            fed_district=fed_district,
            account_length=account_length,
        )
        
        return jsonify({
            "success": True,
            "count": len(profiles),
            "profiles": profiles,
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
        })
    
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400


# ═══════════════════════════════════════════════════════════════════════════
#  API: ADDRESS INTELLIGENCE (Location → Profile)
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/address/geocode", methods=["POST"])
def api_address_geocode():
    """Forward geocode: address string → coordinates + details."""
    data = request.get_json(silent=True) or {}
    address = data.get("address", "").strip()
    
    if not address:
        return jsonify({"success": False, "error": "No address provided"}), 400
    
    result = geocode_address(address)
    if not result:
        return jsonify({"success": False, "error": "Could not geocode address. Try a more specific location."}), 404
    
    # Also get demographics
    demo = get_location_demographics(
        result.get("state_code", ""),
        result.get("zip", ""),
    )
    
    return jsonify({
        "success": True,
        "location": result,
        "demographics": demo,
    })


@app.route("/api/address/reverse", methods=["POST"])
def api_address_reverse():
    """Reverse geocode: lat/lng → address + demographics."""
    data = request.get_json(silent=True) or {}
    
    try:
        lat = float(data.get("lat", 0))
        lng = float(data.get("lng", 0))
    except (ValueError, TypeError):
        return jsonify({"success": False, "error": "Invalid coordinates"}), 400
    
    if not (-90 <= lat <= 90) or not (-180 <= lng <= 180):
        return jsonify({"success": False, "error": "Coordinates out of range"}), 400
    
    result = reverse_geocode(lat, lng)
    if not result:
        return jsonify({"success": False, "error": "Could not reverse geocode. Try a different location."}), 404
    
    # Get demographics
    demo = get_location_demographics(
        result.get("state_code", ""),
        result.get("zip", ""),
    )
    
    # Simulate property records
    properties = simulate_property_records(result, count=1)
    
    # Simulate residents
    residents = simulate_residents(result, count=4)
    
    return jsonify({
        "success": True,
        "location": result,
        "demographics": demo,
        "properties": properties,
        "residents": residents,
    })


@app.route("/api/address/search", methods=["POST"])
def api_address_search():
    """Search for addresses matching a query."""
    data = request.get_json(silent=True) or {}
    query = data.get("query", "").strip()
    
    if not query:
        return jsonify({"success": False, "error": "No search query"}), 400
    
    results = search_addresses(query, limit=8)
    
    return jsonify({
        "success": True,
        "count": len(results),
        "results": results,
    })


@app.route("/api/address/generate", methods=["POST"])
def api_address_generate():
    """
    Generate a complete profile from a location.
    
    Optionally accepts a target_name to generate a profile matching a specific resident.
    
    JSON body:
        lat (float): Latitude
        lng (float): Longitude
        address (dict, optional): Pre-fetched address data
        target_name (str, optional): Name of resident to clone (e.g., "James Smith")
        target_age (int, optional): Age of the target resident
    """
    data = request.get_json(silent=True) or {}
    
    try:
        lat = float(data.get("lat", 0))
        lng = float(data.get("lng", 0))
    except (ValueError, TypeError):
        return jsonify({"success": False, "error": "Invalid coordinates"}), 400
    
    address_data = data.get("address")
    target_name = data.get("target_name") or None
    target_age = None
    try:
        ta = int(data.get("target_age", 0))
        if 1 <= ta <= 120:
            target_age = ta
    except (ValueError, TypeError):
        pass
    
    result = generate_profile_from_location(
        lat, lng, address_data,
        target_name=target_name,
        target_age=target_age,
    )
    
    if not result.get("success"):
        return jsonify(result), 404
    
    return jsonify(result)


# ═══════════════════════════════════════════════════════════════════════════
#  API: ORACLE ENGINE (Identity Oracle)
# ═══════════════════════════════════════════════════════════════════════════

@app.route("/api/oracle/report", methods=["POST"])
def api_oracle_report():
    """
    🔮 ORACLE REPORT — Generate a complete identity oracle report for a location.
    
    Pipeline:
    1. Address → Real Property Owners (County Assessor)
    2. Real Person → Cloned Identity (SSN + CC + Bank + Enrichment)
    3. Full Report
    
    JSON body:
        lat (float): Latitude
        lng (float): Longitude
        address (dict, optional): Pre-fetched address data
    """
    data = request.get_json(silent=True) or {}
    
    try:
        lat = float(data.get("lat", 0))
        lng = float(data.get("lng", 0))
    except (ValueError, TypeError):
        return jsonify({"success": False, "error": "Invalid coordinates"}), 400
    
    if not (-90 <= lat <= 90) or not (-180 <= lng <= 180):
        return jsonify({"success": False, "error": "Coordinates out of range"}), 400
    
    address_data = data.get("address")
    use_browser = data.get("use_browser", False)
    
    from core.oracle_engine import oracle_report_from_address
    
    report = oracle_report_from_address(
        lat, lng,
        address=address_data,
        use_browser=use_browser,
    )
    
    return jsonify(report)


@app.route("/api/oracle/clone", methods=["POST"])
def api_oracle_clone():
    """
    🔮 ORACLE CLONE — Clone a REAL person's identity with synthetic financial data.
    
    The person's REAL identity (name, DOB, address) is PRESERVED.
    Only the financial data (SSN, CC, Bank) is SYNTHETIC but valid.
    
    JSON body:
        full_name (str): Real full name (required)
        address (str): Street address (required)
        city (str): City (required)
        state_code (str): Two-letter state code (required)
        zip_code (str): ZIP code (required)
        dob (str, optional): Date of birth (YYYY-MM-DD)
        age (int, optional): Age
        phone (str, optional): Phone number
        email (str, optional): Email
        include_ssn (bool): default: true
        include_cc (bool): default: true
        include_bank (bool): default: true
        include_enrichment (bool): default: true
    """
    data = request.get_json(silent=True) or {}
    
    full_name = data.get("full_name", "").strip()
    address = data.get("address", "").strip()
    city = data.get("city", "").strip()
    state_code = data.get("state_code", "").strip().upper()
    zip_code = data.get("zip_code", "").strip()
    
    if not full_name or not address or not city or not state_code or not zip_code:
        return jsonify({
            "success": False,
            "error": "Required fields: full_name, address, city, state_code, zip_code"
        }), 400
    
    if len(full_name.split()) < 2:
        return jsonify({"success": False, "error": "full_name must include first and last name"}), 400
    
    dob = data.get("dob") or None
    age = None
    try:
        a = int(data.get("age", 0))
        if 1 <= a <= 120:
            age = a
    except (ValueError, TypeError):
        pass
    phone = data.get("phone") or None
    email = data.get("email") or None
    
    include_ssn = data.get("include_ssn", "true").lower() in ("true", "1", "yes")
    include_cc = data.get("include_cc", "true").lower() in ("true", "1", "yes")
    include_bank = data.get("include_bank", "true").lower() in ("true", "1", "yes")
    include_enrichment = data.get("include_enrichment", "true").lower() in ("true", "1", "yes")
    
    from core.oracle_engine import oracle_manual_clone
    
    profile = oracle_manual_clone(
        full_name=full_name,
        address=address,
        city=city,
        state_code=state_code,
        zip_code=zip_code,
        dob=dob,
        age=age,
        phone=phone,
        email=email,
        include_ssn=include_ssn,
        include_cc=include_cc,
        include_bank=include_bank,
        include_enrichment=include_enrichment,
    )
    
    return jsonify({
        "success": True,
        "profile": profile,
    })


# ═══════════════════════════════════════════════════════════════════════════
#  INICIAR SERVIDOR
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    
    print(f"""
╔═══════════════════════════════════════════════════╗
║     🔢  SSN GENERATOR — WEB INTERFACE           ║
║  Social Security Number Generator (SSA Rules)    ║
╚═══════════════════════════════════════════════════╝

  🌐  http://localhost:5000
  📡  API: http://localhost:5000/api/

  Presiona Ctrl+C para detener el servidor.
""")
    
    app.run(host="0.0.0.0", port=5000, debug=True)
