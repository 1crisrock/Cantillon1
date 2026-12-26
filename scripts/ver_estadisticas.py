"""Muestra los contadores de uso de la app (docs/estadisticas.md). Solo lee. Correr en Cloud Shell:
    python3 scripts/ver_estadisticas.py [días]
"""
import datetime as dt
import json
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

PROYECTO = "cantillon-tracker-sf"
DIARIO = {"aggregation.alignmentPeriod": "86400s", "aggregation.perSeriesAligner": "ALIGN_DELTA",
          "aggregation.crossSeriesReducer": "REDUCE_SUM"}


def consultar(metrica, desde, token, **agregacion):
    ahora = dt.datetime.now(dt.timezone.utc)
    q = {"filter": f'metric.type="logging.googleapis.com/user/{metrica}" resource.type="cloud_run_revision"',
         "interval.startTime": (ahora - desde).strftime("%Y-%m-%dT%H:%M:%SZ"),
         "interval.endTime": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"), **agregacion}
    url = f"https://monitoring.googleapis.com/v3/projects/{PROYECTO}/timeSeries?" + urllib.parse.urlencode(q)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})) as r:
            return json.load(r).get("timeSeries", [])
    except urllib.error.HTTPError as e:
        sys.exit(f"{metrica}: {json.load(e)['error']['message']}")


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    token = subprocess.run(["gcloud", "auth", "print-access-token"], capture_output=True, text=True, check=True).stdout.strip()
    for m in ("imdec_visitas", "imdec_tutor"):
        print(f"== {m}, últimos {dias} días")
        for s in consultar(m, dt.timedelta(days=dias), token):
            n = sum(int(p["value"]["int64Value"]) for p in s["points"])
            if n:
                print(f"{n:5d}  {' '.join(f'{k}={v}' for k, v in sorted(s['metric'].get('labels', {}).items()) if k != 'log')}")
        for nombre, d in (("1 hora", dt.timedelta(hours=1)), ("7 días", dt.timedelta(days=7))):
            r = consultar(m, d, token, **DIARIO)
            print(f"   por día, ventana de {nombre}:", [p["value"]["int64Value"] for s in r for p in s["points"]] or "sin puntos")


if __name__ == "__main__":
    main()
