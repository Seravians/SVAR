"""Stochastic DSA (laut.dsa): identitas, titik tengah, determinisme, dan tidak ada kebocoran data. Ditulis sebelum uji mundur dijalankan."""
import numpy as np
import pandas as pd
import pytest

from laut import dsa, svar
from laut.fiskal import decompose


@pytest.fixture(scope="module")
def d():
    return dsa.muat()


@pytest.fixture(scope="module")
def kini(d):
    return dsa.titik_loncat(d)


@pytest.fixture(scope="module")
def basis(kini):
    return dsa.susun_basis(kini, "2026Q4", dsa.AKHIR)


def _tabel(b, x, j=0):
    """Satu jalur simulasi → tabel yang bisa dibaca `fiskal.decompose`, didahului baris titik awal."""
    awal = {"debt": b.D, "debt_fx": b.Dv, "eop": b.e0, "gdp4": b.lalu["gdp4"].iloc[-1], "rgdp4": 1.0, "int": np.nan, "pb": np.nan}
    t = pd.DataFrame({k: x[k][j] for k in ("debt", "debt_fx", "eop", "gdp4", "int", "pb")}, index=b.index).assign(rgdp4=1.0)
    return pd.concat([pd.DataFrame(awal, index=[b.index[0] - 1]), t])


def test_debt_identity_is_exact_and_residual_equals_sfa(basis, kini):
    x = dsa.simulasi(basis, dsa.guncangan(kini, "2026Q4", len(basis.index), "B2", 50))
    for j in (0, 17, 49):
        dec = decompose(_tabel(basis, x, j))
        assert dec["residu"].to_numpy() == pytest.approx(np.full(len(basis.index), basis.sfa / 4), abs=1e-10)


def test_engine_step_reproduces_actual_debt_from_historical_flows(d):
    t = d["t"].loc["2010Q1":]
    dec = decompose(t)
    for q in dec.index:
        a, z = t.loc[q - 1], t.loc[q]
        baru = z["int"] - z["pb"] + dec.at[q, "residu"] / 100 * z["gdp4"]
        D, _ = dsa._langkah_utang(a["debt"], a["debt_fx"], z["eop"] / a["eop"], baru, 0.3)
        assert D == pytest.approx(z["debt"], rel=1e-12)


def test_zero_shocks_reproduce_the_median_path(basis):
    H = len(basis.index)
    nol = {k: np.zeros((3, H)) for k in dsa.DRIVERS}
    a, b = dsa.simulasi(basis), dsa.simulasi(basis, nol)
    for k in a:
        assert np.array_equal(b[k], np.repeat(a[k], 3, axis=0))


def test_median_path_hits_official_annual_figures(basis, kini):
    x = {k: v[0] for k, v in dsa.simulasi(basis).items()}
    th = basis.index.year
    y = pd.Series(x["y"], th).groupby(level=0).sum()
    assert basis.index[-1] == pd.Period("2031Q4", "Q") and len(basis.index) == 20
    assert x["rev"][th == 2027].sum() == pytest.approx(3435.1, abs=0.1)          # F399
    assert x["pb"][th == 2027].sum() == pytest.approx(-20.85, abs=0.01)          # F443
    for tahun, rev, pb in ((2028, 12.765, 0.155), (2029, 13.40, 0.145), (2031, 13.40, 0.145)):   # F444, titik tengah; 2030– = 2029
        assert 100 * x["rev"][th == tahun].sum() / y[tahun] == pytest.approx(rev, abs=1e-9)
        assert 100 * x["pb"][th == tahun].sum() / y[tahun] == pytest.approx(pb, abs=1e-9)
    assert set(basis.y10[th == 2027]) == {6.9} and set(basis.y10[th == 2030]) == {6.4}
    assert set(basis.e[th == 2027]) == {17500.0} and set(basis.e[th == 2031]) == {17150.0}
    riil = dsa.jalur_resmi(kini["proyeksi"], 2026, 5)["pdb_riil"]
    assert riil.tolist() == [6.0, 6.7, 7.0, 7.0, 7.0]


