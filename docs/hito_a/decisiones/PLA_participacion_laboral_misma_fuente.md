# PLA — Fuente de la participación laboral ajustada

- **Estado:** aprobada
- **Fecha:** 2026-12-16
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-15, propuesta enviada a Pablo) · Pablo (2026-12-16, WhatsApp)

## Pregunta
`participacion_laboral_ajustada = (RTA + IMB_trabajo) / VAB` combinaba RTA y VAB del CSV 323.1 con `IMB_trabajo` de `serie_cgi_10_26.xls`.
Son el mismo dato, pero las operaciones de C5 no mezclan versiones de fuente. ¿De dónde sale cada insumo?
Origen: PR #11 («para decidir antes de C6»).

## Opciones consideradas
- (a) Todo el indicador desde `serie_cgi_10_26.xls`: RTA_mo, IMB_trabajo y VAB_mo.
- (b) Permitir combinar ambos archivos porque el control `misma_edicion_cgi` verifica que son idénticos.

## Decisión
Opción (a): `participacion_laboral_ajustada = (RTA_mo + IMB_trabajo) / VAB_mo`, con los tres insumos de `serie_cgi_10_26.xls`.
**No cubre:** D1a en sí (sigue «propuesta») ni los escenarios α.

## Fundamento / evidencia
- Los cinco componentes del xls son idénticos al CSV por rama en los 42 trimestres (PR #11): el resultado numérico no cambia.
- Con (a) no hace falta ninguna excepción a la regla de C5 «misma versión de fuente».

## Consecuencias
- Contrato: variable `VAB_mo` (observada, `cgi_insumo_mano_obra`); insumos de `participacion_laboral_ajustada`; `VAB_mo` entra en `misma_edicion_cgi`.
- Código / commits: C6.
- Tests: contrato (insumos del indicador desde una sola fuente).

## Qué NO decide
Las demás participaciones (`participacion_salarial` sigue con RTA y VAB del CSV).

## Implementado en
—
