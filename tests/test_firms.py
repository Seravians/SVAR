"""Test FIRMS: saring negara/provinsi, rencana unduhan, masker NRT, agregasi, dan penanganan MAP_KEY (tanpa jaringan)."""
from datetime import date

import numpy as np
import pandas as pd
import pytest

from laut import firms


def _square(x0, y0, x1, y1):
    return [[[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]]


GEO = {"features": [
    {"properties": {"shapeISO": "ID-AA", "shapeName": "Alpha"},
     "geometry": {"type": "Polygon", "coordinates": _square(0, 0, 1, 1)}},
    {"properties": {"shapeISO": "ID-BB", "shapeName": "Beta"},
     "geometry": {"type": "MultiPolygon", "coordinates": [_square(2, 0, 3, 1), _square(4, 0, 4.5, 0.5)]}},
]}


def test_assign_polygon_coast_buffer_and_foreign():
    prov = firms.Provinces(GEO)
    lon = np.array([0.5, 2.5, 4.2, 1.01, 1.5])
    lat = np.array([0.5, 0.5, 0.2, 1.0, 0.5])
    # titik ke-4 di luar poligon tapi 0,01° dari verteks (pantai) → Alpha; titik ke-5 di antara keduanya → asing
    assert prov.assign(lon, lat).tolist() == [0, 1, 1, 0, -1]
    # arsip negara FIRMS: semua titik dianggap Indonesia, yang di luar poligon ke verteks terdekat
    assert prov.assign(lon, lat, buffer=None)[-1] in (0, 1)
    assert prov.bbox() == "-0.10,-0.10,4.60,1.10"


def test_chunks_respect_gaps_and_day_range():
    days = [date(2026, 1, d) for d in (1, 2, 3, 4, 5, 6, 7, 10, 11)]
    assert [len(c) for c in firms.chunks(days)] == [5, 2, 2]
    assert firms.chunks(days)[2][0] == date(2026, 1, 10)


def test_plan_prefers_sp_and_refreshes_recent_nrt(tmp_path, monkeypatch):
    monkeypatch.setattr(firms, "API_DIR", tmp_path)
    for src, d in [("SP", "2026-07-30"), ("NRT", "2026-08-01"), ("NRT", "2026-10-21")]:
        (tmp_path / src).mkdir(exist_ok=True)
        (tmp_path / src / f"{d}.csv.gz").write_bytes(b"")
    sp, nrt = firms.plan_api(date(2026, 7, 29), date(2026, 10, 21), date(2026, 10, 22),
                             sp_end=date(2026, 7, 31), nrt_start=date(2026, 8, 1), sp="SP", nrt="NRT")
    assert sp == [date(2026, 7, 29), date(2026, 7, 31)]
    assert nrt[0] == date(2026, 8, 2)  # NRT lama yang sudah ada tidak diunduh ulang
    assert nrt[-1] == date(2026, 10, 21) and len(nrt) == 81  # yang sudah ada tapi masih baru tetap diperbarui


def test_static_mask_covers_neighbour_cells():
    hist = pd.DataFrame({"latitude": [-1.0, -2.0], "longitude": [110.0, 111.0], "type": [2, 0]})
    mask = firms.static_mask(hist, 0.01)
    probe = firms._cells(np.array([-1.0, -1.01, -1.03, -2.0]), np.array([110.0, 110.01, 110.0, 111.0]), 0.01)
    assert np.isin(probe, mask).tolist() == [True, True, False, False]


def test_daily_zero_fill_and_quarterly_coverage():
    pts = pd.DataFrame({
        "sensor": "modis", "date": ["2026-01-01", "2026-01-01", "2026-03-31"], "satellite": ["Terra", "Aqua", "Aqua"],
        "veg": [True, False, True], "veg_high": [True, False, False], "frp_veg": [10.0, 0.0, 5.0], "one": 1,
    })
    cov = pd.Series({"2026-01-01": "sp", "2026-01-02": "sp", "2026-03-31": "nrt"}, name="source")
    empty = pd.Series(dtype=str, name="source")
    d = firms.daily_table(pts, {"modis": cov, "viirs": empty, "n20": empty})
    m = d[d.series == "modis"].set_index("date")
    assert m.loc["2026-01-01", ["n_all", "n_veg", "n_veg_high"]].tolist() == [2, 1, 1]
    assert m.loc["2026-01-02", "n_all"] == 0  # hari tercakup tanpa deteksi = 0, bukan hilang
    assert d[d.series == "terra"]["n_all"].sum() == 1
    q = firms.quarterly_table(d).set_index(["quarter", "series"]).loc[("2026Q1", "modis")]
    assert (q["days"], q["days_in_quarter"], q["nrt_days"], q["n_veg"]) == (3, 90, 1, 2)
    assert q["frp_veg_mw"] == pytest.approx(15.0)


def test_map_key_from_dotenv(tmp_path, monkeypatch):
    monkeypatch.delenv("FIRMS_MAP_KEY", raising=False)
    monkeypatch.setattr(firms, "ROOT", tmp_path)
    with pytest.raises(RuntimeError, match="belum diset"):
        firms.map_key()
    (tmp_path / ".env").write_text("# komentar\nLAIN=x\nFIRMS_MAP_KEY = 'abc123'\n")
    assert firms.map_key() == "abc123"
    monkeypatch.setenv("FIRMS_MAP_KEY", "fromenv")
    assert firms.map_key() == "fromenv"


def test_api_error_never_leaks_key(monkeypatch):
    class R:
        status_code, text = 400, "Invalid MAP_KEY."
    monkeypatch.setattr(firms.requests, "get", lambda *a, **k: R())
    with pytest.raises(RuntimeError) as e:
        firms._api("https://x/api/area/csv/SECRETKEY/MODIS_NRT/0,0,1,1/1", "SECRETKEY")
    assert "SECRETKEY" not in str(e.value) and "<MAP_KEY>" in str(e.value) and "Invalid MAP_KEY" in str(e.value)


def _pts(rows):
    df = pd.DataFrame(rows, columns=["sensor", "date", "satellite"])
    return df.assign(veg=True, veg_high=False, frp_veg=1.0, one=1)


def test_snpp_stops_at_last_complete_day():
    """S-NPP berhenti 2026-11-02 13.00 UTC, jadi 2/11 parsial (lintasan malam hilang) dan 1/11 hari lengkap terakhir."""
    cfg = firms.SENSORS["viirs"]
    assert firms.in_service(cfg, date(2026, 11, 1)) and not firms.in_service(cfg, date(2026, 11, 2))
    assert firms.in_service(firms.SENSORS["n20"], date(2030, 1, 1))  # sensor aktif tanpa tanggal akhir


def test_viirs_empty_day_is_missing_when_modis_saw_fires():
    pts = _pts([("modis", "2026-07-14", "Aqua"), ("modis", "2026-07-15", "Aqua"), ("viirs", "2026-07-15", "N")])
    days = {d: "nrt" for d in ("2026-07-14", "2026-07-15", "2026-07-16")}
    cov = pd.Series(days, name="source").rename_axis("date")
    d = firms.daily_table(pts, {"modis": cov, "viirs": cov, "n20": pd.Series(dtype=str, name="source")})
    v = d[d.series == "viirs"].set_index("date")["n_all"]
    assert "2026-07-14" not in v.index  # MODIS melihat api, VIIRS kosong: data hilang, bukan nol
    assert v["2026-07-15"] == 1
    assert v["2026-07-16"] == 0  # kedua sensor kosong: nol sungguhan, tetap dicatat
    m = d[d.series == "modis"].set_index("date")["n_all"]
    assert m["2026-07-16"] == 0  # aturan hanya untuk VIIRS, MODIS tidak berubah


def test_prepare_reads_noaa20_confidence_as_viirs():
    raw = pd.DataFrame({"latitude": ["-2"], "longitude": ["113"], "acq_date": ["2026-11-04"], "acq_time": ["605"],
                        "satellite": ["N20"], "confidence": ["h"], "frp": ["9.5"]})
    out = firms._prepare(raw, "n20", "nrt")
    assert out["high"].tolist() == [True] and out["time"].tolist() == ["0605"]


def test_stale_series_warns_about_silent_gaps():
    days = [f"2026-11-0{k}" for k in range(1, 5)]
    daily = pd.concat([pd.DataFrame({"date": days, "series": "modis"}),
                       pd.DataFrame({"date": days[:2], "series": "n20"}),
                       pd.DataFrame({"date": days[:1], "series": "viirs"})], ignore_index=True)
    # viirs sudah purnatugas, jadi tidak ditagih; n20 aktif dan tertinggal 2 hari
    assert firms.stale_series(daily, date(2026, 11, 5), max_lag=2) == {"n20": "2026-11-02"}
    assert firms.stale_series(daily, date(2026, 11, 3), max_lag=2) == {}
