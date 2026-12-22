"""Tahap data kanal premi ekuitas: parser bulanan Yahoo, cek terhadap arsip harian, dan konstruksi q (tanpa jaringan)."""
import json

import numpy as np
import pandas as pd
import pytest

from laut import build, equity
from laut.build import EQ_INDICES, EQ_PEERS, EQ_PEERS_XT, eq_rel, load_equity_monthly
from laut.equity import check_against_daily, yahoo_monthly

WIB = 25200   # gmtoffset Jakarta (detik)


def _utc(local: str, off: int = WIB) -> int:
    """Epoch UTC dari waktu lokal bursa."""
    return int(pd.Timestamp(local).timestamp()) - off


def _payload(bars: list[tuple[str, float | None]], off: int = WIB) -> str:
    return json.dumps({"chart": {"result": [{
        "meta": {"gmtoffset": off},
        "timestamp": [_utc(t, off) for t, _ in bars],
        "indicators": {"quote": [{"close": [c for _, c in bars]}]}}]}})


MONTHS = [("2026-08-01", 100.0), ("2026-09-01", 101.0), ("2026-10-01", 102.0), ("2026-11-01", 103.0),
          ("2026-12-01", 104.0)]


def test_monthly_bars_use_gmtoffset_and_running_month_is_not_archived():
    """Bar Oktober (1/10 00.00 WIB = 30/9 17.00 UTC) harus jadi Oktober; Desember berjalan + bar langsung dibuang."""
    now = _utc("2026-12-15 17:00")
    df = yahoo_monthly(_payload(MONTHS + [("2026-12-15 16:00:04", 104.5)]), now=now)
    assert df["month"].tolist() == ["2026-08", "2026-09", "2026-10", "2026-11"]
    assert df.set_index("month")["close"]["2026-10"] == 102.0
    # kuartal berjalan tidak pernah lengkap 3 bulan di arsip
    s = pd.Series(df["close"].to_numpy(), index=pd.PeriodIndex(df["month"], freq="M"))
    assert pd.Period("2026Q4") not in build.to_quarterly(s).index


def test_live_bar_of_month_just_ended_is_dropped_not_a_duplicate():
    """1/12 dini hari sebelum bursa buka: bar langsung bertanggal 30/11 tidak boleh dianggap bulan November ganda."""
    df = yahoo_monthly(_payload(MONTHS[:4] + [("2026-11-30 16:00:00", 103.0)]), now=_utc("2026-12-01 01:00"))
    assert df["month"].tolist() == ["2026-08", "2026-09", "2026-10", "2026-11"]


@pytest.mark.parametrize("bars, msg", [
    (MONTHS[:2] + [("2026-09-01", 101.5)] + MONTHS[2:4], "ganda"),
    ([MONTHS[0], MONTHS[2], MONTHS[3]], "kosong"),
    ([MONTHS[0], ("2026-09-01", None), MONTHS[2], MONTHS[3]], "close kosong"),
    ([MONTHS[0], ("2026-09-15 16:00", 101.0), MONTHS[2], MONTHS[3]], "00.00"),
])
def test_monthly_parser_fails_loudly_on_bad_months(bars, msg):
    with pytest.raises(ValueError, match=msg):
        yahoo_monthly(_payload(bars), now=_utc("2026-12-15 12:00"))


def test_check_against_daily_flags_mismatch_and_skips_months_not_closed_by_daily_archive():
    daily = pd.Series({"2026-09-29": 99.0, "2026-09-30": 101.0, "2026-10-29": 98.0, "2026-10-30": 102.0,
                       "2026-11-06": 103.3})
    monthly = pd.Series([100.0, 101.0, 102.05, 103.0],
                        index=pd.PeriodIndex(["2026-08", "2026-09", "2026-10", "2026-11"], freq="M"))
    chk = check_against_daily(monthly, daily)
    assert [str(m) for m in chk.index] == ["2026-09", "2026-10"]   # Agustus tidak di arsip harian, November berjalan
    assert chk.loc[pd.Period("2026-09", "M"), "ok"] and not chk.loc[pd.Period("2026-10", "M"), "ok"]


def _px(months: pd.PeriodIndex, logs: dict[str, list[float]]) -> dict[str, pd.Series]:
    return {n: pd.Series(np.exp(np.array(v) / 100), index=months) for n, v in logs.items()}


def test_eq_rel_is_quarterly_mean_of_log_gap_to_equal_weighted_peers():
    m = pd.period_range("2026-01", "2026-06", freq="M")
    logs = {"ihsg": [10, 20, 30, 40, 50, 60], "kospi": [0] * 6, "taiex": [4] * 6, "klci": [8] * 6, "sensex": [12] * 6}
    px = _px(m, logs)
    q = eq_rel(px, EQ_PEERS)
    assert q[pd.Period("2026Q1")] == pytest.approx(20 - 6)    # rata-rata IHSG 20 − rata-rata sebaya 6
    assert q[pd.Period("2026Q2")] == pytest.approx(50 - 6)
    assert eq_rel(px, EQ_PEERS_XT)[pd.Period("2026Q1")] == pytest.approx(20 - 10)   # hanya KLCI dan Sensex
    px["taiex"] = px["taiex"].drop(pd.Period("2026-05", "M"))   # satu sebaya bolong → kuartalnya dibuang, tidak diisi
    assert list(eq_rel(px, EQ_PEERS).index) == [pd.Period("2026Q1")]


def _write_archive(folder, months=("2026-01", "2026-02", "2026-03")):
    for i, name in enumerate(EQ_INDICES):
        pd.DataFrame({"month": list(months), "close": [100.0 + i] * len(months)}).to_csv(
            folder / f"yahoo_1mo_{name}.csv", index=False)


def test_load_equity_monthly_none_when_incomplete_and_error_on_gap(tmp_path):
    assert load_equity_monthly(tmp_path) is None
    _write_archive(tmp_path)
    px = load_equity_monthly(tmp_path)
    assert set(px) == set(EQ_INDICES) and str(px["sensex"].index[-1]) == "2026-03"
    _write_archive(tmp_path, months=("2026-01", "2026-03"))
    with pytest.raises(ValueError, match="kosong"):
        load_equity_monthly(tmp_path)


def test_main_archives_completed_months_and_fails_when_monthly_disagrees_with_daily(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(equity, "OUT", tmp_path)
    daily = tmp_path / "yahoo_ihsg.csv"
    monkeypatch.setattr(equity, "DAILY_IHSG", [daily])
    monkeypatch.setattr(equity.time, "sleep", lambda s: None)
    monkeypatch.setattr(equity, "_get", lambda url: _payload(MONTHS + [("2026-12-15 16:00", 104.5)]))
    pd.DataFrame({"date": ["2026-09-30", "2026-10-30", "2026-11-30", "2026-12-14"],
                  "close": [101.0, 102.0, 103.0, 104.4]}).to_csv(daily, index=False)
    now = _utc("2026-12-15 17:00")
    assert equity.main(now) == 0
    arc = pd.read_csv(tmp_path / "yahoo_1mo_ihsg.csv", dtype={"month": str})
    assert arc["month"].iloc[-1] == "2026-11" and len(list(tmp_path.glob("yahoo_1mo_*.csv"))) == len(EQ_INDICES)
    pd.DataFrame({"date": ["2026-10-30", "2026-11-30", "2026-12-14"],
                  "close": [102.0, 103.5, 104.4]}).to_csv(daily, index=False)
    assert equity.main(now) == 1
    assert "[BEDA]" in capsys.readouterr().out
