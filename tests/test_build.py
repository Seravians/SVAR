"""Test transformasi build.py dengan data sintetis (tanpa jaringan)."""
import numpy as np
import pandas as pd
import pytest

from laut.build import composite_index, detrend, level_from_qoq, to_quarterly


def q(start, n):
    return pd.period_range(start, periods=n, freq="Q")


def test_to_quarterly_mean_and_drops_partial_quarter():
    s = pd.Series([1.0, 2.0, 3.0, 10.0, 20.0], index=pd.period_range("2026-01", periods=5, freq="M"))
    out = to_quarterly(s)
    assert list(out.index.astype(str)) == ["2026Q1"]
    assert out.iloc[0] == pytest.approx(2.0)


def test_level_from_qoq_forward_and_yoy_backcast():
    # Pertumbuhan konstan 1% q/q => y/y = 1.01**4 - 1
    qoq = pd.Series(1.0, index=q("2011Q1", 8))
    yoy = pd.Series((1.01 ** 4 - 1) * 100, index=q("2005Q1", 32))
    lvl = level_from_qoq(qoq, yoy)
    g = np.log(lvl).diff().dropna()
    assert lvl.index.min() <= pd.Period("2005Q1")
    assert np.allclose(g.values, np.log(1.01))


def test_composite_index_handles_missing_partner_without_level_jump():
    idx = q("2000Q1", 12)
    a = pd.Series(100 * 1.02 ** np.arange(12), index=idx)            # tumbuh 2%
    b = pd.Series(100 * 1.00 ** np.arange(12), index=idx).iloc[4:]   # datar, mulai belakangan
    comp = composite_index({"a": a, "b": b}, {"a": 1.0, "b": 1.0})
    g = np.log(comp).diff().dropna()
    # sebelum b tersedia: hanya a (2%); sesudah: rata-rata (1%)
    assert g.loc["2000Q2":"2000Q4"].round(6).eq(round(np.log(1.02), 6)).all()
    assert g.loc["2001Q2":].round(6).eq(round(np.log(1.02) / 2, 6)).all()


def test_detrend_removes_linear_trend_on_sample():
    idx = q("2000Q1", 40)
    s = pd.Series(5 + 0.3 * np.arange(40) + np.sin(np.arange(40)), index=idx)
    d = detrend(s, ("2000Q1", "2007Q4"))
    assert len(d) == 32
    t = np.arange(32)
    assert abs(np.polyfit(t, d.values, 1)[0]) < 1e-10
    assert abs(d.mean()) < 1e-10


def test_annual_to_quarterly_stock_hits_year_ends_and_is_log_linear():
    from laut.build import annual_to_quarterly_stock
    a = pd.Series([100.0, 400.0], index=pd.PeriodIndex(["2000", "2001"], freq="Y"))
    out = annual_to_quarterly_stock(a)
    assert out[pd.Period("2000Q4")] == pytest.approx(100.0)
    assert out[pd.Period("2001Q4")] == pytest.approx(400.0)
    assert out[pd.Period("2001Q2")] == pytest.approx(200.0)


def test_splice_rescales_older_series_to_avoid_jump():
    from laut.build import splice
    older = pd.Series([50.0, 60.0, 70.0], index=q("2004Q3", 3))
    recent = pd.Series([140.0, 150.0], index=q("2005Q1", 2))
    out = splice(recent, older)
    assert list(out.index.astype(str)) == ["2004Q3", "2004Q4", "2005Q1", "2005Q2"]
    assert out[pd.Period("2004Q4")] == pytest.approx(120.0)   # 60 * 140/70


def test_period_index_imf_monthly():
    from laut.sources import _period_index
    idx = _period_index(pd.Series(["1995-M01", "1995-M02", "1995-M12"]))
    assert list(idx.astype(str)) == ["1995-01", "1995-02", "1995-12"]
    assert list(_period_index(pd.Series(["2024-01-01", "2024-02"])).astype(str)) == ["2024-01", "2024-02"]
    assert _period_index(pd.Series(["2024-Q3"]))[0] == pd.Period("2024Q3")


