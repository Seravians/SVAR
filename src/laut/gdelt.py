"""Arsip harian GDELT 2.0 Events untuk Indonesia + indeks berita harian.

Sumber: file mentah 15-menit https://data.gdeltproject.org/gdeltv2/YYYYMMDDHHMMSS.export.CSV.zip
(diarsipkan permanen oleh GDELT sejak Feb 2015, tanpa batas laju yang dinyatakan; berbeda dengan DOC API
yang hanya 3 bulan dan dibatasi 1 request/5 detik per IP).

Keluaran:
  data/raw/gdelt/events/YYYY-MM-DD.csv.gz        baris event terkait Indonesia (per hari UTC, berdasarkan DATEADDED)
  data/processed/gdelt_indonesia_daily.csv       indeks harian (jumlah event, tone, Goldstein, topik)

Pemakaian:
  PYTHONPATH=src .venv/bin/python -m laut.gdelt                          # 3 hari UTC terakhir yang lengkap
  PYTHONPATH=src .venv/bin/python -m laut.gdelt 2026-10-01 2026-10-19    # rentang tanggal (inklusif)
"""
from __future__ import annotations

import io
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from laut.sources import ROOT, _get_bytes

ARCHIVE = ROOT / "data" / "raw" / "gdelt" / "events"
DAILY = ROOT / "data" / "processed" / "gdelt_indonesia_daily.csv"
URL = "https://data.gdeltproject.org/gdeltv2/{stamp}.export.CSV.zip"

# Kolom GDELT 2.0 Events (61 kolom, tanpa header). Hanya sebagian yang disimpan.
KEEP = {
    1: "SQLDATE", 6: "Actor1Name", 7: "Actor1CountryCode", 16: "Actor2Name", 17: "Actor2CountryCode",
    26: "EventCode", 28: "EventRootCode", 29: "QuadClass", 30: "GoldsteinScale", 31: "NumMentions",
    32: "NumSources", 33: "NumArticles", 34: "AvgTone", 52: "ActionGeo_FullName", 53: "ActionGeo_CountryCode",
    54: "ActionGeo_ADM1Code", 56: "ActionGeo_Lat", 57: "ActionGeo_Long", 59: "DATEADDED", 60: "SOURCEURL",
}

# Topik dari kata kunci di URL sumber (kasar tapi transparan; bisa diperhalus dengan GKG themes nanti)
TOPICS = {
    "pasar": r"msci|ihsg|\bjci\b|saham|stock|bursa|\bidx\b|jakarta-composite|equit",
    "rupiah": r"rupiah|\bkurs\b|currency|forex|exchange-rate",
    "fiskal": r"utang|\bdebt\b|bond|\bsbn\b|obligasi|apbn|budget|fiscal|deficit|defisit",
    "karhutla": r"karhutla|kebakaran-hutan|kebakaran-lahan|kabut-asap|\bhaze\b|wildfire|forest-fire|hotspot|titik-api",
}


def _stamps(day: date) -> list[str]:
    t0 = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
    return [(t0 + timedelta(minutes=15 * k)).strftime("%Y%m%d%H%M%S") for k in range(96)]


def _fetch_file(stamp: str) -> pd.DataFrame | None:
    try:
        raw = _get_bytes(URL.format(stamp=stamp))
    except RuntimeError:
        return None  # beberapa file 15-menit memang tidak pernah terbit
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        df = pd.read_csv(z.open(z.namelist()[0]), sep="\t", header=None, dtype=str,
                         usecols=list(KEEP), quoting=3, on_bad_lines="skip")
    df.columns = [KEEP[c] for c in df.columns]
    is_id = ((df["ActionGeo_CountryCode"] == "ID")
             | (df["Actor1CountryCode"] == "IDN") | (df["Actor2CountryCode"] == "IDN"))
    return df[is_id]


def archive_day(day: date, workers: int = 4) -> tuple[Path, int, int]:
    """Unduh 96 file hari `day` (UTC), simpan baris Indonesia. Lewati jika arsip sudah ada."""
    out = ARCHIVE / f"{day.isoformat()}.csv.gz"
    if out.exists():
        return out, -1, -1
    with ThreadPoolExecutor(workers) as ex:
        parts = list(ex.map(_fetch_file, _stamps(day)))
    ok = [p for p in parts if p is not None]
    if len(ok) < 90:  # hari belum lengkap atau server bermasalah: jangan tulis arsip setengah jadi
        raise RuntimeError(f"{day}: hanya {len(ok)}/96 file tersedia; arsip tidak ditulis")
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    df = pd.concat(ok, ignore_index=True)
    df.to_csv(out, index=False, compression="gzip")
    return out, len(ok), len(df)


def daily_index(df: pd.DataFrame) -> dict:
    """Ringkas event satu hari menjadi satu baris indeks. Tone & Goldstein dibobot NumMentions."""
    w = pd.to_numeric(df["NumMentions"], errors="coerce").fillna(1)
    tone = pd.to_numeric(df["AvgTone"], errors="coerce")
    gold = pd.to_numeric(df["GoldsteinScale"], errors="coerce")
    url = df["SOURCEURL"].fillna("").str.lower()
    row = {
        "n_events": len(df),
        "n_mentions": int(w.sum()),
        "tone_w": float(np.average(tone.fillna(0), weights=w)) if len(df) else np.nan,
        "goldstein_w": float(np.average(gold.fillna(0), weights=w)) if len(df) else np.nan,
        "share_negative": float((tone < -2).mean()) if len(df) else np.nan,
        "n_protest": int((df["EventRootCode"] == "14").sum()),
    }
    for name, pat in TOPICS.items():
        m = url.str.contains(pat, regex=True)
        row[f"n_{name}"] = int(m.sum())
        row[f"tone_{name}"] = float(tone[m].mean()) if m.any() else np.nan
    return row


def rebuild_daily() -> pd.DataFrame:
    rows = {}
    for f in sorted(ARCHIVE.glob("*.csv.gz")):
        rows[f.name[:10]] = daily_index(pd.read_csv(f, dtype=str))
    out = pd.DataFrame.from_dict(rows, orient="index").rename_axis("date")
    DAILY.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(DAILY, float_format="%.4f")
    return out


def main(argv: list[str]) -> None:
    today = datetime.now(timezone.utc).date()
    if len(argv) == 2:
        start, end = date.fromisoformat(argv[0]), date.fromisoformat(argv[1])
    else:
        start, end = today - timedelta(days=3), today - timedelta(days=1)
    d = start
    while d <= end:
        try:
            path, nfiles, nrows = archive_day(d)
            print(f"[{'ada' if nfiles < 0 else 'OK'}] {d} " + ("" if nfiles < 0 else f"{nfiles}/96 file, {nrows} event"),
                  flush=True)
        except RuntimeError as e:
            print(f"[GAGAL] {e}", flush=True)
        d += timedelta(days=1)
    idx = rebuild_daily()
    print(idx.tail(5).round(2).to_string())


if __name__ == "__main__":
    main(sys.argv[1:])
