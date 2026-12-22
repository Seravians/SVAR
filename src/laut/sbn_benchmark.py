"""Yield SUN seri benchmark harian (DJPPR, kuotasi Dealer Utama), 2007-03-20 s.d. terbaru.

Halaman: https://djppr.kemenkeu.go.id/daftarkuotasihargasbnseribenchmarkmingguan ("Daftar Kuotasi Harga SBN Seri
Benchmark"; diperbarui mingguan pada hari kerja pertama). API dan bentuk daftar dokumen sama dengan `laut.djppr`.
Dokumen SUN: Excel 2007–2009 dan 2010–2015 (satu lembar per tahun), Excel 2016–2024 (satu lembar), PDF 2025 dan PDF
tahun berjalan. Per tenor (5/7/10/15/20/30 th, bervariasi per tahun) ada kolom Harga dan Yield, dengan kupon dan jatuh
tempo seri di header. Seri benchmark berganti setiap tahun (10 th: 2024 FR0100, 2025 FR0103, 2026 FR0108), jadi seri
harian bisa melompat di awal tahun karena jatuh temponya bertambah, bukan karena pasar.

Kegunaan: premi Indonesia (spread SUN 10 th − UST 10 th) untuk sampel SVAR. OECD STES (`sources.idn_bond10y`) hanya
2012–2024 dan ternyata berupa posisi akhir bulan; sumber ini menutup 2007–2011 dan 2025–2026 (`docs/metode-fase3.md`).

Cek kualitas: yield dihitung ulang dari harga bersih, kupon (semesteran), dan jatuh tempo. Baris dengan selisih
> `TOL_PP` ditandai `outlier` dan tidak ikut agregat bulanan. Baris mentah tidak diubah. (Filter median bergulir sengaja
tidak dipakai: lonjakan Oktober–November 2008 nyata dan konsisten dengan harganya.)

Keluaran:
  data/raw/djppr/benchmark/daftar_dokumen.csv   judul,deskripsi,url,fetched_utc
  data/raw/djppr/files/<GUID>.xlsx|.pdf          file mentah (cache bersama `laut.djppr`)
  data/processed/sun_benchmark_harian.csv        date,tenor,seri,kupon,jatuh_tempo,harga,yield,yield_harga,outlier,sumber
  data/processed/sun10y_bulanan.csv              month,yield_avg,yield_eom,n_hari,n_outlier,seri   (yield dalam %)

Pemakaian: PYTHONPATH=src .venv/bin/python -m laut.sbn_benchmark
"""
from __future__ import annotations

import math
import re
import subprocess
from datetime import datetime
from pathlib import Path

import openpyxl
import pandas as pd
from scipy.optimize import brentq

from laut import djppr
from laut.sources import RAW, ROOT

OUT = RAW / "djppr" / "benchmark"
DAILY = ROOT / "data" / "processed" / "sun_benchmark_harian.csv"
MONTHLY = ROOT / "data" / "processed" / "sun10y_bulanan.csv"
OECD_CSV = RAW / "idn_bond10y.csv"
PAGE = "https://api-djppr.kemenkeu.go.id/web/api/v1/page?url=daftarkuotasihargasbnseribenchmarkmingguan"
COLS = ["date", "tenor", "seri", "kupon", "jatuh_tempo", "harga", "yield"]

