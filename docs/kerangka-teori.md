# Kerangka Teori

*Dibuat 2026-10-21 setelah membaca disertasi penuh. §1–4 merangkum teori di Zulfadin (2015); §5 memetakan saluran
krisis 2026 ke kerangka itu; §6 berisi catatan kritis. Spesifikasi teknis ada di `docs/spesifikasi-disertasi.md`.*

## 1. Posisi metodologis

- **Trade-off koherensi teori vs data** (Pagan 2003; Gbr 3.1): DSGE koheren secara teori tetapi lemah mencocokkan data.
  VAR sebaliknya. SVAR dan model *incomplete DSGE* (QPM, FPS) berada di tengah. Kedua model di disertasi masuk
  kategori **"Type I hybrid"**: struktur dari teori, estimasi tetap empiris.
- **Suite of models di bank sentral:** BoE (MM/BEQM), Fed (FRB/US, SIGMA), BoC (QPM→ToTEM), RBNZ (FPS→KITT). Di BI ada
  BISMA dan ARIMBI (DSGE/semi-struktural, QPM dengan kredibilitas tak sempurna) serta GPM IMF untuk proyeksi. SVAR
  melengkapi model-model ini, bukan menggantikannya.
- **Mengapa SVAR untuk Indonesia** (Afandi 2005, mengutip Boediono 1994): keputusan suku bunga di negara berkembang
  lebih tidak pasti (preferensi komite dipengaruhi politik) dan galat pengukurannya lebih besar. Model yang menelusuri
  transmisi shock acak cocok untuk kondisi seperti ini.
- **Sikap eklektik** (§4.5, §6.1): hasil SVAR sensitif terhadap identifikasi, sehingga keputusan kebijakan harus
  memadukan model, pengetahuan tentang ekonomi, fakta stilistik, dan penilaian. Prinsip ini juga dipakai proyek ini:
  setiap hasil utama harus diuji dengan beberapa identifikasi.

## 2. Model inti

### 2.1 New Keynesian tiga persamaan (Galí 2008; pers. 3.1–3.4)
- IS (Euler + kliring pasar): yₜ = Eₜyₜ₊₁ − θ(iₜ − Eₜπₜ₊₁).
- NKPC: πₜ = βEₜπₜ₊₁ + κ(yₜ − yᵖ) + shock. Mengikuti D&P, NKPC dibaca sebagai markup atas biaya marjinal, yaitu rata-rata
  tertimbang pertumbuhan upah dan harga impor.
- Aturan Taylor: iₜ = φ_π πₜ + φ_y ỹₜ + vₜ.

### 2.2 Ekonomi terbuka kecil (Dungey & Pagan 2000; pers. 4.1–4.5), dasar Bab 4

| Pers. | Bentuk | Dipetakan ke persamaan SVAR |
|-------|--------|----------------------------|
| (4.1) IS absorpsi | ξₜ = η₁ξₜ₋₁ + η₂Eₜξₜ₊₁ + η₃(rₜ − Eₜπₜ₊₁) | RGNESA (lag suku bunga, inflasi, kurs) |
| (4.2) biaya/Phillips | πₜ = η₄πₜ₋₁ + η₅Eₜπₜ₊₁ + η₆(yₜ − yₜⁿ) + η₇EₜΔζₜ₊₁ + η₈Δsₜ + u | CPIPI (TT sebagai proksi harga impor/ekspektasi; absorpsi sebagai proksi gap) |
| (4.3) aturan suku bunga | iₜ = η₉iₜ₋₁ + η₁₀(yₜ − yₜⁿ) + η₁₁πₜ + η₁₂ζₜ + u | IRATE (kurs hanya lewat lag) |
| (4.4) UIP riil | ζₜ = Eₜζₜ₊₁ + (iₜ − πₜ) − (i*ₜ − π*ₜ) + u | EXRATE (bergantung pada hampir semua variabel) |
| (4.5) identitas PDB | yₜ = a₁ξₜ + a₂xₜ − a₃mₜ | RGDPSA (absorpsi, ekspor, TT sebagai pengganti impor) |

ξ = log absorpsi, ζ = kurs riil, s = log TT, x/m = log ekspor/impor. Absorpsi dipisah dari PDB karena suku bunga dan
TT bisa berdampak berbeda pada sektor tradable (perlu valas) dan non-tradable (Catão & Pagan 2011).

