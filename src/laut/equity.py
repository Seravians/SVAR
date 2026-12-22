"""Kanal premi ekuitas, tahap data (Fase 3; desain a priori `docs/metode-fase3.md`, 2026-11-04).

Harga penutupan bulanan dalam mata uang lokal (indeks harga, jadi `close`, bukan `adjclose`) untuk IHSG dan empat pasar
sebaya dari Yahoo chart API (`interval=1mo&range=max`). q = `EQ_REL` dibangun di `laut.build` dari arsip ini.

Jebakan format Yahoo (dicek 2026-11-09 pada kelima indeks):
- Bar bulanan bertanggal 1 pukul 00.00 **waktu bursa**. Tanpa `gmtoffset`, bar Oktober Jakarta jatuh ke 30 September
  17.00 UTC, sehingga semua bulan bergeser satu.
- Bar bulan berjalan belum final, dan Yahoo menambahkan satu bar "langsung" lagi (stempel waktu transaksi terakhir) untuk
  bulan yang sama. Keduanya tidak diarsip: hanya bulan yang sudah lewat menurut jam bursa saat diunduh. Karena itu
  kuartal berjalan tidak pernah lengkap 3 bulan di arsip (`build.to_quarterly` juga mensyaratkan 3 bulan).
- Bulan ganda, bulan kosong, atau close kosong pada bulan yang sudah lewat = error, tidak diisi.

Cek sebelum model: close bulanan ^JKSE harus sama dengan close harian hari bursa terakhir bulan itu di arsip harian
(`yahoo_ihsg.csv` dari `laut.markets`, `yahoo_adj_ihsg.csv` dari `laut.event`). Status keluar 1 bila ada selisih.

Pemakaian: PYTHONPATH=src .venv/bin/python -m laut.equity
  → data/raw/markets/yahoo_1mo_<indeks>.csv (month,close)
"""
from __future__ import annotations

import json
import sys
import time

import pandas as pd

from laut.build import EQ_INDICES
from laut.markets import OUT, merge_csv
from laut.sources import _get

YAHOO_1MO = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=max&interval=1mo"
DAILY_IHSG = [OUT / "yahoo_adj_ihsg.csv", OUT / "yahoo_ihsg.csv"]   # urutan: file terakhir menang untuk tanggal sama
TOL = 1e-4   # selisih relatif close bulanan vs harian (0,01%)


def yahoo_monthly(payload: str, now: float | None = None) -> pd.DataFrame:
    """JSON chart bulanan → month (YYYY-MM), close; hanya bulan yang sudah lewat menurut jam bursa pada `now`
    (epoch UTC; default sekarang)."""
    res = json.loads(payload)["chart"]["result"][0]
    off = res["meta"]["gmtoffset"]
    local = pd.to_datetime(pd.Series(res["timestamp"]) + off, unit="s")
    df = pd.DataFrame({"local": local, "month": local.dt.to_period("M"),
                       "close": res["indicators"]["quote"][0]["close"]})
    regular = (local.dt.day == 1) & (local.dt.hour == 0) & (local.dt.minute == 0) & (local.dt.second == 0)
    if (~regular).sum() > 1 or ((~regular).any() and regular.iloc[-1]):
        bad = df.loc[~regular, "local"].astype(str).tolist()
        raise ValueError(f"bar bulanan tidak pada tanggal 1 pukul 00.00 waktu bursa, selain bar langsung terakhir: {bad}")
    df = df[regular]
    running = pd.Timestamp((time.time() if now is None else now) + off, unit="s").to_period("M")
    df = df[df["month"] < running]
    dup = df.loc[df["month"].duplicated(keep=False), "month"].astype(str).unique().tolist()
    if dup:
        raise ValueError(f"bulan ganda: {dup}")
    full = pd.period_range(df["month"].min(), df["month"].max(), freq="M")
    gaps = sorted(set(full) - set(df["month"]))
    if gaps:
        raise ValueError(f"bulan kosong: {[str(m) for m in gaps]}")
    nulls = df.loc[df["close"].isna(), "month"].astype(str).tolist()
    if nulls:
        raise ValueError(f"close kosong: {nulls}")
    return pd.DataFrame({"month": df["month"].astype(str).to_numpy(), "close": df["close"].astype(float).to_numpy()})


def check_against_daily(monthly: pd.Series, daily: pd.Series) -> pd.DataFrame:
    """Close bulanan (PeriodIndex M) vs close harian hari bursa terakhir di bulan itu (index tanggal). Hanya bulan
    yang sudah tertutup penuh oleh arsip harian, yaitu sebelum bulan tanggal harian terakhir."""
    daily = daily.dropna().sort_index()
    daily.index = pd.DatetimeIndex(daily.index)
    last = daily.groupby(daily.index.to_period("M")).last()
    months = monthly.index[(monthly.index < daily.index[-1].to_period("M")) & monthly.index.isin(last.index)]
    out = pd.DataFrame({"monthly": monthly.loc[months], "daily": last.loc[months]})
    out["rel_diff"] = out["monthly"] / out["daily"] - 1
    out["ok"] = out["rel_diff"].abs() <= TOL
    return out


def load_daily_ihsg() -> pd.Series:
    parts = [pd.read_csv(p, index_col="date")["close"] for p in DAILY_IHSG if p.exists()]
    s = pd.concat(parts)
    return s[~s.index.duplicated(keep="last")].sort_index()


def main(now: float | None = None) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    archive = {}
    for name, sym in EQ_INDICES.items():
        new = yahoo_monthly(_get(YAHOO_1MO.format(sym=sym.replace("^", "%5E"))), now)
        path = OUT / f"yahoo_1mo_{name}.csv"
        if path.exists():   # bulan yang sudah lewat seharusnya final; revisi Yahoo dilaporkan, nilai baru dipakai
            old = pd.read_csv(path, dtype={"month": str}).set_index("month")["close"]
            both = new.set_index("month")["close"].align(old, join="inner")
            moved = (both[0] / both[1] - 1).abs() > 1e-9
            if moved.any():
                print(f"[CATATAN] {name}: {int(moved.sum())} bulan direvisi Yahoo, mis. {moved[moved].index[:3].tolist()}")
        df = merge_csv(path, new, ["month"])
        print(f"[OK] {name:6s} {sym:7s} {df['month'].iloc[0]} – {df['month'].iloc[-1]} (n={len(df)}) "
              f"close terakhir {df['close'].iloc[-1]:.2f}")
        archive[name] = pd.Series(df["close"].to_numpy(), index=pd.PeriodIndex(df["month"], freq="M"))
        time.sleep(0.5)
    chk = check_against_daily(archive["ihsg"], load_daily_ihsg())
    if chk.empty:
        print("[GAGAL] cek IHSG bulanan vs harian: tidak ada bulan tumpang tindih")
        return 1
    bad = chk[~chk["ok"]]
    span = f"{chk.index[0]} – {chk.index[-1]}, {len(chk)} bulan"
    if len(bad):
        print(f"[BEDA] IHSG bulanan vs close harian akhir bulan ({span}): {len(bad)} bulan berbeda >{TOL:.2%}")
        print(bad.to_string())
        return 1
    print(f"[OK] IHSG bulanan = close harian akhir bulan ({span}); |selisih| maks {chk['rel_diff'].abs().max():.1e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
