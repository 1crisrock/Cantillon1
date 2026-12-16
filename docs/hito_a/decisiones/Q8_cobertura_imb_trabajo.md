# Q8 — Casos límite y cobertura de `IMB_trabajo`

- **Estado:** pendiente
- **Fecha:** —
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** —

## Pregunta
Si una rama tiene IMB negativo u horas asalariadas nulas, su `IMB_trabajo` queda `pendiente` (nunca 0). ¿Qué pasa entonces con el total?
Origen: `04_preguntas_abiertas.md` (Q8); contrato (`IMB_trabajo.casos_limite: pendiente_de_regla_o_cobertura`).

## Opciones consideradas
- (a) Si alguna rama queda `pendiente`, el total y la participación laboral ajustada quedan `pendiente`, con la lista de ramas.
- (b) El total sale `parcial` con su porcentaje de cobertura (participación del VAB de las ramas calculadas), y `no_disponible` si la cobertura
  es menor que un umbral (p. ej. 95 %).

## Decisión
<sin decidir>

## Fundamento / evidencia
- En los 42 trimestres de `serie_cgi_10_26.xls` **no hay ningún caso límite**: ninguna rama con IMB < 0 ni con horas asalariadas nulas y no
  asalariadas positivas. La regla es defensiva.
- (a) es más simple y no introduce un umbral; (b) evita que una rama chica bloquee el total si aparece en una revisión futura.

## Consecuencias
- Contrato: regla de agregación de `IMB_trabajo`.
- Código / commits: C6.
- Tests: contrato roto con una rama de IMB negativo (debe propagarse según la opción).

## Qué NO decide
D1a.

## Implementado en
—
