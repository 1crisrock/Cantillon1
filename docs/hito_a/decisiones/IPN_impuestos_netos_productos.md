# IPN — Fuente del PIB a precios de mercado y de los impuestos netos sobre los productos

- **Estado:** aprobada
- **Fecha:** 2026-12-15
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-15, propuesta enviada a Pablo) · Pablo (2026-12-15, WhatsApp)

## Pregunta
El contrato atribuía `PIB_PM` e `IPN` a la fuente `produccion`, pero `sh_VBP_VAB_09_26.xls` no los trae (C4). ¿De dónde salen y qué filas forman el IPN?
Origen: IMD-2 en Linear; C4 (`PENDIENTE` en `variables.PIB_PM.fuente` y `variables.IPN.fuente`).

## Opciones consideradas
- (a) `sh_oferta_demanda_09_26.xls`, cuadro 12: PIB_PM = fila «Producto Interno Bruto»; IPN = suma de las filas «Impuesto a los productos netos
  de subsidios», «IVA» e «Impuesto a los productos importados».
- (b) La misma fuente, pero IPN = solo la fila «Impuesto a los productos netos de subsidios» (sin IVA ni importaciones).
- (c) Dejar PIB_PM e IPN como `no_disponible` y desactivar el control `precios_mercado`.

## Decisión
Opción (a): PIB_PM y los componentes del IPN salen de `sh_oferta_demanda_09_26.xls`, cuadro 12 (misma edición que el CSV 323.1).
PIB_PM = fila «Producto Interno Bruto»; IPN = suma de «Impuesto a los productos netos de subsidios», «IVA» e «Impuesto a los productos importados».
**No cubre:** D3 (el lugar del IPN en la cuenta marxista).

## Fundamento / evidencia
- `sh_oferta_demanda_09_26.xls` (INDEC, informe de avance; descargado 15-dic-2026; SHA-256 `fbd4a5b6964cd49a1b5dd48c47b8af5bf3b238c4359503a55167806b8b74e55e`).
  Cuadro 12: PIB por categoría de tabulación, trimestral, millones de pesos corrientes, 2004 → 2026-T2.
- Su fila de VAB a precios básicos es **idéntica** al CSV 323.1 congelado en los 42 trimestres comunes: es la misma edición.
- Con (a), **PIB = VAB + IPN cierra exacto** en todas las columnas (diferencia relativa máxima 1e-16). Con (b) no cierra.
- 2024-T1: PIB_PM 431 840 977,8; IPN 73 375 758,4 (la especificación usaba 73,9 billones, de dic-2024); VAB 358 465 219,4 (millones de pesos).
- Los valores trimestrales están anualizados, como en el resto de las fuentes.

## Consecuencias
- Contrato: `fuentes.oferta_demanda` (nueva); `variables.PIB_PM.fuente` e `IPN.fuente`; `IPN` como derivada (`suma` de tres filas) u observada.
- Código / commits: `scripts/congelar_fuentes.py`; C6 (control `precios_mercado`).
- Tests: `test_c4_solo_quedan_pendientes_conocidos` y `test_contrato_real_solo_falla_por_pendientes_conocidos` se actualizan y citan esta ficha.
- UI / rotulado: ninguna.

## Qué NO decide
D3 (si el IPN forma parte de la plusvalía) ni la tolerancia del control (ficha TOL).

## Implementado en
—
