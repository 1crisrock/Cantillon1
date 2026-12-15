"""Genera los golden de T14 (solo desarrollo; no lo usa la app).

    python3 scripts/generar_golden.py

Ejecuta python.serve en el mismo proceso, en un entorno sin red ni cachés:
  - CANTILLON_PREFER_API=0 (no consulta localhost:3000) y sin EPH_DATA_DIR;
  - indec_ingester.fetch_all_series -> fixture SINTÉTICO (golden/fixture_cgi_imo.json);
  - cou_ingester.download_and_parse_cou -> RuntimeError (COU no disponible);
  - eph_processor.get_eph_for_period / get_eph_quarterly -> None / [] (EPH no disponible).
Quita las claves volátiles (CLAVES_VOLATILES) y escribe un JSON por caso en golden/.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import pathlib
import sys
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

GOLDEN_DIR = ROOT / "tests" / "cuenta" / "linea_base" / "golden"
FIXTURE = GOLDEN_DIR / "fixture_cgi_imo.json"

CASOS = {
    "app_c_milei_nominal": ["--app", "c", "--period", "milei", "--mode", "nominal"],
    "app_b_milei_nominal_fiscal": ["--app", "b", "--period", "milei", "--mode", "nominal",
                                   "--source", "fiscal"],
}

# Claves que cambian entre corridas o entre máquinas (timestamps, rutas).
CLAVES_VOLATILES: set[str] = set()


def _fixture_series():
    series = json.loads(FIXTURE.read_text(encoding="utf-8"))["series"]
    return {aid: [tuple(obs) for obs in obs_list] for aid, obs_list in series.items()}


def _cou_no_disponible(*args, **kwargs):
    raise RuntimeError("COU no disponible (golden T14)")


@contextlib.contextmanager
def entorno_determinista():
    env = {k: v for k, v in os.environ.items() if k != "EPH_DATA_DIR"}
    env["CANTILLON_PREFER_API"] = "0"
    with contextlib.ExitStack() as stack:
        stack.enter_context(mock.patch.dict(os.environ, env, clear=True))
        stack.enter_context(mock.patch("python.indec_ingester.fetch_all_series", _fixture_series))
        stack.enter_context(mock.patch("python.cou_ingester.download_and_parse_cou", _cou_no_disponible))
        stack.enter_context(mock.patch("python.eph_processor.get_eph_for_period", lambda *a, **k: None))
        stack.enter_context(mock.patch("python.eph_processor.get_eph_quarterly", lambda *a, **k: []))
        yield


def normalizar(obj):
    if isinstance(obj, dict):
        return {k: normalizar(v) for k, v in obj.items() if k not in CLAVES_VOLATILES}
    if isinstance(obj, list):
        return [normalizar(v) for v in obj]
    return obj


def ejecutar(argv: list[str]) -> dict:
    """Salida cruda de python.serve (sin normalizar)."""
    from python import serve
    buf = io.StringIO()
    with entorno_determinista(), contextlib.redirect_stdout(buf):
        serve.main(argv)
    return json.loads(buf.getvalue())


def serializar(obj) -> str:
    return json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def generar(caso: str) -> str:
    return serializar(normalizar(ejecutar(CASOS[caso])))


def main() -> None:
    for caso in CASOS:
        destino = GOLDEN_DIR / f"{caso}.json"
        destino.write_text(generar(caso), encoding="utf-8")
        print(f"escrito {destino.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