### 2.3 Structured VAR (Catão & Pagan 2011; pers. 5.7–5.13), dasar Bab 5
- Pengembangan model praktis IMF (Berg, Karam & Laxton 2006) dalam empat hal: (1) kurs masuk aturan kebijakan;
  (2) dinamika stok–arus lewat utang; (3) premi risiko; (4) ekspektasi tidak dimodelkan rasional secara eksplisit,
  tetapi diproksikan dengan nilai fitted VAR(2).
- **Model gap:** semua variabel adalah deviasi dari ekuilibrium, sehingga hasilnya dibaca sebagai proses penyesuaian
  kembali ke ekuilibrium.
- **Premi risiko (5.12, 5.19)** adalah jembatan teoretis terpenting untuk 2026: ζₜ = z̃ₜ − Eₜz̃ₜ₊₁ − (r̂ₜ − r̂*ₜ).
  Estimasi disertasi: ζ naik bersama suku bunga domestik dan ULN/PDB, serta turun bersama suku bunga AS.
- **Dinamika utang (5.13):** Δd̂ₜ = d̄[(1−ψ̄)îₜ − (1+ī)π̂ₜ] + ωₙñₜ − ỹₜ + (ω_x − ω_m)z̃ₜ − ω_x t̂tₜ. Ini versi linear
  kondisi stok–arus ULN: bunga menaikkan rasio, inflasi dan pertumbuhan menurunkannya, kurs bekerja lewat struktur
  perdagangan.

## 3. Teori kelembagaan dan saluran khas Indonesia (Bab 2, §4.3.1, §5.2)

### 3.1 Inflasi tiga komponen
- **Inti:** inflasi impor (pass-through kurs dan harga komoditas), output gap, dan ekspektasi.
- **Volatile food:** harga pasar yang dipengaruhi komoditas global (CPO, jagung, gandum, kedelai), cuaca,
  infrastruktur, distribusi, dan permintaan musiman (Idulfitri).
- **Administered prices:** BBM, listrik, minyak goreng, yang ditetapkan pemerintah. Preseden 2005: BBM naik 29%
  (Maret) dan 126% (Oktober), sehingga inflasi kuartalan disetahunkan mencapai 39% dan BI menaikkan suku bunga.
- Implikasi (Sarwono 2008): **suku bunga saja tidak cukup**. Dua dari tiga komponen inflasi berada di luar kendali BI,
  sehingga diperlukan koordinasi moneter–fiskal–sektoral. Disertasi menemukan price puzzle dan bias inflasi yang
  konsisten dengan pandangan ini.

### 3.2 Kurs
- Pass-through ke IHK lebih besar di Indonesia dibanding negara Asia lain (Ito & Sato 2006). Kurs memengaruhi ketiga
  komponen inflasi: inti (impor + ekspektasi), volatile food, dan administered prices (depresiasi mendorong pemerintah
  menaikkan harga BBM).
- **Fear of floating** (Calvo & Reinhart 2002): meski rezimnya mengambang, BI melakukan intervensi; volatilitas
  suku bunga mencerminkan pass-through tinggi dan kredibilitas rendah.
- **Impossible trinity:** Indonesia memilih mobilitas modal dan kurs mengambang, sehingga stabilisasi kurs
  mengorbankan otonomi moneter.
- Kurs dalam aturan kebijakan: dikeluarkan menurut Taylor (2000), Batini & Nelson (2000), dan Goeltom (2008); dimasukkan
  menurut Aizenman dkk. (2008) dan **mandat stabilitas rupiah** (UU 23/1999 ps. 7; UU 3/2004). Bab 4 memasukkan kurs
  lewat lag; Bab 5 lewat z̃ₜ₋₁.

### 3.3 Kredibilitas dan gradualisme
- ARIMBI dengan kredibilitas tak sempurna (Harmanta dkk. 2010): BI menurunkan target secara bertahap agar output
  tidak berayun besar. Inflasi Indonesia persisten (Wimanda dkk. 2011: backward 0,72 vs forward 0,22). BI berkomitmen
  pada ITF, termasuk saat turbulensi (Siregar & Go 2010).
