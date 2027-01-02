# Estado del Hito A

**Última actualización:** 28-dic-2026. **Hito B cerrado con salvedad por Pablo y Cristian** (ficha CIB). Hito A aceptado el 27-dic (ficha CIE, IMD-12).

**En una línea:** el motor C6 está **validado para 2024-T1** (ficha VAL, IMD-7) y conectado a la app; c, v y s de 2023 siguen experimentales hasta completar su revisión humana (IMD-18).

**Hito B (ficha CIB):** la revisión humana de v es parcial (9 reglas confirmadas; 14 de 20 casos coinciden) y c y s no tienen ninguna. Las cifras de 2023 **siguen experimentales**; IMD-18 queda abierta.

**Para decidir:** la ficha EST (propuesta) define cómo estimar y publicar c, v y s de 2024 y 2025 mientras no haya COU de esos años.

**Inicio, «Podés estudiar»:** siete temas en tres niveles, cada uno con pregunta, qué mirar, cómo leerlo y ejercicio (`components/Estudiar.jsx`, `lib/textos/estudiar.js`). Falta que Pablo revise los textos.

## Repositorio
- **`origin/main` (14-dic-2026, `be8615e`)** recibió correcciones directas de la app, fuera del plan de commits C4–C10:
  | PR | Merge | Qué corrige |
  |---|---|---|
  | #1 | `4ef5b1f` | Series 53.1 en % (no fracción) y rotuladas sobre VAB |
  | #2 | `589df67` | c = CI = VBP − VAB, base anual 2024 (ficha VBP); `data/congelado/` |
  | #3 | `a8aac1f` | App C pasa a «Fiscal Redistribution»: sin c/v/s ni esquemas sobre flujos fiscales; COU no se mezcla |
  | #4 | `f65976e` | EIR con los códigos correctos de la EPH (INTENSI, PP10A, PP02E) |
  | #5 | `be8615e` | Caché EPH congelado (método v2) y `pandas` en `requirements.txt` |
