"""CLI bridge — runs the three Python metric engines and emits UI-ready JSON.

Used by the Next.js route (app/api/python/[...path]/route.js) as a subprocess:

    python3 -m python.serve --app a --period milei --mode nominal
    python3 -m python.serve --app all --period all --mode usd
    python3 -m python.serve --app c --period kirchner --accumulation-rate 0.6
    python3 -m python.serve --app b --period milei --eph-dir /path/to/eph/files
    python3 -m python.serve --app cuenta

Emits a single JSON document on stdout:
    {"engine": ..., "period": ..., "mode": ..., "payload": {charts, kpis, sankey, raw}}
On failure it still emits one JSON document, {"error": {"tipo", "mensaje", ...}}, and exits with
code 2 (parametros invalidos) or 1 (error del motor): never raw stdout/stderr (H22).
Allowed values live in python/puente_contrato.json, shared with the API route.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import data_loader
from . import cantillon_metrics
from . import marxian_metrics
from . import reproduction_metrics
from . import payloads
from .cuenta import contrato as cuenta_contrato
from .cuenta import convencional as cuenta_convencional
from .cuenta import fuentes as cuenta_fuentes

PUENTE = json.loads((Path(__file__).with_name("puente_contrato.json")).read_text(encoding="utf-8"))


def app_a(period: str, mode: str) -> tuple[dict, list[dict]]:
    ds = data_loader.DataSource()
    report = cantillon_metrics.compute_all(period, mode, ds)
    series = ds.timeseries(period, mode)
    flows = ds.fiscal_flows(period, mode)
    return payloads.build_app_a(period, mode, report, series, flows), ds.warnings


def app_b(period: str, mode: str, real_term: float = 100,
          source: str = "cgi_imo", imb_alpha: float = 0.5) -> tuple[dict, list[dict]]:
    ds = data_loader.DataSource()
    report = marxian_metrics.compute_all(period, "nominal", ds,
                                        source=source, imb_alpha=imb_alpha)
    flows = ds.fiscal_flows(period, "nominal")
    return payloads.build_app_b(period, mode, report, flows, real_term, imb_alpha), report["warnings"]


def app_c(period: str, mode: str, accumulation_rate: float) -> tuple[dict, list[dict]]:
    ds = data_loader.DataSource()
    report = reproduction_metrics.compute_all(period, mode, accumulation_rate, ds)
    return payloads.build_app_c(period, mode, report), report["warnings"]


def app_cuenta() -> tuple[dict, list[dict]]:
    """Estado de la cuenta de referencia 2024-T1: contrato, fuentes congeladas e indicadores.

    Los valores los calcula el motor C6, validado para 2024-T1 (ficha VAL), y los publica python/cuenta/convencional.py. Si el contrato, una
    fuente o un control falla, ningún indicador trae valor y `participacion` sale en None. Acá no se calcula nada.
    """
    c = cuenta_contrato.cargar()
    errores = cuenta_contrato.validar(c)
    fuentes = {}
    for clave in cuenta_fuentes._entradas(c):
        try:
            f = cuenta_fuentes.verificar(c, clave)
            fuentes[clave] = {"ok": True, "archivo": str(f.ruta.relative_to(cuenta_fuentes.RAIZ)),
                              "version": f.version}
        except cuenta_fuentes.FuenteError as e:
            fuentes[clave] = {"ok": False, "error": str(e)}
    warnings = [{"fuente": k, "error": v["error"]} for k, v in fuentes.items() if not v["ok"]]
    cuenta = participacion = None
    if not errores and not warnings:
        try:
            cuenta, participacion = cuenta_convencional.publicar()
        except Exception as e:  # noqa: BLE001 — no se oculta: va al aviso, y los indicadores salen sin valor
            warnings.append({"motor": "C6", "error": f"{type(e).__name__}: {e}"})
    indicadores = {}
    for nombre, ind in (c.get("indicadores") or {}).items():
        if ind.get("estado") == "no_disponible":
            indicadores[nombre] = {"valor": None, "estado": "no_disponible", "requiere": ind.get("requiere")}
        elif cuenta:
            indicadores[nombre] = cuenta.indicadores[nombre]
        else:
            indicadores[nombre] = {"valor": None, "estado": "bloqueado", "tipo": ind.get("estado"),
                                   "requiere": ["contrato válido, fuentes verificadas y controles en orden"]}
    payload = {
        "cuenta": c.get("cuenta"), "version_contrato": c.get("version"), "periodo": c.get("periodo"),
        "contrato": {"valido": not errores, "errores": errores},
        "fuentes": fuentes,
        "indicadores": indicadores,
        "participacion": participacion,
        "motor": {**cuenta.validacion, "tarea": "C6"} if cuenta else {"estado": "bloqueado", "tarea": "C6"},
    }
    return payload, warnings


def emit(app: str, period: str, mode: str, accumulation_rate: float,
         real_term: float, source: str = "cgi_imo", imb_alpha: float = 0.5) -> dict:
    runs = {
        "a": lambda: app_a(period, mode),
        "b": lambda: app_b(period, mode, real_term, source, imb_alpha),
        "c": lambda: app_c(period, mode, accumulation_rate),
    }
    if app == "cuenta":
        payload, warnings = app_cuenta()
        return {"engine": "cuenta", "periodo": payload["periodo"], "payload": payload, "warnings": warnings}
    if app == "all":
        payload, warnings = {}, []
        for key, run in runs.items():
            payload[key], app_warnings = run()
            warnings += [{"app": key, **w} for w in app_warnings]
    else:
        payload, warnings = runs[app]()
    return {"engine": f"app-{app}", "period": period, "mode": mode,
            "real_term": real_term, "source": source, "imb_alpha": imb_alpha,
            "payload": payload, "warnings": warnings}


class ErrorDeParametros(SystemExit):
    """Parámetro inválido. Hereda de SystemExit (código 2) para que argparse y los tests lo traten igual."""

    def __init__(self, mensaje: str):
        super().__init__(2)
        self.mensaje = mensaje


class _Parser(argparse.ArgumentParser):
    def error(self, message):            # argparse escribiría el uso en stderr: queremos JSON
        raise ErrorDeParametros(message)


def parse_args(argv=None):
    d = PUENTE["defaults"]
    parser = _Parser(description="Cantillon Python engine bridge")
    parser.add_argument("--app", choices=PUENTE["apps"], default=d["app"])
    parser.add_argument("--period", choices=PUENTE["periods"], default=d["period"])
    parser.add_argument("--mode", choices=PUENTE["modes"], default=d["mode"])
    parser.add_argument("--accumulation-rate", type=float, default=d["accumulation_rate"])
    parser.add_argument("--real-term", type=float, default=d["real_term"])
    parser.add_argument("--source", choices=PUENTE["sources"], default=d["source"],
                        help=PUENTE["descripcion"]["source"])
    parser.add_argument("--imb-alpha", type=float, default=d["imb_alpha"],
                        help=PUENTE["descripcion"]["imb_alpha"])
    parser.add_argument("--eph-dir", type=str, default=None,
                        help="Directory containing EPH microdata TXT files (personas + hogares)")
    args = parser.parse_args(argv)
    for nombre, (lo, hi) in PUENTE["rangos"].items():
        valor = getattr(args, nombre)
        if not (lo <= valor <= hi):
            raise ErrorDeParametros(f"{nombre} debe estar en [{lo}, {hi}] (vino {valor})")
    return args


def _emitir_error(tipo: str, mensaje: str, **extra) -> None:
    sys.stdout.write(json.dumps({"error": {"tipo": tipo, "mensaje": mensaje, **extra}}, allow_nan=False))


def main(argv=None) -> int:
    try:
        args = parse_args(argv)
    except ErrorDeParametros as e:
        _emitir_error("parametros_invalidos", e.mensaje)
        return 2
    # Set EPH data directory for the engines to pick up
    if args.eph_dir:
        os.environ["EPH_DATA_DIR"] = args.eph_dir
    try:
        result = emit(args.app, args.period, args.mode, args.accumulation_rate,
                      args.real_term, args.source, args.imb_alpha)
        # dumps before writing: NaN/inf must fail before any partial output (H23)
        salida = json.dumps(result, allow_nan=False)
    except Exception as e:  # no se silencia: sale estructurado, con su clase, y código 1
        _emitir_error("error_motor", str(e), clase=type(e).__name__, app=args.app, period=args.period)
        return 1
    sys.stdout.write(salida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
