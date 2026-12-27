# LV — Siete lecturas para calcular v en 2023

- **Estado:** aprobada
- **Fecha:** 2026-12-26
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-26, chat) · Pablo (2026-12-26, informada por Cristian)

## Pregunta
El segundo cálculo de v encontró siete frases de las fichas que se pueden leer de dos maneras (`docs/hito_a/segundo_calculo_v_2023.md`). ¿Cuál rige?

## Opciones consideradas y decisión
| N.º | Ficha | Duda | Decisión | Se descartó |
|---|---|---|---|---|
| 1 | D2 | ¿Proporción de producción de salarios, personas u horas? | **Salarios** | Personas u horas |
| 2 | D1b | ¿«Cuentapropistas» incluye patrones y familiares sin sueldo? | **Sí, como el INDEC;** la versión sin patrones ni familiares, como sensibilidad a la vista | Solo quienes trabajan por su cuenta |
| 3 | D2b | ¿Qué proporción de producción se les aplica? | **La de los asalariados de su rama,** con el punto 1 de D2 | La propia |
| 4 | D1b | ¿Primero el tope o la proporción? | **Primero el tope** | Primero la proporción |
| 5 | D1a | ¿Con qué salario se calcula el equivalente? | **El promedio de toda la rama** | El del personal de producción |
| 6 | D2 | ¿Con qué dato se separan software y reparaciones? | **El valor agregado del COU** | Los salarios de la EPH |
| 7 | D2 | ¿Los jardineros cuentan para estimar el agro? | **No** | Sí |

## Fundamento / evidencia
- **1:** se reparte una masa de salarios. S&T toman como capital variable la remuneración de los trabajadores de producción (pp. 108-113).
- **2:** el INDEC publica juntos el ingreso y las horas de los tres grupos. No hay acuerdo en la literatura argentina: Kennedy (2014, p. 168) trata también el
  ingreso de los patrones como ingreso del trabajo; Maito (2013, pp. 134-135) deja el ingreso mixto en las ganancias. **Páginas por cotejar.**
- **3:** en minas y pesca la EPH tiene menos de 20 no asalariados.
- **4:** el tope de D1a compara el trabajo entero con el ingreso entero.
- **5:** la proporción de salarios ya descuenta que el personal de producción gana menos: usar además su salario lo descontaría dos veces.
- **6:** los dos caminos dan casi lo mismo.
- **7:** la EPH es urbana. Los salarios de jardinería ya están en el agro; solo se excluyen al estimar su proporción de producción.
- **En contra:** la 1 es la que más mueve v, y la 2 es la más discutible, porque el ingreso de un patrón se parece más a una ganancia.
- Las siete coinciden con lo que ya hacía el motor. Las propuso quien lo programó.

## Consecuencias
- Motor: sin cambios en la base. Falta agregar la sensibilidad de la duda 2.
- `spec/cuenta_marxista_2023.yaml`: las convenciones de software, reparaciones y EPH pasan a estar aprobadas por esta ficha.

## Qué NO decide
- Si se publican c, v y s: ficha PUB.
- El error de muestreo de la EPH, sin medir.

## Implementado en
`python/cuenta/marxista.py` y `scripts/personal_produccion_2023.py` (PR #55); la sensibilidad de la duda 2, pendiente.
