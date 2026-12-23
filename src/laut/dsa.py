"""Stochastic DSA bagian B: utang/PDB dan bunga/pendapatan pemerintah pusat, uji mundur 2015Q4–2023Q4, fan chart s.d. 2031Q4.

Desain, keputusan pengguna, dan rincian mekanis: docs/metode-fase3.md "Bagian B" (nomor butir di komentar merujuk ke sana).
Mesin = identitas `laut.fiskal.decompose` per kuartal. Titik tengah dari proyeksi resmi; model hanya memberi sebaran.

Pemakaian: PYTHONPATH=src .venv/bin/python -m laut.dsa uji      # uji mundur (tanpa jaringan)
           PYTHONPATH=src .venv/bin/python -m laut.dsa          # uji mundur + fan chart + peluang + kepekaan
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, replace
from datetime import date
from functools import lru_cache

import numpy as np
import pandas as pd

from laut import svar
from laut.build import load_raw
from laut.fiskal import PROCESSED as FISKAL, _sheets, decompose, parse_seki_annual
from laut.profil_utang import PROYEKSI, REFIXING, SERI
from laut.sources import ROOT

N, SEED = 10_000, 20261223
STARTS = [f"{y}Q4" for y in range(2015, 2024)]
HORIZON = (4, 8)
MIN_LOLOS = 11                       # dari 18 pasangan (9 titik awal × 2 horizon), per rasio
AKHIR = "2031Q4"
BLOK = 8                             # kuartal per blok B2 (dua tahun, cara SRDSF; F434)
B2_AWAL, SFA_AWAL = "2010Q1", 2011
COVID_FISKAL = ("2020Q2", "2022Q4")  # F449: pengecualian batas defisit
# Titik loncat 2026Q4 (butir 5). Outlook setahun F262/F094/F095; kurs dan yield pasar 23 Des 2026 (JISDOR; IGSYC PHEI 10 th).
OUTLOOK_2026 = {"rev": 3208.0, "bal": -734.3, "int": 582.2}
PASAR = {"tanggal": "2026-12-23", "yield": 8.12, "kurs": 18442.0}
BUNGA_LN_2026 = 31.5 * 4 / 3         # F009, Jan–Sep disetahunkan
REFIX_2026, REFIX_BATAS = 25.3, (14.9, 28.1)     # % utang total (keputusan pengguna 2)
BUNGA_UU_2027 = 650.31               # F443: cek, bukan masukan
RASIO_PUSAT_GG = 2850.6 / 3237.9     # pendapatan 2024: F430 / F451
DRIVERS = ["gdp", "harga", "kurs", "yield", "pb", "rev"]


# ---------------------------------------------------------------- data


def muat() -> dict:
    """Semua masukan. `t` = tabel kuartalan s.d. 2026Q3: arus, utang, kurs, PDB kuartalan (y, yr), yield 10 th (y10)."""
    t = pd.read_csv(FISKAL)
    t.index = pd.PeriodIndex(t.pop("period"), freq="Q")
    t = t[["rev", "int", "bal", "pb", "debt", "debt_fx", "eop"]]
    y, yr = load_raw("idn_gdp_nom_sa") / 1e12, load_raw("idn_gdp_real_sa") / 1e12
    levels = svar.load_levels()
    t = t.assign(y=y.reindex(t.index), yr=yr.reindex(t.index), y10=levels["SUN10Y"].reindex(t.index), cpi=levels["CPIPI"].reindex(t.index))
    ln: dict[int, float] = {}
    for rows in _sheets("seki_4_2.xls"):
        ln.update(parse_seki_annual(rows, "External Interest"))
    seri = pd.read_csv(SERI, parse_dates=["tanggal"])
    v = seri[seri["valuta"].ne("IDR")]
    kupon = (v["kupon"] * v["posisi_t"] / 100).groupby(pd.PeriodIndex(v["tanggal"], freq="Q")).sum()
    ref = pd.read_csv(REFIXING, index_col="kuartal")["resmi_refix"].dropna()
    ref.index = pd.PeriodIndex(ref.index, freq="Q")
    return {"t": _gdp4(t), "levels": levels, "proyeksi": pd.read_csv(PROYEKSI), "refix": ref, "kupon_valas": kupon,
            "bunga_ln": pd.Series(ln) / 1e3, "y10_panjang": levels["SUN10Y"].dropna()}


def _gdp4(t: pd.DataFrame) -> pd.DataFrame:
    return t.assign(gdp4=t["y"].rolling(4).sum(), rgdp4=t["yr"].rolling(4).sum())


def y10_berjalan(kuartal: str = "2026Q4") -> float:
    """Rata-rata harian yield SUN 10 th (DJPPR) di kuartal yang belum lengkap, s.d. tanggal `PASAR`."""
    d = pd.read_csv(ROOT / "data" / "processed" / "sun_benchmark_harian.csv", parse_dates=["date"])
    d = d[(d["tenor"] == 10) & (d["date"] <= PASAR["tanggal"])]
    return float(d.loc[pd.PeriodIndex(d["date"], freq="Q") == pd.Period(kuartal, "Q"), "yield"].mean())


def titik_loncat(d: dict) -> dict:
    """Tambahkan baris 2026Q4 ke `t` (butir 5): outlook − Jan–Sep, kurs dan yield teramati, PDB dan IHK = rata-rata 4 kuartal."""
    t, q = d["t"], pd.Period("2026Q4", "Q")
    if t.index[-1] != q - 1:
        raise ValueError(f"data berakhir di {t.index[-1]}, bukan 2026Q3; titik loncat harus ditinjau ulang")
    ytd = t.loc["2026Q1":"2026Q3"].sum()
    x = {k: v - ytd[k] for k, v in OUTLOOK_2026.items()}
    x["pb"] = x["bal"] + x["int"]
    x["cpi"] = t["cpi"].iloc[-4:].mean()
    g = (t["yr"].iloc[-1] / t["yr"].iloc[-5]) ** 0.25
    x["yr"] = t["yr"].iloc[-1] * g
    x["y"] = t["y"].iloc[-1] * g * np.exp(x["cpi"] / 400)
    x["eop"], x["y10"] = PASAR["kurs"], y10_berjalan()
    gdp4 = t["y"].iloc[-3:].sum() + x["y"]
    e = x["eop"] / t["eop"].iloc[-1]
    baru = x["int"] - x["pb"] + sfa_rata(t) / 400 * gdp4
    porsi = t["debt_fx"].iloc[-1] / t["debt"].iloc[-1]
    x["debt"], x["debt_fx"] = _langkah_utang(t["debt"].iloc[-1], t["debt_fx"].iloc[-1], e, baru, porsi)
    t = pd.concat([t, pd.DataFrame(x, index=pd.PeriodIndex([q]))])
    y10 = d["y10_panjang"].copy()
    y10.loc[q] = x["y10"]
    return {**d, "t": _gdp4(t), "y10_panjang": y10}


# ---------------------------------------------------------------- titik tengah


def haluskan(akhir2: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Boot–Feibes–Lisman: y kuartalan dengan Σ(Δ²y)² minimum, menyambung `akhir2` = (y₋₁, y₀), jumlah tiap tahun = `target`."""
    H = 4 * len(target)
    L = np.zeros((H, H))
    b = np.zeros(H)
    for i in range(H):
        for lag, w in ((0, 1.0), (1, -2.0), (2, 1.0)):
            if i - lag >= 0:
                L[i, i - lag] += w
            else:
                b[i] -= w * akhir2[i - lag + 2]      # i − lag = −1 → y₀, −2 → y₋₁
    C = np.kron(np.eye(len(target)), np.ones(4))
    K = np.block([[2 * L.T @ L, C.T], [C, np.zeros((len(target),) * 2)]])
    return np.linalg.solve(K, np.concatenate([2 * L.T @ b, target]))[:H]