- Bukti di disertasi: iₜ₋₁ = 0,98 (Bab 4) dan îₜ₋₁ = 0,31 dengan Eπ 0,36 (Bab 5). Price puzzle dapat muncul ketika
  respons bank sentral terhadap inflasi lemah (Castelnuovo & Surico 2005) atau ketika output gap diukur keliru
  (Giordani 2004).

### 3.4 Kelembagaan BI (Tabel 2.1)

| Periode | Rezim | Instrumen |
|---------|-------|-----------|
| 1970–pertengahan 1997 | Penargetan kurs tetap | Regulasi langsung kredit dan bunga, pagu, intervensi valas |
| 08/1997–12/1999 | Penargetan base money | Suku bunga, pagu bunga dijamin/PUAB |
| 01/2000–06/2005 | Independensi tujuan; base money; ITF implisit | OMO dengan SBI 1 dan 3 bulan |
| 07/2005– | ITF formal; target ditetapkan pemerintah | BI rate (target rata-rata SBI 1 bulan); peralihan ke PUAB overnight; SBN sebagai fine tuning |

UU 1968 (BI bagian dari pemerintah, tujuan ganda) → UU 23/1999 (independen tujuan dan instrumen; tujuan tunggal
stabilitas rupiah) → UU 3/2004 (hanya independen instrumen; target inflasi ditetapkan pemerintah setelah koordinasi
dengan BI). Masalah base money sebagai sasaran operasional (Grenville 2000; Sarwono 2008): permintaan uang tidak stabil,
hanya ±8% M0 dapat dikendalikan langsung, sinyal kebijakan kabur, dan bunga menjadi volatil sehingga arus modal ikut
volatil.

### 3.5 Credit channel (Bernanke & Gertler 1995)
- **Balance sheet:** kenaikan bunga melemahkan neraca dan agunan perusahaan, sehingga premi pembiayaan eksternal naik.
- **Bank lending:** kontraksi moneter mengurangi penawaran kredit. Perusahaan kecil paling terdampak (Gertler & Gilchrist
  1993). Untuk Indonesia, saluran ini bekerja lewat bank swasta kecil; bank BUMN besar punya akses dana luar negeri
  (Agung 1998).
- Diagram transmisi BI (Afandi 2005, Gbr 5.1): GWM/lelang SBI/PUAB → cadangan bank → base money → uang beredar dan suku
  bunga pasar → kredit, suku bunga riil, harga aset, kurs → investasi, konsumsi, NX, neraca → output gap → inflasi
  (+ harga impor).

### 3.6 Kelebihan likuiditas dan *decoupling*
- Asal-usulnya: rekapitalisasi perbankan selesai Oktober 2000 (biaya >Rp430 T ≈ 30% PDB 2000) ditambah defisit
  anggaran. Proksinya adalah SBI yang dipegang bank (meningkat sejak September 2005). M0 naik tetapi pengganda M2/M0
  turun.
- Teori (Saxegaard 2006): kelebihan likuiditas melemahkan transmisi. Ekspansi tidak tersalur ke kredit, sedangkan
  kontraksi tidak ditanggapi bank ketika permintaan sedang naik. Pengembangan pasar SBN sejak 2004 memperbesar peran
  pembiayaan pemerintah terhadap likuiditas bank.
- Disertasi tidak memasukkan variabel kelebihan likuiditas secara eksplisit; rasio kredit/PDB menjadi proksi
  sebagian (catatan kaki 5 Bab 2).

### 3.7 Ekonomi terbuka kecil
- Shock global masuk lewat saluran perdagangan dan keuangan. Sektor tradable memerlukan bahan baku, barang modal, dan
  pendanaan impor, sehingga pertumbuhan Indonesia lebih *import-led* (Thangavelu & Rajaguru 2004).
- Komoditas (batu bara, CPO, karet, kopi, kakao) menentukan TT, ekspor, dan penerimaan negara (WB 2010). Minyak
  bekerja lewat inflasi, subsidi, dan investasi (studi BI 2005: kenaikan harga BBM 10% → investasi −0,14%).
- Asumsi teknis: **block exogeneity**. Variabel domestik tidak memengaruhi variabel luar negeri, termasuk lewat lag.

## 4. Proposisi empiris disertasi yang dapat diuji ulang dengan data hingga 2026

