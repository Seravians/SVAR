"""Event study pengumuman MSCI tentang Indonesia (metode-fase3.md opsi #1; Brown & Warner 1985).

Return harian total (Yahoo `adjclose`, dividen ETF ikut dihitung) dari EIDO (iShares MSCI Indonesia, USD) terhadap
EEM (MSCI EM, bobot Indonesia ≤ 1,2%) dan ACWI. Keempat pengumuman keluar setelah penutupan Jakarta dan NYSE, jadi
hari 0 = hari bursa pertama sesudah tanggal GMT pengumuman (sama untuk kedua bursa). IHSG (rupiah, kalender Jakarta)
memakai model pasar Dimson: EEM sesi AS sejak hari bursa Jakarta sebelumnya (sudah diketahui saat Jakarta buka; libur
di salah satu bursa ditangani `jakarta_factors`) dan sesi AS pada tanggal yang sama (sesudah Jakarta tutup).

Model pasar ditaksir di jendela bersih ESTIMATION (sebelum konsultasi free float MSCI akhir Okt 2025). Jendela 2026
memuat drift idiosinkratik Indonesia (EIDO −44% YTD per 20/10) yang akan terserap ke α. Pembanding: return disesuaikan
pasar (α = 0, β = 1). Uji: t Brown–Warner (σ residu jendela estimasi × √L) dan p empiris satu sisi (peringkat CAR di
antara jumlah residu L hari bergulir di jendela estimasi; kebal ekor tebal).

Tahap 2 (rupiah; desain a priori di metode-fase3.md): return rupiah = −100·Δlog JISDOR (negatif = melemah) terhadap
keranjang FX Asia FRED H.10 (KRW, MYR, THB, INR, SGD, TWD; rata-rata sederhana −100·Δlog). JISDOR = rata-rata tertimbang
transaksi 09.00–15.00 WIB, terbit 15.15 (sebelum 5/4/2021: 08.00–09.45, terbit 10.00; F458). H.10 siang New York terbit
sesudahnya, jadi strukturnya Dimson seperti IHSG. JISDOR hari 0 hanya memuat sebagian reaksi hari itu. Plasebo: MYR/THB/KRW/INR terhadap keranjang tanpa
dirinya sendiri.

Tahap 3 (`passthrough`; desain a priori 2026-12-23): λ = respons rupiah per 1% AR IHSG, instrumen AR EIDO di hari
pengumuman, inferensi randomisasi. `... -m laut.event passthrough` memakai arsip tanpa mengunduh.

Pemakaian: PYTHONPATH=src .venv/bin/python -m laut.event
  → data/raw/markets/yahoo_adj_<aset>.csv (date,close,adjclose), fred_<id>.csv (date,value),
    output/YYYY-MM-DD/event_*.csv. JISDOR dibaca dari bi_jisdor.csv (`laut.markets`, riwayat: `jisdor-history`).
"""
from __future__ import annotations

import io
import json
import time
from datetime import date

import numpy as np
import pandas as pd

from laut.markets import OUT as MARKETS, YAHOO, merge_csv
from laut.sources import FRED, ROOT, _get

# Plasebo: ETF negara ASEAN/Asia Selatan (USD) dengan model pasar yang sama; pengumuman MSCI Indonesia seharusnya
# tidak menghasilkan AR di sana (kecuali penularan regional).
PLACEBO = ["THD", "EPHE", "EWM", "INDA"]
SYMBOLS = {"EIDO": "EIDO", "EEM": "EEM", "ACWI": "ACWI", "IHSG": "^JKSE", **{p: p for p in PLACEBO}}
US_ASSETS = ["EIDO", "EEM", "ACWI", *PLACEBO]
SBN = ROOT / "data" / "processed" / "sbn_kepemilikan_harian.csv"   # `laut.djppr`
JISDOR = MARKETS / "bi_jisdor.csv"                                  # `laut.markets` (+ `jisdor-history`)
# Kurs H.10 FRED (mata uang per US$). PHP tidak tersedia di FRED.
FX_BASKET = {"KRW": "DEXKOUS", "MYR": "DEXMAUS", "THB": "DEXTHUS", "INR": "DEXINUS", "SGD": "DEXSIUS",
             "TWD": "DEXTAUS"}