TENOR_RE = re.compile(r"(\d{1,2})\s?Y\b")
SERI_RE = re.compile(r"FR\d{4}")
DATE_TOK = re.compile(r"\d{1,2}-[A-Z][a-z]{2}-\d{2}")
ROW_RE = re.compile(r"^\s*(\d{1,2}-[A-Z][a-z]{2}-\d{2})\s")
# Desimal koma (PDF s.d. "per 23 Oktober 2026") atau titik (mulai "per 30 Oktober 2026"). Sebelum 2026-11-04 hanya
# koma diterima, sehingga file titik terbaca 0 baris tanpa error dan seluruh 2026 hilang dari riwayat.
PCT_RE = re.compile(r"\d{1,2}[.,]\d{1,4}%")
PRICE_RE = re.compile(r"(?<![\d.,])\d{2,3}[.,]\d{2}(?![\d%])")
# Yield tercatat vs yield dari harga: kuotasi dibulatkan 0,01 (yield) dan 0,01 (harga ≈ 0,002 pp untuk 10 th), dan
# konvensi setelmen (T+2) diabaikan, jadi baris yang benar selisihnya jauh di bawah ambang ini.
TOL_PP = 0.25
# Sel yield rusak yang sudah diperiksa, per file (GUID): {(tanggal, tenor)}. Sel ini dilewati; sel lain yang di luar
# rentang tetap error. 2023 (FR0097, 20 th), 25–29/9/2023: kolom yield berisi harga 5 th dari baris yang sama
# (100,07; 99,78; 99,56; 99,46).
SEL_RUSAK = {"47013C28-D48E-4049-B083-148147C038A1": {("2023-09-25", 20), ("2023-09-26", 20), ("2023-09-27", 20),
                                                      ("2023-09-29", 20)}}
KOSONG = {"", "-", "NA", "N/A"}  # penanda sel kosong yang dipakai DJPPR (2021–2022: "NA" untuk 15 th)
# Salah ketik tahun, per (GUID, lembar): {tertulis: benar}; dicek dari urutan baris (tetangga hari bursa).
# Tanggal lain di luar tahun lembarnya tetap error.
KOREKSI_TANGGAL = {
    ("05F00F8F-9246-48F8-BB49-FE32E16A4382", "2011"): {"2010-01-04": "2011-01-04"},  # antara 3/1 dan 5/1/2011
    ("B36AFA5C-3BDA-4E07-8C1A-81AB29F1C507", "2009"): {"2008-01-08": "2009-01-08"},  # antara 7/1 dan 9/1/2009
}


def is_sun_quote(judul: str) -> bool:
    """Dokumen kuotasi harga SUN (bukan SBSN, bukan daftar seri 'SUN Seri Benchmark Tahun ...')."""
    return bool(re.search(r"Kuotasi Harga (SUN )?Seri Benchmark", judul)) and "SBSN" not in judul


def _kosong(v) -> bool:
    return v is None or (isinstance(v, str) and v.strip() in KOSONG)


def _yield_pct(v) -> float | None:
    """Excel menyimpan yield sebagai pecahan (0,0655). Teks '6,55%' juga diterima. Angka ≥ 0,5 ditolak karena
    berarti satuan lain (persen tanpa tanda %), dan menebak satuan bisa diam-diam salah 100 kali."""
    if _kosong(v):
        return None
    if isinstance(v, str):
        m = re.fullmatch(r"\s*(\d{1,2}[.,]\d+)\s*%\s*", v)
        if not m:
            raise ValueError(f"Yield teks tidak dikenali: {v!r}")
        return float(m.group(1).replace(",", "."))
    if not 0 < float(v) < 0.5:
        raise ValueError(f"Yield numerik di luar (0, 0,5): {v!r}")
    return round(float(v) * 100, 6)


def _price(v) -> float | None:
    if _kosong(v):
        return None
    if isinstance(v, str):
        v = v.strip().replace(".", "").replace(",", ".")
    return float(v)


def parse_sheet(rows: list[tuple], skip: frozenset | set = frozenset()) -> pd.DataFrame:
    """Satu lembar Excel → `COLS`. Baris header diawali 'Tanggal'; tiga baris berikutnya: seri, kupon (pecahan),
    jatuh tempo. `skip` = {(tanggal, tenor)} sel rusak yang sudah diperiksa (`SEL_RUSAK`)."""
    head = next((i for i, r in enumerate(rows) if r and isinstance(r[0], str) and r[0].startswith("Tanggal")), None)
    if head is None:
        raise ValueError("Baris header 'Tanggal/ Date' tidak ditemukan")
    cols = {j: int(m.group(1)) for j, c in enumerate(rows[head])
            if isinstance(c, str) and (m := TENOR_RE.fullmatch(c.strip()))}
    if 10 not in cols.values():
        raise ValueError(f"Tenor 10 Y tidak ada di header: {rows[head]}")
    seri, kupon, tempo = rows[head + 1], rows[head + 2], rows[head + 3]
    recs = []
    for r in rows[head + 4:]:
        if not r or not isinstance(r[0], datetime):
            continue
        date = r[0].strftime("%Y-%m-%d")
        for j, tenor in cols.items():
            if (date, tenor) in skip:
                continue
            y = _yield_pct(r[j + 1] if j + 1 < len(r) else None)
            if y is None:
                continue
            recs.append({"date": date, "tenor": tenor, "seri": seri[j],
                         "kupon": round(kupon[j] * 100, 6) if isinstance(kupon[j], float | int) else None,
                         "jatuh_tempo": tempo[j].strftime("%Y-%m-%d") if isinstance(tempo[j], datetime) else None,
                         "harga": _price(r[j]), "yield": y})
    return pd.DataFrame(recs, columns=COLS)


