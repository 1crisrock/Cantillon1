# Archivos congelados

El motor lee estos archivos y no los descarga. Si se reemplaza uno, se actualiza el SHA-256 acá y en el código que lo verifica.

| Archivo | Fuente | Descargado | SHA-256 | Usado por |
|---|---|---|---|---|
| `sh_VBP_VAB_09_26.xls` | INDEC, https://www.indec.gob.ar/ftp/cuadros/economia/sh_VBP_VAB_09_26.xls (edición sep-2026) | 2026-12-14 | `6c9677e2f8b953648a9b2a2f3377c8e440d9921cb262fbd5d53877dd36a2a396` | `python/produccion.py` (ficha VBP, propuesta) |

Cuadro 2: VBP a precios básicos, anual, millones de pesos corrientes (2004–2025).
Cuadro 4: VAB a precios básicos, trimestral **anualizado**; la columna «Total» es el promedio de los cuatro trimestres.
Estado de los datos según la nota del archivo: 2004–2023 definitivos, 2024 provisorios, 2025–2026 preliminares.