def jalur_resmi(p: pd.DataFrame, tahun0: int, n_tahun: int) -> pd.DataFrame:
    """Proyeksi resmi per tahun (titik tengah rentang). Titik awal 2026: UU untuk 2027, KEM-PPKF untuk 2028–2029, 2030– = 2029.
    Uji mundur: NK edisi tahun0+1, lalu KEM-PPKF untuk yang tidak dicetak NK."""
    p = p.assign(nilai=(p["min"] + p["maks"]) / 2)
    dok = ["uu26_2026", "kem2027"] if tahun0 == 2026 else [f"nk{tahun0 + 1}", f"kem{tahun0 + 1}"]
    out = {}
    for k in ("pdb_riil", "inflasi", "kurs", "sbn10y", "pendapatan", "primer", "pendapatan_rp", "primer_rp"):
        s = pd.Series(dtype=float)
        for x in dok:
            s = s.combine_first(p[(p["dok"] == x) & (p["variabel"] == k) & (p["tahun"] > tahun0)].set_index("tahun")["nilai"])
        out[k] = s
    j = pd.DataFrame(out).reindex(range(tahun0 + 1, tahun0 + 1 + n_tahun))
    if tahun0 == 2026:
        rp = [c for c in j if c.endswith("_rp")]
        j[j.columns.difference(rp)] = j[j.columns.difference(rp)].ffill()
    return j


def musiman(t: pd.DataFrame) -> pd.DataFrame:
    """Faktor per kuartal (butir 6), lima tahun penuh terakhir tanpa 2020: bunga dan pendapatan multiplikatif, primer aditif."""
    x = pd.DataFrame({"int": t["int"] / t["debt"].shift(1), "rev": t["rev"] / t["y"], "pb": t["pb"] / t["y"]}).dropna()
    x = x[x.index.year != 2020]
    penuh = x.groupby(x.index.year)["rev"].transform("count") == 4
    x = x[penuh]
    x = x[x.index.year.isin(sorted(set(x.index.year))[-5:])]
    rata = x.groupby(x.index.year).transform("mean")
    f = pd.DataFrame({"int": x["int"] / rata["int"], "rev": x["rev"] / rata["rev"], "pb": x["pb"] - rata["pb"]})
    return f.groupby(f.index.quarter).mean()


