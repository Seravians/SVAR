# Spesifikasi Model: Zulfadin (2015)

Sumber: `38180_SOURCE01_3_A.pdf`. **Dibaca penuh 2026-10-21**: Bab 1–6, Lampiran 4–4.5, dan daftar pustaka. Versi
2026-10-19 hanya membaca §3.5, §3.7, §4.3–4.4, dan §5.3–5.5. Nomor halaman mengikuti penomoran disertasi; halaman
file PDF = halaman disertasi + 12.

Dokumen terkait: kerangka teori di `docs/kerangka-teori.md`; target replikasi numerik di `docs/target-replikasi/`;
desain ekstensi 2026 di `docs/metode-fase3.md`.

## Ringkasan disertasi

- **Empat tujuan** (§1.2): (1) menilai pentingnya sektor eksternal; (2) menelusuri respons kebijakan moneter terhadap
  shock eksternal dan internal; (3) menguji credit channel sejak kerangka penargetan inflasi (ITF); (4) membandingkan
  beberapa spesifikasi VAR/SVAR sebagai bagian dari *suite of models* bagi pembuat kebijakan.
- **Alasan sampel dimulai 2000** (§1.1, §2.2.1): ekonomi mulai stabil pasca-krisis Asia; UU BI No. 23/1999 memberi
  independensi; ITF implisit sejak awal 2000 dan formal sejak Juli 2005; data kuartalan yang andal untuk SVAR
  ±10 variabel baru tersedia sejak 2000.
- **Rujukan pemodelan:** Dungey & Pagan (2000) untuk Bab 4 dan Catão & Pagan (2011) untuk Bab 5. Landasan teorinya
  model New Keynesian Galí (2008).
- **Klaim kebaruan:** Bab 4 adalah SVAR 10 variabel pertama untuk Indonesia (memakai PDB dunia komposit dan terms of
  trade). Bab 5 adalah SVAR pertama untuk Indonesia yang strukturnya diturunkan eksplisit dari model NK, ditambah ULN
  sebagai penentu premi risiko.

## Bab 3: kerangka empiris dan data

**SVAR** (pers. 3.5–3.12): B₀xₜ = B₁xₜ₋₁ + … + Bₚxₜ₋ₚ + εₜ, dengan E(εε′) = I. Bentuk tereduksi uₜ = B₀⁻¹εₜ.
Identifikasi memakai **restriksi nol pada B₀**, dan estimasinya dengan least squares (Lütkepohl 2005).
IRF = B₀⁻¹C(L), dengan C(L) = A(L)⁻¹.

**Uji stasioneritas** (Tabel 3.1, hlm. 65):

| Variabel | ADF t | KPSS |
|----------|------:|-----:|
| PDB dunia | −3,8382 | 0,0624 |
| Harga komoditas | −2,1940 | 0,1008 |
| Fed Funds | −2,0922 | 0,3306 |
| Terms of trade | −0,6393 | 0,8360 |
| Ekspor riil | −2,5124 | 0,0815 |
| Absorpsi domestik | −3,4259 | 0,0573 |
| PDB riil | −3,0991 | 0,0705 |
| Inflasi IHK | −2,6598 | 0,2660 |
| Suku bunga kebijakan | −1,9511 | 0,6307 |
| REER | −2,4652 | 0,7631 |

Nilai kritis ADF: konstanta −2,9303 (5%) / −2,6029 (10%); konstanta + tren −3,5161 / −3,1882. Nilai kritis KPSS:
konstanta 0,463 / 0,347; konstanta + tren 0,146 / 0,119. Tabel ini tidak menyebut spesifikasi deterministik mana yang
dipakai untuk tiap variabel. **Keputusan:** Bab 4 menghapus tren deterministik dengan regresi tren waktu, sedangkan
Bab 5 memakai Beveridge–Nelson untuk output dan absorpsi. Disertasi mengutip Cochrane (1991): uji akar unit berdaya
rendah di sampel kecil. Catatan: KPSS menolak stasioneritas untuk TT, suku bunga, dan REER, tetapi ketiganya tetap
masuk tanpa differencing.

**Data** (§3.5): PDB dunia = PDB nominal 8 mitra (IMF), disesuaikan musiman, dideflasi dengan deflator PDB (2005=100),
lalu **dikonversi ke miliar rupiah** (lihat temuan di bawah). Bobot BIS 2008–2010, mencakup 81,3% perdagangan.
Komoditas: indeks IMF 2005=100. Fed Funds: FRED. TT = deflator ekspor/impor (BI). Ekspor riil = ekspor nominal ÷
deflator ekspor (BI). Absorpsi = PDB − NX (IMF). IHK: IMF 2005=100, inflasi = 400·log(Pₜ/Pₜ₋₁). Suku bunga: SBI
1 bulan. REER: BIS 2005=100. Bab 5: kredit bank ke swasta (BI) dan ULN/PDB (BI).

## Bab 4: SVAR ekonomi terbuka kecil (Dungey & Pagan 2000)

**Inti teoretis** (pers. 4.1–4.5): IS untuk absorpsi, persamaan biaya (Phillips), aturan suku bunga, UIP riil, dan
identitas PDB. Rinciannya di `docs/kerangka-teori.md` §2. Dibanding D&P (11 variabel), **variabel harga aset
dikeluarkan** (hlm. 69, 79). Alasannya: likuiditas berada di perbankan (rekapitalisasi pasca-krisis); bank menguasai
±80% aset keuangan (IMF FSAP 2010); hanya ±2% penduduk punya rekening saham; dana asuransi dan pensiun <2% PDB;
pemain utama pasar obligasi adalah bank, bukan investor ritel.

**Variabel dan urutan** (hlm. 76). Yₜ = [Y_f,t, Y_d,t]. **TT dan REXPORT masuk blok luar negeri** karena harga
ekspor/impor ditentukan di pasar dunia dan ekspor digerakkan permintaan eksternal.

| # | Kode | Variabel | Blok | Transformasi |
|---|------|----------|------|--------------|
| 1 | WRGDPSA | PDB riil dunia (komposit 8 mitra, dalam rupiah) | luar negeri | 100·log, de-tren linear |
| 2 | COMM | Indeks harga komoditas IMF | luar negeri | 100·log, de-tren linear |
| 3 | FEDFUNDS | Fed Funds Rate (%) | luar negeri | level |
| 4 | TT | Terms of trade (deflator ekspor/impor) | luar negeri | 100·log, de-tren linear |
| 5 | REXPORT | Ekspor riil | luar negeri | 100·log, de-tren linear |
| 6 | RGNESA | Absorpsi domestik riil (PDB − NX) | domestik | 100·log, de-tren linear |
| 7 | RGDPSA | PDB riil | domestik | 100·log, de-tren linear |
| 8 | CPIPI | Inflasi IHK, 400·Δlog P | domestik | level |
| 9 | IRATE | SBI 1 bulan (%) | domestik | level |
| 10 | EXRATE | REER (BIS); naik = apresiasi | domestik | 100·log, de-tren linear |

**Satuan.** Estimasi memakai 100·log. Buktinya Lampiran 4.1: SD LRGDP = 1,03, dan SSR persamaan variabel log =
10⁴ × jumlah kuadrat residu versi log di Gbr 1 Lampiran. Untuk FEDFUNDS, CPIPI, dan IRATE (pp) keduanya sama persis.
Kecocokan berlaku untuk 9 dari 10 persamaan; EXRATE tidak cocok. **Grafik IRF di
teks utama (Gbr 4.2–4.7) memakai satuan log**: kalikan 100 untuk persen. Suku bunga dan inflasi dalam poin persen.
IRF Lampiran 4.2 tampak memakai skala 100·log.

