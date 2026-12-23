"""Diagnostik setelah hasil kanal fiskal (bukan bagian aturan a priori; putusan tidak berubah).

validitas <de-tren> : bootstrap (500) respons FIS terhadap guncangan COMM/PDB dan BI Rate +50 bp -> diagnostik_fiskal_<de-tren>.csv
awal                : tanda IRATE->REER baseline TANPA FIS menurut awal sampel -> diagnostik_awal_sampel.csv
episode2005         : baseline 2003Q2- dengan dummy 2005Q3-Q4 di persamaan domestik -> diagnostik_episode2005.csv
pita <awal>         : pita bootstrap (500) IRATE->REER baseline Hamilton tanpa FIS -> diagnostik_pita_<awal>.csv
cek                 : equity_runs dan premium_runs setelah refaktor = keluaran sebelumnya

Pemakaian: PYTHONPATH=src .venv/bin/python output/2026-12-23/diagnostik_fiskal.py validitas hp
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from laut import svar

HERE, lv = Path(__file__).parent, svar.load_levels()
pd.set_option("display.width", 180)
if sys.argv[1] == "validitas":
    f = svar.fiscal_fit(svar.fiscal_data(lv, sys.argv[2]))
    boot, th, v = svar.bootstrap_irf(f, 500, 8), svar.irf(f, 8), f.variables
    i, rows = v.index("FIS"), []
    for shock in ("COMM", "RGDPSA"):
        k = v.index(shock)
        x = boot[:, :5, i, k].mean(axis=1)
        rows.append({"de_tren": sys.argv[2], "ukuran": f"{shock}->FIS rata-rata h0-4 (1 SD)", "nilai": th[:5, i, k].mean(),
                     **dict(zip(["p05", "p16", "p84", "p95"], np.percentile(x, [5, 16, 84, 95]))), "pangsa_negatif": (x < 0).mean()})
    bp = svar.scaled_response(f, "IRATE", "FIS", 0.5, boot)
    k = v.index("IRATE")
    neg = (boot[:, :, i, k] < 0).mean(axis=0)
    rows += [{"de_tren": sys.argv[2], "ukuran": f"IRATE+50bp->FIS h{r.h}", "nilai": r.nilai, "p05": r.p05, "p16": r.p16,
              "p84": r.p84, "p95": r.p95, "pangsa_negatif": neg[r.h]} for r in bp.itertuples()]
    out = pd.DataFrame(rows)
    out.to_csv(HERE / f"diagnostik_fiskal_{sys.argv[2]}.csv", index=False, float_format="%.6g")
    z = f.equations["FIS"].resid / f.sigma[i]
    print("kink FIS:", f.data.attrs.get("kink", {}).get("FIS"), "| |z| FIS terbesar:", z.abs().nlargest(3).round(2).to_dict())
elif sys.argv[1] == "awal":
    rows = []
    for trend in svar.STAB_TRENDS:
        d = svar.prepare(lv, trend_sample=("2000Q1", svar.BRIDGE_END), dummies=svar.BASE_DUMMIES, **{**svar.BASELINE_2026, "trend": trend})
        for start in ("2003Q2", "2004Q1", "2004Q3", "2005Q1", "2005Q3", "2006Q1", "2006Q3", "2007Q2", "2007Q4"):
            s = (start, svar.BRIDGE_END)
            f = svar.fit(d, svar.drop_idle_dummies(svar.baseline_spec_2026(), d, s), s)
            path = svar.irf(f, 8)[:, f.variables.index("EXRATE"), f.variables.index("IRATE")]
            ind = {f"IRATE->{r}": x for (q, r), x in svar.indicator_values(f).items() if q == "IRATE"}
            rows.append({"de_tren": trend, "awal": start, "n": len(f.index), "maks_modulus": svar.companion_max_modulus(f), **ind,
                         "h0": path[0], "h1": path[1], "h4": path[4], "h8": path[8]})
    out = pd.DataFrame(rows)
    out.to_csv(HERE / "diagnostik_awal_sampel.csv", index=False, float_format="%.6g")
elif sys.argv[1] == "episode2005":
    rows, dom = [], [v for v in svar.CH4_VARS if v not in svar.EXTERNAL]
    imp = ["D_2005Q3", "D_2005Q4"]
    for trend in svar.STAB_TRENDS:
        d = svar.prepare(lv, trend_sample=("2000Q1", svar.BRIDGE_END), dummies=svar.BASE_DUMMIES + ["D_2005Q3"],
                         **{**svar.BASELINE_2026, "trend": trend})
        for name, eqs in {"baseline": [], "dummy di REER": ["EXRATE"], "dummy di IRATE": ["IRATE"], "dummy di semua domestik": dom}.items():
            base = svar.baseline_spec_2026()
            spec = svar.with_exog(base, {eq: [x for x in imp if x not in base.dummies[eq]] for eq in eqs})
            f = svar.fit(d, spec, ("2003Q2", svar.BRIDGE_END))
            path = svar.irf(f, 8)[:, f.variables.index("EXRATE"), f.variables.index("IRATE")]
            ind = {f"IRATE->{r}": x for (q, r), x in svar.indicator_values(f).items() if q == "IRATE"}
            rows.append({"de_tren": trend, "varian": name, **ind, "h0": path[0], "h1": path[1], "h4": path[4]})
    out = pd.DataFrame(rows)
    out.to_csv(HERE / "diagnostik_episode2005.csv", index=False, float_format="%.6g")
elif sys.argv[1] == "pita":
    d = svar.prepare(lv, trend_sample=("2000Q1", svar.BRIDGE_END), dummies=svar.BASE_DUMMIES, **svar.BASELINE_2026)
    smp = (sys.argv[2], svar.BRIDGE_END)
    f = svar.fit(d, svar.drop_idle_dummies(svar.baseline_spec_2026(), d, smp), smp)
    out = svar.indicator_bands(f, 500, [("IRATE", "EXRATE", h) for h in (0, 1, 4)] + [("IRATE", r, 4) for r in ("RGNESA", "RGDPSA", "CPIPI")])
    out.insert(0, "awal", sys.argv[2])
    out.to_csv(HERE / f"diagnostik_pita_{sys.argv[2]}.csv", index=False, float_format="%.6g")
else:
    new, old = svar.equity_runs(lv), pd.read_csv(HERE / "svar_premi_ekuitas.csv")
    num = [c for c in old if pd.api.types.is_float_dtype(old[c]) and c in new]
    out = (new[num].astype(float) - old[num]).abs().max().nlargest(3)
print(out.round(3).to_string())
