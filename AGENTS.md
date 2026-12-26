# Cantillon1 — Agent Guide

Public name: **IMDEC, Instituto Marxista de Estadísticas y Censos** (`lib/constants/marca.js`; independent project, not related to INDEC, and the UI must say so). Formerly "Cantillon Tracker"; technical names (repo, Cloud Run service, DB) keep `cantillon`. A dark-themed Next.js dashboard visualizing Argentina's fiscal/monetary wealth-transfer flows across four administrations (Kirchner 2003–15, Macri 2015–19, Fernandez 2019–23, Milei 2023–26).

## Commands

- `yarn dev` — dev server (host 0.0.0.0:3000, memory cap 512MB, 2s webpack polling for containerized dev)
- `yarn build` / `yarn start` — production
- **No lint or test scripts.** Testing is agent-driven (see "Testing").

## Tech Stack

- Next.js 15.5.16, App Router, **JavaScript/JSX (no TypeScript)**
- Tailwind CSS 3.4 + shadcn/ui (New York style, `.jsx`, `tsx: false`, lucide icons)
- @tanstack/react-query (client data) • MongoDB native driver (server-only, module-level cached client)
- recharts + d3/d3-sankey (charts) • react-hook-form + zod (forms) • sonner (toasts)
- Package manager: **yarn** (classic)

## Structure & Conventions

