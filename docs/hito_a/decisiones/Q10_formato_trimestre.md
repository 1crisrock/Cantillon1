# Q10 — Formato de trimestre

- **Estado:** aprobada
- **Fecha:** 2026-12-15
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-15, propuesta enviada a Pablo) · Pablo (2026-12-15, WhatsApp)

## Pregunta
¿Qué formato de trimestre se usa en contrato, API y UI?
Origen: `04_preguntas_abiertas.md` (Q10).

## Opciones consideradas
- (a) `2024-T1` en todos lados (como la especificación y el contrato).
- (b) `2024-Q1` en todos lados (como el código actual).
- (c) Uno interno y otro solo para mostrar, con una única conversión documentada.

## Decisión
Opción (a): `2024-T1` en contrato, API y UI. El código que hoy usa `2024-Q1` se adapta en C5 (tipos), C7 (API) y C9 (UI).
**No cubre:** los identificadores internos de fuentes externas (`indice_tiempo` del CSV), que se convierten al leerlos.

## Fundamento / evidencia
- La especificación y `spec/cuenta_referencia_2024T1.yaml` (`periodo: 2024-T1`) usan `T`.
- El código (ingester, `data_loader`, `audit_2024q1.py`) usa `Q`.
- El CSV 323.1 no usa ninguno: indexa por fecha (`indice_tiempo` = `2024-01-01`).

## Consecuencias
- Contrato: `periodo`.
- Código / commits: C5 (tipos), C7 (API), C9 (UI).
- Tests: los que fijan `reference_period` en formato `Q` se revisan al implementar.
- UI / rotulado: formato visible del período.

## Qué NO decide
El alcance temporal (Q9).

## Implementado en
—
