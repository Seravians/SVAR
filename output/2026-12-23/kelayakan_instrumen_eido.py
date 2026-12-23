# Kelayakan saja: tidak memakai return rupiah/REER di tanggal peristiwa.
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from laut import event as ev, svar
ret = ev.load_returns()
def ar(asset, facs):
    df = ev.frame(ret, asset); c, r, s = ev.market_model(df, asset, facs); return ev.abnormal(df, asset, facs, c), r, s
E, _, sE = ar("EIDO", ["EEM"]); I, _, sI = ar("IHSG", ["EEM_prev", "EEM_same"]); _, rR, sR = ar("RUPIAH", ["ASIAFX_prev", "ASIAFX_same"])
rows = []
for e in ev.EVENTS:
    a, b = ev.event_day(E.index, e), ev.event_day(I.index, e)
    rows.append((E.index[a].date(), E.iloc[a], E.iloc[a:a+2].sum(), I.iloc[b], I.iloc[b:b+2].sum(), np.mean(I.iloc[b:b+21].cumsum())))
t = pd.DataFrame(rows, columns=["hari0", "EIDO0", "EIDO01", "IHSG0", "IHSG01", "IHSG_rata2jalur0_20"]).set_index("hari0"); print(t.round(2)); print("sigma", sE, sI, sR, "acf1 rupiah resid", rR.autocorr(1))
main = [d for d in t.index if str(d) not in ("2025-10-27", "2026-11-12")]
z = t.loc[main, "EIDO0"].to_numpy(); print("main", main, "bobot z^2", (z**2/(z**2).sum()).round(3))
# rasio IHSG/EIDO tahap pertama (jalur rata-rata)
rng = np.random.default_rng(20261223); R = rR.to_numpy(); n = len(R)
for H in (0, 1, 5, 10, 20):
    fI = sum(zi * np.mean([I.iloc[ev.event_day(I.index, e):][:h+1].sum() for h in range(H+1)]) for zi, e in zip(z, [k for k in ev.EVENTS if k not in ("2025-10-24", "2026-11-11")]))
    sims = []
    while len(sims) < 4000:
        d = np.sort(rng.choice(n - H, len(z), replace=False))
        if len(d) > 1 and np.diff(d).min() < 15: continue
        zz = rng.permutation(z)
        sims.append(sum(q * np.mean(np.cumsum(R[k:k+H+1])) for q, k in zip(zz, d)) / fI)
    s = np.std(sims); print(f"H={H:2d}  tahap1 IHSG/EIDO={fI/(z**2).sum():.2f}  SE0(lambda)={s:.3f}  MDE80(1 sisi 5%)={2.49*s:.3f}")
# proxy kuartalan: hanya tahap pertama (inovasi q), dan koefisien OLS REER<-q varian (a)
lv = svar.load_levels(); q = t["EIDO0"].drop(t.index[-1]); zq = q.groupby(pd.PeriodIndex(pd.to_datetime(q.index), freq="Q")).sum(); print("z kuartalan", zq.round(2).to_dict())
for tr in svar.STAB_TRENDS:
    f = svar.fit(svar.equity_data(lv, tr), svar.with_premium(svar.baseline_spec_2026(), "EQ_REL"), ("2003Q2", "2026Q2"))
    u = f.equations["EQ_REL"].resid; Z = zq.reindex(u.index).fillna(0.0)
    b = (Z @ u) / (Z @ Z); r = u - b*Z; F = b**2 * (Z @ Z) / (r @ r / (len(u) - 1)); w = (Z*u)[Z != 0]/(Z @ u)
    c = f.equations["EXRATE"].coef[("EQ_REL", 0)]; se = f.equations["EXRATE"].se[("EQ_REL", 0)]
    u2 = u.drop(pd.Period("2026Q2")); Z2 = Z.drop(pd.Period("2026Q2")); b2 = (Z2@u2)/(Z2@Z2); F2 = b2**2*(Z2@Z2)/(((u2-b2*Z2)@(u2-b2*Z2))/(len(u2)-1))
    print(tr, f"F tahap1={F:.1f} tanpa 2026Q2={F2:.1f} bobot={w.round(2).to_dict()} lambda_OLS(a)={c:.3f} (se {se:.3f})")
XR = {r for r in f.spec.regressors("EXRATE")}; Xq = {r for r in f.spec.regressors("EQ_REL")}; print("X_q di luar X_REER:", sorted(Xq - XR)); print("X_REER di luar X_q:", sorted(XR - Xq))
