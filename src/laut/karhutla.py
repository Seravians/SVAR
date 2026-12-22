"""Analisis hotspot FIRMS untuk paper & dashboard: kontinuitas seri `terra`, karhutla 2026 vs 2015/2019, dan cek silang
angka Kemenhut/SiPongi (F071).

1. Kontinuitas: orbit Terra (lintasan pagi, ±10.30 waktu matahari lokal) dan Aqua (±13.30) bergeser sejak keduanya
   berhenti bermanuver. Jam lintasan diukur langsung dari data, yaitu median waktu matahari lokal (LST) deteksi siang per
   bulan. Lalu diuji apakah rasio Terra/S-NPP dan Aqua/S-NPP ikut berubah bersama LST setelah dikendalikan untuk pola
   kebakaran (log jumlah S-NPP) dan musim (dummy bulan). Orbit S-NPP tetap dijaga di ±13.30.
2. Deskriptif: jendela yang sama tiap tahun (1 Jan s.d. tanggal data terakhir 2026, dan 1 Jul s.d. tanggal itu).
3. Cek silang: jendela 24 jam SiPongi (diakses 11.15 WIB = 04.15 UTC; F075) dan hari kalender WIB (angka harian
   Kemenhut via Bernama; F076), dari arsip NRT mentah semua satelit SiPongi (Terra/Aqua, S-NPP, NOAA-20, NOAA-21),
   tanpa saring `type` karena SiPongi menghitung semua titik panas.

Keluaran: output/YYYY-MM-DD/karhutla_*.csv dan karhutla_*.png (label gambar dalam bahasa Inggris untuk paper).
Pemakaian: PYTHONPATH=src .venv/bin/python -m laut.karhutla
"""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.api as sm  # noqa: E402

from laut import firms  # noqa: E402
from laut.plotstyle import COLORS, GRID, INK, MUTED, SURFACE  # noqa: E402
from laut.plotstyle import save as _save, style as _style  # noqa: E402

OUT = firms.ROOT / "output" / date.today().isoformat()
YEARS = [2026, 2015, 2019]
SATS = {"terra": ("modis", "Terra"), "aqua": ("modis", "Aqua"), "snpp": ("viirs", "N")}
CROSS_SOURCES = ["MODIS_NRT", "VIIRS_SNPP_NRT", "VIIRS_NOAA20_NRT", "VIIRS_NOAA21_NRT"]
KALTENG = "ID-KT"

# Pembanding resmi; nilai & sumber di research/fakta-ledger.md
SIPONGI = [  # F075: "24 jam terakhir", diakses 11.15 WIB, satelit Terra/Aqua, SNPP, NOAA (Databoks)
    {"akses_utc": "2026-10-12 04:15", "nasional": 20818, "tinggi": 973, "sedang": 19103, "rendah": 742, "kalteng": 7069},
    {"akses_utc": "2026-10-17 04:15", "nasional": 11041, "tinggi": 365, "sedang": 10140, "rendah": 536, "kalteng": 2745},
]
KEMENHUT_HARIAN = [  # F076: hari kalender (Sabtu/Minggu), Kemenhut via Bernama 19/10; definisi/ambang tidak disebut
    {"tanggal_wib": "2026-10-17", "nasional": 270, "kalteng": 92},
    {"tanggal_wib": "2026-10-18", "nasional": 1104, "kalteng": 495},
]


def _last_yearly() -> dict[str, int]:
    return {s: max(int(p.name.split("_")[1]) for p in firms.YEARLY.glob(f"{s}_*_Indonesia.csv.gz"))
            for s in firms.SENSORS}


def lst_hours(time_hhmm: pd.Series, lon: pd.Series) -> np.ndarray:
    """Waktu matahari lokal (jam) dari jam akuisisi UTC 'HHMM' dan bujur."""
    t = time_hhmm.astype(str).str.zfill(4)
    utc = t.str[:2].astype(int) + t.str[2:].astype(int) / 60
    return ((utc + pd.to_numeric(lon) / 15) % 24).to_numpy()


# ---------------------------------------------------------------- 1. kontinuitas


