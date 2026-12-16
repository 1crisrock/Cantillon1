# EF — Base temporal del control `entre_fuentes`

- **Estado:** aprobada
- **Fecha:** 2026-12-16
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-16, propuesta enviada a Pablo) · Pablo (2026-12-16, WhatsApp)

## Pregunta
El control `entre_fuentes` (VAB_P = VAB), que habilita CI = VBP − VAB_P, comparaba VAB_P, que es **anual** (ficha VBP), con el VAB de la CGI,
que es trimestral anualizado (regla 5). ¿En qué base se controla?
Origen: PR #12 (mismo problema que la ficha PM).

## Opciones consideradas
- (a) Base anual 2024: VAB_P 2024 = promedio de los cuatro trimestres 2024 del VAB de la CGI.
- (b) Trimestre a trimestre, con el VAB trimestral del Cuadro 4 de `sh_VBP_VAB_09_26.xls`.

## Decisión
Opción (a): `entre_fuentes` se controla en base **anual 2024**: VAB_P 2024 = promedio de los cuatro trimestres 2024 del VAB del CSV 323.1.
Tolerancia: 1 millón de pesos (ficha TOL). Si falla, CI queda `bloqueado`.
**No cubre:** otros años (Q9).

## Fundamento / evidencia
- Los valores trimestrales están anualizados; el promedio de los cuatro trimestres es el valor anual, igual que el «Total» del Cuadro 4 (Q6).
- 2024: VAB_P 490 113 480,8 = promedio CGI 490 113 480,8 (millones de pesos); diferencia 0.
- Es el mismo criterio que ya usa la app (PR #2, `bloque_anual_cgi`) y que la ficha PM aplica a `precios_mercado`.

## Consecuencias
- Contrato: `controles.entre_fuentes` con `base: anual_2024` y la agregación del VAB de la CGI declarada.
- Código / commits: C6 (control).
- Tests: el control cierra con los datos congelados.

## Qué NO decide
La tolerancia (ficha TOL).

## Implementado en
—
