"""Fase 4, skenario (d) karhutla berkepanjangan: musim kebakaran 2027 seberat 2026. Rancangan dan rincian mekanis: docs/metode-fase3.md.

Lapisan 1 (utama) = kalibrasi: kehilangan PDB −0,13 (Bank Dunia, F394), −0,25 dan −0,50% (asumsi) serta belanja darurat Rp60 T (F262, batas atas)
lewat mesin `laut.dsa` tanpa guncangan. Lapisan 2 = uji: hotspot sebagai variabel eksogen di persamaan absorpsi, PDB, dan inflasi baseline 2026.
Hotspot menggantikan asumsi lapisan 1 hanya bila ketiga syarat a priori terpenuhi. Daya uji dihitung lebih dulu dan tidak memakai koefisien HOT.

Keluaran: output/YYYY-MM-DD/karhutla_{hot,daya,uji,pengganda,musim,fiskal}.csv
Pemakaian: PYTHONPATH=src .venv/bin/python -m laut.skenario_karhutla [daya]    # semua ±1 menit; `daya` = hanya seri HOT dan daya uji
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import date

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

from laut import dsa, svar
from laut.build import load_raw
from laut.firms import SENSORS
from laut.sources import ROOT

HARIAN = ROOT / "data" / "processed" / "firms_hotspot_daily.csv"
N20_SNPP = 1.003                          # F349
TUMPANG = ("2012Q1", "2021Q4")            # sebelum pergeseran orbit Terra (F079)
MEDIAN = ("2001Q1", "2025Q4")
MUSIM = ("2026Q3", "2026Q4")
HOT = ["HOT_0", "HOT_1", "HOT_2"]
ONI = ["ONI_0", "ONI_1", "ONI_2"]
EQS = ("RGNESA", "RGDPSA", "CPIPI")
PDB = "RGDPSA"
H_KUM = 4                                 # dampak kumulatif = jumlah pengganda h = 0..4
TANPA = {"tanpa 2015Q3–Q4": ["2015Q3", "2015Q4", "2016Q1", "2016Q2"], "tanpa 2026Q3": ["2026Q3"]}   # kuartal yang memuat HOT itu di lag 0–2
KEHILANGAN = (0.13, 0.25, 0.50)           # % PDB riil 2027: F394, lalu dua asumsi
BELANJA = 60.0                            # triliun Rp: F262, batas atas (termasuk banjir)
SEED = 20261224


# ---------------------------------------------------------------- seri hotspot


def seri_hot(harian: pd.DataFrame) -> pd.DataFrame:
    """Hotspot kuartalan setara S-NPP: Terra → S-NPP (hari hilang diisi NOAA-20) → NOAA-20. HOT = 100·log, dikurangi median kuartalnya."""
    x = harian.pivot(index="date", columns="series", values="n_veg")
    x.index = pd.to_datetime(x.index)
    n20, akhir = x["n20"] / N20_SNPP, pd.Timestamp(SENSORS["viirs"]["end"])
    snpp = x["viirs"].where(x.index <= akhir).fillna(n20)
    q = x.index.to_period("Q")
    # rasio S-NPP/Terra per kuartal kalender, dari hari yang tercakup keduanya
    b = pd.DataFrame({"s": snpp, "t": x["terra"]}).dropna().groupby(lambda d: d.to_period("Q")).sum().loc[TUMPANG[0]:TUMPANG[1]]
    log_rasio = np.log(b["s"] / b["t"]).groupby(b.index.quarter).mean()
    awal = pd.Period(TUMPANG[0], "Q")
    hari = pd.Series(np.where(q < awal, x["terra"], snpp), index=x.index).groupby(q)
    idx = q.unique()
    n_hari = np.array([(p.end_time.normalize() - p.start_time).days + 1 for p in idx])
    nilai = hari.mean() * n_hari
    if x.index[-1] < idx[-1].end_time.normalize():
        nilai.iloc[-1] = hari.sum().iloc[-1]                                     # kuartal berjalan: jumlah teramati, tidak diekstrapolasi
    lama = nilai.index < awal
    nilai[lama] *= np.exp(log_rasio.reindex(nilai.index[lama].quarter).to_numpy())
    lg = 100 * np.log(nilai)
    med = lg.loc[MEDIAN[0]:MEDIAN[1]].groupby(lambda p: p.quarter).median()
    return pd.DataFrame({"setara_snpp": nilai, "hari": hari.count(), "HOT": lg - med.reindex(lg.index.quarter).to_numpy()})


def oni_kuartalan() -> pd.Series:
    """ONI pada bulan tengah kuartal: JFM, AMJ, JAS, OND."""
    s = load_raw("noaa_oni")
    s = s[s.index.month % 3 == 2]
    s.index = s.index.asfreq("Q")
    return s


# ---------------------------------------------------------------- lapisan 2: SVAR + hotspot eksogen


def data_model(levels: pd.DataFrame, hot: pd.Series, trend: str = svar.BASELINE_2026["trend"]) -> pd.DataFrame:
    d = svar.prepare(levels, trend_sample=("2000Q1", svar.BRIDGE_END), dummies=svar.BASE_DUMMIES, **{**svar.BASELINE_2026, "trend": trend})
    oni = oni_kuartalan()
    for i in range(3):
        d[HOT[i]], d[ONI[i]] = hot.shift(i).reindex(d.index), oni.shift(i).reindex(d.index)
    for k in {k for ks in TANPA.values() for k in ks}:
        d[f"D_{k}"] = (d.index == pd.Period(k, "Q")).astype(int)
    return d


def fit_hot(d: pd.DataFrame, awal: str = "2003Q2", tambah: tuple[str, ...] | list[str] = tuple(HOT)) -> svar.SVARFit:
    """Baseline 2026 + `tambah` (eksogen) di persamaan EQS; `tambah` kosong = baseline."""
    s = (awal, svar.BRIDGE_END)
    spec = svar.with_exog(svar.baseline_spec_2026(), {e: list(tambah) for e in EQS}, "baseline 2026 + hotspot")
    return svar.fit(d, svar.drop_idle_dummies(spec, d, s), s)


def uji_f(f: svar.SVARFit, buang: list[str]) -> pd.DataFrame:
    """Uji F gabungan `buang` = 0 per persamaan EQS, dengan p Holm atas ketiganya."""
    rows = []
    for eq in EQS:
        regs = f.spec.regressors(eq)
        X = svar._design(f.data, regs, f.index).to_numpy()
        t = svar.nested_f(f.data[eq].loc[f.index].to_numpy(), X[:, [v not in buang for v, _ in regs]], X)
        rows.append({"persamaan": eq, **{k: t[k] for k in ("F", "q", "df2", "p")}})
    t = pd.DataFrame(rows)
    return t.assign(p_holm=multipletests(t["p"], method="holm")[1])


def pengganda(f: svar.SVARFit, H: int = svar.PEAK_H) -> np.ndarray:
    """Respons semua variabel (H+1, n) terhadap HOT naik 1 satuan (1 poin log ×100) selama satu kuartal, lewat seluruh sistem."""
    masuk = [np.linalg.inv(f.A0) @ f.D[:, f.dummy_names.index(k)] for k in HOT]
    psi = svar.ma_coefficients(f, H)
    return np.array([sum(psi[h - s] @ masuk[s] for s in range(min(h, 2) + 1)) for h in range(H + 1)])


def dampak_musim(f: svar.SVARFit, musim: np.ndarray) -> np.ndarray:
    """Rata-rata empat kuartal sejak kuartal III (n variabel) bila HOT = `musim` (kuartal III, IV), selain itu nol."""
    m = pengganda(f, 3)
    return (m.sum(0) * musim[0] + m[:3].sum(0) * musim[1]) / 4


def _pita_musim(a: tuple) -> dict:
    f, musim, reps = a
    x = np.array([dampak_musim(g, musim) for g in svar.bootstrap_fits(f, reps, koreksi=True)])
    lo, hi = np.percentile(x, [5, 95], axis=0)
    titik = dampak_musim(f, musim)
    return {v: (titik[i], lo[i], hi[i]) for v in EQS for i in [f.variables.index(v)]}


def tabel_musim(fits: dict[str, svar.SVARFit], musim: np.ndarray, reps: int = 500) -> pd.DataFrame:
    with ProcessPoolExecutor(len(fits)) as ex:
        hasil = dict(zip(fits, ex.map(_pita_musim, [(f, musim, reps) for f in fits.values()])))
    return pd.DataFrame([{"awal": a, "respons": v, "nilai": t, "p05": lo, "p95": hi} for a, r in hasil.items() for v, (t, lo, hi) in r.items()])


# ---------------------------------------------------------------- daya uji (tidak memakai koefisien HOT)


def _tolak(a: tuple) -> dict:
    f, g, eps, dampak, nsim = a
    y, x_dum = svar._sample_arrays(f)
    i, regs = f.variables.index(PDB), f.spec.regressors(PDB)
    p, T = f.spec.p, len(x_dum)
    kol, dum = {v: k for k, v in enumerate(f.variables)}, {v: k for k, v in enumerate(f.dummy_names)}
    tetap = [v not in HOT for v, _ in regs]
    pv = []
    for z in svar._bootstrap_paths(g, eps, y[:p], x_dum, nsim, SEED):
        X = np.column_stack([np.ones(T) if v == "const" else x_dum[:, dum[v]] if v in dum else z[p - l:p - l + T, kol[v]] for v, l in regs])
        pv.append(svar.nested_f(z[p:, i], X[:, tetap], X)["p"])
    pv = np.array(pv)
    return {"dampak_%": dampak, "daya_5%": (pv < 0.05).mean(), "daya_holm": (pv < 0.05 / len(EQS)).mean()}


def daya(d: pd.DataFrame, musim: np.ndarray, dampak: tuple[float, ...], nsim: int = 1000, workers: int = 4) -> pd.DataFrame:
    """Peluang menolak bila hotspot benar-benar menurunkan PDB sebesar β·HOT_t di kuartal yang sama. `dampak` = penurunan rata-rata PDB
    setahun (%) oleh musim 2026. Pembangkit = baseline TANPA hotspot, jadi koefisien HOT tidak dipakai."""
    f0, f = fit_hot(d, tambah=()), fit_hot(d)
    D = np.zeros((len(f.variables), len(f.dummy_names)))
    for j, v in enumerate(f0.dummy_names):
        D[:, f.dummy_names.index(v)] = f0.D[:, j]
    i, k = f.variables.index(PDB), f.dummy_names.index(HOT[0])
    basis = replace(f, A0=f0.A0, A=f0.A, c=f0.c, D=D)
    satu = D.copy()
    satu[i, k] = 1.0
    per_beta = dampak_musim(replace(basis, D=satu), musim)[i]
    eps = f0.residuals().to_numpy()
    jobs = []
    for x in dampak:
        Dx = D.copy()
        Dx[i, k] = -x / per_beta
        jobs.append((f, replace(basis, D=Dx), eps, x, nsim))
    with ProcessPoolExecutor(workers) as ex:
        return pd.DataFrame(ex.map(_tolak, jobs))


def ambang_daya(t: pd.DataFrame, kolom: str, target: float = 0.8) -> float:
    """Dampak terkecil dengan daya ≥ target (interpolasi linear); NaN bila tidak tercapai di kisi."""
    x, y = t["dampak_%"].to_numpy(), t[kolom].to_numpy()
    k = int(np.argmax(y >= target))
    return np.nan if y[k] < target else x[0] if k == 0 else float(np.interp(target, y[k - 1:k + 1], x[k - 1:k + 1]))


# ---------------------------------------------------------------- putusan lapisan 2


def tabel_pengganda(levels: pd.DataFrame, hot: pd.Series) -> tuple[pd.DataFrame, dict]:
    """Dampak kumulatif PDB (h = 0..4) per 100 poin log HOT: 4 awal sampel × 3 de-tren, dan dua varian tanpa musim besar."""
    rows, fits = [], {}
    for t in svar.STAB_TRENDS:
        d = data_model(levels, hot, t)
        for a in svar.START_DATES:
            fits[t, a, "utama"] = fit_hot(d, a)
        if t == svar.BASELINE_2026["trend"]:
            for n, ks in TANPA.items():
                fits[t, "2003Q2", n] = fit_hot(d, tambah=[*HOT, *(f"D_{k}" for k in ks)])
    for (t, a, n), f in fits.items():
        m = 100 * pengganda(f)[:, f.variables.index(PDB)]
        rows.append({"de_tren": t, "awal": a, "varian": n, "kumulatif_h4": m[:H_KUM + 1].sum(), **{f"h{h}": m[h] for h in (0, 1, 2, 4, 8)},
                     "maks_modulus": svar.companion_max_modulus(f)})
    return pd.DataFrame(rows), fits


def putusan(uji: pd.DataFrame, g: pd.DataFrame) -> dict[str, bool]:
    """Tiga syarat a priori; lapisan 2 menggantikan lapisan 1 hanya bila semuanya benar."""
    x = g.set_index(["de_tren", "awal", "varian"])["kumulatif_h4"]
    dasar = np.sign(x[svar.BASELINE_2026["trend"], "2003Q2", "utama"])
    setuju = sum(all(np.sign(x[t, a, "utama"]) == dasar for a in svar.START_DATES) for t in svar.STAB_TRENDS)
    r = {"(i) F PDB, p Holm < 0,05": bool(uji.set_index("persamaan").at[PDB, "p_holm"] < 0.05), "(ii) tanda sama, ≥2 de-tren": setuju >= 2,
         "(iii) tanda bertahan tanpa 2015 dan 2026": all(np.sign(x[svar.BASELINE_2026["trend"], "2003Q2", n]) == dasar for n in TANPA)}
    return {**r, "lolos": all(r.values())}


# ---------------------------------------------------------------- lapisan 1: kalibrasi lewat mesin DSA


def guncangan_fiskal(b: dsa.Basis, hilang: float, belanja: float, pulih: bool) -> dict[str, np.ndarray]:
    """Simpangan untuk `dsa.simulasi`. PDB 2027 −`hilang`% (jatuh di kuartal III–IV); pendapatan ikut, belanja primer rupiah tetap + `belanja`."""
    H = len(b.index)
    iq = [b.index.get_loc(pd.Period(q, "Q")) for q in ("2027Q3", "2027Q4")]
    faktor, G = np.ones(H), np.zeros(H)
    faktor[iq] = 1 - hilang / 100 * b.y[b.index.year == 2027].sum() / 2 / b.y[iq]
    if not pulih:
        faktor[iq[-1] + 1:] = 1 - hilang / 100
    G[iq] = belanja / 2
    y1 = b.y * faktor
    pb1 = b.pb * b.y + b.rev * (y1 - b.y) - G
    nol = np.zeros((1, H))
    return {**{k: nol for k in dsa.DRIVERS}, "gdp": np.log(faktor)[None], "pb": 100 * (pb1 / y1 - b.pb)[None]}


def lapisan1(d: dict) -> pd.DataFrame:
    """Selisih terhadap titik tengah di 2027Q4 dan 2031Q4. `d` = keluaran `dsa.titik_loncat`."""
    rows = []
    kasus = [(0.0, BELANJA, True), *((x, g, p) for p in (True, False) for g in (0.0, BELANJA) for x in KEHILANGAN)]
    for versi in ("resmi", "pasar"):
        b = dsa.susun_basis(d, "2026Q4", dsa.AKHIR, versi)
        dasar = dsa.simulasi(b)
        for hilang, belanja, pulih in kasus:
            x = dsa.simulasi(b, guncangan_fiskal(b, hilang, belanja, pulih))
            for q in ("2027Q4", dsa.AKHIR):
                i = b.index.get_loc(pd.Period(q, "Q"))
                s = slice(i - 3, i + 1)
                beda = lambda k: x[k][0] - dasar[k][0]
                rows.append({"titik_tengah": versi, "PDB_2027_%": -hilang, "belanja_T": belanja, "PDB_pulih": pulih, "kuartal": q,
                             "Δ utang/PDB (pp)": beda("d")[i], "Δ bunga/pendapatan (pp)": beda("int_rev")[i], "Δ bunga setahun (T)": beda("int")[s].sum(),
                             "Δ pendapatan setahun (T)": beda("rev")[s].sum(), "Δ primer setahun (T)": beda("pb")[s].sum()})
    return pd.DataFrame(rows)


def main() -> int:
    if sys.argv[1:] not in ([], ["daya"]):
        raise SystemExit(__doc__)
    out = ROOT / "output" / date.today().isoformat()
    out.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 40)
    levels, h = svar.load_levels(), seri_hot(pd.read_csv(HARIAN))
    musim = h.loc[MUSIM[0]:MUSIM[1], "HOT"].to_numpy()
    h.to_csv(out / "karhutla_hot.csv", index_label="kuartal", float_format="%.6g")
    print("HOT (100·log, simpangan dari median kuartal 2001–2025), enam kuartal tertinggi sejak 2003:\n"
          + h.loc["2003Q1":].nlargest(6, "HOT").round(1).to_string())
    print(f"Musim 2026: HOT {MUSIM[0]} = {musim[0]:.0f}, {MUSIM[1]} (s.d. data terakhir) = {musim[1]:.0f}")
    dm = data_model(levels, h["HOT"])
    pw = daya(dm, musim, (0.0, 0.13, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0))
    pw.to_csv(out / "karhutla_daya.csv", index=False, float_format="%.6g")
    print("\nDaya uji F persamaan PDB, sebelum koefisien dibaca (dampak = penurunan rata-rata PDB setahun oleh musim 2026):\n" + pw.round(3).to_string(index=False))
    print("Dampak terkecil dengan daya 80%:", {k: round(ambang_daya(pw, k), 2) for k in ("daya_holm", "daya_5%")})
    if sys.argv[1:]:
        return 0
    g, fits = tabel_pengganda(levels, h["HOT"])
    base = svar.BASELINE_2026["trend"]
    utama = fits[base, "2003Q2", "utama"]
    oni = fit_hot(dm, tambah=[*HOT, *ONI])
    uji = pd.concat([uji_f(utama, HOT).assign(uji="HOT"), uji_f(oni, HOT).assign(uji="HOT | ONI"), uji_f(oni, ONI).assign(uji="ONI | HOT")], ignore_index=True)
    ms = tabel_musim({a: fits[base, a, "utama"] for a in svar.START_DATES}, musim)
    fis = lapisan1(dsa.titik_loncat(dsa.muat()))
    for t, nama in ((uji, "uji"), (g, "pengganda"), (ms, "musim"), (fis, "fiskal")):
        t.to_csv(out / f"karhutla_{nama}.csv", index=False, float_format="%.6g")
    print("\nUji F hotspot (Hamilton, 2003Q2–):\n" + uji.round(3).to_string(index=False))
    print("\nPengganda PDB per 100 poin log HOT:\n" + g.round(3).to_string(index=False))
    print("\nPutusan lapisan 2:", putusan(uji[uji["uji"] == "HOT"], g))
    print("\nPelengkap: dampak musim 2026 pada rata-rata empat kuartal, pita 90% Kilian:\n" + ms.round(2).to_string(index=False))
    print("\nLapisan 1, selisih terhadap titik tengah:\n" + fis.round(2).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
