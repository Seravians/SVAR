"""Pelacak pasar harian: IHSG (Yahoo Finance), kurs JISDOR (BI), kurva yield SBN & seri acuan (PHEI).

PHEI hanya menampilkan tanggal valuasi terakhir, jadi WAJIB dijalankan setiap hari kerja agar riwayatnya terkumpul.
HTML mentah PHEI juga disimpan (gzip) sebagai bukti audit. Halaman JISDOR memuat 10 hari bursa terakhir, dan
riwayatnya tetap tersedia di BI, jadi HTML-nya tidak diarsip. Riwayat penuh (sejak 20/5/2013) diambil lewat tombol
ekspor Excel halaman yang sama (`jisdor-history`); Excel mentahnya diarsip.

Kurs: JISDOR. Yahoo `IDR=X` berhenti diarsip 6/11/2026 karena tidak andal (basi berjam-jam, ledger F058; close 3–5/11
±3% di bawah JISDOR) dan tidak dipakai analisis. `yahoo_usdidr.csv` dibiarkan sebagai arsip beku.

Keluaran (data/raw/markets/):
  yahoo_ihsg.csv                       date,open,high,low,close,volume (tanggal lokal bursa)
  bi_jisdor.csv                        date,idr_per_usd                     (kurs referensi resmi BI)
  phei_igsyc.csv                       val_date,tenor_y,yield_pct           (kurva SBN, IGSYC)
  phei_series.csv                      val_date,series,ttm_y,yield_pct,price_pct,coupon_pct (FR/PBS/ritel)
  phei_html/<val_date>.html.gz
  bi_jisdor_export/<awal>_<akhir>.xlsx  ekspor Excel BI (mentah; `jisdor-history`)

Pemakaian: PYTHONPATH=src .venv/bin/python -m laut.markets
           PYTHONPATH=src .venv/bin/python -m laut.markets jisdor-history [YYYY-MM-DD awal]

Status keluar: 1 bila ada sumber gagal ([GAGAL]) atau PHEI basi ([BASI]), 0 bila semua lancar. Sumber lain tetap
diarsip walau satu gagal. Dijadwalkan lewat timer systemd pengguna (deploy/systemd/), yang mencoba ulang saat status 1.
"""
from __future__ import annotations

import gzip
import io
import json
import re
import sys
import time
from collections.abc import Iterable
from datetime import date, datetime, time as clock, timedelta
from html import unescape
from zoneinfo import ZoneInfo

import pandas as pd
import requests

from laut.sources import RAW, UA, _get

OUT = RAW / "markets"
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1d"
PHEI = "https://www.phei.co.id/Data/HPW-dan-Imbal-Hasil"
JISDOR = "https://www.bi.go.id/id/statistik/informasi-kurs/jisdor/default.aspx"
JISDOR_START = "2013-05-20"     # JISDOR pertama yang dimuat ekspor BI
JISDOR_FORM = "ctl00$ctl51$g_8e393016_c37f_48c2_9aa2_ab195a9c1128$ctl00$"   # web part filter/ekspor halaman JISDOR
YAHOO_SYMBOLS = {"ihsg": "^JKSE"}
JAKARTA = ZoneInfo("Asia/Jakarta")
PHEI_READY = clock(20, 0)       # WIB; valuasi terbit sore, dan run ±20.00 selalu sudah memuat valuasi hari itu
BULAN = {"januari": 1, "februari": 2, "maret": 3, "april": 4, "mei": 5, "juni": 6, "juli": 7,
         "agustus": 8, "september": 9, "oktober": 10, "november": 11, "desember": 12}


