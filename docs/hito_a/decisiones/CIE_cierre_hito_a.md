# CIE — Cierre del Hito A

- **Estado:** aprobada
- **Fecha:** 2026-12-27
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-27) · Pablo (2026-12-27, transmitido por Cristian)

## Pregunta
Los cinco puntos que dejó abiertos el informe de cierre (`test_reports/hito_a.md`), entre ellos si se acepta el Hito A.

## Opciones consideradas
- (a) Aceptar el Hito A y resolver los cuatro puntos restantes en el mismo acto.
- (b) No aceptarlo hasta resolver las salvedades de los criterios 2 y 8.

## Decisión
**Opción (a).**
1. **Tolerancias:** 0,01 % en `carga_cgi` (las partes suman el valor agregado) y 0,0001 % en `agregacion` (las ramas suman el total).
2. **Ficha D1a:** se corrige un número mal contado. El tope se activa en 9 de 18 ramas y aperturas en 2024-T1, no en 10. No cambia la decisión.
3. **Contrato:** `spec/cuenta_referencia_2024T1.yaml` pasa de «borrador» a «aprobado».
4. **Especificación v0.2:** Cristian la actualiza con las decisiones aprobadas. El texto lo prepara el agente.
5. **Se acepta el Hito A:** la cuenta convencional de 2024-T1.

## Fundamento / evidencia
- Informe de cierre: siete criterios cumplidos y dos con salvedad. El punto 1 resuelve la del criterio 2; la del criterio 8 (la planilla no es del
  todo independiente) ya estaba aceptada en la ficha VAL.
- Las diferencias reales de los dos controles son prácticamente cero.
- El conteo de la ficha D1a se rehízo desde los archivos del INDEC: dan 9 en 2024-T1, y 404 de 756 en toda la serie, como ya decía la ficha.

## Consecuencias
- Contrato: `estado_contrato`, y la tolerancia de `agregacion`, que antes estaba escrita en el motor.
- Código: `python/cuenta/motor.py` lee esa tolerancia del contrato. Los resultados no cambian.
- Tests: `test_cie_contrato_aprobado_y_todas_las_tolerancias_en_el_contrato`.

## Qué NO decide
- c, v y s de 2023, que siguen experimentales hasta su revisión humana (IMD-18).
- Los demás trimestres de la participación laboral ajustada (IMD-20; requiere otra ficha, según Q9).

## Implementado en
`spec/cuenta_referencia_2024T1.yaml`, `python/cuenta/motor.py`, `docs/hito_a/decisiones/D1a_reparto_ingreso_mixto.md`.
