# Progress Log

**Fase aktif:** 0, 1, 2 selesai (Fase 2 ditutup 2026-10-23 malam, kecuali uji vintage absorpsi yang menunggu data BPS
tahun dasar 2000). Fase 3 berjalan dengan baseline `svar.baseline_2026()` (PDB dunia volume + filter Hamilton dengan
gap COVID 2020Q1–Q4 + `IRATE_ADJ` + pergeseran level inflasi 2015Q4, sampel 2003Q2–2026Q3 sejak 2026-12-22). Uji stabilitas selesai
2026-10-24, gap COVID 2026-10-25, persamaan inflasi 2026-10-26, premi risiko global 2026-10-27, kanal energi
2026-10-28 (baseline tetap). Event study MSCI tahap 1 selesai 2026-10-28, tahap 2 (rupiah) 2026-10-29,
peristiwa November ditambahkan 2026-12-23. Premi
Indonesia: data tahap 2 + desain a priori 2026-11-01; estimasi 2026-11-02 (aturan a priori gagal, baseline tetap).
Premi ekuitas: desain a priori 2026-11-04, data 2026-11-09, estimasi 2026-12-23 (aturan a priori gagal, baseline tetap). Blok fiskal: tahap 1
(data, dekomposisi utang, r − g) selesai 2026-12-23; kanal fiskal di SVAR (bagian A) diestimasi 2026-12-23 (persamaan fiskal tidak
teridentifikasi, baseline tetap); bagian B (stochastic DSA) disimulasikan 2026-12-23, uji mundur gagal, fan chart hanya ilustrasi. Fase 4 (b) dan (c) selesai
2026-12-23; (a, versi sebelum keputusan MSCI) dan (d) selesai 2026-12-24. Pita paper = Kilian sejak 2026-12-24. Bab 5 direplikasi sebagian. Draf paper (Data, Methodology, Robustness, dan Results §4.1 karhutla) ada di `paper/`. FIRMS: S-NPP diganti NOAA-20 2026-11-05.

## 2026-12-24 (Kamis malam, sesi kedua): skenario (d) di paper, tinjauan berita, venue nasional
- **Paper, skenario (d) karhutla:** §2.4 (data hotspot dan ONI, tiga batasan ukuran), §3.6 (kalibrasi, uji SVAR, aturan a priori, daya uji), §4.1 (hasil). Tabel 4 (fiskal) dan 5 (daya uji) dibuat `laut.naskah` (F478, F480).
  Kalibrasi ditulis sebagai hasil utama; "tidak terdeteksi" selalu bersama daya uji. Tidak ada estimasi ulang. Skenario (a) tetap ditahan. Lima rujukan baru, metadatanya dicek di Crossref/OpenAlex.
- **Temuan saat menulis:**
  1. **Angka −0,13 pp Bank Dunia tidak mencakup kebakaran** (F482, Box A.3 hlm. 26): dampak El Niño lewat panas dan kekeringan, "likely to be conservative". Di paper ditulis sebagai batas bawah, bukan taksiran dampak karhutla.
     Slide yang dirujuk tinjauan 23/12 tidak memuat angka itu; sumbernya laporan lengkap.
  2. Rp60 T diucapkan pemerintah sebagai "paling tidak" untuk semua bencana 2026 (F262). Di paper tetap batas atas *untuk karhutla*, dengan alasan yang disebut (termasuk banjir, tidak ada angka terpisah).
  3. `metode-fase3.md` dikoreksi: yang memuat ketiga angka kalibrasi adalah keempat pita 90%, bukan rentang titik estimasinya.
  4. Respons inflasi yang negatif **disebut** di paper dalam satu paragraf pendek, termasuk bahwa tiga dari empat pita tidak memuat nol, dengan alasan mengapa tidak ditafsirkan. Kalau dihilangkan, pembaca tidak tahu. Bisa dihapus bila pengguna tidak setuju.
- **Berita** (`research/2026-12-24-tinjauan-berita.md`; F484–F493): hari tenang. **ARB 7% diperpanjang sampai 30/6/2027** (F486), jadi masih berlaku saat keputusan MSCI dan bisa berubah di dalam jendela [0,+20].
- **Venue nasional:** 4 entri baru, tidak ada yang cocok sekarang. Tenggat ≤30 hari: KISMA 31/12, DAICEB 10/1, WECC 22/1; ketiganya **tidak disarankan**, jadi tidak perlu tindakan kecuali pengguna berminat.
- **Rutin:** `laut.markets`, `laut.djppr` (tidak ada rilis baru, s.d. 22/12), `laut.gdelt`, `laut.firms` ✅ (s.d. 23/12; bursa libur 24–25/12). Berkas timer ikut di-commit.
- **Verifikasi:** test **289/289 lolos** (+2, tabel baru); PDF 14 halaman tanpa rujukan yang hilang.

**Tugas berikutnya (25/12 →):**
1. **Perlu persetujuan pengguna:** (i) ukuran hotspot lain untuk (d); (ii) galat proyeksi pendapatan resmi sebagai sumber guncangan DSA; (iii) cara menangani ARB 7% di event study keputusan MSCI (F486). Butir 3–15 di sesi keenam masih menunggu tinjauan.
2. Paper: hasil skenario (b) dan (c) di bagian Results (angka F456, F457, F475 sudah ada).
3. Awal Januari: inflasi dan cadangan devisa Desember, realisasi APBN 2026, cek PCPS 2026Q4; pantau nilai *debt switching* (F470, F488). WYE Research Prize (≈2/2) masuk jendela ≤30 hari pada 3/1.
4. Cek kewajiban valas BI (F491, status `?`) di IRFCL/SDDS.

## 2026-12-24 (Kamis malam): skenario Fase 4 (a) dan (d), pita Kilian di paper
- **Keputusan pengguna:** rancangan (a) dan (d) disetujui (semua saran); pita Kilian menjadi bawaan paper; HIEEC (5/1) dan AEDC ADB (15/1) dilewati.
- **Urutan kerja:** rincian mekanis ditulis di `metode-fase3.md` sebelum koefisien hotspot atau angka (a) dihitung, test ditulis sebelum hasil, dan daya uji dihitung sebelum koefisien dibaca. Rincian mekanis itu
  **tidak di-commit terpisah** sebelum hasilnya, jadi urutannya hanya tercatat di sini; rancangannya sendiri sudah di-commit 23/12 (2e77afd).
- **Hasil** (rincian: `metode-fase3.md`; ledger F475–F481):
  1. **(a) MSCI Standalone, sebelum keputusan:** arah rupiah tidak teridentifikasi (selang λ memuat nol). Kasus tengah −0,34 s.d. +0,18 poin log; terberat −2,96 s.d. +1,55. Batas dampak langsung di kasus terberat: BI Rate 0,69 pp,
     PDB 0,82%, utang/PDB +0,37 pp. Arus keluar bertahap dan premi risiko tidak tercakup, dan π adalah asumsi.
  2. **(d) Karhutla:** hotspot **tidak terdeteksi** di SVAR (p 0,44 untuk PDB). Daya uji rendah: hanya dampak ≥0,73% PDB yang terdeteksi dengan peluang 80%. Kalibrasi yang dipakai: PDB −0,13% + Rp60 T = utang/PDB +0,28 pp (2027Q4), +0,19 pp (2031Q4).
  3. **Pita Kilian:** dihitung ulang untuk (b) dan (c). BI Rate naik 0,50–0,81 pp di h = 8 sesudah depresiasi tetap kokoh (4 dari 4). Respons REER terhadap BI Rate hanya punya satu pita tanpa nol dari 36.
- **Kode:** `laut.skenario` (+ skenario a, pita Kilian), `laut.skenario_karhutla` (baru), `svar.bootstrap_fits` (pemisahan dari `bootstrap_irf`, hasil sama), `laut.sources noaa_oni`. Paper: Tabel 4, §3.3, §5.2, §5.3.
- **Perlu diketahui:**
  - Tanda inflasi di (d) negatif (−0,56 s.d. −0,73 pp, tiga dari empat pita tanpa nol), berlawanan dengan dugaan. Bukan uji a priori dan uji F tidak signifikan, jadi tidak dilaporkan sebagai temuan.
  - Ukuran HOT (simpangan log dari median kuartal) memberi bobot besar pada musim sepi. Terlihat setelah serinya dihitung; rancangan tidak diubah.
- **Verifikasi:** test **287/287 lolos** (+16); PDF paper terkompilasi tanpa rujukan yang hilang.
- **Keputusan pengguna (malam):** skenario **(d) ditulis di paper sekarang; (a) ditahan sampai keputusan MSCI**. Belum dikerjakan: sesi dihentikan karena biaya, dilanjutkan di sesi baru.
- **Rutin:** `laut.djppr` ✅ (tidak ada rilis baru, s.d. 22/12), `laut.gdelt` ✅ (s.d. 23/12), `laut.firms` ✅ (s.d. 23/12), `laut.markets` ✅ lewat timer (s.d. 23/12). **Belum:** tinjauan berita 24/12 dan pindai kompetisi.

**Tugas berikutnya (25/12 →):**
1. **Lanjutan sesi ini:** tulis (d) di paper (Data, Methodology, Results; angka F478–F480, tabel lewat `laut.naskah`), tinjauan berita sejak 23/12 malam, pindai kompetisi (giliran nasional), lalu commit dan push.
   Butir 3–15 di sesi keenam masih menunggu tinjauan pengguna.
2. Usulan desain baru (perlu persetujuan): ukuran hotspot lain untuk (d); galat proyeksi pendapatan resmi sebagai sumber guncangan DSA.
3. Awal Januari: inflasi dan cadangan devisa Desember, realisasi APBN 2026, cek PCPS 2026Q4; pantau nilai *debt switching* SBN Covid (F470). WYE Research Prize (≈2/2) masuk jendela ≤30 hari.

## 2026-12-23 (sesi keenam, tanpa pengguna): bagian B, Fase 4 (b)/(c), Bab 5, draf paper
- **Lingkup:** sepuluh tugas berurutan dari pengguna. Semua dikerjakan; dua di antaranya hanya sebagian menurut lingkup aslinya: (a) dan (d) baru rancangan, dan pencarian CfP malam ini hanya internasional.
  Tidak ada yang dikirim, didaftarkan, dibayar, atau di-*push*.
- **Hasil utama** (rincian: `metode-fase3.md`; Bab 5: `spesifikasi-disertasi.md`):
  1. **Uji mundur stochastic DSA GAGAL untuk kedua guncangan** (syarat ≥11 dari 18 untuk kedua rasio): B1 7 dan 1, B2 14 dan 9 (utang/PDB; bunga/pendapatan; F452). Penyebab utama: galat proyeksi resmi.
     Fan chart 2031Q4 hanya ilustrasi; peluangnya **tidak ditawarkan untuk paper**.
  2. **(b) BI Rate +50 bp:** tambahan bunga setahun penuh Rp0 / 4,4 / 8,7 T pada penerusan 0 / 50 / 100% (asumsi; F456). SVAR: REER turun di dampak dan naik di h = 8 di keempat awal sampel; PDB dan inflasi
     tidak cukup kuat untuk diklaim.
  3. **(c) Depresiasi 10%:** utang/PDB +1,23 pp, bunga +Rp12,2 T (F457). SVAR (depresiasi **riil** 10 poin log): BI Rate naik 0,50–0,81 pp di h = 8, 12 dari 12 kombinasi dan 4 dari 4 pita tanpa nol. Ini temuan
     SVAR yang paling kokoh.
  4. **Pita bootstrap 90% yang dipakai selama ini terlalu sempit:** cakupan nyata 87% di h = 1, tetapi 73% (atau 64%) di h = 8; Kilian 84–87% (F465). Dengan Kilian, penguatan REER di (b) h = 8 tidak lagi berbeda dari nol.
  5. **Bab 5:** dengan data disertasi hasil digitasi Gbr 5.2, 94% dari 47 koefisien dalam 2 SE; dengan data kita 60% (kredit A) dan 62% (B), **di bawah toleransi 85%** (F467). Dua bacaan kredit tidak bisa dibedakan.
     Koefisien ekspektasi inflasi 1,22 tidak direproduksi bahkan dengan data disertasi (0,52).
  6. Penurunan SBN asing 15/4/2019 dan 17/5/2022 bertepatan dengan jatuh tempo FR0069 dan FR0061 (F459). Penjualan dan pelunasan tidak bisa dipisahkan tanpa data per seri.
- **Dua klaim lama dikoreksi** (terlihat saat menulis paper): `IRATE_ADJ` tidak lagi membalik tanda REER di vintage 22/12 (F468); dan blok domestik **menolak** kestabilan di 2005Q3 dengan Hamilton (p 0,016 dan 0,005),
  sumbernya persamaan PDB, bukan persamaan suku bunga (F462).
- **Draf paper** `paper/` (EN, 11 hlm.): Data, Methodology, Robustness. Placeholder: abstrak, Introduction, Results, Conclusion, pernyataan AI, nama penulis. Tabel dibangun `laut.naskah` dari berkas hasil.
- **Rutin:** `laut.markets` ✅, `laut.djppr` ✅ (s.d. 22/12), `laut.gdelt` ✅, `laut.firms` ✅ (s.d. 22/12); tambahan tinjauan berita 23/12; ledger F452–F474; 5 CfP baru di `kompetisi-venue.md`.
- **Verifikasi:** test **271/271 lolos** (+55 sejak sesi kelima). Aturan bagian B, (b)/(c), dan Bab 5 di-commit sebelum hasilnya dihitung.

**Penyimpangan yang perlu diketahui:**
- Skenario (b)/(c): label "nol menurut urutan" ditambahkan **setelah** tabel pertama terlihat, untuk respons dampak yang nol karena urutan rekursif. Tidak ada angka atau aturan yang berubah.
- Bab 5: identitas seri dan ketidakcocokan kredit sudah terbaca dari Gbr 5.2 **sebelum** aturan ditulis. Setelah hasil pertama, ekspektasi 2000Q3 ditambahkan supaya n = 44 seperti yang tertulis (B 64% → 62%, putusan sama).
- Uji VIX (27/10) tidak punya aturan ¼ sebelum estimasi; aturan itu baru ada sejak kanal energi. Draf paper menyebutkannya.
- Uji cakupan pita: 120 set data dan 200 ulangan, supaya selesai ±1 menit. Galat simulasinya ±3–4 pp per sel.

**Perlu ditinjau pengguna** (yang terpenting dulu; pilihan yang diambil, lalu alternatifnya):
1. **Pita paper:** pita lama tetap bawaan sesuai permintaan. Saran: jadikan Kilian bawaan di paper. Alternatif: laporkan keduanya, seperti Tabel 4 draf.
2. **Rancangan (a) MSCI dan (d) karhutla:** menunggu persetujuan (tabel a1–a4 dan d1–d4 di `metode-fase3.md`; cukup jawab "setuju semua"). Belum dijalankan.
3. **Aturan uji mundur:** satu guncangan lolos hanya bila **kedua** rasio lolos. Alternatif: dinilai terpisah; B2 utang/PDB (14 dari 18) lolos menurut bacaan itu.
4. **Pendapatan dimasukkan ke penggerak B2**, diundi bersama primer. Alternatif: hanya lima penggerak di desain.
5. **Bab 5:** pertumbuhan kredit tahunan untuk bacaan A, konstanta di tiap persamaan, instrumen berurutan, PDB dunia dalam rupiah. Alternatif sudah dijalankan sebagai kepekaan; putusannya sama. Untuk ekstensi disarankan kredit B dan
   ukuran output gap selain BN.
6. **Skenario (c):** semua valas bergerak bersama dolar, dan satuan SVAR adalah depresiasi riil, bukan nominal. Alternatif: pisahkan yen dan euro; ubah satuan lewat penerusan harga.
7. **Skenario (b):** kenaikan permanen; pembiayaan baru = SBN neto 2027 × porsi rupiah. Alternatif: penerbitan bruto (paparan lebih besar).
8. **Titik tengah versi pasar:** 8,12% dan Rp18.442 ditahan sampai 2031. Alternatif: kembali bertahap ke asumsi resmi.
9. **"Utang tidak stabil"** = utang/PDB naik selama 2031 di luar efek kurs. Alternatif: 2031Q4 di atas 2026Q4 (juga dilaporkan).
10. **2026Q4** = outlook resmi dikurangi Jan–Sep, tanpa guncangan. Alternatif: guncangan mulai 2026Q4.
11. **Bunga efektif** dipisah rupiah dan valas, selisih tetap −0,26 pp terhadap yield 10 tahun. Alternatif: satu suku bunga.
12. **B1:** simpangan BI Rate diteruskan satu banding satu ke yield 10 tahun; titik awal 2020Q4 memakai SVAR s.d. 2019Q4.
13. **Aturan reaksi fiskal** masuk sebagai simpangan dari jalur primer resmi.
14. **Konversi:** rata-rata tahunan kurs dan yield dipakai di keempat kuartal; PDB dihaluskan Boot–Feibes–Lisman; B2 memakai deflator historis, titik tengah memakai IHK; pendapatan IMF × 0,880.
15. **Paper:** judul kerja, ejaan Inggris -ise, sitasi pengarang–tahun, dan kalimat *acknowledgements* (menyebut "my father") perlu persetujuan. Draf ini tulisan AI sebagai bahan; tulis ulang dengan kata sendiri dan isi pernyataan AI
    sesuai aturan jurnal.

**Tugas berikutnya (24/12 →):**
1. **Keputusan pengguna:** butir 1 dan 2 di atas; HIEEC (5/1, US$35); AEDC ADB (15/1, saran: lewati).
2. Setelah disetujui: jalankan (a) dan (d).
3. Usulan desain baru (perlu persetujuan): galat proyeksi pendapatan resmi sebagai sumber guncangan DSA.
4. Awal Januari: inflasi dan cadangan devisa Desember, realisasi APBN 2026, cek PCPS 2026Q4; pantau nilai *debt switching* SBN Covid (F470).

## 2026-12-23 (sesi kelima): data prasyarat bagian B (stochastic DSA)
- **Lingkup:** permintaan pengguna: kumpulkan data saja. **Tidak ada simulasi, estimasi, atau fan chart.** Desain B tidak diubah.
- **Kode dan data:** `laut.profil_utang` (olah tanpa jaringan; `unduh` = 42 dokumen + cek transkripsi), 5 kelompok data di `data/raw/fiskal/`, 4 berkas olahan. Sumber,
  definisi, tabel, dan celah: `docs/data.md` "Data bagian B". Ledger F435–F451.
- **Hasil:**
  - (1) Profil jatuh tempo: SBN lengkap per seri, 8.962,40 T = stok resmi. Pinjaman (1.364,53 T, 13,2% utang) belum punya jadwal resmi per tahun; World Bank IDS hanya batas atas.
  - (1) *Refixing* resmi ada untuk 9 titik awal uji mundur. Akhir 2025 dan 2026 tidak terbit: SBN dihitung 17,2%; utang total 14,9–28,1%, atau ≈25,3% bila porsi pinjaman tetap.
  - (2) Jalur resmi ada sampai **2029**, bukan 2031. Bunga UU APBN 2027 Rp650,31 T (sama dengan RAPBN). Proyeksi lama tersedia untuk 9 titik awal.
  - (3) Batas 60% dan 3% terkonfirmasi: UU 17/2003 untuk pusat, PP 23/2003 untuk kumulatif pusat + daerah.
  - (4) Bunga/pendapatan konsolidasian LKPK 2024 = 15,0% (pusat 17,1%).
- **Verifikasi:** test **216/216 lolos** (+18). 599 baris transkripsi dan 8 kutipan hukum dicek mesin di halaman yang dikutip; 86 baris tidak bisa dicek mesin (46 gambar, 40 IMF dari salinan teks).
  Jumlah per seri = total tercetak di 13/13 tanggal.
- **Status B:** semua prasyarat terpenuhi. Simulasi belum dimulai.
- **Masalah terbuka:** Buku II Nota Keuangan 2027 dan lampiran Perpres 115/2026 tidak ditemukan; LKPK 2025 belum bisa diunduh; perlakuan APBN atas kupon SKB yang
  dikembalikan BI belum jelas.

**Keputusan pengguna (2026-12-23, malam; rincian: `metode-fase3.md` "Bagian B: keputusan pengguna"):**
1. 2030–2031 menahan nilai 2029; IMF hanya pembanding.
2. *Refixing* pinjaman 2026Q3 = porsi akhir 2024 (78,8%); kepekaan 14,9–28,1% utang total.
3. Titik tengah: UU untuk 2027, titik tengah rentang KEM-PPKF untuk 2028–2029.
4. `DEBT_NEW` 2026Q3 diisi utang valas turunan Rp3.160,67 T. **Sudah dikerjakan**: hanya baris 2026Q3 di `fiskal_kuartalan.csv` yang berubah.
5. SKB yang kuponnya dikembalikan BI dikeluarkan dari paparan Fase 4 (b).

**Tugas berikutnya:** lihat sesi keenam di atas. Daftar semula:
1. **Bagian B**: rincian mekanis dulu, lalu uji mundur 2015Q4–2023Q4, lalu fan chart. Sesudahnya Fase 4 (b) dan (c).
2. **Keputusan pengguna:** ikut HIEEC (5/1, US$35) atau tidak.
3. Awal Januari: inflasi dan cadangan devisa Desember, realisasi APBN 2026, yield Desember, cek PCPS 2026Q4.
4. Januari: tenggat WYE Research Prize (≈2/2) masuk jendela ≤30 hari; cek AYEC 11.0.

