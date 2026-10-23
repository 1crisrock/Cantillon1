# Decisiones del Hito A

Una ficha por decisión (formato: `_plantilla.md`). Las toman **Pablo y Cristian**; los agentes solo transcriben
las notas de las sesiones y marcan lo ambiguo, nunca completan una decisión (reglas 6 y 7 de `AGENTS.md`).

## Reglas
1. Una ficha **aprobada no se edita**: si se cambia de criterio, se crea una ficha nueva que dice «reemplaza a <ID>»
   y la vieja pasa a `reemplazada por <ID>`.
2. Todo test que se invierta y todo `PENDIENTE` del contrato que se complete **cita el ID** de su ficha.
3. Al aprobar una ficha, en el mismo commit: se actualiza esta tabla, `04_preguntas_abiertas.md` (pregunta → resuelta, link)
   y `ESTADO.md`.
4. Si la decisión modifica la especificación v0.2 (Google Doc, fuente de verdad), se refleja también allí.

## Índice

Estado: **pendiente** (sin decidir) · **propuesta** (hay opción base, falta aprobar) · **aprobada** · **reemplazada**.

### Operativas (sesión 1; desbloquean C4)
| ID | Tema | Estado | Ficha | Origen / insumos |
|---|---|---|---|---|
| Q3 | Fuente de la capa convencional (CSV 323.1, anexo, publicación INDEC) | pendiente | [Q3](Q3_fuente_capa_convencional.md) | `04_preguntas_abiertas.md`; `sesion1_borrador.md` |
| Q9 | Alcance temporal del motor (solo 2024-T1 o cualquier trimestre) | pendiente | [Q9](Q9_alcance_temporal.md) | `04_preguntas_abiertas.md` |
| Q10 | Formato de trimestre (`2024-T1` / `2024-Q1`) | pendiente | [Q10](Q10_formato_trimestre.md) | `04_preguntas_abiertas.md` |
| Q12 | Ingesta a Mongo (`cgi_imo`): mantener o retirar | pendiente | [Q12](Q12_ingesta_mongo.md) | `sesion1_borrador.md` (Q14/Q12) |
| VBP | VBP solo anual vs VAB trimestral anualizado (regla 5) | pendiente | [VBP](VBP_vbp_solo_anual.md) | `sesion1_borrador.md` (Q6, hallazgo 2) |
| MN | Aperturas M/N pública-privada (no están en el CSV 323.1; las usa D1a) | pendiente | [MN](MN_aperturas_publica_privada.md) | `sesion1_borrador.md` (Q7); `00_contexto.md` (regla de D1a) |

### Datos que aporta Pablo
| ID | Tema | Estado | Ficha | Origen |
|---|---|---|---|---|
| Q4 | Horas (HA/HNA) y puestos (PA/PNA) por rama | pendiente | — | `04_preguntas_abiertas.md` |
| Q5 | Contribuciones patronales por rama (D6) | pendiente | — | `04_preguntas_abiertas.md` |
| Q8 | Cobertura parcial de `IMB_trabajo` (umbral) | pendiente | — | `04_preguntas_abiertas.md` |

### Teóricas (criterio de aceptación: «D1a–D6 tienen ficha»)
| ID | Tema | Estado | Ficha | Origen |
|---|---|---|---|---|
| D1a | Reparto convencional del ingreso mixto | propuesta | — | `00_contexto.md` |
| D1b | Ingreso de productores independientes en la cuenta marxista | pendiente | — | `00_contexto.md` |
| D2 | Trabajo productivo / improductivo | pendiente | — | `00_contexto.md` |
| D3 | Impuestos (OINS, IPN) | pendiente | — | `00_contexto.md` |
| D4 | Consumo de capital fijo | diferida | — | `00_contexto.md` |
| D5 | Actividades improductivas | pendiente | — | `00_contexto.md` |
| D6 | Parte de la RTA que integra v | pendiente | — | `00_contexto.md` |

Los estados de D1a–D6 se copiaron de `00_contexto.md` (23-oct-2026); esta tabla no los cambia.
