"""Replikasi Bab 5: dekomposisi Beveridge–Nelson, 2SLS, dan pembanding. Ditulis sebelum persamaan diestimasi dengan data kita."""
import numpy as np
import pandas as pd
import pytest

from laut import bab5


def test_bn_cycle_matches_the_closed_form_for_ar1_growth():
    """Pertumbuhan AR(1): komponen transitori = −φ/(1−φ)·(Δy − μ)."""
    rng, n = np.random.default_rng(0), 4000
    g = np.zeros(n)
    for t in range(1, n):
        g[t] = 0.5 * g[t - 1] + rng.standard_normal()
    y = pd.Series(np.cumsum(g + 0.3), pd.period_range("1000Q1", periods=n, freq="Q"))
    c = bab5.bn_cycle(y)
    d = y.diff().dropna()
    teori = -1.0 * (d - d.mean())
    assert np.corrcoef(c, teori)[0, 1] > 0.995 and c.std() == pytest.approx(teori.std(), rel=0.08)


def test_tsls_removes_the_simultaneity_bias_of_ols():
    rng, n = np.random.default_rng(1), 20000
    z, u, v = rng.standard_normal((3, n))
    x = z + u + 0.5 * v
    d = pd.DataFrame({"x": x, "z": z, "w": rng.standard_normal(n)})
    y = pd.Series(2 * x + 1 * d["w"] + 3 * u + 0.7)
    iv, ols = bab5.tsls(y, d[["x", "w"]], d[["w", "z"]]), bab5.tsls(y, d[["x", "w"]], d[["x", "w"]])
    assert iv["koef"]["x"] == pytest.approx(2, abs=0.05) and iv["koef"]["w"] == pytest.approx(1, abs=0.05)
    assert ols["koef"]["x"] > 2.8 and iv["F"] > 100 and np.isnan(ols["F"])


def test_fitted_values_use_only_instruments():
    rng = np.random.default_rng(2)
    d = pd.DataFrame(rng.standard_normal((60, 4)), columns=["x", "w", "z", "q"])
    f = bab5.tsls(d["x"] + d["w"], d[["x", "w"]], d[["w", "z", "q"]])["fitted"]
    A = np.column_stack([np.ones(60), d[["w", "z", "q"]]])
    assert np.allclose(A @ np.linalg.lstsq(A, f, rcond=None)[0], f)


def test_target_table_covers_all_nine_equations():
    t = bab5.target()
    assert len(t) == 47 and (t["se_dis"] > 0).all()
    regs = {p: r for p, (_, r, _) in bab5.STRUKTURAL.items()} | {p: r for p, (_, _, r) in bab5.EKSPEKTASI.items()}
    assert {p: g["regresor"].tolist() for p, g in t.groupby("persamaan")} == regs


def test_digitised_figure_satisfies_the_dissertation_identities():
    g = bab5.digitasi()
    assert len(g) == 44 and (str(g.index[0]), str(g.index[-1])) == bab5.SAMPEL
    assert (g["R"] - (g["I"] - g["E_PI"])).abs().max() < 0.004
    assert (g["ZETA"] - (g["Z"] - g["E_Z"] - (g["R"] - g["RSTAR"]) / 4)).abs().max() < 0.005


def test_observed_series_match_the_figure_where_no_filter_is_involved():
    d, g = bab5.muat("A").loc[slice(*bab5.SAMPEL)], bab5.digitasi()
    for v in ("PI", "I", "RSTAR"):
        assert d[v].corr(g[v]) > 0.99
    assert d.notna().all().all() and len(d) == 44


def test_comparison_is_invariant_to_the_unit_of_credit():
    d = bab5.muat("A")
    e = d.assign(PC=d["PC"] / 100)
    s = slice(*bab5.SAMPEL)
    a, b = (bab5.bandingkan(bab5.estimasi(x), x["PC"].loc[s].std()) for x in (d, e))
    assert np.allclose(a["koef"], b["koef"]) and np.allclose(a["t"], b["t"])


def test_closer_reading_rule():
    r = pd.DataFrame({"dalam_2se": [0.8, 0.8], "median_selisih_se": [1.2, 0.9]}, index=["A", "B"])
    assert bab5.lebih_dekat(r) == "B" and bab5.lebih_dekat(r.assign(dalam_2se=[0.9, 0.8])) == "A"


def test_own_data_use_all_44_observations_except_where_credit_growth_starts_late():
    e = bab5.estimasi(bab5.muat("B"))
    assert (e["n"] == 44).all()
    x = bab5.tukar(bab5.muat("B"), ["Y"])
    assert np.allclose(x["Y"].loc[slice(*bab5.SAMPEL)], bab5.digitasi()["Y"]) and x["N"].equals(bab5.muat("B")["N"])