FX_PLACEBO = ["MYR", "THB", "KRW", "INR"]
FX_ASSETS = ["RUPIAH", *FX_PLACEBO]
# Tanggal = hari GMT pengumuman MSCI (semua setelah penutupan NYSE). Sumber: app2.msci.com / ir.msci.com (ledger F035).
# 2025-10-24: dokumen konsultasi free float (bertanggal Sep 2025) baru ramai diberitakan; pasar Jakarta bereaksi Senin
# 27/10/2025 (Bloomberg), jadi tanggalnya = Jumat sebelumnya agar hari 0 = 27/10. 2026-05-12: May Index Review (6 saham
# Standard + 13 Small Cap dihapus; diumumkan setelah NYSE tutup, Jakarta bereaksi 13/5).
EVENTS = {
    "2025-10-24": "konsultasi free float KSEI tersiar; Jakarta bereaksi 27/10/2025 (dokumen bertanggal Sep 2025)",
    "2026-01-27": "hasil konsultasi free float: pembekuan + ancaman EM→FM (21:24 GMT)",
    "2026-04-20": "pembaruan free float: pembekuan diteruskan, saham HSC dihapus (20:04 GMT)",
    "2026-05-12": "May 2026 Index Review: 6 saham Standard + 13 Small Cap Indonesia dihapus",
    "2026-06-23": "MCR 2026: tetap EM, peringatan konsultasi EM→FM bila tak ada kemajuan s.d. Nov (≈21:40 GMT)",
    "2026-10-15": "konsultasi EM→Standalone (20:40 GMT)",
    # Diumumkan 11/11 setelah close AS = pagi 12/11 WIB, efektif 1/12 (F295). Perancu: Wapres Gibran mengundurkan diri
    # pada hari reaksi Jakarta yang sama (12/11), jadi CAR hari 0 tidak bisa dikaitkan ke MSCI saja.
    "2026-11-11": "November 2026 Index Review: BRPT + BRMS keluar dari Standard (BRMS ke Small Cap), 7 saham keluar "
                  "dari Small Cap, tanpa penambahan Standard; efektif 1/12/2026",
}
# Patahan metodologi seri harga per aset: tanggal = hari bursa pertama dengan aturan baru, jadi return hari itu (close
# sebelumnya → close tanggal itu) sudah melintasi patahan. Jendela CAR yang memuat return itu ditandai di kolom
# `patahan`, tidak dibuang: model pasar ditaksir dengan komposisi lama.
BREAKS = {
    "IHSG": {"2026-11-02": "81 saham HSC keluar dari konstituen setelah close 30/10, level tidak di-rebase "
                           "(F279, F286)"},
}
ESTIMATION = ("2024-10-01", "2025-09-30")   # ±250 hari bursa, berakhir sebelum konsultasi free float (akhir Okt 2025)
WINDOWS = [(-20, -1), (-5, -1), (0, 0), (0, 1), (0, 5), (0, 20)]
MODELS = {  # aset: {nama model: faktor}; faktor IHSG dipetakan ke kalender Jakarta oleh `jakarta_factors`
    "EIDO": {"pasar EEM": ["EEM"], "pasar ACWI": ["ACWI"], "disesuaikan EEM": None},
    "IHSG": {"Dimson EEM": ["EEM_prev", "EEM_same"], "disesuaikan EEM": None},
    **{p: {"plasebo, pasar EEM": ["EEM"]} for p in PLACEBO},
    "RUPIAH": {"Dimson FX Asia": ["ASIAFX_prev", "ASIAFX_same"], "rata-rata konstan": [],
               "disesuaikan FX Asia": None},
    **{c: {"plasebo, Dimson FX Asia": ["ASIAFX_prev", "ASIAFX_same"]} for c in FX_PLACEBO},
}


