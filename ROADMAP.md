# Roadmap & Checklist Laut-Bercerita
*Dibuat 2026-10-21, diperbarui 2026-12-23 (kalender dan status setelah jeda 10/11–22/12). Centang item di sini saat selesai; log harian tetap di `PROGRESS.md`. Tanggal bertanda "≈" adalah
perkiraan pola rilis biasa, belum dicek ke kalender resmi.*

## Roadmap

| Fase | Isi | Status | Prasyarat | Usulan target |
|------|-----|--------|-----------|---------------|
| 0 Fondasi | Spesifikasi disertasi, struktur repo, `.venv` | ✅ selesai 19–21 Okt | — | — |
| 1 Pipeline data | 10 seri Bab 4 s.d. 2026Q2, input Bab 5, arsip harian (pasar, DJPPR, GDELT, hotspot FIRMS) | ✅ selesai; arsip harian terus berjalan. Hotspot FIRMS 2000-11 s.d. kemarin ditambahkan 22 Okt | — | — |
| 2 Replikasi Bab 4 | `svar.py` vs Lampiran 4.1, dua varian PDB dunia, suite identifikasi | ✅ selesai 23 Okt: varian rupiah 91% koefisien dalam 2 SE (toleransi ≥85%), IRF + pita bootstrap, 5 identifikasi, dummy COMM terpecahkan, sampel 2026 dengan baseline Hamilton + `IRATE_ADJ`. Sisa: uji vintage absorpsi (menunggu data BPS, G) | — | akhir Okt 2026 |
| 3 Ekstensi krisis | Sampel s.d. 2026, uji break, blok keuangan/fiskal/lingkungan, event study MSCI | ▶ **berjalan.** Jembatan ✅ (23 Okt): baseline `baseline_2026()` = PDB dunia volume + filter Hamilton + `IRATE_ADJ`, sampel 2003Q2–2026Q2. Uji break ✅ (24 Okt): tidak ada patahan kebijakan 2005Q3/2016Q3/2026Q1; rezim inflasi ±2015. Gap COVID ✅ (25 Okt): gema Hamilton hilang, baseline kini dengan `trend_gap` 2020Q1–Q4. Persamaan inflasi ✅ (26 Okt): pergeseran level 2015Q4 (tanggal QLR) masuk baseline; sasaran BI hanya menjelaskan sebagian. Premi risiko global ✅ (27 Okt): VIX tidak menjelaskan depresiasi riil 2024–26; baseline tetap. Kanal energi ✅ (28 Okt): baseline tetap. Event study MSCI tahap 1 ✅ (28 Okt), tahap 2 rupiah ✅ (29 Okt). Kanal premi Indonesia (spread SUN−UST) ✅ (2 Nov): aturan a priori gagal, baseline tetap. Kanal premi ekuitas ✅ (23 Des): aturan a priori gagal, baseline tetap. Langkah berikut: instrumen eksternal/arus portofolio (blok keuangan) atau blok fiskal. Data blok lingkungan siap | replikasi cocok ✅ (23 Okt) | Nov–Des 2026 |
| 4 Skenario | MSCI Standalone, BI Rate +50 bp, depresiasi, karhutla + pita ketidakpastian | ✅ (b) dan (c) 23 Des; (a) versi sebelum keputusan MSCI dan (d) 24 Des. Sisa: ulangi (a) dengan CAR keputusan MSCI | baseline 2026 + blok krisis | Jan–Feb 2027 |
| 5 Aplikasi | Dashboard IRF, skenario, indikator ledger | menunggu Fase 4 (dashboard indikator bisa lebih awal) | arsip harian; hasil Fase 4 | Mar 2027 |
| 6 Paper | Draf LaTeX (EN), penulis tunggal | ▶ draf Data, Methodology, Robustness 23 Des dan Results §4.1 (karhutla) 24 Des (`paper/`); sisanya menunggu Fase 3–4 | hasil Fase 3–4; keputusan MSCI | draf lengkap ±**30 Jun 2027** (kecuali bagian keputusan); **kirim ≥ Agu 2027** |

Target bersifat usulan. Patokannya kalender MSCI (F005): konsultasi berakhir 30 Apr 2027 dan keputusan paling lambat
30 Jun 2027. **Keputusan pengguna 2026-10-30:** paper baru dikirim setelah keputusan final dan jendela event study
[0,+20] (±akhir Juli 2027), supaya tidak mengirim versi setengah jadi. Saat itu pengguna sudah mahasiswa S1 tahun
pertama. Venue: `research/kompetisi-venue.md` (tabel "Target paper penuh").

```
Fase 2 svar.py ✅ ─► jembatan ✅ (Hamilton + IRATE_ADJ) ─► sampel 2026 + uji break ─► blok keuangan/fiskal/lingkungan ─► Fase 4 skenario ─► Fase 6 paper
                                                                                             ▲                               │
Event study MSCI (paralel, data harian sudah ada) ───────────────────────────────────────────┤                               └─► Fase 5 dashboard
Hotspot FIRMS kuartalan (seri `terra`, siap 22/10) ──────────────────────────────────────────┘
```

## Checklist

### A. Rutin setiap hari kerja
- [ ] Tinjauan berita (`/ecc:deep-research`) → `research/YYYY-MM-DD-tinjauan-berita.md`
- [ ] Pindai kompetisi & venue paper (tenggat ≤30 hari + 1–2 pencarian baru) → `research/kompetisi-venue.md`
- [ ] `laut.markets`: otomatis lewat `laut-markets.timer` (Sen–Jum 20.00, cadangan Sel–Sab 07.00 WIB; peringatan desktop bila
      percobaan habis). Slot yang terlewat saat laptop tidur menyusul saat bangun. Cek hasilnya tiap sesi: bila laptop baru bangun
      setelah halaman PHEI berganti, valuasi hari itu hilang permanen tanpa peringatan.
