# Despliegue en Google Cloud Run

La app corre en Cloud Run como un solo contenedor con Node (Next.js) y Python (los motores).
Así resolvemos IMD-39: en la producción de Emergent no hay `python3`, y las pestañas Marxian Accounts,
Fiscal Redistribution y Backtesting fallan. El `Dockerfile` está en la raíz del repo.

Cada merge a `main` se publica solo. Nadie escribe en el repo desde Google Cloud.

## Una sola vez: proyecto y servicio (consola web)

1. **Proyecto nuevo, misma cuenta de facturación.** En https://console.cloud.google.com, el selector de proyectos
   → *New project* → nombre `cantillon-tracker` → *Billing account*: la de Socialfauna.
   Conviene un proyecto aparte del CRM: permisos, costos y servicios no se mezclan, y borrarlo no toca nada del CRM.
2. **Alerta de presupuesto.** *Billing* → *Budgets & alerts* → *Create budget* → proyecto `cantillon-tracker`,
   monto USD 5 por mes, avisos al 50 %, 90 % y 100 %. A este volumen debería quedar dentro de la capa gratuita.
3. **Crear el servicio.** *Cloud Run* → *Deploy container* → *Service* →
   **Continuously deploy from a repository (source or function)** → *Set up with Cloud Build*:
   - *Repository provider*: GitHub → autorizar → repositorio `1crisrock/Cantillon1`.
   - *Branch*: `^main$`.
   - *Build type*: **Dockerfile**, ubicación `/Dockerfile`.
   La consola ofrece activar las APIs que falten (Cloud Run, Cloud Build, Artifact Registry): aceptar.
4. **Configuración del servicio:**
   - *Service name*: `cantillon-tracker`.
   - *Region*: `us-central1` (la capa gratuita se calcula con precios Tier 1).
   - *Authentication*: **Allow public access**, para que Pablo entre con el link. Son datos públicos del INDEC.
   - *Billing*: *Request-based*. *Minimum instances*: 0. *Maximum instances*: 2.
   - *Container* → *Resources*: memoria **1 GiB**, CPU 1. *Request timeout*: 120 s.
   - *Container port*: 8080 (ya lo define el `Dockerfile`).
   - Variables de entorno: ninguna obligatoria. `MONGO_URL` es opcional (ver abajo).
5. *Create*. El primer build tarda unos minutos. Al terminar, la consola muestra la URL `https://cantillon-tracker-….run.app`.

## Verificación después de cada deploy

| Abrir | Esperado |
| --- | --- |
| `/api/python/health` | JSON con `"engine":"ready"` |
| `/?view=marxian`, período milei | s′, c/v y p′ en «Not available»; selector «INDEC CGI \| Fiscal flows (reclassified)» |
| `/?view=marxian`, período Kirchner, INDEC CGI | tabla con «CGI-IMO no disponible… sin pasar a flujos fiscales» |
| Backtesting, 2024-Q1 | «AUDIT OK» y fila «c · v · s · s/v · c/v · p′ — No disponible» |
| Fiscal Redistribution | carga sin error |

Probado el 17-dic-2026 fuera del contenedor, con la misma disposición de archivos que copia el `Dockerfile`:
las cuatro rutas de los motores, el backtest y la portada responden 200.

## Mongo (opcional)

Sin `MONGO_URL` la app funciona: el BCRA en vivo va sin caché y, si el BCRA no responde, usa los valores
del dataset embebido. Solo falla `/api/cgi-imo/summary`, que alimenta tres tarjetas viejas de Marxian Accounts
(«RTA % VAB», «EBE % VAB», «IMO Jobs»), y la propuesta es sacarlas.
Si más adelante hace falta caché: un cluster gratuito de MongoDB Atlas, y su cadena de conexión como `MONGO_URL`
(mejor guardada en *Secret Manager* que como variable en texto plano).

## Costos

Cloud Run cobra por uso y se apaga sin visitas (instancias mínimas en 0). La primera visita después de un rato
tarda unos segundos en arrancar. Cloud Build y Artifact Registry tienen capa gratuita; las imágenes viejas
se pueden borrar desde Artifact Registry si ocupan espacio.

## Alternativa por línea de comandos

```
gcloud config set project cantillon-tracker
gcloud run deploy cantillon-tracker --source . --region us-central1 \
  --allow-unauthenticated --memory 1Gi --cpu 1 --timeout 120 --min-instances 0 --max-instances 2
```

Sirve para un deploy manual desde una copia local. El deploy continuo desde GitHub se configura en la consola (paso 3).
