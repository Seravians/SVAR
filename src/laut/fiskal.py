"""Blok fiskal tahap 1: APBN kuartalan (pendapatan, perpajakan, bunga, saldo), utang pemerintah pusat, dinamika r − g.

Sumber dan cakupan (rincian, cacat data, dan alasan: docs/data.md "Blok fiskal"):
  arus 2002Q1–2023Q2   arsip IMF IFS lewat DBnomics (`idn_fis_*`); kumulatif sejak 2020Q3, jadi didiferensikan
  arus 2023Q3–terakhir APBN KiTa (Kemenkeu), transkripsi kumulatif di data/raw/fiskal/apbn_kita.csv
  total tahunan        BI SEKI IV.1–IV.3 (LKPP audited), patokan tiap tahun yang sudah lengkap
  utang                WB QPSD, diganti BI SSKI Tabel 15 di 2021Q1–2024Q4; `DEBT_FIX` 2015Q2, `DEBT_NEW` 2026Q3
Semua nilai rupiah dalam triliun. Bunga = keseimbangan primer − saldo bila tidak dicetak terpisah (cara F396).

Keluaran:
  data/processed/fiskal_kuartalan.csv
  output/YYYY-MM-DD/fiskal_mutu.csv, fiskal_dekomposisi.csv, fiskal_dekomposisi_tahunan.csv, fiskal_rg.csv, fiskal_utang.png

Pemakaian: PYTHONPATH=src .venv/bin/python -m laut.fiskal          # olah + laporan (tanpa jaringan)
           PYTHONPATH=src .venv/bin/python -m laut.fiskal unduh    # SEKI/SSKI + cek transkripsi terhadap PDF APBN KiTa
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from laut.build import load_raw
from laut.sources import RAW, ROOT, _get_bytes

DIR = RAW / "fiskal"
KITA = DIR / "apbn_kita.csv"
PDF = DIR / "kita_pdf"          # gitignored: bisa diunduh ulang, sha256 di manifest
MANIFEST = DIR / "manifest.json"
PROCESSED = ROOT / "data" / "processed" / "fiskal_kuartalan.csv"

BI = "https://www.bi.go.id/"
XLS = {
    "seki_4_1.xls": BI + "SEKI/tabel/TABEL4_1.xls",
    "seki_4_2.xls": BI + "SEKI/tabel/TABEL4_2.xls",
    "seki_4_3.xls": BI + "SEKI/tabel/TABEL4_3.xls",
    "sski_15.xls": BI + "id/statistik/ekonomi-keuangan/sski/Documents/Tabel_15.xls",
}
MEDIA = "https://api-djppr.kemenkeu.go.id/web/api/v1/media/"

FLOWS = ["rev", "tax", "int", "bal"]
START = "2002Q1"        # 2001 di arsip IFS = salinan 2003 (pendapatan dan bunga); 2000 memuat tahun anggaran April–Desember
IFS_YTD_FROM = "2020Q3"  # sejak kuartal ini IFS berisi kumulatif Jan–akhir kuartal, tanpa keterangan
IFS_LAST = "2023Q2"
SSKI_SPAN = ("2021Q1", "2024Q4")
# QPSD 2015Q2 = salinan persis 2014Q2. Pengganti: Bappenas, Laporan Ekonomi Triwulan II 2015, Tabel 15 (sumber Kemenkeu):
# total 2.864,18; valas = pinjaman luar negeri 689,38 + SBN valas 554,29.
DEBT_FIX = {"2015Q2": (2864.18, 689.38 + 554.29)}
# Kuartal yang belum terbit di QPSD. Tidak dipakai lagi begitu QPSD memuatnya. 2026Q3: total F398; valas = turunan F450
# (`profil_utang.utang_valas_turunan`), bukan angka resmi, dipakai atas keputusan pengguna 2026-12-23.
DEBT_NEW = {"2026Q3": (10326.93, 3160.67)}

# (file, kata kunci baris) untuk angka realisasi tahunan
SEKI_ROWS = {
    "rev": ("seki_4_1.xls", "Pendapatan Negara dan Hibah"),
    "tax": ("seki_4_1.xls", "Penerimaan Perpajakan"),
    "int": ("seki_4_2.xls", "Interest"),
    "exp": ("seki_4_2.xls", "Belanja Negara"),
    "bal": ("seki_4_3.xls", "Surplus / Defisit"),
}


# ---------------------------------------------------------------- pembaca


def _year(x) -> int | None:
    m = re.match(r"(19[89]\d|20\d\d)(?:\.0)?$", str(x).strip())
    return int(m[1]) if m else None


def parse_seki_annual(rows: list[tuple], label: str) -> dict[int, float]:
    """Baris realisasi `label` di satu lembar SEKI IV → {tahun: miliar Rp}. Bagian APBN (anggaran) di atas 'Realisasi'
    memakai label yang sama, jadi pencarian dimulai setelah baris itu. Kolom tahun ganda: yang pertama dipakai."""
    header = next(r for r in rows if sum(_year(x) is not None for x in r) >= 5)
    seen = False
    for r in rows:
        text = " ".join(x for x in r if isinstance(x, str))
        if not seen:
            seen = bool(re.search(r"\bRealisasi\b", text)) and len(text) < 60
            continue
        if label.lower() in text.lower():
            out: dict[int, float] = {}
            for h, x in zip(header, r):
                y = _year(h)
                if y and isinstance(x, (int, float)):
                    out.setdefault(y, float(x))
            return out
    raise ValueError(f"baris realisasi {label!r} tidak ditemukan")


def parse_sski_debt(rows: list[tuple]) -> pd.DataFrame:
    """SSKI Tabel 15 → utang total dan valas (triliun Rp), hanya kolom bulanan yang jatuh di akhir kuartal."""
    i = next(k for k, r in enumerate(rows) if any(str(x).strip() == "KOMPONEN" for x in r))
    months = {m: n for n, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}

    def find(pattern: str) -> tuple:
        return next(r for r in rows if any(isinstance(x, str) and re.fullmatch(pattern, x.strip()) for x in r[:3]))

    total, loan_fx, sbn_fx = find(r"Utang Pemerintah"), find(r"Valas"), find(r"SBN Valas.*")
    out, year = {}, None
    for j, (h, m) in enumerate(zip(rows[i], rows[i + 1])):
        year = _year(h) or year
        n = months.get(str(m).strip()[:3])
        if not (year and n and n % 3 == 0) or not isinstance(total[j], (int, float)):
            continue
        out[f"{year}Q{n // 3}"] = (total[j] / 1e3, (loan_fx[j] + sbn_fx[j]) / 1e3)
    df = pd.DataFrame(out, index=["debt", "debt_fx"]).T
    df.index = pd.PeriodIndex(df.index, freq="Q")
    return df.sort_index()


def _sheets(name: str) -> list[list[tuple]]:
    import xlrd   # hanya untuk .xls BI
    book = xlrd.open_workbook(DIR / name, on_demand=True)
    return [[tuple(s.row_values(i)) for i in range(s.nrows)] for s in book.sheets()]


def load_lkpp() -> pd.DataFrame:
    """Realisasi tahunan (LKPP audited), triliun Rp, 1990–tahun terakhir di SEKI."""
    books = {f: _sheets(f) for f in {f for f, _ in SEKI_ROWS.values()}}
    out = {}
    for k, (f, label) in SEKI_ROWS.items():
        vals: dict[int, float] = {}
        for rows in books[f]:
            vals.update(parse_seki_annual(rows, label))
        out[k] = pd.Series(vals) / 1e3
    return pd.DataFrame(out).sort_index()


# ---------------------------------------------------------------- arus kuartalan


def decumulate(ytd: pd.Series) -> pd.Series:
    """Kumulatif Jan–akhir kuartal → arus kuartal. Kuartal yang pendahulunya di tahun yang sama hilang menjadi NaN."""
    prev = ytd.reindex(ytd.index - 1).set_axis(ytd.index)
    return ytd.where(ytd.index.quarter == 1, ytd - prev)


def ifs_flows(raw: pd.DataFrame, ytd_from: str = IFS_YTD_FROM) -> pd.DataFrame:
    """Arus kuartal dari arsip IFS. Sejak `ytd_from` isinya kumulatif; kuartal sebelumnya di tahun peralihan masih arus,
    jadi dijumlahkan dulu supaya diferensinya benar."""
    k = pd.Period(ytd_from, "Q")
    ytd = raw.groupby(raw.index.year).cumsum()
    ytd.loc[raw.index >= k] = raw.loc[raw.index >= k]
    return ytd.apply(decumulate)


def load_kita(path: Path = KITA) -> pd.DataFrame:
    """Transkripsi APBN KiTa (kumulatif) → tabel kuartal × variabel. `int` = pb − bal bila tidak dicetak terpisah."""
    t = pd.read_csv(path)
    w = t.pivot(index="periode", columns="variabel", values="nilai")
    w.index = pd.PeriodIndex(w.index, freq="Q")
    implied = w["pb"] - w["bal"]
    gap = (w["int"] - implied).abs()
    if (gap > 0.15).any():   # pembulatan satu desimal di tiga angka
        raise ValueError(f"bunga ≠ keseimbangan primer − saldo: {gap[gap > 0.15].to_dict()}")
    w["int"] = w["int"].fillna(implied)
    return w[FLOWS].sort_index()


def splice_flows(ifs: pd.DataFrame, kita_ytd: pd.DataFrame, lkpp: pd.DataFrame) -> pd.DataFrame:
    """Arus kuartal belum dipatok: IFS s.d. `IFS_LAST`, lalu diferensi KiTa. Kuartal IV tanpa edisi KiTa = LKPP setahun."""
    ytd = ifs.groupby(ifs.index.year).cumsum()
    ytd = pd.concat([ytd, kita_ytd[kita_ytd.index > ifs.index[-1]]])
    for y in range(ifs.index[-1].year, ytd.index[-1].year + 1):
        q4 = pd.Period(f"{y}Q4", "Q")
        if q4 not in ytd.index and y in lkpp.index:
            ytd.loc[q4] = lkpp.loc[y, FLOWS]
    ytd = ytd.sort_index()
    full = pd.period_range(ytd.index[0], ytd.index[-1], freq="Q")
    if len(full) != len(ytd):
        raise ValueError(f"kuartal bolong: {list(full.difference(ytd.index).astype(str))}")
    return ytd.apply(decumulate)


def benchmark(flows: pd.DataFrame, lkpp: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Skalakan arus kuartal secara proporsional ke total LKPP untuk tahun lengkap. Saldo bisa berganti tanda, jadi yang
    diskalakan pendapatan dan belanja; saldo = selisihnya. Mengembalikan (arus, selisih % tahunan sebelum patokan)."""
    x = flows.assign(exp=flows["rev"] - flows["bal"])
    keys = ["rev", "tax", "int", "exp"]
    n = x["rev"].groupby(x.index.year).count()
    sums = x[keys].groupby(x.index.year).sum()
    years = [y for y in sums.index if n[y] == 4 and y in lkpp.index]
    factor = lkpp.loc[years, keys] / sums.loc[years]
    for y in years:
        x.loc[x.index.year == y, keys] *= factor.loc[y].to_numpy()
    x["bal"] = x["rev"] - x["exp"]
    return x[FLOWS], (1 / factor - 1) * 100