def test_parse_oecd_csv_sorts_filters_and_rejects_mixed_keys():
    from laut.sources import OECD, parse_oecd_csv
    head = "DATAFLOW,REF_AREA,FREQ,MEASURE,TRANSFORMATION,TIME_PERIOD,OBS_VALUE\n"
    rows = ["X,IDN,M,IRLT,_Z,2021-06,6.55", "X,IDN,M,IRLT,_Z,2012-05,6.5", "X,IDN,M,IRLT,G1,2012-05,0.1",
            "X,IDN,M,IRLT,_Z,2012-06,"]
    s = parse_oecd_csv(head + "\n".join(rows), "_Z")
    assert list(s.index.astype(str)) == ["2012-05", "2021-06"] and s.tolist() == [6.5, 6.55]
    with pytest.raises(ValueError, match="periode ganda"):
        parse_oecd_csv(head + "\n".join(rows[:2] + ["X,IDN,M,IRLT,_Z,2012-05,6.6"]), "_Z")
    # default lama (NAD 1.1) tidak berubah untuk seri China yang sudah ada
    assert OECD.format(agency="OECD.SDD.NAD", flow="F", version="1.1", key="K", start="1999") == (
        "https://sdmx.oecd.org/public/rest/data/OECD.SDD.NAD,F,1.1/K?startPeriod=1999&format=csvfile")


def _kinked(n=80, k=30, noise=0.05, seed=0):
    rng = np.random.default_rng(seed)
    t = np.arange(n, dtype=float)
    y = 1.0 + 0.8 * t - 0.5 * np.maximum(t - k, 0) + rng.normal(0, noise, n)
    return pd.Series(y, index=pd.period_range("2000Q1", periods=n, freq="Q"))


def test_parse_bi_target_formats_and_errors():
    from laut.sources import parse_bi_target
    row = '<tr class="r"><td class="c">{}</td><td class="c">{}</td><td class="c">1,0</td></tr>'
    page = "<table>" + "".join(row.format(y, t) for y, t in [
        ("2001", "4% - 6%"), ("2002", "9% - 10%"), ("2003", "9+1%"), ("​2004", "​5,5&#177;1%​")]) + "</table>"
    s = parse_bi_target(page)
    assert list(s.index.year) == [2001, 2002, 2003, 2004] and s.index.freqstr.startswith("Y")
    assert s.tolist() == [5.0, 9.5, 9.0, 5.5]
    with pytest.raises(ValueError, match="tidak dikenal"):
        parse_bi_target(row.format("2005", "sekitar 6%"))
    with pytest.raises(ValueError, match="bolong"):
        parse_bi_target(row.format("2005", "6+1%") + row.format("2007", "6+1%"))


def test_detrend_kinked_finds_break_and_linear_does_not_fit_it():
    s = _kinked()
    c = detrend(s, method="kinked")
    assert c.attrs["kink"] in {str(s.index[k]) for k in (29, 30, 31)}
    assert c.abs().max() < 0.2
    assert detrend(s).abs().max() > 1.0                                  # tren linear meninggalkan pola V di residu


def test_detrend_hamilton_is_eight_step_forecast_error():
    t = np.arange(60, dtype=float)
    s = pd.Series(3.0 + 0.7 * t, index=pd.period_range("2000Q1", periods=60, freq="Q"))
    c = detrend(s, method="hamilton")
    assert len(c) == 60 - 11 and c.index[0] == pd.Period("2002Q4")
    assert np.allclose(c, 0.0, atol=1e-8)                                # tren deterministik terprediksi sempurna


def _dip(n: int = 60, at: int = 30) -> pd.Series:
    """Tren deterministik + guncangan sementara 3 kuartal (pola COVID: −6, −3, −1)."""
    y = 3.0 + 0.7 * np.arange(n, dtype=float)
    y[at:at + 3] += [-6.0, -3.0, -1.0]
    return pd.Series(y, index=pd.period_range("2000Q1", periods=n, freq="Q"))


def test_detrend_hamilton_gap_removes_echo_and_keeps_shock():
    s = _dip()
    gap = (str(s.index[30]), str(s.index[32]))
    plain = detrend(s, method="hamilton")
    fixed = detrend(s, method="hamilton", gap=gap)
    echo = s.index[30] + 8
    assert plain[echo] > 1.0                                             # gema 8 kuartal kemudian tanpa gap
    assert abs(fixed[echo]) < 1e-8 and fixed.drop(s.index[30:33]).abs().max() < 1e-8
    assert np.allclose(fixed[s.index[30:33]], [-6.0, -3.0, -1.0])        # guncangan sendiri tetap di siklus
    assert fixed.index.equals(plain.index)


def test_detrend_gap_other_methods_fit_outside_gap_only():
    s = _dip()
    gap = (str(s.index[30]), str(s.index[32]))
    for method in ("linear", "kinked", "hp"):
        c = detrend(s, method=method, gap=gap)
        assert len(c) == len(s)
        assert c.drop(s.index[30:33]).abs().max() < 1e-6, method
        assert np.allclose(c[s.index[30:33]], [-6.0, -3.0, -1.0], atol=1e-6), method
    assert detrend(s, method="linear").drop(s.index[30:33]).abs().max() > 0.1  # tanpa gap tren ikut terbelokkan