## 2026-12-23 (sesi keempat): estimasi kanal fiskal di SVAR (bagian A)
- **Lingkup:** permintaan pengguna: estimasi bagian A. Pengguna juga menyetujui bagian B ("chart design in part B", dibaca sebagai desain
  stochastic DSA dengan fan chart). B **tidak dimulai**: menurut desainnya sendiri, prasyarat data (1) dan (2) harus ada dulu.
- **Kode:** `svar.with_fiscal`, `fiscal_data`, `fiscal_runs`, `fiscal_verdict`, `scaled_response`, `fiscal_report`; `laut.svar fiskal` (±1 menit, termasuk
  `ekstensi`). Rincian mekanis, aturan putusan, dan test struktur ditulis sebelum estimasi. `indicator_bands` bisa memakai bootstrap yang sudah ada.
- **Hasil: persamaan fiskal tidak teridentifikasi, baseline tetap.** Rincian dan tabel: `metode-fase3.md`.
  - Guncangan PDB tidak menurunkan bunga/pendapatan di tren patah (+0,05, pita 90% [−0,04; 0,12]). COMM benar di 3/3.
  - Tanpa cek itu pun aturan ¼ gagal: FIS/galat 0,09 (Hamilton), −0,08 (HP), −0,14 (tren patah).
  - Respons FIS terhadap BI Rate +50 bp berbeda tanda antar-de-tren, jadi tidak dipakai untuk skenario Fase 4 (b). Usul: akuntansi *refixing*.
- **Kepekaan awal sampel baseline** (`svar.start_fits`, `start_report`, `laut.svar awal`; tanpa FIS): respons REER terbesar terhadap BI Rate +0,85 bila sampel mulai
  2003Q2, −0,57 bila mulai 2006Q1 (Hamilton). Bentuk jalurnya sama di 12/12 kombinasi: turun di dampak, naik di h = 5..8. Episode 2005Q3–Q4 hanya menjelaskan sebagian.
  **Keputusan pengguna:** dilaporkan di paper (draf paragraf EN sudah ada), dan skenario Fase 4 (b)/(c) memakai empat awal sampel. Aturannya di `metode-fase3.md`.
- **Verifikasi:** test **198/198 lolos** (+6). Dua run `laut.svar fiskal` identik. Kanal ekuitas tidak berubah setelah refaktor.
- **Masalah terbuka:** cek validitas memakai rata-rata h = 0..4, pilihan yang ditetapkan sebelum hasil
  tetapi tidak tertulis di desain yang disetujui (dua bacaan lain memberi putusan yang sama).

**Tugas berikutnya:** lihat sesi kelima 23/12 di atas (prasyarat bagian B sudah dikumpulkan).

## 2026-12-23 (sesi ketiga): blok fiskal tahap 1
- **Lingkup:** permintaan pengguna "Start fiscal block". Data, akuntansi utang, dan desain tahap 2. **Tidak ada estimasi.**
- **Kode:** `laut.fiskal` (olah + laporan, tanpa jaringan; `unduh` untuk SEKI/SSKI dan cek transkripsi), 7 seri baru di `laut.sources`,
  `data/raw/fiskal/apbn_kita.csv`, `tests/test_fiskal.py`. Paket baru di `.venv` dan `requirements.txt`: `xlrd` (membaca `.xls` BI).
- **Hasil** (F426–F429; rincian `metode-fase3.md`):
  - Bunga/pendapatan 17,6% di 2026Q3, di atas 15% sejak 2023Q2 (basis pemerintah pusat).
  - Utang/PDB +0,9 pp sejak 2020Q4: bunga, primer, kurs, dan SFA menambah 21,0 pp; pertumbuhan dan inflasi mengurangi 20,0 pp.
  - i − g = −3,7 pp di 2026Q3 karena deflator, bukan pertumbuhan riil. Rasio tetap tidak turun setahun terakhir karena kurs dan SFA.
- **Cacat sumber** (F432–F433): IFS kumulatif tanpa keterangan sejak 2020Q3 dan 2001 salinan 2003; QPSD 2015Q2 salinan dan 2024Q3 salah; QGFS ditolak.
- **Verifikasi:** test **192/192 lolos** (+14). Utang/PDB 41,25% dan 40,31% (resmi 41,26% dan 40,30%). Semua 38 baris transkripsi cocok dengan halaman yang dicatat.
- **Masalah terbuka:** (1) rincian valas utang 2026Q3 belum ada; (2) profil jatuh tempo dan jalur resmi 2027–2031 belum dicari (prasyarat DSA); (3) profil
  kuartalan 2005 (bunga) dan 2013 (belanja) lemah.

**Tugas berikutnya:** lihat sesi keempat 23/12 di atas (bagian A sudah diestimasi).

## 2026-12-23 (sesi kedua): estimasi kanal premi ekuitas
- **Lingkup:** satu tugas pengembangan atas permintaan pengguna, sesuai desain a priori 2026-11-04 (sampel 2003Q2–2026Q2, n = 93).
- **Kode:** `svar.equity_runs`, `equity_2026`, `equity_verdict`, `equity_report`; `laut.svar ekuitas`. `with_premium` mendapat opsi
  `last` (urutan c) dan `_premium_row` mendapat `episodes`/`sign`. Aturan putusan dan test struktur ditulis sebelum estimasi.
- **Hasil: tidak lolos, baseline tetap.** Rincian dan tabel: `metode-fase3.md`.
  - (a) q/galat 1,17 (Hamilton), 0,61 (HP), 1,05 (tren patah), tetapi tren patah eksplosif (modulus 1,029).
  - (c) q terakhir: −0,06, 0,22, −0,03. Hasilnya bergantung urutan.
  - Kontribusi q hampir seluruhnya dari 2026Q2; q tidak menjelaskan depresiasi 2024–2025.
  - Cek validitas terpenuhi untuk (a): inovasi q 2026Q1 negatif di 3/3.
- **Verifikasi:** test **171/171 lolos** (+4). Keluaran kanal spread identik dengan 22/12 setelah refaktor. Dua run ekuitas identik.
- **Instrumen EIDO** (desain disetujui pengguna sebelum estimasi; `event.passthrough`, `svar.equity_lambda_runs`, `laut.svar lambda`, ±10 detik).
  Proxy-SVAR kuartalan ditolak karena kekuatannya hanya dari 2026Q2; diganti λ harian dari lima pengumuman MSCI.
  - λ = 0,016, selang 90% [−0,035; 0,067]. Aturan 1: 2 dari 3 de-tren (syarat 3). **Aturan 2: tidak konklusif.** Aturan 3: tidak kokoh
    (tanpa 16/10 tandanya berbalik). Plasebo THB signifikan (p 0,018).
  - Kegunaan: rentang λ untuk skenario MSCI Fase 4. Baseline tetap. Test **178/178 lolos** (+7).
- **Masalah terbuka:** (1) arah kausal saham–rupiah di 2026Q2 tidak teridentifikasi dengan restriksi nol kuartalan; (2) `laut.event` dan
  dokumen tahap 2 menulis JISDOR ditetapkan pagi, padahal terbit sore sejak 5/4/2021 (halaman BI perlu dibaca langsung).

**Tugas berikutnya:** lihat sesi keempat 23/12 di atas.

## 2026-12-23 (Rabu malam): mengejar workflow yang terlewat 10/11–22/12
- **Lingkup:** pengguna meminta semua tinjauan berita dan run yang terlewat dan masih bisa dipulihkan. Tidak ada tugas pengembangan.
- **Akibat hari terlewat:**
  - **`laut.markets` tidak berhenti.** Timer terus berjalan; IHSG dan JISDOR lengkap. Dari 19/10 sampai 23/12 hanya dua valuasi PHEI
    hilang: 4/11 (sudah diketahui, F352) dan **25/11** (baru ditemukan). Tidak ada salinan Wayback. Sebabnya tidak bisa dilacak karena
    journal hanya tersimpan sejak 2/12. Tidak diinterpolasi; pembanding kasar: FR0108 DJPPR 25/11 7,67%.
  - **Tenggat lomba:** WYE Essay Prize (17/12) lewat tanpa sempat diputuskan.
- **Arsip:** `laut.gdelt` ✅ 45 hari (96/96 file per hari). `laut.firms` ✅ 45 hari NRT, dan SP diperpanjang (MODIS s.d. 31/10, VIIRS s.d. 30/9).
  `laut.djppr` ✅ s.d. 21/12: non-residen Rp943,56 T. `laut.sbn_benchmark` ✅ tetap s.d. 18/12. `laut.equity` ✅ November.
- **Tinjauan berita** (`research/2026-12-23-tinjauan-berita.md`, 38 kueri Exa), ledger **F377–F425**. Inti:
  - MSCI menghapus BRPT dan BRMS dari Standard (12/11), lalu membantah kabar pelunakan (24/11). Keputusan tetap ≤30/6/2027.
  - BI-Rate 6,00% (18/11) dan 6,25% (16/12). FFR 4,00–4,25% (9/12). Yield 10 th 8,12%, JISDOR 18.442.
  - APBN Jan–Nov: defisit 1,80% PDB, bunga Rp547,2 T (18,7% pendapatan). Transaksi berjalan Q3 −0,5% PDB.
  - Wakil presiden berganti (12/11 dan 11/12). Kerusuhan Papua sejak 2/12 (62–67 tewas).
  - **Pertanyaan lama terjawab:** ambang bunga 15% memang ada di laporan S&P (F409); posisi utang 30/9 Rp10.326,93 T (F398).
- **`laut.event`:** keterangan `EVENTS["2026-11-11"]` diisi, dijalankan ke `output/2026-12-23/`. Jendela [0,+20] Oktober lengkap: EIDO −3,8 (p 0,29),
  IHSG −6,0 (p 0,16). Review November positif, tetapi hari 0-nya sama dengan pengunduran diri Wapres.
  - **Koreksi angka lama:** perbaikan hari libur 22/12 mengubah CAR IHSG jendela panjang (13/5 [0,+20] −7,7 → −12,1). Dicatat di
    `metode-fase3.md`. EIDO dan kesimpulan hari 0 tidak berubah.
- **Kompetisi/venue:** 7 baris baru. Tenggat ≤30 hari: **HIEEC 5/1/2027 (13 hari)**. Tidak ada yang didaftarkan atau dibayar.
- **Verifikasi:** test **167/167 lolos** (setelah perubahan `event.py`). Close Sensex dan kenaikan SBN 12/11 dicek ke sumber lain.
- **Masalah terbuka:** (1) bunga utang versi UU APBN 2027 belum dicek; (2) sebab `nm-online` lolos
  tanpa jaringan (8/11) belum diketahui; (3) klaim inflow SBN Rp71,3 T belum terjelaskan (F406).

**Tugas berikutnya:** lihat sesi kedua 23/12 di atas (estimasi kanal premi ekuitas selesai).

## 2026-12-22 (sesi kedua): data diperbarui, sampel sampai 2026Q3, replikasi dibekukan
- **Keputusan pengguna:** replikasi disertasi memakai data Oktober, ekstensi memakai data baru s.d. 2026Q3.
- **Data:** `laut.sources` dijalankan ulang (45/45 seri). Cadangan lengkap sebelumnya: `data/backup/raw_2026-12-22`. Vintage beku:
  `data/vintage/2026-10`. IMF merevisi neraca nasional Indonesia sejak 2008Q1.
- **Kode:** `laut.build` membuang bulan/kuartal yang belum lengkap dan menulis `ch4_levels_replikasi.csv`; `laut.svar` dibagi menjadi
  `replikasi` dan `ekstensi`; `BRIDGE_END` = 2026Q3.
- **Hasil:** keluaran replikasi identik dengan 28/10 (91% dalam 2 SE). Baseline tetap. Temuan yang berubah: `metode-fase3.md`.
- **Test:** **167/167 lolos** (+4). Asersi 4 test ekstensi ditulis ulang mengikuti temuan baru: gap COVID, VIX, energi, premi.
- **Masalah terbuka:** (1) ~~sampel kanal ekuitas~~ (diputuskan 23/12: 2026Q2); (2) awal Januari:
  yield Desember dan cek PCPS 2026Q4; (3) 2026Q3 belum diuji sebagai patahan.

## 2026-12-22 (Selasa): persiapan pergantian tahun untuk `laut.markets`, `laut.djppr`, `laut.sbn_benchmark`
- **Lingkup:** hanya tiga perbaikan kode atas permintaan pengguna. Workflow harian (tinjauan berita, kompetisi, ledger) tidak
  dijalankan.
- **`laut.markets`:** JISDOR 31 Desember tidak dihitung sebagai hari bursa kecuali IHSG punya bar, jadi tidak ada lagi
  peringatan `[BASI]` palsu di akhir tahun.
- **`laut.djppr`:** dokumen dipilih dari tanggal deskripsi (sebelumnya "2026" di judul), dua terbaru selalu diunduh ulang, dan
  arsip dipisah per tahun. Rincian: `docs/data.md`.
- **`laut.sbn_benchmark`:** file dua tahun terbaru di daftar selalu diunduh ulang (sebelumnya hanya yang judulnya memuat tahun
  berjalan, sehingga kuotasi akhir Desember bisa terlewat setelah 1 Januari).
- **Arsip:** `laut.djppr` ✅ s.d. **18/12**: non-residen 942,97 T (−1,53). +480 baris, 46.687 baris lama tidak berubah, identitas
  baris baru ≤0,01 T.
  `laut.sbn_benchmark` ✅ s.d. **18/12** (sebelumnya 30/10): SUN 10 th FR0108 8,09%; rata-rata November 7,67%, Desember s.d.
  18/12 7,96%. +140 baris harian, 19.978 baris lama tidak berubah.
- **Verifikasi:** test **163/163 lolos** (+14); 160/160 di `master`, tanpa 3 test `event.py` yang belum di-commit.
- **Masalah terbuka:** ~~angka 18/12 di atas belum masuk ledger~~ (F404–F405, 23/12). ~~`laut.build` belum dijalankan ulang~~ (selesai, sesi kedua).

## 2026-11-08, dikerjakan Senin pagi 9/11 (±06.30–08.30 WIB): workflow harian penuh, mencakup 6–7/11 yang terlewat
- **Lingkup:** pengguna meminta "Run 8/11 workflow (missed 7/11)". Sesi 6/11 hanya mengerjakan timer, jadi tinjauan
  berita juga belum ada untuk 6/11. `research/2026-11-08-tinjauan-berita.md` mencakup 5/11 malam s.d. 9/11 pagi.
- **Akibat hari terlewat: tidak ada.** Timer menyimpan PHEI valuasi 6/11 pada 6/11 20.00 (IGSYC 10 th 7,7033%). Laptop mati
  sampai 8/11 14.01, jadi slot Sabtu 07.00 menyusul saat boot. Percobaan pertama gagal koneksi pada ketiga sumber; percobaan
  ulang 14.34 sukses tanpa peringatan. Run manual 9/11 06.35 tidak menambah data. Cek angka luar: IHSG 5.050,43 = CNBC/BEI;
  JISDOR 18.130 = halaman BI; FR0108 PHEI 7,6312% vs HIMDASUN 7,623%.
- **Tinjauan berita** (24 kueri Exa), ledger **F353–F376**. Inti:
  - **Saham teknologi global rontok**: Nasdaq −5,5% (5/11), Nikkei −6,0%, Kospi −6,0%, Taiex −4,5% (6/11). **IHSG +0,40% ke
    5.050,43** (6/11); sepekan −0,13%. Asing 6/11 net beli Rp328 M, sepekan net jual Rp167 M, YTD Rp98,08 T (cocok dengan F270).
  - **Cadangan devisa Okt US$146,8 mlr** (+0,5). **Sukuk global US$3 mlr** (10 th 6,25%, 2,2×). **Lelang SUN 10/11** Rp30 T,
    seri baru FR0113. JISDOR 18.130. CDS 100,16 (5/11).
  - **Kasus penyadapan:** tersangka keempat, timsus, dugaan makar "didalami" (sangkaan). Aksi 10/11: penyelenggara aksi besar
    tidak terverifikasi.
  - NFP AS +165 rb; peluang kenaikan FFR Desember ±77%. Brent −13,3% sepekan ke 98,32.
  - **MSCI 12/11 pagi WIB:** Mirae memperkirakan BRMS turun ke Small Cap, BRPT mungkin dihapus, outflow pasif ≤Rp1,2 T (estimasi).
  - Hotspot SiPongi 55 → 165 (6–7/11). Siaran Kemenhut kini menyebut NOAA-20 sebagai sumber (menjawab sebagian F345).
  - **Cek klaim:** IDN Times "YTD pekan lalu Rp97,21 T" tidak cocok dengan angka resmi 97,921 T (X); "Brent −16% sepekan"
    mencampur roll kontrak. Proyeksi KSSK 5,4–5,5% (3/11) belum ada di ledger dan kini dicatat (F362). Pernyataan Hashim
    "rupiah Rp21.000" (29/10) dicatat sebagai pernyataan; angkanya skenario pembicara (F376).
- **Kompetisi/venue:** tenggat ≤30 hari yang eligible: **tidak ada** (terdekat WYE 17/12, 38 hari; masuk ≤30 hari pada
  17/11). Sapuan: BKF/Kemenkeu (tidak ada lomba rutin; DJPK "Peran APBN dan APBD" masuk tabel, R/S) dan reputasi WYE (badan
  hukum tidak ditemukan; biaya opsional dan hadiah berupa kredit program sendiri → ⚠ ringan). Log 5/11 yang terlewat diisi.
  Tidak ada yang didaftarkan atau dibayar.
- **Tugas pengembangan: data kanal premi ekuitas** (desain 4/11):
  - `src/laut/equity.py` (baru): fetcher Yahoo `interval=1mo&range=max` untuk ^JKSE, ^KS11, ^TWII, ^KLSE, ^BSESN →
    `data/raw/markets/yahoo_1mo_<nama>.csv`. Dua jebakan format ditemukan dari data asli: (1) bar bulanan bertanggal 1 pukul
    00.00 waktu bursa, jadi tanpa `gmtoffset` semua bulan bergeser satu; (2) Yahoo menambahkan bar "langsung" kedua untuk
    bulan berjalan (kelima indeks). Bulan berjalan tidak diarsip; bulan ganda/kosong/close kosong = error. Revisi Yahoo atas
    bulan lama dilaporkan `[CATATAN]`.
  - **Cek data:** close bulanan ^JKSE = close harian akhir bulan di `yahoo_adj_ihsg.csv` + `yahoo_ihsg.csv` pada **61 bulan**
    (2021-10 s.d. 2026-10), selisih maks 0 (lebih ketat dari rencana rata-rata kuartalan). IHSG Okt 5.057,05 = BEI (F270).
    KOSPI Okt 5.730,74 konsisten dengan "−11,7% sepekan ke 5.059,69" (CNBC). Tidak ada bulan kosong di kelima indeks.
  - `laut.build`: `EQ_REL` (4 sebaya) dan `EQ_REL_XT` (KLCI + Sensex, kepekaan (b)) di `ch4_levels`, 2000Q1–2026Q3.
    Regresi terhadap HEAD: 0 nilai berubah di 107 baris × semua kolom lama.
  - **Terlihat sebelum estimasi** (dicatat di `metode-fase3.md`; aturan keputusan tidak diubah): q turun dari −28,7 (2025Q4) ke
    −46,5 (2026Q1) dan −84,1 (2026Q2). Varian tanpa Korea/Taiwan turun lebih kecil (−33,3 → −39,0 → −60,0), jadi sebagian
    penurunan berasal dari kenaikan KOSPI/TAIEX relatif terhadap KLCI/Sensex.
- **Verifikasi:** test **146/146 lolos** (+10, `tests/test_equity.py`). Tujuh mutasi (tanpa `gmtoffset`, tanpa filter bulan
  berjalan, tanpa pembuangan bar langsung, cek tanpa batas bulan, tanpa cek bulan kosong, jumlah alih-alih rata-rata, tanpa
  `dropna`) semuanya tertangkap. `laut.equity` jalan penuh (status 0). Tidak ada estimasi baru, jadi tidak ada `output/`.
- **Masalah terbuka:**
  - **`nm-online` tidak menahan run pertama setelah boot** (8/11): unit mulai 14.01.27, Python sudah jalan paling lambat
    14.01.31 (tiap sumber gagal setelah 50 detik percobaan ulang), jadi `nm-online` selesai dalam ±4 detik tanpa jaringan.
    Sebabnya belum diketahui (log sistem boot itu tidak terbaca; awalan `-` menyembunyikan status gagalnya). Percobaan ulang
    menolong kali ini, tetapi di slot terakhir sebelum PHEI berganti satu hari bisa hilang.
  - Perubahan 6/11 (Yahoo `IDR=X` dikeluarkan) dan semua perubahan hari ini belum di-commit.
  - CDS 6/11 dan angka ISPA nasional sesudah 2/11 belum ditemukan.

**Tugas berikutnya (9/11 →):**
1. Senin 9/11 malam: cek timer 20.00 (PHEI 9/11). Selasa 10/11: hasil lelang SUN, aksi Hari Pahlawan, IHK AS.
2. **Tugas pengembangan: estimasi kanal premi ekuitas** (`svar.equity_runs`) sesuai desain 4/11: urutan (a) dan (c),
   kepekaan (b), tiga de-tren, aturan ≥ ¼ galat HD REER, cek modulus, cek validitas inovasi q 2026Q1. Test urutan (a) vs (c).
