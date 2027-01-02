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
| Q3 | Fuente de la capa convencional (CSV 323.1, anexo, publicación INDEC) | aprobada | [Q3](Q3_fuente_capa_convencional.md) | `04_preguntas_abiertas.md`; `sesion1_borrador.md` |
| Q9 | Alcance temporal del motor (solo 2024-T1 o cualquier trimestre) | aprobada; para c, v y s rige PC | [Q9](Q9_alcance_temporal.md) | `04_preguntas_abiertas.md` |
| Q10 | Formato de trimestre (`2024-T1` / `2024-Q1`) | aprobada | [Q10](Q10_formato_trimestre.md) | `04_preguntas_abiertas.md` |
| Q12 | Ingesta a Mongo (`cgi_imo`): mantener o retirar | aprobada | [Q12](Q12_ingesta_mongo.md) | `sesion1_borrador.md` (Q14/Q12) |
| VBP | VBP solo anual vs VAB trimestral anualizado (regla 5) | aprobada | [VBP](VBP_vbp_solo_anual.md) | `sesion1_borrador.md` (Q6, hallazgo 2) |
| MN | Aperturas M/N pública-privada (no están en el CSV 323.1; las usa D1a) | reemplazada por MN2 | [MN](MN_aperturas_publica_privada.md) | `sesion1_borrador.md` (Q7); `00_contexto.md` (regla de D1a); insumo nuevo: `sh_VBP_VAB_09_26.xls` abre VBP y VAB de enseñanza y salud en pública/privada (no RTA ni IMB) |

### Datos que aporta Pablo
| ID | Tema | Estado | Ficha | Origen |
|---|---|---|---|---|
| Q4 | Horas (HA/HNA) y puestos (PA/PNA) por rama | aprobada | [Q4](Q4_horas_puestos_por_rama.md) | `04_preguntas_abiertas.md`; IMD-6 |
| Q5 | Contribuciones patronales por rama (D6) | aprobada (d), 17-dic | [Q5](Q5_contribuciones_patronales.md) | `04_preguntas_abiertas.md` |
| Q8 | Cobertura parcial de `IMB_trabajo` (umbral) | aprobada (b) sin umbral, 17-dic | [Q8](Q8_cobertura_imb_trabajo.md) | `04_preguntas_abiertas.md` |

### Abiertas el 15-dic-2026 (hallazgos de fuentes)
| ID | Tema | Estado | Ficha | Origen |
|---|---|---|---|---|
| MN2 | Aperturas M/N desde `serie_cgi_10_26.xls` (reemplazaría a MN) | aprobada | [MN2](MN2_aperturas_desde_serie_cgi.md) | ficha MN |
| IPN | Fuente de PIB_PM e IPN (`sh_oferta_demanda_09_26.xls`) y filas del IPN | aprobada | [IPN](IPN_impuestos_netos_productos.md) | IMD-2 |
| TOL | Tolerancias de `entre_fuentes` y `precios_mercado` | aprobada | [TOL](TOL_tolerancias_controles.md) | C4 |

### Antes de C6 (16-dic-2026)
| ID | Tema | Estado | Ficha | Origen |
|---|---|---|---|---|
| PLA | Participación laboral ajustada: todos los insumos de `serie_cgi_10_26.xls` | aprobada | [PLA](PLA_participacion_laboral_misma_fuente.md) | PR #11 |
| NC | Celdas «///»: cero estructural con marca `no_corresponde` | aprobada | [NC](NC_celdas_no_corresponde.md) | PR #11 |
| PM | Control `precios_mercado` en base anual 2024 | aprobada | [PM](PM_control_precios_mercado_anual.md) | PR #10, #11 |
| EF | Control `entre_fuentes` en base anual 2024 | aprobada | [EF](EF_control_entre_fuentes_anual.md) | PR #12 |

