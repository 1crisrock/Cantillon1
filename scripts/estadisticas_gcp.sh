#!/usr/bin/env bash
# Estadísticas de uso sin IPs en Google Cloud (docs/estadisticas.md). Se corre una vez; repetirlo no duplica nada.
#   PROJECT=cantillon-tracker-sf bash scripts/estadisticas_gcp.sh
# 1) Deja de guardar el registro de pedidos de Cloud Run, que trae la IP de cada visita.
# 2) Crea dos contadores a partir de lo que escribe la app (lib/medicion.js).
# 3) Crea el panel «IMDEC · Uso de la app».
set -euo pipefail
PROJECT="${PROJECT:-cantillon-tracker-sf}"
SERVICE="${SERVICE:-cantillon-tracker}"
PANEL="IMDEC · Uso de la app"
TMP="$(mktemp -d)"
g() { gcloud --project="$PROJECT" --quiet "$@"; }

echo "Proyecto: $PROJECT · Servicio: $SERVICE"
g services enable logging.googleapis.com monitoring.googleapis.com

if g logging sinks describe _Default --format='value(exclusions[].name)' | grep -q 'sin-ip'; then
  echo "1) El registro con IPs ya estaba desactivado."
else
  g logging sinks update _Default \
    --add-exclusion="name=sin-ip,description=Pedidos de Cloud Run: traen la IP de cada visita,filter=resource.type=\"cloud_run_revision\" AND LOG_ID(\"run.googleapis.com/requests\")"
  echo "1) Desde ahora no se guarda la IP de las visitas. Lo anterior se borra solo al vencer (30 días)."
fi

contador() { # nombre, evento, descripción, etiquetas…
  local nombre="$1" evento="$2" desc="$3"; shift 3
  python3 - "$SERVICE" "$nombre" "$evento" "$desc" "$@" > "$TMP/$nombre.json" <<'PY'
import json, sys
servicio, nombre, evento, desc, *etiquetas = sys.argv[1:]
print(json.dumps({
    "name": nombre, "description": desc,
    "filter": f'resource.type="cloud_run_revision" AND resource.labels.service_name="{servicio}" AND jsonPayload.evento="{evento}"',
    "metricDescriptor": {"metricKind": "DELTA", "valueType": "INT64", "unit": "1",
                         "labels": [{"key": e, "valueType": "STRING"} for e in etiquetas]},
    "labelExtractors": {e: f"EXTRACT(jsonPayload.{e})" for e in etiquetas}}, ensure_ascii=False))
PY
  if g logging metrics describe "$nombre" >/dev/null 2>&1; then
    g logging metrics update "$nombre" --config-from-file="$TMP/$nombre.json"
  else
    g logging metrics create "$nombre" --config-from-file="$TMP/$nombre.json"
  fi
}
contador imdec_visitas visita "Pestañas abiertas en la app, sin IP" vista idioma dispositivo entrada origen
contador imdec_tutor tutor "Preguntas al tutor, sin su contenido" idioma
echo "2) Contadores listos."

if [ -n "$(g monitoring dashboards list --filter="displayName='$PANEL'" --format='value(name)')" ]; then
  echo "3) El panel ya existía."
else
  python3 - "$PANEL" > "$TMP/panel.json" <<'PY'
import json, sys
def grafico(titulo, metrica, grupo=None, filtro=""):
    agg = {"alignmentPeriod": "86400s", "perSeriesAligner": "ALIGN_DELTA", "crossSeriesReducer": "REDUCE_SUM"}
    if grupo:
        agg["groupByFields"] = [f'metric.label."{grupo}"']
    f = f'metric.type="logging.googleapis.com/user/{metrica}" resource.type="cloud_run_revision"{filtro}'
    return {"title": titulo, "xyChart": {"dataSets": [{"plotType": "STACKED_BAR", "targetAxis": "Y1", "minAlignmentPeriod": "86400s",
            "timeSeriesQuery": {"timeSeriesFilter": {"filter": f, "aggregation": agg}}}], "yAxis": {"scale": "LINEAR"}}}
entrada = ' metric.label."entrada"="si"'
w = [grafico("Visitas por día", "imdec_visitas", filtro=entrada),
     grafico("Pestañas abiertas por día", "imdec_visitas", "vista"),
     grafico("Desde dónde llegan", "imdec_visitas", "origen", entrada),
     grafico("Celular o computadora", "imdec_visitas", "dispositivo", entrada),
     grafico("Idioma", "imdec_visitas", "idioma", entrada),
     grafico("Preguntas al tutor", "imdec_tutor", "idioma")]
print(json.dumps({"displayName": sys.argv[1], "gridLayout": {"columns": "2", "widgets": w}}, ensure_ascii=False))
PY
  g monitoring dashboards create --config-from-file="$TMP/panel.json" >/dev/null
  echo "3) Panel creado."
fi
echo "Listo: https://console.cloud.google.com/monitoring/dashboards?project=$PROJECT"
