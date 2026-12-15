"""Hace importable la raíz del repo (python/, scripts/) desde tests/cuenta/linea_base/."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
