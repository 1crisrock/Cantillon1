# 01 — Auditoría del paso 0

**Método:** lectura estática de los archivos citados. **Nada se ejecutó.** Los hallazgos marcados *(inferido)* se deducen del código
y de las cifras de la especificación; hay que confirmarlos ejecutando. Fecha de la auditoría: 22-oct-2026.

Archivos leídos: `AGENTS.md`, `python/{marxian_metrics,reproduction_metrics,data_loader,serve,payloads,indec_ingester}.py`,
`scripts/audit_2024q1.py`, `app/api/backtest/route.js`, `app/api/python/[[...path]]/route.js`, `components/BacktestingView.jsx`.
**No leídos:** `MarxianView.jsx`, `MarxianCharts.jsx`, `ReproductionView.jsx`, `SuperSankey.jsx`, `PythonEngineView.jsx`, `Navbar.jsx`,
`cou_ingester.py`, `eph_processor.py`, `lib/` (salvo lo citado en `AGENTS.md`).

## 1. Dónde se calcula hoy cada cosa

| Punto de entrada | Código | Fuente de datos | Qué calcula |
|---|---|---|---|
| `/api/backtest` | `scripts/audit_2024q1.py` | CSV 323.1 de datos.gob.ar, **descarga en vivo** en cada ejecución | c, v, s, s/v, c/v, p′, α configurable (por CLI) |
| `/api/python?app=b` | `python/marxian_metrics.py` | `indec_ingester.fetch_all_series()` en vivo (el puente fuerza `CANTILLON_PREFER_API=0`) o flujos fiscales del seed | c, v, s por trimestre y por período |
| `/api/python?app=c` | `python/reproduction_metrics.py` | Flujos fiscales (seed) y COU 2018 | Departamentos, balances de reproducción |

Son **tres implementaciones**. `audit_2024q1.py` no importa nada de `python/`: repite la fórmula.

## 2. Hallazgos

Severidad: **A** contradice un principio y produce cifras equivocadas · **M** riesgo/ambigüedad · **B** higiene.