def yahoo_adjusted(sym: str, rng: str = "5y") -> pd.DataFrame:
    """Close dan adjclose harian (tanggal bursa lokal). Yahoo menghitung ulang adjclose lama tiap ada dividen baru,
    jadi `merge_csv` (nilai baru menggantikan) menjaga arsip konsisten."""
    res = json.loads(_get(YAHOO.format(sym=sym.replace("^", "%5E"), rng=rng)))["chart"]["result"][0]
    ts = pd.to_datetime(pd.Series(res["timestamp"]) + res["meta"]["gmtoffset"], unit="s")
    df = pd.DataFrame({"date": ts.dt.date.astype(str), "close": res["indicators"]["quote"][0]["close"],
                       "adjclose": res["indicators"]["adjclose"][0]["adjclose"]})
    return df.dropna(subset=["adjclose"]).drop_duplicates("date", keep="last")


def fred_daily(sid: str) -> pd.DataFrame:
    """Seri harian FRED (date,value). Hari libur (nilai '.') dibuang, jadi Δlog sesudahnya mencakup beberapa hari."""
    df = pd.read_csv(io.StringIO(_get(FRED.format(sid=sid))))
    df.columns = ["date", "value"]
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    return df.dropna()


def fetch() -> None:
    MARKETS.mkdir(parents=True, exist_ok=True)
    for name, sym in SYMBOLS.items():
        df = merge_csv(MARKETS / f"yahoo_adj_{name.lower()}.csv", yahoo_adjusted(sym), ["date"])
        print(f"[OK] {name:5s} {df['date'].iloc[0]} – {df['date'].iloc[-1]} (n={len(df)})")
        time.sleep(0.5)
    for cur, sid in FX_BASKET.items():
        df = merge_csv(MARKETS / f"fred_{sid.lower()}.csv", fred_daily(sid), ["date"])
        print(f"[OK] {cur:5s} {df['date'].iloc[0]} – {df['date'].iloc[-1]} (n={len(df)}; FRED {sid})")


def load_returns() -> dict[str, pd.Series]:
    """Log-return ×100 tiap aset di kalender bursanya sendiri. Kurs: return mata uang terhadap US$ (−Δlog kurs per
    US$), jadi negatif = melemah, searah dengan saham."""
    out = {}
    for name in SYMBOLS:
        px = pd.read_csv(MARKETS / f"yahoo_adj_{name.lower()}.csv", index_col="date", parse_dates=True)["adjclose"]
        out[name] = 100 * np.log(px).diff().dropna()
    jisdor = pd.read_csv(JISDOR, index_col="date", parse_dates=True)["idr_per_usd"]
    out["RUPIAH"] = -100 * np.log(jisdor).diff().dropna()
    for cur, sid in FX_BASKET.items():
        px = pd.read_csv(MARKETS / f"fred_{sid.lower()}.csv", index_col="date", parse_dates=True)["value"]
        out[cur] = -100 * np.log(px).diff().dropna()
    return out


def fx_basket(ret: dict[str, pd.Series], exclude: str | None = None) -> pd.Series:
    """Rata-rata sederhana return FX Asia per tanggal H.10 (mata uang yang ada pada tanggal itu), tanpa `exclude`
    (plasebo *leave-one-out*)."""
    cols = [ret[c] for c in FX_BASKET if c != exclude and c in ret]
    return pd.concat(cols, axis=1, sort=True).mean(axis=1).rename("ASIAFX")


