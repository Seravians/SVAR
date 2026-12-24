# Kamus Data & Deviasi dari Disertasi

Jalankan ulang seluruh pipeline:
```bash
PYTHONPATH=src .venv/bin/python -m laut.sources      # unduh ke data/raw/ (+ manifest.json)
PYTHONPATH=src .venv/bin/python -m laut.build        # data/processed/ch4_levels.csv + ch4_levels_replikasi.csv
PYTHONPATH=src .venv/bin/python -m pytest -q tests
```

## Dua vintage data (sejak 2026-12-22)

| Dipakai untuk | Data mentah | Tabel | Dibaca lewat |
|---|---|---|---|
| Replikasi disertasi (Lampiran 4.1, dummy 2008, suite identifikasi) | `data/vintage/2026-10/` (unduhan 19/10–2/11, hanya-baca) | `ch4_levels_replikasi.csv` | `svar.load_replication_levels()` |
| Ekstensi 2026, s.d. 2026Q3 | `data/raw/` (unduhan 22/12) | `ch4_levels.csv` | `svar.load_levels()` |

- **Alasan:** IMF merevisi neraca nasional Indonesia sejak 2008Q1, terutama impor riil SA (2008Q3 −3,6%; hampir saling
  menghapus dalam setahun, jadi kemungkinan penyesuaian musiman ulang). TT berubah s.d. 3,7 log poin.
- **Periode belum lengkap dibuang:** bulan/kuartal yang belum berakhir saat diunduh (`build.drop_unfinished`, dari manifest),
  dan bulan terakhir SUN 10 th sampai ada kuotasi bulan berikutnya (`build.load_sun10y`). Celah: kuartal yang sudah berakhir
  tetapi bulan terakhirnya belum dimuat IMF tidak terdeteksi; cek PCPS 2026Q4 pada awal Januari.
- `data/vintage/2026-10/` ikut di-commit (seperti `data/raw/`); izin hanya-baca tidak disimpan git, jadi jangan mengeditnya.

## Seri Bab 4 (`data/processed/ch4_levels.csv`)

Kolom cakupan di bawah menurut vintage 2026-10-19; di vintage 2026-12-22 kesepuluh variabel sampai 2026Q3.

