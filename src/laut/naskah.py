"""Tabel LaTeX untuk paper, langsung dari keluaran estimasi: PYTHONPATH=src .venv/bin/python -m laut.naskah → paper/tables/*.tex.

Direktori keluaran dikunci (O22, O23, O24), jadi tabel di paper hanya berubah bila sumbernya sengaja diganti. Baris pertama tiap berkas menyebut ID ledger dan
sumbernya; `tests/test_naskah.py` memastikan berkas yang di-commit sama dengan hasil fungsi ini."""
from __future__ import annotations

import pandas as pd

from laut import svar
from laut.svar import ROOT

O22, O23, O24 = (ROOT / "output" / f"2026-12-{h}" for h in (22, 23, 24))
TUJUAN = ROOT / "paper" / "tables"
NAMA = {"WRGDPSA": "World GDP", "COMM": "Commodity prices", "FEDFUNDS": "Federal funds rate", "TT": "Terms of trade", "REXPORT": "Real exports",
        "RGNESA": "Absorption", "RGDPSA": "Real GDP", "CPIPI": "Inflation", "IRATE": "Policy rate", "EXRATE": "REER"}
SIMBOL = {"WRGDPSA": "y^{*}", "COMM": "p^{c}", "FEDFUNDS": "i^{*}", "TT": r"\tau", "REXPORT": "x", "RGNESA": "a", "RGDPSA": "y", "CPIPI": r"\pi",
          "IRATE": "i", "EXRATE": "q"}
TREN = {"hamilton": "Hamilton", "hp": "HP", "kinked": "Broken trend"}


def angka(x: float, d: int = 2) -> str:
    if pd.isna(x):
        return "--"
    s = f"{abs(x):.{d}f}"
    return f"$-${s}" if x < 0 and float(s) != 0 else s


def _p(x: float) -> str:
    return "--" if pd.isna(x) else "$<$0.001" if x < 0.0005 else f"{x:.3f}"


def _tabel(ledger: str, sumber: str, kolom: str, kepala: list[str], baris: list[str]) -> str:
    return "\n".join([f"% {ledger}; {sumber}. Dibuat oleh laut.naskah, jangan disunting.", rf"\begin{{tabular}}{{@{{}}{kolom}@{{}}}}", r"\toprule",
                      *kepala, r"\midrule", *baris, r"\bottomrule", r"\end{tabular}", ""])


def _baris(*sel) -> str:
    return " & ".join(str(s) for s in sel) + r" \\"


def identifikasi() -> str:
    def daftar(v): return ", ".join(f"${SIMBOL[x]}$" for x in v) or "none"
    b = [_baris(NAMA[e], f"${SIMBOL[e]}$", daftar(svar.KONTEMPORER[e]), daftar(svar.LAG[e])) for e in svar.CH4_VARS]
    return _tabel("Lampiran 4.1 dan Tabel 4.1/4.2 disertasi", "laut.svar KONTEMPORER, LAG", r"llp{0.31\linewidth}p{0.33\linewidth}",
                  [_baris("Equation", "Symbol", "Contemporaneous regressors", "Lagged regressors other than own lags")], b[:5] + [r"\addlinespace"] + b[5:])


def replikasi() -> str:
    r, v = (pd.read_csv(O22 / f"svar_ringkas_{x}.csv", index_col=0) for x in ("rupiah", "volume"))
    b = [_baris({**NAMA, "SEMUA": "All equations"}[e], int(r.n_koef[e]), *(f"{100 * d[k][e]:.0f}" for d in (r, v) for k in ("dalam_2se", "tanda_sama")),
                *(angka(d["median_abs_selisih_se"][e]) for d in (r, v))) for e in r.index]
    return _tabel("F460", "output/2026-12-22/svar_ringkas_{rupiah,volume}.csv", "lrrrrrrr",
                  [r" & & \multicolumn{2}{c}{Rupiah} & \multicolumn{2}{c}{Volume} & \multicolumn{2}{c}{Median gap (s.e.)} \\",
                   r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}\cmidrule(l){7-8}",
                   _baris("Equation", "Coef.", "Within 2 s.e.", "Same sign", "Within 2 s.e.", "Same sign", "Rupiah", "Volume")], b[:-1] + [r"\midrule", b[-1]])


