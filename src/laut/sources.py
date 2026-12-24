"""Pengunduh data mentah. Setiap seri disimpan apa adanya ke data/raw/ beserta manifest (URL + waktu unduh)."""
from __future__ import annotations

import html
import io
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
MANIFEST = RAW / "manifest.json"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) laut-bercerita-research/0.1"}

IMF = "https://api.imf.org/external/sdmx/2.1/data/{agency},{flow}/{key}?startPeriod={start}"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
BIS = "https://stats.bis.org/api/v1/data/{flow}/{key}?format=csv"
OECD = "https://sdmx.oecd.org/public/rest/data/{agency},{flow},{version}/{key}?startPeriod={start}&format=csvfile"
ONI_URL = "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt"
BI_TARGET = "https://www.bi.go.id/id/statistik/indikator/target-inflasi.aspx"


def _get(url: str, accept: str | None = None, tries: int = 4) -> str:
    headers = dict(UA)
    if accept:
        headers["Accept"] = accept
    status = "?"
    for i in range(tries):
        try:
            r = requests.get(url, headers=headers, timeout=(20, 90))
            status = r.status_code
            if r.status_code == 200 and r.text.strip():
                return r.text
        except requests.RequestException as e:
            status = type(e).__name__
        time.sleep(5 * (i + 1))
    raise RuntimeError(f"Gagal mengunduh ({status}): {url}")


def _get_bytes(url: str, tries: int = 3) -> bytes:
    """Unduh biner (zip). 404 dianggap final (file memang tidak ada), error lain dicoba ulang."""
    status = "?"
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=(20, 120))
            status = r.status_code
            if r.status_code == 200:
                return r.content
            if r.status_code == 404:
                break
        except requests.RequestException as e:
            status = type(e).__name__
        time.sleep(3 * (i + 1))
    raise RuntimeError(f"Gagal mengunduh ({status}): {url}")


def _period_index(periods: pd.Series) -> pd.PeriodIndex:
    """'2024-Q1'/'2024Q1' -> kuartalan; '2024' -> tahunan; '2024-01', '2024-M01' (IMF SDMX) atau '2024-01-01' -> bulanan."""
    p = periods.astype(str).str.replace("-Q", "Q", regex=False)
    if p.str.contains("Q").all():
        return pd.PeriodIndex(p, freq="Q")
    if p.str.fullmatch(r"\d{4}").all():
        return pd.PeriodIndex(p, freq="Y")
    # tanpa ini, '1995-M01'…'1995-M12' diurai dateutil menjadi Januari semua
    p = p.str.replace(r"^(\d{4})-M(\d{2})$", r"\1-\2", regex=True)
    return pd.PeriodIndex(pd.to_datetime(p, format="mixed"), freq="M")


def worldbank(indicator: str, source: int, country: str = "IDN") -> pd.Series:
    url = (f"https://api.worldbank.org/v2/country/{country}/indicator/{indicator}"
           f"?source={source}&format=json&per_page=2000")
    rows = [(x["date"], x["value"]) for x in json.loads(_get(url))[1] if x["value"] is not None]
    df = pd.DataFrame(rows, columns=["p", "v"])
    return pd.Series(df["v"].astype(float).values, index=_period_index(df["p"])).sort_index()


def imf(flow: str, key: str, start: str = "1999", agency: str = "IMF.STA") -> pd.Series:
    txt = _get(IMF.format(agency=agency, flow=flow, key=key, start=start), accept="application/vnd.sdmx.data+csv")
    df = pd.read_csv(io.StringIO(txt), usecols=["TIME_PERIOD", "OBS_VALUE"]).dropna()
    return pd.Series(df["OBS_VALUE"].astype(float).values, index=_period_index(df["TIME_PERIOD"])).sort_index()


def fred(sid: str, monthly_avg: bool = False) -> pd.Series:
    """Seri bulanan FRED. `monthly_avg`: seri harian dirata-ratakan per bulan oleh FRED (fq=Monthly, fam=avg); bulan
    berjalan dibuang karena rata-ratanya baru sebagian hari."""
    url = FRED.format(sid=sid) + ("&fq=Monthly&fam=avg" if monthly_avg else "")
    df = pd.read_csv(io.StringIO(_get(url)))
    df = df[pd.to_numeric(df[sid], errors="coerce").notna()]
    idx = pd.PeriodIndex(pd.to_datetime(df.iloc[:, 0]), freq="M")
    s = pd.Series(df[sid].astype(float).values, index=idx)
    return s[s.index < pd.Period(datetime.now(timezone.utc), "M")] if monthly_avg else s