def monthly_by_satellite(pts: pd.DataFrame) -> pd.DataFrame:
    """Per bulan × satelit: jumlah deteksi vegetasi dan median LST deteksi siang (07–17)."""
    p = pts[pts["veg"]].assign(month=lambda d: d["date"].str[:7])
    p["lst"] = lst_hours(p["time"], p["longitude"])
    out = []
    for name, (sensor, sat) in SATS.items():
        q = p[(p["sensor"] == sensor) & (p["satellite"] == sat)]
        day = q[(q["lst"] > 7) & (q["lst"] < 17)]
        g = pd.DataFrame({"n": q.groupby("month").size(), "lst_day": day.groupby("month")["lst"].median()})
        out.append(g.rename_axis("month").reset_index().assign(sat=name))
    return pd.concat(out, ignore_index=True)


def annual_overpass(m: pd.DataFrame) -> pd.DataFrame:
    """Per tahun: jumlah per satelit, LST siang (rata-rata median bulanan berbobot jumlah), rasio terhadap S-NPP."""
    m = m.assign(year=m["month"].str[:4].astype(int))
    n = m.groupby(["year", "sat"])["n"].sum().unstack("sat")
    lw = m.dropna(subset=["lst_day"]).assign(w=lambda d: d["n"] * d["lst_day"]).groupby(["year", "sat"])
    lst = (lw["w"].sum() / lw["n"].sum()).unstack("sat")
    t = pd.concat([n.add_prefix("n_"), lst.add_prefix("lst_day_")], axis=1)
    for sat in ("terra", "aqua"):
        t[f"ratio_{sat}_snpp"] = t[f"n_{sat}"] / t["n_snpp"]
    return t.rename_axis("year").reset_index()


def continuity_test(m: pd.DataFrame, min_ref: int = 300, min_n: int = 10) -> pd.DataFrame:
    """log(n_sat/n_snpp) = a + b·log(n_snpp) + c·LST_sat + dummy bulan, HAC(3). c ≠ 0 berarti jam lintasan menggeser seri.

    Efek tersirat 2026 = exp(c × (LST 2026 − LST rata-rata sebelum 2020)) − 1, dalam persen jumlah deteksi satelit itu.
    """
    w = m.pivot(index="month", columns="sat", values=["n", "lst_day"])
    out = []
    for sat in ("terra", "aqua"):
        d = pd.DataFrame({"y": np.log(w["n"][sat] / w["n"]["snpp"]), "lref": np.log(w["n"]["snpp"]),
                          "lst": w["lst_day"][sat], "moy": w.index.str[5:7]})
        d = d[(w["n"]["snpp"] >= min_ref) & (w["n"][sat] >= min_n)].dropna()
        x = pd.concat([d[["lref", "lst"]], pd.get_dummies(d["moy"], prefix="m", drop_first=True, dtype=float)], axis=1)
        r = sm.OLS(d["y"], sm.add_constant(x)).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
        pre, now = d.loc[d.index < "2020", "lst"].mean(), d.loc[d.index >= "2026", "lst"].mean()
        out.append({"satellite": sat, "months": int(r.nobs), "coef_lst_per_hour": r.params["lst"], "se": r.bse["lst"],
                    "p_value": r.pvalues["lst"], "coef_log_snpp": r.params["lref"], "lst_pre2020": pre, "lst_2026": now,
                    "implied_effect_2026_pct": 100 * (np.exp(r.params["lst"] * (now - pre)) - 1), "r2": r.rsquared})
    return pd.DataFrame(out)


# ---------------------------------------------------------------- 2. deskriptif


