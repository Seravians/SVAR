"""Blok fiskal: pembaca SEKI/SSKI, kumulatif → arus, patokan LKPP, stok utang, identitas dekomposisi, dan r − g (tanpa jaringan)."""
import numpy as np
import pandas as pd
import pytest

from laut import fiskal
from laut.build import load_raw
from laut.fiskal import FLOWS, PARTS, benchmark, debt_stock, decompose, decumulate, ifs_flows, number_on_page


def _q(start: str, n: int) -> pd.PeriodIndex:
    return pd.period_range(start, periods=n, freq="Q")


# ---------------------------------------------------------------- arus


def test_decumulate_restarts_each_year_and_does_not_bridge_gaps():
    ytd = pd.Series([10.0, 25, 45, 80, 12, 30], index=_q("2024Q1", 6))
    assert decumulate(ytd).tolist() == [10, 15, 20, 35, 12, 18]
    holed = decumulate(ytd.drop(pd.Period("2024Q2")))
    assert np.isnan(holed["2024Q3"]) and holed["2024Q4"] == 35


def test_ifs_switch_from_flows_to_cumulative_is_undone():
    """Pola arsip IFS: arus s.d. 2020Q2, kumulatif sejak 2020Q3 (termasuk 2021 dan seterusnya)."""
    true = pd.DataFrame({k: np.arange(1.0, 13) * (i + 1) for i, k in enumerate(FLOWS)}, index=_q("2019Q1", 12))
    raw = true.copy()
    ytd = true.groupby(true.index.year).cumsum()
    raw.loc["2020Q3":] = ytd.loc["2020Q3":]
    pd.testing.assert_frame_equal(ifs_flows(raw), true, check_freq=False)


def test_benchmark_hits_audited_totals_and_leaves_running_year_alone():
    idx = _q("2024Q1", 6)
    f = pd.DataFrame({"rev": [90.0, 110, 100, 100, 50, 60], "tax": [70.0, 80, 75, 75, 40, 45],
                      "int": [10.0, 9, 11, 10, 12, 12], "bal": [-20.0, 15, 5, -40, 3, -4]}, index=idx)
    lkpp = pd.DataFrame({"rev": [404.0], "tax": [297.0], "int": [42.0], "exp": [462.0], "bal": [-58.0]}, index=[2024])
    out, gap = benchmark(f, lkpp)
    y = out.loc["2024Q1":"2024Q4"].sum()
    assert y["rev"] == pytest.approx(404) and y["int"] == pytest.approx(42) and y["bal"] == pytest.approx(-58)
    pd.testing.assert_frame_equal(out.loc["2025Q1":], f.loc["2025Q1":], check_freq=False)
    assert gap.loc[2024, "int"] == pytest.approx((40 / 42 - 1) * 100)
    assert fiskal.quality(gap)[2024] == "sedang"


def test_kita_interest_is_primary_minus_balance_and_must_agree_when_printed(tmp_path):
    head = "periode,variabel,nilai\n"
    base = "2024Q1,rev,100\n2024Q1,tax,80\n2024Q1,bal,-5\n2024Q1,pb,7\n2024Q2,rev,210\n2024Q2,tax,170\n2024Q2,bal,4\n2024Q2,pb,30\n"
    ok, bad = tmp_path / "ok.csv", tmp_path / "bad.csv"
    ok.write_text(head + base + "2024Q2,int,26.1\n")
    bad.write_text(head + base + "2024Q2,int,28\n")
    assert fiskal.load_kita(ok)["int"].tolist() == [12, 26.1]
    with pytest.raises(ValueError, match="bunga"):
        fiskal.load_kita(bad)


def test_number_on_page_needs_whole_token():
    assert number_on_page("surplus Rp18,0 triliun; (204,2)", "18,0") and number_on_page("(204,2)", "204,2")
    assert not number_on_page("surplus Rp118,0 triliun", "18,0")
    assert not number_on_page("Rp18,05 triliun", "18,0")
    assert not number_on_page("Rp1.320,73", "320,73")


# ---------------------------------------------------------------- pembaca BI


def test_seki_reads_realisation_not_budget_and_first_of_duplicate_years():
    rows = [("", "KETERANGAN", 2021.0, 2022.0, 2023.0, 2024.0, "2025", 2023.0),
            ("1", "APBN", "", "", "", "", "", ""),
            ("2", "Belanja Negara", 1.0, 2.0, 3.0, 4.0, 5.0, 6.0),
            ("3", "Realisasi", "", "", "", "", "", ""),
            ("4", "Belanja Negara", 10.0, 20.0, 30.0, 40.0, 50.0, 99.0)]
    assert fiskal.parse_seki_annual(rows, "Belanja Negara") == {2021: 10, 2022: 20, 2023: 30, 2024: 40, 2025: 50}
    with pytest.raises(ValueError):
        fiskal.parse_seki_annual(rows, "Tidak Ada")


def test_sski_takes_only_quarter_end_months():
    rows = [("KOMPONEN", "SATUAN", 2023.0, "2024", "", "", ""),
            ("", "", "", "Feb", "Mar", "May", "Jun"),
            ("Rasio Utang Pemerintah Pusat", "%", 1.0, 1.0, 1.0, 1.0, 1.0),
            ("Utang Pemerintah", "Rp Miliar", 7e6, 8.0e6, 8.1e6, 8.2e6, "…"),
            ("Valas", "Rp Miliar", 1e6, 1e6, 1.1e6, 1e6, 1e6),
            ("SBN Valas2)", "Rp Miliar", 1e6, 1e6, 1.2e6, 1e6, 1e6)]
    d = fiskal.parse_sski_debt(rows)
    assert d.index.astype(str).tolist() == ["2024Q1"]
    assert d.iloc[0].tolist() == pytest.approx([8100, 2300])