- **Dashboard shell (3 tabs)**: `components/Shell.jsx` renders a sticky `components/Navbar.jsx` (Cantillon & Fiscal / Marxian Accounts / Integrated Reproduction tabs) + a global `components/GlobalControls.jsx` control panel (policy period selector, USD/ARS parity toggle, real-term slider) above `components/Pagina.jsx`, which switches views from `lib/dashboard-context.jsx`.
- **Tab views**: `components/CantillonDashboard.jsx` (App A, the main fiscal/monetary dashboard), `components/MarxianView.jsx` (App B) and `components/ReproductionView.jsx` (App C, full render pass: Super-Sankey via `components/SuperSankey.jsx`, dept flow matrix, c/v/s value categories, simple + expanded reproduction panels, pipeline edge list; local accumulation-rate slider refetches `fetchPayload` with `accumulation_rate`). `components/PythonEngineView.jsx` is the shared KPI/loading/error scaffold (`fetchPayload`, `KpiCard`).
- **Start page**: `components/InicioView.jsx` (Spanish) is the default view at `/`; `components/Pagina.jsx` picks the view on the server from `?view=` so Inicio, About and Marxian Accounts (default controls, via `lib/motor.js`) ship as HTML text. View ids: `lib/vistas.js`. Tab links: `components/VistaLink.jsx`.
- **Languages**: Spanish at `/`, English at `/en` (own root layouts, `app/(es)` and `app/en`, both using `components/Shell.jsx`). UI text lives in `lib/textos/*.js` with the same keys in both; numbers are named and formatted by `lib/rotular-cuentas.js` and `lib/formato-numeros.js` (every KPI key Python emits needs text there); never hardcode text in translated views (`tests/chat/idiomas.test.mjs`). Terms: `docs/glosario_es_en.md`.
- **Logo**: `components/Simbolo.jsx` (sin letras, tamaños chicos) y `public/marca/` (versión con c, v y s, íconos, imágenes para compartir por idioma). El rojo #E0201B es solo de la marca.
- **Routing**: tab state lives in the global dashboard context; view is mirrored in the `?view=` search param (the three tabs are not separate routes).
- **Path aliases**: `@/components/*`, `@/lib/*`, `@/app/*` (see `jsconfig.json`).
- **Naming**: components PascalCase; files kebab-case; keep JS/JSX everywhere.
- **Data flow**: client `fetch` → API route → embedded dataset or Mongo cache (BCRA live proxy, 5-min TTL, seed fallback). A synthesized live "Milei quarter" is merged into series/metrics.
- **Datasets**: `lib/seedData.js` (`POLICY_PERIODS`, `QUARTERLY_SERIES`, `FISCAL_FLOWS`, `EXTRACTION_DESTINATION`, `FISCAL_CAPTURE_BY_SECTOR`) and `lib/regionalBenchmarks.js` (LatAm benchmark tooltips).
- **testIds**: central registry in `lib/constants/testIds/` — camelCase keys → kebab-case values (e.g. `home-period-tab`); required by the qabot e2e matcher. Never hardcode test ids inline.
- **Aesthetic**: JetBrains Mono, amber (#ffb020)/cyan glow, scanline/blink animations, uppercase micro-labels, "INFO ::" hover cards, status pills. Finance palette tokens in `globals.css`: `--up` (TradingView green), `--down` (red), `--grid` (neon grid); utilities `.grid-neon`, `.value-up`, `.value-down`, `.text-glow-up/down`. Tab switching happens client-side (`ssr:false` dynamic imports).

## Python metric engines (`python/`)

- **Python package with one external dependency**: `xlrd>=2.0.1` (for Excel parsing). Install: `pip install -r requirements.txt`.
- `data_loader.py` mirrors `route.js` normalization: API-first (`CANTILLON_API_URL`, default `localhost:3000/api`), falls back to parsing `lib/seedData.js`.
- Engines: `cantillon_metrics.py` (App A: CMPI, FPI), `marxian_metrics.py` (App B: s/v, c/v, p'), `reproduction_metrics.py` (App C: dept I/II/III matrices, simple + expanded reproduction, Super-Sankey pipeline).
- `cou_ingester.py` parses the frozen INDEC COU (Cuadros de Oferta y Utilización) workbook in `data/congelado/`. Provides actual economic flow data from Argentina's Supply and Use Tables for enhanced reproduction metrics.
- `participaciones.py`: conventional shares of VAB in %, rounded, by quarter / year / period (ratio of sums). Consumers copy them; never recompute in JS.
- `serve.py` is the CLI bridge: `python3 -m python.serve --app a|b|c|all --period <id> --mode nominal|usd [--accumulation-rate 0..1]` → single JSON doc on stdout.
- `payloads.py` shapes engine output into `{charts, kpis, sankey, raw}` (Plotly arrays, Bloomberg-style KPI grid, Sankey matrices).
- **API exposure**: `GET /api/python?app=a|b|c|all&period=milei&mode=nominal&accumulation_rate=0.5` (route in `app/api/python/[[...path]]/route.js`) spawns the bridge. `GET /api/python` (no selector) and `GET /api/python/health` return the info/health doc; path-style `/api/python/<id>` also works. Requires `python3` on PATH.

## Config

- `next.config.js`: `output: 'standalone'`, images unoptimized, `serverExternalPackages: ['mongodb']`; headers: no framing by other sites (`frame-ancestors 'self'`), read-only CORS (GET), `nosniff`.
- Mongo: `MONGO_URL` env, DB `cantillon`, collections `autosync_cache`, `bcra_cache`, `snapshots`.
- Deploy: Google Cloud Run (`Dockerfile`, Node + Python in one container), continuous deploy from `main` via Cloud Build (`cloudbuild.yaml`); Firebase Hosting in front (`deploy/firebase/`). Guide: `docs/despliegue_cloud_run.md`. Write endpoints (POST) need `ADMIN_TOKEN`.
- Python dependencies: `requirements.txt` contains `xlrd>=2.0.1` for COU Excel parsing.

## COU Data Integration

- **Source**: INDEC COU 2018 (Cuadros de Oferta y Utilización) - Argentina's Supply and Use Tables
- **File**: frozen at `data/congelado/sh_cou_08_21.xls` (SHA-256 in `manifest.json`; origin `https://www.indec.gob.ar/ftp/cuadros/economia/sh_cou_08_21.xls`). `python/cou_ingester.py` reads it and never downloads (regla 14, IMD-47)
- **Cache**: Parsed data cached to `/tmp/cantillon_cou/cou_2018_<sha12>.json`
- **Usage**: `reproduction_metrics.py` loads COU data to enhance department flow analysis with actual economic inter-sector flows
- **Fallback**: If COU unavailable, falls back to hardcoded fiscal flow assignments

## EPH Data Integration (Encuesta Permanente de Hogares)

- **Source**: INDEC EPH household survey microdata (Personas + Hogares TXT files)
- **File**: `python/eph_processor.py` processes raw EPH microdata into labor market indicators
- **Cache**: Aggregated results cached to `/tmp/cantillon_eph/eph_aggregated.json`
- **Usage**: `marxian_metrics.py` uses real EPH data for the Reserve Army (EIR) index when available, replacing the proxy wage/GDP/CPI index
- **CLI**: `python3 -m python.serve --app b --eph-dir /path/to/eph/files` to load raw EPH data
- **Env**: `EPH_DATA_DIR` environment variable can also specify the EPH data directory
- **Fallback**: If EPH unavailable, falls back to the proxy Reserve Army index (wage/GDP/CPI)
- **KPIs**: 8 EPH-specific KPIs appear in App B when data is available (unemployment, informal, precarization, EIR breakdown)
- **EIR Theory**: Marx's relative surplus population — Flotante (unemployed ≤ 1 year + subocupados + informal; ficha Q15), Latente (discouraged + unpaid family), Estancado (unemployed > 1 year)

## Testing

- **No in-repo JS test framework.** Protocol documented in `test_result.md`:
  - Backend (API) tests first; frontend tests only with explicit user permission.
  - Uses an external "qabot" e2e matcher against the `data-testid` registry; screenshots go in `.screenshots/`.
  - Validate UI at 1920×1000. HoverCard tooltips must not clip — verify overflow per panel.
- **Hito A:** a partir del Hito A existe `yarn test:cuenta` (pytest).
- `memory/` is agent scratch space (do not commit `test_credentials.md`).

# Bloque para AGENTS.md

Pegar al final de `AGENTS.md`. Además, **reemplazar** en la sección de testing la frase que dice que
no hay scripts de test ni lint: a partir del Hito A existe `yarn test:cuenta` (pytest).

---

## Hito A — cuenta de referencia 2024-T1 (reglas obligatorias)

Antes de tocar código, leé `docs/hito_a/README.md` y los archivos que enumera.

### Reglas económicas (no negociables)
1. Ninguna fórmula económica fuera de `spec/cuenta_referencia_2024T1.yaml` y del motor `python/cuenta/`.
2. Un indicador no disponible devuelve `None` con estado `no_disponible`. **Nunca 0**, nunca un valor estimado.
3. Prohibido en datos económicos: `.get(x, 0)`, `except Exception: pass`, fallbacks silenciosos,
   proporciones fijas (p. ej. 60/40) y defaults que clasifiquen en silencio (p. ej. «todo lo desconocido va al Dept III»).
4. `c` jamás se calcula como `VAB − v − s` ni a partir de la distribución del VAB.
5. No mezclar magnitudes anualizadas con trimestrales, unidades, versiones o ramas superpuestas.
6. Las decisiones D1a–D6 las toman Pablo y Cristian. **No se implementan ni se "completan" por iniciativa del agente.**
7. Si falta una regla, un dato o una versión de fuente: **parar y avisar**. No inventar.

### Reglas de proceso
8. Un commit por tarea (C0–C11 en `docs/hito_a/02_plan_commits.md`). No mezclar tareas.
9. Correr `yarn test:cuenta` antes de cada commit. No hacer commit con tests en rojo.
10. No modificar `tests/cuenta/referencia/` (valores de referencia independientes). No ajustar un valor esperado
    para que un test pase: si un test falla, se corrige el código o se documenta la decisión que lo invierte.
11. Cada test de `tests/cuenta/linea_base/` que se invierta debe citar en el mensaje de commit el hallazgo (Hn) y la decisión que lo justifica.
12. Calcular solo en Python. No duplicar lógica en `lib/` ni en `route.js`.
13. Todo `data-testid` nuevo se registra en `lib/constants/testIds/`.
14. Las fuentes de la cuenta viven en `data/congelado/` con SHA-256; el motor no descarga nada.

### Qué puede delegarse y qué no
- Delegable (con revisión): parsers de fuentes, esquema/validador del contrato, estructura de tests, CI, componentes de UI.
- Revisión manual obligatoria: `python/cuenta/operaciones.py`, el contrato YAML, tests de nivel 3 y negativos,
  cualquier diff en `marxian_metrics.py` y `reproduction_metrics.py`.
- No delegable: qué variable alimenta a cuál, valores de referencia, tolerancias.
# Bloque para AGENTS.md

Pegar al final de `AGENTS.md`. Además, **reemplazar** en la sección de testing la frase que dice que
no hay scripts de test ni lint: a partir del Hito A existe `yarn test:cuenta` (pytest).

---

## Hito A — cuenta de referencia 2024-T1 (reglas obligatorias)

Antes de tocar código, leé `docs/hito_a/README.md` y los archivos que enumera.

### Reglas económicas (no negociables)
1. Ninguna fórmula económica fuera de `spec/cuenta_referencia_2024T1.yaml` y del motor `python/cuenta/`.
2. Un indicador no disponible devuelve `None` con estado `no_disponible`. **Nunca 0**, nunca un valor estimado.
3. Prohibido en datos económicos: `.get(x, 0)`, `except Exception: pass`, fallbacks silenciosos,
   proporciones fijas (p. ej. 60/40) y defaults que clasifiquen en silencio (p. ej. «todo lo desconocido va al Dept III»).
4. `c` jamás se calcula como `VAB − v − s` ni a partir de la distribución del VAB.
5. No mezclar magnitudes anualizadas con trimestrales, unidades, versiones o ramas superpuestas.
6. Las decisiones D1a–D6 las toman Pablo y Cristian. **No se implementan ni se "completan" por iniciativa del agente.**
7. Si falta una regla, un dato o una versión de fuente: **parar y avisar**. No inventar.

### Reglas de proceso
8. Un commit por tarea (C0–C11 en `docs/hito_a/02_plan_commits.md`). No mezclar tareas.
9. Correr `yarn test:cuenta` antes de cada commit. No hacer commit con tests en rojo.
10. No modificar `tests/cuenta/referencia/` (valores de referencia independientes). No ajustar un valor esperado
    para que un test pase: si un test falla, se corrige el código o se documenta la decisión que lo invierte.
11. Cada test de `tests/cuenta/linea_base/` que se invierta debe citar en el mensaje de commit el hallazgo (Hn) y la decisión que lo justifica.
12. Calcular solo en Python. No duplicar lógica en `lib/` ni en `route.js`.
13. Todo `data-testid` nuevo se registra en `lib/constants/testIds/`.
14. Las fuentes de la cuenta viven en `data/congelado/` con SHA-256; el motor no descarga nada.

### Qué puede delegarse y qué no
- Delegable (con revisión): parsers de fuentes, esquema/validador del contrato, estructura de tests, CI, componentes de UI.
- Revisión manual obligatoria: `python/cuenta/operaciones.py`, el contrato YAML, tests de nivel 3 y negativos,
  cualquier diff en `marxian_metrics.py` y `reproduction_metrics.py`.
- No delegable: qué variable alimenta a cuál, valores de referencia, tolerancias.
