# Laut-Bercerita: Model Ekonomi Indonesia di Tengah Krisis 2026

## Tujuan proyek
Membangun **kode, aplikasi, dan paper** untuk memodelkan kondisi ekonomi Indonesia selama krisis 2026
(ancaman reklasifikasi MSCI, arus keluar modal, tekanan rupiah, beban bunga utang, dan karhutla).
Fondasi metodologinya adalah disertasi **Rahadian Zulfadin (2015), *SVAR Model of the Indonesian Economy*,
PhD, La Trobe University** (`38180_SOURCE01_3_A.pdf`, 207 hlm.; DOI: https://doi.org/10.26181/21856029). Penulisnya adalah ayah pengguna.
Proyek ini jangka panjang dan dikembangkan sedikit demi sedikit, idealnya setiap hari.

## Workflow harian
Jalankan penuh saat pengguna memintanya (mis. "run daily workflow") atau membuka sesi tanpa tugas khusus. Bila pengguna
memberi tugas khusus, kerjakan tugas itu saja, lalu sebutkan di akhir bila tinjauan berita atau arsip PHEI tertinggal.

1. **Tinjau berita terbaru.** Jalankan `/ecc:deep-research` untuk berita sejak tanggal tinjauan terakhir di `research/`.
   Topik tetap: MSCI/IHSG & arus asing, rupiah/BI Rate/cadangan devisa, APBN (utang, bunga, defisit, penerimaan),
   PDB/inflasi (BPS), SBN (yield, kepemilikan asing), rating & CDS, karhutla & kebijakan terkait, serta perkembangan baru
   yang relevan. Simpan hasilnya di `research/YYYY-MM-DD-tinjauan-berita.md`.
   Lalu arsipkan data harian (idempoten):
   - `PYTHONPATH=src .venv/bin/python -m laut.markets` berisi IHSG (Yahoo), kurs JISDOR (BI), serta yield SBN (PHEI).
     **PHEI hanya menampilkan hari valuasi terakhir, jadi harus berjalan setiap hari kerja.** `laut-markets.timer` menjalankannya
     Sen–Jum 20.00 dan Sel–Sab 07.00 WIB (hanya saat sesi pengguna aktif). Di sesi harian, cek hasilnya; jalankan manual bila
     perlu. Status keluar 1 berarti ada `[GAGAL]`/`[BASI]`.
   - `PYTHONPATH=src .venv/bin/python -m laut.djppr` berisi kepemilikan SBN per investor (termasuk asing), harian,
     dari PDF bulan berjalan DJPPR (biasanya diperbarui beberapa kali sepekan, tanpa jadwal tetap). Sekaligus membangun ulang riwayat
     2014–terakhir di `data/processed/sbn_kepemilikan_harian.csv`. Bila gagal karena format atau tanggal baru, periksa
     filenya dulu. Jangan melonggarkan validasinya.
   - `PYTHONPATH=src .venv/bin/python -m laut.gdelt` berisi indeks berita GDELT (3 hari UTC terakhir; bisa di-backfill kapan saja).
   - `PYTHONPATH=src .venv/bin/python -m laut.firms` berisi hotspot karhutla NASA FIRMS (MODIS 2000–, VIIRS 2012–;
     tahun berjalan lewat API, butuh `FIRMS_MAP_KEY` di `.env`, gitignored). Hari yang terlewat bisa di-backfill.
     Cek key/kuota: `... -m laut.firms status`.
2. **Pindai kompetisi & venue paper (nasional dan internasional).** Pelacaknya `research/kompetisi-venue.md`.
   - (a) Baca tabel "Tenggat terdekat". Tenggat ≤30 hari, atau CfP yang baru dibuka, dicatat di `PROGRESS.md` sebagai
     tugas yang perlu keputusan pengguna.
   - (b) Lakukan 1–2 pencarian (Exa) untuk panggilan baru, bergiliran antara nasional (BI/BI Institute, Kemenkeu, OJK,
     LPS, ISEI, LKTI dan CfP kampus/jurnal) dan internasional (esai/paper mahasiswa, CfP konferensi dan jurnal EME).
     Juga isi daftar "Belum dicari" dan perbarui entri ≈ begitu tanggal resmi terbit.
   - (c) Setiap entri ditulis dengan sumber resmi, syarat peserta, tenggat (ISO), format/bahasa, kecocokan T/S/R
     terhadap profil paper, dan tanda ⚠ untuk penyelenggara komersial atau meragukan.
   - **Jangan mendaftar, mengirim, atau membayar apa pun** tanpa persetujuan pengguna.
3. **Perbarui ledger fakta.** Tambahkan setiap angka baru ke `research/fakta-ledger.md` beserta periode data, status
   (V/S/X/?), dan sumber. Ledger bersifat append-only. Revisi dicatat lewat kolom `menggantikan`.
4. **Baca `PROGRESS.md`.** Lihat fase aktif dan tugas berikutnya.
5. **Kerjakan satu tugas pengembangan** dari fase aktif (lihat Roadmap). Lebih baik satu tugas selesai dan teruji
   daripada banyak tugas setengah jadi.
6. **Verifikasi.** Jalankan test atau skrip. Jika ada estimasi baru, simpan output (IRF, tabel) ke `output/YYYY-MM-DD/`.
7. **Catat di `PROGRESS.md`.** Tulis tanggal, apa yang dikerjakan, hasil, masalah terbuka, dan tugas besok.

## Aturan fakta & integritas (wajib)
- **Setiap angka di paper atau aplikasi harus punya ID ledger atau sumber data resmi.** Tidak ada angka tanpa sumber.
- Selalu tulis **periode data**. Contoh kesalahan yang pernah terjadi: utang Rp10.293 T adalah posisi 30 Juni,
  sedangkan pembiayaan Rp494,3 T adalah kumulatif Jan–Sep. Keduanya tidak bisa digabung begitu saja.
- Pisahkan **fakta**, **estimasi/skenario** (misalnya outflow Goldman US$5,6 mlr), dan **opini** (misalnya "spiral utang").
- Klaim yang tidak terbukti (status `X`) tidak boleh masuk paper. Contohnya: "relawan asing diusir", dan
  `Satelit.jpeg` sebagai bukti 2026 (citra itu NASA AIRS Oktober 2015).
- Prioritas sumber data: BPS, BI (SEKI, SULNI, JISDOR), Kemenkeu (APBN KiTa, DJPPR), OJK/BEI, IMF IFS, BIS, FRED, World Bank.
  Media hanya dipakai untuk peristiwa dan pernyataan. Angka makro diambil dari sumber resmi.
- Gunakan nada akademis dan netral di paper. Kritik terhadap kebijakan disampaikan lewat data dan model,
  bukan lewat retorika.

## Fondasi metodologis (dari disertasi, dibaca penuh 2026-10-21)
Teori: model New Keynesian (Galí 2008) dalam versi ekonomi terbuka kecil Dungey & Pagan (2000) untuk Bab 4 dan
structured VAR Catão & Pagan (2011) untuk Bab 5. Rincian di `docs/kerangka-teori.md`.
- **Bab 4, SVAR(2) ekonomi terbuka kecil, 10 variabel, sampel estimasi 2000Q4–2011Q3 (n = 44).** Blok luar negeri
  (block exogeneity): PDB riil dunia (komposit 8 mitra dengan bobot BIS 2008–2010: China 16,3%, Jepang 15,7%,
  Singapura 13,7%, Euro Area 11%, AS 10,1%, Thailand 5,3%, Korea 5,1%, Malaysia 4,1%; disertasi mengonversinya ke
  rupiah), indeks harga komoditas IMF, Fed Funds Rate, **terms of trade, dan ekspor riil** (keduanya ditentukan pasar
  dunia, hlm. 76). Blok domestik: absorpsi domestik riil (PDB − NX), PDB riil, inflasi IHK (400·Δlog P), SBI 1 bulan,
  dan REER (BIS). Variabel bertren dalam 100·log de-tren linear; data kuartalan SA. Restriksi nol non-rekursif dari
  teori (Tabel 4.1/4.2); OLS per persamaan; dummy 2008Q4 hanya di persamaan komoditas dan 2005Q4 hanya di
  persamaan inflasi. Variabel harga aset D&P sengaja dikeluarkan (hlm. 79).
- **Bab 5, credit channel (structured VAR, model gap, 2000Q2–2011Q4).** Model kerangka NK (IS absorpsi, Phillips,
  aturan kebijakan, UIP + premi risiko, identitas ULN/PDB) ditambah persamaan kredit; ekspektasi dari VAR(2);
  estimasi IV. ULN/PDB adalah **penentu** premi risiko ζ (pers. 5.19), bukan proksinya.
- **Saran riset disertasi (§6.3)** menjadi dasar ekstensi: sensitivitas output gap, kointegrasi, variabel fiskal di
  SVAR moneter, interaksi moneter–fiskal, serta (penguji) variabel kelebihan likuiditas eksplisit.
- Ekstensi untuk krisis 2026 (rencana, `docs/metode-fase3.md`): blok keuangan berisi premi ekuitas (IHSG relatif terhadap
  bursa sebaya, `EQ_REL`) atau arus portofolio asing, untuk memulihkan variabel ke-11 D&P. Spread SUN−UST
  10 th dan `EQ_REL` sudah diuji dan gagal aturan a priori (baseline tetap 10 variabel); CDS/EMBI tidak punya riwayat gratis. Blok fiskal berisi bunga/penerimaan dan utang/PDB.
  Shock lingkungan berupa proksi hotspot/area terbakar. Instrumen kebijakan: **BI rate** sebagai suku bunga acuan
  sejak Juli 2005 (target SBI 1 bulan), BI-7DRR sejak Agustus 2016.

## Roadmap (fase)
Checklist rinci per kategori waktu (rutin, bisa sekarang, setelah prasyarat, menunggu rilis, butuh tindakan
pengguna, backlog): `ROADMAP.md`. Centang di sana saat tugas selesai.
- **Fase 0, fondasi.** Selesai 2026-10-21: `docs/spesifikasi-disertasi.md`, struktur repo, lingkungan Python.
- **Fase 1, pipeline data.** Selesai: seri kuartalan s.d. 2026Q3 (`laut.sources`, `laut.build`) dan arsip harian. Data mentah
  (`data/raw/`, tidak diedit) tetap terpisah dari data olahan (`data/processed/`).
- **Fase 2, replikasi.** Replikasi SVAR Bab 4 dengan sampel asli, lalu bandingkan koefisien dengan Lampiran 4.1
  (`docs/target-replikasi/`) dan bentuk IRF dengan disertasi. Estimasi dua varian PDB dunia (rupiah vs volume) dan
  identifikasi alternatif §4.4.5. Setelah cocok, perpanjang sampel sampai 2026. **Selesai 2026-10-23**, kecuali uji
  vintage absorpsi (menunggu data BPS tahun dasar 2000). Baseline sampel diperpanjang: PDB dunia volume + filter
  Hamilton (gap COVID 2020Q1–Q4) + `IRATE_ADJ` + pergeseran level inflasi 2015Q4 di CPIPI (`svar.baseline_2026()`;
  alasan di `docs/metode-fase3.md`).
- **Fase 3, ekstensi krisis** (berjalan; desain: `docs/metode-fase3.md`, status per butir: `ROADMAP.md`). Tambahkan blok keuangan,
  fiskal, dan lingkungan. Uji stabilitas 2005Q3, 2016Q3, 2020Q1, dan 2026Q1 selesai 2026-10-24.
  Dinamika utang r − g selesai 2026-12-23 (`laut.fiskal`); kanal fiskal di SVAR diestimasi 2026-12-23
  (persamaan fiskal tidak teridentifikasi, baseline tetap); desain stochastic DSA disetujui dan datanya dikumpulkan
  2026-12-23 (`laut.profil_utang`), disimulasikan 2026-12-23 (`laut.dsa`): **kedua guncangan gagal uji mundur**, jadi fan chart hanya ilustrasi dan peluangnya tidak boleh masuk paper (F452).
  Bab 5 direplikasi 2026-12-23 (`laut.bab5`): cocok dengan data disertasi sendiri (94%), tidak dengan data kita (60–62%); belum diperluas ke 2026.
- **Fase 4, skenario.** Buat forecast kondisional untuk (a) MSCI Standalone (besaran guncangan dari event study; pembanding
  outflow: pasif US$5,6 mlr, F006; pasif + aktif US$4,3–13,1 mlr, F156),
  (b) kenaikan BI Rate +50 bp, (c) depresiasi rupiah, (d) karhutla berkepanjangan. Sertakan pita ketidakpastian.
  Status 2026-12-24: semua sudah dijalankan. (a) hanya memberi batas atas (arah rupiah tidak teridentifikasi) dan diulang dengan CAR keputusan MSCI nanti; (d) hotspot **tidak terdeteksi** di SVAR (daya uji rendah), jadi kalibrasi yang dipakai (F476–F480).
  Pita 90% di paper dan skenario = **Kilian** (keputusan pengguna 2026-12-24).
  (b) dan (c) dijalankan di keempat awal sampel `svar.START_DATES`, dan kepekaan itu dilaporkan di paper (keputusan pengguna 2026-12-23).
- **Fase 5, aplikasi.** Dashboard interaktif untuk IRF, skenario, dan indikator terkini dari ledger.
- **Fase 6, paper.** Draf Data, Methodology, Robustness (2026-12-23), dan Results §4.1 karhutla (2026-12-24) ada di `paper/`; bagian lain masih placeholder, dan skenario (a) ditahan sampai keputusan MSCI. Draf LaTeX: pendahuluan, metodologi (mengutip disertasi), data, hasil, skenario, dan kesimpulan.
  Pengguna adalah **penulis tunggal**. Ayah disebut di *acknowledgements* (atas permintaannya; ia tidak ikut meneliti),
  dan disertasinya dikutip sebagai rujukan. Paper **baru dikirim setelah keputusan final MSCI** (≤30 Jun 2027, F005)
  dan jendela event study [0,+20], jadi ±Agustus 2027. Venue: `research/kompetisi-venue.md`.

## Struktur direktori (target)
```
SVAR/
├── CLAUDE.md                 # file ini
├── PROGRESS.md               # log harian & tugas berikutnya
├── 38180_SOURCE01_3_A.pdf    # disertasi (rujukan, jangan diubah)
├── research/                 # tinjauan berita harian + fakta-ledger.md + kompetisi-venue.md
├── docs/                     # spesifikasi model, catatan metodologi
├── data/raw/ data/processed/
├── src/                      # kode Python (pipeline, model, skenario)
├── deploy/systemd/           # unit systemd pengguna (timer laut.markets + peringatan desktop)
├── tests/
├── output/                   # IRF, tabel, grafik per tanggal
├── app/                      # dashboard (Fase 5)
└── paper/                    # LaTeX (Fase 6): main.tex, sections/, tables/ (dibuat laut.naskah), refs.bib
```

## Perintah
```bash
PYTHONPATH=src .venv/bin/python -m laut.sources [nama_seri ...]   # unduh data mentah (semua jika kosong)
PYTHONPATH=src .venv/bin/python -m laut.build                     # bangun ch4_levels.csv (data terbaru, ekstensi) + ch4_levels_replikasi.csv (vintage beku data/vintage/2026-10, replikasi; jangan diperbarui)
PYTHONPATH=src .venv/bin/python -m laut.karhutla                  # analisis hotspot → output/YYYY-MM-DD/karhutla_*
PYTHONPATH=src .venv/bin/python -m laut.svar                      # SVAR Bab 4: replikasi vs Lampiran 4.1, IRF+bootstrap, suite identifikasi, dummy COMM, jembatan 2026 (de-tren × suku bunga), uji stabilitas (Chow/CUSUM), gap COVID, persamaan inflasi (sasaran BI vs level 2015Q4, QLR), premi risiko global (VIX/BAA di blok luar negeri), kanal energi (COMM dipecah minyak/non-BBM/batu bara), kanal premi Indonesia (spread SUN−UST 10 th), kanal premi ekuitas (`EQ_REL`, sampel s.d. 2026Q2), kanal fiskal (`FIS` = bunga/pendapatan, 2006Q1–2026Q3) → output/YYYY-MM-DD/svar_* (±9 menit; `laut.svar replikasi` / `ekstensi` = salah satu bagian, bisa paralel; `laut.svar premi` / `ekuitas` / `fiskal` = hanya satu kanal, ±1 menit; `laut.svar awal` = kepekaan awal sampel baseline, ±1 menit; `laut.svar lambda` = λ saham → rupiah dari event study MSCI dibawa ke SVAR, ±10 detik, tidak termasuk ekstensi)
PYTHONPATH=src .venv/bin/python -m laut.markets jisdor-history    # riwayat penuh JISDOR BI sejak 2013 (ekspor Excel) → bi_jisdor.csv
PYTHONPATH=src .venv/bin/python -m laut.sbn_benchmark             # yield SUN benchmark harian DJPPR 2007– (5/10/15/20 th; cek harga→yield; diperbarui mingguan) → sun_benchmark_harian.csv, sun10y_bulanan.csv
PYTHONPATH=src .venv/bin/python -m laut.equity                    # indeks saham bulanan Yahoo (IHSG, KOSPI, TAIEX, KLCI, Sensex; bulan berjalan tidak diarsip) + cek IHSG bulanan vs arsip harian → yahoo_1mo_<nama>.csv; lalu `laut.build` untuk EQ_REL (kanal premi ekuitas)
PYTHONPATH=src .venv/bin/python -m laut.fiskal                    # blok fiskal: APBN kuartalan 2002Q1–, utang, dekomposisi Δ utang/PDB, r − g (tanpa jaringan) → fiskal_kuartalan.csv + output/YYYY-MM-DD/fiskal_*; `laut.fiskal unduh` = SEKI/SSKI + cek transkripsi APBN KiTa terhadap PDF. Kuartal baru: `docs/data.md` "Blok fiskal"
PYTHONPATH=src .venv/bin/python -m laut.profil_utang              # data bagian B: profil jatuh tempo/refixing SBN per seri, indikator risiko resmi, proyeksi resmi, batas hukum (tanpa jaringan) → sbn_seri.csv, utang_refixing.csv, utang_jatuh_tempo.csv, sulni_pinjaman.csv; `laut.profil_utang unduh` = 42 dokumen (±580 MB, gitignored) + cek transkripsi
PYTHONPATH=src .venv/bin/python -m laut.dsa                       # stochastic DSA: fan chart 2026Q4–2031Q4 + kepekaan → output/YYYY-MM-DD/dsa_*; `laut.dsa uji` = uji mundur 2015Q4–2023Q4 (gagal, F452: fan chart hanya ilustrasi)
PYTHONPATH=src .venv/bin/python -m laut.skenario                  # Fase 4 (a) MSCI Standalone, (b) BI Rate +50 bp, (c) depresiasi 10%: akuntansi + SVAR empat awal sampel, pita Kilian → output/YYYY-MM-DD/skenario_* (±15 detik)
PYTHONPATH=src .venv/bin/python -m laut.skenario_karhutla         # Fase 4 (d): seri hotspot tersambung, daya uji, uji SVAR, kalibrasi fiskal → output/YYYY-MM-DD/karhutla_*; `daya` = hanya daya uji
PYTHONPATH=src .venv/bin/python -m laut.bab5                      # replikasi Bab 5 (IV, pers. 5.14–5.22; dua bacaan kredit; pembanding data digitasi Gbr 5.2) → output/YYYY-MM-DD/bab5_*
PYTHONPATH=src .venv/bin/python -m laut.svar pita                 # pita bootstrap Kilian 1998 vs bawaan, simulasi cakupan (±70 detik) → svar_pita_{kilian,cakupan}.csv
PYTHONPATH=src .venv/bin/python -m laut.naskah && (cd paper && latexmk -pdf main.tex)   # tabel paper dari berkas hasil, lalu PDF (gitignored)
PYTHONPATH=src .venv/bin/python -m laut.event                     # event study pengumuman MSCI (EIDO/IHSG + plasebo peer + SBN asing + rupiah JISDOR vs FX Asia H.10) → output/YYYY-MM-DD/event_msci*
PYTHONPATH=src .venv/bin/python -m pytest -q tests                # test
systemctl --user link $PWD/deploy/systemd/laut-markets{,-alert}.service && systemctl --user enable --now $PWD/deploy/systemd/laut-markets.timer   # pasang timer (setelah mengubah unit: systemctl --user daemon-reload)
systemctl --user list-timers laut-markets.timer                   # jadwal berikutnya
journalctl --user -u laut-markets.service -n 30 -o cat            # log run terjadwal
```
Kamus data & deviasi dari disertasi: `docs/data.md`. Spesifikasi model: `docs/spesifikasi-disertasi.md`.
Kerangka teori: `docs/kerangka-teori.md`. Target replikasi Bab 4 (Lampiran 4.1): `docs/target-replikasi/`.
Tinjauan metode & sumber pelacakan Fase 3: `docs/metode-fase3.md`.

## Konvensi teknis
- Python 3 dengan `pandas`, `numpy`, dan `matplotlib`. SVAR memakai kode sendiri di `laut.svar` (OLS per persamaan dengan
  restriksi nol); `statsmodels` hanya untuk uji diagnostik, filter HP, dan regresi HAC. Skrip harus deterministik (seed tetap).
- Tanggal ditulis dalam format ISO `YYYY-MM-DD`. Kuartal ditulis `2026Q3`.
- Jangan mengedit `data/raw/`. Semua transformasi dilakukan di kode.
- Bahasa: dokumen kerja dalam Bahasa Indonesia, paper dalam Bahasa Inggris (menyesuaikan disertasi) kecuali diminta lain.
