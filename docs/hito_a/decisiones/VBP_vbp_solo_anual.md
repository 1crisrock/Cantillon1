# VBP — VBP solo anual frente al VAB trimestral

- **Estado:** aprobada
- **Fecha:** 2026-12-14
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-14, sesión de trabajo) · Pablo (2026-12-14, WhatsApp)

## Pregunta
El VBP solo se publica anual; no hay VBP de 2024-T1. ¿Cómo se trata la capa de producción (VBP, CI = VBP − VAB_P) en la cuenta 2024-T1?
Origen: `sesion1_borrador.md` (Q6, hallazgo 2); regla 5 de `AGENTS.md`.

## Opciones consideradas
- (a) La capa de producción (VBP, CI) se hace en base **anual 2024** y se rotula como tal.
- (b) Se busca otra fuente con VBP trimestral.
- (c) VBP y CI quedan `no_disponible` para 2024-T1.

## Decisión
Opción (a): VBP y CI se calculan en base **anual 2024**, con VBP y VAB_P anuales de la misma edición de `sh_VBP_VAB_09_26.xls`,
y se muestran rotulados «base anual 2024» junto a la cuenta 2024-T1, sin interpolar ni trimestralizar.
**No cubre:** otros años (depende de Q9) ni una fuente de VBP trimestral; cualquiera de los dos requiere una ficha nueva que reemplace a esta.

## Fundamento / evidencia
- `sh_VBP_VAB_09_26.xls`: Cuadros 1–2 (VBP) son **anuales**, 2004–2025; Cuadros 3–4 (VAB) son trimestrales hasta 2026-T2.
- Los valores trimestrales están **anualizados**: el «Total» 2024 del Cuadro 4 (490,1 billones) es el promedio de los cuatro trimestres, no la suma.
  Si se usa ese total como VAB anual, se toma el promedio, no la suma de trimestres.
- Combinar un VBP anual con un VAB trimestral está prohibido por la regla 5; (a) la cumple porque ambos términos de CI son anuales.
- Mismo criterio que «Del excedente al atesoramiento» (@cris, 25-oct-2026, §6.5): no interpolar y mostrar en frecuencia anual.
- (b) no tiene fuente identificada; (c) deja sin resolver el problema 2 de ese documento (c tomado como residuo del VAB).
- En el contrato, CI depende de `entre_fuentes` (VAB_P = VAB, misma versión) y alimenta `capital_constante_consumido`.

## Consecuencias
- Contrato: `variables.VBP`, `VAB_P`, `CI` → temporalidad `anual`, período `2024`, ámbito total por rama; `fuentes.produccion` = `sh_VBP_VAB_09_26.xls` (con SHA-256).
- Código / commits: C4 (congelar Cuadros 1–4), C6 (cálculo de CI anual).
- Tests: pruebas negativas de mezcla de temporalidades (VBP anual − VAB trimestral debe fallar).
- UI / rotulado: rótulo «base anual 2024» en VBP, CI y todo indicador que los use.

## Qué NO decide
D4 (consumo de capital fijo) ni D5; tampoco el uso de CI en la capa marxista (si c incluye o no el consumo de capital fijo).

## Implementado en
Cantillon1 `main`: PR #2, merge `589df67` (2026-12-14). Archivo congelado `data/congelado/sh_VBP_VAB_09_26.xls`, SHA-256 `6c9677e2…a2a396`; `python/produccion.py`, `marxian_metrics.bloque_anual_cgi`.
