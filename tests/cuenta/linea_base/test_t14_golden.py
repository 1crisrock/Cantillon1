"""T14: golden de serve.py (--app c y --app b --source fiscal, período milei).

Fija la salida actual completa con un entorno sin red (ver scripts/generar_golden.py):
fixture CGI-IMO SINTÉTICO, COU y EPH no disponibles. Si un commit cambia la salida a
propósito, se regenera con `python3 scripts/generar_golden.py` y el diff se explica en el commit.
Se compara el texto serializado (sin tolerancias; también evita NaN != NaN).
"""
import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location("generar_golden", ROOT / "scripts" / "generar_golden.py")
gg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gg)


@pytest.mark.parametrize("caso", sorted(gg.CASOS))
def test_t14_salida_igual_al_golden(caso):
    esperado = (gg.GOLDEN_DIR / f"{caso}.json").read_text(encoding="utf-8")
    assert gg.generar(caso) == esperado
