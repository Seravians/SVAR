"""Test parser tabel DJPPR dengan teks layout & lembar Excel sintetis (tanpa jaringan/PDF/xlsx)."""
from datetime import datetime

import pandas as pd
import pytest

import laut.djppr as dj
from laut.djppr import build_history, identity_gaps, kelompok, parse_layout_text, parse_sheet

TEXT = """Posisi Kepemilikan SBN Rupiah yang Dapat Diperdagangkan
A. Dalam Triliun Rupiah
                                1-Oct-26                     2-Oct-26
     INSTITUSI          SUN     SBSN    TOTAL       SUN     SBSN    TOTAL
   Bank Syariah          -     111,69   111,69       -     111,38   111,38
      - Bank Indonesia (gross)  1.497,65  250,58  1.748,23  1.497,94  250,82  1.748,76     - Bank Indonesia (gross)
      - SBN yang digunakan     (106,65)  (11,64)  (118,29)  (102,36)  (10,09)  (112,44)
   Non Residen          890,91   17,79   908,70    894,38   18,36   912,74
TOTAL                 5.709,03 1.301,55 7.010,58  5.709,03 1.301,55 7.010,58
B. Dalam Persentase
   Non Residen           15,61    1,37    12,96     15,67    1,41    13,02
"""

# Dua halaman, format angka Inggris; 3-Feb terbelah (SUN di hal. 1, SBSN/TOTAL di hal. 2, tanggal tercetak di
# keduanya); label BI net di baris teks terpisah; label cermin Inggris di kanan halaman terakhir.
TEXT_2HAL = """A. Dalam Triliun Rupiah
                         2-Feb-26                        3-Feb-26
   INSTITUSI      SUN       SBSN      TOTAL        SUN
   Bank Syariah     -        92.72      92.72        -
   Bank Indonesia
                1,394.94   165.11   1,560.05   1,390.68
   (net, tidak termasuk SBN yang digunakan dalam operasi moneter dengan
TOTAL           5,485.11 1,190.50   6,675.61   5,514.46
B. Dalam Persentase
\f            3-Feb-26                 4-Feb-26
   SBSN       TOTAL      SUN       SBSN       TOTAL
   95.27      95.27        -       95.26      95.26   Islamic Bank
                                                       Bank Indonesia
  166.00   1,556.68  1,396.55     166.47   1,563.02
                                                       (net, excluding gov't securities used in monetary operation)
1,198.85   6,713.31  5,475.26   1,198.85   6,674.11 TOTAL
            3-Feb-26                 4-Feb-26
"""


def test_parse_layout_handles_dash_zero_mirrored_label_and_part_b():
    df = parse_layout_text(TEXT).set_index(["date", "kelompok"])
    assert df.loc[("2026-10-01", "bank_syariah"), "sun"] == 0.0
    assert df.loc[("2026-10-02", "bi_gross"), "total"] == pytest.approx(1748.76)
    assert df.loc[("2026-10-02", "bi_opmon"), "total"] == pytest.approx(-112.44)
    assert df.loc[("2026-10-02", "non_residen"), "total"] == pytest.approx(912.74)  # bukan persentase Bagian B
    assert df.loc[("2026-10-01", "total"), "total"] == pytest.approx(7010.58)


def test_parse_layout_multipage_split_day_english_numbers():
    df = parse_layout_text(TEXT_2HAL).set_index(["date", "kelompok"])
    assert sorted(df.index.get_level_values(0).unique()) == ["2026-02-02", "2026-02-03", "2026-02-04"]
    assert df.loc[("2026-02-03", "bank_syariah")].tolist() == pytest.approx([0.0, 95.27, 95.27])
    assert df.loc[("2026-02-03", "bi_net")].tolist() == pytest.approx([1390.68, 166.00, 1556.68])
    assert df.loc[("2026-02-04", "total"), "total"] == pytest.approx(6674.11)


def _sheet_2016(syariah_sun=0):
    d1, d2 = datetime(2016, 1, 4), datetime(2016, 1, 5)
    return [
        ("Posisi Kepemilikan SBN Rupiah yang Dapat Diperdagangkan", None, None, None, None, None, None, None),
        ("INSTITUSI", d1, None, None, d2, None, None, "INSTITUTION"),
        (None, "SUN", "SBSN", "TOTAL", "SUN", "SBSN", "TOTAL", None),
        ("BANK*", 300.0, 20.0, 320.0, 301.0, 20.0, 321.0, "BANK*"),
        ("     Bank Syariah", syariah_sun, 15.0, 15.0, 0, 15.5, 15.5, "  Islamic Bank"),
        ("     Bank Indonesia\n     (net, tidak termasuk SBN yang digunakan dalam operasi moneter dengan Bank)",
         100.0, 1.0, 101.0, 99.0, 1.0, 100.0, None),
        ("     Asuransi", 150.0, 40.0, 190.0, 150.0, 40.0, 190.0, None),
        ("     Non Residen", 550.0, 8.0, 558.0, 551.0, 8.0, 559.0, None),
        ("TOTAL", 1200.0, 260.0, 1460.0, 1200.0, 260.0, 1460.0, "TOTAL"),
        ("B. Dalam Persentase", None, None, None, None, None, None, None),
        ("     Non Residen", 45.8, 3.1, 38.2, 45.9, 3.1, 38.3, None),
    ]


def test_parse_sheet_triplets_blank_is_zero_and_stops_at_total():
    df = parse_sheet(_sheet_2016(syariah_sun=None)).set_index(["date", "kelompok"])
    assert df.loc[("2016-01-04", "bank_syariah"), "sun"] == 0.0
    assert df.loc[("2016-01-05", "bi_net"), "total"] == 100.0
    assert df.loc[("2016-01-05", "non_residen"), "total"] == 559.0  # bukan persentase
    assert set(df.index.get_level_values(1)) == {"bank", "bank_syariah", "bi_net", "asuransi", "non_residen", "total"}


