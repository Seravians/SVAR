"""Bab 5 disertasi: structured VAR credit channel (Catão & Pagan 2011), replikasi pers. (5.14)–(5.22) dengan IV, 2000Q4–2011Q3 (n = 44).

Rincian dan aturan pembanding ditulis sebelum estimasi: docs/spesifikasi-disertasi.md "Replikasi Bab 5".
Data: vintage beku data/vintage/2026-10 (seperti replikasi Bab 4), satuan desimal. Pembanding: `docs/target-replikasi/bab5_persamaan.csv` dan data
disertasi sendiri hasil digitasi Gbr 5.2 (`bab5_gbr52_digitasi.csv`).
Keluaran: output/YYYY-MM-DD/bab5_{koefisien,ringkasan,data}.csv

Pemakaian: PYTHONPATH=src .venv/bin/python -m laut.bab5    # beberapa detik, tanpa jaringan
"""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
from statsmodels.tsa.filters.hp_filter import hpfilter

from laut.build import PROC, REPL_FILE, ROOT

TARGET = ROOT / "docs" / "target-replikasi"
VINTAGE = ROOT / "data" / "vintage" / "2026-10"
DATA = ("2000Q1", "2011Q4")           # gap dihitung di sini
SAMPEL = ("2000Q4", "2011Q3")         # dua lag dan satu lead dari 2000Q2–2011Q4; sama dengan 44 titik di Gbr 5.2
EKSOGEN = ["RSTAR", "YSTAR", "TT"]
KREDIT = {"A": "pertumbuhan kredit tahunan dikurangi rata-ratanya (§3.5)", "A_qq": "seperti A, pertumbuhan kuartalan",
          "B": "kredit/PDB dikurangi komponen permanen HP (catatan kaki 6)"}
# persamaan struktural, menurut urutan estimasi: (dependen, regresor, yang endogen)
STRUKTURAL = {
    "5.14": ("PC", ["PC-1", "Y-1", "I-2", "Z-2"], []),
    "5.15": ("DN", ["E_N-N1", "PC-1", "R-1"], ["E_N-N1"]),
    "5.16": ("Y", ["Y-1", "Z-1", "Z-2", "PC", "N-1"], ["PC"]),
    "5.17": ("DPI", ["E_PI-PI1", "Y", "Y-2", "Z-1", "Z-2", "PC-1", "PC-2", "N-1"], ["E_PI-PI1", "Y"]),
    "5.18": ("I", ["E_PI", "I-1", "Y", "Z-1"], ["E_PI", "Y"]),
    "5.19": ("ZETA", ["Z-1", "I", "I-1", "D", "RSTAR"], ["I", "D"]),
}
EKSPEKTASI = {
    "5.20": ("PI", "E_PI", ["PC", "N", "PI", "I", "I-1", "Z", "RSTAR", "TT"]),
    "5.21": ("N", "E_N", ["PC", "N", "N-1", "Y-1", "Z", "YSTAR", "TT"]),
    "5.22": ("Z", "E_Z", ["Y", "I", "I-1"]),
}
PRADITENTUKAN = ["PC-1", "PC-2", "N-1", "Y-1", "Y-2", "PI-1", "I-1", "I-2", "Z-1", "Z-2", "R-1", "D-1", *EKSOGEN]
LOLOS = 0.85                          # toleransi yang sama dengan replikasi Bab 4: pangsa koefisien dalam 2 SE disertasi


# ---------------------------------------------------------------- data


def bn_cycle(log_level: pd.Series, p: int = 4) -> pd.Series:
    """Komponen transitori Beveridge–Nelson, AR(p) pada pertumbuhan (pers. 5.6, Morley 2001): −Φ(I − Φ)⁻¹Xₜ. Pertumbuhan sebelum data
    dimulai diisi rata-ratanya (nilai awal tak bersyarat model state-space)."""
    g = log_level.diff().dropna()
    x = pd.concat([g.shift(k) for k in range(1, p + 1)], axis=1).dropna()
    b, *_ = np.linalg.lstsq(np.column_stack([np.ones(len(x)), x]), g.loc[x.index].to_numpy(), rcond=None)
    mu, phi = b[0] / (1 - b[1:].sum()), b[1:]
    F = np.vstack([phi, np.eye(p)[:-1]])
    w = -(F @ np.linalg.inv(np.eye(p) - F))[0]
    dev = np.concatenate([np.zeros(p - 1), (g - mu).to_numpy()])
    return pd.Series([w @ dev[t:t + p][::-1] for t in range(len(g))], g.index)


def _hp(s: pd.Series) -> pd.Series:
    return hpfilter(s, 1600)[0]