3. Kamis 12/11 pagi: hasil MSCI Index Review → perbarui `EVENTS`, jalankan `laut.event`.
4. 17/11: WYE masuk jendela ≤30 hari, jadi minta keputusan pengguna (ikut atau tidak; esai turunan terpisah).
5. (Kecil) Cari tahu kenapa `nm-online` lolos tanpa jaringan setelah boot, mis. log `nm-online` tanpa `-q` di unit.

## 2026-11-06 (Jumat pagi ±06.30–08.10 WIB): kegagalan `laut.markets` terlihat + timer systemd
- **Lingkup:** dua usulan sesi sebelumnya, atas permintaan pengguna. Workflow harian (tinjauan berita, ledger) belum dijalankan.
- **`laut.markets`:** keluar 1 bila ada `[GAGAL]` atau `[BASI]`. PHEI basi = valuasi lebih tua dari hari bursa terakhir, dengan
  hari ini baru ditagih mulai 20.00 WIB. Hari bursa = IHSG ∪ JISDOR dari arsip, bukan kalender hari kerja: 22 hari kerja tanpa
  bar IHSG dalam 12 bulan semuanya penutupan bursa, dan bar Yahoo bisa telat (3/11 belum ada pada 4/11 06.45), sedangkan JISDOR
  tidak. Biaya: paling banyak satu peringatan palsu setahun (JISDOR terbit 31/12/2025 saat bursa tutup).
- **Timer (`deploy/systemd/`, di-symlink ke `~/.config/systemd/user`):** Sen–Jum 20.00, cadangan Sel–Sab 07.00 WIB, 4 percobaan
  berselang 30 menit, lalu peringatan desktop.
- **Verifikasi:** test **135/135 lolos** (+15), enam mutasi kode semuanya tertangkap test. Run uji lewat systemd 06.39 ✅
  (tanpa data baru). Tiga temuan dari uji, semuanya diperbaiki atau dicatat di bawah:
  1. **`OnFailure=` berjalan pada setiap percobaan gagal**, bukan saat percobaan habis (5 notifikasi untuk 4 percobaan, disuntik
     lewat drop-in sementara). Perbaikan: `RestartMode=direct`. Uji ulang: 4 percobaan, 1 notifikasi, isi benar.
  2. **Laptop tidur 06.56–07.32**, jadi slot 07.00 menyusul 07.32:04, sebelum Wi-Fi tersambung: `[GAGAL] ihsg` (ConnectionError),
     keluar 1, percobaan ulang otomatis 08.02:59 ✅ tanpa peringatan. Ini kegagalan sungguhan pertama yang tertangani.
     Perbaikan: `ExecStartPre=-nm-online` menunggu jaringan sampai 120 detik.
  3. **Yahoo `IDR=X` rusak:** close 3–5/11 ±17.500, padahal JISDOR 18.094–18.148 (selisih −3,2 s.d. −3,7%). Dari 488 bar yang
     tumpang tindih dengan JISDOR, 35 punya close di luar rentang low–high dan 11 selisih >1,5%.
- **Masalah terbuka:**
  - **Timer tidak menolong bila laptop tidur terlalu lama.** Bila baru bangun setelah halaman PHEI berganti, valuasi hari itu hilang
    dan run tetap sukses, tanpa peringatan. `Linger=no`: timer juga berhenti saat pengguna log out.
  - **Keputusan pengguna:** Yahoo `IDR=X` dikeluarkan dari `laut.markets`, karena kurs sudah memakai JISDOR dan seri ini tidak
    dipakai analisis. `yahoo_usdidr.csv` dibiarkan sebagai arsip beku. IHSG tetap dari Yahoo `^JKSE` (belum ada sumber lain).

**Tugas berikutnya:** sama seperti entri 5/11 di bawah, kecuali `laut.markets` kini otomatis. Malam ini 20.00 adalah slot pertama
yang menagih valuasi hari itu; cek `journalctl --user -u laut-markets.service -n 30 -o cat`.

## 2026-11-05 (Kamis malam ±19.55 WIB): workflow harian penuh, mencakup 4/11 yang terlewat
- **Lingkup:** pengguna meminta "Run daily workflow" dan mencatat satu hari terlewat. Tidak ada tinjauan terpisah untuk
  4/11; `research/2026-11-05-tinjauan-berita.md` mencakup 4–5/11.
- **Akibat hari terlewat:** **PHEI valuasi 4/11 hilang permanen** (halaman sudah 5/11, Wayback terdekat 29/4; F352). Tidak
  diinterpolasi. Modul lain tidak rugi: JISDOR, Yahoo, GDELT, dan FIRMS bisa di-backfill.
- **Tinjauan berita** (28 kueri Exa), ledger **F323–F352**. Inti:
  - **PDB 2026Q3 5,47% yoy** (konsensus 5,20%; Q2 5,29%). Permintaan domestik melambat (andil 5,90 → 5,21). Percepatan dari net
    ekspor dan inventori + diskrepansi. Kenaikan residual +0,25 mirip selisih konsensus +0,27, tetapi itu kecocokan besaran,
    bukan atribusi. PDB nominal +11,24%, deflator implisit +5,47% (hitungan). TPT Agu 4,75%, TPAK turun.
  - **Kasus dugaan penyadapan:** tiga tersangka ditahan 3/11, KSP diberhentikan 4/11. **TNI siaga total 20.980** (telegram
    2/11, kaitan tidak dikonfirmasi). Aksi dilaporkan 10/11. GDELT 4/11 terburuk dalam lima hari arsip terakhir (F341).
  - **Demokrat menguasai Kongres; Brent 94,62 (−8,67%).** IHSG 4.919,77 dan 5.030,26. JISDOR 18.094. IGSYC 7,7040%. CDS ±100.
  - **Cek klaim:** kurs Menkeu Rp17.508 adalah rata-rata Jan–Okt (JISDOR 17.509; Oktober 17.996). Empat angka media ditandai X
    (F351), termasuk CNBC Research yang mencantumkan nilai PDB 2025Q3 sebagai 2026Q3.
- **Arsip:** `laut.markets` 19.54 WIB ✅; `laut.djppr` ✅ (+15 baris, hanya 3/11); file Oktober DJPPR terdaftar lagi, jadi masalah
  terbuka 4/11 selesai; `laut.sbn_benchmark` ✅ (kuotasi tetap s.d. 30/10, tidak ada baris hilang); `laut.gdelt` ✅.
- **Kompetisi/venue:** tenggat ≤30 hari yang eligible: **tidak ada** (terdekat WYE 17/12, 42 hari). Dari daftar "Belum dicari":
  Econometric Game (R, lewat kampus) dan PKM-RSH (R/S). Temuan: **Economix FEB UI** menerima siswa SMA perorangan (S; tanggal
  edisi berikut belum ada). ⚠: Lomba Esai Eropa, WASET ICMM, ICGEFB. Tidak ada yang didaftarkan.
- **Tugas pengembangan: FIRMS S-NPP → NOAA-20** (menggantikan tugas data premi ekuitas, karena merusak data harian):
  - **Temuan:** NOAA menghentikan S-NPP permanen 2/11 13.00 UTC. FIRMS tetap menjawab tanpa error, jadi 3–4/11 tersimpan sebagai
    "0 hotspot" di tengah musim karhutla. Ini kegagalan diam-diam ketiga dalam dua hari, ketahuan karena angka 0 tidak cocok
    dengan SiPongi 215. Pemberitahuan NOAA sudah ada sejak 3/8.
  - **Perbaikan `laut.firms`:** sensor `n20` (NOAA-20, 2018-04–; yearly `viirs-jpss1`), `end` = 1/11 untuk S-NPP (2/11 parsial),
    VIIRS kosong saat MODIS melihat api = data hilang, `stale_series` memberi `[PERINGATAN]`. `laut.karhutla`:
    `sensor_overlap`, dan jendela perbandingan antartahun berhenti di 1/11.
  - **Kalibrasi:** NOAA-20/S-NPP **1,003** pada 3.077 hari, korelasi log 0,974, tahunan 0,978–1,043, musim 0,968–1,035 (F349).
    Dibaca sebagai kelanjutan tanpa faktor koreksi; seri tidak disambung.
  - **Temuan sampingan:** 54 hari lama S-NPP bernilai 0 padahal MODIS melihat api, termasuk 11–16/7/2026 (F350). Baris dibuang.
- **Verifikasi:** test **120/120 lolos** (+5). Regresi terhadap HEAD: 0 nilai berubah pada 24.342 baris sama; 55 baris dibuang
  (54 hari kosong + 2/11 parsial). `laut.karhutla` jalan penuh → `output/2026-11-05/karhutla_*`, termasuk `karhutla_overlap_n20.csv`.
- **Masalah terbuka:**
  - Bila SiPongi kehilangan S-NPP, seri harian resminya mungkin ikut berubah sejak 2/11 (`?`, F345).
  - Net asing penutupan 5/11, BRS PDB asli, dan pemisahan inventori vs diskrepansi belum ada.
  - Klaim lama "2026 vs 2015/2019" di tinjauan sebelumnya memakai S-NPP dengan hari kosong. Efeknya kecil (selisih ±2,4% dengan
    NOAA-20), tetapi angka untuk paper harus dihitung ulang dari seri baru.
  - PHEI bergantung pada run hari kerja. Pengguna bisa memutuskan apakah `laut.markets` dijadwalkan otomatis.
  - Semua perubahan 5/11 dan file DJPPR/FIRMS baru belum di-commit.

**Tugas berikutnya (6/11 →):**
1. Jumat 6/11: rutin `laut.markets`; tinjauan berita (statistik mingguan BEI, cadangan devisa Okt, NFP AS, batas janji ISPA).
2. **Tugas pengembangan: data kanal premi ekuitas** sesuai desain 4/11 (tertunda dari 5/11): fetcher Yahoo bulanan, cek
   terhadap arsip harian, kolom `EQ_REL`, test. Timestamp bulanan harus memakai `gmtoffset`; bulan berjalan yang belum
   lengkap tidak boleh masuk kuartal. Estimasi baru setelah data lolos cek.
3. Selasa 10/11: pantau aksi. Setelah 12/11: perbarui `EVENTS["2026-11-11"]`, jalankan `laut.event`.

## 2026-11-03, dikerjakan Rabu pagi 4/11 (±06.40–07.15 WIB): workflow harian penuh untuk 3/11
- **Lingkup:** pengguna meminta "Run daily workflow (for 3/11/2026)". Ini melengkapi entri 3/11 pagi di bawah (tugas
  terjadwal saja). Sebelumnya di sesi ini: PHEI valuasi 3/11 diselamatkan 06.45 WIB, sebelum PHEI menimpanya dengan
  valuasi 4/11 sore ini (pengguna bertanya apakah masih bisa dipulihkan).
- **Tinjauan berita** `research/2026-11-03-tinjauan-berita.md` (18 kueri Exa), ledger **F304–F322**. Inti:
  - IHSG −3,78% ke 4.904,29, terendah sejak Okt 2020; asing net jual (tiga angka berbeda basis, F305 `?`).
  - Lelang SBSN laku Rp16,65 T dari target 10 T, tetapi 72% di SPNS dan yield PBS +27 s.d. +60 bp vs 6/10.
  - JISDOR 18.148; PHEI 10 th 7,7181%; CDS 5 th 103,79. Brent settle 104,77 (2/11) dan 103,60 (3/11).
  - KSSK triwulan III: stabil, tetapi tekanan meningkat sejak Oktober. APBN s.d. Okt "on track"; tidak ada pajak baru
    9/11. Ratas 2/11 tanpa kebijakan baru. RKAB nikel 2027 akan dipangkas. Hotspot nasional 189 (2/11).
  - Pemilu sela AS: hasil belum ada per 4/11 07.00 WIB.
- **Arsip:** semua modul ✅. JISDOR gagal koneksi pada percobaan pertama, berhasil saat diulang (18.148, langsung dari
  halaman BI, bukan cadangan Yahoo). Bar Yahoo ^JKSE 3/11 belum ada (arsip IHSG s.d. 2/11).
- **Dua kegagalan diam-diam di pipeline, ditemukan dan diperbaiki:**
  1. **`laut.djppr`: riwayat Oktober hilang.** DJPPR membuka file November (isinya 2/11 saja) dan menghapus file
     Oktober (s.d. 30/10) dari daftar dokumen. `build_history` hanya membaca dokumen terdaftar, jadi
     `sbn_kepemilikan_harian.csv` melompat dari 30/9 ke 2/11 (−315 baris) tanpa error. Perbaikan: argumen baru
     `build_history(docs, arsip=...)` mengisi tanggal yang tidak dimuat dokumen terdaftar dari arsip
     `kepemilikan_harian_2026.csv`, dengan `sumber` = nama arsip, dan `main` mencetak `[CATATAN]` (22 hari, 1–30/10).
     Dokumen terdaftar tetap diutamakan.
  2. **`laut.sbn_benchmark`: seluruh 2026 hilang.** File DJPPR "per 30 Oktober 2026" memakai titik desimal (sebelumnya
     koma). `PCT_RE` dan `PRICE_RE` hanya menerima koma, sehingga file terbaca 0 baris, dan `sun_benchmark_harian.csv`
     kehilangan 772 baris 2026. Perbaikan: regex menerima `.` dan `,`; `build` sekarang error bila dokumen kuotasi
     terbaca 0 baris (validasi diperketat, bukan dilonggarkan).
  - **Verifikasi:** dibanding versi tercatat (HEAD), 19.958 baris benchmark dan 46.627 baris kepemilikan identik
    nilainya; 0 baris hilang. Yang bertambah hanya tanggal baru (benchmark 26–30/10; kepemilikan 30/10 dan 2/11).
    FR0108 30/10 7,60% (cek harga→yield lolos). `docs/data.md` mencatat keduanya.
- **Kompetisi/venue:** tenggat ≤30 hari yang eligible: **tidak ada** (terdekat WYE 17/12, 43 hari). Sapuan: nasional
  (LKIR BRIN: dihentikan 2022, diganti IRIFair khusus mahasiswa, R; AYEC USU S/R) dan internasional (konferensi mahasiswa
  Asia). Temuan utama: **CURE (Azim Premji University)**, abstrak makro, eligible sebagai S1 per November. Edisi 2027
  (tenggat 15/11/2026) belum eligible; **CURE 2028 (≈15/11/2027) masuk tabel target**. IAFOR IURS dan APEF URC ⚠ komersial.
- **Tugas pengembangan: desain a priori kanal premi ekuitas** (`docs/metode-fase3.md`, blok 2026-11-04), ditulis sebelum
  seri q dihitung:
  - q = rata-rata kuartalan [100·log IHSG − ¼ Σ 100·log (KOSPI, TAIEX, KLCI, Sensex)], mata uang lokal, de-tren seperti
    variabel bertren. Sampel penuh 2003Q2–2026Q2 (n = 93), tidak terpotong seperti kanal spread.
  - Urutan … IRATE → q → REER (q kontemporer hanya di REER). Kepekaan: (b) tanpa KOSPI/TAIEX (siklus teknologi), (c) q
    terakhir.
  - Aturan: kontribusi shock q ≥ ¼ galat HD REER 2024Q1–2026Q2, tanda sama, di 3 de-tren. Pelajaran dari kanal spread
    yang ditambahkan sebelum melihat q: varian eksplosif (modulus ≥ 1) = tidak lolos; cek validitas inovasi q 2026Q1 < 0
    (pembekuan MSCI 28/1).
  - Baseline tidak diubah. Menjadikan q variabel ke-11 juga perlu uji ulang alasan hlm. 79 disertasi.
- **Verifikasi:** test **115/115 lolos** (+3: arsip DJPPR mengisi tanggal tak terdaftar; titik desimal; dokumen kuotasi
  0 baris = error).
- **Masalah terbuka:**
  - File final Oktober DJPPR belum terdaftar lagi; cek di run berikutnya (bila muncul, `[CATATAN]` hilang).
  - Siaran pers resmi KSSK triwulan III belum ditemukan di bi.go.id; angka F311 dari media.
  - Bar Yahoo ^JKSE 2–3/11 untuk `laut.event` (kolom `patahan` masih kosong).
  - File mentah baru di `data/raw/djppr/files/` (9D307232 November, A0C9238A Oktober, A9884E18 kuotasi) belum di-commit.
    A0C9238A adalah satu-satunya salinan PDF Oktober yang sudah tidak terdaftar.

**Tugas berikutnya (4/11 →):**
1. Rabu 4/11: tinjauan berita 4/11 (**hasil pemilu sela AS**, IHSG 4/11, statistik mingguan BEI bila terbit), rutin
   `laut.markets` (PHEI valuasi 4/11).
2. **Tugas pengembangan: data kanal premi ekuitas** sesuai desain 4/11: fetcher Yahoo bulanan, cek terhadap arsip harian,
   kolom `EQ_REL`, test. Estimasi baru setelah data lolos cek.
3. Kamis 5/11: PDB 2026Q3 (BPS). ±6/11: cadangan devisa Okt; batas janji ISPA gratis (F248). Jumat 6/11: NFP AS.
4. Setelah 12/11: perbarui keterangan `EVENTS["2026-11-11"]` dan jalankan `laut.event`.

## 2026-11-03 (Selasa pagi ±06.10–07.00 WIB: tugas terjadwal saja)
- **Lingkup:** pengguna meminta "Run scheduled tasks". CronList kosong, jadi tugas terjadwal = item bertanggal di
  ROADMAP B/F + daftar 3/11 di entri 2/11. **Tinjauan berita penuh, sapuan kompetisi, dan tugas pengembangan utama
  (desain a priori kanal premi ekuitas) belum dikerjakan.**
- **Arsip:**
  - `laut.djppr` ✅, data baru s.d. **30/10**: non-residen 917,00 T (+2,17; resmi +4,26, swasta ±−2,09), total tetap
    (F301). DJPPR mengganti file PDF, sehingga ±400 baris `sbn_kepemilikan_harian.csv` berubah. Yang berubah hanya
    kolom `sumber` (nama file); nilai 1–29/10 dicek identik.
  - `laut.gdelt` ✅ (s.d. 1/11 UTC; 2/11 UTC belum lengkap). `laut.firms` ✅ (NRT s.d. 1/11).
  - `laut.sbn_benchmark`: tanpa pembaruan (s.d. 23/10).
  - `laut.markets`: hanya 2/11 (terlalu pagi). **Jalankan lagi sore/malam** untuk PHEI dan JISDOR 3/11.
- **Cek terjadwal (ROADMAP F):**
  - RDG BI November: **17–18/11**, keputusan 18/11 (siaran pers BI 27/308/DKom; F302). Baris F ditutup.
  - ISPA gratis (jendela ≈2–6/11): kebijakan tertulis pusat **belum ada** per 3/11 pagi. Angka Kemenkes terbaru 365.434
    kasus 20/8–26/10. Usulan DPR merujuk Perpres 59/2024 Ps. 52(1)(o): bencana masa tanggap darurat tidak dijamin
    BPJS (F303, S; pasal belum dicek ke JDIH).
  - Lelang SBSN 3/11 (F293): **hasil baru keluar sore**, belum masuk ledger. Pemilu sela AS 3/11: hasil Rabu pagi WIB.
- **Tugas terjadwal: penanda patahan IHSG 2/11 + event November Index Review di `laut.event`.**
  - `BREAKS = {"IHSG": {"2026-11-02": …}}` dan fungsi `crossed_breaks`. `_car_rows` menambah kolom **`dari`**
    (tanggal awal jendela) dan **`patahan`**: tanggal patahan yang return-nya masuk jendela. `ytd_share` ikut
    menambah `patahan`. Jendela ditandai, tidak dibuang, karena model pasar IHSG ditaksir dengan komposisi lama.
  - `EVENTS["2026-11-11"]` (setelah close AS → hari 0 = 12/11 di kedua bursa). Sebelum ada data sesudah 11/11,
    `_car_rows` melewatinya. Keterangannya perlu diperbarui setelah pengumuman.
  - **Yang perlu diingat saat membaca hasil:** IHSG [0,+20] peristiwa 15/10 akan melintasi 2/11 (hari ke-11). Untuk 12/11:
    [−5,−1] sudah komposisi baru seluruhnya, [−20,−1] melintasi patahan. Jendela [0,+20] 15/10 juga memuat hari
    pengumuman 12/11 (tumpang tindih peristiwa, belum ditandai otomatis).
  - **Temuan data:** bar harian Yahoo ^JKSE 2/11 pagi ini kosong (NaN), padahal semalam lengkap. Arsip `yahoo_ihsg.csv`
    (`laut.markets`) sudah memuat bar 2/11 yang cocok dengan F286, tetapi `yahoo_adj_ihsg.csv` (`laut.event`) berhenti
    di 30/10. Akan terisi saat Yahoo pulih (`merge_csv`), jadi tidak ada perubahan kode.
  - Dokumentasi: `docs/data.md` (paragraf patahan komposisi IHSG); ROADMAP A/B/F diperbarui.
  - **Verifikasi:** test **112/112 lolos** (+2: `crossed_breaks`; IHSG ditandai vs EIDO tidak, hari 0 Nov = 12/11,
    `[−5,−1]` vs `[−20,−1]`, `ytd_share`). Test `ytd_share` lama disesuaikan: peristiwa sesudah data terakhir tidak punya
    hari 0. `laut.event` dijalankan pada data riil (`output/2026-11-03/event_msci*.csv`). Dibandingkan output 29/10:
    612 baris sama, 595 jendela dengan L sama identik (maks |ΔCAR| 0,0001). 17 lainnya adalah [0,+20] peristiwa 15/10
    yang bertambah panjang karena data baru. Kolom `patahan` masih kosong karena data IHSG event baru s.d. 30/10.

