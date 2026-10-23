# 03 — Tests de caracterización T01–T15

Fijan el comportamiento **actual**, defectos incluidos. No validan que el código sea correcto: documentan el «antes».
Cada test se invierte después de forma deliberada, citando el hallazgo (Hn) y la decisión.

**Estado:** escritos, **no ejecutados contra el repo** (solo comprobada la sintaxis). Los datos sintéticos salen de la tabla del paso 2
de la especificación; no son valores reales del INDEC.

## Tabla

| ID | Hallazgo | Archivo bajo prueba | Qué fija | Código | Se invierte en | Cómo se invierte |
|---|---|---|---|---|---|---|
| T01 | H3 | `marxian_metrics` | `c` = residuo = OINS | `test_marxian_cgi.py` | C10 | `c` pasa a `None` / `no_disponible` |
| T02 | H1 | `marxian_metrics` | Sin EBE/IMB → s = 0, c = VAB − RTA (155,3 / 0 / 203,2) | `test_marxian_cgi.py` | C2 | Error por dato faltante |
| T03 | H2 | `marxian_metrics` | Dos trimestres iguales duplican el total | `test_marxian_cgi.py` | C2 / C6 | Normaliza por temporalidad |
| T04 | H5 | `data_loader.has_cgi_imo` | `True` con solo RTA y VAB | `test_data_loader.py` | C2 | Exige las 5 variables |
| T05 | H11 | `indec_ingester` | `RTA_PCT` debería ser `percent` (**`xfail strict`**) | `test_indec_ingester.py` | C3 | Se arregla; se quita el `xfail` |
| T06 | H12 | `indec_ingester` | `publication_date` siempre `2024-07-16` | `test_indec_ingester.py` | C3 | Fecha de la fuente o `null` |
| T07 | H14 | `indec_ingester` | Nulos descartados sin aviso | `test_indec_ingester.py` | C3 | Registra `warning` |
| T08 | H17 | `audit_2024q1` | c = −3,2 con `status == "ok"` | `test_audit_script.py` | C8 | `c is None`, `no_disponible` |
| T09 | H16 | `audit_2024q1` | `identity_value` pasa para α ∈ {0; 0,25; 0,5; 1} | `test_audit_script.py` | C8 | El check se elimina |
| T10 | H18/H23 | `audit_2024q1` | v = 0 → `s_v` NaN → `NaN` en el JSON | `test_audit_script.py` | C2 | `None` + `allow_nan=False` |
| T11 | H9 | `reproduction_metrics.department_of` | Nombre desconocido → Dept III | **por escribir** | C10 | Levanta error |
| T12 | H7 | `reproduction_metrics.cou_enhanced_value_category` | `v = 0.6·VAB`, `s = 0.4·VAB` | **por escribir** | C10 | Se elimina el 60/40 |
| T13 | H10 | `reproduction_metrics.compute_all` | Excepción de COU → `cou_available == False` sin rastro | **por escribir** | C2 | Aparece en `warnings` |
| T14 | — | `serve.py` (golden) | Salida de `--app c --period milei` y `--app b` con el ingester parcheado | **por escribir** | cada commit | Cambia con diff explicado |
| T15 | H19 | `audit_2024q1` (contrato) | Claves que lee `BacktestingView.jsx` | `test_audit_script.py` | C8 (se amplía) | Se agregan `estado`, `requisitos`, `cobertura` |

## Antes de ejecutar (T01–T03)
El agente que escribió esta línea base **no pudo releer** `marxian_metrics.py` al armar los tests. Verificar: nombre y firma de
`decompose_cgi_imo`, alpha por defecto (0,5) y claves del resultado (`c`, `v`, `s`, `total`). Se ajusta únicamente la función `_decompose`
y las claves; **los valores esperados no se tocan**.

## Instrucciones para T11–T14 (escribirlos leyendo antes `reproduction_metrics.py`)

- **T11:** llamar a `department_of` con un nombre de flujo inexistente y afirmar que devuelve `3`.
- **T12:** con un COU de prueba (diccionario mínimo con VAB y consumo intermedio por departamento, con la forma que espera la función),
  afirmar `v == 0.6·VAB` y `s == 0.4·VAB`. Si la función exige un COU completo, parchear `DataSource.cou_matrix`.
- **T13:** parchear `DataSource.cou_matrix` para que lance `Exception("boom")` y afirmar que `compute_all(...)["cou_available"]` es `False`
  y que **no** hay ningún campo con el error (línea base de H10).
- **T14 (golden):** script `scripts/generar_golden.py` (solo desarrollo) que ejecuta `python -m python.serve --app c --period milei --mode nominal`
  y `--app b --period milei` con `indec_ingester.fetch_all_series` parcheado por un fixture, y guarda el JSON en
  `tests/cuenta/linea_base/golden/milei_2026-10-22.json`. El test compara contra ese archivo. Registra, entre otros, los
  totales departamentales 4,8 / 42,6 / 36,6 sin tener que adivinar si son fuentes o destinos.

## Reglas
1. Un test no se «arregla» cambiando su valor esperado. Si el comportamiento cambia, el test se **invierte** y el commit cita Hn y la decisión.
2. T05 es `xfail strict`: cuando el defecto se corrige, el test pasa a XPASS y falla a propósito para obligar a quitar el marcador.
3. T15 protege a la interfaz: si se renombra una clave, la UI se actualiza en el mismo commit.
4. Los tests de nivel 1–4 de la cuenta nueva (C5 en adelante) van en `tests/cuenta/nivel{1,2,3,4}_*/` y **no** en `linea_base/`.