def jakarta_factors(us: pd.Series, jkt_index: pd.DatetimeIndex) -> pd.DataFrame:
    """Return AS di kalender Jakarta. `_prev` = jumlah sesi AS sejak hari bursa Jakarta sebelumnya (inklusif, karena sesi
    itu berlangsung setelah Jakarta tutup) sampai sebelum tanggal itu; `_same` = sesi AS tanggal itu (0 bila AS libur).

    Di hari biasa `_prev` = satu sesi AS terakhir. Setelah AS libur `_prev` = 0 (tidak ada sesi baru, jadi sesi lama tidak
    dihitung dua kali), dan setelah Jakarta libur semua sesi AS selama libur dijumlahkan, sama dengan rentang return
    Jakarta. Hari Jakarta pertama tidak punya pendahulu: dipakai satu sesi AS terakhir. NaN sebelum data AS mulai."""
    cum = np.concatenate([[0.0], us.cumsum().to_numpy()])
    n = us.index.searchsorted(jkt_index, side="left")                 # jumlah sesi AS sebelum tiap tanggal Jakarta
    start = np.concatenate([np.clip(n[:1] - 1, 0, None), n[:-1]])
    prev = pd.Series(np.where(n > 0, cum[n] - cum[start], np.nan), index=jkt_index)
    same = us.reindex(jkt_index).fillna(0.0)
    return pd.DataFrame({f"{us.name}_prev": prev, f"{us.name}_same": same})


def frame(ret: dict[str, pd.Series], asset: str) -> pd.DataFrame:
    """Return aset + semua faktor di kalender aset itu."""
    y = ret[asset].rename(asset)
    if asset in FX_ASSETS:
        # H.10 terbit mingguan dengan jeda: setelah tanggal H.10 terakhir, `_same` akan diisi 0 dan `_prev` mengulang
        # nilai lama, jadi sampel dipotong di tanggal itu sampai FRED diperbarui.
        basket = fx_basket(ret, exclude=asset)
        y = y.loc[:basket.index[-1]]
        return pd.concat([y, jakarta_factors(basket, y.index)], axis=1).dropna()
    if asset in US_ASSETS:
        return pd.concat([y] + [ret[f].rename(f) for f in ("EEM", "ACWI") if f != asset], axis=1).dropna()
    return pd.concat([y, jakarta_factors(ret["EEM"].rename("EEM"), y.index)], axis=1).dropna()


def market_model(df: pd.DataFrame, asset: str, factors: list[str] | None,
                 est: tuple[str, str] = ESTIMATION) -> tuple[pd.Series, pd.Series, float]:
    """(koefisien, residu di jendela estimasi, σ residu). `factors` None = disesuaikan pasar (α = 0, β = 1 ke EEM)."""
    e = df.loc[est[0]:est[1]]
    if factors is None:
        resid = e[asset] - _market(e)
        return pd.Series({"const": 0.0}), resid, float(resid.std(ddof=1))
    X = np.column_stack([np.ones(len(e)), e[factors].to_numpy()])
    beta, *_ = np.linalg.lstsq(X, e[asset].to_numpy(), rcond=None)
    resid = e[asset] - X @ beta
    return pd.Series(beta, ["const", *factors]), resid, float(np.sqrt(resid @ resid / (len(e) - X.shape[1])))


def _market(df: pd.DataFrame) -> pd.Series:
    """Return pasar di kalender aset: EEM (AS), atau EEM/keranjang FX Asia sesi sebelumnya + sesi tanggal yang sama."""
    for m in ("EEM", "ASIAFX"):
        if m in df:
            return df[m]
        if f"{m}_prev" in df:
            return df[f"{m}_prev"] + df[f"{m}_same"]
    raise KeyError("Faktor pasar (EEM/ASIAFX) tidak ada di frame")


def abnormal(df: pd.DataFrame, asset: str, factors: list[str] | None, coef: pd.Series) -> pd.Series:
    if factors is None:
        return df[asset] - _market(df)
    return df[asset] - coef["const"] - df[factors].to_numpy() @ coef[factors].to_numpy()


def empirical_p(resid: pd.Series, car: float, length: int) -> float:
    """P(jumlah residu L hari bergulir ≤ CAR) di jendela estimasi; satu sisi (bawah), dengan koreksi +1."""
    sums = resid.rolling(length).sum().dropna().to_numpy()
    return float((np.sum(sums <= car) + 1) / (len(sums) + 1))


