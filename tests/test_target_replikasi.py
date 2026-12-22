"""Konsistensi target replikasi Bab 4 (Lampiran 4.1 disertasi) dan kecocokannya dengan restriksi Tabel 4.1/4.2."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from laut.build import CH4_VARS
from laut.svar import DUMMY, KONTEMPORER, LAG  # Tabel 4.1 (kontemporer), 4.2 (lag 1–2 selain lag sendiri), dummy

TARGET = Path(__file__).resolve().parents[1] / "docs" / "target-replikasi"
N_OBS = 44  # 2000Q4–2011Q3


@pytest.fixture(scope="module")
def koef():
    return pd.read_csv(TARGET / "bab4_lampiran41_koefisien.csv")


@pytest.fixture(scope="module")
def stat():
    return pd.read_csv(TARGET / "bab4_lampiran41_statistik.csv").set_index("persamaan")


def test_transkripsi_konsisten(koef, stat):
    # t = koef/se, dan SEE² · (T − k) = SSR untuk setiap persamaan
    assert np.allclose(koef.t, koef.koef / koef.se, atol=1e-4)
    k = koef.groupby("persamaan").size()
    ssr = stat.see ** 2 * (N_OBS - k.reindex(stat.index))
    assert np.allclose(ssr, stat.ssr, rtol=1e-5)


@pytest.mark.parametrize("eq", CH4_VARS)
def test_regresor_sesuai_tabel_41_42(koef, eq):
    g = koef[koef.persamaan == eq]
    got = set(zip(g.regresor, g.lag))
    want = {("const", 0)} | {(eq, 1), (eq, 2)}
    want |= {(v, 0) for v in KONTEMPORER[eq]}
    want |= {(v, lag) for v in LAG[eq] for lag in (1, 2)}
    if eq in DUMMY:
        want |= {(d, 0) for d in DUMMY[eq]}
    assert got == want
