from pathlib import Path

import pytest

from applied_vs_consumed.cli import main
from applied_vs_consumed.ledger import Month, acre_feet, by_field, region

ROOT = Path(__file__).parents[1]


def test_acre_feet() -> None:
    assert acre_feet(304.8, 1) == pytest.approx(1.0)
    assert acre_feet(1200, 80) == pytest.approx(314.96, abs=0.01)


def test_rain_counts_up_to_et_and_etaw_never_negative() -> None:
    months = [
        Month("A", "2025-01", 10, 0.0, et_mm=20, precip_mm=50),  # rain exceeds ET
        Month("A", "2025-07", 10, 10.0, et_mm=200, precip_mm=0),
    ]
    (f,) = by_field(months)
    assert f.rain_used_af == pytest.approx(acre_feet(20, 10))
    assert f.etaw_af == pytest.approx(acre_feet(200, 10))
    assert f.not_consumed_af == pytest.approx(10.0 - acre_feet(200, 10))


def test_applied_and_consumed_stay_separate_columns() -> None:
    (f,) = by_field([Month("A", "2025-07", 10, 8.0, et_mm=150, precip_mm=0)])
    assert f.applied_af == 8.0 and f.et_af == pytest.approx(acre_feet(150, 10))
    assert f.consumed_share == pytest.approx(f.etaw_af / 8.0)


def test_acreage_must_not_change() -> None:
    with pytest.raises(ValueError):
        by_field([Month("A", "2025-01", 10, 0, 1, 0), Month("A", "2025-02", 11, 0, 1, 0)])


def test_region_sums_fields() -> None:
    fields = by_field(
        [Month("A", "2025-07", 10, 5.0, 100, 0), Month("B", "2025-07", 20, 9.0, 100, 0)]
    )
    r = region(fields)
    assert r.acres == 30 and r.applied_af == 14.0


def test_demo(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["demo"]) == 0
    out = capsys.readouterr().out
    assert "SYNTHETIC" in out and "region" in out and "cannot say whether" in out


def test_notebook_runs() -> None:
    nbformat = pytest.importorskip("nbformat")
    nbclient = pytest.importorskip("nbclient")
    nb = nbformat.read(ROOT / "notebooks/one_almond_region.ipynb", as_version=4)
    nbclient.NotebookClient(nb, timeout=120, kernel_name="python3").execute()
    text = "\n".join(
        o.get("text", "") for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", [])
    )
    assert "144 field-months; 12 fields" in text and "region" in text
