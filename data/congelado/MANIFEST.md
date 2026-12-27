# Archivos congelados

El motor lee estos archivos y no los descarga. Las fuentes de la cuenta (C4) están en `manifest.json`, que genera y verifica
`scripts/congelar_fuentes.py` (`--live` compara con la versión vigente sin cambiar nada). Un archivo congelado no se reemplaza:
si la fuente cambia, hace falta una ficha nueva.

| Archivo | Fuente | Descargado | SHA-256 | Usado por |
|---|---|---|---|---|
| `sh_VBP_VAB_09_26.xls` | INDEC, https://www.indec.gob.ar/ftp/cuadros/economia/sh_VBP_VAB_09_26.xls (edición sep-2026) | 2026-12-14 | `6c9677e2f8b953648a9b2a2f3377c8e440d9921cb262fbd5d53877dd36a2a396` | `python/produccion.py` (ficha VBP, aprobada) |
| `cgi_323_1.csv` | datos.gob.ar, distribución 323.1 (INDEC, CGI por rama); misma edición que sh_VBP_VAB_09_26 (Q2, Q6) | 2026-12-15 | `ed0af42f8b4b3628a46abeefaea6b55c9a65895dc2c62bb539dd00bd327eda97` | motor de la cuenta (ficha Q3) |
| `api_series_323_1.json` | apis.datos.gob.ar/series 323.1 (totales VAB, RTA, IMB, EBE, OINS) | 2026-12-15 | `159b157c4ddf16f6a825a8b0281161fd8850a2023e27d9bb2609c83d0dfe66b6` | control `crosscheck_api` |
| `api_series_53_1.json` | apis.datos.gob.ar/series 53.1 (participaciones sobre el VAB pb) | 2026-12-15 | `a186c3944d6364b9a70690424d7a4387a737d786accf10d345c8a2430d223127` | control `crosscheck_api` |
| `sh_oferta_demanda_09_26.xls` | INDEC, informe de avance del nivel de actividad, sh_oferta_demanda edición sep-2026 (09_26), cuadro 12 | 2026-12-15 | `fbd4a5b6964cd49a1b5dd48c47b8af5bf3b238c4359503a55167806b8b74e55e` | contrato: PIB_PM e IPN (ficha IPN) |
| `serie_cgi_10_26.xls` | INDEC, CGI e insumo de mano de obra por rama, serie_cgi edición oct-2026 (10_26); misma edición que el CSV 323.1 | 2026-12-16 | `9fa0765c3f3b7e8ff3c87c06eff28ed5900a6e1286b84990cefe2eb9172cf30a` | contrato: horas, puestos, aperturas M/N, RTA e IMB de D1a (fichas Q4 y MN2) |
| `correspondencia_serie_cgi.json` | Tabla explícita hoja/fila de `serie_cgi_10_26.xls` (Q4, MN2) | 2026-12-15 | — (versionada en git) | contrato `fuentes.cgi_insumo_mano_obra.correspondencia` |
| `correspondencia_ramas_323_1.json` | Tabla explícita rama → columna del CSV 323.1 (Q7); derivada del encabezado y revisada | 2026-12-15 | — (versionada en git) | contrato `ramas.correspondencia` |
| `eph_aggregated.json` | INDEC EPH microdatos (Personas+Hogares), agregado con `python/eph_processor.py` `method_version=3` (ficha Q15). Cubre 2024-Q1…2026-Q1 (9 trimestres). | 2026-12-15 | `62a7070725c450f8df3e16ed609f0584c2ffdf0bb91f50a6c72a1ff64ffe08ea` | `python/eph_processor.py` (fallback de caché EPH/EIR en producción) |
| `sh_cou_2023_06_26.xls` | INDEC, cuadros de oferta y utilización 2023 (edición jun-2026) | 2026-12-27 | `5f3ec5956d980e71549522afbb926e6e190c7c472f960d8af4df5e843ac5e5f1` | Hito B: insumos del comercio y pagos a finanzas y alquileres (ficha PC) |
| `productividad_stock_capital_10_26.pdf` | INDEC, Documento de trabajo N° 52, stock de capital 2004-2025, cuadros 9 y 10 | 2026-12-27 | `01b24028409fcfa8b81689c1285368756c62da0b926546ee391fc4917641ff76` | Hito B: depreciación (ficha D4) |
| `anexo_aci.xlsx` | CEP XXI, Documento de Trabajo N° 11 (Kejsefman y Maito, 2022), anexo de datos | 2026-12-27 | `0aff5b42388c189621855eba68a2d57468785ad74fbe8d76651962e86c9184fb` | Hito B: capital fijo de la industria (ficha TG) |
| `stock_capital_cuadros_9_10.json` | Transcripción de los cuadros 9 y 10 del PDF anterior, con `scripts/transcribir_stock_capital.py` | 2026-12-26 | — (versionada en git; guarda el SHA-256 del PDF) | Hito B: depreciación (ficha D4) |
| `EPH_usu_1_Trim_2023_txt.zip` | INDEC, EPH, microdatos de uso público, trimestre 1 de 2023 | 2026-12-27 | `a87097abe8abfb33d2aada09b27fdcb422606f5d84019c946b6496744526b924` | Hito B: personal de producción (ficha D2b) |
| `EPH_usu_2_Trim_2023_txt.zip` | INDEC, EPH, microdatos de uso público, trimestre 2 de 2023 | 2026-12-27 | `868f6bd08b9dfe778673037c3f6c66508d2a36409ecaa29b38725e157f4a4d0e` | Hito B: personal de producción (ficha D2b) |
| `EPH_usu_3_Trim_2023_txt.zip` | INDEC, EPH, microdatos de uso público, trimestre 3 de 2023 | 2026-12-27 | `b278eae36817302937f9422adbb260ab3007ec5f6227aaa5ee0706cd14926bd0` | Hito B: personal de producción (ficha D2b) |
| `EPH_usu_4_Trim_2023_txt.zip` | INDEC, EPH, microdatos de uso público, trimestre 4 de 2023 | 2026-12-27 | `d2cfd3d8c4f4df549dafec59336cca7c5b9e3ea2c573bb8406e02f84b995ff1f` | Hito B: personal de producción (ficha D2b) |

Las fuentes del Hito B todavía no las lee ningún motor. Los ZIP de la EPH y el PDF no entran en la imagen de la app (`.dockerignore`).

Cuadro 2: VBP a precios básicos, anual, millones de pesos corrientes (2004–2025).
Cuadro 4: VAB a precios básicos, trimestral **anualizado**; la columna «Total» es el promedio de los cuatro trimestres.
Estado de los datos según la nota del archivo: 2004–2023 definitivos, 2024 provisorios, 2025–2026 preliminares.
