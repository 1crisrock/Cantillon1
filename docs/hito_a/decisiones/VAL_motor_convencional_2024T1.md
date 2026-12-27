# VAL — El motor de la cuenta convencional 2024-T1 queda validado

- **Estado:** aprobada
- **Fecha:** 2026-12-27
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-27) · Pablo (2026-12-27, transmitido por Cristian)

## Pregunta
El motor C6 coincide con la planilla de referencia de Pablo (IMD-7). La planilla se armó mirando el repo y cruzando con Gemini. ¿Alcanza para
dar por validado el motor?

## Opciones consideradas
- (a) Sí, con un control de Pablo, hecho sin IA, de la regla donde se había equivocado la primera versión de la planilla.
- (b) No: hace falta una planilla nueva, hecha sin mirar el repo.

## Decisión
**Opción (a).** Queda validado el motor de la cuenta convencional de 2024-T1: variables observadas, ingreso mixto atribuido al trabajo por rama
y total, participación salarial, benchmark del excedente y participación laboral ajustada.

## Fundamento / evidencia
- Coincide con la planilla dentro de las tolerancias de la ficha COB, fijadas antes de comparar. Lo controla
  `tests/cuenta/nivel3_definicion/test_planilla_referencia.py` cada vez que se corren los tests.
- Las observadas y los insumos por rama de la planilla coinciden también con los archivos congelados del INDEC, leídos sin usar el motor.
- Pablo revisó sin IA la regla del tope (ficha D1a) en industria (D), comercio (G) y transporte (I), y le cierra (informado por Cristian).
- **Límite que se acepta:** la planilla no es una lectura del todo independiente. Un error de interpretación compartido con el repo podría no
  verse en la comparación; el control anterior cubre la regla del tope, no todas.

## Consecuencias
- Contrato: no cambia.
- Código: `VALIDACION` en `python/cuenta/motor.py`; se saca la planilla de los pendientes de Chequeos.
- Tests: se invierte `test_sin_validar_el_motor_no_se_publica` (IMD-7).

## Qué NO decide
- **c, v y s de 2023:** siguen sin validar y experimentales (ficha PUB). Falta la revisión humana (IMD-18).
- **La publicación:** la app todavía no usa este motor. Conectarlo es otra tarea.
- La tolerancia del control `agregacion`, que sigue a confirmar.
- Otros trimestres. El estado del resultado sigue la ficha Q8 (`parcial`).

## Implementado en
`python/cuenta/motor.py`, `python/cuenta/chequeos.py`, `lib/textos/controles.js`.
