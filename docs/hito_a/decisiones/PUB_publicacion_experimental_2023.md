# PUB — Publicar c, v y s de 2023 como experimentales

- **Estado:** propuesta (aprobada por Cristian; falta la confirmación de Pablo)
- **Fecha:** 2026-12-26
- **Decidieron:** Cristian
- **Aprobación registrada:** Cristian (2026-12-26, chat) · Pablo: pendiente

## Pregunta
¿Alcanza la revisión hecha hasta ahora para mostrar en la app los valores de c, v y s de 2023?

## Opciones consideradas
- (A) No: siguen «no disponible» hasta que una persona verifique una o dos ramas a mano.
- (B) Sí, rotulados como experimentales.

## Decisión
**(B)**, con estas condiciones:
1. Rótulo «Experimental» y aviso: estimación propia, no es del INDEC, programada por una IA, sin verificación a mano, no citar como resultado.
2. La tasa de plusvalía se muestra redondeada a la decena y **siempre con el rango** según el criterio.
3. Se ven las variantes que piden D1b (cuentapropistas aparte), D2 (enseñanza y salud públicas), D4 (maquinaria) y LV (sin patrones).
4. Si un control de Chequeos falla, no se muestra ningún valor.
5. No se publican la composición del capital ni la tasa de ganancia.

## Fundamento / evidencia
- Pasan los controles contables, las dos fórmulas de la plusvalía y el segundo cálculo de v (tolerancia 2 %).
- **En contra:** los dos cálculos los hizo un modelo de IA y pueden compartir errores. No se midió el error de muestreo de la EPH. Una cifra publicada se
  cita aunque diga «experimental».

## Consecuencias
- Reemplaza la regla de no mostrar cifras de 2023 en el repositorio y la app, solo para los valores que emite `python/cuenta/publicacion.py`.
- Los indicadores por trimestre siguen `no_disponible`.

## Qué NO decide
- Cuándo se saca el rótulo experimental: hace falta la verificación a mano (IMD-18).

## Implementado en
PR de publicación experimental, sin mergear hasta la confirmación de Pablo.
