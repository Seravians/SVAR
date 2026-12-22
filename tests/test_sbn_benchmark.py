"""Test parser kuotasi SUN benchmark DJPPR dengan lembar Excel & teks layout sintetis (tanpa jaringan)."""
from datetime import datetime

import openpyxl
import pandas as pd
import pytest

import laut.sbn_benchmark as sb


def test_is_sun_quote():
    assert sb.is_sun_quote("Daftar Kuotasi Harga SUN Seri Benchmark 2026")
    assert sb.is_sun_quote("Daftar Kuotasi Harga Seri Benchmark 2010 - 2015 (Format Ms. Excel)")
    assert not sb.is_sun_quote("Daftar Kuotasi Harga SBSN Seri Benchmark 2026")
    assert not sb.is_sun_quote("SUN Seri Benchmark Tahun 2026")


def test_yield_pct_units():
    assert sb._yield_pct(0.0655) == pytest.approx(6.55)
    assert sb._yield_pct("6,55%") == pytest.approx(6.55)
    assert sb._yield_pct("NA") is None and sb._yield_pct(None) is None
    with pytest.raises(ValueError):
        sb._yield_pct(7.0)        # persen tanpa tanda % → satuan ambigu, ditolak
    with pytest.raises(ValueError):
        sb._yield_pct(100.07)     # harga di kolom yield (kasus 2023, 20 th)


# Layout 2007–2009: enam tenor (7 dan 30 th ikut), 5 th kosong di baris pertama.
HDR = ["Tanggal/ Date", "5 Y", None, "7 Y", None, "10 Y", None, "15 Y", None, "20 Y", None, "30 Y", None]
SHEET = [
    (None,) * 13,
    tuple(HDR),
    (None, "FR0051", None, "FR0030", None, "FR0036", None, "FR0044", None, "FR0047", None, "FR0050", None),
    (None, 0.1125, None, 0.1075, None, 0.115, None, 0.10, None, 0.10, None, 0.105, None),
    (None, datetime(2014, 5, 15), None, datetime(2016, 5, 15), None, datetime(2019, 9, 15), None,
     datetime(2024, 9, 15), None, datetime(2028, 2, 15), None, datetime(2038, 7, 15), None),
    (None,) + ("Harga/ Price", "Yield") * 6,
    (datetime(2009, 1, 6), None, None, 97.08, 0.1134, 101.19, 0.113, 89.62, 0.1144, "NA", "NA", 91.54, 0.1152),
    (datetime(2009, 1, 7), 99.0, 0.115, 98.29, 0.111, 102.35, 0.1112, 92.04, 0.1108, 90.0, 0.112, 92.52, 0.1139),
    ("Sumber: DJPPR",) + (None,) * 12,
]


def test_parse_sheet_columns_and_meta():
    df = sb.parse_sheet(SHEET)
    t10 = df[df.tenor == 10].set_index("date")
    assert list(t10.index) == ["2009-01-06", "2009-01-07"]
    assert t10.loc["2009-01-06", "yield"] == pytest.approx(11.30)
    assert t10.loc["2009-01-06", "harga"] == pytest.approx(101.19)
    assert t10.loc["2009-01-06", "kupon"] == pytest.approx(11.5)
    assert t10.loc["2009-01-06", "jatuh_tempo"] == "2019-09-15" and t10.loc["2009-01-06", "seri"] == "FR0036"
    # 5 th kosong dan 20 th "NA" pada 6/1 dilewati, bukan menggeser kolom
    assert set(df[df.date == "2009-01-06"].tenor) == {7, 10, 15, 30}
    assert set(df.tenor) == {5, 7, 10, 15, 20, 30}


def test_parse_sheet_skip_and_missing_header():
    df = sb.parse_sheet(SHEET, skip={("2009-01-07", 20)})
    assert not ((df.date == "2009-01-07") & (df.tenor == 20)).any()
    with pytest.raises(ValueError, match="Tanggal"):
        sb.parse_sheet(SHEET[2:])


