"""Skenario Fase 4 (d): seri hotspot, uji lapisan 2, dan kalibrasi lapisan 1. Ditulis sebelum koefisien hotspot dihitung."""
import numpy as np
import pandas as pd
import pytest

from laut import dsa, skenario_karhutla as sk, svar


@pytest.fixture(scope="module")
def harian():
    return pd.read_csv(sk.HARIAN)


@pytest.fixture(scope="module")
def hot(harian):
    return sk.seri_hot(harian)


@pytest.fixture(scope="module")
def model(hot):
    return sk.data_model(svar.load_levels(), hot["HOT"])


def _buatan(terra=10, snpp=50, n20=50.15, akhir="2026-12-31"):
    """Laju harian tetap per sensor: sambungan yang benar menghasilkan 50 per hari di semua kuartal."""
    f = lambda s, a, b, v: pd.DataFrame({"date": pd.date_range(a, b).strftime("%Y-%m-%d"), "series": s, "n_veg": v})
    return pd.concat([f("terra", "2000-11-01", akhir, terra), f("viirs", "2012-01-20", "2026-11-01", snpp), f("n20", "2018-04-01", akhir, n20)])


def test_splice_is_level_when_every_sensor_sees_a_constant_rate():
    h = sk.seri_hot(_buatan())
    hari = np.array([(p.end_time.normalize() - p.start_time).days + 1 for p in h.index])
    assert np.allclose(h["setara_snpp"], 50 * hari)
    assert np.allclose(h["HOT"].loc["2001Q2":"2026Q4"], 0, atol=1.2)          # hanya hari kabisat di kuartal I


def test_missing_snpp_days_are_filled_by_noaa20_and_a_partial_quarter_is_not_extrapolated():
    x = _buatan(akhir="2026-12-22")
    x = x[~((x.series == "viirs") & x.date.between("2024-08-01", "2024-08-20"))]
    h = sk.seri_hot(x)["setara_snpp"]
    assert h["2024Q3"] == pytest.approx(50 * 92) and h["2026Q4"] == pytest.approx(50 * 83)


def test_real_series_is_centred_and_covers_the_estimation_sample(hot):
    assert not hot.loc["2002Q4":"2026Q4"].isna().any().any()
    med = hot.loc["2001Q1":"2025Q4", "HOT"].groupby(lambda p: p.quarter).median()
    assert np.allclose(med, 0, atol=1e-9)
    assert (hot.loc[["2015Q3", "2015Q4", "2019Q3", "2026Q3"], "HOT"] > 0).all()


def test_oni_quarters_use_the_matching_three_month_season():
    s = sk.oni_kuartalan()
    raw = pd.read_csv(svar.ROOT / "data" / "raw" / "noaa_oni.csv", index_col=0).iloc[:, 0]
    assert s[pd.Period("2026Q3", "Q")] == raw["2026-08"] == 2.16              # JAS
    assert s[pd.Period("2016Q1", "Q")] == raw["2016-02"]                      # JFM


def test_without_hotspots_the_model_is_the_2026_baseline(model):
    a, b = sk.fit_hot(model, tambah=()), svar.baseline_2026(svar.load_levels())
    assert np.allclose(a.A0, b.A0) and np.allclose(a.sigma, b.sigma)


def test_hotspots_enter_only_the_three_domestic_equations(model):
    f = sk.fit_hot(model)
    kol = [f.dummy_names.index(k) for k in sk.HOT]
    ada = {v for i, v in enumerate(f.variables) if np.abs(f.D[i, kol]).max() > 0}
    assert ada == set(sk.EQS)


def test_multiplier_equals_the_difference_between_two_simulated_paths(model):
    f = sk.fit_hot(model)
    dasar = svar.deterministic_path(f, "2010Q1")
    d2 = f.data.copy()
    for k, q in zip(sk.HOT, ("2010Q1", "2010Q2", "2010Q3")):
        d2.loc[q, k] += 1
    beda = svar.deterministic_path(svar.replace(f, data=d2), "2010Q1") - dasar
    assert np.allclose(beda.iloc[:9], sk.pengganda(f, 8), atol=1e-9)
    musim = np.array([2.0, 3.0])
    m = sk.pengganda(f, 3)
    jalur = musim[0] * m + musim[1] * np.vstack([np.zeros(len(f.variables)), m[:3]])
    assert np.allclose(sk.dampak_musim(f, musim), jalur.mean(0))


