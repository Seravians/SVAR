"""Kepemilikan SBN domestik yang dapat diperdagangkan (DJPPR Kemenkeu), per jenis investor, harian.

Halaman: https://djppr.kemenkeu.go.id/kepemilikansbndomestikyangdapatdiperdagangkan (SPA Angular).
API konten: GET https://api-djppr.kemenkeu.go.id/web/api/v1/page?url=<path> -> Data.PageContentLive (JSON string)
berisi entri {"@judul", "@deskripsi", "@link"}; @link = .../web/api/v1/media/<GUID>.
Cakupan: 2003–2013 bulanan (tidak diparse); harian 2014–2024 (Excel, satu lembar per bulan; 2014–2015 di workbook
2007–2015) dan 2025–2026 (PDF per bulan, bulan berjalan diperbarui).
Angka dalam triliun Rupiah, nilai nominal, jadi perubahan harian ≈ arus beli/jual, bukan efek harga.
2014–2015 hanya total SBN per kelompok (sun/sbsn kosong) dan rincian kelompoknya berbeda: lihat docs/data.md.

Keluaran:
  data/raw/djppr/daftar_dokumen.csv            judul,deskripsi,url,fetched_utc
  data/raw/djppr/files/<GUID>.pdf|.xlsx        file mentah
  data/raw/djppr/kepemilikan_harian_2026.csv   date,kelompok,sun,sbsn,total          (arsip PDF terbaru)
  data/processed/sbn_kepemilikan_harian.csv    date,kelompok,sun,sbsn,total,sumber   (2014–terakhir)
Butuh `pdftotext` (poppler-utils).

Pemakaian: PYTHONPATH=src .venv/bin/python -m laut.djppr
"""
from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import openpyxl
import pandas as pd

from laut.markets import merge_csv
from laut.sources import RAW, ROOT, _get, _get_bytes

OUT = RAW / "djppr"
HISTORY = ROOT / "data" / "processed" / "sbn_kepemilikan_harian.csv"
ARSIP = OUT / "kepemilikan_harian_2026.csv"  # gabungan setiap PDF terbaru yang pernah diunduh (merge_csv)
PAGE = "https://api-djppr.kemenkeu.go.id/web/api/v1/page?url=kepemilikansbndomestikyangdapatdiperdagangkan"

# (pola awal label ternormalisasi, kelompok), dicek berurutan. Label Excel/PDF 2016+ dan Excel 2014–2015
# (dwibahasa) dipetakan ke nama yang sama.
KELOMPOK = [
    (r"BANK\b", "bank"),                               # "BANK*", "BANK/BANKS"
    (r"Bank Konvensional", "bank_konvensional"),
    (r"Bank Syariah", "bank_syariah"),
    (r"Institusi (Negara|Pemerintah)", "institusi_negara"),
    (r"Bank Indonesia \(gross\)", "bi_gross"),
    (r"Bank Indonesia\b|\(net\b", "bi_net"),           # 2014–2015 "Bank Indonesia *": termasuk repo SUN ke BI
    (r"SBN yang digunakan", "bi_opmon"),               # bi_net = bi_gross − bi_opmon
    (r"NON-BANK", "non_bank"),
    (r"Reksadana", "reksadana"),
    (r"Asuransi dan Dana Pensiun", "asuransi_dapen"),  # 2020+
    (r"Asuransi", "asuransi"),                         # 2014–2019
    (r"Dana Pensiun", "dana_pensiun"),                 # 2014–2019
    (r"Non Residen|Asing", "non_residen"),
    (r"(Termasuk|incl\.) Pemerintah", "non_residen_resmi"),
    (r"Sekuritas", "sekuritas"),                       # 2014–2015; sesudahnya masuk lain-lain
    (r"Individu", "individu"),
    (r"Lain-lain", "lain_lain"),
    (r"TOTAL\b", "total"),
]
# Identitas tabel: induk = Σ komponen (komponen yang tidak dilaporkan pada suatu periode diabaikan)
IDENTITAS = {
    "total": ["bank", "institusi_negara", "non_bank"],
    "bank": ["bank_konvensional", "bank_syariah"],
    "non_bank": ["reksadana", "asuransi", "dana_pensiun", "asuransi_dapen", "non_residen", "sekuritas",
                 "individu", "lain_lain"],
}
SHEET_BULANAN = re.compile(r"20(0\d|1[0-3])(-\d{4})?")  # lembar 2007–2013 di workbook 2007–2015
# Salah ketik tanggal header per file (GUID): {tanggal tertulis: tanggal benar}. Dicek dari urutan hari kerja dan
# deskripsi dokumen ("3 Januari s.d. 30 Desember 2022"; lembar Dec ...12-29 lalu "2023-12-30").
KOREKSI_TANGGAL = {"482356CB-E592-4F53-B7B3-B337A8E59392": {"2023-12-30": "2022-12-30"}}
DATE_RE = re.compile(r"\d{1,2}-[A-Z][a-z]{2}-\d{2}")
# Angka selalu 2 desimal; pemisahnya beda antarfile ("1.130,25" atau "1,130.25"). "-" berdiri sendiri = nol.
NUM_RE = re.compile(r"\(?-?\d[\d.,]*[.,]\d{2}\)?(?!\d)|(?<!\S)-(?!\S)")
LABEL_RE = re.compile(r"\s*((?:-\s)?[A-Za-z(][^\d]*?)(?=\s{2,}|$)")  # label kiri, berakhir di ≥2 spasi
TAIL_RE = re.compile(r"(?:-\s)?\(?[A-Za-z]")  # label cermin (Inggris) di sisi kanan halaman terakhir
SECTION_B = re.compile(r"\bB\. (Dalam|In) ")


