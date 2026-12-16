# NC — Celdas «no corresponde» (///)

- **Estado:** aprobada
- **Fecha:** 2026-12-16
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-15, propuesta enviada a Pablo) · Pablo (2026-12-16, WhatsApp)

## Pregunta
El INDEC marca con «///» los datos que no corresponden (p. ej. ingreso mixto y excedente de la administración pública); el CSV 323.1
publica esas celdas como 0. ¿Cómo las trata el motor?
Origen: PR #11 («para decidir antes de C6»); regla 2 de AGENTS.md.

## Opciones consideradas
- (a) Cero estructural: valor 0 con estado `ok` y la marca `no_corresponde` en la traza.
- (b) `no_disponible`.

## Decisión
Opción (a): una celda «///» de una fuente congelada es un **cero estructural** (`ok`, monto 0) y lleva la marca `no_corresponde` en la traza.
Solo aplica a celdas que la fuente marca explícitamente con «///»; un dato vacío o faltante sigue siendo `no_disponible`.
**No cubre:** los ceros del CSV 323.1 que no tengan «///» en `serie_cgi_10_26.xls` (se tratan como dato observado).

## Fundamento / evidencia
- No es un 0 inventado (regla 2): la fuente oficial declara que la categoría no existe para esa rama (p. ej. no hay ingreso mixto en la rama L).
- Con (b), todo total que sume ramas (IMB, EBE, PNA, HNA…) quedaría `no_disponible`, porque L y P tienen «///» en varias variables.
- Celdas «///» en `serie_cgi_10_26.xls`: L y P en IBM, EEB, Puestos NA y Horas NA; L en Puestos ANR y Horas ANR; enseñanza y salud públicas en
  varias hojas; «Sin distribuir» en VAB, RTA e IBM (PR #11).

## Consecuencias
- Contrato: `no_corresponde: {marca: "///", tratamiento: cero_estructural}`.
- Código / commits: `python/cuenta/tipos.py` (marca `NO_CORRESPONDE` y fábrica `cero_estructural`); C6 (lectura).
- Tests: el cero estructural es `ok` con la marca; un vacío sigue fallando.

## Qué NO decide
Si esas ramas producen o no plusvalía (D2/D5).

## Implementado en
—
