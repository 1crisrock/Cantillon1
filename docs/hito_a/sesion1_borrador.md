# Sesión 1 — borrador de insumos (Q2, Q6, Q7, Q12, Q13, Q14)

Preparado el 23-oct-2026 a partir de consultas de solo lectura. **Nada de esto está congelado**: los archivos se bajaron a una
carpeta temporal fuera del repo. El congelamiento (con SHA-256 en `data/congelado/`) es C4 y se vuelve a descargar ahí.
Las decisiones (Q3, Q9, Q10, Q12) son de Pablo y Cristian; acá solo hay datos y opciones.

## CSV 323.1 consultado

| Campo | Valor |
|---|---|
| URL | `https://infra.datos.gob.ar/catalog/sspm/dataset/323/distribution/323.1/download/distribucion-funcional-del-ingreso-respecto-al-pib-a-precios-basicos-por-rama-de-actividad.csv` (la misma que usa `scripts/audit_2024q1.py`) |
| Descarga | 2026-10-23T15:18:49Z |
| `Last-Modified` (HTTP) | Fri, 23 Oct 2026 13:10:03 GMT (el mismo día: parece regeneración del portal, **no** fecha de publicación del INDEC) |
| `ETag` | `"126d2-65e81b2c1e1f5"` |
| Tamaño / SHA-256 | 75 474 bytes / `ed0af42f8b4b3628a46abeefaea6b55c9a65895dc2c62bb539dd00bd327eda97` |
| Filas | 42 trimestres, 2016-T1 → **2026-T2** (la API de series llega a 2026-T1) |
| Unidad | millones de pesos corrientes |

## Q2 — ¿De dónde sale el VAB de 358,5?
**Respuesta: del CSV 323.1 vigente.** Fila `2024-01-01`, `total_general_vab_pb` = 358 465 219,4 M ARS = **358,5 billones**.
No coincide con 340,5 (CGI jul-2024) ni con 344,3 (informe de avance dic-2024), así que es una versión posterior.
**Qué publicación del INDEC es, no se puede saber desde el CSV**: no trae versión ni fecha de publicación, y la del encabezado HTTP es la del portal.

Fila 2024-T1 completa (billones de pesos): VAB 358,465 · RTA 155,289 · IMB 57,544 · OINS −3,166 · EBE 148,798.
Cierre `VAB − (RTA + IMB + OINS + EBE)` = 0,0000 M ARS. La suma del VAB de las ramas A–P más «sin distribuir» da el total (358,465).

## Q13 — RTA 155,3 contra 153,2
El 155,3 de la línea base es `total_general_remuneracion_trabajo_asalariado` del mismo CSV (155 288 666,4 M ARS).
Es coherente con una revisión de la serie (el VAB también cambió: 340,5 → 344,3 → 358,5), pero **confirmar que es «solo vintage»
requiere el archivo de jul-2024**, que no tenemos.

## Q7 — Ramas y columnas del CSV
- 101 columnas: `indice_tiempo` + 17 bloques de 5 (ramas **a–p** y `sin_distribuir`) + 3 bloques de totales
  (`total_general_*`, `total_sector_publico_*`, `total_excluido_sector_publico_*`).
- Cada bloque trae: VAB pb, remuneración al trabajo asalariado, ingreso bruto mixto, impuestos netos de subsidios a la actividad,
  excedente de explotación bruto. **Sin celdas vacías** en los totales en ningún trimestre.
- **Los nombres no son uniformes**: hay abreviaturas distintas dentro de una misma rama
  (p. ej. `a_agricultura_ganaderia_caza_silvicultura_vab_pb` vs `a_agricultura_gan_caza_silv_rem_trabajo_asalariado`;
  `p_hogares_privados_con_ser_dom_imp_net_sub_act`). La correspondencia rama → columna (`ramas.correspondencia` del contrato)
  tiene que ser una **tabla explícita**, no inferida por sufijo.
- **No hay aperturas M/N pública-privada.** El contrato declara `M: [M_publica, M_privada]` y `N: [N_publica, N_privada]`;
  en el CSV `m` (enseñanza) y `n` (salud) vienen enteras. Solo existen `total_sector_publico` y `total_excluido_sector_publico`.
  → Hay que decidir de dónde salen esas aperturas o sacarlas del contrato.

## Dato clave para Q3 (fuente de la capa convencional)
La **API de series** (323.1) devuelve **EBE y OINS nulos en todo el rango** e IMB nula desde 2019-T2
(`dry_run_ingester.txt`), pero el **CSV de la misma distribución trae las cinco variables completas** y llega un trimestre más.
- Si la fuente es la API, la cuenta 2024-T1 no se puede armar (falta EBE).
- `crosscheck_api` solo puede cruzar VAB y RTA (y los % de 53.1); EBE/IMB/OINS no tienen contraparte en la API.
- La recomendación de `04_preguntas_abiertas.md` (congelar el CSV) queda reforzada. Falta decidir si además se congela la publicación
  del INDEC (xls/PDF) para tener la **fecha de publicación** que el CSV no informa.

## Q6 — Anexo `sh_VBP_VAB` (resuelto: link encontrado por Cristian)

