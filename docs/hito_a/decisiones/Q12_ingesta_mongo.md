# Q12 — Ingesta a Mongo (`cgi_imo`)

- **Estado:** aprobada
- **Fecha:** 2026-12-15
- **Decidieron:** Pablo, Cristian
- **Aprobación registrada:** Cristian (2026-12-15, propuesta enviada a Pablo) · Pablo (2026-12-15, WhatsApp)

## Pregunta
¿Se mantiene la ingesta de la CGI a la colección Mongo `cgi_imo` o se retira en favor de los archivos congelados?
Origen: `04_preguntas_abiertas.md` (Q12, Q14); insumos en `sesion1_borrador.md` («Q14 / Q12»).

## Opciones consideradas
- (a) Mantenerla para App B y los endpoints `/api/cgi-imo*`; la cuenta no la lee.
- (b) Retirarla en C10; App B y el panel de series pasan a leer del motor.
- (c) Mantener solo lectura (sin ingesta automática a los 7 días).

## Decisión
Opción (a): se mantiene la ingesta a la colección `cgi_imo` para los paneles actuales y los endpoints `/api/cgi-imo*`;
la cuenta de referencia no la lee. Se revisa en C10.
**No cubre:** el comportamiento en producción, donde hoy no corre Python (ver `ESTADO.md`).

## Fundamento / evidencia
- La regla 14 de `AGENTS.md` ya excluye a la cuenta de referencia de Mongo (el motor lee `data/congelado/` y no descarga nada).
- `GET /api/cgi-imo` corre el ingester si la colección está vacía o vieja y, si falla, sirve lo que haya (patrón H10).
- El puente `app/api/python/[[...path]]/route.js` lanza el motor con `CANTILLON_PREFER_API=0`: App B, tal como la usa la UI, **no lee Mongo**.
- Hoy la colección solo la leen `/api/cgi-imo` y `/api/cgi-imo/summary`; `MarxianView.jsx` muestra `payload.raw.cgi_imo`, que no viene de Mongo.

## Consecuencias
- Contrato: ninguna (la cuenta no usa Mongo en ninguna opción).
- Código / commits: C10 (`app/api/[[...path]]/route.js`, `data_loader.py`).
- Tests: —
- UI / rotulado: panel de series INDEC de Marxian Accounts.

## Qué NO decide
La fuente de la cuenta (Q3).

## Implementado en
—