### Surgidas en la sesión del 14-dic-2026
| ID | Tema | Estado | Ficha | Origen |
|---|---|---|---|---|
| Q15 | Desocupados de menos de un año en la población flotante del EIR | aprobada | [Q15](Q15_desocupados_poblacion_flotante.md) | `04_preguntas_abiertas.md`; PR #4 de Cantillon1 |

### Teóricas (criterio de aceptación: «D1a–D6 tienen ficha»)
| ID | Tema | Estado | Ficha | Origen |
|---|---|---|---|---|
| ST | Base teórica: Shaikh y Tonak (1994) | aprobada (a), 23-dic | [ST](ST_base_teorica_shaikh_tonak.md) | `00_contexto.md` (D2) |
| D1a | Reparto convencional del ingreso mixto | aprobada (a), 17-dic: salario equivalente; α como sensibilidad | [D1a](D1a_reparto_ingreso_mixto.md) | `00_contexto.md` |
| D1b | Ingreso de productores independientes en la cuenta marxista | aprobada (A, con tope), 26-dic (aplicada en el motor de 2023) | [D1b](D1b_cuentapropistas_cuenta_marxista.md) | `00_contexto.md` |
| D2 | Trabajo productivo / improductivo | aprobada, 23-dic (aplicada en el motor de 2023); puntos 1 y 3 reemplazados por D2b | [D2](D2_trabajo_productivo.md) | `00_contexto.md`; IMD-14 |
| D2b | Jefes, vigilancia y almacenaje fuera del personal de producción | aprobada (b), 26-dic (aplicada en el motor de 2023) | [D2b](D2b_jefes_vigilancia_almacenaje.md) | ficha D2 |
| D3 | Impuestos (OINS, IPN) e impuesto inflacionario | aprobada, 26-dic (aplicada en el motor de 2023); IVA y retenciones en O2a | [D3](D3_otros_impuestos_e_inflacion.md) | `00_contexto.md`; IMD-15 |
| O2a | IVA y retenciones en la plusvalía (parte de D3) | aprobada (C), 23-dic (aplicada en el motor de 2023) | [O2a](O2a_impuestos_productos_plusvalia.md) | `07_plan_feedback_pablo.md` |
| D4 | Consumo de capital fijo | aprobada (b), 23-dic (aplicada en el motor de 2023) | [D4](D4_consumo_capital_fijo.md) | `00_contexto.md`; IMD-23 |
| D4b | Depreciación contenida en el ingreso mixto | aprobada (A), 26-dic (aplicada en el motor de 2023) | [D4b](D4b_depreciacion_ingreso_mixto.md) | ficha D4 |
| D5 | Actividades improductivas | aprobada (C), 26-dic (aplicada en el motor de 2023) | [D5](D5_actividades_improductivas.md) | `00_contexto.md` |
| D5b | Renglones de la apertura de la plusvalía | aprobada, 26-dic (aplicada en el motor de 2023) | [D5b](D5b_renglones_de_la_plusvalia.md) | ficha D5 |
| D6 | Parte de la RTA que integra v | aprobada (A), 26-dic (aplicada en el motor de 2023) | [D6](D6_contribuciones_patronales.md) | `00_contexto.md` |
| PC | Período de c, v y s: 2023 anual y después 2024 anual | aprobada (A), 26-dic (2023 hecho; 2024, ver EST) | [PC](PC_periodo_cuenta_marxista.md) | fichas Q9 y VBP |
| LV | Siete lecturas para calcular v en 2023 (salarios, cuentapropistas, tope y otras) | aprobada, 26-dic | [LV](LV_lecturas_capital_variable.md) | fichas D1a, D1b, D2 y D2b |
| PUB | Publicar c, v, s y s/v de 2023 como experimentales | aprobada (B), 27-dic | [PUB](PUB_publicacion_experimental_2023.md) | fichas PC y LV |
| DR | Excedente que se queda cada rama, 2023 | aprobada, 27-dic | [DR](DR_excedente_por_rama.md) | fichas PC y PUB |
| MT | La cuenta de 2023 con otros métodos: Maito e Iñigo Carrera | aprobada, 27-dic | [MT](MT_otros_metodos_2023.md) | fichas PUB y DR |
| TG | La tasa de ganancia de la industria en 2023, como rango | aprobada, 27-dic | [TG](TG_tasa_ganancia_industria_2023.md) | fichas PUB, MT y D4 |
| COB | Cobertura de las ramas sin ingreso mixto y tolerancias contra la planilla 2024-T1 | aprobada (a), 27-dic | [COB](COB_cobertura_y_tolerancias_planilla.md) | fichas Q8 y NC; IMD-7 |
| VAL | Validación del motor de la cuenta convencional 2024-T1 | aprobada (a), 27-dic | [VAL](VAL_motor_convencional_2024T1.md) | fichas D1a, Q8 y COB; IMD-7 |
| CIE | Cierre del Hito A: tolerancias, contrato aprobado y aceptación | aprobada (a), 27-dic | [CIE](CIE_cierre_hito_a.md) | `test_reports/hito_a.md`; IMD-12 |
| EST | La cuenta marxista de 2024 y 2025, estimada con proporciones del COU 2023 | propuesta | [EST](EST_cuenta_marxista_2024_2025.md) | fichas PC y PUB |
| CIB | Cierre del Hito B, con salvedad | aprobada (a), 28-dic | [CIB](CIB_cierre_hito_b.md) | IMD-14, IMD-18; ficha PUB |
| RP | Repartidores de plataformas en el caso de las apps | aprobada (A), 2-ene-2027 | [RP](RP_repartidores_plataformas.md) | fichas D1b, D2 y D2b |
| E1 | Empalme de series de distintas fuentes | aprobada (A: no se empalma), 26-dic | [E1](E1_empalme_de_series.md) | IMD-17 |

