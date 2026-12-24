"""Skenario Fase 4 (b) dan (c): akuntansi dan aturan pelaporan SVAR. Ditulis sebelum skenario dihitung."""
import numpy as np
import pandas as pd
import pytest

from laut import dsa, skenario as sk, svar
from laut.profil_utang import POSISI, SERI


@pytest.fixture(scope="module")
def seri():
    s = pd.read_csv(SERI, parse_dates=["tanggal", "terbit", "jatuh_tempo", "kupon_berikut"])
    return s[s["tanggal"].eq(POSISI)]


@pytest.fixture(scope="module")
def d():
    return dsa.muat()


def test_exposures_match_the_documented_amounts(seri):
    x = sk.paparan(seri)["paparan"]
    assert x["A mengambang"] == pytest.approx(501.0, abs=0.05) and x["B jatuh tempo ≤1 th"] == pytest.approx(580.2, abs=0.05)
    assert x["C pembiayaan baru"] == pytest.approx(833.7 * 7111.05 / 8962.40, abs=0.1)


def test_first_year_share_counts_only_time_after_reset():
    t = pd.Timestamp("2026-09-30")
    s = pd.DataFrame({"tanggal": t, "seri": ["FRS1", "FRS2", "FR1", "FR2", "VR0035", "INDO"], "terbit": pd.Timestamp("2020-07-01"), "valuta": ["IDR"] * 5 + ["USD"],
                      "jenis": ["Variable", "Variable", "Fixed", "Fixed", "Variable", "Fixed"], "posisi_t": [100.0, 100.0, 50.0, 999.0, 77.0, 1.0],
                      "jatuh_tempo": [t + pd.DateOffset(years=3)] * 2 + [t + pd.Timedelta(days=73), t + pd.DateOffset(years=2), t + pd.DateOffset(years=3), t],
                      "kupon_berikut": [t + pd.Timedelta(days=73), t, pd.NaT, pd.NaT, t, pd.NaT]})
    x = sk.paparan(s)
    assert x.at["A mengambang", "paparan"] == 200                       # VR0035 terbit 2020: kupon dikembalikan BI
    hari = (t + pd.DateOffset(months=3) - t).days                       # kupon di tanggal posisi sudah ditetapkan
    assert x.at["A mengambang", "porsi_12bln"] == pytest.approx((0.8 + 1 - hari / 365) / 2)
    assert x.loc["B jatuh tempo ≤1 th"].tolist() == pytest.approx([50, 0.8])


def test_pass_through_is_linear_and_zero_costs_nothing(seri):
    b = sk.akuntansi_birate(seri).set_index(["blok", "penerusan_%"])
    for blok in ("A mengambang", "Jumlah"):
        assert b.loc[(blok, 0.0), ["setahun_penuh", "12_bulan_pertama"]].tolist() == [0, 0]
        assert b.at[(blok, 100.0), "setahun_penuh"] == pytest.approx(2 * b.at[(blok, 50.0), "setahun_penuh"])
        assert b.at[(blok, 100.0), "setahun_penuh"] == pytest.approx(0.005 * b.at[(blok, 100.0), "paparan"])
    jumlah = sum(b.at[(k, 100.0), "12_bulan_pertama"] for k in ("A mengambang", "B jatuh tempo ≤1 th", "C pembiayaan baru"))
    assert b.at[("Jumlah", 100.0), "12_bulan_pertama"] == pytest.approx(jumlah)


def test_depreciation_revalues_only_foreign_currency_debt(d):
    c, z = sk.akuntansi_kurs(d), d["t"].loc["2026Q3"]
    assert c["Δ utang (T)"] == pytest.approx(0.1 * z["debt_fx"])
    assert c["Δ utang/PDB (pp)"] == pytest.approx(100 * 0.1 * 3160.67 / z["gdp4"], abs=1e-3)
    assert c["Δ bunga (T)"] == pytest.approx(0.1 * c["bunga valas setahun (T)"])
    assert c["Δ bunga/pendapatan, pendapatan ikut naik (pp)"] < c["Δ bunga/pendapatan, pendapatan tetap (pp)"]


def test_dynamic_accounting_has_no_effect_without_pass_through_and_doubles_with_it(d):
    x = sk.dinamis(dsa.titik_loncat(d)).set_index(["titik_tengah", "skenario", "kuartal"])
    kol = x.columns
    for v in ("resmi", "pasar"):
        assert np.allclose(x.loc[(v, "BI Rate +50 bp, penerusan 0%"), kol], 0)
        a, b = (x.loc[(v, f"BI Rate +50 bp, penerusan {p}%", "2027Q4"), kol] for p in (50, 100))
        assert np.allclose(b, 2 * a, rtol=0.02)
        # depresiasi permanen di 2027Q1: tambahan utang tahun pertama ≈ 10% stok valas
        assert x.at[(v, "depresiasi 10%", "2027Q4"), "Δ utang/PDB (pp)"] == pytest.approx(1.2, abs=0.15)