**Tugas berikutnya (3/11 sore → 4/11):**
1. Selasa 3/11 sore/malam: `laut.markets` (wajib; PHEI 3/11), **hasil lelang SBSN** ke ledger, tinjauan berita penuh 3/11
   (sejak 2/11 malam: Brent settle 2/11, CDS, hasil ratas Istana 2/11), sapuan kompetisi.
2. **Tugas pengembangan: desain a priori kanal premi ekuitas** di `metode-fase3.md` (keputusan pengguna 2/11; rencana di
   entri 2/11). Belum ada yang ditulis.
3. Rabu 4/11: hasil pemilu sela AS. Kamis 5/11: PDB Q3 BPS. ±6/11: cadangan devisa Okt.
4. Setelah 12/11: perbarui keterangan `EVENTS["2026-11-11"]`, lalu jalankan `laut.event`. Pertimbangkan penanda tumpang
   tindih peristiwa (jendela [0,+20] 15/10 memuat 12/11).

## 2026-11-02 (Senin malam ±20.10–22.00 WIB: rutin hari kerja, sapuan kompetisi keempat, estimasi kanal premi Indonesia)
- **Jadwal/cron:** tidak ada tugas terjadwal (CronList kosong, tidak ada notifikasi antrean). "Tugas terjadwal" hari ini
  diambil dari ROADMAP F: HSC keluar IHSG, inflasi Okt, PMI, `laut.sbn_benchmark` mingguan.
- **Arsip harian:**
  - `laut.markets` ✅: PHEI valuasi 2/11 (10 th **7,6894%**; 30/10 7,6275), JISDOR **18.161**, IHSG 5.096,83.
  - `laut.djppr`: belum ada data baru (tetap s.d. 29/10).
  - `laut.gdelt` ✅: 1/11 (423 event, 4 protes).
  - `laut.firms` ✅: VIIRS 31/10 1.340, 1/11 1.758.
  - `laut.sbn_benchmark`: kuotasi DJPPR belum diperbarui (tetap s.d. 23/10).
- **Tinjauan:** `research/2026-11-02-tinjauan-berita.md`, ledger **F286–F300**. Temuan:
  - **Inflasi Okt (BPS): 0,22% mtm, 3,23% yoy**, inti **2,56%** (Sep 2,84%), sedikit di bawah konsensus (F288; F280
    diganti bagian inflasinya).
  - **Neraca dagang Sep surplus US$3,36 mlr** (konsensus ±1,8); Jan–Sep 10,61 mlr vs 33,54 setahun lalu (F289).
  - **PMI Okt 54,0**, tertinggi sejak Mar 2024; pesanan ekspor rekor sejak 2011 (F290).
  - **IHSG hari pertama tanpa 81 saham HSC: +0,79% ke 5.096,83**, terendah intraday 4.981,52; konstituen 837 (F286). Asing
    net jual ±Rp375 M (basis mendekati reguler). Klaim "sepekan Rp4,20 T semua pasar" (CNBC) **tidak konsisten** dengan
    YTD resmi BEI (selisih 3,06 T), jadi status `?`. "YTD Rp126 T" adalah pasar reguler, bukan semua pasar (F287).
  - Rupiah JISDOR 18.161, spot 18.156, intraday 18.186 (F291). Yield 10 th PHEI +6,2 bp; Bloomberg intraday 7,78% (F292).
    CDS 30/10 104,2–104,9 (F294).
  - **MSCI November Index Review: 11/11 (AS) = 12/11 pagi WIB**, efektif 1/12; jadwal resmi MSCI (F295). Roadmap F
    "pertengahan Nov (tanggal belum dicek)" ditutup.
  - Lelang SBSN 3/11: 8 seri, target Rp10 T (F293). Brent Januari −4% ke ±108,6 (Iran–Qatar; OPEC+ tahan) (F296).
  - Karhutla: SiPongi high confidence 31/10 **96** (F297). ISPA Kemenkes 333.470 kasus per 21/10. **Kebijakan tertulis
    pusat untuk ISPA gratis belum ditemukan** (F298; tindak lanjut F248). F106 (≈175.000, `?`) diganti angka resmi.
  - Ratas ekonomi di Istana 2/11, hasil belum diumumkan (F300). Komite Sadar akan melanjutkan aksi, belum ada tanggal
    (F299).
- **Langkah 2 workflow (kompetisi), sapuan keempat:** tenggat ≤30 hari **tidak ada** (terdekat WYE 17/12, 45 hari).
  Dua pencarian:
  - Nasional: **LKI SSK BI** terakhir 2021 (2016–2021: terbuka umum WNI, ID/EN, tenggat Agu–Sep, Rp40 jt). Edisi
    2022–2026 tidak ditemukan. Masuk tabel sebagai **S**, tidak aktif.
  - Internasional, esai pemuda lembaga multilateral: yang aktif hanya **Nottingham–World Bank Asian Economics Essay**
    (UNMC + WBG, kategori SMA dan S1, ≈Agu; topik tetap; **S/R**). ADBI terakhir 2022; IMF–WB 2026 hanya lomba video
    untuk warga Thailand; MAS-ESS khusus pelajar di Singapura. ASBN (R) dicatat. WYE: menyebut diri non-profit, "esai
    pertama gratis"; badan hukum belum dicek.
- **Tugas pengembangan: estimasi kanal premi Indonesia sesuai desain a priori 2026-11-01.**
  - **Data:**
    - `sources.us_cpi` (FRED CPIAUCSL) untuk varian riil.
    - `build.py` menambah kolom **SUN10Y, SPREAD_ID, SPREAD_ID_REAL** (2007Q2–2026Q3). Semua kolom lama dicek identik.
    - IHK AS **Okt 2025 tidak pernah terbit** (penutupan pemerintah AS), jadi diisi interpolasi log-linear, hanya bulan
      itu (`US_CPI_GAPS`; error bila sumber kemudian memuatnya).
    - **Bug ditemukan dan diperbaiki sebelum dipakai:** `shift(4)` menurut posisi membuat y/y 2026Q1–Q2 membandingkan
      kuartal yang salah setelah celah. Kini `yoy_pct` memakai periode.
  - **Model:** `svar.with_premium` (urutan … IRATE → s → REER; s kontemporer hanya di REER, lag di semua persamaan
    domestik), `premium_runs` (3 de-tren × tanpa/nominal/riil/nominal + dummy Q1), `drop_idle_dummies`, CLI
    `laut.svar premi`. Sampel efektif **2007Q4–2026Q2, n = 75** (data 2007Q2 + 2 lag; desain menulis 77).
  - **Hasil (`output/2026-11-02/svar_premi_indonesia*.csv`, tabel lengkap di `metode-fase3.md`):**
    - **Aturan a priori tidak terpenuhi.** Spread nominal menyumbang −0,32 / +0,30 / +0,07 dari galat REER −3,61 / +3,55 /
      +3,31 (Hamilton / HP / tren patah), yaitu 2–9%. Kesimpulan "shock REER sendiri" bertahan; **baseline tidak diubah**.
    - s tidak signifikan di persamaan REER (p F 0,44–0,69). Tanda dampak sesuai teori (REER −0,33 s.d. −0,39 per 1 SD),
      tetapi IRATE turun, bukan naik atau tetap.
    - Varian riil lolos hanya di Hamilton (−1,42 dari −4,62). Itu kepekaan, bukan jalan kedua. Dummy Q1 tidak berpengaruh.
    - **Temuan tak terduga:** (1) spread nominal memuat sikap BI (IRATE→s +0,21–0,24 pp di dampak). Di Hamilton, s
      membalik IRATE→REER (+1,02 → −0,73, pita 90% di bawah nol) dan modulus terbesar 1,015 (eksplosif). (2) Di sampel
      2007Q4–, tanda galat REER 2024–2026 berbeda antar-de-tren (Hamilton negatif; HP dan tren patah positif).
  - **Verifikasi:** test **110/110 lolos** (+5: `fill_months`, `yoy_pct`, kolom spread, struktur `with_premium` +
    identitas HD, aturan keputusan dan temuan). Run `laut.svar premi` ±1 menit; suite penuh `laut.svar` tidak dijalankan
    ulang (bagian lain tidak berubah; kolom lama `ch4_levels.csv` identik).