def test_smoothing_hits_annual_totals_and_reproduces_a_straight_line():
    assert dsa.haluskan(np.array([1.0, 2.0]), np.array([18.0, 34.0])) == pytest.approx(np.arange(3, 11))
    y = dsa.haluskan(np.array([99.0, 100.0]), np.array([412.0, 430.0]))
    assert y.reshape(2, 4).sum(1) == pytest.approx([412.0, 430.0])


def test_market_version_only_changes_yield_and_rupiah(basis, kini):
    m = dsa.susun_basis(kini, "2026Q4", dsa.AKHIR, "pasar")
    assert set(m.y10) == {8.12} and set(m.e) == {18442.0}
    for k in ("y", "rev", "pb", "s_int"):
        assert np.array_equal(getattr(m, k), getattr(basis, k))
    assert (m.D, m.ir, m.kappa, m.sfa) == (basis.D, basis.ir, basis.kappa, basis.sfa)


def test_jump_off_quarter_completes_the_official_2026_outlook(kini):
    t = kini["t"]
    assert t.index[-1] == pd.Period("2026Q4", "Q")
    for k, v in dsa.OUTLOOK_2026.items():
        assert t.loc["2026Q1":"2026Q4", k].sum() == pytest.approx(v)
    assert t["eop"].iloc[-1] == 18442.0 and 7.3 < t["y10"].iloc[-1] < 8.12


def test_refixing_replaces_exactly_rho_of_old_debt_within_one_year(basis):
    assert 100 * (1 - (1 - basis.h) ** 4) == pytest.approx(dsa.REFIX_2026)


def test_shocks_are_deterministic_and_use_ten_thousand_paths(kini):
    assert dsa.N == 10_000
    for s in ("B1", "B2"):
        a, b = dsa.guncangan(kini, "2026Q4", 20, s), dsa.guncangan(kini, "2026Q4", 20, s)
        assert a["gdp"].shape == (10_000, 20)
        assert all(np.array_equal(a[k], b[k]) for k in dsa.DRIVERS)


def test_b1_first_quarter_shocks_match_reduced_form_covariance(kini):
    f = dsa.svar_awal(kini["levels"], "2026Q4")
    assert f.sample == svar.baseline_2026(kini["levels"]).sample
    g = dsa.guncangan_b1(f, 1, 200_000)
    inv = np.linalg.inv(f.A0)
    eps = f.residuals().to_numpy()
    skala = np.array([f.equations[v].see for v in f.variables]) / eps.std(0)
    V = inv @ np.cov((eps - eps.mean(0)).T * skala[:, None]) @ inv.T
    i = f.variables.index("RGDPSA")
    assert 100 * g["gdp"][:, 0].std() == pytest.approx(np.sqrt(V[i, i]), rel=0.02)


def test_b2_draws_consecutive_quarters_from_the_same_dates(d):
    x = dsa.penggerak(d["t"].loc[:"2026Q3"])
    assert (str(x.index[0]), str(x.index[-1])) == ("2010Q1", "2026Q3")
    assert x.mean().to_numpy() == pytest.approx(np.zeros(6), abs=1e-12)
    g = dsa.guncangan_b2(x, 16, 200)
    y10, pb = x["yield"].to_numpy(), x["pb"].to_numpy()
    for j in range(200):
        for blok in (slice(0, 8), slice(8, 16)):
            k = int(np.flatnonzero((y10 == g["yield"][j, blok][0]) & (pb == g["pb"][j, blok][0]))[0])
            assert np.array_equal(g["yield"][j, blok], y10[k:k + 8]) and np.array_equal(g["pb"][j, blok], pb[k:k + 8])