def list_documents(page: str = PAGE) -> pd.DataFrame:
    """Semua entri {@judul, @deskripsi, @link} di halaman DJPPR (dipakai juga oleh `laut.sbn_benchmark`)."""
    content = json.loads(json.loads(_get(page))["Data"]["PageContentLive"])

    def walk(x):
        if isinstance(x, dict):
            if "@link" in x:
                yield {"judul": x.get("@judul", ""), "deskripsi": x.get("@deskripsi", ""), "url": x["@link"]}
            for v in x.values():
                yield from walk(v)
        elif isinstance(x, list):
            for v in x:
                yield from walk(v)

    df = pd.DataFrame(list(walk(content)))
    df["fetched_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return df


def kelompok(label: str) -> str | None:
    lab = " ".join(label.split()).lstrip("- ")
    return next((k for pat, k in KELOMPOK if re.match(pat, lab)), None)


def _num(s: str) -> float:
    if s == "-":
        return 0.0
    d = s.strip("()-")
    v = float(re.sub(r"[.,]", "", d[:-3]) + "." + d[-2:])
    return -v if s[0] in "(-" else v


def parse_sheet(rows: list[tuple]) -> pd.DataFrame:
    """Bagian A satu lembar Excel. 2016+: kolom SUN/SBSN/TOTAL per tanggal; 2014–2015: satu kolom total SBN."""
    h = next(i for i, r in enumerate(rows) if any(isinstance(v, datetime) for v in r))
    cols = [(j, v.date().isoformat()) for j, v in enumerate(rows[h]) if isinstance(v, datetime)]
    split = "SUN" in [str(v).strip() for v in rows[h + 1]]
    recs = []
    for r in rows[h + 1:]:
        if not isinstance(r[0], str) or not r[0].strip():
            continue
        k = kelompok(r[0])
        if k is None:
            raise ValueError(f"Label tidak dikenal: {r[0]!r}")
        for j, d in cols:
            # sel SUN/SBSN kosong = nol (setara "-" di PDF); diverifikasi oleh identitas total = SUN + SBSN
            v = tuple(0.0 if x is None else x for x in r[j:j + 2]) + (r[j + 2],) if split else (None, None, r[j])
            if not all(isinstance(x, (int, float)) for x in (v if split else v[2:])):
                raise ValueError(f"{d} '{k}': nilai bukan angka {v}")
            recs.append({"date": d, "kelompok": k, "sun": v[0], "sbsn": v[1], "total": v[2]})
        if k == "total":
            break
    return pd.DataFrame(recs)


def parse_excel(path: Path) -> pd.DataFrame:
    wb = openpyxl.load_workbook(path, data_only=True)
    sheets = [ws for ws in wb.worksheets if not SHEET_BULANAN.fullmatch(ws.title.strip())]
    return pd.concat([parse_sheet(list(ws.iter_rows(values_only=True))) for ws in sheets], ignore_index=True)


def _section_a(page: str) -> tuple[list[str], list[str]]:
    """(tanggal, baris) Bagian A satu halaman: setelah baris tanggal pertama, sampai baris tanggal berikutnya/Bagian B."""
    lines = page.split("\n")
    i = next(i for i, l in enumerate(lines) if DATE_RE.search(l))
    body = []
    for line in lines[i + 1:]:
        if DATE_RE.search(line) or SECTION_B.search(line):
            break
        body.append(line)
    return [datetime.strptime(d, "%d-%b-%y").date().isoformat() for d in DATE_RE.findall(lines[i])], body


def parse_layout_text(text: str) -> pd.DataFrame:
    """Parse Bagian A (triliun Rp) dari keluaran `pdftotext -layout` menjadi format panjang.

    Tabel lebar terpotong ke beberapa halaman (dipisah form feed). Label baris hanya ada di halaman 1, jadi baris
    angka di halaman berikutnya dipasangkan menurut urutan. Satu tanggal bisa terbelah di batas halaman (tanggalnya
    tercetak di kedua halaman), jadi angka tiap baris disambung dulu baru dipotong per tiga (SUN, SBSN, TOTAL).
    """
    rows, dates, vals = None, [], []
    for page in (p for p in text.split("\f") if DATE_RE.search(p)):
        ds, body = _section_a(page)
        dates += ds[1:] if dates and ds[0] == dates[-1] else ds
        found, pending = [], None  # pending: label baris teks tanpa angka (mis. "Bank Indonesia" di atas angkanya)
        for line in body:
            m = LABEL_RE.match(line)
            seg = line[m.end():] if m else line
            t = TAIL_RE.search(seg)
            nums = [_num(v) for v in NUM_RE.findall(seg[:t.start()] if t else seg)]
            if not nums:
                pending = m.group(1) if m else pending
                continue
            found.append((m.group(1) if m else pending, nums))
            pending = None
        if rows is None:
            rows = [kelompok(lab or "") for lab, _ in found]
            if None in rows:
                raise ValueError(f"Label tidak dikenal: {[lab for (lab, _), k in zip(found, rows) if k is None]}")
            vals = [[] for _ in rows]
        elif len(found) != len(rows):
            raise ValueError(f"{len(found)} baris angka, diharapkan {len(rows)} seperti di halaman 1")
        for v, (_, nums) in zip(vals, found):
            v += nums
    recs = []
    for k, v in zip(rows, vals):
        if len(v) != 3 * len(dates):
            raise ValueError(f"Baris '{k}': {len(v)} angka, diharapkan {3 * len(dates)}")
        recs += [{"date": d, "kelompok": k, "sun": v[3 * i], "sbsn": v[3 * i + 1], "total": v[3 * i + 2]}
                 for i, d in enumerate(dates)]
    return pd.DataFrame(recs)


def parse_file(path: Path) -> pd.DataFrame:
    if path.suffix == ".pdf":
        text = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True,
                              check=True).stdout
        return parse_layout_text(text)
    return parse_excel(path)