def event_day(index: pd.DatetimeIndex, event: str) -> int:
    """Posisi hari 0: hari bursa pertama setelah tanggal GMT pengumuman (pengumuman keluar setelah bursa tutup)."""
    return int(index.searchsorted(pd.Timestamp(event), side="right"))


def crossed_breaks(index: pd.DatetimeIndex, lo: int, hi: int, breaks) -> str:
    """Tanggal patahan (`BREAKS`) yang return-nya masuk ke posisi `lo..hi` (inklusif), dipisah ';'; '' bila tidak ada."""
    return ";".join(b for b in sorted(breaks) if index[lo] <= pd.Timestamp(b) <= index[hi])


def _car_rows(ar: pd.Series, raw: pd.Series, resid: pd.Series, sigma: float, events: dict[str, str],
              windows: list[tuple], breaks=()) -> list[dict]:
    """CAR per peristiwa × jendela. Jendela dipotong di data terakhir (`L` = hari yang benar-benar ada). `patahan` =
    patahan metodologi seri (`BREAKS`) yang jatuh di dalam jendela."""
    rows = []
    for ev, label in events.items():
        t0 = event_day(ar.index, ev)
        if t0 >= len(ar):
            continue
        for a, b in windows:
            lo, hi = t0 + a, min(t0 + b, len(ar) - 1)
            if lo < 0 or hi < lo:
                continue
            car, n = float(ar.iloc[lo:hi + 1].sum()), hi - lo + 1
            rows.append({"peristiwa": ev, "hari0": ar.index[t0].date(), "jendela": f"[{a:+d},{b:+d}]", "L": n,
                         "dari": ar.index[lo].date(), "sampai": ar.index[hi].date(),
                         "return": float(raw.iloc[lo:hi + 1].sum()), "CAR": car,
                         "t_BW": car / (sigma * np.sqrt(n)), "p_empiris": empirical_p(resid, car, n), "sigma": sigma,
                         "patahan": crossed_breaks(ar.index, lo, hi, breaks), "keterangan": label})
    return rows


def event_table(ret: dict[str, pd.Series], events: dict[str, str] = EVENTS, windows: list[tuple] = WINDOWS,
                est: tuple[str, str] = ESTIMATION) -> pd.DataFrame:
    """CAR per aset × model × peristiwa × jendela (log-return ×100)."""
    rows = []
    for asset, models in MODELS.items():
        if asset not in ret:
            continue
        df = frame(ret, asset)
        for model, factors in models.items():
            coef, resid, sigma = market_model(df, asset, factors, est)
            ar = abnormal(df, asset, factors, coef)
            b = {f"b_{k}": v for k, v in coef.items()}
            rows += [{"aset": asset, "model": model, **r, **b}
                     for r in _car_rows(ar, df[asset], resid, sigma, events, windows, BREAKS.get(asset, {}))]
    return pd.DataFrame(rows)


def sbn_foreign_change(path=SBN) -> pd.Series:
    """Δ harian kepemilikan SBN non-residen (Rp T; DJPPR, kalender Jakarta). Δ posisi ≠ arus murni: jatuh tempo ikut."""
    d = pd.read_csv(path, parse_dates=["date"])
    return d[d.kelompok == "non_residen"].set_index("date")["total"].sort_index().diff().dropna()


def flow_table(flow: pd.Series, events: dict[str, str] = EVENTS, windows: list[tuple] = WINDOWS,
               est: tuple[str, str] = ESTIMATION) -> pd.DataFrame:
    """Seperti `event_table` untuk Δ posisi (Rp T) dengan model rata-rata konstan di jendela estimasi."""
    e = flow.loc[est[0]:est[1]]
    mu = float(e.mean())
    rows = _car_rows(flow - mu, flow, e - mu, float(e.std(ddof=1)), events, windows)
    return pd.DataFrame([{"aset": "SBN non-residen (Rp T)", "model": "rata-rata konstan", **r, "b_const": mu}
                         for r in rows])