@pytest.mark.parametrize("start", ["2015Q4", "2020Q4", "2023Q4"])
def test_backtest_uses_nothing_dated_after_the_start(d, start):
    """Data sesudah titik awal diacak; titik tengah, guncangan, SFA, dan aturan reaksi tidak boleh berubah."""
    q = pd.Period(start, "Q")
    rng = np.random.default_rng(0)
    def acak(x):
        f = rng.uniform(0.5, 1.5, x.shape)
        f[np.asarray(x.index <= q)] = 1.0
        return x * f
    t = d["t"].copy()
    kol = ["rev", "int", "bal", "pb", "debt", "debt_fx", "eop", "y", "yr", "y10", "cpi"]
    t[kol] = acak(t[kol])
    th = d["bunga_ln"]
    p = d["proyeksi"]
    kotor = {**d, "t": dsa._gdp4(t), "levels": acak(d["levels"]), "refix": acak(d["refix"]), "kupon_valas": acak(d["kupon_valas"]),
             "y10_panjang": acak(d["y10_panjang"]), "bunga_ln": th.where(th.index <= q.year, th * 2),
             "proyeksi": p[~p["dok"].isin([f"nk{y}" for y in range(q.year + 2, 2028)] + [f"kem{y}" for y in range(q.year + 2, 2028)] + ["uu26_2026"])]}
    akhir = str(q + 8)
    a, b = dsa.susun_basis(d, start, akhir), dsa.susun_basis(kotor, start, akhir)
    assert all(np.array_equal(a_, b_) for a_, b_ in zip(dsa.simulasi(a).values(), dsa.simulasi(b).values()))
    assert dsa.aturan_reaksi(d["t"].loc[:q]) == dsa.aturan_reaksi(kotor["t"].loc[:q])
    for s in ("B1", "B2"):
        ga, gb = dsa.guncangan(d, start, 8, s, 200), dsa.guncangan(kotor, start, 8, s, 200)
        assert all(np.array_equal(ga[k], gb[k]) for k in dsa.DRIVERS)


def test_backtest_paths_come_from_the_edition_published_in_the_start_year(d):
    j = dsa.jalur_resmi(d["proyeksi"], 2019, 2)
    assert j.loc[2020, "pdb_riil"] == 5.3 and j.loc[2021, "pendapatan"] == pytest.approx(13.5)      # NK 2020; KEM-PPKF 2020
    assert j["sbn10y"].isna().all()                                                                # SPN 3 bulan: yield teramati dipakai
    b = dsa.susun_basis(d, "2019Q4", "2021Q4")
    assert set(b.y10) == {d["t"].at[pd.Period("2019Q4", "Q"), "y10"]}
    assert dsa.jalur_resmi(d["proyeksi"], 2022, 2)["sbn10y"].tolist() == pytest.approx([7.9, 7.07])


def test_reaction_rule_leaves_the_median_path_unchanged(basis):
    a, b = dsa.simulasi(basis), dsa.simulasi(basis.dengan(b=0.05))
    assert b["d"] == pytest.approx(a["d"], abs=1e-9)


def test_verdict_requires_both_ratios():
    u = pd.DataFrame([{"varian": "utama", "guncangan": s, "rasio": r, "di_dalam": i < k, "selisih": 0.0}
                      for s, r, k in (("B1", "d", 18), ("B1", "int_rev", 10), ("B2", "d", 11), ("B2", "int_rev", 11)) for i in range(18)])
    p = dsa.putusan(u).set_index(["guncangan", "rasio"])
    assert p["cukup"].to_dict() == {("B1", "d"): True, ("B1", "int_rev"): False, ("B2", "d"): True, ("B2", "int_rev"): True}
    assert not p.loc["B1", "lolos"].any() and p.loc["B2", "lolos"].all()


