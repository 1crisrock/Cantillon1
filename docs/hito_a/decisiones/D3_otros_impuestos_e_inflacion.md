# D3 — Otros impuestos a la producción e impuesto inflacionario

- **Estado:** aprobada
- **Fecha:** 2026-12-26
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-26, chat) · Pablo (2026-12-26, informada por Cristian)

## Pregunta
Resueltos los impuestos a los productos (O2a), ¿qué se hace con los otros impuestos netos a la producción (OINS), con el impuesto inflacionario y con
los impuestos que pagan los trabajadores? Origen: `00_contexto.md` (D3); objeción O2b; IMD-15.

## Opciones consideradas
- OINS: (A) quedan dentro de la plusvalía, con renglón propio; (B) se sacan.
- Impuesto inflacionario: sumarlo a la plusvalía, dejarlo afuera o mostrarlo aparte como transferencia.
- Impuestos netos que pagan los trabajadores: ajustar ahora o más adelante.

## Decisión
1. **OINS: (A).** Quedan dentro de la plusvalía, netos de subsidios y a la vista. Ya están dentro del valor agregado: **no se suman otra vez.**
2. **Impuesto inflacionario: no se suma** a la plusvalía ni a la tasa. A lo sumo se muestra aparte, como transferencia.
3. **Impuestos netos de los trabajadores:** se dejan para una etapa posterior.

## Fundamento / evidencia
- S&T cuentan una sola vez los impuestos de producción y comercio (pp. 61-63 y 76). El punto 1 **sigue a S&T**.
- El impuesto inflacionario traslada valor que ya existe: pierde quien tiene pesos y gana quien los emite. El INDEC registra esas pérdidas en la cuenta
  de revalorización, fuera de la producción (Cuentas por sectores institucionales, nota metodológica, p. 7).
- No encontramos que S&T traten el impuesto inflacionario: el punto 2 es una **inferencia nuestra** a partir de su método.
- S&T ajustan por separado los impuestos menos el gasto social de los trabajadores (pp. 63-65 y 137). Falta el dato de qué paga y qué recibe cada grupo.

## Consecuencias
- Contrato y código: sin cambios todavía. Hito B.
- Tests a agregar: falla si los OINS se cuentan dos veces y falla si el impuesto inflacionario aparece dentro de la plusvalía.
- UI: el tutor explica el criterio.

## Qué NO decide
- Si se publica el indicador de transferencia por inflación, ni su método.
- El ajuste por los impuestos netos de los trabajadores.

## Implementado en
—
