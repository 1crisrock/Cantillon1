# Estado del Hito A

**Última actualización:** 23-oct-2026, al cerrar la sesión A (C1c, T13, .gitignore, C1b).

## Repositorio
- Rama: `hito-a-cuenta-referencia` (base `c7b9d77`, que es `origin/main`). **Nada publicado todavía.**
- Commits locales de C0 (infraestructura + paquete + tests de línea base): `f948bdb`, `d6ebc96`, `b6d5a84`, `2464e08`.
- Estructura vigente: `docs/hito_a/` (paquete), `spec/cuenta_referencia_2024T1.yaml` (contrato, **borrador con PENDIENTE**),
  `tests/cuenta/linea_base/` (tests que se ejecutan). La copia `docs/hito_a/tests_linea_base/` es solo el origen: no se edita.
- Tests: **21 passed, 1 xfailed** (T05, esperado) con `yarn test:cuenta`.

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

## Notas de la sesión A
- **T02b** (solo RTA=155,3 y VAB_pb=358,5) devuelve `v=155.3, s=0.0, c=203.2, total=358.5, c_v=1.308, s_v=0.0, p_prime=0.0`: la fila de Marxian Accounts sale también por la vía trimestral.
- **T02d** (trimestre vacío → todo 0, ratios `None`) se agregó porque con T02b/T02c solas las mutaciones de RTA y VAB_pb no ponían nada en rojo.
- **Golden T14:** COU y EPH forzados a **no disponibles**; CGI-IMO con fixture **sintético** (2 trimestres). No se encontraron claves volátiles (`vintage` no llega al payload). Regenerar con `python3 scripts/generar_golden.py` y explicar el diff en el commit.
- `department_totals` en app c: **fuentes** 4,8 / 42,6 / 36,6; destinos 3,4 / 45,7 / 34,9.
- Al mutar, el `.pyc` puede quedar viejo (mismo tamaño y mtime): mutar con `PYTHONDONTWRITEBYTECODE=1` y borrar `python/__pycache__` al restaurar.

## Hallazgo de la ejecución anterior (no estaba en la auditoría)
`marxian_metrics.py` tiene **dos funciones** con el patrón `.get(x, 0.0)`:
- `decompose_cgi_imo` (~líneas 139–143): acumula los totales del período. Cubierta por T02.
- `decompose_cgi_imo_quarterly` (~líneas 170–200, `ebe = row.get("EBE", 0.0)` en ~178): cálculo por trimestre. **Cubierta desde C1c por T02b–T02d.** Probablemente es la que produce la fila 155,3 / 0 / 203,2 de Marxian Accounts.

## Pendiente, en este orden
1. **C2** (cuatro commits C2.1–C2.4), con el ajuste de C2.2 de `06_arranque_claude_code.md` (Sesión B). **No empezado.** T02, T02b, T02c y T02d se invierten ahí.
2. Luego C3 en adelante según `02_plan_commits.md`. C4 y C6 están **bloqueados** hasta resolver preguntas abiertas.

## Decisiones económicas
Ninguna de D1a–D6 está cerrada. D1a es «propuesta». No se implementa nada que dependa de ellas.

## Preguntas abiertas
Q1–Q14 sin responder (ver `04_preguntas_abiertas.md`). La más urgente para no frenar C3/C4: **Q1** (`python3 -m python.indec_ingester --dry-run`, para saber dónde se corta la IMB) y **Q2** (de qué versión sale el VAB de 358,5).
