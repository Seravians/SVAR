"""Hotspot karhutla Indonesia dari NASA FIRMS: MODIS (Terra+Aqua, sejak 2000-11-01), VIIRS S-NPP (2012-01-20 s.d.
2026-11-01, purnatugas) dan VIIRS NOAA-20 (sejak 2018-04-01, penerus S-NPP).

Sumber, dengan prioritas per sensor per hari: arsip tahunan > SP > NRT.
  1. Arsip tahunan per negara (tanpa key): firms.modaps.eosdis.nasa.gov/data/country/{modis|viirs-snpp|viirs-jpss1}/{Y}/
     ..._{Y}_Indonesia.csv. Negaranya ditetapkan FIRMS. Kolom `type`: 0 = kebakaran vegetasi, 1 = gunung api,
     2 = sumber statis darat lain (flare, industri), 3 = lepas pantai. Terbit s.d. tahun lalu (dicek 2026-10-22).
  2. Area API untuk tahun berjalan (butuh MAP_KEY): /api/area/csv/{KEY}/{SOURCE}/{BBOX}/{1..5}/{DATE}.
     Country API FIRMS berstatus "Feature currently not available" (2026-10-22), jadi data bbox disaring dengan
     poligon provinsi geoBoundaries (gbOpen IDN ADM1, 34 provinsi, ODbL) + buffer pantai 0,02°. Validasi Sep 2025
     (MODIS SP bbox vs arsip negara FIRMS): 0 terlewat, 11 salah masuk dari 3.767 titik (0,3%).
     SP punya kolom `type`, NRT tidak. Di NRT, `type` diestimasi dengan masker sel non-vegetasi dari 5 arsip tahunan
     terakhir. Validasi 2020–2024 → 2025: jumlah vegetasi −1,1% (MODIS) dan −2,3% (VIIRS).

MAP_KEY dibaca dari env FIRMS_MAP_KEY atau baris FIRMS_MAP_KEY=... di .env root proyek (gitignored).
Key tidak pernah dicetak; pesan galat menggantinya dengan <MAP_KEY>.

Keluaran:
  data/raw/firms/yearly/{sensor}_{Y}_Indonesia.csv.gz   arsip tahunan apa adanya (gitignored, ±400 MB mentah;
                                                        sha256 di manifest, unduh ulang otomatis bila hilang)
  data/raw/firms/api/{SOURCE}/{YYYY-MM-DD}.csv.gz       bbox mentah per hari UTC; file kosong = 0 hotspot
  data/raw/firms/idn_adm1.geojson, manifest.json
  data/processed/firms_hotspot_daily.csv            date,series,source,n_all,n_veg,n_veg_high,frp_veg_mw
                                                    series: modis, terra (Terra saja: konsisten sejak 2000;
                                                    Aqua baru ada sejak pertengahan 2002), viirs (S-NPP), n20
  data/processed/firms_hotspot_quarterly.csv        quarter,series,days,days_in_quarter,nrt_days,n_all,n_veg,...
  data/processed/firms_hotspot_monthly_province.csv month,series,province_iso,province,n_veg,n_veg_high,frp_veg_mw
  n_veg_high: confidence MODIS ≥ 80 atau VIIRS 'h'. Hari tercakup tanpa deteksi bernilai 0, kecuali VIIRS kosong saat
  MODIS mendeteksi api: itu data sensor hilang, jadi barisnya tidak ada (lihat `daily_table`).

Pemakaian:
  PYTHONPATH=src .venv/bin/python -m laut.firms           # arsip tahunan baru + tahun berjalan s.d. kemarin (UTC)
  PYTHONPATH=src .venv/bin/python -m laut.firms status    # cek MAP_KEY & kuota transaksi
"""
from __future__ import annotations

import gzip
import hashlib
import io
import json
import os
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from matplotlib.path import Path as MplPath
from scipy.spatial import cKDTree

from laut.sources import RAW, ROOT, UA, _get_bytes

OUT = RAW / "firms"
YEARLY = OUT / "yearly"
API_DIR = OUT / "api"
GEOJSON = OUT / "idn_adm1.geojson"
MANIFEST = OUT / "manifest.json"
PROCESSED = ROOT / "data" / "processed"