def parse_excel(path: Path) -> pd.DataFrame:
    """Semua lembar. Bila nama lembar berupa tahun, setiap tanggal harus jatuh di tahun itu (setelah koreksi)."""
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    skip = SEL_RUSAK.get(path.stem, frozenset())
    parts = []
    for ws in wb.worksheets:
        df = parse_sheet(list(ws.iter_rows(values_only=True)), skip)
        df["date"] = df["date"].replace(KOREKSI_TANGGAL.get((path.stem, ws.title.strip()), {}))
        if re.fullmatch(r"\d{4}", ws.title.strip()):
            luar = sorted(set(df.loc[df["date"].str[:4] != ws.title.strip(), "date"]))
            if luar:
                raise ValueError(f"{path.name} lembar {ws.title}: tanggal di luar tahun lembar {luar[:5]}")
        parts.append(df)
    return pd.concat(parts, ignore_index=True).drop_duplicates()


def _centers(line: str, regex: re.Pattern) -> list[tuple[float, re.Match]]:
    return [((m.start() + m.end()) / 2, m) for m in regex.finditer(line)]


def parse_layout_text(text: str) -> pd.DataFrame:
    """Keluaran `pdftotext -layout` → `COLS`.

    Setiap halaman mengulang header tenor ("5Y  10 Y  15 Y  20 Y"), baris seri, baris kupon (diawali "Tanggal"), dan
    baris jatuh tempo; posisi kolomnya bisa bergeser antarhalaman, jadi diperbarui setiap kali header muncul. Angka
    dipetakan ke tenor dengan pusat header terdekat, sehingga sel kosong (mis. 15/20 th awal Januari 2025) tidak
    menggeser kolom. Dua yield yang jatuh ke tenor yang sama dalam satu baris = layout berubah, jadi error.
    """
    tenors: list[tuple[float, int]] = []
    meta: dict[str, dict[int, str | float]] = {}

    def nearest(c: float) -> int:
        return min(tenors, key=lambda t: abs(t[0] - c))[1]

    recs = []
    for line in text.splitlines():
        if PCT_RE.search(line) is None:
            hdr = _centers(line, TENOR_RE)
            if len(hdr) >= 2:
                tenors = [(c, int(m.group(1))) for c, m in hdr]
                meta = {"seri": {}, "kupon": {}, "jatuh_tempo": {}}
                continue
            if not tenors:
                continue
            if codes := _centers(line, SERI_RE):
                meta["seri"] = {nearest(c): m.group(0) for c, m in codes}
            elif len(dates := _centers(line, DATE_TOK)) >= 2:  # baris jatuh tempo (baris data selalu memuat "%")
                meta["jatuh_tempo"] = {nearest(c): datetime.strptime(m.group(0), "%d-%b-%y").strftime("%Y-%m-%d")
                                       for c, m in dates}
            continue
        if "Tanggal" in line:
            if tenors:
                meta["kupon"] = {nearest(c): float(m.group(0)[:-1].replace(",", ".")) for c, m in _centers(line, PCT_RE)}
            continue
        row = ROW_RE.match(line)
        if not row:
            continue
        if not tenors:
            raise ValueError(f"Baris data sebelum header tenor: {line.strip()}")
        date = datetime.strptime(row.group(1), "%d-%b-%y").strftime("%Y-%m-%d")
        prices = {nearest(c): float(m.group(0).replace(",", ".")) for c, m in _centers(line, PRICE_RE)}
        seen = set()
        for c, m in _centers(line, PCT_RE):
            tenor = nearest(c)
            if tenor in seen:
                raise ValueError(f"Dua yield untuk tenor {tenor} pada {date}: {line.strip()}")
            seen.add(tenor)
            recs.append({"date": date, "tenor": tenor, "seri": meta["seri"].get(tenor),
                         "kupon": meta["kupon"].get(tenor), "jatuh_tempo": meta["jatuh_tempo"].get(tenor),
                         "harga": prices.get(tenor), "yield": float(m.group(0)[:-1].replace(",", "."))})
    return pd.DataFrame(recs, columns=COLS)


