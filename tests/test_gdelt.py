"""Test indeks harian GDELT dengan baris event sintetis (tanpa jaringan)."""
import pandas as pd
import pytest

from laut.gdelt import daily_index


def test_daily_index_weights_tone_and_tags_topics():
    df = pd.DataFrame({
        "NumMentions": ["1", "3"],
        "AvgTone": ["-6.0", "2.0"],
        "GoldsteinScale": ["-10", "2"],
        "EventRootCode": ["14", "04"],
        "SOURCEURL": ["https://x.id/ihsg-anjlok-msci", "https://y.com/haze-kalimantan-wildfire"],
    })
    r = daily_index(df)
    assert r["n_events"] == 2 and r["n_mentions"] == 4
    assert r["tone_w"] == pytest.approx((-6 * 1 + 2 * 3) / 4)
    assert r["share_negative"] == pytest.approx(0.5)
    assert r["n_protest"] == 1
    assert r["n_pasar"] == 1 and r["tone_pasar"] == pytest.approx(-6.0)
    assert r["n_karhutla"] == 1 and r["n_rupiah"] == 0
