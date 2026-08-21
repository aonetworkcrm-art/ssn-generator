# 🔢 SSN Generator — Social Security Number Generator

> **Genera SSNs válidos según las reglas oficiales del Social Security Administration (SSA)**  
> 100% Python puro — Sin dependencias externas

---

## 📋 Reglas Oficiales del SSA Implementadas

| Componente | Rango Válido | Excluye |
|------------|-------------|---------|
| **Area** (3 dígitos) | `001` a `899` | `000`, `666`, `900`-`999` |
| **Group** (2 dígitos) | `01` a `99` | `00` |
| **Serial** (4 dígitos) | `0001` a `9999` | `0000` |
| **Advertising range** | ❌ | `987-65-4320` a `987-65-4329` |

## 🚀 Uso Rápido

### Menú Interactivo
```bash
cd ssn-generator
python main.py
```

### CLI (línea de comandos)
```bash
# Generar 1 SSN
python main.py generate

# Generar 10 SSNs
python main.py generate -n 10

# Generar 5 SSNs para California
python main.py generate -n 5 -s CA

# Generar y guardar en JSON
python main.py generate -n 100 -o data/mis_ssns.json -f json

# Generar con fecha de nacimiento
python main.py generate -n 5 --with-dob

# Validar un SSN
python main.py validate 123-45-6789

# Ver estadísticas
python main.py stats

# Ver estados disponibles
python main.py states
```

## 📁 Estructura del Proyecto

```
ssn-generator/
├── main.py                    # CLI interactivo
├── core/
│   ├── ssn_generator.py       # Motor de generación
│   ├── validator.py           # Validador de SSNs
│   └── state_data.py          # Datos históricos por estado
├── data/                      # Output de SSNs generados
├── logs/                      # Logs
├── README.md                  # Esta documentación
└── requirements.txt           # Sin dependencias externas
```

## 🎯 Modos de Generación

| Modo | Descripción |
|------|-------------|
| **Randomized** (default) | Post-2011 — SSNs aleatorios, áreas 001-899 |
| **Strict** | Pre-2011 — Solo áreas históricas 001-772 |
| **State** | Área de un estado específico (ej: CA, NY, FL) |

## 🔍 Validación

Puedes validar cualquier SSN contra las reglas oficiales:

```bash
python main.py validate 987-65-4320
# → ❌ 987-65-4320 — SSN INVALIDO: Rango publicitario
```

## 📊 Capacidad del Generador

| Modo | SSNs Posibles |
|------|--------------|
| Histórico (pre-2011) | ~7.6 mil millones |
| Randomizado (post-2011) | ~8.8 mil millones |

## ⚖️ Nota Legal

Este proyecto genera números que **cumplen con el formato y reglas** de los SSNs del SSA,
pero **NO SON SSNs reales**. No están registrados en ninguna base de datos oficial.
Son números sintéticos que respetan la estructura. Use bajo su propia responsabilidad.