def test_unstable_debt_excludes_exchange_rate_revaluation(basis):
    H = len(basis.index)
    g = {k: np.zeros((1, H)) for k in dsa.DRIVERS}
    g["kurs"][:, -1] = 0.3                                       # depresiasi 35% di kuartal terakhir
    d0 = 100 * basis.D / basis.lalu["gdp4"].iloc[-1]
    tanpa, dengan = (dsa.ringkas(dsa.simulasi(basis, x), basis.index, d0) for x in (None, g))
    assert tanpa["P(tidak stabil)"] == dengan["P(tidak stabil)"]
    assert dengan["median d"] > tanpa["median d"] + 2


def test_both_shock_sets_fail_the_approved_backtest_rule(d):
    """Hasil 2026-12-23 (≥11 dari 18 di kedua rasio). Berubah hanya bila data atau mesin berubah; tinjau ulang status fan chart bila gagal."""
    p = dsa.putusan(dsa.uji_mundur(d))
    p = p[p["varian"] == "utama"].set_index(["guncangan", "rasio"])
    assert p["di_dalam"].to_dict() == {("B1", "d"): 7, ("B1", "int_rev"): 1, ("B2", "d"): 14, ("B2", "int_rev"): 9}
    assert not p["lolos"].any()


def test_most_of_the_backtest_error_comes_from_official_projections_not_the_engine(d):
    m = dsa.uji_mesin(d).drop(columns=["awal"]).abs().groupby("h").mean()
    for h in dsa.HORIZON:
        for r in ("d", "int_rev"):
            assert m.at[h, f"{r}_galat_mesin"] < 0.35 * m.at[h, f"{r}_galat_resmi"]


def test_imf_variant_replaces_growth_deflator_and_fiscal_ratios_only(kini, basis):
    j = dsa.jalur_imf(kini["proyeksi"])
    b = dsa.susun_basis(kini, "2026Q4", dsa.AKHIR, jalur=j)
    x = {k: v[0] for k, v in dsa.simulasi(b).items()}
    th = b.index.year
    assert j["pdb_riil"].tolist() == [5.1, 5.2, 5.2, 5.2, 5.2] and set(j["inflasi"]) == {2.5}
    assert 100 * x["pb"][th == 2027].sum() / x["y"][th == 2027].sum() == pytest.approx(-0.6)
    assert 100 * x["rev"][th == 2031].sum() / x["y"][th == 2031].sum() == pytest.approx(14.3 * dsa.RASIO_PUSAT_GG)
    assert np.array_equal(b.e, basis.e) and np.array_equal(b.y10, basis.y10)


def test_2027_interest_check_against_the_budget_law(kini):
    """Cek, bukan masukan (F443: Rp650,31 T). Selisih sekitar −4% (asumsi resmi) dan −1% (pasar)."""
    bunga = {v: dsa.simulasi(dsa.susun_basis(kini, "2026Q4", dsa.AKHIR, v))["int"][0, :4].sum() for v in ("resmi", "pasar")}
    assert bunga["resmi"] == pytest.approx(626.1, abs=0.5) and bunga["pasar"] == pytest.approx(641.5, abs=0.5)
    assert bunga["resmi"] < bunga["pasar"] < dsa.BUNGA_UU_2027


def test_probability_thresholds_read_the_right_ratio(basis):
    n, H = 4, len(basis.index)
    x = {k: np.repeat(v, n, axis=0) for k, v in dsa.simulasi(basis).items()}
    x["int_rev"], x["d"] = np.full((n, H), 17.0), np.full((n, H), 40.0)
    x["int_rev"][0, -1], x["int_rev"][1, 5], x["d"][2, -1] = 14.9, 20.1, 60.1
    r = dsa.ringkas(x, basis.index, 41.0)
    assert (r["P(b/p<15)"], r["P(b/p>20)"], r["P(d>60)"]) == (25.0, 0.0, 25.0)
    assert (r["pernah b/p<15"], r["pernah b/p>20"], r["pernah d>60"]) == (25.0, 25.0, 25.0)
