# Q9 — Alcance temporal del motor

- **Estado:** aprobada
- **Fecha:** 2026-12-15
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-15, propuesta enviada a Pablo) · Pablo (2026-12-15, WhatsApp)

## Pregunta
¿El motor de la cuenta soporta solo 2024-T1 o cualquier trimestre de la fuente en la capa convencional?
Origen: `04_preguntas_abiertas.md` (Q9).

## Opciones consideradas
- (a) Solo 2024-T1 (piloto de la especificación).
- (b) Cualquier trimestre de la fuente congelada en la capa convencional; las capas que dependen de decisiones siguen solo para 2024-T1.
- (c) Un rango acotado y explícito (a definir).

## Decisión
Opción (b): el motor acepta cualquier trimestre de la fuente congelada (CSV 323.1, 2016-T1 → 2026-T2) en la capa convencional;
las capas que dependen de decisiones (D1a–D6, capa de producción) siguen solo para 2024-T1. Los trimestres de 2024 se rotulan
«provisorio» y los de 2025–2026 «preliminar», según el anexo del INDEC.
**No cubre:** ampliar las capas que dependen de decisiones a otros períodos; requiere una ficha nueva.

## Fundamento / evidencia
- La especificación v0.2 define el piloto 2024-T1.
- El CSV 323.1 trae 42 trimestres (2016-T1 → 2026-T2) con las cinco variables completas (`sesion1_borrador.md`).
- Estado de los datos según el anexo sep-2026: 2004–2023 definitivos, 2024 provisorios, 2025–2026 preliminares.
- La disponibilidad de horas y puestos por rama (Q4) puede no cubrir los mismos trimestres.

## Consecuencias
- Contrato: `periodo` (hoy fijo en `2024-T1`).
- Código / commits: C5, C6 (validaciones por período), C9 (selector de la UI acotado a lo que soporta el contrato).
- Tests: —
- UI / rotulado: si (b) o (c), cómo se rotulan los datos provisorios/preliminares.

## Qué NO decide
El formato del período (Q10).

## Implementado en
—
