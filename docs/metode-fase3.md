# Tinjauan Metode untuk Fase 3–4 (Ekstensi Krisis 2026)
*Dibuat: 2026-10-19 | Direvisi: 2026-10-21 setelah disertasi dibaca penuh (bagian "Landasan dari disertasi penuh",
"Rekomendasi desain", dan "Yang belum dikerjakan").*
*Keyakinan per bagian: landasan dari disertasi = tinggi (teks penuh + lampiran). Opsi #1–#8 dari literatur luar =
sedang; sebagian besar baru dari abstrak/ringkasan, makalah penuhnya belum dibaca.*
*Teori yang mendasari: `docs/kerangka-teori.md`. Spesifikasi disertasi: `docs/spesifikasi-disertasi.md`.*

## Masalah desain
Model disertasi (SVAR kuartalan, 2000–2011) dibuat untuk periode ketika pasar saham kecil perannya. Krisis 2026
berbeda di tiga hal: (1) **guncangannya berupa pengumuman** (MSCI, 15/16 Okt), terjadi dalam hitungan hari;
(2) **salurannya portofolio asing dan pasar saham**, yang sengaja dikeluarkan dari model disertasi (hlm. 79);
(3) **sampelnya pendek**. Data kuartalan 2000Q1–2026Q2 hanya 106 observasi, sementara krisisnya baru beberapa minggu.
Karena itu tidak ada satu metode yang cukup. Yang dibutuhkan adalah kombinasi alat berfrekuensi tinggi dan model makro.

## Landasan dari disertasi penuh (revisi 2026-10-21)

### A. Prinsip desain yang diwarisi
1. **Restriksi berasal dari teori**, bukan dari urutan rekursif saja. Bab 4 mengikuti struktur NK ekonomi terbuka
   D&P; Bab 5 menurunkan eksklusi dari model kerangka C&P. Setiap persamaan baru di blok keuangan dan fiskal harus
   punya justifikasi per persamaan seperti §4.3.1.
2. **Selalu ≥2 identifikasi.** Disertasi menunjukkan IRF berubah tanda antar-identifikasi (§4.4.5): shock bunga
   menurunkan absorpsi di baseline tetapi menaikkannya di versi uji eksklusi. Hasil 2026 yang dilaporkan harus tahan
   terhadap minimal identifikasi baseline + satu alternatif.
3. **Dua model yang saling melengkapi:** SVAR level de-tren (Bab 4) untuk shock eksternal dan HD; structured VAR gap
   (Bab 5) untuk saluran kredit, premi risiko, dan utang. Ekstensi 2026 mempertahankan pembagian kerja ini.
4. **Dummy per persamaan, bukan global.** Disertasi hanya memasang DUMCOMM di persamaan komoditas dan DUMCPIPI di
   persamaan inflasi. Dummy baru (pandemi, kenaikan BBM, 2026) mengikuti pola yang sama.

### B. Agenda yang diusulkan disertasi sendiri → tugas konkret

| Saran (§6.3 dan penguji) | Tugas di proyek | Data |
|--------------------------|-----------------|------|
| #1 Sensitivitas output gap | BN (AR(4)), HP, Hamilton, dan fungsi produksi; bandingkan IRF Bab 5 | QNEA (ada) |
| #2 Kointegrasi jangka panjang | VECM untuk sampel 2000–2026 (n≈106) sebagai robustness, bukan model utama | ada |
| #3 Variabel fiskal di SVAR moneter | Blok fiskal: bunga/penerimaan, defisit primer, utang/PDB; generalisasi pers. 5.13 ke utang pemerintah | `laut.fiskal` ✅ 2026-12-23 (2002Q1–2026Q3); kanal bunga/pendapatan di SVAR diuji 2026-12-23, persamaan fiskal tidak teridentifikasi |
| #4 Interaksi moneter–fiskal | Skenario bersama BI Rate × defisit (Fase 4); model mikrofondasi di luar cakupan | — |
| Penguji: kelebihan likuiditas eksplisit | Rasio SBN bank (DJPPR, harian sejak 2014) + instrumen BI ÷ DPK/aset bank; masuk persamaan kredit (5.14) | DJPPR (ada); DPK/aset bank (SPI OJK, belum) |

### C. Koreksi atas rencana sebelumnya
1. **Target replikasi Fase 2 adalah Lampiran 4.1** (123 koefisien + statistik; `docs/target-replikasi/`), bukan
   hanya Tabel 4.3 (yang juga memuat salah ketik t-ratio). Sampel estimasi 2000Q4–2011Q3, n = 44.
2. **Isu "PDB terlalu halus" gugur.** Statistik data kita cocok dengan Lampiran 4.1 kecuali WRGDPSA
   (`output/2026-10-21/`).
3. **WRGDPSA dalam dua varian:** replikasi (dikonversi ke rupiah dengan kurs berjalan) dan bersih (indeks volume).
   Varian bersih menjadi baseline ekstensi karena memenuhi block exogeneity (`kerangka-teori.md` §6.1).
4. **Variabel harga aset bukan tambahan ad hoc**, melainkan pemulihan variabel ke-11 D&P yang dikeluarkan disertasi
   dengan alasan khusus periode itu. Langkah pertama: uji ulang alasan-alasan itu dengan data 2026 dan catat di ledger.
5. **ζ (premi risiko) di Bab 5 dikonstruksi dari UIP** dengan ekspektasi VAR(2). Untuk 2026, validasi ζ dengan
   proksi pasar (CDS 5 th, EMBI, spread SBN 10 th − UST 10 th) sebelum dipakai sebagai saluran utama skenario MSCI.
6. **HD dilaporkan sebagai pangsa kontribusi**, bukan korelasi seperti di disertasi. Korelasi dihitung juga agar bisa
   dibandingkan dengan 0,735/0,584/0,313.
7. **Identifikasi alternatif disertasi sebagai suite robustness:** (a) rekursif; (b) Tabel 4.4/4.5; (c) Tabel 4.6.
   Versi (c) non-rekursif (IRATE↔EXRATE), jadi perlu FIML/IV, bukan OLS per persamaan.
8. **Patahan struktural yang perlu diuji** (selain 2020 dan 2026 di CLAUDE.md): peralihan instrumen 2005Q3 (BI rate)
   dan 2016Q3 (BI-7DRR). Disertasi tidak memakai dummy ITF (Bab 5, catatan kaki 5); untuk sampel diperpanjang,
   stabilitasnya harus diuji, bukan diasumsikan.

## Opsi metode (diurutkan menurut manfaat ÷ biaya)

### 1. Event study pengumuman MSCI (harian) ⭐ prioritas pertama
- **Apa:** cumulative abnormal return (CAR) IHSG/MSCI Indonesia dengan market model (benchmark MSCI EM ex-Indonesia
  atau MSCI World), di jendela [−5, +20] dan [−20, +60] hari, dengan uji Brown–Warner.
