"""Data bagian B: pembaca posisi SBN, cek transkripsi, profil jatuh tempo/refixing, proyeksi resmi, konversi pemerintah umum (tanpa jaringan)."""
import json

import numpy as np
import pandas as pd
import pytest

from laut import profil_utang as pu
from laut.fiskal import DEBT_NEW, MANIFEST

PDF_ID = """As of September 30, 2026
I. TRADABLE SECURITIES
Zero Coupon
  1   SPN01261003      03-Sep-2026     03-Oct-2026                             IDR   1.000.000.000.000
Variable Coupon
  1   VR0064           14-Dec-2020     14-Dec-2027   14-Dec-2026   6,64545%    IDR   2.000.000.000.000
II. NON TRADABLE SECURITIES
Fixed Coupon
  1   INDON 30         14-Jan-2020     14-Feb-2030   14-Feb-2027   2,85000%    USD   1.000.000.000
GRAND TOTAL GOVERMENT SECURITIES      IDR   {total}
1) Assumed exchange rate for conversion (IDR/USD) is 17,877.00
"""


@pytest.fixture(scope="module")
def d():
    return pu.muat()


@pytest.fixture(scope="module")
def ref(d):
    return pu.tabel_refixing(d["seri"], d["trans"], d["fiskal"]["debt"])


# ---------------------------------------------------------------- pembaca dan pengecek


@pytest.mark.parametrize("inggris", [False, True])
def test_position_pdf_is_read_in_both_number_formats(inggris):
    text = PDF_ID.format(total="20.877.000.000.000")
    if inggris:   # berkas 31 Des 2025: ribuan koma, desimal titik (baris kurs selalu begitu)
        badan, kurs = text.rsplit("1) ", 1)
        text = badan.translate(str.maketrans(".,", ",.")) + "1) " + kurs
        text = text.replace("I, TRADABLE", "I. TRADABLE").replace("II, NON", "II. NON").replace("September 30. 2026", "September 30, 2026")
    t, total, kurs = pu.susun_seri(pu.baris_pdf(text))
    assert t["jenis"].tolist() == ["Zero", "Variable", "Fixed"] and t["diperdagangkan"].tolist() == [True, True, False]
    assert t["posisi_t"].tolist() == pytest.approx([1, 2, 17.877]) and total == pytest.approx(20.877)
    assert t["kupon"].tolist() == pytest.approx([0, 6.64545, 2.85]) and kurs["USD"] == 17877


def test_position_file_with_a_missing_series_is_rejected():
    text = PDF_ID.format(total="20.877.000.000.000").replace("  1   VR0064", "  x   VR0064")
    with pytest.raises(ValueError, match="total tercetak"):
        pu.susun_seri(pu.baris_pdf(text))


def test_row_check_catches_values_shifted_to_another_year():
    baris = "- Refixing Rate     19,7   16,1   21,0   22,0   22,1\n- Rasio VR  10,6 9,8"
    assert pu.satu_baris(baris, ["16,1", "21,0"])
    assert not pu.satu_baris(baris, ["21,0", "16,1"]) and not pu.satu_baris(baris, ["22,1", "10,6"])


def test_dash_normalisation_joins_ranges_but_keeps_negative_numbers_apart():
    assert pu.satu_baris("Inflasi (%)   1,5 – 3,5    2,0 -4,0", ["1,5-3,5", "2,0-4,0"])
    assert pu.satu_baris("Defisit  -1,80      -1,78    -1,76", ["-1,80", "-1,78", "-1,76"])
    assert pu.satu_baris("Primer  (0,26) - (0,52)  0,01 - (0,15)", ["(0,26)-(0,52)", "0,01-(0,15)"])


@pytest.mark.skipif(not (pu.DOK / "nk2026.pdf").exists(), reason="dokumen belum diunduh: laut.profil_utang unduh")
def test_every_transcribed_number_is_on_its_cited_page():
    salah, n = pu.cek_transkripsi()
    assert salah == [] and n["baris"] > 400