- [ ] `laut.gdelt` (kapan saja; hari yang terlewat bisa di-backfill)
- [ ] `laut.firms` (kapan saja; hari yang terlewat bisa di-backfill, NRT 2 hari terakhir selalu diperbarui)
- [ ] Ledger fakta + entri `PROGRESS.md`

*Status 2/11 (Senin malam):* tinjauan (`2026-11-02-tinjauan-berita.md`; inflasi Okt, neraca dagang Sep, PMI,
IHSG tanpa HSC, tanggal MSCI Index Review 11/11), `laut.markets` ✅ (PHEI 2/11), `laut.djppr` (tanpa data baru, s.d.
29/10), `laut.gdelt` ✅ (1/11), `laut.firms` ✅ (NRT s.d. 1/11), `laut.sbn_benchmark` (tanpa data baru, s.d. 23/10),
ledger F286–F300, kompetisi/venue ✅. Hari kerja berikut: Selasa 3/11 (hasil lelang SBSN, pemilu sela AS).

*Status 3/11 (Selasa pagi, tugas terjadwal saja):* `laut.djppr` ✅ (s.d. 30/10), `laut.gdelt` ✅ (s.d. 1/11 UTC),
`laut.firms` ✅ (NRT s.d. 1/11), `laut.sbn_benchmark` (tanpa data baru), `laut.markets` (hanya 2/11; **jalankan lagi
sore/malam** untuk PHEI dan JISDOR 3/11), ledger F301–F303. **Belum:** tinjauan berita penuh 3/11, kompetisi/venue,
hasil lelang SBSN (sore), pemilu sela AS (hasil Rabu pagi WIB).

*Status 3/11 (diselesaikan Rabu pagi 4/11):* tinjauan berita 3/11 ✅ (IHSG −3,78% ke 4.904,29; lelang SBSN Rp16,65 T;
KSSK), `laut.markets` ✅ (PHEI 3/11 diselamatkan 06.45 WIB; JISDOR 18.148; bar Yahoo ^JKSE 3/11 belum ada),
`laut.djppr` ✅ (s.d. 2/11; **riwayat Oktober dipulihkan**, file Oktober hilang dari daftar DJPPR), `laut.sbn_benchmark` ✅
(s.d. 30/10; **parser titik desimal diperbaiki**), `laut.gdelt` ✅ (2/11), `laut.firms` ✅ (NRT s.d. 2/11), ledger
F304–F322, kompetisi/venue ✅, **desain a priori kanal premi ekuitas** ✅. Belum: hasil pemilu sela AS.

*Status 8/11 (diselesaikan Senin pagi 9/11; 6–7/11 terlewat):* tinjauan `2026-11-08-tinjauan-berita.md` (statistik mingguan
BEI, cadangan devisa Okt US$146,8 mlr, sukuk global US$3 mlr, lelang SUN 10/11, kasus penyadapan, NFP AS, rontoknya saham
teknologi Asia 6/11), `laut.markets` ✅ (timer 6/11 20.00: PHEI 6/11; akhir pekan tidak ada valuasi hilang), `laut.djppr` ✅
(s.d. 4/11), `laut.sbn_benchmark` (tanpa data baru, s.d. 30/10), `laut.gdelt` ✅ (s.d. 7/11), `laut.firms` ✅ (s.d. 7/11),
ledger F353–F376, kompetisi/venue ✅, **data kanal premi ekuitas** ✅ (`laut.equity`, `EQ_REL`).

*Status 23/12 (10/11–22/12 dikejar sekaligus):* tinjauan `2026-12-23-tinjauan-berita.md`, `laut.markets` ✅ (timer; valuasi PHEI hilang
hanya 25/11), `laut.djppr` ✅ (s.d. 21/12), `laut.sbn_benchmark` ✅ (s.d. 18/12), `laut.gdelt` ✅ dan `laut.firms` ✅ (45 hari, s.d. 22/12),
`laut.equity` ✅ (Nov), `laut.event` ✅, ledger F377–F425, kompetisi/venue ✅ (HIEEC 5/1 dan AEDC 15/1 dilewati, keputusan 24/12).

### B. Rutin berkala
- [ ] `laut.djppr`: cek tiap beberapa hari. Rilis PDF tidak terjadwal (terakhir data s.d. 22/12, dicek 23/12). Setiap
      awal bulan cek apakah file bulan lalu masih terdaftar (`[CATATAN]` di keluaran = tanggal diambil dari arsip).
- [ ] `laut.sbn_benchmark`: mingguan, setelah DJPPR memperbarui kuotasi benchmark (hari kerja pertama; terakhir data
      s.d. 18/12, dicek 23/12). Idempoten; file tahun berjalan selalu diunduh ulang.
- [ ] Rilis bulanan masuk ledger: inflasi BPS (hari kerja pertama), cadangan devisa BI (awal bulan), RDG BI,
      APBN KiTa (edisi Sep dirilis 9 Okt).
- [ ] Rilis kuartalan: PDB BPS, NPI & ULN BI, lalu `laut.sources` + `laut.build` saat IMF/OECD/BIS memperbarui seri.

### C. Bisa dikerjakan sekarang (tanpa prasyarat)
**Fase 2 inti**
- [x] `src/laut/svar.py`: OLS per persamaan dengan restriksi Tabel 4.1/4.2, konstanta, dan dummy per persamaan,
      sampel 2000Q4–2011Q3
- [x] Bandingkan 123 koefisien dengan `docs/target-replikasi/`, lalu tetapkan toleransi setelah run pertama.
      Selesai 2026-10-23: toleransi ≥85% slope dalam 2 SE + FEDFUNDS < 0,1 SE; varian rupiah 91% (volume 71%)