def sfa_rata(t: pd.DataFrame) -> float:
    """SFA rata-rata, pp PDB per tahun: tahun penuh sejak 2011 tanpa 2020 (butir 7)."""
    r = decompose(t)["residu"]
    a = r.groupby(r.index.year).agg(["sum", "count"])
    return float(a.loc[(a["count"] == 4) & (a.index >= SFA_AWAL) & (a.index != 2020), "sum"].mean())


def aturan_reaksi(t: pd.DataFrame) -> dict:
    """Primer/PDB (4 kuartal) pada utang/PDB setahun sebelumnya dan pertumbuhan riil, tanpa masa pengecualian COVID (butir 10)."""
    import statsmodels.api as sm
    x = pd.DataFrame({"pb": 100 * t["pb"].rolling(4).sum() / t["gdp4"], "d": (100 * t["debt"] / t["gdp4"]).shift(4),
                      "g": 100 * (t["rgdp4"] / t["rgdp4"].shift(4) - 1)}).loc["2011Q1":].dropna()
    k = pd.PeriodIndex(COVID_FISKAL, freq="Q")
    x = x[(x.index < k[0]) | (x.index > k[1])]
    r = sm.OLS(x["pb"], sm.add_constant(x[["d", "g"]])).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
    return {"b": float(r.params["d"]), "se": float(r.bse["d"]), "n": len(x)}


@dataclass(frozen=True)
class Basis:
    """Titik tengah satu titik awal: riwayat empat kuartal terakhir dan jalur H kuartal ke depan."""
    index: pd.PeriodIndex
    lalu: pd.DataFrame          # 4 kuartal terakhir s.d. titik awal: y, rev, int, debt, gdp4
    D: float
    Dv: float
    ir: float                   # bunga efektif blok rupiah dan valas, % per tahun
    iv: float
    kappa: float
    y: np.ndarray               # PDB nominal kuartalan
    e: np.ndarray               # kurs akhir kuartal; e0 = titik awal
    e0: float
    y10: np.ndarray
    rev: np.ndarray             # rasio kuartalan terhadap y, termasuk musiman
    pb: np.ndarray
    s_int: np.ndarray           # faktor musiman bunga
    h: float                    # porsi refixing per kuartal
    sfa: float                  # pp PDB per tahun
    b: float = 0.0              # koefisien aturan reaksi

    def dengan(self, **k) -> "Basis":
        return replace(self, **k)


def _kuartalkan(tahunan: np.ndarray, y: np.ndarray, faktor: np.ndarray, aditif: bool) -> np.ndarray:
    """Rasio tahunan → rasio kuartalan berpola musiman; Σ rasio·y setahun tepat = rasio tahunan × Σ y."""
    r = np.repeat(tahunan, 4)
    yy, f = y.reshape(-1, 4), np.tile(faktor, len(tahunan)).reshape(-1, 4)
    w = (yy * f).sum(1, keepdims=True) / yy.sum(1, keepdims=True)
    return r + (f - w).ravel() if aditif else r * (f / w).ravel()


