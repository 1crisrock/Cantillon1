# Q15 — Desocupados de menos de un año en el ejército industrial de reserva

- **Estado:** aprobada
- **Fecha:** 2026-12-15
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-15, propuesta enviada a Pablo) · Pablo (2026-12-15, WhatsApp)

## Pregunta
¿Los desocupados que buscan trabajo hace menos de un año integran la población flotante del EIR?
Origen: `04_preguntas_abiertas.md` (Q15); PR #4 de Cantillon1 (`fix/eir-codigos-eph`).

## Opciones consideradas
- (a) No: la flotante son solo subocupados e informales; los desocupados cuentan únicamente como estancados (más de un año).
- (b) Sí: los desocupados de menos de un año se suman a la población flotante.

## Decisión
Opción (b): los desocupados que buscan trabajo hace un año o menos (EPH, `ESTADO == 2` y `PP10A` de 1 a 4) integran la población
flotante; los de más de un año siguen como estancados. La app explica el criterio en un tooltip del EIR.
**No cubre:** desocupados sin dato de `PP10A`; quedan fuera del EIR y se informa su peso.

## Fundamento / evidencia
- Lectura habitual de Marx (*El capital* I, cap. XXIII): la población flotante son los trabajadores repelidos y atraídos por la acumulación.
- 2T2024: incluirlos suma ≈ 5,6 puntos de la PEA (desocupación 7,6 %, de la cual 26,2 % busca hace más de un año).

## Consecuencias
- Contrato: ninguna (el EIR no está en `spec/cuenta_referencia_2024T1.yaml`).
- Código / commits: `python/eph_processor.py` (`EIR_METHOD_VERSION` 3), caché `data/congelado/eph_aggregated.json` regenerado.
- Tests: `tests/test_eph_eir.py`: el desocupado de menos de un año pasa a flotante.
- UI / rotulado: tooltip del EIR en Marxian Accounts con la definición de cada forma.

## Qué NO decide
La medición de la población latente (desalentados y trabajadores familiares) ni la inclusión de informales en la flotante.

## Implementado en
—