def _write_book(path, title, rows):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = title
    for r in rows:
        ws.append(list(r))
    wb.save(path)


def test_parse_excel_sheet_year_check(tmp_path, monkeypatch):
    rows = list(SHEET)
    rows[6] = (datetime(2008, 1, 6),) + rows[6][1:]          # salah ketik tahun di lembar "2009"
    path = tmp_path / "GUIDX.xlsx"
    _write_book(path, "2009", rows)
    with pytest.raises(ValueError, match="di luar tahun lembar"):
        sb.parse_excel(path)
    monkeypatch.setitem(sb.KOREKSI_TANGGAL, ("GUIDX", "2009"), {"2008-01-06": "2009-01-06"})
    df = sb.parse_excel(path)
    assert sorted(df.date.unique()) == ["2009-01-06", "2009-01-07"]


# Dua halaman PDF; posisi kolom bergeser di halaman 2. Awal Januari hanya 5 dan 10 th; satu baris tanpa 5 th.
PAGE1 = """                            5Y                       10 Y                      15 Y                     20 Y
                         FR0104                    FR0103                    FR0106                   FR0107
Tanggal/ Date            6,500%                    6,750%                    7,125%                   7,125%
                        15-Jul-30                 15-Jul-35                 15-Aug-40                15-Aug-45
                Harga/ Price      Yield   Harga/ Price      Yield   Harga/ Price     Yield   Harga/ Price     Yield
  2-Jan-25            98,55      6,82%          98,19      7,00%
 10-Jan-25            97,37      7,09%          97,08      7,15%          99,15     7,30%          98,96     7,32%
 13-Jan-25                                      96,84      7,19%          97,04     7,45%          98,34     7,29%
"""
PAGE2 = """                             5Y                      10 Y                     15 Y                     20 Y
                          FR0104                   FR0103                   FR0106                   FR0107
Tanggal/ Date             6,500%                   6,750%                   7,125%                   7,125%
                         15-Jul-30                15-Jul-35                15-Aug-40                15-Aug-45
                 Harga/ Price     Yield   Harga/ Price     Yield   Harga/ Price    Yield   Harga/ Price    Yield
  3-Feb-25             98,30     6,88%          97,87     7,05%          98,65    7,28%          98,65    7,26%
"""


def test_parse_layout_text_positions():
    df = sb.parse_layout_text(PAGE1 + "\f" + PAGE2)
    t10 = df[df.tenor == 10].set_index("date")
    assert list(t10.index) == ["2025-01-02", "2025-01-10", "2025-01-13", "2025-02-03"]
    assert t10["yield"].tolist() == pytest.approx([7.00, 7.15, 7.19, 7.05])
    assert t10["harga"].tolist() == pytest.approx([98.19, 97.08, 96.84, 97.87])
    assert set(t10.seri) == {"FR0103"} and set(t10.kupon) == {6.75} and set(t10.jatuh_tempo) == {"2035-07-15"}
    assert set(df[df.date == "2025-01-02"].tenor) == {5, 10}
    assert set(df[df.date == "2025-01-13"].tenor) == {10, 15, 20}      # 5 th kosong tidak menggeser kolom
    assert df[(df.date == "2025-02-03") & (df.tenor == 20)]["yield"].item() == pytest.approx(7.26)


def test_parse_layout_text_accepts_decimal_point():
    # PDF DJPPR "per 30 Oktober 2026" memakai titik desimal; dulu terbaca 0 baris tanpa error.
    koma = sb.parse_layout_text(PAGE1 + "\f" + PAGE2)
    titik = sb.parse_layout_text((PAGE1 + "\f" + PAGE2).replace(",", "."))
    pd.testing.assert_frame_equal(koma, titik)


