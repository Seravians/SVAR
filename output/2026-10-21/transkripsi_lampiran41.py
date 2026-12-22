"""Transkripsi Lampiran 4.1 disertasi (output RATS, hlm. 157–167) ke docs/target-replikasi/.

Pemakaian (dari akar proyek):
  pdftotext -layout 38180_SOURCE01_3_A.pdf /tmp/disertasi.txt
  .venv/bin/python output/2026-10-21/transkripsi_lampiran41.py /tmp/disertasi.txt
"""
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "target-replikasi"
NAMA = {"LWRGDP": "WRGDPSA", "COMM": "COMM", "FEDFUNDS": "FEDFUNDS", "TT": "TT", "LREXPORT": "REXPORT",
        "LRGNE": "RGNESA", "LRGDP": "RGDPSA", "CPIPI": "CPIPI", "IRATE": "IRATE", "EXRATE": "EXRATE",
        "Constant": "const", "DUMCOMM": "D_2008Q4", "DUMCPIPI": "D_2005Q4"}
STAT = {"Mean of Dependent Variable": "mean_dep", "Std Error of Dependent Variable": "sd_dep",
        "Standard Error of Estimate": "see", "Sum of Squared Residuals": "ssr", "Durbin-Watson Statistic": "dw"}
BARIS_KOEF = re.compile(r"\s*\d+\.\s+(\w+)(?:\{(\d)\})?\s+(-?[\d.]+(?:e-?\d+)?)\s+(-?[\d.]+)\s+(-?[\d.e+-]+)\s+(-?[\d.]+)\s*$")

teks = Path(sys.argv[1]).read_text()
blok = teks[teks.index("Estimation results for SVAR model in Chapter 4"):teks.index("Descriptive statistic of the residuals", teks.index("Appendix 4.1"))]
koef, stat, eq = [], [], None
for ln in blok.split("\n"):
    if m := re.match(r"Dependent Variable (\w+)", ln):
        eq = NAMA[m.group(1)]
        stat.append({"persamaan": eq})
    elif (m := re.match(r"(%s)\s+(-?[\d.]+)" % "|".join(STAT), ln.strip())) and eq:
        stat[-1][STAT[m.group(1)]] = float(m.group(2))
    elif (m := BARIS_KOEF.match(ln)) and eq:
        reg, lag, b, se, t, p = m.groups()
        koef.append({"persamaan": eq, "regresor": NAMA[reg], "lag": int(lag) if lag else 0,
                     "koef": float(b), "se": float(se), "t": float(t), "p": float(p)})
pd.DataFrame(koef).to_csv(OUT / "bab4_lampiran41_koefisien.csv", index=False)
pd.DataFrame(stat).to_csv(OUT / "bab4_lampiran41_statistik.csv", index=False)
print(f"{len(koef)} koefisien, {len(stat)} persamaan")