def _vintage(nama: str) -> pd.Series:
    s = pd.read_csv(VINTAGE / f"{nama}.csv", index_col=0).iloc[:, 0].astype(float)
    if len(s.index[0]) == 7 and "Q" not in s.index[0]:                 # bulanan → rata-rata kuartal
        s.index = pd.PeriodIndex(s.index, freq="M")
        return s.groupby(s.index.asfreq("Q")).mean()
    s.index = pd.PeriodIndex(s.index, freq="Q")
    return s


def muat(kredit: str) -> pd.DataFrame:
    """Data kita dalam definisi Bab 5 (desimal): gap BN untuk N dan Y; level untuk PI (Δ4 log IHK), I, dan RSTAR; gap HP untuk Z, D, YSTAR, TT."""
    lv = pd.read_csv(PROC / REPL_FILE, index_col=0)
    lv.index = pd.PeriodIndex(lv.index, freq="Q")
    c5 = pd.read_csv(PROC / "ch5_inputs.csv", index_col=0)
    c5.index = pd.PeriodIndex(c5.index, freq="Q")
    ambil = lambda s: s.loc[DATA[0]:DATA[1]]
    rasio = _vintage("idn_credit_bank")
    pdb4 = _vintage("idn_gdp_nom_sa").rolling(4).sum()
    if kredit == "B":
        pc = _hp(ambil(rasio))                                          # poin persen PDB
    else:
        k = {"A": 4, "A_qq": 1}[kredit]
        g = 100 * np.log(rasio * pdb4).diff(k)                          # persen
        pc = ambil(g) - ambil(g).mean()
    d = pd.DataFrame({
        "PC": pc, "N": bn_cycle(ambil(lv["RGNESA"]) / 100), "Y": bn_cycle(ambil(lv["RGDPSA"]) / 100),
        "PI": ambil(np.log(_vintage("idn_cpi")).diff(4)), "I": ambil(lv["IRATE_SBI"]) / 100, "Z": _hp(ambil(lv["EXRATE"]) / 100),
        "D": _hp(ambil(c5["EXTDEBT_GDP"]) / 100), "RSTAR": ambil(c5["US_TBILL3M"]) / 100,
        "YSTAR": _hp(ambil(lv["WRGDPSA_IDR"]) / 100), "TT": _hp(ambil(lv["TT"]) / 100)})
    return d


def digitasi() -> pd.DataFrame:
    g = pd.read_csv(TARGET / "bab5_gbr52_digitasi.csv", index_col=0)
    g.index = pd.PeriodIndex(g.index, freq="Q")
    return g


# ---------------------------------------------------------------- estimasi


def tsls(y: pd.Series, X: pd.DataFrame, Z: pd.DataFrame, konstanta: bool = True) -> dict:
    """2SLS. `Z` = seluruh instrumen, termasuk regresor yang praditentukan; Z = X memberi OLS. `fitted` = X̂β: linear dalam instrumen saja,
    sehingga sah dipakai sebagai instrumen bagi persamaan berikutnya. `F` = F parsial tahap pertama terkecil di antara regresor endogen."""
    d = pd.concat([y.rename("_y"), X, Z.loc[:, ~Z.columns.isin(X.columns)]], axis=1).dropna()
    satu = np.ones((len(d), 1)) if konstanta else np.empty((len(d), 0))
    x, z, yy = np.hstack([d[X.columns], satu]), np.hstack([d[Z.columns], satu]), d["_y"].to_numpy()
    xh = z @ np.linalg.lstsq(z, x, rcond=None)[0]
    b = np.linalg.lstsq(xh, yy, rcond=None)[0]
    e = yy - x @ b
    se = np.sqrt(e @ e / (len(d) - x.shape[1]) * np.diag(np.linalg.inv(xh.T @ xh)))
    endogen, luar = [c for c in X if c not in Z], [c for c in Z if c not in X]
    F = np.nan
    if endogen:
        w = np.hstack([d[[c for c in X if c in Z]], satu])
        sisa = lambda a, v: v - a @ np.linalg.lstsq(a, v, rcond=None)[0] if a.shape[1] else v
        F = min(((sisa(w, v) ** 2).sum() - (sisa(z, v) ** 2).sum()) / len(luar) / ((sisa(z, v) ** 2).sum() / (len(d) - z.shape[1]))
                for v in (d[c].to_numpy() for c in endogen))
    n = len(X.columns)
    return {"koef": pd.Series(b[:n], X.columns), "se": pd.Series(se[:n], X.columns), "konst": b[n] if konstanta else 0.0,
            "fitted": pd.Series(xh @ b, d.index), "n": len(d), "F": F}


