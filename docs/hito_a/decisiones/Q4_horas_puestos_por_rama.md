# Q4 — Horas y puestos de trabajo por rama

- **Estado:** aprobada
- **Fecha:** 2026-12-15
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-15, propuesta enviada a Pablo) · Pablo (2026-12-15, WhatsApp)

## Pregunta
¿De dónde salen las horas (HA/HNA) y los puestos (PA/PNA) por rama que necesita D1a? El 15-dic-2026 se registró Q4 como «sin datos»,
pero ese mismo día apareció una fuente oficial que los trae.
Origen: `04_preguntas_abiertas.md` (Q4); IMD-6 en Linear.

## Opciones consideradas
- (a) Congelar `serie_cgi_10_26.xls` y tomar de ahí **HA, HNA, PA y PNA, y también RTA e IMB para D1a** (mismo archivo, misma versión);
  la capa convencional sigue saliendo del CSV 323.1 (ficha Q3), con un control de igualdad exacta entre ambos archivos.
- (b) Congelar `serie_cgi_10_26.xls` y usarlo como **fuente única** de la capa convencional y del insumo de mano de obra
  (requiere además una ficha que reemplace a Q3).
- (c) Mantener «sin datos»: D1a sigue bloqueada.

## Decisión
Opción (a): se congela `serie_cgi_10_26.xls` y de ahí salen HA (= horas de asalariados registrados + no registrados),
HNA (= horas de no asalariados), PA (= puestos de asalariados registrados + no registrados) y PNA (= puestos de no asalariados), y también RTA e IMB
para D1a, todo del mismo archivo. La capa convencional sigue en el CSV 323.1 (ficha Q3), con un control de igualdad entre ambos.
Las horas se declaran en `miles_horas` (unidad de la fuente), sin conversión.
**No cubre:** qué hacer con IMB negativo u horas nulas (Q8).

## Fundamento / evidencia
- `serie_cgi_10_26.xls` (INDEC, Dirección Nacional de Cuentas Nacionales; descargado 15-dic-2026; SHA-256 `9fa0765c3f3b7e8ff3c87c06eff28ed5900a6e1286b84990cefe2eb9172cf30a`,
  el mismo candidato que figuraba en IMD-3). Hojas por rama y trimestre, 2016-T1 → 2026-T2:
  - `Horas AR`, `Horas ANR`, `Horas NA`: horas trabajadas por asalariados registrados, no registrados y no asalariados, **en miles, anualizadas**.
  - `Puestos AR`, `Puestos ANR`, `Puestos NA`: puestos de trabajo, **en miles**.
  - `VAB_pb`, `RTA`, `IBM`, `T-S`, `EEB`: **idénticos** al CSV 323.1 congelado en los 42 trimestres (diferencia relativa máxima 0).
- Correspondencia propuesta: HA = Horas AR + Horas ANR; HNA = Horas NA; PA = Puestos AR + Puestos ANR; PNA = Puestos NA.
- Unidades: el contrato declara HA/HNA en `millones_horas`; la fuente está en **miles** de horas. Se propone declarar `miles_horas`
  en el contrato en vez de convertir.
- Por qué (a) y no mezclar archivos: las operaciones de C5 exigen la misma versión de fuente; `salario_equivalente_hora` con RTA del CSV
  y horas del xls falla a propósito aunque los valores coincidan.
- 2024-T1, total de horas: 33 385 112 miles anualizadas.

## Consecuencias
- Contrato: `fuentes.insumo_mano_obra` (nueva); `variables.PA/PNA/HA/HNA` con fuente y unidad; RTA e IMB «para D1a» desde la misma fuente;
  control nuevo de igualdad CSV = xls en las cinco variables.
- Código / commits: `scripts/congelar_fuentes.py` (fuente nueva), C6 (lectura y D1a).
- Tests: `test_c4_horas_y_puestos_no_disponibles_por_q4` se invierte y cita esta ficha.
- UI / rotulado: ninguna directa.

## Qué NO decide
D1a en sí (sigue «propuesta»), las aperturas M/N (ficha MN2) ni qué hacer con IMB negativo u horas nulas (Q8).

## Implementado en
—
