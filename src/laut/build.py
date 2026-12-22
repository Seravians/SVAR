"""Bangun dataset kuartalan SVAR Bab 4 (Zulfadin 2015) dari data/raw/ ke data/processed/.

Keluaran:
  data/processed/ch4_levels.csv      variabel dasar (sebelum detrending), 2000Q1–terakhir
  data/processed/ch4_coverage.csv    periode awal/akhir tiap variabel
  data/processed/ch4_levels_replikasi.csv   variabel Bab 4 dari vintage beku `REPL_RAW` (hanya untuk replikasi disertasi)
Detrending (regresi tren waktu) TIDAK dilakukan di sini karena bergantung pada sampel estimasi;
lihat `detrend()` yang dipakai di tahap model.
"""
from __future__ import annotations

import json
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
# Vintage beku untuk replikasi disertasi (unduhan 2026-10-19 s.d. 2026-11-02, hanya-baca; keputusan 2026-12-22). IMF
# merevisi neraca nasional Indonesia sejak 2008Q1 (impor riil s.d. ±3,6%), jadi data terbaru mengubah hasil replikasi.
REPL_RAW = ROOT / "data" / "vintage" / "2026-10"
REPL_FILE = "ch4_levels_replikasi.csv"

# Bobot perdagangan BIS 2008–2010 (disertasi §3.5), total 81,3%
PARTNER_WEIGHTS = {
    "chn": 16.3, "jpn": 15.7, "sgp": 13.7, "ea": 11.0,
    "usa": 10.1, "tha": 5.3, "kor": 5.1, "mys": 4.1,
}
BI7DRR_SPREAD = 1.25   # BI rate 6,50% → BI-7DRR 5,25% pada 19 Agu 2016, tanpa perubahan sikap kebijakan
# Kanal premi ekuitas (desain a priori metode-fase3.md 2026-11-04): indeks harga bulanan Yahoo, mata uang lokal,
# arsip `laut.equity` → data/raw/markets/yahoo_1mo_<nama>.csv. Sebaya bobot sama; (b) tanpa Korea/Taiwan (teknologi).
EQ_INDICES = {"ihsg": "^JKSE", "kospi": "^KS11", "taiex": "^TWII", "klci": "^KLSE", "sensex": "^BSESN"}
EQ_PEERS = ["kospi", "taiex", "klci", "sensex"]
EQ_PEERS_XT = ["klci", "sensex"]
# Urutan variabel SVAR (Tabel 4.1): blok luar negeri lalu domestik
CH4_VARS = ["WRGDPSA", "COMM", "FEDFUNDS", "TT", "REXPORT",
            "RGNESA", "RGDPSA", "CPIPI", "IRATE", "EXRATE"]


def load_raw(name: str, raw: Path | None = None) -> pd.Series:
    raw = RAW if raw is None else raw
    df = pd.read_csv(raw / f"{name}.csv")
    p = df["period"].astype(str)
    freq = "Q" if p.str.contains("Q").all() else ("Y" if p.str.fullmatch(r"\d{4}").all() else "M")
    s = pd.Series(df[name].values, index=pd.PeriodIndex(p, freq=freq), name=name)
    manifest = raw / "manifest.json"
    fetched = json.loads(manifest.read_text()).get(name, {}).get("fetched_utc") if manifest.exists() else None
    return drop_unfinished(s, fetched) if fetched else s


def drop_unfinished(s: pd.Series, fetched_utc: str) -> pd.Series:
    """Buang bulan/kuartal yang belum berakhir saat seri diunduh: sumber bisa sudah menerbitkan rata-rata sementaranya
    (IMF PCPS memuat 2026Q4 pada 22 Des 2026). Patokannya waktu unduh di manifest, bukan hari ini, jadi hasil build tetap
    deterministik. Seri tahunan tidak disaring (sasaran inflasi ditetapkan sebelum tahunnya berjalan)."""
    if s.index.freqstr.startswith("Y"):
        return s
    done = s.index.end_time < pd.Timestamp(fetched_utc).tz_convert("UTC").tz_localize(None)
    if not done.all():
        print(f"[INFO] {s.name}: {', '.join(s.index[~done].astype(str))} belum berakhir saat diunduh, tidak dipakai")
    return s[done]


