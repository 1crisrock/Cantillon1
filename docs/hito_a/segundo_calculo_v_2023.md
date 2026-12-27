# Segundo cálculo del capital variable 2023

Otro agente calculó v con las fichas aprobadas y los archivos del INDEC, sin ver el motor ni cifras previas (26-dic-2026). La tolerancia, 2 % en el
total, se fijó antes de conocer su resultado. **Los totales coinciden dentro de esa tolerancia.**

**Es una verificación interna, no una validación independiente:** los dos cálculos los hizo un modelo de IA y pueden compartir errores.

## Qué encontró
- **Un error en el primer cálculo:** contaba como producción las ocupaciones sin especificar (código 99). Corregido; el efecto fue mínimo.
- **Por rama las diferencias son mayores que en el total,** y en parte se compensan. Las más grandes están en agro, reparaciones, hoteles y restaurantes, y
  software, casi todas en los cuentapropistas. No se ajustó nada para acercar los resultados.

## Frases de las fichas que admiten dos lecturas (para la revisión humana)
| Ficha | Duda | Qué usa el motor |
|---|---|---|
| D2 | La proporción de producción, ¿es de salarios, de personas o de horas? **Es la que más mueve v.** | Salarios |
| D1b, D2b | «Cuentapropistas», ¿incluye a patrones y familiares sin salario, como la CGI? | Todos los no asalariados de la CGI |
| D2b | La proporción de los cuentapropistas, ¿es la propia o la de los asalariados de la rama? | La de los asalariados, con el punto 1 |
| D1b | ¿Primero el tope y después la proporción, o al revés? | Primero el tope |
| D2 | ¿Con qué dato se separan software de K y reparaciones de G? | Valor agregado del COU |
| D2 | La jardinería, ¿va con el agro (CIIU Rev. 3) o con servicios? | Queda afuera |
| D1a | El salario equivalente, ¿usa el salario medio de toda la rama o el del personal de producción? | El de toda la rama |

## Límites de los datos
- La EPH es urbana: en el agro es el dato más frágil. Pesca, minas y electricidad tienen muy pocos no asalariados en la muestra.
- Los ingresos son netos y declarados. No se calculó el error de muestreo.

Las cifras no se copian acá: no son un resultado publicable.