def ytd_share(ret: dict[str, pd.Series], asset: str = "EIDO", model: str = "pasar EEM", start: str = "2026-01-01",
              days: tuple[int, int] = (0, 1)) -> dict:
    """Bagian AR kumulatif sejak `start` yang jatuh di jendela `days` sekitar pengumuman sejak `start`."""
    df = frame(ret, asset)
    factors = MODELS[asset][model]
    coef, _, _ = market_model(df, asset, factors)
    ar = abnormal(df, asset, factors, coef).loc[start:]
    idx = set()
    for ev in EVENTS:
        if pd.Timestamp(ev) < pd.Timestamp(start):
            continue
        t0 = event_day(ar.index, ev)
        idx.update(range(t0 + days[0], min(t0 + days[1], len(ar) - 1) + 1))
    on = float(ar.iloc[sorted(idx)].sum())
    return {"aset": asset, "model": model, "awal": start, "akhir": ar.index[-1].date(), "n_hari": len(ar),
            "AR_kumulatif": float(ar.sum()), "AR_hari_peristiwa": on, "n_hari_peristiwa": len(idx),
            "AR_lainnya": float(ar.sum()) - on,
            "patahan": crossed_breaks(ar.index, 0, len(ar) - 1, BREAKS.get(asset, {}))}


# ---------------------------------------------------------------- tahap 3: λ saham → rupiah

# Desain a priori metode-fase3.md (2026-12-23, disetujui sebelum estimasi). 27/10/2025 (tanggal dipilih dari reaksi pasar)
# hanya kepekaan; 12/11/2026 (Wapres mundur) dikeluarkan.
PASS_EVENTS = ["2026-01-27", "2026-04-20", "2026-05-12", "2026-06-23", "2026-10-15"]
PASS_EXTRA = "2025-10-24"
PASS_H, PASS_HORIZONS = 5, (0, 1, 5, 10, 20)
PASS_GAP, PASS_DRAWS, PASS_SEED, PASS_LEVEL = 15, 4000, 20261223, 0.90
PASS_GRID = np.round(np.arange(-1000, 1001) / 1000, 3)
PASS_POOL_2026 = ("2025-10-01", "2026-11-30")


def mean_path(ar: pd.Series, days: pd.DatetimeIndex, lo: int, hi: int) -> np.ndarray:
    """Rata-rata AR kumulatif hari lo..hi (relatif terhadap hari 0 di `days`) di kalender `ar`; NaN bila jendela keluar data."""
    pos, x = ar.index.searchsorted(days, side="left"), ar.to_numpy()
    return np.array([np.cumsum(x[p + lo:p + hi + 1]).mean() if p + lo >= 0 and p + hi < len(x) else np.nan for p in pos])


def placebo_sets(pos: np.ndarray, k: int, rng: np.random.Generator, n: int = PASS_DRAWS, gap: int = PASS_GAP) -> np.ndarray:
    """(n, k) indeks ke `pos` (posisi hari bursa yang boleh dipakai), jarak antarhari ≥ `gap` hari bursa; urutan acak."""
    out, got = [], 0
    while got < n:
        draw = rng.integers(len(pos), size=(20000, k))
        ok = np.diff(np.sort(pos[draw], axis=1), axis=1).min(axis=1) >= gap if k > 1 else np.ones(len(draw), bool)
        out.append(draw[ok])
        got += int(ok.sum())
    return np.concatenate(out)[:n]