Los estados salen de cada ficha. ST, O2a, D1b, D2, D2b, D3, D4, D4b, D5, D5b, D6 y PC son del Hito B: el contrato no cambia hasta que se implementen.

## Implementación
| Ficha | Estado | Implementado en |
|---|---|---|
| VBP | aprobada 2026-12-14 | Cantillon1 `main`, PR #2 (`589df67`): c = CI = VBP − VAB, base anual 2024 |
| Q3 | aprobada 2026-12-14 | C4 (este PR): CSV 323.1 congelado en `data/congelado/` |
| Q9, Q10, Q12, MN | aprobadas 2026-12-15 | Q10 se aplica en C5/C7/C9; MN y Q9 en el contrato (C4); Q12 sin cambios |
| Q15 | aprobada 2026-12-15 | `eph_processor` método v3 + tooltip (PR #7) |
| IPN, TOL | aprobadas 2026-12-15 | `sh_oferta_demanda_09_26.xls` congelado; contrato sin `PENDIENTE` (PR #10) |
| Q4, MN2 | aprobadas 2026-12-15 | `serie_cgi_10_26.xls` congelado; horas, puestos y aperturas M/N en el contrato (PR #11) |
| PLA, NC, PM | aprobadas 2026-12-16 | contrato y `python/cuenta/tipos.py` (PR #12) |
| EF | aprobada 2026-12-16 | contrato: `entre_fuentes` en base anual 2024 |
| PUB, DR, MT, TG | aprobadas 2026-12-27 | `python/cuenta/publicacion.py` (PR #57) |
| ST, O2a, D2, D4 | aprobadas 2026-12-23 | motor 2023 (`python/cuenta/marxista.py`, PR #55) |
| D1b, D3, D4b, D5, D5b, D6, PC, LV | aprobadas 2026-12-26 | motor 2023 (`python/cuenta/marxista.py`, PR #55); publicado como experimental (ficha PUB) |
| D2 (puntos 1 y 3: D2b) | aprobada 2026-12-26 | motor 2023 (PR #55) |