def to_quarterly(s: pd.Series, how: str = "mean") -> pd.Series:
    """Bulanan -> kuartalan (rata-rata atau akhir periode). Kuartal yang belum lengkap 3 bulan dibuang."""
    if s.index.freqstr.startswith("Q"):
        return s
    g = s.groupby(s.index.asfreq("Q"))
    out = g.mean() if how == "mean" else g.last()
    return out[g.count() == 3]


def level_from_qoq(qoq_pct: pd.Series, yoy_pct: pd.Series) -> pd.Series:
    """Indeks level dari pertumbuhan q/q (%); sebelum q/q tersedia, mundur memakai pertumbuhan y/y (%).

    Untuk China: q/q SA tersedia mulai 2011Q1, y/y sejak 1999. level[t-4] = level[t] / (1 + yoy[t]/100).
    """
    qoq = qoq_pct.dropna()
    start = qoq.index.min()
    lvl = {start - 1: 100.0}
    for p, g in qoq.items():
        lvl[p] = lvl[p - 1] * (1 + g / 100)
    yoy = yoy_pct.dropna()
    p = start - 2
    while (p + 4) in lvl and (p + 4) in yoy.index:
        lvl[p] = lvl[p + 4] / (1 + yoy[p + 4] / 100)
        p -= 1
    return pd.Series(lvl).sort_index()


def composite_index(levels: dict[str, pd.Series], weights: dict[str, float]) -> pd.Series:
    """Indeks komposit berbasis pertumbuhan log tertimbang.

    Tiap kuartal: g_t = Σ w_i Δlog y_i,t / Σ w_i (hanya negara yang datanya tersedia), lalu dirantai.
    Ini menangani seri yang mulai/berakhir pada tanggal berbeda tanpa lompatan level.
    """
    dl = pd.DataFrame({k: np.log(v).diff() for k, v in levels.items()})
    w = pd.Series(weights)[dl.columns]
    avail = dl.notna()
    g = (dl.fillna(0) * w).sum(axis=1) / (avail * w).sum(axis=1)
    g = g[avail.any(axis=1)]
    return 100 * np.exp(g.cumsum())


TREND_METHODS = ("linear", "kinked", "hamilton", "hp")


def detrend(s: pd.Series, sample: tuple[str, str] | None = None, method: str = "linear",
            gap: tuple[str, str] | None = None) -> pd.Series:
    """Komponen siklus pada `sample`.

    - `linear`: residu regresi pada konstanta + tren linear (disertasi §3.7).
    - `kinked`: tren linear kontinu dengan satu patahan kemiringan; patahan dipilih dengan SSR minimum (trimming 15%).
      Tanggal patahan disimpan di `.attrs["kink"]`.
    - `hamilton`: filter regresi Hamilton (2018), h = 8, p = 4: residu yₜ₊₈ pada [1, yₜ, …, yₜ₋₃]. 11 observasi
      pertama hilang.
    - `hp`: filter Hodrick–Prescott dua sisi, λ = 1600 (pembanding; bias di ujung sampel).

    `gap` (mis. kuartal COVID): kuartal yang tidak ikut menaksir tren. Barisnya dibuang dari regresi tren, dan bila tren
    memakai nilainya sebagai input (lag Hamilton, filter HP) dipakai interpolasi linear antar-ujung gap. Siklus tetap
    dihitung di kuartal gap. Tanpa ini, guncangan sementara membelokkan tren dan pada filter Hamilton bergema h kuartal
    kemudian. Gap harus diapit data di kedua sisi.
    """
    y = (s.loc[sample[0]:sample[1]] if sample else s).dropna()
    t = np.arange(len(y), dtype=float)
    keep, yi = np.ones(len(y), dtype=bool), y
    if gap:
        inside = (y.index >= pd.Period(gap[0], "Q")) & (y.index <= pd.Period(gap[1], "Q"))
        keep, yi = ~inside, y.mask(inside).interpolate(limit_area="inside")
        if yi.isna().any():
            raise ValueError(f"gap {gap} harus diapit data di kedua sisi")
    if method == "linear":
        beta = np.polyfit(t[keep], y.values[keep], 1)
        return pd.Series(y.values - np.polyval(beta, t), index=y.index, name=s.name)
    if method == "kinked":
        trim = int(np.ceil(0.15 * len(y)))
        best = None
        for k in range(trim, len(y) - trim):
            X = np.column_stack([np.ones_like(t), t, np.maximum(t - k, 0)])
            beta, *_ = np.linalg.lstsq(X[keep], y.values[keep], rcond=None)
            e = y.values - X @ beta
            if best is None or e[keep] @ e[keep] < best[0]:
                best = (e[keep] @ e[keep], k, e)
        out = pd.Series(best[2], index=y.index, name=s.name)
        out.attrs["kink"] = str(y.index[best[1]])
        return out
    if method == "hamilton":
        h, p = 8, 4
        lags = pd.concat({j: yi.shift(h + j) for j in range(p)}, axis=1).dropna()
        X = np.column_stack([np.ones(len(lags)), lags.to_numpy()])
        est = keep[y.index.get_indexer(lags.index)]
        beta, *_ = np.linalg.lstsq(X[est], y.loc[lags.index].to_numpy()[est], rcond=None)
        return pd.Series(y.loc[lags.index].to_numpy() - X @ beta, index=lags.index, name=s.name)
    if method == "hp":
        from statsmodels.tsa.filters.hp_filter import hpfilter
        cycle, trend = hpfilter(yi.to_numpy(), lamb=1600)
        return pd.Series(cycle if gap is None else y.to_numpy() - trend, index=y.index, name=s.name)
    raise ValueError(f"metode de-tren tidak dikenal: {method}")