def wald_ar(r: np.ndarray, i: np.ndarray, z: np.ndarray, r_pl: np.ndarray, i_pl: np.ndarray, sets: np.ndarray,
            grid: np.ndarray = PASS_GRID) -> dict:
    """λ = Σzr/Σzi dengan selang dari inversi uji Anderson–Rubin randomisasi: S(λ0) = Σz(r − λ0·i) dibandingkan dengan
    S di himpunan hari plasebo `sets` (sahih walau instrumen lemah)."""
    sr, si = r_pl[sets] @ z, i_pl[sets] @ z
    num, den = float(z @ r), float(z @ i)
    lam = num / den

    def p_value(l0):
        s = sr - np.multiply.outer(np.atleast_1d(l0), si)
        m = s.mean(axis=1, keepdims=True)
        obs = np.abs(num - np.atleast_1d(l0) * den - m[:, 0])[:, None]
        return ((np.abs(s - m) >= obs - 1e-12).sum(axis=1) + 1) / (len(sets) + 1)
    ok = grid[p_value(grid) >= 1 - PASS_LEVEL]
    lo, hi = (float(ok.min()), float(ok.max())) if len(ok) else (np.nan, np.nan)
    return {"lambda": lam, "se": float((sr - lam * si).std() / abs(den)), "lo90": lo, "hi90": hi, "p_nol": float(p_value(0.0)[0]),
            "selang_utuh": bool(len(ok) and len(ok) == round((hi - lo) / 0.001) + 1), "n_efektif": float((z @ z) ** 2 / (z ** 4).sum())}


def abnormal_series(ret: dict[str, pd.Series], asset: str, model: str) -> pd.Series:
    df, factors = frame(ret, asset), MODELS[asset][model]
    return abnormal(df, asset, factors, market_model(df, asset, factors)[0])


def pool_days(index: pd.DatetimeIndex, horizon: int, pool: str = "estimasi") -> np.ndarray:
    """Posisi hari plasebo di kalender IHSG. `estimasi`: jendela −5..horizon seluruhnya di ESTIMATION. `2026`: PASS_POOL_2026
    tanpa hari yang jendela 0..horizon-nya beririsan dengan jendela peristiwa mana pun di EVENTS."""
    lo, hi = ESTIMATION if pool == "estimasi" else PASS_POOL_2026
    pos = np.arange(index.searchsorted(pd.Timestamp(lo)) + 5, index.searchsorted(pd.Timestamp(hi), side="right") - horizon)
    if pool != "estimasi":
        ev = np.array([event_day(index, e) for e in EVENTS])
        pos = pos[(np.abs(pos[:, None] - ev) > horizon).all(axis=1)]
    return pos


def passthrough(ret: dict[str, pd.Series], events: list[str] = PASS_EVENTS, horizon: int = PASS_H, z_from: str = "EIDO",
                fx: str = "RUPIAH", fx_model: str = "Dimson FX Asia", pool: str = "estimasi", pre: str | None = None) -> dict:
    """Satu varian λ. `z_from`: `EIDO` (utama), `IHSG`, atau `tanda` (−1). `pre` = `rupiah`/`saham`: pembilang diganti jalur
    hari −5..−1 aset itu (cek antisipasi; penyebut tetap Σz·Ī utama, jadi hanya p_nol yang bermakna)."""
    ihsg, hasil = abnormal_series(ret, "IHSG", "Dimson EEM"), abnormal_series(ret, fx, fx_model)
    eido = abnormal_series(ret, "EIDO", "pasar EEM")
    days = ihsg.index[[event_day(ihsg.index, e) for e in events]]
    z = {"EIDO": lambda: np.array([eido.iloc[event_day(eido.index, e)] for e in events]),
         "IHSG": lambda: ihsg.loc[days].to_numpy(), "tanda": lambda: -np.ones(len(events))}[z_from]()
    pos = pool_days(ihsg.index, horizon, pool)
    pl = ihsg.index[pos]
    y, (lo, hi) = (ihsg if pre == "saham" else hasil), ((-5, -1) if pre else (0, horizon))
    r, i, r_pl, i_pl = mean_path(y, days, lo, hi), mean_path(ihsg, days, 0, horizon), mean_path(y, pl, lo, hi), \
        mean_path(ihsg, pl, 0, horizon)
    if any(np.isnan(x).any() for x in (r, i, r_pl, i_pl)):
        raise ValueError(f"jendela keluar data: H = {horizon}, {fx}, kumpulan {pool}")
    sets = placebo_sets(pos, len(events), np.random.default_rng(PASS_SEED))
    out = {"H": horizon, "n": len(events), **wald_ar(r, i, z, r_pl, i_pl, sets)}
    # identifikasi kedua (Rigobon & Sack 2004): selisih momen kedua hari peristiwa − hari kontrol
    out["lambda_het"] = float(((r * i).mean() - (r_pl * i_pl).mean()) / ((i * i).mean() - (i_pl * i_pl).mean()))
    if pre:
        out.update({"lo90": np.nan, "hi90": np.nan, "lambda_het": np.nan})
    return out