| # | Proposisi (sampel 2000–2011) | Bukti di disertasi | Uji ulang di proyek |
|---|------------------------------|--------------------|---------------------|
| P1 | Fluktuasi PDB didominasi shock eksternal | Korelasi HD: PDB dunia 0,735; ekspor 0,584; komoditas 0,313 | HD sampel diperpanjang, dengan WRGDP versi rupiah vs volume (§6) |
| P2 | Kebijakan moneter saja tidak cukup untuk stabilisasi | Price puzzle; efek bunga ke PDB kecil | IRF shock BI Rate pada sampel 2000–2026 dan sub-sampel pasca-2016 |
| P3 | BI gradual dan berbias inflasi | iₜ₋₁ 0,98; Eπ 0,36 dan t lebih besar daripada output gap | Stabilitas aturan kebijakan (break 2016, 2020, 2026) |
| P4 | Pass-through kurs tinggi | CPIPI←EXRATEₜ₋₁ −0,28; TT −0,48 | Respons inflasi terhadap depresiasi 2026 |
| P5 | Credit channel lemah karena kelebihan likuiditas | Kredit←î negatif; output gap←kredit negatif; korelasi bunga kredit turun 0,87→0,62 | Variabel kelebihan likuiditas eksplisit (saran penguji) |
| P6 | Premi risiko naik bersama ULN/PDB dan bunga domestik | Pers. 5.19: d̂ 0,28; î 1,84 | Validasi ζ terhadap CDS/EMBI/spread SBN−UST; tambahkan utang pemerintah |
| P7 | Inflasi sangat forward-looking (Bab 5) atau persisten (Bab 4) | 1,22 vs ρ inflasi | Bandingkan dengan survei ekspektasi BI |
| P8 | IRF sensitif terhadap identifikasi | Tiga identifikasi alternatif menghasilkan IRF berbeda | Laporkan selalu ≥2 identifikasi |

## 5. Pemetaan saluran krisis 2026 ke kerangka disertasi

Fakta dan angka 2026 hanya boleh dikutip lewat ID ledger (`research/fakta-ledger.md`). Bagian ini mengatur
**hipotesis**, bukan kesimpulan.

1. **Pasar saham dan arus portofolio: mengembalikan variabel harga aset.** D&P (2000) memakai 11 variabel termasuk
   harga aset. Disertasi mengeluarkannya dengan alasan khusus periode 2000–2011 (§4.3.1). Ekstensi 2026 berarti
   **menguji ulang tiap alasan dengan data terbaru** (porsi aset bank, jumlah investor pasar modal, kepemilikan asing
   SBN, F029), lalu memulihkan variabel ke-11 jika alasannya sudah tidak berlaku. Ini lebih kuat secara teori daripada
   menambah variabel ad hoc.
