# 02 — Plan de commits C0–C11

Rama: `hito-a-cuenta-referencia`. **Un commit por sesión de agente.** Estimación total: 4–5 semanas de una persona.
Los commits C0–C3 no dependen de decisiones económicas y se pueden hacer ya.

Modo de trabajo con el agente: primero modo **planificación** (solo lee y propone el diff), revisión humana, después modo **construcción**.

| Commit | Depende de | Riesgo |
|---|---|---|
| C0 infraestructura | — | Bajo |
| C1 línea base | C0 | Bajo |
| C2 estabilización | C1 | Medio |
| C3 ingester | C1 | Bajo |
| C4 fuentes congeladas | Sesión 1 (versión de fuente) | Medio |
| C5 núcleo (tipos, contrato) | C4 | Medio |
| C6 motor, controles, D1a | C5, D1a acordada, planilla de referencia | **Alto** |
| C7 puente (`--app cuenta`) | C6 | Medio |
| C8 backtest consume el motor | C7 | Medio |
| C9 interfaz | C8 | Medio |
| C10 refactor App B y App C | C9 | **Alto** |
| C11 cierre (CI, informe) | C10 | Bajo |

---

## C0 — Infraestructura
**Objetivo:** poder correr tests Python con un comando; reglas de agentes en su lugar.
**Archivos:** `requirements.txt` (+`pytest`, +`pyyaml`), `package.json` (`"test:cuenta": "python3 -m pytest tests/cuenta -q"`), `pytest.ini` o `pyproject.toml`, `tests/cuenta/linea_base/conftest.py`, `AGENTS.md` (bloque de `AGENTS_bloque.md`).
**No tocar:** nada de `python/`, `scripts/`, `app/`, `components/`.
**Aceptación:** `yarn test:cuenta` corre (0 tests o los de C1) sin error de importación.
**Prompt:**
> Leé AGENTS.md y docs/hito_a/README.md. Tarea C0: agregá pytest y pyyaml a requirements.txt, el script `test:cuenta` en package.json y un pytest.ini que apunte a tests/cuenta. Pegá el bloque de docs/hito_a/AGENTS_bloque.md en AGENTS.md y corregí la frase que dice que no hay tests. No modifiques python/, scripts/, app/ ni components/. Mostrame el plan antes de editar.

## C1 — Tests de caracterización (línea base)
**Objetivo:** fijar el comportamiento **actual**, defectos incluidos (ver `03_tests_caracterizacion.md`).
**Archivos:** `tests/cuenta/linea_base/*.py` (ya escritos en `tests_linea_base/`), golden JSON para T14.
**No tocar:** código de producción.
**Aceptación:** todos pasan salvo T05 (`xfail strict`). Cualquier ajuste se limita a **firmas e imports**, no a los valores esperados.
**Prompt:**
> Tarea C1. Copiá docs/hito_a/tests_linea_base/ a tests/cuenta/linea_base/. Ejecutá `yarn test:cuenta`. Si un test falla por firma, import o nombre de clave, ajustá SOLO esa llamada en la función auxiliar indicada; no cambies ningún assert ni valor esperado. Implementá T11–T14 según las instrucciones de 03_tests_caracterizacion.md leyendo antes reproduction_metrics.py. Reportá qué ajustaste.

## C2 — Estabilización
**Objetivo:** cortar los defectos más graves sin rediseñar.
**Cambios:**
1. `has_cgi_imo` exige las 5 variables (RTA, EBE, IMB, VAB_pb, OTROS_IMP) en cada trimestre. *(H5 → invierte T04)*
2. `decompose_cgi_imo`: faltante → error explícito, no 0. *(H1 → invierte T02)*
3. `except Exception: pass` → captura que registra el error en `warnings` del payload. *(H10 → invierte T13)*
4. `json.dump(..., allow_nan=False)` en `serve.py` y en `audit_2024q1.py`; `s_v/c_v/p_prime` devuelven `None`, no `NaN`. *(H18/H23 → invierte T10)*
**Aceptación:** tests T02, T04, T10, T13 invertidos, cada uno citando su H en el mensaje de commit. Resto sin cambios.
**Aviso:** la UI mostrará menos datos en App B (ya no «inventa» s = 0). Es esperado.

## C3 — Ingester
**Cambios:** unidad correcta (`endswith("_PCT")`, `IMO_JOBS` con su unidad real — **confirmar en la fuente**); `publication_date` desde la fuente o `null`; nulos descartados registran `warning`; documentar `--dry-run`.
**Aceptación:** T05 deja de ser `xfail` (quitar el marcador); T06 y T07 invertidos.
**Antes:** correr `python3 -m python.indec_ingester --dry-run` y guardar la salida en `docs/hito_a/dry_run_ingester.txt` (ver pregunta Q1).

## C4 — Fuentes congeladas
**Archivos nuevos:** `scripts/congelar_fuentes.py`, `data/congelado/`, `data/congelado/manifest.json`.
**Contenido:** descarga única del CSV 323.1, respuesta de la API de series (323.1 y 53.1) y anexo VBP/VAB; SHA-256 de cada archivo; `fecha_descarga`; versión de publicación **real**.
**Reglas:** esta es la única pieza que toca la red. `--live` opcional compara con la versión vigente y avisa si hubo revisión; nunca cambia resultados.
**Aceptación:** manifiesto completo; completar los `PENDIENTE` de `spec/cuenta_referencia_2024T1.yaml`.
**Bloqueado por:** Q2–Q4, Q6 de `04_preguntas_abiertas.md`.