def quality(gap: pd.DataFrame) -> pd.Series:
    """Mutu profil kuartalan per tahun dari selisih terbesar terhadap LKPP: ≤1% baik, ≤5% sedang, >5% lemah."""
    worst = gap.abs().max(axis=1)
    return pd.cut(worst, [-np.inf, 1, 5, np.inf], labels=["baik", "sedang", "lemah"]).astype(str)


# ---------------------------------------------------------------- utang, kurs, PDB


def debt_stock(qpsd: pd.DataFrame, sski: pd.DataFrame) -> pd.DataFrame:
    """QPSD, ditimpa SSKI di `SSKI_SPAN` dan `DEBT_FIX`, disambung `DEBT_NEW`. Stok yang persis sama di dua kuartal =
    salinan, jadi error."""
    d = qpsd.copy()
    s = sski.loc[SSKI_SPAN[0]:SSKI_SPAN[1]]
    d.loc[s.index, ["debt", "debt_fx"]] = s
    d["sumber_utang"] = "QPSD"
    d.loc[s.index, "sumber_utang"] = "SSKI"
    new = {q: v for q, v in DEBT_NEW.items() if pd.Period(q, "Q") not in qpsd.dropna(subset=["debt"]).index}
    for table, label in ((DEBT_FIX, "koreksi"), (new, "sementara (valas turunan)")):
        for q, (tot, fx) in table.items():
            d.loc[pd.Period(q, "Q"), ["debt", "debt_fx"]] = [tot, fx]
            d.loc[pd.Period(q, "Q"), "sumber_utang"] = label
    d = d.sort_index()
    dup = d["debt"].round(2).duplicated(keep=False)
    if dup.any():
        raise ValueError(f"stok utang identik di dua kuartal: {list(d.index[dup].astype(str))}")
    return d


