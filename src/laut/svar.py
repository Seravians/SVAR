"""SVAR Bab 4 (Zulfadin 2015, §4.3): OLS per persamaan dengan restriksi nol Tabel 4.1/4.2.

Bentuk struktural: A0·yₜ = c + A1·yₜ₋₁ + A2·yₜ₋₂ + D·dₜ + εₜ. Restriksi kontemporer disertasi membuat A0 segitiga
bawah (diagonal 1) menurut urutan CH4_VARS, sehingga OLS per persamaan konsisten dan εₜ = residu tiap persamaan
(diasumsikan ortogonal). Bentuk tereduksi: Bₗ = A0⁻¹Aₗ, Ψ₀ = I, Ψₛ = Σₗ BₗΨₛ₋ₗ. IRF terhadap shock struktural 1 SD:
Θₛ = Ψₛ·A0⁻¹·diag(σ), σ = SEE persamaan (koreksi derajat bebas, seperti RATS).

Dekomposisi historis (§4.4.6, pers. 4.14): yₜ − ŷₜ|t₀ = Σₖ Σₛ₌₀^{t−t₀} Ψₛ A0⁻¹ eₖ εₖ,ₜ₋ₛ, dengan ŷₜ|t₀ = simulasi
deterministik (konstanta + dummy) dari dua observasi sebelum sampel. Ringkasan disertasi = korelasi antara galat
prakiraan dan akumulasi kontribusi tiap shock; di sini juga dilaporkan pangsa kovarians (jumlahnya 1).

Varian: `wgdp="volume"` (komposit indeks volume, baseline ekstensi) atau `"rupiah"` (PDB mitra dikonversi ke rupiah
dengan kurs berjalan, seperti disertasi §3.5; lihat docs/data.md deviasi #2).

Pemakaian: PYTHONPATH=src .venv/bin/python -m laut.svar  → output/YYYY-MM-DD/svar_*
"""
from __future__ import annotations

import re
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field, replace
from datetime import date
from functools import partial

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.diagnostic import breaks_cusumolsresid
from statsmodels.stats.multitest import multipletests

from laut.build import CH4_VARS, PROC, REPL_FILE, ROOT, TREND_METHODS, detrend

TARGET = ROOT / "docs" / "target-replikasi"
OUT = ROOT / "output" / date.today().isoformat()
TREND_VARS = ["WRGDPSA", "COMM", "TT", "REXPORT", "RGNESA", "RGDPSA", "EXRATE"]
COMM_PARTS = ("OIL", "NONFUEL", "COAL")   # pecahan COMM (`split_comm`): di-de-tren seperti COMM bila masuk lewat `extra`
EQUITY_VARS = ("EQ_REL", "EQ_REL_XT")     # q = IHSG relatif terhadap sebaya (`equity_runs`): di-de-tren lewat `extra`
FISCAL_VARS = ("FIS", "FIS_TAX", "FIS_Q")  # beban bunga pemerintah (`fiscal_runs`): di-de-tren lewat `extra`
SAMPLE = ("2000Q4", "2011Q3")        # sampel estimasi efektif Lampiran 4.1 (n = 44)
TREND_SAMPLE = ("2000Q1", "2011Q3")  # de-tren linear pada seluruh data disertasi
DUMMIES = ["D_2005Q4", "D_2008Q4"]

# Tabel 4.1 (kontemporer) dan 4.2 (lag 1–2, selain lag sendiri); diverifikasi terhadap Lampiran 4.1
KONTEMPORER = {
    "WRGDPSA": [], "COMM": ["WRGDPSA"], "FEDFUNDS": [], "TT": ["WRGDPSA", "COMM"], "REXPORT": ["WRGDPSA", "TT"],
    "RGNESA": ["TT"], "RGDPSA": ["WRGDPSA", "COMM", "TT", "REXPORT", "RGNESA"], "CPIPI": ["TT", "RGNESA"],
    "IRATE": ["RGNESA", "CPIPI"], "EXRATE": [v for v in CH4_VARS if v not in ("REXPORT", "EXRATE")],
}
LAG = {
    "WRGDPSA": [], "COMM": ["WRGDPSA"], "FEDFUNDS": ["COMM"], "TT": ["WRGDPSA", "COMM"],
    "REXPORT": ["WRGDPSA", "COMM", "TT"], "RGNESA": ["TT", "RGDPSA", "CPIPI", "IRATE", "EXRATE"],
    "RGDPSA": ["WRGDPSA", "COMM", "TT", "REXPORT", "RGNESA", "CPIPI", "IRATE", "EXRATE"],
    "CPIPI": ["TT", "RGNESA", "EXRATE"], "IRATE": ["RGNESA", "CPIPI", "EXRATE"],
    "EXRATE": [v for v in CH4_VARS if v not in ("REXPORT", "EXRATE")],
}
DUMMY = {"COMM": ["D_2008Q4"], "CPIPI": ["D_2005Q4"]}


@dataclass(frozen=True)
class Spec:
    """Regresor tiap persamaan: kontemporer (lag 0), daftar (variabel, lag), dan dummy. Konstanta selalu ada."""
    name: str
    contemp: dict[str, list[str]]
    lags: dict[str, list[tuple[str, int]]]
    dummies: dict[str, list[str]] = field(default_factory=dict)
    p: int = 2
    variables: tuple[str, ...] = tuple(CH4_VARS)   # urutan rekursif; lebih dari CH4_VARS lewat `with_risk`

    def regressors(self, eq: str) -> list[tuple[str, int]]:
        lags = sorted(self.lags[eq], key=lambda r: (r[1], self.variables.index(r[0])))
        return [("const", 0)] + [(v, 0) for v in self.contemp[eq]] + lags + [(d, 0) for d in self.dummies.get(eq, [])]

    def check_recursive(self, variables: list[str]) -> None:
        pos = {v: i for i, v in enumerate(variables)}
        for eq, regs in self.contemp.items():
            bad = [v for v in regs if pos[v] >= pos[eq]]
            if bad:
                raise ValueError(f"{self.name}: {eq} ← {bad} tidak rekursif; OLS per persamaan tidak konsisten")


def baseline_spec(p: int = 2) -> Spec:
    """Identifikasi disertasi (Tabel 4.1/4.2 + lag sendiri + dummy per persamaan)."""
    lags = {eq: [(v, lag) for v in [eq] + LAG[eq] for lag in range(1, p + 1)] for eq in CH4_VARS}
    return Spec("baseline", KONTEMPORER, lags, DUMMY, p)


# Tabel 4.4 (kontemporer) dan 4.5 (lag; `*` = lag 1–2 → (1, 2), `**` = lag 1 → (1,), `***` = lag 2 → (2,)) disertasi
TABEL44 = {
    "WRGDPSA": [], "COMM": ["WRGDPSA"], "FEDFUNDS": ["COMM"], "TT": ["COMM"], "REXPORT": ["COMM"],
    "RGNESA": ["FEDFUNDS", "TT"], "RGDPSA": ["REXPORT"], "CPIPI": ["WRGDPSA", "COMM", "FEDFUNDS", "TT", "RGNESA"],
    "IRATE": ["FEDFUNDS", "TT", "RGNESA", "CPIPI"], "EXRATE": ["WRGDPSA", "REXPORT", "CPIPI"],
}
TABEL45 = {
    "WRGDPSA": {}, "COMM": {"WRGDPSA": (2,)}, "FEDFUNDS": {"COMM": (1,)}, "TT": {"COMM": (1,)}, "REXPORT": {},
    "RGNESA": {"WRGDPSA": (1,), "COMM": (1, 2), "FEDFUNDS": (1,), "REXPORT": (1, 2), "RGDPSA": (2,), "CPIPI": (2,),
               "EXRATE": (1,)},
    "RGDPSA": {"WRGDPSA": (2,), "COMM": (2,), "REXPORT": (2,), "CPIPI": (1,)},
    "CPIPI": {"WRGDPSA": (2,), "FEDFUNDS": (1,), "TT": (1,), "REXPORT": (2,), "RGDPSA": (1, 2), "EXRATE": (1, 2)},
    "IRATE": {"WRGDPSA": (1,), "FEDFUNDS": (1,), "TT": (1,), "CPIPI": (1, 2), "EXRATE": (1,)},
    "EXRATE": {"WRGDPSA": (2,), "COMM": (2,), "TT": (1,), "REXPORT": (1,), "RGDPSA": (2,), "CPIPI": (2,), "IRATE": (2,)},
}


def exclusion_spec(p: int = 2) -> Spec:
    """Over-identified berdasarkan uji eksklusi (§4.4.5 no. 2, Tabel 4.4/4.5) + lag sendiri + dummy."""
    lags = {eq: [(eq, lag) for lag in range(1, p + 1)] + [(v, lag) for v, ls in TABEL45[eq].items() for lag in ls]
            for eq in CH4_VARS}
    return Spec("eksklusi", TABEL44, lags, DUMMY, p)


COVID = ["D_2020Q2", "D_2020Q3"]


def extended_spec(p: int = 2, covid: bool = True) -> Spec:
    """Baseline untuk sampel diperpanjang: + dummy kenaikan BBM Jun 2013 di CPIPI (alasan sama dengan 2005Q4) dan dummy
    impuls COVID 2020Q2–Q3 di semua persamaan. Dipilih dari residu baku |z| > 3 run tanpa dummy tambahan (2026-10-23)."""
    base = baseline_spec(p)
    dummies = {eq: base.dummies.get(eq, []) + (["D_2013Q3"] if eq == "CPIPI" else []) + (COVID if covid else [])
               for eq in CH4_VARS}
    return Spec("diperpanjang", base.contemp, base.lags, dummies, p)


def with_exog(spec: Spec, extra: dict[str, list[str]], name: str | None = None) -> Spec:
    """`spec` + regresor eksogen per persamaan. Masuk lewat kanal dummy, jadi deterministik di IRF/HD/bootstrap."""
    dummies = {eq: spec.dummies.get(eq, []) + extra.get(eq, []) for eq in spec.variables}
    return Spec(name or spec.name, spec.contemp, spec.lags, dummies, spec.p, spec.variables)


def recursive_spec(p: int = 2) -> Spec:
    """Just-identified (§4.4.5 no. 1): Cholesky menurut urutan CH4_VARS, semua lag di semua persamaan."""
    contemp = {eq: CH4_VARS[:i] for i, eq in enumerate(CH4_VARS)}
    lags = {eq: [(v, lag) for v in CH4_VARS for lag in range(1, p + 1)] for eq in CH4_VARS}
    return Spec("rekursif", contemp, lags, DUMMY, p)


# ---------------------------------------------------------------- data


def load_replication_levels() -> pd.DataFrame:
    """Data beku (vintage Oktober 2026) untuk semua perbandingan dengan disertasi. Ekstensi 2026 memakai `load_levels`."""
    return load_levels(REPL_FILE)


def load_levels(file: str = "ch4_levels.csv") -> pd.DataFrame:
    df = pd.read_csv(PROC / file)
    df.index = pd.PeriodIndex(df.pop("period"), freq="Q")
    return df


RATES = {"sbi": "IRATE_SBI", "policy": "IRATE", "adj": "IRATE_ADJ"}
# Jendela D_2008Q4 di persamaan COMM. Teks disertasi (hlm. 88): impuls 2008Q4. Output RATS Lampiran 4.1 tidak cocok dengan
# impuls mana pun (SE 7,65 < SEE 8,96, padahal SE impuls ≥ SEE), jadi DUMCOMM meliputi ≥2 kuartal; 2008Q1–Q2 adalah
# jendela 2 kuartal terdekat dengan output RATS (lihat dumcomm_sensitivity). Pengodean aslinya tidak teridentifikasi.
DUMCOMM_TEKS = ("2008Q4", "2008Q4")
DUMCOMM_RATS = ("2008Q1", "2008Q2")


def prepare(levels: pd.DataFrame, wgdp: str = "volume", rate: str = "sbi",
            trend_sample: tuple[str, str] = TREND_SAMPLE, dummies: list[str] = DUMMIES, trend: str = "linear",
            comm_dummy: tuple[str, str] = DUMCOMM_TEKS, trend_gap: tuple[str, str] | None = None,
            extra: tuple[str, ...] = ()) -> pd.DataFrame:
    """Variabel model: 100·log de-tren pada `trend_sample` (TREND_VARS), level untuk suku bunga & inflasi.

    `rate`: `sbi` (SBI 1 bulan, replikasi), `policy` (SBI → BI rate → BI-7DRR, patahan level Agu 2016), `adj` (setara
    BI-7DRR, lihat build.py). `trend`: metode `laut.build.detrend`; untuk `hamilton` baris awal tanpa siklus dibuang.
    Patahan tren (`kinked`) dicatat di `.attrs["kink"]`. `trend_gap`: kuartal yang tidak ikut menaksir tren (`detrend`).
    `dummies`: kolom yang sudah ada di `levels` (mis. D_BI7DRR, CPI_TARGET), nama `D_YYYYQq` → dummy impuls kuartal itu
    (kecuali D_2008Q4 yang bernilai 1 pada jendela `comm_dummy`), atau `S_YYYYQq` → dummy level (1 sejak kuartal itu).
    `extra`: variabel endogen tambahan dari `levels` apa adanya (tanpa de-tren), mis. RISK_VARS untuk `with_risk`,
    kecuali COMM_PARTS (`split_comm`), EQUITY_VARS (`equity_runs`), dan FISCAL_VARS (`fiscal_runs`) yang di-de-tren
    seperti variabel bertren lain.
    """
    src = levels.copy()
    if wgdp == "rupiah":
        src["WRGDPSA"] = src["WRGDPSA_IDR"]
    elif wgdp != "volume":
        raise ValueError(f"wgdp tidak dikenal: {wgdp}")
    if rate not in RATES:
        raise ValueError(f"rate tidak dikenal: {rate}")
    src["IRATE"] = src[RATES[rate]]
    lo, hi = trend_sample
    trended = TREND_VARS + [v for v in extra if v in COMM_PARTS + EQUITY_VARS + FISCAL_VARS]
    cycles = {v: detrend(src[v], trend_sample, trend, trend_gap) for v in trended}
    model_vars = CH4_VARS + list(extra)
    out = pd.DataFrame({v: cycles[v] if v in cycles else src[v].loc[lo:hi] for v in model_vars})
    out = out.loc[max(c.index[0] for c in cycles.values()):]
    if trend == "kinked":
        out.attrs["kink"] = {v: c.attrs["kink"] for v, c in cycles.items()}
    for d in dummies:
        if d == "D_2008Q4":
            out[d] = ((out.index >= pd.Period(comm_dummy[0], "Q")) & (out.index <= pd.Period(comm_dummy[1], "Q"))).astype(int)
        elif d in src:
            out[d] = src[d].loc[lo:hi]
        elif re.fullmatch(r"D_\d{4}Q[1-4]", d):
            out[d] = (out.index == pd.Period(d[2:], "Q")).astype(int)
        elif re.fullmatch(r"S_\d{4}Q[1-4]", d):
            out[d] = (out.index >= pd.Period(d[2:], "Q")).astype(int)
        else:
            raise ValueError(f"dummy tidak dikenal: {d}")
    if out[model_vars].isna().any().any():
        raise ValueError(f"data kosong di {trend_sample}: {out[model_vars].isna().sum()[lambda s: s > 0].to_dict()}")
    return out


# ---------------------------------------------------------------- estimasi


@dataclass
class Equation:
    eq: str
    coef: pd.Series            # indeks MultiIndex (regresor, lag)
    se: pd.Series
    resid: pd.Series
    n: int
    k: int
    mean_dep: float
    sd_dep: float

    @property
    def ssr(self) -> float:
        return float((self.resid ** 2).sum())

    @property
    def see(self) -> float:
        return float(np.sqrt(self.ssr / (self.n - self.k)))

    @property
    def dw(self) -> float:
        e = self.resid.to_numpy()
        return float((np.diff(e) ** 2).sum() / (e ** 2).sum())

    def table(self) -> pd.DataFrame:
        t = self.coef / self.se
        p = 2 * stats.t.sf(np.abs(t), self.n - self.k)
        df = pd.DataFrame({"koef": self.coef, "se": self.se, "t": t, "p": p})
        df.index.names = ["regresor", "lag"]
        return df.reset_index().assign(persamaan=self.eq)


@dataclass
class SVARFit:
    spec: Spec
    variables: list[str]
    data: pd.DataFrame
    sample: tuple[str, str]
    equations: dict[str, Equation]
    A0: np.ndarray             # A0·yₜ = c + Σ Aₗ yₜ₋ₗ + D dₜ + εₜ
    A: list[np.ndarray]        # [A1, …, Ap]
    c: np.ndarray
    D: np.ndarray              # (n_var, n_dummy), kolom menurut dummy_names
    sigma: np.ndarray          # SD shock struktural = SEE
    dummy_names: list[str]

    @property
    def index(self) -> pd.PeriodIndex:
        return self.data.loc[self.sample[0]:self.sample[1]].index

    def coef_table(self) -> pd.DataFrame:
        cols = ["persamaan", "regresor", "lag", "koef", "se", "t", "p"]
        return pd.concat([e.table() for e in self.equations.values()], ignore_index=True)[cols]

    def stat_table(self) -> pd.DataFrame:
        return pd.DataFrame([{"persamaan": e.eq, "n": e.n, "k": e.k, "mean_dep": e.mean_dep, "sd_dep": e.sd_dep,
                              "see": e.see, "ssr": e.ssr, "dw": e.dw} for e in self.equations.values()])

    def residuals(self) -> pd.DataFrame:
        return pd.DataFrame({v: self.equations[v].resid for v in self.variables})


def _design(data: pd.DataFrame, regs: list[tuple[str, int]], idx: pd.PeriodIndex) -> pd.DataFrame:
    cols = {}
    for v, lag in regs:
        cols[(v, lag)] = 1.0 if v == "const" else data[v].shift(lag).loc[idx]
    X = pd.DataFrame(cols, index=idx)
    if X.isna().any().any():
        raise ValueError("lag melewati awal data; mundurkan awal data atau majukan awal sampel")
    return X