BASE = "https://firms.modaps.eosdis.nasa.gov"
YEARLY_URL = BASE + "/data/country/{folder}/{year}/{folder}_{year}_Indonesia.csv"
AREA_URL = BASE + "/api/area/csv/{key}/{source}/{bbox}/{days}/{day}"
AVAIL_URL = BASE + "/api/data_availability/csv/{key}/ALL"
STATUS_URL = BASE + "/mapserver/mapkey_status/?MAP_KEY={key}"
GEO_URL = ("https://github.com/wmgeolab/geoBoundaries/raw/9469f09/releaseData/gbOpen/IDN/ADM1/"
           "geoBoundaries-IDN-ADM1_simplified.geojson")

# cell = resolusi sel masker sumber non-vegetasi (derajat), kira-kira setengah ukuran piksel sensor
# end = hari lengkap terakhir sensor purnatugas. NOAA menghentikan S-NPP permanen 2026-11-02 13.00 UTC, jadi 2/11 hanya
# memuat lintasan siang. NOAA-20 meneruskannya: orbit sama, tumpang tindih sejak 2018-04 (`karhutla.sensor_overlap`).
SENSORS = {
    "modis": {"folder": "modis", "start": date(2000, 11, 1), "sp": "MODIS_SP", "nrt": "MODIS_NRT", "cell": 0.01},
    "viirs": {"folder": "viirs-snpp", "start": date(2012, 1, 20), "end": date(2026, 11, 1), "sp": "VIIRS_SNPP_SP",
              "nrt": "VIIRS_SNPP_NRT", "cell": 0.005},
    "n20": {"folder": "viirs-jpss1", "start": date(2018, 4, 1), "sp": "VIIRS_NOAA20_SP", "nrt": "VIIRS_NOAA20_NRT",
            "cell": 0.005},
}
SERIES = [("modis", "modis", None), ("terra", "modis", "Terra"), ("viirs", "viirs", None), ("n20", "n20", None)]
VIIRS_SERIES = ("viirs", "n20")
COAST_BUFFER = 0.02  # derajat; titik di luar poligon tapi sedekat ini ke verteks provinsi dihitung Indonesia
MASK_YEARS = 5
REFRESH_DAYS = 2  # NRT hari-hari terakhir diunduh ulang karena deteksi masih bertambah beberapa jam setelah lintasan
COLS = ["latitude", "longitude", "acq_date", "acq_time", "satellite", "confidence", "frp", "type"]


def in_service(cfg: dict, day: date) -> bool:
    """Apakah sensor masih menghasilkan hari lengkap pada `day`? Sensor aktif tidak punya kunci `end`."""
    return day <= cfg.get("end", date.max)


def map_key() -> str:
    key = os.environ.get("FIRMS_MAP_KEY", "").strip()
    env = ROOT / ".env"
    if not key and env.exists():
        for line in env.read_text().splitlines():
            name, sep, value = line.partition("=")
            if sep and name.strip() == "FIRMS_MAP_KEY":
                key = value.strip().strip("'\"")
    if not key:
        raise RuntimeError("FIRMS_MAP_KEY belum diset (env atau .env di root proyek)")
    return key


def _api(url: str, key: str, tries: int = 3) -> str:
    """GET ke API FIRMS. 400 (key/sumber/parameter salah) final; pesan galat tidak pernah memuat key."""
    status = "?"
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=(20, 120))
            if r.status_code == 200:
                return r.text
            status = f"{r.status_code} {r.text.strip()[:80]}"
            if r.status_code == 400:
                break
        except requests.RequestException as e:
            status = type(e).__name__
        time.sleep(5 * (i + 1))
    raise RuntimeError(f"FIRMS gagal ({status}): {url}".replace(key, "<MAP_KEY>"))