def test_detrend_gap_must_be_interior():
    s = _dip()
    with pytest.raises(ValueError):
        detrend(s, method="hamilton", gap=(str(s.index[0]), str(s.index[2])))


def test_detrend_hp_and_unknown_method():
    s = _kinked()
    assert len(detrend(s, method="hp")) == len(s)
    with pytest.raises(ValueError):
        detrend(s, method="bk")


def test_fill_months_interpolates_only_listed_gap_and_rejects_revised_source():
    from laut.build import fill_months
    idx = pd.PeriodIndex(["2025-08", "2025-09", "2025-11", "2025-12"], freq="M")
    s = pd.Series([100.0, 101.0, 103.0, 104.0], index=idx, name="cpi")
    out = fill_months(s, ("2025-10",))
    assert out["2025-10"] == pytest.approx(np.sqrt(101.0 * 103.0))      # log-linear
    assert len(to_quarterly(out)) == 1                                  # 2025Q4 kini lengkap (Q3 baru 2 bulan)
    gappy = s.drop(s.index[1])                                          # Sep juga hilang: tidak boleh diisi diam-diam
    assert pd.Period("2025-09", "M") not in fill_months(gappy.drop(gappy.index[0]), ()).index
    with pytest.raises(ValueError):
        fill_months(out, ("2025-10",))                                  # sumber sudah memuatnya


def test_yoy_pct_uses_periods_not_positions():
    from laut.build import yoy_pct
    s = pd.Series(100 * 1.01 ** np.arange(12), index=q("2024Q1", 12)).drop(pd.Period("2025Q2", "Q"))
    out = yoy_pct(s)
    assert out[pd.Period("2026Q1", "Q")] == pytest.approx(100 * (1.01 ** 4 - 1))
    assert np.isnan(out[pd.Period("2025Q2", "Q")]) and np.isnan(out[pd.Period("2026Q2", "Q")])


def test_load_sun10y_drops_last_month_until_next_month_has_quotes(tmp_path, monkeypatch):
    from laut import build
    monkeypatch.setattr(build, "PROC", tmp_path)
    rows = ["month,yield_avg,n_hari", "2026-07,7.0,23", "2026-08,7.1,19", "2026-09,7.2,22",
            "2026-10,7.3,22", "2026-11,7.6,21", "2026-12,7.9,14"]
    path = tmp_path / "sun10y_bulanan.csv"
    path.write_text("\n".join(rows))
    out = to_quarterly(build.load_sun10y())
    assert list(out.index.astype(str)) == ["2026Q3"]                    # Desember baru 14 hari: 2026Q4 tidak terbentuk
    path.write_text("\n".join([*rows, "2027-01,8.0,1"]))
    out = to_quarterly(build.load_sun10y())
    assert list(out.index.astype(str)) == ["2026Q3", "2026Q4"]          # ada kuotasi Januari: Desember lengkap
    assert out.iloc[-1] == pytest.approx((7.3 + 7.6 + 7.9) / 3)


def test_load_raw_drops_periods_unfinished_at_download(tmp_path, monkeypatch):
    import json
    from laut import build
    monkeypatch.setattr(build, "RAW", tmp_path)
    for name, rows in {"kuartal": ["2026Q3,1.0", "2026Q4,2.0"], "bulan": ["2026-11,1.0", "2026-12,2.0"],
                       "tahun": ["2025,1.0", "2026,2.0"]}.items():
        (tmp_path / f"{name}.csv").write_text("\n".join([f"period,{name}", *rows]))

    def last(fetched: str) -> list[str]:
        meta = {n: {"fetched_utc": fetched} for n in ("kuartal", "bulan", "tahun")}
        (tmp_path / "manifest.json").write_text(json.dumps(meta))
        return [str(build.load_raw(n).index[-1]) for n in ("kuartal", "bulan", "tahun")]

    assert last("2026-12-22T13:30:00+00:00") == ["2026Q3", "2026-11", "2026"]   # tahunan tidak disaring
    assert last("2027-01-02T00:00:00+00:00") == ["2026Q4", "2026-12", "2026"]


def test_oni_table_is_dated_by_the_middle_month_and_rejects_gaps():
    from laut.sources import parse_oni
    txt = " SEAS  YR   TOTAL   ANOM\n  NDJ 2025  26.0  -0.50\n  DJF 2026  26.1  -0.40\n  JFM 2026  26.2   0.10\n"
    s = parse_oni(txt)
    assert list(s.index.astype(str)) == ["2025-12", "2026-01", "2026-02"] and s.iloc[-1] == 0.10
    with pytest.raises(ValueError):
        parse_oni(txt.replace("  DJF 2026  26.1  -0.40\n", ""))