def stabilitas() -> str:
    s = pd.read_csv(O22 / "svar_stabilitas_sistem.csv")
    s = s[s.blok != "semua"].set_index(["sampel", "patahan", "uji", "blok", "de_tren"]).p
    b = []
    for sampel, nama in (("penuh", "Full"), ("pra-COVID", "To 2019Q4")):
        for q, uji in (("2005Q3", "pred"), ("2016Q3", "chow"), ("2016Q3", "pred"), ("2020Q1", "pred"), ("2026Q1", "pred")):
            if (sampel, q, uji, "domestik", "hamilton") in s.index:
                b.append(_baris(nama, q, {"pred": "Predictive", "chow": "Full"}[uji], *(_p(s[sampel, q, uji, k, t]) for k in ("domestik", "eksternal") for t in TREN)))
    return _tabel("F462", "output/2026-12-22/svar_stabilitas_sistem.csv", "lllrrrrrr",
                  [r" & & & \multicolumn{3}{c}{Domestic block} & \multicolumn{3}{c}{Foreign block (placebo)} \\", r"\cmidrule(lr){4-6}\cmidrule(l){7-9}",
                   _baris("Sample", "Break", "Chow test", *["Hamilton", "HP", "Broken"] * 2)], b)


def awal_sampel() -> str:
    """Pita Kilian (bawaan paper sejak 2026-12-24); perbandingan dengan persentil sederhana ada di `cakupan`."""
    r = pd.read_csv(O24 / "skenario_svar_respons.csv")
    r = r[(r.shock == "IRATE") & (r.respons == "EXRATE") & (r.de_tren == "hamilton")].set_index(["h", "awal"])
    b = []
    for h in (0, 1, 2, 4, 6, 8):
        b.append(_baris(h, "Estimate", *(angka(r.nilai[h, a]) for a in svar.START_DATES)))
        b.append(_baris("", "90\\% band", *(f"[{angka(r.p05[h, a])}, {angka(r.p95[h, a])}]" for a in svar.START_DATES)))
        b.append(r"\addlinespace")
    return _tabel("F464, F475", "output/2026-12-24/skenario_svar_respons.csv", "rlrrrr",
                  [r" & & \multicolumn{4}{c}{First quarter of the estimation sample} \\", r"\cmidrule(l){3-6}", _baris("Quarter", "", *svar.START_DATES)], b[:-1])


def cakupan() -> str:
    c = pd.read_csv(O23 / "svar_pita_cakupan.csv").groupby(["dgp", "h"])[["bawaan", "kilian"]].mean()
    b = [_baris(h, *(f"{100 * c.loc[(d, h), m]:.0f}" for d in ("OLS", "terkoreksi") for m in ("bawaan", "kilian"))) for h in range(1, 9)]
    return _tabel("F465", "output/2026-12-23/svar_pita_cakupan.csv", "rrrrr",
                  [r" & \multicolumn{2}{c}{OLS process} & \multicolumn{2}{c}{Bias-corrected process} \\", r"\cmidrule(lr){2-3}\cmidrule(l){4-5}",
                   _baris("Quarter", "Percentile", "Bias-corrected", "Percentile", "Bias-corrected")], b)


KANAL = [("Global risk (VIX)", O22 / "svar_premi_risiko.csv", {"varian": "VIX", "kanal": "REER (UIP)"}, "REER_risiko"),
         ("Oil price", O22 / "svar_energi.csv", {"varian": "minyak + non-BBM"}, "REER_OIL"),
         ("Bond spread over US", O22 / "svar_premi_indonesia.csv", {"varian": "nominal"}, "REER_premi"),
         ("Relative equity price", O23 / "svar_premi_ekuitas.csv", {"varian": "q utama (a)"}, "REER_q"),
         ("Interest/revenue", O23 / "svar_fiskal.csv", {"varian": "FIS utama (a)"}, "REER_fis")]


def kanal() -> str:
    b = []
    for nama, berkas, pilih, kol in KANAL:
        d = pd.read_csv(berkas)
        d = d[(d[list(pilih)] == pd.Series(pilih)).all(axis=1)].set_index("de_tren")
        for i, t in enumerate(TREN):
            x = d.loc[t]
            b.append(_baris(nama if i == 0 else "", TREN[t], f"{x.awal}--{x.get('akhir', '2026Q3')}", angka(x.REER_galat), angka(x[kol]), angka(x[kol] / x.REER_galat),
                            angka(x.maks_modulus)))
        b.append(r"\addlinespace")
    return _tabel("F466", "output/2026-12-22/svar_{premi_risiko,energi,premi_indonesia}.csv, output/2026-12-23/svar_{premi_ekuitas,fiskal}.csv", "lllrrrr",
                  [_baris("Added variable", "Filter", "Sample", "REER error", "Contribution", "Share", "Largest root")], b[:-1])


