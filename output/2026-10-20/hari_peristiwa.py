"""Return harian di sekitar peristiwa MSCI: IHSG vs peer (mata uang lokal; EEM USD).

Jalankan: PYTHONPATH=src .venv/bin/python output/2026-10-20/hari_peristiwa.py
"""
import time
from pathlib import Path
import numpy as np
import pandas as pd
from laut.markets import yahoo_daily

OUT = Path(__file__).parent
SYM = {"IHSG": "^JKSE", "KOSPI": "^KS11", "TAIEX": "^TWII", "KLCI": "^KLSE", "Nifty": "^NSEI", "EEM": "EEM"}
px = {}
for k, s in SYM.items():
    df = yahoo_daily(s, "2y")
    px[k] = df.set_index(pd.to_datetime(df["date"]))["close"].dropna()
    time.sleep(0.5)
ret = pd.DataFrame({k: v.pct_change() * 100 for k, v in px.items()})

okt = ret.loc["2026-10-09":"2026-10-20"].round(2)
print("Return harian 9–20 Okt 2026 (%)\n", okt.to_string())
okt.to_csv(OUT / "return_harian_okt.csv")

# Akuntansi log-return IHSG YTD: berapa yang terjadi pada hari-hari terburuk?
r = np.log(px["IHSG"]).diff().loc["2026-01-01":"2026-10-20"].dropna()
tot = r.sum()
worst = r.nsmallest(10)
print(f"\nIHSG YTD log-return {tot*100:.1f}% (= {np.expm1(tot)*100:.1f}%), n={len(r)} hari")
print("10 hari terburuk (log %):")
for d, v in worst.items():
    print(f"  {d.date()}  {v*100:6.2f}  (EEM hari itu {ret['EEM'].get(d, float('nan')):+.2f}%, KOSPI {ret['KOSPI'].get(d, float('nan')):+.2f}%)")
print(f"Total 10 hari terburuk: {worst.sum()*100:.1f} log-% dari {tot*100:.1f}")