def season_table(daily: pd.DataFrame, years: list[int], end: date) -> pd.DataFrame:
    """Per tahun × seri, jendela 1 Jan s.d. tanggal `end` (bulan-hari) dan 1 Jul s.d. tanggal itu, plus rasio vs 2026."""
    md, rows = end.strftime("%m-%d"), []
    for s in ("modis", "terra", "viirs"):
        d = daily[daily["series"] == s].set_index("date")
        for y in years:
            yy = d[d.index.str[:4] == str(y)]
            ytd = yy[yy.index.str[5:] <= md]
            r7 = ytd["n_veg"].rolling(7).mean()
            rows.append({
                "year": y, "series": s, "window_end": f"{y}-{md}", "days": len(ytd),
                "n_veg_ytd": int(ytd["n_veg"].sum()),
                "n_veg_jul_to_end": int(ytd.loc[ytd.index.str[5:] >= "07-01", "n_veg"].sum()),
                "n_veg_high_ytd": int(ytd["n_veg_high"].sum()), "frp_veg_ytd_gw": ytd["frp_veg_mw"].sum() / 1000,
                "peak_7d_mean": r7.max(), "peak_7d_end": r7.idxmax(),
                "n_veg_full_year": int(yy["n_veg"].sum()) if y < end.year else np.nan,
            })
    t = pd.DataFrame(rows)
    ref = t[t["year"] == end.year].set_index("series")
    for col in ("n_veg_ytd", "n_veg_jul_to_end", "peak_7d_mean"):
        t[f"{col}_2026_over_year"] = ref.loc[t["series"], col].to_numpy() / t[col].to_numpy()
    return t


def sensor_overlap(daily: pd.DataFrame) -> pd.DataFrame:
    """NOAA-20 vs S-NPP (`n_veg`) per tahun, per musim Jul–Okt, dan seluruhnya, hanya pada hari yang dicakup keduanya.

    Dasar membaca seri `n20` sesudah S-NPP purnatugas (2026-11-02): seberapa jauh dua sensor kembar ini berbeda.
    """
    p = daily[daily["series"].isin(["viirs", "n20"])].pivot(index="date", columns="series", values="n_veg").dropna()
    years, month = p.index.str[:4], p.index.str[5:7]
    season = (month >= "07") & (month <= "10")
    groups = [(y, p[years == y]) for y in sorted(set(years))]
    groups += [(f"{y}-jul-okt", p[(years == y) & season]) for y in sorted(set(years))]
    groups.append(("semua", p))
    return pd.DataFrame([{"period": k, "days": len(g), "viirs": int(g["viirs"].sum()), "n20": int(g["n20"].sum()),
                          "n20_over_viirs": g["n20"].sum() / g["viirs"].sum(),
                          "corr_log": np.log1p(g["viirs"]).corr(np.log1p(g["n20"]))} for k, g in groups if len(g)])


def province_table(pts: pd.DataFrame, prov: firms.Provinces, years: list[int], end: date, top: int = 10) -> pd.DataFrame:
    """VIIRS n_veg per provinsi, 1 Jul s.d. tanggal `end` tiap tahun, urut menurut tahun `end`."""
    md = end.strftime("%m-%d")
    p = pts[pts["veg"] & (pts["sensor"] == "viirs")]
    p = p[p["date"].str[:4].isin([str(y) for y in years]) & (p["date"].str[5:] >= "07-01") & (p["date"].str[5:] <= md)]
    t = p.groupby([p["date"].str[:4].astype(int), "province"]).size().unstack(0, fill_value=0)
    t = t.reindex(columns=years, fill_value=0).sort_values(end.year, ascending=False)
    out = pd.DataFrame({"province_iso": [prov.iso[k] for k in t.index], "province": [prov.name[k] for k in t.index]})
    for y in years:
        out[f"n_{y}"] = t[y].to_numpy()
    out[f"share_{end.year}"] = out[f"n_{end.year}"] / out[f"n_{end.year}"].sum()
    for y in years[1:]:
        out[f"ratio_{end.year}_{y}"] = out[f"n_{end.year}"] / out[f"n_{y}"].replace(0, np.nan)
    return out.head(top)


# ---------------------------------------------------------------- 3. cek silang SiPongi/Kemenhut


def confidence_class(conf: pd.Series, instrument: pd.Series) -> np.ndarray:
    """Skala SiPongi: rendah 0–29, sedang 30–79, tinggi 80–100 (MODIS numerik). VIIRS l/n/h dipetakan langsung (asumsi)."""
    num = pd.to_numeric(conf, errors="coerce")
    modis = np.select([num >= 80, num >= 30], ["tinggi", "sedang"], "rendah")
    viirs = conf.map({"h": "tinggi", "n": "sedang", "l": "rendah"}).to_numpy()
    return np.where(instrument.to_numpy() == "MODIS", modis, viirs)


