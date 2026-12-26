# O2a — IVA y retenciones en la plusvalía

- **Estado:** aprobada
- **Fecha:** 2026-12-23
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Pablo (2026-12-23, medio sin registrar) · Cristian (2026-12-23)

## Pregunta
¿Los impuestos a los productos (IVA, retenciones y otros) entran en la plusvalía? ¿Cómo se evita contarlos dos veces?
Origen: `07_plan_feedback_pablo.md` (objeción O2a); es una parte de D3.

## Opciones consideradas
- (A) Piso: valor agregado a precios básicos, sin esos impuestos.
- (B) Techo: sumar la línea completa de impuestos a los productos.
- (C) Sumar los de las actividades de producción y comercio, una sola vez y netos de subsidios.
- (D) Sensibilidad: descontar del capital variable el IVA que pagan los trabajadores. Reemplaza a C, no se suma a ella.

## Decisión
Opción (C): se suman **una sola vez, netos de subsidios**. Las retenciones van en renglón propio, por su vínculo con la renta, y los
derechos de importación aparte.

## Fundamento / evidencia
- S&T cuentan una vez los impuestos de producción y comercio, y no los repiten como ingreso del Estado (pp. 61-63 y 76). Sobre los derechos
  de importación, p. 68.
- El libro no menciona el IVA ni las retenciones: aplicarles esa regla es una **inferencia nuestra**.
- El impuesto a las ganancias no se suma: la ganancia se mide antes de ese impuesto (p. 114) y ya está dentro del EBE.
- El INDEC publica por trimestre el IVA, los derechos de importación y el resto (con las retenciones adentro), sin abrir por rama. Mientras
  falte esa apertura, A y B sirven de rango.

## Consecuencias
- Contrato: sin cambios todavía. Al implementarla hay que declarar la regla y una prueba de no duplicación.
- Código / commits: Hito B. Hoy los impuestos siguen fuera de s y s es `no_disponible` (PR #15).
- UI / rotulado: sin cambios.

## Qué NO decide
- El impuesto inflacionario: sigue pendiente en D3.
- Los otros impuestos netos a la producción (OINS): la aprobación registrada habla de los impuestos a los productos. A confirmar en D3.
- El ajuste por los impuestos netos que pagan los asalariados (S&T, pp. 63-65 y 137).

## Implementado en
—
