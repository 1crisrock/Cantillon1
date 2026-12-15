# Q3 — Fuente de la capa convencional

- **Estado:** aprobada
- **Fecha:** 2026-12-14
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-14, sesión de trabajo) · Pablo (2026-12-14, WhatsApp)

## Pregunta
¿De qué archivo(s) sale la capa convencional (VAB, RTA, IMB, OINS, EBE por rama) de la cuenta 2024-T1?
Origen: `04_preguntas_abiertas.md` (Q3); insumos en `sesion1_borrador.md` («Dato clave para Q3», Q2, Q6).

## Opciones consideradas
- (a) CSV 323.1 de datos.gob.ar, congelado.
- (b) CSV 323.1 congelado **y además** el anexo/publicación del INDEC (xls/PDF), para tener la fecha de publicación que el CSV no informa.
- (c) Solo las publicaciones del INDEC (xls/PDF), que es lo que cita la especificación v0.2.
- (d) API de series 323.1 (lo que hoy usa el ingester).

## Decisión
Opción (a): la capa convencional sale del CSV 323.1 de datos.gob.ar congelado en la descarga del 14-dic-2026,
SHA-256 `ed0af42f8b4b3628a46abeefaea6b55c9a65895dc2c62bb539dd00bd327eda97`, rotulado con fecha de descarga y hash (el CSV no informa fecha de publicación).
**No cubre:** agregar el anexo del INDEC como respaldo de la fecha de publicación (opción b) ni una edición nueva del CSV que cambie valores de 2024-T1; cualquiera de los dos requiere una ficha nueva que reemplace a esta.

## Fundamento / evidencia
- **La API es inestable:** en octubre mandaba **EBE y OINS nulos en todo el rango** e IMB nula desde 2019-T2 (`dry_run_ingester.txt`),
  lo que explicaba s = 0 en la app («Del excedente al atesoramiento», @cris, 25-oct-2026, §4, problema 1).
  El 14-dic-2026 la API ya trae las cinco variables completas (42 trimestres, 0 nulos) e **idénticas al CSV** (diferencia relativa máxima 2e-16).
  El problema no es el dato sino la dependencia de un servicio que cambió sin aviso: por eso se congela un archivo con hash y la API queda solo como control cruzado.
- El CSV 323.1 trae las cinco variables completas, 2016-T1 → 2026-T2 (42 trimestres), y cierra `VAB − (RTA + IMB + OINS + EBE)` = 0 en 2024-T1.
- **Edición estable:** la descarga del 14-dic-2026 tiene el mismo SHA-256 que la del 23-oct-2026 (`ed0af42f…7eda97`).
- **Contraste con otra serie oficial:** las participaciones calculadas del CSV coinciden con la serie 53.1 de la API en 2026-T2
  (EBE 44,71 %, RTA 42,94 %, OINS −0,88 % del VAB pb).
- El CSV no trae versión ni fecha de publicación; el `Last-Modified` HTTP es del portal.
- `sh_VBP_VAB_09_26.xls` (edición sep-2026) coincide **exactamente** con el VAB del CSV en los 42 trimestres comunes (Q6):
  por eso pasar de (a) a (b) no cambia los valores, solo agrega metadatos.

## Consecuencias
- Contrato: `fuentes.cgi_imo.via` = CSV, `publicacion` = «datos.gob.ar 323.1», `fecha_publicacion` = `no_informada` (fecha de descarga 2026-12-14), `archivo`, `sha256`.
- Código / commits: C4 (congelar el CSV en `data/congelado/`), C5 (parser), C8 (`crosscheck_api` puede cruzar las cinco variables, ya que la API volvió a traerlas).
- Tests: el motor falla si el SHA-256 del archivo congelado no coincide con el del contrato.
- UI / rotulado: «Fuente: INDEC vía datos.gob.ar, CSV 323.1, descargado 14-dic-2026» en Backtesting.

## Qué NO decide
VBP/CI (ficha VBP), aperturas M/N (ficha MN), horas y puestos (Q4). Tampoco cierra (b): el anexo se puede sumar después sin cambiar valores.

## Implementado en
— (pendiente C4: congelar el CSV en `data/congelado/` y completar `fuentes` del contrato)