def fetch_noaa(days: list[date], key: str, bbox: str) -> None:
    """Diunduh di sini agar himpunan satelit sama dengan SiPongi (idempoten). NOAA-21 tidak dipakai laut.firms."""
    for src in ("VIIRS_NOAA20_NRT", "VIIRS_NOAA21_NRT"):
        missing = [d for d in days if not firms._day_path(src, d).exists()]
        if missing:
            firms.fetch_days(src, missing, key, bbox)


def raw_detections(prov: firms.Provinces, days: list[date]) -> pd.DataFrame:
    """Semua deteksi Indonesia di arsip NRT mentah, dengan stempel waktu UTC, kelas confidence, dan provinsi."""
    frames = [pd.read_csv(firms._day_path(src, d), dtype=str).assign(source=src)
              for src in CROSS_SOURCES for d in days if firms._day_path(src, d).exists()]
    df = pd.concat(frames, ignore_index=True)
    k = prov.assign(pd.to_numeric(df["longitude"]).to_numpy(), pd.to_numeric(df["latitude"]).to_numpy())
    df = df[k >= 0].assign(iso=[prov.iso[i] for i in k[k >= 0]])
    t = df["acq_time"].str.zfill(4)
    df["utc"] = pd.to_datetime(df["acq_date"] + " " + t.str[:2] + ":" + t.str[2:])
    df["conf"] = confidence_class(df["confidence"], df["instrument"])
    return df


def _counts(d: pd.DataFrame) -> dict:
    kt = d["iso"] == KALTENG
    return {"nasional": len(d), "tinggi": int((d["conf"] == "tinggi").sum()), "sedang": int((d["conf"] == "sedang").sum()),
            "rendah": int((d["conf"] == "rendah").sum()), "kalteng": int(kt.sum()),
            "kalteng_tinggi": int((kt & (d["conf"] == "tinggi")).sum())}


# "sipongi" = himpunan yang mereproduksi SiPongi (dicek 2026-10-22: Kalteng 1,00× di kedua jendela, nasional 1,04–1,07×):
# Terra/Aqua + S-NPP + NOAA-20, tanpa NOAA-21.
GROUPS = {"sipongi": ["MODIS_NRT", "VIIRS_SNPP_NRT", "VIIRS_NOAA20_NRT"], "semua": CROSS_SOURCES,
          "modis": ["MODIS_NRT"], "snpp": ["VIIRS_SNPP_NRT"], "noaa": ["VIIRS_NOAA20_NRT", "VIIRS_NOAA21_NRT"]}


def sipongi_check(det: pd.DataFrame) -> pd.DataFrame:
    """Jendela 24 jam yang berakhir pada jam akses SiPongi, per kelompok satelit, berdampingan dengan angka resmi."""
    rows = []
    for ref in SIPONGI:
        end = pd.Timestamp(ref["akses_utc"])
        w = det[(det["utc"] > end - pd.Timedelta(hours=24)) & (det["utc"] <= end)]
        rows.append({"akses_utc": ref["akses_utc"], "versi": "SiPongi (resmi)",
                     **{k: ref[k] for k in ("nasional", "tinggi", "sedang", "rendah", "kalteng")}})
        for g, srcs in GROUPS.items():
            rows.append({"akses_utc": ref["akses_utc"], "versi": f"FIRMS {g}", **_counts(w[w["source"].isin(srcs)])})
    return pd.DataFrame(rows)