**Sampel dan estimasi:**
- Data 2000Q1–2011Q3. **Sampel estimasi efektif 2000Q4–2011Q3, 44 observasi** (header RATS Lampiran 4.1 dan Gbr 1
  Lampiran). Dugaan penyebabnya: CPIPI baru tersedia mulai 2000Q2, ditambah 2 lag.
- **SVAR(2).** SBC dan HQ memilih 2, AICc memilih 1. Lag 4 ditolak karena derajat bebas.
- Setiap persamaan memuat **konstanta + lag 1–2 variabel itu sendiri** (dikonfirmasi Lampiran 4.1) + restriksi
  Tabel 4.1/4.2. Diestimasi dengan OLS persamaan demi persamaan ("VAR/System – Estimation by Least Squares", RATS).
  Statistik residu dihitung di EViews (bertanggal 26/09/2014).
- **Dummy hanya di persamaan masing-masing:** DUMCOMM (2008Q4, runtuhnya harga komoditas) **hanya di persamaan COMM**
  (15,53; t 2,03). DUMCPIPI (2005Q4, kenaikan BBM 29% Maret dan 126% Oktober 2005) **hanya di persamaan CPIPI**
  (28,24; t 6,71).
- Normalitas residu (Jarque–Bera): ditolak untuk COMM (p ≈ 0,000004) dan FEDFUNDS (p = 0,007); persamaan lain lolos.

**Restriksi kontemporer (Tabel 4.1).** Baris adalah variabel dependen; isi adalah regresor pada waktu t.

| Persamaan | Regresor kontemporer |
|-----------|----------------------|
| WRGDPSA | — |
| COMM | WRGDPSA |
| FEDFUNDS | — |
| TT | WRGDPSA, COMM |
| REXPORT | WRGDPSA, TT |
| RGNESA | TT |
| RGDPSA | WRGDPSA, COMM, TT, REXPORT, RGNESA |
| CPIPI | TT, RGNESA |
| IRATE | RGNESA, CPIPI |
| EXRATE | semua kecuali REXPORT |

**Restriksi lag (Tabel 4.2).** Lag 1 dan 2 dari variabel yang disebut, ditambah lag variabel itu sendiri:

| Persamaan | Lag variabel lain |
|-----------|-------------------|
| WRGDPSA | — (hanya lag sendiri) |
| COMM | WRGDPSA |
| FEDFUNDS | COMM |
| TT | WRGDPSA, COMM |
| REXPORT | WRGDPSA, COMM, TT |
| RGNESA | TT, RGDPSA, CPIPI, IRATE, EXRATE |
| RGDPSA | WRGDPSA, COMM, TT, REXPORT, RGNESA, CPIPI, IRATE, EXRATE |
| CPIPI | TT, RGNESA, EXRATE |
| IRATE | RGNESA, CPIPI, EXRATE |
| EXRATE | semua kecuali REXPORT |

> ✅ Tabel 4.1/4.2 diverifikasi visual (2026-10-19, hlm. 81). ✅ Pada 2026-10-21 seluruh daftar regresor tiap persamaan
> dicek terhadap Lampiran 4.1. Hasilnya cocok, termasuk lag variabel sendiri, yang sebelumnya hanya disimpulkan.

**Alasan identifikasi per persamaan** (§4.3.1, hlm. 82–87):
- **WRGDPSA:** hanya lag sendiri (asumsi ekonomi kecil). Komoditas tidak memengaruhi PDB dunia; arah kausalitas dari
  aktivitas ke harga (contoh 2008).
- **FEDFUNDS:** persamaan Taylor AS "salah spesifikasi" (sama seperti D&P). Inflasi AS diproksikan dengan lag COMM
  (mengikuti Sims 1992); PDB dunia tidak masuk.
- **TT, REXPORT:** bereaksi terhadap PDB dunia dan komoditas. Lag dimasukkan untuk menangkap inersia/kekakuan sisi
  penawaran (sektor tradable bergantung pada bahan baku dan barang modal impor serta pendanaan luar negeri).
- **RGNESA:** hanya TT yang kontemporer (proksi harga impor, karena tidak ada variabel impor). Variabel domestik
  masuk hanya lewat lag karena porsi konsumsi stabil (±66% PDB).
- **RGDPSA:** bereaksi kontemporer terhadap PDB dunia, komoditas, TT, ekspor, dan absorpsi.
- **CPIPI:** logika NKPC. TT sebagai proksi tekanan ekspektasi/impor (pass-through tinggi, Ito & Sato 2006); absorpsi
  sebagai proksi output gap; inersia inflasi (Wimanda dkk. 2011).
- **IRATE:** aturan tipe Taylor terhadap inflasi dan absorpsi. Kurs hanya masuk lewat lag: Sarwono (2008) vs
  Aizenman dkk. (2008), ditambah mandat stabilitas rupiah. Lag suku bunga mencerminkan kredibilitas rendah dan
  disinflasi bertahap (Harmanta dkk. 2010).
- **EXRATE:** memungkinkan UIP; bergantung pada semua variabel kecuali ekspor.

### Hasil estimasi dan target replikasi

**Hierarki target replikasi Fase 2** (dari yang paling ketat):
1. **Lampiran 4.1: seluruh koefisien (123 koefisien) dan statistik per persamaan.** Ditranskripsi otomatis dari output
   RATS ke `docs/target-replikasi/bab4_lampiran41_koefisien.csv` (koef, se, t, p) dan
   `bab4_lampiran41_statistik.csv` (mean/SD variabel dependen, SEE, SSR, DW). Konsistensi internal terverifikasi:
   SEE²·(44 − k) = SSR di semua persamaan, dan t = koef/se.
2. **SD residu (Gbr 1 Lampiran; variabel log dalam satuan log, suku bunga dan inflasi dalam pp):** COMM 0,0831; CPIPI 3,3057; REXPORT 0,0291; EXRATE 0,0162; RGDPSA
   0,00289; RGNESA 0,01106; IRATE 0,4999; TT 0,0290; FEDFUNDS 0,3460; WRGDPSA 0,0556.
3. **Tabel 4.3** (koefisien kontemporer, t-ratio): COMM←WRGDP −0,33 [−1,16]; TT←WRGDP 0,0009 [0,009]; TT←COMM 0,12
   [1,96]; REXPORT←WRGDP 0,12 [1,10]; REXPORT←TT 0,30 [1,85]; RGNESA←TT −0,11 [−1,48]; RGDPSA←WRGDP −0,03 [−1,74];
   RGDPSA←COMM 0,006 [0,46]; RGDPSA←TT 0,02 [0,73]; RGDPSA←REXPORT 0,08 [2,65]; RGDPSA←RGNESA −0,008 [−0,09];
   CPIPI←TT −0,48 [−2,40]; CPIPI←RGNESA −0,45 [−0,93]; IRATE←RGNESA −0,19 [−2,69]; IRATE←CPIPI 0,07 [4,54];
   EXRATE←WRGDP −0,77 [**−0,99**, salah ketik: −6,73 di Lampiran 4.1 dan pers. 4.13]; EXRATE←COMM −0,004 [−0,07];
   EXRATE←FEDFUNDS 1,02 [0,66]; EXRATE←TT 0,08 [0,44]; EXRATE←RGNESA −0,14 [−0,29]; EXRATE←RGDPSA −1,10 [−1,57];
   EXRATE←CPIPI 0,18 [1,94]; EXRATE←IRATE −0,72 [−0,72].
4. **Bentuk IRF** (kualitatif, di bawah).
5. **Korelasi dekomposisi historis** (di bawah).