def test_parse_sheet_2014_single_column_layout():
    rows = [
        ("A. Dalam Triliun Rupiah/IDR Trillion", None, None),
        (None, datetime(2015, 1, 2), datetime(2015, 1, 5)),
        ("Bank Indonesia *", 42.19, 32.95),
        ("Asing/ Foreign Holders", 461.88, 462.05),
        (" - incl. Pemerintah & Bank Sentral Negara Asing/ incl. Foreign Government(s) & Central Bank(s) **",
         103.42, 103.42),
        ("TOTAL/ TOTAL", 1212.09, 1211.09),
        ("Bank Indonesia*", 0.035, 0.027),
    ]
    df = parse_sheet(rows).set_index(["date", "kelompok"])
    assert df.loc[("2015-01-05", "non_residen"), "total"] == 462.05
    assert df.loc[("2015-01-02", "bi_net"), "total"] == 42.19
    assert df["sun"].isna().all() and len(df) == 8


@pytest.mark.parametrize("label,expected", [
    ("Institusi\nPemerintah/ Government Institution", "institusi_negara"),
    ("         - Bank Indonesia (gross)", "bi_gross"),
    ("         - SBN yang digunakan dalam operasi moneter dengan Bank", "bi_opmon"),
    ("    Asuransi dan Dana Pensiun", "asuransi_dapen"),
    ("Asuransi/ Insurance Company", "asuransi"),
    ("NON-BANK/NON-BANKS", "non_bank"),
    ("BANK/BANKS", "bank"),
    ("Sekuritas/ Securities Company", "sekuritas"),
    ("B. Dalam Persentase", None),
])
def test_kelompok_maps_both_label_generations(label, expected):
    assert kelompok(label) == expected


def test_identity_gaps_flags_inconsistent_component():
    rows = [("bank", 10, 5, 15), ("bank_konvensional", 8, 2, 10), ("bank_syariah", 2, 3, 4),  # 2+3 ≠ 4
            ("institusi_negara", 1, 0, 1), ("bi_net", 1, 0, 1), ("bi_gross", 2, 0, 2), ("bi_opmon", 1, 0, 1),
            ("non_bank", 4, 0, 4), ("non_residen", 4, 0, 4), ("total", 15, 5, 20)]
    df = pd.DataFrame([{"date": "2020-01-02", "kelompok": k, "sun": s, "sbsn": b, "total": t} for k, s, b, t in rows])
    g = identity_gaps(df).loc["2020-01-02"]
    assert g["total"] == 0 and g["non_bank"] == 0 and g["bi_net"] == 0
    assert g["bank"] == pytest.approx(1.0) and g["sun_sbsn"] == pytest.approx(1.0)


def _frame(dates, nilai=1.0):
    return pd.DataFrame([{"date": d, "kelompok": "total", "sun": None, "sbsn": None, "total": nilai} for d in dates])


def test_build_history_drops_copies_and_reference_columns(monkeypatch, tmp_path):
    files = {"A": _frame(["2015-12-30", "2015-12-31"]),
             "B": _frame(["2015-12-31", "2016-01-04", "2016-01-04", "2017-01-05"])}  # pembanding, salinan, salah ketik
    monkeypatch.setattr(dj, "fetch", lambda url: tmp_path / f"{url}.xlsx")
    monkeypatch.setattr(dj, "parse_file", lambda path: files[path.stem].copy())
    monkeypatch.setitem(dj.KOREKSI_TANGGAL, "B", {"2017-01-05": "2016-01-05"})
    docs = pd.DataFrame({"judul": ["SBN 2007 - 2015", "SBN 2016"], "deskripsi": ["Data Harian", "Data Harian"],
                         "url": ["A", "B"]})
    df = build_history(docs)
    assert df["date"].tolist() == ["2015-12-30", "2015-12-31", "2016-01-04", "2016-01-05"]
    assert df.set_index("date").loc["2015-12-31", "sumber"] == "A.xlsx"

    files["B"] = _frame(["2015-12-29", "2016-01-04"])  # luar tahun tanpa padanan di dokumen 2015
    with pytest.raises(ValueError, match="tanpa padanan"):
        build_history(docs)


def test_build_history_fills_unlisted_dates_from_archive(monkeypatch, tmp_path):
    # 2026-11-04: daftar DJPPR hanya memuat file November (2/11); file Oktober hilang dari daftar.
    files = {"NOV": _frame(["2026-11-02"], nilai=913.48)}
    monkeypatch.setattr(dj, "fetch", lambda url: tmp_path / f"{url}.pdf")
    monkeypatch.setattr(dj, "parse_file", lambda path: files[path.stem].copy())
    docs = pd.DataFrame({"judul": ["SBN 2026"], "deskripsi": ["Data Harian s.d. 2 November 2026"], "url": ["NOV"]})
    arsip = pd.concat([_frame(["2026-10-29", "2026-10-30"], nilai=917.0),
                       _frame(["2026-11-02"], nilai=999.0)], ignore_index=True)  # nilai 2/11 arsip ≠ dokumen
    df = build_history(docs, arsip=arsip).set_index("date")
    assert df.index.tolist() == ["2026-10-29", "2026-10-30", "2026-11-02"]
    assert df.loc["2026-10-30", "sumber"] == dj.ARSIP.name
    assert df.loc["2026-11-02", "sumber"] == "NOV.pdf" and df.loc["2026-11-02", "total"] == 913.48  # dokumen menang
    assert len(build_history(docs)) == 1  # tanpa arsip: perilaku lama
