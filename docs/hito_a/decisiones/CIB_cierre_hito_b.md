# CIB — Cierre del Hito B, con salvedad

- **Estado:** aprobada
- **Fecha:** 2026-12-28
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-28) · Pablo (2026-12-28, transmitido por Cristian)

## Pregunta
¿Se cierra el Hito B (primera cuenta de c, v y s, para 2023) con la revisión humana hecha hasta ahora, y con qué límites a la vista?

## Cómo está cada condición de cierre
| Condición | Estado |
|---|---|
| D1b, D2, D3, D5, D6 y E1 aprobadas, con ficha | Cumplida (también D2b, D4, D4b, D5b, O2a, PC, ST y LV) |
| El motor aplica las decisiones y pasa sus controles | Cumplida: `python/cuenta/marxista.py`, `tests/cuenta/nivel2_contabilidad/test_marxista_2023.py` |
| Cada decisión con su sensibilidad | **Parcial:** están las de D1b, D2, D4 y LV; faltan D3, D5 y D6 |
| Valores de referencia de c, v y s hechos por una persona (IMD-18) | **No cumplida:** hay una revisión parcial de v; c y s no tienen ninguna |

## Revisión humana de v
La hizo Cristian el 27 de diciembre de 2026, a mano:
- Confirmó las nueve reglas que dicen qué ocupaciones son personal de producción.
- Marcó 20 asalariados de la Encuesta de Hogares (industria y construcción) y **coincidió con el programa en 14**.
- Las seis diferencias: dos jefes, dos de almacenaje, uno de limpieza y un directivo. Cristian informó que fueron distracciones. En los seis casos el programa
  aplica la regla escrita.
- Completó la columna de cuentapropistas en un solo caso.

**Qué prueba:** que las reglas son las aprobadas, según uno de los dos responsables. **Qué no prueba:** que v esté bien calculado. No hubo una segunda ronda con casos
nuevos. Los datos copiados del INDEC y las cuentas los comprobó una inteligencia artificial, no una persona.

## Opciones consideradas
- (a) Cerrar con salvedad: se aceptan los límites y las cifras siguen como «experimental».
- (b) No cerrar hasta tener valores de referencia de c, v y s hechos por una persona.

## Decisión
**Opción (a):**
1. **Se acepta el Hito B con salvedad.** Se acepta que c y s no tienen revisión humana y que la de v es parcial.
2. **El rótulo «Experimental» se mantiene**, con el rango y los avisos de la ficha PUB. Para sacarlo sigue haciendo falta la verificación a mano (IMD-18, que queda abierta).
3. **Ocupaciones sin especificar (código 99):** quedan afuera del cálculo, como asalariados y como cuentapropistas. Hasta ahora no había una ficha que lo dijera.
4. **Servicios improductivos que compran las ramas productivas** (legales, publicidad, vigilancia): se dejan en c, como una simplificación conocida. Pasarlos a s
   requiere otra ficha.
5. **Sensibilidades de D3, D5 y D6:** no se piden para cerrar. El rango publicado no las incluye, y la app no puede decir que cubre todos los criterios.
6. **Columna de Maito en la tabla de ramas (IMD-14):** se da por cumplida con la ficha MT, que ya calcula 2023 con su método.

## Fundamento / evidencia
- El Hito A también se cerró con una salvedad escrita (fichas VAL y CIE).
- **En contra:** la condición de los valores de referencia era de este hito y no se cumple. Cerrarlo así puede hacer creer que la cuenta está verificada: por eso el
  punto 2 no se separa del punto 1.

## Consecuencias
- El contrato de 2023 cita esta ficha en los puntos 3 y 4, y la app informa que hubo una revisión humana parcial. Los resultados no cambian.
- Linear: se cierra IMD-14. IMD-18 sigue abierta y sale del Hito B.

## Qué NO decide
- La cuenta de 2024 y 2025 (ficha EST), que se propuso publicar después de la revisión humana de 2023.
- La tasa de ganancia de todo el país ni la serie desde 2016.

## Implementado en
`spec/cuenta_marxista_2023.yaml`, `lib/textos/cuenta2023.js`, `lib/textos/controles.js`, `lib/textos/estudiar.js`, `lib/chat/que_falta.js`.