def bis(flow: str, key: str) -> pd.Series:
    df = pd.read_csv(io.StringIO(_get(BIS.format(flow=flow, key=key))))
    df = df[["TIME_PERIOD", "OBS_VALUE"]].dropna()
    return pd.Series(df["OBS_VALUE"].astype(float).values, index=_period_index(df["TIME_PERIOD"])).sort_index()


def dbnomics(provider: str, dataset: str, code: str) -> pd.Series:
    url = f"https://api.db.nomics.world/v22/series/{provider}/{dataset}/{code}?observations=1&format=json"
    doc = json.loads(_get(url))["series"]["docs"][0]
    df = pd.DataFrame({"p": doc["period"], "v": doc["value"]})
    df = df[df["v"] != "NA"]
    return pd.Series(df["v"].astype(float).values, index=_period_index(df["p"])).sort_index()


def parse_oecd_csv(txt: str, transformation: str) -> pd.Series:
    df = pd.read_csv(io.StringIO(txt))
    df = df[df["TRANSFORMATION"] == transformation][["TIME_PERIOD", "OBS_VALUE"]].dropna()
    if df["TIME_PERIOD"].duplicated().any():
        raise ValueError("periode ganda: kunci SDMX OECD memuat lebih dari satu seri")
    return pd.Series(df["OBS_VALUE"].astype(float).values, index=_period_index(df["TIME_PERIOD"])).sort_index()


def oecd(flow: str, key: str, transformation: str, start: str = "1999",
         agency: str = "OECD.SDD.NAD", version: str = "1.1") -> pd.Series:
    """OECD Data Explorer (SDMX csvfile). Baris OECD tidak urut waktu; `transformation` memilih satu seri (`_Z` bila
    dimensi itu tidak dipakai)."""
    return parse_oecd_csv(_get(OECD.format(agency=agency, flow=flow, version=version, key=key, start=start)),
                          transformation)


def parse_bi_target(page: str) -> pd.Series:
    """Tabel "Target Inflasi" BI → titik sasaran inflasi IHK akhir tahun (% yoy) per tahun.

    '4,5+1%' dan '4±1%' → 4,5 dan 4 (BI menulis ± sebagai '+' s.d. 2015); rentang '9% - 10%' (2001–2002) → titik
    tengah 9,5. Karakter zero-width di sel dibuang. Format lain, tahun ganda, atau tahun bolong = error (bukan dilewati).
    """
    vals = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page, flags=re.S):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).replace("​", "").strip()
                 for c in re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.S)]
        if len(cells) < 2 or not re.fullmatch(r"(19|20)\d\d", cells[0]):
            continue
        t = cells[1].replace(",", ".").replace(" ", "")
        if m := re.fullmatch(r"(\d+(?:\.\d+)?)[+±]1%", t):
            v = float(m[1])
        elif m := re.fullmatch(r"(\d+(?:\.\d+)?)%-(\d+(?:\.\d+)?)%", t):
            v = (float(m[1]) + float(m[2])) / 2
        else:
            raise ValueError(f"format sasaran inflasi tidak dikenal: {cells[0]} {cells[1]!r}")
        if cells[0] in vals:
            raise ValueError(f"tahun ganda di tabel sasaran inflasi: {cells[0]}")
        vals[cells[0]] = v
    if not vals:
        raise ValueError("tabel sasaran inflasi tidak ditemukan")
    s = pd.Series(vals, dtype=float)
    s.index = pd.PeriodIndex(s.index, freq="Y")
    s = s.sort_index()
    if len(s) != s.index[-1].year - s.index[0].year + 1:
        raise ValueError(f"tahun sasaran inflasi bolong: {list(s.index.astype(str))}")
    return s


def bi_inflation_target(url: str = BI_TARGET) -> pd.Series:
    return parse_bi_target(_get(url))


def parse_oni(txt: str) -> pd.Series:
    """Tabel ONI NOAA CPC (musim tiga bulanan) → anomali Niño3.4 menurut bulan tengah musim: DJF = Januari, …, NDJ = Desember."""
    df = pd.read_csv(io.StringIO(txt), sep=r"\s+")
    bulan = dict(zip("DJF JFM FMA MAM AMJ MJJ JJA JAS ASO SON OND NDJ".split(), range(1, 13)))
    idx = pd.PeriodIndex([f"{y}-{bulan[m]:02d}" for m, y in zip(df["SEAS"], df["YR"])], freq="M")
    s = pd.Series(df["ANOM"].astype(float).values, index=idx).sort_index()
    if s.index.has_duplicates or len(s) != (s.index[-1] - s.index[0]).n + 1:
        raise ValueError("tabel ONI bolong atau memuat musim ganda")
    return s