| ID | Sev | Dónde | Qué pasa | Principio violado | Test | Commit |
|---|---|---|---|---|---|---|
| H1 | A | `marxian_metrics.decompose_cgi_imo` | `row.get("RTA"/"EBE"/"IMB"/"VAB_pb", 0.0)`: un faltante se vuelve 0. Explica el 155,3 / 0 / 203,2 (v = RTA, s = 0, c = VAB − RTA) | «Nada se reemplaza por cero» | T02 | C2 |
| H2 | A | `decompose_cgi_imo` | Suma los valores de todos los trimestres del período. Si las series son anualizadas, suma tasas anuales | Regla de temporalidad (paso 1) | T03 | C2 / C6 |
| H3 | A | `decompose_cgi_imo` | `c = VAB − v − s` (residuo = OINS); `value_identity.balanced` verifica `c+v+s ≈ total`: tautología | Prueba negativa 1 | T01 | C10 |
| H4 | M | `marxian_metrics._resolve_source` | `source="auto"` elige fiscal o CGI según haya datos: la misma pantalla puede mostrar definiciones distintas | Cuenta única | — | C7 |
| H5 | A | `data_loader.has_cgi_imo` | Considera que hay datos si existe ≥70 % de los **trimestres**, sin verificar las 5 **variables**. Combinado con H1 produce s = 0 | Cobertura explícita | T04 | C2 |
| H6 | M | `marxian_metrics.quarterly_decomposition` | Serie trimestral **modelada** (c ∝ índice de PIB, v ∝ índice salarial, s residuo) presentada como si fuera observada | Imputación visible | — | C10 |
| H7 | A | `reproduction_metrics.cou_enhanced_value_category` | `v = 0.6·VAB`, `s = 0.4·VAB` fijos («provisional»), `c` = consumo intermedio de un COU **de 2018** | Imputación en silencio | T12 | C10 |
| H8 | A | `reproduction_metrics.simple_reproduction` | «Balance I (X1 − c)» compara ingresos fiscales de una clasificación con gastos fiscales clasificados: no son magnitudes de producción | Balances de reproducción | — | C10 |
| H9 | M | `reproduction_metrics.department_of` | Todo nombre desconocido cae en el Dept III | Cobertura explícita | T11 | C10 |
| H10 | A | `marxian_metrics.compute_all`, `reproduction_metrics.compute_all`, `data_loader.has_cou/has_eph` | `except Exception: pass` / `return False`. «COU: Not Available» probablemente es un error real tragado *(inferido)* | Auditable | T13 | C2 |
| H11 | A | `indec_ingester.normalize_observations` | `if "_PCT_" in variable` nunca se cumple (los nombres son `RTA_PCT`, etc.). Las series en % se guardan como `ARS_millions`/`basic_prices`; `IMO_JOBS` también | Unidad declarada | T05 | C3 |
| H12 | A | `indec_ingester` | `publication_date` fija en `"2024-07-16"`; `vintage` = momento de descarga. Procedencia falsa | Versión por fuente | T06 | C3 |
| H13 | M | `indec_ingester` | Solo `sector: "TOTAL"`; sin ramas, sin horas (HA/HNA), sin puestos (PA/PNA); sin marca de anualizado | Marco (paso 1) | — | C4 |
| H14 | M | `indec_ingester.fetch_all_series` | `val is not None`: los nulos se descartan sin aviso. Hipótesis para la IMB que termina en 2019-T1 *(inferido; correr `--dry-run`)* | Auditable | T07 | C3 |
| H15 | A | `audit_2024q1`, `indec_ingester` | Descarga en vivo, sin versión ni hash. El VAB de 358,5 es probablemente la versión vigente al descargar *(inferido)* | Fuentes congeladas | — | C4 / C8 |
| H16 | A | `audit_2024q1` checks `identity_value`, `ratio_sv` | Tautológico / «consistente» sin comparar `s/v` con `EBE/RTA` | Prueba negativa 1 | T09 | C8 |
| H17 | A | `audit_2024q1` | `c` negativo con `status: "ok"`; publica `c_v` y `p_prime = s/(c+v)` con `c` residual | «No disponible» | T08 | C8 |
| H18 | M | `audit_2024q1`, `serve.py` | `float("nan")` en `s_v/c_v/p_prime` → `json.dump` emite `NaN` (JSON inválido) → `JSON.parse` falla en el route | Robustez | T10 | C2 |
| H19 | A | `components/BacktestingView.jsx` | `ok: metrics != null` → «🟢 Verificado» en v, s, c y s/v sin depender de ningún chequeo. Etiquetas «Remuneración Asalariada (v)», «Capital Constante (c)». Textos «cada cifra proviene exclusivamente de INDEC», «no hay interpolación». «BRIDGE LIVE» fijo. `α = 0.50` fijo. Selector de 41 trimestres | Rotulado | T15 | C9 |
| H20 | M | `payloads.build_app_b` | En modo `cgi_imo`, el Sankey aplica `scale = 1/1000` (M ARS→B ARS) a flujos fiscales en T ARS *(inferido)* | Unidades | — | C10 |
| H21 | A | `payloads.build_app_c` | KPIs `balance_i`/`balance_ii` con tono verde si |valor| < 1 | No disponible | — | C10 |
| H22 | M | `app/api/python/[[...path]]/route.js` | Validación triplicada (route, `serve.py`, `infoDoc`); error = HTTP 500 con stdout/stderr crudo; cada request descarga datos varias veces (`has_cgi_imo` → `cgi_imo_ts`); comentario sobre auto-llamadas desactualizado | Un solo contrato | — | C7 |
| H23 | B | `serve.py` | `json.dump(result, sys.stdout)` sin `allow_nan=False` | Robustez | T10 | C2 |
| H24 | B | `payloads`, UI | Convive «B ARS» (10⁹) con «T ARS» (10¹²); «billones» en español = T | Unidad declarada | — | C9 |

