"""Bandingkan statistik variabel dependen kita dengan Lampiran 4.1 disertasi (output RATS).

Sampel estimasi disertasi: 2000Q4–2011Q3 (44 obs). Variabel bertren dide-tren linear pada 2000Q1–2011Q3.
Jalankan dari akar proyek: PYTHONPATH=src .venv/bin/python output/2026-10-21/statistik_vs_lampiran41.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from laut.build import detrend

ROOT = Path(__file__).resolve().parents[2]
TREND = ["WRGDPSA", "COMM", "TT", "REXPORT", "RGNESA", "RGDPSA", "EXRATE"]

df = pd.read_csv(ROOT / "data/processed/ch4_levels.csv")
df.index = pd.PeriodIndex(df.pop("period"), freq="Q")
df["IRATE"] = df["IRATE_SBI"]
target = pd.read_csv(ROOT / "docs/target-replikasi/bab4_lampiran41_statistik.csv").set_index("persamaan")

rows = []
for v, t in target.iterrows():
    x = detrend(df[v], ("2000Q1", "2011Q3")) if v in TREND else df[v]
    x = x.loc["2000Q4":"2011Q3"]
    rows.append({"variabel": v, "n": len(x), "mean_kita": x.mean(), "mean_disertasi": t.mean_dep,
                 "sd_kita": x.std(), "sd_disertasi": t.sd_dep, "rasio_sd": x.std() / t.sd_dep})
out = pd.DataFrame(rows).round(3)
out.to_csv(Path(__file__).with_name("statistik_vs_lampiran41.csv"), index=False)
print(out.to_string(index=False))

# Uji dugaan: WRGDPSA disertasi dikonversi ke rupiah (§3.5 "converted into billions Rupiah"), sehingga
# memuat fluktuasi kurs. Proksi kasar: tambahkan 100·log(IDR/USD) ke komposit kita.
ch5 = pd.read_csv(ROOT / "data/processed/ch5_inputs.csv")
ch5.index = pd.PeriodIndex(ch5.pop("period"), freq="Q")
fx = 100 * np.log(ch5["IDR_USD"])
uji = {
    "WRGDPSA kita": df["WRGDPSA"],
    "100·log IDR/USD": fx,
    "WRGDPSA kita + 100·log IDR/USD": df["WRGDPSA"] + fx,
}
sd = {k: detrend(s, ("2000Q1", "2011Q3")).loc["2000Q4":"2011Q3"].std() for k, s in uji.items()}
print("\nSD setelah de-tren (target Lampiran 4.1 = %.2f):" % target.loc["WRGDPSA", "sd_dep"])
for k, v in sd.items():
    print(f"  {k:32s} {v:6.2f}")