def fit(data: pd.DataFrame, spec: Spec | None = None, sample: tuple[str, str] = SAMPLE) -> SVARFit:
    spec = spec or baseline_spec()
    variables = list(spec.variables)
    spec.check_recursive(variables)
    idx = data.loc[sample[0]:sample[1]].index
    n = len(variables)
    A0, A = np.eye(n), [np.zeros((n, n)) for _ in range(spec.p)]
    dummy_names = sorted({d for ds in spec.dummies.values() for d in ds})
    c, D, sigma = np.zeros(n), np.zeros((n, len(dummy_names))), np.zeros(n)
    eqs = {}
    for i, eq in enumerate(variables):
        regs = spec.regressors(eq)
        X, y = _design(data, regs, idx), data[eq].loc[idx]
        beta, *_ = np.linalg.lstsq(X.to_numpy(), y.to_numpy(), rcond=None)
        resid = y - X.to_numpy() @ beta
        nobs, k = X.shape
        s2 = (resid ** 2).sum() / (nobs - k)
        se = np.sqrt(s2 * np.diag(np.linalg.inv(X.T.to_numpy() @ X.to_numpy())))
        mi = pd.MultiIndex.from_tuples(regs, names=["regresor", "lag"])
        eqs[eq] = Equation(eq, pd.Series(beta, mi), pd.Series(se, mi), resid, nobs, k,
                           float(y.mean()), float(y.std(ddof=1)))
        for (v, lag), b in zip(regs, beta):
            if v == "const":
                c[i] = b
            elif v in dummy_names:
                D[i, dummy_names.index(v)] = b
            elif lag == 0:
                A0[i, variables.index(v)] = -b
            else:
                A[lag - 1][i, variables.index(v)] = b
        sigma[i] = eqs[eq].see
    return SVARFit(spec, variables, data, sample, eqs, A0, A, c, D, sigma, dummy_names)


# ---------------------------------------------------------------- IRF & dekomposisi historis


def ma_coefficients(f: SVARFit, horizon: int) -> np.ndarray:
    """Ψₛ bentuk tereduksi, s = 0..horizon; bentuk (horizon+1, n, n)."""
    inv = np.linalg.inv(f.A0)
    B = [inv @ a for a in f.A]
    n = len(f.variables)
    psi = np.zeros((horizon + 1, n, n))
    psi[0] = np.eye(n)
    for s in range(1, horizon + 1):
        psi[s] = sum(B[lag - 1] @ psi[s - lag] for lag in range(1, len(B) + 1) if s - lag >= 0)
    return psi


def irf(f: SVARFit, horizon: int = 24) -> np.ndarray:
    """Respons terhadap shock struktural 1 SD: Θ[s, respons, shock]."""
    return ma_coefficients(f, horizon) @ np.linalg.inv(f.A0) @ np.diag(f.sigma)


def irf_frame(f: SVARFit, horizon: int = 24) -> pd.DataFrame:
    th = irf(f, horizon)
    s, r, k = np.meshgrid(range(horizon + 1), range(len(f.variables)), range(len(f.variables)), indexing="ij")
    return pd.DataFrame({"h": s.ravel(), "shock": np.array(f.variables)[k.ravel()],
                         "respons": np.array(f.variables)[r.ravel()], "nilai": th.ravel()})


def _window(f: SVARFit, start: str | None) -> pd.PeriodIndex:
    return f.index if start is None else f.index[f.index >= pd.Period(start, "Q")]


def deterministic_path(f: SVARFit, start: str | None = None) -> pd.DataFrame:
    """ŷₜ|t₀: simulasi tanpa shock (konstanta + dummy) dari p observasi aktual sebelum `start` (default: awal sampel)."""
    inv = np.linalg.inv(f.A0)
    full = f.data[f.variables]
    idx = _window(f, start)
    first = full.index.get_loc(idx[0])
    hist = [full.iloc[first - lag].to_numpy() for lag in range(1, f.spec.p + 1)]  # yₜ₋₁, yₜ₋₂
    out = []
    for t in idx:
        d = f.data.loc[t, f.dummy_names].to_numpy(dtype=float)
        y = inv @ (f.c + sum(a @ h for a, h in zip(f.A, hist)) + f.D @ d)
        out.append(y)
        hist = [y] + hist[:-1]
    return pd.DataFrame(out, index=idx, columns=f.variables)


def historical_decomposition(f: SVARFit, start: str | None = None) -> tuple[pd.DataFrame, np.ndarray]:
    """(galat prakiraan yₜ − ŷₜ|t₀, kontribusi[t, respons, shock]) untuk t ≥ `start`; jumlah kontribusi = galat.

    `start` = None: basis awal sampel (disertasi). `start` = "2024Q1": basis 2023Q4, hanya shock sejak 2024Q1 dihitung."""
    idx = _window(f, start)
    T = len(idx)
    theta = ma_coefficients(f, T - 1) @ np.linalg.inv(f.A0)
    eps = f.residuals().loc[idx].to_numpy()
    contrib = np.zeros((T, len(f.variables), len(f.variables)))
    for t in range(T):
        for s in range(t + 1):
            contrib[t] += theta[s] * eps[t - s]          # kolom k dikali εₖ,ₜ₋ₛ
    gap = f.data.loc[idx, f.variables] - deterministic_path(f, start)
    return gap, contrib


def hd_summary(f: SVARFit) -> pd.DataFrame:
    """Per (respons, shock): korelasi galat–kontribusi (ukuran disertasi) dan pangsa kovarians Σcₖ·g / Σg²."""
    gap, contrib = historical_decomposition(f)
    rows = []
    for i, r in enumerate(f.variables):
        g = gap[r].to_numpy()
        for k, s in enumerate(f.variables):
            ck = contrib[:, i, k]
            rows.append({"respons": r, "shock": s, "korelasi": float(np.corrcoef(g, ck)[0, 1]),
                         "pangsa_kov": float(ck @ g / (g @ g))})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- perbandingan dengan Lampiran 4.1


def load_target() -> tuple[pd.DataFrame, pd.DataFrame]:
    return (pd.read_csv(TARGET / "bab4_lampiran41_koefisien.csv"),
            pd.read_csv(TARGET / "bab4_lampiran41_statistik.csv"))


def compare_coefficients(f: SVARFit) -> pd.DataFrame:
    tk, _ = load_target()
    ours = f.coef_table()
    m = tk.merge(ours, on=["persamaan", "regresor", "lag"], how="outer", suffixes=("_dis", "_kita"), indicator=True)
    if (m["_merge"] != "both").any():
        raise ValueError(f"regresor tidak sama dengan Lampiran 4.1:\n{m[m['_merge'] != 'both']}")
    m = m.drop(columns="_merge")
    m["selisih_se"] = (m["koef_kita"] - m["koef_dis"]) / m["se_dis"]    # selisih dalam satuan SE disertasi
    m["tanda_sama"] = np.sign(m["koef_kita"]) == np.sign(m["koef_dis"])
    m["signif_sama"] = (m["p_kita"] < 0.05) == (m["p_dis"] < 0.05)
    return m


def compare_statistics(f: SVARFit) -> pd.DataFrame:
    _, ts = load_target()
    m = ts.merge(f.stat_table(), on="persamaan", suffixes=("_dis", "_kita"))
    m["rasio_see"] = m["see_kita"] / m["see_dis"]
    return m


def summarize(cmp: pd.DataFrame) -> pd.DataFrame:
    """Ringkasan per persamaan (tanpa konstanta & dummy): korelasi koefisien, tanda sama, |selisih| ≤ 2 SE."""
    c = cmp[(cmp.regresor != "const") & ~cmp.regresor.isin(DUMMIES)]
    rows = []
    for eq, g in list(c.groupby("persamaan", sort=False)) + [("SEMUA", c)]:
        rows.append({"persamaan": eq, "n_koef": len(g),
                     "korelasi": np.corrcoef(g.koef_dis, g.koef_kita)[0, 1] if len(g) > 2 else np.nan,
                     "tanda_sama": g.tanda_sama.mean(), "dalam_2se": (g.selisih_se.abs() <= 2).mean(),
                     "signif_sama": g.signif_sama.mean(), "median_abs_selisih_se": g.selisih_se.abs().median()})
    return pd.DataFrame(rows)


DUMCOMM_WINDOWS = {"teks: impuls 2008Q4": DUMCOMM_TEKS, "RATS-proksi 2008Q1–Q2": DUMCOMM_RATS,
                   "2008Q2–Q3": ("2008Q2", "2008Q3"), "2008Q1–Q3": ("2008Q1", "2008Q3")}
HD_KEYS = [("RGDPSA", "WRGDPSA"), ("RGDPSA", "REXPORT"), ("RGDPSA", "COMM"), ("IRATE", "COMM"), ("IRATE", "CPIPI")]


def dumcomm_sensitivity(levels: pd.DataFrame) -> pd.DataFrame:
    """Jendela D_2008Q4 (varian rupiah) vs Lampiran 4.1: koefisien dummy, rasio SE/SEE (impuls ⇒ ≥ 1), dan korelasi HD."""
    tk, ts = load_target()
    comm = tk[tk.persamaan == "COMM"].set_index("regresor")
    dis = comm.loc["D_2008Q4"]
    see_dis = ts.set_index("persamaan").loc["COMM", "see"]
    rows = [{"jendela": "disertasi (Lampiran 4.1)", "koef": dis.koef, "t": dis.t, "se_per_see": dis.se / see_dis,
             "see_COMM": see_dis, "const_COMM": comm.loc["const", "koef"],
             **{f"hd_{r}←{s}": v for (r, s), v in zip(HD_KEYS, [0.735, 0.584, 0.313, 0.840, 0.840])}}]
    for name, window in DUMCOMM_WINDOWS.items():
        f = fit(prepare(levels, wgdp="rupiah", comm_dummy=window))
        e = f.equations["COMM"]
        b, se = e.coef[("D_2008Q4", 0)], e.se[("D_2008Q4", 0)]
        hd = hd_summary(f).set_index(["respons", "shock"])["korelasi"]
        rows.append({"jendela": name, "koef": b, "t": b / se, "se_per_see": se / e.see, "see_COMM": e.see,
                     "const_COMM": e.coef[("const", 0)],
                     "dalam_2se": summarize(compare_coefficients(f)).set_index("persamaan").loc["SEMUA", "dalam_2se"],
                     **{f"hd_{r}←{s}": hd[(r, s)] for r, s in HD_KEYS}})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- suite identifikasi (§4.4.5)

SPECS = {"baseline": baseline_spec, "eksklusi": exclusion_spec, "rekursif": recursive_spec}
# (shock, respons, horizon); horizon None = nilai dengan |respons| terbesar di h ≤ 8 (tanda dominan). Di identifikasi
# eksklusi, shock IRATE hanya menjalar lewat lag 2 di persamaan EXRATE, jadi nilai di h tetap bisa nol secara mekanis.
PEAK_H = 8
INDICATORS = [("WRGDPSA", "REXPORT", None), ("COMM", "TT", 0), ("COMM", "REXPORT", None),
              ("IRATE", "RGNESA", None), ("IRATE", "RGDPSA", None), ("IRATE", "CPIPI", None), ("IRATE", "EXRATE", None)]
# Tanda yang dilaporkan disertasi (§4.4.3–4.4.5, Lampiran 4.3); rekursif tidak dibahas di teks
DIS_SIGNS = {
    "baseline": {("WRGDPSA", "REXPORT"): 1, ("COMM", "TT"): 1, ("COMM", "REXPORT"): 1, ("IRATE", "RGNESA"): -1,
                 ("IRATE", "RGDPSA"): 1, ("IRATE", "CPIPI"): 1, ("IRATE", "EXRATE"): 1},
    "eksklusi": {("WRGDPSA", "REXPORT"): -1, ("COMM", "TT"): 1, ("COMM", "REXPORT"): 1, ("IRATE", "RGNESA"): 1,
                 ("IRATE", "RGDPSA"): -1, ("IRATE", "CPIPI"): 1},
}


def indicator_values(f: SVARFit, indicators: list[tuple] | None = None) -> dict[tuple[str, str], float]:
    th, v = irf(f, PEAK_H), f.variables
    out = {}
    for shock, resp, h in indicators or INDICATORS:
        path = th[:, v.index(resp), v.index(shock)]
        out[(shock, resp)] = float(path[h] if h is not None else path[np.abs(path).argmax()])
    return out


