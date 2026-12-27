# DR — Excedente que se queda cada rama

- **Estado:** aprobada
- **Fecha:** 2026-12-27
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-27, chat) · Pablo (2026-12-27, informada por Cristian)

## Pregunta
¿Se puede mostrar la cuenta de 2023 abierta por rama? ¿Con qué nombre, qué excedente y qué ramas?

## Decisión
1. **Nombre:** «Excedente que se queda cada rama», nunca «tasa de plusvalía por rama». Con la aclaración fija: no mide qué rama explota más.
2. **Qué se cuenta:** valor agregado a precios básicos menos v, por cada peso de v. Incluye los salarios improductivos de la rama (D5).
3. **Renta de la tierra:** no se separa. Se avisa en agro y en minas y petróleo.
4. **Agro:** se muestra como rango, sin un número único.
5. **Ramas:** las que tienen al menos 400 asalariados en la EPH 2023. Las demás van juntas en «otras». Comercio y finanzas no aparecen, y se explica por qué.

## Opciones descartadas
- Llamarlo «tasa de plusvalía por rama»: mezcla lo que cada rama produce con lo que recibe de otras.
- Contar solo lo que les queda a las empresas y a los cuentapropistas: usa otra definición que la cuenta total y sube las ramas con subsidios.
- Separar la renta con una estimación ajena: mezcla dos métodos (ver «En contra»).
- No mostrar el agro, o mostrarlo como las demás.

## Fundamento / evidencia
- Los precios trasladan plusvalía entre ramas: el excedente de una rama no es la plusvalía que produce.
- La EPH es urbana: en el agro, la proporción de personal de producción no se puede medir bien. El rango supone entre 45 % y 85 % de la masa salarial. **Es un
  supuesto para mostrar la duda, no una estimación.**
- El corte de 400 casos es un **criterio propio**.
- **En contra:** la renta agraria se puede estimar. Caligaris, Fitzsimons, Guevara y Starosta (2025) lo hacen para 1993-2024 con el método de Iñigo Carrera.

## Consecuencias
- `python/cuenta/publicacion.py` agrega `ramas`; el contrato de 2023, la sección `excedente_por_rama`.
- No es comparable con la tasa total: no resta la depreciación ni suma el comercio, los impuestos a los productos y los pagos a finanzas y alquileres.
- Vale el rótulo y las condiciones de la ficha PUB.

## Qué NO decide
- La tasa de ganancia por rama: falta el stock de maquinaria por rama, los inventarios y la rotación.
- Mostrar resultados con otros métodos.

## Implementado en
`python/cuenta/publicacion.py`, `components/Cuenta2023.jsx`.