def test_direction_is_reported_only_when_all_four_sample_starts_agree():
    rows = []
    for t in svar.STAB_TRENDS:
        for i, s in enumerate(svar.START_DATES):
            rows += [{"shock": "IRATE", "respons": "EXRATE", "h": 0, "nilai": -1.0 - i, "p05": -3.0, "p95": -0.1 if i else 0.5, "de_tren": t, "awal": s},
                     {"shock": "IRATE", "respons": "RGDPSA", "h": 0, "nilai": 1.0 if i else -0.1, "p05": -1.0, "p95": 2.0, "de_tren": t, "awal": s}]
    r = pd.DataFrame(rows)
    r.loc[(r.de_tren == "hp") & (r.respons == "EXRATE") & (r.awal == "2003Q2"), "nilai"] = 1.0
    t = sk.tabel_svar(r, "IRATE", (0,)).set_index("respons")
    assert t.at["EXRATE", "arah"] == "turun" and t.at["RGDPSA", "arah"] == "tidak teridentifikasi"
    assert (t.at["EXRATE", "min"], t.at["EXRATE", "maks"], t.at["EXRATE", "pita_tanpa_nol"]) == (-4.0, -1.0, 3)
    assert t.at["EXRATE", "tanda_hp"] == 3 and t.at["EXRATE", "tanda_kinked"] == 4
    assert t.at["EXRATE", "2003Q2"] == "-1.00 [-3.00; 0.50]"


def test_responses_that_are_zero_by_ordering_are_labelled_as_such():
    r = pd.DataFrame([{"shock": "IRATE", "respons": "RGDPSA", "h": 0, "nilai": 1e-15 * (-1) ** i, "p05": -1e-15, "p95": 1e-15, "de_tren": t, "awal": s}
                      for t in svar.STAB_TRENDS for i, s in enumerate(svar.START_DATES)])
    assert sk.tabel_svar(r, "IRATE", (0,)).at[0, "arah"] == "nol menurut urutan"


def test_msci_inputs_come_from_the_october_event_and_the_locked_interval():
    S, lam = sk.masukan_msci()
    assert S == pytest.approx({"tengah": -5.095, "berat": -14.728}, abs=0.001) and lam == (-0.035, 0.067)


def test_msci_shock_scales_with_anticipation_and_spans_the_whole_interval(d):
    c = sk.akuntansi_kurs(d)
    g = sk.guncangan_msci({"x": -10.0}, (-0.035, 0.067), c).set_index("pi")
    assert g["S_sisa"].tolist() == pytest.approx([-30, -10, -10 / 3])
    assert (g.at[0.5, "rupiah_min"], g.at[0.5, "rupiah_maks"]) == pytest.approx((-0.67, 0.35))
    # rupiah −0,67 poin log = depresiasi 0,672% → 6,72% dari dampak skenario (c)
    assert g.at[0.5, "Δ utang/PDB (pp), lemah"] == pytest.approx((np.exp(0.0067) - 1) / 0.1 * c["Δ utang/PDB (pp)"])
    assert g.at[0.5, "Δ bunga (T), kuat"] < 0 < g.at[0.5, "Δ bunga (T), lemah"]


def test_msci_direction_is_never_claimed_when_the_interval_contains_zero():
    r = pd.DataFrame([{"shock": "EXRATE", "respons": "IRATE", "h": h, "nilai": 0.0 if h == 0 else 0.5 + i / 10, "p05": 0.0 if h == 0 else -0.2,
                       "p95": 0.0 if h == 0 else 1.0, "de_tren": "hamilton", "awal": s} for h in (0, 8) for i, s in enumerate(svar.START_DATES)])
    g = pd.DataFrame([{"ukuran": "x", "pi": 0.5, "rupiah_min": -2.0, "rupiah_maks": 1.0}, {"ukuran": "y", "pi": 0.5, "rupiah_min": -2.0, "rupiah_maks": -1.0}])
    t = sk.msci_svar(r, g, (0, 8)).set_index(["ukuran", "h"])
    assert t.at[("x", 8), "arah"] == "tidak teridentifikasi" and t.at[("y", 8), "arah"] == "naik" and t.at[("x", 0), "arah"] == "nol menurut urutan"
    assert (t.at[("x", 8), "min"], t.at[("x", 8), "maks"]) == pytest.approx((-0.08, 0.16)) and t.at[("x", 8), "batas"] == pytest.approx(0.2)


def test_scenario_bands_are_bias_corrected(monkeypatch):
    lihat = {}
    monkeypatch.setattr(svar, "bootstrap_irf", lambda f, **k: lihat.update(k))
    class Serial:
        def __init__(self, n): pass
        def __enter__(self): return self
        def __exit__(self, *a): return False
        map = staticmethod(lambda fn, xs: [fn(x) for x in xs])
    monkeypatch.setattr(sk, "ProcessPoolExecutor", Serial)
    sk.respons_svar(svar.load_levels(), 5)
    assert lihat["koreksi"] is True