**Persamaan di teks** (pers. 4.8–4.13; t-ratio dalam kurung) adalah subset koefisien signifikan dari Lampiran 4.1:
- (4.8) yₜ = −0,03y*ₜ (−1,74) + 0,006oₜ (0,46) + 0,02ttₜ (0,73) + 0,08xₜ (2,65) − 0,008nₜ (−0,09) + 0,04oₜ₋₂ (2,55)
  − 0,06xₜ₋₂ (−2,59) + 0,68yₜ₋₁ (3,03) − 0,04πₜ₋₁ (−1,93)
- (4.9) πₜ = −0,48ttₜ (−2,40) − 0,45nₜ (−0,93) + 0,23πₜ₋₁ (2,16) − 0,28sₜ₋₁ (−2,13)
- (4.10) iₜ = −0,19nₜ (−2,69) + 0,07πₜ (4,54) + 0,98iₜ₋₁ (5,44) − 0,02sₜ₋₂ (−1,22)
- (4.11) ttₜ = 0,0009y*ₜ (0,009) − 0,02y*ₜ₋₁ (−0,17) + 0,12oₜ (1,96) − 0,18oₜ₋₁ (−2,22) + 0,11oₜ₋₂ (1,79) + 0,47ttₜ₋₁ (2,93)
- (4.12) xₜ = 0,12y*ₜ (1,10) + 0,21oₜ₋₁ (3,10) − 0,16oₜ₋₂ (−2,21) + 0,30ttₜ (1,85) + 0,65xₜ₋₁ (4,04)
- (4.13) sₜ = −0,77y*ₜ (−6,73) − 0,004oₜ (−0,07) + 1,02i*ₜ (0,66) + 0,08ttₜ (0,44) − 0,14nₜ (−0,29) − 1,10yₜ (−1,57)
  + 0,18πₜ (1,94) − 0,72iₜ (−0,72) − 0,38ttₜ₋₁ (−1,81) + 1,67iₜ₋₂ (1,84)

**Status data kita terhadap Lampiran 4.1** (2026-10-21; `output/2026-10-21/statistik_vs_lampiran41.*`; de-tren
2000Q1–2011Q3, dievaluasi 2000Q4–2011Q3):

| Var | SD kita | SD disertasi | Rasio |
|-----|--------:|-------------:|------:|
| WRGDPSA | 2,02 | 7,48 | **0,27** |
| COMM | 15,31 | 16,49 | 0,93 |
| FEDFUNDS | 1,95 | 1,95 | 1,00 |
| TT | 3,85 | 3,63 | 1,06 |
| REXPORT | 6,47 | 7,59 | 0,85 |
| RGNESA | 1,57 | 1,76 | 0,89 |
| RGDPSA | 1,02 | 1,03 | 0,99 |
| CPIPI | 6,34 | 6,42 | 0,99 |
| IRATE | 3,42 | 3,41 | 1,00 |
| EXRATE | 7,02 | 7,35 | 0,96 |

- **Isu "PDB terlalu halus" (2026-10-19) gugur.** Pembandingnya salah: sumbu Gbr 4.1 (±20–40) tidak mewakili data
  estimasi. Terhadap Lampiran 4.1, RGDPSA kita cocok (mean −0,123 vs −0,121; SD 1,02 vs 1,03). Begitu juga CPIPI,
  FEDFUNDS, dan IRATE.
- **Selisih nyata hanya di WRGDPSA** (SD 2,0 vs 7,5). Dugaan kuat: disertasi mengonversi PDB mitra ke rupiah (§3.5)
  dengan kurs berjalan, sehingga komposit "PDB dunia" memuat fluktuasi rupiah. Proksi kasar (komposit kita +
  100·log IDR/USD) memberi SD 7,26. **Implikasi:** koefisien terkuat di persamaan kurs (EXRATE←WRGDP −0,77, t −6,73)
  dan korelasi dekomposisi historis PDB dunia (0,735) sebagian bisa bersifat mekanis. Fase 2 harus mengestimasi dua
  varian: replikasi (WRGDP dalam rupiah) dan versi bersih (indeks volume). Lihat `docs/kerangka-teori.md` §6.

### Hasil replikasi Fase 2 (2026-10-23; `src/laut/svar.py`, keluaran `output/2026-10-23/svar_*`)

**Varian rupiah** (`WRGDPSA_IDR`: PDB riil mitra × kurs IDR per mata uang lokal, kurs berjalan, lalu komposit; SD
de-tren 6,70 vs 7,48 disertasi) **menjadi varian replikasi.** Varian ini jauh lebih cocok daripada varian volume:

| Ukuran (111 koefisien slope, tanpa konstanta & dummy) | Rupiah | Volume |
|---|---:|---:|
| Dalam 2 SE disertasi | **91%** | 71% |
| Tanda sama | 71% | 66% |
| Signifikansi (5%) sama | 85% | 77% |
| Korelasi koefisien kita vs disertasi | 0,46 | 0,06 |
| Median \|selisih\| (satuan SE disertasi) | 0,87 | 1,19 |

- **Toleransi replikasi (ditetapkan):** ≥85% koefisien slope dalam 2 SE disertasi, ditambah persamaan FEDFUNDS
  cocok < 0,1 SE (dijaga `tests/test_svar.py`). FEDFUNDS cocok hampir persis (median 0,017 SE), sehingga sampel,
  lag, de-tren, dan struktur regresor terkonfirmasi benar.
- **Per persamaan (rupiah):** blok luar negeri cocok (korelasi koefisien COMM 0,91; TT 0,94; REXPORT 0,90; FEDFUNDS
  1,00). IRATE 0,96. RGDPSA 0,77. CPIPI 0,50 (dummy 2005Q4: 30,06 vs 28,24). EXRATE 0,19, dan **RGNESA −0,77**.
- **Semua koefisien yang melibatkan RGNESA berbeda:** IRATE←RGNESAₜ +0,02 vs −0,19 (t −2,69); CPIPI←RGNESAₜ +0,59 vs
  −0,45; RGDPSA←RGNESAₜ +0,23 vs −0,01; lag IRATE di persamaan RGNESA terbalik (+0,96/−0,98 vs −0,46/+0,49). Definisi
  alternatif (absorpsi nominal ÷ deflator PDB, sesuai kalimat §3.5) cocok di SD (1,78 vs 1,76) tetapi tidak
  memperbaiki koefisien. **Dugaan: vintage data.** Absorpsi memuat perubahan inventori dan diskrepansi statistik yang
  direvisi besar saat BPS pindah dari tahun dasar 2000 ke 2010. Perlu seri PDB pengeluaran tahun dasar 2000 (2000–2011)
  untuk memastikannya. **Status 2026-10-23 (malam):** sumbernya ditemukan, yaitu tabel dinamis BPS 1634 "[Seri 2000] 2.
  PDB Triwulanan Atas Dasar Harga Konstan Menurut Pengeluaran" (2000–2014). Halaman web hanya memuat tahun bawaan
  (2014); tahun lain dimuat lewat *server action* front-end. Salinan CSV di data.go.id menunjuk ke IP privat
  (10.42.0.15), sehingga tidak bisa diunduh. Butuh kunci WebAPI BPS (gratis) atau unduhan manual (ROADMAP G).
