# VBP — VBP solo anual frente al VAB trimestral

- **Estado:** pendiente
- **Fecha:** —
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** —

## Pregunta
El VBP solo se publica anual; no hay VBP de 2024-T1. ¿Cómo se trata la capa de producción (VBP, CI = VBP − VAB_P) en la cuenta 2024-T1?
Origen: `sesion1_borrador.md` (Q6, hallazgo 2); regla 5 de `AGENTS.md`.

## Opciones consideradas
- (a) La capa de producción (VBP, CI) se hace en base **anual 2024** y se rotula como tal.
- (b) Se busca otra fuente con VBP trimestral.
- (c) VBP y CI quedan `no_disponible` para 2024-T1.

## Decisión
<sin decidir>

## Fundamento / evidencia
- `sh_VBP_VAB_09_26.xls`: Cuadros 1–2 (VBP) son **anuales**, 2004–2025; Cuadros 3–4 (VAB) son trimestrales hasta 2026-T2.
- Los valores trimestrales están **anualizados**: el «Total» 2024 del Cuadro 4 (490,1 billones) es el promedio de los cuatro trimestres, no la suma.
- Combinar un VBP anual con un VAB trimestral está prohibido por la regla 5.
- En el contrato, CI depende de `entre_fuentes` (VAB_P = VAB, misma versión) y alimenta `capital_constante_consumido`.

## Consecuencias
- Contrato: `variables.VBP`, `VAB_P`, `CI` (temporalidad, ámbito, estado), `fuentes.produccion`.
- Código / commits: C4 (qué cuadros se congelan), C6 (cálculo de CI).
- Tests: pruebas negativas de mezcla de temporalidades.
- UI / rotulado: si (a), el rótulo de base anual.

## Qué NO decide
D4 (consumo de capital fijo) ni D5; tampoco el uso de CI en la capa marxista.

## Implementado en
—
