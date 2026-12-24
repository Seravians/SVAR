"""Fase 4: skenario (a) MSCI Standalone, (b) BI Rate +50 bp, dan (c) depresiasi rupiah 10%. Rincian dan aturan: docs/metode-fase3.md
"Fase 4, skenario (b) dan (c)" serta "skenario (a) MSCI Standalone dan (d)". Skenario (d) ada di `laut.skenario_karhutla`.

Dua lapisan yang tidak dijumlahkan: akuntansi (paparan refixing, valuasi valas) dan respons SVAR di empat awal sampel.
(a) = pantulan saham (event study) × λ ke rupiah, lalu diskalakan dari (c); hasilnya batas atas, bukan ramalan.
Pita SVAR: 90% terkoreksi bias (Kilian 1998).
Keluaran: output/YYYY-MM-DD/skenario_{birate,kurs}_{akuntansi,svar}.csv, skenario_msci_{guncangan,svar,arus}.csv, skenario_dinamis.csv,
skenario_svar_respons.csv, dan skenario_svar.png

Pemakaian: PYTHONPATH=src .venv/bin/python -m laut.skenario    # (a), (b), (c), ±1 menit (bootstrap 4 awal sampel paralel)
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from functools import partial

import numpy as np
import pandas as pd

from laut import dsa, svar
from laut.profil_utang import POSISI, SERI, skb_beban_nol
from laut.sources import ROOT

BP = svar.START_SHOCKS["IRATE"]          # pp
PENERUSAN = (0.0, 0.5, 1.0)              # asumsi, bukan estimasi
DEPRESIASI = 0.10
SKB_2022_NOL = 40.0                      # F440: juga berbeban nol, serinya tidak disebut di sumber
SBN_NETO_2027, PENDAPATAN_2027 = 833.70, 3435.1      # F443, F399
SENS_YIELD, SENS_REV, SENS_BELANJA = 1.9, 5.3, 6.1   # F455: per +0,1 pp; per +Rp100/US$
H_LAPOR = (0, 1, 2, 4, 8)
# (a): masukan dari event study yang dikunci (peristiwa 15/10/2026); diganti dengan CAR keputusan MSCI bila sudah ada
EVENT = ROOT / "output" / "2026-12-23"
JENDELA_S = {"tengah": "[+0,+5]", "berat": "[+0,+1]"}
PI = (0.25, 0.5, 0.75)                   # asumsi: bagian kenaikan peluang Standalone yang sudah ada di harga sejak 15/10
ARUS = {"pasif MSCI (F006)": 5.6, "pasif + aktif, bawah (F156)": 4.3, "pasif + aktif, atas (F156)": 13.1}   # US$ mlr
CADEV = 147.9                            # US$ mlr, akhir Nov 2026 (F388)


# ---------------------------------------------------------------- (b) akuntansi


def paparan(seri: pd.DataFrame) -> pd.DataFrame:
    """Paparan BI Rate per blok pada satu tanggal posisi: `paparan` (triliun Rp) dan `porsi_12bln` = bagian dari 12 bulan pertama
    yang sudah memakai bunga baru, tertimbang posisi."""
    tgl = seri["tanggal"].iloc[0]
    rp = seri["valuta"].eq("IDR")
    vr = seri[rp & seri["jenis"].eq("Variable") & ~skb_beban_nol(seri)]
    # Tanggal kupon berikut sesudah kenaikan. Kupon tepat di tanggal posisi sudah ditetapkan, jadi berlaku siklus tiga bulan berikutnya.
    kupon = vr["kupon_berikut"].where(vr["kupon_berikut"] > tgl, vr["kupon_berikut"] + pd.DateOffset(months=3))
    tetap = seri[rp & ~seri["jenis"].eq("Variable") & ((seri["jatuh_tempo"] - tgl).dt.days <= 365)]
    sisa = lambda t: 1 - (t - tgl).dt.days / 365
    rata = lambda p, w: float((p * w).sum() / p.sum())
    baru = SBN_NETO_2027 * seri.loc[rp, "posisi_t"].sum() / seri["posisi_t"].sum()
    return pd.DataFrame({
        "paparan": {"A mengambang": vr["posisi_t"].sum(), "B jatuh tempo ≤1 th": tetap["posisi_t"].sum(), "C pembiayaan baru": baru},
        "porsi_12bln": {"A mengambang": rata(vr["posisi_t"], sisa(kupon)), "B jatuh tempo ≤1 th": rata(tetap["posisi_t"], sisa(tetap["jatuh_tempo"])),
                        "C pembiayaan baru": 0.5}})


def akuntansi_birate(seri: pd.DataFrame) -> pd.DataFrame:
    """Tambahan bunga (triliun Rp) per blok × penerusan. Baris `A batas bawah` tanpa SKB 2022 senilai Rp40 T, tidak ikut jumlah."""
    x = paparan(seri)
    x.loc["Jumlah"] = [x["paparan"].sum(), (x["paparan"] * x["porsi_12bln"]).sum() / x["paparan"].sum()]
    x.loc["A batas bawah"] = [x.at["A mengambang", "paparan"] - SKB_2022_NOL, x.at["A mengambang", "porsi_12bln"]]
    rows = []
    for blok, r in x.iterrows():
        for p in PENERUSAN:
            penuh = p * BP / 100 * r["paparan"]
            rows.append({"blok": blok, "paparan": r["paparan"], "penerusan_%": 100 * p, "setahun_penuh": penuh, "12_bulan_pertama": penuh * r["porsi_12bln"],
                         "pp_pendapatan": 100 * penuh / PENDAPATAN_2027, "%_bunga_UU": 100 * penuh / dsa.BUNGA_UU_2027})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- (c) akuntansi


def akuntansi_kurs(d: dict) -> pd.Series:
    """Depresiasi `DEPRESIASI`: valuasi utang dan bunga valas, posisi 2026Q3; bunga/pendapatan dengan dan tanpa kenaikan pendapatan."""
    z = d["t"].loc["2026Q3"]
    bunga_v = d["kupon_valas"][pd.Period("2026Q3", "Q")] + dsa.BUNGA_LN_2026
    dint = DEPRESIASI * bunga_v
    langkah = DEPRESIASI * z["eop"] / 100                 # kelipatan Rp100/US$
    dasar = 100 * dsa.BUNGA_UU_2027 / PENDAPATAN_2027
    drev = SENS_REV * langkah
    return pd.Series({
        "utang valas (T)": z["debt_fx"], "Δ utang (T)": DEPRESIASI * z["debt_fx"], "Δ utang/PDB (pp)": 100 * DEPRESIASI * z["debt_fx"] / z["gdp4"],
        "bunga valas setahun (T)": bunga_v, "Δ bunga (T)": dint, "bunga/pendapatan UU 2027 (%)": dasar,
        "Δ bunga/pendapatan, pendapatan tetap (pp)": 100 * dint / PENDAPATAN_2027,
        "Δ pendapatan menurut NK 2026 (T)": drev, "Δ belanja menurut NK 2026 (T)": SENS_BELANJA * langkah,
        "Δ bunga/pendapatan, pendapatan ikut naik (pp)": 100 * (dsa.BUNGA_UU_2027 + dint) / (PENDAPATAN_2027 + drev) - dasar,
        "Δ defisit menurut NK 2026 (T)": (SENS_BELANJA - SENS_REV) * langkah})


# ---------------------------------------------------------------- akuntansi dinamis (mesin DSA tanpa guncangan)


def dinamis(d: dict) -> pd.DataFrame:
    """Selisih jalur deterministik terhadap titik tengah di 2027Q4 dan 2031Q4. `d` = keluaran `dsa.titik_loncat`."""
    rows = []
    for versi in ("resmi", "pasar"):
        b = dsa.susun_basis(d, "2026Q4", dsa.AKHIR, versi)
        dasar = dsa.simulasi(b)
        kasus = {f"BI Rate +50 bp, penerusan {100 * p:.0f}%": b.dengan(y10=b.y10 + p * BP) for p in PENERUSAN}
        kasus["depresiasi 10%"] = b.dengan(e=b.e * (1 + DEPRESIASI))
        for nama, bb in kasus.items():
            x = dsa.simulasi(bb)
            for q in ("2027Q4", dsa.AKHIR):
                i = b.index.get_loc(pd.Period(q, "Q"))
                setahun = slice(i - 3, i + 1)
                rows.append({"titik_tengah": versi, "skenario": nama, "kuartal": q, "Δ utang/PDB (pp)": x["d"][0, i] - dasar["d"][0, i],
                             "Δ bunga/pendapatan (pp)": x["int_rev"][0, i] - dasar["int_rev"][0, i],
                             "Δ bunga setahun (T)": x["int"][0, setahun].sum() - dasar["int"][0, setahun].sum()})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- respons SVAR, empat awal sampel


def respons_svar(levels: pd.DataFrame, reps: int = 500) -> pd.DataFrame:
    """`svar.start_responses` untuk 4 awal sampel × 3 de-tren; pita terkoreksi bias (Kilian) untuk de-tren baseline."""
    fits = svar.start_fits(levels)
    keys = [k for k in fits if k[0] == svar.BASELINE_2026["trend"]]
    with ProcessPoolExecutor(len(keys)) as ex:
        boots = dict(zip(keys, ex.map(partial(svar.bootstrap_irf, reps=reps, horizon=svar.PEAK_H, koreksi=True), [fits[k] for k in keys])))
    return svar.start_responses(fits, boots)


def tabel_svar(r: pd.DataFrame, shock: str, horizons: tuple[int, ...] = H_LAPOR) -> pd.DataFrame:
    """Aturan pelaporan: rentang titik estimasi, pita 90% tiap awal sampel, dan `arah` hanya bila tanda sama di keempatnya."""
    r = r[(r["shock"] == shock) & r["h"].isin(horizons)]
    base = svar.BASELINE_2026["trend"]
    rows = []
    for (resp, h), g in r.groupby(["respons", "h"], sort=False):
        b = g[g["de_tren"] == base].set_index("awal")
        tanda = np.sign(b["nilai"])
        nol = b["nilai"].abs().max() < 1e-9          # urutan rekursif: respons dampak nol menurut konstruksi
        sama = tanda.nunique() == 1 and not nol
        row = {"respons": resp, "h": h, "min": b["nilai"].min(), "maks": b["nilai"].max(),
               "arah": "nol menurut urutan" if nol else ("naik" if tanda.iloc[0] > 0 else "turun") if sama else "tidak teridentifikasi",
               "pita_tanpa_nol": 0 if nol else int(((b["p05"] > 0) | (b["p95"] < 0)).sum())}
        for t in svar.STAB_TRENDS:
            if t != base:
                row[f"tanda_{t}"] = int((np.sign(g.loc[g["de_tren"] == t, "nilai"]) == tanda.iloc[0]).sum()) if sama else None
        for s in svar.START_DATES:
            row[s] = f"{b.at[s, 'nilai']:.2f} [{b.at[s, 'p05']:.2f}; {b.at[s, 'p95']:.2f}]"
        rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- (a) MSCI Standalone


def masukan_msci(folder=EVENT) -> tuple[dict[str, float], tuple[float, float]]:
    """(S per ukuran, selang 90% λ): CAR IHSG 15/10 (Dimson EEM) dan λ saham → rupiah (instrumen EIDO, H = 5)."""
    e = pd.read_csv(folder / "event_msci.csv")
    e = e[(e["aset"] == "IHSG") & (e["model"] == "Dimson EEM") & (e["peristiwa"] == "2026-10-15")].set_index("jendela")["CAR"]
    p = pd.read_csv(folder / "event_passthrough.csv").set_index("varian").loc["H = 5"]
    if not p["selang_utuh"]:
        raise ValueError("selang λ terputus; ujungnya tidak bisa dipakai sebagai rentang")
    return {k: float(e[j]) for k, j in JENDELA_S.items()}, (float(p["lo90"]), float(p["hi90"]))


def guncangan_msci(S: dict[str, float], lam: tuple[float, float], c: pd.Series) -> pd.DataFrame:
    """Sisa guncangan saham dan rentang rupiah (poin log ×100; negatif = melemah) per ukuran × π, serta akuntansi yang diskalakan dari (c)."""
    rows = []
    for k, s in S.items():
        for pi in PI:
            sisa = s * (1 - pi) / pi
            lo, hi = sorted(l * sisa for l in lam)
            row = {"ukuran": k, "S": s, "pi": pi, "S_sisa": sisa, "rupiah_min": lo, "rupiah_maks": hi}
            for nama, x in (("lemah", lo), ("kuat", hi)):
                kali = (np.exp(-x / 100) - 1) / DEPRESIASI
                row |= {f"Δ utang/PDB (pp), {nama}": kali * c["Δ utang/PDB (pp)"], f"Δ bunga (T), {nama}": kali * c["Δ bunga (T)"]}
            rows.append(row)
    return pd.DataFrame(rows)


def msci_svar(r: pd.DataFrame, g: pd.DataFrame, horizons: tuple[int, ...] = H_LAPOR) -> pd.DataFrame:
    """Respons (c) × rupiah/(−10): rentang titik atas kedua ujung λ × empat awal sampel, `batas` = |respons| terbesar di dalam pita."""
    r = r[(r["shock"] == "EXRATE") & (r["de_tren"] == svar.BASELINE_2026["trend"]) & r["h"].isin(horizons)]
    rows = []
    for _, x in g.iterrows():
        kali = np.array([x["rupiah_min"], x["rupiah_maks"]]) / svar.START_SHOCKS["EXRATE"]
        for (resp, h), b in r.groupby(["respons", "h"], sort=False):
            titik = np.outer(kali, b["nilai"])
            nol = np.abs(titik).max() < 1e-9
            arah = "nol menurut urutan" if nol else "naik" if (titik > 0).all() else "turun" if (titik < 0).all() else "tidak teridentifikasi"
            rows.append({"ukuran": x["ukuran"], "pi": x["pi"], "respons": resp, "h": h, "min": titik.min(), "maks": titik.max(), "arah": arah,
                         "batas": 0.0 if nol else np.abs(np.outer(kali, np.r_[b["p05"], b["p95"]])).max()})
    return pd.DataFrame(rows)


def arus_msci() -> pd.DataFrame:
    """Taksiran arus keluar pihak lain terhadap cadangan devisa. Tidak dikonversi menjadi rupiah atau yield (rancangan butir 6)."""
    return pd.DataFrame([{"taksiran": k, "US$ mlr": v, "% cadangan devisa": 100 * v / CADEV} for k, v in ARUS.items()])


def gambar(r: pd.DataFrame, path) -> None:
    from laut.plotstyle import INK, MUTED, SURFACE, plt, save, style
    warna = dict(zip(svar.START_DATES, ["#0d3b73", "#2a78d6", "#7fb0e8", "#eb6834"]))
    judul = {"EXRATE": "Real exchange rate", "RGNESA": "Absorption", "RGDPSA": "GDP", "CPIPI": "CPI inflation (pp)", "IRATE": "Policy rate (pp)"}
    baris = {"IRATE": "Policy rate +50 bp", "EXRATE": "Real depreciation of 10 log points"}
    fig, axes = plt.subplots(2, 4, figsize=(11, 5.4), facecolor=SURFACE)
    r = r[r["de_tren"] == svar.BASELINE_2026["trend"]]
    for i, (shock, nama) in enumerate(baris.items()):
        for ax, resp in zip(axes[i], [x for x in judul if x != shock]):
            style(ax)
            for awal, c in warna.items():
                g = r[(r["shock"] == shock) & (r["respons"] == resp) & (r["awal"] == awal)]
                ax.fill_between(g["h"], g["p05"], g["p95"], color=c, alpha=0.09, lw=0)
                ax.plot(g["h"], g["nilai"], color=c, lw=1.8, label=f"from {awal}")
            ax.axhline(0, color=MUTED, lw=0.8)
            ax.set_title(judul[resp], fontsize=9, color=INK, loc="left")
            ax.set_xticks(range(0, 9, 2))
        axes[i, 0].set_ylabel(nama, fontsize=8.5, color=INK)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), frameon=False, fontsize=8, loc="lower center", ncol=4, bbox_to_anchor=(0.5, 0.03))
    save(fig, path, "Horizontal axis: quarters. 100·log points unless stated. Shaded: 90% bias-corrected bands, one per sample start. Hamilton-filtered data.", (0, 0.08, 1, 1))


def main() -> int:
    if sys.argv[1:]:
        raise SystemExit(__doc__)
    out = ROOT / "output" / date.today().isoformat()
    out.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 220)
    pd.set_option("display.max_columns", 40)
    seri = pd.read_csv(SERI, parse_dates=["tanggal", "terbit", "jatuh_tempo", "kupon_berikut"])
    d = dsa.muat()
    b = akuntansi_birate(seri[seri["tanggal"].eq(POSISI)])
    c = akuntansi_kurs(d)
    dyn = dinamis(dsa.titik_loncat(d))
    r = respons_svar(d["levels"])
    S, lam = masukan_msci()
    g = guncangan_msci(S, lam, c)
    m = msci_svar(r, g)
    arus = arus_msci()
    for t, nama in ((g, "guncangan"), (m, "svar"), (arus, "arus")):
        t.to_csv(out / f"skenario_msci_{nama}.csv", index=False, float_format="%.6g")
    r.to_csv(out / "skenario_svar_respons.csv", index=False, float_format="%.6g")
    b.to_csv(out / "skenario_birate_akuntansi.csv", index=False, float_format="%.4f")
    c.to_csv(out / "skenario_kurs_akuntansi.csv", header=["nilai"], index_label="besaran", float_format="%.4f")
    dyn.to_csv(out / "skenario_dinamis.csv", index=False, float_format="%.4f")
    print(f"(b) BI Rate +50 bp, akuntansi statis per {POSISI.date()} (triliun Rp; penerusan = ASUMSI):\n" + b.round(2).to_string(index=False))
    print(f"Pembanding NK 2026 Tabel 6.1: +0,5 pp SBN 10 th → belanja +{SENS_YIELD * BP / 0.1:.1f} T")
    print("\n(c) Depresiasi 10%, akuntansi statis:\n" + c.round(2).to_string())
    print("\nAkuntansi dinamis, selisih terhadap titik tengah:\n" + dyn.round(2).to_string(index=False))
    for shock, nama in (("IRATE", "birate"), ("EXRATE", "kurs")):
        t = tabel_svar(r, shock)
        t.to_csv(out / f"skenario_{nama}_svar.csv", index=False, float_format="%.4f")
        print(f"\nSVAR, {nama}: titik [p05; p95] per awal sampel, Hamilton:\n" + t.round(2).to_string(index=False))
    print(f"\n(a) MSCI Standalone, λ = [{lam[0]}; {lam[1]}], π = ASUMSI; rupiah dalam poin log ×100, negatif = melemah:\n" + g.round(3).to_string(index=False))
    print("\nSVAR (a), semua S × π (rentang titik; batas = |respons| terbesar di dalam pita 90%):\n"
          + m[m["h"].isin([1, 4, 8])].pivot_table(index=["respons", "h"], columns=["ukuran", "pi"], values="batas").round(2).to_string())
    print("Arah selain 'tidak teridentifikasi' atau nol menurut urutan:", sorted(set(m["arah"]) - {"tidak teridentifikasi", "nol menurut urutan"}) or "tidak ada")
    print("\nArus keluar taksiran pihak lain:\n" + arus.round(1).to_string(index=False))
    gambar(r, out / "skenario_svar.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
