"""Digitasi Gambar 5.2 disertasi (hlm. 124, PDF 136): 15 seri model Bab 5, 44 observasi = 2000Q4–2011Q3.

Tiap panel: kotak sumbu dikenali dari piksel, nilai 44 titik ditaksir sebagai garis patah yang paling cocok (least squares) dengan titik tengah
piksel biru per kolom. Ketelitian ±1 piksel = 1/94 rentang sumbu. Perlu `pdfimages` dan Pillow.
Pemakaian (dari akar repo): .venv/bin/python docs/target-replikasi/digitasi_gbr52.py → bab5_gbr52_digitasi.csv
"""
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

AKAR = Path(__file__).resolve().parents[2]
X = [(178, 392), (459, 673), (741, 955), (1022, 1236)]          # kolom kotak sumbu (piksel); sumbu x = 0..50
Y = [(58, 152), (200, 295), (343, 437), (486, 580)]
PANEL = [("PC", -2, 1), ("N", -.04, .02), ("Y", -.02, .04), ("PI", 0, .2), ("I", 0, .2), ("Z", -.2, .2), ("R", -.1, .1), ("ZETA", -.1, .1),
         ("D", -.1, .1), ("E_PI", 0, .2), ("E_N", -.02, .02), ("E_Z", -.2, .2), ("RSTAR", 0, .1), ("YSTAR", -.1, .1), ("TT", -.1, .1)]


def main() -> None:
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["pdfimages", "-png", "-f", "136", "-l", "136", str(AKAR / "38180_SOURCE01_3_A.pdf"), f"{t}/g"], check=True)
        im = np.asarray(Image.open(f"{t}/g-000.png").convert("RGB")).astype(int)
    biru = (im[..., 2] > 150) & (im[..., 0] < 120) & (im[..., 1] < 120)
    out = {}
    for k, (nama, lo, hi) in enumerate(PANEL):
        (x0, x1), (y0, y1) = X[k % 4], Y[k // 4]
        baris, target = [], []
        for x in range(x0 + 1, x1):
            ys = np.nonzero(biru[y0 + 1:y1, x])[0]
            pos = 50 * (x - x0) / (x1 - x0) - 1                 # indeks observasi (0..43)
            if len(ys) and 0 <= pos <= 43:
                r = np.zeros(44)
                j = min(int(pos), 42)
                r[j], r[j + 1] = 1 - (pos - j), pos - j
                baris.append(r)
                target.append(hi - (hi - lo) * (ys.mean() + 1) / (y1 - y0))
        out[nama] = np.linalg.lstsq(np.array(baris), np.array(target), rcond=None)[0]
    idx = pd.period_range("2000Q4", "2011Q3", freq="Q")
    pd.DataFrame(out, index=idx).to_csv(Path(__file__).with_name("bab5_gbr52_digitasi.csv"), index_label="period", float_format="%.5f")


if __name__ == "__main__":
    main()