def build_ch4(raw: Path | None = None, extensions: bool = True) -> pd.DataFrame:
    """Tabel level Bab 4 dari `raw` (bawaan: data/raw/ terbaru). `extensions=False`: hanya variabel Bab 4, varian suku
    bunga/PDB dunia, dan dummy, tanpa kolom Fase 3 (dipakai untuk replikasi dari `REPL_RAW`)."""
    raw = RAW if raw is None else raw
    load = partial(load_raw, raw=raw)
    r = {n: load(n) for n in [
        "idn_gdp_real_sa", "idn_exp_real_sa", "idn_exp_nom_sa", "idn_imp_real_sa", "idn_imp_nom_sa",
        "idn_cpi", "commodity_all", "idn_reer", "idn_policy_rate", "idn_sbi_rate",
    ]}

    partners = {c: load(f"{c}_gdp_real_sa") for c in ["jpn", "sgp", "ea", "usa", "tha", "kor", "mys"]}
    partners["chn"] = level_from_qoq(load("chn_gdp_qoq_sa"), load("chn_gdp_yoy"))
    wgdp = composite_index(partners, PARTNER_WEIGHTS)
    # Varian rupiah (disertasi §3.5: PDB riil mitra "converted into billions Rupiah"): PDB tiap mitra dikali kurs
    # IDR per mata uang lokal (rata-rata kuartal, kurs berjalan) sebelum dikompositkan, sehingga memuat kurs rupiah.
    idr_usd = to_quarterly(load("idn_usd_rate"))
    idr_per_lcu = {c: idr_usd if c == "usa" else idr_usd / to_quarterly(load(f"{c}_usd_rate")) for c in partners}
    wgdp_idr = composite_index({c: (s * idr_per_lcu[c]).dropna() for c, s in partners.items()}, PARTNER_WEIGHTS)

    ffr = to_quarterly(load("fedfunds")) if (raw / "fedfunds.csv").exists() \
        else to_quarterly(load("us_policy_rate"))

    px_exp = r["idn_exp_nom_sa"] / r["idn_exp_real_sa"]
    px_imp = r["idn_imp_nom_sa"] / r["idn_imp_real_sa"]
    absorption = r["idn_gdp_real_sa"] - r["idn_exp_real_sa"] + r["idn_imp_real_sa"]

    # Suku bunga: disertasi memakai SBI 1 bulan (sampel 2000Q1–2011Q3) -> IRATE_SBI (IFS discount rate, s.d. 2013).
    # IRATE (untuk sampel diperpanjang) = SBI s.d. 2005Q2, lalu suku bunga kebijakan BI (BIS, rata-rata kuartal).
    # Pergantian BI rate -> BI-7DRR (19 Agu 2016) bukan pelonggaran; ditandai dummy D_BI7DRR.
    sbi = to_quarterly(r["idn_sbi_rate"])
    pol_bis = to_quarterly(r["idn_policy_rate"])
    pol = pd.concat([sbi.loc[:"2005Q2"], pol_bis.loc["2005Q3":]])
    # IRATE_ADJ: setara BI-7DRR. BI menyatakan BI-7DRR 5,25% (19 Agu 2016) setara BI rate 6,50%, jadi bulan s.d. Jul
    # 2016 dikurangi 1,25 pp sebelum dirata-ratakan per kuartal. Seri bulanan BIS = akhir bulan (Agu 2016 sudah 5,25).
    pol_m = pd.concat([r["idn_sbi_rate"].loc[:"2005-06"], r["idn_policy_rate"].loc["2005-07":]])
    pol_adj = to_quarterly(pol_m - BI7DRR_SPREAD * (pol_m.index <= pd.Period("2016-07", "M")))

    cpi = r["idn_cpi"]
    df = pd.DataFrame({
        "WRGDPSA": 100 * np.log(wgdp),
        "COMM": 100 * np.log(r["commodity_all"]),
        "FEDFUNDS": ffr,
        "TT": 100 * np.log(px_exp / px_imp),
        "REXPORT": 100 * np.log(r["idn_exp_real_sa"]),
        "RGNESA": 100 * np.log(absorption),
        "RGDPSA": 100 * np.log(r["idn_gdp_real_sa"]),
        "CPIPI": 400 * np.log(cpi / cpi.shift(1)),  # inflasi kuartalan disetahunkan (§3.5)
        "IRATE": pol,
        "EXRATE": 100 * np.log(to_quarterly(r["idn_reer"])),
    })[CH4_VARS]
    df["IRATE_SBI"] = sbi
    df["IRATE_ADJ"] = pol_adj
    df["WRGDPSA_IDR"] = 100 * np.log(wgdp_idr)
    df = df.loc["2000Q1":]
    df["D_2005Q4"] = (df.index == pd.Period("2005Q4")).astype(int)   # kenaikan BBM Okt 2005
    df["D_2008Q4"] = (df.index == pd.Period("2008Q4")).astype(int)   # runtuhnya harga komoditas
    df["D_BI7DRR"] = (df.index >= pd.Period("2016Q3")).astype(int)   # pergantian instrumen kebijakan
    if not extensions:
        return df
    # Sasaran inflasi IHK akhir tahun (titik, % yoy; PMK, ditetapkan sebelum tahunnya) berlaku untuk keempat kuartalnya
    df["CPI_TARGET"] = load("idn_inflation_target").reindex(df.index.asfreq("Y")).to_numpy()
    # Premi risiko global (Fase 3, `svar.with_risk`): rata-rata kuartal dari rata-rata bulanan; tidak di-de-tren
    df["VIX"] = 100 * np.log(to_quarterly(load("us_vix")))
    df["BAA10Y"] = to_quarterly(load("us_baa10y"))
    # Kanal energi (Fase 3, `svar.split_comm`): pecahan COMM, 100·log seperti COMM (de-tren di `svar.prepare`)
    for col, name in [("OIL", "commodity_oil"), ("NONFUEL", "commodity_nonfuel"), ("COAL", "commodity_coal")]:
        df[col] = 100 * np.log(load(name))
    # Premi Indonesia (Fase 3, desain a priori 2026-11-01, `svar.with_premium`): SUN 10 th DJPPR (rata-rata bulanan dari
    # kuotasi harian, `laut.sbn_benchmark`) − UST 10 th GS10 (rata-rata bulanan), keduanya dirata-ratakan per kuartal; pp,
    # tidak di-de-tren. Varian riil: dikurangi selisih inflasi IHK y/y (Indonesia − AS). Kosong sebelum 2007Q2.
    sun = load_sun10y()
    if sun is not None:
        df["SUN10Y"] = to_quarterly(sun)
        df["SPREAD_ID"] = df["SUN10Y"] - to_quarterly(load("us_gs10"))
        us_cpi = to_quarterly(fill_months(load("us_cpi"), US_CPI_GAPS))
        infl_gap = yoy_pct(cpi) - yoy_pct(us_cpi)
        df["SPREAD_ID_REAL"] = df["SPREAD_ID"] - infl_gap
    # Premi ekuitas (Fase 3, desain a priori 2026-11-04): q = rata-rata kuartalan [100·log IHSG − rata-rata 100·log
    # sebaya], mata uang lokal; diperlakukan sebagai variabel bertren (de-tren di tahap model, bukan di sini).
    eq = load_equity_monthly()
    if eq is not None:
        df["EQ_REL"] = eq_rel(eq, EQ_PEERS)
        df["EQ_REL_XT"] = eq_rel(eq, EQ_PEERS_XT)
    return df