- [x] IRF & HD: pangsa kontribusi, ditambah korelasi agar sebanding dengan 0,735/0,584/0,313. Selesai 2026-10-23,
      termasuk pita bootstrap residu 68%/90% (`svar_irf.png`)

**Fase 2 sisa (tidak menghalangi Fase 3)**
- [x] Dummy COMM 2008Q4 bertanda terbalik (disertasi +15,53, kita −37,89). **Selesai 2026-10-23 malam:** output RATS
      mustahil untuk impuls (SE 7,65 < SEE 8,96), jadi DUMCOMM meliputi ≥2 kuartal; 27 varian indeks IMF semuanya
      negatif; jendela terdekat 2008Q1–Q2 (+14,9, t 2,7). Proksi `DUMCOMM_RATS`, tabel `svar_dumcomm.csv`
- [ ] Tabel 4.6 dengan restriksi lag Tabel 4.2 (FIML penuh), bila diperlukan untuk paper. Model-A ML sudah ada

**Data**
- [x] Kurs IDR per mata uang mitra (BIS `WS_XRU`) untuk varian rupiah WRGDPSA. Selesai 2026-10-23 (`WRGDPSA_IDR`)
- [ ] PDB pengeluaran tahun dasar 2000 (2000–2011) untuk menguji dugaan vintage di persamaan RGNESA
      (semua koefisien yang melibatkan absorpsi berbeda dari Lampiran 4.1). **Sumber ditemukan 23/10:** BPS tabel
      dinamis 1634 (Seri 2000, ADHK, triwulanan 2000–2014), tetapi hanya bisa diambil dengan kunci WebAPI BPS atau
      unduhan manual (G). Setelah ada: bangun RGNESA vintage 2000 dan bandingkan persamaan RGNESA/IRATE/CPIPI
- [x] Backfill riwayat JISDOR (ekspor "Unduh" BI, postback ASP.NET). Selesai 2026-10-29: `laut.markets
      jisdor-history`, 3.255 hari sejak 20/5/2013 (F247)
- [ ] Backfill yield SBN harian dari DJPPR *Daftar Kuotasi Harga SUN Seri Benchmark Harian* (xlsx, FR0109/FR0108/
      FR0106/FR0107 sejak 2/1/2026; ditemukan 24/10). Level berbeda dari IGSYC PHEI, jadi simpan sebagai seri terpisah
- [ ] Kalender jatuh tempo/penerbitan SBN (DJPPR) untuk memisahkan arus asing dari redemption. ~~Cek FR0069 (15/4/2019) dan
      FR0061 (15/5/2022)~~ **selesai 2026-12-23, keduanya cocok** (F459, `docs/data.md`); jatuh tempo per seri ada di `sbn_seri.csv`.
      Sisa: asing −Rp7,86 T sejak 15/10 (F089); apakah SBSN −2,34 T
      pada 20/10 adalah jatuh tempo? Pencarian 23/10: tidak ada SPN-S yang jatuh tempo 20/10 (SPNS12102026 jatuh tempo
      12/10), jadi penjelasan jatuh tempo melemah. Perlu kalender resmi DJPPR
- [x] Seri suku bunga konsisten 2000–2026 untuk menggantikan sambungan SBI → BI rate → BI-7DRR (patahan level
      ±125 bp Agu 2016). **Selesai 2026-10-23:** `IRATE_ADJ` (setara BI-7DRR, −1,25 pp s.d. Jul 2016). Seri OECD
      "interbank" ternyata sambungan yang sama s.d. 2016 (PUAB baru sejak 2017), jadi diarsip hanya untuk selisih stance
- [ ] DPK/aset bank (SPI OJK) untuk variabel kelebihan likuiditas Bab 5