def susun_basis(d: dict, start: str, akhir: str, versi: str = "resmi", refix: float | None = None,
                jalur: pd.DataFrame | None = None) -> Basis:
    """Titik tengah dari data s.d. `start` saja. `versi` = "resmi" atau "pasar" (yield dan kurs `PASAR` ditahan; hanya 2026).
    `jalur` mengganti `jalur_resmi`; tahun pertama memakai nilai Rp bila ada, selain itu % PDB."""
    q0 = pd.Period(start, "Q")
    t = d["t"].loc[:q0]
    idx = pd.period_range(q0 + 1, akhir, freq="Q")
    n_th = len(idx) // 4
    if q0.quarter != 4 or len(idx) % 4 or t.index[-1] != q0:
        raise ValueError("titik awal dan akhir harus kuartal IV yang ada di data")
    j = jalur_resmi(d["proyeksi"], q0.year, n_th) if jalur is None else jalur
    nyata = t.loc[:"2026Q3"]          # 2026Q4 adalah perkiraan: tidak ikut menaksir musiman dan SFA
    z = t.iloc[-1]
    # PDB riil: jumlah tahunan = pertumbuhan resmi; harga: (1 + inflasi)^(1/4)
    target = t["yr"].iloc[-4:].sum() * np.cumprod(1 + j["pdb_riil"].to_numpy() / 100)
    yr = haluskan(t["yr"].iloc[-2:].to_numpy(), target)
    harga = np.cumprod(np.repeat((1 + j["inflasi"].to_numpy() / 100) ** 0.25, 4))
    y = yr / z["yr"] * z["y"] * harga
    Y = y.reshape(-1, 4).sum(1)
    rasio = {}
    for k, rp in (("pendapatan", "pendapatan_rp"), ("primer", "primer_rp")):
        r = j[k].to_numpy(dtype=float) / 100
        if pd.notna(j[rp].iloc[0]):
            r[0] = j[rp].iloc[0] / 1e3 / Y[0]
        rasio[k] = r
    e = np.repeat(j["kurs"].to_numpy(), 4)
    y10 = np.repeat(j["sbn10y"].to_numpy(), 4) if j["sbn10y"].notna().all() else np.full(len(idx), z["y10"])
    if versi == "pasar":
        e, y10 = np.full(len(idx), PASAR["kurs"]), np.full(len(idx), PASAR["yield"])
    elif versi != "resmi":
        raise ValueError(versi)
    if any(np.isnan(v).any() for v in (y, e, y10, rasio["pendapatan"], rasio["primer"])):
        raise ValueError(f"{start}: proyeksi resmi tidak lengkap\n{j}")
    m = musiman(nyata)
    # bunga efektif per blok (butir 2)
    kuartal_v = max(q for q in d["kupon_valas"].index if q <= q0)
    ln = BUNGA_LN_2026 if q0.year == 2026 else d["bunga_ln"][q0.year]
    iv = 100 * (d["kupon_valas"][kuartal_v] + ln) / t.at[kuartal_v, "debt_fx"]
    lag = t.iloc[-5:-1]
    Dr = lag["debt"] - lag["debt_fx"]
    ir = (100 * t["int"].iloc[-4:].sum() - iv * lag["debt_fx"].mean()) / Dr.mean()
    rho = (REFIX_2026 if q0.year == 2026 else d["refix"][q0]) if refix is None else refix
    h = 1 - (1 - rho / 100) ** 0.25
    masa_lalu = d["y10_panjang"].loc[:q0].to_numpy()[::-1]
    w = (1 - h) ** np.arange(len(masa_lalu))
    kappa = ir - (w @ masa_lalu) / w.sum()
    return Basis(idx, t.iloc[-4:].assign(d=lambda x: x["debt"] / x["gdp4"]), z["debt"], z["debt_fx"], ir, iv, kappa, y, e, z["eop"], y10,
                 _kuartalkan(rasio["pendapatan"], y, m["rev"].to_numpy(), False),
                 _kuartalkan(rasio["primer"], y, m["pb"].to_numpy(), True), np.tile(m["int"].to_numpy(), n_th), h, sfa_rata(nyata))


# ---------------------------------------------------------------- mesin


def _langkah_utang(D, Dv, e_rasio, baru, porsi_v):
    """Identitas butir 1: valuasi kurs atas stok valas awal, lalu pembiayaan baru = bunga − primer + SFA."""
    Dv1 = Dv * e_rasio
    return D + (Dv1 - Dv) + baru, Dv1 + porsi_v * baru


def simulasi(b: Basis, g: dict[str, np.ndarray] | None = None) -> dict[str, np.ndarray]:
    """Jalankan mesin. `g` = simpangan (jalur, H): gdp, harga, kurs dalam log kumulatif; yield pp; pb, rev pp PDB kuartalan.
    Tanpa `g` = titik tengah (satu jalur). Keluaran (jalur, H); d dan int_rev dalam %, memakai jumlah empat kuartal."""
    H = len(b.index)
    if g is None:
        g = {k: np.zeros((1, H)) for k in DRIVERS}
    n = g["gdp"].shape[0]
    y = b.y * np.exp(g["gdp"] + g["harga"])
    e = b.e * np.exp(g["kurs"])
    rev = y * (b.rev + g["rev"] / 100)
    m_r = b.y10 + g["yield"] + b.kappa
    acuan = None if b.b == 0 else simulasi(b.dengan(b=0.0))["d"][0] / 100
    gabung = lambda k, x: np.hstack([np.tile(b.lalu[k].to_numpy(), (n, 1)), x])
    Y = np.lib.stride_tricks.sliding_window_view(gabung("y", y)[:, 1:], 4, axis=1).sum(-1)
    porsi = b.Dv / b.D
    D, Dv, ir, iv, e_lag = np.full(n, b.D), np.full(n, b.Dv), np.full(n, b.ir), np.full(n, b.iv), np.full(n, b.e0)
    out = {k: np.empty((n, H)) for k in ("debt", "debt_fx", "int", "pb", "sfa", "ir")}
    for s in range(H):
        bunga = b.s_int[s] / 400 * (ir * (D - Dv) + iv * Dv)
        rasio_pb = b.pb[s] + g["pb"][:, s] / 100
        if acuan is not None and s >= 4:
            rasio_pb = rasio_pb + b.b * (out["debt"][:, s - 4] / Y[:, s - 4] - acuan[s - 4])
        pb = rasio_pb * y[:, s]
        sfa = b.sfa / 400 * Y[:, s]
        baru = bunga - pb + sfa
        lama_r, lama_v = D - Dv, Dv * e[:, s] / e_lag
        D, Dv = _langkah_utang(D, Dv, e[:, s] / e_lag, baru, porsi)
        tambah = np.maximum(baru, 0)
        campur = lambda i, m, lama, nb: ((1 - b.h) * i * lama + b.h * m * lama + m * nb) / (lama + nb)
        ir = campur(ir, m_r[:, s], lama_r, (1 - porsi) * tambah)
        iv = campur(iv, b.iv, lama_v, porsi * tambah)
        e_lag = e[:, s]
        for k, v in zip(out, (D, Dv, bunga, pb, sfa, ir)):
            out[k][:, s] = v
    jumlah4 = lambda k, x: np.lib.stride_tricks.sliding_window_view(gabung(k, x)[:, 1:], 4, axis=1).sum(-1)
    return {**out, "y": y, "eop": e, "rev": rev, "gdp4": Y, "d": 100 * out["debt"] / Y,
            "int_rev": 100 * jumlah4("int", out["int"]) / jumlah4("rev", rev)}