def load_equity_monthly(folder: Path | None = None) -> dict[str, pd.Series] | None:
    """Close bulanan tiap indeks `EQ_INDICES` (PeriodIndex M). None bila arsip belum lengkap, supaya build tetap jalan
    tanpa kanal ini. Bulan ganda atau kosong di arsip = error (tidak diisi)."""
    folder = RAW / "markets" if folder is None else folder
    paths = {n: folder / f"yahoo_1mo_{n}.csv" for n in EQ_INDICES}
    if not all(p.exists() for p in paths.values()):
        return None
    out = {}
    for name, path in paths.items():
        df = pd.read_csv(path, dtype={"month": str})
        s = pd.Series(df["close"].to_numpy(), index=pd.PeriodIndex(df["month"], freq="M"), name=name)
        full = pd.period_range(s.index.min(), s.index.max(), freq="M")
        if s.index.duplicated().any() or len(full) != len(s) or s.isna().any():
            raise ValueError(f"{path.name}: bulan ganda, kosong, atau close kosong")
        out[name] = s.sort_index()
    return out


def eq_rel(px: dict[str, pd.Series], peers: list[str], home: str = "ihsg") -> pd.Series:
    """q kuartalan: rata-rata tiga bulan dari 100·log P_home − (1/J) Σ_j 100·log P_j (bobot sama). Bulan tanpa data
    untuk salah satu indeks dibuang, jadi kuartalnya juga dibuang (`to_quarterly` mensyaratkan 3 bulan)."""
    logs = pd.concat({n: 100 * np.log(px[n]) for n in [home, *peers]}, axis=1).dropna()
    return to_quarterly(logs[home] - logs[peers].mean(axis=1))


