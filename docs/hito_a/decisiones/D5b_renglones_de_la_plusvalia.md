# D5b — Renglones de la apertura de la plusvalía

- **Estado:** aprobada
- **Fecha:** 2026-12-26
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-26, chat) · Pablo (2026-12-26, informada por Cristian)

## Pregunta
D5 aprobó mostrar la plusvalía abierta en ganancias, salarios improductivos e impuestos. Con tres renglones la suma no cierra. ¿Cuáles se muestran?

## Opciones consideradas
- Los tres renglones de D5, o siete que suman toda la plusvalía.
- Llamar «ganancia» al primer renglón, o «excedente de las empresas».
- Cuentapropistas del comercio: dentro de otro renglón, afuera de la plusvalía o en renglón propio.

## Decisión
1. **Siete renglones, sin residuo.** Precisa la apertura de D5; el criterio de D5 no cambia.

| Renglón | Qué incluye |
|---|---|
| Excedente de las empresas | EBE de las ramas productivas y del comercio, menos la depreciación productiva (D4) |
| Impuestos netos de subsidios | A los productos (O2a) y otros a la producción (D3) |
| Salarios improductivos | Comercio, y personal que no es de producción en las ramas productivas (D2, D2b) |
| Insumos del comercio | Consumo intermedio del comercio |
| Cuentapropistas del comercio | Todo su ingreso mixto |
| Pagos a finanzas y alquileres | Lo que las ramas productivas pagan por comisiones, seguros, alquileres y licencias |
| Cuentapropistas de ramas productivas | Ingreso mixto que excede el salario equivalente (D1b) |

2. El primer renglón se llama **«excedente de las empresas»**, no «ganancia».
3. Los **cuentapropistas del comercio** quedan dentro de la plusvalía, en renglón propio.

## Fundamento / evidencia
- S&T suman ganancias, impuestos indirectos, regalías (renta e intereses), y salarios e insumos del comercio (p. 76). Los renglones **siguen esa lista**
  y agregan a los cuentapropistas.
- El EBE se mide antes de pagar intereses, renta de la tierra e impuesto a las ganancias: no es la ganancia que le queda a la empresa.
- El punto 3 es un **criterio propio**: en las notas del proyecto no hay una página de S&T sobre este caso. El renglón propio permite leer la plusvalía
  con ellos y sin ellos.

## Consecuencias
- Contrato y código: sin cambios todavía. Hito B.
- Los salarios de finanzas e inmobiliarias **no** van en «salarios improductivos»: se pagan, en parte, con el renglón de finanzas y alquileres.
- Tests a agregar: falla si los renglones no suman la plusvalía y falla si se duplican los salarios de finanzas o inmobiliarias.
- UI: el primer renglón lleva la aclaración de qué contiene.

## Qué NO decide
- Cómo separar intereses y renta de la tierra dentro del excedente.
- Los derechos de importación: van aparte (O2a).

## Implementado en
—