def uji_mundur() -> str:
    u = pd.read_csv(O23 / "dsa_uji_mundur_putusan.csv").set_index(["varian", "guncangan", "rasio"]).di_dalam
    b = [_baris(n, *(u[v, g, r] for g in ("B1", "B2") for r in ("d", "int_rev")))
         for v, n in (("utama", "Official primary path, average SFA"), ("aturan reaksi", "Fiscal reaction rule"), ("SFA nol", "Zero SFA"))]
    return _tabel("F452", "output/2026-12-23/dsa_uji_mundur_putusan.csv", "lrrrr",
                  [r" & \multicolumn{2}{c}{SVAR residuals} & \multicolumn{2}{c}{Block bootstrap} \\", r"\cmidrule(lr){2-3}\cmidrule(l){4-5}",
                   _baris("Variant", "Debt/GDP", "Interest/revenue", "Debt/GDP", "Interest/revenue")], b)


def karhutla_daya() -> str:
    """Daya uji F hotspot di persamaan PDB; dihitung sebelum koefisien hotspot dibaca. Tanpa desimal: galat simulasi ±1,5 poin (1.000 set)."""
    d = pd.read_csv(O24 / "karhutla_daya.csv").set_index("dampak_%")
    b = [_baris(angka(x), *(f"{100 * d.at[x, k]:.0f}" for k in ("daya_holm", "daya_5%"))) for x in (0.0, 0.13, 0.25, 0.5, 0.75, 1.0)]
    return _tabel("F478", "output/2026-12-24/karhutla_daya.csv", "rrr",
                  [_baris("True fall in GDP (per cent)", "Holm threshold", "5 per cent level")], b)


DASAR_PDB = {0.0: "None", 0.13: r"World Bank\tnote{a}", 0.25: "Assumed", 0.5: "Assumed"}


def karhutla_fiskal() -> str:
    """Lapisan 1, titik tengah resmi. Kasus belanja saja tidak punya versi 'tidak pulih'."""
    f = pd.read_csv(O24 / "karhutla_fiskal.csv")
    f = f[f.titik_tengah == "resmi"].assign(hilang=lambda x: x["PDB_2027_%"].abs()).set_index(["hilang", "belanja_T", "PDB_pulih", "kuartal"])
    u, r = f["Δ utang/PDB (pp)"], f["Δ bunga/pendapatan (pp)"]
    def sel(s, *k): return angka(s.get(k, float("nan")))
    b = []
    for kasus in (((0.0, 60),), tuple((h, 0) for h in DASAR_PDB if h), tuple((h, 60) for h in DASAR_PDB if h)):
        b += [_baris(angka(h), DASAR_PDB[h], g, sel(u, h, g, True, "2027Q4"), sel(u, h, g, True, "2031Q4"), sel(r, h, g, True, "2031Q4"),
                     sel(u, h, g, False, "2031Q4"), sel(r, h, g, False, "2031Q4")) for h, g in kasus] + [r"\addlinespace"]
    return _tabel("F394, F262, F480, F482", "output/2026-12-24/karhutla_fiskal.csv", "rlrrrrrr",
                  [r"\multicolumn{3}{@{}c}{Assumptions for 2027} & \multicolumn{3}{c}{GDP recovers in 2028} & \multicolumn{2}{c@{}}{GDP does not recover} \\",
                   r"\cmidrule(r){1-3}\cmidrule(lr){4-6}\cmidrule(l){7-8}",
                   _baris("GDP loss", "Basis", "Spending", "Debt", "Debt", "Interest", "Debt", "Interest"),
                   _baris("(per cent)", "", "(Rp trillion)", "2027Q4", "2031Q4", "2031Q4", "2031Q4", "2031Q4")], b[:-1])


TABEL = {"identification": identifikasi, "replication": replikasi, "stability": stabilitas, "start_dates": awal_sampel, "coverage": cakupan, "channels": kanal,
         "backtest": uji_mundur, "fire_power": karhutla_daya, "fire_fiscal": karhutla_fiskal}


def main() -> int:
    TUJUAN.mkdir(parents=True, exist_ok=True)
    for nama, f in TABEL.items():
        (TUJUAN / f"{nama}.tex").write_text(f(), encoding="utf-8")
        print(f"[OK] paper/tables/{nama}.tex")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
