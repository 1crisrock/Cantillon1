# Estado del Hito A

**Última actualización:** 23-oct-2026, tras la revisión manual de C2 (C2.2b, C2.3b).

## Repositorio
- Rama: `hito-a-cuenta-referencia` (base `c7b9d77`, que es `origin/main`). **Nada publicado todavía.**
- Commits locales de C0 (infraestructura + paquete + tests de línea base): `f948bdb`, `d6ebc96`, `b6d5a84`, `2464e08`.
- Estructura vigente: `docs/hito_a/` (paquete), `spec/cuenta_referencia_2024T1.yaml` (contrato, **borrador con PENDIENTE**),
  `tests/cuenta/linea_base/` (tests que se ejecutan). La copia `docs/hito_a/tests_linea_base/` es solo el origen: no se edita.
- Tests: **31 passed** con `yarn test:cuenta` (T05 ya no es `xfail` desde C3).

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

## Pendiente, en este orden
1. **Sesión 1** (Pablo y Cristian): insumos en `docs/hito_a/sesion1_borrador.md` (`ed22a6c`). Q2, Q6, Q7, Q14 respondidas (anexo `sh_VBP_VAB_09_26.xls` = misma versión que el CSV 323.1); Q13 parcial. Decidir Q3, Q9, Q10, Q12, las aperturas M/N del contrato y **cómo tratar el VBP, que solo es anual** (regla 5).
2. **C4** (fuentes congeladas): **bloqueado** hasta la sesión 1 (Q3, Q4, Q6).
3. C5 depende de C4 (`02_plan_commits.md`); C6 además de D1a.

## Decisiones económicas
Registro: `docs/hito_a/decisiones/` (una ficha por decisión; índice en su `README.md`).
Ninguna de D1a–D6 está cerrada. D1a es «propuesta». No se implementa nada que dependa de ellas.

## Preguntas abiertas
Detalle en `04_preguntas_abiertas.md`; datos en `sesion1_borrador.md`.
- **Respondidas (datos, no decisiones):** Q1 (`dry_run_ingester.txt`: la API manda nulos), Q2 (CSV 323.1, edición sep-2026),
  Q6 (`sh_VBP_VAB_09_26.xls`, misma versión que el CSV), Q7 (17 ramas, nombres no uniformes, sin aperturas M/N), Q14 (lectura de `app/api/[[...path]]/route.js`).
- **Parcial:** Q13 (coherente con revisión de vintage; confirmarlo requiere el archivo de jul-2024).
- **A decidir en la sesión 1:** Q3, Q9, Q10, Q12, VBP solo anual, aperturas M/N. Fichas en blanco en `decisiones/`.
- **Datos que aporta Pablo:** Q4, Q5, Q8.
- **Sin tratar todavía:** Q11 (para C10).
