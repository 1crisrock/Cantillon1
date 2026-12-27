# COB — Cobertura de las ramas sin ingreso mixto y tolerancias contra la planilla

- **Estado:** aprobada
- **Fecha:** 2026-12-27
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-27) · Pablo (2026-12-27, transmitido por Cristian)

## Pregunta
1. Las ramas y aperturas que el INDEC marca con «///» en el ingreso mixto (administración pública, enseñanza y salud públicas, servicio
   doméstico), ¿cuentan como cubiertas en la participación laboral ajustada? La ficha Q8 no lo aclaraba.
2. ¿Qué diferencia se acepta entre la planilla de referencia 2024-T1 y el motor?

Origen: preguntas abiertas de C6 en `ESTADO.md`; planilla de Pablo (IMD-7).

## Opciones consideradas
- Cobertura: (a) cuentan como cubiertas y su peso se informa aparte; (b) no cuentan.
- Tolerancias: las que propone la planilla, fijadas antes de compararla con el motor.

## Decisión
1. **Opción (a).** Su ajuste es un cero estructural (ficha NC), no un dato que falte: cuentan como cubiertas. El peso en el VAB de todas las
   ramas **y aperturas** sin ingreso mixto se informa siempre aparte.
2. **Tolerancias contra la planilla:** 1 millón de pesos en los montos y 0,000001 en los cocientes.

## Fundamento / evidencia
- En 2024-T1 esas ramas y aperturas suman el 12,8 % del VAB. Con (a) la cobertura es 100 %; con (b), 87,2 %.
- El motor informaba 7,5 %: contaba L y P y omitía la parte pública de M y N. Se corrige con esta ficha. No cambia ningún otro resultado.

## Consecuencias
- Contrato: no cambia.
- Código: `python/cuenta/d1a.py` (`ratio_no_corresponde` mira las aperturas).
- Tests: peso de la apertura pública, con un caso armado y con los datos reales.

## Qué NO decide
- El estado del resultado: sigue la ficha Q8, siempre `parcial`. La segunda versión de la planilla dice `ok`.
- La tolerancia del control `agregacion`.
- Si la planilla alcanza para dar por validado el motor.

## Implementado en
—
