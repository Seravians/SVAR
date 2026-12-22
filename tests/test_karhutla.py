"""Test analisis karhutla: waktu matahari lokal, skala confidence SiPongi, jendela musim, uji kontinuitas (tanpa jaringan)."""
from datetime import date

import numpy as np
import pandas as pd
import pytest

from laut import karhutla


def test_lst_hours_from_utc_and_longitude():
    # 03:00 UTC di 112,5° BT = 10:30 waktu matahari lokal; 20:00 UTC di 120° BT = 04:00 hari berikutnya
    lst = karhutla.lst_hours(pd.Series(["0300", "2000", "245"]), pd.Series([112.5, 120.0, 0.0]))
    assert lst == pytest.approx([10.5, 4.0, 2.75])


def test_confidence_class_matches_sipongi_scale():
    conf = pd.Series(["29", "30", "79", "80", "h", "n", "l"])
    inst = pd.Series(["MODIS"] * 4 + ["VIIRS"] * 3)
    assert karhutla.confidence_class(conf, inst).tolist() == \
        ["rendah", "sedang", "sedang", "tinggi", "tinggi", "sedang", "rendah"]


def test_season_table_uses_same_calendar_window():
    rows = []
    for y in (2015, 2026):
        for d in pd.date_range(f"{y}-06-25", f"{y}-12-31"):
            rows.append({"date": d.strftime("%Y-%m-%d"), "n_veg": 2 if y == 2026 else 1, "n_veg_high": 0,
                         "frp_veg_mw": 0.0})
    base = pd.DataFrame(rows)
    daily = pd.concat([base.assign(series=s) for s in ("modis", "terra", "viirs")], ignore_index=True)
    t = karhutla.season_table(daily, [2026, 2015], date(2026, 10, 21)).set_index(["series", "year"])
    v15, v26 = t.loc[("viirs", 2015)], t.loc[("viirs", 2026)]
    assert v15["n_veg_jul_to_end"] == 113 and v26["n_veg_jul_to_end"] == 226  # 1 Jul–21 Okt = 113 hari
    assert v15["n_veg_full_year"] == 190 and np.isnan(v26["n_veg_full_year"])
    assert v15["n_veg_ytd_2026_over_year"] == pytest.approx(2.0)


def test_continuity_test_recovers_overpass_effect():
    rng = np.random.default_rng(0)
    months = pd.period_range("2012-01", "2026-09", freq="M").astype(str)
    k = np.arange(len(months))
    snpp = rng.integers(400, 20000, len(months))
    lst = np.where(months < "2020", 10.5, 10.5 - 0.15 * (k - 96) / 12)  # Terra makin pagi sejak 2020
    terra = np.round(snpp * 0.3 * np.exp(0.4 * (lst - 10.5) + rng.normal(0, 0.05, len(months))))
    m = pd.concat([
        pd.DataFrame({"month": months, "sat": "snpp", "n": snpp, "lst_day": 13.5}),
        pd.DataFrame({"month": months, "sat": "terra", "n": terra, "lst_day": lst}),
        pd.DataFrame({"month": months, "sat": "aqua", "n": np.round(snpp * 0.5),
                      "lst_day": 13.6 + rng.normal(0, 0.05, len(months))}),
    ], ignore_index=True)
    r = karhutla.continuity_test(m).set_index("satellite")
    assert r.loc["terra", "coef_lst_per_hour"] == pytest.approx(0.4, abs=0.1) and r.loc["terra", "p_value"] < 0.01
    assert r.loc["terra", "implied_effect_2026_pct"] < 0
    assert r.loc["aqua", "p_value"] > 0.01  # Aqua tanpa efek LST


def test_sensor_overlap_compares_only_days_both_sensors_cover():
    d = pd.date_range("2024-07-01", "2024-07-10").strftime("%Y-%m-%d")
    snpp = pd.DataFrame({"date": d, "series": "viirs", "n_veg": 100})
    n20 = pd.DataFrame({"date": d[:-2], "series": "n20", "n_veg": 90})  # dua hari terakhir n20 hilang
    t = karhutla.sensor_overlap(pd.concat([snpp, n20], ignore_index=True)).set_index("period")
    row = t.loc["2024"]
    assert row["days"] == 8 and row["viirs"] == 800 and row["n20"] == 720
    assert row["n20_over_viirs"] == pytest.approx(0.9)

