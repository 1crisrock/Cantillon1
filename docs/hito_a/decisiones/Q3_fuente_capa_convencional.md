# Q3 — Fuente de la capa convencional

- **Estado:** pendiente
- **Fecha:** —
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** —

## Pregunta
¿De qué archivo(s) sale la capa convencional (VAB, RTA, IMB, OINS, EBE por rama) de la cuenta 2024-T1?
Origen: `04_preguntas_abiertas.md` (Q3); insumos en `sesion1_borrador.md` («Dato clave para Q3», Q2, Q6).

## Opciones consideradas
- (a) CSV 323.1 de datos.gob.ar, congelado.
- (b) CSV 323.1 congelado **y además** el anexo/publicación del INDEC (xls/PDF), para tener la fecha de publicación que el CSV no informa.
- (c) Solo las publicaciones del INDEC (xls/PDF), que es lo que cita la especificación v0.2.
- (d) API de series 323.1 (lo que hoy usa el ingester).

## Decisión
<sin decidir>

## Fundamento / evidencia
- La API de series manda **EBE y OINS nulos en todo el rango** e IMB nula desde 2019-T2 (`dry_run_ingester.txt`): con (d) no se puede armar 2024-T1.
- El CSV 323.1 trae las cinco variables completas, 2016-T1 → 2026-T2, y cierra `VAB − (RTA + IMB + OINS + EBE)` = 0 en 2024-T1.
  SHA-256 de la descarga del 23-oct-2026: `ed0af42f…7eda97` (no congelado).
- El CSV no trae versión ni fecha de publicación; el `Last-Modified` HTTP es del portal.
- `sh_VBP_VAB_09_26.xls` (edición sep-2026) coincide **exactamente** con el VAB del CSV en los 42 trimestres comunes (Q6).
- `04_preguntas_abiertas.md` traía como recomendación inicial congelar el CSV. No es una decisión.

## Consecuencias
- Contrato: `fuentes.cgi_imo.via`, `publicacion`, `fecha_publicacion`, `archivo`, `sha256`.
- Código / commits: C4 (qué se congela en `data/congelado/`), C5 (parser), C8 (`crosscheck_api` solo cruza VAB y RTA).
- Tests: —
- UI / rotulado: rótulo de fuente y edición en Backtesting.

## Qué NO decide
VBP/CI (ficha VBP), aperturas M/N (ficha MN), horas y puestos (Q4).

## Implementado en
—