- **Pembanding yang sudah ada:**
  - Burnham, Gakidis & Wurgler, 17 reklasifikasi MSCI 2000–2015: harga *overshoot* antara tanggal pengumuman dan
    tanggal efektif, lalu sebagian besar berbalik dalam setahun. Upgrade +23%, lalu −12,4% setahun kemudian
    ([CFA FAJ 2018](https://rpc.cfainstitute.org/research/financial-analysts-journal/2018/ip-v3-n1-4-effect-of-market-reclassifications-on-share-prices);
    [NBER w23557](https://nber.org/system/files/working_papers/w23557/w23557.pdf)).
  - Fakhri, Lestari & Dhiyashavana (2026), downgrade EM→FM: Yordania CAR −54,4% [−20,+60]; Maroko dampak harga kecil
    tapi arus asing neto −US$1,55 mlr; Argentina 2009 terdistorsi pemulihan GFC
    ([Al-Kharaj](https://journal-laaroiba.com/ojs/index.php/alkharaj/article/view/11882)). Metodenya sama persis
    (market model + Brown–Warner + Wilcoxon untuk arus BoP), jadi bisa direplikasi untuk Indonesia.
  - **Argentina → Standalone (Jun 2021)** adalah satu-satunya preseden langsung loncat ke Standalone. Penyebabnya
    kontrol modal, bukan tata kelola pasar ([dokumen konsultasi MSCI](https://www.msci.com/documents/1296102/1330218/Consultation_on_a_Market_Reclassification_Proposal_for_the_MSCI_Argentina_Index.pdf/6fed9880-0380-eb65-18f6-e67797780e86)).
    Data kuantitatif arus keluarnya **belum ditemukan**.
- **Mengapa pertama:** murah (cukup data harian), langsung menjawab "seberapa besar guncangan 16 Oktober", dan
  menghasilkan **ukuran guncangan** untuk metode 2.
- **Celah literatur:** belum ada event study untuk penurunan EM → *Standalone* karena alasan tata kelola.
  Indonesia 2026 adalah kasus pertama, sehingga bisa menjadi kontribusi paper.

### 2. Guncangan MSCI sebagai instrumen eksternal: local projections (LP-IV) atau proxy-SVAR
- **Apa:** return abnormal di hari pengumuman (Jan 2026, Okt 2026) dipakai sebagai *proxy* guncangan premi risiko.
  Lalu dampaknya ke rupiah, yield SBN, arus portofolio, kredit, dan PDB diestimasi dengan local projections
  (Jordà 2005; LP-IV setara dengan proxy-SVAR menurut Plagborg-Møller & Wolf 2021).
- **Kaitan dengan disertasi:** premi risiko ζ_t di persamaan (5.19) disertasi bergantung pada ULN/PDB dan suku bunga.
  Guncangan MSCI adalah guncangan ζ_t yang teridentifikasi dari luar model, sehingga Bab 5 bisa diperluas tanpa
  merombak identifikasinya.
- **Peringatan:** proxy berfrekuensi tinggi bisa berkorelasi dengan guncangan lain
  ([Beyond Validity: Proxy Zoo, 2026](https://arxiv.org/pdf/2601.11195)). Hanya ada dua event, jadi
  **kekuatan instrumennya lemah**. Lebih jujur memperlakukannya sebagai **analisis skenario/naratif** ketimbang
  estimasi kausal penuh. Templat EM: proxy-SVAR + LP untuk 17 negara berkembang
  ([Banco de la República, LP pada CDS/EMBI](https://www.banrep.gov.co/en/tags/local-projections)).

### 3. Stochastic debt sustainability analysis (fan chart)
- **Apa:** simulasi Monte Carlo jalur utang/PDB dan **bunga/penerimaan**, dengan guncangan PDB, suku bunga, dan
  kurs diambil dari kovarians residual SVAR (Celasun, Debrun & Ostry 2006, IMF WP 06/67;
  [IMF](https://www.imf.org/external/pubs/cat/longres.aspx?sk=18930)). Versi terbaru menangkap risiko asimetris
  ([ESM Brief 5, 2025](https://www.esm.europa.eu/system/files/document/2025-11/ESM%20Brief%205%20-%20Debt%20sustainability%20under%20uncertainty.pdf)).
- **Mengapa penting:** fakta F007–F011 menunjukkan **rasio utang/PDB rendah (41%), tapi bunga sudah menyerap 28% pajak**.
  Fan chart bisa menjawab pertanyaan yang benar: berapa probabilitas bunga/penerimaan melewati ambang tertentu jika
  yield SBN naik X bp setelah downgrade MSCI.
- **Versi IMF terbaru (SRDSF, dibaca lewat kutipan 2026-12-23):** fan chart memakai *block bootstrap* data tahunan: blok dua tahun berurutan dari
  semua penggerak utang, tiga blok untuk enam tahun, 10.000 jalur, lalu guncangan tanpa rata-rata ditambahkan ke baseline
  ([Staff Guidance Note, 8/8/2022, par. 58–61](https://www.imf.org/-/media/files/publications/pp/2022/english/ppea2022039.pdf)). SFA opsional. Dipakai sebagai
  pembanding di desain blok fiskal (bagian B). Dokumennya belum dibaca penuh.

### 4. Capital flows at risk (regresi kuantil)
- **Apa:** distribusi arus portofolio ke depan, bersyarat pada kondisi keuangan global dan variabel domestik.
  CaR = kuantil ke-5 arus (Gelos, Gornicka, Koepke, Sahay & Sgherri, IMF WP 19/279;
  [IMF](https://www.imf.org/en/publications/wp/issues/2019/12/20/capital-flows-at-risk-taming-the-ebbs-and-flows-48878/index.md)).
- **Temuan relevan:** intervensi valas dan makroprudensial mengurangi risiko ekor portofolio. Kebijakan moneter
  hampir tidak melindungi dari guncangan global. Ini **konsisten dengan disertasi** (kebijakan moneter BI terbatas).
- **Preseden Indonesia:** Growth-at-Risk dengan MIDAS-quantile regression, 2001–2025
  ([Barekeng](https://ojs3.unpatti.ac.id/index.php/barekeng/article/view/18793)).

### 5. Nowcasting frekuensi campuran (jembatan harian ↔ kuartalan)
- **Apa:** dynamic factor model frekuensi campuran atau MIDAS, untuk memperkirakan PDB 2026Q3–Q4 sebelum BPS rilis.
- **Preseden Indonesia:** Luciani, Pundit, Ramayandi & Veronese, "Nowcasting Indonesia" (2018)
  ([ADB](https://www.adb.org/publications/nowcasting-indonesia)).
- **Kapan:** Fase 4. Ini memungkinkan skenario dijalankan dari kondisi Oktober 2026, bukan dari 2026Q2.

### 6. Model dengan parameter berubah: TVP-VAR-SV atau Markov-switching
- **Apa:** koefisien atau varians berubah antar-rezim (normal vs krisis).
- **Preseden Indonesia:** TVP-VAR-SV untuk spillover moneter AS, 2000–2020 (Danladi & Sanusi 2024,
  [AJEER](https://asianonlinejournals.com/index.php/AJEER/article/view/5797)). **Tidak ditemukan MS-SVAR untuk Indonesia.**
- **Penilaian:** secara akademis menarik (celah literatur), tapi data krisis 2026 baru 1–2 kuartal, sehingga rezim krisis
  belum bisa diestimasi. Simpan untuk paper lanjutan. Sebagai alternatif murah: **LP bergantung kondisi**
  (state-dependent LP).

### 7. Guncangan lingkungan (karhutla)
- **Kalibrasi:** World Bank, *The Cost of Fire* (2016): kerugian 2015 sekitar **US$16,1 mlr ≈ 1,9–2% PDB** dari 8 provinsi,
  belum termasuk biaya regional dan kesehatan jangka panjang
  ([World Bank OKR](https://openknowledge.worldbank.org/entities/publication/391e19f4-18f7-56c2-8c28-bb89cc9e7d6f/full);
  [Knowledge Note](https://documents1.worldbank.org/curated/pt/776101467990969768/pdf/103668-BRI-Cost-of-Fires-Knowledge-Note-PUBLIC-ADD-NEW-SERIES-Indonesia-Sustainable-Landscapes-Knowledge-Note.pdf)).
  Metode valuasinya belum dibaca.
- **Cara masuk model:** jumlah hotspot kuartalan (NASA FIRMS) sebagai variabel eksogen di blok domestik, atau
  skenario guncangan PDB terkalibrasi ke kasus 2015.

### 8. Indeks sentimen berita (GDELT)
- **Apa:** tone dan emosi berita sebagai prediktor makro. Emosi dari berita GDELT memperbaiki ramalan produksi
  industri dan inflasi dibanding benchmark AR ([LSE](https://researchonline.lse.ac.uk/id/eprint/122984);
  [arXiv 2009.14281](https://arxiv.org/pdf/2009.14281.pdf)).
- **Kegunaan di proyek ini:** proksi harian "sentimen Indonesia", dan juga **alat pelacak** (lihat bawah).

## Rekomendasi desain (direvisi 2026-10-21)
**Fase 2 (replikasi):**
1. `svar.py`: OLS per persamaan dengan restriksi Tabel 4.1/4.2, konstanta, dan dummy per persamaan. Sampel
   2000Q4–2011Q3. Bandingkan dengan Lampiran 4.1 koefisien demi koefisien; target toleransi diputuskan setelah run
   pertama.
2. Dua varian WRGDPSA (rupiah vs volume), lalu IRF dan HD keduanya. Laporkan apakah P1 ("PDB didominasi shock
   eksternal") bertahan.
3. Suite identifikasi alternatif (rekursif; Tabel 4.4/4.5; Tabel 4.6 dengan FIML/IV).

> **Status 2026-10-23:** ketiganya selesai di `src/laut/svar.py` (hasil di `spesifikasi-disertasi.md`, bagian "Hasil
> replikasi Fase 2"). Tabel 4.6 diestimasi sebagai model-A ML (lag tak terestriksi), bukan FIML dengan restriksi lag.

**Pelajaran dari perpanjangan sampel awal (2026-10-23, `svar_perpanjangan.csv`), wajib ditangani di Fase 3:**
- **De-tren linear 2000–2026 tidak layak untuk dekomposisi historis.** Pertumbuhan Indonesia dan mitra (China)
  melambat, sehingga gap de-tren PDB menetap ±−3% dan REER ±−17% di 2026Q2. Model lalu mengatribusikannya ke shock
  PDB dunia ("97% eksternal" untuk PDB). Angka itu **artefak tren, bukan temuan**. Pilihan: tren tersegmentasi (patahan
  2012/2014), filter Hamilton atau HP, atau model dalam laju pertumbuhan/VECM (saran #2 disertasi). HD untuk krisis
  2026 sebaiknya memakai periode basis dekat (mis. 2023Q4), bukan awal sampel.
- **Seri suku bunga:** IRATE disambung SBI → BI rate (2005Q3) → BI-7DRR (2016Q3). Peralihan Agustus 2016 menurunkan
  level ±125 bp tanpa perubahan sikap kebijakan, dan tidak terlihat sebagai pencilan karena tercampur pemotongan
  2016. Ganti dengan seri pasar yang konsisten (PUAB O/N/IndONIA) atau sesuaikan level sebelum 2016Q3.
- **Dummy:** pencilan residu |z| > 3 di sampel 2000Q4–2026Q2 hanya 2020Q1–Q3 (COVID; WRGDP, RGNESA, RGDPSA, FFR) dan
  2013Q3 (CPIPI, kenaikan BBM Juni 2013). `extended_spec()` memakai dummy impuls 2020Q2–Q3 di semua persamaan dan
  2013Q3 di CPIPI. Alternatif yang lebih baik untuk COVID: skala volatilitas (Lenza & Primiceri 2022).
- Semua sampel stabil (modulus akar maksimum 0,89–0,97). Price puzzle dan respons absorpsi positif terhadap kenaikan
  suku bunga muncul di semua sampel baseline OLS.

**Jembatan diselesaikan (2026-10-23 malam; `bridge_runs`, `output/2026-10-23/svar_jembatan*.csv`,
`svar_baseline2026_indikator.csv`).** Empat metode de-tren (linear, tren patah satu kali, filter Hamilton h = 8/p = 4,
HP λ = 1600) × dua seri suku bunga (sambungan `policy` vs `adj` setara BI-7DRR, `IRATE_ADJ`: bulan s.d. Jul 2016
dikurangi 1,25 pp karena BI rate 6,50% = BI-7DRR 5,25%). WRGDP volume, sampel s.d. 2026Q2, `extended_spec`.
- **"97% eksternal" terkonfirmasi sebagai artefak tren linear.** Pangsa kovarians HD shock eksternal untuk PDB: linear
  0,97; tren patah 0,39–0,41; Hamilton 0,56; HP 0,38–0,39. Siklus PDB 2026Q2: linear −3,2%, metode lain +0,7 s.d.
  +2,7%. Siklus REER 2026Q2: linear −16,3%, lainnya −5,7 s.d. −11,9%. Patahan tren terpilih (SSR minimum): WRGDP
  2012Q2, COMM 2008Q1, TT 2013Q4, REXPORT 2011Q1, RGNESA 2016Q1, RGDPSA 2016Q2, EXRATE 2007Q2.
- **Koreksi 2026-12-23 (F468): butir berikut tidak bertahan di vintage 22/12.** `IRATE_ADJ` kini tidak membalik tanda REER di de-tren mana pun (linear/patah/HP −0,67/−0,62/−0,69; seri sambungan −0,75/−0,64/−0,72).
  `IRATE_ADJ` tetap dipakai karena alasan a priori (ganti instrumen tanpa perubahan sikap kebijakan), bukan karena memperbaiki tanda.
- **Patahan level suku bunga Agu 2016 membalik transmisi ke kurs.** Respons puncak REER terhadap kenaikan suku bunga:
  dengan seri sambungan −0,57 s.d. −0,70 (depresiasi, *exchange-rate puzzle*) untuk de-tren linear/patah/HP; dengan
  `IRATE_ADJ` +0,60 s.d. +0,63 (apresiasi, sesuai teori). Dengan Hamilton keduanya positif (0,89; 1,10).
  **Catatan sumber:** seri OECD MEI "interbank" (FRED `IRSTCI01IDM156N`) ternyata identik dengan SBI/BI rate s.d. Des 2016
  (termasuk patahan Agu 2016) dan baru berupa PUAB O/N sejak Jan 2017, jadi **bukan** seri pasar yang konsisten. Seri
  itu tetap diarsip (`idn_interbank_on`) untuk selisih PUAB − BI-Rate sejak 2017 (indikator stance likuiditas; mis.
  2026Q1 −0,80 pp).
- **Baseline Fase 3 dipilih: WRGDP volume + filter Hamilton + `IRATE_ADJ`** (`BASELINE_2026`, `baseline_2026()`).
  Alasannya: (1) satu-satunya kombinasi dengan tanda transmisi moneter sesuai teori untuk keempat indikator (absorpsi
  −0,12 [68%: −0,19; −0,01], PDB −0,03 [−0,09; 0,03], inflasi −0,06 [−0,09; −0,01], REER +1,10 [90%: 0,34; 1,43]);
  (2) tren Hamilton = prakiraan 8 kuartal dari data masa lalu, sehingga tidak ada bias ujung sampel seperti HP dan
  tidak perlu memilih tanggal patahan; (3) stabil (modulus 0,91). Biaya: sampel mulai 2003Q2 (n = 93). Price puzzle
  hilang. Signifikansi: REER pada 90%, absorpsi dan inflasi hanya pada 68%, PDB tidak signifikan. Kekokohan wajib
  dilaporkan dengan tren patah dan HP.
- **P1 diuji ulang dengan WRGDP volume:** pangsa eksternal PDB 0,38–0,56 dan korelasi HD PDB←WRGDP 0,48–0,61 (non-linear).
  Shock eksternal penting, tetapi tidak "dominan" seperti 0,735 disertasi yang memuat kurs rupiah.
- **HD basis 2023Q4 (shock 2024Q1–2026Q2), baseline:** depresiasi riil (galat REER −7,26%) berasal dari shock REER
  sendiri (−7,17) dan shock absorpsi (−4,65), sedangkan blok eksternal justru menahan (PDB dunia +2,82, komoditas
  +1,25, FFR −0,64). Tanda "domestik/residual vs eksternal" konsisten di 6 dari 8 kombinasi (kecuali tren linear).
  **Hati-hati menafsirkan:** shock REER sendiri adalah residu yang tidak dijelaskan blok eksternal model (PDB dunia,
  komoditas, FFR, TT, ekspor). Shock itu bisa memuat premi risiko global (VIX/DXY) yang tidak ada di model, jadi
  bukan bukti "penyebab domestik". Ini menjadi alasan menambah blok keuangan/premi risiko di Fase 3. Sampel berakhir
  2026Q2, sebelum guncangan MSCI (Okt 2026).

**Uji stabilitas baseline 2026 (2026-10-24; `stability_tests`, `output/2026-10-24/svar_stabilitas*.csv`).** Per
persamaan: Chow patahan penuh (interaksi semua regresor dengan indikator rezim, hanya bila kedua subsampel menyisakan
≥ 5 df) dan Chow prediktif versi dummy Salkever (berlaku untuk subsampel pendek: 9 kuartal pra-2005Q3, 2 kuartal 2026).
Sistem: LR = Σ df2·log(SSR_r/SSR_u) (struktur rekursif dengan shock ortogonal; koreksi df Sims) per blok. Blok
eksternal berfungsi sebagai **plasebo** untuk patahan kebijakan domestik. OLS-CUSUM (Ploberger–Krämer) per persamaan
untuk patahan dengan tanggal tak diketahui. Tiga de-tren (Hamilton = baseline, HP, tren patah) × dua sampel (penuh
2003Q2–2026Q2; pra-COVID s.d. 2019Q4 tanpa dummy COVID). Nilai p per persamaan juga dilaporkan dengan koreksi Holm.
- **Koreksi 2026-12-23 (vintage 22/12, F462):** di blok domestik saja, 2005Q3 **ditolak** dengan Hamilton (p 0,016 sampel penuh; 0,005 pra-COVID; pra-COVID sudah 0,003 pada run ini). Butir di bawah hanya
  melihat sistem gabungan. Sumbernya persamaan PDB (Holm 0,066; 0,005), bukan persamaan IRATE (p 0,41; 0,34). Jadi kesimpulan "bukan patahan kebijakan" tetap, tetapi "tidak ada patahan" tidak.
- **2005Q3 (SBI → BI rate): tidak ada patahan sistem** (p sistem 0,30–0,50). Persamaan IRATE stabil di semua varian.
  Dayanya rendah karena hanya 9 kuartal pra-patahan.
- **2016Q3 (BI-7DRR): bukan patahan kebijakan.** Di sampel penuh LR sistem menolak (p 0,002–0,027), tetapi (a) blok
  plasebo eksternal ikut menolak (p 0,007–0,094), terutama FFR (p 0,003–0,014, rezim *zero lower bound*); (b) di
  sampel pra-COVID tidak ada penolakan sama sekali (p prediktif ≥ 0,058 per persamaan, sistem ≥ 0,98); (c) persamaan
  IRATE dengan `IRATE_ADJ` stabil (p 0,10), sedangkan dengan seri sambungan `policy` menolak (p 0,016). Butir (c)
  sekaligus memvalidasi `IRATE_ADJ` dan menunjukkan uji punya daya. Penolakan sampel penuh berasal dari rezim pasca
  yang memuat COVID (rasio SD residu PDB pasca/pra 1,46).
- **2020Q1: penolakan berasal dari penanganan COVID, bukan rezim baru.** Blok domestik menolak hanya dengan Hamilton
  (p 0,002; HP 0,68; tren patah 0,51). **Filter Hamilton (h = 8) menggemakan kejatuhan 2020Q2 ke 2022Q2:** residu
  baku PDB 2022Q2 z = 5,2, dan PDB dunia +2,4 (2022Q2) / −3,1 (2022Q3). Dummy gema 2022Q2–Q3 tidak cukup (PDB dunia
  dan PDB tetap menolak, p 0,001 dan 0,009) dan membalik tanda IRATE→PDB (+0,06). Jadi perlu penanganan COVID yang
  lebih baik: filter Hamilton dihitung dengan kuartal COVID diinterpolasi atau dikeluarkan dari regresi tren, atau
  skala volatilitas (Lenza & Primiceri 2022).
- **2026Q1: semester I-2026 masih cocok dengan model** (p sistem 0,37–0,86; tidak ada persamaan yang menolak).
  Tekanan semester I (outlook negatif Moody's/Fitch, rupiah) belum tampak sebagai patahan di 10 variabel makro
  kuartalan. Patahan kandidat 2026Q3 (Gubernur BI, Menkeu, MSCI) baru bisa diuji setelah data 2026Q3 tersedia.
- **Inflasi: patahan rezim ±2015** (OLS-CUSUM p 0,013–0,017 di ketiga de-tren, |CUSUM| maksimum 2015Q3). Rata-rata
  residu persamaan CPIPI +0,89 pp sebelum 2015Q3 dan −0,99 pp sesudahnya, dan SD residu pasca-2016 turun 42%. Ini
  konsisten dengan berakhirnya episode kenaikan BBM besar (2005, 2008, 2013, 2014) dan target inflasi yang terus
  diturunkan (4 → 3,5 → 3 → 2,5%). Kandidat perbaikan: target inflasi BI sebagai regresor eksogen di persamaan
  Phillips (konstanta = jangkar ekspektasi), atau dummy level sejak 2015Q4. **Ditangani 2026-10-26** (lihat bagian
  persamaan inflasi di bawah): pergeseran level 2015Q4 masuk baseline.
- **Persamaan PDB (k = 26, n = 93) tidak stabil di semua tanggal** (2005Q3 pra-COVID p ≤ 0,004; 2016Q3 Chow
  p ≤ 0,009; 2020Q1 prediktif p ≤ 0,03, ketiga de-tren). Pola ini menunjukkan misspesifikasi/over-parameterisasi,
  bukan patahan rezim tertentu. Kandidat: restriksi eksklusi (Tabel 4.4/4.5) atau BVAR Minnesota.
- **FFR tidak stabil** di 2016Q3 dan 2020Q1 (ZLB). Kandidat: *shadow rate* Wu–Xia untuk periode ZLB.

**Penanganan COVID di de-tren (2026-10-25; `detrend(gap=...)`, `covid_runs`, `output/2026-10-25/svar_covid.csv`).**
Kuartal gap tidak ikut menaksir tren: barisnya dibuang dari regresi tren, dan sebagai input tren (lag Hamilton yₜ₋₈…yₜ₋₁₁,
filter HP) nilainya diganti interpolasi linear antar-ujung gap. Siklus di kuartal gap tetap dihitung, jadi guncangan
COVID sendiri tetap ada di data dan ditangani dummy impuls D_2020Q2–Q3 di semua persamaan. Dummy impuls itu setara
dengan skala volatilitas Lenza–Primiceri (2022) pada batas skala tak hingga untuk dua kuartal tersebut. Jadi masalah
yang tersisa memang gema di de-tren, bukan bobot observasi COVID di VAR.
- **Gap ditetapkan a priori = 2020Q1–Q4** (`COVID_GAP`; tahun pandemi: China jatuh 2020Q1, mitra lain dan Indonesia
  2020Q2–Q4), bukan dipilih dari hasil. Gap 2020Q2–Q4 dan 2020Q1–2021Q1 dilaporkan sebagai uji kepekaan.
- **Gema hilang.** Residu baku PDB 2022Q2 z 5,17 → 1,33. PDB dunia 2022Q2/Q3 +2,43/−3,10 → −0,22/+0,96. |z| maksimum di
  jendela gema 2022Q1–2023Q1 5,17 → 3,01. Dengan gap 2020Q2–Q4 PDB dunia 2022Q2 masih −2,0, karena kejatuhan China 2020Q1
  tidak ikut di-gap. Ini mendukung pilihan a priori yang memasukkan 2020Q1. Pencilan terbesar yang tersisa adalah FFR
  2008Q4 (−5,1; Lehman), komoditas 2010Q4 (+3,9), dan PDB dunia 2020Q1 (−3,6). Ketiganya guncangan nyata, bukan artefak.
- **Penolakan 2020Q1 adalah artefak gema.** LR prediktif sistem sampel penuh, blok domestik: p 0,002 → 0,47; semua
  0,009 → 0,94; plasebo eksternal 0,33 → 0,99. Hamilton kini sejalan dengan HP (0,71) dan tren patah (0,54).
  Persamaan PDB sendiri masih menolak 2020Q1 (p 0,003), sesuai temuan misspesifikasi persamaan PDB di atas.
- **2016Q3 ikut bersih.** Chow penuh sampel penuh: domestik p 0,030 → 0,32, semua 0,002 → 0,071. Plasebo eksternal
  masih 0,025 (FFR/ZLB). Kesimpulan "tidak ada patahan kebijakan 2016Q3" menjadi lebih kuat. CUSUM CPIPI tetap
  menolak (p 0,035): rezim inflasi ±2015 tidak terkait COVID.
- **Transmisi moneter tetap sesuai teori** di semua jendela gap (absorpsi −0,12 s.d. −0,14; PDB −0,04 s.d. −0,05;
  inflasi −0,07; REER +0,86 s.d. +0,88, sebelumnya +1,10). Modulus 0,88 (sebelumnya 0,91). Pita bootstrap baseline
  baru (`svar_baseline2026_indikator.csv`): absorpsi −0,14 [68%: −0,20; −0,03], PDB −0,05 [−0,07; +0,02], inflasi
  −0,07 [−0,10; −0,01], REER +0,86 [90%: +0,01; +1,31]. Signifikansinya sama dengan sebelumnya (absorpsi & inflasi pada
  68%, REER pada 90%, PDB tidak), tetapi REER kini **nyaris** di batas 90% (p05 +0,007; sebelumnya +0,34).
- **HD bergeser, kesimpulan utamanya tidak.** Pangsa kovarians eksternal PDB 0,56 → 0,48 (kepekaan 0,42–0,54). HD basis
  2023Q4: depresiasi riil (galat REER −7,84) tetap terutama shock REER sendiri (−7,11). Kontribusi eksternal ke REER
  turun +3,86 → +1,32. Galat PDB 2026Q2 +1,89 kini terutama shock PDB sendiri (+1,52), sedangkan tanpa gap ±0. Siklus
  PDB 2026Q2 +2,03 → +1,48%.
- **Baseline diperbarui:** `BASELINE_2026` = WRGDP volume + Hamilton + `IRATE_ADJ` + `trend_gap=COVID_GAP`. Uji
  stabilitas (`stability_tests`) memakai gap yang sama untuk ketiga de-tren. `bridge_runs` tetap tanpa gap sebagai
  arsip pemilihan baseline 23/10.

**Persamaan inflasi: sasaran BI vs pergeseran level (2026-10-26; `inflation_runs`, `level_shift_qlr`,
`longrun_unit_test`; `output/2026-10-26/svar_inflasi.csv`).** Lima varian persamaan CPIPI × tiga de-tren (Hamilton, HP,
tren patah), sampel 2003Q2–2026Q2, sistem lain sama dengan baseline. Sasaran inflasi = titik sasaran IHK akhir tahun
dari tabel BI/PMK (`CPI_TARGET`, 9% pada 2003 → 2,5% sejak 2024), berlaku untuk keempat kuartal tahunnya. Karena
ditetapkan sebelum tahunnya, sasaran diperlakukan sebagai eksogen.
- **Tanggal patahan diestimasi, bukan diambil dari CUSUM.** QLR (sup-F pergeseran level, trimming 15%) persamaan CPIPI
  lama: **14,9 / 17,3 / 18,0**, di atas nilai kritis 1% (12,16). Ketiga de-tren menempatkan maksimumnya di **2015Q4**.
  Karena itu dipakai dummy level `S_2015Q4`. p koefisien dummy dari OLS biasa tidak sahih (tanggal dari data), jadi
  inferensinya memakai QLR.
- **Sasaran BI menjelaskan sebagian rezim, tetapi tidak semuanya.** Sendirian, koefisien sasaran 0,55 / 0,83 / 0,84
  (p 0,04 / 0,001 / 0,001). Efek jangka panjangnya b/(1 − Σρ) 0,58 / 0,92 / 0,91, dan H0 "diteruskan penuh" (= 1) tidak
  ditolak (p 0,085 / 0,73 / 0,69). CUSUM bersih (p 0,41–0,66). Namun di Hamilton masih tersisa pergeseran 2015Q4 (QLR
  10,1 > 8,68, nilai kritis 5%), dan residu rata-rata pra/pasca hanya turun ke +0,47/−0,52 pp. Di HP/tren patah sisa QLR
  6,1–6,5 (tidak signifikan).
- **Pergeseran level mendominasi di ketiga de-tren.** AIC CPIPI 216,6 → 202,1 (level) vs 213,4 (sasaran) di Hamilton,
  dengan urutan sama di HP/tren patah. BIC juga sama. Bila keduanya masuk, sasaran tidak signifikan (p 0,31–0,61),
  sedangkan level tetap −2,3 s.d. −3,1 pp. Dengan level saja: CUSUM p 0,93 / 0,53 / 0,60, residu rata-rata pra/pasca
  ±0,01, dan sisa QLR 3,6 / 7,2 / 6,5 (HP marginal di 10%, di 2008Q4). Pergeseran −2,7 pp (inflasi kuartalan disetahunkan)
  jauh lebih besar dari penurunan sasaran 2014→2016 (4,5 → 4%). Ini konsisten dengan berakhirnya kenaikan BBM bersubsidi
  besar setelah reformasi subsidi Jan 2015, bukan hanya penurunan sasaran.
- **Sasaran di aturan suku bunga tidak signifikan** (koefisien −0,01, p 0,76–0,86). Persamaan IRATE tetap stabil
  (CUSUM p 0,31–0,67).
- **Baseline diperbarui:** `baseline_spec_2026()` = `extended_spec()` + `S_2015Q4` di CPIPI (`BASELINE_EXOG`), dipakai
  `baseline_2026`, `stability_tests`, dan `covid_runs`. `bridge_runs` dan `extension_runs` tetap memakai `extended_spec`
  (arsip). Dampak:
  - IRATE→CPIPI −0,071 → −0,077 [68%: −0,101; −0,018], tiga indikator moneter lain tidak berubah.
  - REER +0,862 kini lebih jelas di 90% (p05 +0,007 → **+0,057**), sehingga masalah terbuka 25/10 tertutup.
  - Chow 2016Q3 sistem domestik makin bersih (p 0,32 → 0,53 Hamilton; HP 0,20 → 0,48; tren patah 0,09 → 0,28).
    Sebelumnya rezim inflasi ikut mencemari uji patahan kebijakan 2016Q3.
  - 18 keluaran lain identik byte-per-byte dengan 25/10.
- **Implikasi Fase 4:** konstanta CPIPI pasca-2015 menjadi jangkar inflasi skenario 2026–2027. Sasaran BI 2024–2027
  konstan 2,5%, jadi pilihan level vs sasaran tidak mengubah proyeksi, hanya penafsiran historis.

**Premi risiko global di blok luar negeri (2026-10-27; `with_risk`, `risk_2026`, `risk_runs`, `risk_block_test`;
`output/2026-10-27/svar_premi_risiko*.csv`).** Pertanyaannya: apakah depresiasi riil 2024Q1–2026Q2, yang di baseline
jatuh ke shock REER sendiri (−7,1 dari galat −7,2), sebenarnya premi risiko global yang tidak dimodelkan?
- **Desain (ditetapkan sebelum melihat hasil).**
  - Proksi utama VIX (100·log rata-rata kuartal); pembanding spread Baa − UST 10 th (pp). DXY dan EMBI tidak gratis,
    sedangkan CDS adalah premi Indonesia sendiri (`data.md`).
  - Variabel risiko ditaruh pertama di blok luar negeri (paling eksogen). Persamaannya AR(2) + dummy COVID, dan persamaan
    luar negeri disertasi tidak diubah.
  - Kanal utama: hanya persamaan REER (kontemporer + lag 1–2), sesuai UIP dengan premi risiko (Catão–Pagan; ζ
    pers. 5.19). Kepekaan: + aturan BI, lalu semua persamaan domestik.
  - Tiga de-tren, sampel 2003Q2–2026Q2 (n = 93). Persamaan di luar kanal identik dengan baseline (OLS per persamaan;
    diuji).
- **VIX: risk-off menekan rupiah riil secara cepat dan sementara.**
  - Shock 1 SD (21 poin log, ≈ VIX +24%) menurunkan REER **−0,84%** di h = 1 [68%: −1,22; −0,22; 90%: −1,61; +0,09]
    (HP −0,81, tren patah −0,90), lalu berbalik menguat sesudah h ≈ 4. Signifikan pada 68%, tidak pada 90%.
  - Validasi episode (HD penuh): shock VIX menjelaskan **−3,3 dari galat REER −6,1 di 2008Q4** (HP −2,4/−8,1; tren
    patah −3,6/−8,8) dan −1,2 di 2020Q1.
- **Namun lemah secara statistik dan kecil sebagai sumber variasi.** F VIX di persamaan REER p = 0,40 (HP 0,08; tren
  patah 0,11), dan SEE REER Hamilton tidak turun (2,583). Pangsa kovarians HD REER 7% (HP 8%, tren patah 12%).
- **HD 2024Q1–2026Q2 praktis tidak berubah.**
  - Kontribusi VIX **−0,2 dari galat −9,0** (Hamilton); HP +0,1 dari −3,2; tren patah −0,1 dari −5,5. Shock REER
    sendiri tetap −7,3 (HP −3,7; tren patah −5,4).
  - VIX rata-rata kuartalan 2024Q1–2026Q2 hanya 13,7–23,6 (puncak 2025Q2), tanpa episode risk-off besar. Jadi depresiasi riil 2024–2026
    **bukan** premi risiko global versi VIX.
  - Penjelasan lain tetap terbuka: premi Indonesia sendiri (CDS, fiskal), harga energi yang tidak terpisah dari indeks
    komoditas agregat, atau defisit transaksi berjalan (F168).
  - Catatan: galat REER berubah (−7,2 → −9,0) karena jalur deterministik kini ikut memproyeksikan VIX.
- **BAA10Y tidak dipakai.** Dampak awalnya kecil (−0,14; h = 1 −0,72), tetapi respons dominannya **apresiasi** (+2,0
  di h = 7), dan kontribusinya di 2008Q4 berganti tanda antar de-tren. Ia memang mengecilkan shock REER sendiri
  2024–2026 (baseline −7,1 → −5,9), tetapi lewat respons yang tidak sesuai teori. F di persamaan REER p = 0,09 / 0,29 / 0,46.
- **Cek ulang IRATE→REER (tanda puncak h ≤ 8).**
  - Hamilton menguat: baseline +0,86 → +0,95 (VIX di REER) → +1,01 (VIX di semua persamaan domestik).
  - HP dan tren patah (baseline −0,70/−0,66): VIX di REER saja membalik HP (+0,62) tetapi tidak tren patah (−0,59).
    Dengan VIX atau BAA di **semua** persamaan domestik, tanda menjadi positif di ketiga de-tren (+0,67 s.d. +1,01),
    begitu pula IRATE→CPIPI (−0,07 s.d. −0,09).
  - Menambah aturan BI saja ("REER + BI rate") tidak mengubah apa pun (VIX di persamaan IRATE p 0,70–0,81). Jadi yang
    berperan adalah risiko global di persamaan permintaan dan inflasi, bukan reaksi BI.
  - Tafsiran (hipotesis): puzzle kurs di HP/tren patah sebagian berasal dari variabel global yang terlewat (Sims 1992;
    Kim & Roubini 2000). Indikator tanda-puncak rapuh, jadi bobotnya ada pada pita bootstrap.
  - **Pita bootstrap Hamilton** (500 ulangan, `svar_premi_risiko_indikator.csv`): IRATE→REER baseline +0,86 [90%:
    +0,06; +1,37] → VIX di REER +0,95 [+0,05; +1,48] → VIX di semua persamaan domestik **+1,01 [+0,10; +1,44]**.
    Absorpsi −0,16 [68%: −0,22; −0,04] (p95 +0,008, nyaris 90%); inflasi −0,09 [68%: −0,13; −0,02]; PDB tetap tidak
    signifikan. Jadi tanda moneter Hamilton kokoh, dan sedikit lebih tajam dengan risiko global di persamaan domestik.
- **Keputusan:** baseline 2026 **tidak diubah**. Kanal utama VIX tidak signifikan dan tidak mengubah HD 2024–2026.
  Varian "VIX di semua persamaan domestik" dicatat sebagai spesifikasi kekokohan untuk tanda transmisi moneter, dan
  dipertimbangkan sebagai baseline bila blok keuangan ditambahkan (BVAR, karena parameter bertambah 15). 24 keluaran
  lain identik byte-per-byte dengan 26/10.

**Kanal energi: COMM dipecah menjadi minyak dan non-minyak (desain a priori 2026-10-28, ditulis sebelum estimasi;
`split_comm`, `energy_runs`).**
- **Motivasi.** HD REER 2024Q1–2026Q2 di baseline: shock REER sendiri −7,3 dari galat −9,0, VIX hanya −0,2 (27/10).
  Indonesia importir neto minyak, tetapi eksportir batu bara, gas, CPO, dan logam. Indeks komoditas agregat (PALLFNF)
  mencampur dua efek terms of trade yang berlawanan arah, sehingga kanal energi bisa tersembunyi di dalamnya. Harga
  minyak naik di 2026Q2 (IMF APSP 78,6 → 96,0 US$/bbl).
- **Data** (IMF PCPS kuartalan, 100·log, de-tren sama dengan COMM): `POILAPSP` (rata-rata Brent/Dubai/WTI) → `OIL`;
  `PNFUEL` (non-BBM: pangan, minuman, bahan baku pertanian termasuk CPO dan karet, logam) → `NONFUEL`; `PCOALAU`
  (batu bara Australia) → `COAL`, hanya untuk uji kepekaan.
- **Spesifikasi.** COMM diganti (`OIL`, `NONFUEL`) di posisi yang sama dalam urutan. Setiap kemunculan COMM sebagai
  regresor (Tabel 4.1/4.2, kontemporer maupun lag) diganti kedua bagiannya. Dengan begitu tidak ada restriksi nol baru
  selain pemecahan itu sendiri. Persamaan `OIL` = persamaan COMM (PDB dunia kontemporer + lag, lag sendiri, dummy
  D_2008Q4 + COVID). Persamaan `NONFUEL` sama, ditambah `OIL` kontemporer dan lag. Minyak ditempatkan lebih dulu karena
  energi masuk ke biaya pupuk dan angkutan serta ke harga CPO lewat biodiesel. Kepekaan: (`OIL`, `COAL`, `NONFUEL`).
- **Tanda a priori.** OIL → TT negatif (importir neto). NONFUEL → TT dan COAL → TT positif. OIL → REER ambigu: TT
  turun menekan kurs riil, tetapi harga BBM yang diatur menahan pass-through ke IHK.
- **Ukuran.** (1) HD REER 2024Q1–2026Q2: kontribusi OIL, NONFUEL, (COAL) dibandingkan dengan shock REER sendiri;
  (2) apakah pemecahan mengecilkan shock REER sendiri; (3) uji F `OIL` (kontemporer + lag) di persamaan REER dan TT;
  (4) episode deskriptif: 2008Q4, 2015Q1 (minyak jatuh), 2022Q2 (minyak melonjak).
- **Aturan keputusan (ditetapkan sebelum hasil).** Kanal energi dianggap menjelaskan depresiasi riil 2024–2026 bila
  kontribusi OIL (ditambah COAL di varian kepekaan) ke galat REER ≥ ¼ galat, dengan tanda sama, di ketiga de-tren.
  Kalau tidak, kesimpulan "shock REER sendiri" bertahan, dan kandidat berikutnya adalah premi Indonesia (CDS/spread
  SBN − UST) di blok keuangan. **Baseline tidak diubah di langkah ini.** Kalau kanal energi lolos, pengguna yang
  memutuskan apakah pemecahan masuk baseline.
- **Hasil (2026-10-28; `output/2026-10-28/svar_energi*.csv`). Aturan a priori tidak terpenuhi.** Kontribusi OIL ke
  galat REER 2024Q1–2026Q2: Hamilton −2,40 dari −10,57 (23%), HP −1,26 dari −2,88 (44%), tren patah −1,02 dari −5,91
  (17%). Dengan batu bara (OIL + COAL): 29%, 44%, dan 13%. Tandanya selalu sama dengan galat (depresiasi) di keenam
  run. Galat HD ikut berubah dengan spesifikasi (jalur deterministik dari 2023Q4), jadi yang dibandingkan adalah
  pangsanya. Galat baseline adalah −7,24; angka −9,0 di PROGRESS 27/10 adalah galat varian VIX (−9,05).
  - Shock REER sendiri mengecil di Hamilton (−7,11 → −5,14; −4,16 dengan batu bara) dan tren patah (−5,61 → −4,02),
    tetapi tidak di HP (−3,52 → −4,08).
  - **OIL → TT tidak sesuai tanda a priori di Hamilton:** +0,13 [90%: −0,49; +0,58]; di HP dan tren patah −0,33/−0,26.
    Uji F OIL di persamaan TT p 0,03–0,06 (tren patah, varian dua bagian: 0,24). NONFUEL → TT +0,71 [90%: +0,14;
    +1,10] dan COAL → TT +0,60 s.d. +0,82 sesuai a priori.
  - **OIL → REER positif di semua run** (+0,39 s.d. +2,05; Hamilton +1,38 [90%: +0,16; +2,24]). Jadi minyak naik →
    apresiasi riil, bukan depresiasi seperti yang diduga untuk importir neto. Efeknya tidak lewat persamaan REER
    langsung (F p 0,28–0,81), melainkan lewat TT, ekspor, dan PDB. Tafsiran (hipotesis): bagi rupiah, minyak berperan
    sebagai faktor siklus komoditas (gas/LNG terindeks minyak, batu bara berkorelasi). Penurunan harga minyak 2024–2025
    ikut menjelaskan depresiasi riil, tetapi tidak cukup besar.
  - Efek samping: IRATE → REER melemah di Hamilton (+0,86 → +0,51 [90%: −0,19; +0,91]). Di HP varian batu bara, tanda
    puzzle berbalik (+0,54).
  - **Keputusan:** baseline tidak diubah. Energi adalah kontributor parsial (13–44% galat; VIX hanya ±3%), tetapi shock
    REER sendiri tetap dominan. Kandidat berikutnya sesuai aturan: premi Indonesia (CDS/spread SBN − UST).

**Event study pengumuman MSCI (2026-10-28; `laut.event`, `output/2026-10-28/event_msci*.csv`; opsi #1).**
- **Data.** Return total harian (Yahoo `adjclose`) EIDO, EEM, ACWI, IHSG, dan plasebo THD/EPHE/EWM/INDA, Okt 2021 s.d.
  27/10/2026. Empat pengumuman MSCI tentang Indonesia (dokumen MSCI primer): 27/1 21:24 GMT, 20/4 20:04 GMT, 23/6
  ±21:40 GMT, dan 15/10 20:40 GMT. Semuanya keluar setelah NYSE dan BEI tutup, jadi hari 0 = hari bursa berikutnya.
  Ditambah dua peristiwa lain (F205, F206): konsultasi free float KSEI (dokumen bertanggal Sep 2025, pasar Jakarta baru
  bereaksi 27/10/2025) dan May 2026 Index Review (12/5; 6 saham Standard + 13 Small Cap Indonesia dihapus).
- **Model.** Model pasar ditaksir di jendela bersih 2024-10-01 s.d. 2025-09-30: EIDO β_EEM 0,65, α −0,13%/hari,
  σ 1,34%. IHSG memakai Dimson (EEM sesi sebelumnya 0,45 + sesi tanggal yang sama 0,14). Pembanding: disesuaikan pasar
  (α = 0, β = 1). Uji: t Brown–Warner dan p empiris (peringkat di antara ±250 jumlah residu bergulir; minimum 0,004).
- **Hasil EIDO (model pasar EEM; log × 100):**

  | Peristiwa (hari 0) | CAR[0] | t | CAR[0,+1] | CAR[0,+5] | Jendela terpanjang |
  |---|---|---|---|---|---|
  | 27/10/2025 konsultasi free float tersiar | −1,7 | −1,3 | −1,8 | +1,0 | [0,+20] +7,0 |
  | 28/1 pembekuan + ancaman FM | −10,9 | −8,1 | −8,6 | −5,1 | [0,+20] −6,8 (p 0,07) |
  | 21/4 pembaruan | −0,1 | −0,1 | −1,1 | −6,8 | [0,+20] −17,7 (t −2,9) |
  | 13/5 May Index Review | −2,9 | −2,2 | −2,9 | −6,4 | [0,+20] −17,1 (t −2,8) |
  | 24/6 MCR 2026 | −3,8 | −2,8 | −2,7 | −6,4 | [0,+20] +6,9 |
  | 16/10 konsultasi Standalone | −14,9 | −11,1 | −18,6 | −6,9 | [0,+7] −9,7 (p 0,004) |

  IHSG (Dimson): 27/10/2025 −2,3 (t −2,0); 28/1 −8,6 (t −7,4); 13/5 −0,9, tetapi [−5,−1] −5,3 (t −2,1, antisipasi
  penghapusan HSC yang sudah diumumkan 20/4); 16/10 −11,7 (t −10,1), [0,+1] −14,7, [0,+5] −5,0. ACWI dan disesuaikan
  pasar memberi hasil yang sama untuk hari 0.
- **Plasebo.** THD, EPHE, EWM, dan INDA: |t| ≤ 2,4 pada hari 0 dan [0,+1] di keenam tanggal. Guncangan Januari dan
  Oktober spesifik Indonesia. Guncangan Juni (t −2,8) dan Mei (t −2,2) hanya sedikit di luar rentang plasebo.
- **Pembalikan.** Oktober: dua pertiga CAR[0,+1] berbalik dalam sepekan. Ini konsisten dengan *overshoot* (Burnham
  dkk.) atau respons kebijakan (sanksi OJK 16/10, langkah BEI 19/10); keduanya belum bisa dipisahkan. Juni berbalik
  penuh dalam 20 hari.
- **April:** reaksi hari 0 nol. Drift [0,+20] −17,7 sebagian berasal dari May Index Review 13/5 (yang sudah
  diumumkan arahnya 20/4) dan jendela pasca-13/5. Jendela itu juga memuat peristiwa non-MSCI, jadi drift tidak bisa
  diatribusikan ke MSCI saja. **BI-Rate terverifikasi 2026-10-30 (F256):** +50 bp pada 20/5 (RDG bulanan) dan +25 bp
  pada 9/6 (RDG Mingguan, di luar jadwal; disertai paket SRBI/hedging swap untuk menarik portofolio asing). Keduanya
  jatuh di jendela [0,+20] peristiwa 13/5. Kenaikan +25 bp pada 18/6 jatuh di jendela [−5,−1] peristiwa MCR 24/6.
  Regulasi ekspor komoditas Mei 2026 belum diverifikasi.
- **Porsi 2026.** Sepuluh hari peristiwa [0,+1] (lima pengumuman 2026) menyumbang −33,8 log-poin AR EIDO (disesuaikan
  pasar −36,1). AR kumulatif 2026 adalah −39,8 (model pasar) atau −71,3 (disesuaikan). Sisanya bergantung pada α
  (−0,13%/hari × 206 hari ≈ −27), jadi yang kokoh adalah besaran hari peristiwa (≈ −34), bukan porsinya. IHSG Dimson:
  −24,6 dari −46,8.
- **SBN non-residen** (DJPPR, Δ posisi Rp T, model rata-rata konstan +0,16 T/hari): tidak ada perubahan abnormal yang
  signifikan (|t| ≤ 1,4). Januari hari 0 −3,5 T (p 0,07); 27/10/2025 hari 0 −4,0 T (t −1,4, p empiris 0,04); Oktober
  2026 [0,+7] −7,4 T (t −1,0). Pada hari pengumuman, asing keluar dari saham, bukan dari SBN.
- **Untuk metode #2 (LP-IV):** AR hari 0/[0,+1] EIDO per peristiwa adalah kandidat seri instrumen guncangan MSCI.
- **Belum:** (1) rupiah (riwayat JISDOR belum diarsip; Yahoo `IDR=X` bisa basi) dan yield SBN (PHEI baru sejak
  20/10/2026); (2) waktu GMT persis dokumen konsultasi Sep 2025; (3) arus asing harian BEI; (4) jendela [0,+20]
  Oktober baru lengkap ±13/11; (5) MSCI November 2026 Index Review sebagai peristiwa berikutnya.
- **Pembaruan 2026-12-23** (`output/2026-12-23/event_msci.csv`, F424; butir (4) dan (5) selesai):
  - **16/10, [0,+20] lengkap:** EIDO −3,8 (p 0,29), IHSG −6,0 (p 0,16). Menggantikan [0,+7] −9,7 di tabel. Setelah 20 hari guncangan tidak lagi
    signifikan, jadi pembalikannya lebih besar daripada yang tampak akhir Oktober.
  - **12/11 (Index Review, BRPT/BRMS keluar):** EIDO hari 0 +3,6 (t 2,7), [0,+1] +5,2, [0,+20] +9,8; IHSG +1,7, +4,2, +6,3. Hari yang sama Wapres
    mengundurkan diri, jadi peristiwa ini tidak bersih dan tidak layak menjadi instrumen MSCI.
  - **Koreksi IHSG:** pencocokan hari libur diperbaiki 22/12 (commit `92aa0e4`). Kode lama mereproduksi keluaran 3/11, jadi bedanya dari kode, bukan
    data. Hari 0 berubah ≤0,1 poin, tetapi jendela panjang bergeser: 13/5 [0,+20] −7,7 → **−12,1** (p 0,09 → 0,01), 21/4 [0,+20] −20,9 →
    **−23,1**, 24/6 [−20,−1] −6,2 → **−8,5**. EIDO tidak terpengaruh.
  - **SBN:** +11,4 T pada 12/11 (t 4,1) adalah setelmen lelang SUN 10/11 (total SBN +35,00 T pada hari yang sama), bukan reaksi MSCI.

**Event study tahap 2: rupiah (desain a priori 2026-10-29, ditulis sebelum estimasi).**
- **Data.** Riwayat penuh JISDOR BI (sejak 20/5/2013) lewat tombol ekspor di halaman JISDOR (`laut.markets
  jisdor-history`). Excel mentah diarsip di `data/raw/markets/bi_jisdor_export/`. Return rupiah =
  **−100·Δlog(JISDOR)**, jadi negatif = rupiah melemah, searah dengan saham. Dengan begitu p empiris satu sisi (bawah)
  dan tanda CAR bisa langsung dibandingkan dengan EIDO/IHSG.
- **Faktor pasar = keranjang FX Asia** dari FRED H.10 (kurs *noon buying* New York): KRW, MYR, THB, INR, SGD, TWD
  (`DEXKOUS`, `DEXMAUS`, `DEXTHUS`, `DEXINUS`, `DEXSIUS`, `DEXTAUS`), rata-rata sederhana −100·Δlog. PHP tidak
  tersedia di FRED. DXY tidak dipakai karena tidak gratis (ICE) dan karena dolar broad index (`DTWEXBGS`) memuat IDR
  sendiri.
- **Waktu** (dikoreksi 2026-12-23; semula tertulis "ditetapkan pagi hari"). JISDOR = rata-rata tertimbang transaksi 09.00–15.00 WIB, terbit 15.15 (F458). H.10 adalah kurs siang New York (±00.00 WIB hari berikutnya). Jadi
  JISDOR tanggal t baru memuat informasi H.10 tanggal AS t−1. Untuk itu dipakai **Dimson** dengan struktur yang sama
  seperti IHSG: `ASIAFX_prev` (sesi H.10 terakhir sebelum t) + `ASIAFX_same` (H.10 tanggal t). Keenam pengumuman
  keluar setelah NYSE tutup (≥ ±03.00 WIB), sebelum jendela transaksi JISDOR hari 0 dibuka, jadi hari 0 sama dengan IHSG.
- **Model.** (a) Dimson keranjang Asia (utama); (b) rata-rata konstan (α saja); (c) disesuaikan pasar (α = 0, β = 1
  ke `ASIAFX_prev + ASIAFX_same`). Jendela estimasi sama dengan tahap 1 (2024-10-01 s.d. 2025-09-30) agar sebanding.
  Catatan: jendela ini memuat guncangan rupiah idiosinkratik (Maret 2025, Agustus–September 2025), sehingga σ bisa lebih
  besar dan t lebih konservatif.
- **Plasebo.** MYR, THB, KRW, dan INR masing-masing diuji terhadap keranjang tanpa dirinya sendiri (*leave-one-out*),
  dengan model Dimson yang sama.
- **Hipotesis a priori.**
  1. Bila pengumuman MSCI adalah guncangan premi risiko Indonesia (ζ, pers. 5.19 disertasi), AR rupiah hari 0 negatif
     (melemah) pada 28/1 dan 16/10, dua peristiwa terbesar di saham.
  2. Besarannya jauh lebih kecil dari saham (|CAR rupiah| < 1/5 |CAR EIDO|) karena BI melakukan intervensi (F211) dan
     karena SBN asing tidak bereaksi (tahap 1).
  3. Bila AR rupiah tidak signifikan (|t| < 2) di kedua tanggal itu, temuan tahap 1 diperkuat: guncangan MSCI terutama
     guncangan **pasar saham**, bukan guncangan aset rupiah secara umum. Itu *tidak* berarti tidak ada tekanan, karena
     tekanan bisa terserap intervensi BI. Event study ini tidak bisa memisahkan keduanya tanpa data intervensi harian
     (tidak publik).
- **Aturan pelaporan.** Laporkan semua model dan semua peristiwa, termasuk yang tidak signifikan. Tidak ada pemilihan
  jendela atau model setelah melihat hasil.
- **Hasil (2026-10-29; `output/2026-10-29/event_msci.csv`, aset `RUPIAH` dan plasebo `MYR/THB/KRW/INR`).**
  - **Data.** JISDOR 20/5/2013–29/10/2026 (3.255 hari; 16 tanggal tumpang tindih dengan arsip harian identik). FRED
    H.10 s.d. 23/10/2026. **JISDOR 28/10/2026 (18.183) adalah yang tertinggi sejak JISDOR terbit** (sebelumnya 18.171,
    8/6/2026; F247).
  - **Model Dimson** di jendela estimasi: β_prev 0,29, β_same 0,49, α −0,04%/hari, σ 0,32%/hari. β_same yang lebih
    besar konsisten dengan JISDOR sebagai rata-rata sesi Asia 09.00–15.00 WIB, sehingga sebagian gerak FX Asia hari yang sama sudah
    termuat.

    | Peristiwa (hari 0) | CAR[0] | t | p | CAR[0,+1] | CAR[0,+5] | Rata-rata konstan [0] | Disesuaikan [0] |
    |---|---|---|---|---|---|---|---|
    | 27/10/2025 free float tersiar | −0,02 | −0,05 | 0,47 | −0,14 | −0,05 | +0,05 | −0,15 |
    | 28/1 pembekuan + ancaman FM | **+0,34** | +1,07 | 0,88 | +0,11 | +0,64 | +0,51 | −0,01 |
    | 21/4 pembaruan | +0,42 | +1,30 | 0,91 | +0,38 | +0,31 | +0,24 | +0,66 |
    | 13/5 May Index Review | +0,27 | +0,85 | 0,81 | −0,52 | −0,52 | +0,14 | +0,59 |
    | 24/6 MCR 2026 | −0,29 | −0,91 | 0,16 | −0,20 | −0,12 | −0,44 | −0,11 |
    | 16/10 konsultasi Standalone | **−0,66** | **−2,06** | **0,025** | −0,62 (t −1,39) | −0,53 | −0,54 (t −1,44) | −0,83 (t −1,88) |

    (Return rupiah terhadap US$, % log; negatif = melemah.)
  - **Plasebo FX** (leave-one-out, hari 0 dan [0,+1], enam tanggal): |t| ≤ 2,44 (MYR 28/1 +2,44; INR 27/10/2025
    −2,08). t rupiah 16/10 (−2,06) **berada di dalam rentang plasebo**.
  - **Penilaian terhadap hipotesis a priori:**
    1. **Sebagian.** 16/10 negatif dan signifikan marginal (p 0,025; ketiga model negatif, t −1,4 s.d. −2,1). 28/1
       **tidak**: rupiah justru menguat relatif terhadap Asia (+0,34), padahal EIDO −10,9.
    2. **Terpenuhi.** |CAR rupiah| / |CAR EIDO| hari 0 = 0,66/14,9 ≈ 4% (Okt); Januari bertanda berlawanan.
    3. Januari tidak signifikan; Oktober di batas dan tidak lebih ekstrem dari plasebo. **Kesimpulan: guncangan MSCI
       terutama guncangan pasar saham.** Rupiah bereaksi kecil, hanya pada Oktober, dan sebesar fluktuasi FX Asia biasa.
       Bersama hasil SBN asing (tahap 1), dampak langsung ke aset rupiah lain kecil pada hari pengumuman. Ini tidak
       menyingkirkan tekanan yang terserap intervensi BI (F211); data intervensi harian tidak publik.
  - **Tafsiran untuk metode #2 dan skenario Fase 4.** Guncangan MSCI sebaiknya masuk sebagai guncangan premi ekuitas,
    bukan guncangan premi risiko rupiah ζ secara langsung. Pelemahan rupiah 2026 (F210) lebih banyak terjadi di luar
    hari pengumuman. Kanal yang perlu diuji adalah arus keluar bertahap (outflow harian BEI) dan minyak/FFR, bukan hari
    pengumuman itu sendiri (inferensi, belum diuji).
  - **Keterbatasan.** (1) H.10 baru s.d. 23/10. Sampel FX dipotong di tanggal H.10 terakhir (`frame`), karena setelah
    itu `ASIAFX_same` akan diisi 0 dan `ASIAFX_prev` mengulang nilai 23/10. Jendela Oktober [0,+5] (16–23/10) lengkap;
    [0,+20] baru 6 hari. Jalankan ulang setelah FRED memperbarui H.10 (mingguan). (2) Jendela estimasi memuat guncangan rupiah idiosinkratik 2025,
    sehingga σ (0,32%) bisa melebihi σ "normal" dan t menjadi konservatif. (3) JISDOR adalah rata-rata transaksi
    harian, bukan penutupan (dikoreksi 2026-12-23): reaksi hari 0 terbagi ke hari 0 dan +1, dan rata-rata harian membuat return berurutan berkorelasi.

**Kanal premi Indonesia: data tahap 2 dan desain a priori (2026-11-01, ditulis sebelum estimasi).**
- **Data.** `laut.sbn_benchmark` mengambil kuotasi harian Dealer Utama untuk SUN seri benchmark dari DJPPR ("Daftar
  Kuotasi Harga SBN Seri Benchmark"). Cakupannya **2007-03-20 s.d. 2026-10-23** (diperbarui mingguan), tenor 10 th
  4.738 hari. Sebagai cek, yield dihitung ulang dari harga bersih, kupon semesteran, dan bunga berjalan:
  - |selisih| median 0,005 pp dan p99 0,011 pp;
  - 6 hari 10 th tidak konsisten (2–4/1/2008, 31/12/2008, 5/1/2009, 27/3/2015), jadi dibuang dari rata-rata bulanan;
  - lonjakan Okt–Nov 2008 (puncak 21,48% pada 28/10/2008) konsisten dengan harganya, jadi dipertahankan. Filter median
    bergulir yang sempat dicoba membuang hari-hari itu, jadi tidak dipakai.

  Sel rusak lain di file sumber dicatat di kode (`SEL_RUSAK`, `KOREKSI_TANGGAL`). Hasil bulanan:
  `data/processed/sun10y_bulanan.csv` (rata-rata dan akhir bulan).
- **Temuan sampingan: OECD STES untuk Indonesia adalah posisi akhir bulan, bukan rata-rata.** Akhir bulan DJPPR vs
  OECD 2012–2024 (n = 156): korelasi 0,999, selisih rata-rata 0,001 pp, maks 0,17 pp (2022-10). Rata-rata bulanan
  DJPPR vs OECD: korelasi 0,978, maks 0,55 pp (2013-06). BI SSKI Tabel 15 (akhir bulan 2021–2024, "rata-rata tengah
  kuotasi Dealer Utama") berbeda ≤ ±0,06 pp dari akhir bulan DJPPR. Akibatnya spread tahap 1 (`idn_bond10y − us_gs10`)
  mencampur posisi akhir bulan dengan rata-rata bulanan (GS10). **Mulai sekarang dipakai rata-rata bulanan DJPPR −
  GS10**, sehingga kedua sisi berupa rata-rata bulanan.
- **Sumber yang dicek dan tidak memadai.**
  - ADB AsianBondsOnline: portal data hanya memuat spread 2y–10y dan volatilitas 10y (2006–), tanpa level yield.
  - BI SSKI Tabel 15: akhir bulan hanya 2021–2024, plus akhir tahun 2016–2020.
  - Siaran pers BI "Perkembangan Indikator Stabilitas Nilai Rupiah": dihentikan sejak Maret 2026.
  - CDS 5 th: tetap tanpa riwayat gratis.
- **Cakupan untuk SVAR.** Data kuartalan tersedia 2007Q2–2026Q3. 2007Q1 hanya berisi 20–30/3, jadi dibuang. Irisan
  dengan baseline (2003Q2–2026Q2) adalah **2007Q2–2026Q2, n = 77**. Periode 2003Q2–2007Q1 tidak tercakup.
- **Ukuran premi.**
  - (a) Utama: spread nominal s = SUN 10 th − UST 10 th, rata-rata kuartalan (pp).
  - (b) Kepekaan, varian riil: s − (π_ID − π_US) dengan inflasi IHK y/y. Alasannya, spread nominal memuat selisih
    ekspektasi inflasi; spread 2013–2015 mencapai 5–6 pp ketika inflasi Indonesia 6–8%.
  - (c) Kepekaan: dummy Januari untuk pergantian seri benchmark (jatuh tempo bertambah ±1 tahun).
- **Spesifikasi.** Baseline 2026 ditambah s di blok domestik dengan urutan … IRATE → s → REER.
  - Persamaan s memuat lag semua variabel, ditambah blok luar negeri dan IRATE secara kontemporer.
  - s masuk secara kontemporer hanya di persamaan REER (UIP dengan premi, pers. 5.19) dan masuk sebagai lag di semua
    persamaan domestik. Tidak ada restriksi nol baru di persamaan lain.
  - Pembanding: baseline diestimasi ulang di sampel yang sama (2007Q2–2026Q2), supaya perbedaan tidak berasal dari
    sampel. Tiga de-tren (Hamilton, HP, tren patah) seperti uji energi.
- **Tanda a priori.** Shock s positif → REER turun (depresiasi riil) di dampak; PDB dan absorpsi turun dalam 2–4
  kuartal; IRATE naik atau tetap (BI menahan rupiah). Pengaruh IRATE terhadap s ambigu.
- **Ukuran hasil.** (1) HD REER 2024Q1–2026Q2: kontribusi shock s dibandingkan dengan shock REER sendiri; (2) apakah
  shock REER sendiri mengecil; (3) uji F untuk s (kontemporer + lag) di persamaan REER; (4) episode deskriptif 2008Q4,
  2013Q3, 2015Q3, 2018Q2–Q4, 2020Q1–Q2, 2026Q2.
- **Aturan keputusan (ditetapkan sebelum hasil).** Dengan ukuran (a), kanal premi dianggap menjelaskan depresiasi riil
  2024–2026 bila kontribusi shock s ke galat HD REER ≥ ¼ galat, dengan tanda sama, di ketiga de-tren. Ukuran (b) dan
  (c) hanya dilaporkan sebagai kepekaan, bukan jalan kedua untuk lolos. Kalau aturan tidak terpenuhi, kesimpulan "shock
  REER sendiri" bertahan. **Baseline tidak diubah di langkah ini**; pengguna yang memutuskan.
- **Catatan transparansi.** Desain ini ditulis setelah melihat seri spread deskriptif, tetapi belum ada hasil model.
  Spread nominal Jan–Sep 2026 sebesar 2,0–2,6 pp, dekat titik terendah sampel (2,01 pp; rata-rata 2007–2026 4,9 pp),
  karena UST 10 th berada di sekitar 5%. Jadi secara a priori ukuran (a) kecil kemungkinannya lolos. Penjelasan lain
  tetap terbuka: varian riil, premi ekuitas (event study tahap 1–2), dan arus keluar bertahap.
- **Hasil (2026-11-02; `svar.premium_runs`, `output/2026-11-02/svar_premi_indonesia*.csv`).** Desain di atas tidak diubah
  setelah melihat hasil. Ada tiga detail implementasi mekanis, ditetapkan sebelum run:
  - Karena s masuk dengan 2 lag, awal estimasi efektif adalah **2007Q4 (n = 75)**, bukan 2007Q2 (n = 77).
  - Dummy yang nol di seluruh sampel (D_2005Q4) dibuang (`drop_idle_dummies`), sebab kolom nol membuat X'X singular.
  - Untuk varian riil, IHK AS Oktober 2025 tidak pernah diterbitkan BLS (penutupan pemerintah AS). Bulan itu diisi
    interpolasi log-linear (`build.US_CPI_GAPS`). Perhitungan y/y kini memakai periode, bukan posisi (`build.yoy_pct`),
    supaya kuartal yang hilang tidak menggeser pembanding.

  HD REER 2024Q1–2026Q2 (basis 2023Q4; log poin; `lolos` = |s| ≥ ¼ |galat| dengan tanda sama):

  | De-tren | Varian | Galat | Shock REER sendiri | Eksternal | **Shock s** | Lolos | p F (s di REER) | p LR blok | s→REER h0 | Modulus maks |
  |---|---|---|---|---|---|---|---|---|---|---|
  | Hamilton | tanpa (sampel sama) | −4,85 | −7,26 | +1,45 | – | – | – | – | – | 0,967 |
  | Hamilton | **nominal** | −3,61 | −6,36 | +1,31 | **−0,32** | **tidak** (9%) | 0,49 | 0,18 | −0,33 | **1,015** |
  | Hamilton | riil (b) | −4,62 | −5,66 | +1,10 | −1,42 | ya (31%) | 0,16 | 0,26 | 0,00 | 0,975 |
  | HP | tanpa | +1,01 | −3,54 | +3,19 | – | – | – | – | – | 0,934 |
  | HP | **nominal** | +3,55 | −3,45 | +3,31 | **+0,30** | **tidak** (8%) | 0,44 | 0,018 | −0,39 | 0,950 |
  | HP | riil (b) | +2,41 | −2,60 | +2,78 | −1,10 | tidak (tanda) | 0,30 | 0,14 | −0,28 | 0,920 |
  | Tren patah | tanpa | +0,67 | −3,32 | +4,33 | – | – | – | – | – | 0,969 |
  | Tren patah | **nominal** | +3,31 | −3,40 | +3,50 | **+0,07** | **tidak** (2%) | 0,69 | 0,022 | −0,33 | 0,995 |
  | Tren patah | riil (b) | +1,35 | −3,20 | +4,25 | −1,05 | tidak (tanda) | 0,48 | 0,15 | −0,30 | 1,006 |

  Kepekaan (c), dummy kuartal I untuk pergantian seri benchmark: kontribusi s berubah ≤ 0,05 di ketiga de-tren
  (Hamilton −0,27, HP +0,29, tren patah +0,08).
  - **Aturan keputusan: tidak terpenuhi.** Dengan ukuran utama (spread nominal), shock s menyumbang 2–9% galat REER, jadi
    di bawah ¼ di ketiga de-tren. **Kesimpulan "shock REER sendiri" bertahan dan baseline tidak diubah.** Varian riil
    lolos hanya di Hamilton (31%). Di HP dan tren patah kontribusinya negatif sementara galatnya positif. Sesuai aturan,
    varian riil hanya dilaporkan sebagai kepekaan, bukan jalan kedua untuk lolos.
  - **Ukuran lain.** (2) Shock REER sendiri hanya sedikit mengecil, di Hamilton dari −7,26 ke −6,36 (nominal) atau −5,66
    (riil). (3) s tidak signifikan di persamaan REER (p F 0,44–0,69). Secara gabungan, lewat lag di persamaan domestik, s
    signifikan di HP dan tren patah (p LR 0,018–0,022) tetapi tidak di Hamilton (0,18).
  - **Tanda a priori (nominal).** REER turun di dampak: ya di 3 dari 3 de-tren (−0,33 s.d. −0,39 per 1 SD = 0,39–0,43 pp).
    Absorpsi turun dalam 2–4 kuartal: 3/3. PDB turun: 2/3 (HP tidak). **IRATE "naik atau tetap": tidak terpenuhi**;
    respons di h2–h4 −0,04 s.d. −0,05 pp di 3/3. Pita bootstrap 90% Hamilton di h8: PDB −0,15 [−0,23; −0,04], absorpsi
    −0,11 [−0,17; −0,01], IRATE −0,10 [−0,14; −0,03]. REER berbalik menguat dengan puncak di h7, +0,73 [0,21; 0,93].
  - **Episode** (HD penuh, Hamilton nominal; kontribusi s/galat): 2008Q4 +0,12/−4,71, 2013Q3 −0,86/+0,02, 2015Q3
    −0,73/−4,74, 2018Q2–Q4 −0,6 s.d. −0,9 terhadap galat +1,9 s.d. +2,7, 2020Q1 +1,05/+8,02, 2026Q2 −0,15/−13,29. Di
    Hamilton riil, 2015Q3 −1,34/−5,70 dan 2013Q3 −1,25/−0,51. Spread tidak menjelaskan episode-episode itu dengan tanda
    yang konsisten.
  - **Temuan yang tidak diantisipasi a priori:**
    1. **Spread nominal memuat sikap kebijakan BI.** Shock IRATE 1 SD menaikkan s +0,21 s.d. +0,24 pp di dampak, di 3/3
       de-tren. Di Hamilton, memasukkan s membalik IRATE→REER dari +1,02 (sampel sama tanpa s) ke **−0,73** (pita 90%
       [−1,28; −0,05]), dan modulus terbesar naik ke **1,015 (> 1, eksplosif)**. IRF dan HD jangka panjang varian ini tidak
       bisa diandalkan. Spread SUN − UST 10 th bukan proksi premi murni, karena memuat ekspektasi selisih suku bunga
       kebijakan dan premi jangka.
    2. **Tanda galat REER 2024–2026 bergantung pada de-tren di sampel 2007Q4–.** Hamilton negatif (depresiasi riil di
       bawah jalur deterministik), sedangkan HP dan tren patah positif. Di sampel penuh 2003Q2–, ketiganya negatif (uji
       energi). Jadi "depresiasi riil 2024–2026 yang tak terjelaskan" sebagai galat model hanya kokoh di Hamilton untuk
       sampel pendek ini.
  - **Tafsiran (inferensi, belum diuji).** Premi yang terukur di yield SBN rendah sepanjang 2024–2026 (spread 2,0–2,4 pp),
    sementara REER melemah. Ini sejalan dengan event study: guncangan MSCI adalah guncangan premi ekuitas, bukan premi
    sovereign. Kandidat berikutnya adalah premi ekuitas (AR EIDO/IHSG sebagai instrumen, metode #2), arus keluar bertahap
    (BEI harian), dan CDS bila riwayatnya tersedia. Untuk ζ yang lebih bersih, s bisa diganti residu s setelah
    ekspektasi BI-rate (mis. spread 10 th − 1 th), tetapi itu desain baru yang harus ditulis a priori dulu.
  - **Keterbatasan.** (1) 2003Q2–2007Q1 tidak tercakup. (2) n = 75 untuk 11 persamaan; persamaan s punya 31 regresor (df sisa 44).
    (3) Varian Hamilton nominal eksplosif. (4) Spread kuartalan menyamarkan lonjakan intrakuartal (Okt 2008, Mar 2020).

**Kanal premi ekuitas: desain a priori (2026-11-04, ditulis sebelum data q dihitung; keputusan pengguna 2026-11-02).**
- **Pertanyaan.** Apakah guncangan valuasi saham Indonesia relatif terhadap pasar sebaya, yaitu kanal yang ditunjuk
  event study (guncangan MSCI terutama guncangan pasar saham; tahap 1–2), menjelaskan depresiasi riil 2024Q1–2026Q2 yang
  di baseline jatuh ke shock REER sendiri? Ini sekaligus uji pertama untuk memulihkan variabel ke-11 D&P (harga aset)
  yang dikeluarkan disertasi (hlm. 69, 79).
- **Data (cakupan dicek 2026-11-02; nilai belum dilihat).** Yahoo chart API `interval=1mo&range=max`, harga penutupan
  bulanan dalam **mata uang lokal**: ^JKSE (1990–), ^KS11 (1996–), ^TWII (1997–), ^KLSE (1993–), ^BSESN (1997–). Indeks
  harga, jadi `close` (bukan `adjclose`). ^SET.BK dan PSEI.PS hanya 1 observasi; ^STI bolong (157 bulan sejak 1987), jadi
  tidak dipakai. Kelimanya menutup seluruh sampel baseline **2003Q2–2026Q2**, sehingga sampel tidak terpotong seperti
  kanal spread (2007Q4–).
  - Cek data sebelum model: rata-rata kuartalan ^JKSE bulanan dibandingkan arsip harian `yahoo_ihsg.csv` di periode
    tumpang tindih; bulan kosong atau ganda = error, tidak diisi.
  - Patahan komposisi IHSG 2/11/2026 (F279, `laut.event.BREAKS`) berada di luar sampel (2026Q4).
- **Ukuran premi.**
  - (a) Utama: q_t = rata-rata tiga bulan dalam kuartal dari [100·log IHSG − ¼ Σ_j 100·log P_j], j = KOSPI, TAIEX, KLCI,
    Sensex, bobot sama (tanpa bobot kapitalisasi, supaya tidak ada informasi dari masa depan). q diperlakukan sebagai
    variabel bertren dan di-de-tren dengan metode yang sama dengan variabel lain (Hamilton, HP, tren patah).
  - Alasan mata uang lokal: ukuran USD (IHSG/IDR vs EEM) memuat kurs secara mekanis. Bila q diurutkan sebelum REER,
    ukuran USD akan bias ke arah lolos, jadi tidak dipakai.
  - Alasan relatif terhadap sebaya: faktor ekuitas global/EM (termasuk siklus teknologi) sebagian besar tersaring,
    sehingga q mendekati komponen idiosinkratik Indonesia. Premi global sendiri sudah diuji di blok luar negeri (VIX/BAA,
    2026-10-27).
  - (b) Kepekaan: sebaya tanpa Korea dan Taiwan (q terhadap KLCI dan Sensex saja). KOSPI dan TAIEX didominasi saham
    teknologi (contoh 3/11/2026: keduanya −3,6% karena kekhawatiran AI), sehingga siklus teknologi bisa masuk ke q.
- **Spesifikasi.** Baseline 2026 (`baseline_2026()`) ditambah q di blok domestik dengan urutan … IRATE → q → REER, sama
  dengan kanal spread (`with_premium` dengan variabel lain):
  - Persamaan q memuat lag semua variabel, ditambah blok luar negeri dan IRATE secara kontemporer. Block exogeneity
    tetap: q tidak masuk persamaan luar negeri.
  - q masuk secara kontemporer hanya di persamaan REER (UIP dengan premi, pers. 5.19) dan sebagai lag di semua persamaan
    domestik. Tidak ada restriksi nol baru di persamaan lain.
  - (c) Kepekaan urutan: q terakhir (setelah REER; REER kontemporer di persamaan q, q tidak kontemporer di REER). Guncangan
    bersama dalam kuartal yang sama akan jatuh ke q di urutan utama, jadi urutan utama condong ke arah lolos. Kepekaan ini
    mengukur seberapa besar kecondongan itu.
  - Pembanding: baseline di sampel yang sama, dengan tiga de-tren seperti uji energi dan spread (`STAB_TRENDS`).
- **Tanda a priori.** Shock q positif (saham Indonesia naik relatif terhadap sebaya) → REER naik (apresiasi riil) di
  dampak, karena arus portofolio masuk; absorpsi dan PDB naik dalam 2–4 kuartal (kekayaan dan biaya pendanaan); IRATE
  ambigu (BI bisa menurunkan suku bunga saat rupiah menguat, atau tidak bereaksi).
- **Ukuran hasil.** Sama dengan kanal spread, ditambah satu cek validitas:
  1. HD REER 2024Q1–2026Q2 (basis 2023Q4): kontribusi shock q dibanding shock REER sendiri;
  2. apakah shock REER sendiri mengecil;
  3. uji F untuk q (kontemporer + lag) di persamaan REER, dan uji LR blok untuk q di semua persamaan domestik;
  4. episode deskriptif 2008Q4, 2013Q2–Q3, 2015Q3, 2018Q2–Q4, 2020Q1, **2026Q1** (pembekuan MSCI 28/1), 2026Q2;
  5. **cek validitas (bukan aturan):** inovasi q 2026Q1 harus negatif. Event study memberi CAR EIDO hari 0 28/1 = −10,9%.
     Bila inovasi q 2026Q1 tidak negatif, q kuartalan tidak menangkap guncangan yang mau diuji, dan hasil HD dibaca
     dengan catatan itu.
- **Aturan keputusan (ditetapkan sebelum hasil).**
  - Dengan ukuran (a) dan urutan utama, kanal premi ekuitas dianggap menjelaskan depresiasi riil 2024–2026 bila
    kontribusi shock q ke galat HD REER ≥ ¼ galat, dengan tanda sama, di ketiga de-tren.
  - Varian dengan modulus akar terbesar ≥ 1 (eksplosif, seperti Hamilton nominal di kanal spread) dihitung **tidak
    lolos** untuk de-tren itu, karena HD jangka panjangnya tidak bisa diandalkan.
  - (b) dan (c) hanya kepekaan, bukan jalan kedua untuk lolos. Bila (a) lolos tetapi (c) memberi kontribusi < ¼ galat,
    kesimpulannya ditulis "lolos, bergantung urutan".
  - Diagnostik yang dilaporkan, bukan aturan: perubahan IRATE→REER saat q dimasukkan (kanal spread membaliknya).
  - **Baseline tidak diubah di langkah ini.** Memasukkan q ke baseline (variabel ke-11) juga perlu uji ulang alasan
    pengecualian hlm. 79 dengan data terbaru (porsi aset bank, jumlah investor saham KSEI, porsi asing di SBN F029).
    Pengguna yang memutuskan.
- **Catatan transparansi.** Desain ini ditulis sebelum seri q dihitung. Yang sudah dilihat: cakupan data Yahoo (2/11),
  hasil event study tahap 1–2 (saham bereaksi besar, rupiah dan SBN asing kecil), dan hasil kanal spread (tidak lolos;
  spread memuat sikap BI; Hamilton nominal eksplosif). Aturan modulus dan cek validitas (5) ditambahkan karena pelajaran
  kanal spread, bukan karena hasil q.
- **Keterbatasan a priori.** (1) Sampel kuartalan berakhir 2026Q2, jadi guncangan MSCI Oktober 2026 (2026Q4) di luar
  sampel; hanya peristiwa Januari dan Mei 2026 yang masuk. (2) q relatif memuat beda prospek laba dan pertumbuhan, bukan
  premi murni, seperti spread memuat ekspektasi suku bunga. (3) Indeks mata uang lokal memuat beda inflasi
  antarnegara; de-tren hanya menyerap bagian yang deterministik. (4) Bobot sama untuk empat sebaya bersifat arbitrer.
  (5) n = 93 (2003Q2–2026Q2, sama dengan baseline) untuk 11 persamaan.
- **Implementasi.** Fetcher bulanan Yahoo → arsip `data/raw/markets/yahoo_1mo_<indeks>.csv`; kolom `EQ_REL` di `ch4_levels`
  (`laut.build`); `svar.equity_runs` (analog `premium_runs`) → `output/YYYY-MM-DD/svar_premi_ekuitas*.csv`; test untuk
  konstruksi q dan untuk urutan (a) vs (c).
  - **Tahap data selesai 2026-11-09.** Fetcher dibuat sebagai modul sendiri, `laut.equity`, bukan perluasan
    `event.yahoo_adjusted` (yang harian dan memakai `adjclose`). `EQ_REL` (4 sebaya) dan `EQ_REL_XT` (kepekaan (b)) ada di
    `ch4_levels` 2000Q1–2026Q3. Cek data dibuat lebih ketat dari rencana: close bulanan ^JKSE dibandingkan langsung dengan
    close harian akhir bulan (61 bulan, selisih 0), bukan rata-rata kuartalan. Bulan berjalan tidak diarsip. Test:
    `tests/test_equity.py` (10). Urutan (a) vs (c) diuji di tahap estimasi.
  - **Yang sudah terlihat sebelum estimasi** (dicatat demi transparansi; aturan keputusan di atas tidak diubah): level q
    menurun tajam 2026Q1 (−28,7 → −46,5) dan 2026Q2 (→ −84,1); varian tanpa Korea/Taiwan turun lebih kecil (−33,3 → −39,0 →
    −60,0). Sebagian penurunan q utama 2026 berasal dari reli sebaya teknologi, bukan hanya pelemahan IHSG. Ini kontaminasi
    yang sudah diantisipasi kepekaan (b). Cek validitas (5) memakai inovasi q dari model, bukan perubahan level.
  - Contoh kontaminasi berlawanan arah: 6/11/2026 Kospi −6,0% dan Taiex −4,5% saat IHSG +0,4% (F364, F353), jadi q naik
    tanpa kabar baik tentang Indonesia. Episode ini di 2026Q4, di luar sampel.

**Data direvisi dan sampel sampai 2026Q3 (2026-12-22, `output/2026-12-22/`).** Dua vintage: `docs/data.md`.
- **Baseline tetap** (n = 94, modulus 0,90): keempat tanda moneter sama, IRATE→EXRATE +0,86 → +0,85. Galat REER 2024Q1–akhir
  −7,24 → −10,31, shock REER sendiri −7,11 → −7,55.
- **Putusan a priori utama tetap** (energi dan premi nominal gagal), di jendela asli 2024Q1–2026Q2 maupun s.d. 2026Q3.
- **Yang berubah:**
  - Dummy COMM 2008Q1–Q2: bila replikasi dijalankan di data revisi, HD PDB←WRGDP 0,628 → 0,296 (disertasi 0,735). Temuan ini
    peka vintage dan harus ditulis begitu di paper.
  - Premi riil di Hamilton lolos di jendela 2026Q2, gagal di 2026Q3 (−0,95 dari −7,10).
  - Sampel pendek 2007Q4–, Hamilton, tanpa premi: IRATE→EXRATE +1,02 → −0,77 (akibat revisi, bukan kuartal baru).
  - Kontribusi minyak ke REER berbalik tanda di tren patah (s.d. 2026Q3: +0,22).
  - Tanpa gap COVID, IRATE→PDB menjadi positif dan patahan palsu 2020Q1 melemah (p 0,004 → 0,020).
- **Kanal ekuitas (diestimasi 2026-12-23, blok berikutnya):** **sampel berakhir 2026Q2, sesuai desain 2026-11-04** (keputusan pengguna 2026-12-23, sebelum
  estimasi). `BRIDGE_END` kini 2026Q3, jadi estimasi harus menetapkan akhir sampelnya sendiri, dan baseline pembanding diestimasi ulang di
  sampel yang sama.

**Hasil kanal premi ekuitas (2026-12-23, `svar.equity_runs`, `output/2026-12-23/svar_premi_ekuitas*.csv`).** Sampel
2003Q2–2026Q2 (n = 93), baseline pembanding diestimasi ulang di sampel yang sama. Kontribusi dalam poin log ×100, basis 2023Q4.

  | De-tren | Varian | Galat REER | Shock REER sendiri | Kontribusi q | q/galat | Modulus | Lolos | p F (REER) | p LR blok |
  |---|---|---|---|---|---|---|---|---|---|
  | Hamilton | tanpa | −8,07 | −6,60 | – | – | 0,891 | – | – | – |
  | Hamilton | **(a) utama** | −2,81 | +0,85 | **−3,28** | 1,17 | 0,973 | ya | 0,026 | 0,007 |
  | Hamilton | (b) tanpa Korea/Taiwan | −7,85 | −2,36 | −2,93 | 0,37 | 0,957 | ya | 0,001 | 0,001 |
  | Hamilton | (c) q terakhir | −2,87 | −2,02 | +0,17 | −0,06 | 0,969 | tidak | 0,17 | 0,027 |
  | HP | tanpa | −3,04 | −3,81 | – | – | 0,898 | – | – | – |
  | HP | **(a) utama** | −6,25 | −2,20 | **−3,79** | 0,61 | 0,906 | ya | 0,10 | 0,003 |
  | HP | (b) tanpa Korea/Taiwan | −5,49 | −3,80 | −3,87 | 0,71 | 0,886 | ya | 0,067 | 0,001 |
  | HP | (c) q terakhir | −5,97 | −4,13 | −1,31 | 0,22 | 0,909 | tidak | 0,74 | 0,011 |
  | Tren patah | tanpa | −5,40 | −5,69 | – | – | 0,933 | – | – | – |
  | Tren patah | **(a) utama** | −2,30 | −1,28 | **−2,41** | 1,05 | **1,029** | **tidak** | 0,020 | 0,003 |
  | Tren patah | (b) tanpa Korea/Taiwan | −7,31 | −4,19 | −3,64 | 0,50 | 0,949 | ya | 0,021 | <0,001 |
  | Tren patah | (c) q terakhir | −4,95 | −4,10 | +0,15 | −0,03 | 0,986 | tidak | 0,46 | 0,025 |

  - **Aturan keputusan: tidak terpenuhi, baseline tidak diubah.** Besaran kontribusi q di varian (a) melewati ¼ galat di ketiga
    de-tren, tetapi sistem tren patah eksplosif (1,029), jadi dihitung tidak lolos. Varian (b) memenuhi semua syarat di 3/3, tetapi
    menurut desain hanya kepekaan, bukan jalan kedua.
  - **Hasil bergantung urutan.** Dengan q terakhir (c), kontribusinya di bawah ¼ di 3/3 dan berbalik tanda di Hamilton dan tren
    patah. Andaikan (a) lolos pun, kesimpulannya "lolos, bergantung urutan".
  - **Sumber kontribusi: satu kuartal.** Sampai 2026Q1 kontribusi kumulatif q hanya −0,42 (Hamilton), −0,42 (HP), dan +1,16 (tren
    patah). Sisanya datang di 2026Q2, terutama dari dampak kontemporer (inovasi q −3,5 s.d. −4,6 SD × koefisien dampak
    +0,64 s.d. +0,79; 78–79% kontribusi akhir di Hamilton dan HP). Jadi q tidak menjelaskan jalur depresiasi 2024–2025, dan
    di 2026Q2 data kuartalan tidak bisa membedakan "saham → rupiah" dari guncangan bersama atau "rupiah → saham".
  - **Penyebut berubah.** Memasukkan q menggeser jalur deterministik, sehingga galat REER sendiri berubah (Hamilton −8,07 → −2,81, HP
    −3,04 → −6,25). Rasio q/galat memakai galat model yang memuat q, seperti kanal spread. Terhadap galat baseline
    rasionya 0,41, 1,25, dan 0,45; putusan tidak berubah.
  - **Tanda a priori (a).** REER naik di dampak: 3/3 (Hamilton +0,74, pita 90% [0,15; 0,91]). Absorpsi naik di salah satu horizon
    2–4: 3/3, tetapi kecil. **PDB: tidak terpenuhi di Hamilton** (h4 −0,15 [−0,24; −0,00], h8 −0,35 [−0,39; −0,07]) dan
    mendekati nol di HP dan tren patah. Respons REER di h2–h4 positif di Hamilton dan tren patah, negatif di HP.
  - **Cek validitas (5): terpenuhi untuk (a).** Inovasi q 2026Q1 −1,31, −0,90, −1,20 SD. Untuk (b) −0,60, +0,40, +0,01 SD, jadi q
    tanpa Korea/Taiwan tidak menangkap guncangan Januari 2026 di HP dan tren patah.
  - **Diagnostik IRATE→REER** (puncak |respons| h ≤ 8): Hamilton +0,86 → +0,76, HP −0,72 → +0,56, tren patah −0,68 → −0,63. Tidak ada
    pembalikan ke arah negatif seperti di kanal spread.
  - **Episode** (HD penuh, kontribusi q/galat): 2008Q4 berlawanan tanda antar-de-tren (Hamilton +5,29/−5,57, HP −5,39/−9,44). HD penuh
    tren patah tidak bisa dipakai (galat 2026Q1 +86) karena sistemnya eksplosif.
  - **Pita bootstrap Hamilton condong ke bawah**: titik estimasi q→REER di h5 (+1,85) sedikit di atas persentil 95 (+1,84), gejala
    bias sampel kecil saat akar mendekati satu (0,973).
  - **Tafsiran (inferensi).** Saham relatif dan REER jatuh bersamaan di 2026Q2, tetapi restriksi nol kuartalan tidak mengidentifikasi
    arahnya. Untuk skenario MSCI (Fase 4), koefisien q→REER ini tidak boleh dipakai sebagai efek kausal. Jalan berikutnya adalah
    instrumen eksternal (AR EIDO di tanggal MSCI, metode #2), yang perlu desain a priori baru.
  - **Tafsiran aturan yang ditetapkan di kode sebelum hasil:** "(c) memberi kontribusi < ¼" dinilai seperti (a), yaitu (c) harus
    lolos di ketiga de-tren (`equity_verdict`).

**Instrumen EIDO bagi kanal ekuitas: desain a priori (2026-12-23; disetujui pengguna tanpa perubahan sebelum estimasi).**
- **Pertanyaan.** Di 2026Q2 saham relatif (q) dan REER jatuh bersamaan, dan hasil kanal ekuitas bergantung urutan. Berapa dampak
  guncangan saham Indonesia ke rupiah, λ (persen rupiah per 1 persen saham), bila guncangannya diambil hanya dari pengumuman MSCI?
  Urutan (a) menyiratkan λ = 0,090 (Hamilton), 0,110 (HP), 0,129 (tren patah); urutan (c) memaksakan λ = 0.
- **Proxy-SVAR kuartalan ditolak sebelum dicoba** (hitungan tahap pertama saja: `output/2026-12-23/kelayakan_instrumen_eido.py`).
  - Instrumennya hanya bernilai di tiga kuartal dalam sampel: 2025Q4 −1,7, 2026Q1 −10,9, 2026Q2 −6,8. Peristiwa terbesar (16/10,
    −14,9) jatuh di 2026Q4, di luar sampel.
  - F tahap pertama terlihat memadai (14–17), tetapi tanpa 2026Q2 menjadi **1,4–2,8**. Bobot 64–78% ada di 2026Q2, kuartal yang
    justru mau dijelaskan. Instrumen itu menandai kuartalnya, bukan peristiwanya, dan tiga kuartal tidak bisa merata-ratakan
    guncangan lain. F yang tinggi di sini menyesatkan.
  - Tinjau ulang setelah data 2026Q4 terbit dan setelah keputusan final MSCI (≤30/6/2027, F005).
- **Desain pengganti: λ dari data harian, lalu dibawa ke SVAR.**

**Tahap 1, harian: λ.**
- **Peristiwa utama (5):** 28/1, 21/4, 13/5, 24/6, 16/10/2026 (hari 0). Dikeluarkan: 27/10/2025 (tanggalnya dipilih dari reaksi pasar,
  jadi endogen; hanya kepekaan) dan 12/11/2026 (bersamaan dengan pengunduran diri Wapres).
- **Instrumen z** = AR EIDO hari 0 (model pasar EEM), nol di hari lain. EIDO dipilih karena tidak terkena batas auto rejection
  BEI. EIDO berdenominasi dolar, jadi memuat rupiah secara mekanis; bias ke λ di hari 0 hanya ±0,003.
- **Variabel:** saham = AR IHSG (Dimson EEM, rupiah); hasil = AR rupiah (Dimson FX Asia, JISDOR). λ_H = Σ z·R̄_H / Σ z·Ī_H, dengan
  R̄_H dan Ī_H = rata-rata AR kumulatif hari 0..H. Rata-rata jalur dipakai karena SVAR memakai rata-rata kuartal.
- **Horizon utama H = 5**, dipilih dari daya uji, bukan dari hasil: horizon terpanjang dengan efek minimum terdeteksi (daya 80%, satu
  sisi 5%) di bawah λ terkecil urutan (a), 0,090. Dilaporkan juga H = 0, 1, 10; H = 20 deskriptif saja (jendela April–Mei
  bertumpuk; jendela Oktober melintasi patahan IHSG 2/11 dan peristiwa 12/11).

  | H | 0 | 1 | **5** | 10 | 20 |
  |---|---|---|---|---|---|
  | SE λ di bawah H0 (plasebo) | 0,021 | 0,022 | **0,031** | 0,037 | 0,045 |
  | Efek minimum terdeteksi | 0,053 | 0,054 | **0,078** | 0,093 | 0,111 |

- **Inferensi: randomisasi, bukan HAC.** Selang 90% dari inversi uji bergaya Anderson–Rubin: untuk tiap λ0, Σ z·(R̄ − λ0·Ī)
  dibandingkan dengan 4.000 himpunan tanggal plasebo di jendela estimasi (jarak ≥ 15 hari bursa, seed tetap). Tetap sahih bila
  instrumen lemah. Kepekaan: plasebo dari hari nonperistiwa Okt 2025–Nov 2026, ketika volatilitas bisa lebih tinggi.
- **Identifikasi kedua:** heteroskedastisitas (Rigobon & Sack 2004), hari peristiwa vs hari kontrol. Datanya sama, jadi ini cek
  asumsi, bukan bukti independen.
- **Kepekaan:** *leave-one-out*; z = −1 untuk semua peristiwa; z dari IHSG; dengan 27/10/2025; model rupiah rata-rata konstan.
- **Cek validitas:** hari −5..−1 tidak boleh menunjukkan λ yang berarti; plasebo MYR, THB, KRW, INR.
- **Perancu yang dicatat sebelum estimasi:** RDG BI di dalam H = 5 (19–20/5 dan 20–21/10; jadwal April belum dicek), FOMC 28/10 dan outlook
  Moody's 5/2 di dalam H = 10. λ sudah termasuk respons intervensi BI, jadi bukan dampak "tanpa kebijakan".

**Tahap 2, SVAR: berapa kontribusi q bila λ mengikuti data harian.**
- Koefisien kontemporer q di persamaan REER ditetapkan = λ. Persamaan REER lainnya OLS; residunya menjadi instrumen bagi REER di
  persamaan q, sehingga kedua arah kontemporer diperbolehkan. Sampel 2003Q2–2026Q2, tiga de-tren.
- λ dijalankan dari 0 sampai 0,15 (langkah 0,005). Cek kode: λ urutan (a) dan λ = 0 harus mendekati hasil (a) dan (c); bila kontribusi
  q berbeda > 0,3 poin log, implementasi ditinjau sebelum hasil lain dibaca.
- Keluaran: kontribusi q ke galat REER 2024Q1–2026Q2 di seluruh selang 90% λ, dan **λ\*** = λ terkecil yang memberi kontribusi ≥ ¼ galat.
- Asumsi skala: 1 poin AR rupiah terhadap FX Asia = 1 poin REER, dan 1 poin AR IHSG = 1 poin q.

**Aturan keputusan (diusulkan sebelum estimasi).**
1. **Uji urutan (a):** selisih λ(a) − λ_5 memakai SE gabungan. Bila signifikan (satu sisi 5%) di 3/3 de-tren, koefisien (a) dinyatakan memuat
   guncangan bersama atau arah balik.
2. **Kanal:** *ditolak* bila batas atas selang 90% < λ\* di 3/3; *didukung* bila batas bawah ≥ λ\* di 3/3, tandanya sama, dan modulus < 1
   di seluruh selang; selain itu *tidak konklusif*.
3. **Kekokohan:** bila tanda λ_5 berbalik saat satu peristiwa dikeluarkan, λ ditulis "tidak kokoh" dan hanya dipakai sebagai rentang.
4. Putusan 23/12 (tidak lolos) dan baseline **tidak berubah** apa pun hasilnya.
5. **Pemakaian utama: skenario MSCI Fase 4.** Seluruh selang λ dibawa ke skenario, bukan titik tengahnya, dan koefisien (a) tidak dipakai.

**Transparansi: desain ini tidak buta.** AR rupiah per peristiwa sudah terbit sejak 29/10. Dari tabel itu (CAR kumulatif, bukan rata-rata jalur):
- λ ≈ 0,023 (hari 0), 0,032 ([0,+1]), 0,014 ([0,+5]), jadi hasilnya hampir pasti kecil dan lebih dekat ke (c) daripada ke (a).
- Tanda berbalik tanpa 16/10 di hari 0 (−0,034) dan [0,+5] (−0,032), jadi aturan 3 kemungkinan besar terpicu. 28/1 dan 16/10 memegang 94%
  bobot (N efektif 2,1), dan rupiah bergerak berlawanan arah di keduanya.
- Interpolasi linear antara (c) dan (a) memberi λ\* ≈ 0,02 (Hamilton), 0,01 (HP), 0,03 (tren patah), lebih kecil dari atau setara dengan SE λ.
  **Putusan kanal yang paling mungkin: tidak konklusif.** Untuk aturan 1, selisih harus ≥ 0,08–0,09, di sekitar selisih yang diperkirakan.
- Yang belum dilihat: selang randomisasi, λ rata-rata jalur, identifikasi kedua, dan seluruh Tahap 2.

**Koreksi waktu JISDOR (berlaku juga untuk event study tahap 2).** Dokumen dan `laut.event` semula menulis JISDOR ditetapkan pagi hari; keduanya dikoreksi 2026-12-23. Sejak 5/4/2021
JISDOR adalah rata-rata tertimbang transaksi sepanjang hari yang terbit sore (09.00–15.00, terbit 15.15 WIB; siaran pers BI 23/30/DKom dan halaman informasi kurs BI, F458). JISDOR hari 0 jadi memuat sebagian reaksi hari itu dan sisanya masuk hari +1, alasan tambahan untuk
tidak memakai H = 0. Struktur Dimson tetap berlaku karena H.10 (siang New York) terbit sesudahnya.

**Opsi yang tidak dipilih.** Restriksi tanda naratif (Antolín-Díaz & Rubio-Ramírez 2018): tanda guncangan 2026Q1 dan 2026Q2 sudah terlihat. Menunggu
peristiwa baru (review Februari dan Mei, keputusan Juni 2027): lebih kuat, dan Tahap 1 bisa diulang tanpa mengubah aturan.

**Implementasi (bila disetujui).** `laut.event.passthrough` (λ, selang, kepekaan) → `event_passthrough.csv`; `svar.equity_lambda_runs` →
`svar_ekuitas_lambda.csv`; test: λ buatan pulih dari data simulasi, cakupan selang ±90%, dan kedua ujung Tahap 2.

**Rincian mekanis, ditetapkan setelah persetujuan dan sebelum estimasi.**
- p dua sisi = pangsa himpunan plasebo dengan |S(λ0) − rata-rata plasebo| ≥ |S amatan − rata-rata plasebo|, koreksi +1; urutan z diacak tiap
  himpunan. Selang 90% = λ0 di kisi −1..1 (langkah 0,001) dengan p ≥ 0,10. SE λ = SD S(λ̂) plasebo / Σ z·Ī.
- Hari plasebo di kalender IHSG; seluruh jendelanya di dalam jendela estimasi. Kumpulan plasebo 2026: 1/10/2025–30/11/2026 tanpa hari yang
  jendelanya beririsan dengan jendela peristiwa mana pun.
- Aturan 2 memakai λ\* dari kisi 0..0,15; bila tidak ada λ yang mencapai ¼, λ\* = tak hingga. Selang dievaluasi di batas bawah, titik, batas
  atas, dan semua titik kisi di antaranya.
- Tahap 2 berhenti bila cek kedua ujung melewati 0,3 poin log.

**Rujukan** (metadata dicek di Crossref 23/12; isi lengkap belum dibaca): Stock & Watson 2018 (10.1111/ecoj.12593); Montiel Olea, Stock & Watson 2021
(10.1016/j.jeconom.2020.05.014); Rigobon & Sack 2004 (10.1016/j.jmoneco.2004.02.004); Känzig 2021 (10.1257/aer.20190964); Antolín-Díaz &
Rubio-Ramírez 2018 (10.1257/aer.20161852); Plagborg-Møller & Wolf 2021 (10.3982/ecta17813).

**Hasil instrumen EIDO (2026-12-23, `laut.svar lambda`; `output/2026-12-23/event_passthrough.csv`, `svar_ekuitas_lambda*.csv`).** Desain di atas
tidak diubah setelah melihat hasil. Cek kedua ujung Tahap 2 lolos (selisih ≤ 0,08 poin log, batas 0,3).
- **Tahap 1: λ_5 = 0,016, selang 90% [−0,035; 0,067]** (p untuk λ = 0: 0,55). IHSG turun 10% karena MSCI berarti rupiah rata-rata melemah 0,16%
  selama hari 0–5, dengan rentang menguat 0,35% s.d. melemah 0,67%.

  | H | 0 | 1 | **5** | 10 | 20 |
  |---|---|---|---|---|---|
  | λ | 0,023 | 0,028 | **0,016** | 0,026 | 0,028 |
  | Selang 90% | [−0,01; 0,06] | [−0,00; 0,06] | **[−0,04; 0,07]** | [−0,04; 0,09] | [−0,05; 0,11] |
  | λ heteroskedastisitas | 0,022 | 0,025 | 0,006 | 0,025 | 0,036 |

  - Kepekaan (z = −1, z dari IHSG, dengan 27/10/2025, rata-rata konstan, plasebo 2026): λ 0,010–0,017; semua selang memuat nol.
  - Antisipasi hari −5..−1: rupiah p 0,70, saham p 0,11, jadi tidak ada bukti kuat.
  - **Satu dari empat plasebo FX gagal:** THB 0,084 [0,027; 0,155], p 0,018, lebih besar daripada λ rupiah. MYR, KRW, dan INR negatif dan tidak
    signifikan. Dari empat uji, satu p < 0,05 bisa muncul kebetulan, tetapi hasil ini menunjukkan gerak rupiah di hari MSCI tidak menonjol
    dibanding fluktuasi FX Asia biasa.
- **Tahap 2: kontribusi q ke galat REER 2024Q1–2026Q2.**

  | De-tren | λ = −0,035 | **λ = 0,016** | λ = 0,067 | q/galat (batas bawah; titik; batas atas) | λ\* |
  |---|---|---|---|---|---|
  | Hamilton | +1,40 | **−0,35** | −2,38 | −0,49; 0,12; 0,85 | 0,025 |
  | HP | −0,56 | **−1,60** | −2,81 | 0,09; 0,26; 0,46 | 0,015 |
  | Tren patah | +0,74 | **−0,15** | −1,19 | −0,14; 0,03; 0,30 (modulus 1,003) | 0,060 |

- **Aturan 1 (urutan (a)): tidak terpenuhi, 2 dari 3.** λ(a) melebihi λ_5 secara signifikan di HP (t 1,70) dan tren patah (t 2,12), tidak di
  Hamilton (t 1,53; batas 1,645). Arahnya sama di ketiganya, tetapi urutan (a) belum bisa dinyatakan salah.
- **Aturan 2 (kanal): tidak konklusif.** Selang λ memuat λ\* di ketiga de-tren, jadi data MSCI tidak bisa memutuskan apakah saham menjelaskan
  ≥ ¼ galat REER.
- **Aturan 3: tidak kokoh.** Tanpa 16/10, λ_5 = −0,023; tanpa 28/1, +0,052. λ hanya boleh dipakai sebagai rentang.
- **Putusan 23/12 dan baseline tidak berubah.**
- **Untuk skenario MSCI Fase 4:** pakai seluruh selang [−0,035; 0,067], bukan titik 0,016. Batas atasnya di bawah λ urutan (a) (0,090–0,129), jadi
  koefisien (a) akan melebih-lebihkan dampak langsung. Selang ini hanya mencakup dampak langsung enam hari bursa, termasuk respons
  BI; arus keluar bertahap tidak tercakup dan perlu asumsi sendiri.
- **Yang bisa mengubah kesimpulan:** peristiwa baru (review Februari dan Mei, keputusan ≤30/6/2027). Aturan dan kode tidak perlu diubah.

**Blok fiskal tahap 1: data dan akuntansi utang (2026-12-23, `laut.fiskal`; `output/2026-12-23/fiskal_*`).** Identitas akuntansi, bukan estimasi, jadi tidak
memerlukan aturan a priori. Sumber dan cacat data: `docs/data.md`.
- **Generalisasi pers. (5.13) ke utang pemerintah pusat:** D_t = D_{t−1} + bunga − primer + (E_t/E_{t−1} − 1)·D^{valas}_{t−1} + SFA_t, dibagi PDB nominal
  empat kuartal. Identitasnya eksak; SFA (*stock-flow adjustment*) adalah residu.
- **Bunga/pendapatan 17,6% di 2026Q3** (jumlah empat kuartal). Titik terendah 7,4% (2013Q1); puncak sejak 2004 19,3% (2021Q1), lalu 19,1% (2025Q3) dan 19,0%
  (2026Q1). Di atas 15% selama 14 kuartal berturut-turut sejak 2023Q2, **basis pemerintah pusat**. Ambang S&P (F409) memakai *general government*.
- **Utang/PDB hanya naik 0,9 pp dari 2020Q4 ke 2026Q3**, tetapi komponennya besar (pp PDB):

  | Primer | Bunga | Pertumbuhan riil | Inflasi (deflator) | Kurs | SFA | Total |
  |---|---|---|---|---|---|---|
  | +2,5 | +12,6 | −10,8 | −9,2 | +2,8 | +3,1 | +0,9 |

- **i − g = −3,7 pp di 2026Q3** (bunga efektif 6,0%, PDB nominal +9,7%), karena deflator naik 4,1%, bukan karena pertumbuhan riil (5,4%). Setahun sebelumnya
  −1,2 pp, dan di 2024Q1–Q4 positif (0,0 s.d. 1,3 pp). Dengan yield SUN 10 th 7,16%, selisih marjinalnya −2,6 pp.
- **Selisih yang negatif belum menurunkan rasio.** Keseimbangan primer penstabil −1,35% PDB dan aktualnya −0,19%, jadi rasio seharusnya turun ±1,2 pp dalam
  setahun. Kenyataannya tetap (40,30 → 40,31): pelemahan kurs dan SFA menghabiskan seluruh selisih itu.
- **Kepekaan mekanis:** depresiasi 10% menambah utang/PDB 1,25 pp (porsi valas 30,3%, 2026Q2). SFA rata-rata +0,41 pp per tahun (2011–2025 tanpa 2020, SD 0,47),
  jadi proyeksi dengan SFA nol cenderung terlalu rendah.

**Desain a priori blok fiskal tahap 2 (diusulkan 2026-12-23). Bagian A dan B disetujui pengguna 2026-12-23; B belum dimulai (prasyarat data (1) dan (2) belum ada).** Dua bagian yang berdiri sendiri.

***Bagian A: kanal fiskal di SVAR (saran #3 disertasi).***
- **Pertanyaan:** apakah beban bunga pemerintah menjelaskan depresiasi riil 2024–2026 lewat premi risiko? Di (5.19), ζ bergantung pada d̂ (ULN/PDB). Di sini
  penentunya diganti dengan bunga/pendapatan pemerintah pusat, `FIS`.
- **Ukuran:** `int_rev` (jumlah empat kuartal, %), di-de-tren dengan metode yang sama seperti variabel lain karena (5.19) ditulis dalam gap. Utang/PDB tidak
  dipakai: serinya baru mulai 2010, terlalu pendek untuk 11 persamaan.
- **Sampel:** `int_rev` mulai 2002Q4. Hamilton memakan 11 kuartal dan VAR dua lag, jadi **2006Q1–2026Q3, n = 83**. Baseline dan ketiga de-tren diestimasi ulang di sampel
  itu. Profil bunga 2005 yang lemah masih masuk lewat lag awal dan jumlah empat kuartal 2006Q1–Q3, jadi dilaporkan juga sampel mulai 2007Q2. Tahun 2013 tidak
  bermasalah (yang lemah belanjanya, bukan bunga atau pendapatan).
- **Identifikasi, dua urutan:**
  - (a) *Utama:* … IRATE → FIS → REER. Bunga kuartal ini adalah kupon utang lama, dan dampak langsung kurs kecil sekali: porsi bunga valas 7,1% (F009), sehingga
    depresiasi 1% menaikkan `int_rev` 0,003 pp di kuartal yang sama. Sisi pendapatan migas belum dihitung.
  - (b) *Kedua:* FIS terakhir. Realisasi APBN terbit sesudah bulannya berakhir, jadi pasar bisa saja baru bereaksi di kuartal berikutnya.
- **Restriksi per persamaan:**
  - FIS memuat secara kontemporer semua variabel sebelum dirinya, karena PDB, harga, komoditas, dan suku bunga adalah komponen rasionya; ditambah lag semua variabel.
  - FIS masuk secara kontemporer hanya di REER (UIP dengan premi), dan sebagai lag di semua persamaan domestik.
  - Blok luar negeri tidak berubah. Dummy COVID yang sama dengan REER.
- **Tanda a priori:** guncangan FIS positif → REER turun. Absorpsi turun dan IRATE naik diperkirakan, tetapi tidak dijadikan syarat.
- **Cek validitas persamaan FIS (dibaca lebih dulu):** guncangan COMM dan PDB positif harus menurunkan FIS dalam empat kuartal di 3/3 de-tren. Bila tidak, hasil A ditulis
  "persamaan fiskal tidak teridentifikasi" dan HD-nya tidak ditafsirkan.
- **Aturan keputusan:** sama dengan kanal spread dan ekuitas. Kontribusi FIS ≥ ¼ galat HD REER 2024Q1–2026Q3, tanda sama, 3/3 de-tren, modulus < 1. Bila (a) lolos dan (b)
  < ¼, ditulis "lolos, bergantung urutan". Baseline tidak diubah di langkah ini.
- **Kepekaan (bukan jalan kedua untuk lolos):** `int_tax`; rasio kuartalan yang disesuaikan musiman, karena jumlah empat kuartal menimbulkan autokorelasi buatan.
- **Keluaran yang dipakai apa pun putusannya:** respons FIS terhadap guncangan IRATE, bahan skenario Fase 4 (b) (BI Rate +50 bp).
- **Transparansi, desain ini tidak buta:** `int_rev` sudah terlihat *turun* dari 19,0 ke 17,6 selama 2026, saat rupiah melemah. **Dugaan saya: A tidak lolos.** FIS
  hanya mungkin berperan di 2024–2025.
- **Keterbatasan:** yang diukur adalah realisasi, bukan berita. Rencana anggaran diketahui pasar lebih dulu (Leeper, Walker & Yang), sehingga guncangan FIS bisa salah waktu.

- **Rincian mekanis, ditetapkan setelah persetujuan dan sebelum estimasi (2026-12-23):**
  - *De-tren FIS:* 2002Q4–2026Q3, gap COVID 2020Q1–Q4 seperti variabel lain. Jumlah empat kuartal membawa 2020 ke 2021Q1–Q3, yang tetap ikut menaksir tren
    (dan bergema di 2023Q1–Q3 pada Hamilton). Tidak dikoreksi; dicatat sebagai keterbatasan.
  - *Cek validitas:* "menurunkan dalam empat kuartal" = **rata-rata respons FIS h = 0..4 negatif**, untuk guncangan COMM dan guncangan PDB, urutan (a), 3/3. Rata-rata
    dipakai karena FIS adalah jumlah empat kuartal, dan "negatif di salah satu horizon" terlalu mudah dipenuhi. Dua bacaan lain (h = 4; salah satu horizon)
    dilaporkan tetapi tidak menentukan.
  - *Urutan putusan* (`svar.fiscal_verdict`): validitas gagal → "persamaan fiskal tidak teridentifikasi"; (a) gagal → "tidak lolos"; (b) tidak lolos di 3/3 → "lolos,
    bergantung urutan"; selain itu "lolos". Kepekaan tidak masuk putusan.
  - *Kepekaan, semuanya urutan (a):* `int_tax`; rasio kuartalan bunga/pendapatan, log-nya disesuaikan musiman dengan STL (periode 4, jendela musiman 7, robust); awal sampel 2007Q2.
  - *Akhir sampel tetap 2026Q3* (`FISCAL_END`), bukan `BRIDGE_END`, supaya jendela putusan tidak bergeser saat data bertambah.
  - *Respons terhadap BI Rate:* guncangan IRATE diskalakan ke +50 bp di dampak, h = 0..8, 500 ulangan bootstrap (Hamilton), titik estimasi untuk dua de-tren lain. Jalur IRATE
    sesudah dampak mengikuti model, bukan kenaikan permanen.

***Bagian B: stochastic DSA.***
- **Pertanyaan:** seberapa besar peluang bunga/pendapatan dan utang/PDB melewati ambang sampai 2031Q4? `int_rev` sudah di atas 15%, jadi P(>15%) tidak informatif.
  Yang dilaporkan: **P(kembali <15%)**, **P(>20%)**, P(utang/PDB >60%), dan peluang utang tidak stabil.
- **Mesin:** identitas tahap 1, per kuartal, 2026Q4–2031Q4, 10.000 jalur, seed tetap. Bunga efektif menyesuaikan bertahap ke yield pasar menurut porsi *refixing*.
- **Titik tengah** dari proyeksi resmi (PDB, inflasi, keseimbangan primer). Model hanya memberi sebaran, bukan arah.
- **Dua sumber guncangan:**
  - (B1) vektor residual `baseline_2026` diambil bersama, supaya korelasi PDB, inflasi, suku bunga, dan REER terjaga. Dummy COVID menghapus dua kuartal terburuk, jadi ekornya
    terlalu tipis.
  - (B2) pembanding cara IMF: blok dua tahun dari penggerak utang historis (pertumbuhan, bunga, primer, kurs, inflasi), 2010–2026. COVID ikut.
- **Primer:** jalur resmi tetap, dan sebagai pembanding aturan reaksi terhadap utang (Bohn 1998; Celasun dkk. 2006). **SFA:** rata-rata historis +0,41 pp per tahun, dan nol.
- **Uji sebelum dipakai:** simulasi mundur dari 2015Q4–2023Q4 (9 titik awal, horizon 4 dan 8 kuartal). Pita 80% harus memuat realisasi di ≥ 11 dari 18 pasangan, terpisah untuk
  utang/PDB dan bunga/pendapatan. Bila gagal, fan chart hanya ilustrasi dan peluangnya tidak dikutip di paper.
- **Prasyarat data, dikumpulkan 2026-12-23** (`docs/data.md` "Data bagian B"): (1) profil jatuh tempo dan *refixing*; (2) jalur resmi, tetapi hanya sampai 2029; (3) batas 60% dan
  3% PDB; (4) konversi pemerintah pusat → *general government*.

***Bagian B: keputusan pengguna 2026-12-23*** (melengkapi desain di atas, ditetapkan sebelum simulasi).
1. **2030–2031:** nilai 2029 ditahan. Jalur IMF (F446, basis *general government*) hanya pembanding dan tidak masuk titik tengah. Horizon tetap 2031Q4.
2. ***Refixing* pinjaman 2026Q3:** porsi tersirat akhir 2024 (78,8%), sehingga utang total ≈25,3%. Batas tanpa asumsi 14,9–28,1% dilaporkan sebagai kepekaan.
3. **Titik tengah:** 2027 = UU 26/2026; 2028–2029 = titik tengah rentang KEM-PPKF 2027 Pemutakhiran. Asumsi yield dan kurs resmi sudah lebih optimistis daripada pasar (F399).
4. **Utang valas 2026Q3:** Rp3.160,67 T hasil turunan (F450) mengisi `fiskal.DEBT_NEW`, berlabel "sementara (valas turunan)". Begitu QPSD terbit, angkanya otomatis diganti.
5. **Fase 4 (b):** SBN yang kuponnya dikembalikan BI (Rp309,7 T; dengan terbitan 2022, 349,7 T) dikeluarkan dari paparan BI Rate +50 bp. Belum jelas apakah pos bunga APBN sudah
   neto dari pengembalian itu, dan ini dicatat sebagai keterbatasan.

***Bagian B: rincian mekanis, ditetapkan sebelum simulasi (2026-12-23).*** Mengisi celah desain; tidak mengubah desain atau keputusan pengguna di atas. Pilihan yang perlu
ditinjau pengguna disalin ke `PROGRESS.md`. Kode: `laut.dsa`; test: `tests/test_dsa.py`, ditulis dan di-commit sebelum uji mundur dijalankan.

*Notasi per kuartal t:* y PDB nominal SA; Y = jumlah empat kuartal; D = D^r + D^v utang rupiah dan valas; E kurs akhir kuartal; REV, PB, INT arus; d = D/Y.

1. **Identitas** (sama dengan `fiskal.decompose`): D_t = D_{t−1} + INT_t − PB_t + (E_t/E_{t−1} − 1)·D^v_{t−1} + SFA_t. Pembiayaan baru N_t = INT_t − PB_t + SFA_t dibagi menurut porsi valas di
   titik awal, jadi porsi valas hanya berubah karena kurs.
2. **Bunga:** INT_t = s_q/4 · (i^r_{t−1}·D^r_{t−1} + i^v_{t−1}·D^v_{t−1}); s_q faktor musiman (butir 6).
   - *Dua suku bunga efektif*, supaya depresiasi menaikkan bunga dengan kupon valas yang lebih rendah, bukan dengan rata-rata. i^v_0 = (kupon SBN valas per seri + bunga pinjaman luar negeri LKPP
     setahun) / D^v; i^r_0 = sisa bunga empat kuartal / rata-rata D^r di empat akhir kuartal sebelumnya. Bunga luar negeri 2026 = Jan–Sep (F009) × 4/3.
   - *Refixing:* porsi h = 1 − (1 − ρ)^{1/4} dari utang lama tiap blok berganti ke suku bunga pasar per kuartal, sehingga tepat ρ dalam setahun. Pembiayaan baru positif langsung di suku
     bunga pasar; bila N < 0, pelunasan pada bunga rata-rata. ρ konstan = angka *refixing* resmi utang total di titik awal (2026: 25,3%).
   - *Suku bunga pasar blok rupiah* = yield SUN 10 th + κ. κ = i^r_0 − rata-rata yield masa lalu berbobot (1 − h)^j sampai awal data 2007Q2. κ menampung utang yang lebih murah dari 10 tahun (SKB berbeban
     nol, tenor pendek), sehingga titik awal tidak menimbulkan lonjakan. Blok valas ditahan di i^v_0 karena tidak ada jalur resmi.
3. **Deflator PDB = inflasi IHK** di titik tengah: jalur deflator resmi tidak ada. Akibatnya diketahui: deflator tumbuh 4,1% di 2026Q3 saat IHK ±3%, jadi titik tengah mungkin sedikit terlalu tinggi.
4. **Tahunan → kuartalan.**
   - *PDB riil:* angka resmi = pertumbuhan jumlah setahun. Kuartal dipilih dengan Σ(Δ²y)² minimum (Boot–Feibes–Lisman) menyambung dua kuartal terakhir, dengan jumlah tahunan tepat sama dengan resmi.
   - *Inflasi:* yoy akhir tahun, jadi (1 + π)^{1/4} per kuartal. *Yield:* rata-rata tahun berlaku di keempat kuartal. *Kurs:* rata-rata tahun berlaku di keempat akhir kuartal.
   - *Pendapatan dan primer:* tahun Y+1 memakai nilai Rp APBN/UU, dijadikan rasio terhadap PDB titik tengah; tahun berikutnya % PDB, titik tengah rentang. Rasio ini tetap di semua jalur, jadi pendapatan
     berelastisitas satu terhadap PDB nominal. Jumlah setahun tepat sama dengan angka resmi.
5. **2026Q4 adalah titik loncat, tanpa guncangan;** guncangan mulai 2027Q1. Kuartal ini hampir selesai, dan dengan begitu horizon 4 dan 8 berarti sama seperti di uji mundur (akhir tahun ke akhir tahun).
   - Arus = outlook resmi setahun dikurangi Jan–Sep: pendapatan 3.208 T dan defisit 734,3 T (F262, F094), bunga 582,2 T (F095). Kurs 18.442 (JISDOR 23 Des), yield = rata-rata harian kuartal berjalan (DJPPR).
     PDB riil tumbuh sebesar rata-rata empat kuartal terakhir; inflasi = rata-rata empat kuartal terakhir. SFA = rata-rata.
   - Kewajaran: Desember tersirat (outlook dikurangi Jan–Nov, F395–F396) dilaporkan.
6. **Musiman** (perlu karena rasio memakai jumlah empat kuartal): rata-rata lima tahun kalender penuh terakhir sebelum titik awal, tanpa 2020. Bunga dan pendapatan multiplikatif, primer aditif (% PDB kuartalan).
7. **SFA:** rata-rata tahunan 2011–titik awal tanpa 2020, dibagi empat, dikali Y. Varian: nol.
8. **Dua titik tengah, selalu dilaporkan berdampingan.** *Resmi:* yield dan kurs resmi sejak 2027Q1. *Pasar:* yield 8,12% dan Rp18.442 (23 Des 2026) ditahan sampai 2031Q4; variabel lain sama.
9. **Guncangan** masuk sebagai simpangan dari titik tengah: log PDB riil, log harga, log kurs, yield, primer dan pendapatan (% PDB).
   - *B1:* `baseline_2026` diestimasi dengan data sampai titik awal (de-tren dan sampel berhenti di sana). Baris residual struktural diundi utuh (iid), diskalakan √(n/(n−k)) per persamaan, dimasukkan ke
     dinamika VAR dari simpangan nol. Log kurs = −REER + harga (harga mitra tetap). Simpangan `IRATE` diteruskan satu banding satu ke yield 10 tahun. Primer dan pendapatan tidak diguncang.
     Gap COVID hanya untuk titik awal ≥ 2021Q4; titik awal 2020Q4 memakai SVAR s.d. 2019Q4 karena gap harus diapit data. Dummy yang belum terjadi dibuang.
   - *B2:* blok delapan kuartal berurutan dari enam penggerak, 2010Q1–titik awal: pertumbuhan riil, deflator, Δlog kurs, yield 10 tahun, primer, dan pendapatan, masing-masing dikurangi rata-ratanya
     (primer dan pendapatan per kuartal musiman). **Pendapatan ditambahkan** ke daftar desain, diundi bersama primer, karena ia penyebut salah satu dari dua rasio.
   - 10.000 jalur, seed 20261223, angka acak sama untuk semua varian.
10. **Aturan reaksi (pembanding):** jumlah empat kuartal, primer/PDB_t = a + b·d_{t−4} + c·pertumbuhan_t, 2011Q1–titik awal, tanpa 2020Q2–2022Q4 (F449). Di simulasi primer = resmi + b·(d_{t−4} − d titik tengah),
    supaya titik tengah tetap resmi ("model hanya memberi sebaran"). b dipakai apa adanya walau bertanda salah.
11. **Utang tidak stabil** (cara IMF SRDSF: primer akhir horizon di bawah primer penstabil): d naik selama empat kuartal 2031 di luar efek kurs. Bacaan lain dilaporkan: d(2031Q4) > d(2026Q4).
12. **Peluang** dibaca di 2031Q4, plus tabel per akhir tahun dan "pernah terjadi" 2027Q1–2031Q4. Pita 80% = persentil 10–90.
13. **Uji mundur:** titik awal 2015Q4, …, 2023Q4; varian utama (primer resmi, SFA rata-rata). Pertumbuhan, inflasi, kurs, dan postur Y+1 dari Nota Keuangan Y+1; pendapatan dan primer Y+2 dari NK atau KEM-PPKF.
    Yield: NK sejak edisi 2021; sebelumnya yield teramati di kuartal titik awal, ditahan.
    - *Putusan per guncangan:* B1 dan B2 masing-masing lolos hanya bila **kedua** rasio memuat realisasi di ≥ 11 dari 18. Bila satu rasio gagal, fan chart guncangan itu ilustrasi dan tidak satu pun
      peluangnya ditawarkan untuk paper.
    - *Batas:* data memakai vintage sekarang (revisi PDB, LKPP), dan bentuk SVAR (variabel, Hamilton, tanggal dummy) dipilih dengan informasi 2026. Hanya nilai datanya yang dibatasi. *Refixing* 2022–2023 baru terbit Februari 2025.
    - Diagnostik, bukan jalan kedua untuk lolos: selisih realisasi terhadap median, sebagai ukuran bias proyeksi resmi.
14. **Cek, bukan masukan:** bunga 2027 median dibandingkan dengan UU (Rp650,31 T, F443), dan utang/PDB 2027–2029 dengan rentang KEM-PPKF (F444).
15. **Kepekaan** (satu per satu, dua titik tengah, dua guncangan): ρ 14,9% dan 28,1%; SFA nol; aturan reaksi; jalur IMF (F446: PDB, deflator, primer; pendapatan × 0,880, rasio pendapatan pusat terhadap
    pemerintah umum 2024, F451).
16. **Test:** identitas utang eksak lewat `fiskal.decompose` (residu = SFA); data historis dimasukkan ke mesin menghasilkan kembali stok utang nyata; guncangan nol = titik tengah; total tahunan = angka resmi;
    seed sama = hasil sama; 10.000 jalur; tidak ada data setelah titik awal (hasil tidak berubah bila data sesudahnya diacak).

*Dugaan sebelum hasil:* B1 gagal di bunga/pendapatan, karena SVAR tidak mengguncang pendapatan sementara proyeksi pendapatan 2016–2019 terlalu optimistis. B2 lebih mungkin lolos.

**Rujukan** (metadata dicek di Crossref 23/12; isi lengkap belum dibaca): Blanchard & Perotti 2002 (10.1162/003355302320935043) untuk identifikasi fiskal dengan informasi kelembagaan;
Favero & Giavazzi 2007 (10.3386/w12822) untuk VAR fiskal yang memuat utang; Leeper, Walker & Yang 2009 (10.3386/w14630); Bohn 1998 (10.1162/003355398555793); Celasun,
Debrun & Ostry 2006 (10.5089/9781451863277.001).

**Hasil kanal fiskal, bagian A (2026-12-23, `laut.svar fiskal`; `output/2026-12-23/svar_fiskal*.csv`, `diagnostik_*.csv`).** Sampel 2006Q1–2026Q3 (n = 83).
Aturan dan rincian mekanis di atas tidak diubah setelah melihat hasil.
- **Putusan: persamaan fiskal tidak teridentifikasi. Baseline tidak diubah.** Guncangan PDB harus menurunkan bunga/pendapatan, tetapi di tren patah justru
  menaikkannya. Kesimpulan ini sama di ketiga bacaan cek validitas (rata-rata h = 0..4, h = 4, salah satu horizon). Kolom FIS di bawah = rata-rata respons h = 0..4, pp per 1 SD.

  | De-tren | Varian | FIS ← PDB | FIS ← COMM | Galat REER | Shock REER sendiri | Kontribusi FIS | FIS/galat | Modulus | p F (REER) | p LR blok |
  |---|---|---|---|---|---|---|---|---|---|---|
  | Hamilton | tanpa | – | – | −9,45 | −7,55 | – | – | 0,949 | – | – |
  | Hamilton | **(a) utama** | −0,35 | −0,37 | −8,76 | −6,97 | −0,78 | 0,09 | 0,916 | 0,31 | 0,38 |
  | Hamilton | (b) FIS terakhir | −0,37 | −0,41 | −8,80 | −7,42 | −0,20 | 0,02 | 0,918 | 0,79 | 0,56 |
  | HP | tanpa | – | – | −3,92 | −4,08 | – | – | 0,965 | – | – |
  | HP | **(a) utama** | −0,04 | −0,19 | −3,69 | −4,29 | +0,31 | −0,08 | 0,959 | 0,24 | 0,23 |
  | HP | (b) FIS terakhir | −0,05 | −0,19 | −3,66 | −3,64 | −0,13 | 0,04 | 0,958 | 0,73 | 0,40 |
  | Tren patah | tanpa | – | – | −5,30 | −6,18 | – | – | 0,956 | – | – |
  | Tren patah | **(a) utama** | +0,05 | −0,31 | −5,35 | −6,81 | +0,75 | −0,14 | 0,995 | 0,77 | 0,23 |
  | Tren patah | (b) FIS terakhir | +0,06 | −0,30 | −5,42 | −6,25 | +0,17 | −0,03 | 0,998 | 0,95 | 0,22 |

- **Aturan ¼ juga gagal di 3/3**, jadi putusan "tidak menjelaskan" tidak bergantung pada cek validitas. Sesuai desain, kontribusi FIS di tabel hanya dilaporkan, tidak
  ditafsirkan. Di HP dan tren patah tandanya bahkan berlawanan dengan depresiasi.
- **Sumber kegagalan: respons terhadap PDB lemah, bukan salah tanda yang kuat.** Pita 90%: HP −0,04 [−0,08; 0,01], tren patah +0,05 [−0,04; 0,12]. Respons terhadap COMM jelas
  negatif di 3/3. Data membedakan jalur komoditas → penerimaan, tetapi tidak jalur PDB → penerimaan.
- **Kepekaan:** tidak satu pun varian (`int_tax`, rasio kuartalan SA, mulai 2007Q2) lolos di de-tren mana pun; tren patah selalu gagal validitas.
- **Tanda dampak FIS → REER** sesuai teori di 3/3 (Hamilton −0,58, pita 90% [−0,80; −0,05]), tetapi FIS tidak signifikan di persamaan REER (p 0,24–0,77).
- **Respons FIS terhadap BI Rate +50 bp tidak bisa dipakai sebagai angka skenario Fase 4 (b).** Tandanya berbeda antar-de-tren (pp):

  | De-tren | h = 0 | h = 2 | h = 4 | Pita 90% di h = 4 |
  |---|---|---|---|---|
  | Hamilton | +0,12 | −0,16 | −0,12 | [−0,31; 0,07] |
  | HP | +0,06 | +0,08 | +0,02 | [−0,05; 0,10] |
  | Tren patah (gagal validitas) | +0,16 | +0,25 | +0,26 | [0,04; 0,42] |

  Usul: hitung dampaknya lewat akuntansi (porsi utang yang *refixing* × 50 bp). Datanya sama dengan prasyarat (1) bagian B.
- **Keterbatasan:** jumlah empat kuartal membawa 2020 ke 2021Q1–Q3; realisasi, bukan berita anggaran; 34 parameter untuk 83 observasi di persamaan FIS.

**Hasil uji mundur bagian B (2026-12-23, `laut.dsa uji`; `output/2026-12-23/dsa_uji_*.csv`).** Rincian mekanis di atas tidak diubah setelah hasil terlihat.
- **Putusan: B1 dan B2 sama-sama gagal.** Fan chart hanya ilustrasi, dan peluangnya tidak ditawarkan untuk paper. Jumlah pasangan yang realisasinya di dalam pita 80% (syarat ≥ 11 dari 18):

  | Guncangan | Utang/PDB | Bunga/pendapatan | Putusan |
  |---|---|---|---|
  | B1 (residual SVAR) | 7 | **1** | gagal di keduanya |
  | B2 (blok dua tahun) | 14 | **9** | gagal di bunga/pendapatan |

- Dengan aturan reaksi: B1 7 dan 1, B2 13 dan 9. Dengan SFA nol: B1 3 dan 1, B2 14 dan 9. Putusannya sama di ketiga varian.
- **Penyebab utama: proyeksi resmi, bukan mesin** (diagnostik ditambahkan sesudah hasil, jadi tidak memengaruhi putusan). Bila mesin diberi penggerak yang benar-benar terjadi, galat absolut rata-ratanya
  jauh lebih kecil (pp):

  | Horizon | Utang/PDB: resmi | mesin saja | Bunga/pendapatan: resmi | mesin saja |
  |---|---|---|---|---|
  | 4 kuartal | 2,05 | 0,62 | 2,87 | 0,85 |
  | 8 kuartal | 4,21 | 0,98 | 3,73 | 1,14 |

- **Dua arah kesalahan yang saling menutupi di rata-rata.** Titik awal 2015–2019: pendapatan resmi 0,6–2,6 pp PDB terlalu tinggi di 8 dari 10 pasangan, ditambah COVID. Titik awal 2020–2022:
  pendapatan resmi terlalu rendah 1,2–3,7 pp (pemulihan dan harga komoditas). Karena itu bias median B2 hanya +0,15 pp, tetapi pitanya tetap terlalu sempit.
- **B1 terlalu sempit menurut konstruksinya:** pita bunga/pendapatan 4 kuartal hanya selebar 0,4–0,7 pp, karena SVAR tidak memuat guncangan pendapatan atau primer. Dugaan sebelum hasil benar untuk B1; untuk B2 salah.
- **Pelajaran untuk versi berikutnya (perlu desain dan persetujuan baru):** ketidakpastian proyeksi pendapatan harus menjadi sumber guncangan, mis. galat proyeksi resmi historis (cara Celasun dkk. 2006
  atau pita galat peramal). Menambahkannya sekarang berarti menyetel model setelah melihat hasil, jadi tidak dilakukan.

**Fan chart 2026Q4–2031Q4 (2026-12-23, `laut.dsa`; `output/2026-12-23/dsa_{fanchart,peluang,ringkasan}.csv`, `dsa_fanchart.png`). ILUSTRASI: kedua guncangan gagal uji mundur, jadi peluang di
bawah tidak boleh dikutip di paper.** Dicatat supaya hasilnya bisa diperiksa, bukan sebagai prakiraan.
- **Titik loncat 2026Q4:** utang Rp10.869 T, 41,4% PDB; bunga/pendapatan 18,1%. Desember tersirat dari outlook (dikurangi Jan–Nov, F395–F396): pendapatan 289 T, defisit 270 T, bunga 35 T
  (Oktober 49,6; November 53,1), jadi outlook bunga 582,2 T mungkin sedikit terlampaui.
- **Peluang di 2031Q4, varian utama (%):**

  | Guncangan | Titik tengah | Bunga/pendapatan <15% | >20% | Utang/PDB >60% | Tidak stabil | Median bunga/pendapatan [pita 80%] | Median utang/PDB [pita 80%] |
  |---|---|---|---|---|---|---|---|
  | B1 | resmi | 94 | 0 | 0 | 9 | 13,8 [12,8; 14,8] | 35,3 [33,0; 37,6] |
  | B1 | pasar | 3 | 0 | 0 | 16 | 16,6 [15,5; 17,7] | 36,9 [34,6; 39,3] |
  | B2 | resmi | 65 | 3 | 0 | 16 | 14,0 [11,2; 17,6] | 36,1 [31,2; 42,6] |
  | B2 | pasar | 24 | 18 | 0 | 22 | 17,0 [13,6; 21,3] | 37,8 [32,7; 44,5] |

- **Asumsi titik tengah lebih menentukan daripada guncangan.** Mengganti yield dan kurs resmi dengan level pasar menurunkan P(<15%) dari 65 ke 24% (B2) dan dari 94 ke 3% (B1). Dengan jalur IMF (PDB 5,1–5,2%,
  primer −0,6%), P(<15%) tinggal 2–20% di asumsi yield resmi dan 0–2% di level pasar, sedangkan P(>20%) menjadi 61–71% di level pasar.
- **Kepekaan lain (B2, titik tengah resmi; P(<15%) / P(>20%) / P(tidak stabil)):** *refixing* 14,9% → 66/2/16; 28,1% → 65/2/16; SFA nol → 74/2/12; aturan reaksi → 66/2/17; jalur IMF → 20/21/57.
  Rentang *refixing* tanpa asumsi hampir tidak berpengaruh, karena yield resmi hampir sama dengan bunga efektif rupiah sekarang (6,62%). Di level pasar pengaruhnya lebih besar: 31/12/20 dan 23/19/22.
- **Utang/PDB >60%: 0% di semua varian**, kecuali jalur IMF dengan B2 (0,1–0,4%).
- **Cek bunga 2027 (bukan masukan):** titik tengah Rp626,1 T di asumsi resmi, **−24,2 T (−3,7%)** terhadap UU 650,31 T (F443), dan 641,5 T (−8,8 T, −1,4%) di level pasar. Realisasi terhadap Nota Keuangan juga
  biasanya lebih rendah: −8,0% (2021), −4,8% (2022), −0,3% (2023), −1,8% (2024); pengecualian +8,1% (2018) dan +6,4% (2020).
- **Cek utang/PDB terhadap KEM-PPKF (F444):** model 39,9 / 38,6 / 37,4% di 2027–2029; resmi 40,31–40,64 / 39,90–40,36 / 39,43–40,11%. Selisih 2027 berasal dari PDB: defisit UU menyiratkan PDB Rp27.965 T (±2%, karena
  pembulatan 2,40%), model Rp28.744 T. Sesudah itu rasio resmi turun jauh lebih lambat (±0,5 pp per tahun) daripada yang disiratkan asumsi pertumbuhannya sendiri dengan SFA historis (±1,2 pp).
- **Aturan reaksi:** b = 0,051 (SE 0,015; 52 kuartal, HAC): primer naik 0,05 pp PDB per 1 pp utang/PDB setahun sebelumnya. Bertanda stabil, tetapi terlalu kecil untuk mengubah pita.
- **Keterbatasan:** bunga valas ditahan; SFA tetap; simpangan BI Rate diteruskan penuh ke yield (B1); B1 menganggap tingkat PDB kembali ke tren; B2 hanya punya 60 blok yang tumpang-tindih, jadi pitanya bergerigi.

**Kepekaan awal sampel baseline (2026-12-23, `laut.svar awal`; `output/2026-12-23/svar_awal_sampel*.csv`).** Ditemukan saat estimasi kanal fiskal, tanpa FIS di model.
Keputusan pengguna 2026-12-23: dilaporkan di paper, dan skenario Fase 4 (b) dan (c) dijalankan di beberapa awal sampel.
- **Awal sampel (`svar.START_DATES`):** 2003Q2 (baseline), 2005Q3 (BI rate menjadi acuan), 2006Q1 (kanal fiskal), 2007Q4 (kanal premi Indonesia). Keempatnya sudah dipakai proyek ini
  untuk alasan lain sebelum kepekaan ini diketahui, jadi tidak dipilih dari hasilnya. De-tren tetap 2000Q1–2026Q3.
- **Yang berubah: respons terbesar, bukan bentuk jalurnya.** Indikator lama (|respons| terbesar h ≤ 8, Hamilton) berbalik dari +0,85 (2003Q2) dan +0,52 (2005Q3) ke −0,57 (2006Q1) dan
  −0,80 (2007Q4). Di ke-12 kombinasi (4 awal × 3 de-tren), REER **turun di dampak dan naik di h = 5..8**. Kuartal pembalikannya yang bergeser, antara h = 1 dan h = 5.
- **Respons REER terhadap BI Rate +50 bp (Hamilton; poin log ×100, pita 90%):**

  | h | 2003Q2 | 2005Q3 | 2006Q1 | 2007Q4 |
  |---|---|---|---|---|
  | 0 | −0,29 [−1,23; 0,44] | −0,58 [−1,40; 0,21] | −1,01 [−1,96; −0,20] | −0,71 [−1,66; 0,21] |
  | 4 | +1,43 [0,02; 2,49] | +0,60 [−0,35; 1,49] | +0,20 [−0,70; 1,13] | +0,15 [−1,01; 1,67] |
  | 8 | +0,42 [−0,51; 1,07] | +0,72 [0,10; 1,48] | +0,77 [0,07; 1,32] | +1,48 [0,49; 2,32] |

- **Respons lain (tanda, h):**
  - PDB terhadap BI Rate: negatif kecil di Hamilton (2007Q4 baru sejak h = 6), positif kecil di hampir semua horizon HP dan tren patah. Jadi tandanya bergantung de-tren.
  - BI Rate terhadap depresiasi riil: naik di h = 5..8, 12/12, dan pita 90% Hamilton tidak memuat nol di keempat awal sampel. Inflasi: naik di h = 2..5, 12/12, tetapi
    pita Hamilton memuat nol kecuali di 2007Q4 h = 4.
  - PDB terhadap depresiasi riil: naik di Hamilton, turun di HP dan tren patah. Tandanya tidak teridentifikasi.
- **Episode 2005** (`IRATE_ADJ` 6,7 → 11,5% dan REER +16 poin log, 2005Q2 → 2006Q1) menjelaskan sebagian saja: dengan dummy 2005Q3–Q4 di semua persamaan domestik, indikator Hamilton turun
  dari +0,85 ke +0,42.
- **Aturan skenario Fase 4 (b) dan (c), ditetapkan sebelum skenario dibuat:**
  1. Dijalankan di keempat awal sampel dengan de-tren baseline. Yang dilaporkan adalah rentang titik estimasi dan pita 90% tiap awal sampel, bukan satu angka.
  2. Arah dampak hanya disebut bila tandanya sama di keempat awal sampel pada horizon itu; selain itu ditulis "arah tidak teridentifikasi".
  3. Tanda di HP dan tren patah dilaporkan sebagai kepekaan.
- **Koreksi:** klaim "keempat tanda moneter sesuai teori" di blok baseline memakai |respons| terbesar h ≤ 8 dan hanya berlaku untuk sampel 2003Q2– dengan Hamilton.
- **Draf paragraf paper (EN, bagian *Robustness*):**

  > The response of the real exchange rate to a policy rate shock depends on the start of the sample. With Hamilton-filtered data, the largest response within eight quarters is an
  > appreciation when estimation starts in 2003Q2 or 2005Q3, and a depreciation when it starts in 2006Q1 or 2007Q4. The shape of the response is more stable than its peak: across four start
  > dates and three de-trending methods, the rupiah depreciates in real terms on impact and appreciates from the fifth to the eighth quarter. The timing of the reversal is not robust. After a
  > 50 basis point increase, the response at four quarters ranges from 0.15 to 1.43 log points (×100), and only the 2003Q2 sample yields a 90 per cent band that excludes zero, narrowly. We
  > therefore report policy rate and exchange rate scenarios for all four start dates and make no claim about direction where the signs differ.

**Fase 4, skenario (b) dan (c): rincian mekanis, ditetapkan sebelum dihitung (2026-12-23; `laut.skenario`, `tests/test_skenario.py`).** Aturan pelaporan SVAR = tiga butir di blok "Kepekaan awal sampel baseline".
- **Dua lapisan yang tidak dijumlahkan.** *Akuntansi* menghitung dampak mekanis ke bunga dan utang. *SVAR* memberi respons makro. Respons makro tidak dimasukkan ke akuntansi, karena arah PDB dan inflasi
  berbeda menurut awal sampel atau de-tren.
- ***(b) BI Rate +50 bp, permanen. Akuntansi statis***, posisi 30 Sep 2026, triliun Rp:
  - (A) SBN mengambang yang bunganya ditanggung pemerintah: 501,0 (batas bawah 461,0 bila terbitan 2022 senilai Rp40 T dikeluarkan). (B) SBN rupiah kupon tetap/diskonto jatuh tempo ≤1 tahun: 580,2.
    (C) Pembiayaan baru: SBN neto UU 2027 833,7 (F443) × porsi rupiah stok SBN.
  - *Penerusan* p = 0, 50, 100% dari kenaikan BI Rate ke kupon mengambang dan yield penerbitan. **Ini asumsi, bukan estimasi.** Dampaknya linear, jadi tiap blok juga dilaporkan sendiri dan pembaca bisa memakai p
    berbeda per blok.
  - *Setahun penuh* = p × 0,5% × paparan. *Dua belas bulan pertama* memperhitungkan waktu: (A) sejak tanggal kupon berikutnya per seri; (B) sejak jatuh tempo per seri; (C) terbit merata, jadi ½. SBN mengambang yang jatuh
    tempo dianggap diganti dengan kenaikan yang sama.
  - Rasio terhadap pendapatan (3.435,1 T) dan bunga (650,31 T) UU 2027.
  - *Pembanding resmi, bukan masukan:* Nota Keuangan 2026 Tabel 6.1, SBN 10 tahun +0,1 pp → belanja +1,9 T, jadi +0,5 pp → 9,5 T.
- ***Akuntansi dinamis*** untuk (b) dan (c): mesin `laut.dsa` tanpa guncangan, selisih terhadap titik tengah (resmi dan pasar) di 2027Q4 dan 2031Q4. (b): yield 10 tahun + p × 0,5 pp sejak 2027Q1. (c): kurs × 1,1 sejak
  2027Q1. Ini selisih dua jalur deterministik, jadi tidak bergantung pada pita yang gagal uji mundur.
- ***(c) Depresiasi 10% (Rp/US$ × 1,1). Akuntansi:*** Δ(utang/PDB) = 0,1 × utang valas / PDB, posisi 2026Q3. Δ bunga = 0,1 × bunga valas setahun (kupon SBN valas per seri + bunga pinjaman luar negeri F009 × 4/3). Semua valuta
  dianggap bergerak bersama US$. Bunga/pendapatan dilaporkan dua kali: pendapatan tetap, dan pendapatan naik menurut sensitivitas resmi (NK 2026: +Rp100/US$ → pendapatan +5,3 T, belanja +6,1 T).
- ***SVAR:*** `svar.start_fits` × `START_SHOCKS`, 500 ulangan bootstrap untuk de-tren baseline, h = 0, 1, 2, 4, 8. Satuan (c) = REER −10 poin log: sama dengan depresiasi nominal 10% hanya bila harga belum bergerak. Model linear,
  jadi bisa diskalakan. Kolom `arah` diisi hanya bila tanda sama di keempat awal sampel; `tanda_hp` dan `tanda_kinked` = jumlah awal sampel yang bertanda sama dengan arah itu.

**Hasil skenario (b), BI Rate +50 bp (2026-12-23; `output/2026-12-23/skenario_birate_*.csv`, `skenario_dinamis.csv`, `skenario_svar.png`).**
- **Akuntansi statis, posisi 30 Sep 2026** (triliun Rp; penerusan adalah asumsi):

  | Blok | Paparan | Setahun penuh, 50% | Setahun penuh, 100% | 12 bulan pertama, 100% |
  |---|---|---|---|---|
  | (A) SBN mengambang | 501,0 (461,0) | 1,3 (1,2) | 2,5 (2,3) | 2,1 (1,9) |
  | (B) SBN rupiah jatuh tempo ≤1 tahun | 580,2 | 1,5 | 2,9 | 1,6 |
  | (C) Pembiayaan baru, porsi rupiah | 661,5 | 1,7 | 3,3 | 1,7 |
  | **Jumlah** | **1.742,7** | **4,4** | **8,7** | **5,3** |

  Pada penerusan 0% dampaknya nol. Pada 100%, setahun penuh = **0,25 pp pendapatan** dan 1,3% bunga UU 2027.
- **Pembanding resmi:** NK 2026 (F455) menyiratkan +9,5 T untuk yield +50 bp. Besarnya sebanding dengan 8,7 T di sini, tetapi cakupannya berbeda: angka resmi hanya untuk SBN 10 tahun, angka ini memuat kupon mengambang.
- **Dinamis (permanen sejak 2027Q1, penerusan 100%):** bunga/pendapatan +0,12 pp di 2027 dan **+0,8 pp di 2031Q4**; utang/PDB +0,3 pp di 2031Q4. Pada penerusan 50% kira-kira separuhnya. Dampak besar baru
  datang ketika stok lama berganti.
- **SVAR, empat awal sampel** (Hamilton; rentang titik estimasi; tabel lengkap dengan pita 90% di CSV):

  | Respons | h = 1 | h = 4 | h = 8 |
  |---|---|---|---|
  | REER (poin log; dampak h = 0: turun, −1,01 s.d. −0,29) | −1,53 s.d. 0,36, tidak teridentifikasi | naik, 0,15 s.d. 1,43 | naik, 0,42 s.d. 1,48 |
  | Absorpsi | −0,03 s.d. 0,23, tidak teridentifikasi | turun, −0,27 s.d. −0,10 | turun, −0,37 s.d. −0,12 |
  | PDB | −0,05 s.d. 0,21, tidak teridentifikasi | −0,25 s.d. 0,10, tidak teridentifikasi | turun, −0,31 s.d. −0,12 |
  | Inflasi (pp) | turun, −0,11 s.d. 0,00 | −0,09 s.d. 0,17, tidak teridentifikasi | turun, −0,09 s.d. −0,02 |

  - Rupiah riil melemah di dampak dan menguat di h = 8, sama tandanya di HP dan tren patah (4 dari 4). Hanya 1 (h = 0) dan 3 (h = 8) dari 4 pita 90% yang tidak memuat nol;
    dengan pita terkoreksi bias (Kilian, di bawah) 0 dari 4 di h = 8.
  - **Penurunan PDB dan absorpsi bergantung pada filter Hamilton.** Di h = 8, tanda PDB sama hanya di 1 dari 4 awal sampel HP dan 0 dari 4 tren patah; absorpsi 2 dan 1. Jadi biaya output kenaikan BI Rate tidak bisa
    disebut sebagai temuan.
  - Inflasi turun di h = 8 di 12 dari 12 kombinasi, tetapi kecil dan semua pita memuat nol.

**Hasil skenario (c), depresiasi rupiah 10% (2026-12-23; `output/2026-12-23/skenario_kurs_*.csv`, `skenario_dinamis.csv`, `skenario_svar.png`).**
- **Akuntansi statis, posisi 2026Q3:** utang naik Rp316 T, **utang/PDB +1,23 pp**. Bunga valas setahun 121,8 T, jadi bunga **+12,2 T**.
- **Bunga/pendapatan: tandanya bergantung pada sisi pendapatan.** Pendapatan tetap: **+0,35 pp**. Bila pendapatan ikut naik menurut sensitivitas resmi (+5,3 T per Rp100/US$, jadi +95 T): **−0,16 pp**.
  Belanja menurut tabel yang sama naik 109 T, jadi defisit melebar ±14 T. Rasio bunga/pendapatan saja karena itu bisa menyesatkan untuk skenario kurs.
- Ekstrapolasi sensitivitas resmi ke Rp1.788/US$ (18 kali satuan tabel) memakai asumsi linear milik sumbernya, yang menyebut angkanya "bersifat indikatif".
- **Dinamis (permanen sejak 2027Q1):** utang/PDB +1,15 s.d. +1,22 pp di 2027Q4 dan +0,9 s.d. +1,0 pp di 2031Q4, karena pertumbuhan nominal mengikis tambahannya. Bunga/pendapatan ±0,3 pp sepanjang horizon (pendapatan tetap).
- **SVAR terhadap depresiasi riil 10 poin log, empat awal sampel** (Hamilton; rentang titik estimasi):

  | Respons | h = 1 | h = 4 | h = 8 |
  |---|---|---|---|
  | BI Rate (pp) | turun, −0,29 s.d. −0,05 | **naik, 0,28 s.d. 0,78** | **naik, 0,50 s.d. 0,81** |
  | Inflasi (pp) | turun, −1,64 s.d. −0,07 | **naik, 0,47 s.d. 0,78** | naik, 0,08 s.d. 0,48 |
  | PDB | −0,36 s.d. 0,04, tidak teridentifikasi | naik, 0,01 s.d. 0,79 | naik, 0,27 s.d. 1,14 |
  | Absorpsi | −0,27 s.d. 0,07, tidak teridentifikasi | turun, −0,32 s.d. −0,10 | −0,12 s.d. 0,63, tidak teridentifikasi |

  - **Temuan paling kokoh: BI menaikkan suku bunga sesudah depresiasi riil.** Di h = 8 tandanya sama di 12 dari 12 kombinasi, dan keempat pita 90% Hamilton tidak memuat nol,
    juga dengan pita terkoreksi bias.
  - Inflasi naik di h = 2 dan 4 di 12 dari 12 kombinasi, tetapi hanya 1 dari 4 pita (h = 4) yang tidak memuat nol. Penurunan di h = 1 tidak signifikan di keempat awal sampel.
  - **Kenaikan PDB hanya ada di Hamilton:** 0 dari 4 awal sampel di HP dan 0 dari 4 di tren patah setanda. Arah dampak depresiasi ke PDB tidak disebut sebagai temuan.
- **(b) dan (c) tidak saling lepas:** respons BI Rate di (c) menimbulkan biaya bunga tambahan seperti di (b). Kedua akuntansi tidak menghitungnya, dan tidak dijumlahkan di sini.

**Fase 4, skenario (a) MSCI Standalone dan (d) karhutla berkepanjangan: rancangan a priori (2026-12-23). DISETUJUI pengguna 2026-12-24 (semua saran ▸).** Pilihan yang disarankan ditandai ▸, alternatifnya ada di
tabel keputusan di bawah. Yang sudah terlihat saat menulis: hasil event study, selang λ, respons SVAR skenario (c), dan seri hotspot s.d. 2026Q4. Yang belum: koefisien hotspot mana pun di SVAR.

***(a) MSCI Standalone***
1. **Pertanyaan.** Bila MSCI memutuskan Standalone (≤30 Jun 2027, F005), berapa dampak *langsung* pengumumannya ke rupiah dan makro, dan seberapa besar dampak yang tidak bisa dikatakan oleh data?
2. **Guncangan saham S** ▸ CAR IHSG (Dimson EEM) pengumuman konsultasi Standalone 15/10/2026, satu-satunya peristiwa yang menyebut Standalone: tengah = [0,+5] **−5,1** (p 0,06), berat = [0,+1] **−14,7** (p < 0,01).
   Enam peristiwa lain hanya pembanding.
3. **Antisipasi.** Konsultasi sudah menaikkan peluang Standalone, jadi keputusan hanya membawa sisa dampaknya: S_sisa = S·(1 − π)/π, dengan π = kenaikan peluang yang sudah tercermin di harga sejak 15/10.
   ▸ π = 0,5 sebagai titik (S_sisa = S), 0,25 dan 0,75 sebagai kepekaan. **π adalah asumsi**; tidak ada harga pasar yang mengukurnya.
4. **Saham → rupiah.** Δrupiah = λ × S_sisa untuk **seluruh selang λ [−0,035; 0,067]** (hasil instrumen EIDO, 2026-12-23), dilaporkan sebagai rentang. Titik 0,016 tidak dilaporkan sendiri. Koefisien `EQ_REL` di SVAR tidak dipakai.
5. **Rupiah → makro.** Δrupiah masuk sebagai guncangan REER di 2027Q3, lewat `svar.scaled_response` di keempat `START_DATES`, h = 0..8, dengan aturan pelaporan skenario (b) dan (c). Akuntansi utang diskalakan dari skenario (c).
6. **Kanal yang tidak tercakup λ:** arus keluar bertahap sesudah enam hari bursa. ▸ Tidak diubah menjadi angka rupiah atau yield, karena proyek ini tidak punya taksiran dampak arus ke harga. Ditampilkan dua hal:
   (i) arus keluar US$5,6 mlr (F006) dan US$4,3–13,1 mlr (F156) terhadap cadangan devisa (F388); (ii) tabel satuan: dampak per 10% depresiasi (skenario c) dan per 50 bp (skenario b), supaya pembaca bisa memasukkan asumsinya.
7. **Aturan pelaporan.** Arah disebut hanya bila tandanya sama di seluruh selang λ dan keempat awal sampel. **Selang λ memuat nol, jadi arah rupiah pasti dilaporkan "tidak teridentifikasi".** Nilai skenario ini adalah
   *batas atas* dampak langsung, bukan ramalan. Bila batas itu kecil, kesimpulannya "dampak langsung lewat rupiah terbatas", bukan "Standalone tidak berbahaya".
8. **Pembaruan sesudah keputusan:** CAR keputusan sebenarnya menggantikan S_sisa, aturan lain tetap. Hasil sebelum keputusan disimpan supaya bisa dinilai.

***(d) Karhutla berkepanjangan***
1. **Pertanyaan.** Bila musim kebakaran 2027 seberat 2026, berapa dampaknya ke PDB, inflasi, dan fiskal dibanding musim biasa?
2. **Definisi** ▸ hotspot 2027Q3–Q4 = 2026Q3–Q4, dibanding median kuartal yang sama 2001–2025. Skenario ini gabungan El Niño dan kebakaran; keduanya tidak dipisahkan.
3. **Seri hotspot** ▸ sambungan Terra (2000Q4–2011Q4) → S-NPP (2012Q1–1/11/2026) → NOAA-20 (rasio 1,003, F349), disambung pada tumpang tindih 2012–2021, sebelum pergeseran orbit Terra (F079). Variabel HOT = 100·log(n_veg), dikurangi
   median kuartalnya. Alternatif: Terra dengan koreksi orbit.
4. **Lapisan 1, kalibrasi (utama)** ▸ PDB 2027 −0,13 pp (Bank Dunia, F394) sebagai batas bawah yang bersumber; −0,25 dan −0,50 pp sebagai **asumsi**. Fiskal: belanja tambahan sampai Rp60 T (F262, batas atas karena mencakup banjir)
   lewat `laut.dsa` tanpa guncangan. **Kerugian bukan penurunan PDB:** Rp440 T (F419) dan 1,9–2% PDB 2015 (Bank Dunia 2016, F020) hanya disebut sebagai pembanding.
5. **Lapisan 2, uji ekonometrik.** HOT_t, HOT_{t−1}, HOT_{t−2} sebagai variabel eksogen di persamaan absorpsi, PDB, dan inflasi baseline 2026. Hasilnya menggantikan asumsi lapisan 1 hanya bila **ketiganya** terpenuhi:
   (i) uji F gabungan tiga koefisien p < 0,05 setelah koreksi Holm untuk tiga persamaan, de-tren Hamilton; (ii) tanda dampak kumulatif PDB h = 4 sama di keempat awal sampel dan di minimal dua dari tiga de-tren;
   (iii) tanda itu tidak berubah tanpa 2015Q3–Q4 dan tanpa 2026Q3. Bila gagal: dilaporkan sebagai "tidak terdeteksi", lapisan 1 tetap dipakai.
6. **Daya uji dilaporkan sebelum koefisien dibaca:** simulasi dampak terkecil yang terdeteksi dengan peluang 80%. Hanya ada sekitar empat musim besar (2015, 2019, 2023, 2026) dan produksi kehutanan dan pertanian provinsi terdampak kecil terhadap PDB
   nasional, jadi hasil "tidak terdeteksi" adalah dugaan awal saya dan tidak membuktikan dampaknya nol.
7. **Kepekaan:** indeks ENSO (ONI, NOAA) sebagai kontrol; bila koefisien HOT hilang, hasilnya ditulis sebagai dampak El Niño. Di luar cakupan: kesehatan (F347), kerugian lingkungan, dan dampak ke negara tetangga.

***Keputusan yang diperlukan*** (▸ = saran; cukup dijawab "setuju semua" atau nomor yang diubah)

| No. | Hal | ▸ Saran | Alternatif |
|---|---|---|---|
| a1 | Guncangan saham | CAR 15/10: −5,1 dan −14,7 | rata-rata lima peristiwa instrumen; preseden Yordania −54% |
| a2 | Antisipasi | π = 0,25 / 0,5 / 0,75 | dampak penuh tanpa koreksi antisipasi |
| a3 | Arus keluar bertahap | tidak dikonversi, hanya tabel satuan | asumsikan depresiasi tertentu per US$1 mlr |
| a4 | Waktu | 2027Q3 | 2027Q2 (kuartal keputusan) |
| d1 | "Berkepanjangan" | 2027 mengulang 2026 | berlanjut sepanjang 2027Q1–Q4 |
| d2 | Peran model | kalibrasi utama, SVAR sebagai uji | SVAR utama |
| d3 | Besaran PDB | −0,13 (sumber), −0,25 dan −0,50 (asumsi) | hanya −0,13 |
| d4 | Seri hotspot | sambungan Terra → S-NPP → NOAA-20 | Terra dengan koreksi orbit |

***Rincian mekanis (a) dan (d), ditulis 2026-12-24 sebelum koefisien hotspot atau angka skenario (a) dihitung*** (`laut.skenario`, `laut.skenario_karhutla`). Pengguna menyetujui semua saran ▸ dan pita Kilian
sebagai bawaan paper pada 2026-12-24. Yang ditambahkan di sini hanya hal yang belum ditentukan rancangan.
- **Pita.** Semua respons SVAR skenario (a), (b), dan (c) memakai pita 90% Kilian (500 ulangan) di sekitar titik OLS. (b) dan (c) dihitung ulang dengan pita itu; titiknya tidak berubah.
- **(a) Satuan.** S dibaca dari `event_msci.csv` (IHSG, "Dimson EEM"); λ dari `event_passthrough.csv` (H = 5). λ·S_sisa negatif = rupiah melemah, dalam poin log ×100. Dibaca sebagai perubahan REER, jadi harga dianggap belum
  bergerak, sama dengan skenario (c).
- **(a) SVAR.** Model linear: respons = respons (c) × Δrupiah/(−10). Untuk tiap (S, π) dilaporkan rentang atas kedua ujung λ × empat awal sampel, dan *batas* = |respons| terbesar yang masih ada di dalam pita Kilian.
  Aturan arah butir 7 diterapkan apa adanya.
- **(a) Akuntansi.** Δutang/PDB dan Δbunga = angka skenario (c) × (exp(−Δrupiah/100) − 1)/0,10.
- **(d) Seri HOT.** Harian: Terra s.d. 31/12/2011; S-NPP 20/1/2012–1/11/2026, hari S-NPP yang hilang diisi NOAA-20/1,003 bila ada (sejak 2018-04); NOAA-20/1,003 sesudahnya. Nilai kuartal = rata-rata per hari yang tercakup × jumlah hari
  kuartal. Pengecualian: 2026Q4 = jumlah teramati s.d. 22/12, tidak diekstrapolasi, karena akhir Desember musim hujan. Terra dinaikkan ke satuan S-NPP dengan rata-rata log(S-NPP/Terra) **per kuartal kalender**, 2012Q1–2021Q4.
  HOT = 100·log(nilai) − median 100·log kuartal yang sama 2001–2025. Tidak di-de-tren.
- **(d) Lapisan 1, PDB.** Kehilangan jatuh di 2027Q3–Q4, sama besar, sehingga jumlah PDB riil 2027 turun 0,13 / 0,25 / 0,50%. Utama: pulih penuh di 2028Q1. Kepekaan: tingkat PDB 2028–2031 tetap lebih rendah sebesar persentase tahunan itu.
- **(d) Lapisan 1, fiskal** (`laut.dsa` tanpa guncangan, titik tengah resmi dan pasar). Pendapatan turun sebanding PDB nominal (elastisitas 1); belanja primer dalam rupiah tidak ikut turun, jadi saldo primer turun sebesar kehilangan
  pendapatan ditambah belanja darurat Rp60 T (separuh di 2027Q3, separuh di Q4, tanpa realokasi). Kasus: PDB saja, belanja saja, keduanya. Dilaporkan: selisih utang/PDB, bunga/pendapatan, dan bunga setahun di 2027Q4 dan 2031Q4.
- **(d) Lapisan 2, uji.** HOT_t, HOT_{t−1}, HOT_{t−2} masuk lewat kanal dummy (`with_exog`) ke persamaan absorpsi, PDB, dan inflasi; sampel s.d. 2026Q3.
  - (i) Uji F tiga koefisien per persamaan, Hamilton, awal 2003Q2; Holm atas tiga persamaan. Lolos bila **sedikitnya persamaan PDB** p-Holm < 0,05, karena yang digantikan adalah asumsi PDB. Persamaan lain dilaporkan.
  - (ii) *Dampak kumulatif PDB h = 4* = jumlah pengganda dinamis PDB h = 0..4 terhadap impuls HOT satu kuartal, lewat seluruh sistem. Satu de-tren dihitung setuju bila keempat awal sampelnya bertanda sama dengan baseline
    (Hamilton, 2003Q2). Syarat: sedikitnya dua dari tiga de-tren setuju.
  - (iii) *Tanpa 2015Q3–Q4*: dummy impuls di ketiga persamaan untuk semua kuartal yang memuat HOT 2015Q3–Q4 pada lag 0–2, jadi 2015Q3–2016Q2. *Tanpa 2026Q3*: dummy 2026Q3. Tanda (ii) di baseline harus bertahan di keduanya.
- **(d) Daya uji, dihitung sebelum koefisien dibaca.** Data dibangkitkan dari baseline tanpa HOT (1.000 set, residu diundi) ditambah dampak β·HOT_t di persamaan PDB pada kuartal yang sama saja. Uji F yang sama, pada ambang Holm terketat
  (0,05/3) dan 0,05. β terkecil dengan daya 80% diterjemahkan ke dampak musim 2026 pada rata-rata PDB setahun, supaya bisa dibandingkan dengan −0,13 / −0,25 / −0,50%. Ukuran uji pada β = 0 ikut dilaporkan.
- **(d) Pelengkap, bukan bagian putusan:** dampak musim 2026 menurut lapisan 2 (HOT 2026Q3 dan Q4) pada rata-rata PDB dan inflasi empat kuartal, dengan pita Kilian, di keempat awal sampel. Gunanya menunjukkan rentang yang tidak bisa ditolak data.
- **(d) ENSO:** ONI NOAA (JFM, AMJ, JAS, OND = kuartal I–IV) lag 0–2 ditambahkan ke persamaan yang sama; uji F HOT diulang dengan ONI ada, dan uji F ONI dengan HOT ada.

**Hasil skenario (a), MSCI Standalone, versi sebelum keputusan (2026-12-24; `output/2026-12-24/skenario_msci_{guncangan,svar,arus}.csv`).**
- **Rupiah** (poin log ×100; negatif = melemah), seluruh selang λ [−0,035; 0,067]; π adalah asumsi:

  | S (CAR IHSG 15/10) | π = 0,25 | π = 0,5 | π = 0,75 |
  |---|---|---|---|
  | tengah, −5,1 | −1,02 s.d. +0,54 | **−0,34 s.d. +0,18** | −0,11 s.d. +0,06 |
  | berat, −14,7 | −2,96 s.d. +1,55 | −0,99 s.d. +0,51 | −0,33 s.d. +0,17 |

- **Arah tidak teridentifikasi** untuk semua respons di semua kasus, seperti yang sudah pasti menurut butir 7. Yang informatif hanya batasnya.
- **Batas dampak langsung** (|respons| terbesar di dalam pita Kilian, empat awal sampel): kasus terberat (−14,7; π = 0,25) BI Rate 0,69 pp dan PDB 0,82% di h = 8, inflasi 0,99 pp di h = 1; utang/PDB paling banyak +0,37 pp dan bunga
  +Rp3,7 T. Kasus tengah dengan π = 0,5: BI Rate 0,08 pp, PDB 0,09%, utang/PDB +0,04 pp, bunga +Rp0,4 T.
- **π sama pentingnya dengan ukuran guncangan:** dari 0,75 ke 0,25 batasnya naik sembilan kali. Tidak ada data yang menentukan π.
- **Arus keluar taksiran pihak lain** terhadap cadangan devisa US$147,9 mlr: 5,6 mlr = 3,8%; 4,3–13,1 mlr = 2,9–8,9%. Tidak dikonversi menjadi rupiah atau yield.
- **Bacaan yang benar:** dampak *langsung lewat reaksi harga enam hari bursa* terbatas. Bukan "Standalone tidak berbahaya": arus bertahap, premi risiko, dan reaksi SBN tidak tercakup. Batasnya juga bergantung pada selang λ 90% dan asumsi π,
  jadi bukan batas mutlak.
- **Tabel satuan untuk asumsi pembaca:** per depresiasi 10%: utang/PDB +1,23 pp, bunga +Rp12,2 T, BI Rate +0,50 s.d. +0,81 pp di h = 8. Per BI Rate +50 bp: bunga 0 / 4,4 / 8,7 T pada penerusan 0 / 50 / 100%.

**Hasil skenario (d), karhutla berkepanjangan (2026-12-24; `output/2026-12-24/karhutla_*.csv`).**
- **Daya uji (dihitung lebih dulu):** dampak terkecil yang terdeteksi dengan peluang 80% adalah penurunan PDB setahun **0,73%** (ambang Holm; 0,65% pada 5%). Bila dampak sebenarnya −0,13% (Bank Dunia), peluang mendeteksinya 4%; −0,25% 11%;
  −0,50% 45%. Ukuran uji sedikit di atas nominal (7,2% pada 5%).
- **Lapisan 2 GAGAL di syarat (i):** p uji F 0,97 (absorpsi), 0,44 (PDB), 0,44 (inflasi); p Holm 1,00 di ketiganya. Dilaporkan sebagai **"tidak terdeteksi"**, dan lapisan 1 tetap dipakai. Karena daya uji rendah, ini tidak membuktikan
  dampaknya nol.
- Syarat (ii) dan (iii) terpenuhi: dampak kumulatif PDB negatif di 12 dari 12 kombinasi, juga tanpa musim 2015 dan tanpa 2026Q3. Di HP besarnya hampir nol (−0,00 s.d. −0,25 per 100 poin log HOT; Hamilton −0,67 s.d. −0,86).
- **Pelengkap, bukan putusan.** Dampak musim 2026 pada rata-rata PDB setahun menurut titik estimasi Hamilton −0,27 s.d. −0,41%, dengan satu dari empat pita 90% tanpa nol; HP −0,10 s.d. +0,01%. Keempat *pita* 90% Hamilton memuat ketiga angka kalibrasi (koreksi 24/12: titik estimasinya sendiri tidak mencapai −0,50%).
- **Tanda inflasi tidak terduga:** musim 2026 dikaitkan dengan inflasi yang *lebih rendah* 0,56–0,73 pp (Hamilton; negatif di 12 dari 12 kombinasi, tiga dari empat pita tanpa nol), padahal kenaikan harga pangan karena El Niño menyiratkan tanda sebaliknya.
  Uji F a priori tidak signifikan, jadi ini **bukan temuan**. Tidak diselidiki lebih lanjut supaya tidak mencari spesifikasi setelah melihat hasil.
- **Koreksi sumber (24/12, saat menulis paper; F482):** angka −0,13 pp Bank Dunia adalah dampak **El Niño tanpa kebakaran** (Box A.3 hlm. 26: kebakaran, kesehatan, dan pariwisata tidak tercakup, "likely to be conservative"), untuk El Niño
  yang sedang berlangsung. Di paper dipakai sebagai batas bawah, bukan taksiran dampak karhutla. Rancangan dan angkanya tidak berubah.
- **ENSO:** korelasi HOT–ONI 0,44 (0,73 di kuartal III–IV). Dengan ONI di model, p HOT untuk PDB 0,75, dan ONI sendiri juga tidak signifikan (p 0,10; Holm 0,29). Hotspot dan El Niño tidak bisa dipisahkan di data ini.
- **Lapisan 1, selisih terhadap titik tengah resmi** (PDB pulih di 2028; level pasar hampir sama):

  | Kasus | Utang/PDB 2027Q4 | Utang/PDB 2031Q4 | Bunga/pendapatan 2031Q4 |
  |---|---|---|---|
  | PDB −0,13% saja (sumber: Bank Dunia) | +0,07 pp | +0,01 pp | +0,01 pp |
  | Belanja Rp60 T saja (batas atas) | +0,21 pp | +0,18 pp | +0,07 pp |
  | PDB −0,13% + Rp60 T | **+0,28 pp** | **+0,19 pp** | +0,08 pp |
  | PDB −0,25% (asumsi) + Rp60 T | +0,34 pp | +0,21 pp | +0,08 pp |
  | PDB −0,50% (asumsi) + Rp60 T | +0,47 pp | +0,23 pp | +0,09 pp |

  Bila PDB tidak pulih: +0,31 / +0,42 / +0,66 pp utang/PDB di 2031Q4. Pada −0,13% dampak fiskal terutama berasal dari belanja darurat; pada −0,50% kehilangan PDB sama besarnya di 2027Q4
  (+0,26 pp), lalu hilang bila PDB pulih. Semuanya kecil terhadap rasio 41%. Kehilangan pendapatan −0,13% PDB = Rp4,6 T dengan
  elastisitas 1; sensitivitas resmi (F455) menyiratkan Rp2,7 T.
- **Kelemahan rancangan yang terlihat setelah serinya dihitung** (tidak diubah): simpangan log dari median kuartal memberi bobot besar pada musim sepi. 2014Q1 (145 ribu titik) bernilai 222, lebih tinggi daripada 2015Q3 (453 ribu titik; 129). Ukuran dalam
  satuan jumlah titik atau hanya kuartal III–IV mungkin lebih tepat, tetapi itu desain baru yang perlu ditulis dan disetujui dulu.
- **Sambungan sensor:** simpangan baku log(S-NPP/Terra) sesudah faktor kuartal 0,17; terbesar −0,37 di 2019Q3.

**Pita bootstrap terkoreksi bias (Kilian 1998), bawaan paper sejak 2026-12-24 (2026-12-23; `laut.svar pita`, `output/2026-12-23/svar_pita_{kilian,cakupan}.csv`).** Pada 2026-12-23 hanya opsi.
  **Keputusan pengguna 2026-12-24:** Kilian menjadi pita paper dan skenario (a)–(c) (`skenario.respons_svar`, `naskah.awal_sampel`). Fungsi `bootstrap_irf` sendiri tetap tanpa koreksi, supaya replikasi dan keluaran kanal
  sebelum 24/12 bisa direproduksi. "Bawaan" di bawah berarti persentil sederhana.
- **Metode.** *Bootstrap-after-bootstrap:* bias koefisien struktural (A0 dan lag; restriksi nol tetap nol) ditaksir dari 500 undian, dikurangkan dari estimasi, data dibangkitkan dari model terkoreksi, dan tiap estimasi ulang
  dikoreksi dengan bias yang sama. Koreksi diperkecil sampai modulus < 1. Dipakai lewat `bootstrap_irf(..., koreksi=True)`.
- **OLS mengecilkan persistensi.** Modulus akar terbesar naik dari 0,90 ke 0,95 (awal 2003Q2) dan dari 0,97 ke 0,98 (awal 2007Q4).
- **Pita bawaan terlalu sempit.** Simulasi dari baseline sendiri (120 set data, dua proses pembangkit). Cakupan aktual pita nominal 90%, rata-rata delapan pasangan guncangan × respons:

  | h | 1 | 2 | 4 | 6 | 8 |
  |---|---|---|---|---|---|
  | Bawaan (proses OLS; terkoreksi) | 87; 87% | 87; 86% | 81; 80% | 74; 69% | **73; 64%** |
  | Kilian (proses OLS; terkoreksi) | 87; 87% | 87; 87% | 86; 86% | 86; 84% | **87; 84%** |

  Terburuk: respons BI Rate terhadap rupiah di h = 8, bawaan 25–36%, Kilian 80–83%. Kilian juga belum mencapai 90%.
- **Status 33 dari 256 sel berubah** (4 awal sampel × 8 pasangan × h = 1–8): 26 kehilangan status "tanpa nol", 7 mendapatkannya. Yang menyentuh skenario:
  - (b) Penguatan REER di h = 8: pita tanpa nol **3 dari 4 → 0 dari 4**. Penurunan PDB di h = 8: 2 → 1. Absorpsi di h = 8 tetap 2.
  - (c) **BI Rate naik sesudah depresiasi, h = 8: tetap 4 dari 4.** Di h = 4: 3 → 2. Inflasi h = 4: tetap 1, tetapi awal sampelnya berpindah (2007Q4 → 2003Q2).
- **Saran:** jadikan pita Kilian bawaan di paper, karena pita bawaan mengklaim 90% dan hanya mencakup 64–73% di horizon dua tahun. Disetujui 2026-12-24. Titik estimasi dan putusan kanal (aturan a priori) tidak bergantung pada pita.

**Fase 3 (ekstensi):**
1. **Baseline:** SVAR Bab 4 dengan WRGDPSA volume, filter Hamilton (gap COVID 2020Q1–Q4), `IRATE_ADJ`, pergeseran
   level inflasi 2015Q4 di CPIPI (`baseline_2026()`), sampel 2003Q2–2026Q3, plus uji stabilitas (2005Q3,
   2016Q3, 2020, 2026). Kalau variabel ditambah, pakai **BVAR dengan prior Minnesota** karena sampelnya pendek.
2. **Blok keuangan = variabel ke-11 D&P** (IHSG atau arus portofolio), setelah alasan pengecualiannya diuji ulang.
3. **Lapisan krisis:** event study MSCI (#1) → besaran guncangan → LP / skenario premi risiko (#2) yang dikaitkan ke
   persamaan (5.19). ζ divalidasi dengan proksi pasar dulu.
4. **Lapisan fiskal (saran #3 disertasi):** generalisasi 5.13 ke utang pemerintah + stochastic DSA (#3) dengan
   guncangan dari residual SVAR. Keluarannya probabilitas bunga/penerimaan > ambang.
5. **Credit channel versi 2026:** re-estimasi Bab 5 dengan variabel kelebihan likuiditas eksplisit (saran penguji) dan
   sensitivitas output gap (saran #1).
6. **Robustness:** CaR (#4) untuk risiko ekor arus portofolio; VECM (saran #2).
7. **Untuk paper lanjutan:** TVP/MS (#6), nowcasting (#5), dan model mikrofondasi moneter–fiskal (saran #4).

## Cara melacak informasi baru (bahan `tracker.py`)

| Data | Sumber | Akses | Catatan |
|------|--------|-------|---------|
| Hotspot karhutla | NASA FIRMS: arsip tahunan per negara (2000–tahun lalu) + area API (tahun berjalan) | MAP_KEY ✅ (2026-10-22, 5.000 transaksi/10 menit); arsip tahunan tanpa key | **Country API tidak tersedia** ("Feature currently not available", dicek 2026-10-22), jadi dipakai bbox + poligon provinsi geoBoundaries. DAY_RANGE 1–5 (dikonfirmasi di dokumentasi FIRMS). `src/laut/firms.py`, rincian di `docs/data.md` |
| Tone berita | GDELT DOC 2.0 `api.gdeltproject.org/api/v2/doc/doc`, mode `timelinetone`/`timelinevol` | tanpa key | **Jendela bergulir 3 bulan**, jadi harus diarsipkan harian sejak sekarang ([gdeltdoc](https://pypi.org/project/gdeltdoc/)) |
| Kurs, suku bunga, REER, kredit | BIS (`WS_XRU`, `WS_CBPOL`, `WS_EER`, `WS_TC`) | tanpa key | sudah ada di pipeline (bulanan) |
| ULN | WB QEDS `DT.DOD.DECT.CD.AR.US` | tanpa key | sudah ada (kuartalan) |
| IHSG harian | Yahoo Finance chart API `^JKSE` (tidak resmi) | tanpa key, ✅ diuji 2026-10-20 | Close 16/10 = 5.185,10, cocok dengan BEI. **Close 19/10 kosong (null)**, jadi hari volatil bisa bolong; cek silang dengan berita/BEI. `src/laut/markets.py` |
| Kurs Rp/US$ harian | **JISDOR BI** (`laut.markets` → `bi_jisdor.csv`; riwayat **sejak 2013-05-20** lewat ekspor Excel BI, `laut.markets jisdor-history`); Yahoo `IDR=X` berhenti diarsip 6/11/2026 | tanpa key, ✅ diuji | Halaman BI memuat 10 hari bursa terakhir; ekspor Excel memuat rentang mana pun (server kadang memutus koneksi pertama, jadi dicoba ulang). Yahoo bisa basi berjam-jam (F058), jangan dipakai untuk analisis. Untuk paper, pakai JISDOR atau BIS bulanan |
| Kurs FX Asia harian | FRED H.10 `DEXKOUS`, `DEXMAUS`, `DEXTHUS`, `DEXINUS`, `DEXSIUS`, `DEXTAUS` (`laut.event` → `fred_<id>.csv`) | tanpa key, ✅ diuji | Kurs *noon buying* New York; terbit mingguan dengan jeda ±1 minggu. PHP tidak ada di FRED |
| **Kurva yield SBN (IGSYC) & seri acuan FR/PBS** | **PHEI** `phei.co.id/Data/HPW-dan-Imbal-Hasil` (lembaga penilai harga efek berizin OJK) | tanpa key, ✅ diuji | **Hanya hari valuasi terakhir yang tampil**, jadi harus diarsip harian. HTML mentah disimpan. Riwayat panjang kemungkinan berbayar / atas permintaan |
| **Kepemilikan SBN per investor (termasuk asing), harian** | **DJPPR**: daftar dokumen via `GET api-djppr.kemenkeu.go.id/web/api/v1/page?url=kepemilikansbndomestikyangdapatdiperdagangkan` → `PageContentLive` (`@judul/@deskripsi/@link`) | tanpa key, ✅ diuji 2026-10-20 | 33 dokumen: 2003–2013 bulanan, harian 2014–2024 (Excel) dan 2025–2026 (PDF per bulan, sekarang s.d. 16/10). Nilai nominal, jadi Δ harian ≈ arus, kecuali hari jatuh tempo/penerbitan. `src/laut/djppr.py` → `data/processed/sbn_kepemilikan_harian.csv` (2014-01-02 s.d. terakhir, 3.100 hari; patahan definisi di `docs/data.md`) |
| Net buy/sell asing harian (saham) | BEI (statistik harian) | **belum diuji**; idx.co.id biasanya dilindungi Cloudflare | sementara dari berita (angka antar media sering berbeda, lihat F022) |
| Yield SBN harian/bulanan (riwayat panjang) | **DJPPR "Daftar Kuotasi Harga SBN Seri Benchmark"** (`laut.sbn_benchmark`; daftar dokumen lewat API halaman `daftarkuotasihargasbnseribenchmarkmingguan`); cek silang OECD STES `DF_FINMARK` (`sources.idn_bond10y`, 2012–2024, **posisi akhir bulan**) dan BI SSKI Tabel 15 | tanpa key, ✅ diuji 2026-11-01 | **2007-03-20 s.d. terbaru** (5/10/15/20 th; 7 dan 30 th 2007–2009). Excel 2007–2024, PDF 2025–2026; diperbarui mingguan (hari kerja pertama). Seri benchmark berganti tiap Januari. Pasangan UST: FRED `GS10` (`us_gs10`, rata-rata bulanan). ~~FRED `IRLTLT01IDM156N`~~ 404. Desain kanal premi: blok 2026-11-01 di atas |
| Kualitas udara/CO | Copernicus CAMS (ADS) | akun gratis | pengganti `Satelit.jpeg` (2015) dengan data 2026 bertanggal |

## Yang belum dikerjakan
- ~~Disertasi belum dibaca penuh~~ (selesai 2026-10-21).
- Makalah literatur luar (opsi #1–#8) belum dibaca penuh. Angka-angkanya masih dari abstrak/ringkasan.
- Catão & Pagan (2011) dan Dungey & Pagan (2000, 2009) belum dibaca langsung. Keduanya diperlukan untuk detail
  replikasi Bab 5 (konstruksi ζ, instrumen IV) dan untuk versi D&P 2009 yang memadukan seri stasioner dan
  non-stasioner.
- Data arus keluar pasca-Standalone Argentina 2021, dan studi Greece (DM → EM, 2013) sebagai pembanding.
- Metode valuasi World Bank *Cost of Fire*.