# ---------------------------------------------------------------- guncangan


def svar_awal(levels: pd.DataFrame, start: str) -> svar.SVARFit:
    """`baseline_2026` dengan data s.d. `start` (butir 9, B1)."""
    q0 = pd.Period(start, "Q")
    end = min(q0, levels.dropna(subset=svar.CH4_VARS).index[-1])
    if q0 == pd.Period("2020Q4", "Q"):
        end = pd.Period("2019Q4", "Q")     # gap COVID harus diapit data
    gap = svar.COVID_GAP if end > pd.Period(svar.COVID_GAP[1], "Q") else None
    dummies = [x for x in svar.BASE_DUMMIES if pd.Period(x[2:], "Q") <= end]
    d = svar.prepare(levels.loc[:end], trend_sample=("2000Q1", str(end)), dummies=dummies, **{**svar.BASELINE_2026, "trend_gap": gap})
    spec = svar.baseline_spec_2026()
    spec = replace(spec, dummies={k: [x for x in v if x in dummies] for k, v in spec.dummies.items()})
    sample = (str(d.index[0] + 2), str(end))
    return svar.fit(d, svar.drop_idle_dummies(spec, d, sample), sample)


def guncangan_b1(f: svar.SVARFit, H: int, n: int = N, seed: int = SEED) -> dict[str, np.ndarray]:
    """Residual struktural diundi per baris (iid), diskalakan √(n/(n−k)), dijalankan lewat dinamika VAR dari simpangan nol."""
    rng = np.random.default_rng(seed)
    eps = f.residuals().loc[f.index, f.variables].to_numpy()
    eps = (eps - eps.mean(0)) * np.array([np.sqrt(f.equations[v].n / (f.equations[v].n - f.equations[v].k)) for v in f.variables])
    inv = np.linalg.inv(f.A0)
    u = eps[rng.integers(0, len(eps), (n, H))] @ inv.T
    B = [inv @ a for a in f.A]
    x = np.zeros((n, H + len(B), len(f.variables)))
    for s in range(H):
        x[:, s + len(B)] = u[:, s] + sum(x[:, s + len(B) - lag] @ B[lag - 1].T for lag in range(1, len(B) + 1))
    x = {v: x[:, len(B):, i] for i, v in enumerate(f.variables)}
    harga = np.cumsum(x["CPIPI"], axis=1) / 400
    nol = np.zeros((n, H))
    return {"gdp": x["RGDPSA"] / 100, "harga": harga, "kurs": harga - x["EXRATE"] / 100, "yield": x["IRATE"], "pb": nol, "rev": nol}


def penggerak(t: pd.DataFrame) -> pd.DataFrame:
    """Enam penggerak historis (B2) dikurangi rata-ratanya; primer dan pendapatan per kuartal musiman."""
    dl = lambda s: np.log(s).diff()
    x = pd.DataFrame({"gdp": dl(t["yr"]), "harga": dl(t["y"] / t["yr"]), "kurs": dl(t["eop"]), "yield": t["y10"],
                      "pb": 100 * t["pb"] / t["y"], "rev": 100 * t["rev"] / t["y"]}).loc[B2_AWAL:]
    if x.isna().any().any():
        raise ValueError("penggerak historis bolong")
    for k in ("pb", "rev"):
        x[k] -= x[k].groupby(x.index.quarter).transform("mean")
    return x - x.mean()