## 3. Contrato que la interfaz de Backtesting ya consume (no romper)

`status`, `quarter`, `generated_at`, `log[]` (strings; las que contienen `FAIL` se pintan en rojo),
`checks[].{id,label,status,expected,actual,detail}` con `status ∈ {ok,warn,fail}`,
`metrics.{v,s,c,s_v,identity_residual,identity_pct}`, `source.csv_url`.
`fmtM` y `fmtRatio` ya muestran «—» para `null`: pasar v, s, c a `null` no rompe la tabla.

## 4. Mapa «qué reemplaza a qué»

| Archivo | Pieza actual | Destino |
|---|---|---|
| `marxian_metrics.py` | `decompose_cgi_imo`, `_quarterly`, `_compute_cgi_imo`, `_resolve_source` | Se eliminan; los reemplaza `python/cuenta/` |
| `marxian_metrics.py` | `decompose`, `DESTINATION_CATEGORIES`, `SOURCE_CATEGORIES`, ratios sobre flujos fiscales | Pasan a `fiscal_reclasificado.py`, rotulados «flujos fiscales reclasificados» (no s/v ni p′) |
| `marxian_metrics.py` | `quarterly_decomposition` | Se elimina o se rotula «ilustrativo» y se oculta por defecto |
| `marxian_metrics.py` | `reserve_army_*` | No se tocan (proxy rotulado como proxy) |
| `reproduction_metrics.py` | `simple_reproduction`, `expanded_reproduction` | Devuelven `no_disponible` con requisitos |
| `reproduction_metrics.py` | `cou_enhanced_value_category` (60/40) | Se elimina; los datos COU 2018 se conservan para Hito B |
| `reproduction_metrics.py` | `value_category_matrix` | Depende de `fiscal_reclasificado`, no de `marxian_metrics` |
| `reproduction_metrics.py` | `department_of` | Un nombre desconocido levanta error |
| `data_loader.py` | `cgi_imo_ts`, `has_cgi_imo`, `cgi_imo`, `cgi_imo_totals` | Dejan de usarse para c, v, s; `has_cgi_imo` se corrige en C2 |
| `data_loader.py` | `cou_matrix`, `has_cou` | Se conservan sin `except` genérico |
| `serve.py` | `--source auto`, `app_b(source=…)` | Se quita `auto`; se agrega `--app cuenta` |
| `serve.py` | `--imb-alpha` | Se queda como parámetro de escenario |
| `payloads.py` | `kpi()` | Se agregan `status`, `requires`, `coverage` (opcionales) |
| `payloads.py` | `build_app_b` (c, v, s, ratios, matrix, Sankey) | Lee del motor, con `status` |
| `payloads.py` | `build_app_c` (`balance_*`, `delta_*`) | `no_disponible` con requisitos |
| `audit_2024q1.py` | Fórmulas c/v/s, checks `identity_value` y `ratio_sv` | Se eliminan; el script consume el motor |
| `audit_2024q1.py` | `_http_get`, `fetch_csv_row`, `fetch_crosscheck` | Pasan a `scripts/congelar_fuentes.py` |
| `indec_ingester.py` | Todo | No sirve como fuente de la cuenta (H11–H14); se arregla lo barato en C3 |
| `app/api/python/.../route.js` | `APPS`, `SOURCES` | Agregar `cuenta`; quitar `auto` |
| `BacktestingView.jsx` | Estado por fila, textos, selector | Estado desde el payload; textos reescritos; selector acotado al contrato |

## 5. Archivos de UI que se tocarán (C9)

`BacktestingView`, `MarxianView`, `MarxianCharts`, `ReproductionView`, `SuperSankey`, `PythonEngineView` (KpiCard), `Navbar`.