def identification_suite(levels: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(indikator IRF per identifikasi × varian, uji LR over-identifikasi model-A).

    Model-A (lag tak terestriksi, A0 dengan ML): Tabel 4.6 dan pola kontemporer baseline sebagai pembanding."""
    amodels = {"tabel46-ML": TABEL46, "baseline-ML": KONTEMPORER}
    rows, tests, fits = [], [], {}
    for var_name, kw in VARIANTS.items():
        d = prepare(levels, **kw)
        for spec_name, make in SPECS.items():
            fits[(spec_name, var_name)] = fit(d, make())
        for name, contemp in amodels.items():
            m = fit_amodel(d, contemp)
            fits[(name, var_name)] = m.fit
            tests.append({"model": name, "varian": var_name, "loglik": m.loglik, "lr": m.lr, "df": m.df,
                          "p": m.p_value, "titik_awal_sepakat": m.starts_agree})
    for (spec_name, var_name), f in fits.items():
        vals = indicator_values(f)
        for (shock, resp, h) in INDICATORS:
            dis = DIS_SIGNS.get(spec_name, {}).get((shock, resp))
            x = vals[(shock, resp)]
            rows.append({"identifikasi": spec_name, "varian": var_name, "shock": shock, "respons": resp,
                         "horizon": f"puncak h≤{PEAK_H}" if h is None else h, "nilai": x, "tanda_disertasi": dis,
                         "tanda_sama": None if dis is None else bool(np.sign(x) == dis)})
    return pd.DataFrame(rows), pd.DataFrame(tests)


# ---------------------------------------------------------------- model-A non-rekursif (Tabel 4.6)

# Tabel 4.6 (kontemporer termodifikasi). COMM↔FEDFUNDS dan IRATE↔EXRATE simultan, jadi OLS per persamaan tidak konsisten.
# Bintang di diagonal RGNESA dianggap salah ketik (diagonal selalu 1).
TABEL46 = {
    "WRGDPSA": [], "COMM": ["WRGDPSA", "FEDFUNDS"], "FEDFUNDS": ["COMM"], "TT": ["COMM"], "REXPORT": ["WRGDPSA", "COMM"],
    "RGNESA": ["FEDFUNDS", "TT"], "RGDPSA": ["WRGDPSA", "TT", "REXPORT"],
    "CPIPI": ["FEDFUNDS", "TT", "RGNESA", "RGDPSA"], "IRATE": ["FEDFUNDS", "TT", "RGNESA", "RGDPSA", "CPIPI", "EXRATE"],
    "EXRATE": [v for v in CH4_VARS if v != "EXRATE"],
}


@dataclass
class AModel:
    fit: SVARFit               # A0, A = A0·Bₗ, c, D, sigma → irf()/indicator_values() berlaku
    loglik: float
    lr: float                  # LR uji over-identifikasi terhadap model just-identified
    df: int
    p_value: float
    starts_agree: bool         # semua titik awal konvergen ke log-likelihood yang sama (indikasi identifikasi lokal)


def fit_amodel(data: pd.DataFrame, contemp: dict[str, list[str]], sample: tuple[str, str] = SAMPLE, p: int = 2,
               dummies: list[str] = DUMMIES, starts: int = 5, seed: int = 0) -> AModel:
    """Bentuk tereduksi VAR(p) tak terestriksi (konstanta + semua dummy di semua persamaan), lalu A0 dengan ML
    (A0·uₜ = εₜ, Σε diagonal; σ dikonsentrasikan: σᵢ² = (A0 S A0′)ᵢᵢ). Prosedur standar model-A (RATS CVMODEL)."""
    from scipy.optimize import minimize

    variables, n = CH4_VARS, len(CH4_VARS)
    full = {eq: [(v, lag) for v in variables for lag in range(1, p + 1)] for eq in variables}
    rf = fit(data, Spec("bentuk-tereduksi", {eq: [] for eq in variables}, full, {eq: dummies for eq in variables}, p),
             sample)
    U = rf.residuals().loc[rf.index].to_numpy()
    T = len(U)
    S = U.T @ U / T
    free = [(i, variables.index(v)) for i, eq in enumerate(variables) for v in contemp[eq]]

    def a0(theta):
        A0 = np.eye(n)
        for (i, j), b in zip(free, theta):
            A0[i, j] = b
        return A0

    def negll(theta):
        A0 = a0(theta)
        sign, logdet = np.linalg.slogdet(A0)
        if sign == 0:
            return 1e10
        return 0.5 * T * (np.log(np.diag(A0 @ S @ A0.T)).sum() - 2 * logdet)

    rng = np.random.default_rng(seed)
    results = [minimize(negll, x0, method="BFGS") for x0 in [np.zeros(len(free))] +
               [rng.normal(0, 0.5, len(free)) for _ in range(starts - 1)]]
    best = min(results, key=lambda r: r.fun)
    A0 = a0(best.x)
    sigma = np.sqrt(np.diag(A0 @ S @ A0.T))
    const = 0.5 * T * n * (1 + np.log(2 * np.pi))
    ll = -best.fun - const
    ll_just = -0.5 * T * np.linalg.slogdet(S)[1] - const
    df = n * (n - 1) // 2 - len(free)
    lr = 2 * (ll_just - ll)
    spec = Spec("tabel46", contemp, full, {eq: dummies for eq in variables}, p)
    f = SVARFit(spec, variables, data, sample, rf.equations, A0, [A0 @ np.linalg.inv(rf.A0) @ a for a in rf.A],
                A0 @ rf.c, A0 @ rf.D, sigma, rf.dummy_names)
    agree = all(abs(r.fun - best.fun) < 1e-4 * abs(best.fun) for r in results)
    return AModel(f, ll, lr, df, float(stats.chi2.sf(lr, df)) if df > 0 else np.nan, agree)


# ---------------------------------------------------------------- bootstrap IRF


def _refit_arrays(f: SVARFit, y: np.ndarray, x_dum: np.ndarray) -> SVARFit:
    """Estimasi ulang spesifikasi `f` pada data simulasi `y` (p + T baris): OLS yang sama dengan `fit`, tanpa pandas dan tanpa statistik."""
    p, n, T = f.spec.p, len(f.variables), len(y) - f.spec.p
    A0, A, c, D, sigma = np.eye(n), [np.zeros((n, n)) for _ in range(p)], np.zeros(n), np.zeros_like(f.D), np.zeros(n)
    kol, dum = {v: i for i, v in enumerate(f.variables)}, {d: i for i, d in enumerate(f.dummy_names)}
    for i, eq in enumerate(f.variables):
        regs = f.spec.regressors(eq)
        X = np.empty((T, len(regs)))
        for m, (v, lag) in enumerate(regs):
            X[:, m] = 1.0 if v == "const" else x_dum[:, dum[v]] if v in dum else y[p - lag:p - lag + T, kol[v]]
        beta, *_ = np.linalg.lstsq(X, y[p:, i], rcond=None)
        e = y[p:, i] - X @ beta
        sigma[i] = np.sqrt(e @ e / (T - len(regs)))
        for (v, lag), b in zip(regs, beta):
            if v == "const":
                c[i] = b
            elif v in dum:
                D[i, dum[v]] = b
            elif lag == 0:
                A0[i, kol[v]] = -b
            else:
                A[lag - 1][i, kol[v]] = b
    return replace(f, A0=A0, A=A, c=c, D=D, sigma=sigma)


def _sample_arrays(f: SVARFit) -> tuple[np.ndarray, np.ndarray]:
    """(y termasuk p observasi awal, dummy) pada sampel estimasi."""
    rows = f.data.index.get_loc(pd.Period(f.sample[0], "Q"))
    span = f.data.index[rows - f.spec.p:rows + len(f.index)]
    return f.data.loc[span, f.variables].to_numpy(), f.data.loc[f.index, f.dummy_names].to_numpy(dtype=float)


def _residual_arrays(f: SVARFit, y: np.ndarray, x_dum: np.ndarray) -> np.ndarray:
    p, T = f.spec.p, len(y) - f.spec.p
    return y[p:] @ f.A0.T - sum(y[p - lag:p - lag + T] @ f.A[lag - 1].T for lag in range(1, p + 1)) - f.c - x_dum @ f.D.T


def _bootstrap_paths(f: SVARFit, eps: np.ndarray, init: np.ndarray, x_dum: np.ndarray, reps: int, seed: int) -> np.ndarray:
    """Data bootstrap (reps, p + T, n): baris residu (semua persamaan) diundi bersama, jalur dibangun rekursif dengan koefisien struktural `f`."""
    p, T = f.spec.p, len(x_dum)
    inv = np.linalg.inv(f.A0)
    Bt = [(inv @ a).T for a in f.A]
    eps = (eps - eps.mean(axis=0)) @ inv.T
    u = (f.c + x_dum @ f.D.T) @ inv.T + eps[np.random.default_rng(seed).integers(0, T, (reps, T))]
    y = np.concatenate([np.broadcast_to(init, (reps, *init.shape)), np.zeros_like(u)], axis=1)
    for t in range(T):
        y[:, p + t] = u[:, t] + sum(y[:, p + t - lag] @ Bt[lag - 1] for lag in range(1, p + 1))
    return y


def _shift_slopes(f: SVARFit, bias: tuple[np.ndarray, list[np.ndarray]], y: np.ndarray, x_dum: np.ndarray) -> SVARFit:
    """Kurangi bias dari A0 dan A. Koreksi diperkecil bertahap 0,01 sampai modulus < 1; tidak ada koreksi bila modulus awal ≥ 1 (Kilian 1998).
    Konstanta, dummy, dan σ dihitung ulang dari residunya, jadi rata-rata residu tetap nol dan restriksi nol tetap berlaku."""
    if companion_max_modulus(f) >= 1:
        return f
    for d in np.arange(100, -1, -1) / 100:
        g = replace(f, A0=f.A0 - d * bias[0], A=[a - d * b for a, b in zip(f.A, bias[1])])
        if companion_max_modulus(g) < 1:
            break
    c, D, sigma = np.zeros_like(f.c), np.zeros_like(f.D), np.zeros_like(f.sigma)
    e = _residual_arrays(replace(g, c=c, D=D), y, x_dum)
    for i, eq in enumerate(f.variables):
        ds = [f.dummy_names.index(d) for d in f.spec.dummies.get(eq, [])]
        X = np.column_stack([np.ones(len(e)), x_dum[:, ds]])
        b, *_ = np.linalg.lstsq(X, e[:, i], rcond=None)
        c[i], D[i, ds] = b[0], b[1:]
        r = e[:, i] - X @ b
        sigma[i] = np.sqrt(r @ r / (len(e) - len(f.spec.regressors(eq))))
    return replace(g, c=c, D=D, sigma=sigma)


def bootstrap_bias(f: SVARFit, reps: int = 500, seed: int = 20261023, y: np.ndarray | None = None) -> tuple[np.ndarray, list[np.ndarray]]:
    """Bias koefisien struktural menurut bootstrap: rata-rata (A0*, A*) − (A0, A). `y` = data bila bukan `f.data` (simulasi)."""
    y0, x_dum = _sample_arrays(f)
    y = y0 if y is None else y
    s0, s = np.zeros_like(f.A0), [np.zeros_like(a) for a in f.A]
    for z in _bootstrap_paths(f, _residual_arrays(f, y, x_dum), y[:f.spec.p], x_dum, reps, seed):
        g = _refit_arrays(f, z, x_dum)
        s0 += g.A0 / reps
        s = [a + b / reps for a, b in zip(s, g.A)]
    return s0 - f.A0, [a - b for a, b in zip(s, f.A)]


def bias_corrected(f: SVARFit, reps: int = 500, seed: int = 20261023) -> SVARFit:
    """`f` dengan koefisien terkoreksi bias. Hanya A0, A, c, D, dan σ yang berubah; `equations` tetap hasil OLS."""
    return _shift_slopes(f, bootstrap_bias(f, reps, seed), *_sample_arrays(f))


def bootstrap_fits(f: SVARFit, reps: int = 500, seed: int = 20261023, koreksi: bool = False, y: np.ndarray | None = None) -> Iterator[SVARFit]:
    """Bootstrap residu: baris residu (semua persamaan) diundi bersama, data dibangkitkan ulang secara rekursif dari
    p observasi sebelum sampel dengan koefisien struktural hasil estimasi, lalu diestimasi ulang. Menghasilkan `reps` estimasi ulang.
    `koreksi=True`: bootstrap-after-bootstrap Kilian (1998). Bias ditaksir dari `reps` undian pertama; data dibangkitkan dari koefisien
    terkoreksi, dan tiap estimasi ulang dikoreksi dengan bias yang sama."""
    y0, x_dum = _sample_arrays(f)
    y = y0 if y is None else y
    bias = bootstrap_bias(f, reps, seed, y) if koreksi else None
    g = _shift_slopes(f, bias, y, x_dum) if koreksi else f
    for z in _bootstrap_paths(g, _residual_arrays(g, y, x_dum), y[:f.spec.p], x_dum, reps, seed + koreksi):
        r = _refit_arrays(f, z, x_dum)
        yield _shift_slopes(r, bias, z, x_dum) if koreksi else r


def bootstrap_irf(f: SVARFit, reps: int = 500, horizon: int = 24, seed: int = 20261023, koreksi: bool = False, y: np.ndarray | None = None) -> np.ndarray:
    """IRF tiap ulangan `bootstrap_fits` → (reps, h+1, n, n). Bawaan tanpa koreksi; skenario dan paper memakai `koreksi=True` (keputusan
    pengguna 2026-12-24)."""
    return np.stack([irf(r, horizon) for r in bootstrap_fits(f, reps, seed, koreksi, y)])


def irf_bands(f: SVARFit, reps: int = 500, horizon: int = 24) -> pd.DataFrame:
    """IRF titik + persentil bootstrap 5/16/84/95."""
    df = irf_frame(f, horizon)
    q = np.percentile(bootstrap_irf(f, reps, horizon), [5, 16, 84, 95], axis=0)
    for name, arr in zip(["p05", "p16", "p84", "p95"], q):
        df[name] = arr.ravel()
    return df


# ---------------------------------------------------------------- perpanjangan sampel (pendahuluan Fase 3)

# Akhir sampel diperpanjang; 2026Q2 → 2026Q3 pada 2026-12-22. Aturan a priori kanal energi/premi/ekuitas ditulis untuk
# jendela 2024Q1–2026Q2 (metode-fase3.md); `end="2026Q2"` mereproduksi jendela itu.
BRIDGE_END, BRIDGE_HD_START = "2026Q3", "2024Q1"              # HD berbasis 2023Q4: hanya shock sejak 2024Q1
EXT_DUMMIES = ["D_2005Q4", "D_2008Q4", "D_2013Q3"] + COVID
# nama → (varian PDB dunia, sampel). De-tren pada 2000Q1–akhir sampel; IRATE = SBI s.d. 2005Q2, lalu BI rate/BI-7DRR.
EXTENSIONS = {
    "replikasi rupiah 2000Q4–2011Q3": ("rupiah", SAMPLE),
    "volume 2000Q4–2019Q4": ("volume", ("2000Q4", "2019Q4")),
    f"volume 2000Q4–{BRIDGE_END}": ("volume", ("2000Q4", BRIDGE_END)),
    f"rupiah 2000Q4–{BRIDGE_END}": ("rupiah", ("2000Q4", BRIDGE_END)),
}


def companion_max_modulus(f: SVARFit) -> float:
    """Modulus akar terbesar matriks pendamping bentuk tereduksi (< 1 = stabil)."""
    inv, n, p = np.linalg.inv(f.A0), len(f.variables), f.spec.p
    C = np.zeros((n * p, n * p))
    C[:n] = np.hstack([inv @ a for a in f.A])
    C[n:, :-n] = np.eye(n * (p - 1))
    return float(np.abs(np.linalg.eigvals(C)).max())


def extension_runs(levels: pd.DataFrame, repl: pd.DataFrame) -> pd.DataFrame:
    """Kolom replikasi dari data beku `repl`, kolom sampel diperpanjang dari `levels`."""
    rows = {}
    for name, (wgdp, sample) in EXTENSIONS.items():
        if sample == SAMPLE:
            f = fit(prepare(repl, wgdp=wgdp))
        else:
            covid = sample[1] >= "2020Q3"
            d = prepare(levels, wgdp=wgdp, rate="policy", trend_sample=("2000Q1", sample[1]), dummies=EXT_DUMMIES)
            f = fit(d, extended_spec(covid=covid), sample)
        vals = {f"{s}→{r}": v for (s, r), v in indicator_values(f).items()}
        z = (f.residuals() / f.sigma).abs()
        rows[name] = {**vals, "n": len(f.index), "maks_modulus": companion_max_modulus(f), "maks_abs_z": z.max().max()}
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- jembatan ke Fase 3: de-tren × seri suku bunga

EXTERNAL = ["WRGDPSA", "COMM", "FEDFUNDS", "TT", "REXPORT"]   # blok luar negeri (block exogeneity)
BRIDGE_RESPONSES = ["RGDPSA", "EXRATE", "CPIPI", "IRATE"]


def bridge_runs(levels: pd.DataFrame, end: str = BRIDGE_END, hd_start: str = BRIDGE_HD_START,
                trends: tuple[str, ...] = TREND_METHODS, rates: tuple[str, ...] = ("policy", "adj")
                ) -> tuple[pd.DataFrame, dict]:
    """SVAR diperpanjang (WRGDP volume, `extended_spec`) untuk tiap metode de-tren × seri suku bunga.

    Kolom: stabilitas, siklus akhir (RGDPSA/EXRATE di `end`), pangsa kovarians HD eksternal untuk PDB atas seluruh sampel
    (ukuran yang memberi "97% eksternal" pada run awal), HD berbasis dekat (shock sejak `hd_start`: kontribusi eksternal
    vs domestik di `end`), dan indikator IRF. Kembalian kedua: patahan tren `kinked` per variabel."""
    rows, kinks = [], {}
    for trend in trends:
        for rate in rates:
            d = prepare(levels, rate=rate, trend_sample=("2000Q1", end), dummies=EXT_DUMMIES, trend=trend)
            start = max(pd.Period("2000Q4", "Q"), d.index[0] + 2)
            f = fit(d, extended_spec(), (str(start), end))
            if trend == "kinked":
                kinks = d.attrs["kink"]
            rows.append({"de_tren": trend, "suku_bunga": rate, "awal": str(start), **_bridge_row(f, d, end, hd_start)})
    return pd.DataFrame(rows), kinks


def _bridge_row(f: SVARFit, d: pd.DataFrame, end: str, hd_start: str) -> dict:
    """Ringkasan satu run diperpanjang: stabilitas, siklus akhir, HD penuh & basis dekat, indikator IRF."""
    ext = [CH4_VARS.index(v) for v in EXTERNAL]
    dom = [i for i in range(len(CH4_VARS)) if i not in ext]
    hd = hd_summary(f)
    g = hd[(hd.respons == "RGDPSA")].set_index("shock")
    row = {"n": len(f.index),
           "maks_modulus": companion_max_modulus(f), "maks_abs_z": (f.residuals() / f.sigma).abs().max().max(),
           "siklus_RGDPSA_akhir": d.loc[end, "RGDPSA"], "siklus_EXRATE_akhir": d.loc[end, "EXRATE"],
           "pangsa_ekst_PDB_penuh": g.loc[EXTERNAL, "pangsa_kov"].sum(),
           "korelasi_PDB←WRGDP_penuh": g.loc["WRGDPSA", "korelasi"]}
    gap, contrib = historical_decomposition(f, hd_start)
    for r in BRIDGE_RESPONSES:
        i = CH4_VARS.index(r)
        row[f"{r}_galat"] = gap[r].iloc[-1]
        row[f"{r}_ekst"] = contrib[-1, i, ext].sum()
        row[f"{r}_dom"] = contrib[-1, i, dom].sum()      # termasuk shock sendiri (kolom berikut)
        row[f"{r}_sendiri"] = contrib[-1, i, i]
    row.update({f"{s}→{r}": v for (s, r), v in indicator_values(f).items()})
    return row


# Kuartal COVID yang tidak ikut menaksir tren (`detrend(gap=...)`). Ditetapkan a priori = tahun pandemi 2020 (China jatuh
# 2020Q1, mitra lain dan Indonesia 2020Q2–Q4), bukan dipilih dari hasil; kepekaan di `covid_runs`.
COVID_GAP = ("2020Q1", "2020Q4")
# Baseline Fase 3 (dipilih 2026-10-23 dari bridge_runs): satu-satunya kombinasi yang memberi tanda transmisi moneter
# sesuai teori untuk keempat indikator, tanpa artefak tren linear dan tanpa patahan level suku bunga Agu 2016.
# Sejak 2026-10-25 dengan gap COVID: tanpa gap, filter Hamilton menggemakan 2020Q2 ke 2022Q2 (residu PDB z = 5,2).
BASELINE_2026 = dict(wgdp="volume", rate="adj", trend="hamilton", trend_gap=COVID_GAP)
# Sejak 2026-10-26: dummy level inflasi sejak 2015Q4 di persamaan CPIPI. Tanggal = estimasi QLR (sup-F 14,9–18,0 di 3
# de-tren, > nilai kritis 1%); sasaran inflasi BI tidak menggantikannya di de-tren Hamilton (lihat `inflation_runs`).
INFL_SHIFT = "S_2015Q4"
BASELINE_EXOG = {"CPIPI": [INFL_SHIFT]}
BASE_DUMMIES = EXT_DUMMIES + [INFL_SHIFT]


def baseline_spec_2026(covid: bool = True) -> Spec:
    return with_exog(extended_spec(covid=covid), BASELINE_EXOG, "baseline 2026")


def baseline_2026(levels: pd.DataFrame, end: str = BRIDGE_END) -> SVARFit:
    d = prepare(levels, trend_sample=("2000Q1", end), dummies=BASE_DUMMIES, **BASELINE_2026)
    return fit(d, baseline_spec_2026(), (str(d.index[0] + 2), end))


def indicator_bands(f: SVARFit, reps: int = 500, indicators: list[tuple] | None = None,
                    boot: np.ndarray | None = None) -> pd.DataFrame:
    """Indikator IRF (bawaan INDICATORS) dengan persentil bootstrap 5/16/84/95 pada horizon titik estimasi. `boot` =
    keluaran `bootstrap_irf(f, reps, PEAK_H)` yang sudah dihitung."""
    boot = bootstrap_irf(f, reps, PEAK_H) if boot is None else boot
    th, v = irf(f, PEAK_H), f.variables
    rows = []
    for shock, resp, h in indicators or INDICATORS:
        path = th[:, v.index(resp), v.index(shock)]
        hh = h if h is not None else int(np.abs(path).argmax())
        q = np.percentile(boot[:, hh, v.index(resp), v.index(shock)], [5, 16, 84, 95])
        rows.append({"shock": shock, "respons": resp, "h": hh, "nilai": path[hh],
                     **dict(zip(["p05", "p16", "p84", "p95"], q))})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- uji stabilitas (Fase 3)

# tanggal = kuartal pertama rezim baru. 2026Q3 (Gubernur BI 2/9, Menkeu 14/9) masuk sampel sejak 2026-12-22 tetapi belum
# diuji sebagai patahan; 2026Q1 menguji apakah semester I-2026 (outlook negatif Moody's Feb & Fitch Mar) masih cocok.
BREAKS = {"2005Q3": "SBI → BI rate (Jul 2005)", "2016Q3": "BI rate → BI-7DRR (Agu 2016)",
          "2020Q1": "COVID-19 (rezim pasca-2020)", "2026Q1": "semester I-2026"}
STAB_TRENDS = ("hamilton", "hp", "kinked")   # baseline + dua pembanding kekokohan (metode-fase3.md)
# nama → (akhir sampel, dummy COVID). De-tren selalu s.d. BRIDGE_END; sampel pra-COVID memisahkan patahan 2016Q3 dari COVID.
STAB_SAMPLES = {"penuh": (BRIDGE_END, True), "pra-COVID": ("2019Q4", False)}
MIN_DF = 5                                   # derajat bebas sisa minimum agar uji F dilaporkan
BLOCKS = {"eksternal": EXTERNAL, "domestik": [v for v in CH4_VARS if v not in EXTERNAL], "semua": CH4_VARS}


def nested_f(y: np.ndarray, X_r: np.ndarray, X_u: np.ndarray) -> dict:
    """Uji F restriksi linear, X_r bersarang di X_u. q dan df2 dihitung dari rank, jadi kolom redundan tidak dihitung."""
    out = {}
    for name, X in (("r", X_r), ("u", X_u)):
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        e = y - X @ beta
        out[f"ssr_{name}"], out[f"k_{name}"] = float(e @ e), int(np.linalg.matrix_rank(X))
    q, df2 = out["k_u"] - out["k_r"], len(y) - out["k_u"]
    F = (out["ssr_r"] - out["ssr_u"]) / q / (out["ssr_u"] / df2) if q > 0 and df2 > 0 else np.nan
    return {**out, "F": F, "q": q, "df2": df2, "p": float(stats.f.sf(F, q, df2)) if np.isfinite(F) else np.nan}


def chow_tests(f: SVARFit, date: str) -> pd.DataFrame:
    """Uji Chow per persamaan untuk patahan di awal kuartal `date`, dengan regresor yang sama seperti estimasi.

    - `chow_*`: patahan penuh (semua koefisien, termasuk konstanta, berubah sejak `date`) lewat interaksi regresor dengan
      indikator rezim. Dummy impuls yang hanya ada di satu rezim tidak menambah rank. Dilaporkan hanya bila kedua
      subsampel menyisakan ≥ MIN_DF derajat bebas.
    - `pred_*`: uji prediktif Chow untuk subsampel yang lebih pendek, versi dummy Salkever (1976): satu dummy per observasi
      subsampel pendek. Tetap berlaku bila subsampel itu lebih pendek dari jumlah regresor (2005Q3, 2026Q1).
    `lr_*` = df2·log(SSR_r/SSR_u) per persamaan (koreksi derajat bebas Sims 1980), bahan uji LR sistem.
    `rasio_sd` = SD residu model penuh pasca/pra. Uji F mengasumsikan varians sama antarrezim, jadi rasio jauh dari 1
    (mis. COVID di rezim pasca) membuat penolakan bisa berasal dari varians, bukan koefisien.
    """
    idx = f.index
    post = np.asarray(idx >= pd.Period(date, "Q"))
    short = post if post.sum() <= (~post).sum() else ~post
    rows = []
    for eq in f.variables:
        X = _design(f.data, f.spec.regressors(eq), idx).to_numpy()
        y = f.data[eq].loc[idx].to_numpy()
        e = f.equations[eq].resid.to_numpy()
        row = {"patahan": date, "persamaan": eq, "n_pra": int((~post).sum()), "n_pasca": int(post.sum()),
               "sisi_pendek": "pasca" if short is post else "pra", "rasio_sd": e[post].std() / e[~post].std()}
        tests = {"pred": nested_f(y, X, np.hstack([X, np.eye(len(y))[:, short]]))}
        if all(m.sum() - np.linalg.matrix_rank(X[m]) >= MIN_DF for m in (post, ~post)):
            tests["chow"] = nested_f(y, X, np.hstack([X, X * post[:, None]]))
        for name, t in tests.items():
            if t["df2"] >= MIN_DF:
                row.update({f"{name}_F": t["F"], f"{name}_q": t["q"], f"{name}_df2": t["df2"], f"{name}_p": t["p"],
                            f"{name}_lr": t["df2"] * np.log(t["ssr_r"] / t["ssr_u"])})
        rows.append(row)
    return pd.DataFrame(rows)


def cusum_tests(f: SVARFit) -> pd.DataFrame:
    """OLS-CUSUM (Ploberger & Krämer 1992) per persamaan: patahan pada tanggal tak diketahui; berlaku dengan lag variabel
    terikat. Kuartal dengan |CUSUM| maksimum dilaporkan sebagai indikasi lokasi, bukan estimasi tanggal patahan."""
    rows = []
    for eq, e in f.equations.items():
        r = e.resid.to_numpy()
        sup_b, p, _ = breaks_cusumolsresid(r, ddof=e.k)
        path = np.cumsum(r) / (np.sqrt(r @ r / (e.n - e.k)) * np.sqrt(e.n))
        rows.append({"persamaan": eq, "cusum_sup": sup_b, "cusum_p": p, "kuartal_maks": str(e.resid.index[np.abs(path).argmax()])})
    return pd.DataFrame(rows)


def stability_tests(levels: pd.DataFrame, trends: tuple[str, ...] = STAB_TRENDS, base: dict | None = None
                    ) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Uji stabilitas baseline 2026 (`extended_spec`; `base` = argumen `prepare`, bawaan BASELINE_2026) untuk tiap metode
    de-tren × sampel (STAB_SAMPLES). Semua mulai di awal sampel baseline (2003Q2) agar hanya de-tren/akhir sampel yang
    berbeda. Patahan yang menyisakan < 2 observasi pasca di sampel itu dilewati.

    Kembalian: (1) uji Chow per persamaan × patahan, dengan p Holm per patahan dan jenis uji atas 10 persamaan;
    (2) uji LR sistem per blok (eksternal = plasebo untuk patahan kebijakan domestik; struktur rekursif dengan shock
    ortogonal membuat log-likelihood sistem = jumlah per persamaan); (3) OLS-CUSUM per persamaan."""
    base = base or BASELINE_2026
    start = baseline_2026(levels).sample[0]
    per_eq, system, cusum = [], [], []
    for trend in trends:
        d = prepare(levels, trend_sample=("2000Q1", BRIDGE_END), dummies=BASE_DUMMIES, **{**base, "trend": trend})
        for sample, (end, covid) in STAB_SAMPLES.items():
            f = fit(d, baseline_spec_2026(covid=covid), (start, end))
            tag = {"de_tren": trend, "sampel": sample}
            for date in [b for b in BREAKS if pd.Period(b, "Q") < pd.Period(end, "Q")]:
                t = chow_tests(f, date).assign(**tag)
                for kind in ("chow", "pred"):
                    if f"{kind}_p" not in t:
                        continue
                    ok = t[f"{kind}_p"].notna()
                    if ok.any():
                        t.loc[ok, f"{kind}_p_holm"] = multipletests(t.loc[ok, f"{kind}_p"], method="holm")[1]
                    for block, eqs in BLOCKS.items():
                        b = t[t.persamaan.isin(eqs)]
                        if b[f"{kind}_lr"].notna().all():
                            lr, dof = b[f"{kind}_lr"].sum(), int(b[f"{kind}_q"].sum())
                            system.append({**tag, "patahan": date, "uji": kind, "blok": block, "LR": lr, "df": dof,
                                           "p": float(stats.chi2.sf(lr, dof))})
                per_eq.append(t)
            cusum.append(cusum_tests(f).assign(**tag))
    return pd.concat(per_eq, ignore_index=True), pd.DataFrame(system), pd.concat(cusum, ignore_index=True)


# ---------------------------------------------------------------- penanganan COVID di de-tren (Fase 3)

# Pembanding baseline (COVID_GAP): tanpa gap (baseline s.d. 2026-10-24) dan dua gap lain sebagai uji kepekaan.
COVID_GAPS = {"tanpa gap": None, "gap 2020Q1–Q4": COVID_GAP, "gap 2020Q2–Q4": ("2020Q2", "2020Q4"),
              "gap 2020Q1–2021Q1": ("2020Q1", "2021Q1")}
ECHO = ("2022Q1", "2023Q1")       # gema filter Hamilton (h = 8) dari kuartal COVID
COVID_STAB = [("2016Q3", "pred"), ("2020Q1", "pred")]   # Chow penuh 2020Q1 tidak tersedia untuk PDB (df pasca < 5)


def covid_runs(levels: pd.DataFrame, end: str = BRIDGE_END, hd_start: str = BRIDGE_HD_START) -> pd.DataFrame:
    """Baseline 2026 (Hamilton + `IRATE_ADJ`) dengan tiap gap COVID di de-tren: residu di jendela gema, stabilitas, HD,
    dan indikator IRF. Uji stabilitas: LR sistem sampel penuh per blok (p) untuk COVID_STAB."""
    rows = []
    for name, gap in COVID_GAPS.items():
        base = {**BASELINE_2026, "trend_gap": gap}
        d = prepare(levels, trend_sample=("2000Q1", end), dummies=BASE_DUMMIES, **base)
        f = fit(d, baseline_spec_2026(), (str(d.index[0] + 2), end))
        z = f.residuals() / f.sigma
        row = {"varian": name, "awal": f.sample[0], **_bridge_row(f, d, end, hd_start),
               "maks_abs_z_gema": z.loc[ECHO[0]:ECHO[1]].abs().max().max(),
               "z_RGDPSA_2022Q2": z.loc["2022Q2", "RGDPSA"], "z_WRGDPSA_2022Q2": z.loc["2022Q2", "WRGDPSA"],
               "z_WRGDPSA_2022Q3": z.loc["2022Q3", "WRGDPSA"]}
        _, system, _ = stability_tests(levels, trends=("hamilton",), base=base)
        s = system[system.sampel == "penuh"].set_index(["patahan", "uji", "blok"])["p"]
        row.update({f"p_{blok}_{date}_{kind}": s[(date, kind, blok)] for date, kind in COVID_STAB for blok in BLOCKS})
        rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- persamaan inflasi: rezim ±2015 (Fase 3)

# OLS-CUSUM baseline s.d. 25/10 menolak stabilitas CPIPI (|CUSUM| maks 2015Q3; residu rata-rata +0,89 → −0,99 pp; uji
# 2026-10-24). Kandidat: sasaran inflasi BI (CPI_TARGET, turun 9 → 2,5% selama sampel) sebagai jangkar tren inflasi yang
# eksogen, atau dummy level. "sasaran + level" menguji apakah sasaran menjelaskan patahan; varian terakhir memberi sasaran
# juga ke persamaan suku bunga (aturan Taylor dengan sasaran berubah). Varian dibandingkan terhadap `extended_spec`.
INFL_BREAK = "2015Q3"
INFL_VARIANTS = {
    "tanpa (s.d. 25/10)": {},
    "level 2015Q4 (baseline)": BASELINE_EXOG,
    "sasaran BI": {"CPIPI": ["CPI_TARGET"]},
    "sasaran BI + level 2015Q4": {"CPIPI": ["CPI_TARGET", INFL_SHIFT]},
    "sasaran BI di CPIPI & IRATE": {"CPIPI": ["CPI_TARGET"], "IRATE": ["CPI_TARGET"]},
}
# Nilai kritis QLR (sup-F) satu patahan, q = 1, trimming 15%: Stock & Watson, tabel nilai kritis QLR (Andrews 2003)
QLR_CV = {0.10: 7.12, 0.05: 8.68, 0.01: 12.16}
QLR_TRIM = 0.15


def level_shift_qlr(f: SVARFit, eq: str = "CPIPI", trim: float = QLR_TRIM) -> pd.Series:
    """Statistik F pergeseran level (dummy 1 sejak kuartal τ) di persamaan `eq`, untuk tiap τ di 15–85% sampel. Maksimumnya
    = QLR (Andrews 1993): tanggal patahan tak diketahui, dibandingkan dengan QLR_CV, bukan nilai kritis F biasa."""
    X = _design(f.data, f.spec.regressors(eq), f.index).to_numpy()
    y = f.data[eq].loc[f.index].to_numpy()
    n = len(y)
    taus = range(int(np.floor(trim * n)), int(np.ceil((1 - trim) * n)))
    return pd.Series({str(f.index[i]): nested_f(y, X, np.column_stack([X, np.arange(n) >= i]))["F"] for i in taus})


def longrun_unit_test(f: SVARFit, eq: str = "CPIPI", x: str = "CPI_TARGET") -> dict:
    """Efek jangka panjang regresor eksogen `x` di persamaan `eq`, b/(1 − Σρ) (ρ = koefisien lag sendiri), dan uji F
    H0: efek = 1 (sasaran diteruskan penuh). H0 ⇔ b + Σρ = 1, linear: regresi y − x pada (lag sendiri − x) dan regresor
    lain, dengan x (tak terestriksi) vs tanpa x (terestriksi)."""
    regs = f.spec.regressors(eq)
    X = _design(f.data, regs, f.index).to_numpy()
    y = f.data[eq].loc[f.index].to_numpy()
    j, own = regs.index((x, 0)), [r[0] == eq for r in regs]
    xs = X[:, j]
    Xr = np.delete(X - np.outer(xs, own), j, axis=1)
    t = nested_f(y - xs, Xr, np.column_stack([Xr, xs]))
    coef = f.equations[eq].coef
    rho = sum(coef[r] for r, o in zip(regs, own) if o)
    return {"jp_target": coef[(x, 0)] / (1 - rho), "p_jp1": t["p"]}


def inflation_runs(levels: pd.DataFrame, trends: tuple[str, ...] = STAB_TRENDS, end: str = BRIDGE_END) -> pd.DataFrame:
    """INFL_VARIANTS × metode de-tren pada baseline 2026 (`extended_spec` + varian, sampel 2003Q2–`end`): kecocokan CPIPI
    (SEE, AIC/BIC per persamaan, koefisien eksogen, efek jangka panjang sasaran), stabilitas (OLS-CUSUM, residu rata-rata
    pra/pasca INFL_BREAK, Chow penuh & prediktif di INFL_BREAK, QLR pergeseran level yang tersisa), modulus, dan indikator
    transmisi moneter. p koefisien dummy level tidak sahih (tanggal dari data); pakai QLR. Semua de-tren mulai di awal
    sampel baseline (seperti `stability_tests`; sasaran BI baru ada sejak 2001)."""
    extra = sorted({x for v in INFL_VARIANTS.values() for xs in v.values() for x in xs})
    sample = (baseline_2026(levels, end).sample[0], end)
    rows = []
    for trend in trends:
        d = prepare(levels, trend_sample=("2000Q1", end), dummies=EXT_DUMMIES + extra,
                    **{**BASELINE_2026, "trend": trend})
        for name, ex in INFL_VARIANTS.items():
            f = fit(d, with_exog(extended_spec(), ex, name), sample)
            e = f.equations["CPIPI"]
            pre = e.resid.index < pd.Period(INFL_BREAK, "Q")
            cus = cusum_tests(f).set_index("persamaan")
            chow = chow_tests(f, INFL_BREAK).set_index("persamaan").loc["CPIPI"]
            ll = e.n * np.log(e.ssr / e.n)
            qlr = level_shift_qlr(f)
            row = {"varian": name, "de_tren": trend, "awal": sample[0], "n": e.n, "k_CPIPI": e.k, "see_CPIPI": e.see,
                   "aic_CPIPI": ll + 2 * e.k, "bic_CPIPI": ll + np.log(e.n) * e.k,
                   "resid_pra": e.resid[pre].mean(), "resid_pasca": e.resid[~pre].mean(),
                   "cusum_p_CPIPI": cus.loc["CPIPI", "cusum_p"], "cusum_maks_CPIPI": cus.loc["CPIPI", "kuartal_maks"],
                   "cusum_p_IRATE": cus.loc["IRATE", "cusum_p"],
                   "chow_p_CPIPI": chow.get("chow_p", np.nan), "pred_p_CPIPI": chow.get("pred_p", np.nan),
                   "qlr_F": qlr.max(), "qlr_tanggal": qlr.idxmax(), "maks_modulus": companion_max_modulus(f)}
            for eq, xs in ex.items():
                tab = f.equations[eq].table().set_index(["regresor", "lag"])
                for x in xs:
                    row[f"{x}@{eq}"], row[f"p_{x}@{eq}"] = tab.loc[(x, 0), "koef"], tab.loc[(x, 0), "p"]
            if "CPI_TARGET" in ex.get("CPIPI", []):
                row.update(longrun_unit_test(f))
            row.update({f"{s}→{r}": v for (s, r), v in indicator_values(f).items() if s == "IRATE"})
            rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- premi risiko global (Fase 3)

# HD kurs 2024–2026 di baseline didominasi shock REER sendiri, yang bisa memuat premi risiko global (PROGRESS 23/10).
# Proksi gratis dengan riwayat sejak 2000: VIX (100·log; volatilitas ekuitas AS) dan spread Baa − UST 10 th (pp; kredit).
# DXY (ICE) dan EMBI tidak tersedia gratis; CDS/spread SBN − UST adalah premi Indonesia sendiri (endogen, blok keuangan).
RISK_VARS = {"VIX": "VIX (100·log)", "BAA10Y": "spread Baa − UST 10 th (pp)"}
# Kanal utama ditetapkan a priori: UIP dengan premi risiko (Catão–Pagan; ζ di pers. 5.19 disertasi) → hanya persamaan
# REER. Kepekaan: + aturan kebijakan BI (bereaksi terhadap risk-off), lalu semua persamaan domestik (permintaan & inflasi).
RISK_EQS = {"REER (UIP)": ("EXRATE",), "REER + BI rate": ("EXRATE", "IRATE"),
            "semua domestik": tuple(v for v in CH4_VARS if v not in EXTERNAL)}
RISK_BANDS = ["REER (UIP)", "semua domestik"]   # kanal VIX yang diberi pita bootstrap di `main`
RISK_EPISODES = ["2008Q4", "2020Q1"]   # validasi: guncangan risiko global besar di luar dummy COVID 2020Q2–Q3
RISK_RESPONSES = ["EXRATE", "IRATE", "RGDPSA"]


def with_risk(spec: Spec, var: str, eqs: tuple[str, ...] = RISK_EQS["REER (UIP)"]) -> Spec:
    """`spec` + variabel premi risiko global `var` di urutan pertama blok luar negeri (paling eksogen). Persamaan `var`:
    lag sendiri + dummy COVID yang ada di `spec`. Persamaan luar negeri disertasi tidak berubah; `var` masuk kontemporer
    dan lag 1..p ke `eqs`, sehingga persamaan di luar `eqs` identik dengan `spec` (OLS per persamaan)."""
    own = [(var, lag) for lag in range(1, spec.p + 1)]
    contemp = {var: [], **{eq: spec.contemp[eq] + ([var] if eq in eqs else []) for eq in spec.variables}}
    lags = {var: own, **{eq: spec.lags[eq] + (own if eq in eqs else []) for eq in spec.variables}}
    dummies = {var: [d for d in spec.dummies.get(spec.variables[0], []) if d in COVID], **spec.dummies}
    return Spec(f"{spec.name} + {var}", contemp, lags, dummies, spec.p, (var,) + spec.variables)


def risk_2026(levels: pd.DataFrame, var: str = "VIX", eqs: tuple[str, ...] = RISK_EQS["REER (UIP)"],
              end: str = BRIDGE_END) -> SVARFit:
    """Baseline 2026 + premi risiko global (`with_risk`), sampel sama dengan `baseline_2026`."""
    d = prepare(levels, trend_sample=("2000Q1", end), dummies=BASE_DUMMIES, extra=(var,), **BASELINE_2026)
    return fit(d, with_risk(baseline_spec_2026(), var, eqs), (str(d.index[0] + 2), end))


def risk_block_test(f: SVARFit, var: str) -> dict:
    """H0: `var` (kontemporer + lag) keluar dari semua persamaan yang memuatnya. LR sistem = Σ df2·log(SSR_r/SSR_u)
    (koreksi Sims, seperti `stability_tests`) dan uji F di persamaan REER."""
    out, lr, dof = {}, 0.0, 0
    for eq in f.variables:
        regs = f.spec.regressors(eq)
        keep = [r[0] != var for r in regs]
        if eq == var or all(keep):
            continue
        X = _design(f.data, regs, f.index).to_numpy()
        t = nested_f(f.data[eq].loc[f.index].to_numpy(), X[:, keep], X)
        lr, dof = lr + t["df2"] * np.log(t["ssr_r"] / t["ssr_u"]), dof + t["q"]
        if eq == "EXRATE":
            out.update({"F_REER": t["F"], "p_F_REER": t["p"]})
    return {**out, "LR_blok": lr, "df_blok": dof, "p_LR_blok": float(stats.chi2.sf(lr, dof))}


def _risk_row(f: SVARFit, var: str | None, hd_start: str) -> dict:
    """Satu run `risk_runs`: kecocokan REER, indikator moneter, HD REER (penuh & basis dekat), dan bila `var` ada:
    uji blok, IRF shock risiko 1 SD (puncak |respons| di h ≤ PEAK_H), kontribusinya di HD dan RISK_EPISODES."""
    v, i = f.variables, f.variables.index("EXRATE")
    ext = [v.index(x) for x in EXTERNAL]
    row = {"n": len(f.index), "maks_modulus": companion_max_modulus(f), "see_REER": f.equations["EXRATE"].see}
    row.update({f"{s}→{r}": x for (s, r), x in indicator_values(f).items() if s == "IRATE"})
    share = hd_summary(f).set_index(["respons", "shock"])["pangsa_kov"]
    row.update({"pangsa_REER_sendiri": share[("EXRATE", "EXRATE")], "pangsa_REER_ekst": share.loc["EXRATE"][EXTERNAL].sum()})
    gap, contrib = historical_decomposition(f, hd_start)
    row.update({"REER_galat": gap["EXRATE"].iloc[-1], "REER_ekst": contrib[-1, i, ext].sum(),
                "REER_sendiri": contrib[-1, i, i]})
    full_gap, full = historical_decomposition(f)
    rows_ep = [f.index.get_loc(pd.Period(t, "Q")) for t in RISK_EPISODES]
    row.update({f"REER_galat_{t}": full_gap["EXRATE"].iloc[j] for t, j in zip(RISK_EPISODES, rows_ep)})
    row.update({f"REER_sendiri_{t}": full[j, i, i] for t, j in zip(RISK_EPISODES, rows_ep)})
    if var is None:
        return row
    k, th = v.index(var), irf(f, PEAK_H)
    row.update({**risk_block_test(f, var), "sd_shock_risiko": f.sigma[k], "pangsa_REER_risiko": share[("EXRATE", var)],
                "REER_risiko": contrib[-1, i, k]})
    for r in RISK_RESPONSES:
        path = th[:, v.index(r), k]
        h = int(np.abs(path).argmax())
        row[f"risiko→{r}"], row[f"h_risiko→{r}"] = path[h], h
    row.update({f"REER_risiko_{t}": full[j, i, k] for t, j in zip(RISK_EPISODES, rows_ep)})
    return row


def risk_runs(levels: pd.DataFrame, trends: tuple[str, ...] = STAB_TRENDS, end: str = BRIDGE_END,
              hd_start: str = BRIDGE_HD_START) -> pd.DataFrame:
    """Baseline 2026 tanpa vs dengan premi risiko global (RISK_VARS × RISK_EQS) untuk tiap metode de-tren. Semua de-tren
    mulai di awal sampel baseline (seperti `stability_tests`), jadi yang berbeda hanya de-tren dan spesifikasi."""
    sample = (baseline_2026(levels, end).sample[0], end)
    base = baseline_spec_2026()
    runs = [(None, "–", base)] + [(v, k, with_risk(base, v, eqs)) for v in RISK_VARS for k, eqs in RISK_EQS.items()]
    rows = []
    for trend in trends:
        d = prepare(levels, trend_sample=("2000Q1", end), dummies=BASE_DUMMIES, extra=tuple(RISK_VARS),
                    **{**BASELINE_2026, "trend": trend})
        for var, chan, spec in runs:
            rows.append({"de_tren": trend, "varian": var or "tanpa", "kanal": chan, "awal": sample[0],
                         **_risk_row(fit(d, spec, sample), var, hd_start)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- kanal energi (Fase 3)

# Shock REER sendiri tetap −7,3 dari galat −9,0 di HD 2024Q1–2026Q2 setelah VIX (27/10). Indonesia importir neto minyak
# tetapi eksportir batu bara/CPO/logam, jadi COMM agregat mencampur efek TT berlawanan arah. Desain & aturan keputusan
# a priori di metode-fase3.md (2026-10-28): kanal energi lolos bila OIL (+ COAL) ≥ ¼ galat REER, tanda sama, 3 de-tren.
ENERGY_SPLITS = {"minyak + non-BBM": ("OIL", "NONFUEL"), "minyak + batu bara + non-BBM": ("OIL", "COAL", "NONFUEL")}
ENERGY_SHARE = 0.25
ENERGY_EPISODES = ["2008Q4", "2015Q1", "2022Q2"]   # minyak runtuh (GFC), jatuh (OPEC 2014–15), melonjak (Ukraina)
ENERGY_RESPONSES = ["TT", "EXRATE", "CPIPI", "RGDPSA"]
ENERGY_EQS = ["TT", "EXRATE"]                       # uji F pecahan (kontemporer + lag) per persamaan


def split_comm(spec: Spec, parts: tuple[str, ...] = ENERGY_SPLITS["minyak + non-BBM"]) -> Spec:
    """`spec` dengan COMM diganti `parts` di posisinya. Tiap regresor COMM (kontemporer/lag) diganti semua bagian, jadi
    tidak ada restriksi nol baru. Persamaan bagian ke-j = persamaan COMM (lag sendiri = lag bagian itu) + bagian sebelum
    j, kontemporer dan lag 1..p (minyak lebih dulu: energi masuk biaya pupuk/angkutan dan harga CPO lewat biodiesel)."""
    def contemp(regs):
        return [x for v in regs for x in (parts if v == "COMM" else (v,))]

    def lags(regs):
        return [x for v, lag in regs for x in ([(q, lag) for q in parts] if v == "COMM" else [(v, lag)])]

    rest = [eq for eq in spec.variables if eq != "COMM"]
    c = {eq: contemp(spec.contemp[eq]) for eq in rest}
    lg = {eq: lags(spec.lags[eq]) for eq in rest}
    dummies = {eq: ds for eq, ds in spec.dummies.items() if eq != "COMM"}
    for j, part in enumerate(parts):
        prev = list(parts[:j])
        c[part] = spec.contemp["COMM"] + prev
        lg[part] = [(part if v == "COMM" else v, lag) for v, lag in spec.lags["COMM"]] \
            + [(q, lag) for q in prev for lag in range(1, spec.p + 1)]
        dummies[part] = list(spec.dummies.get("COMM", []))
    i = spec.variables.index("COMM")
    variables = spec.variables[:i] + tuple(parts) + spec.variables[i + 1:]
    return Spec(f"{spec.name} + {'/'.join(parts)}", c, lg, dummies, spec.p, variables)


def energy_2026(levels: pd.DataFrame, parts: tuple[str, ...] = ENERGY_SPLITS["minyak + non-BBM"],
                end: str = BRIDGE_END) -> SVARFit:
    """Baseline 2026 dengan COMM dipecah (`split_comm`), sampel sama dengan `baseline_2026`."""
    d = prepare(levels, trend_sample=("2000Q1", end), dummies=BASE_DUMMIES, extra=parts, **BASELINE_2026)
    return fit(d, split_comm(baseline_spec_2026(), parts), (str(d.index[0] + 2), end))


def exclusion_f(f: SVARFit, var: str, eq: str) -> dict:
    """Uji F: `var` (kontemporer + lag) keluar dari persamaan `eq`."""
    regs = f.spec.regressors(eq)
    X = _design(f.data, regs, f.index).to_numpy()
    return nested_f(f.data[eq].loc[f.index].to_numpy(), X[:, [r[0] != var for r in regs]], X)


def energy_indicators(comms: list[str]) -> list[tuple]:
    """Indikator moneter + IRF tiap komoditas ke ENERGY_RESPONSES (TT di h = 0, lainnya puncak |respons| di h ≤ PEAK_H)."""
    return [x for x in INDICATORS if x[0] == "IRATE"] + [(s, r, 0 if r == "TT" else None)
                                                         for s in comms for r in ENERGY_RESPONSES]


def _energy_row(f: SVARFit, parts: tuple[str, ...], hd_start: str) -> dict:
    """Satu run `energy_runs`: `energy_indicators`, uji F, HD REER 2024Q1–2026Q2 per shock luar negeri, pangsa HD
    penuh, dan kontribusi tiap komoditas di ENERGY_EPISODES."""
    v, i = f.variables, f.variables.index("EXRATE")
    comms = list(parts) or ["COMM"]
    ext = [x for x in v if x in EXTERNAL or x in comms]
    row = {"n": len(f.index), "maks_modulus": companion_max_modulus(f), "see_REER": f.equations["EXRATE"].see,
           "see_TT": f.equations["TT"].see}
    row.update({f"{s}→{r}": x for (s, r), x in indicator_values(f, energy_indicators(comms)).items()})
    for s in parts:
        row.update({f"p_F_{s}@{eq}": exclusion_f(f, s, eq)["p"] for eq in ENERGY_EQS})
    share = hd_summary(f).set_index(["respons", "shock"])["pangsa_kov"]
    row.update({"pangsa_REER_sendiri": share[("EXRATE", "EXRATE")], **{f"pangsa_REER_{s}": share[("EXRATE", s)]
                                                                       for s in comms}})
    gap, contrib = historical_decomposition(f, hd_start)
    row.update({"REER_galat": gap["EXRATE"].iloc[-1], "REER_sendiri": contrib[-1, i, i],
                "REER_ekst": contrib[-1, i, [v.index(x) for x in ext]].sum(),
                **{f"REER_{s}": contrib[-1, i, v.index(s)] for s in comms}})
    energy = [s for s in comms if s in ("OIL", "COAL")]
    row["REER_energi"] = sum(row[f"REER_{s}"] for s in energy) if energy else np.nan
    row["energi_lolos"] = bool(energy) and np.sign(row["REER_energi"]) == np.sign(row["REER_galat"]) \
        and abs(row["REER_energi"]) >= ENERGY_SHARE * abs(row["REER_galat"])
    full_gap, full = historical_decomposition(f)
    for t in ENERGY_EPISODES:
        j = f.index.get_loc(pd.Period(t, "Q"))
        row[f"REER_galat_{t}"] = full_gap["EXRATE"].iloc[j]
        row.update({f"REER_{s}_{t}": full[j, i, v.index(s)] for s in comms})
    return row


def energy_runs(levels: pd.DataFrame, trends: tuple[str, ...] = STAB_TRENDS, end: str = BRIDGE_END,
                hd_start: str = BRIDGE_HD_START) -> pd.DataFrame:
    """Baseline 2026 (COMM agregat) vs COMM dipecah (ENERGY_SPLITS) untuk tiap metode de-tren, sampel baseline."""
    sample = (baseline_2026(levels, end).sample[0], end)
    base = baseline_spec_2026()
    runs = [("COMM agregat", (), base)] + [(k, parts, split_comm(base, parts)) for k, parts in ENERGY_SPLITS.items()]
    rows = []
    for trend in trends:
        d = prepare(levels, trend_sample=("2000Q1", end), dummies=BASE_DUMMIES, extra=COMM_PARTS,
                    **{**BASELINE_2026, "trend": trend})
        for name, parts, spec in runs:
            rows.append({"de_tren": trend, "varian": name, "awal": sample[0],
                         **_energy_row(fit(d, spec, sample), parts, hd_start)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- kanal premi Indonesia (Fase 3)

# Desain dan aturan keputusan a priori: metode-fase3.md (2026-11-01, ditulis sebelum estimasi). Premi Indonesia s =
# SUN 10 th (DJPPR) − UST 10 th, rata-rata kuartal (pp; `build.py`), masuk blok domestik dengan urutan … IRATE → s → REER.
PREMIUM_VARS = {"SPREAD_ID": "nominal (utama)", "SPREAD_ID_REAL": "riil (kepekaan b)"}
# Data spread mulai 2007Q2 (kuotasi DJPPR sejak 20/3/2007; 2007Q1 tidak lengkap) dan s masuk dengan 2 lag, jadi awal
# estimasi efektif 2007Q4 (n = 75). Baseline pembanding diestimasi di sampel yang sama.
PREMIUM_START = "2007Q4"
PREMIUM_SHARE = 0.25
PREMIUM_EPISODES = ["2008Q4", "2013Q3", "2015Q3", "2018Q2", "2018Q3", "2018Q4", "2020Q1", "2020Q2", "2026Q2"]
PREMIUM_RESPONSES = ["EXRATE", "RGDPSA", "RGNESA", "IRATE"]
Q1_DUMMY = "Q1"   # kepekaan c: seri benchmark 10 th berganti tiap Januari (jatuh tempo bertambah ±1 tahun)


def with_premium(spec: Spec, var: str = "SPREAD_ID", q1: bool = False, last: bool = False) -> Spec:
    """`spec` + premi Indonesia `var` tepat sebelum EXRATE. Persamaan `var`: blok luar negeri + IRATE kontemporer, lag
    1..p semua variabel (termasuk dirinya), dummy COVID persamaan REER (+ `Q1_DUMMY` bila `q1`). `var` masuk kontemporer
    hanya di persamaan REER (UIP dengan premi, pers. 5.19) dan lag 1..p di semua persamaan domestik; persamaan luar
    negeri tidak berubah. Tidak ada restriksi nol baru di persamaan lain.

    `last` (kepekaan urutan kanal ekuitas): `var` setelah EXRATE, jadi REER kontemporer di persamaan `var` dan `var` hanya
    masuk persamaan REER lewat lag."""
    domestic = [v for v in CH4_VARS if v not in EXTERNAL]
    i = spec.variables.index("EXRATE") + last
    variables = spec.variables[:i] + (var,) + spec.variables[i:]
    own = [(var, lag) for lag in range(1, spec.p + 1)]
    contemp = {**{eq: spec.contemp[eq] + ([var] if eq == "EXRATE" and not last else []) for eq in spec.variables},
               var: EXTERNAL + ["IRATE"] + (["EXRATE"] if last else [])}
    lags = {**{eq: spec.lags[eq] + (own if eq in domestic else []) for eq in spec.variables},
            var: [(v, lag) for v in variables for lag in range(1, spec.p + 1)]}
    dummies = {**spec.dummies, var: [d for d in spec.dummies.get("EXRATE", []) if d in COVID] + ([Q1_DUMMY] if q1 else [])}
    return Spec(f"{spec.name} + {var}{' + Q1' if q1 else ''}{' terakhir' if last else ''}", contemp, lags, dummies, spec.p, variables)


def drop_idle_dummies(spec: Spec, data: pd.DataFrame, sample: tuple[str, str]) -> Spec:
    """`spec` tanpa dummy yang nol di seluruh `sample` (mis. D_2005Q4 bila sampel mulai 2007Q4). Kolom nol membuat X'X
    singular; membuangnya tidak mengubah koefisien lain."""
    idx = data.loc[sample[0]:sample[1]].index
    idle = {d for ds in spec.dummies.values() for d in ds if not data.loc[idx, d].any()}
    dummies = {eq: [d for d in ds if d not in idle] for eq, ds in spec.dummies.items()}
    return Spec(spec.name, spec.contemp, spec.lags, dummies, spec.p, spec.variables)


def premium_data(levels: pd.DataFrame, trend: str = BASELINE_2026["trend"], end: str = BRIDGE_END) -> pd.DataFrame:
    """Data baseline 2026 (de-tren `trend` pada 2000Q1–`end`) + kolom spread (apa adanya) + dummy kuartal I. Spread kosong
    sebelum 2007Q2, jadi hanya sampel ≥ PREMIUM_START yang bisa dipakai untuk spesifikasi dengan premi."""
    d = prepare(levels, trend_sample=("2000Q1", end), dummies=BASE_DUMMIES, **{**BASELINE_2026, "trend": trend})
    for v in PREMIUM_VARS:
        d[v] = levels[v].reindex(d.index)
    d[Q1_DUMMY] = (d.index.quarter == 1).astype(int)
    return d


def premium_2026(levels: pd.DataFrame, var: str = "SPREAD_ID", q1: bool = False, end: str = BRIDGE_END) -> SVARFit:
    """Baseline 2026 + premi Indonesia (`with_premium`), sampel PREMIUM_START–`end`, de-tren Hamilton baseline."""
    d, sample = premium_data(levels, end=end), (PREMIUM_START, end)
    return fit(d, drop_idle_dummies(with_premium(baseline_spec_2026(), var, q1), d, sample), sample)


def _premium_row(f: SVARFit, var: str | None, hd_start: str, episodes: list[str] = PREMIUM_EPISODES,
                 sign: int = -1) -> dict:
    """Satu run `premium_runs`: kecocokan REER, indikator moneter, HD REER (penuh & basis dekat) dan bila `var` ada:
    uji eksklusi s, IRF shock s 1 SD (h = 0, 2, 4), aturan keputusan a priori, dan kontribusi s di `episodes`. `sign` =
    tanda a priori respons REER/PDB/absorpsi terhadap shock positif (spread naik: −1; saham relatif naik: +1)."""
    v, i = f.variables, f.variables.index("EXRATE")
    ext = [v.index(x) for x in EXTERNAL]
    row = {"n": len(f.index), "maks_modulus": companion_max_modulus(f), "see_REER": f.equations["EXRATE"].see}
    row.update({f"{s}→{r}": x for (s, r), x in indicator_values(f).items() if s == "IRATE"})
    share = hd_summary(f).set_index(["respons", "shock"])["pangsa_kov"]
    row["pangsa_REER_sendiri"] = share[("EXRATE", "EXRATE")]
    gap, contrib = historical_decomposition(f, hd_start)
    row.update({"REER_galat": gap["EXRATE"].iloc[-1], "REER_sendiri": contrib[-1, i, i],
                "REER_ekst": contrib[-1, i, ext].sum()})
    full_gap, full = historical_decomposition(f)
    rows_ep = [f.index.get_loc(pd.Period(t, "Q")) for t in episodes]
    row.update({f"REER_galat_{t}": full_gap["EXRATE"].iloc[j] for t, j in zip(episodes, rows_ep)})
    if var is None:
        return row
    k, th = v.index(var), irf(f, PEAK_H)
    row.update({**risk_block_test(f, var), "sd_shock_premi": f.sigma[k], "pangsa_REER_premi": share[("EXRATE", var)],
                "REER_premi": contrib[-1, i, k]})
    row["premi_lolos"] = bool(np.sign(row["REER_premi"]) == np.sign(row["REER_galat"])
                              and abs(row["REER_premi"]) >= PREMIUM_SHARE * abs(row["REER_galat"]))
    for r in PREMIUM_RESPONSES:
        path = th[:, v.index(r), k]
        row.update({f"premi→{r}_h{h}": path[h] for h in (0, 2, 4)})
    row["IRATE→premi_h0"] = th[0, k, v.index("IRATE")]
    row["tanda_REER_dampak"] = bool(sign * th[0, i, k] > 0)
    row["tanda_PDB_2_4"] = bool((sign * th[2:5, v.index("RGDPSA"), k]).max() > 0)
    row["tanda_absorpsi_2_4"] = bool((sign * th[2:5, v.index("RGNESA"), k]).max() > 0)
    row.update({f"REER_premi_{t}": full[j, i, k] for t, j in zip(episodes, rows_ep)})
    return row


def premium_runs(levels: pd.DataFrame, trends: tuple[str, ...] = STAB_TRENDS, end: str = BRIDGE_END,
                 hd_start: str = BRIDGE_HD_START) -> pd.DataFrame:
    """Baseline 2026 tanpa vs dengan premi Indonesia di sampel yang sama (PREMIUM_START–`end`), tiap metode de-tren:
    nominal (ukuran utama a), riil (b), nominal + dummy kuartal I (c)."""
    base = baseline_spec_2026()
    runs = [("tanpa (sampel sama)", None, base), ("nominal", "SPREAD_ID", with_premium(base, "SPREAD_ID")),
            ("riil", "SPREAD_ID_REAL", with_premium(base, "SPREAD_ID_REAL")),
            ("nominal + dummy Q1", "SPREAD_ID", with_premium(base, "SPREAD_ID", q1=True))]
    rows = []
    for trend in trends:
        d, sample = premium_data(levels, trend, end), (PREMIUM_START, end)
        for name, var, spec in runs:
            rows.append({"de_tren": trend, "varian": name, "awal": PREMIUM_START,
                         **_premium_row(fit(d, drop_idle_dummies(spec, d, sample), sample), var, hd_start)})
    return pd.DataFrame(rows)


def premium_report(levels: pd.DataFrame) -> pd.DataFrame:
    """Tulis output/…/svar_premi_indonesia*.csv dan cetak ringkasan aturan keputusan a priori."""
    pr = premium_runs(levels)
    pr.to_csv(OUT / "svar_premi_indonesia.csv", index=False, float_format="%.6g")
    ind = [x for x in INDICATORS if x[0] == "IRATE"] + [("SPREAD_ID", r, None) for r in PREMIUM_RESPONSES]
    pb = indicator_bands(premium_2026(levels), indicators=ind)
    pb.to_csv(OUT / "svar_premi_indonesia_indikator.csv", index=False, float_format="%.6g")
    print(f"\nKanal premi Indonesia (SUN − UST 10 th; sampel {PREMIUM_START}–{BRIDGE_END}; lolos bila s ≥ "
          f"{PREMIUM_SHARE:g} galat REER {BRIDGE_HD_START}–{BRIDGE_END}, tanda sama, 3 de-tren, ukuran nominal):")
    print(pr[["de_tren", "varian", "REER_galat", "REER_sendiri", "REER_ekst", "REER_premi", "premi_lolos", "p_F_REER",
              "p_LR_blok", "premi→EXRATE_h0", "premi→RGDPSA_h4", "IRATE→EXRATE"]].round(3).to_string(index=False))
    print(pb.round(3).to_string(index=False))
    return pr


# ---------------------------------------------------------------- kanal premi ekuitas (Fase 3)

# Desain dan aturan keputusan a priori: metode-fase3.md (2026-11-04, ditulis sebelum q dihitung). q = 100·log IHSG −
# rata-rata 100·log sebaya (`EQ_REL`, build.py), di-de-tren seperti variabel bertren lain, urutan … IRATE → q → REER.
# Akhir sampel tetap 2026Q2 sesuai desain (keputusan pengguna 2026-12-23), bukan BRIDGE_END; baseline pembanding
# diestimasi ulang di sampel yang sama.
EQUITY_END = "2026Q2"
EQUITY_EPISODES = ["2008Q4", "2013Q2", "2013Q3", "2015Q3", "2018Q2", "2018Q3", "2018Q4", "2020Q1", "2026Q1", "2026Q2"]
EQUITY_CHECKS = ["2026Q1", "2026Q2"]    # cek validitas (5): inovasi q 2026Q1 (pembekuan MSCI 28/1) harus negatif
EQUITY_MAIN, EQUITY_LAST = "q utama (a)", "q terakhir (c)"
EQUITY_RUNS = {EQUITY_MAIN: ("EQ_REL", False), "tanpa Korea/Taiwan (b)": ("EQ_REL_XT", False), EQUITY_LAST: ("EQ_REL", True)}


def equity_data(levels: pd.DataFrame, trend: str = BASELINE_2026["trend"], end: str = EQUITY_END) -> pd.DataFrame:
    """Data baseline 2026 + kedua ukuran q, semuanya di-de-tren dengan `trend` pada 2000Q1–`end`."""
    return prepare(levels, trend_sample=("2000Q1", end), dummies=BASE_DUMMIES, extra=EQUITY_VARS,
                   **{**BASELINE_2026, "trend": trend})


def equity_2026(levels: pd.DataFrame, var: str = "EQ_REL", last: bool = False, end: str = EQUITY_END) -> SVARFit:
    """Baseline 2026 + q (`with_premium`), sampel sama dengan `baseline_2026(levels, end)`, de-tren Hamilton."""
    return fit(equity_data(levels, end=end), with_premium(baseline_spec_2026(), var, last=last),
               (baseline_2026(levels, end).sample[0], end))


def _equity_row(f: SVARFit, var: str | None, hd_start: str) -> dict:
    """`_premium_row` dengan tanda a priori +1 (kolom `premi` → `q`), ditambah dua butir desain ekuitas: varian eksplosif
    (modulus ≥ 1) tidak lolos, dan inovasi q di EQUITY_CHECKS dalam satuan SD."""
    row = {k.replace("premi", "q"): x for k, x in _premium_row(f, var, hd_start, EQUITY_EPISODES, sign=1).items()}
    if var is None:
        return row
    row["q_pangsa_galat"] = row["REER_q"] / row["REER_galat"]
    row["q_lolos"] = row["q_lolos"] and row["maks_modulus"] < 1
    if f.variables[-1] == var:
        row["tanda_REER_dampak"] = None      # urutan (c): respons REER di dampak nol menurut konstruksi, tidak bertanda
    z = f.equations[var].resid / f.sigma[f.variables.index(var)]
    row.update({f"inovasi_q_{t}": z[pd.Period(t, "Q")] for t in EQUITY_CHECKS})
    return row


def equity_runs(levels: pd.DataFrame, trends: tuple[str, ...] = STAB_TRENDS, end: str = EQUITY_END,
                hd_start: str = BRIDGE_HD_START) -> pd.DataFrame:
    """Baseline 2026 tanpa vs dengan q di sampel yang sama, tiap metode de-tren: ukuran dan urutan utama (a), sebaya tanpa
    Korea/Taiwan (b), dan q terakhir setelah REER (c)."""
    base, sample = baseline_spec_2026(), (baseline_2026(levels, end).sample[0], end)
    rows = []
    for trend in trends:
        d = equity_data(levels, trend, end)
        for name, (var, last) in {"tanpa (sampel sama)": (None, False), **EQUITY_RUNS}.items():
            spec = base if var is None else with_premium(base, var, last=last)
            rows.append({"de_tren": trend, "varian": name, "awal": sample[0], "akhir": end,
                         **_equity_row(fit(d, spec, sample), var, hd_start)})
    return pd.DataFrame(rows)


def equity_verdict(er: pd.DataFrame) -> str:
    """Aturan a priori: (a) harus lolos di semua de-tren. (b) dan (c) bukan jalan kedua; bila (a) lolos tetapi (c) tidak
    lolos di salah satu de-tren, kesimpulannya "lolos, bergantung urutan"."""
    ok = {name: bool(er.loc[er.varian == name, "q_lolos"].astype(bool).all()) for name in (EQUITY_MAIN, EQUITY_LAST)}
    if not ok[EQUITY_MAIN]:
        return "tidak lolos"
    return "lolos" if ok[EQUITY_LAST] else "lolos, bergantung urutan"


def equity_report(levels: pd.DataFrame) -> pd.DataFrame:
    """Tulis output/…/svar_premi_ekuitas*.csv dan cetak putusan aturan a priori."""
    er = equity_runs(levels)
    er.to_csv(OUT / "svar_premi_ekuitas.csv", index=False, float_format="%.6g")
    ind = [x for x in INDICATORS if x[0] == "IRATE"]
    ind += [("EQ_REL", r, h) for r in PREMIUM_RESPONSES for h in (0, 4, None)]
    eb = pd.concat([indicator_bands(equity_2026(levels, *EQUITY_RUNS[k]), indicators=ind).assign(varian=k)
                    for k in (EQUITY_MAIN, EQUITY_LAST)], ignore_index=True)
    eb.to_csv(OUT / "svar_premi_ekuitas_indikator.csv", index=False, float_format="%.6g")
    print(f"\nKanal premi ekuitas (IHSG relatif terhadap sebaya; sampel {er.awal[0]}–{EQUITY_END}; lolos bila q ≥ "
          f"{PREMIUM_SHARE:g} galat REER {BRIDGE_HD_START}–{EQUITY_END}, tanda sama, modulus < 1, 3 de-tren, varian (a)): "
          f"{equity_verdict(er).upper()}")
    print(er[["de_tren", "varian", "n", "maks_modulus", "REER_galat", "REER_sendiri", "REER_ekst", "REER_q",
              "q_pangsa_galat", "q_lolos", "p_F_REER", "p_LR_blok", "IRATE→EXRATE"]].round(3).to_string(index=False))
    print(er.loc[er.varian.isin(EQUITY_RUNS),
                 ["de_tren", "varian", "q→EXRATE_h0", "q→RGDPSA_h4", "q→RGNESA_h4", "q→IRATE_h4", "tanda_REER_dampak",
    "tanda_PDB_2_4", "tanda_absorpsi_2_4", "inovasi_q_2026Q1", "inovasi_q_2026Q2"]]
          .round(3).to_string(index=False))
    print(eb.round(3).to_string(index=False))
    return er


# ---------------------------------------------------------------- kanal ekuitas dengan λ dari event study harian

# Desain a priori metode-fase3.md (2026-12-23, disetujui sebelum estimasi): koefisien kontemporer q di persamaan REER
# ditetapkan = λ (`laut.event.passthrough`), dan REER boleh masuk kontemporer di persamaan q (instrumen: residu REER).
LAMBDA_GRID = np.round(np.arange(31) * 0.005, 3)
LAMBDA_TOL = 0.3        # poin log: beda maksimum kontribusi q di kedua ujung terhadap urutan (a) dan (c)
T_5PCT = 1.645


def fix_passthrough(f: SVARFit, lam: float, var: str = "EQ_REL") -> SVARFit:
    """`f` (urutan (a), `with_premium`) dengan koefisien kontemporer `var` di persamaan EXRATE ditetapkan = `lam`. Persamaan
    EXRATE lainnya OLS; residunya menginstrumeni EXRATE kontemporer di persamaan `var`, jadi kedua shock ortogonal."""
    d, idx, v = f.data, f.index, f.variables
    iq, ir = v.index(var), v.index("EXRATE")
    q, r = d[var].loc[idx].to_numpy(), d["EXRATE"].loc[idx].to_numpy()
    regs_r = [x for x in f.spec.regressors("EXRATE") if x != (var, 0)]
    regs_q = [*f.spec.regressors(var), ("EXRATE", 0)]
    Xr, Xq = _design(d, regs_r, idx).to_numpy(), _design(d, regs_q, idx).to_numpy()
    br = np.linalg.lstsq(Xr, r - lam * q, rcond=None)[0]
    er = r - lam * q - Xr @ br
    W = np.column_stack([Xq[:, :-1], er])
    bq = np.linalg.solve(W.T @ Xq, W.T @ q)
    eq_resid = q - Xq @ bq
    A0, A, c, D, sigma, eqs = f.A0.copy(), [a.copy() for a in f.A], f.c.copy(), f.D.copy(), f.sigma.copy(), dict(f.equations)
    for i, name, regs, beta, resid, fixed in ((ir, "EXRATE", regs_r, br, er, {(var, 0): lam}), (iq, var, regs_q, bq, eq_resid, {})):
        coef = {**dict(zip(regs, beta)), **fixed}
        A0[i], c[i], D[i] = np.eye(len(v))[i], 0.0, 0.0
        for a in A:
            a[i] = 0.0
        for (x, lag), b in coef.items():
            if x == "const":
                c[i] = b
            elif x in f.dummy_names:
                D[i, f.dummy_names.index(x)] = b
            elif lag == 0:
                A0[i, v.index(x)] = -b
            else:
                A[lag - 1][i, v.index(x)] = b
        s = pd.Series(coef)
        s.index = pd.MultiIndex.from_tuples(s.index, names=["regresor", "lag"])
        eqs[name] = Equation(name, s, s * np.nan, pd.Series(resid, idx), len(idx), len(regs), f.equations[name].mean_dep,
                             f.equations[name].sd_dep)
        sigma[i] = eqs[name].see
    return SVARFit(f.spec, v, d, f.sample, eqs, A0, A, c, D, sigma, f.dummy_names)


def _hd_q(f: SVARFit, hd_start: str = BRIDGE_HD_START) -> dict:
    gap, contrib = historical_decomposition(f, hd_start)
    i, k = f.variables.index("EXRATE"), f.variables.index("EQ_REL")
    g = float(gap["EXRATE"].iloc[-1])
    return {"maks_modulus": companion_max_modulus(f), "REER_galat": g, "REER_q": float(contrib[-1, i, k]),
            "REER_sendiri": float(contrib[-1, i, i]), "q_pangsa_galat": float(contrib[-1, i, k]) / g}


def equity_lambda_fits(levels: pd.DataFrame, trends: tuple[str, ...] = STAB_TRENDS, end: str = EQUITY_END) -> dict:
    """{de-tren: (fit urutan (a), fit urutan (c))} di sampel `equity_runs`."""
    base, sample = baseline_spec_2026(), (baseline_2026(levels, end).sample[0], end)
    data = {t: equity_data(levels, t, end) for t in trends}
    return {t: tuple(fit(d, with_premium(base, "EQ_REL", last=last), sample) for last in (False, True)) for t, d in data.items()}


def equity_lambda_check(fits: dict) -> pd.DataFrame:
    """Kedua ujung: λ = OLS urutan (a) dan λ = 0 harus mereproduksi kontribusi q di (a) dan (c) dalam LAMBDA_TOL."""
    rows = []
    for t, (a, c) in fits.items():
        ols = a.equations["EXRATE"].coef[("EQ_REL", 0)]
        for name, ref, lam in (("(a)", a, ols), ("(c)", c, 0.0)):
            rows.append({"de_tren": t, "ujung": name, "lambda": lam, "acuan": _hd_q(ref)["REER_q"],
                         "lambda_tetap": _hd_q(fix_passthrough(a, lam))["REER_q"]})
    return pd.DataFrame(rows).assign(ok=lambda x: (x.acuan - x.lambda_tetap).abs() <= LAMBDA_TOL)


def equity_lambda_runs(fits: dict, lams) -> pd.DataFrame:
    rows = []
    for t, (a, _) in fits.items():
        for lam in lams:
            f = fix_passthrough(a, lam)
            rows.append({"de_tren": t, "lambda": lam, "mu": -f.A0[f.variables.index("EQ_REL"), f.variables.index("EXRATE")], **_hd_q(f)})
    return pd.DataFrame(rows)


def lambda_star(runs: pd.DataFrame) -> dict[str, float]:
    """λ terkecil di LAMBDA_GRID dengan kontribusi q ≥ ¼ galat (tanda sama); tak hingga bila tidak ada."""
    r = runs[runs["lambda"].isin(LAMBDA_GRID) & (runs.q_pangsa_galat >= PREMIUM_SHARE)]
    return {t: float(r.loc[r.de_tren == t, "lambda"].min()) if (r.de_tren == t).any() else np.inf for t in runs.de_tren.unique()}


def lambda_verdict(lo: float, hi: float, star: dict[str, float], runs: pd.DataFrame) -> str:
    """Aturan 2 desain: ditolak bila hi < λ* di semua de-tren; didukung bila lo ≥ λ* di semua de-tren, pangsa positif dan
    modulus < 1 di seluruh selang; selain itu tidak konklusif."""
    if all(hi < s for s in star.values()):
        return "ditolak"
    inside = runs[(runs["lambda"] >= lo) & (runs["lambda"] <= hi)]
    if all(lo >= s for s in star.values()) and (inside.q_pangsa_galat > 0).all() and (inside.maks_modulus < 1).all():
        return "didukung"
    return "tidak konklusif"


def ordering_test(fits: dict, lam: float, se: float) -> pd.DataFrame:
    """Aturan 1: λ(a) − λ harian dengan SE gabungan (kedua sumber dianggap independen), satu sisi 5%."""
    rows = []
    for t, (a, _) in fits.items():
        e = a.equations["EXRATE"]
        la, sa = e.coef[("EQ_REL", 0)], e.se[("EQ_REL", 0)]
        tstat = (la - lam) / np.hypot(sa, se)
        rows.append({"de_tren": t, "lambda_a": la, "se_a": sa, "selisih": la - lam, "t": tstat, "signifikan": tstat > T_5PCT})
    return pd.DataFrame(rows)


def equity_lambda_report(levels: pd.DataFrame) -> pd.DataFrame:
    """Tahap 1 (`laut.event`) → Tahap 2 → tiga aturan a priori. Tulis event_passthrough.csv dan svar_ekuitas_lambda.csv."""
    from laut import event
    fits = equity_lambda_fits(levels)
    chk = equity_lambda_check(fits)
    print("Cek kedua ujung (kontribusi q, poin log):\n" + chk.round(3).to_string(index=False))
    if not chk.ok.all():
        raise RuntimeError(f"cek ujung melewati {LAMBDA_TOL} poin log; tinjau implementasi sebelum membaca hasil lain")
    tab = event.passthrough_main()
    m = tab[(tab.kelompok == "utama") & (tab.H == event.PASS_H)].iloc[0]
    lo, hi = m.lo90, m.hi90
    runs = equity_lambda_runs(fits, sorted({*LAMBDA_GRID, lo, m["lambda"], hi}))
    runs["di_selang"] = (runs["lambda"] >= lo) & (runs["lambda"] <= hi)
    runs.to_csv(OUT / "svar_ekuitas_lambda.csv", index=False, float_format="%.6g")
    star, order = lambda_star(runs), ordering_test(fits, m["lambda"], m.se)
    order.to_csv(OUT / "svar_ekuitas_lambda_aturan1.csv", index=False, float_format="%.6g")
    loo = tab[tab.kelompok == "leave-one-out"]
    print(f"\nλ utama (H = {event.PASS_H}) = {m['lambda']:.3f}, selang 90% [{lo:.3f}; {hi:.3f}]")
    print("Kontribusi q ke galat REER di selang itu:")
    print(runs[runs["lambda"].isin([lo, m["lambda"], hi])].round(3).to_string(index=False))
    print(f"Aturan 1, urutan (a) vs harian: signifikan di {order.signifikan.sum()}/{len(order)} de-tren (syarat: semua)\n"
          + order.round(3).to_string(index=False))
    print(f"Aturan 2, λ* = {star}: {lambda_verdict(lo, hi, star, runs).upper()}")
    print(f"Aturan 3, leave-one-out: {'TIDAK KOKOH (tanda berbalik)' if (np.sign(loo['lambda']) != np.sign(m['lambda'])).any() else 'kokoh'}")
    return runs


# ---------------------------------------------------------------- kanal fiskal (Fase 3)

# Desain dan aturan keputusan a priori: metode-fase3.md (bagian A, 2026-12-23, disetujui pengguna; rincian mekanis ditulis
# sebelum estimasi). FIS = bunga/pendapatan pemerintah pusat, jumlah 4 kuartal, % (`laut.fiskal`), menggantikan ULN/PDB
# sebagai penentu premi risiko (pers. 5.19). Urutan (a) … IRATE → FIS → REER; (b) FIS terakhir.
FISCAL_FILE = "fiskal_kuartalan.csv"
# FIS mulai 2002Q4; Hamilton memakan 11 kuartal dan VAR 2 lag, jadi 2006Q1 (n = 83) untuk ketiga de-tren dan baseline.
FISCAL_START, FISCAL_START_ALT, FISCAL_END = "2006Q1", "2007Q2", "2026Q3"
FISCAL_BASE, FISCAL_MAIN, FISCAL_LAST = "tanpa (sampel sama)", "FIS utama (a)", "FIS terakhir (b)"
# nama → (variabel, terakhir, awal sampel); tiga yang terakhir hanya kepekaan, bukan jalan kedua untuk lolos
FISCAL_RUNS = {FISCAL_BASE: (None, False, FISCAL_START), FISCAL_MAIN: ("FIS", False, FISCAL_START),
               FISCAL_LAST: ("FIS", True, FISCAL_START), "bunga/perpajakan": ("FIS_TAX", False, FISCAL_START),
               "rasio kuartalan SA": ("FIS_Q", False, FISCAL_START), "mulai 2007Q2": ("FIS", False, FISCAL_START_ALT),
               "tanpa, mulai 2007Q2": (None, False, FISCAL_START_ALT)}
FISCAL_EPISODES = ["2008Q4", "2013Q3", "2015Q3", "2018Q4", "2020Q1", "2025Q4"]
FISCAL_VALID = {"COMM": "komoditas", "RGDPSA": "PDB"}   # guncangan yang harus menurunkan FIS (cek validitas)
FISCAL_BP = 0.5                                         # pp: guncangan BI Rate untuk skenario Fase 4 (b)


def fiscal_levels(levels: pd.DataFrame) -> pd.DataFrame:
    """`levels` + FIS (`int_rev`), FIS_TAX (`int_tax`), dan FIS_Q: rasio kuartalan bunga/pendapatan, % (log disesuaikan
    musiman dengan STL, jendela musiman 7, robust; dua sisi seperti filter HP)."""
    from statsmodels.tsa.seasonal import STL
    t = pd.read_csv(PROC / FISCAL_FILE)
    t.index = pd.PeriodIndex(t.pop("period"), freq="Q")
    q = np.log(t["int"] / t["rev"])
    seasonal = STL(q.to_numpy(), period=4, seasonal=7, robust=True).fit().seasonal
    return levels.join(pd.DataFrame({"FIS": t["int_rev"], "FIS_TAX": t["int_tax"], "FIS_Q": 100 * np.exp(q - seasonal)}))


def with_fiscal(spec: Spec, var: str = "FIS", last: bool = False) -> Spec:
    """`with_premium`, tetapi persamaan `var` memuat secara kontemporer SEMUA variabel sebelum dirinya: PDB, harga,
    komoditas, dan suku bunga adalah komponen rasionya. Persamaan lain sama dengan `with_premium`."""
    s = with_premium(spec, var, last=last)
    return replace(s, contemp={**s.contemp, var: list(s.variables[:s.variables.index(var)])})


def fiscal_data(levels: pd.DataFrame, trend: str = BASELINE_2026["trend"], end: str = FISCAL_END) -> pd.DataFrame:
    """Data baseline 2026 + ketiga ukuran FIS, semuanya di-de-tren dengan `trend` s.d. `end` (FIS sejak data mulai)."""
    return prepare(fiscal_levels(levels), trend_sample=("2000Q1", end), dummies=BASE_DUMMIES, extra=FISCAL_VARS,
                   **{**BASELINE_2026, "trend": trend})


def fiscal_fit(data: pd.DataFrame, run: str = FISCAL_MAIN, end: str = FISCAL_END) -> SVARFit:
    """Satu baris FISCAL_RUNS pada keluaran `fiscal_data`."""
    var, last, start = FISCAL_RUNS[run]
    base, sample = baseline_spec_2026(), (start, end)
    return fit(data, drop_idle_dummies(base if var is None else with_fiscal(base, var, last), data, sample), sample)


def _fiscal_row(f: SVARFit, var: str | None, hd_start: str) -> dict:
    """`_premium_row` (tanda a priori −1; kolom `premi` → `fis`) + syarat modulus < 1 + cek validitas persamaan FIS:
    respons FIS terhadap guncangan FISCAL_VALID, rata-rata h = 0..4 (penentu), nilai h = 4, dan minimum h = 0..4."""
    row = {k.replace("premi", "fis"): x for k, x in _premium_row(f, var, hd_start, FISCAL_EPISODES).items()}
    if var is None:
        return row
    row["fis_pangsa_galat"] = row["REER_fis"] / row["REER_galat"]
    row["fis_lolos"] = row["fis_lolos"] and row["maks_modulus"] < 1
    if f.variables[-1] == var:
        row["tanda_REER_dampak"] = None      # urutan (b): respons REER di dampak nol menurut konstruksi
    th, v = irf(f, 4), f.variables
    for shock in FISCAL_VALID:
        path = th[:, v.index(var), v.index(shock)]
        row.update({f"{shock}→fis_rata": path.mean(), f"{shock}→fis_h4": path[4], f"{shock}→fis_min": path.min()})
    row["valid"] = all(row[f"{shock}→fis_rata"] < 0 for shock in FISCAL_VALID)
    return row


def fiscal_runs(levels: pd.DataFrame, trends: tuple[str, ...] = STAB_TRENDS, end: str = FISCAL_END,
                hd_start: str = BRIDGE_HD_START) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(ringkasan FISCAL_RUNS per de-tren, jalur kumulatif HD REER sejak `hd_start` untuk baseline, (a), dan (b))."""
    rows, paths = [], []
    for trend in trends:
        d = fiscal_data(levels, trend, end)
        for name, (var, _, start) in FISCAL_RUNS.items():
            f, tag = fiscal_fit(d, name, end), {"de_tren": trend, "varian": name}
            rows.append({**tag, "awal": start, "akhir": end, **_fiscal_row(f, var, hd_start)})
            if name in (FISCAL_BASE, FISCAL_MAIN, FISCAL_LAST):
                gap, contrib = historical_decomposition(f, hd_start)
                c = pd.DataFrame(contrib[:, f.variables.index("EXRATE")], index=gap.index, columns=f.variables)
                paths.append(c.assign(galat=gap["EXRATE"], **tag).rename_axis("kuartal").reset_index())
    return pd.DataFrame(rows), pd.concat(paths, ignore_index=True)


def fiscal_verdict(fr: pd.DataFrame) -> str:
    """Aturan a priori, dibaca berurutan: validitas persamaan FIS di (a), lalu (a), lalu (b); semuanya di semua de-tren."""
    ok = lambda name, col: bool(fr.loc[fr.varian == name, col].astype(bool).all())
    if not ok(FISCAL_MAIN, "valid"):
        return "persamaan fiskal tidak teridentifikasi"
    if not ok(FISCAL_MAIN, "fis_lolos"):
        return "tidak lolos"
    return "lolos" if ok(FISCAL_LAST, "fis_lolos") else "lolos, bergantung urutan"


def scaled_response(f: SVARFit, shock: str, resp: str, size: float, boot: np.ndarray | None = None) -> pd.DataFrame:
    """Respons `resp` (h = 0..PEAK_H) terhadap guncangan `shock` yang menaikkan `shock` sebesar `size` di dampak; persentil
    5/16/84/95 bila `boot` (`bootstrap_irf(f, reps, PEAK_H)`) ada, tiap ulangan diskalakan dengan dampaknya sendiri."""
    i, k = f.variables.index(resp), f.variables.index(shock)
    scale = lambda th: size * th[..., i, k] / np.asarray(th[..., 0, k, k])[..., None]
    out = pd.DataFrame({"shock": shock, "respons": resp, "h": range(PEAK_H + 1), "nilai": scale(irf(f, PEAK_H))})
    if boot is not None:
        q = np.percentile(scale(boot), [5, 16, 84, 95], axis=0)
        out = out.assign(**dict(zip(["p05", "p16", "p84", "p95"], q)))
    return out


def fiscal_report(levels: pd.DataFrame) -> pd.DataFrame:
    """Tulis output/…/svar_fiskal*.csv dan cetak putusan aturan a priori."""
    fr, hd = fiscal_runs(levels)
    fr.to_csv(OUT / "svar_fiskal.csv", index=False, float_format="%.6g")
    hd.to_csv(OUT / "svar_fiskal_hd.csv", index=False, float_format="%.6g")
    fits = {t: fiscal_fit(fiscal_data(levels, t)) for t in STAB_TRENDS}
    main = fits[BASELINE_2026["trend"]]
    boot = bootstrap_irf(main, 500, PEAK_H)
    ind = [x for x in INDICATORS if x[0] == "IRATE"] + [("FIS", r, h) for r in PREMIUM_RESPONSES for h in (0, 4, None)]
    ind += [(shock, "FIS", h) for shock in FISCAL_VALID for h in (0, 4)]
    fb = indicator_bands(main, indicators=ind, boot=boot)
    fb.to_csv(OUT / "svar_fiskal_indikator.csv", index=False, float_format="%.6g")
    bp = pd.concat([scaled_response(f, "IRATE", r, FISCAL_BP, boot if f is main else None).assign(de_tren=t)
                    for t, f in fits.items() for r in ("FIS", "IRATE")], ignore_index=True)
    bp.to_csv(OUT / "svar_fiskal_birate.csv", index=False, float_format="%.6g")
    print(f"\nKanal fiskal (FIS = bunga/pendapatan 4 kuartal; sampel {FISCAL_START}–{FISCAL_END}; lolos bila FIS ≥ "
          f"{PREMIUM_SHARE:g} galat REER {BRIDGE_HD_START}–{FISCAL_END}, tanda sama, modulus < 1, 3 de-tren, urutan (a)): "
          f"{fiscal_verdict(fr).upper()}")
    print("Cek validitas (dibaca lebih dulu): respons FIS terhadap guncangan 1 SD, h = 0..4")
    has = fr.varian.map(lambda n: FISCAL_RUNS[n][0] is not None)
    print(fr.loc[has, ["de_tren", "varian", "valid"] + [f"{s}→fis_{m}" for s in FISCAL_VALID for m in ("rata", "h4", "min")]]
          .round(3).to_string(index=False))
    print(fr[["de_tren", "varian", "n", "maks_modulus", "REER_galat", "REER_sendiri", "REER_ekst", "REER_fis",
              "fis_pangsa_galat", "fis_lolos", "p_F_REER", "p_LR_blok", "IRATE→EXRATE"]].round(3).to_string(index=False))
    print(fr.loc[has, ["de_tren", "varian", "fis→EXRATE_h0", "fis→EXRATE_h4", "fis→RGDPSA_h4", "fis→RGNESA_h4", "fis→IRATE_h4",
                       "tanda_REER_dampak"]].round(3).to_string(index=False))
    print(fb.round(3).to_string(index=False))
    print(f"\nRespons FIS (pp) terhadap BI Rate +{100 * FISCAL_BP:.0f} bp di dampak:\n"
          + bp[bp.respons == "FIS"].round(3).to_string(index=False))
    return fr


# ---------------------------------------------------------------- kepekaan awal sampel baseline

# Tanda IRATE→REER baseline berubah menurut awal sampel (ditemukan 2026-12-23). Keputusan pengguna 2026-12-23: dilaporkan di
# paper, dan skenario Fase 4 (b)/(c) dijalankan di semua awal sampel ini, bukan hanya baseline (metode-fase3.md). Tanggalnya
# sudah dipakai proyek ini untuk alasan lain sebelum kepekaan ini diketahui, jadi tidak dipilih dari hasilnya.
START_DATES = {"2003Q2": "baseline (awal data de-tren Hamilton)", "2005Q3": "BI rate menjadi suku bunga acuan",
               FISCAL_START: "sampel kanal fiskal", PREMIUM_START: "sampel kanal premi Indonesia"}
# guncangan → besaran di dampak. BI Rate +50 bp = skenario (b). REER −10 (log ×100) hanya satuan acuan bagi (c): model linear.
START_SHOCKS = {"IRATE": 0.5, "EXRATE": -10.0}
START_RESPONSES = ["EXRATE", "RGNESA", "RGDPSA", "CPIPI", "IRATE"]


def start_fits(levels: pd.DataFrame, trends: tuple[str, ...] = STAB_TRENDS, end: str = BRIDGE_END) -> dict:
    """{(de-tren, awal sampel): baseline 2026}; hanya awal sampel yang berbeda, de-tren tetap 2000Q1–`end`."""
    out = {}
    for trend in trends:
        d = prepare(levels, trend_sample=("2000Q1", end), dummies=BASE_DUMMIES, **{**BASELINE_2026, "trend": trend})
        for start in START_DATES:
            out[(trend, start)] = fit(d, drop_idle_dummies(baseline_spec_2026(), d, (start, end)), (start, end))
    return out


def start_responses(fits: dict, boots: dict | None = None) -> pd.DataFrame:
    """Respons START_RESPONSES terhadap START_SHOCKS, h = 0..PEAK_H; pita bila `boots` memuat kunci fit itu."""
    rows = [scaled_response(f, shock, r, size, (boots or {}).get(key)).assign(de_tren=key[0], awal=key[1])
            for key, f in fits.items() for shock, size in START_SHOCKS.items() for r in START_RESPONSES if r != shock]
    return pd.concat(rows, ignore_index=True)


def start_report(levels: pd.DataFrame, reps: int = 500) -> pd.DataFrame:
    """Tulis output/…/svar_awal_sampel*.csv. Bootstrap de-tren baseline, satu proses per awal sampel."""
    fits = start_fits(levels)
    ind = pd.DataFrame([{"de_tren": t, "awal": s, "alasan": START_DATES[s], "n": len(f.index), "maks_modulus": companion_max_modulus(f),
                         **{f"{q}→{r}": x for (q, r), x in indicator_values(f).items() if q == "IRATE"}} for (t, s), f in fits.items()])
    keys = [k for k in fits if k[0] == BASELINE_2026["trend"]]
    with ProcessPoolExecutor(len(keys)) as ex:
        boots = dict(zip(keys, ex.map(partial(bootstrap_irf, reps=reps, horizon=PEAK_H), [fits[k] for k in keys])))
    resp = start_responses(fits, boots)
    ind.to_csv(OUT / "svar_awal_sampel.csv", index=False, float_format="%.6g")
    resp.to_csv(OUT / "svar_awal_sampel_respons.csv", index=False, float_format="%.6g")
    print("\nKepekaan awal sampel baseline 2026 (nilai |respons| terbesar h ≤ 8, shock 1 SD):\n" + ind.round(3).to_string(index=False))
    h = resp[(resp.de_tren == BASELINE_2026["trend"]) & resp.h.isin([0, 1, 4, 8])]
    print("\nRespons Hamilton [p05; p95] terhadap BI Rate +50 bp dan REER −10:")
    print(h.assign(x=h.apply(lambda r: f"{r.nilai:.2f} [{r.p05:.2f}; {r.p95:.2f}]", axis=1))
          .pivot(index=["shock", "respons", "h"], columns="awal", values="x").to_string())
    return ind


# ---------------------------------------------------------------- pita terkoreksi bias (Kilian 1998), opsi


def _both_bands(f: SVARFit, reps: int, y: np.ndarray | None = None) -> pd.DataFrame:
    """Respons START_RESPONSES terhadap START_SHOCKS dengan pita bawaan (p05, p95) dan pita Kilian (k05, k95)."""
    rows = []
    boots = [bootstrap_irf(f, reps, PEAK_H, koreksi=x, y=y) for x in (False, True)]
    for shock, size in START_SHOCKS.items():
        for r in (r for r in START_RESPONSES if r != shock):
            a, b = (scaled_response(f, shock, r, size, boot) for boot in boots)
            rows.append(a[["shock", "respons", "h", "nilai", "p05", "p95"]].assign(k05=b["p05"], k95=b["p95"]))
    return pd.concat(rows, ignore_index=True)


def _coverage_chunk(args: tuple[SVARFit, int, int, int]) -> pd.DataFrame:
    dgp, nsim, reps, seed = args
    y, x_dum = _sample_arrays(dgp)
    benar = pd.concat([scaled_response(dgp, s, r, size) for s, size in START_SHOCKS.items() for r in START_RESPONSES if r != s])["nilai"].to_numpy()
    out = []
    for z in _bootstrap_paths(dgp, _residual_arrays(dgp, y, x_dum), y[:dgp.spec.p], x_dum, nsim, seed):
        t = _both_bands(_refit_arrays(dgp, z, x_dum), reps, z)
        out.append(t[["shock", "respons", "h"]].assign(bawaan=(t.p05 <= benar) & (benar <= t.p95), kilian=(t.k05 <= benar) & (benar <= t.k95),
                                                        lebar_bawaan=t.p95 - t.p05, lebar_kilian=t.k95 - t.k05))
    return pd.concat(out, ignore_index=True)


def band_coverage(fits: dict[str, SVARFit], nsim: int = 120, reps: int = 200, seed: int = 7, workers: int = 4) -> pd.DataFrame:
    """Cakupan aktual pita 90% bila data benar-benar dibangkitkan dari `fits` (nama → proses pembangkit)."""
    jobs = [(n, (f, nsim // workers, reps, seed + w)) for n, f in fits.items() for w in range(workers)]
    with ProcessPoolExecutor(workers) as ex:
        res = pd.concat([r.assign(dgp=n) for (n, _), r in zip(jobs, ex.map(_coverage_chunk, [a for _, a in jobs]))])
    return res[res.h > 0].groupby(["dgp", "shock", "respons", "h"], sort=False).mean().reset_index()


def band_report(levels: pd.DataFrame, reps: int = 500) -> pd.DataFrame:
    """Tulis output/…/svar_pita_{kilian,cakupan}.csv: pita bawaan vs Kilian di empat awal sampel, dan cakupan aktual keduanya."""
    base = BASELINE_2026["trend"]
    fits = {s: f for (_, s), f in start_fits(levels, (base,)).items()}
    with ProcessPoolExecutor(len(fits)) as ex:
        t = pd.concat([r.assign(awal=s) for s, r in zip(fits, ex.map(partial(_both_bands, reps=reps), fits.values()))], ignore_index=True)
        tilde = dict(zip(fits, ex.map(partial(bias_corrected, reps=reps), fits.values())))
    nol = lambda lo, hi: (lo > 0) | (hi < 0)
    t = t[t.h > 0].assign(bawaan_tanpa_nol=nol(t.p05, t.p95), kilian_tanpa_nol=nol(t.k05, t.k95), rasio_lebar=(t.k95 - t.k05) / (t.p95 - t.p05))
    main = fits[START_BASE := next(iter(START_DATES))]
    cov = band_coverage({"OLS": main, "terkoreksi": tilde[START_BASE]})
    t.to_csv(OUT / "svar_pita_kilian.csv", index=False, float_format="%.6g")
    cov.to_csv(OUT / "svar_pita_cakupan.csv", index=False, float_format="%.6g")
    print("\nModulus akar terbesar, OLS → terkoreksi bias:", {s: f"{companion_max_modulus(fits[s]):.3f} → {companion_max_modulus(tilde[s]):.3f}" for s in fits})
    print("\nPita 90%, h = 1..8 (jumlah sel tanpa nol; median rasio lebar Kilian/bawaan):\n" + t.groupby(["awal", "shock"]).agg(
        sel=("h", "size"), bawaan=("bawaan_tanpa_nol", "sum"), kilian=("kilian_tanpa_nol", "sum"), rasio=("rasio_lebar", "median")).round(2).to_string())
    beda = t[t.bawaan_tanpa_nol != t.kilian_tanpa_nol]
    print(f"\nSel yang berubah status: {len(beda)} dari {len(t)}\n" + beda.round(2).to_string(index=False))
    print("\nCakupan aktual pita nominal 90% (rata-rata atas guncangan × respons):\n"
          + cov.pivot_table(index="h", columns="dgp", values=["bawaan", "kilian"]).round(3).to_string())
    print(cov.groupby("dgp")[["bawaan", "kilian", "lebar_bawaan", "lebar_kilian"]].agg(["mean", "min"]).round(3).to_string())
    return t


# ---------------------------------------------------------------- gambar

LABEL = {"WRGDPSA": "World GDP", "COMM": "Commodity prices", "FEDFUNDS": "Fed funds rate", "TT": "Terms of trade",
         "REXPORT": "Real exports", "RGNESA": "Absorption", "RGDPSA": "GDP", "CPIPI": "CPI inflation",
         "IRATE": "SBI rate", "EXRATE": "REER"}
LEVEL_VARS = ["FEDFUNDS", "CPIPI", "IRATE"]   # poin persen; lainnya % (100·log)
# Nilai IRF yang disebut teks disertasi (Gbr 4.2–4.7; satuan log ×100). Hanya titik dengan horizon eksplisit.
# Besaran shock grafik tidak sama dengan SEE Lampiran 4.1, jadi titik ini acuan tanda & bentuk, bukan besaran.
DIS_IRF = {
    ("WRGDPSA", "REXPORT"): [(0, 0.6), (2, 0.7)], ("WRGDPSA", "RGDPSA"): [(0, -0.18), (1, -0.3)],
    ("WRGDPSA", "EXRATE"): [(0, -5.0)], ("WRGDPSA", "CPIPI"): [(1, 1.55), (4, -0.35)],
    ("COMM", "TT"): [(0, 1.3)], ("COMM", "REXPORT"): [(0, 1.6), (2, 3.3), (6, -1.0)],
    ("COMM", "RGDPSA"): [(0, 0.2), (3, 0.47)], ("COMM", "IRATE"): [(10, 0.43)],
    ("RGNESA", "RGNESA"): [(0, 1.0)], ("RGNESA", "RGDPSA"): [(5, 0.05)],
    ("IRATE", "IRATE"): [(0, 0.40)], ("IRATE", "RGNESA"): [(1, -0.19)], ("IRATE", "RGDPSA"): [(1, 0.075)],
    ("IRATE", "EXRATE"): [(1, 0.23)], ("IRATE", "CPIPI"): [(1, 0.06), (2, -0.14), (3, 0.09)],
}
IRF_PANELS = {
    "WRGDPSA": ["REXPORT", "RGDPSA", "EXRATE", "CPIPI"], "COMM": ["TT", "REXPORT", "RGDPSA", "IRATE"],
    "RGNESA": ["RGNESA", "RGDPSA", "IRATE", "CPIPI"], "IRATE": ["RGNESA", "RGDPSA", "EXRATE", "CPIPI"],
}


def plot_irf(irfs: dict[str, pd.DataFrame], path, horizon: int = 20, bands: pd.DataFrame | None = None) -> None:
    """Kisi shock × respons: tiap varian satu garis, titik disertasi sebagai belah ketupat.

    `bands` (keluaran irf_bands) diarsir dengan warna varian pertama: 68% lebih pekat, 90% lebih tipis."""
    import matplotlib.pyplot as plt
    from laut.plotstyle import COLORS, INK, MUTED, SURFACE, save, style

    fig, axes = plt.subplots(len(IRF_PANELS), 4, figsize=(7.2, 8.4), facecolor=SURFACE, sharex=True)
    for row, (shock, responses) in zip(axes, IRF_PANELS.items()):
        row[0].set_ylabel(f"{LABEL[shock]} shock", fontsize=8.5, color=INK, fontweight="bold")
        for ax, resp in zip(row, responses):
            style(ax)
            ax.axhline(0, color=MUTED, lw=0.6)
            if bands is not None:
                b = bands[(bands.shock == shock) & (bands.respons == resp) & (bands.h <= horizon)]
                ax.fill_between(b.h, b.p05, b.p95, color=COLORS[0], alpha=0.10, lw=0)
                ax.fill_between(b.h, b.p16, b.p84, color=COLORS[0], alpha=0.18, lw=0)
            for (name, df), c in zip(irfs.items(), COLORS):
                g = df[(df.shock == shock) & (df.respons == resp) & (df.h <= horizon)]
                ax.plot(g.h, g.nilai, color=c, lw=1.6, label=f"world GDP: {name}")
            for h, v in DIS_IRF.get((shock, resp), []):
                ax.plot(h, v, "D", ms=4.5, mfc=SURFACE, mec=INK, mew=1.1, label="dissertation (text values)")
            unit = "pp" if resp in LEVEL_VARS else "%"
            ax.set_title(f"{LABEL[resp]} ({unit})", fontsize=8, color=INK, loc="left")
    for ax in axes[-1]:
        ax.set_xlabel("quarters", fontsize=8, color=MUTED)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    keep = dict(zip(labels, handles))
    fig.suptitle("Chapter 4 SVAR replication, 2000Q4–2011Q3: responses to one-SD structural shocks",
                 fontsize=10, color=INK, x=0.01, ha="left", y=0.995)
    fig.legend(keep.values(), keep.keys(), loc="upper left", bbox_to_anchor=(0.005, 0.975), ncol=3, frameon=False,
               fontsize=8, labelcolor=INK)
    save(fig, path, "World GDP 'rupiah': partner GDP converted at current IDR rates, as in the dissertation (§3.5); "
                    "'volume': volume composite.\nShading: 68% and 90% residual-bootstrap bands for the rupiah variant "
                    "(500 draws). Diamonds: values quoted in the dissertation\ntext (Figs 4.2–4.7); figure shock sizes "
                    "differ from Appendix 4.1, so compare sign and shape only.",
         rect=(0, 0.06, 1, 0.95))


# ---------------------------------------------------------------- main

VARIANTS = {"rupiah": dict(wgdp="rupiah"), "volume": dict(wgdp="volume")}


def run_variant(levels: pd.DataFrame, name: str, spec: Spec | None = None) -> dict[str, pd.DataFrame]:
    f = fit(prepare(levels, **VARIANTS[name]), spec)
    cmp = compare_coefficients(f) if f.spec.name == "baseline" else None
    return {"fit": f, "koef": cmp, "stat": compare_statistics(f), "ringkas": summarize(cmp) if cmp is not None else None,
            "irf": irf_frame(f), "hd": hd_summary(f)}


def main_replikasi() -> None:
    """Semua perbandingan dengan disertasi, dari data beku."""
    levels = load_replication_levels()
    irfs = {}
    for name in VARIANTS:
        r = run_variant(levels, name)
        irfs[name] = r["irf"]
        for key in ("koef", "stat", "ringkas", "irf", "hd"):
            r[key].to_csv(OUT / f"svar_{key}_{name}.csv", index=False, float_format="%.6g")
        print(f"\n=== varian {name} ===")
        print(r["ringkas"].round(3).to_string(index=False))
        print(r["stat"][["persamaan", "see_dis", "see_kita", "rasio_see", "dw_dis", "dw_kita"]].round(3).to_string(index=False))
        hd = r["hd"]
        print("HD PDB (korelasi; disertasi WRGDP 0,735 / REXPORT 0,584 / COMM 0,313):")
        print(hd[hd.respons == "RGDPSA"].set_index("shock")[["korelasi", "pangsa_kov"]].round(3).T.to_string())
    f_rp = fit(prepare(levels, **VARIANTS["rupiah"]))
    bands = irf_bands(f_rp)
    bands.to_csv(OUT / "svar_irf_bands_rupiah.csv", index=False, float_format="%.6g")
    plot_irf(irfs, OUT / "svar_irf.png", bands=bands)
    dc = dumcomm_sensitivity(levels)
    dc.to_csv(OUT / "svar_dumcomm.csv", index=False, float_format="%.6g")
    print("\nJendela dummy COMM (impuls ⇒ se/SEE ≥ 1; disertasi 0,85 ⇒ bukan impuls):\n" + dc.round(3).to_string(index=False))
    suite, lr = identification_suite(levels)
    suite.to_csv(OUT / "svar_identifikasi.csv", index=False, float_format="%.6g")
    lr.to_csv(OUT / "svar_modelA_lr.csv", index=False, float_format="%.6g")
    print("\nModel-A (lag tak terestriksi), uji LR over-identifikasi:\n" + lr.round(3).to_string(index=False))
    print("\nSuite identifikasi (nilai IRF; tanda disertasi):")
    print(suite.pivot_table(index=["shock", "respons", "horizon"], columns=["identifikasi", "varian"], values="nilai",
                            sort=False).round(3).to_string())
    print(suite.groupby(["identifikasi", "varian"]).tanda_sama.agg(["sum", "count"]).to_string())


def main_ekstensi() -> None:
    """Sampel diperpanjang s.d. BRIDGE_END, dari data terbaru."""
    levels = load_levels()
    ext = extension_runs(levels, load_replication_levels())
    ext.to_csv(OUT / "svar_perpanjangan.csv", float_format="%.6g")
    print("\nPerpanjangan sampel (pendahuluan; de-tren linear, lihat catatan di PROGRESS):\n" + ext.round(3).to_string())
    br, kinks = bridge_runs(levels)
    br.to_csv(OUT / "svar_jembatan.csv", index=False, float_format="%.6g")
    pd.Series(kinks, name="patahan").to_csv(OUT / "svar_jembatan_patahan.csv", index_label="variabel")
    print(f"\nJembatan Fase 3 (WRGDP volume, s.d. {BRIDGE_END}; HD basis {pd.Period(BRIDGE_HD_START, 'Q') - 1}); "
          f"patahan kinked {kinks}:")
    print(br.drop(columns=[c for c in br.columns if c.startswith(("CPIPI_", "IRATE_"))]).round(2).to_string(index=False))
    ib = indicator_bands(baseline_2026(levels))
    ib.to_csv(OUT / "svar_baseline2026_indikator.csv", index=False, float_format="%.6g")
    print(f"\nBaseline 2026 {BASELINE_2026}, indikator IRF + pita bootstrap:\n" + ib.round(3).to_string(index=False))
    cv = covid_runs(levels)
    cv.to_csv(OUT / "svar_covid.csv", index=False, float_format="%.6g")
    print("\nGap COVID di de-tren Hamilton (baseline = gap 2020Q1–Q4):\n"
          + cv.set_index("varian").T.loc[lambda t: ~t.index.str.startswith(("CPIPI_", "IRATE_"))].round(3).to_string())
    inf = inflation_runs(levels)
    inf.to_csv(OUT / "svar_inflasi.csv", index=False, float_format="%.6g")
    print(f"\nPersamaan inflasi: sasaran BI vs level {INFL_SHIFT} (QLR, nilai kritis {QLR_CV}):")
    print(inf.pivot(index="varian", columns="de_tren", values=["aic_CPIPI", "cusum_p_CPIPI", "qlr_F"])
          .loc[list(INFL_VARIANTS)].round(3).to_string())
    rk = risk_runs(levels)
    rk.to_csv(OUT / "svar_premi_risiko.csv", index=False, float_format="%.6g")
    risk_ind = [*INDICATORS, *[("VIX", r, None) for r in RISK_RESPONSES]]
    rb = pd.concat([indicator_bands(risk_2026(levels, "VIX", RISK_EQS[k]), indicators=risk_ind).assign(kanal=k)
                    for k in RISK_BANDS], ignore_index=True)
    rb.to_csv(OUT / "svar_premi_risiko_indikator.csv", index=False, float_format="%.6g")
    print("\nPremi risiko global (VIX/BAA10Y di blok luar negeri):")
    print(rk[["de_tren", "varian", "kanal", "p_F_REER", "p_LR_blok", "risiko→EXRATE", "IRATE→EXRATE", "pangsa_REER_risiko",
              "REER_galat", "REER_sendiri", "REER_risiko", "REER_risiko_2008Q4"]].round(3).to_string(index=False))
    print(rb[rb.shock.isin(["IRATE", "VIX"])].round(3).to_string(index=False))
    en = energy_runs(levels)
    en.to_csv(OUT / "svar_energi.csv", index=False, float_format="%.6g")
    parts = ENERGY_SPLITS["minyak + non-BBM"]
    eb = indicator_bands(energy_2026(levels, parts), indicators=energy_indicators(list(parts)))
    eb.to_csv(OUT / "svar_energi_indikator.csv", index=False, float_format="%.6g")
    print(f"\nKanal energi (COMM dipecah; lolos bila OIL (+COAL) ≥ {ENERGY_SHARE:g} galat REER {BRIDGE_HD_START}–"
          f"{BRIDGE_END}, tanda sama, 3 de-tren):")
    print(en[["de_tren", "varian", "REER_galat", "REER_sendiri", "REER_COMM", "REER_OIL", "REER_COAL", "REER_NONFUEL",
              "energi_lolos", "OIL→TT", "OIL→EXRATE", "p_F_OIL@TT", "IRATE→EXRATE"]].round(3).to_string(index=False))
    print(eb.round(3).to_string(index=False))
    premium_report(levels)
    equity_report(levels)
    fiscal_report(levels)
    start_report(levels)
    st_eq, st_sys, st_cusum = stability_tests(levels)
    st_eq.to_csv(OUT / "svar_stabilitas.csv", index=False, float_format="%.6g")
    st_sys.to_csv(OUT / "svar_stabilitas_sistem.csv", index=False, float_format="%.6g")
    st_cusum.to_csv(OUT / "svar_stabilitas_cusum.csv", index=False, float_format="%.6g")
    print("\nUji stabilitas baseline 2026, LR sistem per blok (p):")
    print(st_sys.pivot_table(index=["sampel", "patahan", "uji"], columns=["blok", "de_tren"], values="p", sort=False)
          .round(3).to_string())
    print("OLS-CUSUM (p):\n" + st_cusum[st_cusum.sampel == "penuh"].pivot(index="persamaan", columns="de_tren",
                                                                          values="cusum_p").round(3).to_string())

BAGIAN = {"replikasi": main_replikasi, "ekstensi": main_ekstensi,
          # hanya satu kanal (semuanya sudah termasuk ekstensi): premi Indonesia (spread SUN−UST), premi ekuitas (q), fiskal
          "premi": lambda: premium_report(load_levels()), "ekuitas": lambda: equity_report(load_levels()),
          "fiskal": lambda: fiscal_report(load_levels()), "awal": lambda: start_report(load_levels()),
          # λ harian (instrumen EIDO, `laut.event.passthrough`) dibawa ke SVAR; tidak termasuk ekstensi
          "lambda": lambda: equity_lambda_report(load_levels()),
          # pita bootstrap terkoreksi bias (Kilian 1998) dibandingkan dengan pita bawaan; tidak termasuk ekstensi
          "pita": lambda: band_report(load_levels())}


def main(bagian: list[str] | None = None) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 180)
    for nama in bagian or ["replikasi", "ekstensi"]:
        BAGIAN[nama]()
    print(f"\n[OK] keluaran di {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    import sys
    main(sys.argv[1:])