def yoy_pct(s: pd.Series) -> pd.Series:
    """Perubahan y/y (%) kuartalan menurut periode, bukan posisi: kuartal yang hilang tidak menggeser pembanding."""
    s = s.reindex(pd.period_range(s.index[0], s.index[-1], freq="Q"))
    return 100 * (s / s.shift(4) - 1)


# Bulan yang tidak pernah diterbitkan BLS (penutupan pemerintah AS Okt–Nov 2025: IHK Oktober 2025 tidak dikumpulkan).
US_CPI_GAPS = ("2025-10",)


def fill_months(s: pd.Series, gaps: tuple[str, ...]) -> pd.Series:
    """Isi bulan `gaps` (dan hanya itu) dengan interpolasi log-linear antartetangga; bulan kosong lain tetap kosong
    sehingga `to_quarterly` membuang kuartalnya. Error bila bulan itu ternyata sudah ada (sumber direvisi)."""
    full = s.reindex(pd.period_range(s.index[0], s.index[-1], freq="M"))
    for g in gaps:
        p = pd.Period(g, "M")
        if p in s.index:
            raise ValueError(f"{s.name}: {g} sudah tersedia di sumber; hapus dari daftar celah")
        full[p] = float(np.exp((np.log(full[p - 1]) + np.log(full[p + 1])) / 2))
    return full.dropna()


