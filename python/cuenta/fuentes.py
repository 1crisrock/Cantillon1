"""Lector de fuentes congeladas (C5, regla 14): verifica el SHA-256 antes de entregar un archivo.

El motor no descarga nada. Si el hash del archivo no coincide con el del contrato,
`FuenteError` y el motor no arranca.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


class FuenteError(Exception):
    pass


@dataclass(frozen=True)
class FuenteVerificada:
    clave: str
    ruta: Path
    sha256: str

    @property
    def version(self) -> str:
        """Identificador de versión que llevan los `Valor` leídos de esta fuente."""
        return f"{self.clave}@{self.sha256[:12]}"


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 16), b""):
            h.update(bloque)
    return h.hexdigest()


def _entradas(contrato: dict) -> dict[str, dict]:
    """Aplana `fuentes`: las que tienen `archivos` (crosscheck_api) aportan una entrada por archivo."""
    out: dict[str, dict] = {}
    for clave, f in (contrato.get("fuentes") or {}).items():
        if "archivos" in f:
            for sub, e in f["archivos"].items():
                out[f"{clave}.{sub}"] = e
        else:
            out[clave] = f
    return out


def verificar(contrato: dict, clave: str, raiz: Path = RAIZ) -> FuenteVerificada:
    entradas = _entradas(contrato)
    if clave not in entradas:
        raise FuenteError(f"fuente {clave!r} no declarada en el contrato")
    e = entradas[clave]
    archivo, esperado = e.get("archivo"), e.get("sha256")
    if not archivo or not esperado or "PENDIENTE" in (archivo, esperado):
        raise FuenteError(f"fuente {clave!r} sin archivo o sin sha256 en el contrato")
    ruta = raiz / archivo
    if not ruta.exists():
        raise FuenteError(f"fuente {clave!r}: no existe {archivo}")
    real = sha256(ruta)
    if real != esperado:
        raise FuenteError(f"fuente {clave!r}: SHA-256 de {archivo} es {real[:12]}…, el contrato dice {esperado[:12]}…")
    return FuenteVerificada(clave, ruta, real)


def verificar_todas(contrato: dict, raiz: Path = RAIZ) -> dict[str, FuenteVerificada]:
    return {clave: verificar(contrato, clave, raiz) for clave in _entradas(contrato)}
