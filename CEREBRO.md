# 🔢 SSN Generator — CEREBRO.md

## Estado Actual (Julio 2026)

### ✅ Módulos Completados

| Módulo | Status | Descripción |
|--------|--------|-------------|
| 🎲 SSN Generator | ✅ | Generación SSA-compliant (Histórico + Randomized) |
| 👤 Identities | ✅ | Identidades sintéticas completas |
| 🛡️ Survey-Proof | ✅ | SSNs optimizados para verificación |
| 💳 CC Generator | ✅ | Tarjetas Luhn-válidas (Visa, MC, Amex, Discover) |
| 🏦 Bank Accounts | ✅ | ABA routing + cuentas bancarias por banco |
| 📊 Enrichment | ✅ | Ocupación, ingresos, educación, crédito, vivienda |
| 🗺️ US Map | ✅ | Mapa interactivo con 57 estados/territorios |
| 🧬 Pattern Analyzer | ✅ | Análisis demográfico, coherencia SSN |
| 🏆 Full Profile | ✅ | Perfiles completos (identidad + CC + Bank + análisis) |
| 💬 AI Chat | ✅ | Asistente por lenguaje natural |
| 🚀 Master Generator | ✅ | Panel unificado con TODOS los filtros |
| 🗺️ Live Map | ✅ | Mapa real Leaflet + OSM + generación desde ubicación |

### 🔗 Live Map — Features

- Búsqueda de direcciones reales (Nominatim/OSM)
- Geocodificación reversa (lat/lng → dirección)
- Datos demográficos por ubicación
- Simulación de propiedades y residentes
- Click en residente → genera perfil con SU nombre + SSN + CC + Bank ✅
- Panel de perfil completo con tarjetas y cuentas bancarias ✅

### 🐛 Bugs Corregidos

| Bug | Fix |
|-----|-----|
| Nomimatin 403 Forbidden | User-Agent cambiado, urlencode() en vez de quote manual |
| Live Map sin CC/Bank display | generateLivemapProfile() + generateProfileForResident() ahora muestran fin |
| Master Generator age_range crash | Min/max sorting en profile_age |
| showMasterDetail() ReferenceError | variable p → profile |
| Master state dropdown vacío | loadStates() ahora incluye masterState |

### 📡 API Endpoints (31 total)

- /api/master — Master Generator
- /api/address/search — Búsqueda de direcciones
- /api/address/geocode — Geocodificación directa
- /api/address/reverse — Geocodificación reversa
- /api/address/generate — Perfil desde ubicación
- /api/generate, /api/validate, /api/stats, /api/states
- /api/identities, /api/enrich, /api/survey
- /api/cc, /api/cc/issuers, /api/cc/validate
- /api/bank, /api/bank/banks, /api/bank/validate
- /api/profile, /api/export, /api/download/
- /api/chat, /api/chat/presets
- /api/patterns/* (5 endpoints)