def guncangan_b2(x: pd.DataFrame, H: int, n: int = N, seed: int = SEED) -> dict[str, np.ndarray]:
    """Blok `BLOK` kuartal berurutan diundi dengan pengembalian; semua penggerak dari tanggal yang sama."""
    rng = np.random.default_rng(seed)
    k = -(-H // BLOK)
    awal = rng.integers(0, len(x) - BLOK + 1, (n, k))
    baris = (awal[..., None] + np.arange(BLOK)).reshape(n, -1)[:, :H]
    g = {c: x[c].to_numpy()[baris] for c in DRIVERS}
    for c in ("gdp", "harga", "kurs"):
        g[c] = np.cumsum(g[c], axis=1)
    return g


def guncangan(d: dict, start: str, H: int, set_: str, n: int = N) -> dict[str, np.ndarray]:
    akhir = min(pd.Period(start, "Q"), pd.Period("2026Q3", "Q"))      # 2026Q4 adalah perkiraan, bukan data
    if set_ == "B1":
        return guncangan_b1(svar_awal(d["levels"], start), H, n)
    return guncangan_b2(penggerak(d["t"].loc[:akhir]), H, n)


# ---------------------------------------------------------------- uji mundur


def uji_mundur(d: dict, starts: list[str] = STARTS, n: int = N) -> pd.DataFrame:
    """Realisasi terhadap pita 80% per titik awal × horizon × guncangan × rasio × varian."""
    rows = []
    for start in starts:
        q0 = pd.Period(start, "Q")
        b = susun_basis(d, start, str(q0 + max(HORIZON)))
        react = aturan_reaksi(d["t"].loc[:q0])
        nyata = pd.DataFrame({"d": 100 * d["t"]["debt"] / d["t"]["gdp4"],
                              "int_rev": 100 * d["t"]["int"].rolling(4).sum() / d["t"]["rev"].rolling(4).sum()})
        tengah = simulasi(b)
        for s in ("B1", "B2"):
            g = guncangan(d, start, max(HORIZON), s, n)
            for varian, bb in (("utama", b), ("aturan reaksi", b.dengan(b=react["b"])), ("SFA nol", b.dengan(sfa=0.0))):
                x = simulasi(bb, g)
                for rasio in ("d", "int_rev"):
                    for h in HORIZON:
                        p10, p50, p90 = np.percentile(x[rasio][:, h - 1], [10, 50, 90])
                        a = nyata.at[q0 + h, rasio]
                        rows.append({"awal": start, "h": h, "guncangan": s, "varian": varian, "rasio": rasio, "p10": p10, "p50": p50, "p90": p90,
                                     "titik_tengah": tengah[rasio][0, h - 1], "realisasi": a, "di_dalam": p10 <= a <= p90, "selisih": a - p50,
                                     "b_reaksi": react["b"], "se_b": react["se"], "sfa": b.sfa, "refix": 100 * (1 - (1 - b.h) ** 4)})
    return pd.DataFrame(rows)


def putusan(u: pd.DataFrame) -> pd.DataFrame:
    """Aturan butir 13: guncangan lolos hanya bila kedua rasio ≥ `MIN_LOLOS` dari 18, varian utama."""
    r = u.groupby(["varian", "guncangan", "rasio"]).agg(di_dalam=("di_dalam", "sum"), n=("di_dalam", "size"), bias=("selisih", "mean")).reset_index()
    r["cukup"] = r["di_dalam"] >= MIN_LOLOS
    r["lolos"] = r.groupby(["varian", "guncangan"])["cukup"].transform("all")
    return r


def uji_mesin(d: dict, starts: list[str] = STARTS) -> pd.DataFrame:
    """Diagnostik, ditambahkan SESUDAH hasil uji mundur dan tidak memengaruhi putusan: titik tengah memakai penggerak yang benar-benar
    terjadi. Selisih yang tersisa berasal dari mesin (suku bunga efektif dan SFA rata-rata), bukan dari proyeksi resmi."""
    rows = []
    for start in starts:
        q0 = pd.Period(start, "Q")
        b = susun_basis(d, start, str(q0 + max(HORIZON)))
        n = d["t"].loc[b.index]
        resmi = simulasi(b)
        nyata = simulasi(b.dengan(y=n["y"].to_numpy(), e=n["eop"].to_numpy(), y10=n["y10"].to_numpy(), rev=(n["rev"] / n["y"]).to_numpy(),
                                  pb=(n["pb"] / n["y"]).to_numpy()))
        t = d["t"]
        for h in HORIZON:
            q = q0 + h
            r = {"d": 100 * t.at[q, "debt"] / t.at[q, "gdp4"], "int_rev": 100 * t["int"].loc[q - 3:q].sum() / t["rev"].loc[q - 3:q].sum()}
            th = slice(h - 4, h)
            rows.append({"awal": start, "h": h, **{f"{k}_galat_resmi": r[k] - resmi[k][0, h - 1] for k in r},
                         **{f"{k}_galat_mesin": r[k] - nyata[k][0, h - 1] for k in r},
                         "pendapatan_pp_PDB": 100 * (n["rev"].iloc[th].sum() / n["y"].iloc[th].sum() - resmi["rev"][0, th].sum() / resmi["y"][0, th].sum()),
                         "primer_pp_PDB": 100 * (n["pb"].iloc[th].sum() / n["y"].iloc[th].sum() - resmi["pb"][0, th].sum() / resmi["y"][0, th].sum()),
                         "PDB_nominal_%": 100 * (n["y"].iloc[th].sum() / resmi["y"][0, th].sum() - 1)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- fan chart, peluang, kepekaan


def ringkas(x: dict[str, np.ndarray], idx: pd.PeriodIndex, d0: float) -> dict:
    """Peluang di akhir horizon dan pernah terjadi (butir 11–12), dalam persen."""
    p = lambda m: 100 * float(np.mean(m))
    ir, dd = x["int_rev"], x["d"]
    # d naik selama empat kuartal terakhir di luar efek kurs: Δd − Σ (E/E₋₁ − 1)·Dv₋₁/Y
    kurs = 100 * (x["eop"][:, -4:] / x["eop"][:, -5:-1] - 1) * x["debt_fx"][:, -5:-1] / x["gdp4"][:, -4:]
    return {"P(b/p<15)": p(ir[:, -1] < 15), "P(b/p>20)": p(ir[:, -1] > 20), "P(d>60)": p(dd[:, -1] > 60),
            "P(tidak stabil)": p(dd[:, -1] - dd[:, -5] - kurs.sum(1) > 0), "P(d naik dari awal)": p(dd[:, -1] > d0),
            "pernah b/p<15": p((ir < 15).any(1)), "pernah b/p>20": p((ir > 20).any(1)), "pernah d>60": p((dd > 60).any(1)),
            "median b/p": float(np.median(ir[:, -1])), "median d": float(np.median(dd[:, -1])),
            "p10 b/p": float(np.percentile(ir[:, -1], 10)), "p90 b/p": float(np.percentile(ir[:, -1], 90)),
            "p10 d": float(np.percentile(dd[:, -1], 10)), "p90 d": float(np.percentile(dd[:, -1], 90))}


def jalur_imf(p: pd.DataFrame) -> pd.DataFrame:
    """PDB, deflator, primer, dan pendapatan (× RASIO_PUSAT_GG) dari IMF CR 26/10 (F446); yield dan kurs tetap resmi."""
    i = p[p["dok"] == "imf_cr26010"].pivot(index="tahun", columns="variabel", values="min")
    return jalur_resmi(p, 2026, len(i)).assign(pdb_riil=i["pdb_riil"], inflasi=i["deflator"], primer=i["primer"],
                                               pendapatan=i["pendapatan"] * RASIO_PUSAT_GG, primer_rp=np.nan, pendapatan_rp=np.nan)


def varian(d: dict, versi: str) -> dict[str, Basis]:
    b = susun_basis(d, "2026Q4", AKHIR, versi)
    r = aturan_reaksi(d["t"].loc[:"2026Q3"])
    return {"utama": b, **{f"refixing {x}%": susun_basis(d, "2026Q4", AKHIR, versi, x) for x in REFIX_BATAS},
            "SFA nol": b.dengan(sfa=0.0), "aturan reaksi": b.dengan(b=r["b"]), "jalur IMF": susun_basis(d, "2026Q4", AKHIR, versi, jalur=jalur_imf(d["proyeksi"]))}


def fan_chart(d: dict, n: int = N) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """(persentil kuartalan varian utama, peluang per akhir tahun varian utama, ringkasan semua varian)."""
    H = len(pd.period_range("2027Q1", AKHIR, freq="Q"))
    d0 = 100 * d["t"].at[pd.Period("2026Q4", "Q"), "debt"] / d["t"].at[pd.Period("2026Q4", "Q"), "gdp4"]
    fan, thn, ring = [], [], []
    for s in ("B1", "B2"):
        g = guncangan(d, "2026Q4", H, s, n)
        for versi in ("resmi", "pasar"):
            for nama, b in varian(d, versi).items():
                x, tag = simulasi(b, g), {"guncangan": s, "titik_tengah": versi}
                ring.append({**tag, "varian": nama, **ringkas(x, b.index, d0), "bunga 2027 median": float(np.median(x["int"][:, :4].sum(1)))})
                if nama != "utama":
                    continue
                for rasio in ("d", "int_rev"):
                    q = np.percentile(x[rasio], [5, 10, 25, 50, 75, 90, 95], axis=0)
                    fan.append(pd.DataFrame(q.T, columns=["p05", "p10", "p25", "p50", "p75", "p90", "p95"])
                               .assign(kuartal=b.index.astype(str), rasio=rasio, deterministik=simulasi(b)[rasio][0], **tag))
                for i, q in enumerate(b.index):
                    if q.quarter == 4:
                        ir, dd = x["int_rev"][:, i], x["d"][:, i]
                        thn.append({**tag, "tahun": q.year, "P(b/p<15)": 100 * np.mean(ir < 15), "P(b/p>20)": 100 * np.mean(ir > 20),
                                    "P(d>60)": 100 * np.mean(dd > 60)})
    return pd.concat(fan, ignore_index=True), pd.DataFrame(thn), pd.DataFrame(ring)


# ---------------------------------------------------------------- laporan


def gambar(fan: pd.DataFrame, t: pd.DataFrame, status: dict[str, bool], path) -> None:
    from laut.plotstyle import COLORS, INK, MUTED, SURFACE, plt, save, style
    fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.6), facecolor=SURFACE, sharex=True, sharey="row")
    hist = pd.DataFrame({"d": 100 * t["debt"] / t["gdp4"], "int_rev": 100 * t["int"].rolling(4).sum() / t["rev"].rolling(4).sum()}).loc["2015Q1":]
    q0, hist = hist.iloc[-1], hist.iloc[:-1]      # 2026Q4 = perkiraan: titik terbuka, pangkal pita
    judul = {"d": "Debt / GDP (%)", "int_rev": "Interest / revenue (%)"}
    for i, rasio in enumerate(judul):
        for j, s in enumerate(("B1", "B2")):
            ax = axes[i, j]
            style(ax)
            f = fan[(fan.rasio == rasio) & (fan.guncangan == s)]
            m = f[f.titik_tengah == "resmi"]
            pangkal = lambda v: np.r_[q0[rasio], v]
            x = pd.PeriodIndex(["2026Q4", *m.kuartal], freq="Q").to_timestamp()
            for lo, hi, a in (("p05", "p95", 0.15), ("p10", "p90", 0.22), ("p25", "p75", 0.32)):
                ax.fill_between(x, pangkal(m[lo]), pangkal(m[hi]), color=COLORS[0], alpha=a, lw=0)
            ax.plot(x, pangkal(m.p50), color=COLORS[0], lw=2, label="Median, official yield and rupiah")
            k = f[f.titik_tengah == "pasar"]
            ax.plot(x, pangkal(k.p50), color=COLORS[1], lw=1.8, ls="--", label="Median, market levels of 23 Dec 2026 held")
            ax.plot(hist.index.to_timestamp(), hist[rasio], color=INK, lw=1.6)
            ax.plot(x[0], q0[rasio], "o", mfc=SURFACE, mec=INK, ms=4.5, zorder=5, label="2026Q4 nowcast", ls="none")
            for v in ((60,) if rasio == "d" else (15, 20)):
                ax.axhline(v, color=MUTED, lw=0.8, ls=":")
            if i == 0:
                nama = {"B1": "SVAR residuals (B1)", "B2": "Historical two-year blocks (B2)"}[s]
                ax.set_title(nama + ("" if status[s] else "\nIllustrative: failed the backtest"), fontsize=9.5, color=INK, loc="left")
            if j == 0:
                ax.set_ylabel(judul[rasio], fontsize=8.5, color=MUTED)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), frameon=False, fontsize=8, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.03))
    save(fig, path, "Bands: 50, 80 and 90 per cent of 10,000 paths, official yield and rupiah assumptions. Central government. "
                    "Sources: Ministry of Finance, BI, IMF; own calculations.", (0, 0.07, 1, 1))