def load_sun10y() -> pd.Series | None:
    """Yield SUN 10 th seri benchmark, rata-rata bulanan (`data/processed/sun10y_bulanan.csv`, keluaran
    `laut.sbn_benchmark`). None bila file belum dibangun, supaya build tetap jalan tanpa kanal premi.

    Bulan terakhir di file dibuang: rata-ratanya bisa baru sebagian hari, dan `to_quarterly` hanya menghitung jumlah
    bulan. Bulan dianggap lengkap setelah ada kuotasi dari bulan sesudahnya. Jumlah hari tidak bisa jadi patokan (Juni
    2018 lengkap dengan 11 hari), begitu juga tanggal hari ini (file DJPPR diganti mingguan, jadi bisa tertinggal)."""
    path = PROC / "sun10y_bulanan.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path)
    s = pd.Series(df["yield_avg"].values, index=pd.PeriodIndex(df["month"], freq="M"), name="SUN10Y").sort_index()
    print(f"[INFO] SUN 10 th: {s.index[-1]} belum tentu lengkap, tidak dipakai (menunggu kuotasi bulan berikutnya)")
    return s.iloc[:-1]


def coverage(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({c: {"first": str(df[c].first_valid_index()), "last": str(df[c].last_valid_index()),
                             "n": int(df[c].notna().sum())} for c in CH4_VARS}).T


def annual_to_quarterly_stock(annual: pd.Series) -> pd.Series:
    """Stok akhir tahun -> kuartalan: nilai tahunan ditaruh di Q4, kuartal lain interpolasi log-linear."""
    q = pd.Series(annual.values, index=pd.PeriodIndex([f"{p.year}Q4" for p in annual.index], freq="Q"))
    full = pd.period_range(q.index.min(), q.index.max(), freq="Q")
    return np.exp(np.log(q).reindex(full).interpolate())


def splice(recent: pd.Series, older: pd.Series) -> pd.Series:
    """Sambung seri lama ke seri baru; seri lama diskala agar sama dengan seri baru di observasi pertama seri baru."""
    first = recent.first_valid_index()
    scaled = older * (recent[first] / older[first])
    return pd.concat([scaled.loc[:first - 1], recent.loc[first:]])


def build_ch5_inputs() -> pd.DataFrame:
    """Input tambahan Bab 5 (sebelum perhitungan gap BN/HP, yang dilakukan di tahap model)."""
    qeds = load_raw("idn_extdebt_qeds")
    debt = splice(qeds, annual_to_quarterly_stock(load_raw("idn_extdebt_ids")))
    usd = to_quarterly(load_raw("idn_usd_rate"))
    gdp_usd_4q = (load_raw("idn_gdp_nom_sa") / usd).rolling(4).sum()   # PDB US$ 4 kuartal terakhir
    df = pd.DataFrame({
        "EXTDEBT_USD_BN": debt / 1e9,
        "EXTDEBT_GDP": 100 * debt / gdp_usd_4q,
        "CREDIT_GDP": load_raw("idn_credit_bank"),
        "US_TBILL3M": to_quarterly(load_raw("us_tbill_3m")),
        "IDR_USD": usd,
    }).loc["2000Q1":]
    df["EXTDEBT_INTERP"] = (df.index < qeds.first_valid_index()).astype(int)  # 1 = dari IDS tahunan
    return df


def main() -> None:
    PROC.mkdir(parents=True, exist_ok=True)
    ch5 = build_ch5_inputs()
    ch5.to_csv(PROC / "ch5_inputs.csv", index_label="period", float_format="%.6f")
    print(ch5.drop(columns="EXTDEBT_INTERP").loc[["2000Q2", "2004Q4", "2005Q1", "2011Q4", "2026Q2"]].round(2).to_string(), "\n")
    df = build_ch4()
    df.to_csv(PROC / "ch4_levels.csv", index_label="period", float_format="%.6f")
    build_ch4(REPL_RAW, extensions=False).to_csv(PROC / REPL_FILE, index_label="period", float_format="%.6f")
    cov = coverage(df)
    cov.to_csv(PROC / "ch4_coverage.csv", index_label="variable")
    print(cov.to_string())
    full = df[CH4_VARS].dropna()
    print(f"\nSampel lengkap 10 variabel: {full.index.min()} – {full.index.max()} (n={len(full)})")


if __name__ == "__main__":
    main()
