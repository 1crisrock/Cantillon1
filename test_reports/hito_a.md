# Hito A: informe de cierre

**Fecha:** 27-dic-2026 · **Para:** sesión 3, Pablo y Cristian (IMD-12) · **Estado:** propuesto. La aceptación la deciden Pablo y Cristian.

El Hito A es una cuenta convencional de la Argentina para 2024-T1, reproducible, con un solo motor y fuentes congeladas. No incluye c, v, s
ni sus tasas. Los nueve criterios salen de [`docs/hito_a/00_contexto.md`](../docs/hito_a/00_contexto.md).

**Resumen:** siete criterios cumplidos y dos cumplidos con una salvedad que tienen que resolver o aceptar Pablo y Cristian (2 y 8).

## Resultado de 2024-T1

| Indicador | Valor | Estado |
|---|---|---|
| Participación salarial (RTA / VAB) | 43,3 % | calculado |
| Participación laboral ajustada (ficha D1a) | 53,5 % | parcial, cubre el 100 % del VAB (fichas Q8 y COB) |
| EBE / RTA, referencia bruta; no es s/v | 0,958 | calculado |
| c, v, s, s/v, c/v, p′ | sin valor | no disponible, fuera del Hito A |

## Los nueve criterios

| # | Criterio | Resultado | Pruebas que lo respaldan |
|---|---|---|---|
| 1 | Las observadas reproducen sus archivos oficiales | Cumplido | `test_c4_archivos_coinciden_con_el_manifiesto`, `test_c4_contrato_usa_los_hashes_del_manifiesto`, `test_fuente_alterada_falla`, `test_misma_edicion_que_el_csv_por_rama`, `test_observadas` |
| 2 | Pasan los controles con tolerancias explícitas | **Con salvedad** | `test_los_seis_controles_cierran_con_las_fuentes_congeladas`, `test_cada_control_detecta_su_error`, `test_un_control_sin_comparaciones_no_pasa` |
| 3 | CI sale de una fuente de producción compatible, con traza | Cumplido | `test_consumo_intermedio_es_vbp_menos_vab_en_todas_las_ramas`, `test_consumo_intermedio_2024_sale_del_motor`, `test_si_entre_fuentes_falla_el_consumo_intermedio_queda_bloqueado` |
| 4 | Ingreso mixto con método, cobertura, casos límite y sensibilidad | Cumplido | `test_d1a_el_tope_se_aplica_por_rama_y_no_al_total`, `test_d1a_rama_en_caso_limite_queda_afuera_nunca_en_cero`, `test_d1a_ensenanza_se_calcula_por_apertura`, `test_alpha_va_de_la_participacion_salarial_al_ingreso_mixto_completo` |
| 5 | Cada indicador tiene regla, requisitos y estado; lo no disponible no trae cifra | Cumplido | `test_contrato_real_es_valido`, `test_n2_un_no_disponible_no_devuelve_un_numero`, `test_t15b_estado_de_cada_metrica_viene_en_el_payload`, `test_t18c_app_cuenta_trae_los_valores_del_motor` |
| 6 | D1a a D6 tienen ficha; D2 tiene tabla por rama | Cumplido | Revisión de documentos: [`docs/hito_a/decisiones/`](../docs/hito_a/decisiones/README.md) |
| 7 | Chequeos y Cuentas marxistas coinciden; los flujos fiscales van aparte | Cumplido | `test_nivel_4_la_misma_cuenta_en_las_dos_pantallas`, `test_t08b_coincide_con_lo_que_publica_cuentas_marxistas`, `test_h20_el_sankey_fiscal_solo_sale_en_la_vista_fiscal`, `test_t12_sin_60_40_ni_esquemas_sobre_flujos_fiscales` |
| 8 | El motor coincide con los valores de referencia; diferencias con la línea base explicadas | **Con salvedad** | `test_la_planilla_es_la_que_entrego_pablo`, `test_por_rama`, `test_indicadores`; [`08_diferencias_linea_base.md`](../docs/hito_a/08_diferencias_linea_base.md) |
| 9 | Las pruebas negativas detectan los errores | Cumplido | `test_n1_c_no_sale_de_la_distribucion_del_vab`, `test_n3_no_mezcla_bases_unidades_versiones`, `test_n4_el_ccf_no_se_cuenta_dos_veces`, `test_n5_alpha_solo_cambia_la_sensibilidad_de_d1a`, `test_la_traza_coincide_con_el_contrato` |

### Aclaraciones
- **Criterio 1.** El INDEC no informa la fecha de publicación de dos de los archivos (`cgi_323_1.csv` y `serie_cgi_10_26.xls`). Se registra
  «no informada», con la fecha de descarga y el SHA-256.
- **Criterio 2, salvedad.** Los controles pasan, pero dos tolerancias se usan sin aprobación registrada: 0,01 % en `carga_cgi` y 0,0001 % en
  `agregacion`. La diferencia que se encuentra es prácticamente cero, así que una tolerancia más exigente no cambiaría el resultado de 2024-T1.
- **Criterio 6.** El contrato de 2024-T1 todavía dice «pendiente» en D1b, D2, D3, D5 y D6, y «diferida» en D4. Sus fichas están aprobadas,
  pero son del Hito B y no se aplican acá.
- **Criterio 7.** La pestaña fiscal no muestra indicadores de la cuenta convencional: no hay nada que comparar.
- **Criterio 8, salvedad.** Pablo armó la planilla mirando el repositorio y con ayuda de una IA. La coincidencia prueba que las cuentas están
  bien hechas; prueba menos que la interpretación de las reglas sea independiente. Pablo y Cristian ya aceptaron este límite en la ficha VAL.

## Para decidir en la sesión 3
1. ¿Se aprueban las tolerancias de `carga_cgi` (0,01 %) y `agregacion` (0,0001 %)?
2. ¿Se corrige la ficha D1a? Dice que el tope se activa en «10 de 18» ramas y aperturas, pero enumera 9, y el motor también da 9.
3. ¿El contrato `spec/cuenta_referencia_2024T1.yaml` deja de ser «borrador»?
4. ¿Quién pasa las decisiones a la especificación v0.2 (Google Doc)? Las fichas aprobadas todavía no están ahí.
5. ¿Se acepta el Hito A?

## Qué queda afuera
- c, v y s de 2023: estimación experimental, a la espera de la revisión humana (IMD-18).
- La participación laboral ajustada de los demás trimestres (IMD-20).
- Las pestañas experimentales. En ellas y en los indicadores de la EPH quedan valores por defecto en 0 que la regla 3 no admite en la cuenta;
  están listados en el documento de diferencias.

## Cómo repetirlo
```
pip install -r requirements.txt
python3 scripts/congelar_fuentes.py          # SHA-256 de los archivos
python3 -m pytest                            # niveles 1 a 4
python3 scripts/audit_2024q1.py              # la cuenta de 2024-T1, con controles y traza
```
GitHub corre los tres primeros pasos en cada PR (`.github/workflows/pruebas.yml`).