def _kolom(d: pd.DataFrame) -> pd.DataFrame:
    """Tambahkan lag ("X-1", "X-2") dan bentuk selisih yang dipakai persamaan disertasi."""
    x = d.copy()
    for v in ("PC", "N", "Y", "PI", "I", "Z", "D", "R"):
        if v in d:
            x[f"{v}-1"], x[f"{v}-2"] = d[v].shift(1), d[v].shift(2)
    x["DN"], x["DPI"] = x["N"] - x["N-1"], x["PI"] - x["PI-1"]
    for e, v in (("E_N", "N"), ("E_PI", "PI")):
        if e in x:
            x[f"{e}-{v}1"] = x[e] - x[f"{v}-1"]
    return x


def estimasi(d: pd.DataFrame, instrumen: str = "berurutan", konstanta: bool = True) -> pd.DataFrame:
    """Sembilan persamaan. Ekspektasi = nilai fitted (5.20)–(5.22) kecuali sudah ada di `d` (digitasi). `instrumen`:
    "berurutan" (teks §5.4) = regresor praditentukan persamaan itu + nilai fitted persamaan sebelumnya + variabel eksogen (+ D-1 di 5.19);
    "semua" = seluruh variabel praditentukan; "ols"."""
    d, x, hasil = d.copy(), _kolom(d), []
    s = slice(*SAMPEL)

    def catat(pers, r):
        hasil.append(pd.DataFrame({"persamaan": pers, "regresor": r["koef"].index, "koef": r["koef"].to_numpy(), "se": r["se"].to_numpy(),
                                   "n": r["n"], "F_tahap1": r["F"]}))

    for pers, (dep, nama, regs) in EKSPEKTASI.items():
        X = x.loc[s, regs]
        r = tsls(d[dep].shift(-1).loc[s], X, X, konstanta)
        catat(pers, r)
        if nama not in d:
            d[nama] = x[regs] @ r["koef"] + r["konst"]                    # juga 2000Q3, yang diperlukan r pada lag 1
    if "R" not in d:
        d["R"] = d["I"] - d["E_PI"]
        d["ZETA"] = d["Z"] - d["E_Z"] - (d["R"] - d["RSTAR"]) / 4     # /4: suku bunga tahunan → kuartalan, terbaca dari Gbr 5.2
    x, fitted = _kolom(d).loc[s], pd.DataFrame(index=pd.period_range(*SAMPEL, freq="Q"))
    for pers, (dep, regs, endo) in STRUKTURAL.items():
        X = x[regs]
        pra = X.drop(columns=endo)
        if instrumen == "ols" or not endo:
            Z = X
        elif instrumen == "semua":
            Z = pd.concat([pra, x[[c for c in PRADITENTUKAN if c not in pra]]], axis=1)
        else:
            Z = pd.concat([pra, fitted, x[[c for c in EKSOGEN + (["D-1"] if pers == "5.19" else []) if c not in pra]]], axis=1)
        r = tsls(x[dep], X, Z, konstanta)
        catat(pers, r)
        fitted[f"fit_{pers}"] = r["fitted"]
    return pd.concat(hasil, ignore_index=True)


# ---------------------------------------------------------------- pembanding


def target() -> pd.DataFrame:
    t = pd.read_csv(TARGET / "bab5_persamaan.csv", dtype={"persamaan": str})
    return t.assign(se_dis=(t["koef"] / t["t"]).abs()).rename(columns={"koef": "koef_dis", "t": "t_dis"})


def bandingkan(e: pd.DataFrame, sd_pc: float) -> pd.DataFrame:
    """Koefisien kita vs disertasi. Satuan PC disertasi tidak diketahui, jadi PC kita diskalakan ke SD PC di Gbr 5.2 (`sd_pc` = SD PC kita)."""
    k = sd_pc / digitasi()["PC"].std()
    m = target().merge(e, on=["persamaan", "regresor"], how="left", validate="1:1")
    pc, dep = m["regresor"].str.match(r"PC(-\d)?$"), m["persamaan"].eq("5.14")
    f = np.where(pc & ~dep, k, np.where(dep & ~pc, 1 / k, 1.0))
    m[["koef", "se"]] = m[["koef", "se"]].mul(f, axis=0)
    m["selisih_se"] = (m["koef"] - m["koef_dis"]).abs() / m["se_dis"]
    return m.assign(t=m["koef"] / m["se"], dalam_2se=m["selisih_se"] <= 2, tanda_sama=np.sign(m["koef"]) == np.sign(m["koef_dis"]))


