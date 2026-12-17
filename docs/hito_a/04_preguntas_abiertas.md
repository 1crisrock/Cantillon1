# 04 — Preguntas abiertas

| ID | Pregunta | Cómo resolverla | Quién | Bloquea |
|---|---|---|---|---|
| Q1 | ¿Dónde se corta la IMB (2019-T1)? ¿Es la API, el ingester o Mongo? | `python3 -m python.indec_ingester --dry-run` imprime n.º de observaciones y primer/último período por variable | Cristian | C3 |
| Q2 | ¿De qué publicación sale el VAB de 358,5? Hipótesis: versión vigente del CSV 323.1 al momento de descargar | Descargar hoy el CSV y mirar la fila `2024-01-01`; comparar con 340,5 (CGI jul-2024) y 344,3 (inf. de avance dic-2024) | Cristian | C4 |
| Q3 | ~~¿Fuente de la capa convencional: CSV 323.1 de datos.gob.ar o las publicaciones PDF/xls de INDEC?~~ | **Resuelta** (2026-12-14): CSV 323.1 congelado, descarga 14-dic-2026. Ver [ficha Q3](decisiones/Q3_fuente_capa_convencional.md) | Ambos | C4 |
| Q4 | ¿Hay horas (HA/HNA) y puestos (PA/PNA) **por rama**? El CSV y el ingester no los traen; solo hay `IMO_JOBS` total | **Resuelta** (2026-12-15): `serie_cgi_10_26.xls` (INDEC). Ver [ficha Q4](decisiones/Q4_horas_puestos_por_rama.md) | Pablo | D1a, C6 |
| Q5 | ¿Existe apertura de las contribuciones patronales por rama? (D6) | **Resuelta (17-dic, [ficha Q5](decisiones/Q5_contribuciones_patronales.md)):** Boletín de Seguridad Social 2024 de ARCA, con correspondencia de clasificadores y rótulo de cobertura; no bloquea el Hito A | Pablo | D6, Hito B |
| Q6 | ¿Hay un anexo `sh_VBP_VAB` más reciente que el de diciembre de 2024? Sin la misma versión que el CSV, `entre_fuentes` falla y CI queda bloqueado | Buscar en el sitio del INDEC la última edición; congelarla | Cristian | `entre_fuentes`, CI |
| — | Cómo tratar el VBP, que solo es anual (regla 5) | **Resuelta** (2026-12-14): capa de producción en base anual 2024. Ver [ficha VBP](decisiones/VBP_vbp_solo_anual.md) | Ambos | CI |
| Q7 | ¿El CSV 323.1 trae todas las ramas A–P y «Sin distribuir»? ¿Con qué nombres de columna? | Listar el encabezado del CSV descargado | Cristian | C4, C6 |
| Q8 | Política de cobertura parcial de `IMB_trabajo` (ramas con IMB negativo u horas nulas) | **Resuelta (17-dic, [ficha Q8](decisiones/Q8_cobertura_imb_trabajo.md)):** siempre `parcial` con % de cobertura (VAB de las ramas calculadas), sin umbral | Pablo | C6 |
| Q9 | ¿El motor soporta solo 2024-T1 o cualquier trimestre del CSV en la capa convencional? | **Resuelta** (2026-12-15): (b). Ver [ficha Q9](decisiones/Q9_alcance_temporal.md) | Ambos | C9 |
| Q10 | Formato de trimestre: la especificación usa `2024-T1`, el código `2024-Q1` | **Resuelta** (2026-12-15): `2024-T1` en todos lados. Ver [ficha Q10](decisiones/Q10_formato_trimestre.md) | Cristian | C5 |
| Q11 | ¿Se elimina `quarterly_decomposition` (serie modelada) o se conserva rotulada «ilustrativa»? | Decisión de producto | Ambos | C10 |
| Q12 | ¿Se mantiene la ingestión a Mongo (`cgi_imo`) o se reemplaza por los archivos congelados? | **Resuelta** (2026-12-15): se mantiene; se revisa en C10. Ver [ficha Q12](decisiones/Q12_ingesta_mongo.md) | Cristian | C10 |
| Q13 | La RTA de la línea base (155,3) difiere de la de la CGI de julio-2024 (153,2). ¿Es solo revisión de vintage? | Se resuelve con Q2 | Cristian | C4 |
| Q14 | ¿Qué consume hoy `app/api/[[...path]]/route.js` de la CGI? (no leído) | Leer el archivo | Cristian | C10 |
| Q15 | ¿Los desocupados de menos de un año integran la población flotante del EIR? Hoy no; incluirlos suma ≈ 5,6 p.p. de la PEA (2T2024) | **Resuelta** (2026-12-15): sí, integran la flotante; tooltip en la app. Ver [ficha Q15](decisiones/Q15_desocupados_poblacion_flotante.md) | Ambos | EIR (App B) |

## Agenda propuesta de la sesión 1 (congelar fuentes y cerrar la capa convencional)

1. Resultados de Q1, Q2, Q7 (los trae Cristian).
2. ~~Decidir Q3 (fuente), Q9 (alcance temporal), Q10 (formato)~~ (aprobadas 14 y 15-dic-2026).
3. Congelar archivos y completar `fuentes` del contrato (versión, fecha, hash).
4. Revisar la columna «2024-T1 publicado» del paso 3 contra el archivo congelado.
5. Q4 y Q5: ¿hay datos de horas, puestos y contribuciones? Si no, qué parte de D1a/D6 se pospone.
