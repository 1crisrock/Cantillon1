#!/usr/bin/env bash
# Alta de Cantillon Tracker en Cloud Run con gcloud (ver docs/despliegue_cloud_run.md).
# Uso: PROJECT=cantillon-tracker-sf BILLING=XXXXXX-XXXXXX-XXXXXX bash scripts/cloud_run_setup.sh
# Correr desde la raíz de una copia actualizada de main. Cada paso se puede repetir sin romper nada.
set -euo pipefail
: "${PROJECT:?definí PROJECT (ID único en Google Cloud, p. ej. cantillon-tracker-sf)}"
: "${BILLING:?definí BILLING (gcloud billing accounts list)}"
REGION=us-central1
SERVICE=cantillon-tracker
REPO=cantillon

# 1) Proyecto aparte, con la cuenta de facturación de Socialfauna
gcloud projects describe "$PROJECT" >/dev/null 2>&1 || gcloud projects create "$PROJECT" --name="Cantillon Tracker"
gcloud billing projects link "$PROJECT" --billing-account="$BILLING"
gcloud config set project "$PROJECT"
NUMBER=$(gcloud projects describe "$PROJECT" --format='value(projectNumber)')

# 2) APIs
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com \
  secretmanager.googleapis.com billingbudgets.googleapis.com

# 3) Repositorio de imágenes
gcloud artifacts repositories describe "$REPO" --location="$REGION" >/dev/null 2>&1 || \
  gcloud artifacts repositories create "$REPO" --repository-format=docker --location="$REGION"

# 4) Permisos de la cuenta de servicio que usa Cloud Build para construir y publicar
SA="${NUMBER}-compute@developer.gserviceaccount.com"
for ROLE in roles/run.admin roles/iam.serviceAccountUser roles/artifactregistry.writer roles/logging.logWriter; do
  gcloud projects add-iam-policy-binding "$PROJECT" --member="serviceAccount:$SA" --role="$ROLE" --condition=None >/dev/null
done

# 5) Primer deploy desde esta copia (usa el Dockerfile)
gcloud run deploy "$SERVICE" --source . --region "$REGION" --allow-unauthenticated \
  --memory 1Gi --cpu 1 --timeout 120 --min-instances 0 --max-instances 2

echo "URL: $(gcloud run services describe "$SERVICE" --region "$REGION" --format='value(status.url)')"
echo "Siguiente: alerta de presupuesto y deploy continuo (docs/despliegue_cloud_run.md, sección gcloud)."
