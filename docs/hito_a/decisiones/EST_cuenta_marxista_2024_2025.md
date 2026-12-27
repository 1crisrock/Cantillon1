# EST — La cuenta marxista de 2024 y 2025, estimada

- **Estado:** propuesta
- **Fecha:** 2026-12-27
- **Decidieron:** —
- **Aprobación registrada:** —

## Pregunta
El cuadro de oferta y utilización (COU) más reciente es el de 2023. ¿Se calculan c, v y s de 2024 y 2025 antes de que salga el de cada año?
¿Cómo se estima lo que falta, con qué margen y cuándo se publica?

## Qué hay para cada año
| Insumo | 2024 | 2025 |
|---|---|---|
| Ingreso, horas y puestos por rama (`serie_cgi_10_26.xls`) | sí | sí |
| Producción y valor agregado por rama (`sh_VBP_VAB_09_26.xls`) | sí, provisorio | sí, preliminar |
| Impuestos e inversión (`sh_oferta_demanda_09_26.xls`) | sí | sí |
| Stock de capital (`productividad_stock_capital_10_26.pdf`) | sí, provisorio | sí, preliminar; la apertura de edificios por rama es de 2024 |
| Encuesta Permanente de Hogares, cuatro trimestres | publicada, sin congelar | publicada, sin congelar |
| COU | el INDEC lo anuncia para el 22-jun-2027 | sin fecha; por el ritmo actual, mediados de 2028 |

2026 no entra: la cuenta es anual y el año no está completo.

## Decisiones que se proponen
**1. Cómo se estima.** Dentro de cada letra se mantienen las proporciones del COU 2023:
- el valor agregado de cada rama del COU se mueve con el valor agregado de su letra;
- el consumo intermedio, incluidos los pagos a finanzas y alquileres, se mueve con el consumo intermedio de su letra;
- la producción es la suma de los dos.

Todo lo demás usa el dato del propio año. No cambia ninguna regla de 2023 (fichas D1 a D6 y LV).

**2. Qué margen lleva.** Se rehace cada año que tiene COU (2020 a 2023) con las proporciones de los COU anteriores y se compara con el suyo propio. El margen es
la mayor diferencia encontrada en la tasa de plusvalía, redondeada hacia arriba a la decena de puntos. Es uno solo para los dos años.

**3. Cuándo se publica.** Opciones:
- (a) Se prepara el motor ahora. Se publica dentro de «Experimental», rotulado «estimado» y solo como rango, después de la revisión humana de 2023 (IMD-18).
- (b) Se prepara ahora y cada año se publica recién con su COU.
- (c) No se hace nada hasta tener el COU.

**Se propone (a).** Con (b), 2025 esperaría hasta 2028.

**4. Qué se puede afirmar.** Una suba o una baja entre dos años se afirma solo si la diferencia supera el **doble** del margen. Si no, la app dice que la
diferencia no alcanza para saberlo.

**5. Cuando sale el COU de un año,** el cálculo definitivo reemplaza a la estimación y se informa cuánto se había errado.

## Fundamento / evidencia
- La ficha PC ya prevé 2024 con proporciones del COU 2023, rotulado como estimado. Esta ficha define cómo y agrega 2025.
- Los COU 2019 a 2023 tienen las mismas columnas, así que se pueden comparar rama por rama.
- Prueba exploratoria del 27-dic-2026, fuera del repo: 2024 y 2025 corren enteros y pasan los controles del motor.
- **En contra:** el margen sale de pocas pruebas y no es un intervalo estadístico. Deja fijo el personal de producción de 2023, así que no mide el error de la
  Encuesta de Hogares, que tiene pocos casos en pesca, minería y reparación. Tampoco mide las revisiones de los datos provisorios. En 2025 las proporciones quedan
  dos años atrás. Que los controles pasen muestra que la cuenta cierra, no que la estimación sea exacta.

## Consecuencias
- Congelar los COU 2019 a 2022 y las ocho bases de la EPH de 2024 y 2025, con SHA-256.
- Un contrato por año en `spec/`, y el personal de producción de cada año con el mismo programa de 2023.
- Un test que rehace los años con COU y verifica el margen.
- Revisión manual del contrato y de `python/cuenta/`.

## Qué NO decide
- La tasa de ganancia de la industria de 2024 y 2025 (ficha TG), los otros métodos (MT) ni el excedente por rama (DR).
- Una serie hacia atrás (IMD-20) ni 2026.
- La cuenta convencional, que ya llega a 2026-T2 y no cambia.

## Fuentes
- INDEC, calendario de difusión, primer semestre de 2027: https://www.indec.gob.ar/ftp/cuadros/publicaciones/calendario_1sem2027.pdf
- INDEC, bases de microdatos de la EPH: https://www.indec.gob.ar/Institucional/Indec/BasesDeDatos

## Implementado en
—
