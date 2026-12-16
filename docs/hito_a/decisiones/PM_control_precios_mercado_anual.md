# PM — Base temporal del control `precios_mercado`

- **Estado:** aprobada
- **Fecha:** 2026-12-16
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-15, propuesta enviada a Pablo) · Pablo (2026-12-16, WhatsApp)

## Pregunta
El control `precios_mercado` (`PIB_PM = VAB_P + IPN`) comparaba VAB_P, que es **anual** (ficha VBP), con PIB_PM e IPN trimestrales anualizados (regla 5).
¿En qué base se controla?
Origen: PR #10 y #11 («para revisar»).

## Opciones consideradas
- (a) En totales anuales 2024: la columna «Total» 2024 del cuadro 12 para PIB_PM e IPN, contra VAB_P 2024.
- (b) Trimestre a trimestre, usando el VAB de la CGI en vez de VAB_P.

## Decisión
Opción (a): `precios_mercado` se controla en base **anual 2024**: PIB_PM_2024 = VAB_P_2024 + IPN_2024, con PIB_PM e IPN tomados de la columna
«Total» 2024 del cuadro 12 de `sh_oferta_demanda_09_26.xls`. Tolerancia: 1 millón de pesos (ficha TOL).
**No cubre:** otros años (Q9: las capas que dependen de decisiones siguen solo para 2024).

## Fundamento / evidencia
- La columna «Total» del cuadro 12 es el promedio de los cuatro trimestres anualizados, igual que el «Total» del Cuadro 4 de `sh_VBP_VAB`.
- 2024: PIB_PM 584 377 011,0; VAB_P 490 113 480,8; IPN 94 263 530,2 (millones de pesos). **PIB − (VAB_P + IPN) = 0,0.**

## Consecuencias
- Contrato: variables `PIB_PM_2024` e `IPN_2024` (componentes anuales); `controles.precios_mercado` en base anual.
- Código / commits: C6 (control).
- Tests: el control cierra con los datos congelados.

## Qué NO decide
La tolerancia (ficha TOL).

## Implementado en
—