def test_build_rejects_quote_without_rows(monkeypatch, tmp_path):
    monkeypatch.setattr(sb.djppr, "fetch", lambda url: tmp_path / f"{url}.pdf")
    monkeypatch.setattr(sb, "parse_file", lambda path: pd.DataFrame(columns=sb.COLS))
    docs = pd.DataFrame({"judul": ["Daftar Kuotasi Harga SUN Seri Benchmark 2025"],
                         "deskripsi": ["per 31 Desember 2025"], "url": ["G"]})
    with pytest.raises(ValueError, match="tanpa baris terbaca"):
        sb.build(docs, refresh_current=False)


@pytest.mark.parametrize("tahun, expected", [
    ((2027, 2026, 2025), {"2027", "2026"}),     # file 2027 sudah ada: isi final 2026 tetap diambil
    ((2026, 2025, 2024), {"2026", "2025"}),     # awal Januari, file 2027 belum ada
])
def test_build_refreshes_two_newest_years(monkeypatch, tmp_path, tahun, expected):
    diunduh = set()
    monkeypatch.setattr(sb.djppr, "download", lambda url: diunduh.add(url) or tmp_path / f"{url}.pdf")
    monkeypatch.setattr(sb.djppr, "fetch", lambda url: tmp_path / f"{url}.pdf")
    monkeypatch.setattr(sb, "parse_file", lambda path: _rows([f"{path.stem[:4]}-01-05"], [7.0]))
    judul = [f"Daftar Kuotasi Harga SUN Seri Benchmark {y}" for y in tahun]
    docs = pd.DataFrame({
        "judul": ["Daftar Kuotasi Harga SBSN Seri Benchmark 2028", *judul,
                  "Daftar Kuotasi Harga Seri Benchmark 2010 - 2015 (Format Ms. Excel)"],
        "deskripsi": "", "url": ["SBSN", *map(str, tahun), "2010-2015"]})
    assert len(sb.build(docs)) == 4 and diunduh == expected
    diunduh.clear()
    sb.build(docs, refresh_current=False)
    assert not diunduh


def test_parse_layout_text_rejects_collision():
    bad = PAGE1.splitlines()[:5] + ["  2-Jan-25     6,82%  6,90%"]  # dua yield di bawah header 5Y
    with pytest.raises(ValueError, match="Dua yield"):
        sb.parse_layout_text("\n".join(bad))


def test_ytm_from_price():
    assert sb.ytm_from_price(100.0, 7.0, "2035-07-15", "2025-07-15") == pytest.approx(7.0, abs=1e-6)
    # Baris nyata FR0103 2/1/2025: harga 98,19 → yield tercatat 7,00%
    assert sb.ytm_from_price(98.19, 6.75, "2035-07-15", "2025-01-02") == pytest.approx(7.00, abs=0.02)
    assert pd.isna(sb.ytm_from_price(98.0, 6.75, "2020-01-01", "2025-01-02"))  # jatuh tempo lewat (salah ketik)
    assert pd.isna(sb.ytm_from_price(None, 6.75, "2035-07-15", "2025-01-02"))


def _rows(dates, ys, harga=101.19):
    return pd.DataFrame({"date": dates, "tenor": 10, "seri": "FR0036", "kupon": 11.5,
                         "jatuh_tempo": "2019-09-15", "harga": harga, "yield": ys})


def test_check_prices_and_monthly():
    df = _rows(["2009-01-05", "2009-01-06", "2009-01-07"], [9.19, 11.30, 11.12],
               harga=[98.72, 101.19, 102.35])
    out = sb.check_prices(df)
    assert out["outlier"].tolist() == [True, False, False]   # 9,19% tidak cocok dengan harga 98,72 (≈11,7%)
    m = sb.monthly(out)
    assert m.loc[0, "n_hari"] == 2 and m.loc[0, "n_outlier"] == 1
    assert m.loc[0, "yield_avg"] == pytest.approx(11.21) and m.loc[0, "yield_eom"] == pytest.approx(11.12)


def test_combine_conflict():
    a = _rows(["2009-01-06"], [11.30])
    with pytest.raises(ValueError, match="ganda"):
        sb.combine([a, a.assign(**{"yield": 11.31})])
    assert len(sb.combine([a, a.copy()])) == 1