**Fase 3 yang tidak butuh SVAR**
- [~] Event study pengumuman MSCI harian (opsi #1, prioritas pertama di `docs/metode-fase3.md`). **Tahap 1 selesai
      2026-10-28** (`laut.event`): CAR EIDO/IHSG untuk 4 pengumuman 2026, plasebo 4 ETF peer, SBN non-residen.
      Peristiwa Okt 2025 dan May Index Review ditambahkan 2026-10-28. **Tahap 2 rupiah selesai 2026-10-29** (JISDOR
      2013– vs keranjang FX Asia H.10, plasebo leave-one-out). BI-Rate Mei–Juni terverifikasi 2026-10-30 (F256: +50 bp
      20/5, +25 bp 9/6 di luar jadwal, +25 bp 18/6). Peristiwa Nov 2026 dan jendela [0,+20]
      Oktober selesai 2026-12-23 (F424). Sisa: yield SBN (PHEI baru sejak 20/10/2026), arus asing harian BEI,
      verifikasi regulasi ekspor Mei 2026, demo 20/10 & 28/10
      sebagai peristiwa risiko politik (tumpang tindih FOMC/MSCI; lihat `research/2026-10-30-tinjauan-berita-pagi.md`)
- [x] Kontinuitas seri hotspot `terra`: uji efek pergeseran orbit Terra/Aqua. Selesai 2026-10-22 (`laut.karhutla`,
      F079): Terra bergeser 10,5 → 8,6 jam LST, efek ±−30% pada 2026, jadi `terra` bersih hanya s.d. 2021
- [x] Deskriptif karhutla 2026 vs 2015/2019. Selesai 2026-10-22: `output/2026-10-22/karhutla_*` (4 gambar EN untuk
      paper, 6 tabel CSV untuk dashboard), F078 & F080

**Bacaan**
- [ ] Catão & Pagan (2011): konstruksi ζ, instrumen IV
- [ ] Dungey & Pagan (2000, 2009)
- [x] Definisi gap kredit Bab 5: kedua bacaan diuji 2026-12-23, selisihnya satu koefisien dari 47. (B) kredit/PDB − HP disarankan untuk ekstensi; menunggu persetujuan
- [ ] Cek bibliografi 6 rujukan di `research/2026-10-20-atribusi-eksternal.md` §6

**Verifikasi ledger**
- [x] F071 lewat FIRMS. Selesai 2026-10-22: direproduksi persis (157 → 936, hari WIB 17 → 18/10) dengan himpunan
      satelit SiPongi (Terra/Aqua + S-NPP + NOAA-20), lihat F077
- [ ] F072 (luas karhutla 6 provinsi, status `?`) lewat SiPongi/BNPB. FIRMS tidak bisa memverifikasi luas terbakar.
- [ ] Definisi hotspot siaran pers Kemenhut (F107: 808 per 21.00 WIB tidak bisa direproduksi dari FIRMS, padahal
      Sumsel/Kalbar/Jambi 20/10 cocok persis). Dugaan: deduplikasi lintas satelit
- [ ] ~~F102 (GWM ±Rp190 T)~~ selesai 2026-10-25 (F146: Rp190 T kotor dari Gubernur BI, ±Rp90 T bersih setelah KLM);
      F105 (survei kepuasan), F106 (ISPA Kemenkes ±175.000): cari sumber primer
- [ ] ~~Yield dimenangkan lelang SBSN 20/10 (F066)~~ sebagian 2026-10-22: PBS034/PBS038 (F088), seri lain belum;
      ~~CDS 5 th pasca-15/10~~ selesai 2026-10-22 (F087); ~~angka "28,8%" HSC dari Kontan~~ selesai 2026-10-25 (F157:
      kapitalisasi penuh ±28%, sedangkan 18% = bobot free float di IHSG)
- [ ] Outstanding SRBI resmi: puncak Rp1.070 T (F129) vs Rp1.096 T Juli (F146, Reuters)
- [ ] Hotspot Kemenhut ~~Papua–Maluku 24/10~~ selesai 2026-10-25 (F153: artefak jendela BMKG, bukan lonjakan)

### D. Setelah replikasi Fase 2 cocok
- [x] Dua varian WRGDPSA (rupiah vs volume) → IRF/HD. Selesai 2026-10-23: "shock PDB dunia" disertasi = shock
      depresiasi rupiah (varian volume membalik tanda REER/inflasi/PDB). P1 harus diuji ulang di sampel 2026 setelah
      masalah de-tren diperbaiki (lihat `metode-fase3.md`)
- [x] Suite identifikasi: rekursif; Tabel 4.4/4.5; Tabel 4.6 (non-rekursif, model-A ML). Selesai 2026-10-23
- [x] Perpanjang sampel ke 2026Q2 dengan WRGDPSA volume sebagai baseline. **Selesai 2026-10-23:** `baseline_2026()`
- [x] **Jembatan ke Fase 3:** 4 de-tren × 2 seri suku bunga (`bridge_runs`, `svar_jembatan.csv`), HD basis 2023Q4.
      "97% eksternal" terkonfirmasi artefak tren linear (non-linear 0,38–0,56). Patahan Agu 2016 membalik IRATE→REER.
      Baseline: Hamilton + `IRATE_ADJ` (satu-satunya dengan 4 tanda transmisi moneter sesuai teori; REER sig. 90%)
- [x] Uji ulang P1 dengan WRGDP volume di sampel 2026. **Selesai 2026-10-23:** eksternal penting tetapi tidak dominan
      (pangsa 0,38–0,56; korelasi PDB←PDB dunia 0,48–0,61)
- [x] **Baru:** tambah variabel premi risiko global (VIX/DXY/EMBI) sebelum menafsirkan HD kurs 2024–2026: shock REER
      sendiri (−7,2 dari galat −7,3) tidak bisa dipilah domestik vs global di model sekarang. **Selesai 2026-10-27**
      (`with_risk`, `risk_runs`, `svar_premi_risiko*.csv`): VIX (BAA10Y pembanding; DXY/EMBI tidak gratis) pertama di
      blok luar negeri. Risk-off → REER −0,84% di h = 1 (68%), menjelaskan ±½ depresiasi riil 2008Q4, tetapi **hanya
      −0,2 dari galat −9,0 di 2024Q1–2026Q2** → depresiasi riil 2024–26 bukan premi risiko global versi VIX. Baseline
      tidak diubah. VIX di semua persamaan domestik membuat IRATE→REER positif di 3 de-tren (Hamilton +1,01, 90% sig.)
- [x] Uji stabilitas/break: 2005Q3, 2016Q3, 2020, 2026. **Selesai 2026-10-24** (`stability_tests`,
      `svar_stabilitas*.csv`): Chow penuh + prediktif (Salkever) per persamaan, LR sistem per blok (eksternal =
      plasebo), OLS-CUSUM; 3 de-tren × sampel penuh/pra-COVID. Tidak ada patahan kebijakan di 2005Q3, 2016Q3
      (pra-COVID bersih; `IRATE_ADJ` stabil, seri sambungan menolak), dan 2026Q1. Temuan: gema COVID filter Hamilton
      (PDB 2022Q2 z = 5,2), rezim inflasi ±2015 (CUSUM), persamaan PDB tidak stabil di semua tanggal, FFR (ZLB).
      Sisa: 2026Q3 (Gubernur BI 2/9, F067; Menkeu 14/9, F111; MSCI Okt) setelah data 2026Q3 tersedia.
- [x] Penanganan COVID di baseline. **Selesai 2026-10-25** (`detrend(gap=...)`, `COVID_GAP` 2020Q1–Q4 a priori,
      `covid_runs`, `svar_covid.csv`): kuartal gap keluar dari regresi tren dan diinterpolasi sebagai lag Hamilton.
      Gema hilang (PDB 2022Q2 z 5,17 → 1,33); penolakan 2020Q1 ternyata artefak (domestik p 0,002 → 0,47); 2016Q3
      domestik ikut bersih (0,030 → 0,32); 4 tanda moneter tetap (REER +0,86, 90% nyaris). Kepekaan 2 jendela lain
      sama. Dummy impuls D_2020Q2–Q3 = batas Lenza–Primiceri, jadi skala volatilitas tidak diperlukan
- [x] Persamaan inflasi, rezim ±2015 (residu rata-rata +0,89 → −0,99 pp). **Selesai 2026-10-26** (`inflation_runs`,
      `svar_inflasi.csv`; seri `CPI_TARGET` dari tabel BI/PMK lewat `laut.sources`): QLR menempatkan pergeseran level di
      2015Q4 (sup-F 14,9–18,0 > 1%) di 3 de-tren. Sasaran BI signifikan sendirian (efek jangka panjang 0,58–0,92, = 1
      tidak ditolak) tetapi kalah AIC/BIC dan tidak signifikan bila level ikut masuk; di Hamilton sisa QLR 10,1 (5%).
      Baseline = `extended_spec` + `S_2015Q4` di CPIPI. CUSUM CPIPI bersih (0,93), REER p05 +0,007 → +0,057
- [ ] **Baru:** sisa QLR CPIPI di HP 7,2 (marginal di 10%, pergeseran sejak 2008Q4; Hamilton 3,6, tren patah 6,5).
      Periksa bila HP dipakai untuk kekokohan (kandidat: episode harga BBM 2008, naik Mei lalu turun Des 2008–Jan 2009)
- [ ] **Baru:** persamaan PDB (k = 26, n = 93) tidak stabil di semua tanggal, jadi uji versi parsimoni (restriksi
      eksklusi Tabel 4.4/4.5) atau BVAR Minnesota
- [x] Bab 5: replikasi structured VAR (IV) sampel asli. Selesai 2026-12-23 (`laut.bab5`): data disertasi hasil digitasi Gbr 5.2 cocok 94%, data kita 60–62%
      (toleransi 85% tidak terpenuhi). Penyebab utama: gap BN output dan absorpsi
- [ ] Bab 5: IRF (Gbr 5.3–5.4), lalu varian 2026 dengan kelebihan likuiditas dan sensitivitas output gap. Putuskan dulu ukuran output gap: gap BN kita
      hampir tidak bergerak (SD 0,0017)
      (BN, HP, Hamilton, fungsi produksi)

### E. Setelah baseline 2026 (Fase 3 → 4)
- [ ] Uji ulang alasan pengecualian variabel harga aset (variabel ke-11 D&P) → blok keuangan (IHSG/arus portofolio).
      Pakai BVAR prior Minnesota bila variabel bertambah.
- [ ] Validasi ζ dengan CDS, EMBI, dan spread SBN−UST 10 th. Sejak 2026-10-28 juga kandidat utama untuk shock REER
      sendiri 2024–2026 (VIX ±3%, energi 13–44% galat; `metode-fase3.md`)
  - [x] Tahap data 1 (2026-10-30): `sources.idn_bond10y` (OECD STES, **2012-01–2024-12 saja**; FRED
        `IRLTLT01IDM156N` sudah 404) + `us_gs10` (FRED GS10); `oecd()` kini menerima agency/versi; test parser.
  - [x] Tahap data 2 (2026-11-01): `laut.sbn_benchmark`, kuotasi harian SUN benchmark DJPPR **2007-03-20 s.d.
        terbaru** (cek harga→yield; OECD ternyata posisi akhir bulan). Irisan sampel 2007Q2–2026Q2 (n = 77).
        AsianBondsOnline/SSKI tidak memadai. **Desain a priori ditulis** (`metode-fase3.md`, blok 2026-11-01)
  - [x] Estimasi kanal premi sesuai desain a priori. Selesai 2026-11-02 (`svar.with_premium`, `premium_runs`; sampel
        2007Q4–2026Q2, n = 75): **aturan a priori gagal** (spread nominal 2–9% galat REER di 3 de-tren); baseline tetap.
        Varian riil lolos hanya di Hamilton (kepekaan). Spread nominal memuat sikap BI (IRATE→s +0,2 pp) dan di Hamilton
        membalik IRATE→REER serta membuat sistem eksplosif (modulus 1,015)
  - [ ] (Usulan, perlu desain a priori baru) premi yang lebih bersih dari sikap BI, mis. spread 10 th − 1 th atau residu
        terhadap ekspektasi BI-rate; premi ekuitas (AR EIDO) sebagai instrumen (metode #2)
- [x] **Kanal premi ekuitas** (keputusan pengguna 2/11): q = 100·log IHSG − rata-rata 100·log (KOSPI, TAIEX, KLCI,
      Sensex), mata uang lokal, kuartalan, urutan … IRATE → q → REER, sampel 2003Q2–2026Q2
      (akhir 2026Q2 ditegaskan pengguna 2026-12-23, walau `BRIDGE_END` = 2026Q3).
  - [x] Desain a priori ditulis (`metode-fase3.md`, blok 2026-11-04): aturan keputusan ≥ ¼ galat HD REER 2024Q1–2026Q2
        di 3 de-tren, varian eksplosif = tidak lolos, kepekaan tanpa KOSPI/TAIEX dan urutan q terakhir
  - [x] Data: fetcher bulanan Yahoo (`interval=1mo`) + cek terhadap arsip harian; kolom `EQ_REL` di `ch4_levels`.
        Selesai 2026-11-09 (`laut.equity`; `EQ_REL`, `EQ_REL_XT` 2000Q1–2026Q3; cek 61 bulan, selisih 0)
  - [x] Estimasi `svar.equity_runs` sesuai desain; laporkan semua varian. Selesai 2026-12-23: **aturan a priori gagal** (≥ ¼ galat
        di 3 de-tren, tetapi tren patah eksplosif, modulus 1,029) dan **bergantung urutan** (q terakhir: < ¼ di 3/3).
        Kontribusi q hampir seluruhnya dari 2026Q2. Baseline tetap
  - [x] AR EIDO di tanggal MSCI sebagai instrumen (metode #2). Desain disetujui dan diestimasi 2026-12-23 (`laut.svar lambda`):
        λ saham → rupiah 0,016 [−0,035; 0,067], **kanal tidak konklusif**, tidak kokoh terhadap 16/10. Baseline tetap; selang λ
        dipakai untuk skenario MSCI Fase 4
  - [ ] Ulangi `laut.svar lambda` dengan peristiwa MSCI 2027 (review Februari dan Mei, keputusan ≤30/6), aturan tidak diubah
  - [x] Koreksi keterangan waktu JISDOR di `laut.event` dan `metode-fase3.md` tahap 2. Selesai 2026-12-23 (F458, halaman BI)
  - [ ] 2003Q2–2007Q1 (sebelum seri DJPPR mulai): belum ada sumber; CDS 5 th tanpa riwayat gratis
- [x] Kanal energi: COMM dipecah minyak/non-BBM (+ batu bara). Selesai 2026-10-28 (`svar.split_comm`, `energy_runs`):
      aturan a priori gagal, baseline tetap; minyak naik → apresiasi riil
- [ ] Variabel kebijakan: BI-Rate vs IndONIA/indikator stance (DF, GWM, DNDF tidak tertangkap BI-Rate)
- [x] Kepekaan awal sampel baseline (`laut.svar awal`, 4 awal sampel × 3 de-tren). Selesai 2026-12-23: respons REER terbesar terhadap BI Rate berbalik tanda,
      tetapi bentuk jalurnya sama di 12/12 (turun di dampak, naik di h = 5..8). Diputuskan pengguna: dilaporkan di paper, skenario (b)/(c) di 4 awal sampel
- [ ] Blok fiskal (desain tahap 2: `docs/metode-fase3.md`)
  - [x] Tahap 1: pipeline kuartalan APBN dan utang 2002Q1–2026Q3, generalisasi pers. 5.13, r − g. Selesai 2026-12-23 (`laut.fiskal`;
        utang/PDB cocok dengan angka resmi 41,26% dan 40,30%)
  - [x] Desain a priori bagian A (kanal fiskal di SVAR) disetujui pengguna 2026-12-23
  - [x] Desain bagian B (stochastic DSA, fan chart) disetujui pengguna 2026-12-23
  - [x] A: `FIS` = bunga/pendapatan sebagai penentu premi di persamaan REER, 2006Q1–2026Q3. Selesai 2026-12-23 (`svar.fiscal_runs`,
        `laut.svar fiskal`): **persamaan fiskal tidak teridentifikasi** (respons FIS terhadap PDB salah tanda di tren patah); aturan ¼ juga
        gagal di 3/3. Baseline tetap. Respons FIS terhadap BI Rate berbeda tanda antar-de-tren, jadi tidak dipakai di Fase 4 (b)
  - [x] Fase 4 (b): selesai 2026-12-23 (`laut.skenario`, F456). Rancangan semula: dampak BI Rate +50 bp ke beban bunga lewat akuntansi *refixing*. Data ada sejak 2026-12-23 (paparan: `docs/data.md` "Data bagian B"); SKB
        berbeban nol dikeluarkan (keputusan pengguna 2026-12-23). Masih perlu asumsi penerusan BI Rate → *reverse repo* 3 bulan dan yield
  - [ ] B, prasyarat (`laut.profil_utang`, dikumpulkan 2026-12-23)
    - [x] Profil jatuh tempo SBN per seri; *refixing* resmi untuk 9 titik awal uji mundur; batas 60% dan 3% PDB; konversi pusat → *general government*
    - [x] *Refixing* pinjaman 2026Q3: tidak terbit; dipakai porsi akhir 2024 (keputusan pengguna 2026-12-23)
    - [x] Jalur 2030–2031: jalur resmi berhenti di 2029; nilai 2029 ditahan, IMF hanya pembanding (keputusan pengguna 2026-12-23)
    - [ ] Jadwal pokok pinjaman per tahun setelah 2027: belum ada sumber resmi. Cek Buku II Nota Keuangan 2027 dan LKPK 2025 bila terbit
  - [x] B: rincian mekanis, simulasi, uji mundur 2015Q4–2023Q4, fan chart. Selesai 2026-12-23 (`laut.dsa`, F452): **kedua guncangan gagal uji mundur**, jadi fan
        chart hanya ilustrasi dan peluangnya tidak dikutip di paper
  - [ ] (Usulan, perlu desain a priori baru) galat proyeksi pendapatan resmi sebagai sumber guncangan DSA
  - [ ] Nilai *debt switching* SBN Covid-19 mulai Juli 2027 (F470): tinjau SKB yang dikeluarkan dari paparan skenario (b)
  - [ ] Rutin per kuartal: baris APBN KiTa baru + rincian valas utang 2026Q3 (diperlukan untuk dekomposisi 2026Q4; turunan Rp3.160,7 T
        tersedia, F450)
- [x] Data guncangan lingkungan: hotspot kuartalan 2000Q4–2026Q4 (`firms_hotspot_quarterly.csv`, 2026-10-22). Seri
      `terra` konsisten s.d. 2021; seri `modis` patah di 2002Q3 (Aqua), dan Terra terkena pergeseran orbit sejak 2022 (F079).
- [ ] Spesifikasi guncangan lingkungan di model: eksogen di blok domestik (log hotspot kuartalan; perlu SA atau tidak?)
      vs skenario PDB terkalibrasi ke 2015 (World Bank *Cost of Fire*). Untuk sampel lewat 2021, pilih koreksi Terra
      exp(−c·ΔLST) atau sambungan S-NPP terkalibrasi, diteruskan NOAA-20 setelah S-NPP purnatugas 2/11/2026 (rasio 1,003,
      F349; `docs/data.md`). Area terbakar (SiPongi) sebagai pembanding.
      Indeks ENSO/IOD (ONI, DMI kuartalan; F110) sebagai variabel eksogen atau instrumen bagi hotspot, agar shock
      karhutla terpisah dari respons kebijakan
- [x] Fase 4 (b) dan (c): selesai 2026-12-23 (`laut.skenario`; F456, F457)
- [x] Fase 4 (a) dan (d): disetujui dan dijalankan 2026-12-24 (`laut.skenario`, `laut.skenario_karhutla`; F476–F480). (a) arah tidak teridentifikasi, hanya batas atas; (d) hotspot
      tidak terdeteksi di SVAR (p 0,44, daya rendah), jadi kalibrasi yang dipakai
- [x] Fase 6: skenario (d) karhutla di paper. Selesai 2026-12-24 (§2.4, §3.6, §4.1; Tabel 4–5; F478–F483)
- [ ] Fase 6: skenario (a) di paper **ditahan** sampai keputusan MSCI (keputusan pengguna 2026-12-24)
- [ ] Fase 6: hasil skenario (b) dan (c) di bagian Results (F456, F457, F475)
- [ ] Event study keputusan MSCI: cara menangani ARB 7% yang berlaku s.d. 30/6/2027 (F486); perlu persetujuan pengguna
- [ ] Fase 4 (a), pembaruan: CAR keputusan MSCI menggantikan sisa guncangan setelah [0,+20] (≤30 Jun 2027), aturan lain tetap
- [ ] (Usulan, perlu desain a priori baru) ukuran hotspot dalam jumlah titik atau hanya kuartal III–IV; simpangan log memberi bobot besar pada musim sepi
- [x] Pita bawaan paper: Kilian (keputusan pengguna 2026-12-24; F465, F475)
- [ ] Aturan umum Fase 4: skenario dengan pita ketidakpastian. Besaran skenario MSCI diambil dari event study. Skenario (b) dan (c) dijalankan di keempat
      `svar.START_DATES`, aturan pelaporan di `metode-fase3.md` ("Kepekaan awal sampel baseline")
- [x] Fase 6: paragraf dan tabel kepekaan awal sampel di bagian *Robustness*. Selesai 2026-12-23 (`paper/sections/robustness.tex`)
- [ ] Fase 6: Introduction, Results, Conclusion, nama penulis, pernyataan AI, ulasan penulis atas draf Data/Methodology/Robustness

### F. Menunggu data atau peristiwa eksternal

| Kapan | Apa | Tindakan |
|-------|-----|----------|
| ~~26 Okt~~ ✅ 27/10 | ~~Penetapan hasil SBR015~~: final Rp17,01 T (85% target; F187) | selesai |
| ~~**27 Okt**~~ ✅ | ~~Lelang SUN pasca-MSCI~~: dimenangkan Rp20,65 T dari target 30 T, penawaran 31,09 T (F186) | selesai |
| ~~29 Okt 01.00 WIB~~ ✅ | ~~FOMC~~: tahan 3,75–4,00%, 10–2 (Cook & Hammack ingin naik) (F225–F227) | selesai; pernyataan tertulis Cook/Hammack menyusul |
| ~~28 Okt~~ ✅ | ~~Demo mahasiswa Bundaran HI~~ (F217): 19 diamankan, semua dibebaskan 29/10 (F239); GDELT 22 protes (F245); tindak lanjut 29–30/10 (F248–F255): tidak ada tuntutan dipenuhi, belum ada tanggal aksi lanjutan | pantau pengumuman Komite Sadar/BEM UI |
| ≈2–6 Nov | Janji Stafsus Mensesneg: pengobatan ISPA gratis warga terdampak karhutla, tindak lanjut "sekitar pekan depan" (F248) | tinjauan berita: apakah ada kebijakan tertulis (Kemenkes/BPJS). Per 5/11 belum ditemukan (F303, F321, F347; Perpres 59/2024 Ps. 52(1)(o): bencana masa tanggap darurat tidak dijamin BPJS) |
| **30 Okt** | Kontrak Brent Desember kedaluwarsa; berita beralih ke kontrak Januari (≈US$5 lebih rendah) | catat sebagai *roll*, bukan penurunan harga; periksa kontrak yang dikutip sumber |
| ~~**3 Nov**~~ ✅ | ~~Lelang SBSN~~: masuk Rp28,56 T, dimenangkan Rp16,65 T (166,5% target); 72% di SPNS, yield PBS +27 s.d. +60 bp vs 6/10 (F307) | selesai |
| ~~3 Nov~~ ✅ | ~~Pemilu sela AS~~: Demokrat menguasai DPR dan Senat (F342) | selesai |
| Lelang SUN berikutnya (tanggal belum dicek) | Apakah pola 3/11 (permintaan tenor pendek, konsesi tenor panjang) berlanjut | ledger |
| ~~11 Nov (AS) = 12 Nov WIB~~ ✅ | ~~MSCI November Index Review~~: BRPT dan BRMS keluar dari Standard, 7 saham keluar dari Small Cap (F377) | ✅ 23/12: `EVENTS` diperbarui, `laut.event` dijalankan (F424) |
| 9 Feb 2027 | MSCI February Index Review (efektif 1/3; F377) | tinjauan berita; tambah event |
| ~~**2 Nov 2026**~~ ✅ | ~~HSC keluar dari IHSG~~: +0,79% ke 5.096,83, konstituen 837 (F286) | ✅ 3/11: `laut.event.BREAKS` + kolom `patahan` (jendela CAR IHSG yang melintasi 2/11 ditandai, tidak dibuang) dan catatan `docs/data.md` |
| ~~≈2 Nov 2026~~ ✅ | ~~Inflasi Oktober (BPS)~~: 3,23% yoy, inti 2,56% (F288); neraca dagang Sep surplus US$3,36 mlr (F289); PMI 54,0 (F290) | selesai |
| ~~awal Nov dan Des~~ ✅ | ~~Cadangan devisa~~: Okt US$146,8 mlr (F359), Nov 147,9 mlr (F388) | berikutnya ≈awal Jan |
| ~~5 Nov~~ ✅ | ~~PDB 2026Q3 (BPS)~~: 5,47% yoy (F329–F332); Sakernas Agu (F333) | ledger selesai; perpanjangan sampel menunggu IMF/OECD |
| ~~17–18 Nov; 15–16 Des~~ ✅ | ~~RDG BI~~: 6,00% lalu 6,25% (F386) | uji fungsi reaksi pasca-pergantian gubernur setelah data 2026Q4 |
| ~~14 Des~~ ✅ | ~~APBN KiTa Jan–Nov~~: defisit Rp464,7 T, bunga 547,2 T (F395–F396) | berikutnya: realisasi sementara 2026 (≈awal Jan) |
| ~~≈Des 2026–Jan 2027~~ ✅ | ~~Data kuartalan 2026Q3 di IMF/OECD/BIS~~ | sampel diperpanjang ke 2026Q3 (22/12); replikasi tetap di vintage Oktober |
| berkala (±bulanan) | FIRMS SP diperpanjang (per 5/11: MODIS s.d. 31/8, VIIRS s.d. 31/7) | otomatis lewat `laut.firms`: NRT diganti SP, angka kuartal berjalan bisa direvisi kecil. S-NPP SP s.d. 1/11 masih bisa terbit |
| 2027 (tanggal belum dicek) | Arsip tahunan FIRMS 2026 per negara | otomatis lewat `laut.firms`; data API 2026 jadi cadangan. Bandingkan angka F074 |
| 30 Apr 2027 | Konsultasi MSCI berakhir (F005) | skenario Fase 4 dan draf paper sebaiknya siap |
| ≤30 Jun 2027 | Keputusan MSCI (F005) | event study kedua; perbarui skenario & paper; **gerbang pengiriman paper** (setelah [0,+20], ≈akhir Jul) |
| kapan saja | Pernyataan MSCI pasca-pertemuan 19/10 | tinjauan berita |

### G. Butuh tindakan Anda
- [x] Daftar **NASA FIRMS MAP_KEY** (gratis). Ini membuka data hotspot untuk shock karhutla di Fase 3.
      Selesai 2026-10-22: key di `.env`, pipeline `laut.firms`.
- [ ] (Opsional) Akun Copernicus CAMS untuk data kualitas udara 2026 bertanggal
- [ ] Akses makalah Catão & Pagan (2011) dan Dungey & Pagan (2000, 2009) bila tidak bisa diunduh bebas
- [ ] **Data BPS tahun dasar 2000 (untuk menutup Fase 2):** daftar kunci WebAPI BPS gratis di `webapi.bps.go.id`
      (simpan sebagai `BPS_API_KEY` di `.env`), **atau** buka tabel dinamis 1634 di browser
      (`bps.go.id/id/statistics-table/2/MTYzNCMy/`), pilih tahun 2000–2011, unduh, lalu taruh di `data/raw/bps_seri2000/`
- [ ] Artikel Bloomberg 2/10 (paywall) untuk kutipan verbatim F048/F049
- [ ] Sebelum Fase 6: pilih target jurnal/venue paper. Pelacak kandidat: `research/kompetisi-venue.md` (sejak
      2026-10-30). Sudah diputuskan 2026-10-30: kirim setelah keputusan MSCI (≥ Agu 2027) sebagai mahasiswa S1 tahun
      pertama, penulis tunggal, ayah di acknowledgements. Kandidat: CfP ISEI 2027 (≈15/8), jurnal BMEB/JKE (kapan
      saja), dan siklus 2028 (BMEB ICFP, IAES BUPA). Pilihan akhir ±Jun 2027, setelah tema CfP 2027 terbit
- [x] (Opsional) API key Exa. Kuota MCP gratis habis 23/10. Selesai 2026-10-23: server MCP `exa` di config user
      (`~/.claude.json`, header Authorization; tidak di repo), aktif mulai sesi berikutnya

### H. Backlog (kapan saja, prioritas rendah)
- [ ] `tracker.py` (pelacak terpadu)
- [ ] Scraper net buy/sell asing BEI (idx.co.id kemungkinan dilindungi Cloudflare, belum diuji)
- [ ] Capital flows at risk (#4), VECM (saran #2), TVP-VAR/MS (#6), nowcasting (#5)
- [ ] Pembanding: Argentina pasca-Standalone 2021, Yunani DM→EM 2013
- [ ] Valuasi World Bank *Cost of Fire*
- [ ] Sumber primer daftar 19 perusahaan asing Kemenhut (25/9)
- [ ] Dashboard indikator awal dari ledger + arsip harian (Fase 5 versi tanpa model)
- [x] Pita bootstrap terkoreksi bias (Kilian 1998) untuk IRF. Selesai 2026-12-23 sebagai opsi (`koreksi=True`, `laut.svar pita`). Pita bawaan
      (persentil sederhana) hanya mencakup 64–73% di h = 8; Kilian menjadi bawaan paper dan skenario sejak 2026-12-24
- [ ] FFR *shadow rate* (Wu–Xia) untuk periode ZLB 2009–2015 dan 2020–2022 (persamaan FFR tidak stabil, uji 24/10)
- [ ] Uji sup-F Andrews (tanggal patahan tak diketahui) dengan p bootstrap, pelengkap OLS-CUSUM