def _record(manifest: dict, name: str, url: str, raw: bytes) -> None:
    manifest[name] = {"url": url, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
                      "fetched_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}


class Provinces:
    """Poligon provinsi untuk saring negara dan penetapan provinsi (prefilter bbox per cincin + point-in-polygon)."""

    def __init__(self, geojson: dict):
        self.iso, self.name, self.rings = [], [], []
        verts, owner = [], []
        for k, f in enumerate(geojson["features"]):
            self.iso.append(f["properties"]["shapeISO"])
            self.name.append(f["properties"]["shapeName"])
            g = f["geometry"]
            for poly in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
                ring = np.asarray(poly[0], dtype=float)  # cincin luar saja; satu-satunya lubang di data diabaikan
                self.rings.append((k, *ring.min(0), *ring.max(0), MplPath(ring)))
                verts.append(ring)
                owner.append(np.full(len(ring), k))
        allv = np.vstack(verts)
        self.tree, self.owner = cKDTree(allv), np.concatenate(owner)
        self.bounds = (*allv.min(0), *allv.max(0))  # lon0, lat0, lon1, lat1

    def bbox(self, margin: float = 0.1) -> str:
        x0, y0, x1, y1 = self.bounds
        return f"{x0 - margin:.2f},{y0 - margin:.2f},{x1 + margin:.2f},{y1 + margin:.2f}"

    def assign(self, lon: np.ndarray, lat: np.ndarray, buffer: float | None = COAST_BUFFER) -> np.ndarray:
        """Indeks provinsi per titik, -1 = bukan Indonesia. buffer=None: titik di luar poligon ke verteks terdekat."""
        prov = np.full(len(lon), -1)
        for k, x0, y0, x1, y1, path in self.rings:
            m = np.flatnonzero((prov < 0) & (lon >= x0) & (lon <= x1) & (lat >= y0) & (lat <= y1))
            if len(m):
                prov[m[path.contains_points(np.c_[lon[m], lat[m]])]] = k
        out = np.flatnonzero(prov < 0)
        if len(out):
            d, j = self.tree.query(np.c_[lon[out], lat[out]])
            ok = np.ones(len(out), bool) if buffer is None else d <= buffer
            prov[out[ok]] = self.owner[j[ok]]
        return prov


def load_provinces(manifest: dict) -> Provinces:
    if not GEOJSON.exists():
        raw = _get_bytes(GEO_URL)
        OUT.mkdir(parents=True, exist_ok=True)
        GEOJSON.write_bytes(raw)
        _record(manifest, GEOJSON.name, GEO_URL, raw)
    return Provinces(json.loads(GEOJSON.read_text()))


def update_yearly(today: date, manifest: dict) -> dict[str, int]:
    """Unduh arsip tahunan yang belum ada. Kembalikan tahun terakhir yang tersedia per sensor."""
    last = {}
    for s, cfg in SENSORS.items():
        for y in range(cfg["start"].year, min(today.year, cfg.get("end", today).year) + 1):
            path = YEARLY / f"{s}_{y}_Indonesia.csv.gz"
            if not path.exists():
                url = YEARLY_URL.format(folder=cfg["folder"], year=y)
                try:
                    raw = _get_bytes(url)
                except RuntimeError:
                    if y < today.year - 1:  # tahun lama seharusnya ada: jangan diam-diam diganti ratusan request API
                        raise
                    break  # belum terbit
                YEARLY.mkdir(parents=True, exist_ok=True)
                path.write_bytes(gzip.compress(raw, mtime=0))
                _record(manifest, path.name, url, raw)
                print(f"[OK] arsip tahunan {path.name} ({len(raw) / 1e6:.1f} MB)", flush=True)
            last[s] = y
    return last


def availability(key: str) -> dict[str, tuple[date, date]]:
    df = pd.read_csv(io.StringIO(_api(AVAIL_URL.format(key=key), key)))
    return {r.data_id: (date.fromisoformat(r.min_date), date.fromisoformat(r.max_date)) for r in df.itertuples()}


def _day_path(source: str, day: date) -> Path:
    return API_DIR / source / f"{day.isoformat()}.csv.gz"


def chunks(days: list[date], size: int = 5) -> list[list[date]]:
    """Pecah hari (terurut) menjadi deret berurutan sepanjang ≤ size (batas DAY_RANGE area API)."""
    out: list[list[date]] = []
    for d in days:
        if out and len(out[-1]) < size and d - out[-1][-1] == timedelta(days=1):
            out[-1].append(d)
        else:
            out.append([d])
    return out


def fetch_days(source: str, days: list[date], key: str, bbox: str) -> int:
    """Unduh bbox untuk hari-hari ini dan simpan per hari UTC, termasuk hari tanpa hotspot. Kembalikan jumlah request."""
    groups = chunks(days)
    for g in groups:
        text = _api(AREA_URL.format(key=key, source=source, bbox=bbox, days=len(g), day=g[0].isoformat()), key)
        if not text.startswith("latitude,"):
            raise RuntimeError(f"{source} {g[0]}: respons bukan CSV: {text[:80]!r}")
        df = pd.read_csv(io.StringIO(text), dtype=str)
        (API_DIR / source).mkdir(parents=True, exist_ok=True)
        for d in g:
            df[df["acq_date"] == d.isoformat()].to_csv(
                _day_path(source, d), index=False, compression={"method": "gzip", "mtime": 0})
    return len(groups)


def plan_api(start: date, end: date, today: date, sp_end: date, nrt_start: date,
             sp: str, nrt: str) -> tuple[list[date], list[date]]:
    """Hari yang perlu diunduh: SP bila sudah terbit dan belum diarsip; selain itu NRT bila belum ada atau masih baru."""
    want_sp, want_nrt = [], []
    for k in range((end - start).days + 1):
        d = start + timedelta(days=k)
        if d <= sp_end:
            if not _day_path(sp, d).exists():
                want_sp.append(d)
        elif d >= nrt_start and (not _day_path(nrt, d).exists() or d > today - timedelta(days=REFRESH_DAYS + 1)):
            want_nrt.append(d)
    return want_sp, want_nrt


def update_api(today: date, last_yearly: dict[str, int], key: str, bbox: str) -> None:
    avail = availability(key)
    for s, cfg in SENSORS.items():
        start = max(date(last_yearly[s] + 1, 1, 1), cfg["start"])
        end = min(today - timedelta(days=1), cfg.get("end", date.max))
        if start > end or ("end" in cfg and cfg["nrt"] not in avail):  # sensor purnatugas: arsipnya sudah lengkap
            continue
        want_sp, want_nrt = plan_api(start, end, today, avail[cfg["sp"]][1],
                                     avail[cfg["nrt"]][0], cfg["sp"], cfg["nrt"])
        for source, days in ((cfg["sp"], want_sp), (cfg["nrt"], want_nrt)):
            if days:
                n = fetch_days(source, days, key, bbox)
                print(f"[OK] {source}: {len(days)} hari ({days[0]} s.d. {days[-1]}), {n} request", flush=True)


def _cells(lat: np.ndarray, lon: np.ndarray, res: float) -> np.ndarray:
    return np.round(lat / res).astype(np.int64) * 1_000_000 + np.round(lon / res).astype(np.int64)


def static_mask(hist: pd.DataFrame, res: float) -> np.ndarray:
    """Sel (± 1 sel tetangga, untuk jitter geolokasi) yang pernah memuat deteksi non-vegetasi (type ≠ 0)."""
    nv = hist[hist["type"] != 0]
    base = np.unique(_cells(nv["latitude"].to_numpy(), nv["longitude"].to_numpy(), res))
    offsets = np.array([i * 1_000_000 + j for i in (-1, 0, 1) for j in (-1, 0, 1)])
    return np.unique((base[:, None] + offsets).ravel())


def _prepare(df: pd.DataFrame, sensor: str, source: str) -> pd.DataFrame:
    out = pd.DataFrame({
        "sensor": sensor, "source": source, "date": df["acq_date"], "time": df["acq_time"].str.zfill(4),
        "satellite": df["satellite"],
        "latitude": pd.to_numeric(df["latitude"]), "longitude": pd.to_numeric(df["longitude"]),
        "frp": pd.to_numeric(df["frp"], errors="coerce").fillna(0.0),
        "type": pd.to_numeric(df["type"], errors="coerce") if "type" in df else np.nan,
    })
    conf = df["confidence"].astype(str)
    out["high"] = (conf == "h") if sensor in VIIRS_SERIES else (pd.to_numeric(conf, errors="coerce") >= 80)
    return out


def load_points(prov: Provinces, last_yearly: dict[str, int]) -> tuple[pd.DataFrame, dict[str, pd.Series]]:
    """Semua deteksi Indonesia (satu sumber per sensor per hari) + cakupan hari per sensor (tanggal → sumber)."""
    frames, coverage = [], {}
    for s, cfg in SENSORS.items():
        yearly, cov = [], {}
        for y in range(cfg["start"].year, last_yearly[s] + 1):
            df = _prepare(pd.read_csv(YEARLY / f"{s}_{y}_Indonesia.csv.gz", dtype=str, usecols=COLS), s, "yearly")
            df["province"] = prov.assign(df["longitude"].to_numpy(), df["latitude"].to_numpy(), buffer=None)
            yearly.append(df)
            d0, d1 = max(date(y, 1, 1), cfg["start"]), min(date(y, 12, 31), cfg.get("end", date.max))
            yearly[-1] = df[df["date"] <= d1.isoformat()]  # arsip tahun terakhir sensor purnatugas memuat hari parsial
            cov.update({(d0 + timedelta(days=k)).isoformat(): "yearly" for k in range((d1 - d0).days + 1)})
        mask = static_mask(pd.concat(yearly[-MASK_YEARS:]), cfg["cell"])
        frames += yearly
        days = sorted({p.name[:10] for src in (cfg["sp"], cfg["nrt"]) for p in (API_DIR / src).glob("*.csv.gz")})
        for day in days:
            d = date.fromisoformat(day)
            if day in cov or not in_service(cfg, d):
                continue
            kind, src = ("sp", cfg["sp"]) if _day_path(cfg["sp"], d).exists() else ("nrt", cfg["nrt"])
            df = _prepare(pd.read_csv(_day_path(src, d), dtype=str), s, kind)
            df["province"] = prov.assign(df["longitude"].to_numpy(), df["latitude"].to_numpy())
            df = df[df["province"] >= 0].copy()
            if kind == "nrt":  # NRT tanpa kolom type: estimasi dari masker sel non-vegetasi historis
                masked = np.isin(_cells(df["latitude"].to_numpy(), df["longitude"].to_numpy(), cfg["cell"]), mask)
                df["type"] = np.where(masked, 2, 0)
            frames.append(df)
            cov[day] = kind
        coverage[s] = pd.Series(cov, name="source").sort_index()
    pts = pd.concat(frames, ignore_index=True)
    pts["veg"] = pts["type"] == 0
    pts["veg_high"] = pts["veg"] & pts["high"]
    pts["frp_veg"] = pts["frp"].where(pts["veg"], 0.0)
    pts["one"] = 1
    return pts, coverage


AGG = {"n_all": "one", "n_veg": "veg", "n_veg_high": "veg_high", "frp_veg_mw": "frp_veg"}


def daily_table(pts: pd.DataFrame, coverage: dict[str, pd.Series]) -> pd.DataFrame:
    """Tabel harian per seri. Hari tercakup tanpa deteksi bernilai 0, kecuali VIIRS kosong saat MODIS melihat api:
    VIIRS lebih peka daripada MODIS, jadi hari seperti itu berarti data sensor hilang dan barisnya dibuang."""
    out = []
    modis_days = set(pts.loc[pts["sensor"] == "modis", "date"])
    for series, sensor, sat in SERIES:
        p = pts[pts["sensor"] == sensor]
        if sat:
            p = p[p["satellite"] == sat]
        g = p.groupby("date")[list(AGG.values())].sum().set_axis(list(AGG), axis=1)
        t = g.reindex(coverage[sensor].index, fill_value=0).join(coverage[sensor])
        if series in VIIRS_SERIES:
            t = t[(t["n_all"] > 0) | ~t.index.isin(modis_days)]
        out.append(t.assign(series=series).rename_axis("date").reset_index())
    df = pd.concat(out, ignore_index=True)
    df[["n_all", "n_veg", "n_veg_high"]] = df[["n_all", "n_veg", "n_veg_high"]].astype(int)
    return df[["date", "series", "source", *AGG]].sort_values(["series", "date"], ignore_index=True)


def quarterly_table(daily: pd.DataFrame) -> pd.DataFrame:
    q = pd.to_datetime(daily["date"]).dt.to_period("Q")
    g = daily.assign(quarter=q, nrt=daily["source"] == "nrt").groupby(["quarter", "series"])
    out = g[list(AGG)].sum().join(g.size().rename("days")).join(g["nrt"].sum().rename("nrt_days")).reset_index()
    out["days_in_quarter"] = [(p.end_time.normalize() - p.start_time).days + 1 for p in out["quarter"]]
    out["quarter"] = out["quarter"].astype(str)
    return out[["quarter", "series", "days", "days_in_quarter", "nrt_days", *AGG]]


def monthly_province_table(pts: pd.DataFrame, prov: Provinces) -> pd.DataFrame:
    p = pts[pts["veg"]].assign(month=lambda d: d["date"].str[:7])
    g = p.groupby(["month", "sensor", "province"])[["veg", "veg_high", "frp_veg"]].sum().reset_index()
    g["province_iso"] = [prov.iso[k] for k in g["province"]]
    g["province"] = [prov.name[k] for k in g["province"]]
    g = g.rename(columns={"sensor": "series", "veg": "n_veg", "veg_high": "n_veg_high", "frp_veg": "frp_veg_mw"})
    return g[["month", "series", "province_iso", "province", "n_veg", "n_veg_high", "frp_veg_mw"]]


def stale_series(daily: pd.DataFrame, today: date, max_lag: int = 3) -> dict[str, str]:
    """Seri sensor aktif yang datanya tertinggal lebih dari `max_lag` hari (seri → tanggal terakhir).

    Pengaman sumber yang berhenti tanpa error: S-NPP tetap menjawab HTTP 200 setelah purnatugas, hanya tanpa baris.
    """
    out = {}
    for series, sensor, sat in SERIES:
        if sat or "end" in SENSORS[sensor]:
            continue
        last = daily.loc[daily["series"] == series, "date"].max()
        if pd.isna(last) or date.fromisoformat(last) < today - timedelta(days=max_lag):
            out[series] = last
    return out


def rebuild(prov: Provinces, last_yearly: dict[str, int]) -> pd.DataFrame:
    pts, coverage = load_points(prov, last_yearly)
    daily = daily_table(pts, coverage)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    daily.to_csv(PROCESSED / "firms_hotspot_daily.csv", index=False, float_format="%.1f")
    quarterly_table(daily).to_csv(PROCESSED / "firms_hotspot_quarterly.csv", index=False, float_format="%.1f")
    monthly_province_table(pts, prov).to_csv(PROCESSED / "firms_hotspot_monthly_province.csv", index=False,
                                             float_format="%.1f")
    return daily


def main(argv: list[str]) -> None:
    if argv[:1] == ["status"]:
        key = map_key()
        print(_api(STATUS_URL.format(key=key), key).strip())
        return
    today = datetime.now(timezone.utc).date()
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    try:
        prov = load_provinces(manifest)
        last = update_yearly(today, manifest)
    finally:
        if manifest:
            OUT.mkdir(parents=True, exist_ok=True)
            MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    print("[OK] arsip tahunan s.d. " + ", ".join(f"{s} {y}" for s, y in last.items()), flush=True)
    try:
        update_api(today, last, map_key(), prov.bbox())
    except RuntimeError as e:  # tanpa key/API tetap bangun ulang dari arsip yang ada
        print(f"[GAGAL] API: {e}", flush=True)
    daily = rebuild(prov, last)
    recent = daily[daily["series"] != "terra"].pivot(index="date", columns="series", values="n_veg").tail(7)
    print("n_veg (hotspot vegetasi) 7 hari terakhir:\n" + recent.to_string())
    for series, last in stale_series(daily, today).items():
        print(f"[PERINGATAN] {series}: data terakhir {last}, lebih dari 3 hari lalu. Cek status sensor di FIRMS.")


if __name__ == "__main__":
    main(sys.argv[1:])