def identity_gaps(df: pd.DataFrame) -> pd.DataFrame:
    """Selisih identitas per tanggal (triliun Rp): induk − Σ komponen, bi_net − (bi_gross − bi_opmon),
    dan maks |total − SUN − SBSN| antarkelompok."""
    w = df.pivot(index="date", columns="kelompok", values="total")
    w = w.reindex(columns=sorted(set(w.columns) | {k for p in IDENTITAS.values() for k in p} | {"bi_gross", "bi_opmon"}))
    gaps = {k: w[k] - w[parts].sum(axis=1, min_count=1) for k, parts in IDENTITAS.items()}
    gaps["bi_net"] = w["bi_net"] - (w["bi_gross"] - w["bi_opmon"])
    gaps["sun_sbsn"] = (df["total"] - df["sun"] - df["sbsn"]).abs().groupby(df["date"]).max()
    return pd.DataFrame(gaps)


def download(url: str) -> Path:
    raw = _get_bytes(url)
    ext = ".pdf" if raw[:4] == b"%PDF" else (".xlsx" if raw[:2] == b"PK" else ".xls")
    path = OUT / "files" / (url.rsplit("/", 1)[-1] + ext)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return path


def fetch(url: str) -> Path:
    """File mentah dari cache (nama = GUID media); unduh bila belum ada."""
    cached = sorted((OUT / "files").glob(url.rsplit("/", 1)[-1] + ".*"))
    return cached[0] if cached else download(url)


