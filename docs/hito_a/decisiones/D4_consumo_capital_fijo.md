# D4 — Consumo de capital fijo

- **Estado:** aprobada
- **Fecha:** 2026-12-23
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Pablo (2026-12-23, medio sin registrar) · Cristian (2026-12-23)

## Pregunta
¿Cómo entra la depreciación en la cuenta marxista? Origen: `00_contexto.md` (D4, estaba «diferida»); objeción O2c; IMD-23 en Linear.
Ficha completa (documento interno): https://claude.ai/artifact/WLSJjRGHaiN4z2ydvjkbNo

## Opciones consideradas
- (a) Cuenta bruta: la depreciación queda dentro del EBE y del IMB (opción base de la especificación v0.2).
- (b) Restar solo la depreciación de las ramas productivas.
- (c) Restar la de todas las empresas.
- (d) Restar la de toda la economía, con vivienda y gobierno.

## Decisión
Opción (b), como S&T: C* = insumos + depreciación productiva (pp. 95 y 283), y la plusvalía queda **neta** de ella.

1. **Alcance:** se resta solo la depreciación de las ramas productivas (ficha D2).
2. **Método:** se deduce de la inversión y el stock del INDEC. Para los años sin dato, tasa promedio aplicada al último stock disponible.
3. **Maquinaria sin apertura por rama:** se reparte según el valor agregado y se muestra el rango hasta asignarla toda a las ramas productivas.
4. **Valuación:** costo de reposición corriente (S&T, p. 122).

## Fundamento / evidencia
- **Se resta una sola vez:** si la depreciación entra en c, no puede quedar también en s. El EBE del INDEC es bruto y la contiene.
- La depreciación del comercio y las finanzas se paga con plusvalía. Vivienda y gobierno no son capital productivo.
- Cálculo: inversión del año menos variación del stock, a precios de 2004, llevada a precios corrientes con el precio de la inversión de cada
  tipo de activo.
- Reparto del resto de los activos: edificios privados según la rama que los usa (apertura por letra de 2024); infraestructura de empresas,
  toda productiva; maquinaria agropecuaria, toda al agro. El reparto de la maquinaria por valor agregado se hace sin contar vivienda.
- Sesgo probable: repartir por valor agregado quizá subestime a las ramas productivas. Por eso se muestra el rango.
- Límites: la depreciación deducida recoge también retiros y ajustes del stock; el software y otros intangibles no están en el stock
  publicado; 2024 es provisorio y 2025, preliminar.
- Fuentes: INDEC, stock de capital 2004-2025 (`productividad_stock_capital_10_26.pdf`, cuadros 9 y 10) y oferta y demanda globales
  (`sh_oferta_demanda_12_26.xls`, cuadros 6 y 14). **Todavía no están congeladas en `data/congelado/`.**
- Las cifras exploratorias están en el documento interno; no se copian acá porque este repositorio es público.

## Consecuencias
- Contrato: `decisiones.D4` sigue `diferida, base: bruto` hasta implementarla; requiere revisión manual (AGENTS.md).
- Código / commits: Hito B y CT 4. **No entra en C6** ni bloquea el Hito A. Antes hay que congelar las dos fuentes.
- Tests: prueba negativa N4 (c incluye la depreciación mientras s conserva el excedente bruto que la contiene).
- UI / rotulado: el EBE sigue rotulado como bruto; no equivale a s.

## Qué NO decide
- La parte de la depreciación contenida en el ingreso mixto (IMB): la especificación pide un ajuste simétrico y la ficha aprobada no lo trata.
- El stock de capital y la tasa de ganancia (CT 4, IMD-24).

## Aclaraciones
- 2026-12-26 (no cambia el criterio): el stock ya está congelado. La edición de diciembre de oferta y demanda (`sh_oferta_demanda_12_26.xls`) coincide con
  la de septiembre, ya congelada, en todos los años hasta 2025: solo cambian datos de 2026. Para 2023 y 2024 se usa la congelada.

## Implementado en
—