def parse_file(path: Path) -> pd.DataFrame:
    if path.suffix == ".pdf":
        text = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True,
                              check=True).stdout
        return parse_layout_text(text)
    return parse_excel(path)


def ytm_from_price(clean: float, kupon: float, jatuh_tempo: str, settle: str) -> float:
    """Yield (%, majemuk semesteran) dari harga bersih per 100 untuk obligasi kupon tetap semesteran.
    Bunga berjalan: porsi hari aktual dalam periode kupon berjalan. NaN bila input tidak lengkap/tidak masuk akal."""
    if any(v is None or (isinstance(v, float) and math.isnan(v)) for v in (clean, kupon, jatuh_tempo)):
        return math.nan
    mat, s = pd.Timestamp(jatuh_tempo), pd.Timestamp(settle)
    if mat <= s or clean <= 0:
        return math.nan
    six = pd.DateOffset(months=6)
    nxt = mat
    while nxt - six > s:
        nxt -= six
    prev = nxt - six
    n = ((mat.year - nxt.year) * 12 + mat.month - nxt.month) // 6 + 1
    frac = (nxt - s).days / (nxt - prev).days
    c = kupon / 2
    dirty = clean + c * (1 - frac)

    def f(y: float) -> float:
        r = y / 200
        return sum(c / (1 + r) ** (frac + k) for k in range(n)) + 100 / (1 + r) ** (frac + n - 1) - dirty

    try:
        return brentq(f, -5.0, 80.0)
    except ValueError:
        return math.nan


def combine(parts: list[pd.DataFrame]) -> pd.DataFrame:
    """Gabung semua dokumen. Salinan identik dibuang; (date, tenor) ganda dengan yield berbeda = error."""
    df = pd.concat(parts, ignore_index=True).drop_duplicates(["date", "tenor", "seri", "yield"])
    dup = df[df.duplicated(["date", "tenor"], keep=False)]
    if len(dup):
        raise ValueError(f"Tanggal/tenor ganda dengan nilai berbeda: {dup.head(6).to_dict('records')}")
    return df.sort_values(["tenor", "date"], ignore_index=True)


def check_prices(df: pd.DataFrame, tol: float = TOL_PP) -> pd.DataFrame:
    """Tambah `yield_harga` (yield dari harga) dan `outlier` (|yield − yield_harga| > tol). Tanpa harga/kupon/jatuh
    tempo yang sah, cek tidak bisa dilakukan dan baris tidak ditandai."""
    df = df.copy()
    df["yield_harga"] = [round(ytm_from_price(p, k, t, d), 4)
                         for p, k, t, d in zip(df["harga"], df["kupon"], df["jatuh_tempo"], df["date"])]
    df["outlier"] = (df["yield"] - df["yield_harga"]).abs() > tol
    return df


def monthly(df: pd.DataFrame, tenor: int = 10) -> pd.DataFrame:
    """Rata-rata dan posisi akhir bulan (tanpa outlier), jumlah hari, dan seri benchmark yang dipakai."""
    d = df[df.tenor == tenor].assign(month=lambda x: x["date"].str[:7])
    g = d[~d.outlier].sort_values("date").groupby("month")
    out = pd.DataFrame({
        "yield_avg": g["yield"].mean().round(4),
        "yield_eom": g["yield"].last(),
        "n_hari": g.size(),
        "n_outlier": d.groupby("month")["outlier"].sum().astype(int),
        "seri": g["seri"].agg(lambda s: "/".join(dict.fromkeys(s.dropna()))),
    })
    return out.reset_index()


