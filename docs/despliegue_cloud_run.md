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

## Todo con gcloud

Desde tu PC, en la raíz de una copia actualizada de `main` (`git checkout main && git pull`).
Una sola vez: `gcloud auth login`.

**1. Proyecto, APIs, permisos y primer deploy.** El ID de proyecto es único en todo Google Cloud: si
`cantillon-tracker` está tomado, usá otro (p. ej. `cantillon-tracker-sf`).

```
gcloud billing accounts list                      # copiá el ACCOUNT_ID de la cuenta de Socialfauna
PROJECT=cantillon-tracker-sf BILLING=XXXXXX-XXXXXX-XXXXXX bash scripts/cloud_run_setup.sh
```

El script crea el proyecto, lo vincula a la facturación, activa las APIs, crea el repositorio de imágenes,
da permisos a la cuenta de servicio de Cloud Build y hace el primer deploy. Al final imprime la URL.

**2. Alerta de presupuesto.** El monto va en la moneda de la cuenta de facturación: mirala con
`gcloud billing accounts describe $BILLING --format='value(currencyCode)'` y ajustá `5USD` si es otra.

```
gcloud billing budgets create --billing-account=$BILLING --display-name="cantillon-tracker" \
  --budget-amount=5USD --filter-projects=projects/$PROJECT \
  --threshold-rule=percent=0.5 --threshold-rule=percent=0.9 --threshold-rule=percent=1.0
```

**3. Deploy continuo desde GitHub.** Es el único paso que pide el navegador una vez, para autorizar a Google
a leer el repo.

```
REGION=us-central1
NUMBER=$(gcloud projects describe $PROJECT --format='value(projectNumber)')
gcloud projects add-iam-policy-binding $PROJECT --condition=None \
  --member="serviceAccount:service-$NUMBER@gcp-sa-cloudbuild.iam.gserviceaccount.com" \
  --role=roles/secretmanager.admin
gcloud builds connections create github cantillon-gh --region=$REGION
#   → abre el link que imprime, autorizá e instalá la app de Google Cloud Build en 1crisrock/Cantillon1
#   → repetí el comando "describe" hasta que diga installationState: COMPLETE:
gcloud builds connections describe cantillon-gh --region=$REGION
gcloud builds repositories create cantillon1 --region=$REGION --connection=cantillon-gh \
  --remote-uri=https://github.com/1crisrock/Cantillon1.git
gcloud builds triggers create github --name=deploy-main --region=$REGION \
  --repository=projects/$PROJECT/locations/$REGION/connections/cantillon-gh/repositories/cantillon1 \
  --branch-pattern='^main$' --build-config=cloudbuild.yaml \
  --service-account=projects/$PROJECT/serviceAccounts/$NUMBER-compute@developer.gserviceaccount.com
```

Desde ahí, cada merge a `main` corre `cloudbuild.yaml`: construye la imagen, la sube y publica una revisión.
Si hay dos merges seguidos, solo publica el último commit de `main`: la publicación del más viejo se saltea y lo dice en su registro.
Por eso, para volver a una versión anterior no sirve repetir una publicación vieja: se elige la revisión en Cloud Run o se revierte el commit.
Para probar el trigger sin mergear nada: `gcloud builds triggers run deploy-main --region=$REGION --branch=main`.

## Dominio corto: `imdec.ai4x.work` (Firebase Hosting)

Firebase Hosting pone una dirección corta delante de Cloud Run y reenvía todo al servicio `cantillon-tracker`.
La configuración está en `deploy/firebase/` (fuera del código de la app). Se publica una sola vez: la app sigue
actualizándose con cada merge a `main`, porque Firebase solo reenvía.

**1. Firebase en el mismo proyecto y primer deploy** (desde tu PC, en `~/Cantillon1`):

```
npm install -g firebase-tools
firebase login
firebase projects:addfirebase cantillon-tracker-sf
cd deploy/firebase
firebase deploy --only hosting
```

Al terminar queda andando en `https://cantillon-tracker-sf.web.app`.

**2. Subdominio propio.** En https://console.firebase.google.com → proyecto `cantillon-tracker-sf` → *Hosting* →
*Add custom domain* → `imdec.ai4x.work`. La consola muestra los registros DNS (uno TXT para verificar el dominio
y los A o CNAME para el subdominio): cargarlos tal cual en el proveedor DNS de `ai4x.work`.
El certificado HTTPS se emite solo; puede tardar desde minutos hasta 24 h.

Notas:
- Las rutas de la API responden con `Cache-Control: no-store`, así que la CDN de Firebase no guarda datos viejos.
- Firebase corta los pedidos reenviados a Cloud Run a los 60 s; los motores tardan entre 1 y 10 s.
- Si se cambia el nombre o la región del servicio, actualizar `deploy/firebase/firebase.json` y volver a correr `firebase deploy --only hosting`.