def build_history(docs: pd.DataFrame, arsip: pd.DataFrame | None = None) -> pd.DataFrame:
    """Seri harian 2014–terakhir dari semua dokumen harian di daftar (Excel 2014–2024, PDF 2025+).

    Excel memuat kolom ganda: salinan identik (mis. 2019-10-17 dua kali, akhir bulan lalu di awal lembar 2016) dan
    kolom pembanding di luar tahun dokumen (2015-12-31 di lembar JAN 2016). Salinan identik dibuang; kolom luar
    tahun dibuang hanya bila tanggalnya ada di dokumen tahunnya sendiri. Sisa tanggal ganda = error.

    `arsip` (isi `kepemilikan_harian_2026.csv`) mengisi tanggal yang tidak dimuat dokumen terdaftar mana pun, dengan
    `sumber` = nama file arsip. Kasus nyata 2026-11-04: DJPPR membuka file November (hanya 2/11) dan menghapus file
    Oktober (s.d. 30/10) dari daftar, sehingga tanpa arsip seluruh Oktober hilang dari riwayat. Dokumen terdaftar
    tetap diutamakan; begitu file Oktober terdaftar lagi, arsip tidak dipakai untuk tanggal itu.
    """
    parts = []
    for _, doc in docs[docs["deskripsi"].str.contains("harian", case=False)].iterrows():
        path = fetch(doc["url"])
        df = parse_file(path).drop_duplicates()
        df["date"] = df["date"].replace(KOREKSI_TANGGAL.get(path.stem, {}))
        years = [int(y) for y in re.findall(r"20\d\d", doc["judul"])]
        df["luar"] = ~df["date"].str[:4].astype(int).between(min(years), max(years))
        parts.append(df.assign(sumber=path.name))
    df = pd.concat(parts, ignore_index=True)
    orphan = set(df.loc[df.luar, "date"]) - set(df.loc[~df.luar, "date"])
    if orphan:
        raise ValueError(f"Tanggal di luar tahun dokumennya tanpa padanan (salah ketik?): {sorted(orphan)}")
    df = df[~df.luar].drop(columns="luar")
    dup = df[df.duplicated(["date", "kelompok"], keep=False)]
    if len(dup):
        raise ValueError(f"Tanggal ganda dengan nilai berbeda: {sorted(dup['date'].unique())[:5]}")
    if arsip is not None:
        extra = arsip[~arsip["date"].isin(df["date"])][["date", "kelompok", "sun", "sbsn", "total"]]
        df = pd.concat([df, extra.assign(sumber=ARSIP.name)], ignore_index=True)
    num = ["sun", "sbsn", "total"]
    df[num] = df[num].astype(float).round(6)  # Excel menyimpan s.d. Rp1 juta; buang sisa floating point
    return df.sort_values(["date", "kelompok"], ignore_index=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    docs = list_documents()
    docs.to_csv(OUT / "daftar_dokumen.csv", index=False)
    print(f"[OK] daftar dokumen: {len(docs)} entri; terbaru: {docs.iloc[0]['judul']} — {docs.iloc[0]['deskripsi']}")
    pdfs_2026 = docs[docs["judul"].str.contains("2026")]
    path = download(pdfs_2026.iloc[0]["url"])  # bulan berjalan: selalu unduh ulang
    df = merge_csv(ARSIP, parse_file(path), ["date", "kelompok"])
    nr = df[df.kelompok == "non_residen"].set_index("date")["total"].astype(float)
    print(f"[OK] non-residen s.d. {nr.index[-1]}: Rp{nr.iloc[-1]:.2f} T (Δ harian {nr.diff().iloc[-1]:+.2f} T)")
    hist = build_history(docs, arsip=df)
    dari_arsip = sorted(hist.loc[hist.sumber == ARSIP.name, "date"].unique())
    if dari_arsip:
        print(f"[CATATAN] {len(dari_arsip)} hari ({dari_arsip[0]} s.d. {dari_arsip[-1]}) tidak dimuat dokumen "
              f"terdaftar; diambil dari arsip {ARSIP.name}")
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    hist.to_csv(HISTORY, index=False)
    gaps = identity_gaps(hist).abs().max().round(3).to_dict()
    print(f"[OK] riwayat {hist.date.min()} s.d. {hist.date.max()}: {hist.date.nunique()} hari; "
          f"selisih identitas maks (T): {gaps}")


if __name__ == "__main__":
    main()