def test_every_row_cites_a_known_document_with_a_hash():
    dok = pd.read_csv(pu.DOKUMEN, index_col="kode")
    man = json.loads(MANIFEST.read_text())
    dikutip = set()
    for f in (pu.TRANSKRIPSI, pu.PROYEKSI, pu.HUKUM):
        t = pd.read_csv(f, dtype=str)
        assert t[["dok", "halaman"]].notna().all().all()
        dikutip |= set(t["dok"])
    assert dikutip <= set(dok.index)
    assert {k for k in dok.index if dok.at[k, "format"] != "web"} == {k.removeprefix("dsa/") for k in man if k.startswith("dsa/") and "/ids/" not in k}


# ---------------------------------------------------------------- profil jatuh tempo dan refixing


def test_sbn_maturities_sum_to_the_official_debt_stock(d):
    t = d["seri"][d["seri"]["tanggal"].eq(pu.POSISI)]
    jt = pu.jatuh_tempo(t, d["ids"], 0.0, pd.DataFrame(columns=["pokok_pinjaman_ln", "pokok_pinjaman_dn"]), 17877)
    assert jt[["sbn_rupiah", "sbn_valas"]].sum().sum() == pytest.approx(8962.40, abs=0.01)          # F398
    assert d["fiskal"].at[pd.Period("2026Q3"), "debt"] - 8962.40 == pytest.approx(1364.53, abs=0.01)   # pinjaman, F398


def test_sbn_series_agree_with_suspi(d, ref):
    s = d["trans"].pivot_table(index="tanggal", columns="variabel", values="nilai")
    for tgl in ("2025-12-31", "2026-06-30"):
        assert ref.at[pd.Timestamp(tgl), "sbn"] == pytest.approx(s.at[tgl, "sbn_total"], rel=1e-6)
        assert ref.at[pd.Timestamp(tgl), "sbn_jt1"] == pytest.approx(s.at[tgl, "sbn_jangka_pendek"] + s.at[tgl, "sbn_jangka_panjang_jt1"], rel=0.02)
        assert s.at[tgl, "sbn_total"] + s.at[tgl, "pinjaman_total"] == pytest.approx(s.at[tgl, "utang_pusat"], rel=1e-6)


def test_burden_sharing_series_match_bank_indonesia_totals(ref):
    assert ref.at[pd.Timestamp("2020-12-28"), "sbn_skb"] == pytest.approx(397.56, abs=0.005)   # KB II public goods
    assert ref.at[pd.Timestamp("2021-12-31"), "sbn_skb"] == pytest.approx(612.56, abs=0.005)   # LKTBI 2021, VR0034–VR0073
    assert ref.at[pd.Timestamp("2021-12-31"), "sbn_skb_nol"] == pytest.approx(397.56 + 58, abs=0.005)


def test_official_indicators_cover_every_backtest_start_and_are_coherent(d, ref):
    mulai = ref[ref["kuartal"].between(pd.Period("2015Q4"), pd.Period("2023Q4"))]
    kol = [f"resmi_{k}" for k in pu.INDIKATOR if k != "vr_nonskb"]
    assert len(mulai) == 9 and mulai[kol].notna().all().all()
    # refixing = gabungan VR dan jatuh tempo ≤ 1 tahun, jadi di antara maksimum dan jumlahnya
    assert (mulai["resmi_refix"] <= mulai["resmi_vr"] + mulai["resmi_jt1"] + 0.11).all()
    assert (mulai["resmi_refix"] >= mulai[["resmi_vr", "resmi_jt1"]].max(axis=1)).all()
    for k in ("vr", "jt1", "refix"):
        assert (mulai[f"pinjaman_{k}"] / mulai["pinjaman"]).between(0, 1).all()
    a = d["trans"][d["trans"]["pakai"].eq("ya")]
    assert not a.duplicated(["tanggal", "variabel"]).any()