- **Dummy COMM 2008Q4: pengodean di output RATS bukan impuls 2008Q4 (dipecahkan 2026-10-23 malam,
  `dumcomm_sensitivity`, `svar_dumcomm.csv`).** Disertasi +15,53 (t 2,03), kita −37,89 (t −5,58).
  - **Bukti matematis.** Untuk dummy impuls pada OLS, SE(δ̂) = s/√(1−hₜ) ≥ s = SEE. DUMCPIPI disertasi memenuhinya
    (SE 4,21 > SEE 3,83; kita 4,20 > 3,88, koefisien 28,24 vs 30,06). **DUMCOMM tidak** (SE 7,65 < SEE 8,96; rasio
    0,85), jadi variabel dummy itu bernilai tak nol di ≥2 kuartal sampel, apa pun yang ditulis di teks (hlm. 88:
    "commodity dummy in the 4th quarter of 2008"). Ini masuk daftar inkonsistensi (#12).
  - **Bukan karena indeks.** Sembilan indeks IMF PCPS (all, non-fuel, industri, logam, energi, minyak, pangan, bahan
    baku, logam total) × tiga konstruksi (rata-rata kuartal, akhir kuartal, dalam rupiah) semuanya memberi dummy 2008Q4
    negatif (−14 s.d. −82). Dummy step mulai 2008Q3/Q4/2009Q1/Q2 juga negatif atau nol.
  - **Pencarian semua jendela [a, b] di sampel:** yang terdekat dengan output RATS (koefisien, t, rasio SE/SEE,
    konstanta) adalah dummy dua kuartal di **puncak** harga komoditas, bukan saat runtuh: 2008Q1–Q2 memberi +14,91
    (t 2,69; SE/SEE 0,80; konstanta −1,06 vs −1,22), 2008Q2–Q3 +11,33 (0,89), 2008Q1–Q3 +12,68. Tidak ada jendela yang
    memuat 2008Q4 dengan t > 1,5 dan rasio < 1 yang mendekati. Pengodean aslinya tidak teridentifikasi, sehingga
    2008Q1–Q2 disimpan sebagai **proksi** (`DUMCOMM_RATS`), bukan klaim.
  - **Implikasi.** Dengan dummy yang tidak menyerap 2008Q4, keruntuhan 2008 menjadi shock komoditas, seperti narasi HD
    Gbr 4.8. Korelasi HD PDB bergerak ke arah disertasi: PDB←WRGDP 0,38 → 0,60–0,63 (disertasi 0,735), PDB←REXPORT
    0,09 → 0,53–0,54 (0,584), PDB←COMM 0,34 → 0,24–0,28 (0,313). Kecocokan koefisien tidak berubah (91%), dan IRF
    hampir tidak bergeser, termasuk COMM→PDB yang tetap berbeda tanda (sumbernya persamaan PDB, bukan dummy).
    IRATE←COMM justru menjauh (0,62 → 0,26–0,32 vs 0,840).
  - Baseline replikasi tetap memakai impuls 2008Q4 (maksud teks; juga lebih masuk akal untuk ekstensi).
- **SEE:** cocok untuk FEDFUNDS, TT, CPIPI (rasio 1,01). Lebih kecil untuk EXRATE (0,53), COMM (0,63), IRATE (0,75),
  RGDPSA (0,77), dan WRGDPSA (0,78).

**IRF (bentuk dan tanda vs teks Gbr 4.2–4.7; `svar_irf.png`, pita bootstrap residu 68%/90%, 500 tarikan):**
- **Shock PDB dunia (rupiah) cocok:** REER −4,6 di dampak (disertasi −5; pita 90% [−5,5; −3,2]), pulih ±q6; inflasi
  +1,11 (q1) lalu −0,30 (q4) (disertasi +1,55; −0,35); PDB negatif; suku bunga memuncak q3, negatif setelah ±q12;
  ekspor berpunuk q1–2. **Varian volume memberi tanda terbalik** (REER menguat, inflasi turun, PDB naik). Jadi "shock
  PDB dunia" disertasi pada dasarnya adalah **shock depresiasi rupiah**. Ini mengonfirmasi dugaan 2026-10-21 dan menjadi
  catatan penting untuk paper (proposisi P1 di `kerangka-teori.md` perlu diuji ulang dengan varian volume).
- **Berbeda signifikan (di luar pita 90%):** IRATE→RGNESA (q1) +0,41 [0,14; 0,57] vs −0,19; COMM→RGDPSA (q3) −0,27
  [−0,39; −0,10] vs +0,47. **Sejalan (di dalam pita):** IRATE→CPIPI +0,25 [−0,09; 0,54] vs +0,06 (price puzzle ada
  tetapi tidak signifikan di 90%); WRGDP→CPIPI.
- Besaran shock teks (IRATE 0,40; RGNESA 1,0) lebih dekat ke OLS terestriksi kita (0,43; 1,19) daripada ke model-A
  lag tak terestriksi (0,18; 0,62). Hipotesis "grafik teks berasal dari CVMODEL pada VAR tak terestriksi" **ditolak**.

**Suite identifikasi (§4.4.5; `svar_identifikasi.csv`, `svar_modelA_lr.csv`):**
- **Eksklusi (Tabel 4.4/4.5, ditranskripsi ke `TABEL44`/`TABEL45`, dicek terhadap posisi kolom PDF):** shock IRATE
  hanya menjalar lewat lag 2 di persamaan EXRATE, sehingga hampir tidak berdampak (|respons| < 0,1). Klaim disertasi
  "kenaikan suku bunga menaikkan absorpsi dan menurunkan output" tidak bisa direproduksi. WRGDP→REXPORT positif
  (disertasi: negatif).
- **Tabel 4.6 (non-rekursif: COMM↔FEDFUNDS, IRATE↔EXRATE):** diestimasi sebagai model-A (VAR(2) tak terestriksi, A0
  dengan ML, σ dikonsentrasikan). Titik awal berbeda konvergen ke optimum berbeda (indikasi identifikasi lokal lemah).
  Uji LR over-identifikasi menolak semua pola pada n = 44 (Tabel 4.6: LR 99,5, df 15; baseline-ML: LR 104,4, df 22),
  wajar untuk sampel kecil.
- **Kekokohan:** dengan varian rupiah, IRATE→RGNESA negatif (tanda disertasi) di 4 dari 5 identifikasi dan IRATE→REER
  menguat di 4 dari 5. Hanya baseline OLS terestriksi kita yang berbeda, jadi hasil transmisi moneter baseline **rapuh**
  terhadap restriksi lag dan data. Price puzzle muncul di baseline, rekursif, dan model-A.
- **Dekomposisi historis (korelasi, ukuran disertasi):** PDB, rupiah: WRGDP 0,38, REXPORT 0,09, COMM 0,34
  (disertasi 0,735/0,584/0,313); volume: 0,53/0,61/−0,30. Suku bunga, rupiah: COMM 0,62, CPIPI 0,76 (disertasi
  0,840/0,840). Urutan besaran sebagian cocok; perbedaan COMM terkait dummy 2008Q4 di atas.

### IRF baseline (Gbr 4.2–4.7; shock 1 SD; horizon 24 kuartal; satuan log)

| Shock | Respons utama |
|-------|---------------|
| WRGDP (4.2, 4.4) | Ekspor +0,006 → puncak +0,007 (q2), kembali ±q6–8. TT −0,0022 di dampak, sempat positif q1, lalu −0,0016 (q3), ±0 setelah q7. Absorpsi +0,0033 (dampak), turun ke +0,0011 (q3), punuk kedua +0,0023 (q7), ±0 q20. Suku bunga +0,2 → puncak +0,55 (q3), negatif setelah q10. **PDB −0,0018 → −0,003 (q1)**, pulih ±q20. Kurs −0,05 (depresiasi), pulih q5. Inflasi melonjak +1,55 pp (q1), lalu −0,35 (q4). |
| COMM (4.3, 4.5) | TT +0,013 di dampak, cepat hilang. Ekspor +0,016 → +0,033 (q1–2), lalu −0,01 (q6). Absorpsi turun ke −0,0047 (q4). Suku bunga naik bertahap, puncak +0,43 (q10). PDB +0,002 → +0,0047 (q3). Inflasi berosilasi (−0,6 di dampak; +0,55 di q7). |
| RGNESA (4.6) | Absorpsi +0,010, hilang dalam 3 kuartal. PDB hanya +0,0005 (q5). Suku bunga **turun** −0,3. Kurs menguat +0,006. Inflasi berosilasi lalu ±0 setelah q4 ("permintaan tidak inflasioner"). |
| IRATE (4.7) | Suku bunga +0,40 (dampak), meluruh hingga q20. Absorpsi −0,0019 (q1), pulih q3. **PDB +0,00075** (q1). Kurs menguat +0,0023 (q1). Inflasi +0,06 (q1), −0,14 (q2), +0,09 (q3): **price puzzle**. |

Ukuran shock IRATE di Gbr 4.7 (0,40) tidak sama dengan SEE Lampiran 4.1 (0,57). Grafik IRF kemungkinan berasal dari
run lain (skala log). Pakai IRF sebagai target bentuk dan tanda, bukan besaran. Catatan: teks hlm. 99 dan 101 merujuk
"Figure 12/13" (lampiran 4.3), padahal yang dibahas isi Gbr 4.4/4.5.

### Identifikasi alternatif (§4.4.5): uji sensitivitas yang dilakukan disertasi

1. **Just-identified** (IRF di Lampiran 4.2). Tidak dirinci; kemungkinan rekursif menurut urutan variabel (tabel
   p-value Lampiran 4.4 berbentuk segitiga bawah penuh).
2. **Over-identified berdasarkan uji eksklusi** (Tabel 4.4 dan 4.5; p-value di Lampiran 4.4; IRF di Lampiran 4.3).
   - Kontemporer (Tabel 4.4): COMM←WRGDP; FEDFUNDS←COMM; TT←COMM; REXPORT←COMM; RGNESA←FEDFUNDS, TT;
     RGDPSA←REXPORT; CPIPI←WRGDP, COMM, FEDFUNDS, TT, RGNESA; IRATE←FEDFUNDS, TT, RGNESA, CPIPI;
     EXRATE←WRGDP, REXPORT, CPIPI.
   - Lag (Tabel 4.5; `*` = lag 1 dan 2, `**` = hanya lag 1, `***` = hanya lag 2): COMM: WRGDP***; FEDFUNDS: COMM**;
     TT: COMM**; REXPORT: —; RGNESA: WRGDP**, COMM*, FEDFUNDS**, REXPORT*, RGDPSA***, CPIPI***, EXRATE**;
     RGDPSA: WRGDP***, COMM***, REXPORT***, CPIPI**; CPIPI: WRGDP***, FEDFUNDS**, TT**, REXPORT***, RGDPSA*, EXRATE*;
     IRATE: WRGDP**, FEDFUNDS**, TT**, CPIPI*, EXRATE**; EXRATE: WRGDP***, COMM***, TT**, REXPORT**, RGDPSA***,
     CPIPI***, IRATE***.
   - Hasil: shock PDB dunia menurunkan ekspor (dinilai kurang masuk akal). Shock suku bunga menaikkan absorpsi dan
     menurunkan output (berlawanan dengan baseline). Price puzzle tetap ada.
3. **Kontemporer termodifikasi** (Tabel 4.6; IRF di Lampiran 4.5): COMM←WRGDP, FEDFUNDS; FEDFUNDS←COMM; TT←COMM;
   REXPORT←WRGDP, COMM; RGNESA←FEDFUNDS, TT, (bintang di diagonal RGNESA, kemungkinan salah ketik);
   RGDPSA←WRGDP, TT, REXPORT; CPIPI←FEDFUNDS, TT, RGNESA, RGDPSA; IRATE←FEDFUNDS, TT, RGNESA, RGDPSA, CPIPI, EXRATE;
   EXRATE←semua kecuali dirinya.

**Catatan replikasi:** (a) Tabel 4.6 membuat IRATE↔EXRATE simultan (non-rekursif), sehingga OLS per persamaan tidak
lagi konsisten dan perlu FIML/IV. (b) Di Lampiran 4.3 dan 4.5, respons suku bunga bernilai persis "0.0000000" untuk
semua shock, termasuk shock IRATE sendiri. Ini menandakan masalah numerik pada run tersebut, jadi jangan dijadikan
target. (c) TT←WRGDP (p = 0,032) tidak dimasukkan ke Tabel 4.4 meskipun signifikan. **Kesimpulan disertasi:** IRF
sangat sensitif terhadap identifikasi, sehingga diperlukan pendekatan eklektik yang memadukan model, pengetahuan
tentang ekonomi, fakta stilistik, dan penilaian.

### Dekomposisi historis (§4.4.6, pers. 4.14)

y_{T+j} = Σ_{s=0}^{j−1} Ψₛ u_{T+j−s} + [Σ_{s≥j} Ψₛ u_{T+j−s}]. Suku dalam kurung = prakiraan dengan informasi hingga T;
suku pertama = akumulasi kontribusi shock (Estima 2010, RATS). Ukuran ringkas yang dipakai disertasi adalah
**korelasi** antara galat prakiraan dan akumulasi kontribusi tiap shock:
- **PDB (Gbr 4.8):** WRGDP 0,735; REXPORT 0,584; COMM 0,313. Sektor eksternal menggerakkan siklus hingga awal 2006.
  2004–2006 tertolong absorpsi dan TT. Pada 2008 PDB turun lebih dalam daripada PDB dunia (runtuhnya komoditas +
  permintaan domestik lemah). Suku bunga tidak berpengaruh langsung (2003–2006).
- **Suku bunga (Gbr 4.9):** hingga awal 2008 merespons inflasi, kurs, dan FFR. Setelah 2008 korelasinya putus.
  Korelasi terbesar: COMM 0,840; CPIPI 0,840; output gap 0,774 ("bias inflasi").

Korelasi bukan pangsa varians. Untuk paper, laporkan pangsa kontribusi yang benar (lihat `metode-fase3.md`).

### Temuan Bab 4 (§4.4–4.5)
- Variabel sangat persisten (AR(1): PDB 0,68; suku bunga 0,98). Pass-through kurs tinggi (CPIPI←EXRATEₜ₋₁ −0,28).
  TT menurunkan inflasi (−0,48).
- **Gradualisme:** iₜ₋₁ = 0,98 dan respons inflasi kecil (0,07), dibaca sebagai disinflasi bertahap karena inflasi
  persisten dan kredibilitas BI rendah.
- Koefisien absorpsi di aturan suku bunga **negatif** (−0,19), ditafsirkan sebagai output di bawah potensi
  (utilisasi kapasitas ±70%, 2003–2014).
- **Price puzzle**, dengan lima alasan: (1) volatile food dan administered prices di luar kendali BI; (2) suku bunga
  saja tidak cukup (Sarwono 2008); (3) kredibilitas belum memadai; (4) base money sebagai sasaran operasional hingga
  pertengahan 2005; (5) kelebihan likuiditas.
- **Kesimpulan:** ekonomi rentan terhadap shock eksternal; kebijakan moneter saja tidak cukup untuk stabilisasi.
  Rekomendasi: reformasi mikro sektor tradable, diversifikasi, dan koordinasi kebijakan moneter, fiskal, dan sektoral.
  Kurs dan konsumsi berperan sebagai peredam kejut.

## Bab 5: Credit channel, structured VAR (Catão & Pagan 2011)

**Notasi** (catatan kaki 4, hlm. 127): `~` = deviasi log dari ekuilibrium (gap), `^` = deviasi level. α = efek
kontemporer, β = efek lag 1, γ = efek lag 2.

**Sampel:** 2000Q2–2011Q4. Tanpa dummy rezim ITF karena ITF implisit sudah berjalan sejak awal 2000-an dan formal
sejak 2005Q3 (catatan kaki 5).

**Struktur** (§5.3.2): empat persamaan perilaku (IS absorpsi, Phillips, UIP + premi risiko, aturan kebijakan), tiga
identitas (output, suku bunga riil, ULN/PDB), persamaan kredit, dan tiga proses AR(1) eksogen (ỹ*, r̂*, t̂t) dengan
**block exogeneity**. Restriksi eksklusi diturunkan langsung dari model kerangka, sehingga struktur yang dihasilkan
non-rekursif.

**Konstruksi gap** (§5.3.1, catatan kaki 3 dan 6):
- ỹ, ñ: **Beveridge–Nelson**, AR(4) pada pertumbuhan, bentuk state-space Morley (2001): Pₜ = yₜ + Φ(I−Φ)⁻¹Xₜ,
  Tₜ = −Φ(I−Φ)⁻¹Xₜ. Alasan memilih BN ketimbang HP: λ HP arbitrer, sedangkan BN berbasis model ARMA.
- Variabel lain: komponen transitori **HP filter** (λ tidak disebutkan; asumsi 1600).
- pc (kredit): **dua definisi yang tidak konsisten**. §3.5 menyebut "rata-rata pertumbuhan dikurangi pertumbuhan";
  catatan kaki 6 menyebut deviasi kredit swasta/PDB dari komponen permanen HP. Label Gbr 5.2/5.3 adalah "Credit to
  GDP growth".
- ỹ*: PDB dunia komposit (sama dengan Bab 4). r̂*: **US 3-month T-bill**.
- **Seri di Gbr 5.2** (±47 observasi, **satuan desimal**): kredit swasta/PDB; gap absorpsi (BN); output gap (BN);
  inflasi IHK; SBI 1 bulan; gap kurs riil; suku bunga riil; **premi risiko**; gap ULN/PDB; E(inflasi); E(absorpsi);
  E(kurs riil); T-bill AS 3 bulan; gap output dunia; gap TT. Inflasi (0,03–0,17) dan SBI (0,07–0,17) **diplot dalam
  level**, bukan deviasi, meskipun bernotasi `^`. Perlu diputuskan saat replikasi.
- **ζₜ adalah seri yang dikonstruksi** dari identitas UIP (5.12), memakai E_t z̃ₜ₊₁ hasil VAR(2), lalu diregresikan
  (5.19).

**Model kerangka (NK)** (hlm. 127–130):

| Pers. | Persamaan |
|-------|-----------|
| (5.7) IS/absorpsi | ñₜ = α_nne Eₜñₜ₊₁ + (1−α_nne) ñₜ₋₁ + β_nr r̂ₜ₋₁ + εⁿₜ |
| (5.8) output | ỹₜ − ñₜ = α_yz z̃ₜ + α_yy* ỹ*ₜ + δ_yn ñₜ + εʸₜ (ruas kiri = gap neraca perdagangan) |
| (5.9) suku bunga riil | r̂ₜ = îₜ − Eₜ(πₜ₊₁ − π̄ₜ₊₁); target π̄ tidak konstan (disinflasi bertahap) |
| (5.10) Phillips | π̂ₜ = α_ππe Eₜπ̂ₜ₊₁ + (1−α_ππe) π̂ₜ₋₁ + α_πy ỹₜ − α_πz Δz̃ₜ + ε^π_ₜ |
| (5.11) kebijakan | îₜ = β_ii îₜ₋₁ + α_iπe Eₜπ̂ₜ₊₁ + α_iy ỹₜ + εⁱₜ. Versi teori tanpa kurs, tetapi kurs **dimasukkan** karena mandat stabilitas rupiah (UU 3/2004 ps. 7) |
| (5.12) UIP + premi risiko | z̃ₜ − Eₜz̃ₜ₊₁ − (r̂ₜ − r̂*ₜ) = ζₜ + εᶻₜ; εᶻ tidak berkorelasi dengan ζ |
| (5.13) ULN/PDB | Δd̂ₜ = d̄[(1−ψ̄) îₜ − (1+ī) π̂ₜ] + ωₙñₜ − ỹₜ + (ω_x − ω_m) z̃ₜ − ω_x t̂tₜ |

**Parameter terkalibrasi** (hlm. 130): ω_m = 0,34 (impor/PDB), ω_x = 0,44 (ekspor/PDB), d̄ = 0,4875 (rata-rata
ULN/PDB), ψ̄ = 2,5% per kuartal (pertumbuhan riil ~5% + target inflasi ~5%).

**Estimasi** (§5.4): variabel instrumental, mengikuti Catão & Pagan.
1. Ekspektasi Eₜπ̂ₜ₊₁, Eₜñₜ₊₁, Eₜz̃ₜ₊₁ = nilai fitted VAR(2) dalam variabel sistem; koefisien dipertahankan jika
   |t| ≳ 2. (§6.1 menyebut "AR(2)"; yang benar VAR(2) sesuai §5.4 dan §5.6.)
2. Persamaan kredit diestimasi lebih dulu; nilai fitted-nya menjadi instrumen untuk persamaan ñ, ỹ, π̂, î, z̃.
3. Di persamaan struktural, koefisien dipertahankan jika |t| ≳ 1 atau jika diharuskan model kerangka.

**Persamaan hasil estimasi** (t-ratio dalam kurung; diverifikasi visual hlm. 132–137, termasuk 5.18–5.19 pada
2026-10-21):

| Pers. | Hasil |
|-------|-------|
| (5.14) kredit | pcₜ = 0,84 pcₜ₋₁ (4,76) − 4,44 ỹₜ₋₁ (−0,96) − 3,80 îₜ₋₂ (−1,29) + 0,88 z̃ₜ₋₂ (1,35) |
| (5.15) absorpsi | ñₜ − ñₜ₋₁ = 0,98 [Eₜñₜ₊₁ − ñₜ₋₁] (27,07) + 0,003 pcₜ₋₁ (0,97) − 0,02 r̂ₜ₋₁ (−1,26) |
| (5.16) output | ỹₜ = −0,25 ỹₜ₋₁ (−1,35) + 0,16 z̃ₜ₋₁ (4,83) − 0,12 z̃ₜ₋₂ (−3,54) − 0,007 pcₜ (−1,10) + 0,14 ñₜ₋₁ (1,02) |
| (5.17) inflasi | π̂ₜ − π̂ₜ₋₁ = 1,22 [Eₜπ̂ₜ₊₁ − π̂ₜ₋₁] (7,72) − 3,69 ỹₜ (−1,49) + 1,77 ỹₜ₋₂ (2,42) + 0,53 z̃ₜ₋₁ (1,39) − 0,48 z̃ₜ₋₂ (−1,53) + 0,06 pcₜ₋₁ (2,18) − 0,03 pcₜ₋₂ (−1,89) + 0,91 ñₜ₋₁ (1,54) |
| (5.18) kebijakan | îₜ = 0,36 Eₜπ̂ₜ₊₁ (4,35) + 0,31 îₜ₋₁ (1,17) + 0,89 ỹₜ (1,53) − 0,08 z̃ₜ₋₁ (−0,93) |
| (5.19) premi risiko | ζₜ = 0,31 z̃ₜ₋₁ (1,85) + 1,84 îₜ (2,89) − 1,57 îₜ₋₁ (−1,75) + 0,28 d̂ₜ (1,37) − 2,14 î*ₜ (−1,23) |
| (5.20) Eₜπ̂ₜ₊₁ | 0,003 pcₜ (0,16) − 1,12 ñₜ (−1,99) + 0,51 π̂ₜ (2,39) + 1,30 îₜ (2,57) − 1,13 îₜ₋₁ (−2,27) − 0,16 z̃ₜ (−1,97) + 0,72 r̂*ₜ (3,32) − 0,26 t̂tₜ (−2,59) |
| (5.21) Eₜñₜ₊₁ | −0,005 pcₜ (−1,92) + 0,36 ñₜ (4,41) − 0,59 ñₜ₋₁ (−9,26) + 0,38 ỹₜ₋₁ (4,78) + 0,05 z̃ₜ (4,33) + 0,04 ỹ*ₜ (2,05) − 0,038 t̂tₜ (−2,68) |
| (5.22) Eₜz̃ₜ₊₁ | 4,13 ỹₜ (2,40) − 2,66 îₜ (−1,80) + 2,76 îₜ₋₁ (1,88) |

Pembanding di catatan kaki 7 (rujukannya rusak: "??"; sumbernya Catão & Pagan 2011): koefisien ekspektasi inflasi
di aturan Taylor 0,36 (4,35) Indonesia; 0,26 (3,20) Brasil; 0,14 (2,87) Chili.

**IRF Bab 5** (horizon 40 kuartal, satuan desimal):

| Shock | Respons |
|-------|---------|
| Suku bunga (Gbr 5.3) | Suku bunga +0,05 di dampak, hampir hilang pada q2. Kredit/PDB turun ke −0,18 (q3), pulih ±q15–20. Gap absorpsi −4,5·10⁻³ (q4), sebagian besar pulih ±q7 (teks: "±7 kuartal"). Output gap dan gap neraca dagang lonjakan singkat +0,008/+0,01 (q3). Inflasi −0,05 di dampak, +0,04 (q2), ±0 setelah q3 (teks: "tanpa price puzzle"). Kurs riil −0,01 lalu +0,03 (q2), ±0 pada q5. ULN +0,05, meluruh sangat lambat (0,005 pada q40). |
| Kredit (Gbr 5.4) | Kredit 1 → meluruh hingga ±q20. Absorpsi +0,011 (q3). **Output gap negatif** (−0,007), kembali ±q4 ("tidak sesuai harapan"). Gap neraca dagang −0,016 (q2–3). Inflasi +0,045 (q2), meluruh hingga q20. Suku bunga hampir 0. Kurs riil −0,022 (q2, depresiasi). ULN −0,007 (q2). |

**Temuan Bab 5** (§5.4–5.6):
- Kredit turun ketika suku bunga naik: bank memindahkan dana ke SBI/SBN yang lebih aman. Kredit merespons **negatif**
  terhadap output gap (−4,44, "bermasalah"), dijelaskan dengan sikap bank yang menghindari risiko (CAR tinggi, LDR
  rendah, hanya meminjami debitur lama). Kredit naik saat rupiah menguat (efek neraca/agunan, Bernanke–Gertler).
- Inflasi sangat *forward-looking* (1,22), berlawanan dengan Wimanda dkk. (2011) yang menemukan backward 0,72 vs
  forward 0,22. Absorpsi stabil (0,98 pada ekspektasi) dengan efek suku bunga riil kecil (konsumsi didominasi barang
  tidak tahan lama).
- Premi risiko naik bersama suku bunga domestik (1,84) dan ULN/PDB (0,28), serta turun bersama suku bunga AS (−2,14;
  ditafsirkan sebagai BI menjaga selisih suku bunga tetap stabil).
- **Bukti kelebihan likuiditas** (hlm. 143): korelasi suku bunga jangka pendek dengan bunga deposito 0,98
  (kontraktif, sebelum Mei 2006) vs 0,97 (ekspansif, Mei 2006–akhir sampel). Dengan bunga kredit 0,87 vs 0,62.
  Mekanisme: likuiditas terkonsentrasi di bank besar, segmentasi pendanaan, dan selisih suku bunga PUAB bank
  kecil/menengah lebih tinggi.
- **Kesimpulan:** credit channel lemah; terjadi decoupling sektor keuangan–riil. Ekspansi moneter berujung pada inflasi,
  bukan output. Pengujinya menyarankan **variabel kelebihan likuiditas eksplisit** (catatan kaki 8) sebagai
  pengembangan berikutnya.

### Replikasi Bab 5: rincian dan aturan (2026-12-23, ditulis sebelum persamaan diestimasi dengan data kita; `src/laut/bab5.py`)

**Yang terbaca dari Gbr 5.2 (hlm. 124), hasil digitasi** (`docs/target-replikasi/digitasi_gbr52.py`; 15 seri × 44 titik, ketelitian ±1/94 rentang sumbu):
- **Sampel efektif 2000Q4–2011Q3, 44 observasi** (puncak SBI di titik 5 = 2001Q4, puncak inflasi di titik 21 = 2005Q4). Ini 2000Q2–2011Q4 dikurangi dua lag dan satu lead.
- **Inflasi = Δ4 log IHK** (log empat kuartal, desimal), bukan 400·Δlog seperti Bab 4. Korelasi dengan data kita 0,99. SBI dan T-bill dalam level.
- **r = i − Eπ** (selisih ≤ 0,003), dan **ζ = z − E z₊₁ − (r − r\*)/4** (selisih ≤ 0,005). Pembagian 4 tidak disebut di teks; tanpa itu selisihnya sampai 0,07.
- Regresi E(π), E(n), dan E(z) digitasi pada regresor (5.20)–(5.22) memberi koefisien yang mirip teks, jadi digitasi ini layak dipakai sebagai data pembanding.

**Data kita.** Vintage beku 2026-10. n dan y: BN AR(4), pertumbuhan pra-sampel diisi rata-ratanya. z, d, y\*, t̂t: gap HP (λ 1600) atas 2000Q1–2011Q4. y\* memakai varian rupiah (varian replikasi Bab 4).
**Kredit, dua bacaan:** (A) pertumbuhan tahunan kredit nominal dikurangi rata-ratanya (§3.5); (B) kredit/PDB dikurangi komponen permanen HP (catatan kaki 6). A versi kuartalan dilaporkan sebagai kepekaan.
Satuan kredit disertasi tidak diketahui, jadi PC diskalakan ke simpangan baku PC di Gbr 5.2 sebelum koefisien dibandingkan.
*Sudah terlihat sebelum estimasi:* **tidak satu pun bacaan mirip seri kredit di Gbr 5.2** (korelasi HP rasio +0,17; pertumbuhan level tahunan +0,09; pertumbuhan rasio −0,2).

**Estimasi.** Regresor persis seperti (5.14)–(5.22), dengan konstanta (kepekaan: tanpa). Ekspektasi: OLS nilai t+1 pada regresor (5.20)–(5.22), nilai fitted-nya dipakai. Persamaan struktural: 2SLS berurutan (5.14) → (5.19) seperti teks §5.4.
Instrumen tiap persamaan = regresor praditentukannya + nilai fitted persamaan sebelumnya + r\*, y\*, t̂t (dan d₋₁ di 5.19). Endogen: E n₊₁, PCₜ (5.16), Eπ₊₁, yₜ, iₜ, dₜ. Kepekaan: OLS, dan semua 15 variabel praditentukan sebagai instrumen.
F tahap pertama dilaporkan.

**Aturan pembanding.**
1. *Cocok* bila ≥85% dari 47 koefisien berada dalam 2 SE disertasi (toleransi Bab 4). **Kriteria ini longgar:** 26 dari 47 koefisien disertasi punya |t| < 2, jadi rentang 2 SE-nya memuat nol. Karena itu tanda koefisien dan subset |t| ≥ 2 dilaporkan bersamanya.
2. *Bacaan kredit yang lebih dekat* = pangsa dalam 2 SE lebih tinggi; bila sama, median selisih (dalam SE) lebih kecil.
3. Estimator yang sama dijalankan pada data Gbr 5.2. Bila data itu cocok dan data kita tidak, penyebabnya data; bila keduanya tidak, penyebabnya estimator atau pilihan instrumen.
4. IRF Gbr 5.3–5.4 dan ekstensi 2026 di luar cakupan tahap ini.

### Hasil replikasi Bab 5 (2026-12-23; `output/2026-12-23/bab5_{koefisien,ringkasan,data}.csv`)

| Data | Koefisien dalam 2 SE | Tanda sama | Dalam 2 SE, \|t\| disertasi ≥ 2 | n | Toleransi 85% |
|---|---|---|---|---|---|
| Kita, kredit (A) pertumbuhan | 60% | 72% | 48% | 42 | **tidak terpenuhi** |
| Kita, kredit (B) rasio − HP | 62% | 68% | 52% | 44 | **tidak terpenuhi** |
| Gbr 5.2 (data disertasi) | **94%** | 89% | 90% | 42 | terpenuhi |

- **Putusan (aturan 3): penyebabnya data, bukan estimator.** Dengan data disertasi sendiri, estimator yang sama mereproduksi tujuh dari sembilan persamaan sepenuhnya (semua kecuali 5.15 dan 5.17).
- **Bacaan kredit: (B) lebih dekat menurut aturan, tetapi hanya selisih satu koefisien** (29 vs 28 dari 47). Data tidak bisa membedakan keduanya, dan tidak satu pun mirip seri kredit di Gbr 5.2 (korelasi 0,17 dan 0,09).
  Untuk ekstensi, (B) disarankan karena lazim (gap kredit BIS) dan stasioner menurut konstruksi, bukan karena bukti ini.
- **Seri yang berbeda:** gap output BN (SD 0,0017 vs 0,0076; korelasi −0,18), gap absorpsi BN (korelasi 0,51), PDB dunia (−0,08), ULN/PDB (0,58; ULN sebelum 2005 diinterpolasi tahunan). Inflasi, SBI, T-bill, dan REER cocok (korelasi ≥0,99);
  TT 0,84. Diagnostik post hoc (mengganti seri kita dengan seri Gbr 5.2): tukar y → 70%; y dan n → 74%; y, n, kredit, y\*, dan d → 89%. Gap BN sangat peka terhadap vintage dan penyesuaian musiman PDB, sama seperti dugaan
  untuk absorpsi di Bab 4; seri BPS tahun dasar 2000 bisa mengujinya.
- **Dua temuan utama disertasi tidak direproduksi, juga dengan datanya sendiri:** koefisien ekspektasi absorpsi 0,98 (kita 0,51; t 5,8) dan ekspektasi inflasi **1,22 (kita 0,52; t 6,9)**. Dengan data Gbr 5.2, OLS memberi 0,54 dan 0,61.
  Daftar instrumen disertasi tidak disebut lengkap, dan F tahap pertama (5.17) hanya 2,0, jadi koefisien itu tidak teridentifikasi dengan baik. **"Inflasi sangat forward-looking" jangan dikutip sebagai fakta** tanpa catatan ini.
- **Yang bertahan di semua data:** aturan kebijakan bereaksi terhadap ekspektasi inflasi (0,20–0,23; t 5,9–7,1; disertasi 0,36), kelembaman suku bunga lebih besar daripada disertasi (0,82–0,85 vs 0,31), dan kredit persisten (0,77–0,81).
  Di premi risiko (5.19), tanda ULN/PDB berlawanan dengan disertasi di ketiga data, dan T-bill di dua dari tiga (nol di (B)); semuanya tidak signifikan.
- **Penyimpangan dari rincian di atas, dilakukan setelah melihat hasil pertama:** ekspektasi kini juga dihitung untuk 2000Q3, supaya n = 44 seperti yang tertulis (semula 43). Pengaruhnya: (B) 64% → 62%, (A) dan Gbr 5.2 tetap; putusan sama.
  (A) tetap n = 42 karena PDB nominal baru mulai 1999Q1. Data Gbr 5.2 tidak punya lag sebelum 2000Q4.
- **Batas:** SE 2SLS tidak memperhitungkan bahwa ekspektasi adalah regresor hasil estimasi. IRF Bab 5 belum direplikasi.

## Bab 6: kesimpulan, implikasi kebijakan, saran riset

- **Implikasi kebijakan** (§6.2): BI menaruh bobot jauh lebih besar pada inflasi daripada output dan bereaksi terlalu
  kuat terhadap ekspektasi inflasi, sehingga suku bunga cenderung tinggi dan pertumbuhan sulit mencapai potensinya.
  Saran: perluas instrumen di luar suku bunga dan regulasi kredit, serta perbaiki komunikasi demi kredibilitas.
- **Saran riset lanjutan** (§6.3), yang menjadi dasar ekstensi proyek ini (lihat `metode-fase3.md`):
  1. Analisis sensitivitas output gap dengan berbagai metode univariat dan multivariat.
  2. Menggabungkan dinamika jangka pendek dengan hubungan kointegrasi jangka panjang setelah data bertambah.
  3. **Memasukkan variabel fiskal ke SVAR moneter**, karena kebijakan pemerintah berpengaruh kuat pada inflasi.
  4. Model teoretis ber-mikrofondasi untuk interaksi moneter–fiskal, lalu menguji representasi SVAR-nya.
  5. (Dari penguji, catatan kaki 8 Bab 5) Variabel kelebihan likuiditas eksplisit.

## Daftar inkonsistensi dalam disertasi (untuk replikasi dan paper)

1. Tabel 4.3: t-ratio EXRATE←WRGDP tertulis −0,99; Lampiran 4.1 dan pers. 4.13 menulis −6,73.
2. Gbr 4.1: rentang sumbu PDB/absorpsi tidak konsisten dengan SD data estimasi (Lampiran 4.1).
3. Ukuran shock di grafik IRF ≠ SEE Lampiran 4.1. Skala satuan grafik berbeda-beda (log vs 100·log).
4. SSR EXRATE (RATS 46,99) ≠ residu EXRATE versi EViews (×10⁴ = 112,3); sembilan persamaan lain cocok.
5. Lampiran 4.3/4.5: IRF suku bunga bernilai nol untuk semua shock.
6. Tabel 4.6: bintang di diagonal RGNESA; IRATE↔EXRATE simultan meski diestimasi OLS.
7. Rujukan silang ke "Figure 12/13" untuk isi Gbr 4.4/4.5; catatan kaki 7 Bab 5 berisi rujukan rusak "??".
8. Definisi gap kredit: §3.5 vs catatan kaki 6 Bab 5.
9. Ekspektasi: "VAR(2)" (§5.4, §5.6) vs "AR(2)" (§6.1).
10. Inflasi dan SBI di Gbr 5.2 diplot dalam level, padahal notasinya deviasi (`^`).
11. Tabel 3.1: KPSS menolak stasioneritas TT, suku bunga, dan REER, tetapi ketiganya tetap dipakai dalam level atau
    de-tren.
12. DUMCOMM: teks (hlm. 88) menyebut dummy 2008Q4, tetapi output RATS (Lampiran 4.1: SE 7,65 < SEE 8,96) mustahil
    untuk dummy impuls satu kuartal. Koefisien +15,53 paling dekat dengan dummy dua kuartal di puncak harga 2008Q1–Q2
    (lihat "Hasil replikasi Fase 2").
13. Bab 5: teks menulis inflasi sebagai deviasi π̂, tetapi Gbr 5.2 memuat Δ4 log IHK dalam level; premi risiko memakai (r − r*)/4, pembagian 4 tidak disebut;
    sampel yang tertulis 2000Q2–2011Q4, sampel efektif 2000Q4–2011Q3.
14. Pers. (5.15) dan (5.17): koefisien ekspektasi 0,98 dan 1,22 tidak direproduksi dari data Gbr 5.2 (0,51 dan 0,52), lihat "Hasil replikasi Bab 5".
