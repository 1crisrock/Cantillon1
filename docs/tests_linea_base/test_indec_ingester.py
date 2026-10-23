"""Línea base de python/indec_ingester.py (T05, T06, T07)."""
import pytest

from python import indec_ingester as ing


@pytest.mark.xfail(strict=True, reason="H11: '_PCT_' nunca coincide con RTA_PCT; hoy sale ARS_millions")
def test_t05_unidad_de_series_en_porcentaje():
    docs = ing.normalize_observations({"53.1_TRTA_0_0_37": [("2024-Q1", 47.5)]})
    assert docs[0]["variable"] == "RTA_PCT"
    assert docs[0]["unit"] == "percent"


def test_t06_publication_date_fija():
    """H12: toda observación declara la publicación de julio de 2024, sin importar cuándo se descargó."""
    docs = ing.normalize_observations({
        "323.1_TOTAL_GENE_PB__20": [("2024-Q1", 1.0), ("2026-Q1", 2.0)],
    })
    assert {d["publication_date"] for d in docs} == {"2024-07-16"}


def test_t07_nulos_se_descartan_sin_aviso(monkeypatch):
    """H14: un valor None de la API no genera error ni warning; la serie simplemente queda corta."""
    def fake_batch(api_ids, timeout=30):
        row = ["2024-01-01"] + [1.0 if i == 0 else None for i, _ in enumerate(api_ids)]
        meta = [{}] + [{"field": {"id": a}} for a in api_ids]
        return {"data": [row], "meta": meta}
    monkeypatch.setattr(ing, "_fetch_series_batch", fake_batch)

    out = ing.fetch_all_series()
    primeras = [aid for aid, obs in out.items() if obs]
    vacias = [aid for aid, obs in out.items() if not obs]
    assert len(primeras) == 2 and len(vacias) == len(out) - 2   # una por lote; el resto, vacías sin aviso