def test_official_disagreement_on_2017_refixing_is_kept(d):
    r = d["trans"].query("tanggal == '2017-12-31' and variabel == 'refix'")
    assert set(r["nilai"]) == {19.2, 19.5} and r.loc[r["pakai"].eq("ya"), "nilai"].tolist() == [19.5]


def test_derived_foreign_debt_replays_official_figures(d):
    x = pu.utang_valas_turunan(d)
    assert x.loc["2018Q4":"2026Q2", "selisih_%"].abs().max() < 1
    q = pd.Period("2026Q3")
    assert np.isnan(x.at[q, "resmi"]) and x.at[q, "turunan"] == pytest.approx(DEBT_NEW["2026Q3"][1], abs=0.01)
    assert d["fiskal"].at[q, "debt_fx"] == pytest.approx(DEBT_NEW["2026Q3"][1])


def test_external_loan_schedule_matches_actual_payments(d):
    dibayar = d["sulni"].loc["2025-01":"2025-12", "pokok"].sum()
    assert d["ids"][2025] == pytest.approx(dibayar, rel=0.03)


# ---------------------------------------------------------------- proyeksi


def test_official_path_stops_in_2029_and_imf_is_only_a_fallback(d):
    p = d["proyeksi"]
    assert (p["min"] <= p["maks"]).all()
    utama = p[p["peran"].eq("utama")]
    inti = utama[utama["dok"].eq("kem2027")].groupby("variabel")["tahun"].agg(["min", "max", "size"])
    assert (inti["min"] == 2027).all() and (inti["max"] == 2029).all() and (inti["size"] == 3).all()
    assert set(p.loc[p["tahun"].gt(2029), "peran"]) == {"cadangan"} and set(p.loc[p["peran"].eq("cadangan"), "dok"]) == {"imf_cr26010"}


def test_enacted_2027_budget_adds_up_and_fits_the_medium_term_framework(d):
    u = d["proyeksi"][d["proyeksi"]["dok"].eq("uu26_2026")].set_index("variabel")["min"]
    assert u["bunga_rp"] == pytest.approx(650_310.0, abs=0.01)                      # miliar Rp
    assert u["primer_rp"] - u["bunga_rp"] == pytest.approx(u["saldo_rp"], abs=0.01)
    assert u["sbn_neto"] + 42_574.389828 == pytest.approx(876_272.307834, abs=0.01)   # pembiayaan utang = SBN + pinjaman neto
    pdb = u["saldo_rp"] / u["saldo"] * 100
    k = d["proyeksi"].query("dok == 'kem2027' and tahun == 2027").set_index("variabel")
    for v in ("pendapatan", "primer"):
        assert k.at[v, "min"] <= u[f"{v}_rp"] / pdb * 100 <= k.at[v, "maks"]


def test_backtest_vintages_exist_without_future_information(d):
    """Tiap titik awal Y Q4 perlu proyeksi Y+1 dan Y+2 dari dokumen yang terbit paling lambat tahun Y."""
    p = d["proyeksi"][d["proyeksi"]["peran"].eq("mundur")].copy()
    p["edisi"] = p["dok"].str[-4:].astype(int)
    terbit = pd.read_csv(pu.DOKUMEN, index_col="kode")["terbit"].str[:4].astype(int)
    assert (p["dok"].map(terbit) == p["edisi"] - 1).all()
    for y in range(2015, 2024):
        x = p[p["edisi"].eq(y + 1)]
        ada = {t: set(x.loc[x["tahun"].eq(t), "variabel"].str.removesuffix("_rp")) for t in (y + 1, y + 2)}
        assert {"pdb_riil", "inflasi", "kurs", "pendapatan", "primer"} <= ada[y + 1] & ada[y + 2], y


def test_general_government_interest_ratio(d):
    g = pu.konversi_gg(d)
    assert g.index.tolist() == [2022, 2023, 2024] and g.at[2024, "gg_%"] == pytest.approx(15.03, abs=0.01)
    assert g["faktor"].between(0.87, 0.91).all()