def passthrough_table(ret: dict[str, pd.Series]) -> pd.DataFrame:
    """Semua varian terdaftar: horizon, leave-one-out, z alternatif, 27/10/2025, model rupiah, kumpulan plasebo 2026, cek
    antisipasi, dan mata uang plasebo."""
    runs = [("utama", f"H = {h}", dict(horizon=h)) for h in PASS_HORIZONS]
    runs += [("leave-one-out", f"tanpa {e}", dict(events=[x for x in PASS_EVENTS if x != e])) for e in PASS_EVENTS]
    runs += [("kepekaan", "z = −1", dict(z_from="tanda")), ("kepekaan", "z dari IHSG", dict(z_from="IHSG")),
             ("kepekaan", "dengan 27/10/2025", dict(events=[PASS_EXTRA, *PASS_EVENTS])),
             ("kepekaan", "rupiah rata-rata konstan", dict(fx_model="rata-rata konstan")),
             ("kepekaan", "plasebo 2026", dict(pool="2026"))]
    runs += [("antisipasi", f"{a} hari −5..−1", dict(pre=a)) for a in ("rupiah", "saham")]
    runs += [("plasebo FX", c, dict(fx=c, fx_model="plasebo, Dimson FX Asia")) for c in FX_PLACEBO]
    return pd.DataFrame([{"kelompok": g, "varian": v, **passthrough(ret, **kw)} for g, v, kw in runs])


def passthrough_main() -> pd.DataFrame:
    out = ROOT / "output" / date.today().isoformat()
    out.mkdir(parents=True, exist_ok=True)
    tab = passthrough_table(load_returns())
    tab.to_csv(out / "event_passthrough.csv", index=False, float_format="%.6g")
    pd.set_option("display.width", 200)
    print("λ saham → rupiah (% rupiah per 1% AR IHSG; + = melemah bersama saham):\n" + tab.round(3).to_string(index=False))
    return tab


def main() -> None:
    fetch()
    out = ROOT / "output" / date.today().isoformat()
    out.mkdir(parents=True, exist_ok=True)
    ret = load_returns()
    tab = pd.concat([event_table(ret), flow_table(sbn_foreign_change())], ignore_index=True)
    tab.to_csv(out / "event_msci.csv", index=False, float_format="%.6g")
    share = pd.DataFrame([ytd_share(ret, a, m) for a, m in [("EIDO", "pasar EEM"), ("EIDO", "disesuaikan EEM"),
                                                            ("IHSG", "Dimson EEM")]])
    share.to_csv(out / "event_msci_ytd.csv", index=False, float_format="%.6g")
    pd.set_option("display.width", 200)
    cols = ["aset", "model", "peristiwa", "jendela", "L", "return", "CAR", "t_BW", "p_empiris", "patahan"]
    print(tab[tab.jendela.isin(["[-5,-1]", "[+0,+0]", "[+0,+1]", "[+0,+5]", "[+0,+20]"])][cols].round(3)
          .to_string(index=False))
    print("\nAR kumulatif 2026 vs hari peristiwa [0,+1]:\n" + share.round(2).to_string(index=False))
    print(f"\n[OK] keluaran di {out.relative_to(ROOT)}")


if __name__ == "__main__":
    import sys
    {"passthrough": passthrough_main, "": main}[" ".join(sys.argv[1:])]()
