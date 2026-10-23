# Estado del Hito A

**Última actualización:** 23-oct-2026, al migrar de OpenCode a Claude Code.

## Repositorio
- Rama: `hito-a-cuenta-referencia` (base `c7b9d77`, que es `origin/main`). **Nada publicado todavía.**
- Commits locales de C0 (infraestructura + paquete + tests de línea base): `f948bdb`, `d6ebc96`, `b6d5a84`, `2464e08`.
- Estructura vigente: `docs/hito_a/` (paquete), `spec/cuenta_referencia_2024T1.yaml` (contrato, **borrador con PENDIENTE**),
  `tests/cuenta/linea_base/` (tests que se ejecutan). La copia `docs/hito_a/tests_linea_base/` es solo el origen: no se edita.
- Tests: **16 passed, 1 xfailed** (T05, esperado) con `yarn test:cuenta`.

## Hecho
| Tarea | Estado |
|---|---|
| C0 infraestructura (pytest, `test:cuenta`, `pytest.ini`, reglas en `AGENTS.md`) | Hecho |
| C1 tests T01–T10 y T15 | Hecho |
| C1 T11–T13 (`test_reproduction_metrics_t11_t13.py`) | Hecho. T13 revisado: afirma `cou_available is False` y que no existen las claves `cou_error` ni `error` |
| Mutación de verificación de T02 (línea ~141) | Hecho: T02 se pone en rojo |

## Hallazgo nuevo de la ejecución (no estaba en la auditoría)
`marxian_metrics.py` tiene **dos funciones** con el patrón `.get(x, 0.0)`:
- `decompose_cgi_imo` (~líneas 139–143): acumula los totales del período. Cubierta por T02.
- `decompose_cgi_imo_quarterly` (~líneas 170–200, `ebe = row.get("EBE", 0.0)` en ~178): cálculo por trimestre. **Sin cobertura**: mutar la línea 178 dejó 16 passed. Probablemente es la que produce la fila 155,3 / 0 / 203,2 de Marxian Accounts.

## Pendiente, en este orden
1. **C1c.** Tests T02b y T02c para `decompose_cgi_imo_quarterly` (trimestre con solo RTA y VAB_pb; trimestre completo con α = 0,5). Verificar por mutación de las cuatro líneas `.get` (~177–180) que cada una pone algún test en rojo.
2. **T13 más estricto.** Agregar assert de que el texto de la excepción simulada no aparece en `json.dumps(out, default=str)` (usar el mensaje que realmente lanza el `monkeypatch`). Si falla hoy, el código ya deja rastro del error en algún campo: avisar.
3. **`.gitignore`.** Comprobar que `__pycache__/` y `.pytest_cache/` están ignorados (`git ls-files | grep -E "__pycache__|\.pyc$"` no debe imprimir nada).
4. **C1b.** Golden de T14 (`scripts/generar_golden.py` + `test_t14_golden.py`).
5. **C2** (cuatro commits C2.1–C2.4), con el ajuste de C2.2 de `06_arranque_claude_code.md`.
6. Luego C3 en adelante según `02_plan_commits.md`. C4 y C6 están **bloqueados** hasta resolver preguntas abiertas.

## Decisiones económicas
Ninguna de D1a–D6 está cerrada. D1a es «propuesta». No se implementa nada que dependa de ellas.

## Preguntas abiertas
Q1–Q14 sin responder (ver `04_preguntas_abiertas.md`). La más urgente para no frenar C3/C4: **Q1** (`python3 -m python.indec_ingester --dry-run`, para saber dónde se corta la IMB) y **Q2** (de qué versión sale el VAB de 358,5).
