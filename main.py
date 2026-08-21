#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  🔢 SSN GENERATOR — Interactive CLI                                       ║
║                                                                             ║
║  Generador de Social Security Numbers validos segun reglas oficiales SSA.  ║
║                                                                             ║
║  Uso: python main.py [comando] [opciones]                                   ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import sys
import os
import random
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.ssn_generator import (
    generate_ssn,
    generate_batch,
    generate_with_details,
    save_to_file,
    get_stats,
)
from core.validator import (
    validate_ssn,
    explain_errors,
    is_valid_ssn,
)
from core.state_data import (
    STATE_AREAS,
    get_state_for_area,
    format_ssn,
)
from core.ssn_generator import US_STATES


# ─── Colors ────────────────────────────────────────────────────────────────

class C:
    HEADER = "\033[95m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    PURPLE = "\033[35m"
    BOLD = "\033[1m"
    GRAY = "\033[90m"
    END = "\033[0m"


def c(text, color):
    return f"{color}{text}{C.END}"


# ─── Banner ─────────────────────────────────────────────────────────────────

def print_banner():
    banner = f"""
{C.PURPLE}{C.BOLD}
    ╔═══════════════════════════════════════════════╗
    ║        🔢  SSN GENERATOR v1.0                ║
    ║  Social Security Number Generator (SSA Rules) ║
    ╚═══════════════════════════════════════════════╝
{C.END}
{C.CYAN}  Genera SSNs validos segun reglas oficiales del Social Security Administration{C.END}
{C.GRAY}  Modos: randomized (post-2011) | strict (pre-2011) | state-specific{C.END}
    """
    print(banner)


def print_menu():
    menu = f"""
{C.BOLD}{C.HEADER}╔═══════════════════════════════════════════════╗{C.END}
{C.BOLD}{C.HEADER}║            🔢  SSN GENERATOR  MENU            ║{C.END}
{C.BOLD}{C.HEADER}╚═══════════════════════════════════════════════╝{C.END}

{C.PURPLE}  🎲 GENERAR{C.END}
{C.GRAY}  ───────────────────────────────────────────────{C.END}
  {C.BOLD}1.{C.END} {C.GREEN}Generate Single SSN{C.END}         - Un SSN aleatorio valido
  {C.BOLD}2.{C.END} {C.GREEN}Generate Batch (N){C.END}           - N SSNs validos unicos
  {C.BOLD}3.{C.END} {C.GREEN}Generate by State{C.END}            - SSNs con area de un estado especifico
  {C.BOLD}4.{C.END} {C.GREEN}Generate with DOB{C.END}            - SSN + fecha de nacimiento sintetica

{C.PURPLE}  🔍 VALIDAR{C.END}
{C.GRAY}  ───────────────────────────────────────────────{C.END}
  {C.BOLD}5.{C.END} {C.GREEN}Validate a SSN{C.END}              - Verifica si un SSN cumple las reglas SSA
  {C.BOLD}6.{C.END} {C.GREEN}Bulk Validate{C.END}              - Valida multiples SSNs desde archivo

{C.PURPLE}  💾 EXPORTAR{C.END}
{C.GRAY}  ───────────────────────────────────────────────{C.END}
  {C.BOLD}7.{C.END} {C.GREEN}Save to JSON{C.END}               - Guarda SSNs generados en JSON
  {C.BOLD}8.{C.END} {C.GREEN}Save to CSV{C.END}                - Guarda SSNs generados en CSV
  {C.BOLD}9.{C.END} {C.GREEN}Save to TXT{C.END}                - Guarda SSNs generados en TXT

{C.PURPLE}  📊 INFORMACION{C.END}
{C.GRAY}  ───────────────────────────────────────────────{C.END}
  {C.BOLD}10.{C.END} {C.GREEN}Show Stats{C.END}                 - Estadisticas del generador
  {C.BOLD}11.{C.END} {C.GREEN}List Available States{C.END}      - Estados con areas historicas

{C.PURPLE}  ⚙️  SETTINGS{C.END}
{C.GRAY}  ───────────────────────────────────────────────{C.END}
  {C.BOLD}12.{C.END} {C.GREEN}Toggle Mode{C.END}               - Cambia entre randomized / strict

{C.PURPLE}  ⚠️  EXIT{C.END}
{C.GRAY}  ───────────────────────────────────────────────{C.END}
  {C.BOLD}0.{C.END} {C.RED}Exit{C.END}

{C.GRAY}  ───────────────────────────────────────────────{C.END}
"""

    print(menu)


def print_ssn_table(ssns, title="GENERATED SSNs"):
    """Print SSNs in a formatted table."""
    if not ssns:
        print(f"  {c('No SSNs generated.', C.YELLOW)}")
        return
    
    print(f"\n  {c(title, C.BOLD)}")
    print(f"  {c('─' * 75, C.GRAY)}")
    print(f"  {c('SSN', C.CYAN):<15} {c('Area', C.CYAN):<7} {c('State', C.CYAN):<8} {c('Mode', C.CYAN):<15} {c('DOB', C.CYAN):<12}")
    print(f"  {c('─' * 75, C.GRAY)}")
    
    for s in ssns:
        ssn = s.get("ssn", "?")
        area = s.get("area", "?")
        state = s.get("state", "-") or "-"
        mode = s.get("mode", "-")
        dob = s.get("dob", "-")
        print(f"  {c(ssn, C.GREEN):<15} {area:<7} {c(state, C.BLUE):<8} {mode:<15} {dob:<12}")
    
    print(f"  {c('─' * 75, C.GRAY)}")
    print(f"  Total: {len(ssns)} SSNs generados")
    print()


# ─── Global State ───────────────────────────────────────────────────────────

current_mode = "randomized"  # 'randomized' or 'strict'
generated_cache = []  # Cache de SSNs generados en la sesion


# ─── Menu Handlers ──────────────────────────────────────────────────────────

def cmd_generate_single():
    """Generate a single SSN."""
    global generated_cache
    ssn_data = generate_ssn(randomized=(current_mode == "randomized"))
    generated_cache.append(ssn_data)
    print_ssn_table([ssn_data], "SINGLE SSN")
    input(f"\n  {c('Press Enter...', C.GRAY)}")


def cmd_generate_batch():
    """Generate N SSNs."""
    global generated_cache
    try:
        n_str = input(f"  {c('Cantidad de SSNs a generar: ', C.GREEN)}").strip()
        n = int(n_str) if n_str else 10
        n = max(1, min(n, 1000))  # Limite 1000
    except ValueError:
        n = 10
    
    print(f"\n  {c(f'Generando {n} SSNs...', C.YELLOW)}")
    ssns = generate_batch(count=n, randomized=(current_mode == "randomized"))
    generated_cache.extend(ssns)
    print_ssn_table(ssns[:20], f"BATCH: {n} SSNs (mostrando 20)")
    if n > 20:
        print(f"  {c(f'(... y {n - 20} mas)', C.GRAY)}")
    input(f"\n  {c('Press Enter...', C.GRAY)}")


def cmd_generate_by_state():
    """Generate SSNs for a specific state."""
    global generated_cache
    
    state = input(f"  {c('Codigo de estado (ej: CA, NY, FL): ', C.GREEN)}").strip().upper()
    
    try:
        n_str = input(f"  {c('Cantidad (default 5): ', C.GREEN)}").strip()
        n = int(n_str) if n_str else 5
        n = max(1, min(n, 200))
    except ValueError:
        n = 5
    
    try:
        print(f"\n  {c(f'Generando {n} SSNs para {state}...', C.YELLOW)}")
        ssns = generate_batch(count=n, state=state)
        generated_cache.extend(ssns)
        print_ssn_table(ssns, f"STATE: {state} — {n} SSNs")
    except ValueError as e:
        print(f"\n  {c(f'Error: {e}', C.RED)}")
    
    input(f"\n  {c('Press Enter...', C.GRAY)}")


def cmd_generate_with_dob():
    """Generate SSNs with synthetic DOB."""
    global generated_cache
    
    try:
        n_str = input(f"  {c('Cantidad (default 5): ', C.GREEN)}").strip()
        n = int(n_str) if n_str else 5
        n = max(1, min(n, 200))
    except ValueError:
        n = 5
    
    print(f"\n  {c('Generando SSNs con fecha de nacimiento...', C.YELLOW)}")
    ssns = generate_with_details(count=n, randomized=(current_mode == "randomized"), include_dob=True)
    generated_cache.extend(ssns)
    print_ssn_table(ssns, f"SSNs + DOB: {n}")
    input(f"\n  {c('Press Enter...', C.GRAY)}")


def cmd_validate():
    """Validate an SSN."""
    ssn = input(f"  {c('SSN a validar (XXX-XX-XXXX o XXXXXXXXX): ', C.GREEN)}").strip()
    print()
    print(f"  {explain_errors(ssn)}")
    
    # Mostrar estado si es valido
    result = validate_ssn(ssn)
    if result["valid"] and result["parsed"]:
        area = result["parsed"][0]
        state = get_state_for_area(area)
        if state != "UNKNOWN":
            print(f"  Estado historico: {c(state, C.BLUE)} (pre-2011)")
    
    input(f"\n  {c('Press Enter...', C.GRAY)}")


def cmd_bulk_validate():
    """Validate multiple SSNs from a file."""
    filepath = input(f"  {c('Ruta del archivo (txt, uno por linea): ', C.GREEN)}").strip()
    
    if not os.path.exists(filepath):
        print(f"\n  {c('Archivo no encontrado.', C.RED)}")
        input(f"\n  {c('Press Enter...', C.GRAY)}")
        return
    
    with open(filepath, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
    
    valid = 0
    invalid = 0
    
    print(f"\n  {c(f'Validando {len(lines)} SSNs...', C.YELLOW)}")
    print(f"  {c('─' * 60, C.GRAY)}")
    
    for line in lines:
        result = validate_ssn(line)
        if result["valid"]:
            valid += 1
            print(f"  {c('✅', C.GREEN)} {result['formatted']}")
        else:
            invalid += 1
            print(f"  {c('❌', C.RED)} {line:<15} → {result['errors'][0]}")
    
    print(f"  {c('─' * 60, C.GRAY)}")
    print(f"  {c(f'✅ Validos: {valid}  |  ❌ Invalidos: {invalid}  |  Total: {len(lines)}', C.BOLD)}")
    input(f"\n  {c('Press Enter...', C.GRAY)}")


def cmd_save(fmt: str):
    """Save generated SSNs to a file."""
    global generated_cache
    
    if not generated_cache:
        print(f"\n  {c('No hay SSNs en cache. Genera algunos primero.', C.YELLOW)}")
        input(f"\n  {c('Press Enter...', C.GRAY)}")
        return
    
    filename = f"data/ssns_{datetime.now():%Y%m%d_%H%M%S}.{fmt}"
    path = save_to_file(generated_cache, filename, format=fmt)
    print(f"\n  {c(f'✅ Guardados {len(generated_cache)} SSNs en:', C.GREEN)}")
    print(f"     {path}")
    input(f"\n  {c('Press Enter...', C.GRAY)}")


def cmd_stats():
    """Show generator statistics."""
    stats = get_stats()
    
    print(f"""
  {c('📊 GENERATOR STATISTICS', C.BOLD)}
  {c('─' * 50, C.GRAY)}

  {c('MODO HISTORICO (pre-2011):', C.CYAN)}
     Areas disponibles:     {stats['historical_areas']:,}  (001-{772}, excl. 666)
     SSNs posibles:         {stats['total_possible_ssns_historical']:,}

  {c('MODO RANDOMIZADO (post-2011):', C.CYAN)}
     Areas disponibles:     {stats['randomized_areas']:,}  (001-{899}, excl. 000, 666, 900-999)
     SSNs posibles:         {stats['total_possible_ssns_randomized']:,}

  {c('ESTADOS:', C.CYAN)}
     Con areas historicas:  {stats['states_available']}
     Codigos:               {', '.join(stats['state_codes'][:15])}...

  {c('MODO ACTUAL:', C.BOLD)}
     {current_mode.upper()}
""")
    input(f"\n  {c('Press Enter...', C.GRAY)}")


def cmd_list_states():
    """List all available states with their area ranges."""
    print(f"\n  {c('📋 ESTADOS CON AREAS HISTORICAS (pre-2011)', C.BOLD)}")
    print(f"  {c('─' * 65, C.GRAY)}")
    print(f"  {c('Codigo', C.CYAN):<8} {'Estado':<20} {'Rangos de Area':<25}")
    print(f"  {c('─' * 65, C.GRAY)}")
    
    state_names = {
        "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas",
        "CA": "California", "CO": "Colorado", "CT": "Connecticut",
        "DE": "Delaware", "DC": "DC", "FL": "Florida", "GA": "Georgia",
        "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana",
        "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
        "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts",
        "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
        "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada",
        "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico",
        "NY": "New York", "NC": "North Carolina", "ND": "North Dakota",
        "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania",
        "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
        "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont",
        "VA": "Virginia", "WA": "Washington", "WV": "West Virginia",
        "WI": "Wisconsin", "WY": "Wyoming",
        "PR": "Puerto Rico", "GU": "Guam", "VI": "Virgin Islands",
        "AS": "American Samoa", "MP": "N. Mariana Islands",
        "MIL": "Military",
    }
    
    for code in sorted(STATE_AREAS.keys()):
        name = state_names.get(code, code)
        ranges = STATE_AREAS[code]
        ranges_str = ", ".join([f"{s:03d}-{e:03d}" for s, e in ranges])
        print(f"  {c(code, C.GREEN):<8} {name:<20} {ranges_str}")
    
    print(f"\n  {c('NOTA:', C.YELLOW)} Desde 2011, los SSNs ya NO se asignan por ubicacion geografica.")
    print(f"  Los datos historicos son solo de referencia.")
    
    input(f"\n  {c('Press Enter...', C.GRAY)}")


def cmd_toggle_mode():
    """Toggle between randomized and strict mode."""
    global current_mode
    current_mode = "strict" if current_mode == "randomized" else "randomized"
    mode_name = "RANDOMIZED (post-2011)" if current_mode == "randomized" else "STRICT (pre-2011, areas historicas)"
    print(f"\n  {c(f'✅ Modo cambiado a: {mode_name}', C.GREEN)}")
    input(f"\n  {c('Press Enter...', C.GRAY)}")


# ─── CLI Command Mode ───────────────────────────────────────────────────────

def cli_mode():
    """Handle CLI arguments for non-interactive mode."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="🔢 SSN Generator — Genera SSNs validos segun reglas SSA",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    parser.add_argument("command", nargs="?", help="Comando a ejecutar")
    parser.add_argument("-n", "--count", type=int, default=1, help="Cantidad de SSNs a generar")
    parser.add_argument("-s", "--state", type=str, help="Estado para generar SSNs (ej: CA)")
    parser.add_argument("-o", "--output", type=str, help="Archivo de salida")
    parser.add_argument("-f", "--format", type=str, choices=["json", "csv", "txt"], default="txt", help="Formato de salida")
    parser.add_argument("--strict", action="store_true", help="Usar modo strict (pre-2011)")
    parser.add_argument("--with-dob", action="store_true", help="Incluir fecha de nacimiento")
    
    args = parser.parse_args()
    
    if not args.command:
        return False  # Interactive mode
    
    cmds = {
        "generate": _cli_generate,
        "validate": _cli_validate,
        "stats": _cli_stats,
        "states": _cli_states,
    }
    
    fn = cmds.get(args.command)
    if fn:
        fn(args)
        return True
    
    print(f"Comando desconocido: {args.command}")
    parser.print_help()
    return True


def _cli_generate(args):
    randomized = not args.strict
    count = args.count
    
    if args.state:
        try:
            ssns = generate_batch(count=count, state=args.state.upper())
        except ValueError as e:
            print(f"Error: {e}")
            return
    else:
        if args.with_dob:
            ssns = generate_with_details(count=count, randomized=randomized, include_dob=True)
        else:
            ssns = generate_batch(count=count, randomized=randomized)
    
    if args.output:
        path = save_to_file(ssns, args.output, format=args.format)
        print(f"✅ {len(ssns)} SSNs guardados en: {path}")
    else:
        for s in ssns:
            state_info = f" [{s.get('state', '?')}]" if s.get('state') else ""
            dob_info = f" DOB:{s.get('dob')}" if s.get('dob') else ""
            print(f"{s['ssn']}{state_info}{dob_info}")


def _cli_validate(args):
    ssn_input = args.count or input("SSN: ").strip()
    print(explain_errors(str(ssn_input)))


def _cli_stats(args):
    stats = get_stats()
    print(f"SSN Generator Stats:")
    print(f"  Historical SSNs possible: {stats['total_possible_ssns_historical']:,}")
    print(f"  Randomized SSNs possible: {stats['total_possible_ssns_randomized']:,}")
    print(f"  States with areas: {stats['states_available']}")


def _cli_states(args):
    for code in sorted(STATE_AREAS.keys()):
        ranges = STATE_AREAS[code]
        ranges_str = ", ".join([f"{s:03d}-{e:03d}" for s, e in ranges])
        print(f"  {code}: {ranges_str}")


# ─── Main Loop ──────────────────────────────────────────────────────────────

def main():
    """Main entry point."""
    # Try CLI mode first
    if len(sys.argv) > 1:
        if cli_mode():
            return
    
    # Interactive mode
    print_banner()
    
    while True:
        print_menu()
        choice = input(f"  {c('Select option: ', C.GREEN)}").strip()
        
        handlers = {
            "1": cmd_generate_single,
            "2": cmd_generate_batch,
            "3": cmd_generate_by_state,
            "4": cmd_generate_with_dob,
            "5": cmd_validate,
            "6": cmd_bulk_validate,
            "7": lambda: cmd_save("json"),
            "8": lambda: cmd_save("csv"),
            "9": lambda: cmd_save("txt"),
            "10": cmd_stats,
            "11": cmd_list_states,
            "12": cmd_toggle_mode,
        }
        
        handler = handlers.get(choice)
        if handler:
            handler()
        elif choice == "0":
            print(f"\n  {c('👋 Hasta luego!', C.YELLOW)}")
            break
        else:
            print(f"\n  {c('Opcion invalida.', C.RED)}")


if __name__ == "__main__":
    main()