def compare_oecd(m: pd.DataFrame, path: Path = OECD_CSV) -> dict | None:
    """Cek silang dengan OECD STES (2012–2024) bila file mentahnya ada, terhadap rata-rata bulanan dan posisi akhir
    bulan DJPPR (definisi OECD untuk Indonesia tidak tertulis; nilai 2024-11/12 sama dengan akhir bulan SSKI BI)."""
    if not path.exists():
        return None
    o = pd.read_csv(path)
    o = o.set_index(o.columns[0])[o.columns[1]].rename("oecd")
    j = m.set_index("month")[["yield_avg", "yield_eom"]].join(o, how="inner").dropna()
    res = {"n": len(j), "awal": j.index.min(), "akhir": j.index.max()}
    for col in ("yield_avg", "yield_eom"):
        d = j[col] - j["oecd"]
        res[col] = {"selisih_rata": round(float(d.mean()), 3), "selisih_maks_abs": round(float(d.abs().max()), 3),
                    "bulan_maks": d.abs().idxmax(), "korelasi": round(float(j[col].corr(j["oecd"])), 4)}
    return res


def build(docs: pd.DataFrame, refresh_current: bool = True) -> pd.DataFrame:
    """Unduh (cache per GUID) dan parse semua dokumen kuotasi SUN. Dokumen dua tahun terbaru di daftar selalu diunduh
    ulang: file diganti mingguan, jadi kuotasi akhir Desember bisa baru terbit setelah tahun berganti."""
    docs = docs[docs["judul"].map(is_sun_quote)]
    tahun = docs["judul"].map(lambda j: djppr.tahun_judul(j)[1])
    terbaru = sorted(set(tahun))[-2:]
    parts = []
    for i, doc in docs.iterrows():
        current = refresh_current and tahun[i] in terbaru
        path = djppr.download(doc["url"]) if current else djppr.fetch(doc["url"])
        df = parse_file(path)
        if df.empty:
            raise ValueError(f"Kuotasi tanpa baris terbaca (format berubah?): {doc['judul']} {doc['deskripsi']} "
                             f"({path.name})")
        parts.append(df.assign(sumber=path.name))
    return check_prices(combine(parts))[COLS + ["yield_harga", "outlier", "sumber"]]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    docs = djppr.list_documents(PAGE)
    docs.to_csv(OUT / "daftar_dokumen.csv", index=False)
    sun = docs[docs["judul"].map(is_sun_quote)]
    print(f"[OK] daftar dokumen: {len(docs)} entri, {len(sun)} kuotasi SUN; terbaru: "
          f"{sun.iloc[0]['judul']} — {sun.iloc[0]['deskripsi']}")
    df = build(docs)
    DAILY.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(DAILY, index=False)
    t10 = df[df.tenor == 10]
    gap = (t10["yield"] - t10["yield_harga"]).abs()
    print(f"[OK] harian {df.date.min()} s.d. {df.date.max()}: {len(df)} baris; 10 th {len(t10)} hari; cek harga: "
          f"{int(gap.notna().sum())} bisa dicek, |selisih| median {gap.median():.3f} / p99 {gap.quantile(.99):.3f} pp; "
          f"outlier {int(t10.outlier.sum())}: {t10.loc[t10.outlier, ['date', 'yield', 'yield_harga']].to_dict('records')}")
    m = monthly(df)
    m.to_csv(MONTHLY, index=False)
    last = t10.iloc[-1]
    print(f"[OK] bulanan 10 th {m.month.iloc[0]} s.d. {m.month.iloc[-1]} ({len(m)} bulan); terakhir "
          f"{last.date} {last.seri} {last['yield']:.2f}%")
    print(f"[cek] OECD STES vs DJPPR: {compare_oecd(m)}")


if __name__ == "__main__":
    main()