def yahoo_daily(sym: str, rng: str = "2y") -> pd.DataFrame:
    """OHLCV harian. Tanggal = waktu bursa lokal (pakai gmtoffset), baris tanpa close dibuang."""
    res = json.loads(_get(YAHOO.format(sym=sym.replace("^", "%5E"), rng=rng)))["chart"]["result"][0]
    q = res["indicators"]["quote"][0]
    ts = pd.to_datetime(pd.Series(res["timestamp"]) + res["meta"]["gmtoffset"], unit="s")
    df = pd.DataFrame({"date": ts.dt.date.astype(str), "open": q["open"], "high": q["high"],
                       "low": q["low"], "close": q["close"], "volume": q["volume"]})
    return df.dropna(subset=["close"]).drop_duplicates("date", keep="last")


def merge_csv(path, new: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Gabung ke CSV yang ada. Untuk kunci yang sama, nilai baru menggantikan (revisi data)."""
    new = new.astype({k: str for k in keys})
    if path.exists():
        new = pd.concat([pd.read_csv(path, dtype={k: str for k in keys}), new])
    out = new.drop_duplicates(keys, keep="last").sort_values(keys)
    out.to_csv(path, index=False)
    return out


def _iso(day: str, bulan: str, year: str) -> str:
    return f"{int(year):04d}-{BULAN[bulan.lower()]:02d}-{int(day):02d}"


def parse_val_date(html: str) -> str:
    m = re.search(r"IGSYC_tdTgl[^>]*>\s*per\s+(\d{1,2})-([A-Za-z]+)-(\d{4})", html)
    if not m:
        raise ValueError("Tanggal valuasi IGSYC tidak ditemukan di halaman PHEI")
    return _iso(m.group(1), m.group(2), m.group(3))


def parse_jisdor(html: str) -> pd.DataFrame:
    """Tabel JISDOR BI: baris '<td>21 Oktober 2026</td><td>Rp 17.986,00</td>' → date,idr_per_usd."""
    rows = re.findall(r"<td[^>]*>\s*(\d{1,2}) ([A-Za-z]+) (\d{4})\s*</td>\s*<td[^>]*>\s*Rp\s*([\d.]+,\d+)\s*</td>", html)
    if not rows:
        raise ValueError("Tabel JISDOR tidak ditemukan di halaman BI")
    df = pd.DataFrame({"date": [_iso(d, b, y) for d, b, y, _ in rows],
                       "idr_per_usd": [float(v.replace(".", "").replace(",", ".")) for *_, v in rows]})
    if df["date"].duplicated().any():
        raise ValueError("Tanggal JISDOR ganda di halaman BI")
    return df.sort_values("date")


def jisdor_export(start: str, end: str, tries: int = 4) -> bytes:
    """Ekspor Excel JISDOR BI untuk rentang [start, end] (ISO). Halaman SharePoint/ASP.NET: GET untuk field tersembunyi
    (VIEWSTATE dll.), lalu POST dengan tanggal dd/mm/yyyy dan __EVENTTARGET = tombol ekspor. Server BI kadang memutus
    koneksi pertama, jadi dicoba ulang."""
    fmt = lambda d: pd.Timestamp(d).strftime("%d/%m/%Y")  # noqa: E731
    status = "?"
    for i in range(tries):
        try:
            s = requests.Session()
            s.headers.update(UA)
            page = s.get(JISDOR, timeout=(20, 90)).text
            form = {}
            for tag in re.findall(r'<input[^>]*type="hidden"[^>]*>', page):
                name, value = re.search(r'name="([^"]+)"', tag), re.search(r'value="([^"]*)"', tag)
                if name:
                    form[unescape(name.group(1))] = unescape(value.group(1)) if value else ""
            form.update({JISDOR_FORM + "TextBoxFrom": fmt(start), JISDOR_FORM + "TextBoxDateTo": fmt(end),
                         "__EVENTTARGET": JISDOR_FORM + "ButtonExport", "__EVENTARGUMENT": ""})
            r = s.post(JISDOR, data=form, timeout=(20, 180))
            status = r.status_code
            if r.status_code == 200 and "spreadsheetml" in r.headers.get("content-type", ""):
                return r.content
        except requests.RequestException as e:
            status = type(e).__name__
        time.sleep(10 * (i + 1))
    raise RuntimeError(f"Gagal mengekspor JISDOR ({status})")


def parse_jisdor_export(content: bytes) -> pd.DataFrame:
    """Excel ekspor BI: baris judul, lalu header 'NO | Tanggal | Kurs'; tanggal 'M/D/YYYY 12:00:00 AM', kurs
    '15.473,00' → date,idr_per_usd."""
    x = pd.read_excel(io.BytesIO(content), header=None, dtype=str)
    head = x.index[(x.iloc[:, 1].str.strip() == "Tanggal") & (x.iloc[:, 2].str.strip() == "Kurs")]
    if len(head) != 1:
        raise ValueError("Header 'Tanggal | Kurs' tidak ditemukan di ekspor JISDOR")
    body = x.iloc[head[0] + 1:, [1, 2]].dropna()
    df = pd.DataFrame({
        "date": pd.to_datetime(body.iloc[:, 0].str.strip(), format="%m/%d/%Y %I:%M:%S %p").dt.strftime("%Y-%m-%d"),
        "idr_per_usd": body.iloc[:, 1].str.strip().str.replace(".", "", regex=False)
                           .str.replace(",", ".", regex=False).astype(float)})
    if df.empty or df["date"].duplicated().any():
        raise ValueError("Ekspor JISDOR kosong atau tanggalnya ganda")
    return df.sort_values("date").reset_index(drop=True)


def jisdor_history(start: str = JISDOR_START, end: str | None = None) -> pd.DataFrame:
    """Unduh riwayat JISDOR, arsipkan Excel mentahnya, dan gabungkan ke bi_jisdor.csv. Nilai yang sudah ada dari
    halaman harian dibandingkan dulu; selisih berarti revisi BI (nilai ekspor dipakai) dan dilaporkan."""
    end = end or date.today().isoformat()
    content = jisdor_export(start, end)
    (OUT / "bi_jisdor_export").mkdir(parents=True, exist_ok=True)
    (OUT / "bi_jisdor_export" / f"{start}_{end}.xlsx").write_bytes(content)
    new = parse_jisdor_export(content)
    path = OUT / "bi_jisdor.csv"
    if path.exists():
        old = pd.read_csv(path, dtype={"date": str}).merge(new, on="date", suffixes=("_lama", ""))
        diff = old[(old["idr_per_usd_lama"] - old["idr_per_usd"]).abs() > 1e-6]
        print(f"[cek] {len(old)} tanggal tumpang tindih dengan bi_jisdor.csv, {len(diff)} berbeda"
              + (f": {diff.to_dict('records')}" if len(diff) else ""))
    return merge_csv(path, new, ["date"])


def parse_phei(html: str) -> tuple[str, pd.DataFrame, pd.DataFrame]:
    """Kembalikan (tanggal valuasi, kurva IGSYC, tabel seri). Angka berformat Indonesia (koma = desimal)."""
    val_date = parse_val_date(html)
    tables = pd.read_html(io.StringIO(html), decimal=",", thousands=".")
    curve = pd.concat([t for t in tables if {"Tenor Year", "Today"} <= set(t.columns)])
    curve = pd.DataFrame({"val_date": val_date, "tenor_y": curve["Tenor Year"].astype(float),
                          "yield_pct": curve["Today"].astype(float)})
    ser = pd.concat([t for t in tables if {"Series", "Today Yield (%)"} <= set(t.columns)])
    ser = pd.DataFrame({"val_date": val_date, "series": ser["Series"], "ttm_y": ser["TTM (Y)"],
                        "yield_pct": ser["Today Yield (%)"], "price_pct": ser["Today Price (%)"],
                        "coupon_pct": ser["Coupon (%)"]})
    return val_date, curve.drop_duplicates("tenor_y"), ser.dropna(subset=["series"])


def update_phei() -> str:
    html = _get(PHEI)
    val_date, curve, ser = parse_phei(html)
    (OUT / "phei_html").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "phei_html" / f"{val_date}.html.gz", "wt", encoding="utf-8") as f:
        f.write(html)
    merge_csv(OUT / "phei_igsyc.csv", curve, ["val_date", "tenor_y"])
    merge_csv(OUT / "phei_series.csv", ser, ["val_date", "series"])
    return val_date


def expected_phei_date(trading_days: Iterable[str], now: datetime) -> str | None:
    """Valuasi PHEI terbaru yang seharusnya sudah tampil pada `now` (WIB): hari bursa terakhir, dengan hari ini baru
    dihitung mulai PHEI_READY. Hari bursa diambil dari arsip, bukan kalender hari kerja, supaya libur tidak dianggap basi."""
    last = now.date() if now.time() >= PHEI_READY else now.date() - timedelta(days=1)
    return max((d for d in trading_days if d <= last.isoformat()), default=None)


def trading_days() -> set[str]:
    """Hari bursa menurut arsip: IHSG ∪ JISDOR. Bar Yahoo bisa telat (3/11 belum ada pada 4/11 06.45), JISDOR tidak.
    Kecuali 31 Desember, yang hanya dihitung bila IHSG punya bar: BI menerbitkan JISDOR saat bursa tutup. Sejak
    27/10/2021 hari ber-JISDOR tanpa IHSG hanya 31/12/2021, 31/12/2024, dan 31/12/2025."""
    def dates(name: str) -> set[str]:
        path = OUT / name
        return set(pd.read_csv(path, usecols=["date"], dtype=str)["date"]) if path.exists() else set()
    return dates("yahoo_ihsg.csv") | {d for d in dates("bi_jisdor.csv") if not d.endswith("-12-31")}


def main(now: datetime | None = None) -> int:
    """Kembalikan 1 bila ada sumber gagal atau PHEI basi, supaya pemanggil (systemd) bisa mencoba ulang."""
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:2] == ["jisdor-history"]:
        df = jisdor_history(*sys.argv[2:3])
        print(f"[OK] jisdor  {df['date'].iloc[0]} s.d. {df['date'].iloc[-1]} (n={len(df)})")
        return 0
    failed = []
    for name, sym in YAHOO_SYMBOLS.items():
        try:
            df = merge_csv(OUT / f"yahoo_{name}.csv", yahoo_daily(sym), ["date"])
            last = df.iloc[-1]
            print(f"[OK] {name:7s} s.d. {last['date']} close={last['close']:.2f} (n={len(df)})")
        except Exception as e:  # noqa: BLE001 - satu sumber gagal tidak boleh menghentikan sumber lain
            print(f"[GAGAL] {name}: {e}")
            failed.append(name)
    try:
        df = merge_csv(OUT / "bi_jisdor.csv", parse_jisdor(_get(JISDOR)), ["date"])
        last = df.iloc[-1]
        print(f"[OK] jisdor  s.d. {last['date']} kurs={last['idr_per_usd']:.2f} (n={len(df)})")
    except Exception as e:  # noqa: BLE001
        print(f"[GAGAL] JISDOR: {e}")
        failed.append("JISDOR")
    try:
        d = update_phei()
        c = pd.read_csv(OUT / "phei_igsyc.csv")
        ten = c[(c.val_date == d) & (c.tenor_y == 10.0)]["yield_pct"].iloc[0]
        expected = expected_phei_date(trading_days(), now or datetime.now(JAKARTA))
        if expected and d < expected:
            print(f"[BASI] PHEI: halaman masih valuasi {d} (IGSYC 10 th = {ten:.4f}%), seharusnya sudah {expected}")
            failed.append("PHEI basi")
        else:
            print(f"[OK] PHEI   valuasi {d}: IGSYC 10 th = {ten:.4f}%")
    except Exception as e:  # noqa: BLE001
        print(f"[GAGAL] PHEI: {e}")
        failed.append("PHEI")
    if failed:
        print(f"[RINGKASAN] {len(failed)} masalah: {', '.join(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
