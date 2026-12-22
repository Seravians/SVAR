"""Test parser PHEI dengan HTML sintetis (format angka Indonesia, tanpa jaringan)."""
import json
import runpy
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from laut import markets
from laut.markets import expected_phei_date, parse_jisdor, parse_phei

HTML = """
<td id="dnn_ctr1_GovernmentBondBenchmark_idIGSYC_tdTgl">per 19-Oktober-2026</td>
<table><tr><th>Tenor Year</th><th>Today</th><th>Yesterday</th></tr>
<tr><td>0,1</td><td>6,2932</td><td>6,1760</td></tr>
<tr><td>10,0</td><td>7,3703</td><td>7,3538</td></tr></table>
<table><tr><th></th><th>Series</th><th>TTM (Y)</th><th>Today Yield (%)</th><th>Today Price (%)</th>
<th>Yesterday Yield (%)</th><th>Yesterday Price (%)</th><th>Coupon (%)</th></tr>
<tr><td></td><td>FR0108</td><td>9,50</td><td>7,3684</td><td>94,1446</td><td>7,4186</td><td>93,8165</td><td>6,500</td></tr>
</table>
"""


def test_parse_phei_reads_indonesian_decimals_and_date():
    d, curve, ser = parse_phei(HTML)
    assert d == "2026-10-19"
    assert curve.set_index("tenor_y")["yield_pct"][10.0] == pytest.approx(7.3703)
    assert curve["tenor_y"].min() == pytest.approx(0.1)
    row = ser.set_index("series").loc["FR0108"]
    assert row["yield_pct"] == pytest.approx(7.3684) and row["coupon_pct"] == pytest.approx(6.5)


JISDOR_HTML = """
<tbody>
<tr class='table-body-om'>
    <td class="text-center">2 Januari 2026</td>
    <td class="text-center">Rp 16.500,50</td>
</tr>
<tr class='table-body-om'>
    <td class="text-center">31 Desember 2025</td>
    <td class="text-center">Rp 16.480,00</td>
</tr>
</tbody>
"""


def test_parse_jisdor_reads_indonesian_dates_and_amounts():
    df = parse_jisdor(JISDOR_HTML)
    assert list(df["date"]) == ["2025-12-31", "2026-01-02"]
    assert df.set_index("date")["idr_per_usd"]["2026-01-02"] == pytest.approx(16500.5)


def test_parse_jisdor_fails_loudly_when_table_missing():
    with pytest.raises(ValueError):
        parse_jisdor("<table><tr><td>Kurs</td></tr></table>")


def _export_xlsx(rows: list[tuple]) -> bytes:
    """Tata letak ekspor BI: dua baris kosong, judul, baris kosong, header, lalu data (semua sel teks)."""
    import io

    import pandas as pd
    body = [[None] * 4, [None] * 4, ["Informasi Kurs Jisdor"] * 4, [None] * 4, ["NO", "Tanggal", "Kurs", None]]
    body += [[str(i + 1), d, k, None] for i, (d, k) in enumerate(rows)]
    buf = io.BytesIO()
    pd.DataFrame(body).to_excel(buf, header=False, index=False)
    return buf.getvalue()


def test_parse_jisdor_export_reads_us_dates_and_indonesian_amounts():
    from laut.markets import parse_jisdor_export
    df = parse_jisdor_export(_export_xlsx([("1/3/2024 12:00:00 AM", "15.495,00"),
                                           ("1/2/2024 12:00:00 AM", "15.473,50")]))
    assert list(df["date"]) == ["2024-01-02", "2024-01-03"]          # M/D/YYYY, bukan D/M
    assert df["idr_per_usd"].tolist() == pytest.approx([15473.5, 15495.0])


def test_parse_jisdor_export_fails_loudly_without_header():
    from laut.markets import parse_jisdor_export
    import io

    import pandas as pd
    buf = io.BytesIO()
    pd.DataFrame([["x", "y", "z"]]).to_excel(buf, header=False, index=False)
    with pytest.raises(ValueError):
        parse_jisdor_export(buf.getvalue())


# --- Kegagalan harus terlihat: keluar 1 bila sumber gagal atau PHEI basi (dibaca Restart=/OnFailure= systemd) ---

WIB = ZoneInfo("Asia/Jakarta")


def _wib(s: str) -> datetime:
    return datetime.fromisoformat(s).replace(tzinfo=WIB)


@pytest.mark.parametrize("now, days, expected", [
    # Mulai 20.00 valuasi hari itu sudah wajib ada.
    ("2026-11-05 20:00", ["2026-11-04", "2026-11-05"], "2026-11-05"),
    # Sesi pagi/siang: bar hari ini sudah ada, tetapi valuasinya baru terbit sore.
    ("2026-11-05 19:59", ["2026-11-04", "2026-11-05"], "2026-11-04"),
    # Cadangan Sabtu 07.00 menagih valuasi Jumat.
    ("2026-11-07 07:00", ["2026-11-05", "2026-11-06"], "2026-11-06"),
    # Libur Senin 17/8: tidak ada hari bursa baru, valuasi Jumat tetap yang terbaru.
    ("2026-08-17 20:00", ["2026-08-13", "2026-08-14"], "2026-08-14"),
    ("2026-08-18 07:00", ["2026-08-13", "2026-08-14"], "2026-08-14"),
])
def test_expected_phei_date(now, days, expected):
    assert expected_phei_date(days, _wib(now)) == expected


def test_expected_phei_date_without_calendar():
    assert expected_phei_date([], _wib("2026-11-05 20:00")) is None


