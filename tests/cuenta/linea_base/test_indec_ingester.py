"""Línea base de python/indec_ingester.py (T05, T06, T07).

Invertidos en C3: T05 (H11, sin xfail), T06 (H12), T07 (H14).
"""
import logging

from python import indec_ingester as ing


def test_t05_unidad_de_series_en_porcentaje():
    """H11 (corregido en C3): RTA_PCT se declara en percent."""
    docs = ing.normalize_observations({"53.1_TRTA_0_0_37": [("2024-Q1", 47.5)]})
    assert docs[0]["variable"] == "RTA_PCT"
    assert docs[0]["unit"] == "percent"


def test_t05b_unidades_de_imo_jobs_y_niveles():
    """C3: IMO_JOBS en miles de puestos (la API se contradice; decisión de Cristian);
    las series de nivel siguen en millones de pesos corrientes a precios básicos."""
    docs = ing.normalize_observations({
        "324.1_TOTAL_GENEAJO__29": [("2024-Q1", 22421.8)],
        "323.1_TOTAL_GENE_PB__20": [("2024-Q1", 1.0)],
    })
    por_var = {d["variable"]: (d["unit"], d["current_or_constant_prices"], d["price_basis"]) for d in docs}
    assert por_var == {
        "IMO_JOBS": ("thousands_of_jobs", "n/a", "n/a"),
        "VAB_pb": ("ARS_millions", "current", "basic_prices"),
    }


def test_t06_publication_date_nula():
    """H12 (invertido en C3): la API no expone la fecha de publicación -> None, no una fecha escrita a mano."""
    docs = ing.normalize_observations({
        "323.1_TOTAL_GENE_PB__20": [("2024-Q1", 1.0), ("2026-Q1", 2.0)],
    })
    assert {d["publication_date"] for d in docs} == {None}


def test_t07_nulos_descartados_con_warning(monkeypatch, caplog):
    """H14 (invertido en C3): los None de la API se siguen descartando, pero cada serie afectada
    deja un warning con su api_id y la cantidad de nulos."""
    def fake_batch(api_ids, timeout=30):
        row = ["2024-01-01"] + [1.0 if i == 0 else None for i, _ in enumerate(api_ids)]
        meta = [{}] + [{"field": {"id": a}} for a in api_ids]
        return {"data": [row], "meta": meta}
    monkeypatch.setattr(ing, "_fetch_series_batch", fake_batch)

    with caplog.at_level(logging.WARNING, logger=ing.__name__):
        out = ing.fetch_all_series()
    vacias = [aid for aid, obs in out.items() if not obs]
    assert len(vacias) == len(out) - 2   # una con dato por lote; el resto, vacías
    mensajes = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    assert len(mensajes) == len(vacias)
    for aid in vacias:
        assert any(f"({aid}): 1 valores nulos descartados (2024-Q1 → 2024-Q1)" in m for m in mensajes), aid
