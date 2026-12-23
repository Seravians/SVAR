"""Data bagian B blok fiskal (stochastic DSA): profil jatuh tempo dan refixing, proyeksi resmi, batas hukum. Data saja, tanpa simulasi.

Desain: docs/metode-fase3.md "Bagian B". Sumber, definisi, dan celah data: docs/data.md "Data bagian B".

Masukan (data/raw/fiskal/):
  dsa_dokumen.csv         kode, judul, URL dokumen (file di dsa_dok/, gitignored; sha256 di manifest.json)
  utang_transkripsi.csv   indikator risiko resmi, posisi utang, arus pokok pinjaman
  proyeksi_resmi.csv      proyeksi dan postur resmi per edisi; rentang disimpan sebagai min–maks
  batas_hukum.csv         kutipan batas 60%/3% PDB
  ids/*.json              World Bank IDS: jadwal pokok dan bunga pinjaman luar negeri (general government)

Keluaran:
  data/processed/sbn_seri.csv          posisi SBN per seri, 13 tanggal
  data/processed/utang_refixing.csv    porsi jatuh tempo dan refixing per tanggal: SBN (dihitung) dan utang total (resmi)
  data/processed/utang_jatuh_tempo.csv pokok jatuh tempo per tahun sejak 30 Sep 2026

Pemakaian: PYTHONPATH=src .venv/bin/python -m laut.profil_utang          # olah + cek (tanpa jaringan)
           PYTHONPATH=src .venv/bin/python -m laut.profil_utang unduh    # dokumen + cek transkripsi terhadap halaman
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from laut.fiskal import DIR, MANIFEST, PROCESSED as FISKAL, number_on_page
from laut.sources import ROOT, _get_bytes

DOK = DIR / "dsa_dok"            # gitignored: bisa diunduh ulang, sha256 di manifest
DOKUMEN = DIR / "dsa_dokumen.csv"
TRANSKRIPSI = DIR / "utang_transkripsi.csv"
PROYEKSI = DIR / "proyeksi_resmi.csv"
HUKUM = DIR / "batas_hukum.csv"
IDS = DIR / "ids"
SULNI = ROOT / "data" / "processed" / "sulni_pinjaman.csv"
SERI = ROOT / "data" / "processed" / "sbn_seri.csv"
REFIXING = ROOT / "data" / "processed" / "utang_refixing.csv"
JATUH_TEMPO = ROOT / "data" / "processed" / "utang_jatuh_tempo.csv"

IDS_URL = "https://api.worldbank.org/v2/sources/6/country/IDN/series/{}/counterpart-area/WLD/time/all/data?format=json&per_page=200"
IDS_POKOK = ["DT.AMT.OFFT.GG.CD", "DT.AMT.PCBK.GG.CD", "DT.AMT.PROP.GG.CD"]   # kreditor resmi, bank komersial, swasta lain
IDS_BUNGA = ["DT.INT.OFFT.GG.CD", "DT.INT.PCBK.GG.CD"]
POSISI = pd.Timestamp("2026-09-30")   # tanggal awal simulasi bagian B
AKHIR = 2031

# ---------------------------------------------------------------- posisi SBN per seri (DJPPR)

BULAN = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
JENIS = re.compile(r"^(Zero|Fixed|Variable) Coupon", re.I)
KURS = re.compile(r"\(IDR/([A-Z]{3})\) is ([\d.,]+)")
PER = re.compile(r"As of (\w+ \d{1,2}, \d{4})")
BARIS = re.compile(r"^\s*(\d+)\s+(\S.*?)\s+(\d{1,2}-\w{3}-\d{4})\s+(\d{1,2}-\w{3}-\d{4})\s+(?:(\d{1,2}-\w{3}-\d{4})\s+)?"
                   r"(?:([\d.,]+)%\s*)?([A-Z]{3})\s+([\d.,]+)\s*$")


def _tanggal(s: str) -> pd.Timestamp:
    d, m, y = s.split("-")
    return pd.Timestamp(int(y), BULAN[m[:3]], int(d))


def baris_pdf(text: str) -> list[tuple]:
    """Teks PDF → baris (no, seri, terbit, jatuh tempo, kupon berikut, kupon %, valuta, posisi) atau (teks,)."""
    out = []
    for line in text.splitlines():
        m = BARIS.match(line)
        if m:
            kupon = float(m[6].replace(",", ".")) if m[6] else 0.0
            out.append((int(m[1]), m[2].strip(), _tanggal(m[3]), _tanggal(m[4]), _tanggal(m[5]) if m[5] else pd.NaT,
                        kupon, m[7], float(re.sub(r"[.,]", "", m[8]))))
        elif line.strip():
            out.append((re.sub(r"\s+", " ", line.strip()),))
    return out


def baris_buku(rows: list[tuple], datemode: int | None = None) -> list[tuple]:
    """Lembar Excel → bentuk yang sama dengan `baris_pdf`. Kupon di Excel berupa pecahan (0,0825) atau persen."""
    def tgl(x):
        if isinstance(x, datetime):
            return pd.Timestamp(x)
        if isinstance(x, (int, float)) and 1000 < x < 80000 and datemode is not None:   # nomor seri tanggal Excel
            import xlrd
            return pd.Timestamp(xlrd.xldate_as_datetime(x, datemode))
        return pd.NaT
    out = []
    for r in rows:
        c = [x for x in r if x not in (None, "")]
        if not c:
            continue
        dates = [i for i, x in enumerate(c) if tgl(x) is not pd.NaT]
        if len(dates) >= 2 and isinstance(c[-1], (int, float)) and re.fullmatch(r"[A-Z]{3}", str(c[-2]).strip()):
            mid = c[dates[1] + 1:-2]
            nxt = next((tgl(x) for x in mid if tgl(x) is not pd.NaT), pd.NaT)
            rate = next((float(x) for x in mid if isinstance(x, (int, float)) and tgl(x) is pd.NaT), 0.0)
            out.append((c[0], str(c[dates[0] - 1]).strip(), tgl(c[dates[0]]), tgl(c[dates[1]]), nxt,
                        rate * 100 if rate < 1 else rate, str(c[-2]).strip(), float(c[-1])))
        else:
            out.append((re.sub(r"\s+", " ", " ".join(f"{x:.0f}" if isinstance(x, float) else str(x) for x in c)).strip(),))
    return out


def susun_seri(rows: list[tuple]) -> tuple[pd.DataFrame, float, dict[str, float]]:
    """Baris → (tabel seri, total tercetak Rp, kurs). Gagal bila jumlah seri dalam rupiah ≠ GRAND TOTAL tercetak."""
    jenis, dagang, total, per, kurs, seri = None, True, np.nan, None, {"IDR": 1.0}, []
    for r in rows:
        if len(r) > 1:
            seri.append((*r[1:], jenis, dagang))
            continue
        s = r[0]
        if m := JENIS.match(s):
            jenis = m[1].capitalize()
        elif re.search(r"NON.?TRADABLE SECURITIES", s) and "TOTAL" not in s.upper():
            dagang = False
        elif s.upper().startswith("GRAND TOTAL"):
            total = float(re.sub(r"\D", "", s.split("IDR")[-1]))
        for a, b in KURS.findall(s):
            kurs[a] = float(b.replace(",", ""))
        if per is None and (m := PER.search(s)):
            per = pd.Timestamp(datetime.strptime(m[1], "%B %d, %Y"))
    t = pd.DataFrame(seri, columns=["seri", "terbit", "jatuh_tempo", "kupon_berikut", "kupon", "valuta", "posisi", "jenis", "diperdagangkan"])
    if per is None or np.isnan(total) or t["jenis"].isna().any():
        raise ValueError(f"tanggal, total, atau jenis kupon tidak terbaca ({per}, {total})")
    if hilang := set(t["valuta"]) - set(kurs):
        raise ValueError(f"kurs tidak tercetak: {hilang}")
    t["posisi_t"] = t["posisi"] * t["valuta"].map(kurs) / 1e12
    if abs(t["posisi_t"].sum() * 1e12 / total - 1) > 1e-6:
        raise ValueError(f"{per.date()}: jumlah {len(t)} seri {t['posisi_t'].sum():.3f} T ≠ total tercetak {total / 1e12:.3f} T")
    t.insert(0, "tanggal", per)
    return t, total / 1e12, kurs


def baca_posisi(path: Path) -> pd.DataFrame:
    """Berkas posisi SBN (PDF, .xls, .xlsx) → tabel seri. Buku kerja berisi satu lembar per tanggal; dipakai tanggal terakhir."""
    raw = path.read_bytes()
    if raw.startswith(b"%PDF"):
        text = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=True).stdout
        return susun_seri(baris_pdf(text))[0]
    if raw.startswith(b"PK"):
        import openpyxl
        book = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        lembar, mode = {n: lambda n=n, k=None: list(book[n].iter_rows(values_only=True, max_row=k)) for n in book.sheetnames}, None
    else:
        import xlrd
        book = xlrd.open_workbook(file_contents=raw, on_demand=True)
        mode = book.datemode
        lembar = {n: lambda n=n, k=None: [tuple(book.sheet_by_name(n).row_values(i))
                                          for i in range(min(k or 10**6, book.sheet_by_name(n).nrows))] for n in book.sheet_names()}
    per = {}
    for n, get in lembar.items():
        m = PER.search(" ".join(str(x) for r in get(k=6) for x in r if x))
        if m:
            per[n] = datetime.strptime(m[1], "%B %d, %Y")
    return susun_seri(baris_buku(lembar[max(per, key=per.get)](), mode))[0]


# ---------------------------------------------------------------- pinjaman luar negeri


def baca_sulni(path: Path) -> pd.DataFrame:
    """SULNI Tabel II.6/II.7 → posisi dan pembayaran pokok pinjaman luar negeri pemerintah (tanpa SBN), juta US$, bulanan 2015–."""
    import openpyxl
    with zipfile.ZipFile(path) as z:
        nama = next(n for n in z.namelist() if "TABEL_PEMERINTAH" in n)
        book = openpyxl.load_workbook(io.BytesIO(z.read(nama)), read_only=True, data_only=True)
    kreditor = ("Bilateral", "Multilateral", "Bank Komersial", "Pemasok")
    out = {}
    for lembar, kolom in [("Tbl II.6", "posisi"), ("Tbl II.7", "pokok")]:
        rows = list(book[lembar].iter_rows(values_only=True))
        bank_sentral = next(i for i, r in enumerate(rows) if any(str(c).startswith("2.  Bank Sentral") or str(c).startswith("2. Bank Sentral") for c in r))
        label = [" ".join(str(c) for c in r[:6] if c is not None) for r in rows]
        pilih = [i for i in range(7, bank_sentral) if any(k in label[i] for k in kreditor)]
        if kolom == "pokok":
            pilih = [i + 1 for i in pilih]
            if any("Pokok" not in label[i] for i in pilih):
                raise ValueError("SULNI II.7: baris pokok tidak di tempatnya")
        if len(pilih) != len(kreditor):
            raise ValueError(f"SULNI {lembar}: {len(pilih)} baris kreditor")
        tahun, s = None, {}
        for j, bulan in enumerate(rows[6]):
            if str(bulan)[:3] not in BULAN:
                continue
            if bulan.startswith("Jan"):
                tahun = int(str(rows[5][j])[:4])
            s[pd.Period(year=tahun, month=BULAN[bulan[:3]], freq="M")] = sum(float(rows[i][j] or 0) for i in pilih)
        out[kolom] = pd.Series(s)
    return pd.DataFrame(out).sort_index()


def baca_ids(seri: str) -> pd.Series:
    """Satu seri IDS (US$) → juta US$ per tahun. Tahun sesudah tanggal data = jadwal atas utang yang sudah dikontrak."""
    data = json.loads((IDS / f"{seri}.json").read_text())["source"]["data"]
    s = {int(next(v["value"] for v in r["variable"] if v["concept"] == "Time")): r["value"] for r in data}
    return pd.Series(s, dtype=float).dropna().sort_index() / 1e6


# ---------------------------------------------------------------- profil


def porsi(t: pd.DataFrame) -> pd.Series:
    """Indikator SBN satu tanggal, definisi Nota Keuangan. Refixing = berbunga mengambang ATAU jatuh tempo ≤ 1 tahun."""
    hari = (t["jatuh_tempo"] - t["tanggal"]).dt.days
    kupon = (t["kupon_berikut"] - t["tanggal"]).dt.days
    vr, dekat, valas = t["jenis"].eq("Variable"), hari <= 365, t["valuta"].ne("IDR")
    p = t["posisi_t"]
    return pd.Series({
        "sbn": p.sum(), "sbn_valas": p[valas].sum(), "sbn_vr": p[vr].sum(), "sbn_jt1": p[dekat].sum(), "sbn_refix": p[vr | dekat].sum(),
        "sbn_skb": p[skb(t)].sum(), "sbn_skb_nol": p[skb_beban_nol(t)].sum(),
        "sbn_jt3": p[hari <= 3 * 365.25].sum(), "sbn_jt5": p[hari <= 5 * 365.25].sum(),
        "sbn_atm": (p * hari).sum() / p.sum() / 365.25,
        "sbn_atr": (p * hari.where(~vr, kupon.fillna(hari))).sum() / p.sum() / 365.25})


def skb(t: pd.DataFrame) -> pd.Series:
    """SBN berbagi beban dengan BI (KB II dan III): SUN seri VR0034 ke atas."""
    no = t["seri"].str.extract(r"^VR(\d{4})")[0].astype(float)
    return no >= 34


def skb_beban_nol(t: pd.DataFrame) -> pd.Series:
    """Kuponnya dikembalikan penuh oleh BI: KB II *public goods* (terbit 2020, Rp397,56 T) dan KB III 2 Des 2021 (Rp58 T).
    Rp40 T dari terbitan 2022 juga berbeban nol, tetapi serinya tidak disebut di sumber, jadi tidak termasuk di sini."""
    return skb(t) & (t["terbit"].dt.year.eq(2020) | t["terbit"].eq(pd.Timestamp("2021-12-02")))


def tabel_refixing(seri: pd.DataFrame, transkripsi: pd.DataFrame, utang: pd.Series) -> pd.DataFrame:
    """SBN dihitung per seri; utang total = indikator resmi akhir tahun yang sama; pinjaman = selisihnya (turunan)."""
    t = pd.DataFrame({k: porsi(g) for k, g in seri.groupby("tanggal")}).T
    t["kuartal"] = pd.PeriodIndex(t.index, freq="Q")
    t["utang"] = t["kuartal"].map(utang)
    ind = transkripsi[transkripsi["pakai"].eq("ya")].pivot(index="tanggal", columns="variabel", values="nilai")
    ind.index = pd.PeriodIndex(ind.index, freq="Q")
    for k in INDIKATOR:
        t[f"resmi_{k}"] = t["kuartal"].map(ind[k])
    t["pinjaman"] = t["utang"] - t["sbn"]
    for k in ("vr", "jt1", "refix"):
        t[f"pinjaman_{k}"] = t[f"resmi_{k}"] / 100 * t["utang"] - t[f"sbn_{k}"]
    return t


INDIKATOR = ["vr", "vr_nonskb", "refix", "fx", "jt1", "jt3", "jt5", "atm"]


def jatuh_tempo(t: pd.DataFrame, ids: pd.Series, terbayar: float, apbn: pd.DataFrame, kurs: float) -> pd.DataFrame:
    """Pokok jatuh tempo per tahun, triliun Rp. SBN dari daftar seri (pasti). Pinjaman luar negeri: jadwal IDS (US$, dikurangi
    pokok yang sudah dibayar Jan–Sep) dan angka APBN; tahun tanpa sumber dibiarkan kosong."""
    th = t["jatuh_tempo"].dt.year
    valas = t["valuta"].ne("IDR")
    out = pd.DataFrame({"sbn_rupiah": t["posisi_t"][~valas].groupby(th).sum(), "sbn_valas": t["posisi_t"][valas].groupby(th).sum()}).fillna(0.0)
    awal = t["tanggal"].iloc[0].year
    sisa = ids[ids.index >= awal].copy()
    sisa[awal] -= terbayar
    out["pinjaman_ln_ids_usd"] = sisa.reindex(out.index)
    out["pinjaman_ln_ids"] = out["pinjaman_ln_ids_usd"] * kurs / 1e6
    apbn = apbn[apbn.index > awal]   # angka APBN tahun berjalan mencakup setahun penuh, bukan sisa tahun
    out["pinjaman_ln_apbn"] = apbn["pokok_pinjaman_ln"].reindex(out.index)
    out["pinjaman_dn_apbn"] = apbn["pokok_pinjaman_dn"].reindex(out.index)
    return out


# ---------------------------------------------------------------- cek transkripsi terhadap sumber


def rapikan(text: str) -> str:
    """Samakan tanda pisah rentang: '1,5 – 3,5', '1,5 -3,5', dan '1,5-3,5' dianggap sama. '-1,80     -1,78' (dua angka
    negatif di grafik) bukan rentang, jadi dibiarkan."""
    return re.sub(r"(?<=[\d)])(?:[ \t]*[-–—][ \t]+| ?[-–—])(?=[\d(])", "-", text)


def satu_baris(text: str, tercetak: list[str]) -> bool:
    """Semua angka satu indikator muncul berurutan di satu baris tabel, jadi salah tahun atau salah baris ikut tertangkap."""
    for line in rapikan(text).splitlines():
        kolom, i = line.split(), 0
        for k in kolom:
            if i < len(tercetak) and k.strip("|") == tercetak[i]:
                i += 1
        if i == len(tercetak):
            return True
    return False


def halaman_teks(path: Path, halaman: int, ocr: bool = False) -> str:
    n = str(halaman)
    if not ocr:
        return subprocess.run(["pdftotext", "-layout", "-f", n, "-l", n, str(path), "-"], capture_output=True, text=True, check=True).stdout
    png = subprocess.run(["pdftoppm", "-r", "300", "-f", n, "-l", n, "-gray", "-singlefile", "-png", str(path)], capture_output=True, check=True).stdout
    # model 'afr' (huruf Latin) cukup untuk angka; model 'eng' tidak terpasang
    return subprocess.run(["tesseract", "stdin", "stdout", "-l", "afr", "--psm", "6"], input=png, capture_output=True, check=True).stdout.decode()


def _berkas(kode: str, dokumen: pd.DataFrame) -> Path:
    return DOK / f"{kode}.{dokumen.at[kode, 'format']}"


def cek_transkripsi() -> tuple[list[str], pd.Series]:
    """Cek tiap baris menurut kolom `cek`:
      baris  angka satu variabel berurutan di satu baris tabel halaman itu
      teks   angka tercetak di halaman itu
      ocr    sama, dari OCR halaman pindaian
      sel    isi sel buku kerja (halaman = 'Lembar!Sel')
      gambar dibaca mata dari tabel berbentuk gambar; TIDAK dicek mesin
      exa    dari salinan teks; penerbit menolak unduhan, jadi TIDAK dicek terhadap PDF"""
    dok = pd.read_csv(DOKUMEN, index_col="kode")
    a = pd.read_csv(TRANSKRIPSI, dtype={"tercetak": str, "halaman": str}).assign(grup=lambda d: d["variabel"], per=lambda d: d["tanggal"])
    b = pd.read_csv(PROYEKSI, dtype={"tercetak": str, "halaman": str}).assign(grup=lambda d: d["variabel"], per=lambda d: d["tahun"])
    kolom = ["dok", "halaman", "grup", "per", "tercetak", "cek"]
    t = pd.concat([a[kolom], b[kolom]], ignore_index=True)
    h = pd.read_csv(HUKUM, dtype={"halaman": str})
    pdf = t[t["cek"].isin(["baris", "teks", "ocr"])]
    kunci = {(d, p, c == "ocr") for d, p, c in zip(pdf["dok"], pdf["halaman"], pdf["cek"])} | {(d, p, False) for d, p in zip(h["dok"], h["halaman"])}
    with ThreadPoolExecutor(4) as ex:
        teks = dict(zip(kunci, ex.map(lambda k: halaman_teks(_berkas(k[0], dok), int(k[1]), k[2]), kunci)))
    salah = []
    for (d, p, g, c), x in pdf.groupby(["dok", "halaman", "grup", "cek"], sort=False):
        isi = teks[d, p, c == "ocr"]
        if c == "baris":
            if not satu_baris(isi, [n for s in x["tercetak"] for n in s.split("+")]):
                salah.append(f"{d} hlm. {p} {g}: {x['tercetak'].tolist()} tidak berurutan di satu baris")
        else:
            salah += [f"{d} hlm. {p} {g} {r.per}: {n}" for r in x.itertuples() for n in r.tercetak.split("+") if not number_on_page(rapikan(isi), n)]
    for d, x in t[t["cek"].eq("sel")].groupby("dok"):
        import openpyxl
        book = openpyxl.load_workbook(io.BytesIO(_berkas(d, dok).read_bytes()), data_only=True)
        for r in x.itertuples():
            lembar, sel = r.halaman.split("!")
            if abs(float(book[lembar][sel].value) - float(r.tercetak)) > 0.5 * 10 ** -len(r.tercetak.partition(".")[2]):
                salah.append(f"{d} {r.halaman}: {book[lembar][sel].value} ≠ {r.tercetak}")
    polos = lambda s: re.sub(r"\s+", " ", s)
    salah += [f"{r.dok} hlm. {r.halaman}: kutipan {r.aturan} tidak ditemukan" for r in h.itertuples()
              if polos(r.kutipan) not in polos(teks[r.dok, r.halaman, False])]
    return salah, t["cek"].value_counts()


def unduh() -> int:
    DOK.mkdir(parents=True, exist_ok=True)
    IDS.mkdir(parents=True, exist_ok=True)
    dok = pd.read_csv(DOKUMEN, index_col="kode")
    kepala = {"pdf": b"%PDF", "xls": b"\xd0\xcf\x11\xe0", "xlsx": b"PK\x03\x04", "zip": b"PK\x03\x04"}
    ada = dok[dok["format"].isin(kepala)]

    def ambil(kode: str) -> bytes:
        p = _berkas(kode, dok)
        isi = p.read_bytes() if p.exists() else _get_bytes(dok.at[kode, "url"])
        if not isi.startswith(kepala[dok.at[kode, "format"]]):
            raise ValueError(f"{kode}: bukan {dok.at[kode, 'format']} ({isi[:20]!r})")
        if not p.exists():
            p.write_bytes(isi)
        return isi
    man = json.loads(MANIFEST.read_text())
    with ThreadPoolExecutor(4) as ex:
        for kode, isi in zip(ada.index, ex.map(ambil, ada.index)):
            sha = hashlib.sha256(isi).hexdigest()
            lama = man.get(f"dsa/{kode}", {}).get("sha256")
            if lama and lama != sha:
                raise ValueError(f"{kode}: isi dokumen berubah sejak transkripsi (sha256 {lama[:12]} → {sha[:12]}); tinjau ulang barisnya")
            man[f"dsa/{kode}"] = {"url": dok.at[kode, "url"], "sha256": sha}
        for s, isi in zip(IDS_POKOK + IDS_BUNGA, ex.map(lambda s: _get_bytes(IDS_URL.format(s)), IDS_POKOK + IDS_BUNGA)):
            json.loads(isi)["source"]["data"]
            (IDS / f"{s}.json").write_bytes(isi)
            man[f"dsa/ids/{s}"] = {"url": IDS_URL.format(s), "sha256": hashlib.sha256(isi).hexdigest()}
    MANIFEST.write_text(json.dumps(man, indent=2, sort_keys=True))
    posisi = [k for k in ada.index if k.startswith("sbn")]
    with ThreadPoolExecutor(4) as ex:
        seri = pd.concat(ex.map(lambda k: baca_posisi(_berkas(k, dok)), posisi)).sort_values(["tanggal", "jatuh_tempo", "seri"])
    seri.to_csv(SERI, index=False, date_format="%Y-%m-%d", float_format="%.6f")
    print(f"[OK] {len(ada)} dokumen; posisi SBN {seri['tanggal'].nunique()} tanggal, {len(seri)} baris seri, jumlah = total tercetak")
    baca_sulni(_berkas("sulni202612", dok)).to_csv(SULNI, index_label="bulan", float_format="%.3f")
    salah, n = cek_transkripsi()
    print(f"[{'GAGAL' if salah else 'OK'}] transkripsi: {n.to_dict()}" + "".join("\n  " + s for s in salah))
    return 1 if salah else 0


# ---------------------------------------------------------------- laporan


def muat() -> dict:
    seri = pd.read_csv(SERI, parse_dates=["tanggal", "terbit", "jatuh_tempo", "kupon_berikut"])
    trans = pd.read_csv(TRANSKRIPSI, dtype={"tercetak": str, "halaman": str})
    proyeksi = pd.read_csv(PROYEKSI, dtype={"tercetak": str, "halaman": str})
    fiskal = pd.read_csv(FISKAL, index_col=0)
    fiskal.index = pd.PeriodIndex(fiskal.index, freq="Q")
    sulni = pd.read_csv(SULNI, index_col=0)
    sulni.index = pd.PeriodIndex(sulni.index, freq="M")
    return {"seri": seri, "trans": trans, "proyeksi": proyeksi, "fiskal": fiskal, "sulni": sulni,
            "ids": sum(baca_ids(s) for s in IDS_POKOK)}


def kurs_seri(t: pd.DataFrame) -> float:
    u = t[t["valuta"].eq("USD")].iloc[0]
    return u["posisi_t"] * 1e12 / u["posisi"]


def utang_valas_turunan(d: dict) -> pd.DataFrame:
    """Utang valas = SBN valas + pinjaman luar negeri (SULNI) × kurs di berkas SBN. Dibandingkan dengan angka resmi di tanggal lain."""
    resmi = d["fiskal"]["debt_fx"].mask(d["fiskal"]["sumber_utang"].str.startswith("sementara"))   # `DEBT_NEW` memakai turunan ini
    r = {}
    for tgl, t in d["seri"].groupby("tanggal"):
        q = pd.Period(tgl, "Q")
        ln = d["sulni"].loc[q.asfreq("M"), "posisi"] * kurs_seri(t) / 1e6
        r[q] = {"sbn_valas": t.loc[t["valuta"].ne("IDR"), "posisi_t"].sum(), "pinjaman_ln": ln, "resmi": resmi.at[q]}
    x = pd.DataFrame(r).T
    x["turunan"] = x["sbn_valas"] + x["pinjaman_ln"]
    x["selisih_%"] = (x["turunan"] / x["resmi"] - 1) * 100
    return x


def konversi_gg(d: dict) -> pd.DataFrame:
    """Bunga/pendapatan pemerintah umum (LKPK, setelah eliminasi) terhadap pemerintah pusat (LKPP), tahun yang sama."""
    g = d["trans"][d["trans"]["variabel"].isin(["gg_pendapatan", "gg_bunga"])].pivot(index="tanggal", columns="variabel", values="nilai")
    g.index = pd.to_datetime(g.index).year
    c = d["fiskal"][["int", "rev"]].groupby(d["fiskal"].index.year).sum().loc[g.index]
    return pd.DataFrame({"gg_%": g["gg_bunga"] / g["gg_pendapatan"] * 100, "pusat_%": c["int"] / c["rev"] * 100}).assign(faktor=lambda x: x["gg_%"] / x["pusat_%"])


def main() -> int:
    if sys.argv[1:] == ["unduh"]:
        return unduh()
    if sys.argv[1:]:
        raise SystemExit(__doc__)
    d = muat()
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 30)
    ref = tabel_refixing(d["seri"], d["trans"], d["fiskal"]["debt"])
    ref.to_csv(REFIXING, float_format="%.4f")
    kini = d["seri"][d["seri"]["tanggal"].eq(POSISI)]
    apbn = d["proyeksi"][d["proyeksi"]["variabel"].str.startswith("pokok_pinjaman")].pivot(index="tahun", columns="variabel", values="min") / 1e3
    bulan = pd.period_range(f"{POSISI.year}-01", POSISI, freq="M")
    jt = jatuh_tempo(kini, d["ids"], d["sulni"].loc[bulan, "pokok"].sum(), apbn, kurs_seri(kini))
    jt.to_csv(JATUH_TEMPO, index_label="tahun", float_format="%.4f")

    print(f"Pokok jatuh tempo per {POSISI.date()} (triliun Rp; {POSISI.year} = sisa tahun; pinjaman_ln_ids_usd juta US$)")
    print(jt.loc[:AKHIR].round(1).to_string())
    print(f"sesudah {AKHIR}: SBN rupiah {jt.loc[AKHIR + 1:, 'sbn_rupiah'].sum():.1f}, SBN valas {jt.loc[AKHIR + 1:, 'sbn_valas'].sum():.1f}")
    sbn, utang = kini["posisi_t"].sum(), d["fiskal"].at[pd.Period(POSISI, "Q"), "debt"]
    print(f"SBN {sbn:.2f} T ({sbn / utang:.1%} dari utang {utang:.2f} T); pinjaman {utang - sbn:.2f} T tanpa jadwal resmi lengkap")
    kol = ["sbn", "sbn_valas", "sbn_vr", "sbn_skb", "sbn_skb_nol", "sbn_jt1", "sbn_refix", "sbn_atm", "sbn_atr", "resmi_vr", "resmi_refix", "resmi_jt1", "resmi_atm"]
    print("\nSBN (triliun Rp, tahun) dan indikator resmi utang total (%):\n" + ref[kol].round(1).to_string())
    print("\nUtang valas, turunan terhadap resmi (triliun Rp):\n" + utang_valas_turunan(d).round(1).to_string())
    print("\nBunga/pendapatan pemerintah umum terhadap pusat:\n" + konversi_gg(d).round(3).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
