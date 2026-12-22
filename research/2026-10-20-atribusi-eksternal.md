# Atribusi Eksternal oleh Pejabat: Bahan Motivasi Paper
*Dibuat 2026-10-20 | Sumber: ~35 | Keyakinan: tinggi untuk kutipan (sumber primer/≥2 media); sedang untuk uji peer (hitungan kasar, bukan identifikasi)*

Dipicu oleh status WhatsApp pengguna (20/10) yang bersumber dari wawancara Bloomberg TV Haslinda Amin–Suahasil Nazara dan
doorstop K. Shanmugam (Mothership/MHA). Tujuan: mengumpulkan pernyataan publik sejenis, yaitu pejabat yang mengalihkan
penyebab krisis domestik ke faktor luar (ekonomi global, Fed, geopolitik, perusahaan/negara asing, alam), lalu menguji
secara kasar apakah data mendukung atribusi itu. Hasilnya dipakai sebagai **motivasi** paper, dengan nada netral (CLAUDE.md).

## Ringkasan
1. Polanya **berulang dan terdokumentasi**. Untuk karhutla: 2010 (pejabat anonim, "oksigen"), 2013 (Agung Laksono, "seperti
   anak kecil"), 2015 (JK, "11 bulan udara bersih"; perusahaan/teknologi asing), 2019 (Siti Nurbaya, "tidak semua asap dari
   Indonesia"), 2026 (Syahganda, "betul-betul alam" + "oksigen"). Untuk ekonomi: 2013, 2015, 2018 (Jokowi, "faktor eksternal"),
   2025–26 (Prabowo, "kekuatan asing"), 2026 (Suahasil, Fed + geopolitik).
2. **Uji peer 2026 memisahkan dua cerita.** Saham: anjloknya IHSG sebagian besar **idiosinkratik**. EIDO −44% (USD) YTD
   vs EEM +16%. Dua hari pengumuman MSCI (28/1 dan 16/10) menyumbang ~40% penurunan log YTD, dan pada kedua hari itu bursa
   Asia lain naik. Rupiah: depresiasi YTD −6,9% **sejalan dengan peer importir minyak** (PHP −6,6%, THB −6,3%, INR −5,4%).
   Jadi atribusi eksternal **cukup didukung untuk rupiah, tidak untuk IHSG**.
3. **Fakta yang mendukung pejabat:** Fed memang menaikkan suku bunga 17/9/2026 (FRED). Pekan 12–15/10 juga ada guncangan
   global nyata (AI/chip + CPI AS) yang memukul Korea lebih keras daripada Indonesia.
4. **Fakta yang melemahkan pejabat:** ~26% dari penurunan IHSG YTD terjadi **sebelum** kenaikan Fed (Fed menahan suku bunga
   Des 2025–Sep 2026). Alasan MSCI sepenuhnya domestik (opasitas kepemilikan, dugaan perdagangan terkoordinasi, penegakan lemah).
   Untuk karhutla, semua 10 perusahaan yang disasar NEA adalah badan hukum Indonesia, dan dalam daftar Kemenhut perusahaan
   asing hanya minoritas.
5. Pertanyaan riset yang muncul langsung bisa dijawab dengan model disertasi: **berapa porsi guncangan 2026 yang berasal dari
   blok eksternal (PDB dunia, harga komoditas, FFR) dibanding guncangan domestik?** Ini dijawab lewat historical decomposition
   SVAR Bab 4, ditambah event study MSCI (`docs/metode-fase3.md`).

## 1. Pernyataan Oktober 2026 (pemicu)

| Tgl | Pejabat | Pernyataan (ringkas/kutipan) | Atribusi ke | Sumber | Catatan |
|-----|---------|------------------------------|-------------|--------|---------|
| 18/9 | Menkeu Suahasil Nazara | Ekonomi RI "stay resilien" di tengah konflik Timur Tengah & kenaikan Fed; outflow saham Rp70,7 T, "kuncinya adalah kredibilitas pasar saham" | global (+ mengakui faktor domestik pasar saham) | [Investortrust](https://investortrust.id/macro/116878/kemenkeu-proyeksikan-ekonomi-global-wait-and-see-geopolitik-dan-suku-bunga-tinggi-jadi-tantangan); [detik](https://finance.detik.com/berita-ekonomi-bisnis/d-8668117/global-gonjang-ganjing-suahasil-klaim-ekonomi-ri-masih-tangguh) | penyeimbang: ia mengakui sisi domestik saham |
| 1/10 | Suahasil | Suku bunga AS + tensi Selat Hormuz menekan APBN; "Gejolak global itu kita gak bisa mengelak. Gak bisa ngeles." | global | [Bisnis](https://ekonomi.bisnis.com/read/20261001/10/2008857/suahasil-ungkap-dampak-suku-bunga-tinggi-as-dan-tensi-selat-hormuz-ke-apbn) | |
| 2/10 (Jum) | Suahasil, *Insight with Haslinda Amin*, Bloomberg TV | "Economy remains in order", sambil menyebut kenaikan suku bunga AS dan ketegangan geopolitik sebagai penekan rupiah. Spread SBN–UST 10 th "very healthy" (220–225 bp). "I'm comfortable that Bank Indonesia is doing what they can." | Fed, geopolitik | [Bloomberg (LinkedIn)](https://www.linkedin.com/posts/bloomberg-news_indonesias-new-finance-minister-suahasil-activity-7511711024476188673-Q1zL); [Haslinda Amin (LinkedIn)](https://www.linkedin.com/posts/haslinda-amin-0a29892b_first-exclusive-new-indonesia-finance-activity-7511975004134191104-nLf3); [Daybreak Asia 5/10](https://share.snipd.com/episode/e80f2e85-bfcc-462f-848f-fc9267d357ae) | Wawancara media asing pertama sejak dilantik (Sep 2026; menkeu ke-3 dalam 2 tahun, menggantikan Purbaya). Kutipan versi pengguna ("The global economy is not in order. The US is increasing the fed…") **tidak ditemukan verbatim** dalam transkrip yang dapat diakses. Artikel Bloomberg timeout. |
| 8/10 | Suahasil | "tiba-tiba Amerika dengan Iran main perang, tiba-tiba bencana alam, tiba-tiba volatilitas harga komoditas" | global, alam | [Bloomberg Technoz](https://www.bloombergtechnoz.com/detail-news/123990/suahasil-apbn-harus-fleksibel-hadapi-gejolak-global) | |
| 10/10 | Syahganda Nainggolan, Kepala Badan Komunikasi Pemerintah (Bakom) | "ini adalah di luar *beyond human error*, ini betul-betul alam" … "Kita bukan hanya mengirim asap, tapi kalau asapnya enggak ada, kita mengirim oksigen. Oksigen Singapura dan Malaysia itu kan datang dari hutan-hutan kita." | **alam** | [Kompas](https://nasional.kompas.com/read/2026/10/10/16222141/malaysia-singapura-dikepung-asap-karhutla-bakom-di-luar-human-error-ini); [Warta Ekonomi](https://wartaekonomi.co.id/read640053/kepala-bakom-minta-malaysia-singapura-maklum-soal-asap-karhutla); [NST](https://www.nst.com.my/news/nation/2026/10/1553658/indonesian-official-roasted-over-oxygen-response-haze); [SCMP](https://www.scmp.com/week-asia/health-environment/article/3370587/smokescreen-politics-malaysians-mock-indonesian-officials-we-send-oxygen-haze-defence) | Bertentangan dengan BNPB 2019 (99% titik api disengaja) dan dengan penegakan hukum pemerintah sendiri (baris di bawah) |
| 19/10 | K. Shanmugam (SM & Coord. Minister for National Security, Singapura) | "disappointing that an Indonesian official had recently said that Singapore's oxygen 'comes from [their] forests'"; "not simply an act of nature, but a problem driven by companies pursuing profits"; "entirely preventable". Memuji langkah Prabowo ("quite unprecedented"). | (bantahan) perusahaan | [Transkrip MHA](https://www.mha.gov.sg/media-room/newsroom/transcript-of-media-doorstop-by-mr-k-shanmugam-senior-minister-coordinating-minister-for-national-security-and-minister-for-home-affairs-on-the-haze-situation/); [Mothership](https://mothership.sg/2026/10/singapore-govt-haze-companies-act/); [CNA](https://www.channelnewsasia.com/singapore/singapore-haze-firms-companies-laws-shanmugam-6470856) | Sumber primer |
| 19/10 | Kapolri Suyudi Ario Seto | 98 kasus korporasi; "There is foreign involvement." Ditanya soal negara tetangga: "Yes, there are neighbouring countries." Belum menyebut nama. | asing (negara tetangga) | [Straits Times](https://www.straitstimes.com/asia/se-asia/indonesia-probes-98-cases-involving-firms-linked-to-fires-discusses-assistance-with-singapore); [Malay Mail](https://www.malaymail.com/news/world/2026/10/20/indonesia-hunts-foreign-links-in-98-corporate-fire-cases-as-haze-chokes-region/239792) | **Paling dekat** dengan klaim yang pengguna "sempat dengar". Kalimat "bukan salah pemerintah" tidak ditemukan. |
| 19/10 | Mendagri Tito Karnavian | Langkah Singapura "nggak masalah" asal sesuai hukum; "kalau memang ada korporasi tertentu yang terlibat, pemerintah Indonesia tidak akan segan-segan menindak tegas" | netral | [detik](https://news.detik.com/berita/d-8713923/pemerintah-ri-respons-singapura-kirim-peringatan-ke-7-perusahaan-terkait-karhutla); [Liputan6](https://www.liputan6.com/news/read/8316439/tito-soal-singapura-usut-perusahaan-terkait-karhutla-kita-enggak-masalah) | penyeimbang |
| 20/10 | Syahganda (Bakom) | Status bencana nasional masih dikaji; "Selama pemerintah masih mampu menyelesaikan sendiri pemerintah belum berharap keterlibatan negara lain" | — | [BBC Indonesia](https://www.bbc.com/indonesia/articles/crvg6q7wgw5jo) (mengutip Kompas) | Tidak konsisten dengan Prabowo yang sudah menerima bantuan Malaysia/Singapura ([Straits Times](https://www.straitstimes.com/singapore/singapore-appreciates-efforts-by-prabowo-and-administration-to-solve-haze-issue-shanmugam)) |

**Inkonsistensi internal pemerintah (Okt 2026), berguna untuk paper:** dalam rentang 10 hari, satu lembaga menyebut karhutla
"betul-betul alam" (Bakom, 10/10), sementara lembaga lain memperlakukannya sebagai tindak pidana korporasi: Kemenhut menjatuhkan
sanksi administratif ke 32 perusahaan (12.926,74 ha) dan memproses pidana 125 subjek hukum
([Gakkum](https://gakkum.kehutanan.go.id/siaran-pers/detail/kementerian-kehutanan-kenakan-sanksi-administratif-terhadap-32-perusahaan-terkait-karhutla-proses-pidana-berjalan-terhadap-125-subjek-hukum)),
sedangkan Polri menetapkan 223 tersangka perorangan dan 9 korporasi ([Kompas](https://www.kompas.com/tren/read/2026/10/15/210000365/223-orang-dan-9-perusahaan-jadi-tersangka-karhutla-tersebar-di-12-polda)).

## 2. Preseden historis, karhutla

| Thn | Pejabat | Pernyataan | Sumber |
|-----|---------|-----------|--------|
| 2010 | pejabat Indonesia (tidak disebut namanya) | Singapura & Malaysia diminta berhenti mengeluh dan "be grateful for the oxygen from Indonesian forests" | [Simon Tay & Cheong, Malay Mail 2015](https://www.malaymail.com/news/what-you-think/2015/03/11/tackling-haze-look-beyond-words-to-action-taken-simon-tay-and-cheong-poh-kw/856875) (S, satu sumber) |
| 2013 | Menko Kesra Agung Laksono | "Singapore shouldn't be like children, in such a tizzy"; Jero Wacik: jangan "tell stories to the world". SBY kemudian minta maaf. | [Straits Times](https://www.straitstimes.com/asia/se-asia/indonesias-vice-president-jusuf-kalla-criticises-neighbours-for-grumbling-about-haze) |
| Mar 2015 | Wapres Jusuf Kalla | "For 11 months, they enjoyed nice air from Indonesia and they never thanked us…"; menyebut permintaan, teknologi, dan perusahaan asing sebagai penyebab kerusakan hutan | [Jakarta Globe](https://jakartaglobe.id/news/vp-kalla-slams-neighboring-countries-over-haze-complaints); [FMT](https://www.freemalaysiatoday.com/category/nation/2015/03/04/jusuf-kalla-picks-on-ingratitude-of-msia-and-spore); [Coconuts](https://coconuts.co/jakarta/news/vp-jusuf-kalla-haze-complaints-11-months-they-enjoyed-nice-air-indonesia-and-they-never/) |
| Sep 2015 | Jusuf Kalla (New York) | "So why should we apologise?"; perusahaan dari negara tetangga membayar warga untuk tebas-bakar; orang asing yang "mengajari" perusakan hutan 1960–70-an | [CNA/TODAY](https://www.channelnewsasia.com/singapore/indonesia-should-not-have-apologise-haze-says-vp-kalla-again-5814251) |
| Sep 2019 | Menteri LHK Siti Nurbaya Bakar | "Not all smog is from Indonesia"; menuduh Malaysia kurang transparan; menyegel lahan 4 anak usaha grup Malaysia (Sime Darby, IOI, TDM, KLK). Menteri Malaysia Yeo Bee Yin: "should not be in denial" (data ASMC: 474 titik di Kalimantan + 387 di Sumatra vs 7 di Malaysia). BNPB: 99% titik api disengaja. | [Guardian](https://www.theguardian.com/world/2019/sep/12/indonesia-forest-fires-spark-blame-game-as-smoke-closes-hundreds-of-malaysia-schools); [Reuters](https://www.reuters.com/article/us-southeastasia-haze/indonesia-says-some-forest-fires-started-on-malaysian-controlled-land-idUSKCN1VY0IC/); [AP](https://apnews.com/general-news-8fb64259770548fc92a3d74794f2487b); [Malaysiakini](https://www.malaysiakini.com/news/491802) |

Ada dua pola yang berulang: (a) **membingkai ulang** (oksigen, rasa terima kasih) alih-alih membahas penyebab; (b) **menunjuk
modal asing**. Pola (b) punya dasar faktual parsial (lihat §5), sedangkan pola (a) tidak.

## 3. Preseden historis, ekonomi

| Thn | Pejabat | Pernyataan | Faktor domestik yang diabaikan/diakui | Sumber |
|-----|---------|-----------|----------------------------------------|--------|
| 1997–98 | — | Krisis Asia: Basri menyimpulkan krisis 1998 "**homegrown but not home alone**" (NPL perbankan, utang jangka pendek) | perbankan | [Basri, IMF 2018, bab 2](https://www.elibrary.imf.org/display/book/9781484337141/ch002.xml) |
| 2013 | Juru bicara presiden (Kabinet SBY) | Dua faktor: "internal factors related to the current account deficit and external factors… the Fed's pending decision" | **diakui** (CAD) | [Republika](https://en.republika.co.id/berita/mx6czz/indonesia-prepares-itself-for-us-tapering) |
| Feb 2015 | Presiden Jokowi | "External factors responsible for rupiah's depreciation" | Basri: pasar menilai 2015 lebih berisiko karena kredibilitas fiskal (target pajak tak realistis) | [Antara](https://en.antaranews.com/news/97763/external-factors-responsible-for-rupiahs-depreciation-president); Basri (2018) |
| Sep 2018 | Presiden Jokowi | "These are external factors related to the increase in US interest rates, … US and China trade war and crisis in Turkey and Argentina" | **diakui sebagian** (minta CAD diselesaikan dalam setahun) | [Republika](https://en.republika.co.id/berita/pekm55414/rupiah-weakens-due-to-external-factors-jokowi) |
| 2025–26 | Presiden Prabowo | "kekuatan asing yang tidak suka Indonesia kuat" (2/6/2025); kelompok pendemo "dikendalikan oleh kekuatan asing… saya punya bukti" (2/2/2026). Bukti tidak pernah dipublikasikan. | — | [BBC Indonesia](https://www.bbc.com/indonesia/articles/cn0exy2zyl7o); [Kompas TV](https://www.kompas.tv/nasional/647975/prabowo-mengaku-punya-bukti-kekuatan-asing-kendalikan-demo-di-indonesia); [East Asia Forum](https://eastasiaforum.org/2026/04/21/prabowos-war-on-foreign-stooges/) |
| Jan–Feb 2026 | Prabowo (rapat tertutup, via Bloomberg) | Saat crash Januari, mempertanyakan apakah taipan lokal atau "foreigners were trying to mess with him". Beberapa menteri menjawab tidak, dan menunjuk pejabat OJK/BEI yang gagal menjawab kekhawatiran MSCI. Ketua OJK & Dirut BEI mundur. | **ditunjuk oleh menteri sendiri** | [Bloomberg via Yahoo](https://sg.finance.yahoo.com/news/prabowo-fury-market-rout-shows-151840475.html) (S, sumber anonim) |
| 2026 | OJK | Menyoroti faktor eksternal sebagai penyebab utama tekanan IHSG | dikritik EmitenNews (konsistensi kebijakan, tata kelola emiten) | [EmitenNews](https://www.emitennews.com/news/ihsg-tertekan-ojk-salahkan-eksternal-benarkah-sesederhana-itu) (tanggal tidak tercantum) |

**Opini publik:** survei (Hanan & Kenawas, Mei 2026) menemukan 47,4% responden **tidak setuju** dengan tuduhan campur tangan
asing ala Prabowo, 39,5% setuju; persetujuan berkorelasi kuat dengan approval presiden
([Indonesia at Melbourne](https://indonesiaatmelbourne.unimelb.edu.au/prabowos-foreign-stooge-myth-are-indonesians-buying-it/)).
Metodologi survei belum diperiksa (S).

## 4. Uji kasar: apakah data 2026 mendukung atribusi eksternal?

Skrip: `output/2026-10-20/perbandingan_peer.py`, `output/2026-10-20/hari_peristiwa.py` (Yahoo Finance; CSV di folder yang sama).
ETF negara AS dipakai karena Yahoo hanya memberi 1 hari untuk `^SET.BK` dan `PSEI.PS`.

**4a. Saham, ETF negara (USD, %)**

| | YTD 2026 | Sejak hike Fed 16/9 | Pekan MSCI 9–16/10 |
|---|---:|---:|---:|
| **Indonesia (EIDO)** | **−44,2** | **−17,3** | **−16,4** |
| Korea (EWY) | +59,8 | −11,5 | −15,1 |
| Taiwan (EWT) | +69,3 | −0,8 | −7,0 |
| India (INDA) | −11,4 | +0,9 | +3,5 |
| Filipina (EPHE) | −7,1 | −1,4 | +0,5 |
| Turki (TUR) | −5,1 | −9,7 | −4,9 |
| Afsel (EZA) | −4,5 | −2,7 | +2,3 |
| Malaysia (EWM) | −2,9 | −3,2 | −0,6 |
| Meksiko (EWW) | +10,0 | +4,6 | +4,2 |
| Thailand (THD) | +19,1 | 0,0 | +0,3 |
| Brasil (EWZ) | +35,1 | +14,5 | −3,9 |
| MSCI EM (EEM) | +16,1 | −3,4 | −5,9 |

**4b. Return harian di sekitar pengumuman MSCI (15/10 20:40 GMT = 16/10 03:40 WIB, sebelum bursa Jakarta buka), %, mata uang lokal**

| | 12/10 | 13/10 | 14/10 | 15/10 | **16/10** | 19/10 | 20/10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| IHSG | −2,59 | −0,17 | +0,29 | −1,33 | **−11,57** | −3,64 | +5,65 |
| KOSPI | −3,65 | −5,46 | −0,44 | −7,57 | **+2,05** | +1,76 | −3,73 |
| TAIEX | −0,02 | −1,95 | +0,59 | −3,41 | **+0,30** | −0,61 | −1,13 |
| KLCI | +0,59 | +0,33 | +0,27 | −0,25 | **−0,98** | −0,75 | +0,24 |
| Nifty | −0,70 | +1,60 | −0,44 | +1,66 | **+0,65** | −1,11 | — |

Pekan itu berisi **dua guncangan terpisah**:
- **12–15/10, guncangan global.** Penyebabnya keraguan profitabilitas AI, pasokan DRAM China (CXMT), dan CPI AS September
  +0,6% m/m. KOSPI turun ~16% kumulatif (pekan terburuk sejak Okt 2008), sedangkan IHSG hanya ~−3,8%
  ([Reuters via BusinessLine](https://www.thehindubusinessline.com/markets/south-korean-shares-set-for-biggest-weekly-fall-since-2008-on-ai-worries/article71590977.ece);
  [JoongAng](https://www.koreajoongangdaily.com/business/kospinbspplunges-over-7-as-ai-doubts-us-rate-fears-hit-seoul-1/12922059)).
- **16/10, guncangan khusus Indonesia (MSCI).** IHSG −11,6% sementara KOSPI dan TAIEX naik. Ini mendekati "eksperimen alami":
  guncangan global sedang berbalik, dan Indonesia justru jatuh.

**4c. Akuntansi hari terburuk IHSG 2026.** Return log YTD = −49,3 (= −39,0%). Sepuluh hari terburuk berjumlah −53,6 log-%, jadi
hari-hari lain secara neto positif. Dua hari terburuk adalah dua pengumuman MSCI: **16/10 (−12,3)** dan **28/1 (−7,6; KOSPI +1,7)**.
Keduanya berjumlah −19,9 log-%, atau ≈40% dari total YTD. Sebagian hari buruk lain (Mar, Jun) memang bertepatan dengan guncangan
global (KOSPI −12% pada 4/3; EEM −6,5% pada 5/6). *Catatan: EEM diperdagangkan pada jam AS, jadi tanggalnya tidak sejajar dengan
bursa Asia.*

**4d. Fed.** FRED `DFEDTARU/DFEDTARL`: 3,50–3,75% sejak 11/12/2025, lalu **naik ke 3,75–4,00% efektif 17/9/2026**. IHSG
31/12/2025 → 16/9/2026: **−25,6%**, saat Fed menahan suku bunga. Setelah hike: −18,0%. Catatan yang adil: ekspektasi hawkish
(cut yang sudah dihargai hilang, yield UST tertinggi >20 tahun) sudah berjalan sebelum hike, jadi kanal ekspektasi Fed tidak
nol sebelum 17/9.

**4e. Kurs (% perubahan nilai mata uang lokal vs USD)**

| | YTD 2026 | Sejak hike Fed | Pekan MSCI |
|---|---:|---:|---:|
| **IDR** | **−6,88** | −1,55 | −1,18 |
| PHP | −6,58 | −0,46 | −0,09 |
| THB | −6,32 | −0,83 | +0,41 |
| INR | −5,42 | +1,14 | +2,43 |
| TWD | −4,19 | −2,56 | −1,24 |
| MYR | −0,89 | −0,97 | +0,21 |
| KRW | +8,45 | +2,84 | +0,15 |
| BRL | +9,27 | +2,62 | −1,55 |
| TRY | −13,35 | −1,85 | −0,41 |

Rupiah melemah setara dengan importir minyak Asia lain (Brent >US$100). Mata uang eksportir komoditas/teknologi (KRW, BRL) menguat.
Untuk **rupiah**, cerita "Fed + geopolitik + minyak" dari Suahasil **konsisten dengan data lintas negara**. Untuk **IHSG**, tidak.
Pembedaan ini justru membuat motivasi paper lebih kuat: atribusi yang tidak dibedakan per pasar menyesatkan.

**Batas uji ini:** hanya perbandingan deskriptif. Tidak ada kontrol eksposur sektor (IHSG berat di komoditas/bank, KOSPI di chip),
beta EM, atau guncangan bersamaan. Identifikasi yang benar dikerjakan di Fase 2–3 (SVAR + event study).

## 5. Kontra-narasi & nuansa (agar adil)
- **Suahasil juga mengakui faktor domestik:** "kuncinya adalah kredibilitas pasar saham" (18/9), dan menolak buyback harian
  Purbaya karena kondisi tidak memerlukannya. Ia tidak sepenuhnya melempar kesalahan ke luar.
- **Pasar mengakui adanya komponen idiosinkratik:** "the Iran war did not help, but I think is a bit more idiosyncratic to
  Indonesia… related to policy communication" (Omar Slim, PineBridge, Bloomberg TV, ~10 Jun 2026,
  [YouTube](https://www.youtube.com/watch?v=uxyIPsM9jEg)).
- **Sudut "modal asing" di karhutla punya dasar parsial.** Kemenhut (25/9) mencantumkan 19 perusahaan milik asing (7 terkait SG,
  6 terkait MY, 1 HK) di antara 55 pemegang konsesi yang diproses
  ([The Edge Malaysia](https://theedgemalaysia.com/article/indonesia-flags-fires-concessions-six-malaysian-planters), S).
  WALHI menemukan 9 korporasi dengan titik panas tertinggi punya induk/pemegang saham di luar negeri
  ([Media Indonesia](https://mediaindonesia.com/humaniora/944380/walhi-sebut-korporasi-asing-terkait-karhutla-di-sumatra-dan-kalimantan)),
  dan menilai "unfair for neighboring countries to claim only victimhood while companies linked to their economies profit"
  ([WALHI](https://www.walhi.or.id/transboundary-haze-is-an-ecological-crisis-coalition-urges-transnational-corporate-responsibility-and-recognition-of-ecocide)).
- **Tetapi mayoritas pelaku adalah domestik, dan semuanya beroperasi dengan izin Indonesia.** Kesepuluh penerima notice NEA adalah
  PT Indonesia ([AP](https://apnews.com/article/singapore-indonesian-companies-haze-preventive-notices-fires-490015d018d9c53619aa9e2ccdb61811)).
  Tiga di antaranya pemasok APP/Sinar Mas, dan sebagian besar terafiliasi konglomerat Indonesia
  ([Suara](https://www.suara.com/news/2026/10/20/120011/ditegur-singapura-milik-siapa-7-perusahaan-indonesia-yang-diduga-biang-kerok-karhutla)).
  Kepemilikan asing menimbulkan masalah **yurisdiksi penegakan** (WALHI), bukan memindahkan tanggung jawab regulator. Ini
  sejalan dengan poin 3 dan 4 di status pengguna.

## 6. Literatur untuk kerangka motivasi
Terverifikasi di sesi ini:
- Kayser, M. A. & Peress, M. (2012). Benchmarking across Borders: Electoral Accountability and the Necessity of Comparison.
  *APSR* 106(3), 661–684. doi:10.1017/S0003055412000275. Pemilih (lewat media yang "pre-benchmark") menghukum petahana atas
  komponen **domestik** pertumbuhan, bukan komponen internasional. **Ini kerangka langsung untuk uji peer §4 dan insentif
  pejabat menonjolkan komponen global.**
- Ahmed, S., Coulibaly, B. & Zlate, A. (2017). International financial spillovers to emerging market economies: How important
  are economic fundamentals? *JIMF* 76, 133–152. EM dengan fundamental lebih baik lebih sedikit terpukul saat taper tantrum.
  Investor makin membedakan antar-EM sejak GFC.
- Basri, M. C. (2018). Twenty Years after the Asian Financial Crisis. Dalam *Realizing Indonesia's Economic Potential*, IMF, bab 2.
  Krisis 1998 "homegrown but not home alone". Kerentanan Indonesia bersumber dari pembiayaan portofolio atas CAD dan defisit fiskal.

Belum dicek bibliografinya (dari pengetahuan; verifikasi sebelum dikutip):
- Weaver, R. K. (1986). The Politics of Blame Avoidance. *Journal of Public Policy* 6(4).
- Hood, C. (2011). *The Blame Game*. Princeton UP.
- Duch, R. & Stevenson, R. (2008). *The Economic Vote*. Cambridge UP (dikutip Kayser & Peress).
- Hellwig, T. (2001). Interdependence, Government Constraints, and Economic Voting. *Journal of Politics* (dikutip Kayser & Peress).
- Fratzscher, M. (2012). Capital flows, push versus pull factors and the global financial crisis. *JIE* 88(2).
- Eichengreen, B. & Gupta, P. (2015). Tapering talk. *Emerging Markets Review* 25.
- Rey, H. (2013). Dilemma not Trilemma. Jackson Hole Symposium.

Indonesia, retorika "antek asing": Lebang (2026, EAF), Nuraniyah (2026, IAM), Hanan & Kenawas (2026, IAM), Mahaswari via BBC
Indonesia (2026), yang menyebut ini secara eksplisit sebagai "blame shifting".

## 7. Implikasi untuk paper

**Pertanyaan yang dimotivasi:** pejabat secara konsisten mengatribusikan tekanan pasar kepada guncangan eksternal. Klaim itu
dapat diuji karena model disertasi (Bab 4) memisahkan blok eksternal yang eksogen (PDB dunia, harga komoditas IMF, FFR) dari
blok domestik. Historical decomposition dan FEVD untuk 2026, ditambah event study MSCI, mengukur porsi masing-masing.

**Draf paragraf motivasi (EN, netral; angka dengan ID ledger):**
> Indonesian officials have repeatedly attributed episodes of domestic market and environmental stress to external causes,
> including US monetary policy, geopolitical tension, foreign-owned firms, and natural conditions, in 2013, 2015, 2018, 2019
> and again in 2026 (F039–F042; precedents in §2–3 of this note). Such attributions are testable. Cross-country comparison offers a first pass: in 2026 the
> rupiah's depreciation was in line with other oil-importing Asian currencies, consistent with a common external shock, whereas
> the equity market's decline was largely idiosyncratic. Indonesia's country ETF fell 44% in US-dollar terms while the MSCI EM
> benchmark rose 16%, and the two days on which MSCI announced Indonesia-specific governance concerns account for roughly
> 40% of the year's log decline in the composite index, on days when regional peers rose (F036–F038). Following the logic of
> cross-national benchmarking (Kayser & Peress, 2012), this paper uses the structural VAR of Zulfadin (2015), in which
> world output, commodity prices and the Fed funds rate form an exogenous external block, to decompose Indonesia's 2026
> macro-financial stress into external and domestic components.

**Jangan masuk paper:** bahasa opini status WA ("tolol", "joke of a government"); klaim "pejabat bilang bukan salah mereka tapi
perusahaan asing" (tidak ditemukan verbatim); kutipan Suahasil versi pengguna (tidak verbatim); hitungan §4 sebagai bukti kausal.

## 8. Cek fakta status WA pengguna (20/10)
| Slide | Klaim | Status | Catatan |
|---|---|---|---|
| 1 | "menkeu sendiri mengatakan bahwa ekonomi memang gak baik baik saja" | **Perlu koreksi** | Ringkasan Bloomberg: Suahasil bilang ekonomi **Indonesia** "remains in order". Yang "not in order" adalah ekonomi **global**. Wawancara 2/10, sebelum pengumuman MSCI 16/10, jadi memang "berita lama". |
| 2 | Kutipan "The global economy is not in order. The US is increasing the fed…" | ? | Substansinya cocok dengan ringkasan Bloomberg, tapi tidak ditemukan verbatim. Fed memang naik 17/9 (FRED). |
| 3 | Indonesia masuk Board of Peace inisiasi Trump | V | Piagam ditandatangani Prabowo 22/1/2026, Davos ([Setkab](https://setkab.go.id/en/president-prabowo-signs-board-of-peace-charter-affirms-indonesias-active-role-in-safeguarding-implementation-of-two-state-solution/); [White House](https://www.whitehouse.gov/releases/2026/01/president-trump-ratifies-board-of-peace-in-historic-ceremony-opening-path-to-hope-and-dignity-for-gazans/)). "Tolol" = opini. |
| 4 | Faktor eksternal bukan penyebab utama krisis | Sebagian V | Benar untuk saham (§4a–c). Untuk rupiah, faktor eksternal dominan (§4e). |
| 5 | IHSG 20/10 5.278,89 (+5,65%) | V | `laut.markets` (Yahoo) sama persis. |
| 6 | 5 tuntutan BEM UI | V | Cocok dengan versi Republika/Liputan6. Versi Komite Sadar (Kompas) sedikit berbeda: + banjir, "kepercayaan pasar", kebebasan berpendapat. |
| 8 | Pejabat: "Oksigen Singapur diberikan oleh hutan Indonesia" | V | Syahganda Nainggolan, 10/10. Didahului JK 2015 dan pejabat anonim 2010. |
| 10 | Pejabat: karhutla bukan salah mereka, tapi perusahaan asing | ? | Paling dekat: Kapolri 19/10 ("ada keterlibatan asing… negara tetangga"). Kalimat "bukan salah kami" tidak ditemukan. JK 2015 pernah berkata serupa. |
| 11 | Perusahaan asing beroperasi di bawah hukum/izin RI; masalah sistemik | V (dengan data) | 10/10 penerima notice NEA adalah PT Indonesia. Di daftar Kemenhut, perusahaan asing minoritas (19 dari 55). |

## Metodologi
Pencarian: ~20 kueri Exa (ID/EN) ditambah pembacaan penuh transkrip MHA. Data: Yahoo Finance (13 ETF, 5 indeks, 10 kurs), FRED.
Sub-pertanyaan: (1) isi wawancara Suahasil; (2) pernyataan "oksigen" & respons Shanmugam; (3) klaim "perusahaan asing";
(4) preseden karhutla 2010–2019; (5) preseden ekonomi 1997–2026; (6) uji peer; (7) literatur.
**Celah:** artikel Bloomberg 2/10 tidak terbaca (timeout), sehingga kutipan verbatim belum ada. Pernyataan resmi Indonesia 1997–98
tentang "spekulan" belum ditemukan, karena yang terkenal adalah Mahathir (Malaysia). Metodologi survei Hanan & Kenawas belum diperiksa.