| Variabel | Sumber (kode) | Cakupan | Konstruksi |
|----------|---------------|---------|------------|
| WRGDPSA | IMF QNEA `{JPN,SGP,G163,USA,THA,KOR,MYS}.B1GQ.Q.SA.XDC.Q`; OECD QNA China (q/q SA & y/y) | 2000Q1–2026Q2 | Indeks komposit dari pertumbuhan log tertimbang (bobot BIS 2008–10), lalu 100·log |
| WRGDPSA_IDR | seperti WRGDPSA + BIS `WS_XRU M.{CN,JP,SG,XM,TH,KR,MY}.{mata uang}.A` dan `M.ID.IDR.A` | 2000Q1–2026Q2 | PDB riil tiap mitra × kurs IDR per mata uang lokal (rata-rata kuartal, kurs berjalan), lalu komposit yang sama; **varian replikasi** (disertasi §3.5) |
| COMM | IMF PCPS `G001.PALLFNF.INDEX.Q` (2016=100) | 2000Q1–2026Q3 | 100·log |
| FEDFUNDS | FRED `FEDFUNDS` | 2000Q1–2026Q3 | rata-rata kuartal |
| TT | IMF QNEA IDN P6/P7, nominal & riil SA | 2000Q1–2026Q2 | 100·log(deflator ekspor / deflator impor) |
| REXPORT | IMF QNEA `IDN.P6.Q.SA.XDC.Q` | 2000Q1–2026Q2 | 100·log |
| RGNESA | IMF QNEA IDN B1GQ − P6 + P7 (riil SA) | 2000Q1–2026Q2 | 100·log |
| RGDPSA | IMF QNEA `IDN.B1GQ.Q.SA.XDC.Q` | 2000Q1–2026Q2 | 100·log |
| CPIPI | IMF CPI `IDN.CPI._T.IX.Q` | 2000Q1–2026Q3 | 400·Δlog |
| IRATE_SBI | FRED `INTDSRIDM193N` (IFS discount rate/SBI) | 2000Q1–2013Q1 | rata-rata kuartal; **dipakai untuk replikasi** (mean 2000Q4–2011Q3: 9,95 vs 10,02 di Lampiran 4.1; SD cocok) |
| IRATE | SBI s.d. 2005Q2, lalu BIS `WS_CBPOL M.ID` | 2000Q1–2026Q3 | rata-rata kuartal; sambungan dengan patahan level Agu 2016 (−125 bp tanpa perubahan stance) |
| IRATE_ADJ | seperti IRATE (bulanan) | 2000Q1–2026Q3 | **setara BI-7DRR:** bulan s.d. Jul 2016 dikurangi 1,25 pp (BI rate 6,50% = BI-7DRR 5,25%, 19 Agu 2016), lalu rata-rata kuartal; **baseline sampel diperpanjang** (2026-10-23) |
| EXRATE | BIS `WS_EER M.R.B.ID` (broad, real) | 2000Q1–2026Q2 | rata-rata kuartal, 100·log |
| D_2005Q4, D_2008Q4 | — | — | dummy disertasi |
| D_BI7DRR | — | ≥2016Q3 | pergantian BI rate → BI-7DRR (bukan pelonggaran) |
| CPI_TARGET | BI, tabel *Target Inflasi* (`bi.go.id/id/statistik/indikator/target-inflasi.aspx`; ditetapkan Pemerintah lewat PMK, mis. PMK 31/2024 untuk 2025–2027) → `idn_inflation_target` | 2001Q1–2026Q4 (2000 kosong) | sasaran inflasi IHK akhir tahun (titik; rentang 2001–2002 → titik tengah), berlaku untuk keempat kuartal tahunnya. Regresor eksogen uji persamaan inflasi (2026-10-26); **tidak dipakai di baseline** (lihat `metode-fase3.md`) |
| S_2015Q4 | dibuat di `svar.prepare` (`S_YYYYQq`) | ≥2015Q4 | pergeseran level inflasi; **baseline 2026 sejak 2026-10-26**, hanya di persamaan CPIPI (tanggal = estimasi QLR) |
| VIX | FRED `VIXCLS` (CBOE), harian → rata-rata bulanan oleh FRED (`fq=Monthly&fam=avg`) → `us_vix` | 2000Q1–2026Q3 | rata-rata kuartal, 100·log, **tanpa de-tren** (stasioner). Premi risiko global (2026-10-27, `svar.with_risk`); **tidak di baseline** |
| BAA10Y | FRED `BAA10Y` (Moody's Baa − UST 10 th, pp), harian → rata-rata bulanan → `us_baa10y` | 2000Q1–2026Q3 | rata-rata kuartal, pp, tanpa de-tren. Proksi pembanding premi risiko kredit global |
| Yield SUN benchmark 10 th (harian → bulanan) | **DJPPR** "Daftar Kuotasi Harga SBN Seri Benchmark" (kuotasi Dealer Utama; `laut.sbn_benchmark`) → `data/processed/sun_benchmark_harian.csv` (5/10/15/20 th; 7 dan 30 th 2007–2009) dan `sun10y_bulanan.csv` (`yield_avg`, `yield_eom`) | **2007-03-20 s.d. terbaru** (2007-03 – 2026-12) | **Sumber utama premi Indonesia sejak 2026-11-01.** Seri benchmark berganti tiap Januari (2024 FR0100, 2025 FR0103, 2026 FR0108), jadi level bisa melompat di awal tahun. Cek harga→yield: |selisih| p99 0,011 pp; 6 hari 10 th tidak konsisten dibuang dari agregat. Sel rusak dan salah ketik tahun di file sumber: `SEL_RUSAK`, `KOREKSI_TANGGAL`. Pasangan UST: `us_gs10` (rata-rata bulanan), jadi pakai `yield_avg`. Desain: `metode-fase3.md` (2026-11-01). **Format PDF 2026 berubah ke titik desimal** mulai "per 30 Oktober 2026" (sebelumnya koma); sejak 2026-11-04 parser menerima keduanya, dan dokumen kuotasi yang terbaca 0 baris kini error, bukan dilewati diam-diam. Sejak 2026-12-22 file **dua tahun terbaru** di daftar selalu diunduh ulang, supaya kuotasi akhir Desember tidak terlewat setelah tahun berganti |
| SUN10Y, SPREAD_ID, SPREAD_ID_REAL (kolom `ch4_levels.csv`, sejak 2026-11-02) | `sun10y_bulanan.csv` (`yield_avg`) − `us_gs10`; varian riil dikurangi (π IHK Indonesia y/y − π IHK AS y/y; `idn_cpi`, `us_cpi` = FRED `CPIAUCSL`) | **2007Q2–2026Q3** | rata-rata kuartal (3 bulan lengkap), pp, **tanpa de-tren**. Nominal: puncak 12,18 (2008Q4), rata-rata 4,87, terendah 2,03 (2025Q4). IHK AS **Okt 2025 tidak pernah terbit** (penutupan pemerintah AS), jadi diisi interpolasi log-linear (`build.US_CPI_GAPS`, hanya bulan itu; error bila sumber kemudian memuatnya). y/y dihitung menurut periode (`build.yoy_pct`). Dipakai `svar.with_premium` (2026-11-02); **tidak di baseline** |
| EQ_REL, EQ_REL_XT (kolom `ch4_levels.csv`, sejak 2026-11-09) | Yahoo chart API `interval=1mo&range=max`, close bulanan mata uang lokal (indeks harga): ^JKSE, ^KS11, ^TWII, ^KLSE, ^BSESN (`laut.equity` → `data/raw/markets/yahoo_1mo_<nama>.csv`: `month,close`) | **2000Q1–2026Q3** (indeks: IHSG 1990-05–, KLCI 1994-01–, KOSPI 1997-01–, Sensex 1997-07–, TAIEX 1997-08–) | q = rata-rata 3 bulan dari 100·log IHSG − rata-rata sederhana 100·log sebaya (EQ_REL: 4 sebaya; EQ_REL_XT: KLCI dan Sensex saja, kepekaan (b)). **Bertren** (−118 pada 2003Q2, puncak +5,9 pada 2019Q1, −84 pada 2026Q2), jadi di-de-tren di tahap model, bukan di `build`. Bulan berjalan tidak diarsip (Yahoo menambahkan bar "langsung" kedua untuk bulan itu); bar bulanan dipetakan ke bulan memakai `gmtoffset` (tanpa itu semua bulan bergeser satu). Bulan ganda/kosong = error. Cek 2026-11-09: close bulanan IHSG = close harian akhir bulan di arsip harian pada 61 bulan (2021-10 – 2026-10), selisih 0 (F375). Desain: `metode-fase3.md` (2026-11-04); **tidak di baseline** |
| Yield SBN 10 th (bulanan, OECD) | OECD Data Explorer `OECD.SDD.STES,DSD_STES@DF_FINMARK,4.0` kunci `IDN.M.IRLT.PA.....` → `idn_bond10y` | **2012-01–2024-12 saja** | **Posisi akhir bulan**, bukan rata-rata (cek 2026-11-01: vs akhir bulan DJPPR korelasi 0,999, maks 0,17 pp; vs rata-rata DJPPR maks 0,55 pp), jadi hanya dipakai sebagai cek silang. Semula untuk premi Indonesia (spread − UST 10 th `us_gs10`, FRED `GS10`, 1953-04–2026-09). Belum dipakai di model. Cek sumber 2026-10-30: FRED `IRLTLT01IDM156N` 404 (dihentikan), arsip OECD MEI di DBnomics 2012-01–2023-12, IMF MFS_IR kosong untuk Indonesia. Spread 2012–2024: puncak 7,47 pp (2015-09), taper 2013 3,70 → 5,64 pp (Apr → Agu), terendah 2,10 pp (2023-11). Penurunan 2023–2024 sebagian karena UST naik, bukan premi Indonesia turun |
| OIL | IMF PCPS `G001.POILAPSP.USD.Q` (APSP: rata-rata Brent/Dubai/WTI, US$/bbl) → `commodity_oil` | 1992Q1–2026Q3 | 100·log, de-tren seperti COMM (`svar.COMM_PARTS`). Kanal energi (2026-10-28, `svar.split_comm`); **tidak di baseline** |
| NONFUEL | IMF PCPS `G001.PNFUEL.INDEX.Q` (non-BBM: pangan, bahan baku pertanian, logam; 2016 = 100) → `commodity_nonfuel` | 1992Q1–2026Q3 | seperti OIL |
| COAL | IMF PCPS `G001.PCOALAU.USD.Q` (batu bara Australia, US$/t) → `commodity_coal` | 1992Q1–2026Q3 | seperti OIL; hanya varian kepekaan |

**Data harian event study** (`laut.event`, Yahoo chart API, `data/raw/markets/yahoo_adj_<aset>.csv`: `date,close,adjclose`,
tanggal bursa lokal): EIDO, EEM, ACWI, THD, EPHE, EWM, INDA (ETF AS, USD) dan `^JKSE` (IHSG). Return memakai `adjclose`
(dividen ETF ikut). Yahoo menghitung ulang `adjclose` lama setiap ada dividen baru; `merge_csv` menimpa nilai lama.
**Patahan komposisi IHSG 2026-11-02** (F279, F286): 81 saham HSC keluar dari konstituen setelah close 30/10 (tersisa
837), dan level tidak di-rebase. Return 2/11 (close 30/10 → close 2/11) adalah return indeks komposisi baru, sedangkan
model pasar IHSG ditaksir dengan komposisi lama (jendela estimasi 2024-10 s.d. 2025-09). `laut.event.BREAKS` mencatat
tanggal ini. Setiap jendela CAR IHSG yang memuat return 2/11 ditandai di kolom `patahan` (tidak dibuang), begitu juga
`event_msci_ytd.csv`. Seri harian `laut.markets` (`yahoo_ihsg.csv`) tidak disesuaikan, jadi level sebelum dan sesudah
2/11 tidak sebanding sebagai satu portofolio (mis. YTD 2026). Contoh: [0,+20] peristiwa 15/10 dan [−20,−1] November
Index Review (12/11) melintasi patahan, sedangkan [−5,−1] 12/11 sudah sepenuhnya komposisi baru. Catatan 3/11 pagi:
bar harian Yahoo ^JKSE untuk 2/11 sempat kosong (NaN), jadi `yahoo_adj_ihsg.csv` baru terisi 2/11 pada run berikutnya.
Arsip `yahoo_ihsg.csv` sudah memuat bar 2/11 dari run 2/11 malam (cocok dengan F286).

Seri tambahan yang sudah diunduh tapi belum diolah: `idn_credit_bank` (BIS, kredit bank ke swasta, % PDB, 1976Q1–2026Q1)
untuk Bab 5. Ada juga `us_policy_rate` (BIS) sebagai cadangan jika FRED gagal. `idn_interbank_on` (FRED
`IRSTCI01IDM156N`, OECD MEI "call money/interbank", bulanan 1990–): **identik dengan SBI/BI rate/BI-7DRR s.d. Des 2016**,
baru PUAB O/N sejak Jan 2017 (dicek 2026-10-23), jadi tidak dipakai sebagai IRATE. Kegunaannya: selisih PUAB − BI-Rate
sejak 2017 sebagai indikator stance likuiditas (Fase 3).

Premi risiko global (2026-10-27): `fred(sid, monthly_avg=True)` membuang bulan berjalan karena rata-rata FRED untuk bulan
itu baru sebagian hari. DXY (ICE) dan EMBI (J.P. Morgan) tidak tersedia gratis. Indeks dolar luas Fed (`DTWEXBGS`) baru
mulai 2006, dan seri lamanya (`DTWEXB`) berhenti 2019, jadi belum dipakai. CDS dan spread SBN − UST adalah premi Indonesia
sendiri, sehingga termasuk blok keuangan domestik (endogen), bukan blok luar negeri.

**De-tren (tahap model, `laut.build.detrend`):** `linear` (disertasi; replikasi), `kinked` (satu patahan kemiringan,
SSR minimum), `hamilton` (Hamilton 2018, h = 8, p = 4; **baseline sampel diperpanjang**, 11 observasi awal hilang),
`hp` (λ = 1600, pembanding). Alasan pemilihan: `metode-fase3.md`, "Jembatan diselesaikan".

## Deviasi dari disertasi (harus disebut di paper)
1. **Vintage data 2026, bukan 2014.** BPS sudah me-rebase PDB ke tahun dasar 2010. ~~Rentang PDB/absorpsi/ekspor
   jauh lebih halus daripada Gbr 4.1~~: **gugur 2026-10-21.** Pembanding yang benar adalah statistik variabel
   dependen di Lampiran 4.1 (output RATS), bukan sumbu Gbr 4.1. Hasilnya: RGDPSA mean −0,123 vs −0,121, SD 1,02 vs 1,03;
   CPIPI, FEDFUNDS, IRATE cocok (rasio SD 0,99–1,00); COMM, TT, REXPORT, RGNESA, EXRATE dalam 0,85–1,06
   (`output/2026-10-21/statistik_vs_lampiran41.csv`). Rebasing tidak tampak menjadi masalah.
2. **Komposit PDB dunia** dibangun dari pertumbuhan volume tertimbang. Disertasi (§3.5) menjumlahkan PDB mitra yang
   **dikonversi ke rupiah**. Ini satu-satunya selisih besar dengan Lampiran 4.1: SD de-tren 2,02 (kita) vs 7,48
   (disertasi). Komposit kita + 100·log(IDR/USD) memberi SD 7,26, sehingga hampir pasti disertasi memakai kurs
   berjalan dan "PDB dunia"-nya memuat rupiah. **Varian rupiah dibangun 2026-10-23** (`WRGDPSA_IDR`): SD de-tren 6,70
   (mean 0,25) vs 7,48 (0,36). Versi penjumlahan level (Σ wᵢ·PDBᵢ dalam rupiah, ukuran 2005 kasar) memberi 6,93 tetapi
   butuh level PDB nominal mitra, jadi tidak dipakai. Dengan varian rupiah, 91% koefisien slope berada dalam 2 SE
   Lampiran 4.1 (volume 71%; `spesifikasi-disertasi.md`). Baseline ekstensi tetap memakai varian volume
   (`kerangka-teori.md` §6.1).
   Bobot dinormalisasi ulang ketika data negara tidak tersedia: Thailand sebelum 2003, Malaysia sebelum 2021 (IMF
   hanya punya SA sejak 2021), Singapura setelah 2025Q4. Level China sebelum 2011 direkonstruksi dari pertumbuhan y/y
   (OECD).
3. **Indeks komoditas:** IMF PCPS all-commodities (2016=100), bukan indeks 2005=100. Setelah log dan detrend,
   perbedaan basis tidak berpengaruh.
4. **REER:** BIS broad (64 ekonomi). Setelah log dan detrend, perbedaan basis tidak berpengaruh.
5. **CPI** tidak disesuaikan musiman, sama seperti disertasi yang memakai IHK IMF.
6. **Ekstensi ke 2026:** SBI 1 bulan berhenti relevan sejak BI rate (Jul 2005) dan BI-7DRR (Agu 2016). IRATE
   disambung, dan dummy D_BI7DRR menandai pergantian instrumen. **Sejak 2026-10-23 baseline memakai `IRATE_ADJ`**,
   karena ganti instrumen itu bukan perubahan sikap kebijakan. Alasan semula (membalik tanda respons REER) tidak bertahan di vintage 22/12 (F468, `metode-fase3.md`).
7. **Absorpsi (RGNESA) dari vintage tahun dasar 2010**, bukan 2000 seperti disertasi. Semua koefisien yang memuat
   absorpsi berbeda dari Lampiran 4.1. Seri pembanding tahun dasar 2000: tabel dinamis BPS 1634 (lihat "Belum
   tersedia").

## Input Bab 5 (`data/processed/ch5_inputs.csv`)

| Variabel | Sumber (kode) | Cakupan | Konstruksi |
|----------|---------------|---------|------------|
| EXTDEBT_USD_BN | WB QEDS `DT.DOD.DECT.CD.AR.US` (source 22) + WDI `DT.DOD.DECT.CD` (source 2) | 2000Q1–2026Q2 | QEDS mulai 2005Q1. Sebelumnya: stok akhir tahun IDS di Q4, interpolasi log-linear, diskala ke QEDS 2005Q1 |
| EXTDEBT_GDP | ULN / PDB US$ 4 kuartal terakhir (IMF QNEA `IDN.B1GQ.V.SA.XDC.Q` ÷ BIS `WS_XRU M.ID.IDR.A`) | 2000Q1–2026Q2 | % |
| CREDIT_GDP | BIS `WS_TC Q.ID.P.B.M.770.A` | 2000Q1–2026Q1 | % PDB |
| US_TBILL3M | FRED `TB3MS` | 2000Q1–2026Q3 | rata-rata kuartal (nominal; deflasi ke riil di tahap model) |
| IDR_USD | BIS `WS_XRU M.ID.IDR.A` | 2000Q1–2026Q3 | rata-rata kuartal |
| EXTDEBT_INTERP | — | — | 1 = nilai ULN berasal dari interpolasi tahunan |

**Cek silang:** rata-rata ULN/PDB 2000Q2–2011Q4 = **0,452**, sedangkan disertasi menulis d̄ = 0,4875. Selisihnya konsisten
dengan deviasi #1 (rebasing PDB menaikkan level PDB nominal). Untuk replikasi, pakai d̄ disertasi sebagai parameter kalibrasi.

## Kepemilikan SBN harian (`data/processed/sbn_kepemilikan_harian.csv`, vintage 2026-10-20)

Sumber: DJPPR, *Kepemilikan SBN Domestik yang Dapat Diperdagangkan* (`src/laut/djppr.py`). Format panjang
`date,kelompok,sun,sbsn,total,sumber`, triliun Rp nominal, 2014-01-02 s.d. 2026-10-16 (3.100 hari bursa).
`sumber` = nama file mentah di `data/raw/djppr/files/` (GUID media DJPPR).

| Periode | File | Rincian |
|---------|------|---------|
| 2014–2015 | Excel workbook 2007–2015 (lembar `2014`, `Jan`–`Des`) | hanya total SBN per kelompok (`sun`/`sbsn` kosong) |
| 2016–2024 | Excel per tahun, satu lembar per bulan | SUN/SBSN/TOTAL per tanggal |
| 2025+ | PDF per bulan (bulan berjalan diperbarui) | SUN/SBSN/TOTAL; dibulatkan 0,01 T |

**Bulan yang hilang dari daftar DJPPR (2026-11-04).** Saat membuka file November ("s.d. 2 November 2026", isinya 2/11
saja), DJPPR menghapus file Oktober (s.d. 30/10) dari daftar dokumen; bulan-bulan sebelumnya tetap terdaftar. Riwayat
yang dibangun hanya dari dokumen terdaftar lalu kehilangan 1–30/10 tanpa error. Sejak 4/11, `build_history` mengisi
tanggal yang tidak dimuat dokumen terdaftar dari arsip `data/raw/djppr/kepemilikan_harian_2026.csv` (gabungan setiap
PDF bulan berjalan yang pernah diunduh), dengan `sumber = kepemilikan_harian_2026.csv`, dan mencetak `[CATATAN]`.
Dokumen terdaftar tetap diutamakan. Dicek: 46.627 baris versi tercatat identik nilainya. Bila DJPPR menerbitkan file
final Oktober, tanggal itu otomatis kembali bersumber dari file tersebut.

**Pergantian tahun (2026-12-22).** Dokumen terbaru dipilih dari tanggal di deskripsinya ("Data Harian s.d. ..."), bukan
dari "2026" di judul. Setiap run mengunduh ulang **dua** dokumen terbaru, supaya isi final Desember tidak terlewat saat file
Januari muncul. Arsip dipisah per tahun data: `kepemilikan_harian_<tahun>.csv` (file 2026 tidak berubah nama atau format).
Kolom tanggal di luar tahun judul dokumen tidak masuk arsip. Deskripsi tanpa tanggal, atau yang tahunnya berbeda dari judul,
menghentikan run dengan error: periksa daftar DJPPR dulu.

**Kelompok** (`kelompok`): `total` = `bank` + `institusi_negara` + `non_bank`; `bank` = `bank_konvensional` +
`bank_syariah` (2016+); `non_bank` = `reksadana` + asuransi/dapen + `non_residen` + `individu` + `lain_lain`
(+ `sekuritas` 2014–2015). Memo: `non_residen_resmi` (pemerintah & bank sentral asing, bagian dari `non_residen`),
`bi_gross`, `bi_opmon` (SBN dalam operasi moneter dengan bank; `bi_net` = `bi_gross` − `bi_opmon`, tanda sesuai
publikasi: positif = SBN BI dipinjamkan ke bank, mis. 2024; negatif = SBN bank di BI, mis. 2025).

**Patahan definisi (harus diperhatikan saat menyambung seri):**
1. **2015→2016:** 2014–2015 tidak memecah SUN/SBSN dan bank. `sekuritas` 2014–2015 masuk `lain_lain` sejak 2016
   (cek 2015-12-31: lain-lain 78,504 + sekuritas 0,257 = 78,761 di lembar JAN 2016). BI 2014–2015 ("termasuk repo
   SUN ke BI") = `bi_net` 2016 (148,915 T di kedua versi 2015-12-31). `total`, `non_residen`, `bank` sambung mulus.
2. **2019→2020:** `asuransi` + `dana_pensiun` digabung menjadi `asuransi_dapen`.
3. **21 Nov 2014:** pemerintah asing masuk kategori yang sama dengan bank sentral asing (`non_residen_resmi`).

**Pembersihan di kode (mentah tidak diedit):** kolom tanggal salinan identik dibuang (2017-07-26 dan 2019-10-17
tercetak dua kali; lembar 2016 mengulang akhir bulan sebelumnya); kolom pembanding di luar tahun dokumen dibuang
bila tanggalnya ada di dokumen tahunnya (2015-12-31 di lembar JAN 2016); salah ketik header `2023-12-30` di file 2022
dikoreksi menjadi 2022-12-30 (`KOREKSI_TANGGAL`); sel SUN/SBSN kosong = 0. Format angka PDF berbeda antarfile
(`1.130,25` vs `1,130.25`), keduanya ditangani.

**Validasi identitas (`identity_gaps`):** `total`, `non_bank`, `bank`, `bi_net` cocok persis di Excel dan ≤0,02 T di PDF
(pembulatan), kecuali kesalahan sel di sumber yang **dibiarkan sesuai publikasi**:
- 2016-09-16 s.d. 21: TOTAL `non_residen_resmi` tetap 117,669 sedangkan SUN berubah (selisih 0,13–0,57 T).
- 2017-01-03: TOTAL `bank_konvensional`/`bank_syariah` = nilai 2015-12-31 (334,908/15,162). SUN+SBSN-nya
  (409,12/22,24) yang konsisten dengan `bank`.
- 2017-03-29: TOTAL `bi_opmon` 125,755, padahal SUN+SBSN = 104,535 (konsisten dengan `bi_net`).

**Catatan pemakaian:** nilai nominal, jadi Δ harian tidak terkena efek harga, tetapi **tidak murni arus beli/jual**:
jatuh tempo dan penerbitan/lelang mengubah posisi. Δ `non_residen` terbesar (2019-04-15 −15,3 T; 2022-05-17 −21,0 T)
diduga bertepatan dengan jatuh tempo seri FR (belum diverifikasi). Untuk event study, kendalikan kalender jatuh tempo
atau pakai porsi asing (`non_residen`/`total`).

**Penurunan kepemilikan asing di tanggal jatuh tempo (dicek 2026-12-23 terhadap `sbn_seri.csv`; F459, `tests/test_djppr.py`).**
- 15/4/2019: total SBN −61,881 T = posisi FR0069 (61,881 T, per 12/12/2018), asing −15,27 T. 17/5/2022: total −90,434 T = posisi FR0061 (90,434 T, per 31/12/2021; jatuh tempo Minggu 15/5, hari data berikutnya 17/5), asing −20,97 T.
  Kecocokannya sampai tiga desimal, jadi kedua penurunan terjadi di hari pelunasan seri itu. Keduanya adalah penurunan harian asing terbesar dari 3.146 perubahan.
- Delapan dari sepuluh penurunan harian asing terbesar jatuh pada pelunasan seri (juga 16/3/2020, 17/5/2021, 15/7/2021, 16/6/2025, 15/4/2026, 15/9/2026). Dua sisanya 20 dan 23/3/2020 (COVID; pada 23/3 hanya sukuk dana haji Rp2 T yang lunas).
- **Batas:** DJPPR tidak menerbitkan kepemilikan asing per seri, jadi porsi pelunasan dan penjualan di hari itu tidak bisa dipisah. **Aturan pakai:** perubahan asing di hari pelunasan seri tidak dibaca sebagai arus keluar.
  Tanggalnya bisa diambil dari kolom `jatuh_tempo` di `sbn_seri.csv` (SPN yang terbit dan lunas di antara dua tanggal posisi tidak tercakup).

## Hari bursa untuk cek PHEI basi (`laut.markets`)

Peringatan `[BASI]` membandingkan tanggal valuasi PHEI dengan hari bursa terakhir di arsip, yaitu IHSG ∪ JISDOR. JISDOR
ikut dipakai karena bar Yahoo bisa telat. Pengecualian sejak 2026-12-22: **31 Desember** hanya dihitung bila IHSG juga punya
harga hari itu, karena BI menerbitkan JISDOR saat bursa tutup. Sejak 2021-10-27, hari yang punya JISDOR tanpa IHSG hanya
31/12/2021, 31/12/2024, dan 31/12/2025.

## Hotspot karhutla NASA FIRMS (`data/processed/firms_hotspot_*.csv`, vintage 2026-10-22)

Sumber: NASA FIRMS (`src/laut/firms.py`; rincian sumber dan validasi ada di docstring modul). Arsip tahunan per negara
(MODIS 2000-11-01–2025, VIIRS S-NPP 2012-01-20–2025, VIIRS NOAA-20 2018-04-01–2025; negara ditetapkan FIRMS), ditambah
area API untuk 2026 (per 5/11: SP MODIS s.d. 31/8, VIIRS s.d. 31/7; NRT sesudahnya). Country API FIRMS sedang tidak tersedia, jadi data API
disaring dengan poligon provinsi geoBoundaries 2017 (34 provinsi; Papua dan Papua Barat masih dalam batas sebelum
pemekaran 2022) + buffer pantai 0,02°.

| File | Isi |
|------|-----|
| `firms_hotspot_daily.csv` | `date,series,source,n_all,n_veg,n_veg_high,frp_veg_mw`, nasional, tanggal UTC. Hari tercakup tanpa deteksi = 0, kecuali VIIRS kosong saat MODIS melihat api: data hilang, barisnya tidak ada |
| `firms_hotspot_quarterly.csv` | jumlah kuartalan + `days`/`days_in_quarter` (kuartal parsial) dan `nrt_days` (hari dengan `type` diestimasi) |
| `firms_hotspot_monthly_province.csv` | `n_veg`, `n_veg_high`, `frp_veg_mw` per bulan × sensor × provinsi (hanya baris > 0) |

- `series`: `modis` (Terra+Aqua), `terra` (Terra saja), `viirs` (S-NPP, 2012-01-20 s.d. 2026-11-01), `n20` (NOAA-20,
  2018-04-01–, penerus S-NPP). `n_veg` = deteksi `type` 0 (kebakaran
  vegetasi; tanpa gunung api, sumber statis, dan lepas pantai, yang jumlahnya 9–17% dari semua deteksi, mis. MODIS 2015 9,4%, 2025 16,5%). `n_veg_high` =
  confidence MODIS ≥ 80 / VIIRS `h` (VIIRS `h` jarang, jadi untuk VIIRS lebih baik pakai `n_veg`).
- **Untuk model kuartalan (sampel 2000Q4–):** `terra` bersih **s.d. 2021**. Seri `modis` melonjak di 2002Q3 karena
  Aqua mulai beroperasi. 2000Q4 hanya Nov–Des (`days` = 61), dan 2001 hanya Terra.
- **Pergeseran orbit (diuji 2026-10-22, `laut.karhutla`, F079):** median waktu matahari lokal (LST) deteksi siang
  Terra stabil 10,5–10,6 jam pada 2002–2021, lalu 10,37 (2022), 10,04 (2023), 9,77 (2024), 9,32 (2025), dan 8,64
  (2026). Aqua bergeser ke arah sebaliknya: 13,5 jam → 15,65 (2026). S-NPP tetap ±13,5. Regresi bulanan
  log(Terra/S-NPP) pada LST Terra, log S-NPP (pola kebakaran), dan dummy bulan (178 bulan 2012–2026, HAC):
  **0,21 per jam (SE 0,10; p = 0,03)**. Artinya Terra 2026 diperkirakan mendeteksi ±30% lebih sedikit daripada pada
  jam lintasan aslinya (IK 95% kira-kira −3% s.d. −50%). Aqua: 0,03 per jam (p = 0,26), tidak signifikan.
  **Catatan:** rasio mentah Terra/S-NPP 2026 justru tertinggi (0,092), jadi koreksinya bergantung pada kontrol pola
  kebakaran (elastisitas 0,15) dan tumpang tindih dengan tahun sepi 2020–2022/2024–2025. Estimasinya tidak presisi.
  **Implikasi:** untuk sampel lewat 2021, `terra` mentah tidak boleh dipakai begitu saja. Pilihannya (a) koreksi
  exp(−c·ΔLST), atau (b) sambung dengan S-NPP sejak 2012 (orbit stabil) yang dikalibrasi ke Terra 2012–2021.
  Diputuskan saat spesifikasi Fase 3. Untuk deskriptif 2026, pakai VIIRS: S-NPP s.d. 1/11, `n20` sesudahnya.
- **S-NPP purnatugas (2026-11-02 13.00 UTC, permanen; F348).** FIRMS tetap menjawab tanpa error, hanya tanpa baris, jadi
  `laut.firms` sempat mencatat 0 hotspot pada 3–4/11. Hari lengkap terakhir **1/11** (2/11 hanya lintasan siang, baris
  dibuang). `SENSORS["viirs"]["end"]` menghentikan permintaan dan cakupan. NOAA-20 dipilih sebagai penerus, bukan NOAA-21
  (arsip sejak 2023), karena tumpang tindihnya mencakup 8,6 tahun termasuk musim 2019, 2023, dan 2026.
- **Kalibrasi NOAA-20 vs S-NPP (`karhutla.sensor_overlap`, F349):** `n_veg` rasio **1,003** pada 3.077 hari sama, korelasi
  log harian 0,974; tahunan 0,978–1,043; musim Jul–Okt 0,968–1,035. Rasio ini cukup dekat 1 sehingga `n20` dibaca sebagai
  kelanjutan tanpa faktor koreksi, **tetapi kedua seri tidak disambung di file**. Perbandingan dengan 2015 tetap hanya
  punya S-NPP dan berhenti di 1/11 (`karhutla.main`). Bila model butuh satu seri kuartalan, sambungan dibuat di spesifikasi
  Fase 3. Catatan: 2026Q4 `viirs` hanya 32 hari.
- **Hari kosong VIIRS bukan nol (2026-11-05, F350).** VIIRS lebih peka daripada MODIS, jadi hari tanpa deteksi nasional
  saat MODIS melihat api berarti data sensor hilang. 54 hari S-NPP lama (2022: 15; 2024: 20; 2026: 15, termasuk 11–16/7)
  dibuang dari tabel, sehingga `days` kuartalan turun. Hari kedua sensor kosong tetap 0. Nilai pada 24.342 baris lain
  tidak berubah. Efek pada total kecil: 2026 s.d. 1/11 S-NPP 605.787 (290 hari) vs NOAA-20 620.505 (305 hari).
- **Pengaman:** `firms.stale_series` mencetak `[PERINGATAN]` bila sensor aktif tertinggal lebih dari 3 hari.
- **Definisi SiPongi (dicek 2026-10-22, F075/F077):** angka "24 jam terakhir" SiPongi direproduksi oleh FIRMS
  **Terra/Aqua + S-NPP + NOAA-20 (tanpa NOAA-21)**, semua `type`, jendela 24 jam sampai jam akses. Kalteng 7.065 vs
  7.069 (12/10) dan 2.747 vs 2.745 (17/10); nasional 1,04–1,07×. Angka kepercayaan tinggi FIRMS (MODIS ≥ 80, VIIRS `h`)
  1,2–1,3× SiPongi, jadi pemetaan VIIRS SiPongi sedikit berbeda.
- **Pemeriksaan kewajaran:** n_veg MODIS 2026Q3 = 87.201 (2015Q3 = 92.579; 2019Q3 = 57.764). Sambungan SP→NRT
  (1/8/2026) tidak menunjukkan lompatan porsi non-vegetasi. Provinsi teratas Sep–Okt 2026 (VIIRS): Kalimantan Tengah,
  Papua, Sumatera Selatan, Kalimantan Barat, sejalan dengan berita (Kalteng & Sumsel).
- **Batasan:** hotspot ≠ luas terbakar (pembanding resmi: SiPongi KLHK). Tanggal UTC, sementara BMKG/KLHK memakai WIB
  dan sensor/ambang sendiri, jadi angka harian tidak bisa langsung dibandingkan. NRT diganti SP ±2–3 bulan kemudian,
  jadi angka kuartal berjalan masih bisa direvisi kecil.

- **Seri tersambung untuk model (2026-12-24, `skenario_karhutla.seri_hot`, `output/2026-12-24/karhutla_hot.csv`).** Setara S-NPP: Terra s.d. 2011Q4 (dikali rasio S-NPP/Terra per kuartal kalender 2012–2021), S-NPP
  2012Q1–1/11/2026 (hari hilang diisi NOAA-20/1,003), lalu NOAA-20/1,003. `HOT` = 100·log dikurangi median kuartal yang sama 2001–2025. Tidak ditulis ke `data/processed/`.
- **Kontrol El Niño:** `data/raw/noaa_oni.csv` (`laut.sources noaa_oni`), ONI NOAA CPC bulanan menurut bulan tengah musim; kuartal I–IV = JFM, AMJ, JAS, OND.

## Blok fiskal (`data/processed/fiskal_kuartalan.csv`, 2002Q1–2026Q3)

Dibuat `laut.fiskal` (2026-12-23). Pemerintah **pusat**, triliun Rp. Arus per kuartal; stok utang dan kurs di akhir kuartal.

| Kolom | Isi |
|-------|-----|
| `rev`, `tax`, `int`, `bal`, `pb` | pendapatan negara dan hibah; perpajakan (termasuk kepabeanan dan cukai); bunga; saldo; keseimbangan primer = saldo + bunga |
| `mutu` | selisih arus kuartalan terhadap LKPP sebelum patokan: `baik` ≤1%, `sedang` ≤5%, `lemah` >5%, `belum diaudit` |
| `debt`, `debt_fx`, `sumber_utang` | utang total dan valas; sumbernya |
| `eop`, `gdp4`, `rgdp4` | Rp/US$ akhir kuartal; PDB nominal dan riil, jumlah empat kuartal (IMF QNEA) |
| `int_rev`, `int_tax`, `pb_gdp`, `bal_gdp`, `debt_gdp`, `fx_share` | rasio %, arus dijumlahkan empat kuartal |

Di SVAR (`svar.fiscal_levels`): `FIS` = `int_rev`, `FIS_TAX` = `int_tax`, `FIS_Q` = `int`/`rev` kuartalan, log disesuaikan musiman dengan STL.

**Sumber.**
- **Arus 2002Q1–2023Q2:** arsip IMF IFS lewat DBnomics (`idn_fis_*`). **Arus 2023Q3–:** APBN KiTa, ditranskripsi ke `data/raw/fiskal/apbn_kita.csv`
  dengan GUID dan halaman. `laut.fiskal unduh` memeriksa bahwa setiap angka tercetak di halaman itu (38 baris, semua cocok). Lima baris 2026Q3 berasal
  dari ledger (F009, F011, F312). Kuartal IV 2023–2025 = LKPP setahun dikurangi kumulatif September.
- **Patokan:** SEKI IV.1–IV.3 (LKPP). Arus tahun lengkap diskalakan proporsional; saldo = pendapatan − belanja.
- **Utang:** World Bank QPSD 2010Q1–; SSKI Tabel 15 untuk 2021Q1–2024Q4 (SSKI berhenti Desember 2024); 2026Q3 sementara dari F398.
- **Bunga** = keseimbangan primer − saldo bila tidak dicetak (cara F396). Bila dicetak, keduanya harus cocok (toleransi 0,15 T).

**Cacat sumber dan perlakuannya.** `tests/test_fiskal.py` gagal bila cacat bertanda * diperbaiki sumbernya, supaya koreksinya ditinjau ulang.
- IFS **2001 = salinan 2003***, dan 2000 memuat tahun anggaran April–Desember. Keduanya tidak dipakai.
- IFS **kumulatif sejak 2020Q3*** tanpa keterangan. Didiferensikan; jumlah setahun kembali cocok dengan LKPP (≤0,5%).
- IFS **bunga 2005 −17,4%** dan **belanja 2013 −17,5%** terhadap LKPP. Totalnya dipatok, tetapi profil kuartalan dua tahun itu lemah.
- QPSD **2015Q2 = salinan 2014Q2*** (2.507,52). Dipakai 2.864,18 (Bappenas, Laporan Ekonomi TW II 2015).
- QPSD 2024Q3 9.142,47, padahal SSKI dan APBN KiTa 8.473,90. Ini salah satu alasan SSKI dipakai untuk 2021–2024.
- **IMF QGFS ditolak:** sejak 2020 kumulatifnya didiferensikan dengan cara salah (bunga 2022 berjumlah 572 T; LKPP 386 T).

**Validasi.** Utang/PDB 2026Q2 41,25% (resmi 41,26%, F007) dan 2026Q3 40,31% (resmi 40,30%, F398). Pendapatan kumulatif IFS terhadap teks APBN KiTa
untuk 16 kuartal 2018–2023: selisih ≤0,15%, kecuali 2022Q2 (+1,4%) dan 2023Q1 (−0,4%).

**Batasan.** (1) APBN KiTa merevisi angka lama: keseimbangan primer Q1 2025 17,5 T di edisi TW III 2025, 21,9 T di edisi TW I 2026. Pendapatan, saldo, dan
primer selalu diambil dari edisi yang sama. (2) Valuasi valas memakai US$ saja; bagian yen dan euro jatuh ke residu. (3) Belum ada utang kuartalan
sebelum 2010. (4) Profil jatuh tempo dan *refixing* ada di bagian berikut. (5) Angka 2026 belum diaudit.

**Menambah kuartal:** tulis baris di `apbn_kita.csv`, jalankan `laut.sources idn_debt_cg idn_debt_cg_fx`, `laut.fiskal unduh`, lalu `laut.fiskal`. Rincian valas
2026Q3 harus terisi lebih dulu supaya dekomposisi 2026Q4 bisa dihitung.

## Data bagian B: profil utang, proyeksi resmi, batas hukum (`laut.profil_utang`)

Dikumpulkan 2026-12-23 untuk stochastic DSA (desain: `metode-fase3.md` "Bagian B"). Data saja, belum ada simulasi.

| Berkas | Isi |
|--------|-----|
| `data/processed/sbn_seri.csv` | posisi SBN **per seri** di 13 tanggal: akhir 2015–2025, 30 Jun dan 30 Sep 2026 (DJPPR, halaman `posisisbn`) |
| `data/processed/utang_refixing.csv` | porsi mengambang, jatuh tempo ≤1/3/5 tahun, *refixing*, ATM, ATR: SBN dihitung per seri; utang total = indikator resmi; `pinjaman_*` = selisihnya |
| `data/processed/utang_jatuh_tempo.csv` | pokok jatuh tempo per tahun sejak 30 Sep 2026 |
| `data/processed/sulni_pinjaman.csv` | posisi dan pokok terbayar pinjaman luar negeri pemerintah, bulanan 2015– (SULNI Tabel II.6/II.7, juta US$) |
| `data/raw/fiskal/utang_transkripsi.csv` | indikator risiko resmi, SUSPI, LKPK. `pakai` = ya untuk angka terpilih; versi lain tetap disimpan |
| `data/raw/fiskal/proyeksi_resmi.csv` | proyeksi per edisi (`min`–`maks`). `peran`: utama, pembanding, mundur (untuk uji mundur), cadangan (IMF) |
| `data/raw/fiskal/batas_hukum.csv` | kutipan batas 60% dan 3% PDB |
| `data/raw/fiskal/dsa_dokumen.csv` | 42 dokumen dan URL-nya; file di `dsa_dok/` (gitignored, ±580 MB), sha256 di `manifest.json` |

**Cek.** `laut.profil_utang unduh` memeriksa tiap angka menurut kolom `cek`: `baris` (angka satu variabel berurutan di satu baris tabel), `teks`, `ocr`,
`sel` (sel Excel). Kolom `gambar` (46 baris: NK 2026 Tabel 6.2 dan 7.1, KEM-PPKF 2022 Tabel 8, RPJMN Gambar 2.18 dan satu sel Tabel 2.5) dibaca mata dari gambar, dan `exa`
(40 baris IMF; imf.org menolak unduhan) dibaca dari salinan teks. **Keduanya tidak dicek mesin.** Unduhan berhenti bila isi dokumen berubah.

**Menambah tanggal posisi SBN:** baris `sbnYYYYMM` di `dsa_dokumen.csv` (URL dari halaman `posisisbn`), jalankan `unduh`, lalu ubah `POSISI` di `laut.profil_utang` bila tanggal awal
simulasi bergeser. Berkas SULNI baru: ganti juga kode `sulni202612` di modul.

**Definisi resmi** (Nota Keuangan 2016 hlm. PDF 280; NK 2018 hlm. PDF 251–252).
- ***Refixing rate*:** "proporsi utang yang akan jatuh tempo dan/atau mengalami penyesuaian tingkat bunga dalam kurun waktu satu tahun terhadap total utang".
- ***Variable rate* (VR):** porsi utang berbunga mengambang terhadap total utang. Sejak 2020 juga dicetak "di luar SBN SKB dengan BI".
- **ATM:** rata-rata tertimbang jatuh tempo seluruh utang. **ATR** hanya ada di daftar istilah; nilainya tidak pernah ditemukan. Untuk SBN dihitung di sini (8,59 tahun).

**Indikator resmi akhir tahun, pemerintah pusat** (% utang; ATM tahun).

| | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Sem I 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| VR | 13,7 | 12,1 | 10,6 | 10,6 | 9,8 | 14,2 | 16,3 | 18,8 | 19,7 | 20,2 | 19,9 |
| *Refixing* | 20,7 | 17,5 | 19,5 | 19,7 | 16,1 | 21,0 | 22,0 | 25,5 | 27,0 | 27,4 | tidak terbit |
| Jatuh tempo <1 th | 8,4 | 6,5 | 9,9 | 10,6 | 8,1 | 7,8 | 6,4 | 7,5 | 8,3 | 9,7 | 9,3 |
| Valas | 44,6 | 42,6 | 41,3 | 41,0 | 37,9 | 33,5 | 30,0 | 29,2 | 28,3 | 28,7 | 28,3 |
| ATM | 9,4 | 9,1 | 8,7 | 8,4 | 8,5 | 8,5 | 8,6 | 8,3 | 7,9 | 7,9 | 7,8 |

*Refixing* tidak lagi dicetak di Nota Keuangan sejak edisi 2024; 2022–2024 dari *Presentation Book* DJPPR Februari 2025 hlm. 42.

**Profil 30 Sep 2026** (triliun Rp; kurs berkas Rp17.877/US$).

| | 2026Q4 | 2027 | 2028 | 2029 | 2030 | 2031 | >2031 | Jumlah |
|---|---|---|---|---|---|---|---|---|
| SBN rupiah | 204,9 | 784,4 | 702,9 | 626,2 | 507,8 | 556,6 | 3.728,3 | 7.111,1 |
| SBN valas | 0 | 148,8 | 149,3 | 143,0 | 166,6 | 147,6 | 1.096,0 | 1.851,3 |
| Pinjaman LN, jadwal IDS | 46,8 | 164,0 | 172,7 | 174,7 | 173,6 | 169,1 | – | – |
| Pinjaman LN, UU APBN | – | 139,4 | – | – | – | – | – | – |
| Pinjaman DN, UU APBN | – | 13,9 | – | – | – | – | – | – |

- **SBN = 8.962,40 T, sama dengan stok resmi** (F398); 345 seri, jumlahnya sama dengan total tercetak. Per 30 Jun 2026 sama dengan SUSPI (8.966,79).
- **Pinjaman 1.364,53 T (13,2% utang) belum punya jadwal resmi per tahun.** Pengganti: World Bank IDS, yang basisnya *general government*, posisi akhir 2025, dan
  tampaknya memuat pokok atas komitmen yang belum dicairkan (jumlah 2026Q4–2033 sudah US$65,9 mlr dari stok 73,2). Untuk 2025, IDS +1,7% di atas pembayaran nyata
  SULNI, tetapi untuk 2027 sekitar 15% di atas UU APBN dalam US$ (9,17 terhadap 7,96 mlr di Rp17.500). Jadi IDS adalah batas atas. Kolom 2026Q4 = IDS setahun dikurangi US$5,08 mlr
  yang sudah dibayar Jan–Sep.
- **SBN mengambang 810,7 T; jatuh tempo ≤1 tahun 962,0 T; *refixing* 1.539,7 T (17,2% SBN).** ATM 8,73 tahun.
- **SBN SKB (BI) 674,1 T**, kupon = *reverse repo* BI 3 bulan (PTBI 2022 hlm. 8), bukan BI Rate langsung. Dari situ **309,7 T berbeban nol bagi pemerintah**: BI
  mengembalikan kuponnya (terbitan 2020 dan 2 Des 2021). Rp40 T terbitan 2022 juga berbeban nol, tetapi serinya tidak disebut di sumber.
- **Paparan untuk skenario BI Rate +50 bp (Fase 4 b), 30 Sep 2026:** SBN mengambang yang bunganya ditanggung pemerintah **501,0 T** (SKB 364,4; FRS, SBR, ST, dan SWR 136,6),
  atau 461,0 T bila Rp40 T terbitan 2022 dikeluarkan. SBN rupiah berkupon tetap/diskonto yang jatuh tempo ≤1 tahun 580,2 T; ini berganti ke yield pasar, bukan ke BI Rate. SBN
  valas ≤1 tahun 148,8 T dan pinjaman luar negeri mengikuti bunga global. Belum jelas apakah kupon yang dikembalikan BI sudah dikurangkan dari pos bunga APBN.
- **Pinjaman:** *refixing* tersirat 78,8% di akhir 2024 (53,3% di 2015). Bila porsi itu tetap, *refixing* utang total 30 Sep 2026 ≈25,3%; batas tanpa asumsi 14,9–28,1%.
  Ini turunan, bukan angka resmi.

**Utang valas 2026Q3** belum terbit (QPSD dan SUSPI berhenti di 2026Q2). Turunan: SBN valas 1.851,3 + pinjaman luar negeri SULNI US$73,24 mlr = **3.160,7 T (30,6%)**. Cara yang sama
menghasilkan selisih di bawah 1% terhadap angka resmi di 2018Q4–2026Q2. Dipakai di `fiskal.DEBT_NEW` sejak 2026-12-23 (keputusan pengguna) dengan label
"sementara (valas turunan)", sampai QPSD terbit.

**Proyeksi resmi.** Jalur utama: UU 26/2026 (2027) dan KEM-PPKF 2027 Pemutakhiran (2027–2029, hlm. PDF 95–96). **Tidak ada jalur resmi untuk 2030–2031.**

| | 2027 | 2028 | 2029 |
|---|---|---|---|
| PDB riil (%) | 5,8–6,5 (UU: 6,0) | 5,9–7,5 | 6,0–8,0 |
| Inflasi (%) | 1,5–3,5 (UU: 2,5) | 1,5–3,5 | 1,5–3,5 |
| Rp/US$ | 16.800–17.500 (UU: 17.500) | 16.800–17.500 | 16.800–17.500 |
| SBN 10 th (%) | 6,5–7,3 (UU: 6,9) | 5,9–6,9 | 5,9–6,9 |
| Pendapatan (% PDB) | 12,01–12,40 | 12,26–13,27 | 12,62–14,18 |
| Primer (% PDB) | −0,14 s.d. 0,45 | −0,10 s.d. 0,41 | −0,09 s.d. 0,38 |
| Saldo (% PDB) | −2,40 s.d. −1,80 | −2,36 s.d. −1,78 | −2,33 s.d. −1,76 |
| Utang (% PDB) | 40,31–40,64 | 39,90–40,36 | 39,43–40,11 |

- **Bunga 2027 menurut UU: Rp650,31 T** = primer −20,85 dikurangi saldo −671,16 (cara F396), 18,9% pendapatan, 2,33% PDB. Sama dengan RAPBN. KEM-PPKF tidak mencetak bunga;
  primer − saldo menyiratkan 2,14–2,26% PDB. Deflator PDB juga tidak dicetak, hanya inflasi IHK.
- **Asumsi kurs dan yield sudah di bawah pasar** per 23 Des 2026 (F399: yield +122 bp, kurs +5,4% terhadap asumsi UU).
- **Pembanding:** NK 2026 (makro s.d. 2029; kerangka fiskal tidak ditemukan tercetak), NK 2025 (makro dan fiskal s.d. 2029), RPJMN 2025–2029 (sasaran PDB 7,5/7,7/8,0%). Bila berbeda dipakai
  KEM-PPKF Pemutakhiran, karena paling baru dan konsisten dengan UU. Sasaran RPJMN adalah target, bukan proyeksi.
- **Cadangan sampai 2031:** IMF Country Report 26/10 (staf, 16 Des 2025), basis *general government*. Keputusan pengguna 2026-12-23: pembanding saja; titik tengah 2030–2031 = nilai 2029.
- **Belum ditemukan:** Buku II Nota Keuangan 2027 (situs DJA hanya memuat Buku I dan III) dan lampiran Perpres 115/2026.

**Uji mundur 2015Q4–2023Q4: tersedia untuk 9 titik awal**, tahun Y+1 dan Y+2, dari dokumen yang terbit di tahun Y. Makro dan postur dari Nota Keuangan 2016–2024; kerangka fiskal dari NK
2016–2019 dan KEM-PPKF 2020–2024 (NK 2020–2024 hanya grafik tanpa angka). Yield SBN 10 tahun baru ada sejak edisi 2021; sebelumnya SPN 3 bulan.

**Batas hukum.**
- **UU 17/2003, Penjelasan Pasal 12 ayat (3)** (hlm. 34): defisit ≤3% PDB dan pinjaman ≤60% PDB, untuk **APBN (pusat)**. Pasal 17 ayat (3): batas serupa untuk APBD
  terhadap PDRB daerah itu sendiri.
- **PP 23/2003 Pasal 4** (hlm. 3–4): batas 3% dan 60% PDB berlaku untuk **kumulatif pusat + daerah**, neto pinjaman antarpemerintah.
- **Pengecualian COVID (UU 2/2020 Pasal 2):** defisit boleh >3% sampai akhir TA 2022, kembali ≤3% sejak TA 2023. Batas pinjaman 60% tetap berlaku (Penjelasan, hlm. PDF 42).
  Sepanjang terkait COVID, Pasal 12 ayat (3) UU 17/2003 dan penjelasannya dinyatakan tidak berlaku (Pasal 28).

**Pusat → *general government*.** Bunga/pendapatan LKPK (setelah eliminasi): 13,2% (2022), 14,0% (2023), **15,0% (2024)**; pusat 14,7%, 15,8%, 17,1%. Faktor 0,90, 0,89, 0,88, menurun tiap
tahun. LKPK 2025 belum bisa diunduh. Utang: GG = 1,007 × pusat (SUSPI 2026Q2). S&P bisa memakai definisi pendapatan sendiri.

**Perbedaan antar-sumber resmi.**
- *Refixing* 2017: 19,5 (NK 2019, 2021, 2022) dan 19,2 (NK 2020, *Presentation Book*). Dipakai 19,5: edisi Nota Keuangan terbaru dan terbanyak.
- 2015–2017: porsi valas resmi 0,8–1,0 pp di atas `debt_fx`/`debt` dari QPSD. Sejak 2019 keduanya cocok (≤0,1 pp).
- LKPK 2024 hlm. 16: kolom 2023 baris bunga salah cetak (526,6 T = belanja modal); hlm. 48 benar (439,8 T).
- Berkas SBN 2018 dan 2024 bertanggal 12 dan 24 Desember, bukan akhir tahun.

## Belum tersedia
- **PDB pengeluaran ADHK 2000, triwulanan 2000–2014** (uji vintage RGNESA, Fase 2): BPS tabel dinamis 1634
  `bps.go.id/id/statistics-table/2/MTYzNCMy/` ("[Seri 2000] 2. PDB Triwulanan Atas Dasar Harga Konstan Menurut
  Pengeluaran"; ADHB = tabel 1624). Halaman hanya menyajikan 2014 tanpa interaksi. Pilihan: kunci WebAPI BPS
  (`webapi.bps.go.id`, gratis, `var/1634/th/100:111`) atau unduhan manual per tahun ke `data/raw/bps_seri2000/`.
  Salinan data.go.id (paket `seri-2000-2-pdb-triwulanan-...`) menunjuk ke IP privat dan tidak bisa diunduh.
- Blok krisis (Fase 3): IHSG, yield SBN 10 th (arsip harian PHEI baru mulai 2026-10-19), dan CDS 5 th. Beban bunga APBN
  tersedia sejak 2026-12-23 ("Blok fiskal"). Kepemilikan SBN harian sudah tersedia (lihat di atas). Lihat `docs/metode-fase3.md` untuk sumber dan metode.
- **Yield SBN 10 th 2003Q2–2007Q1** (premi Indonesia untuk awal sampel SVAR). Sejak 2026-11-01, 2007-03 s.d. terbaru
  tersedia dari DJPPR (`laut.sbn_benchmark`), jadi kanal premi diuji di 2007Q4–2026Q2 (n = 75; data 2007Q2 + 2 lag). Sudah dicek dan tidak
  memadai: ADB AsianBondsOnline (portal hanya spread 2y–10y dan volatilitas, 2006–), BI SSKI Tabel 15 (akhir bulan
  2021–2024 saja), siaran pers mingguan BI (dihentikan Maret 2026). CDS 5 th: belum ada riwayat gratis.
