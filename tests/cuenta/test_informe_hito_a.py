"""C11: el informe de cierre solo puede citar pruebas que existen, y cubre los nueve criterios."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INFORME = (ROOT / "test_reports" / "hito_a.md").read_text(encoding="utf-8")


def test_las_pruebas_citadas_existen():
    existentes = {n for f in (ROOT / "tests").rglob("test_*.py") for n in re.findall(r"^def (test_\w+)", f.read_text(encoding="utf-8"), re.M)}
    citadas = set(re.findall(r"`(test_\w+)`", INFORME))
    assert len(citadas) > 20 and citadas - existentes == set()


def test_estan_los_nueve_criterios():
    assert re.findall(r"^\| (\d) \|", INFORME, re.M) == [str(i) for i in range(1, 10)]


def test_estan_todos_los_hallazgos_de_la_auditoria():
    leer = lambda n: (ROOT / "docs" / "hito_a" / n).read_text(encoding="utf-8")
    hallazgos = set(re.findall(r"^\| (H\d+) \|", leer("01_auditoria.md"), re.M))
    filas = "\n".join(re.findall(r"^\| H\d.*$", leer("08_diferencias_linea_base.md"), re.M))
    assert len(hallazgos) == 24 and {h for h in hallazgos if not re.search(rf"\b{h}\b", filas.replace("\n", " "))} == set()