def _yahoo_json(dates: list[str]) -> str:
    ts = [int(datetime.fromisoformat(f"{d} 09:00").replace(tzinfo=WIB).timestamp()) for d in dates]
    quote = {k: [1.0] * len(ts) for k in ("open", "high", "low", "close", "volume")}
    return json.dumps({"chart": {"result": [{"meta": {"gmtoffset": 25200}, "timestamp": ts,
                                             "indicators": {"quote": [quote]}}]}})


def _jisdor_html(dates: list[str]) -> str:
    cells = [f"{int(d[-2:])} Oktober {d[:4]}" for d in dates]
    return "".join(f"<tr><td>{c}</td><td>Rp 18.000,00</td></tr>" for c in cells)


@pytest.fixture
def sources(monkeypatch, tmp_path):
    """Sumber palsu di tingkat `_get`; parser dan merge_csv tetap asli. PHEI selalu menampilkan valuasi 19/10."""
    def setup(ihsg=("2026-10-19",), jisdor=("2026-10-19",), down=()):
        def get(url, **_):
            source = "yahoo" if "finance.yahoo" in url else "phei" if "phei" in url else "jisdor"
            if source in down:
                raise RuntimeError(f"{source} mati")
            return {"yahoo": _yahoo_json(list(ihsg)), "jisdor": _jisdor_html(list(jisdor)), "phei": HTML}[source]
        monkeypatch.setattr(markets, "_get", get)
        monkeypatch.setattr(markets, "OUT", tmp_path)
        return tmp_path
    return setup


AFTER_CUTOFF = "2026-10-20 20:30"


def test_main_returns_zero_when_everything_is_current(sources, capsys):
    sources()
    assert markets.main(_wib("2026-10-19 20:30")) == 0
    assert "[GAGAL]" not in capsys.readouterr().out


def test_main_fails_when_phei_is_stale(sources, capsys):
    out = sources(ihsg=("2026-10-19", "2026-10-20"), jisdor=("2026-10-19", "2026-10-20"))
    assert markets.main(_wib(AFTER_CUTOFF)) == 1
    assert "[BASI] PHEI" in capsys.readouterr().out
    assert (out / "phei_igsyc.csv").exists()     # halaman lama tetap diarsip


def test_main_detects_stale_phei_when_yahoo_bar_is_late(sources, capsys):
    """Bar Yahoo bisa telat (3/11 belum ada pada 4/11 06.45), jadi JISDOR ikut menentukan hari bursa."""
    sources(ihsg=("2026-10-19",), jisdor=("2026-10-19", "2026-10-20"))
    assert markets.main(_wib(AFTER_CUTOFF)) == 1
    assert "[BASI] PHEI" in capsys.readouterr().out


@pytest.mark.parametrize("ihsg_31_des, expected", [(False, "2026-12-30"), (True, "2026-12-31")])
def test_31_december_counts_only_when_ihsg_traded(monkeypatch, tmp_path, ihsg_31_des, expected):
    """BI menerbitkan JISDOR 31/12 saat bursa tutup. Hari lain tetap dihitung dari JISDOR saja (bar Yahoo telat)."""
    monkeypatch.setattr(markets, "OUT", tmp_path)
    ihsg = ["2026-12-29"] + ["2026-12-31"] * ihsg_31_des
    (tmp_path / "yahoo_ihsg.csv").write_text("\n".join(["date", *ihsg]))
    (tmp_path / "bi_jisdor.csv").write_text("\n".join(["date", "2026-12-29", "2026-12-30", "2026-12-31"]))
    assert expected_phei_date(markets.trading_days(), _wib("2026-12-31 20:00")) == expected


def test_main_passes_on_market_holiday(sources):
    sources()                                    # tidak ada hari bursa baru sesudah 19/10
    assert markets.main(_wib(AFTER_CUTOFF)) == 0


def test_main_does_not_demand_todays_valuation_in_the_morning(sources):
    sources(ihsg=("2026-10-19", "2026-10-20"), jisdor=("2026-10-19", "2026-10-20"))
    assert markets.main(_wib("2026-10-20 09:30")) == 0


@pytest.mark.parametrize("down, label", [("yahoo", "[GAGAL] ihsg"), ("jisdor", "[GAGAL] JISDOR"),
                                         ("phei", "[GAGAL] PHEI")])
def test_main_fails_when_a_source_is_down_but_runs_the_others(sources, capsys, down, label):
    out = sources(down=(down,))
    assert markets.main(_wib("2026-10-19 20:30")) == 1
    assert label in capsys.readouterr().out
    survivors = {"yahoo": "bi_jisdor.csv", "jisdor": "phei_igsyc.csv", "phei": "yahoo_ihsg.csv"}
    assert (out / survivors[down]).exists()      # sumber lain tetap diarsip


def test_main_no_longer_fetches_yahoo_idr(sources, monkeypatch):
    """Kurs = JISDOR; kegagalan seri yang tidak dipakai jangan memicu percobaan ulang dan peringatan."""
    sources()
    urls, get = [], markets._get
    monkeypatch.setattr(markets, "_get", lambda url, **kw: urls.append(url) or get(url, **kw))
    assert markets.main(_wib("2026-10-19 20:30")) == 0
    assert urls and not any("IDR" in u for u in urls)


@pytest.mark.filterwarnings("ignore::RuntimeWarning")    # runpy: modul sudah terimpor oleh test ini
def test_module_entry_point_propagates_exit_status(monkeypatch, tmp_path):
    """Lewat `python -m` sungguhan: tanpa sys.exit, systemd tetap melihat status 0."""
    def down(url, **_):
        raise RuntimeError("semua sumber mati")
    monkeypatch.setattr("laut.sources._get", down)
    monkeypatch.setattr("laut.sources.RAW", tmp_path)
    monkeypatch.setattr(sys, "argv", ["laut.markets"])
    with pytest.raises(SystemExit) as e:
        runpy.run_module("laut.markets", run_name="__main__")
    assert e.value.code == 1
