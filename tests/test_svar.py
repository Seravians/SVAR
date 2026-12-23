"""Test SVAR Bab 4: pemulihan koefisien dari data simulasi, identitas IRF/HD, dan kecocokan dengan Lampiran 4.1."""
import numpy as np
import pandas as pd
import pytest

from laut import svar
from laut.build import CH4_VARS


def simulate(spec: svar.Spec, T: int = 3000, seed: int = 0) -> tuple[pd.DataFrame, dict]:
    """Data dari model struktural yang diketahui, dengan pola nol sesuai `spec`."""
    rng = np.random.default_rng(seed)
    n = len(CH4_VARS)
    true = {}
    A0, A = np.eye(n), [np.zeros((n, n)) for _ in range(spec.p)]
    for i, eq in enumerate(CH4_VARS):
        for v, lag in spec.regressors(eq):
            b = rng.uniform(-0.3, 0.3) if v != eq else rng.uniform(0.2, 0.5) / lag
            if v == "const":
                b = rng.uniform(-1, 1)
            elif v in svar.DUMMIES:
                b = 5.0
            elif lag == 0:
                A0[i, CH4_VARS.index(v)] = -b
            else:
                A[lag - 1][i, CH4_VARS.index(v)] = b
            true[(eq, v, lag)] = b
    idx = pd.period_range("1900Q1", periods=T, freq="Q")
    d = pd.DataFrame(0.0, index=idx, columns=svar.DUMMIES)
    d.iloc[T // 2, 0] = d.iloc[T // 3, 1] = 1.0
    c = np.array([true[(eq, "const", 0)] for eq in CH4_VARS])
    D = np.array([[true.get((eq, dm, 0), 0.0) for dm in svar.DUMMIES] for eq in CH4_VARS])
    inv, y = np.linalg.inv(A0), np.zeros((T, n))
    for t in range(spec.p, T):
        rhs = c + sum(A[lag - 1] @ y[t - lag] for lag in range(1, spec.p + 1)) + D @ d.iloc[t].to_numpy()
        y[t] = inv @ (rhs + rng.normal(size=n))
    df = pd.DataFrame(y, index=idx, columns=CH4_VARS).join(d)
    return df, true


@pytest.fixture(scope="module")
def sim():
    spec = svar.baseline_spec()
    df, true = simulate(spec)
    f = svar.fit(df, spec, (str(df.index[2]), str(df.index[-1])))
    return f, true


def test_ols_recovers_structural_coefficients(sim):
    f, true = sim
    tab = f.coef_table().set_index(["persamaan", "regresor", "lag"])["koef"]
    err = np.array([tab[k] - b for k, b in true.items() if k[1] not in svar.DUMMIES])
    assert np.abs(err).max() < 0.12
    assert np.sqrt((err ** 2).mean()) < 0.04
    assert np.allclose(f.sigma, 1.0, atol=0.05)


def test_irf_impact_is_lower_triangular_and_scaled(sim):
    f, _ = sim
    th = svar.irf(f, 4)
    assert np.allclose(th[0], np.linalg.inv(f.A0) @ np.diag(f.sigma))
    assert np.allclose(np.triu(th[0], 1), 0.0)
    assert np.allclose(np.diag(th[0]), f.sigma)


@pytest.fixture(scope="module")
def real():
    lv = svar.load_replication_levels()
    return {name: svar.fit(svar.prepare(lv, **kw)) for name, kw in svar.VARIANTS.items()}


def test_historical_decomposition_sums_to_forecast_error(real):
    for f in real.values():
        gap, contrib = svar.historical_decomposition(f)
        assert np.allclose(contrib.sum(axis=2), gap.to_numpy(), atol=1e-8)


def test_baseline_regressors_match_lampiran41(real):
    tk, _ = svar.load_target()
    ours = real["rupiah"].coef_table()
    assert set(zip(tk.persamaan, tk.regresor, tk.lag)) == set(zip(ours.persamaan, ours.regresor, ours.lag))
    assert len(ours) == 123


def test_replication_data_is_frozen_october_vintage():
    import json
    from laut import build
    lv = svar.load_replication_levels()
    pd.testing.assert_frame_equal(build.build_ch4(build.REPL_RAW, extensions=False), lv, atol=1e-6, check_names=False,
                                  check_freq=False, check_dtype=False)
    fetched = [v["fetched_utc"] for v in json.loads((build.REPL_RAW / "manifest.json").read_text()).values()]
    assert max(fetched) < "2026-11-03"                              # replikasi tidak boleh ikut data terbaru
    assert svar.load_levels().loc["2026Q3", CH4_VARS].notna().all() and lv.loc["2026Q3", "RGDPSA"] != lv.loc["2026Q3", "RGDPSA"]


def test_non_recursive_spec_rejected():
    base = svar.baseline_spec()
    contemp = {**base.contemp, "IRATE": base.contemp["IRATE"] + ["EXRATE"]}   # IRATE ↔ EXRATE (Tabel 4.6)
    with pytest.raises(ValueError, match="tidak rekursif"):
        svar.Spec("tabel46", contemp, base.lags, base.dummies).check_recursive(CH4_VARS)


def test_replication_fedfunds_matches_exactly(real):
    # Persamaan FEDFUNDS hanya memuat FFR dan COMM, sehingga menguji sampel, lag, dan transformasi sekaligus.
    # Konstanta menyerap selisih rata-rata COMM (indeks 2016=100 vs 2005=100), jadi diberi batas lebih longgar.
    c = svar.compare_coefficients(real["rupiah"])
    g = c[c.persamaan == "FEDFUNDS"]
    assert g[g.regresor != "const"].selisih_se.abs().max() < 0.1
    assert g[g.regresor == "const"].selisih_se.abs().max() < 0.25


def test_replication_rupiah_variant_beats_volume(real):
    # Toleransi replikasi (ditetapkan 2026-10-23 setelah run pertama): ≥85% koefisien slope dalam 2 SE disertasi
    s = {k: svar.summarize(svar.compare_coefficients(f)).set_index("persamaan").loc["SEMUA"] for k, f in real.items()}
    assert s["rupiah"].dalam_2se >= 0.85
    assert s["rupiah"].dalam_2se > s["volume"].dalam_2se


def test_bootstrap_bands_are_deterministic_and_bracket_point_estimate(real):
    f = real["rupiah"]
    a, b = svar.bootstrap_irf(f, reps=20, horizon=8), svar.bootstrap_irf(f, reps=20, horizon=8)
    assert np.array_equal(a, b)                                     # seed tetap
    point = svar.irf(f, 8)
    lo, hi = np.percentile(a, [5, 95], axis=0)
    assert ((point >= lo - 1e-9) & (point <= hi + 1e-9)).mean() > 0.8


def test_fast_refit_equals_the_full_estimator(real):
    f = real["rupiah"]
    g = svar._refit_arrays(f, *svar._sample_arrays(f))
    for a, b in ((f.A0, g.A0), (f.A[0], g.A[0]), (f.A[1], g.A[1]), (f.c, g.c), (f.D, g.D), (f.sigma, g.sigma)):
        assert np.allclose(a, b, atol=1e-10)
    assert np.allclose(svar._residual_arrays(f, *svar._sample_arrays(f)), f.residuals()[f.variables].to_numpy(), atol=1e-8)


def test_zero_bias_leaves_the_model_unchanged_and_restrictions_survive_correction(real):
    f = real["rupiah"]
    y, d = svar._sample_arrays(f)
    g = svar._shift_slopes(f, (np.zeros_like(f.A0), [np.zeros_like(a) for a in f.A]), y, d)
    assert np.allclose(g.c, f.c) and np.allclose(g.D, f.D) and np.allclose(g.sigma, f.sigma)
    h = svar.bias_corrected(f, reps=30)
    assert not np.allclose(h.A[0], f.A[0]) and svar.companion_max_modulus(h) < 1
    for a, b in ((f.A0, h.A0), (f.A[0], h.A[0]), (f.A[1], h.A[1])):
        assert (b[np.abs(a) == 0] == 0).all()                       # restriksi nol tetap nol
    assert np.allclose(svar._residual_arrays(h, y, d).mean(axis=0), 0, atol=1e-8)


def test_bias_correction_recovers_persistence_that_ols_understates():
    """AR(1) ρ = 0,9, T = 40: OLS bias ke bawah ±(1 + 3ρ)/T; koreksi Kilian mengurangi sebagian besar biasnya."""
    spec = svar.Spec("ar1", {"y": []}, {"y": [("y", 1)]}, {}, 1, ("y",))
    rng, idx = np.random.default_rng(1), pd.period_range("2000Q1", periods=41, freq="Q")
    ols, kor = [], []
    for _ in range(150):
        e, y = rng.standard_normal(41), np.zeros(41)
        y[0] = e[0] / np.sqrt(1 - 0.81)
        for t in range(1, 41):
            y[t] = 0.9 * y[t - 1] + e[t]
        f = svar.fit(pd.DataFrame({"y": y}, index=idx), spec, ("2000Q2", "2010Q1"))
        ols.append(f.A[0][0, 0])
        kor.append(svar.bias_corrected(f, reps=100).A[0][0, 0])
    assert np.mean(ols) < 0.85 and abs(np.mean(kor) - 0.9) < 0.5 * abs(np.mean(ols) - 0.9)


def test_kilian_bands_are_optional_and_reproducible(real):
    f = real["rupiah"]
    a, k = svar.bootstrap_irf(f, 20, 8), svar.bootstrap_irf(f, 20, 8, koreksi=True)
    assert np.array_equal(k, svar.bootstrap_irf(f, 20, 8, koreksi=True)) and not np.allclose(a, k)
    assert np.array_equal(a, svar.bootstrap_irf(f, 20, 8))          # bawaan tidak berubah


def test_exclusion_spec_matches_tables_and_is_recursive():
    s = svar.exclusion_spec()
    s.check_recursive(CH4_VARS)
    assert ("IRATE", 2) in s.lags["EXRATE"] and ("IRATE", 1) not in s.lags["EXRATE"]     # *** = hanya lag 2
    assert ("COMM", 1) in s.lags["FEDFUNDS"] and ("COMM", 2) not in s.lags["FEDFUNDS"]   # ** = hanya lag 1
    assert all((eq, 1) in s.lags[eq] and (eq, 2) in s.lags[eq] for eq in CH4_VARS)       # lag sendiri selalu ada


def test_extended_sample_is_stable_with_covid_dummies():
    lv = svar.load_levels()
    d = svar.prepare(lv, rate="policy", trend_sample=("2000Q1", svar.BRIDGE_END), dummies=svar.EXT_DUMMIES)
    f = svar.fit(d, svar.extended_spec(), ("2000Q4", svar.BRIDGE_END))
    assert len(f.index) == 104
    assert set(svar.COVID) <= set(f.dummy_names)
    assert svar.companion_max_modulus(f) < 1
    assert (f.residuals().loc["2020Q2"].abs() < 1e-8).all()          # dummy impuls menyerap 2020Q2 sepenuhnya


def test_amodel_recursive_pattern_is_just_identified_and_matches_cholesky():
    lv = svar.load_replication_levels()
    d = svar.prepare(lv, wgdp="rupiah")
    m = svar.fit_amodel(d, {eq: CH4_VARS[:i] for i, eq in enumerate(CH4_VARS)})
    assert m.df == 0 and abs(m.lr) < 1e-4
    U = m.fit.equations["WRGDPSA"].resid                            # residu bentuk tereduksi
    S = np.cov(np.column_stack([m.fit.equations[v].resid for v in CH4_VARS]), rowvar=False, bias=True)
    L = np.linalg.cholesky(S)
    assert len(U) == 44
    assert np.allclose(np.linalg.inv(m.fit.A0) @ np.diag(m.fit.sigma), L, atol=1e-3)


def test_irate_adj_removes_bi7drr_level_break():
    lv = svar.load_levels()
    assert np.allclose(lv.IRATE_ADJ.loc["2016Q4":"2026Q2"], lv.IRATE.loc["2016Q4":"2026Q2"])
    assert np.allclose(lv.IRATE_ADJ.loc[:"2016Q2"], lv.IRATE.loc[:"2016Q2"] - 1.25)


def test_dissertation_dumcomm_is_not_a_2008q4_impulse():
    # OLS: SE koefisien dummy impuls = s/√(1−hₜ) ≥ SEE. DUMCPIPI disertasi memenuhinya, DUMCOMM tidak.
    tk, ts = svar.load_target()
    see = ts.set_index("persamaan").see
    row = lambda eq, d: tk[(tk.persamaan == eq) & (tk.regresor == d)].iloc[0]
    assert row("CPIPI", "D_2005Q4").se / see["CPIPI"] >= 1
    assert row("COMM", "D_2008Q4").se / see["COMM"] < 0.9
    t = svar.dumcomm_sensitivity(svar.load_replication_levels()).set_index("jendela")
    assert t.loc["teks: impuls 2008Q4", "se_per_see"] >= 1 and t.loc["teks: impuls 2008Q4", "koef"] < 0
    proxy = t.loc["RATS-proksi 2008Q1–Q2"]
    assert proxy.koef > 10 and proxy.t > 2 and proxy.se_per_see < 1
    # dummy yang tidak menyerap 2008Q4 mendekatkan HD PDB←WRGDP ke disertasi (0,735)
    assert proxy["hd_RGDPSA←WRGDPSA"] > t.loc["teks: impuls 2008Q4", "hd_RGDPSA←WRGDPSA"] + 0.15


@pytest.fixture(scope="module")
def base2026():
    return svar.baseline_2026(svar.load_levels())


def test_historical_decomposition_from_recent_base_sums_to_gap(base2026):
    gap, contrib = svar.historical_decomposition(base2026, "2024Q1")
    assert gap.index[0] == pd.Period("2024Q1") and len(gap) == 11
    assert np.allclose(contrib.sum(axis=2), gap.to_numpy(), atol=1e-8)
    full_gap, _ = svar.historical_decomposition(base2026)
    assert len(full_gap) == len(base2026.index)


def test_baseline_2026_is_stable_with_theory_consistent_monetary_signs(base2026):
    assert base2026.index[0] == pd.Period("2003Q2")                     # filter Hamilton: 11 obs + 2 lag hilang
    assert svar.companion_max_modulus(base2026) < 1
    v = svar.indicator_values(base2026)
    assert v[("IRATE", "RGNESA")] < 0 and v[("IRATE", "CPIPI")] < 0 and v[("IRATE", "EXRATE")] > 0


def test_nested_f_matches_textbook_chow_formulas():
    rng = np.random.default_rng(1)
    n, k, n2 = 60, 3, 8
    X = np.column_stack([np.ones(n), rng.normal(size=(n, k - 1))])
    y = X @ np.array([1.0, 0.5, -0.3]) + rng.normal(size=n)
    post = np.arange(n) >= n - n2
    ssr = lambda m: float(np.sum((y[m] - X[m] @ np.linalg.lstsq(X[m], y[m], rcond=None)[0]) ** 2))
    full, pre, after = ssr(np.ones(n, bool)), ssr(~post), ssr(post)
    chow = svar.nested_f(y, X, np.hstack([X, X * post[:, None]]))
    assert np.isclose(chow["F"], ((full - pre - after) / k) / ((pre + after) / (n - 2 * k)))
    pred = svar.nested_f(y, X, np.hstack([X, np.eye(n)[:, post]]))     # Salkever = uji prediktif Chow
    assert pred["q"] == n2 and np.isclose(pred["F"], ((full - pre) / n2) / (pre / (n - n2 - k)))


@pytest.fixture(scope="module")
def stability():
    return svar.stability_tests(svar.load_levels(), trends=("hamilton",))


def test_stability_tests_cover_breaks_and_skip_out_of_sample(stability):
    eq, system, cusum = stability
    full = eq[eq.sampel == "penuh"]
    assert set(full.patahan) == set(svar.BREAKS) and len(full) == len(svar.BREAKS) * len(CH4_VARS)
    assert set(eq[eq.sampel == "pra-COVID"].patahan) == {"2005Q3", "2016Q3"}
    # subsampel pendek (9 obs pra-2005Q3, 3 obs 2026) hanya bisa diuji prediktif, kecuali persamaan WRGDPSA (k kecil)
    short = full[full.patahan.isin(["2005Q3", "2026Q1"]) & (full.persamaan != "WRGDPSA")]
    assert short.chow_p.isna().all()
    assert full.pred_p.notna().all() and full.pred_p.between(0, 1).all()
    s = system.set_index(["sampel", "patahan", "uji", "blok"])
    assert s.loc[("penuh", "2026Q1", "pred", "semua"), "df"] == 3 * len(CH4_VARS)
    assert set(cusum.persamaan) == set(CH4_VARS)


def test_chow_detects_artificial_rate_level_shift():
    lv = svar.load_levels().copy()
    base = svar.chow_tests(svar.baseline_2026(lv), "2016Q3").set_index("persamaan").loc["IRATE"]
    lv.loc[lv.index >= pd.Period("2016Q3"), "IRATE_ADJ"] += 3.0
    shifted = svar.chow_tests(svar.baseline_2026(lv), "2016Q3").set_index("persamaan").loc["IRATE"]
    assert shifted.chow_p < 0.01 < base.chow_p


def test_covid_gap_removes_hamilton_echo_and_spurious_2020_break():
    t = svar.covid_runs(svar.load_levels()).set_index("varian")
    assert svar.BASELINE_2026["trend_gap"] == svar.COVID_GAP
    plain, gap = t.loc["tanpa gap"], t.loc["gap 2020Q1–Q4"]
    assert plain.z_RGDPSA_2022Q2 > 4 and abs(gap.z_RGDPSA_2022Q2) < 2         # gema 2020Q2 → 2022Q2 hilang
    assert plain.p_domestik_2020Q1_pred < 0.05 < 0.1 < gap.p_domestik_2020Q1_pred     # vintage Okt: < 0,01
    # tanda transmisi moneter sesuai teori di semua jendela gap (kepekaan). Sejak vintage 2026-12-22 tidak lagi tanpa gap:
    # IRATE→PDB menjadi positif, jadi gap kini diperlukan juga untuk tanda ini
    g = t.drop("tanpa gap")
    assert (g["IRATE→RGNESA"] < 0).all() and (g["IRATE→RGDPSA"] < 0).all() and plain["IRATE→RGDPSA"] > 0
    assert (g["IRATE→CPIPI"] < 0).all() and (g["IRATE→EXRATE"] > 0).all()
    assert (t.maks_modulus < 1).all()


def test_linear_trend_artifact_in_extended_sample():
    t, kinks = svar.bridge_runs(svar.load_levels(), trends=("linear", "hamilton"), rates=("adj",))
    share = t.set_index("de_tren").pangsa_ekst_PDB_penuh
    assert share["linear"] > 0.9 and share["hamilton"] < 0.7
    assert kinks == {}


def test_prepare_step_dummy_and_inflation_target_column():
    d = svar.prepare(svar.load_levels(), trend_sample=("2000Q1", "2026Q2"), dummies=["S_2015Q4", "CPI_TARGET"],
                     **svar.BASELINE_2026)
    assert d.loc["2015Q3", "S_2015Q4"] == 0 and d.loc["2015Q4":, "S_2015Q4"].eq(1).all()
    assert d.loc["2005Q3", "CPI_TARGET"] == 6.0 and d.loc["2016Q1", "CPI_TARGET"] == 4.0
    assert d.loc["2026Q2", "CPI_TARGET"] == 2.5


def test_longrun_unit_test_equals_wald_with_ols_covariance():
    """Uji F terestriksi (regresi y − x) = Wald H0: b + Σρ = 1 dengan kovarians OLS model tak terestriksi."""
    from scipy import stats
    d = svar.prepare(svar.load_levels(), trend_sample=("2000Q1", "2026Q2"),
                     dummies=svar.EXT_DUMMIES + ["CPI_TARGET"], **svar.BASELINE_2026)
    f = svar.fit(d, svar.with_exog(svar.extended_spec(), {"CPIPI": ["CPI_TARGET"]}), ("2003Q2", "2026Q2"))
    regs, e = f.spec.regressors("CPIPI"), f.equations["CPIPI"]
    X = svar._design(f.data, regs, f.index).to_numpy()
    R = np.array([float(r == ("CPI_TARGET", 0) or r[0] == "CPIPI") for r in regs])
    t = (R @ e.coef.to_numpy() - 1) / np.sqrt(e.see ** 2 * R @ np.linalg.inv(X.T @ X) @ R)
    out = svar.longrun_unit_test(f)
    assert np.isclose(out["p_jp1"], 2 * stats.t.sf(abs(t), e.n - e.k))
    rho = sum(e.coef[r] for r in regs if r[0] == "CPIPI")
    assert np.isclose(out["jp_target"], e.coef[("CPI_TARGET", 0)] / (1 - rho))


def test_level_shift_qlr_locates_artificial_shift():
    f = svar.baseline_2026(svar.load_levels())
    regs = f.spec.regressors("CPIPI")
    X = svar._design(f.data, regs, f.index).to_numpy()
    fitted = X @ f.equations["CPIPI"].coef.to_numpy()
    sim = f.data.copy()                       # y = nilai terprediksi + residu + pergeseran 4 pp sejak 2010Q1
    sim.loc[f.index, "CPIPI"] = fitted + f.equations["CPIPI"].resid.to_numpy() + 4.0 * (f.index >= pd.Period("2010Q1"))
    g = svar.fit(sim, f.spec, f.sample)       # lag CPIPI dari data asli: pergeseran murni di persamaan CPIPI
    q = svar.level_shift_qlr(g)
    assert q.idxmax() == "2010Q1" and q.max() > svar.QLR_CV[0.01]
    assert len(q) == int(np.ceil(0.85 * len(f.index))) - int(np.floor(0.15 * len(f.index)))


@pytest.fixture(scope="module")
def inflation():
    return svar.inflation_runs(svar.load_levels()).set_index(["varian", "de_tren"])


def test_inflation_regime_level_shift_dominates_bi_target(inflation):
    for trend in svar.STAB_TRENDS:
        old, step = inflation.loc[("tanpa (s.d. 25/10)", trend)], inflation.loc[("level 2015Q4 (baseline)", trend)]
        tgt = inflation.loc[("sasaran BI", trend)]
        assert old.cusum_p_CPIPI < 0.05 < 0.5 < step.cusum_p_CPIPI          # rezim ±2015 hilang
        assert old.qlr_tanggal == "2015Q4" and old.qlr_F > svar.QLR_CV[0.01]  # tanggal = estimasi QLR, sahih
        assert step.qlr_F < svar.QLR_CV[0.05]                                # tidak ada pergeseran tersisa
        assert tgt["CPI_TARGET@CPIPI"] > 0 and tgt["p_CPI_TARGET@CPIPI"] < 0.05
        assert step.aic_CPIPI < tgt.aic_CPIPI and step.bic_CPIPI < tgt.bic_CPIPI
    h = inflation.xs("hamilton", level="de_tren")
    assert h.loc["sasaran BI", "qlr_F"] > svar.QLR_CV[0.05]                  # Hamilton: sasaran tidak cukup
    assert h.loc["sasaran BI + level 2015Q4", "p_CPI_TARGET@CPIPI"] > 0.5
    assert h.loc["sasaran BI di CPIPI & IRATE", "p_CPI_TARGET@IRATE"] > 0.5
    assert (h["IRATE→RGNESA"] < 0).all() and (h["IRATE→CPIPI"] < 0).all() and (h["IRATE→EXRATE"] > 0).all()
    assert svar.baseline_2026(svar.load_levels()).dummy_names[-1] == svar.INFL_SHIFT


def test_vix_and_baa_columns_are_quarterly_means_peaking_in_gfc():
    from laut.build import load_raw
    lv = svar.load_levels()
    assert np.isclose(lv.loc["2008Q4", "VIX"], 100 * np.log(load_raw("us_vix").loc["2008-10":"2008-12"].mean()), atol=1e-5)
    assert np.isclose(lv.loc["2020Q1", "BAA10Y"], load_raw("us_baa10y").loc["2020-01":"2020-03"].mean(), atol=1e-5)
    assert lv["VIX"].idxmax() == lv["BAA10Y"].idxmax() == pd.Period("2008Q4", "Q")


def test_with_risk_leaves_untouched_equations_identical_and_hd_sums_to_gap():
    lv = svar.load_levels()
    f0, f1 = svar.baseline_2026(lv), svar.risk_2026(lv, "VIX")
    assert f1.variables == ["VIX", *CH4_VARS] and f1.sample == f0.sample
    assert f1.spec.regressors("VIX") == [("const", 0), ("VIX", 1), ("VIX", 2)] + [(d, 0) for d in svar.COVID]
    for eq in CH4_VARS:                        # OLS per persamaan: hanya persamaan REER yang memuat VIX
        assert f0.equations[eq].coef.equals(f1.equations[eq].coef) == (eq != "EXRATE")
    assert ("VIX", 0) in f1.equations["EXRATE"].coef.index
    for start in (None, "2024Q1"):
        gap, contrib = svar.historical_decomposition(f1, start)
        assert np.allclose(contrib.sum(axis=2), gap.to_numpy())


@pytest.fixture(scope="module")
def risk():
    return svar.risk_runs(svar.load_levels()).set_index(["de_tren", "varian", "kanal"])


def test_global_risk_explains_gfc_but_not_2024_2026_real_depreciation(risk):
    base = svar.indicator_values(svar.baseline_2026(svar.load_levels()))
    assert np.isclose(risk.loc[("hamilton", "tanpa", "–"), "IRATE→EXRATE"], base[("IRATE", "EXRATE")])
    for trend in svar.STAB_TRENDS:
        r = risk.loc[(trend, "VIX", "REER (UIP)")]
        assert r["risiko→EXRATE"] < 0 and r["h_risiko→EXRATE"] <= 1                 # risk-off → depresiasi riil
        assert r.REER_risiko_2008Q4 < -0.25 * abs(r.REER_galat_2008Q4)               # GFC: ≥ ¼ galat REER
        # 2024–26: VIX mendorong apresiasi, berlawanan dengan galat (vintage Okt: < 10% galat, kini s.d. 16% di HP)
        assert r.REER_risiko > 0 > r.REER_galat and r.REER_sendiri / r.REER_galat > 0.6
        s = risk.loc[(trend, "VIX", "semua domestik")]
        assert s["IRATE→EXRATE"] > 0 and s["IRATE→CPIPI"] < 0                       # puzzle hilang di 3 de-tren
        assert risk.loc[(trend, "VIX", "REER + BI rate"), "p_F_REER"] == r.p_F_REER  # persamaan REER sama


def test_commodity_parts_are_log_quarterly_imf_series():
    from laut.build import load_raw
    lv = svar.load_levels()
    for col, name in [("OIL", "commodity_oil"), ("NONFUEL", "commodity_nonfuel"), ("COAL", "commodity_coal")]:
        raw = load_raw(name).loc["2000Q1":"2026Q2"]
        assert np.allclose(lv.loc[raw.index, col], 100 * np.log(raw), atol=1e-5)
    assert lv["OIL"].loc["2008Q4"] - lv["OIL"].loc["2008Q2"] < -50           # minyak runtuh GFC (≈ −79 log poin)


def test_split_comm_replaces_comm_everywhere_and_leaves_other_equations_identical():
    lv = svar.load_levels()
    f0, f1 = svar.baseline_2026(lv), svar.energy_2026(lv)
    assert f1.variables == ["WRGDPSA", "OIL", "NONFUEL", *CH4_VARS[2:]] and f1.sample == f0.sample
    assert not any(r[0] == "COMM" for eq in f1.variables for r in f1.spec.regressors(eq))
    for eq in f0.variables:                    # persamaan tanpa COMM (Tabel 4.1/4.2) tidak berubah
        if eq == "COMM":
            continue
        has_comm = any(r[0] == "COMM" for r in f0.spec.regressors(eq))
        assert f0.equations[eq].coef.equals(f1.equations[eq].coef) == (not has_comm)
    rename = {"COMM": "OIL"}
    assert f1.spec.regressors("OIL") == [(rename.get(v, v), lag) for v, lag in f0.spec.regressors("COMM")]
    assert ("OIL", 0) in f1.spec.regressors("NONFUEL") and ("OIL", 2) in f1.spec.regressors("NONFUEL")
    f3 = svar.energy_2026(lv, svar.ENERGY_SPLITS["minyak + batu bara + non-BBM"])
    assert f3.variables[1:4] == ["OIL", "COAL", "NONFUEL"] and ("COAL", 0) in f3.spec.regressors("NONFUEL")
    for start in (None, "2024Q1"):
        gap, contrib = svar.historical_decomposition(f1, start)
        assert np.allclose(contrib.sum(axis=2), gap.to_numpy())


@pytest.fixture(scope="module")
def energy():
    return svar.energy_runs(svar.load_levels()).set_index(["de_tren", "varian"])


def test_oil_contribution_to_2024_2026_real_depreciation_not_robust_and_fails_a_priori_rule(energy):
    base = svar.indicator_values(svar.baseline_2026(svar.load_levels()))
    b = energy.loc[("hamilton", "COMM agregat")]
    assert np.isclose(b["IRATE→EXRATE"], base[("IRATE", "EXRATE")]) and np.isnan(b.REER_energi)
    for split in svar.ENERGY_SPLITS:
        e = energy.xs(split, level="varian")
        # minyak → depresiasi riil hanya di Hamilton dan HP; di tren patah tandanya berbalik (vintage Okt: ketiganya < 0)
        assert (e.REER_OIL[["hamilton", "hp"]] < 0).all() and e.REER_OIL["kinked"] > 0 and (e.REER_galat < 0).all()
        assert (e["OIL→EXRATE"] > 0).all()                              # minyak naik → apresiasi riil (bukan importir)
        assert (e["p_F_OIL@EXRATE"] > 0.1).all()                        # tidak langsung lewat persamaan REER
        assert not e.energi_lolos.all()                                 # aturan a priori: gagal di ≥ 1 de-tren
    c = energy.xs("minyak + batu bara + non-BBM", level="varian")
    assert (c["COAL→TT"] > 0).all()                                     # eksportir batu bara


def test_spread_columns_are_djppr_minus_gs10_quarterly_means():
    from laut.build import load_raw, load_sun10y, yoy_pct
    lv = svar.load_levels()
    s = lv["SPREAD_ID"].dropna()
    assert str(s.index[0]) == "2007Q2"                                    # DJPPR mulai 20/3/2007; 2007Q1 dibuang
    q = "2013Q3"
    sun = load_sun10y().loc["2013-07":"2013-09"].mean()
    assert np.isclose(s[q], sun - load_raw("us_gs10").loc["2013-07":"2013-09"].mean(), atol=1e-5)
    assert s.idxmax() == pd.Period("2008Q4", "Q") and s.loc["2025Q1":"2026Q2"].max() < 2.6   # dekat minimum sampel
    gap = yoy_pct(load_raw("idn_cpi")) - lv["SPREAD_ID"] + lv["SPREAD_ID_REAL"]
    assert lv["SPREAD_ID_REAL"].loc["2007Q2":"2026Q2"].notna().all()       # Okt 2025 AS diisi (US_CPI_GAPS)
    assert np.isclose(gap.loc["2019Q4"], yoy_pct(load_raw("us_cpi").pipe(lambda m: m.groupby(m.index.asfreq("Q")).mean()))
                      .loc["2019Q4"], atol=1e-5)


def test_with_premium_orders_spread_before_reer_and_leaves_external_block_identical():
    lv = svar.load_levels()
    d, sample = svar.premium_data(lv), (svar.PREMIUM_START, svar.BRIDGE_END)
    base = svar.drop_idle_dummies(svar.baseline_spec_2026(), d, sample)
    spec = svar.drop_idle_dummies(svar.with_premium(svar.baseline_spec_2026()), d, sample)
    assert "D_2005Q4" not in {x for ds in base.dummies.values() for x in ds}   # nol di sampel 2007Q4–
    f0, f1 = svar.fit(d, base, sample), svar.premium_2026(lv)
    assert f1.variables == [*CH4_VARS[:-1], "SPREAD_ID", "EXRATE"] and len(f1.index) == 76
    assert [r for r in f1.spec.regressors("SPREAD_ID") if r[1] == 0] == \
        [("const", 0)] + [(v, 0) for v in [*svar.EXTERNAL, "IRATE"]] + [(x, 0) for x in svar.COVID]
    for eq in CH4_VARS:
        has = any(r[0] == "SPREAD_ID" for r in spec.regressors(eq))
        assert has == (eq not in svar.EXTERNAL)                             # lag di semua persamaan domestik
        assert (("SPREAD_ID", 0) in spec.regressors(eq)) == (eq == "EXRATE")
        assert f0.equations[eq].coef.equals(f1.equations[eq].coef) == (not has)
    for start in (None, svar.BRIDGE_HD_START):
        gap, contrib = svar.historical_decomposition(f1, start)
        assert np.allclose(contrib.sum(axis=2), gap.to_numpy())


@pytest.fixture(scope="module")
def premium():
    return svar.premium_runs(svar.load_levels()).set_index(["de_tren", "varian"])


def test_nominal_indonesia_premium_fails_a_priori_rule_for_2024_2026_reer(premium):
    for trend in svar.STAB_TRENDS:
        n = premium.loc[(trend, "nominal")]
        assert not n.premi_lolos and abs(n.REER_premi) < svar.PREMIUM_SHARE * abs(n.REER_galat)   # aturan a priori: gagal
        assert n["premi→EXRATE_h0"] < 0                                            # tanda dampak sesuai teori
        assert n.p_F_REER > 0.4                                                    # s tidak masuk persamaan REER
        assert n["IRATE→premi_h0"] > 0.15                                          # spread nominal memuat sikap BI
        q1 = premium.loc[(trend, "nominal + dummy Q1")]
        assert not q1.premi_lolos and abs(q1.REER_premi - n.REER_premi) < 0.15     # pergantian seri tidak mengubah putusan
        r = premium.loc[(trend, "riil")]
        # riil: tetap ke arah depresiasi, tetapi gagal di ketiga de-tren (vintage Okt s.d. 2026Q2: ≤ −1 log poin dan
        # lolos di Hamilton)
        assert r.REER_premi < 0 and not r.premi_lolos
    h = premium.loc[("hamilton", "nominal")]
    assert h.maks_modulus > 1 and h["IRATE→EXRATE"] < 0
    # sejak vintage 2026-12-22 exchange rate puzzle muncul di sampel pendek ini juga tanpa premi (dulu > 0)
    assert premium.loc[("hamilton", "tanpa (sampel sama)"), "IRATE→EXRATE"] < 0


def test_a_priori_rules_also_fail_in_registered_window_2026q2():
    # Aturan keputusan ditulis untuk jendela 2024Q1–2026Q2; memperpanjang sampel tidak boleh mengubah putusan utamanya.
    lv = svar.load_levels()
    p = svar.premium_runs(lv, end="2026Q2").set_index("varian")
    assert not p.loc["nominal", "premi_lolos"].any()
    e = svar.energy_runs(lv, end="2026Q2").set_index("varian")
    assert not any(e.loc[split, "energi_lolos"].all() for split in svar.ENERGY_SPLITS)


def test_equity_channel_order_main_vs_last_and_external_block_identical():
    lv = svar.load_levels()
    base = svar.baseline_2026(lv, svar.EQUITY_END)
    a, c = svar.equity_2026(lv), svar.equity_2026(lv, last=True)
    assert a.variables == [*CH4_VARS[:-1], "EQ_REL", "EXRATE"] and c.variables == [*CH4_VARS, "EQ_REL"]
    assert a.sample == c.sample == base.sample == ("2003Q2", "2026Q2") and len(a.index) == 93   # sesuai desain, bukan BRIDGE_END
    zero = lambda f, eq: [r[0] for r in f.spec.regressors(eq) if r[1] == 0 and r[0] in f.variables]
    assert zero(a, "EQ_REL") == [*svar.EXTERNAL, "IRATE"] and zero(c, "EQ_REL") == [*svar.EXTERNAL, "IRATE", "EXRATE"]
    assert "EQ_REL" in zero(a, "EXRATE") and "EQ_REL" not in zero(c, "EXRATE")
    for f in (a, c):
        for eq in CH4_VARS:
            lags = {r[1] for r in f.spec.regressors(eq) if r[0] == "EQ_REL" and r[1] > 0}
            assert lags == (set() if eq in svar.EXTERNAL else {1, 2})        # lag di semua persamaan domestik
            if eq in svar.EXTERNAL:
                assert np.allclose(f.equations[eq].coef, base.equations[eq].coef)   # block exogeneity
        for start in (None, svar.BRIDGE_HD_START):
            gap, contrib = svar.historical_decomposition(f, start)
            assert np.allclose(contrib.sum(axis=2), gap.to_numpy())
    # shock REER tidak menggerakkan q di dampak pada (a); shock q tidak menggerakkan REER di dampak pada (c)
    assert svar.irf(a, 0)[0, a.variables.index("EQ_REL"), a.variables.index("EXRATE")] == pytest.approx(0, abs=1e-9)
    assert svar.irf(c, 0)[0, c.variables.index("EXRATE"), c.variables.index("EQ_REL")] == pytest.approx(0, abs=1e-9)


def test_equity_q_is_detrended_with_the_same_method_as_other_trended_variables():
    from laut.build import detrend
    lv = svar.load_levels()
    for trend in svar.STAB_TRENDS:
        d = svar.equity_data(lv, trend)
        q = detrend(lv["EQ_REL"], ("2000Q1", svar.EQUITY_END), trend, svar.COVID_GAP)
        assert np.allclose(d["EQ_REL"], q.loc[d.index]) and str(d.index[-1]) == svar.EQUITY_END


def test_equity_verdict_applies_a_priori_rule():
    def er(a, c, b=(True, True, True)):
        return pd.DataFrame([{"varian": n, "q_lolos": x} for n, xs in
                             zip(svar.EQUITY_RUNS, (a, b, c)) for x in xs] + [{"varian": "tanpa (sampel sama)"}])
    yes, two = (True,) * 3, (True, True, False)
    assert svar.equity_verdict(er(yes, yes)) == "lolos"
    assert svar.equity_verdict(er(yes, two)) == "lolos, bergantung urutan"
    assert svar.equity_verdict(er(two, yes)) == "tidak lolos"                # (b)/(c) bukan jalan kedua


def test_equity_premium_fails_a_priori_rule_because_of_explosive_kinked_and_depends_on_ordering():
    er = svar.equity_runs(svar.load_levels())
    assert svar.equity_verdict(er) == "tidak lolos"
    r = er.set_index(["de_tren", "varian"])
    a, c = r.xs(svar.EQUITY_MAIN, level="varian"), r.xs(svar.EQUITY_LAST, level="varian")
    assert (a.q_pangsa_galat >= svar.PREMIUM_SHARE).all()                     # besarannya cukup di 3 de-tren, tetapi …
    assert a.loc["kinked", "maks_modulus"] > 1 and list(a.q_lolos) == [True, True, False]   # … tren patah eksplosif
    assert (c.q_pangsa_galat < svar.PREMIUM_SHARE).all() and not c.q_lolos.any()            # dan bergantung urutan
    assert (a["q→EXRATE_h0"] > 0).all() and c.tanda_REER_dampak.isna().all()
    assert (a["inovasi_q_2026Q1"] < 0).all() and (a["inovasi_q_2026Q2"] < -3).all()         # cek validitas (5)


def test_fix_passthrough_recovers_feedback_and_orthogonal_shocks(sim):
    # q ↔ REER simultan: REER = λq + …, q = μREER + …; OLS urutan (a) bias, λ yang benar memulihkan μ
    rng, d = np.random.default_rng(3), sim[0].data.copy()
    lam, mu, q, r = 0.10, 0.60, np.zeros(len(d)), np.zeros(len(d))
    ir, wg, gd = (d[v].to_numpy() for v in ("IRATE", "WRGDPSA", "RGDPSA"))
    for t in range(1, len(d)):
        a = -0.4 * ir[t] + 0.5 * q[t - 1] + rng.normal()
        b = 0.3 * wg[t] + 0.2 * gd[t] + 0.5 * r[t - 1] + rng.normal()
        q[t] = (a + mu * b) / (1 - lam * mu)
        r[t] = lam * q[t] + b
    d["EQ_REL"], d["EXRATE"] = q, r
    a = svar.fit(d, svar.with_premium(svar.baseline_spec(), "EQ_REL"), sim[0].sample)
    assert a.equations["EXRATE"].coef[("EQ_REL", 0)] > lam + 0.2                      # bias simultan
    f = svar.fix_passthrough(a, lam)
    v = f.variables
    assert abs(-f.A0[v.index("EQ_REL"), v.index("EXRATE")] - mu) < 0.05 and -f.A0[v.index("EXRATE"), v.index("EQ_REL")] == lam
    e = f.residuals()
    assert abs(np.corrcoef(e["EQ_REL"], e["EXRATE"])[0, 1]) < 1e-8
    assert a.equations["RGDPSA"].coef.equals(f.equations["RGDPSA"].coef)              # persamaan lain tidak berubah
    gap, contrib = svar.historical_decomposition(f, str(f.index[-40]))
    assert np.allclose(contrib.sum(axis=2), gap.to_numpy())


def test_lambda_rules_follow_registered_design():
    runs = pd.DataFrame([{"de_tren": t, "lambda": l, "q_pangsa_galat": 4 * l, "maks_modulus": 0.9}
                         for t in ("x", "y") for l in svar.LAMBDA_GRID])
    star = svar.lambda_star(runs)
    assert star == {"x": 0.065, "y": 0.065}                                          # 4 × 0,0625 = ¼
    assert svar.lambda_verdict(-0.02, 0.05, star, runs) == "ditolak"
    assert svar.lambda_verdict(0.07, 0.12, star, runs) == "didukung"
    assert svar.lambda_verdict(0.02, 0.12, star, runs) == "tidak konklusif"
    assert svar.lambda_verdict(0.07, 0.12, star, runs.assign(maks_modulus=1.01)) == "tidak konklusif"
    assert svar.lambda_star(runs.assign(q_pangsa_galat=-1.0)) == {"x": np.inf, "y": np.inf}


def test_msci_passthrough_is_small_fragile_and_leaves_equity_channel_inconclusive():
    from laut import event
    fits, ret = svar.equity_lambda_fits(svar.load_levels()), event.load_returns()
    assert svar.equity_lambda_check(fits).ok.all()                                   # kedua ujung = urutan (a) dan (c)
    m = event.passthrough(ret)
    assert m["lo90"] < 0 < m["lambda"] < 0.05 < m["hi90"] < 0.09                      # nol tidak ditolak
    runs = svar.equity_lambda_runs(fits, sorted({*svar.LAMBDA_GRID, m["lo90"], m["hi90"]}))
    assert svar.lambda_verdict(m["lo90"], m["hi90"], svar.lambda_star(runs), runs) == "tidak konklusif"
    assert not svar.ordering_test(fits, m["lambda"], m["se"]).signifikan.all()        # aturan 1: 2 dari 3
    no_oct = event.passthrough(ret, [e for e in event.PASS_EVENTS if e != "2026-10-15"])
    assert no_oct["lambda"] < 0                                                       # aturan 3: tanda berbalik


@pytest.fixture(scope="module")
def fiscal_hamilton():
    return svar.fiscal_data(svar.load_levels())


def test_fiscal_channel_structure_follows_registered_design(fiscal_hamilton):
    d = fiscal_hamilton
    base, a, b = (svar.fiscal_fit(d, r) for r in (svar.FISCAL_BASE, svar.FISCAL_MAIN, svar.FISCAL_LAST))
    assert str(d.index[0]) == "2005Q3" and a.sample == b.sample == base.sample == ("2006Q1", "2026Q3") and len(a.index) == 83
    assert a.variables == [*CH4_VARS[:-1], "FIS", "EXRATE"] and b.variables == [*CH4_VARS, "FIS"]
    zero = lambda f, eq: [r[0] for r in f.spec.regressors(eq) if r[1] == 0 and r[0] in f.variables]
    assert zero(a, "FIS") == CH4_VARS[:-1] and zero(b, "FIS") == CH4_VARS     # semua variabel sebelum dirinya
    assert "FIS" in zero(a, "EXRATE") and not any("FIS" in zero(b, eq) for eq in CH4_VARS)
    for f in (a, b):
        assert f.spec.dummies["FIS"] == svar.COVID
        assert {r for r in f.spec.regressors("FIS") if r[1] > 0} == {(v, lag) for v in f.variables for lag in (1, 2)}
        for eq in CH4_VARS:
            lags = {r[1] for r in f.spec.regressors(eq) if r[0] == "FIS" and r[1] > 0}
            assert lags == (set() if eq in svar.EXTERNAL else {1, 2})
            assert [v for v in zero(f, eq) if v != "FIS"] == zero(base, eq)   # tidak ada restriksi nol baru
            if eq in svar.EXTERNAL:
                assert np.allclose(f.equations[eq].coef, base.equations[eq].coef)
        gap, contrib = svar.historical_decomposition(f, svar.BRIDGE_HD_START)
        assert np.allclose(contrib.sum(axis=2), gap.to_numpy())


def test_fiscal_ratios_are_detrended_like_other_variables_and_quarterly_ratio_has_no_seasonality():
    from laut.build import detrend
    lv = svar.load_levels()
    fl = svar.fiscal_levels(lv)
    assert str(fl["FIS"].first_valid_index()) == "2002Q4" and fl["FIS"].loc["2026Q3"] == pytest.approx(17.5559)
    for trend in svar.STAB_TRENDS:
        d = svar.fiscal_data(lv, trend)
        assert np.allclose(d["FIS"], detrend(fl["FIS"], ("2000Q1", svar.FISCAL_END), trend, svar.COVID_GAP).loc[d.index])
    raw = pd.read_csv(svar.PROC / svar.FISCAL_FILE, index_col="period")
    q = 100 * raw["int"] / raw["rev"]
    q.index = pd.PeriodIndex(q.index, freq="Q")
    swing = lambda s: (np.log(s) - np.log(s).rolling(5, center=True).mean()).groupby(s.index.quarter).mean().abs().max()
    assert swing(fl["FIS_Q"].dropna()) < 0.25 * swing(q)


def test_fiscal_verdict_reads_validity_first_then_ordering():
    yes, two = (True,) * 3, (True, True, False)

    def fr(valid, a, b, other=yes):
        rows = [{"varian": svar.FISCAL_MAIN, "valid": v, "fis_lolos": x} for v, x in zip(valid, a)]
        rows += [{"varian": svar.FISCAL_LAST, "valid": False, "fis_lolos": x} for x in b]
        rows += [{"varian": "bunga/perpajakan", "valid": True, "fis_lolos": x} for x in other]
        return pd.DataFrame(rows + [{"varian": svar.FISCAL_BASE}])
    assert svar.fiscal_verdict(fr(two, yes, yes)) == "persamaan fiskal tidak teridentifikasi"
    assert svar.fiscal_verdict(fr(yes, two, yes)) == "tidak lolos"                      # kepekaan bukan jalan kedua
    assert svar.fiscal_verdict(fr(yes, yes, two)) == "lolos, bergantung urutan"
    assert svar.fiscal_verdict(fr(yes, yes, yes)) == "lolos"


def test_scaled_response_hits_requested_impact(fiscal_hamilton):
    f = svar.fiscal_fit(fiscal_hamilton)
    own = svar.scaled_response(f, "IRATE", "IRATE", 0.5, svar.bootstrap_irf(f, 20, svar.PEAK_H))
    assert own.loc[0, ["nilai", "p05", "p95"]].to_numpy(dtype=float) == pytest.approx(0.5)
    th, i, k = svar.irf(f, 8), f.variables.index("FIS"), f.variables.index("IRATE")
    assert np.allclose(svar.scaled_response(f, "IRATE", "FIS", 0.5).nilai, th[:, i, k] * 0.5 / f.sigma[k])


def test_fiscal_equation_is_not_identified_and_contribution_is_below_quarter_anyway():
    fr, hd = svar.fiscal_runs(svar.load_levels())
    assert svar.fiscal_verdict(fr) == "persamaan fiskal tidak teridentifikasi"
    a = fr[fr.varian == svar.FISCAL_MAIN].set_index("de_tren")
    assert list(a.index) == list(svar.STAB_TRENDS) and list(a.valid) == [True, True, False]
    assert (a["COMM→fis_rata"] < 0).all()                                        # komoditas: tanda benar di 3/3
    assert (a.loc["kinked", ["RGDPSA→fis_rata", "RGDPSA→fis_h4", "RGDPSA→fis_min"]] > 0).all()   # gagal di ketiga bacaan
    assert (a.fis_pangsa_galat < svar.PREMIUM_SHARE).all() and not fr.fis_lolos.fillna(False).astype(bool).any()
    assert (a.maks_modulus < 1).all()
    end = hd[(hd.varian == svar.FISCAL_MAIN) & (hd.kuartal == pd.Period(svar.FISCAL_END, "Q"))].set_index("de_tren")
    assert np.allclose(end.FIS, a.REER_fis) and np.allclose(end[[*CH4_VARS, "FIS"]].sum(axis=1), end.galat)


def test_start_date_sensitivity_of_baseline_reer_response_to_policy_rate(base2026):
    fits = svar.start_fits(svar.load_levels())
    assert list(svar.START_DATES) == ["2003Q2", "2005Q3", "2006Q1", "2007Q4"] and len(fits) == 12
    h = {s: fits[("hamilton", s)] for s in svar.START_DATES}
    assert np.allclose(h["2003Q2"].A0, base2026.A0) and h["2003Q2"].sample == base2026.sample      # baris pertama = baseline
    peak = {s: svar.indicator_values(f)[("IRATE", "EXRATE")] for s, f in h.items()}
    assert peak["2003Q2"] > 0.5 and peak["2005Q3"] > 0 and peak["2006Q1"] < 0 and peak["2007Q4"] < 0   # tanda berbalik
    assert all(svar.indicator_values(fits[(t, s)])[("IRATE", "EXRATE")] < 0 for t in ("hp", "kinked") for s in svar.START_DATES)
    paths = svar.start_responses(fits).query("shock == 'IRATE' and respons == 'EXRATE'")
    assert (paths[paths.h == 0].nilai < 0).all() and (paths[paths.h == 8].nilai > 0).all()           # turun dulu, lalu naik: 12/12
    r = svar.start_responses({("hamilton", "2003Q2"): h["2003Q2"]}).set_index(["shock", "respons", "h"]).nilai
    assert r[("EXRATE", "IRATE", 0)] == 0 and r[("IRATE", "EXRATE", 4)] * h["2003Q2"].sigma[8] / 0.5 == pytest.approx(peak["2003Q2"])
