"""Perbandingan IHSG/rupiah vs peer EM (uji kasar klaim 'faktor eksternal').

Jalankan: PYTHONPATH=src .venv/bin/python output/2026-10-20/perbandingan_peer.py
Sumber: Yahoo Finance chart API (via laut.markets.yahoo_daily). ETF negara AS (USD) dipakai
karena Yahoo hanya memberi 1 hari untuk ^SET.BK dan PSEI.PS.
"""
import time
from pathlib import Path
import pandas as pd
from laut.markets import yahoo_daily

OUT = Path(__file__).parent
ETF = {"Indonesia (EIDO)": "EIDO", "Thailand (THD)": "THD", "Filipina (EPHE)": "EPHE",
       "Malaysia (EWM)": "EWM", "India (INDA)": "INDA", "Korea (EWY)": "EWY", "Taiwan (EWT)": "EWT",
       "Brasil (EWZ)": "EWZ", "Afsel (EZA)": "EZA", "Meksiko (EWW)": "EWW", "Turki (TUR)": "TUR",
       "MSCI EM (EEM)": "EEM", "S&P 500 (SPY)": "SPY"}
LOKAL = {"IHSG": "^JKSE", "KOSPI": "^KS11", "KLCI": "^KLSE", "Nifty 50": "^NSEI", "TAIEX": "^TWII"}
FX = {"IDR": "IDR=X", "INR": "INR=X", "PHP": "PHP=X", "THB": "THB=X", "MYR": "MYR=X",
      "KRW": "KRW=X", "TWD": "TWD=X", "BRL": "BRL=X", "ZAR": "ZAR=X", "TRY": "TRY=X"}
WIN = [("YTD 2026", "2025-12-31", "2026-10-20"),
       ("Sejak hike Fed 16/9", "2026-09-16", "2026-10-20"),
       ("Pekan MSCI 9–16/10", "2026-10-09", "2026-10-16")]


def close(sym):
    df = yahoo_daily(sym, "2y")
    return df.set_index(pd.to_datetime(df["date"]))["close"].dropna()


def table(m, fx=False):
    rows = {}
    for k, sym in m.items():
        s = close(sym)
        r = {}
        for name, a, b in WIN:
            x0, x1 = s[s.index <= a].iloc[-1], s[s.index <= b].iloc[-1]
            # FX: kurs = LCU per USD, jadi perubahan nilai mata uang lokal = x0/x1 - 1
            r[name] = round(((x0 / x1) if fx else (x1 / x0)) * 100 - 100, 2)
        rows[k] = r
        time.sleep(0.5)
    return pd.DataFrame(rows).T


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    for title, m, fx, fn in [("ETF negara (USD)", ETF, False, "peer_etf_usd.csv"),
                             ("Indeks lokal (mata uang lokal)", LOKAL, False, "peer_indeks_lokal.csv"),
                             ("Kurs (+ = mata uang lokal menguat vs USD)", FX, True, "peer_kurs.csv")]:
        t = table(m, fx)
        t.to_csv(OUT / fn)
        print(f"\n{title}\n{t.to_string()}")
