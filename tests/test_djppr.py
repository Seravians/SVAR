"""Test parser tabel DJPPR dengan teks layout & lembar Excel sintetis (tanpa jaringan/PDF/xlsx)."""
from datetime import datetime

import pandas as pd
import pytest

import laut.djppr as dj
from laut.djppr import build_history, doc_date, identity_gaps, kelompok, newest, parse_layout_text, parse_sheet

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
    assert df.loc["2026-10-30", "sumber"] == "kepemilikan_harian_2026.csv"
    assert df.loc["2026-11-02", "sumber"] == "NOV.pdf" and df.loc["2026-11-02", "total"] == 913.48  # dokumen menang
    assert len(build_history(docs)) == 1  # tanpa arsip: perilaku lama


# --- Pergantian tahun: dokumen dipilih dari tanggal deskripsinya, dan arsip dipisah per tahun ---

def _docs(*rows):
    return pd.DataFrame([{"judul": f"SBN {y}", "deskripsi": d, "url": u} for y, d, u in rows])


@pytest.mark.parametrize("judul, deskripsi, expected", [        # bentuk nyata di daftar DJPPR
    ("SBN 2026", "Data Harian s.d. 4 November 2026", "2026-11-04"),
    ("SBN 2025", "Data Harian Februari 2025", "2025-02-28"),
    ("SBN 2020", "Data harian: 2 Jan s.d. 30 Des 2020", "2020-12-30"),
    ("SBN 2019", "Data harian: 2 Jan s.d. 31 Des , 2019", "2019-12-31"),
    ("SBN 2017", "Data Harian: 2 Jan, 2017 s.d. 29 Des, 2017 [Revisi data dari 22 - 27 Maret, 2017]", "2017-12-29"),
    ("SBN 2007 - 2015", "Data Bulanan: Jan 2007 s.d. Des 2013 dan Data Harian: 2 Jan 2014 s.d. 31 Des 2015", "2015-12-31"),
])
def test_doc_date_reads_every_description_style(judul, deskripsi, expected):
    assert doc_date(pd.Series({"judul": judul, "deskripsi": deskripsi})) == expected


@pytest.mark.parametrize("deskripsi", ["Data Harian terbaru", "Data Harian s.d. 8 Januari 2026"])
def test_doc_date_fails_loudly_when_missing_or_in_wrong_year(deskripsi):
    with pytest.raises(ValueError, match="deskripsi"):
        doc_date(pd.Series({"judul": "SBN 2027", "deskripsi": deskripsi}))


def test_newest_ignores_list_order_and_monthly_documents():
    docs = _docs((2026, "Data Harian s.d. 30 November 2026", "NOV"), (2026, "Data Harian s.d. 31 Desember 2026", "DES"),
                 (2027, "Data Bulanan s.d. Maret 2027", "BULANAN"), (2027, "Data Harian s.d. 5 Januari 2027", "JAN"))
    assert newest(docs)["url"].tolist() == ["JAN", "DES"]


def test_main_across_new_year_completes_december_and_splits_archive(monkeypatch, tmp_path):
    """Run terakhir 2026 baru memuat Desember s.d. 29/12. Di Januari isi final Desember (tautan sama) harus terambil."""
    monkeypatch.setattr(dj, "OUT", tmp_path)
    monkeypatch.setattr(dj, "HISTORY", tmp_path / "riwayat.csv")
    monkeypatch.setattr(dj, "identity_gaps", lambda df: pd.DataFrame({"total": [0.0]}))
    server, cache = {}, {}

    def frame(dates, nilai):
        return _frame(dates, nilai).assign(kelompok="non_residen")

    def download(url):
        cache[url] = server[url]
        return tmp_path / f"{url}.pdf"
    monkeypatch.setattr(dj, "download", download)
    monkeypatch.setattr(dj, "fetch", lambda url: tmp_path / f"{url}.pdf" if url in cache else download(url))
    monkeypatch.setattr(dj, "parse_file", lambda path: cache[path.stem].copy())

    nov = (2026, "Data Harian s.d. 30 November 2026", "NOV")
    server |= {"NOV": frame(["2026-11-30"], 1.0), "DES": frame(["2026-12-28", "2026-12-29"], 2.0)}
    monkeypatch.setattr(dj, "list_documents", lambda: _docs((2026, "Data Harian s.d. 29 Desember 2026", "DES"), nov))
    dj.main()
    assert not (tmp_path / "kepemilikan_harian_2027.csv").exists()

    # File Januari memuat kolom pembanding 31/12 bernilai lain: tidak boleh masuk arsip 2026.
    server |= {"DES": frame(["2026-12-28", "2026-12-29", "2026-12-31"], 3.0),
               "JAN": frame(["2026-12-31", "2027-01-04"], 9.0)}
    monkeypatch.setattr(dj, "list_documents", lambda: _docs(
        (2027, "Data Harian s.d. 4 Januari 2027", "JAN"), (2026, "Data Harian s.d. 31 Desember 2026", "DES"), nov))
    dj.main()
    arsip = {y: pd.read_csv(tmp_path / f"kepemilikan_harian_{y}.csv").set_index("date")["total"].to_dict()
             for y in (2026, 2027)}
    assert arsip[2026] == {"2026-11-30": 1.0, "2026-12-28": 3.0, "2026-12-29": 3.0, "2026-12-31": 3.0}
    assert arsip[2027] == {"2027-01-04": 9.0}

    # DJPPR menghapus file Desember dari daftar: riwayat tetap utuh dari arsip 2026.
    monkeypatch.setattr(dj, "list_documents", lambda: _docs((2027, "Data Harian s.d. 4 Januari 2027", "JAN"), nov))
    server["JAN"] = frame(["2027-01-04"], 9.0)
    dj.main()
    hist = pd.read_csv(tmp_path / "riwayat.csv").set_index("date")
    assert hist.index.tolist() == ["2026-11-30", "2026-12-28", "2026-12-29", "2026-12-31", "2027-01-04"]
    assert hist.loc["2026-12-31", "sumber"] == "kepemilikan_harian_2026.csv"
    assert hist.loc["2027-01-04", "sumber"] == "JAN.pdf"


def test_foreign_holding_drops_coincide_with_series_redemptions():
    """Penurunan asing 15/4/2019 dan 17/5/2022: total SBN turun tepat sebesar posisi FR0069 dan FR0061 (F459)."""
    from laut.profil_utang import SERI
    k = pd.read_csv(dj.ROOT / "data" / "processed" / "sbn_kepemilikan_harian.csv", parse_dates=["date"])
    d = k.pivot(index="date", columns="kelompok", values="total")[["total", "non_residen"]].diff()
    seri = pd.read_csv(SERI, parse_dates=["tanggal", "jatuh_tempo"])
    for hari, nama, asing in (("2019-04-15", "FR0069", -15.27), ("2022-05-17", "FR0061", -20.97)):
        posisi = seri[(seri["seri"] == nama) & (seri["tanggal"] < hari)].iloc[-1]["posisi_t"]
        assert d.at[pd.Timestamp(hari), "total"] == pytest.approx(-posisi, abs=1e-3)
        assert d.at[pd.Timestamp(hari), "non_residen"] == pytest.approx(asing, abs=0.01)
