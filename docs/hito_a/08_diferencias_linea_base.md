# 08 — Diferencias con la línea base

Qué daba la app al empezar (auditoría del 22-oct-2026, [`01_auditoria.md`](01_auditoria.md)), qué da al cierre del Hito A (27-dic-2026) y qué
decisión explica cada cambio. Criterio 8 de aceptación.

## Los números que cambiaron, 2024-T1

| Magnitud | Al empezar | Ahora | Por qué |
|---|---|---|---|
| c | −3,2 en Backtesting y 203,2 en Marxian Accounts (billones) | no disponible | Salía como resto del valor agregado (H3, H17). c necesita insumos y desgaste (fichas VBP y D4) |
| v | 184,1 y 155,3 | no disponible | Era la remuneración más la mitad del ingreso mixto, o la remuneración sola. v necesita separar el trabajo productivo (D2) |
| s | 177,6 y 0 | no disponible | El 0 era un dato faltante (H1) |
| s/v, c/v, p′ | cocientes de lo anterior | no disponible | Sin c, v y s no hay cocientes. p′ necesita capital adelantado |
| Participación laboral ajustada | la mitad del ingreso mixto contaba como trabajo | 53,5 %, rama por rama | Ficha D1a. Las proporciones fijas quedan como comparación |
| Participación salarial | 43,3 % | 43,3 % | Sin cambios |
| Consumo intermedio | residuo o un cuadro de 2018 | 479,2 billones, anual 2024 | Ficha VBP: VBP − VAB |

Los valores de partida son los de la devolución de Pablo (`07_plan_feedback_pablo.md`, punto B1).

## Hallazgo por hallazgo

| Hallazgo | Qué pasaba | Cómo quedó | Decisión | Dónde |
|---|---|---|---|---|
| H1 | Un dato faltante se volvía 0 | Error con la variable y el trimestre | Regla 3 | C2 (`1122665`), PR #6 |
| H2 | Se sumaban trimestres anualizados | Promedio del período | Regla 5 | PR #15 y #69 |
| H3 | c como resto del valor agregado | Fórmula borrada; c no disponible | Ficha VBP; regla 4 | PR #2, #15 y #69 |
| H4 | La pantalla cambiaba de fuente según los datos | La fuente la elige quien mira | Cuenta única | PR #16 |
| H5 | Bastaba con el 70 % de los trimestres, sin mirar las variables | Se exigen las cinco variables | Regla 3 | C2 (`780b1b8`), PR #6 |
| H6 | Serie trimestral modelada mostrada como observada | Oculta y después borrada | Devolución de Pablo, objeción 4 | PR #15 y #69 |
| H7 | v y s con un reparto fijo 60/40 | Borrado | Regla 3 | PR #3 y #69 |
| H8 | Balances de reproducción sobre impuestos y gastos | Borrados; los esquemas figuran «no calculados» | Devolución de Pablo, objeción 1 | PR #3 y #69 |
| H9 | Un flujo desconocido caía en el grupo III | Error | Regla 3 | PR #69 |
| H10 | Errores ocultos | Quedan en `warnings` | Regla 3 | C2 (`6da5770`), PR #6 |
| H11 | Porcentajes guardados como pesos | Unidad por serie | Unidad declarada | C3 (`c48abf9`), PR #6 |
| H12 | Fecha de publicación inventada | Sin fecha si la fuente no la informa | Ficha Q3 | C3, PR #6 |
| H13 | Sin ramas, horas ni puestos | 17 ramas con horas y puestos | Fichas Q4 y MN2 | PR #7 y #11 |
| H14 | Datos nulos descartados sin aviso | Aviso por serie | Regla 3 | C3, PR #6 |
| H15 | Descarga en vivo, sin versión | Archivos congelados con SHA-256 | Regla 14; ficha Q3 | PR #7, #15 y #23 |
| H16 | Controles que siempre daban bien | Borrados; hay controles reales y cinco pruebas negativas | Prueba negativa 1 | PR #15 y #68 |
| H17 | c negativo con estado «ok» | No disponible | Regla 2 | PR #15 y #68 |
| H18, H23 | JSON inválido con `NaN` | Sin valor, y se rechaza el `NaN` | Robustez | C2 (`05b237f`), PR #6 |
| H19 | «Verificado» sin ningún control detrás | El estado viene del motor | Rotulado | PR #15, #22 y #40 |
| H20 | Flujos fiscales divididos por 1000 | Solo salen en la vista fiscal, sin escalar | Unidades | PR #69 |
| H21 | Balances pintados de verde | Tarjetas quitadas | Regla 2 | PR #3 |
| H22 | Parámetros validados en tres lugares | Una sola lista | Un solo contrato | PR #21 |
| H24 | «B ARS» y «T ARS» mezclados | Cuentas marxistas y Chequeos, en palabras y por idioma. La pestaña fiscal sigue con «T ARS» | Glosario | PR #40 |

## Dónde se calcula ahora
Había tres implementaciones de la cuenta. Queda una, `python/cuenta/`, que sale por `python/cuenta/convencional.py`. Cuentas marxistas, Chequeos
y `/api/python?app=cuenta` leen de ahí. La estimación de 2023 usa otro contrato y otro módulo (`marxista.py`), sin validar.

## Lo que no se corrigió
Nada de esto entra en la cuenta convencional.
- **Valores por defecto en 0** (contra la regla 3), en los indicadores de la EPH (`eph_processor.py`, `payloads.py`), el índice aproximado del
  ejército de reserva (`marxian_metrics.py`) y la pestaña fiscal y monetaria (`cantillon_metrics.py`, `data_loader.py`).
- **`DataSource._resolve`** pasa de la API a los datos guardados sin avisar. En producción no se usa la API.
- **Sin microdatos de la EPH** se muestra un índice aproximado. La pantalla lo rotula, pero el motor no deja aviso.
- **`cgi_imo`, `cgi_imo_totals` y `has_cgi_imo`** quedaron en `data_loader.py` sin uso en la app; los dos primeros descargarían del INDEC.
- La auditoría de la pestaña fiscal y monetaria sigue en IMD-40.