# ---------------------------------------------------------------- utang dan identitas


def test_debt_stock_rejects_copied_quarter():
    idx = pd.period_range("2015Q1", "2015Q4", freq="Q")
    q = pd.DataFrame({"debt": [2795.8, 2507.5, 3091.1, 3113.6], "debt_fx": 1000.0}, index=idx)
    none = pd.DataFrame({"debt": [], "debt_fx": []}, index=pd.PeriodIndex([], freq="Q"), dtype=float)
    assert debt_stock(q, none).loc["2015Q2", "debt"] == fiskal.DEBT_FIX["2015Q2"][0]
    assert debt_stock(q, none).loc["2026Q3", "sumber_utang"] == "sementara (valas turunan)"
    later = pd.concat([q, pd.DataFrame({"debt": [10300.0], "debt_fx": [3100.0]}, index=pd.PeriodIndex(["2026Q3"], freq="Q"))])
    assert debt_stock(later, none).loc["2026Q3"].tolist() == [10300, 3100, "QPSD"]   # angka terbit mengganti sementara
    q.loc["2015Q4", "debt"] = 3091.1
    with pytest.raises(ValueError, match="identik"):
        debt_stock(q, none)


def _simulate(sfa: float, n: int = 12) -> pd.DataFrame:
    """Utang yang mengikuti hukum gerak dengan SFA tetap; 30% valas."""
    rng = np.random.default_rng(1)
    t = pd.DataFrame({"gdp4": 1000 * np.cumprod(1 + rng.uniform(0, 0.04, n)), "int": rng.uniform(4, 8, n),
                      "pb": rng.uniform(-6, 6, n), "eop": 15000 * np.cumprod(1 + rng.uniform(-0.05, 0.05, n))}, index=_q("2020Q1", n))
    t["rgdp4"] = t["gdp4"] / np.cumprod(1 + rng.uniform(0, 0.02, n))
    d = [400.0]
    for k in range(1, n):
        fx = t["eop"].iloc[k] / t["eop"].iloc[k - 1] - 1
        d.append(d[-1] * (1 + 0.3 * fx) + t["int"].iloc[k] - t["pb"].iloc[k] + sfa)
    return t.assign(debt=d, debt_fx=0.3 * np.array(d))


@pytest.mark.parametrize("sfa", [0.0, 5.0])
def test_decomposition_is_exact_and_residual_equals_sfa(sfa):
    t = _simulate(sfa)
    dec = decompose(t)
    ratio = 100 * t["debt"] / t["gdp4"]
    np.testing.assert_allclose(dec[PARTS].sum(axis=1), ratio.diff().dropna(), atol=1e-10)
    np.testing.assert_allclose(dec["residu"], (100 * sfa / t["gdp4"]).iloc[1:], atol=1e-10)


def test_pb_star_holds_the_ratio_constant():
    t = _simulate(0.0, n=5).assign(debt_gdp=lambda x: 100 * x["debt"] / x["gdp4"], pb_gdp=0.0)
    star = fiskal.r_minus_g(t)["pb_star"].iloc[-1]
    end = t["debt"].iloc[0] + t["int"].iloc[1:].sum() - star / 100 * t["gdp4"].iloc[-1]
    assert 100 * end / t["gdp4"].iloc[-1] == pytest.approx(t["debt_gdp"].iloc[0])


# ---------------------------------------------------------------- data nyata


@pytest.fixture(scope="module")
def real():
    return fiskal.quarterly()


def test_ratios_match_official_figures(real):
    t, _ = real
    assert t["debt_gdp"]["2026Q2"] == pytest.approx(41.26, abs=0.05)   # F007
    assert t["debt_gdp"]["2026Q3"] == pytest.approx(40.30, abs=0.05)   # F398
    assert t.loc["2026Q1":"2026Q3", "int"].sum() == pytest.approx(444.5)   # F009
    assert not t[FLOWS + ["pb", "int_rev"]].loc["2002Q4":].isna().any().any()


def test_flow_data_are_consistent_with_audited_totals(real):
    """Sejak 2014 arus kuartalan IFS menjumlah ke LKPP; hanya bunga 2005 dan belanja 2013 yang menyimpang >5%."""
    _, gap = real
    assert (gap.loc[2014:, ["rev", "tax", "int", "exp"]].abs() < 1).all().all()
    assert gap.index[gap["mutu"] == "lemah"].tolist() == [2005, 2013]


def test_known_source_defects_still_present():
    """Bila sumber diperbaiki, koreksi di `laut.fiskal` harus ditinjau ulang, bukan dibiarkan diam-diam."""
    rev, debt = load_raw("idn_fis_rev"), load_raw("idn_debt_cg")
    np.testing.assert_allclose(rev["2001Q1":"2001Q3"].to_numpy(), rev["2003Q1":"2003Q3"].to_numpy(), rtol=2e-3)
    assert debt["2015Q2"] == debt["2014Q2"]
    assert rev["2022Q4"] > 1.2 * rev["2022Q3"] and rev["2022Q3"] > 1.2 * rev["2022Q2"]   # masih kumulatif