def main() -> int:
    if sys.argv[1:] not in ([], ["uji"]):
        raise SystemExit(__doc__)
    out = ROOT / "output" / date.today().isoformat()
    out.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 210)
    pd.set_option("display.max_columns", 40)
    d = muat()
    u = uji_mundur(d)
    p = putusan(u)
    u.to_csv(out / "dsa_uji_mundur.csv", index=False, float_format="%.4f")
    p.to_csv(out / "dsa_uji_mundur_putusan.csv", index=False, float_format="%.4f")
    print("Uji mundur, varian utama:\n" + u[u.varian == "utama"].drop(columns=["varian", "b_reaksi", "se_b"]).round(2).to_string(index=False))
    print("\nPutusan (≥11 dari 18 di kedua rasio):\n" + p.round(2).to_string(index=False))
    m = uji_mesin(d)
    m.to_csv(out / "dsa_uji_mesin.csv", index=False, float_format="%.4f")
    print("\nDiagnostik (sesudah hasil, bukan bagian aturan): galat titik tengah dengan proyeksi resmi vs penggerak nyata\n" + m.round(2).to_string(index=False))
    print("rata-rata absolut:\n" + m.drop(columns=["awal"]).abs().groupby("h").mean().round(2).to_string())
    if sys.argv[1:] == ["uji"]:
        return 0
    status = p[p.varian == "utama"].groupby("guncangan")["lolos"].all().to_dict()
    d = titik_loncat(d)
    fan, thn, ring = fan_chart(d)
    for nama, x in (("fanchart", fan), ("peluang", thn), ("ringkasan", ring)):
        x.to_csv(out / f"dsa_{nama}.csv", index=False, float_format="%.4f")
    gambar(fan, d["t"], status, out / "dsa_fanchart.png")
    print("\nTitik loncat:\n" + d["t"].tail(2).round(2).T.to_string())
    print("\nRingkasan 2031Q4 (%):\n" + ring.round(1).to_string(index=False))
    print("\nPer akhir tahun, varian utama (%):\n" + thn.round(1).to_string(index=False))
    print("\nStatus uji mundur:", {k: "lolos" if v else "GAGAL: ilustrasi, peluang tidak untuk paper" for k, v in status.items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