## C5 — Núcleo: tipos y contrato
**Archivos:** `python/cuenta/{tipos,contrato,operaciones,fuentes}.py`.
- `Valor(monto: Decimal|None, unidad, temporalidad, estado, version_fuente, rama)`; estados `ok / no_disponible / pendiente / bloqueado`.
- Operaciones de lista cerrada (`suma`, `resta`, `cociente`, `minimo`, `producto`, `salario_equivalente_hora`), con error si no coinciden unidad, temporalidad, versión o rama. Un insumo no `ok` propaga su estado.
- Validador del contrato: variables completas, operaciones permitidas, sin ciclos, ninguna ecuación en texto libre, ningún `calculable` que dependa de `no_disponible`.
- Lector de fuentes que **verifica el hash** y falla si no coincide.
**Aceptación:** tests unitarios del validador y de las operaciones, incluidos contratos rotos a propósito.
**Revisión manual obligatoria:** `operaciones.py`.

## C6 — Motor, controles, D1a
**Archivos:** `python/cuenta/{motor,controles,d1a,indicadores,traza}.py`.
- Orden topológico; evaluación por rama y luego total; **traza** por nodo (variable, rama, operación, insumos con versión, resultado, unidad, temporalidad, estado, tolerancia).
- Controles `carga_cgi`, `entre_fuentes`, `precios_mercado`, `agregacion`, `cobertura`. Si `entre_fuentes` falla, CI → `bloqueado` y arrastra a sus dependientes.
- D1a según la ficha D1a (salario equivalente por hora; α ∈ {0; 0,5; 1} como sensibilidad), con **cobertura**: si < 100 % el indicador sale `parcial` con su porcentaje, sin umbral (ficha Q8).
- Indicadores calculables; los seis marxistas existen en el contrato como `no_disponible` **sin fórmula implementada**.
- Comparación contra `tests/cuenta/referencia/` (planilla de Pablo exportada a CSV; **el agente no la genera ni la edita**).
**Aceptación:** niveles 1–3 de prueba; las 5 pruebas negativas fallan contra contratos rotos y pasan contra el real.
**Cambio de orden (Cristian, 26-dic-2026):** se escribe antes de la planilla y queda `sin_validar`, sin conectar a la app. C6 no se cierra hasta compararlo.
**Bloqueado por:** planilla de referencia (IMD-7), solo la validación. D1a y Q8 aprobadas el 17-dic. (Q4 resuelta el 15-dic; Q5 no bloquea desde el 17-dic, ficha Q5.)

## C7 — Puente
`serve.py`: `--app cuenta` (nueva `app_cuenta`); `route.js`: `cuenta` en `APPS`, quitar `auto` de `SOURCES` y su default; una sola fuente de verdad para los valores permitidos; errores estructurados; `payloads.kpi()` con `status`, `requires`, `coverage` opcionales.
**Aceptación:** T14 (golden) cambia solo donde se espera; T15 amplía el contrato con los campos nuevos.

## C8 — Backtest consume el motor
`scripts/audit_2024q1.py` pasa a importar `python.cuenta`; conserva el contrato JSON (`log`, `checks`, `metrics`, `status`).
- `metrics`: observadas (`vab`, `rta`, `imb`, `otros_imp`, `ebe`), calculables (`participacion_salarial`, `benchmark_excedente`, participación laboral ajustada para α = 0 / 0,5 / 1), y `v, s, c, s_v, c_v, p_prime` = `null` con `estado` y `requisitos`.
- Se eliminan `identity_value` y `ratio_sv`; `identity_residual/pct` salen de `carga_cgi`.
- Nuevos checks: hash de fuentes, `entre_fuentes`, pruebas negativas.
- Agregar array estructurado `trace` junto al `log` (el `log` sigue siendo para la consola).
**Aceptación:** T08 y T09 invertidos; T15 verde.

## C9 — Interfaz
- `BacktestingView`: estado de cada fila **desde el payload** (no `metrics != null`); etiquetas honestas; reescribir encabezado y nota metodológica; selector acotado a lo que soporta el contrato; quitar «BRIDGE LIVE» fijo y `α = 0.50` fijo; estilos para `no_disponible`, `bloqueado`, `parcial`, `escenario`.
- `PythonEngineView` (KpiCard): cinco estados.
- Resto de las vistas según `01_auditoria.md` §5.
- `data-testid` nuevos en `lib/constants/testIds/`.
**Aceptación:** captura de pantalla de cada estado; sin cálculo económico en `lib/` ni `components/`.

## C10 — Refactor de App B y App C
Eliminar `decompose_cgi_imo` y el 60/40; mover la lógica fiscal a `fiscal_reclasificado.py`; App B lee del motor; App C: balances y c/v/s → `no_disponible`; renombrar la matriz «flujos fiscales reclasificados»; deshabilitar el slider de acumulación mientras no existan los balances; corregir H6, H8, H9, H20.
**Aceptación:** T01, T07, T11, T12 invertidos; Backtesting y Marxian Accounts coinciden en los indicadores compartidos (nivel 4).

## C11 — Cierre
GitHub Actions (`pip install -r requirements.txt && pytest tests/cuenta`; verificación de hash de fuentes), informe `test_reports/hito_a.md` con los 9 criterios de aceptación enlazados a sus tests, y documento de diferencias respecto de la línea base con la decisión que explica cada una.