def test_power_is_near_nominal_size_without_an_effect_and_rises_with_it(model, hot):
    musim = hot.loc["2026Q3":"2026Q4", "HOT"].to_numpy()
    t = sk.daya(model, musim, (0.0, 6.0), nsim=200, workers=2).set_index("dampak_%")
    assert t.at[0.0, "daya_5%"] < 0.15 and t.at[6.0, "daya_holm"] > 0.95


def test_power_threshold_interpolates_and_reports_when_it_is_out_of_reach():
    t = pd.DataFrame({"dampak_%": [0.0, 1.0, 2.0], "x": [0.05, 0.6, 1.0], "y": [0.05, 0.1, 0.2]})
    assert sk.ambang_daya(t, "x") == pytest.approx(1.5) and np.isnan(sk.ambang_daya(t, "y"))


def _tabel(tanda):
    rows = [{"de_tren": t, "awal": a, "varian": "utama", "kumulatif_h4": tanda.get(t, -1.0)} for t in svar.STAB_TRENDS for a in svar.START_DATES]
    rows += [{"de_tren": "hamilton", "awal": "2003Q2", "varian": n, "kumulatif_h4": tanda.get(n, -1.0)} for n in sk.TANPA]
    return pd.DataFrame(rows)


def test_all_three_conditions_are_needed():
    uji = lambda p: pd.DataFrame({"persamaan": sk.EQS, "p_holm": [0.9, p, 0.9]})
    assert sk.putusan(uji(0.01), _tabel({}))["lolos"]
    assert sk.putusan(uji(0.01), _tabel({"hp": 1.0}))["lolos"]                # dua dari tiga de-tren cukup
    assert not sk.putusan(uji(0.2), _tabel({}))["lolos"]
    assert not sk.putusan(uji(0.01), _tabel({"hp": 1.0, "kinked": 1.0}))["lolos"]
    assert not sk.putusan(uji(0.01), _tabel({"tanpa 2026Q3": 1.0}))["lolos"]


def test_fiscal_calibration_matches_the_stated_amounts():
    d = dsa.titik_loncat(dsa.muat())
    b = dsa.susun_basis(d, "2026Q4", dsa.AKHIR, "resmi")
    g = sk.guncangan_fiskal(b, 0.5, 0.0, True)
    y1 = b.y * np.exp(g["gdp"][0])
    th = b.index.year == 2027
    assert y1[th].sum() / b.y[th].sum() == pytest.approx(0.995) and np.allclose(y1[~th], b.y[~th])
    t = sk.lapisan1(d).set_index(["titik_tengah", "PDB_2027_%", "belanja_T", "PDB_pulih", "kuartal"])
    kol = ["Δ primer setahun (T)", "Δ pendapatan setahun (T)", "Δ utang/PDB (pp)"]
    for v in ("resmi", "pasar"):
        assert t.loc[(v, 0.0, 60.0, True, "2027Q4"), kol[:2]].tolist() == pytest.approx([-60, 0], abs=1e-6)
        x = t.loc[(v, -0.13, 0.0, True, "2027Q4"), kol]
        assert x.iloc[0] == pytest.approx(x.iloc[1]) and -6 < x.iloc[1] < -3     # 0,13% × ±Rp3.435 T
        assert t.at[(v, -0.13, 0.0, False, "2031Q4"), kol[2]] > t.at[(v, -0.13, 0.0, True, "2031Q4"), kol[2]] > 0
        # 60 T terhadap PDB ±Rp28.700 T
        assert t.at[(v, 0.0, 60.0, True, "2027Q4"), kol[2]] == pytest.approx(0.21, abs=0.02)