2. **Reklasifikasi MSCI sebagai shock premi risiko.** Dalam (5.12), keputusan berbasis tata kelola pasar yang tidak
   dijelaskan d̂, î, atau î* muncul sebagai inovasi ζₜ. Saluran yang diprediksi: ζ↑ → depresiasi riil → inflasi naik
   lewat pass-through (P4) → BI Rate naik lewat aturan kebijakan (5.18) → absorpsi turun (5.15), sementara kredit
   melemah (5.14). Event study harian (`metode-fase3.md` #1) memberi ukuran shock tersebut.
3. **Fiskal: saran riset #3 dan #4 disertasi.** Generalisasikan (5.13) dari ULN ke utang pemerintah:
   Δdₜ ≈ (rₜ − gₜ)/(1+gₜ)·dₜ₋₁ − pbₜ + efek valuasi kurs atas porsi valas. Beban bunga/penerimaan menjadi indikator
   ruang fiskal. Karena d̂ sudah masuk (5.19), utang dapat memengaruhi premi risiko. Interaksi moneter–fiskal
   (saran #4) dicatat sebagai agenda; mikrofondasinya di luar cakupan.
4. **Administered prices dan subsidi** menghubungkan fiskal ke inflasi (§3.1). Untuk sampel yang diperpanjang,
   setiap kenaikan harga BBM besar adalah kandidat dummy di persamaan CPIPI, mengikuti preseden DUMCPIPI 2005Q4.
   Tanggal dan besarnya harus diverifikasi dan dicatat di ledger dulu.
5. **Karhutla** diperlakukan sebagai shock penawaran negatif: masuk Phillips sebagai cost-push (volatile food,
   kesehatan, transportasi) dan menurunkan output sektor primer. Belum ada saluran di model disertasi, sehingga perlu
   variabel eksogen (hotspot) atau skenario terkalibrasi (`metode-fase3.md` #7).
6. **Kelebihan likuiditas versi baru.** Padanan modern dari SBI-yang-dipegang-bank adalah instrumen operasi moneter
   BI saat ini dan **SBN yang dipegang bank**. Data harian SBN per kelompok investor (DJPPR) sudah diarsip
   (`data/processed/sbn_kepemilikan_harian.csv`, kelompok `bank`), sehingga saran penguji dapat diwujudkan. Instrumen BI
   yang berlaku saat ini perlu dicatat di ledger.
7. **Shock suku bunga AS.** Saluran FEDFUNDS (Bab 4) dan î* di (5.19) tetap berlaku. Kenaikan Fed 17/9/2026 sudah
   terverifikasi (F034). Tanda koefisien î* di (5.19) negatif, sehingga hasil re-estimasi perlu
   dibaca hati-hati.

## 6. Catatan kritis terhadap kerangka disertasi

Disampaikan sebagai bahan perbaikan model, bukan penilaian atas disertasi.

1. **PDB dunia dalam rupiah melanggar block exogeneity.** Jika WRGDPSA dikonversi dengan kurs berjalan (bukti di
   `spesifikasi-disertasi.md`: SD 7,48, sedangkan komposit volume 2,0 dan komposit + kurs 7,26), variabel itu memuat
   rupiah, yang endogen terhadap shock domestik. Akibatnya (a) asumsi "PDB dunia hanya bergantung pada lag sendiri"
   tidak berlaku; (b) EXRATE←WRGDP (t −6,73) sebagian bersifat mekanis; (c) proposisi P1 bisa terlalu kuat. Fase 2:
   estimasi kedua varian dan laporkan selisihnya.
   **Hasil 2026-10-23:** varian rupiah mereproduksi Lampiran 4.1 jauh lebih baik (91% vs 71% koefisien dalam 2 SE),
   jadi disertasi memang memakai PDB dunia dalam rupiah. Di varian itu, "shock PDB dunia" menekan REER −4,6% dan
   menaikkan inflasi +1,1 pp (q1), sedangkan di varian volume tandanya terbalik. Artinya shock yang ditafsirkan
   sebagai permintaan eksternal pada dasarnya **shock depresiasi rupiah**, dan P1 belum teruji dengan PDB dunia yang
   bersih (rincian: `spesifikasi-disertasi.md`, "Hasil replikasi Fase 2").
   **P1 diuji ulang (2026-10-23 malam):** dengan PDB dunia volume, sampel 2000–2026Q2, dan de-tren non-linear
   (patah/Hamilton/HP), pangsa kovarians HD shock eksternal untuk PDB 0,38–0,56 dan korelasi PDB←PDB dunia 0,48–0,61.
   Shock eksternal penting, tetapi P1 dalam bentuk "didominasi" tidak bertahan. Angka 0,97 di bawah tren linear adalah
   artefak perlambatan tren (`metode-fase3.md`, "Jembatan diselesaikan").
2. **Ringkasan HD berbasis korelasi** tidak mengukur pangsa. Gunakan pangsa kontribusi kumulatif atau dekomposisi
   varians galat prakiraan.
3. **Derajat bebas sempit:** persamaan EXRATE memiliki 27 parameter dari 44 observasi (17 df). Ekstensi ke 2026
   (±100 observasi) membantu, tetapi menambah risiko patahan struktural (2016 BI-7DRR, 2020 pandemi, 2026).
4. **Output gap:** price puzzle dan respons output gap yang "tidak sesuai harapan" konsisten dengan output gap yang
   diukur keliru (Giordani 2004). Disertasi sendiri menyarankan uji sensitivitas (saran #1).
5. **Ekspektasi** di Bab 5 adalah proyeksi VAR, bukan ekspektasi rasional model atau data survei. Koefisien 1,22
   (>1) pada ekspektasi inflasi menunjukkan perlunya validasi dengan survei ekspektasi.