| Campo | Valor |
|---|---|
| URL | `https://www.indec.gob.ar/ftp/cuadros/economia/sh_VBP_VAB_09_26.xls` (el nombre lleva la edición: `09_26` = sep-2026) |
| Descarga | 2026-10-23T15:39:33Z |
| `Last-Modified` (HTTP) | Thu, 17 Sep 2026 18:53:39 GMT (coincide con «guardado» del xls: 17-sep-2026) |
| Tamaño / SHA-256 | 792 576 bytes / `6c9677e2f8b953648a9b2a2f3377c8e440d9921cb262fbd5d53877dd36a2a396` |
| Cuadros | 1–2: VBP a precios básicos por rama, **anual**, 2004–2025 (precios de 2004 / corrientes). 3–4: VAB a precios básicos por rama, **trimestral**, 2004–2026-T2 (precios de 2004 / corrientes). 5–6: índices de volumen y de precios implícitos |
| Estado de los datos | 2004–2023 definitivos; **2024 provisorios**; 2025–2026 preliminares (notas al pie) |

**Es la misma versión que el CSV 323.1.** El VAB total a precios corrientes (Cuadro 4) coincide **exactamente** con
`total_general_vab_pb` del CSV en los 42 trimestres comunes (2016-T1 → 2026-T2; diferencia 0 en todos). 2024-T1 = 358 465 219,40847397 M ARS
en ambos. → Resuelve también la parte abierta de **Q2**: el 358,5 corresponde a la edición **sep-2026** (2024 aún provisorio).
→ El control `entre_fuentes` (CSV vs anexo) pasa con esta pareja de archivos; hay que congelarlos **juntos** en C4.

### Dos hallazgos para decidir (no se implementa nada)
1. **Los valores trimestrales están anualizados.** En el Cuadro 4, el «Total» 2024 (490,1 billones) es el **promedio** de los cuatro
   trimestres (358,5 / 472,3 / 534,1 / 595,6), no la suma (1 960,5). Confirma la `temporalidad: anualizado` del contrato y H2:
   sumar trimestres (como hace `decompose_cgi_imo`, T03) suma tasas anuales.
2. **El VBP solo es anual** (Cuadros 1–2, hasta 2025). No hay VBP de 2024-T1. Calcular `CI = VBP − VAB_P` para 2024-T1 obligaría a
   combinar un VBP anual con un VAB trimestral, lo que la **regla 5** prohíbe. Opciones para la sesión: (a) la capa de producción
   (VBP, CI) se hace en base **anual 2024** y se rotula como tal; (b) se busca otra fuente con VBP trimestral; (c) VBP/CI quedan
   `no_disponible` para 2024-T1. **Decisión de Pablo y Cristian.**

## Q14 / Q12 — Qué hace hoy `app/api/[[...path]]/route.js` con la CGI
- `GET /api/cgi-imo`: si la colección `cgi_imo` está vacía o tiene más de 7 días, **corre el ingester** (`python3 -m python.indec_ingester`)
  y hace upsert por `(series_id, reference_period)`. Si la ingesta falla, lo registra en consola y **sirve lo que haya** (patrón H10).
  Filtra por `variable`, `sector`, `from`, `to`.
- `GET /api/cgi-imo/summary`: agregación por variable (cantidad, primer/último período, último valor).
- `POST /api/cgi-imo/ingest`: ingesta manual.
- Consumidores: `python/data_loader.py` (vía API cuando `CANTILLON_PREFER_API` ≠ 0; si no, llama directo al ingester), y en la UI
  `components/MarxianView.jsx` muestra `payload.raw.cgi_imo` (el panel de series INDEC).
- **Pero el puente `app/api/python/[[...path]]/route.js` (línea 105) lanza el motor con `CANTILLON_PREFER_API=0`**: App B, tal como
  la usa la UI, **no lee Mongo**; llama al ingester directo en cada pedido. La colección `cgi_imo` hoy solo la leen
  `/api/cgi-imo` y `/api/cgi-imo/summary` (y quien llame al motor por fuera del puente).
- Para Q12: la cuenta de referencia, según la regla 14, **no puede leer de Mongo** (el motor no descarga nada y lee `data/congelado/`).
  Como App B tampoco la usa vía el puente, retirar la ingesta a Mongo en C10 parece de bajo impacto. Decisión de ustedes.

## Para decidir en la sesión
1. **Q3**: CSV 323.1 congelado como fuente de la capa convencional (¿y además el xls del INDEC para la fecha de publicación?).
2. **Q6 resuelta** (`sh_VBP_VAB_09_26.xls`, misma versión que el CSV). Decidir: **VBP solo anual** → cómo se trata 2024-T1 (opciones a/b/c arriba).
3. **Q7**: aperturas M/N pública-privada: ¿de qué fuente, o se quitan del contrato?
4. **Q9 / Q10**: alcance temporal (solo 2024-T1 o cualquier trimestre del CSV) y formato `2024-T1` vs `2024-Q1`.
5. **Q12**: Mongo para la cuenta: no (regla 14). Para App B: mantener o retirar.
6. Pendientes de Pablo: Q4 (horas y puestos por rama), Q5, Q8.
