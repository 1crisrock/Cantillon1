# TOL — Tolerancias de los controles `entre_fuentes` y `precios_mercado`

- **Estado:** aprobada
- **Fecha:** 2026-12-15
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-15, propuesta enviada a Pablo) · Pablo (2026-12-15, WhatsApp)

## Pregunta
El contrato deja en `PENDIENTE` la tolerancia de dos controles. Las tolerancias no son delegables (AGENTS.md). ¿Qué valor llevan?
Origen: C4; `spec/cuenta_referencia_2024T1.yaml` (`controles`).

## Opciones consideradas
- (a) Absoluta de **1 millón de pesos** en ambos controles (equivale a redondeo a la unidad de la fuente).
- (b) Relativa de 0,01 %, igual que `carga_cgi`.
- (c) Exactitud: diferencia 0.

## Decisión
Opción (a): tolerancia absoluta de 1 millón de pesos en `entre_fuentes` y en `precios_mercado`.
**No cubre:** la tolerancia de `carga_cgi` (sigue 0,01 % relativa, «a confirmar») ni las tolerancias contra los valores de referencia.

## Fundamento / evidencia
- `entre_fuentes` (VAB_P del xls de producción = VAB de la CGI): hoy la diferencia es **0** en los 42 trimestres y en el total anual 2024.
- `precios_mercado` (PIB_PM = VAB_P + IPN, si se aprueba IPN opción a): diferencia relativa máxima **1e-16**.
- (c) es frágil: una revisión del INDEC con otro redondeo bloquearía CI sin cambio económico. (a) detecta cualquier diferencia económica y
  tolera solo redondeo.
- `carga_cgi` ya usa 0,01 % relativa (heredado de `audit_2024q1.py`, «a confirmar»).

## Consecuencias
- Contrato: `controles.entre_fuentes.tolerancia.valor`, `controles.precios_mercado.tolerancia.valor` (y confirma `carga_cgi`).
- Código / commits: C6 (controles).
- Tests: los dos de «pendientes conocidos» se actualizan; con IPN y TOL aprobadas, **el contrato queda sin PENDIENTE y el motor puede arrancar**.

## Qué NO decide
Las tolerancias contra los valores de referencia de Pablo (C6, nivel 3).

## Implementado en
—
