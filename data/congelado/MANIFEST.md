# Archivos congelados

El motor lee estos archivos y no los descarga. Si se reemplaza uno, se actualiza el SHA-256 acá y en el código que lo verifica.

| Archivo | Fuente | Descargado | SHA-256 | Usado por |
|---|---|---|---|---|
| `sh_VBP_VAB_09_26.xls` | INDEC, https://www.indec.gob.ar/ftp/cuadros/economia/sh_VBP_VAB_09_26.xls (edición sep-2026) | 2026-12-14 | `6c9677e2f8b953648a9b2a2f3377c8e440d9921cb262fbd5d53877dd36a2a396` | `python/produccion.py` (ficha VBP, propuesta) |
| `eph_aggregated.json` | INDEC EPH microdatos (Personas+Hogares), agregado con `python/eph_processor.py` `method_version=2`. Cubre 2024-Q1…2026-Q1 (9 trimestres). | 2026-12-14 | `5cbee83ec7b534afc6922ff926b33c241a0f44b5914d057d3c69af64abb50c6d` | `python/eph_processor.py` (fallback de caché EPH/EIR en producción) |

Cuadro 2: VBP a precios básicos, anual, millones de pesos corrientes (2004–2025).
Cuadro 4: VAB a precios básicos, trimestral **anualizado**; la columna «Total» es el promedio de los cuatro trimestres.
Estado de los datos según la nota del archivo: 2004–2023 definitivos, 2024 provisorios, 2025–2026 preliminares.