def load_eop() -> pd.Series:
    """Kurs akhir kuartal Rp/US$: IMF IFS (kurs tengah BI) selama tersedia, lalu JISDOR terakhir di kuartal itu."""
    ifs = load_raw("idn_usd_eop")
    j = pd.read_csv(RAW / "markets" / "bi_jisdor.csv", parse_dates=["date"]).sort_values("date")
    last = j.groupby(j["date"].dt.to_period("Q"))["idr_per_usd"].last()
    return pd.concat([ifs, last[last.index > ifs.index[-1]]])


def quarterly() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Tabel kuartalan lengkap dan tabel mutu tahunan."""
    lkpp = load_lkpp()
    raw = pd.DataFrame({k: load_raw(f"idn_fis_{k}") for k in FLOWS}).loc[START:IFS_LAST] / 1e6   # juta → triliun Rp
    flows, gap = benchmark(splice_flows(ifs_flows(raw), load_kita(), lkpp), lkpp)
    t = flows.assign(pb=flows["bal"] + flows["int"])
    mutu = quality(gap)
    t["mutu"] = [mutu.get(y, "belum diaudit") for y in t.index.year]

    qpsd = pd.DataFrame({"debt": load_raw("idn_debt_cg"), "debt_fx": load_raw("idn_debt_cg_fx")}) / 1e12
    t = t.join(debt_stock(qpsd, parse_sski_debt(_sheets("sski_15.xls")[0])))
    t["eop"] = load_eop().reindex(t.index)
    t["gdp4"] = (load_raw("idn_gdp_nom_sa").rolling(4).sum() / 1e12).reindex(t.index)
    t["rgdp4"] = (load_raw("idn_gdp_real_sa").rolling(4).sum() / 1e12).reindex(t.index)

    s4 = t[["rev", "tax", "int", "pb", "bal"]].rolling(4).sum()
    t["int_rev"] = 100 * s4["int"] / s4["rev"]
    t["int_tax"] = 100 * s4["int"] / s4["tax"]
    t["pb_gdp"] = 100 * s4["pb"] / t["gdp4"]
    t["bal_gdp"] = 100 * s4["bal"] / t["gdp4"]
    t["debt_gdp"] = 100 * t["debt"] / t["gdp4"]
    t["fx_share"] = 100 * t["debt_fx"] / t["debt"]
    return t, gap.assign(mutu=mutu)


# ---------------------------------------------------------------- dinamika utang (generalisasi pers. 5.13)

PARTS = ["primer", "bunga", "pertumbuhan", "inflasi", "kurs", "residu"]


def decompose(t: pd.DataFrame) -> pd.DataFrame:
    """Δ(utang/PDB) per kuartal dalam poin persen PDB; identitas eksak.

    D_t = D_{t−1} + INT_t − PB_t + (E_t/E_{t−1} − 1)·Dfx_{t−1} + SFA_t, d = D/Y, Y = PDB nominal 4 kuartal terakhir.
    Suku −g·d_{t−1}/(1+g) dipecah menjadi pertumbuhan riil −γ/(1+g) dan inflasi −π(1+γ)/(1+g), g = γ + π + γπ.
    `residu` = SFA: kas/SiLPA, pembiayaan investasi, penerbitan di bawah/atas par, kurs selain US$, beda pencatatan."""
    y, d = t["gdp4"], t["debt"]
    g = y / y.shift(1) - 1
    gam = t["rgdp4"] / t["rgdp4"].shift(1) - 1
    pi = (1 + g) / (1 + gam) - 1
    lag = 100 * d.shift(1) / y.shift(1)
    out = pd.DataFrame({
        "primer": -100 * t["pb"] / y,
        "bunga": 100 * t["int"] / y,
        "pertumbuhan": -gam / (1 + g) * lag,
        "inflasi": -pi * (1 + gam) / (1 + g) * lag,
        "kurs": 100 * (t["eop"] / t["eop"].shift(1) - 1) * t["debt_fx"].shift(1) / y,
    })
    out["delta"] = 100 * d / y - lag
    out["residu"] = out["delta"] - out[PARTS[:-1]].sum(axis=1, min_count=5)
    return out[PARTS + ["delta"]].dropna()


def annual_decomposition(dec: pd.DataFrame) -> pd.DataFrame:
    """Jumlah kontribusi per tahun kalender; `n` = jumlah kuartal (tahun berjalan belum penuh)."""
    by = dec.groupby(dec.index.year)
    return by.sum().assign(n=by.size())


def r_minus_g(t: pd.DataFrame, yield10: pd.Series | None = None) -> pd.DataFrame:
    """Selisih bunga–pertumbuhan, jendela 4 kuartal (%). i = Σ bunga / utang 4 kuartal lalu (efektif rata-rata); g = PDB
    nominal yoy. `pb_star` = keseimbangan primer (% PDB) yang menahan utang/PDB tanpa efek kurs dan SFA.
    `marjinal` = yield SUN 10 th − g: selisih yang berlaku bila seluruh utang dibiayai ulang pada yield pasar."""
    i = 100 * t["int"].rolling(4).sum() / t["debt"].shift(4)
    g = 100 * (t["gdp4"] / t["gdp4"].shift(4) - 1)
    gam = 100 * (t["rgdp4"] / t["rgdp4"].shift(4) - 1)
    out = pd.DataFrame({"i_efektif": i, "g_nominal": g, "g_riil": gam, "i_min_g": i - g})
    out["pb_star"] = (i - g) / (100 + g) * t["debt_gdp"].shift(4)
    out["pb_aktual"] = t["pb_gdp"]
    if yield10 is not None:
        out["yield10"] = yield10.reindex(t.index)
        out["marjinal"] = out["yield10"] - g
    return out.dropna(subset=["i_min_g"])


# ---------------------------------------------------------------- unduh dan cek transkripsi


def _pdf(guid: str) -> Path:
    p = PDF / f"{guid}.pdf"
    if not p.exists():
        content = _get_bytes(MEDIA + guid)
        if not content.startswith(b"%PDF"):
            raise ValueError(f"{guid} bukan PDF")
        p.write_bytes(content)
    return p


def number_on_page(text: str, printed: str) -> bool:
    """Angka tercetak sebagai token utuh: '18,0' tidak cocok dengan '118,0' atau '18,05'."""
    return re.search(rf"(?<![\d.,]){re.escape(printed)}(?!\d|[.,]\d)", text) is not None


def verify_kita() -> list[str]:
    """Setiap angka transkripsi harus tercetak di halaman yang dicatat. Baris tanpa GUID (dari ledger) tidak dicek di sini."""
    t = pd.read_csv(KITA, dtype={"tercetak": str})
    docs = t.dropna(subset=["guid"])
    PDF.mkdir(parents=True, exist_ok=True)
    guids = docs["guid"].unique()
    with ThreadPoolExecutor(4) as ex:
        paths = dict(zip(guids, ex.map(_pdf, guids)))
    pages = {(g, h): subprocess.run(["pdftotext", "-layout", "-f", str(h), "-l", str(h), str(paths[g]), "-"],
                                    capture_output=True, text=True, check=True).stdout
             for g, h in docs[["guid", "halaman"]].astype({"halaman": int}).drop_duplicates().itertuples(index=False)}
    bad = [f"{r.periode} {r.variabel} {n} (hlm. {int(r.halaman)})" for r in docs.itertuples()
           for n in r.tercetak.split("+") if not number_on_page(pages[r.guid, int(r.halaman)], n)]
    man = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    for g, p in paths.items():
        man[g] = {"url": MEDIA + g, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    MANIFEST.write_text(json.dumps(man, indent=2, sort_keys=True))
    print(f"[{'GAGAL' if bad else 'OK'}] APBN KiTa: {len(docs)} baris, {len(guids)} edisi" + "".join("\n  " + b for b in bad))
    return bad


def fetch() -> int:
    DIR.mkdir(parents=True, exist_ok=True)
    man = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    with ThreadPoolExecutor(4) as ex:
        for (name, url), content in zip(XLS.items(), ex.map(_get_bytes, XLS.values())):
            if not content.startswith(b"\xd0\xcf\x11\xe0"):
                raise ValueError(f"{name}: bukan file Excel ({content[:20]!r})")
            (DIR / name).write_bytes(content)
            man[name] = {"url": url, "sha256": hashlib.sha256(content).hexdigest(),
                         "fetched_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            print(f"[OK] {name}")
    MANIFEST.write_text(json.dumps(man, indent=2, sort_keys=True))
    return 1 if verify_kita() else 0


# ---------------------------------------------------------------- laporan


def plot(t: pd.DataFrame, ann: pd.DataFrame, path: Path) -> None:
    from laut.plotstyle import COLORS, INK, MUTED, SURFACE, plt, save, style
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.2, 6.4), facecolor=SURFACE)
    for ax in (a1, a2):
        style(ax)
    for col, label, c, dy in [("debt_gdp", "Debt / GDP", COLORS[0], 10), ("int_rev", "Interest / revenue", COLORS[1], -20)]:
        s = t[col].dropna()
        a1.plot(s.index.to_timestamp(), s, color=c, lw=2)
        a1.annotate(f"{label}: {s.iloc[-1]:.1f}", (s.index[-1].to_timestamp(), s.iloc[-1]), xytext=(-2, dy),
                    textcoords="offset points", ha="right", fontsize=8, color=INK)
    a1.set_ylim(0, 46)
    a1.set_ylabel("percent", fontsize=8, color=MUTED)
    a1.set_title("Central government debt / GDP and interest / revenue", fontsize=10, color=INK, loc="left")
    groups = {"Primary deficit": ["primer"], "Interest less growth and inflation": ["bunga", "pertumbuhan", "inflasi"],
              "Exchange rate and residual": ["kurs", "residu"]}
    up, dn = np.zeros(len(ann)), np.zeros(len(ann))
    for (label, cols), c in zip(groups.items(), COLORS):
        v = ann[cols].sum(axis=1).to_numpy()
        a2.bar(ann.index, v, bottom=np.where(v >= 0, up, dn), color=c, width=0.7, label=label, edgecolor=SURFACE)
        up, dn = up + np.clip(v, 0, None), dn + np.clip(v, None, 0)
    a2.plot(ann.index, ann["delta"], color=INK, lw=0, marker="D", ms=4, label="Change in debt / GDP")
    a2.axhline(0, color=MUTED, lw=0.8)
    a2.set_ylabel("pp of GDP", fontsize=8, color=MUTED)
    a2.set_title("Contributions to the annual change in debt / GDP", fontsize=10, color=INK, loc="left")
    a2.set_xticks(ann.index[::2])
    a2.legend(frameon=False, fontsize=8, loc="upper left")
    save(fig, path, f"Four-quarter sums; {ann.index[-1]} covers {int(ann['n'].iloc[-1])} quarters. "
                    "Sources: Ministry of Finance (LKPP, APBN KiTa), IMF IFS/QNEA, World Bank QPSD, BI.")


def main() -> int:
    if sys.argv[1:] == ["unduh"]:
        return fetch()
    if sys.argv[1:]:
        raise SystemExit(__doc__)
    out = ROOT / "output" / date.today().isoformat()
    out.mkdir(parents=True, exist_ok=True)
    t, gap = quarterly()
    dec = decompose(t)
    ann = annual_decomposition(dec)
    y10 = pd.read_csv(ROOT / "data" / "processed" / "ch4_levels.csv", index_col=0)["SUN10Y"]
    y10.index = pd.PeriodIndex(y10.index, freq="Q")
    rg = r_minus_g(t, y10)
    t.to_csv(PROCESSED, index_label="period", float_format="%.4f")
    for name, df in [("mutu", gap), ("dekomposisi", dec), ("dekomposisi_tahunan", ann), ("rg", rg)]:
        df.to_csv(out / f"fiskal_{name}.csv", index_label="period", float_format="%.4f")
    plot(t, ann, out / "fiskal_utang.png")

    pd.set_option("display.width", 170)
    print(f"[OK] {PROCESSED.relative_to(ROOT)} {t.index[0]}–{t.index[-1]}; laporan di {out.relative_to(ROOT)}")
    print("\nSelisih arus kuartalan terhadap LKPP sebelum patokan (%):\n" + gap.round(1).to_string())
    cols = ["int_rev", "int_tax", "pb_gdp", "bal_gdp", "debt_gdp", "fx_share"]
    print("\nRasio (jumlah 4 kuartal, %):\n" + t.loc[t.index.quarter == 4, cols].round(1).to_string())
    print("\n" + t[cols].tail(4).round(2).to_string())
    print("\nDekomposisi Δ utang/PDB (pp):\n" + ann.round(2).to_string())
    print("\nr − g (4 kuartal, %):\n" + rg.iloc[-12:].round(2).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
