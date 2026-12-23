"""Event study MSCI (`laut.event`): data sintetis, tanpa jaringan."""
import numpy as np
import pandas as pd

from laut import event


def synthetic(seed: int = 0, shock: float = -12.0, end: str = "2026-10-30") -> dict[str, pd.Series]:
    """EEM/ACWI acak; EIDO = 0,1 + 0,8·EEM + galat; AR `shock` di hari 0 peristiwa 15/10/2026 (hari bursa 16/10)."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2024-06-03", end)
    eem = pd.Series(rng.normal(0, 1.0, len(idx)), idx)
    eido = 0.1 + 0.8 * eem + pd.Series(rng.normal(0, 1.2, len(idx)), idx)
    eido.loc["2026-10-16"] += shock
    jkt = idx[idx.dayofweek < 4]                       # kalender Jakarta berbeda (tanpa Jumat)
    ihsg = pd.Series(rng.normal(0, 1.0, len(jkt)), jkt)
    return {"EIDO": eido, "EEM": eem, "ACWI": eem + rng.normal(0, 0.2, len(idx)), "IHSG": ihsg}


def test_event_day_is_first_session_after_gmt_announcement_date():
    idx = pd.DatetimeIndex(["2026-10-15", "2026-10-16", "2026-10-19"])
    assert idx[event.event_day(idx, "2026-10-15")] == pd.Timestamp("2026-10-16")
    assert idx[event.event_day(idx, "2026-10-17")] == pd.Timestamp("2026-10-19")   # akhir pekan


def test_jakarta_factors_use_previous_and_same_us_session():
    us = pd.Series([1.0, 2.0, 3.0], pd.DatetimeIndex(["2026-10-14", "2026-10-15", "2026-10-19"]), name="EEM")
    f = event.jakarta_factors(us, pd.DatetimeIndex(["2026-10-15", "2026-10-16", "2026-10-19"]))
    assert f["EEM_prev"].tolist() == [1.0, 2.0, 0.0]   # 19/10: AS libur 16/10 → tidak ada sesi baru, 15/10 tidak diulang
    assert f["EEM_same"].tolist() == [2.0, 0.0, 3.0]


def test_jakarta_factors_accumulate_us_sessions_while_jakarta_is_closed():
    us = pd.Series([1.0, 2.0, 4.0, 8.0, 16.0], pd.bdate_range("2026-10-12", "2026-10-16"), name="EEM")
    f = event.jakarta_factors(us, pd.DatetimeIndex(["2026-10-13", "2026-10-16"]))   # Jakarta libur 14–15/10
    assert f["EEM_prev"].tolist() == [1.0, 2.0 + 4.0 + 8.0]   # return 13→16/10 memuat sesi AS 13, 14, dan 15/10
    assert f["EEM_same"].tolist() == [2.0, 16.0]


def test_jakarta_factors_count_every_us_session_once_across_holidays():
    rng = np.random.default_rng(3)
    days = pd.bdate_range("2025-01-01", "2025-12-31")
    us = pd.Series(rng.normal(size=len(days)), days, name="EEM")[rng.random(len(days)) > 0.05]
    jkt = days[5:][rng.random(len(days) - 5) > 0.08]          # mulai setelah ada sesi AS sebelumnya
    f = event.jakarta_factors(us, jkt)
    first = us.index.searchsorted(jkt[0]) - 1                 # hari Jakarta pertama: hanya sesi AS terakhir sebelumnya
    assert np.isclose(f["EEM_prev"].sum(), us.iloc[first:us.index.searchsorted(jkt[-1])].sum())


def test_jakarta_factors_are_missing_before_the_first_us_session():
    us = pd.Series([1.0, 2.0], pd.DatetimeIndex(["2026-10-14", "2026-10-15"]), name="EEM")
    f = event.jakarta_factors(us, pd.DatetimeIndex(["2026-10-13", "2026-10-14", "2026-10-15"]))
    assert f["EEM_prev"].isna().tolist() == [True, True, False] and f["EEM_prev"].iloc[2] == 1.0


def test_market_model_recovers_beta_and_injected_abnormal_return():
    tab = event.event_table(synthetic()).set_index(["aset", "model", "peristiwa", "jendela"])
    r = tab.loc[("EIDO", "pasar EEM", "2026-10-15", "[+0,+0]")]
    assert abs(r["b_EEM"] - 0.8) < 0.1 and abs(r["sigma"] - 1.2) < 0.15
    assert abs(r["CAR"] + 12) < 4 and r["t_BW"] < -6 and r["p_empiris"] < 0.01
    quiet = tab.loc[("EIDO", "pasar EEM", "2026-04-20", "[+0,+0]")]
    assert abs(quiet["t_BW"]) < 3.5
    assert r["L"] == 1 and tab.loc[("EIDO", "pasar EEM", "2026-10-15", "[+0,+20]"), "L"] == 11   # dipotong di 30/10


def test_crossed_breaks_counts_return_on_break_day():
    idx = pd.DatetimeIndex(["2026-10-29", "2026-10-30", "2026-11-02", "2026-11-03"])
    br = {"2026-11-02": "HSC"}
    assert event.crossed_breaks(idx, 0, 1, br) == ""            # s.d. 30/10: komposisi lama
    assert event.crossed_breaks(idx, 1, 2, br) == "2026-11-02"  # return 30/10 → 2/11 melintasi patahan
    assert event.crossed_breaks(idx, 3, 3, br) == ""            # sesudah patahan: komposisi baru saja


def test_ihsg_windows_across_composition_break_are_flagged_not_dropped():
    tab = (event.event_table(synthetic(end="2026-11-30")).set_index(["aset", "model", "peristiwa", "jendela"])
           .sort_index())
    ihsg = tab.loc[("IHSG", "Dimson EEM", "2026-10-15")]
    assert ihsg.loc["[+0,+20]", "patahan"] == "2026-11-02" and ihsg.loc["[+0,+20]", "L"] == 21
    assert ihsg.loc["[+0,+5]", "patahan"] == ""                # 19/10–27/10 (kalender sintetis Sen–Kam)
    assert (tab.loc[("EIDO", "pasar EEM", "2026-10-15"), "patahan"] == "").all()   # patahan hanya milik IHSG
    nov = tab.loc[("EIDO", "pasar EEM", "2026-11-11", "[+0,+0]")]
    assert nov["hari0"] == pd.Timestamp("2026-11-12").date()   # 11/11 setelah close AS → hari 0 = 12/11
    assert tab.loc[("IHSG", "Dimson EEM", "2026-11-11", "[-5,-1]"), "patahan"] == ""   # 4/11–11/11: sudah komposisi baru
    assert tab.loc[("IHSG", "Dimson EEM", "2026-11-11", "[-20,-1]"), "patahan"] == "2026-11-02"
    assert event.ytd_share(synthetic(end="2026-11-30"), "IHSG", "Dimson EEM")["patahan"] == "2026-11-02"


def test_empirical_p_ranks_against_rolling_sums():
    resid = pd.Series(np.arange(10, dtype=float))
    assert event.empirical_p(resid, -1.0, 1) == 1 / 11
    assert event.empirical_p(resid, 100.0, 2) == 1.0


def test_ytd_share_splits_cumulative_abnormal_return():
    s = event.ytd_share(synthetic())
    assert np.isclose(s["AR_hari_peristiwa"] + s["AR_lainnya"], s["AR_kumulatif"])
    # peristiwa 2025 tidak ikut; peristiwa sesudah data terakhir (30/10: November Index Review) belum punya hari 0
    n2026 = sum("2026-01-01" <= ev < "2026-10-30" for ev in event.EVENTS)
    assert n2026 < len(event.EVENTS) and s["n_hari_peristiwa"] == 2 * n2026 and s["AR_hari_peristiwa"] < -5
    assert s["patahan"] == ""                                   # EIDO tidak punya patahan komposisi


def synthetic_fx(seed: int = 1, shock: float = -1.5) -> dict[str, pd.Series]:
    """Enam kurs H.10 acak; rupiah (kalender Jakarta) = 0,6·keranjang sesi sebelumnya + 0,2·sesi sama + galat;
    AR `shock` (rupiah melemah) di hari 0 peristiwa 15/10/2026."""
    rng = np.random.default_rng(seed)
    us = pd.bdate_range("2024-06-03", "2026-10-30")
    ret = {c: pd.Series(rng.normal(0, 1.0, len(us)), us) for c in event.FX_BASKET}
    f = event.jakarta_factors(pd.concat(ret.values(), axis=1).mean(axis=1).rename("ASIAFX"),
                              us[us.dayofweek != 2])   # kalender Jakarta berbeda (tanpa Rabu)
    rup = 0.6 * f["ASIAFX_prev"] + 0.2 * f["ASIAFX_same"] + pd.Series(rng.normal(0, 0.3, len(f)), f.index)
    rup.loc["2026-10-16"] += shock
    return {**ret, "RUPIAH": rup}


def test_fx_basket_leave_one_out_excludes_the_placebo_currency():
    ret = synthetic_fx()
    others = [c for c in event.FX_BASKET if c != "MYR"]
    assert np.allclose(event.fx_basket(ret, exclude="MYR"), pd.concat([ret[c] for c in others], axis=1).mean(axis=1))
    assert np.allclose(event.fx_basket(ret), pd.concat([ret[c] for c in event.FX_BASKET], axis=1).mean(axis=1))


def test_rupiah_dimson_recovers_betas_and_injected_depreciation():
    tab = event.event_table(synthetic_fx()).set_index(["aset", "model", "peristiwa", "jendela"])
    r = tab.loc[("RUPIAH", "Dimson FX Asia", "2026-10-15", "[+0,+0]")]
    assert abs(r["b_ASIAFX_prev"] - 0.6) < 0.15 and abs(r["b_ASIAFX_same"] - 0.2) < 0.15   # ±3 SE, n ≈ 209
    assert abs(r["CAR"] + 1.5) < 0.8 and r["t_BW"] < -3 and r["p_empiris"] < 0.02
    assert r["hari0"] == pd.Timestamp("2026-10-16").date()
    for model in ("rata-rata konstan", "disesuaikan FX Asia"):          # model pembanding ikut dihitung
        assert tab.loc[("RUPIAH", model, "2026-10-15", "[+0,+0]"), "CAR"] < 0
    plc = tab.loc[("MYR", "plasebo, Dimson FX Asia", "2026-10-15", "[+0,+0]")]
    assert abs(plc["t_BW"]) < 3.5


def _pass_sim(rng, lam, z, sets, n_days=240, noise=0.6):
    """Jalur plasebo dan peristiwa: saham = 0,8z + derau, rupiah = λ·saham + derau."""
    i_pl, i = rng.normal(0, 1.5, n_days), 0.8 * z + rng.normal(0, 1.5, len(z))
    return lam * i + rng.normal(0, noise, len(z)), i, lam * i_pl + rng.normal(0, noise, n_days), i_pl


def test_wald_ar_recovers_lambda_and_covers_at_nominal_rate():
    rng, z = np.random.default_rng(0), np.array([-10.9, -0.1, -2.9, -3.8, -14.9])
    sets = event.placebo_sets(np.arange(240), 5, rng, n=500)
    grid, est, hit = np.round(np.arange(-300, 501, 5) / 1000, 3), [], []
    for _ in range(400):
        r, i, r_pl, i_pl = _pass_sim(rng, 0.10, z, sets)
        o = event.wald_ar(r, i, z, r_pl, i_pl, sets, grid)
        est.append(o["lambda"])
        hit.append(o["lo90"] <= 0.10 <= o["hi90"])
    assert abs(np.mean(est) - 0.10) < 0.01 and 0.85 < np.mean(hit) < 0.95
    assert np.isclose(o["n_efektif"], (z @ z) ** 2 / (z ** 4).sum())


def test_placebo_sets_respect_spacing_and_seed():
    pos = np.r_[np.arange(0, 100), np.arange(130, 240)]
    a, b = (event.placebo_sets(pos, 5, np.random.default_rng(1), n=300) for _ in range(2))
    assert np.array_equal(a, b) and a.shape == (300, 5)
    assert np.diff(np.sort(pos[a], axis=1), axis=1).min() >= event.PASS_GAP


def test_mean_path_averages_cumulative_returns_and_flags_short_windows():
    ar = pd.Series([1.0, 2.0, 3.0, 4.0], index=pd.bdate_range("2026-01-05", periods=4))
    assert event.mean_path(ar, ar.index[[1]], 0, 2)[0] == np.mean([2, 5, 9])
    assert event.mean_path(ar, ar.index[[2]], -2, -1)[0] == np.mean([1, 3])
    assert np.isnan(event.mean_path(ar, ar.index[[3]], 0, 1)[0])


def test_pool_days_stay_inside_window_and_away_from_events():
    idx = pd.bdate_range("2024-09-01", "2026-12-18")
    est = idx[event.pool_days(idx, 5)]
    assert est[0] >= pd.Timestamp(event.ESTIMATION[0]) and est[-1] + pd.offsets.BDay(5) <= pd.Timestamp(event.ESTIMATION[1])
    pos = event.pool_days(idx, 5, "2026")
    assert all(np.abs(pos - event.event_day(idx, e)).min() > 5 for e in event.EVENTS)