def noaa_oni(url: str = ONI_URL) -> pd.Series:
    return parse_oni(_get(url))


# nama -> (fungsi, argumen, keterangan). Kunci IMF QNEA: COUNTRY.INDICATOR.PRICE_TYPE(Q=riil,V=nominal).S_ADJ.UNIT.FREQ
CATALOG: dict[str, tuple] = {
    # Indonesia, neraca nasional (IMF QNEA)
    "idn_gdp_real_sa": (imf, ("QNEA", "IDN.B1GQ.Q.SA.XDC.Q"), "PDB riil SA, Rp"),
    "idn_exp_real_sa": (imf, ("QNEA", "IDN.P6.Q.SA.XDC.Q"), "Ekspor barang & jasa riil SA"),
    "idn_exp_nom_sa": (imf, ("QNEA", "IDN.P6.V.SA.XDC.Q"), "Ekspor nominal SA"),
    "idn_imp_real_sa": (imf, ("QNEA", "IDN.P7.Q.SA.XDC.Q"), "Impor riil SA"),
    "idn_imp_nom_sa": (imf, ("QNEA", "IDN.P7.V.SA.XDC.Q"), "Impor nominal SA"),
    "idn_cpi": (imf, ("CPI", "IDN.CPI._T.IX.Q"), "IHK Indonesia, indeks"),
    # Mitra dagang (bobot BIS 2008-2010 dari disertasi)
    "jpn_gdp_real_sa": (imf, ("QNEA", "JPN.B1GQ.Q.SA.XDC.Q"), "PDB riil Jepang SA"),
    "sgp_gdp_real_sa": (imf, ("QNEA", "SGP.B1GQ.Q.SA.XDC.Q"), "PDB riil Singapura SA"),
    "ea_gdp_real_sa": (imf, ("QNEA", "G163.B1GQ.Q.SA.XDC.Q"), "PDB riil Euro Area SA"),
    "usa_gdp_real_sa": (imf, ("QNEA", "USA.B1GQ.Q.SA.XDC.Q"), "PDB riil AS SA"),
    "tha_gdp_real_sa": (imf, ("QNEA", "THA.B1GQ.Q.SA.XDC.Q"), "PDB riil Thailand SA (mulai 2003)"),
    "kor_gdp_real_sa": (imf, ("QNEA", "KOR.B1GQ.Q.SA.XDC.Q"), "PDB riil Korea SA"),
    "mys_gdp_real_sa": (imf, ("QNEA", "MYS.B1GQ.Q.SA.XDC.Q"), "PDB riil Malaysia SA (mulai 2021)"),
    "chn_gdp_qoq_sa": (oecd, ("DSD_NAMAIN1@DF_QNA_EXPENDITURE_GROWTH_OECD", "Q.Y.CHN.S1.S1.B1GQ._Z._Z._Z....", "G1"),
                       "Pertumbuhan PDB riil China q/q SA, % (mulai 2011)"),
    "chn_gdp_yoy": (oecd, ("DSD_NAMAIN1@DF_QNA_EXPENDITURE_GROWTH_OECD", "Q.Y.CHN.S1.S1.B1GQ._Z._Z._Z....", "GY"),
                    "Pertumbuhan PDB riil China y/y, %"),
    # Eksternal lain
    "commodity_all": (imf, ("PCPS", "G001.PALLFNF.INDEX.Q", "1990", "IMF.RES"),
                      "IMF PCPS all-commodity price index, 2016=100 (kuartalan)"),
    # Kanal energi (Fase 3, `svar.split_comm`): Indonesia importir neto minyak, eksportir batu bara/CPO/logam
    "commodity_oil": (imf, ("PCPS", "G001.POILAPSP.USD.Q", "1990", "IMF.RES"),
                      "IMF PCPS crude oil APSP (rata-rata Brent/Dubai/WTI), US$/bbl (kuartalan)"),
    "commodity_nonfuel": (imf, ("PCPS", "G001.PNFUEL.INDEX.Q", "1990", "IMF.RES"),
                          "IMF PCPS non-fuel price index (pangan, bahan baku pertanian, logam), 2016=100 (kuartalan)"),
    "commodity_coal": (imf, ("PCPS", "G001.PCOALAU.USD.Q", "1990", "IMF.RES"),
                       "IMF PCPS batu bara Australia, US$/t (kuartalan)"),
    "fedfunds": (fred, ("FEDFUNDS",), "Effective Federal Funds Rate, % (bulanan)"),
    "us_policy_rate": (bis, ("WS_CBPOL", "M.US"), "Fed funds target (BIS), akhir bulan — cadangan bila FRED gagal"),
    # Premi risiko global (Fase 3): harian → rata-rata bulanan oleh FRED. DXY (ICE) dan EMBI tidak tersedia gratis.
    "us_vix": (fred, ("VIXCLS", True), "CBOE VIX, indeks (rata-rata bulanan dari penutupan harian)"),
    "us_baa10y": (fred, ("BAA10Y", True), "Spread Moody's Baa − UST 10 th, pp (rata-rata bulanan dari harian)"),
    # Premi Indonesia (Fase 3, tahap data 2026-10-30): spread SBN 10 th − UST 10 th. FRED `IRLTLT01IDM156N` sudah 404;
    # OECD STES hanya 2012-01 s.d. 2024-12, jadi riwayat 2003–2011 dan 2025–2026 perlu sumber lain (docs/data.md).
    "idn_bond10y": (oecd, ("DSD_STES@DF_FINMARK", "IDN.M.IRLT.PA.....", "_Z", "1990", "OECD.SDD.STES", "4.0"),
                    "Yield obligasi pemerintah Indonesia 10 th, % (OECD STES/MEI, bulanan; 2012-01 s.d. 2024-12)"),
    "us_gs10": (fred, ("GS10",), "UST 10 th constant maturity, % (FRED GS10, rata-rata bulanan)"),
    # Varian riil spread (desain 2026-11-01, kepekaan b): inflasi AS y/y dari IHK bulanan (SA) → rata-rata kuartal
    "us_cpi": (fred, ("CPIAUCSL",), "IHK AS semua item, SA, indeks 1982–84 = 100 (FRED CPIAUCSL, bulanan)"),
    # Moneter & nilai tukar Indonesia (BIS)
    "idn_policy_rate": (bis, ("WS_CBPOL", "M.ID"), "Suku bunga kebijakan BI, akhir bulan (BI rate s.d. Agu 2016, lalu BI-7DRR)"),
    "idn_sbi_rate": (fred, ("INTDSRIDM193N",), "IMF IFS discount rate Indonesia (SBI), % bulanan, 1990–2013"),
    # Bukan seri pasar konsisten: s.d. Des 2016 identik dengan SBI/BI rate/BI-7DRR (termasuk patahan Agu 2016), baru
    # mulai Jan 2017 PUAB O/N sesungguhnya (dicek 2026-10-23). Dipakai untuk selisih PUAB−BI-Rate (indikator stance).
    "idn_interbank_on": (fred, ("IRSTCI01IDM156N",),
                         "OECD MEI call money/interbank Indonesia, % bulanan (= suku bunga kebijakan s.d. 2016-12, PUAB O/N sejak 2017-01)"),
    "idn_policy_rate_ifs": (dbnomics, ("IMF", "IFS", "Q.ID.FPOLM_PA"),
                            "IMF IFS monetary policy-related rate (SBI/BI rate), % — arsip, berhenti 2025Q1"),
    "idn_reer": (bis, ("WS_EER", "M.R.B.ID"), "REER broad Indonesia (bulanan)"),
    "idn_inflation_target": (bi_inflation_target, (),
                             "Sasaran inflasi IHK akhir tahun (titik, % yoy), tabel BI; ditetapkan Pemerintah (PMK)"),
    "idn_credit_bank": (bis, ("WS_TC", "Q.ID.P.B.M.770.A"), "Kredit bank ke sektor swasta non-keuangan, % PDB (untuk Bab 5)"),
    # Bab 5: ULN, PDB nominal, kurs, suku bunga luar negeri
    "idn_extdebt_qeds": (worldbank, ("DT.DOD.DECT.CD.AR.US", 22),
                         "WB QEDS: posisi ULN bruto semua sektor, US$, akhir kuartal (mulai 2005Q1)"),
    "idn_extdebt_ids": (worldbank, ("DT.DOD.DECT.CD", 2),
                        "WB IDS/WDI: stok ULN total, US$, akhir tahun (untuk 2000–2004)"),
    "idn_gdp_nom_sa": (imf, ("QNEA", "IDN.B1GQ.V.SA.XDC.Q"), "PDB nominal SA, Rp"),
    "idn_usd_rate": (bis, ("WS_XRU", "M.ID.IDR.A"), "Kurs Rp/US$, rata-rata bulanan (BIS)"),
    "us_tbill_3m": (fred, ("TB3MS",), "US 3-month Treasury bill, % (proksi r* Bab 5)"),
    # Blok fiskal (Fase 3, `laut.fiskal`). Arsip IFS berhenti 2023Q2; 2001 salinan 2003, dan kumulatif sejak 2020Q3
    "idn_fis_rev": (dbnomics, ("IMF", "IFS", "Q.ID.BCG_GR_G01_CA_XDC"),
                    "Pendapatan negara, pemerintah pusat (budgetary), juta Rp (IMF IFS, arsip; kumulatif sejak 2020Q3)"),
    "idn_fis_tax": (dbnomics, ("IMF", "IFS", "Q.ID.BCG_GRT_G01_CA_XDC"),
                    "Penerimaan perpajakan, pemerintah pusat, juta Rp (IMF IFS, arsip; kumulatif sejak 2020Q3)"),
    "idn_fis_int": (dbnomics, ("IMF", "IFS", "Q.ID.BCG_GEI_G01_CA_XDC"),
                    "Pembayaran bunga utang, pemerintah pusat, juta Rp (IMF IFS, arsip; kumulatif sejak 2020Q3)"),
    "idn_fis_bal": (dbnomics, ("IMF", "IFS", "Q.ID.BCG_GXCCB_G01_CA_XDC"),
                    "Surplus/defisit kas, pemerintah pusat, juta Rp (IMF IFS, arsip; kumulatif sejak 2020Q3)"),
    "idn_debt_cg": (worldbank, ("DP.DOD.DECT.CR.CG", 20),
                    "WB QPSD: utang bruto pemerintah pusat, Rp, akhir kuartal (2015Q2 salinan 2014Q2, 2024Q3 salah)"),
    "idn_debt_cg_fx": (worldbank, ("DP.DOD.DECF.CR.CG", 20),
                       "WB QPSD: utang pemerintah pusat berdenominasi valas, Rp, akhir kuartal"),
    "idn_usd_eop": (dbnomics, ("IMF", "IFS", "Q.ID.ENDE_XDC_USD_RATE"),
                    "Kurs Rp/US$ akhir kuartal (IMF IFS, arsip s.d. 2025Q2; lanjutannya JISDOR)"),
    # Skenario karhutla (Fase 4 d): kontrol El Niño
    "noaa_oni": (noaa_oni, (), "Oceanic Niño Index NOAA CPC, anomali SST Niño3.4, °C (rata-rata tiga bulan, dicatat di bulan tengah)"),
    # Kurs mitra (mata uang lokal per US$, rata-rata bulanan) untuk varian rupiah WRGDPSA (disertasi §3.5)
    **{f"{c}_usd_rate": (bis, ("WS_XRU", f"M.{iso}.{cur}.A"), f"Kurs {cur}/US$, rata-rata bulanan (BIS)")
       for c, iso, cur in [("chn", "CN", "CNY"), ("jpn", "JP", "JPY"), ("sgp", "SG", "SGD"), ("ea", "XM", "EUR"),
                           ("tha", "TH", "THB"), ("kor", "KR", "KRW"), ("mys", "MY", "MYR")]},
}


def fetch_all(names: list[str] | None = None) -> dict:
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    for name in names or list(CATALOG):
        fn, args, desc = CATALOG[name]
        try:
            s = fn(*args)
        except Exception as e:  # noqa: BLE001 - laporkan lalu lanjut ke seri berikutnya
            print(f"[GAGAL] {name}: {e}")
            manifest[name] = {**manifest.get(name, {}), "last_error": str(e)}
            continue
        s.rename(name).to_csv(RAW / f"{name}.csv", index_label="period")
        manifest[name] = {
            "source": fn.__name__, "args": list(args), "desc": desc,
            "fetched_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "first": str(s.index.min()), "last": str(s.index.max()), "n": int(s.size),
        }
        print(f"[OK] {name:18s} {s.index.min()} – {s.index.max()} (n={s.size})")
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    return manifest


if __name__ == "__main__":
    import sys
    fetch_all(sys.argv[1:] or None)