- **`hito-a-cuenta-referencia` publicada en GitHub (14-dic-2026)** e integrada con `main` en el merge `68089a5`
  (rama `hito-a-sobre-main`). Conflictos en `indec_ingester.py`, `marxian_metrics.py`, `payloads.py` y `reproduction_metrics.py`
  resueltos combinando ambos lados; T02c invertido (ficha VBP) y golden T14 `app_c` regenerado (PR #3).

- Rama: `hito-a-cuenta-referencia` (base `c7b9d77`). Publicada el 14-dic-2026; integrada con `main` en `hito-a-sobre-main`.
- Commits locales de C0 (infraestructura + paquete + tests de línea base): `f948bdb`, `d6ebc96`, `b6d5a84`, `2464e08`.
- Estructura vigente: `docs/hito_a/` (paquete), `spec/cuenta_referencia_2024T1.yaml` (contrato, **borrador con PENDIENTE**),
  `tests/cuenta/linea_base/` (tests que se ejecutan). La copia `docs/hito_a/tests_linea_base/` es solo el origen: no se edita.
- Tests: **31 passed** con `yarn test:cuenta` (`tests/cuenta`) y **22 OK** en `tests/test_*.py` (`python3 -m unittest`, PR #1–#6).

## Hecho
| Tarea | Estado |
|---|---|
| C0 infraestructura (pytest, `test:cuenta`, `pytest.ini`, reglas en `AGENTS.md`) | Hecho |
| C1 tests T01–T10 y T15 | Hecho |
| C1 T11–T13 (`test_reproduction_metrics_t11_t13.py`) | Hecho. T13 revisado: afirma `cou_available is False` y que no existen las claves `cou_error` ni `error` |
| Mutación de verificación de T02 (línea ~141) | Hecho: T02 se pone en rojo |
| C1c T02b/T02c/T02d (`decompose_cgi_imo_quarterly`) | Hecho `b42f3ce`. Mutaciones l.177–180: RTA→T02d; EBE→T02b,T02d; IMB→T02b,T02d; VAB_pb→T02d |
| T13 más estricto (`json.dumps`) | Hecho `b0f320a`. Pasa; mutación de control (error en `warnings`) lo pone en rojo |
| `.gitignore` | Hecho `38a2054`. No había cachés versionados; se agregó `.pytest_cache/` |
| C1b golden T14 | Hecho `141bd6a`. `scripts/generar_golden.py` + `test_t14_golden.py` + `golden/` |
| C2.1 `has_cgi_imo` exige las 5 variables (H5) | Hecho `780b1b8`. T04 invertido; T04b control positivo. Cualquier trimestre incompleto → `False` (la regla del 70 % de trimestres no cambia) |
| C2.2 `MissingDataError` (H1) | Hecho `1122665`. 8 ocurrencias (l.159–162 y 196–199). Caller `_compute_cgi_imo`: c/v/s/ratios `None`, `quarterly = []`, motivo en `warnings`; `payloads.build_app_b` tolera `None`. T02, T02b, T02d invertidos; T02c (completo) sin cambios; T02e nuevo |
| C2.3 errores → `warnings` (H10) | Hecho `6da5770`. `DataSource.warnings`; `has_cgi_imo/has_cou/has_eph`; 4 `except: pass` en marxian, 1 en reproduction; `serve.py` emite `warnings`. T13 invertido; golden T14 regenerado (solo la clave `warnings`) |
| Revisión manual de `1122665` y `6da5770` (Cristian, 23-oct-2026) | Hecha. 5 observaciones: 1, 2 y 4 corregidas; 3 y 5 anotadas para C7 |
| Revisión manual de `8136999` y `47cab46` (Cristian, 23-oct-2026) | Hecha. Sin objeciones de fondo; notas para C5 y C10. **Revisión manual de C2 completa** |
| C2.2b (obs. 1 y 2) | Hecho `8136999`. `_check_complete`: entrada vacía → `MissingDataError`; el error lista todos los faltantes (`missing`), el warning lleva `faltantes`. T02e cambia a propósito; T02f y T02g nuevos |
| C2.3b (obs. 4) | Hecho `47cab46`. `data_loader.error_warning`: `"<Tipo>: <mensaje>"` en los 7 puntos de C2.3. T13 y golden T14 cambian a propósito (solo el prefijo del tipo) |
| C3 ingester (H11, H12, H14) | Hecho `c48abf9`. `_unit_for` (*_PCT → percent, IMO_JOBS → thousands_of_jobs); `publication_date = None`; nulos → `logging.warning` por serie. T05 sin xfail, T05b nuevo, T06 y T07 invertidos. Q1 respondida en `dry_run_ingester.txt` |
| C2.4 JSON sin NaN (H18/H23) | Hecho `05b237f`. `allow_nan=False` en `serve.py` y `audit_2024q1.py`; s_v/c_v/p_prime/ebe_rta → `None`. T10 invertido; T10b nuevo |

## Notas de la sesión A
- **T02b** (solo RTA=155,3 y VAB_pb=358,5) devuelve `v=155.3, s=0.0, c=203.2, total=358.5, c_v=1.308, s_v=0.0, p_prime=0.0`: la fila de Marxian Accounts sale también por la vía trimestral.
- **T02d** (trimestre vacío → todo 0, ratios `None`) se agregó porque con T02b/T02c solas las mutaciones de RTA y VAB_pb no ponían nada en rojo.
- **Golden T14:** COU y EPH forzados a **no disponibles**; CGI-IMO con fixture **sintético** (2 trimestres). No se encontraron claves volátiles (`vintage` no llega al payload). Regenerar con `python3 scripts/generar_golden.py` y explicar el diff en el commit.
- `department_totals` en app c: **fuentes** 4,8 / 42,6 / 36,6; destinos 3,4 / 45,7 / 34,9.
- Al mutar, el `.pyc` puede quedar viejo (mismo tamaño y mtime): mutar con `PYTHONDONTWRITEBYTECODE=1` y borrar `python/__pycache__` al restaurar.

## Notas de la sesión B (C2)
- **Qué deja de mostrar App B.** Simulación con milei con solo RTA y VAB_pb (como los datos reales sin EBE/IMB): antes, `source_mode=cgi_imo`, c=2,44 / v=1,86 / **s=0,0** B ARS, s'=0, p'=0, 12 trimestres. Ahora, `has_cgi_imo` da `False` y App B muestra la **descomposición fiscal** (`source_mode=fiscal`, c=5,2 / v=43,9 / s=34,9 T ARS, s'=0,8). La fila con s = 0 desaparece.
- **Hallazgo nuevo (H4 agravado, para C7):** con `--source cgi_imo` explícito, `_resolve_source` también cae a `fiscal` **en silencio** (`warnings=[]`). El usuario pide CGI-IMO y recibe fiscal sin aviso. No se tocó: es decisión de C7.
- Por lo anterior, `MissingDataError` hoy no es alcanzable desde `serve.py`; queda como defensa (T02e la ejercita directamente).
- **Pendiente sin tocar:** en `audit_2024q1.py`, con vab = 0, `residual_pct`/`identity_pct` valen `inf`; con `allow_nan=False` la salida falla (antes emitía `Infinity`, también inválido).
- **Pendiente sin tocar:** `DataSource._resolve` cae del API al seed en silencio (`except DataSourceError: pass`). Para C7.
- **Obs. 3 de la revisión (para C7):** si EPH no tiene datos (devuelve `None`/`[]` sin excepción), App B usa el índice proxy del ejército de reserva **sin aviso**. Mismo patrón que `_resolve_source`.
- **Revisión de `8136999` (Cristian):** sin objeciones de fondo. Anotado para después:
  - **Para C10:** hay dos listas de variables obligatorias que difieren a propósito: `data_loader.CGI_IMO_REQUIRED` (5, con OTROS_IMP; disponibilidad) y `marxian_metrics.CGI_IMO_DECOMPOSITION_VARS` (4; la descomposición no usa OTROS_IMP porque c es residuo). Revisarlas juntas cuando se elimine el residuo (H3).
  - **Para C5:** `_check_complete` solo valida `None`; un `NaN` pasaría. Hoy no ocurre (la API manda `None` y C3 los descarta), pero el validador del contrato debe rechazar `NaN` al leer los archivos congelados.
  - El rango del mensaje (`2 trimestres (2024-Q1 → 2024-Q4)`) puede sugerir continuidad si los huecos no son consecutivos; queda como está (la lista exacta va en `faltantes`).
- **Obs. 5 de la revisión (anotada):** `DataSource.warnings` se acumula y nunca se vacía; hoy `serve.py` crea una instancia por pedido, así que no hay duplicados. Cuidar si se reutiliza la instancia.
- Decisiones de esta sesión (Cristian): C2.1 «cualquier incompleto → False»; C2.2 «serie trimestral vacía»; C2.4 «`ebe_rta` también `None`; inf anotado».
- Revisión manual de C2.2/C2.3 y de C2.2b/C2.3b hecha (ver tabla).

## Notas de C3
- **Q1 respondida** (`docs/hito_a/dry_run_ingester.txt`): la API de series manda nulos. IMB desde 2019-Q2; **EBE y OTROS_IMP en todo el rango** 2016-Q1 → 2026-Q1. No es el ingester ni Mongo.
- Metadatos de la API: IMO_JOBS se contradice (dataset «miles de puestos» vs `field.units` «millones de pesos»); `is_updated: "False"` en IMO_JOBS y EBE; ninguna fecha de publicación de la versión (solo altas de 2017).
- Decisiones (Cristian): IMO_JOBS = `thousands_of_jobs`; `publication_date = null` hasta C4.
- Por qué importa para C4: si la API no tiene EBE, la cuenta 2024-T1 necesita la distribución CSV 323.1 (la que usa `audit_2024q1.py`) o el cuadro del INDEC. Hay que confirmarlo al congelar las fuentes.

## Hallazgo de la sesión A (no estaba en la auditoría)
`marxian_metrics.py` tiene **dos funciones** con el patrón `.get(x, 0.0)`:
- `decompose_cgi_imo` (~líneas 139–143): acumula los totales del período. Cubierta por T02.
- `decompose_cgi_imo_quarterly` (~líneas 170–200, `ebe = row.get("EBE", 0.0)` en ~178): cálculo por trimestre. Cubierta desde C1c por T02b–T02d; corregida en C2.2.

## Notas del 14-dic-2026
- **Q1 cambió:** la API de series 323.1 trae hoy las cinco variables completas (42 trimestres, 0 nulos) e idénticas al CSV 323.1
  (diferencia relativa máxima 2e-16). `dry_run_ingester.txt` refleja la API de octubre.
- El CSV 323.1 descargado el 14-dic-2026 tiene el mismo SHA-256 que el del 23-oct (`ed0af42f…7eda97`).
- **Regla 3 en `bloque_anual_cgi` (PR #6):** los promedios anuales usaban `.get(var, 0.0)`; OTROS_IMP no estaba validado y podía entrar
  como 0 al cierre del VAB. Ahora cualquier variable faltante (RTA, EBE, IMB, VAB_pb, OTROS_IMP) en un trimestre de 2024 deja el bloque
  «no disponible» con `faltantes`. Tests nuevos en `tests/test_produccion.py`, verificados por mutación. Números sin cambios.
- `tests/test_*.py` (unittest de los PR #1–#5) **no** están en `testpaths` de `pytest.ini`: `yarn test:cuenta` no los corre.
- PR #3 adopta el criterio de «Del excedente al atesoramiento» §5.3 (los flujos fiscales no son c, v, s) para App C. Si D3 decide otra cosa, revisarlo.
- Producción en Emergent no tiene Python: los motores solo corren en preview. Escalado a la plataforma; plan B: servir resultados precalculados.

## D1a y Q8 aprobadas (17-dic-2026, Pablo por WhatsApp)
- **D1a (a):** salario equivalente por hora y por rama con tope en el IMB; α ∈ {0; 0,5; 1} como sensibilidad. Resuelve la discrepancia
  con la tabla del paso 4 de la devolución (D1 «decidida» con α).
- **Q8 (b) sin umbral:** total de `IMB_trabajo` y participación ajustada siempre `parcial` con % de cobertura (VAB de las ramas calculadas).
- Contrato: `decisiones.D1a.estado: aprobada`; `IMB_trabajo.casos_limite: pendiente_por_rama` y `cobertura_total` (Q8). Revisión manual obligatoria.
- **C6 queda bloqueado solo por la planilla de referencia de Pablo (IMD-7).**

## Q5 aprobada (17-dic-2026, Pablo por WhatsApp)
- Opción (d): contribuciones del Boletín anual de Seguridad Social 2024 de ARCA (SHA-256 `34719f82…db67`) para D6, con correspondencia
  CLAE rev. 4 → ClaNAE-97 y rótulo de cobertura SIPA. **No bloquea el Hito A.** Fichas pendientes para el Hito B: correspondencia y meses.
- C6 quedaba bloqueado por D1a y la planilla; D1a se aprobó el mismo día (ver arriba).

## Decisiones del 15-dic-2026 (Pablo por WhatsApp)
- **Aprobadas:** Q9 (b), Q10 (a), Q12 (a), MN (c), Q15 (b, con tooltip). Fichas en `decisiones/`.
- **Q4 sin datos:** no hay horas ni puestos por rama. Consecuencia: `IMB_trabajo` (D1a, `salario_equivalente_hora`) no se puede calcular,
  y la alternativa `por_puesto` tampoco. **C6 queda bloqueado para D1a** hasta que haya otra fuente o se cambie D1a.

## Q15 implementada (15-dic-2026)
- `eph_processor` método v3: los desocupados que buscan hace un año o menos (PP10A 1–4) pasan a la población flotante;
  los que no tienen dato de duración quedan fuera y se informa su peso (`Desocupados_sin_duracion_poblacion`; 0 en 2024–2026).
- EIR/PEA 2T2024: 34,14 % → 39,72 % (+5,58 p.p.); período Milei: 38,91 %. Caché `data/congelado/eph_aggregated.json` regenerado.
- Tooltips del EIR (total y las tres formas) en `lib/constants/engineTips.js`.

## IPN y TOL aprobadas (15-dic-2026, Pablo por WhatsApp)
- IPN (a): PIB_PM y los tres componentes del IPN desde `sh_oferta_demanda_09_26.xls`, cuadro 12. TOL (a): 1 millón de pesos en `entre_fuentes` y `precios_mercado`.
- Con eso el contrato queda **sin `PENDIENTE`** y el validador de C5 lo acepta: el motor puede arrancar.
  `sh_oferta_demanda_09_26.xls` congelado (hash = ficha IPN); IPN es derivada (`suma` de tres observadas con su `ubicacion` en el cuadro 12).
  Tests: 93 en `tests/cuenta`; `test_contrato_real_es_valido` y `test_c4_contrato_sin_pendientes` invertidos (citan IPN y TOL);
  nuevo control de datos: el VAB del cuadro 12 es idéntico al CSV y PIB = VAB + IPN dentro de 1 millón en los 42 trimestres.
- **Para C6:** el control `precios_mercado` compara PIB_PM (trimestral anualizado) con VAB_P (anual, ficha VBP) + IPN. Hay que compararlos en la
  misma base (regla 5): p. ej. totales anuales 2024 de los dos cuadros. No se cambió la regla del contrato.
- **Q4 y MN2 aprobadas** (15-dic, Pablo por WhatsApp): horas, puestos y aperturas M/N desde `serie_cgi_10_26.xls`. MN pasa a «reemplazada por MN2». D1a ya tiene datos.
  - `serie_cgi_10_26.xls` congelado (hash = ficha Q4) con `correspondencia_serie_cgi.json` (hoja y fila por variable, rama y apertura).
  - Contrato: PA = PA_reg + PA_noreg, HA = HA_reg + HA_noreg (derivadas); PNA, HNA observadas; horas en `miles_horas`, puestos `trimestre`;
    `IMB_trabajo` usa `RTA_mo` e `IMB_mo` del mismo archivo; control nuevo `misma_edicion_cgi` (tolerancia 0); aperturas M/N `disponible`.
  - Datos verificados: las cinco variables del xls son **idénticas** al CSV por rama en los 42 trimestres; ramas suman el total y
    pública + privada = M y N en todas las hojas; AR + ANR + NA = total de puestos y de horas por rama.
  - Tests: 113 en `tests/cuenta` (20 nuevos); invertido `test_horas_y_puestos_desde_serie_cgi_por_q4` (cita Q4).
- **Resueltas el 16-dic (fichas PLA, NC y PM, Pablo por WhatsApp):** las tres preguntas de abajo. PLA (a): participación laboral ajustada
  toda desde el xls; NC (a): «///» = cero estructural marcado `no_corresponde`; PM (a): `precios_mercado` en base anual 2024.
- **Aplicado (16-dic):** contrato con `VAB_mo` y la participación laboral ajustada desde el xls (PLA); regla `no_corresponde`
  y `tipos.desde_celda`/`cero_estructural` (NC); `PIB_PM_2024` e `IPN_2024` y `precios_mercado` en base anual 2024, que cierra en 0,0 (PM).
  Tests: 124 en `tests/cuenta`; 4 mutaciones verificadas.
- **Resuelta el 16-dic (ficha EF, Pablo por WhatsApp):** `entre_fuentes` en base anual 2024 (VAB_P = promedio de los trimestres 2024 de la CGI).
  Aplicado: `controles.entre_fuentes` con `base: anual_2024` y `agregacion_temporal`; test de cierre (125 en `tests/cuenta`).
- **(Al 16-dic; superado: desde el 17-dic solo falta la planilla)** Qué sigue bloqueando C6 (`02_plan_commits.md`): **D1a acordada** (sigue «propuesta», sin ficha aprobada), **la planilla de referencia
  de Pablo** (IMD-7; el agente no la genera) y **Q5** (contribuciones patronales por rama, D6). Q4 ya no bloquea.
  Pregunta original:
  VAB_P es anual 2024 y VAB es trimestral anualizado. La app (PR #2) ya lo compara como VAB_P 2024 = promedio de los cuatro trimestres 2024
  de la CGI (cierra exacto). Falta que Pablo y Cristian lo confirmen para el contrato.
- **Para C6 (preguntas originales, ya resueltas):**
  - `participacion_laboral_ajustada` suma `RTA` (CSV) con `IMB_trabajo` (xls): son versiones de fuente distintas y C5 lo rechaza.
    Opciones: usar `RTA_mo`, o tratar el control `misma_edicion_cgi` como habilitante para combinar ambas.
  - «///» (no corresponde) del xls aparece como 0 en el CSV: IMB de L y P, EBE de L y P, etc. Hay que decidir si el motor los trata
    como `no_disponible` o como cero estructural (regla 2).
  - `precios_mercado` sigue mezclando VAB_P anual con PIB_PM anualizado (nota anterior).

## «No disponible» aplicado (16-dic-2026, feedback de Pablo punto 3; aprobado por Cristian)
Adelantos acotados de C10 (App B) y C8 (Backtesting), pedidos explícitamente por el punto 3 de la devolución de Pablo
(«Devolución sobre velo keynesiano»). No dependen de D1a–D6: retiran números, no agregan fórmulas.
- **C10.0 App B** (`bc7b9c1`; `marxian_metrics.py`, `payloads.py`, `MarxianView.jsx`, `MarxianCharts.jsx`, `engineTips.js`, `PythonEngineView.jsx`):
  - Con CGI completa, c, v, s, s/v, c/v y p′ → `None` con `estado: no_disponible` y `requiere` (H3). Antes: c/v 1,92, p′ 0,34, s/v 1,00 en milei.
  - Serie trimestral modelada oculta en ambos modos (H6). Tabla trimestral = cuenta convencional CGI observada (RTA, IMB, EBE, OINS, VAB, RTA/VAB).
  - KPIs convencionales rotulados: «EBE — reference, not s», «Intermediate consumption 2024 — reference, does not exhaust c»,
    «Adjusted labor share, α (scenario)» (no capital variable), «EBE / RTA — conventional benchmark (not s/v)». Niveles = promedio de trimestres (H2).
  - Modo fiscal (Kirchner, Macri sin CGI, «all»): «flujos fiscales reclasificados»; sin cocientes; c/v/s rotulados como agrupamiento fiscal.
  - Índice del ejército de reserva sin EPH rotulado «PROXY (not EPH)».
  - Golden T14 `app_b_milei_nominal_fiscal` regenerado: cambian título, trazas, KPIs de cocientes y `matrix` (se quita la serie modelada). `app_c` no cambia.
  - T02h nuevo (CGI completa). Mutaciones: cocientes 0.0 → T02e; `quarterly` no vacío → T02h y T14; rótulo EBE = s → T02h.
- **C8.0 Backtesting** (`2bc19d9`; `scripts/audit_2024q1.py`, `BacktestingView.jsx`):
  - Lee `data/congelado/` con SHA-256 verificado; no descarga (H15). c, v, s, s/v, c/v, p′ → `null` (H17). Se quitan `identity_value`
    y `ratio_sv` (H16); `identity_residual/pct` = identidad de la CGI. Métricas nuevas: `participacion_salarial`, `participacion_ajustada_alpha`.
  - UI: filas RTA, IMB, EBE (referencia), OTROS_IMP, participaciones, EBE/RTA y «c · v · s · cocientes — No disponible». «Verificado» → Publicado/Calculado.
  - T08 y T09 invertidos (H17, H16); T09b nuevo (H15). Mutaciones: c = OTROS_IMP → T08/T09; lectura por HTTP → T09b.
  - Queda para C8 completo: consumir `python.cuenta`, `trace`, checks de hash y `entre_fuentes`, α ∈ {0; 0,5; 1}.
- Tests: 127 en `tests/cuenta`. `tests/test_*.py`: 2 fallos de `test_cou` preexistentes (iguales en `main`).

## C7.0 sin «auto» (17-dic-2026; H4)
- `marxian_metrics.SOURCES = ("cgi_imo", "fiscal")`; default `cgi_imo` en el motor, `serve.py` y `route.js`; `auto` se rechaza.
- Sin CGI para el período (Kirchner), `cgi_imo` **ya no pasa a fiscal en silencio**: la cuenta sale no disponible con el motivo en
  `warnings` y en la nota de la tabla. Cobertura parcial de trimestres → warning `cobertura_parcial` (con «all»: 42 de los trimestres del período).
- UI: selector «INDEC CGI | Fiscal flows (reclassified)» en Marxian Accounts (testIds `MARXIAN.*`); la vista fiscal solo si se elige.
- Golden T14 `app_c` regenerado a propósito: cambia solo el eco `"source": "auto"` → `"cgi_imo"`. T16, T16b, T16c nuevos; mutaciones verificadas.
- Queda para C7 completo: `--app cuenta`, errores estructurados, `kpi()` con `status/requires/coverage`, validación en un solo lugar (H22).
- Visto al pasar, sin tocar: `marxian_metrics` (bloque EIR por trimestre) usa `row.get("eir_total", 0)` (regla 3). Para C10.

**Plan de cobertura del feedback de Pablo:** `07_plan_feedback_pablo.md` (16-dic). Propone una tarea nueva, C9.1: auditar App A (índices observados vs modelados).

## Cloud Run (17-dic-2026; IMD-39)
- Emergent confirmó que su plantilla Next.js no tiene Python en producción; propuso portar los motores a JS (rechazado: reglas 1, 12 y 14).
- `Dockerfile` (Node 22 + Python 3, Next.js standalone) y `.dockerignore`; guía en `docs/despliegue_cloud_run.md`.
- Verificado fuera del contenedor (Docker Hub no es accesible desde la sesión): misma disposición de archivos, rutas de los motores,
  backtest y portada en 200. El build de la imagen se prueba en Cloud Build con el primer deploy.

## App B sin tarjetas viejas (18-dic-2026)
- Fuera «RTA % VAB», «EBE % VAB», «IMO Jobs» y el panel «CGI-IMO · INDEC National Accounts»: mostraban el último trimestre
  con el mismo nombre que la cuenta del período y, sin Mongo, `cgi_imo_totals` bajaba el INDEC en vivo (regla 14). Fuera también
  la tarjeta «Data Source» (la dice el selector).
- Cobertura parcial a la vista: subtítulo de los niveles («average of the 42 of 94 quarters…») y aviso en pantalla (`MARXIAN.coverageNote`).
- `reserve_army_eph` sin rellenos (regla 3): sin `eir_sobre_pea` el trimestre queda None; ya no usa la tasa de desempleo ni 0.
- Golden T14 `app_b` regenerado a propósito: salen la tarjeta `source_mode` y `raw.cgi_imo`; entra `coverage: null`.
  T17, T17b y T17c nuevos; mutaciones verificadas.

## C7 puente (18-dic-2026; H22)
- `python/puente_contrato.json`: única lista de apps, períodos, modos, fuentes, defaults y rangos. La leen `serve.py` (argparse y rangos)
  y `route.js` (import del JSON); un test exige que las fuentes coincidan con `marxian_metrics.SOURCES`.
- Errores estructurados: `serve.py` siempre emite un JSON, también al fallar: `{"error": {tipo, mensaje, …}}`, código 2 (parámetros) o 1
  (motor). La ruta devuelve 400/500 con ese JSON y nunca stdout/stderr crudo. `PythonEngineView` muestra `tipo: mensaje`.
- `--app cuenta` (al 18-dic; desde el 27-dic trae los valores del motor): contrato validado, fuentes congeladas verificadas por SHA-256 e indicadores sin valor (calculables `pendiente` hasta C6,
  el resto `no_disponible` con lo que requieren). No calcula nada.
- `kpi()` acepta `status`, `requires` y `coverage` (solo aparecen si se dan); rechaza un número con `no_disponible` (regla 2).
  App B los usa en s′, c/v, p′, c, v, s, la participación ajustada (`escenario`) y los niveles con cobertura parcial.
- Golden T14 `app_b` regenerado: solo agrega `status` y `requires` a los tres cocientes. T10b invertido (H22: con NaN sale un error
  estructurado en vez de una excepción). T18–T18d nuevos; mutaciones verificadas.

## C9 y release público (20-dic-2026; proyecto Linear «Release público»)
- **C9** (`5318935`, IMD-41): `KpiCard` pinta el `status` del motor (no disponible, pendiente, bloqueado, parcial, escenario), lo que
  requiere y la cobertura (testIds `ENGINE.*`). Backtesting toma el estado de cada fila de `estados` del payload (nuevo en el audit),
  α del resultado, sin «BRIDGE LIVE» fijo, selector hasta 2026-Q2. T15b nuevo.
- **Apps A y C «experimental»** (IMD-43): decisión de Cristian del 20-dic (opción b). Insignia «EXP» en sus pestañas y aviso al principio
  de cada una (`ExperimentalBanner`, testIds `RELEASE.*`). La revisión de fondo de la App A sigue en IMD-40 (CT 5).

- **Limpieza para producción** (IMD-42): fuera `.emergent/` y los orígenes de Emergent; sin framing de otros sitios
  (`frame-ancestors 'self'`, `X-Frame-Options: SAMEORIGIN`), CORS solo de lectura, `nosniff` y `Referrer-Policy`. Los POST
  (snapshots e ingest de la CGI) quedan deshabilitados salvo `ADMIN_TOKEN`. AGENTS.md al día con el deploy en Cloud Run.

## IMD-47: nada se descarga en producción (20-dic-2026; regla 14)
- App B leía la CGI de la API de series del INDEC en cada pedido. Ahora `data_loader.cgi_imo_ts` lee `data/congelado/cgi_323_1.csv`
  por `python/cuenta/cgi.py` (SHA-256 contra el contrato), el mismo archivo que audita el Backtesting. Salida idéntica en los 42 trimestres.
- App C bajaba el COU 2018 del FTP. Congelado con `scripts/congelar_fuentes.py` como `cou_2018` (`sh_cou_08_21.xls`, sha `f177885d…`,
  fuera del contrato del Hito A: solo App C, experimental). `cou_ingester` lo lee con su hash y no descarga.
- Arreglado al pasar: la primera lectura del COU devolvía claves int y los VAB/VBP por departamento salían 0 hasta el segundo pedido
  (por `.get(str(d), 0)`). Ahora la primera lectura tiene la forma del caché y los faltantes son None (regla 3).
- 21-dic: en Cloud Run la App C mostraba «COU: Not Available»: `build_dept_value_added` reabría una descarga vieja en `/tmp`. Ahora recibe
  la ruta del archivo congelado; T19d corre sin restos en `/tmp`.
- T19, T19b, T19c y T19d nuevos; mutaciones verificadas. Queda en `reproduction_metrics.py` `.get(dept, 0.0)` (líneas 297, 298 y 342): para C10.

## Página «About» (21-dic-2026; IMD-44)
- Pestaña nueva «About» (`components/AboutView.jsx`, testIds `ABOUT.*`): qué muestra cada pestaña y su estado (cuenta convencional en
  validación; A y C experimentales), por qué c, v, s y los cocientes figuran como no disponibles, cómo leer los números, fuentes con
  atribución (INDEC, datos.gob.ar, BCRA) y aviso de que no es asesoramiento. **Borrador para que lo revise Pablo**; al aceptar el
  Hito A, «under validation» pasa a «validated».

## Decisiones del 23-dic-2026 (Hito B; solo fichas, sin código ni contrato)
- **Aprobadas por Pablo y Cristian:** ST (base teórica Shaikh y Tonak), O2a (IVA y retenciones, una vez y netos de subsidios), D2 (trabajo
  productivo, seis decisiones) y D4 (depreciación, cuatro decisiones). Fichas en `decisiones/`.
- **No entran en C6 ni cambian el Hito A.** c, v, s y sus cocientes siguen `no_disponible`; `spec/` no se tocó.
- **D1b, D3, D5 y D6, aprobadas por Pablo y Cristian** (26-dic): con esto D1a a D6 tienen decisión. Sin código ni contrato.
- **D4b, D5b, PC y E1, aprobadas por Pablo y Cristian** (26-dic): tope sobre el IMB bruto y depreciación restada una sola vez; siete renglones para s;
  c, v y s empiezan por **2023 anual** y siguen con 2024 anual; no se empalman series. El Hito A sigue en 2024-T1.
- **Fuentes de 2023 congeladas** (26-dic): COU 2023, stock de capital y los cuatro trimestres de la EPH, con SHA-256 y pruebas de coherencia
  (`tests/cuenta/test_fuentes_2023.py`). El VAB y el VBP del COU coinciden con las series ya congeladas. Ningún motor las lee todavía.
- **Stock de capital en tabla** (26-dic): `data/congelado/stock_capital_cuadros_9_10.json`, transcripto del PDF sin calcular nada. Dos lecturas
  independientes coinciden y las sumas cierran (`tests/cuenta/test_stock_capital.py`).
- **Motor de c, v y s 2023, sin validar** (26-dic): Cristian pidió avanzar sin esperar la planilla de referencia. `python/cuenta/marxista.py` +
  `spec/cuenta_marxista_2023.yaml`. **Requiere revisión manual.** La plusvalía se calcula por dos fórmulas; si no coinciden, no hay resultado. Un segundo
  cálculo de v, hecho por otro agente sin ver el motor, se compara con una tolerancia de 2 % fijada antes de conocerlo.
- **Chequeos** (antes «Controles») reúne las validaciones y lo que falta. No muestra montos: c, v, s y sus cocientes siguen `no_disponible`.
- **LV, aprobada por Pablo y Cristian** (26-dic): resuelve las siete dudas de lectura del segundo cálculo. Coincide con lo que ya hace el motor.
- **Publicación experimental de 2023** (27-dic, ficha PUB): c, v, s y tasa de plusvalía en Cuentas marxistas, con aviso y rango según el criterio. **Aprobada
  por Pablo y Cristian** (27-dic). Si un control falla, no se muestra ningún valor.
- **Excedente por rama** (27-dic, ficha DR, aprobada por Pablo y Cristian): en Cuentas marxistas, con el agro como rango. No es una tasa de plusvalía.
- **Otros métodos** (27-dic, ficha MT, aprobada por Pablo y Cristian); explicados en Inicio, «Podés estudiar»: Maito (país e industria) e Iñigo Carrera (industria), junto al nuestro. Son cálculos
  propios. La regla de salarios de Iñigo Carrera reproduce el cociente publicado. Nuestro desgaste de la industria es cerca de la mitad del que
  estiman Caligaris y otros (2025); se mantiene: lo apoyan AFIP y la encuesta a grandes empresas (ficha TG).
- **Tasa de ganancia de la industria 2023** (27-dic, ficha TG, aprobada por Pablo y Cristian): se publica solo el rango. El capital fijo sale de Kejsefman y
  Maito (2022), congelado en `anexo_aci.xlsx`. **Más débil:** los precios del capital (no separa máquinas de edificios) y la rotación (dato de 2007).
- **Falta para sacar el rótulo experimental:** que una persona verifique a mano una o dos ramas (IMD-18), y revisar la lista `abiertas` del contrato de 2023.
- **D2b, aprobada por Pablo y Cristian** (26-dic): jefes, vigilancia y almacenaje quedan fuera del personal de producción. Reemplaza los
  puntos 1 y 3 de D2. Sin código ni contrato. Pablo aclaró (26-dic) que las exclusiones van solo para los asalariados.
- **Falta** reflejar D1a, D1b, O2a, D2, D2b, D3, D4, D4b, D5, D5b, D6, PC y E1 en la especificación v0.2 (Google Doc; regla 4 de `decisiones/README.md`).

## Planilla de referencia (25-dic-2026; IMD-7)
- Usa coma decimal y ocho decimales; la entrega son tres CSV (Observadas, D1a por rama, Indicadores) y una copia .xlsx. El prompt de C6 indica
  cómo leerlos (PR #26, `b9c371d`).
- **Se pidió confirmar a Pablo (25-dic; cobertura y tolerancias resueltas en la ficha COB):** si las filas `no_corresponde` cuentan como cubiertas; qué estado lleva el resultado con cobertura 100 % (la planilla
  dice `escenario`, la ficha Q8 «siempre `parcial`»); tolerancias contra sus valores; y si se agregan EBE, OINS, VBP y VAB_P por rama y el
  salario equivalente por puesto, que pide el paso 7 de la especificación.

### Comparación con el motor (27-dic-2026)
- **Tolerancias fijadas antes de comparar** (ficha COB): 1 millón de pesos en montos y 0,000001 en cocientes.
- **La segunda versión de la planilla coincide con el motor** en los totales, las 18 filas por rama y los tres indicadores. Las observadas y los
  insumos por rama coinciden además con los archivos congelados. La primera versión tenía tres errores, que Pablo corrigió.
- **Límite de la independencia:** se armó mirando el repo y cruzando con Gemini (informado por Cristian, 27-dic). La coincidencia prueba que las
  cuentas están bien hechas; prueba menos que sea una lectura independiente de las fuentes y las reglas.
- **Cobertura** (ficha COB): las ramas sin ingreso mixto cuentan como cubiertas. El motor informaba mal su peso (omitía enseñanza y salud
  públicas) y se corrigió. La planilla usa la otra definición: esa fila no se compara directamente.
- **Estado:** la planilla dice `ok`; el motor sigue la ficha Q8 (`parcial`).
- **Planilla en el repo** (PR #65, la subió Cristian; el agente no la edita) y comparación automática en
  `tests/cuenta/nivel3_definicion/test_planilla_referencia.py`, que también controla su SHA-256.
- **Validado por Pablo y Cristian (27-dic, ficha VAL).** Pablo revisó además sin IA la regla del tope en D, G e I. La planilla sale de los
  pendientes de Chequeos. Vale para la cuenta convencional de 2024-T1, no para c, v y s de 2023.
- **Conectado a la app (27-dic, pedido de Cristian).** Cuentas marxistas muestra la participación laboral ajustada de 2024-T1 con su método, la
  sensibilidad α y la cobertura (`components/Participacion2024.jsx`). La única puerta es `python/cuenta/convencional.py`, por
  `/api/python?app=cuenta`: si un control falla, no se publica ningún valor. T18c invertido (IMD-7, ficha VAL). Inicio («Podés estudiar»),
  Acerca de y el tutor quedaron al día; el tutor no recibe el valor.
- **Sigue pendiente:** los demás trimestres (IMD-20, CT 3).

## C8, Chequeos usa el motor (27-dic-2026; IMD-9 e IMD-10)
- `scripts/audit_2024q1.py` ya no calcula la cuenta: corre el motor en cualquiera de los 42 trimestres (ficha Q9) y muestra sus controles, con
  la tolerancia del contrato. Conserva el contraste con las series 323.1 y 53.1 de la API. Suma la traza completa (`trace`) y los requisitos.
- Controles nuevos en pantalla: huellas SHA-256, partes = total por rama, misma edición, ramas = total, `entre_fuentes`, `precios_mercado`,
  cobertura y las cinco pruebas negativas (`python/cuenta/negativas.py`).
- **Participación laboral ajustada:** la del método aprobado, con α = 0; 0,5 y 1 como comparación, solo en 2024-T1. En los demás trimestres sale
  «no disponible»: antes Chequeos mostraba α = 0,5 en todos, contra la ficha Q9. Si un control falla, sale «bloqueado».
- Se rotula cada trimestre como definitivo, provisorio o preliminar (ficha Q9).
- Tests: T08, T09, T10, T15 y T15b reescritos sobre los archivos congelados (H16, H17, H18; antes usaban un CSV sintético). `test_t08b` compara
  Chequeos con lo que publica Cuentas marxistas (nivel 4).

## C10, un solo cálculo (27-dic-2026; IMD-9)
- **Cuentas marxistas por período lee del motor.** `DataSource.cgi_imo_ts` corre `python/cuenta` en cada trimestre y exige sus controles. Los
  valores publicados no cambiaron: se comparó la salida completa antes y después.
- **Se retiró la tarjeta «Participación laboral ajustada, α = 0,5»** (decisión de Cristian, 27-dic): la ficha Q9 deja D1a solo para 2024-T1. Queda el
  panel del método aprobado. El tutor tampoco recibe más ese escenario.
- **Código borrado:** `decompose_cgi_imo` y sus variantes (H3), la serie trimestral modelada (H6), el 60/40 del COU (H7), los esquemas de
  reproducción sobre flujos fiscales (H8), `python/produccion.py`, `python/cuenta/cgi.py` y los parámetros `imb_alpha` y `accumulation_rate`.
- **Un flujo fiscal sin clasificar es un error** (H9), también en las tablas de `python/fiscal_reclasificado.py`. Todos los de la app están clasificados.
- **H20:** con la CGI ya no se arma el Sankey fiscal, que salía dividido por 1000. No se veía en pantalla.
- La pestaña fiscal perdió código que ya no se mostraba (matriz c/v/s, balances y control de acumulación) y la columna «type», siempre igual.
- Tests invertidos: T01 y T03 (H3, H2), T11 (H9), T12 (H7, H8). `test_nivel_4_la_misma_cuenta_en_las_dos_pantallas` compara Chequeos y Cuentas
  marxistas en los 42 trimestres. Los golden de T14 solo pierden los campos retirados y cambia una nota de texto. Se quitaron dos tests de
  `tests/test_cou.py` que fallaban con `unittest` porque probaban código retirado.

## C11, cierre (27-dic-2026)
- **Pruebas en GitHub** en cada PR y en `main`: `.github/workflows/pruebas.yml` (SHA-256 de las fuentes, pytest, unittest, `test:chat` y build).
- **Informe:** `test_reports/hito_a.md`, con los nueve criterios y las pruebas que los respaldan. Un test controla que esas pruebas existan.
- **Diferencias con la línea base:** `08_diferencias_linea_base.md`, con los 24 hallazgos de la auditoría y lo que no se corrigió.
- `AGENTS.md`: se quitó el bloque de reglas repetido y se corrigió la parte de tests. Las reglas no cambiaron.
- **Hito A aceptado (27-dic, ficha CIE).** Quedan aprobadas las tolerancias de `carga_cgi` y `agregacion` (ahora en el contrato) y el contrato;
  la ficha D1a se corrigió (9 ramas, no 10).
- **Queda pendiente** que Cristian pase las decisiones a la especificación v0.2. Lo que sigue: revisión humana de 2023 (IMD-18) y cuenta de 2024.

## Chat de estudio (25-dic-2026; prueba interna, fuera del Hito A)
- Tutor con Gemini en Vertex AI, para estudiantes y militancia, con código de acceso. Adelanta la etapa 7.1 (CT 7) por decisión de Cristian.
- Lee los datos publicados y las fichas; no calcula y no estima c, v, s ni sus cocientes. No cambia el contrato ni el motor.
- **Encendido el 25-dic** con código de acceso (PR #28, `370060b`); primera prueba de Cristian con Gemini real, bien. Guía: `docs/chat_estudio.md`.
  Tests: `yarn test:chat`. Tarea: IMD-48.
- **Porcentajes calculados en Python** (26-dic, `python/participaciones.py`): el tutor copia las participaciones por trimestre, año y período. Años y
  período son cociente de sumas, el criterio de `bloque_convencional`; **Pablo lo confirmó el 26-dic**. No toca `marxian_metrics.py`, el contrato ni los golden.
- **Falta:** pasar las preguntas de control y que Pablo revise las respuestas antes de abrirlo al público.
- Textos de About, Marxian Accounts y la ayuda de s alineados con la ficha O2a: decían que los impuestos nunca se suman a la plusvalía.

## Pantalla de inicio (25-dic-2026)
- La app abre en «Inicio», en español (`components/InicioView.jsx`): qué se puede estudiar, un recorrido y los límites. Antes abría en
  Cantillon & Fiscal, que es experimental. Las dos pestañas experimentales pasan al final del menú.
- Inicio y About llegan como texto en el HTML (`app/page.js` elige la vista en el servidor), para buscadores, asistentes y uso sin JavaScript.
- **Marxian Accounts también llega escrita** (26-dic), con los controles por defecto: `lib/motor.js` corre el motor en el servidor y guarda la
  respuesta en memoria. Si falla, la pestaña pide los datos desde el navegador. `robots.txt` y `sitemap.xml` ofrecen Inicio, Marxian Accounts y
  About, no las experimentales. Dirección principal: `https://imdec.ai4x.work` (IMD-45).
- **Marxian Accounts, lectura comparable** (26-dic): la tabla suma EBE/VAB e IMB/VAB y avisa que son pesos corrientes sin desestacionalizar. Cada
  tarjeta de la EPH dice sus trimestres: las tasas son promedios; flotante, latente y estancado son solo del último trimestre.
- Los porcentajes de 2024-T1 están en `lib/constants/inicio.json`; un test los compara con el motor.
- **Cuentas marxistas sin USD** (26-dic): con USD los montos de la CGI salían 1000 veces más grandes (factor de T ARS a B USD). Ahora quedan en pesos y
  la pantalla lo avisa. **Falta decidir** (Pablo y Cristian): qué tipo de cambio usar (oficial, MEP o blue) y promedio de cada trimestre o fijo.
- **Menú «Experimental»** (26-dic, decisión de Cristian): Cantillon y fiscal y Redistribución fiscal salen de la fila principal y van en un
  desplegable con su advertencia. Las direcciones no cambian.
- **Dos idiomas, pasos 1 y 2** (26-dic): español en `/` e inglés en `/en`. Traducidos menú, Inicio (sin el recorrido), Acerca de, Cuentas marxistas y
  Controles; textos en `lib/textos/`. También el panel del tutor y el recorrido (`lib/textos/recorrido.js`). Falta: las dos experimentales. Términos: `docs/glosario_es_en.md`,
  **para que apruebe Pablo**.
- **Recorrido por etapas** (26-dic, `components/Recorrido.jsx`): reemplaza al que empezaba por *El capital*. Tres etapas con pregunta, dato o ejemplo,
  explicación y ejercicio: reparto, trabajo pago y no pago, y por qué el EBE no es la plusvalía. Faltan tres: trabajo productivo, desempleo y
  tasa de ganancia. Los ejemplos inventados están rotulados.
- **Para revisar con Pablo:** las explicaciones y la lectura del recorrido, y las definiciones cortas de c, v y s.
- **Nombre:** IMDEC, Instituto Marxista de Estadísticas y Censos (acordado por Pablo y Cristian). Está en `lib/constants/marca.js`. Inicio y About
  aclaran que no tiene relación con el INDEC. Los nombres técnicos (repo, servicio, dominio) no cambian.

## Pendiente, en este orden
1. **Sesión 1: cerrada** (Q3, Q9, Q10, Q12, VBP y MN aprobadas; Q4 sin datos).
2. **C4 hecho** (sin Q4, aprobado por Pablo). `scripts/congelar_fuentes.py`, `data/congelado/manifest.json`, CSV 323.1 (hash de la ficha Q3),
   respuestas de la API 323.1 y 53.1, xls (hash de la ficha VBP), `correspondencia_ramas_323_1.json`; contrato sin `PENDIENTE` salvo:
   - `PIB_PM` e `IPN`: `sh_VBP_VAB` **no los trae** (el contrato los atribuía a `produccion`). **Falta identificar la fuente**; bloquea el control `precios_mercado`.
   - Tolerancias de `entre_fuentes` y `precios_mercado`: no delegables (AGENTS.md); las fijan Pablo y Cristian.
   Tests: `tests/cuenta/test_c4_fuentes.py` (11), verificados por mutación (CSV alterado, columnas cruzadas, `PENDIENTE` nuevo).
3. **C5 hecho** (rama `hito-a-c5`): `python/cuenta/{tipos,operaciones,contrato,fuentes}.py`.
   - `Valor` (Decimal, nunca monto si no está `ok`), `Estado` con propagación del más grave, `Periodo` en formato `2024-T1` (Q10).
   - Operaciones de lista cerrada; error si difieren unidad, temporalidad, versión o rama. `salario_equivalente_hora` por rama, con tope
     en el IMB y casos límite → `pendiente` (nunca 0).
   - Validador: con el contrato real solo fallan los 4 `PENDIENTE` conocidos, así que **el motor se niega a arrancar** hasta completarlos.
   - Lector de fuentes: verifica los 4 SHA-256 del contrato.
   - Tests: `tests/cuenta/nivel1_datos/` y `nivel3_definicion/` (49 nuevos; 91 en total), con 11 contratos rotos y 8 mutaciones verificadas.
   - **Revisión manual obligatoria:** `python/cuenta/operaciones.py`.
   - Advertencia para C6: las operaciones exigen la **misma versión de fuente**. Si horas o puestos salen de otro archivo que RTA
     (p. ej. `serie_cgi_10_26.xls`), `salario_equivalente_hora` fallará a propósito: hay que tomar RTA, IMB, HA y HNA del mismo archivo.
4. **Hallazgos del 15-dic (requieren fichas nuevas, no se implementó nada):**
   - `serie_cgi_10_26.xls` (INDEC; SHA-256 `9fa0765c…cf30a`; VAB, RTA, IMB, OINS y EBE idénticos al CSV en 42 trimestres) trae **horas y puestos por rama**
     (asalariados registrados, no registrados y no asalariados) → contradice Q4 «sin datos»; y **M y N abiertas en pública/privada para todas las variables** → opción (a) de MN.
   - `sh_oferta_demanda_09_26.xls`, cuadro 12 (VAB idéntico al CSV en 42 trimestres): PIB pm y tres filas de impuestos sobre productos cuya suma = PIB − VAB
     (2024-T1: IPN 73,4 billones) → fuente de PIB_PM e IPN (IMD-2). Qué filas forman el IPN lo deciden Pablo y Cristian.

## C6, motor (26-dic-2026; IMD-9; validado el 27-dic, ficha VAL)
- **Cambio de orden (Cristian, 26-dic):** se escribió antes de tener la planilla; el plan pedía la planilla primero. No se publicó hasta validarlo (27-dic).
- **Qué hay:** `python/cuenta/{lector,motor,controles,d1a,indicadores,traza}.py` y `data/congelado/correspondencia_sh_vbp_vab.json`.
  Ejecuta el contrato por rama y total; los seis controles cierran; c, v, s y sus cocientes siguen `no_disponible`.
- **Tests:** niveles 2 y 3 y las cinco pruebas negativas, verificados con mutaciones.
- **Revisión manual (Cristian, 26-dic-2026):** hecha antes de mergear el PR #47, según confirmó. Sin observaciones registradas.
- **Límite de la independencia:** la ficha D1a ya muestra un cálculo exploratorio con el mismo método. Conviene que la planilla se arme rama por
  rama desde los archivos, sin mirar esa ficha.
- **Para confirmar con Pablo (no se decidió nada):**
  1. Estado con todas las ramas calculadas. Se aplica la ficha Q8 (`parcial`); la clase `escenario` del contrato va en otro campo.
  2. *(Resuelta, ficha COB.)* Ramas `no_corresponde`. Se aplica la ficha NC (cero estructural, cuentan como cubiertas) y su peso se informa aparte.
  3. *(Resuelta, ficha CIE.)* Tolerancia de `agregacion`: el contrato no la fijaba. Se usa la de `test_c4_fuentes.py` (1e-6 relativo).
  4. *(Resuelta, ficha COB.)* Tolerancias contra la planilla: hay que fijarlas **antes** de comparar.

## Moneda en Cuentas marxistas (26-dic-2026)
Sin botón de dólares para el lanzamiento: la pantalla va siempre en pesos (Pablo y Cristian). Vuelve cuando se defina qué tipo de cambio usar.
Las pestañas experimentales lo conservan. La API sigue aceptando `mode=usd` y avisa con `sin_conversion_usd`.

## Estadísticas de uso sin IPs (26-dic-2026)
La app cuenta pestañas abiertas y preguntas al tutor sin guardar IPs ni datos de quien entra (decisión de Cristian). Guía y activación en
Google Cloud: `docs/estadisticas.md`. No cambia datos ni cálculos.

## Logo (26-dic-2026)
Bandera roja de tres barras con c, v y s, elegida por Cristian; **falta que la vea Pablo**. Encabezado, ícono de la pestaña y del celular, e imagen para
compartir en español e inglés. Archivos en `public/marca/`. No cambia datos ni cálculos.

## Caso de las apps de reparto en Inicio (1-ene-2027)
Tema nuevo en «Podés estudiar», pedido por Cristian; **falta que lo vea Pablo**. Muestra resultados contables publicados de PedidosYa (sociedades argentinas)
y de Rappi (Colombia). No son datos del INDEC, no entran al motor y no se calcula ninguna tasa. Cifras en `lib/constants/plataformas.json`.
- **Por cotejar a mano:** la tabla con el PDF de Delivery Hero (págs. 26 y 30) y la cifra de Rappi con la Superintendencia de Sociedades (hoy sale de la prensa).
- **Decidido (2-ene-2027, ficha RP):** los repartidores de apps se cuentan como asalariados encubiertos.
- **Para decidir con Pablo:** si el reparto a domicilio es transporte productivo o circulación, y si el criterio se extiende a la cuenta nacional.

## Decisiones económicas
Registro: `docs/hito_a/decisiones/` (una ficha por decisión; índice en su `README.md`).
Aprobadas: D1a (17-dic) y, para el Hito B, ST, O2a, D2 y D4 (23-dic) y D1b, D2b, D3, D4b, D5, D5b, D6, PC y E1 (26-dic). Ninguna pendiente. El motor del Hito B corre sin publicar valores (ver «Motor de c, v y s 2023»).

## Preguntas abiertas
Detalle en `04_preguntas_abiertas.md`; datos en `sesion1_borrador.md`.
- **Respondidas (datos, no decisiones):** Q1 (`dry_run_ingester.txt`: la API manda nulos), Q2 (CSV 323.1, edición sep-2026),
  Q6 (`sh_VBP_VAB_09_26.xls`, misma versión que el CSV), Q7 (17 ramas, nombres no uniformes, sin aperturas M/N), Q14 (lectura de `app/api/[[...path]]/route.js`).
- **Parcial:** Q13 (coherente con revisión de vintage; confirmarlo requiere el archivo de jul-2024).
- **Resueltas por decisión (14-dic-2026):** Q3 y VBP (fichas aprobadas).
- **Resueltas por decisión (15-dic-2026):** Q9, Q10, Q12, MN, Q15.
- **Resueltas después:** Q4 (15-dic, `serie_cgi_10_26.xls`), Q5 y Q8 (17-dic).
- **Sin tratar todavía:** Q11 (para C10).