- **Masalah terbuka:**
  - Premi yang bersih dari sikap BI (spread 10 th − 1 th? residu terhadap ekspektasi BI-rate) perlu desain a priori baru
    sebelum diestimasi. Premi ekuitas (AR EIDO sebagai instrumen, metode #2) lebih sejalan dengan event study.
  - Penanda patahan IHSG 2/11 di `laut.event` dan `docs/data.md` belum dikerjakan (tugas 3 kemarin).
  - CDS 2/11 belum ada; settle Brent 2/11 belum; hasil ratas Istana belum diumumkan.

**Keputusan pengguna 2026-11-02 malam: lanjut ke kanal premi ekuitas** (bukan versi kedua spread SBN). Belum ada
yang ditulis atau diestimasi. Rencana (tulis dulu sebagai desain a priori di `metode-fase3.md` sebelum estimasi):
- **Data (dicek 2/11):** Yahoo `range=max&interval=1mo` punya riwayat panjang dalam mata uang lokal: ^JKSE (1990–),
  ^KS11 (1996–), ^TWII (1997–), ^KLSE (1993–), ^BSESN (1997–). ^SET.BK dan PSEI.PS hanya 1 observasi; ^STI bolong
  (157 bulan sejak 1987). EEM 2003-05–, EIDO 2010-06–.
- **Ukuran utama:** premi ekuitas relatif q = 100·log IHSG − rata-rata 100·log (KOSPI, TAIEX, KLCI, Sensex), semua
  mata uang lokal, rata-rata kuartal, de-tren seperti variabel bertren. Mata uang lokal menghindari kaitan mekanis
  dengan kurs; ukuran USD (IHSG/IDR vs EEM) akan bias ke arah lolos bila q diurutkan sebelum REER.
- **Spesifikasi:** utama … IRATE → q → REER (q kontemporer hanya di REER, lag di semua persamaan domestik); kepekaan:
  q terakhir (setelah REER). Baseline pembanding di sampel yang sama; tiga de-tren.
- **Aturan keputusan:** sama dengan kanal premi SBN, yaitu kontribusi shock q ≥ ¼ galat HD REER 2024Q1–2026Q2 dengan
  tanda sama di ketiga de-tren.
- **Keterbatasan a priori:** sampel kuartalan berakhir 2026Q2, jadi guncangan MSCI Okt 2026 (2026Q4) di luar sampel;
  hanya peristiwa Jan dan Mei 2026 yang masuk.

**Tugas berikutnya (3/11 → 4/11):**
1. Selasa 3/11: rutin + `laut.markets` (wajib); **hasil lelang SBSN** (target Rp10 T; F293) masuk ledger; pemilu sela AS;
   `laut.djppr` dan `laut.sbn_benchmark` (cek pembaruan).
2. **Penanda patahan IHSG 2/11** di `laut.event` (dummy/pemotongan seri setelah 30/10) dan catatan di `docs/data.md`;
   tambahkan 12/11 (MSCI November Review) ke daftar peristiwa.
3. Kamis 5/11: PDB Q3 BPS; ±6/11: cadangan devisa Okt; pantau kebijakan tertulis ISPA gratis.
4. Lanjutan: putuskan (dengan pengguna) apakah kanal premi versi kedua layak didesain; event study regulasi ekspor Mei,
   H.10 setelah pembaruan; kompetisi: reputasi WYE/ATINER.

## 2026-11-01 (Minggu malam: rutin akhir pekan, sapuan kompetisi ketiga, data premi Indonesia tahap 2)
- **Arsip harian:**
  - `laut.markets`: hari libur, tidak ada valuasi baru (PHEI tetap 30/10).
  - `laut.djppr` ✅, data baru s.d. **29/10**: non-residen 914,83 T (−1,27); total +20,65 T = setelmen lelang 27/10.
  - `laut.gdelt` ✅: 30/10 (517 event, 1 protes), 31/10 (419, 6).
  - `laut.firms` ✅: VIIRS 30/10 1.847, 31/10 1.340 (mungkin belum lengkap).
- **Tinjauan:** `research/2026-11-01-tinjauan-berita.md`, ledger **F270–F285**. Temuan:
  - **BEI mingguan resmi:** semua pasar 30/10 net jual Rp138,71 M; **YTD Rp97,921 T** (menggantikan hitungan sendiri
    F259); IHSG sepekan −7,03%, kapitalisasi Rp8.862 T (F270).
  - **Koreksi internal (F271): YTD IHSG sejak F181 memakai basis yang salah.** 8.747,6 ternyata close 2/1/2026. Basis
    yang benar adalah close 30/12/2025 = 8.646,94, jadi YTD 30/10 = **−41,52%** (bukan −42,19%). Angka lama tidak
    dipakai di kode atau paper. Ini juga mengoreksi PROGRESS 30/10.
  - Brent settle 30/10: Des 117,64 (jatuh tempo), **Jan 113,43**, WTI 104,12; Oktober +13,6% (F272). Rupiah: penutupan
    spot beda antarumpan (Bloomberg 18.147, Refinitiv 18.120); JISDOR 18.138 tetap acuan (F273).
  - **BI menghentikan siaran pers mingguan arus modal sejak Maret 2026** (F275), jadi tidak ada lagi "data mingguan
    BI" yang perlu ditunggu. CDS ±103,5–104 pada 28–29/10 (F276).
  - OJK/BEI 31/10: alasan MSCI adalah *market dysfunction*; tahapan free float 15% mulai 31/3/2027; BEI menyebut 10/18
    kriteria terpenuhi penuh dan 2 negatif (F278). **IHSG tanpa 81 saham HSC mulai 2/11**, tanpa rebase, jadi ada patahan
    metodologi di seri IHSG (F279).
  - Konsensus inflasi Okt ±3,25% yoy (rilis 2/11); PDB Q3 konsensus 5,0% (rilis 5/11) (F280). SiPongi high confidence
    30/10 160 (F281). Polda DIY: 34 orang yang diamankan pada 28/10 sudah dipulangkan (F282). Klaim salah: "cadangan
    devisa US$114 mlr" (Suara; F284, X).
- **Langkah 2 workflow (kompetisi), sapuan ketiga:** tenggat ≤30 hari **tidak ada** (terdekat WYE 17/12, 46 hari).
  Dua pencarian:
  - Nasional: **LKTI BI 2026 tidak ditemukan** (sapuan kedua; hanya edisi 2025). Kandidat baru: LKI SSK BI (terbuka
    umum, edisi lama 2016/2018).
  - Internasional, jurnal ekonomi mahasiswa S1: UER (bergulir, wajib surat dosen "karya S1") dan Columbia, Stanford,
    Berkeley, serta UCL (S1 aktif; Columbia menolak siswa SMA). **Columbia Economic Review ≈Sep 2027** masuk tabel
    target (cocok setelah keputusan MSCI dan registrasi S1). Semua rating S.
- **Tugas pengembangan: premi Indonesia tahap 2 (riwayat yield 10 th + desain a priori).**
  - **Temuan sumber:** DJPPR menerbitkan **kuotasi harian Dealer Utama untuk SUN seri benchmark sejak 20/3/2007**
    (Excel 2007–2024, PDF 2025–2026, diperbarui mingguan) lewat API halaman yang sama dengan `laut.djppr`.
    - AsianBondsOnline tidak memadai: portalnya hanya memuat spread 2y–10y dan volatilitas.
    - BI SSKI Tabel 15 tidak memadai: akhir bulan hanya 2021–2024.
  - **Kode baru `src/laut/sbn_benchmark.py`** (dan `djppr.list_documents(page)` kini menerima halaman):
    - Mengunduh 13 dokumen kuotasi SUN. Excel dibaca per lembar; PDF dibaca dengan pemetaan posisi kolom, sehingga sel
      kosong tidak menggeser tenor.
    - Keluaran `data/processed/sun_benchmark_harian.csv` (19.958 baris; 10 th 4.738 hari, 2007-03-20 s.d. 2026-10-23)
      dan `sun10y_bulanan.csv` (236 bulan).
    - **Cek harga→yield** (kupon semesteran + bunga berjalan): 10 th |selisih| p99 0,011 pp. Enam hari tidak konsisten
      dikeluarkan dari agregat.
    - Validasi ketat menemukan masalah di file sumber yang kini dicatat eksplisit, tanpa melonggarkan validasi: sel 20 th
      berisi harga (2023), dua salah ketik tahun (2009, 2011), dan "NA" (2021–2022).
    - Filter median bergulir sempat dicoba lalu dibuang, karena menandai lonjakan Okt 2008 yang nyata (puncak 21,48%,
      28/10/2008, konsisten dengan harga). Bug offset kolom harga PDF ditemukan oleh cek harga dan diperbaiki.
  - **Temuan sampingan: OECD STES Indonesia = posisi akhir bulan** (vs akhir bulan DJPPR: korelasi 0,999, maks 0,17 pp).
    Spread tahap 1 (OECD − GS10) mencampur akhir bulan dengan rata-rata bulanan. Sekarang dipakai rata-rata DJPPR − GS10.
  - **Desain a priori** ditulis di `docs/metode-fase3.md` (blok 2026-11-01) sebelum estimasi:
    - sampel 2007Q2–2026Q2 (n = 77) dengan baseline pembanding di sampel yang sama;
    - urutan … IRATE → s → REER; ukuran utama spread nominal (varian riil dan dummy Januari hanya kepekaan);
    - aturan: kontribusi ≥ ¼ galat HD REER 2024Q1–2026Q2, tanda sama, di ketiga de-tren.
    - Catatan transparansi: spread nominal 2026 hanya 2,0–2,6 pp (dekat minimum sampel) karena UST ±5%, jadi ukuran
      utama a priori kecil kemungkinannya lolos.
  - Dokumentasi: `docs/data.md` (baris DJPPR, OECD = akhir bulan, "Belum tersedia"), `metode-fase3.md` (tabel sumber),
    ROADMAP E (tahap 2 [x], estimasi [ ]), dan perintah di `CLAUDE.md`.
  - **Verifikasi:** test **105/105 lolos** (+10: lembar Excel 2007-an, teks PDF dua halaman bergeser, satuan yield,
    koreksi tahun, cek harga, konflik duplikat). Tidak ada estimasi baru, jadi tidak ada `output/2026-11-01/`.
- **Masalah terbuka:**
  - Yield 2003Q2–2007Q1 (sebelum seri DJPPR) belum ada sumbernya.
  - Pergantian seri benchmark tiap Januari (melompat karena jatuh tempo) belum diuji dampaknya.
  - Lembar 2009 tenor 5 th: 90 baris tidak konsisten dengan harga (kemungkinan jatuh tempo di header salah; tidak
    memengaruhi 10 th).
  - IHSG patah komposisi pada 2/11 (perlu penanda di `laut.event`/seri harian).
  - CDS 30/10 belum ada. Klaim watchlist S&P DJI belum dicek ke sumber resmi.

**Tugas berikutnya (2/11 → 3/11):**
1. Senin 2/11: rutin + `laut.markets` (wajib); `laut.sbn_benchmark` (kuotasi DJPPR s.d. 30/10); **inflasi Oktober
   BPS** dan PMI masuk ledger; perilaku IHSG hari pertama tanpa HSC; neraca perdagangan September bila terbit.
2. **Estimasi kanal premi sesuai desain a priori 2026-11-01** (spread kuartalan dari `sun10y_bulanan.csv` − GS10;
   baseline pembanding 2007Q2–2026Q2; tiga de-tren; HD REER). Tidak ada perubahan desain setelah melihat hasil.
3. Penanda patahan IHSG 2/11 di `laut.event` dan catatan di `docs/data.md`.
4. Lanjutan: event study (regulasi ekspor Mei, H.10 setelah pembaruan), persamaan PDB parsimoni/BVAR; kompetisi:
   LKI SSK BI, reputasi WYE/ATINER.

## 2026-10-30 (Jumat malam, ±19.30–20.40 WIB: rutin penuh, sapuan kompetisi kedua, data premi Indonesia tahap 1)
- **Arsip harian:**
  - `laut.markets` ✅: PHEI valuasi 30/10 (10 th **7,6275%**; 29/10 7,5824), JISDOR **18.138**, IHSG 5.057,05.
  - `laut.djppr`: belum ada data baru (tetap s.d. 28/10).
  - `laut.gdelt`: 30/10 UTC belum lengkap (29/10 sudah di F255).
  - `laut.firms` NRT 29/10: VIIRS 2.400 (28/10: 2.184).
- **Tinjauan penuh:** `research/2026-10-30-tinjauan-berita.md`, ledger **F257–F269**. Temuan:
  - **IHSG −0,80% ke 5.057,05**, sepekan −7,03%, YTD hitungan sendiri −42,19%. Asing reguler net jual ±Rp170 M
    (sesi I sempat net beli 253 M); semua pasar menunggu BEI Sabtu (F257–F258).
  - **29/10 semua pasar terkonfirmasi Rp1,08 T** (investor.id; identitas nego +441,74 M). F230 → V; YTD hitungan sendiri
    s.d. 29/10 ±97,80 T (F259).
  - Rupiah: JISDOR 18.138, spot +0,03%, Oktober −1,42% (F260). PHEI 10 th +4,5 bp, 5 th +7,8 bp; CDS ±104 bp
    (F261).
  - **Menkeu (Rapimnas Kadin):** outlook belanja Rp3.942 T, pendapatan 3.208 T, defisit 734 T (2,85%; sama dengan F094).
    Tambahan belanja bencana termasuk karhutla ±Rp60 T, realokasi ±200 T. Pembiayaan tetap sesuai rencana walau yield
    ±7,7% (F262).
  - BI (Destry): inflow SBN Rp37 T sebelum MSCI; investor pindah ke tenor pendek (F263). OJK: 16/18, tidak layak
    *standalone* (F264).
  - **Brent Desember jatuh tempo 30/10**; acuan mulai 2/11 = Januari (±US$113,6 vs Des ±117,6; backwardation). Houthi
    mengklaim Ras Tanura/Rabigh/Abqaiq; Aramco belum konfirmasi (F265). Pernyataan dissent Cook/Hammack belum terbit
    (F266).
  - Karhutla: SiPongi high confidence 29/10 154 (118), Kalteng 17 dari 18 di provinsi prioritas; hujan BMKG 30–31/10
    (F267). BEM UI: tidak ada aksi 30/10, masih konsolidasi (F268).
  - **Koreksi sumber (F269, X):** "IHSG ditutup 4.993 (−2,04%)" (Persen.id/VIV/katabanten) adalah intraday 09.34
    dengan arus asing 29/10.
- **Langkah 2 workflow (kompetisi), sapuan kedua:** tenggat ≤30 hari **tidak ada** (terdekat WYE 17/12). Dua
  pencarian:
  - GUA: hanya mahasiswa S1 tahun terakhir/kedua dari akhir, jadi R sampai ±2029.
  - OJK KARISMA dan RGS IPC: R (tema dan tenggat Juni).
  - **LPS Call for Research:** S. Ada kategori mahasiswa S1; tenggat 2026 25/9, jadi siklus 2027 jatuh **setelah**
    keputusan MSCI. Masuk tabel "Target paper penuh" (perlu sudut stabilitas sistem keuangan).
- **Tugas pengembangan: data premi Indonesia (spread SBN 10 th − UST 10 th), tahap 1: sumber.** Ini kandidat Fase 3
  berikutnya menurut aturan a priori 28/10.
  - **Temuan sumber:** FRED `IRLTLT01IDM156N` (rujukan lama di `metode-fase3.md`) kini **404**. OECD Data Explorer STES
    `DF_FINMARK` hanya **2012-01–2024-12**; arsip OECD MEI di DBnomics 2012–2023; IMF MFS_IR kosong untuk Indonesia.
    Belum ada seri gratis yang menutup sampel SVAR 2003Q2–2026Q2.
  - **Kode:** `sources.oecd()` kini menerima `agency`/`version` (default lama tetap; `chn_gdp_yoy` diunduh ulang
    sebagai cek regresi dan ikut mendapat 2026Q3 = 4,5%). Parser dipisah ke `parse_oecd_csv` (urutkan, filter
    transformasi, tolak periode ganda). Katalog baru: `idn_bond10y` (OECD) dan `us_gs10` (FRED GS10). Dokumentasi:
    `docs/data.md` (baris tabel + "Belum tersedia"), `metode-fase3.md` (tabel sumber), dan ROADMAP E (sub-item).
  - **Cek kewajaran spread 2012–2024:** puncak 7,47 pp (2015-09), taper 2013 3,70 → 5,64 pp, terendah 2,10 pp
    (2023-11). Penurunan 2023–2024 sebagian karena UST naik.
  - **Verifikasi:** test **95/95 lolos** (+1 parser OECD dan URL default). Tidak ada estimasi baru, jadi tidak ada
    `output/2026-10-30/`.
- **Masalah terbuka:**
  - Riwayat yield 10 th 2003–2011 dan 2025–2026 untuk premi Indonesia.
  - Data mingguan BI Minggu V Oktober belum terbit (±20.00 WIB).
  - Settle Brent 30/10 belum ada.
  - Kutipan "belanja naik ±Rp300 T" (Suara) tidak cocok dengan paparan (+99 T).

**Tugas berikutnya (31/10 → 2/11):**
1. Akhir pekan: siaran pers BEI mingguan (YTD resmi net jual asing, semua pasar 30/10) → ganti hitungan sendiri F259;
   data mingguan BI (Minggu V Oktober, CDS 29/10); `laut.gdelt` 30/10; settle Brent 30/10.
2. Senin 2/11: rutin + `laut.markets` (wajib); inflasi Oktober BPS; HSC keluar IHSG; neraca perdagangan September bila
   terbit. Kesenjangan demo (Polda DIY, Malang, janji ISPA "pekan depan" = 2–6/11).
3. Premi Indonesia tahap 2: cari riwayat yield 10 th 2003–2011 (ADB AsianBondsOnline) dan 2025–2026 (DJPPR benchmark
   harian/PHEI), lalu tulis desain a priori kanal premi sebelum estimasi. Bila riwayat panjang tidak ada, putuskan
   antara subsampel 2012–2024 dan CDS.
4. Lanjutan dari 29–30/10: event study (regulasi ekspor Mei, yield SBN, H.10 FRED setelah pembaruan Senin), persamaan
   PDB parsimoni/BVAR.

## 2026-10-30 (Jumat pagi, ±10.30–11.30 WIB: commit sesi 29/10, tinjauan awal fokus demo, centang, pelacak kompetisi)
Sesi ini bukan sesi harian penuh. Tinjauan penuh, `laut.markets`, `laut.firms`, `laut.djppr`, dan tugas pengembangan
dijalankan malam ini oleh pengguna.
- **Commit sesi 29/10** (event study tahap 2 rupiah, riwayat JISDOR, tinjauan 29/10, ledger F225–F247). Test 94/94
  lolos sebelum commit. `term_of_use_register.pdf` (untracked sejak 23/10) dan `../Triboelectric/` sengaja tidak
  ikut.
- **Tinjauan awal:** `research/2026-10-30-tinjauan-berita-pagi.md`, ledger **F248–F255**. Fokus: hasil demo Bundaran
  HI 28/10.
  - Tidak ada tuntutan yang dipenuhi; belum ada tanggal aksi lanjutan. BEM UI: "bebaskan kawan kami sebelum kami
    bergerak" (F249).
  - Respons Istana pertama di lapangan diberikan kepada demo **Trisakti** 29/10: janji pengobatan ISPA gratis, tindak
    lanjut "pekan depan" (F248).
  - Jakarta: 19 orang, semua bebas (F239). Daerah: Malang 12 tersangka (F251), Bandung 13 (aksi 20/10, F252); Polda DIY
    belum memberi angka (F250). Kehadiran TNI kini V (F255).
  - Bareskrim: tersangka korporasi karhutla 14 → 20, termasuk 4 PMA. Luas lahan korporasi *turun* 366 ha tanpa
    penjelasan (F254).
  - GDELT 29/10: 7 protes (28/10: 22).
- **Centang ROADMAP:** backfill JISDOR [x] (29/10); FOMC ✅; baris demo diperbarui; status harian, status DJPPR, dan
  ringkasan Fase 3 diperbarui. **BI-Rate Mei–Juni terverifikasi** ke tabel resmi BI (F256): +50 bp 20/5, +25 bp 9/6
  (RDG Mingguan, di luar jadwal), +25 bp 18/6. Klaim Reuters "tiga kali" (F246) benar; F014 naik ke V. Catatan
  jendela event study ditambahkan di `docs/metode-fase3.md`: 20/5 dan 9/6 jatuh di [0,+20] peristiwa 13/5, 18/6 di
  [−5,−1] peristiwa 24/6.
- **Workflow baru (langkah 2 `CLAUDE.md`): pindai kompetisi & venue paper.** Pelacak `research/kompetisi-venue.md`
  (16 baris dari sapuan pertama).
  - Kandidat T untuk paper penuh: BMEB ICFP 2027 (BI Institute, ≈31/5, bahasa Inggris, Scopus), JKE UI (≈Mei), dan IAES
    BUPA (16/6/2027, khusus S1).
  - Tenggat terdekat (turunan esai): WYE 17/12, AIUEC abstrak 31/12 (⚠ ATINER), HIEEC 5/1/2027 (SMA/gap year).
- **Keputusan pengguna (jadwal paper):**
  - Paper dikirim **setelah keputusan final MSCI** (≤30 Jun 2027) dan jendela [0,+20], jadi ±Agustus 2027. Draf
    lengkap ±30 Jun 2027.
  - Pengguna lulus SMA Q2 2027 dan menjadi S1 tahun pertama ±Agu–Okt 2027. Penulis tunggal; ayah di acknowledgements
    (ia tidak ikut meneliti).
  - Akibatnya, BMEB/JKE/LKTI BI/IAES siklus 2027 tidak dipakai. Target: CfP ISEI 2027 (≈15/8), jurnal BMEB/JKE, atau
    siklus 2028. Tercatat di ROADMAP Fase 6, `CLAUDE.md`, dan tabel "Target paper penuh" di pelacak.
- **Masalah terbuka:**
  - Luas lahan korporasi Polri turun antar-laporan (F254).
  - Angka "359 ha" BNPB tidak masuk ledger sampai periodenya jelas.

**Tugas berikutnya (30/10 malam → 2/11):**
1. Rutin malam 30/10 (oleh pengguna): `laut.markets` (PHEI valuasi 30/10, wajib), `laut.firms`, `laut.djppr`, tinjauan
   penuh `2026-10-30-tinjauan-berita.md` mulai dari cakupan 30/10 ±10.45 WIB, ledger mulai **F257**. Butir 1 dari
   daftar 29/10 di bawah (YTD resmi BEI, semua pasar 29/10, Cook/Hammack, Aramco, *roll* Brent, SiPongi, data mingguan
   BI) masih berlaku. Tambahan: pengumuman aksi lanjutan Komite Sadar, angka Polda DIY, sumber kedua Malang.
2. Langkah 2 workflow (kompetisi): isi daftar "Belum dicari" (Undergraduate Awards, AMRO/ADB/IMF, OJK/LPS, PIMNAS).
3. Event study: regulasi ekspor Mei 2026 (sisa verifikasi), lalu yield SBN dan pembaruan H.10.
4. Fase 3: premi Indonesia (CDS 5 th/spread SBN−UST); persamaan PDB parsimoni/BVAR.

## 2026-10-29 (Kamis malam, ±21.25–22.30 WIB: rutin harian + tugas dari memori 28/10 + event study tahap 2)
- **Arsip harian:**
  - `laut.markets` ✅: PHEI valuasi 29/10 (10 th **7,5824%**; 28/10 7,5387), JISDOR **18.128**, IHSG 5.098,06.
  - `laut.djppr` ✅, data baru s.d. **28/10**: non-residen 916,10 T (27/10 917,27; 28/10 −1,17 T). Pada 28/10 bank
    menempatkan ±Rp23,8 T SBN di BI lewat operasi moneter (`bi_opmon`), bukan pembelian outright.
  - `laut.gdelt` 28/10: 694 event, **22 protes** (27/10: 6).
  - `laut.firms` NRT 28/10: VIIRS 2.184; arsip SP MODIS diperpanjang s.d. 31/8.
- **Tinjauan berita:** `research/2026-10-29-tinjauan-berita.md`, ledger **F225–F247**. Kelima tugas dari memori 28/10
  selesai (memori pending dihapus). Temuan:
  - **FOMC:** tahan 3,75–4,00%, **10–2** (Cook dan Hammack ingin naik; Logan tidak dissent). Warsh: tanpa forward
    guidance; mulai 2027 satu rapat per tahun khusus strategi. UST 10 th ±5,05%, kurva menajam. PCE Sep 3,6%, inti
    3,1%; PDB AS Q3 3,4% (F225–F227).
  - **IHSG −3,49% ke 5.098,06** (YTD −41,7%), asing net jual reguler ±Rp1,51 T, semua pasar 1,07 T (satu sumber).
    Rupiah justru menguat (JISDOR 18.128) (F228–F230).
  - **28/10 semua pasar terkonfirmasi** +Rp664,24 M = 257,74 + 406,50 (F231 menggantikan F209 untuk angka itu). YTD
    hitungan sendiri ±Rp97,79 T s.d. 29/10. Versi 27/10 668,26 vs 651,26 belum bisa dicek ke IDX.
  - **SBN:** beda vendor ±17 bp pada 28/10 (Refinitiv 7,707 vs PHEI 7,539). **FR0111 memang dilelang 13/10** (WAY
    7,24983%; F233), jadi pembanding CNBC benar. CDS turun ke ±103–104 bp (F232–F234).
  - **Ras Tanura:** Saudi belum mengonfirmasi. Klaim OSINT kerusakan unit cracking berstatus `?`. Brent Des settle 28/10
    US$115,32 dan jatuh tempo 30/10 (F236–F238).
  - **Demo 28/10:** 19 orang diamankan, semuanya dibebaskan 29/10. Yogyakarta: 116 korban luka, 13 rawat inap
    (mayoritas polisi). Bakom menjawab dengan paparan capaian. Angka massa versi polisi tetap tidak ada (F239–F241).
  - **MBG (F242 menggantikan F218):** Rp240,2 T/Rp820,9 T = 29,3% di RAPBN 2027 (klaim Komite Sadar cocok), tetapi
    fungsi pendidikan BGN hanya Rp198,96 T (24,2%).
  - **Karhutla:** SiPongi 24 jam semua tingkat 4.882, dengan pusat di Papua Selatan dan Sulawesi. Factsheet BMKG masih
    edisi 27/10 (F243).
- **Tugas pengembangan: event study tahap 2, rupiah** (desain a priori ditulis di `docs/metode-fase3.md` sebelum
  estimasi; hasil di bagian yang sama; `output/2026-10-29/event_msci*.csv`).
  - **Data baru:** `laut.markets jisdor-history` mengekspor riwayat JISDOR dari tombol Excel halaman BI (postback
    ASP.NET), mengarsip xlsx mentah, dan menggabungkannya ke `bi_jisdor.csv`: **3.255 hari sejak 20/5/2013**, 16 tanggal
    tumpang tindih identik. Ini juga menutup kesenjangan 28/10: **18.183 adalah JISDOR tertinggi sejak 2013** (F247).
    `laut.event` kini mengunduh enam kurs Asia FRED H.10.
  - **Model:** return rupiah −Δlog JISDOR vs keranjang FX Asia (KRW, MYR, THB, INR, SGD, TWD), Dimson (β_prev 0,29,
    β_same 0,49, σ 0,32%/hari), ditambah rata-rata konstan dan disesuaikan pasar. Plasebo leave-one-out MYR/THB/KRW/INR.
  - **Hasil:** 16/10 hari 0 **−0,66%** (t −2,06, p 0,025; ketiga model negatif), tetapi masih di dalam rentang plasebo
    (|t| ≤ 2,44). 28/1 **+0,34%** (rupiah tidak melemah, padahal EIDO −10,9). Peristiwa lain |t| ≤ 1,3. Rasio
    |CAR rupiah|/|CAR EIDO| Oktober ≈ 4%.
  - **Kesimpulan (sesuai aturan a priori):** H1 terpenuhi sebagian (hanya Oktober), H2 terpenuhi. Guncangan MSCI
    terutama guncangan pasar saham; dampak langsung ke rupiah dan SBN asing pada hari pengumuman kecil. Intervensi BI
    tidak bisa dipisahkan tanpa data harian.
  - **Perbaikan selama pengerjaan:** (1) sampel FX dipotong di tanggal H.10 terakhir (23/10), karena tanpa itu
    `jakarta_factors` mengisi `_same` = 0 dan `_prev` dengan nilai basi untuk 26–29/10; (2) `sort=True` eksplisit di
    `fx_basket` (peringatan pandas 4).
  - **Verifikasi:** test **94/94 lolos** (+2 parser ekspor JISDOR, +2 FX event study sintetis). 360 baris tahap 1 cocok
    dengan keluaran 28/10 (maks |ΔCAR| jendela tertutup 1,6e-5, dari revisi adjclose Yahoo). Dua run hari ini berbeda
    hanya di jendela Oktober terbuka aset AS, karena bar Yahoo 29/10 masih intraday (pasar AS buka saat run).
- **Masalah terbuka:**
  - H.10 FRED baru s.d. 23/10; jalankan ulang `laut.event` setelah pembaruan mingguan (jendela Oktober rupiah).
  - Bar Yahoo 29/10 untuk aset AS diambil saat pasar AS buka. Jendela Oktober aset AS di `output/2026-10-29` bersifat
    sementara.
  - Klaim Reuters "BI naik tiga kali Mei–Juni" (F246) belum dicek ke siaran pers RDG. Ini relevan untuk peristiwa
    non-MSCI di jendela pasca-13/5.

**Tugas berikutnya (30/10):**
1. Rutin + tinjauan 30/10: **YTD resmi BEI** (siaran pers mingguan, menggantikan hitungan sendiri ±97,79 T), angka
   semua pasar 29/10 (sumber kedua), pernyataan tertulis Cook/Hammack, Aramco soal Ras Tanura, *roll* Brent Des → Jan,
   SiPongi high-confidence 28–29/10, rencana aksi lanjutan Komite Sadar. Jumat: BI biasanya merilis data mingguan
   (aliran modal asing) — cek.
2. Event study tahap 2 lanjutan: verifikasi BI-Rate Mei–Juni 2026 dan regulasi ekspor ke siaran pers resmi (F246),
   lalu yield SBN (PHEI hanya sejak 20/10; cari riwayat harian 10 th dari BI/DJPPR) dan jalankan ulang setelah H.10
   diperbarui. MSCI November Index Review (±pertengahan Nov) sebagai peristiwa baru.
3. Fase 3: premi Indonesia (CDS 5 th/spread SBN−UST). Hasil hari ini menyarankan premi ekuitas (EIDO AR) dan premi
   rupiah diperlakukan sebagai guncangan berbeda.
4. Fase 3: persamaan PDB tidak stabil → versi parsimoni (Tabel 4.4/4.5) atau BVAR Minnesota.

## 2026-10-28 (Rabu malam, ±20.35–21.00 WIB: rutin harian, tugas 1 dari daftar pagi)
- **Arsip harian:**
  - `laut.markets` ✅: PHEI valuasi 28/10 (10 th **7,5387%**; 27/10 7,4889), JISDOR **18.183**, IHSG 5.282,31. Yahoo
    IHSG 28/10 volume 0 (bar belum lengkap; close sama dengan BEI).
  - `laut.djppr`: belum ada data baru (tetap s.d. 26/10).
  - `laut.gdelt` 27/10: 661 event, 6 protes.
  - `laut.firms` NRT 27/10: VIIRS 2.041.
- **Tinjauan berita:** `research/2026-10-28-tinjauan-berita.md`, ledger **F207–F224**. Temuan:
  - **Koreksi F182 → F207:** net jual asing 27/10 **semua pasar Rp668,26 M**, reguler 708,88 M, nego/tunai +40,62 M
    (identitas tepat). Versi −651,26 M (Mirae/investortrust) tidak cocok dengan komponen beli/jual. YTD hitungan
    sendiri ±Rp97,39 T.
  - **Rupiah rekor penutupan terlemah sepanjang masa:** Refinitiv 18.175 (rekor lama 18.170, 8 Jun); JISDOR 18.183
    tertinggi 2026. BI menyebut pembelian SBN di pasar sekunder sebagai alat stabilisasi (F210–F211).
  - Yield 10 th PHEI +5,0 bp (Bloomberg intraday 7,61%); CDS 5 th 27/10 106–109 bp antarvendor (F212, F214).
  - IHSG +0,31% (sesi I −1,65%); asing **net beli reguler Rp257,74 M**, pertama setelah 8 hari, didorong BBCA
    Rp1,17 T (F208–F209).
  - **Demo 28/10:** sebagian massa menembus ke Bundaran HI ±15.45; 14.324 personel; gas air mata dan water cannon
    sejak ±18.07. Angka resmi massa/penangkapan belum ada (F217).
  - **FOMC belum diumumkan** saat ditulis (01.00 WIB 29/10); kondisi pra-keputusan di F216.
  - Susulan: paket OJK/BEI 26/10 (Komite HSC 9 orang, suspensi rekening; F220); FTSE tetap Secondary Emerging, tidak
    di Watch List (F221).
  - Karhutla: SiPongi high-confidence 27/10 **79**, enam provinsi prioritas nihil. Kenaikan deteksi satelit berasal
    dari kelas *sedang* di Kaltim/Papua Selatan/NTT (F222). BMKG factsheet belum diperbarui.
- **Tidak ada tugas pengembangan malam ini** (permintaan pengguna: rutin + tinjauan saja).

**Tugas berikutnya (29/10):**
1. Tinjauan 29/10: **hasil FOMC** (keputusan, dissent, Warsh, reaksi UST/DXY/NDF), angka resmi demo dan GDELT 28/10,
   net asing 28/10 semua pasar + YTD resmi BEI (cek 668,26 vs 651,26 untuk 27/10), konfirmasi Saudi soal Ras Tanura.
2. Tugas 2–4 dari daftar pagi di bawah tetap berlaku (event study tahap 2, premi Indonesia, persamaan PDB).

## 2026-10-28 (Rabu pagi, ±06.20 WIB; sesi otonom saat pengguna pergi 06.30–09.00, rencana dari memori 27/10)
- **Arsip harian (rutin ringan pagi):**
  - `laut.gdelt`: 24–26/10 sudah ada; 27/10 UTC belum lengkap.
  - `laut.firms`: NRT 25–26/10 (VIIRS 1.531 / 1.882); arsip SP VIIRS diperpanjang s.d. 31/7.
  - `laut.djppr`: belum ada data baru (tetap s.d. 26/10, non-residen 916,01 T).
  - `laut.markets` **tidak** dijalankan pagi (PHEI 28/10 baru muncul sore).
- **ROADMAP §F:** lelang SUN 27/10 dan SBR015 ditandai selesai (F186, F187). Tiga baris baru: 30/10 *roll* Brent
  Des → Jan, 3/11 lelang SBSN, pertengahan Nov MSCI Index Review.
- **Fase 3: kanal energi** (`split_comm`, `energy_2026`, `energy_runs`; `output/2026-10-28/svar_energi*.csv`; desain
  a priori ditulis sebelum estimasi di `docs/metode-fase3.md`).
  - **Data:** IMF PCPS `POILAPSP` → `OIL`, `PNFUEL` → `NONFUEL`, `PCOALAU` → `COAL` (100·log, de-tren seperti
    COMM). Kolom lama `ch4_levels`/`ch5_inputs` identik (dicek).
  - **Desain:** COMM diganti bagian-bagiannya di setiap regresor (tidak ada restriksi nol baru). NONFUEL ← OIL.
  - **Hasil: aturan a priori gagal.** Kontribusi OIL ke galat REER 2024Q1–2026Q2: 23% / 44% / 17% (Hamilton / HP /
    tren patah); dengan batu bara 29% / 44% / 13%. Tandanya sama (depresiasi) di keenam run.
  - **OIL → REER positif** (Hamilton +1,38 [90%: +0,16; +2,24]): minyak naik → apresiasi riil, tidak sesuai dugaan
    importir neto. OIL → TT Hamilton bertanda salah (+0,13, tidak signifikan). COAL/NONFUEL → TT positif sesuai a priori.
  - **Keputusan:** baseline tetap. Energi kontributor parsial; kandidat berikutnya premi Indonesia (CDS/spread SBN−UST).
  - **Koreksi catatan 27/10:** galat REER baseline −7,24 (shock sendiri −7,11). Angka "−9,0" adalah galat varian VIX;
    galat HD bergantung pada spesifikasi.
  - Verifikasi: 26 keluaran 27/10 identik byte-per-byte dengan run hari ini; +2 berkas baru.
- **Ledger F179 dicek → F201–F204.** Asal klaim: Stockbit Sekuritas (16/10, via Bisnis.com): 12 konsultasi downgrade
  sejak 2006, 10 berujung penurunan. Dua yang batal terverifikasi di dokumen MSCI: **Peru** (2015–2016) dan **Nigeria**
  (2016–2017; Nigeria tetap diturunkan pada konsultasi kedua 2022–2023). Sepuluh penurunan tercatat di dokumen MSCI
  2006–2024. Status `S`: definisi "konsultasi" kasus 2006/2008/2011 belum dicek. Base rate kasar 10/12 = 83%
  (Laplace 11/14 = 79%). Kedua pengecualian batal karena otoritas bertindak di masa konsultasi. Pemicu Indonesia
  (tata kelola) belum punya preseden (F203). Bobot Indonesia di MSCI EM 0,43% per 30/9 (F204, `S`).
- **Event study MSCI tahap 1** (`src/laut/event.py`, `output/2026-10-28/event_msci*.csv`; rincian di
  `metode-fase3.md`).
  - Enam peristiwa: empat pengumuman MSCI 2026 tentang Indonesia (waktu GMT dari dokumen MSCI), ditambah konsultasi
    free float yang tersiar 27/10/2025 (F205) dan May Index Review 12/5/2026 (F206). Model pasar EIDO–EEM pada jendela
    bersih Okt 2024–Sep 2025; IHSG model Dimson; plasebo 4 ETF peer; SBN non-residen DJPPR.
  - **CAR hari 0 EIDO:** 27/10/2025 −1,7; 28/1 −10,9 (t −8,1); 21/4 −0,1; 13/5 −2,9 (t −2,2); 24/6 −3,8 (t −2,8);
    **16/10 −14,9 (t −11,1), [0,+1] −18,6**. Dua pertiga CAR Oktober berbalik dalam sepekan ([0,+5] −6,9).
  - Plasebo |t| ≤ 2,4. SBN asing tidak bereaksi (|t| ≤ 1,4).
  - Drift April [0,+20] −17,7 sebagian berasal dari May Index Review.
  - Sepuluh hari peristiwa 2026 [0,+1] ≈ −34 log-poin AR EIDO (porsi dari total bergantung pada α).
  - Test **90/90 lolos** (+3 energi, +5 event study sintetis).
- **Keputusan yang saya ambil sendiri (pengguna sedang pergi; mohon ditinjau):**
  1. Jendela estimasi event study = 2024-10-01 s.d. 2025-09-30 (sebelum konsultasi free float), bukan per peristiwa.
  2. Varian batu bara dihitung bersama varian utama, karena aturan a priori menyebutnya.
  3. F179 tidak diubah (ledger append-only); F201 menggantikannya.
- **Masalah terbuka:**
  - α EIDO −0,13%/hari di jendela estimasi; jendela panjang sensitif terhadap pilihan ini.
  - Jendela pasca-13/5 juga memuat regulasi ekspor dan kenaikan BI-Rate Mei (catatan manajer investasi; belum masuk
    ledger).
  - Peristiwa Okt 2025 memakai tanggal reaksi pasar (27/10/2025). Waktu terbit dokumen MSCI (bertanggal Sep 2025)
    belum diketahui.
  - Rupiah dan yield SBN belum masuk event study (riwayat JISDOR belum diarsip).

**Tugas berikutnya:**
1. **Malam ini (28/10):** `laut.markets` (PHEI 28/10) + tinjauan berita penuh 28/10: demo Bundaran HI, net jual
   asing 27/10 semua pasar, dan FOMC (Kamis 29/10 dini hari WIB). Yahoo IHSG 27/10 belum ada pagi ini.
2. Event study tahap 2: rupiah (unduh riwayat JISDOR BI), verifikasi BI-Rate/regulasi ekspor Mei 2026 untuk ledger,
   tambah MSCI November Index Review sebagai peristiwa, dan jalankan ulang ±13/11 untuk jendela [0,+20] Oktober.
3. Fase 3: premi Indonesia (CDS 5 th/spread SBN−UST) sebagai kandidat shock REER sendiri. Butuh seri CDS gratis atau
   spread dari yield SBN 10 th (BI/PHEI) − UST 10 th (FRED `DGS10`).
4. Fase 3: persamaan PDB tidak stabil → versi parsimoni (Tabel 4.4/4.5) atau BVAR Minnesota.

## 2026-10-27 (Selasa, ±19.30–20.30 WIB: rutin harian + premi risiko global Fase 3)
- **Arsip harian:**
  - `laut.markets` ✅: PHEI valuasi 27/10 (10 th **7,489%**; 26/10 7,443), JISDOR **18.139**, IHSG 5.266,13. Yahoo
    `IDR=X` 18.025 (tidak konsisten, tidak dipakai).
  - `laut.djppr` ✅, data s.d. **26/10**: non-residen 916,01 T (−0,55). PDF diganti di tautan yang sama, sehingga kolom
    `sumber` Oktober berganti nama file; nilai lama identik (dicek).
  - `laut.gdelt` 26/10: 669 event, 6 protes.
  - `laut.firms` NRT 26/10: VIIRS **1.882** (25/10: 1.531).
- **Tinjauan berita:** `research/2026-10-27-tinjauan-berita.md`, ledger **F181–F200**. Ketiga tugas wajib dari memori
  selesai (memori pending dihapus). Temuan:
  - **Lelang SUN 27/10 di bawah target** (resmi DJPPR, dibaca lewat API konten): penawaran masuk Rp31,09 T (13/10:
    64,86 T), dimenangkan **Rp20,65 T dari target 30 T**. WAY FR0111 (10 th) 7,550% dan FR0110 7,380%, keduanya ±+30 bp
    dalam dua pekan. SPN 3 bulan ditolak seluruhnya (F186).
  - **SBR015 final Rp17,01 T** (85% target; T2 13,60 melampaui kuota awal 12 T). Total SBN ritel 2026 Rp141,33 T (F187).
  - IHSG −1,99% ke 5.266 (intraday −3,4%). Asing jual ±Rp688 M (≈reguler), hari ke-8 beruntun. Rupiah Refinitiv 18.145,
    25 poin dari rekor 8 Jun. Yield 10 th Bloomberg 7,52% dengan kurva 10–20 th terbalik (F181–F185).
  - **Koreksi F162 → F183:** net jual 26/10 semua pasar Rp1,85 T (2,02–2,03 T = pasar reguler); YTD resmi BEI
    Rp96,72 T.
  - Karhutla: BMKG high-confidence 26/10 **99** (Sumsel 2); SiPongi 93; BNPB Kalimantan 1.566 ha (−54%), Sumatera
    23 ha. Banpres Sumsel Rp200 M (F193–F195).
  - Demo 28/10 Bundaran HI 14.00 WIB terkonfirmasi (F199). Klaim periskop "outflow Rp342 T" tanpa sumber → `?` (F200).
- **Fase 3: premi risiko global** (`with_risk`, `risk_2026`, `risk_runs`, `risk_block_test`;
  `output/2026-10-27/svar_premi_risiko*.csv`; rincian di `docs/metode-fase3.md`).
  - **Data:** `us_vix` (FRED `VIXCLS`) dan `us_baa10y` (FRED `BAA10Y`), harian → rata-rata bulanan oleh FRED.
    `fred(..., monthly_avg=True)` membuang bulan berjalan. Kolom baru `VIX` (100·log) dan `BAA10Y` (pp) di
    `ch4_levels.csv`; kolom lama identik (dicek). DXY/EMBI tidak gratis.
  - **Kode:** `Spec.variables` (bawaan CH4_VARS) dan `prepare(extra=...)` memungkinkan variabel endogen ke-11.
    `with_risk` menaruhnya pertama di blok luar negeri (AR(2) + dummy COVID) dan memasukkannya ke persamaan pilihan:
    kanal utama a priori hanya REER (UIP); kepekaan + BI rate dan semua domestik. `indicator_bands(indicators=...)`.
  - **Hasil (Hamilton; HP/tren patah konsisten kecuali disebut):**
    1. Risk-off (VIX +1 SD ≈ +24%) → REER **−0,84%** di h = 1 [68%: −1,22; −0,22; 90% memuat 0], lalu berbalik.
       Shock VIX menjelaskan −3,3 dari galat REER −6,1 di **2008Q4** (validasi).
    2. Lemah secara statistik: F VIX di persamaan REER p 0,40 (HP 0,08, tren patah 0,11); pangsa HD REER 7–12%.
    3. **HD 2024Q1–2026Q2: VIX −0,2 dari galat −9,0; shock REER sendiri tetap −7,3.** Depresiasi riil 2024–26 bukan
       premi risiko global versi VIX (VIX kuartalan 14–24, puncak 2025Q2). Masalah terbuka 23/10 terjawab negatif. Kandidat lain:
       premi Indonesia sendiri, energi, CAD.
    4. BAA10Y: respons dominan apresiasi (+2,0 di h = 7) dan tanda 2008Q4 tidak stabil, jadi tidak dipakai.
    5. **IRATE→REER:** Hamilton +0,86 → +0,95 (REER) → **+1,01 [90%: +0,10; +1,44]** (VIX di semua persamaan domestik).
       Di HP/tren patah tanda negatif baseline (−0,70/−0,66) menjadi positif (+0,76/+0,74) hanya bila risiko global
       masuk persamaan permintaan dan inflasi; aturan BI sendiri tidak berperan (VIX di IRATE p 0,70–0,81).
  - **Keputusan:** baseline tidak diubah. Varian "VIX semua domestik" menjadi spesifikasi kekokohan transmisi moneter.
  - Verifikasi: 24 keluaran lain identik byte-per-byte dengan 26/10. Test **82/82 lolos** (+3: kolom VIX/BAA = rata-rata
    kuartal dengan puncak 2008Q4; persamaan di luar kanal identik dengan baseline + identitas HD 11 variabel; temuan
    utama di 3 de-tren). Peringatan `corrcoef` 12 → 54, jenis yang sama (kontribusi nol shock ke blok eksogen di
    `hd_summary`).
- **Masalah terbuka:**
  - Shock REER sendiri 2024–26 masih belum terjelaskan. Perlu premi Indonesia (CDS/spread SBN−UST) di blok keuangan dan
    pemisahan harga minyak dari indeks komoditas agregat.
  - Net jual asing 27/10 semua pasar; realokasi kuota SBR015; kontrak Brent (Des vs Jan) di sumber berita.

**Tugas berikutnya:**
1. **Rabu 28/10:** rutin harian (`laut.markets` sore/malam). Pantau aksi 28/10, net jual asing 27/10 semua pasar + YTD
   BEI, dan FOMC (Kamis 29/10 dini hari WIB).
2. Fase 3: persamaan PDB tidak stabil di semua tanggal → versi parsimoni (Tabel 4.4/4.5) atau BVAR Minnesota (perlu
   juga untuk blok keuangan berikutnya).
3. Fase 3: pecah COMM menjadi minyak vs non-minyak (IMF PCPS `POILAPSP`) untuk menguji kanal energi di HD REER 2024–26.
4. (Anda) kunci WebAPI BPS atau unduhan tabel 1634 untuk uji vintage RGNESA (penutup terakhir Fase 2).

## 2026-10-26 (Senin, ±19.50 WIB: rutin harian + persamaan inflasi Fase 3)
- **Arsip harian:** `laut.markets` ✅, PHEI valuasi 26/10 (10 th **7,442%**; 23/10 7,414), JISDOR 18.116, IHSG
  5.373,09. `laut.djppr` ✅ dengan data baru s.d. **23/10** (PDF diganti di tautan yang sama): non-residen 916,56 T
  (22/10 +1,81; 23/10 +0,34). Δ 21/10 −3,66 T ≈ US$203 jt, cocok dengan angka Kemenkeu di Bloomberg. Selisih identitas
  Oktober ≤0,01 T. `laut.gdelt` 25/10 (385 event, 2 protes). `laut.firms` NRT 25/10: VIIRS **1.531**.
- **Tinjauan berita:** `research/2026-10-26-tinjauan-berita.md`, ledger **F161–F180**. Temuan:
  - **Pasar berbalik melemah:** IHSG −1,22%, asing jual Rp2,02 T (hari ke-7 beruntun; YTD hitungan sendiri ±96,9 T).
    Rupiah ditutup terlemah sejak Juni (Refinitiv 18.110). Yield naik di semua tenor (F161–F164).
  - CDS 5 th 106 bp (23/10) kini `V` lewat sumber ketiga BRIDS (F166). NPI Q2 resmi: CAD −US$12,5 mlr (**3,3% PDB**),
    dikutip Gubernur BI 26/10 (F168). M2 September +8,3% (F169).
  - Karhutla mereda: BMKG high-confidence 25/10 hanya **159** (Sumsel 2); stok BNPB "dalam penanganan" Kalimantan
    18.973 → 3.392 ha (F173–F176). Papua–Maluku kini >½ titik nasional.
  - **SBR015 final belum terbit** s.d. ±20.30 WIB (sementara ±Rp17 T dari target 20 T; F180). Base rate MSCI "12
    konsultasi, 2 batal" (Kontan, berbayar) dicatat `?` (F179).
- **Fase 3: persamaan inflasi** (`inflation_runs`, `level_shift_qlr`, `longrun_unit_test`; `output/2026-10-26/svar_inflasi.csv`;
  rincian di `docs/metode-fase3.md`).
  - **Data:** seri `CPI_TARGET` (sasaran inflasi IHK akhir tahun, tabel BI/PMK 2001–2026) masuk lewat
    `laut.sources idn_inflation_target` (parser tabel BI, gagal keras bila format berubah) → `ch4_levels.csv`. Kolom lama
    `ch4_levels`/`ch5_inputs` tidak berubah. `prepare` kini mendukung dummy level `S_YYYYQq`.
  - **Metode:** 5 varian CPIPI (tanpa, level 2015Q4, sasaran, sasaran + level, sasaran juga di IRATE) × 3 de-tren.
    Tanggal patahan diestimasi lewat **QLR** (sup-F, trimming 15%), karena 2015Q4 berasal dari CUSUM (p OLS dummy tidak
    sahih).
  1. **QLR 14,9 / 17,3 / 18,0 di 2015Q4** di ketiga de-tren (> nilai kritis 1% 12,16).
  2. **Sasaran BI menjelaskan sebagian:** koefisien 0,55–0,84, efek jangka panjang 0,58–0,92 (= 1 tidak ditolak), CUSUM
     bersih. Namun di Hamilton sisa QLR 10,1 (> 5%), dan sasaran tidak signifikan bila level ikut masuk (p 0,31–0,61).
  3. **Level 2015Q4 menang AIC/BIC di semua de-tren.** Koefisien −2,7 pp, CUSUM 0,93, sisa QLR 3,6 (Hamilton).
     Sasaran di persamaan IRATE tidak signifikan (p 0,76–0,86).
  - **Baseline diperbarui:** `baseline_spec_2026()` = `extended_spec` + `S_2015Q4` di CPIPI, dipakai `baseline_2026`,
    `stability_tests`, `covid_runs`. `bridge_runs`/`extension_runs` tetap arsip. Dampak:
    - IRATE→CPIPI −0,071 → −0,077 [68%: −0,101; −0,018];
    - **REER p05 +0,007 → +0,057** (masalah terbuka 25/10 tertutup);
    - Chow 2016Q3 domestik 0,32 → 0,53;
    - 18 keluaran lain identik byte-per-byte dengan 25/10.
- Test: **79/79 lolos** (+5): parser tabel BI, dummy level & kolom sasaran, uji jangka panjang = Wald dengan kovarians
  OLS, QLR menemukan pergeseran buatan 2010Q1, dan ringkasan temuan inflasi. 12 peringatan `corrcoef` sudah ada
  sebelumnya (`hd_summary`, juga di jalur `bridge_runs` yang tidak diubah).
- **Masalah terbuka:**
  - Sisa QLR CPIPI di HP 7,2 (marginal 10%, 2008Q4).
  - Hasil final SBR015. Outstanding SRBI resmi (1.070 vs 1.096 T).

**Tugas berikutnya:**
1. **Selasa 27/10 (wajib):** `laut.markets` sore/malam (PHEI); hasil lelang SUN (F144: penawaran masuk, bid-to-cover,
   WAY per seri); hasil final SBR015; siaran pers Kemenhut 25–26/10.
2. Fase 3: premi risiko global (VIX/DXY/EMBI) di blok eksternal, lalu cek ulang IRATE→REER dan HD kurs.
3. Fase 3: persamaan PDB tidak stabil di semua tanggal → versi parsimoni (Tabel 4.4/4.5) atau BVAR Minnesota.
4. (Anda) kunci WebAPI BPS atau unduhan tabel 1634 untuk uji vintage RGNESA (penutup terakhir Fase 2).

## 2026-10-25 (Minggu: rutin harian + gap COVID di baseline Fase 3)
- **Arsip harian:** `laut.markets` ✅ tanpa data baru (akhir pekan; PHEI terakhir 23/10). `laut.djppr` tanpa PDF baru
  (data s.d. 21/10; non-residen Rp914,41 T). `laut.gdelt` 24/10 lengkap (472 event, 5 protes). `laut.firms` NRT
  23–24/10: VIIRS 24/10 **2.924** (23/10 7.096).
- **Tinjauan berita:** `research/2026-10-25-tinjauan-berita.md`, ledger **F142–F160**. Temuan:
  - **Koreksi F127:** statistik mingguan BEI mencatat net jual asing 19–23/10 **Rp6,67 T**, bukan 8,72 T. Angka ini
    cocok dengan selisih YTD BEI 88,19 → 94,87 T (F142). YTD pasar reguler saja Rp120,57 T (F143).
  - **F102 terjawab:** GWM Rp190 T adalah angka Gubernur BI (kotor). Tambahan bersih setelah penyesuaian KLM ±Rp90 T
    (Firman Mochtar). Outstanding SRBI 1.096 T (Juli, Reuters) vs 1.070 T (F129) belum cocok (F146).
  - Lelang SUN 27/10: target Rp30 T, 9 seri (F144, resmi). SRBI 23/10: dimenangkan Rp14 T dari Rp55,9 T, 12 bln
    6,60% (F145). CDS 5 th 103,7 (22/10) → 105–106 (23/10) (F147).
  - Karhutla mereda: Kemenhut high-confidence 1.336 → **317** (Kalteng 785 → 60), tetapi Sumsel 58 → 102
    (F148–F149). BNPB memakai definisi ketiga (luas terbakar 41.554 ha, belum padam 26.681 ha; F152).
  - **Cek Papua–Maluku (masalah terbuka 24/10) selesai:** FIRMS mencatat 864–1.352 deteksi/hari pada 22–24/10, jadi
    angka BMKG "13" (22/10) hanya artefak jendela pagi. Yang berubah adalah porsinya (9% → 32%) karena Kalimantan
    padam (F153).
  - Estimasi BRIDS: outflow MSCI US$4,3–13,1 mlr, base case 7,5 mlr (F156, estimasi). HSC 84 emiten; "28,8%" Kontan
    = basis kapitalisasi penuh (F157).
- **Fase 3: gap COVID di de-tren** (`build.detrend(gap=...)`, `svar.prepare(trend_gap=...)`, `COVID_GAP`,
  `covid_runs`; `output/2026-10-25/svar_covid.csv`; rincian di `docs/metode-fase3.md`).
  - **Metode:** kuartal gap keluar dari regresi tren. Sebagai input tren (lag Hamilton, HP) nilainya diganti interpolasi
    linear. Siklus di kuartal gap tetap ada dan ditangani dummy D_2020Q2–Q3. Gap a priori **2020Q1–Q4**, dengan kepekaan
    2020Q2–Q4 dan 2020Q1–2021Q1. Skala Lenza–Primiceri tidak diperlukan, karena dummy impuls adalah batasnya.
  1. **Gema hilang:** z PDB 2022Q2 5,17 → 1,33. PDB dunia 2022Q2/Q3 +2,4/−3,1 → −0,2/+1,0.
  2. **Penolakan 2020Q1 = artefak:** LR prediktif domestik p 0,002 → 0,47 (semua 0,009 → 0,94). Sejalan dengan HP/tren
     patah. 2016Q3 Chow domestik ikut bersih (0,030 → 0,32).
  3. **Tanda moneter tetap sesuai teori** di semua jendela: absorpsi −0,14 [68%: −0,20; −0,03], PDB −0,05 (tidak
     sig.), inflasi −0,07 [−0,10; −0,01], REER +0,86 [90%: +0,01; +1,31]. REER kini nyaris di batas 90% (sebelumnya
     +1,10 [0,34; 1,43]).
  4. **HD:** pangsa eksternal PDB 0,56 → 0,48. Depresiasi riil 2024–2026 tetap terutama shock REER sendiri (−7,1 dari
     −7,8). Kontribusi eksternal ke REER +3,9 → +1,3.
  5. Masih tersisa: persamaan PDB menolak 2020Q1 per persamaan (p 0,003; misspesifikasi) dan CUSUM CPIPI (rezim ±2015).
  - **Baseline diperbarui:** `BASELINE_2026` kini memakai `trend_gap=COVID_GAP`. `bridge_runs` tetap tanpa gap (arsip
    23/10). Fungsi baris jembatan diekstrak ke `_bridge_row` tanpa perubahan perilaku: `svar_jembatan.csv` identik
    byte-per-byte dengan 24/10, begitu juga 17 keluaran lain yang tidak bergantung pada baseline. Yang berubah hanya
    `svar_baseline2026_indikator.csv` dan `svar_stabilitas*.csv` (sesuai harapan).
- Test: **74/74 lolos** (+4). Gap Hamilton menghapus gema tetapi mempertahankan guncangan; linear/patah/HP hanya fit di
  luar gap; gap harus diapit data; `covid_runs` menghapus gema dan penolakan 2020Q1 dengan tanda moneter tetap.
- **Masalah terbuka:**
  - Signifikansi REER melemah (p05 +0,007). Perlu dicek ulang setelah premi risiko global masuk.
  - Outstanding SRBI resmi (1.070 vs 1.096 T). Lonjakan hotspot Sumsel 24/10.

**Tugas berikutnya:**
1. **Senin 26/10 (wajib):** `laut.markets` sore/malam (PHEI), hasil SBR015, PDF DJPPR 22–23/10. Selasa 27/10: hasil
   lelang SUN (F144).
2. Fase 3: persamaan inflasi, yaitu target inflasi BI sebagai regresor eksogen (perlu seri target 2005–2026) vs dummy
   level 2015Q4.
3. Fase 3: premi risiko global (VIX/DXY/EMBI) di blok eksternal, lalu cek ulang IRATE→REER dan HD kurs.
4. (Anda) kunci WebAPI BPS atau unduhan tabel 1634 untuk uji vintage RGNESA (penutup terakhir Fase 2).

## 2026-10-24 (Sabtu, ±19.00 WIB: rutin harian + uji stabilitas Fase 3)
- **Arsip harian:** `laut.markets` ✅ tanpa data baru (akhir pekan; PHEI valuasi terakhir 23/10 sudah ada).
  `laut.djppr` tanpa PDF baru (data s.d. 21/10). `laut.gdelt` 23/10 lengkap (662 event, 12 protes, karhutla 191).
  `laut.firms` NRT 22–23/10: VIIRS 23/10 7.096 (22/10 rekor 15.285).
- **Tinjauan berita:** `research/2026-10-24-tinjauan-berita.md`, ledger F126–F141. Temuan:
  - BEI mencatat IHSG +4,90% sepekan, asing jual Rp8,72 T sepekan, dan YTD Rp94,87 T (F126–F127).
  - BI mengubah lelang SRBI menjadi dua mingguan (outstanding ±1.070 → <950 T) dan menurunkan ambang beli valas
    tanpa *underlying* ke US$10 rb (F129). Keduanya instrumen di luar BI-Rate.
  - Brent settle US$116,72, UST 10 th 5,00% (F130).
  - Sensitivitas APBN: +US$1 ICP menambah defisit Rp6,8 T (F133).
  - OJK mencatat total denda Rp2,52 T, sebagian besar dari putusan 16/10, hari yang sama dengan MSCI (F131).
  - Luas karhutla dalam penanganan BNPB ±22.595 ha nasional (F135). Seri BNPB tidak konsisten antartanggal, jadi
    model tetap memakai FIRMS.
  - Sidang Kabinet terkonfirmasi 21/10.
- **Fase 3: uji stabilitas baseline 2026** (`svar.stability_tests`, `nested_f`, `chow_tests`, `cusum_tests`;
  `output/2026-10-24/svar_stabilitas*.csv`; rincian di `docs/metode-fase3.md`).
  - **Metode:** Chow penuh dan prediktif (dummy Salkever) per persamaan, LR sistem per blok dengan blok eksternal
    sebagai plasebo, OLS-CUSUM, dan p Holm. Dijalankan untuk 3 de-tren × sampel penuh/pra-COVID.
  1. **Tidak ada patahan kebijakan** di 2005Q3, 2016Q3, dan 2026Q1. Untuk 2016Q3: sampel pra-COVID bersih (p ≥
     0,058). Penolakan di sampel penuh juga muncul di blok plasebo (FFR, ZLB) dan berasal dari COVID di rezim pasca.
  2. **Validasi `IRATE_ADJ`:** persamaan IRATE stabil di 2016Q3 (p 0,10), sedangkan dengan seri sambungan
     menolak (p 0,016). Uji juga mendeteksi pergeseran level buatan +3 pp (test).
  3. **Gema COVID filter Hamilton:** residu PDB 2022Q2 z = 5,2 (8 kuartal setelah 2020Q2). Penolakan 2020Q1 hanya
     muncul dengan Hamilton (domestik p 0,002 vs HP 0,68). Dummy gema 2022Q2–Q3 tidak cukup dan membalik tanda
     IRATE→PDB, jadi **baseline perlu penanganan COVID yang lebih baik sebelum HD/skenario.**
  4. **Rezim inflasi ±2015:** CUSUM CPIPI p 0,013–0,017 di ketiga de-tren (maks. 2015Q3). Residu rata-rata +0,89 →
     −0,99 pp.
  5. **Persamaan PDB** (k = 26) tidak stabil di semua tanggal, yang mengarah ke misspesifikasi, bukan rezim.
  6. Semester I-2026 masih cocok dengan model (p sistem ≥ 0,37). Patahan 2026Q3 menunggu data.
- Test: 70/70 lolos (+3: rumus Chow/Salkever vs buku teks, cakupan tanggal & lewati luar sampel, daya deteksi
  pergeseran level buatan). `laut.svar` lengkap dijalankan ulang. Semua keluaran replikasi/jembatan/baseline identik
  byte-per-byte dengan 23/10.
- **Masalah terbuka:**
  - Run latar `laut.svar` pertama terputus saat sesi berganti; sudah diulang sampai selesai.
  - Ambang valas US$10 rb belum ada tanggal tahapannya.
  - Lonjakan hotspot BMKG Papua–Maluku 24/10 (1.191) belum dicek dengan FIRMS.

**Tugas berikutnya:**
1. Fase 3: penanganan COVID di baseline (Hamilton dengan kuartal COVID diinterpolasi/dikeluarkan dari regresi tren,
   atau skala volatilitas Lenza–Primiceri). Ulangi `bridge_runs`/indikator/HD dan uji stabilitas 2020Q1.
2. Fase 3: persamaan inflasi (target inflasi BI sebagai regresor eksogen), lalu premi risiko global (VIX/DXY/EMBI).
3. Senin 26/10: `laut.markets` (wajib, PHEI), hasil SBR015, pengumuman lelang SUN 27/10, PDF DJPPR 22–23/10.
4. (Anda) kunci WebAPI BPS atau unduhan tabel 1634 untuk uji vintage RGNESA (penutup terakhir Fase 2).

## 2026-10-23 (malam, ±20.45 WIB: rutin harian + menutup sisa Fase 2)
- **Arsip harian:** `laut.markets` ✅ IHSG 5.439,26 (+0,95%), JISDOR 18.069, PHEI valuasi 23/10 (IGSYC 10 th 7,4142%,
  +1,98 bp). `laut.djppr` tanpa PDF baru (s.d. 21/10). `laut.gdelt` 20–22/10 sudah ada. `laut.firms` NRT 21–22/10
  diperbarui (23/10 UTC belum tersedia).
- **Tinjauan berita malam** (bagian kedua `research/2026-10-23-tinjauan-berita.md`; Exa dengan kunci API baru berfungsi).
  Ledger F114–F125. Temuan: asing jual bersih hari ke-6 (Rp1,29 T) meski IHSG +8,9% dari dasar 19/10. Pemulihan
  ditopang buyback, ritel, dan Danantara (dikreditkan Ketua OJK di Sidang Kabinet 21/10, F119). Brent US$113 dan UST
  10 th <5% (F118), sehingga spread SBN−UST melebar ±20 bp dalam sehari (F117). Karhutla Kalteng: Kemenhut 198 → 874
  (F121), luas BNPB Kalteng 7.939 → 16.097 ha (F123), status tanggap darurat s.d. 29/10 (F124). Klaim pagu BNPB 2026
  Rp491 M berstatus `?` (F125).
- **Fase 2: dummy COMM 2008Q4 terpecahkan** (`dumcomm_sensitivity`, `svar_dumcomm.csv`). Untuk dummy impuls, SE ≥ SEE
  selalu berlaku. DUMCPIPI disertasi memenuhinya, DUMCOMM tidak (SE 7,65 < SEE 8,96), jadi DUMCOMM di output RATS
  meliputi ≥2 kuartal, berlawanan dengan teks hlm. 88 (inkonsistensi #12). 27 varian indeks IMF (9 sub-indeks × rata-rata/
  akhir kuartal/rupiah) semuanya memberi dummy 2008Q4 negatif. Pencarian semua jendela: terdekat 2008Q1–Q2 (+14,9;
  t 2,7; konstanta −1,06 vs −1,22), yaitu puncak harga, bukan keruntuhan. Dengan dummy yang tidak menyerap 2008Q4, HD
  PDB mendekati disertasi (PDB←WRGDP 0,38 → 0,63 vs 0,735; ←REXPORT 0,09 → 0,54 vs 0,584). Baseline replikasi tetap
  impuls 2008Q4.
- **Fase 2: vintage absorpsi, sumber ditemukan tapi belum terambil.** BPS tabel dinamis 1634 = PDB pengeluaran ADHK 2000
  triwulanan 2000–2014. Halaman hanya memuat 2014; tahun lain lewat server action. Salinan data.go.id menunjuk IP
  privat. Butuh kunci WebAPI BPS atau unduhan manual (ROADMAP G).
- **Fase 2: jembatan sampel 2026 selesai** (`bridge_runs`, `svar_jembatan*.csv`; `docs/metode-fase3.md`).
  `laut.build.detrend` sekarang punya `linear/kinked/hamilton/hp`, dan `prepare` menerima `trend`, `rate="adj"`, dan
  `comm_dummy`. HD bisa dihitung dari basis mana pun (`historical_decomposition(f, start)`). Seri baru `IRATE_ADJ`
  (setara BI-7DRR). Hasil:
  1. "97% eksternal" = artefak tren linear (non-linear 0,38–0,56). P1 versi "didominasi" tidak bertahan.
  2. **Patahan Agu 2016 membalik IRATE→REER** (−0,6/−0,7 → +0,6). Seri OECD "interbank" ternyata sambungan yang sama
     s.d. 2016, jadi bukan solusi.
  3. **Baseline 2026 = Hamilton + `IRATE_ADJ`:** satu-satunya dengan keempat tanda transmisi moneter sesuai teori
     (REER +1,10 signifikan 90%; absorpsi dan inflasi negatif pada 68%; PDB tidak signifikan). Price puzzle hilang.
  4. HD basis 2023Q4: depresiasi riil 2024–26Q2 (−7,3%) terutama dari shock REER sendiri dan absorpsi, sedangkan blok
     eksternal menahan. Shock REER sendiri bisa memuat premi risiko global yang tidak dimodelkan, jadi **belum** bukti
     "penyebab domestik".
- **Perbaikan:** `laut.sources._period_index` salah mengurai periode bulanan IMF (`1995-M01` → Januari semua). Tidak
  memengaruhi data yang ada (IMF di pipeline kuartalan). Data `ch4_levels.csv` dibangun ulang: kolom lama identik,
  ditambah `IRATE_ADJ`.
- Test: 67/67 lolos (+9: de-tren, `IRATE_ADJ`, diagnostik DUMCOMM, identitas HD basis dekat, baseline 2026, artefak
  tren). `laut.svar` ±3 menit. Keluaran replikasi pagi tidak berubah.

**Tugas berikutnya:**
1. (Anda) kunci WebAPI BPS atau unduhan tabel 1634, lalu uji vintage RGNESA (penutup terakhir Fase 2).
2. Fase 3: uji stabilitas/break di baseline 2026 (2005Q3, 2016Q3, 2020, 2026Q3), lalu variabel premi risiko global
   (VIX/DXY/EMBI) agar HD kurs bisa dipilah.
3. Event study MSCI harian (paralel). Kalender jatuh tempo SBN (F089). `laut.markets` Senin 26/10.

## 2026-10-23 (pagi, 08.00 WIB: tinjauan berita + Fase 2)
- **Arsip harian:** `laut.gdelt` 22/10 lengkap (997 event, 18 protes). `laut.djppr` tanpa PDF baru (s.d. 21/10).
  `laut.firms` NRT 21–22/10: **VIIRS 22/10 = 15.285, tertinggi 2026** (di atas puncak 2019; F112). `laut.markets`
  **belum dijalankan** (PHEI baru memuat valuasi 23/10 sore; wajib malam ini).
- Tinjauan berita: `research/2026-10-23-tinjauan-berita.md` (tipis, indeks berita tertinggal; Exa kena kuota gratis).
  Ledger F107–F113. Temuan: angka hotspot Kemenhut (808, per 21.00 WIB) **tidak** bisa direproduksi dari FIRMS, beda
  dengan BMKG (F107); El Niño "sangat kuat" (ENSO +3,08, F110); Menkeu Suahasil dilantik 14/9/2026 (F111).
- **Fase 2: `src/laut/svar.py`** (+ `tests/test_svar.py`, 12 test; total 58/58 lolos). OLS per persamaan dengan
  restriksi Tabel 4.1/4.2, IRF, HD (korelasi + pangsa kovarians), bootstrap residu, suite identifikasi, model-A ML.
  Kurs mitra BIS `WS_XRU` (7 seri) ditambahkan ke `laut.sources`; `laut.build` menambah kolom `WRGDPSA_IDR`
  (kolom lama identik). Gaya gambar dipindah ke `laut.plotstyle` (dipakai `karhutla` dan `svar`).
  Keluaran: `output/2026-10-23/svar_*` (10 CSV, `svar_irf.png`).
- **Temuan utama:**
  1. **Disertasi memakai PDB dunia dalam rupiah**: varian rupiah membuat 91% dari 111 koefisien slope berada dalam
     2 SE Lampiran 4.1 (volume 71%). FEDFUNDS cocok hampir persis (0,017 SE), jadi sampel/lag/de-tren benar.
     Toleransi replikasi ditetapkan dan dijaga test.
  2. **"Shock PDB dunia" = shock depresiasi rupiah.** Varian rupiah mereproduksi IRF teks (REER −4,6 vs −5; inflasi
     +1,1 pp vs +1,55, keduanya dalam pita 90%); varian volume membalik tanda. P1 belum teruji dengan PDB dunia bersih.
  3. **Semua koefisien yang melibatkan absorpsi berbeda** (IRATE←RGNESA +0,02 vs −0,19), sehingga IRATE→absorpsi
     berbeda signifikan (+0,41 [0,14; 0,57] vs −0,19). Dugaan: vintage PDB pengeluaran (tahun dasar 2000 → 2010).
     Namun di 4 dari 5 identifikasi lain tanda disertasi muncul kembali, jadi hasil transmisi moneter **rapuh**.
  4. Dummy COMM 2008Q4 bertanda terbalik (+15,5 vs −37,9); dummy disertasi tampaknya tidak menyerap keruntuhan
     komoditas 2008. Belum terjelaskan.
  5. Identifikasi eksklusi (Tabel 4.4/4.5) membuat shock suku bunga hampir tanpa dampak. Tabel 4.6 tidak teridentifikasi
     unik (optimum ML berbeda per titik awal).
  6. **Perpanjangan ke 2026Q2 (awal):** stabil, tetapi HD didominasi artefak de-tren linear 26 tahun ("97% eksternal"
     untuk PDB **bukan temuan**). Ditulis di `docs/metode-fase3.md` beserta masalah sambungan IRATE (BI-7DRR 2016).
- Dokumen: `spesifikasi-disertasi.md` (bagian "Hasil replikasi Fase 2"), `data.md`, `kerangka-teori.md` §6,
  `metode-fase3.md`, `CLAUDE.md` (perintah `laut.svar`), `ROADMAP.md` dicentang.

**Tugas berikutnya:**
1. **Malam ini:** `laut.markets` (PHEI valuasi 23/10) + tinjauan berita sore (penutupan 23/10, pasar global 22/10).
2. Fase 2 sisa: cari PDB pengeluaran tahun dasar 2000 (BPS/BI SEKI lama) untuk uji vintage RGNESA.
3. Jembatan ke Fase 3: de-tren yang layak untuk sampel 2026 (tersegmentasi/Hamilton) + seri suku bunga konsisten
   (PUAB/IndONIA), lalu HD dengan basis 2023Q4.
4. Kalender jatuh tempo SBN (F089) masih terbuka.

## 2026-10-22 (malam, ±20.10 WIB: rutin harian + tinjauan berita)
- **Arsip harian:** `laut.markets`: IHSG 5.387,90; JISDOR 18.047; PHEI valuasi 22/10 (10 th 7,3944%). Yahoo `IDR=X`
  kembali basi di 17.943. `laut.gdelt`: 21/10 lengkap (1.155 event, 32 protes). `laut.djppr`: PDF baru s.d. 21/10,
  non-residen Rp914,41 T. `laut.firms`: NRT 20–21/10. `laut.karhutla`: keluaran `output/2026-10-22/` sama dengan
  sore, karena API NRT belum memuat 22/10.
- Tinjauan berita: `research/2026-10-22-tinjauan-berita.md`. Ledger F081–F106.
- **Temuan untuk model:**
  1. **HSC keluar dari IHSG efektif 2/11/2026** (F083): ±18% bobot keluar sekaligus, ditambah evaluasi insidental.
     Seri level IHSG patah di 2/11, jadi blok keuangan perlu return + dummy atau seri pembanding (LQ45/IDX80).
  2. **Asing mulai keluar dari SBN:** −Rp7,86 T dalam 4 hari bursa sejak 15/10 (F089), menggantikan kesan F050–F051.
     Sebagian (SBSN −2,34 T pada 20/10) mungkin jatuh tempo, sehingga tugas kalender jatuh tempo menjadi mendesak.
  3. **Definisi titik panas BMKG = SiPongi = `laut.karhutla`:** 21/10 nasional 1.196 vs 1.198, Kalteng 400 = 400
     (F096).
  4. CDS 5 th ±100 bp (F087). Fitch menyoroti posisi valas neto BI US$32 mlr (F090), kandidat koreksi cadangan devisa
     di persamaan premi risiko. Bunga utang outlook 2026 Rp582,2 T, RAPBN 2027 Rp650,3 T (F095, satu sumber).

**Tugas berikutnya:**
1. Kalender jatuh tempo SBN (DJPPR) untuk 15–21/10, guna memisahkan outflow dari redemption (F089).
2. Fase 2: `src/laut/svar.py` (tetap prioritas utama).
3. Kesenjangan berita: lelang SUN berikutnya, angka GWM resmi BI, IRFCL BI, UU APBN 2027 (bunga), tanggal
   pergantian Menkeu.

## 2026-10-22 (NASA FIRMS MAP_KEY → `laut.firms`)
- MAP_KEY pengguna disimpan di `.env` (gitignored, `chmod 600`) dan dibaca lewat env `FIRMS_MAP_KEY`. Status: aktif,
  5.000 transaksi/10 menit. `requests` 2.34.2 sudah ada di `.venv`.
- **Temuan:** country API FIRMS "Feature currently not available", sehingga catatan lama "kode negara `IDN`" keliru
  (`docs/metode-fase3.md` diperbaiki). Gantinya: arsip tahunan per negara (tanpa key) + area API bbox yang disaring
  poligon provinsi geoBoundaries. Validasi Sep 2025: 0 terlewat, 0,3% salah masuk. NRT tidak punya kolom `type`,
  jadi diestimasi dengan masker sel non-vegetasi (uji 2025: −1,1% MODIS, −2,3% VIIRS).
- `src/laut/firms.py` + `tests/test_firms.py` (7 test). Run pertama 8 menit: 40 arsip tahunan (86 MB gz, gitignored)
  + 120 request API (1.194 transaksi). Run ulang hanya memperbarui NRT 2 hari terakhir. Test 43/43 lolos.
- Keluaran: `firms_hotspot_{daily,quarterly,monthly_province}.csv`. Kamus dan batasan ada di `docs/data.md`.
  **Untuk model, pakai seri `terra`** (konsisten sejak 2000Q4; seri `modis` patah di 2002Q3 karena Aqua).
- Ledger F074: n_veg MODIS 2026Q3 = 87.201, mendekati 2015Q3 (92.579).

- **Sore: tiga item FIRMS dari checklist C** (`src/laut/karhutla.py`, `tests/test_karhutla.py` 4 test;
  `firms.py` sekarang menyimpan `acq_time`). Keluaran: `output/2026-10-22/karhutla_*` (4 gambar EN, 6 CSV).
  1. **Kontinuitas `terra` gagal setelah 2021.** LST siang Terra 10,5 → 8,64 jam (2026), Aqua 13,5 → 15,65.
     Regresi rasio Terra/S-NPP: 0,21 per jam (p = 0,03), efek 2026 ±−30% (IK lebar). Koreksi atas klaim pagi
     "pakai `terra`": hanya bersih s.d. 2021 (F079, `docs/data.md`).
  2. **Deskriptif:** VIIRS 1 Jan–21 Okt 2026 = 565.314, 0,77× 2015 dan 1,60× 2019; sudah melampaui setahun penuh mana
     pun 2012–2025 kecuali 2015 (F078). Pergeseran geografis: Papua 1,5× dan Kalbar 1,4× 2015, Sumsel 0,35× (F080).
  3. **SiPongi = FIRMS Terra/Aqua + S-NPP + NOAA-20** (Kalteng cocok persis). **F071 terverifikasi:** 157 → 936 pada
     hari WIB 17 → 18/10, bukan 19/10 (F077 menggantikan F071). Angka Kemenhut via Bernama (F076) memakai definisi
     lain, tetapi lonjakannya searah.
- Ledger F075–F080. NOAA-20/21 NRT 8–21/10 diarsip di `data/raw/firms/api/` (khusus cek silang).

**Tugas berikutnya:**
1. Fase 2: `src/laut/svar.py` (tetap prioritas utama).
2. Fase 3 (lingkungan): spesifikasi hotspot, termasuk pilihan koreksi Terra vs sambungan S-NPP untuk sampel lewat 2021.

## 2026-10-21 (sesi malam, 20:20 WIB: tugas handoff pagi)
- `laut.markets`: PHEI valuasi 21/10 diarsip (`phei_html/2026-10-21.html.gz`). IGSYC 10 th 7,3925% (+0,96 bp), ujung
  pendek turun 2–4 bp. IHSG 21/10 close 5.328,36 (+0,94%; final 16:00:05 WIB, volume 0 di Yahoo hanya celah tampilan).
- **Temuan data: Yahoo `IDR=X` basi.** Kuotasi datar 17.943 berjam-jam; bar final 20/10 ternyata 18.041. F032 (17.943)
  digantikan F058 (JISDOR: 20/10 18.006; 21/10 17.986). Halaman JISDOR BI bisa diambil dengan `_get` (10 hari terakhir).
- `laut.gdelt`: 20/10 lengkap (96/96 file, 641 event; 12 protes, tertinggi di jendela 16–20/10).
- Tinjauan berita pasca-RDG: `research/2026-10-21-tinjauan-berita.md`. BI-Rate ditahan 5,75%, **DF +25 bp ke 5,00%**,
  GWM BUK turun 9%→7% bertahap, dan insentif DNDF diperbesar. Portofolio asing Q4 s.d. 19/10 net inflow US$0,66 mlr
  (SRBI/SBN), sejalan dengan DJPPR. Hasil pertemuan MSCI tidak diungkap. HSC: 80 emiten, ≈18% bobot, tanggal efektif ?.
  Lelang SBSN 20/10 penawaran −30%, dengan tenor panjang paling sepi. Gubernur BI sejak 2/9/2026 adalah Destry Damayanti.
- Ledger F052–F073 (F071–F072 berstatus `?`). Test 34/34 lolos.
- **Implikasi model:** pengetatan lewat DF/GWM/DNDF tidak tertangkap variabel BI-Rate, jadi pertimbangkan IndONIA atau
  indikator stance di Fase 3. Pergantian gubernur (2026Q3) menjadi kandidat break fungsi reaksi.

**Tugas berikutnya:**
1. ~~Tambahkan JISDOR ke `laut.markets`~~ **Selesai malam ini:** `parse_jisdor` + `data/raw/markets/bi_jisdor.csv`
   (8–21/10 terisi, idempoten), test 36/36. Opsional: backfill riwayat lewat ekspor "Unduh" BI (postback ASP.NET).
2. Fase 2: `src/laut/svar.py` (tetap prioritas utama, lihat entri sesi kedua di bawah).
3. Kesenjangan berita: tanggal efektif HSC, yield lelang SBSN 20/10, CDS pasca-15/10, verifikasi F071–F072 (SiPongi).

## 2026-10-21 (sesi kedua: disertasi dibaca penuh, revisi metode & teori)
- **Disertasi dibaca penuh** (207 hlm.: Bab 1–6, Lampiran 4–4.5, daftar pustaka). Gambar dan persamaan penting dicek
  visual (Gbr 2.1, 4.2–4.7, 5.2–5.4; Tabel 4.4–4.6; pers. 5.13, 5.18–5.19).
- **Temuan 1: Lampiran 4.1 memuat output RATS lengkap** (123 koefisien, SE, t, p + mean/SD/SEE/SSR/DW tiap
  persamaan). Ditranskripsi otomatis ke `docs/target-replikasi/` (skrip `output/2026-10-21/transkripsi_lampiran41.py`).
  Konsistensi internal lolos (SEE²·(44−k) = SSR). Ini menjadi target utama Fase 2, menggantikan Tabel 4.3.
  Lampiran juga memastikan: sampel efektif **2000Q4–2011Q3 (n = 44)**, konstanta + lag sendiri di semua persamaan,
  dummy 2008Q4 hanya di persamaan COMM dan 2005Q4 hanya di CPIPI. Tabel 4.3 memuat salah ketik t-ratio
  (EXRATE←WRGDP −0,99; seharusnya −6,73).
- **Temuan 2: isu terbuka utama Fase 1 ("PDB kita terlalu halus") gugur.** Gbr 4.1 bukan pembanding yang tepat. Terhadap
  statistik Lampiran 4.1, RGDPSA kita cocok (SD 1,02 vs 1,03); CPIPI, FEDFUNDS, IRATE juga cocok; variabel lain
  rasio SD 0,85–1,06 (`output/2026-10-21/statistik_vs_lampiran41.*`).
- **Temuan 3: PDB dunia disertasi kemungkinan besar memuat kurs rupiah.** SD 7,48 vs komposit volume kita 2,02;
  komposit + log IDR/USD = 7,26. Ini melanggar block exogeneity, dan koefisien terkuat persamaan kurs (t −6,73) serta
  korelasi HD "PDB dunia 0,735" sebagian bisa mekanis. Fase 2 harus mengestimasi dua varian.
- **Dokumen:** `docs/spesifikasi-disertasi.md` ditulis ulang (Bab 3–6, identifikasi alternatif §4.4.5, IRF, HD,
  11 inkonsistensi). **Baru:** `docs/kerangka-teori.md` (NK, D&P, C&P, teori kelembagaan Indonesia, proposisi P1–P8,
  pemetaan saluran krisis 2026, catatan kritis). `docs/metode-fase3.md` diberi landasan dari disertasi (saran riset
  §6.3 → tugas konkret; koreksi rencana) dan rekomendasi desain baru. `docs/data.md` dan `CLAUDE.md` dikoreksi (TT dan
  ekspor masuk blok **luar negeri**; BI rate sejak Juli 2005; ULN/PDB adalah penentu, bukan proksi premi risiko).
- Test: `tests/test_target_replikasi.py` (transkripsi + kecocokan regresor dengan Tabel 4.1/4.2). **34/34 lolos.**
- **Masalah terbuka:** varian rupiah WRGDPSA perlu kurs IDR per mata uang mitra (BIS `WS_XRU` per negara). Catão &
  Pagan (2011) belum dibaca langsung (konstruksi ζ, instrumen IV). Definisi gap kredit Bab 5 ambigu.

**Tugas berikutnya:**
1. (Tetap dari pagi) `laut.markets` malam ini setelah PHEI memuat valuasi 21/10, ditambah tinjauan berita pasca-RDG BI.
2. Fase 2: `src/laut/svar.py`. OLS per persamaan dengan restriksi + konstanta + dummy per persamaan, sampel
   2000Q4–2011Q3; bandingkan dengan `docs/target-replikasi/` koefisien demi koefisien.
3. Varian rupiah WRGDPSA (unduh kurs mitra), lalu bandingkan IRF/HD kedua varian.

## 2026-10-21 (pagi, 06:19 WIB)
- `laut.djppr`: data baru s.d. 19/10. Non-residen Rp920,44 T (13,10%; Δ19/10 −1,52 T; vs 30/9 +12,99 T). Asing masih belum
  keluar dari SBN pasca-MSCI (F050, dikoreksi F051). Selisih identitas besar (bank 81 T, sun_sbsn 74 T) = 3 sel salah sumber
  2016–2017 yang sudah tercatat di `docs/data.md`; sejak 2025 semua ≤0,02 T.
- `laut.gdelt`: 17–19/10 sudah ada; 20/10 UTC belum lengkap.
- `laut.markets` **sengaja tidak dijalankan pagi**: PHEI masih menampilkan valuasi 20/10 (sudah diarsip).

**Tugas hari ini (sesi terpisah):**
1. `laut.markets` **malam ini** setelah PHEI memuat valuasi 21/10. Jika terlewat, data 21/10 hilang.
2. Tinjauan berita setelah keputusan RDG BI (21/10 siang) + hasil pertemuan OJK/BEI–MSCI + `laut.gdelt` (20/10).

## 2026-10-20 (sesi malam: atribusi eksternal untuk motivasi paper)
- `laut.markets`: IHSG 20/10 close 5.278,89 (+5,65%), USD/IDR 17.943 (Yahoo), IGSYC 10 th 7,3829% (F031–F033).
  `laut.djppr` dan `laut.gdelt` **tidak dijalankan** sesi ini.
- Riset `research/2026-10-20-atribusi-eksternal.md`: pernyataan pejabat yang melempar penyebab ke luar (Suahasil–Bloomberg
  2/10, Syahganda "betul-betul alam/oksigen" 10/10, Kapolri "keterlibatan asing" 19/10), bantahan Shanmugam (transkrip MHA),
  serta preseden karhutla 2010–2019 dan ekonomi 2013–2026. Juga memuat cek fakta status WA pengguna dan draf paragraf motivasi (EN).
- **Uji peer** (`output/2026-10-20/perbandingan_peer.py`, `hari_peristiwa.py` + CSV): saham idiosinkratik (EIDO −44% vs EEM +16% YTD;
  hari MSCI 28/1 + 16/10 ≈40% penurunan log YTD, saat peer naik). Rupiah sejalan dengan importir minyak (IDR −6,9%, PHP −6,6%,
  THB −6,3%). Pekan 12–15/10 ada guncangan global (AI/chip + CPI AS) yang lebih memukul Korea. Fed hike 17/9 terverifikasi (FRED).
- Ledger F031–F049. Dua klaim pengguna berstatus `?` (F048, F049). Koreksi untuk slide 1: Suahasil bilang ekonomi **Indonesia**
  "in order"; yang "not in order" adalah ekonomi global.
- **Masalah terbuka:** artikel Bloomberg 2/10 belum terbaca (kutipan verbatim); sumber primer daftar 19 perusahaan asing Kemenhut
  (25/9); 6 rujukan literatur belum dicek bibliografinya (§6).

**Tugas berikutnya:**
1. Tinjauan berita (keputusan RDG BI 21/10, hasil pertemuan MSCI) + `laut.markets` + `laut.djppr` + `laut.gdelt`.
2. Fase 2: `src/laut/svar.py`. Historical decomposition eksternal vs domestik sekarang menjadi hasil kunci untuk motivasi paper.
3. Kalender jatuh tempo SBN (tugas lama #2).

## 2026-10-20
- **Arsip GDELT** (`src/laut/gdelt.py`): API DOC kena 429 dari IP CGNAT bersama, jadi dipakai file mentah Events
  15-menit (arsip permanen sejak 2015; klaim "data hilang setelah 3 bulan" dikoreksi). Backfill 1–19 Okt berjalan.
  Hasil 16/10: 669 event Indonesia, 177 karhutla (tone −4,9), 52 pasar (tone −4,3).
- **Pelacak pasar harian** (`src/laut/markets.py`): IHSG & kurs (Yahoo), kurva SBN IGSYC + seri FR/PBS (PHEI).
  PHEI hanya menampilkan hari terakhir, jadi wajib diarsip harian. Yahoo tidak memuat close IHSG 19/10.
- **Temuan:** yield SBN 10 th resmi PHEI pada 19/10 = 7,37%, bukan 7,46% seperti di berita (F027 menggantikan F023).
- Tinjauan berita: `research/2026-10-20-tinjauan-berita.md`. IHSG 19/10 close −3,64% (F021 mengoreksi F003),
  saham HSC dikeluarkan dari IHSG, RDG BI 21/10. Test: 8/8 lolos.

- **DJPPR** (`src/laut/djppr.py`): daftar 33 dokumen kepemilikan SBN via API halaman SPA. PDF 2026 harian
  diparse. Temuan F028: asing **tidak** keluar dari SBN s.d. 16/10 (Rp921,96 T; Δ16/10 −0,31 T). Test: 9/9.

- **Riwayat DJPPR 2014–2026** (`src/laut/djppr.py` → `data/processed/sbn_kepemilikan_harian.csv`): 3.100 hari bursa,
  2014-01-02 s.d. 2026-10-16, dari 11 Excel (2014–2024) + 22 PDF bulanan (2025 dan Jan–Okt 2026). Ternyata 2025 juga
  PDF, bukan Excel. Parser PDF ditulis ulang untuk tabel multi-halaman (hari terbelah di batas halaman, label hanya di
  halaman 1, format angka `1.130,25`/`1,130.25` berbeda antarfile). Parser Excel menangani dua tata letak (2014–2015
  satu kolom total; 2016+ SUN/SBSN/TOTAL). Pembersihan: salinan kolom identik, kolom pembanding luar tahun, salah ketik
  `2023-12-30` di file 2022. Identitas akuntansi cocok persis (Excel) / ≤0,02 T (PDF), kecuali 3 kesalahan sel di
  sumber (2016-09, 2017-01-03, 2017-03-29; dibiarkan, dicatat di `docs/data.md`). Arsip 2026 = riwayat (selisih 0).
- **Temuan (F029–F030):** porsi asing turun dari puncak 41,52% (Jan 2018) ke **terendah 12,53% pada 11 Jun 2026**
  (16/10: 13,12%), meski nominal asing naik +43,31 T YTD 2026. Patahan definisi 2015→2016 dan 2019→2020 didokumentasikan.
  Δ harian ekstrem tampak bertepatan dengan jatuh tempo, jadi Δ posisi ≠ arus murni. Test: 23/23.

**Tugas berikutnya:**
1. Tinjauan berita (keputusan RDG BI 21/10, hasil pertemuan MSCI) + `laut.markets` + `laut.djppr` + `laut.gdelt`.
2. Kalender jatuh tempo/penerbitan SBN (DJPPR) untuk memisahkan arus asing dari redemption. Cek dugaan FR0069
   (15/4/2019) dan FR0061 (15/5/2022).
3. Fase 2: `src/laut/svar.py`.

## 2026-10-19 (sesi malam, lanjutan: tugas sisa Fase 0/1 + tinjauan metode)
- Tabel 4.1/4.2 **diverifikasi visual** di hlm. 81 (halaman 93 file PDF). Cocok semua.
- Bab 5 lengkap di `docs/spesifikasi-disertasi.md`: model kerangka (5.7–5.13), kalibrasi (ω_m, ω_x, d̄, ψ̄), prosedur IV,
  dan persamaan hasil estimasi 5.14–5.22 dibaca dari gambar halaman. 5.18–5.19 masih dari teks dan perlu cek visual hlm. 135.
- ULN: kode WB QEDS `DT.DOD.DECT.CD.AR.US` (2005Q1–2026Q2), disambung dengan WDI tahunan untuk 2000–2004.
  `data/processed/ch5_inputs.csv` berisi ULN/PDB, kredit/PDB, T-bill 3 bln, dan kurs. Rata-rata ULN/PDB 2000Q2–2011Q4
  = 0,452 (disertasi 0,4875), konsisten dengan rebasing PDB. Test: 6/6 lolos.
- Tinjauan metode Fase 3 ada di `docs/metode-fase3.md`. Rekomendasi: event study MSCI → LP/skenario premi risiko
  (pers. 5.19) → stochastic DSA (bunga/penerimaan) → CaR. Dicatat sebagai celah literatur: belum ada event study
  EM→Standalone karena alasan tata kelola.
- Ledger: F018–F020.

**Tugas berikutnya:**
1. Tinjauan berita harian.
2. Fase 2: `src/laut/svar.py` (OLS per persamaan dengan restriksi Tabel 4.1/4.2 + dummy, IRF), bandingkan dengan Tabel 4.3.
3. Mulai arsip harian GDELT (jendelanya hanya 3 bulan, jadi lebih cepat lebih baik), lalu `tracker.py`.
   Pengguna perlu mendaftar MAP_KEY NASA FIRMS (gratis).
4. Cek visual persamaan 5.18–5.19 (hlm. 135).

## 2026-10-19 (sesi malam: Fase 0 & 1)
- **Fase 0:**
  - `docs/spesifikasi-disertasi.md` berisi variabel, urutan, Tabel 4.1/4.2 (restriksi kontemporer & lag),
    Tabel 4.3 (target replikasi), sampel 2000Q1–2011Q3, SVAR(2), OLS per persamaan, dan dummy 2005Q4/2008Q4.
  - Struktur repo dibuat, `.venv` + `requirements.txt` (pandas 3.0.6, statsmodels 0.15.0).
- **Fase 1:**
  - `src/laut/sources.py` mengunduh 23 seri dari IMF (QNEA, CPI, PCPS), OECD, BIS, FRED, dan DBnomics ke `data/raw/` + `manifest.json`.
  - `src/laut/build.py` menghasilkan `data/processed/ch4_levels.csv` (10 variabel lengkap 2000Q1–2026Q2, n=106).
  - `tests/test_build.py`: 4/4 lolos.
  - Kamus data & deviasi: `docs/data.md`.
- **Validasi:** rekonstruksi Gbr 4.1 ada di `output/2026-10-19/ch4_fig41_rekonstruksi.png`. Rentang 7/10 variabel cocok
  dengan sumbu disertasi. PDB, absorpsi, dan ekspor jauh lebih halus (±2–14 vs ±20–40), kemungkinan karena rebasing
  tahun dasar 2010. **Isu terbuka utama untuk Fase 2.**
- **Catatan teknis:** FRED menolak User-Agent kustom (sudah diperbaiki). IMF API mengembalikan 403 untuk kueri wildcard
  luas, jadi pakai kunci spesifik.

**Tugas berikutnya:**
1. Tinjauan berita harian (penutupan IHSG 19/10, RDG BI Oktober, arus asing SBN).
2. Cek visual Tabel 4.1/4.2 di PDF hlm. 81 (ambiguitas parsing kolom RGNESA/RGDPSA).
3. Fase 0 sisa: ekstrak persamaan & restriksi Bab 5 (§5.3.2, hlm. 125–130).
4. Fase 1 sisa: ULN/PDB (BI SULNI / WB QEDS).
5. Fase 2: `src/laut/svar.py` (OLS per persamaan dengan restriksi, IRF), lalu bandingkan dengan Tabel 4.3.

## 2026-10-19 (sesi sore)
- Tinjauan berita pertama: `research/2026-10-19-tinjauan-berita.md`. Ledger dimulai dengan entri F001–F017.
- Verifikasi klaim awal: sebagian besar klaim pasar dan fiskal benar. Dua klaim salah atau tidak terbukti:
  pengusiran relawan asing, dan `Satelit.jpeg`, yang ternyata citra NASA 2015.
- Membaca bagian Data (3.5) di disertasi. Variabel Bab 4 dan 5 sudah dirangkum di CLAUDE.md.
- `CLAUDE.md` dibuat (workflow harian + roadmap).

**Tugas berikutnya:**
1. Tinjauan berita harian (cek penutupan IHSG 19/10, RDG BI Oktober, dan arus asing di SBN).
2. Fase 0: ekstrak skema identifikasi SVAR Bab 4 (§4.3.1, hlm. 78–88) dan Bab 5 (§5.3.2) ke `docs/spesifikasi-disertasi.md`.
3. Siapkan struktur direktori dan `requirements.txt`.