def ringkas(m: pd.DataFrame) -> pd.Series:
    kuat = m["t_dis"].abs() >= 2
    return pd.Series({"dalam_2se": m["dalam_2se"].mean(), "tanda_sama": m["tanda_sama"].mean(), "tanda_sama_t≥2": m.loc[kuat, "tanda_sama"].mean(),
                      "dalam_2se_t≥2": m.loc[kuat, "dalam_2se"].mean(), "median_selisih_se": m["selisih_se"].median(),
                      "korelasi_t": np.corrcoef(m["t"], m["t_dis"])[0, 1], "F_tahap1_min": m["F_tahap1"].min(), "n": m["n"].min()})


def lebih_dekat(r: pd.DataFrame, a: str = "A", b: str = "B") -> str:
    """Aturan: pangsa dalam 2 SE lebih tinggi; bila sama, median selisih lebih kecil."""
    x, y = r.loc[a], r.loc[b]
    if x["dalam_2se"] != y["dalam_2se"]:
        return a if x["dalam_2se"] > y["dalam_2se"] else b
    return a if x["median_selisih_se"] < y["median_selisih_se"] else b


def tukar(d: pd.DataFrame, variabel: list[str]) -> pd.DataFrame:
    """Diagnostik post hoc: data kita dengan `variabel` diganti seri Gbr 5.2 (kuartal di luar 2000Q4–2011Q3 tetap data kita, diskalakan
    ke rata-rata dan SD seri pengganti)."""
    g, d, s = digitasi(), d.copy(), slice(*SAMPEL)
    for v in variabel:
        lama = d[v]
        d[v] = ((lama - lama.loc[s].mean()) / lama.loc[s].std() * g[v].std() + g[v].mean())
        d.loc[g.index, v] = g[v]
    return d


def main() -> int:
    out = ROOT / "output" / date.today().isoformat()
    out.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 30)
    dig = digitasi()
    data = {k: muat(k) for k in KREDIT}
    s = slice(*SAMPEL)
    run = {k: (data[k], {}) for k in ("A", "B", "A_qq")}
    for k in ("A", "B"):
        run |= {f"{k}, OLS": (data[k], {"instrumen": "ols"}), f"{k}, semua instrumen": (data[k], {"instrumen": "semua"}),
                f"{k}, tanpa konstanta": (data[k], {"konstanta": False})}
    run |= {"data Gbr 5.2": (dig, {}), "data Gbr 5.2, tanpa konstanta": (dig, {"konstanta": False}), "data Gbr 5.2, OLS": (dig, {"instrumen": "ols"})}
    for v in (["Y"], ["N"], ["YSTAR"], ["D"], ["PC"], ["Y", "N"], ["Y", "N", "PC", "YSTAR", "D"]):      # post hoc
        run[f"B, tukar {'+'.join(v)}"] = (tukar(data["B"], v), {})
    m = {n: bandingkan(estimasi(d, **kw), d["PC"].loc[s].std()) for n, (d, kw) in run.items()}
    r = pd.DataFrame({n: ringkas(x) for n, x in m.items()}).T
    pd.concat([x.assign(run=n) for n, x in m.items()]).to_csv(out / "bab5_koefisien.csv", index=False, float_format="%.5g")
    r.to_csv(out / "bab5_ringkasan.csv", index_label="run", float_format="%.4f")
    dd = data["A"].loc[s].rename(columns={"PC": "PC (A)"}).assign(**{"PC (B)": data["B"].loc[s, "PC"], "PC (A_qq)": data["A_qq"].loc[s, "PC"]})
    q = pd.DataFrame({v: {"SD kita": dd[v].std(), "SD Gbr 5.2": dig[v.split(" ")[0]].std(), "rata-rata kita": dd[v].mean(),
                          "rata-rata Gbr 5.2": dig[v.split(" ")[0]].mean(), "korelasi": dd[v].corr(dig[v.split(" ")[0]])} for v in dd}).T
    q.to_csv(out / "bab5_data.csv", index_label="variabel", float_format="%.5f")
    print("Data kita vs Gbr 5.2 (2000Q4–2011Q3):\n" + q.round(4).to_string())
    print("\nKecocokan dengan pers. (5.14)–(5.22), 47 koefisien:\n" + r.round(3).to_string())
    print(f"\nBacaan kredit yang lebih dekat: {lebih_dekat(r)}. Toleransi {LOLOS:.0%}: "
          + "; ".join(f"{k} {'terpenuhi' if r.at[k, 'dalam_2se'] >= LOLOS else 'TIDAK terpenuhi'}" for k in ("A", "B", "data Gbr 5.2")))
    for n in ("A", "B", "data Gbr 5.2"):
        x = m[n]
        print(f"\n{n}:\n" + x[["persamaan", "regresor", "koef_dis", "t_dis", "koef", "t", "selisih_se", "tanda_sama", "F_tahap1"]].round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