def wib_daily(det: pd.DataFrame) -> pd.DataFrame:
    """Jumlah per hari kalender WIB (UTC+7) per kelompok satelit; hari WIB pertama & terakhir yang tak lengkap dibuang."""
    det = det.assign(wib=(det["utc"] + pd.Timedelta(hours=7)).dt.strftime("%Y-%m-%d"))
    full = sorted(det["wib"].unique())[1:-1]
    rows = []
    for day in full:
        for g, srcs in GROUPS.items():
            d = det[(det["wib"] == day) & det["source"].isin(srcs)]
            rows.append({"tanggal_wib": day, "satelit": g, **_counts(d)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- gambar


def _fig(h: float = 3.6, rows: int = 1):
    fig, axes = plt.subplots(rows, 1, figsize=(7.2, h), facecolor=SURFACE, sharex=rows > 1)
    for ax in np.atleast_1d(axes):
        _style(ax)
    return fig, axes


MONTHS = pd.date_range("2019-01-01", periods=12, freq="MS")


def _doy(dates: pd.Series) -> np.ndarray:
    return pd.to_datetime(dates).dt.dayofyear.to_numpy()


def plot_cumulative(daily: pd.DataFrame, end: date, path) -> None:
    fig, ax = _fig()
    v, doy_end = daily[daily["series"] == "viirs"], end.timetuple().tm_yday
    for y, c in zip(YEARS, COLORS):
        d = v[v["date"].str[:4] == str(y)]
        x, cum = _doy(d["date"]), d["n_veg"].cumsum().to_numpy() / 1000
        ax.plot(x, cum, color=c, lw=2, label=str(y), solid_capstyle="round")
        at = np.searchsorted(x, doy_end, side="right") - 1
        ax.plot(x[at], cum[at], "o", ms=6, color=c, mec=SURFACE, mew=2)
        ax.annotate(f"{y}: {cum[at]:,.0f}k", (x[at], cum[at]), xytext=(-8, 0), textcoords="offset points",
                    ha="right", va="center", fontsize=8, color=INK,
                    bbox={"boxstyle": "round,pad=0.15", "fc": SURFACE, "ec": "none"})
    ax.axvline(doy_end, color=MUTED, lw=0.8, ls=":")
    ax.text(doy_end + 3, ax.get_ylim()[1] * 0.97, end.strftime("%-d %b"), fontsize=8, color=MUTED, va="top")
    ax.set_xticks(MONTHS.dayofyear, MONTHS.strftime("%b"))
    ax.set_ylabel("thousand detections", fontsize=8, color=MUTED)
    ax.set_title("Cumulative vegetation-fire detections in Indonesia, VIIRS S-NPP", fontsize=10, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    _save(fig, path, "Source: NASA FIRMS (VIIRS S-NPP, type 0); 2026 Jul–Oct from NRT. Dotted line: same calendar day.")


def plot_daily(daily: pd.DataFrame, path) -> None:
    fig, ax = _fig()
    v = daily[daily["series"] == "viirs"]
    for y, c in zip(YEARS, COLORS):
        d = v[(v["date"].str[:4] == str(y)) & (v["date"].str[5:] >= "07-01")]
        x, r7 = _doy(d["date"]), d["n_veg"].rolling(7).mean().to_numpy() / 1000
        i = np.nanargmax(r7)
        peak = pd.Timestamp(d["date"].iloc[i]).strftime("%-d %b")
        ax.plot(x, r7, color=c, lw=2, label=f"{y} (peak {r7[i]:.1f}k, {peak})")
        ax.plot(x[i], r7[i], "o", ms=6, color=c, mec=SURFACE, mew=2)
    m = MONTHS[6:]
    ax.set_xticks(m.dayofyear, m.strftime("%b"))
    ax.set_ylabel("thousand detections / day", fontsize=8, color=MUTED)
    ax.set_title("Daily vegetation-fire detections, 7-day mean, VIIRS S-NPP", fontsize=10, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    _save(fig, path, "Source: NASA FIRMS (VIIRS S-NPP, type 0); 2026 to latest complete UTC day.")


def plot_provinces(pt: pd.DataFrame, end: date, path, top: int = 8) -> None:
    t = pt.head(top).iloc[::-1]
    fig, ax = _fig(h=4.2)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    h, yy = 0.26, np.arange(len(t))
    for j, (y, c) in enumerate(zip(YEARS, COLORS)):
        ax.barh(yy + (1 - j) * (h + 0.02), t[f"n_{y}"] / 1000, height=h, color=c, label=str(y))
    ax.set_yticks(yy, t["province"], fontsize=8, color=INK)
    ax.set_xlabel("thousand detections", fontsize=8, color=MUTED)
    ax.set_title(f"Vegetation-fire detections by province, 1 Jul–{end.strftime('%-d %b')}, VIIRS S-NPP",
                 fontsize=10, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    _save(fig, path, "Provinces: geoBoundaries 2017 (Papua includes the post-2022 southern provinces).")


def plot_continuity(ann: pd.DataFrame, path) -> None:
    fig, (a1, a2) = _fig(h=5.0, rows=2)
    for (sat, label), c in zip([("terra", "Terra"), ("aqua", "Aqua"), ("snpp", "S-NPP")], COLORS):
        d = ann.dropna(subset=[f"lst_day_{sat}"])
        a1.plot(d["year"], d[f"lst_day_{sat}"], color=c, lw=2, marker="o", ms=4, label=label)
        a1.annotate(label, (d["year"].iloc[-1], d[f"lst_day_{sat}"].iloc[-1]), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=8, color=INK)
    a1.set_ylabel("local solar time (h)", fontsize=8, color=MUTED)
    a1.set_title("Daytime overpass time of fire detections and detection ratios", fontsize=10, color=INK, loc="left")
    a1.legend(frameon=False, fontsize=8, loc="center left", ncol=3)
    for (sat, label), c in zip([("terra", "Terra / S-NPP"), ("aqua", "Aqua / S-NPP")], COLORS):
        d = ann.dropna(subset=[f"ratio_{sat}_snpp"])
        a2.plot(d["year"], d[f"ratio_{sat}_snpp"], color=c, lw=2, marker="o", ms=4, label=label)
    a2.set_ylabel("detections ratio", fontsize=8, color=MUTED)
    a2.legend(frameon=False, fontsize=8, loc="upper left", ncol=2)
    _save(fig, path, "Source: NASA FIRMS, Indonesia, vegetation fires (type 0). Median LST of 07–17 h detections. "
                     "2026 = Jan–Oct.")


# ---------------------------------------------------------------- main


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    prov = firms.Provinces(json.loads(firms.GEOJSON.read_text()))
    pts, _ = firms.load_points(prov, _last_yearly())
    daily = pd.read_csv(firms.PROCESSED / "firms_hotspot_daily.csv")
    # Perbandingan antartahun memakai S-NPP, jadi jendelanya berhenti di hari lengkap terakhir S-NPP
    end = date.fromisoformat(daily.loc[daily["series"] == "viirs", "date"].max())
    last = date.fromisoformat(daily["date"].max())

    m = monthly_by_satellite(pts)
    ann, ct = annual_overpass(m), continuity_test(m)
    st, pt = season_table(daily, YEARS, end), province_table(pts, prov, YEARS, end)
    ov = sensor_overlap(daily)

    days = [date(2026, 10, 8) + timedelta(days=k) for k in range((last - date(2026, 10, 8)).days + 1)]
    fetch_noaa(days, firms.map_key(), prov.bbox())
    det = raw_detections(prov, days)
    sc, wd = sipongi_check(det), wib_daily(det)

    for name, df in [("kontinuitas_tahunan", ann), ("kontinuitas_uji", ct), ("musim", st), ("provinsi", pt),
                     ("cek_sipongi", sc), ("harian_wib", wd), ("overlap_n20", ov)]:
        df.to_csv(OUT / f"karhutla_{name}.csv", index=False, float_format="%.4f")
    plot_cumulative(daily, end, OUT / "karhutla_kumulatif.png")
    plot_daily(daily, OUT / "karhutla_harian.png")
    plot_provinces(pt, end, OUT / "karhutla_provinsi.png")
    plot_continuity(ann, OUT / "karhutla_kontinuitas.png")

    pd.set_option("display.width", 160)
    print(f"[OK] keluaran di {OUT.relative_to(firms.ROOT)} (data s.d. {end}, dibuat {datetime.now():%H:%M})")
    print("\nUji kontinuitas:\n" + ct.round(3).to_string(index=False))
    print("\nKontinuitas tahunan:\n" + ann.round(3).to_string(index=False))
    print("\nMusim (viirs/terra):\n" + st[st.series.isin(["viirs", "terra"])].round(2).to_string(index=False))
    print("\nProvinsi:\n" + pt.round(2).to_string(index=False))
    print("\nNOAA-20 vs S-NPP:\n" + ov.round(3).to_string(index=False))
    print("\nCek SiPongi:\n" + sc.to_string(index=False))
    print("\nHarian WIB:\n" + wd[wd.tanggal_wib >= "2026-10-15"].to_string(index=False))


if __name__ == "__main__":
    main()
