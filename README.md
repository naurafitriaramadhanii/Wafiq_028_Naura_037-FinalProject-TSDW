# Pengolahan Data dan Analisis Eksploratif Spotify Genre

**Proyek Akhir — Teknik Sampling dan Data Wrangling**  
**Program Studi Sarjana Sains Data, Institut Teknologi Sepuluh Nopember (ITS)**

Proyek ini menyusun alur kerja pengolahan data (*data wrangling*) yang dapat dijalankan ulang menggunakan dataset Spotify Genre. Tahapan yang dikerjakan meliputi pemahaman data, pemeriksaan kualitas data, pembersihan dan transformasi, integrasi data, validasi otomatis, analisis sensitivitas, serta analisis data eksploratif (EDA). Implementasi utama tersedia dalam notebook Jupyter.

> **Catatan ruang lingkup:** Dokumentasi ini disusun berdasarkan notebook yang diberikan. Notebook memuat pengerjaan Task A sampai Task E. Informasi yang belum dapat dipastikan dari notebook—seperti tautan Kaggle yang telah dipublikasikan, identitas resmi seluruh anggota, dan rincian kontribusi masing-masing anggota—tidak dibuat-buat dan perlu dilengkapi oleh kelompok.

## 1. Tujuan Proyek

Tujuan dari proyek ini adalah:

1. Memahami struktur dataset Spotify, unit observasi, identitas data, serta karakteristik setiap variabel.
2. Mengidentifikasi dan mendokumentasikan permasalahan kualitas data, seperti nilai hilang, data berulang, nilai tidak valid, pencilan, tipe data, dan ketidaksesuaian struktur.
3. Menerapkan prosedur pembersihan dan transformasi data berdasarkan hasil pemeriksaan kualitas data.
4. Membentuk tabel analisis pada tingkat lagu dengan mengintegrasikan dua tabel turunan.
5. Menilai pengaruh beberapa pilihan prapemrosesan terhadap hasil ringkasan statistik.
6. Menerapkan pemeriksaan validasi otomatis dan menguji agar alur kerja dapat dijalankan kembali dari data mentah.
7. Mengeksplorasi hubungan antara popularitas lagu, karakteristik audio, genre playlist, dan durasi lagu.

## 2. Deskripsi Dataset

### Sumber data

Proyek ini menggunakan **Spotify Genre Data** (`spotify_songs.csv`), yang dipilih dari daftar dataset untuk proyek akhir. Berdasarkan keterangan dalam notebook, data tersebut berasal dari proyek **TidyTuesday edisi Januari 2020**, yang mengumpulkan informasi melalui Spotify API.

- Nama berkas data mentah: `spotify_songs.csv`
- Jumlah berkas sumber: 1
- Jumlah observasi: **32.833 baris**
- Jumlah variabel: **23 kolom**
- Jumlah lagu unik berdasarkan `track_id`: **28.356**
- Jumlah playlist unik berdasarkan `playlist_id`: **471**
- Jumlah album unik berdasarkan `track_album_id`: **22.545**

Data mentah dipertahankan tanpa perubahan. Seluruh proses pembersihan dan transformasi dilakukan pada salinan data di dalam program, sedangkan hasil pengolahan disimpan secara terpisah.

### Unit observasi

Satu baris merepresentasikan **kemunculan satu lagu pada satu playlist dengan satu subgenre playlist tertentu**. Dengan demikian, `track_id` saja tidak dapat digunakan sebagai identitas unik untuk setiap baris. Kombinasi `track_id`, `playlist_id`, dan `playlist_subgenre` digunakan sebagai kunci pada tingkat baris.

Satu lagu dapat muncul di beberapa playlist. Oleh karena itu, apabila setiap baris langsung dihitung sebagai satu lagu, lagu yang muncul berulang kali akan memperoleh bobot lebih besar dalam analisis. Untuk menghindari hal tersebut, analisis utama juga menggunakan dataset terpisah yang berisi **satu baris untuk setiap lagu unik**.

### Variabel utama

Dataset memuat identitas lagu, informasi album, informasi playlist, skor popularitas, tanggal rilis, dan karakteristik audio. Beberapa variabel penting dijelaskan berikut ini.

| Variabel | Deskripsi |
|---|---|
| `track_id` | Identitas unik lagu pada Spotify |
| `track_name` | Judul lagu |
| `track_artist` | Nama artis |
| `track_popularity` | Skor popularitas Spotify (0–100) |
| `track_album_release_date` | Tanggal rilis album, awalnya tersimpan sebagai teks |
| `playlist_id` | Identitas playlist |
| `playlist_genre` | Genre playlist |
| `playlist_subgenre` | Subgenre playlist |
| `danceability` | Skor tingkat kecocokan lagu untuk berdansa |
| `energy` | Skor intensitas dan aktivitas lagu |
| `loudness` | Tingkat kekerasan suara rata-rata dalam dB |
| `speechiness` | Skor keberadaan unsur ujaran dalam audio |
| `acousticness` | Skor karakteristik akustik |
| `instrumentalness` | Skor kemungkinan lagu bersifat instrumental |
| `liveness` | Skor kemungkinan audio direkam secara langsung |
| `valence` | Skor suasana positif atau ceria pada lagu |
| `tempo` | Tempo lagu dalam BPM |
| `duration_ms` | Durasi lagu dalam milidetik |

Notebook membentuk kamus data yang lebih lengkap untuk seluruh 23 variabel dan menyimpannya sebagai `output/data_dictionary.csv`.

## 3. Pertanyaan Analisis

Analisis eksploratif dalam proyek ini diarahkan untuk menjawab tiga pertanyaan berikut.

1. **Karakteristik audio:** Karakteristik audio apa yang memiliki hubungan paling kuat dengan popularitas lagu?
2. **Genre playlist:** Genre playlist apa yang memiliki rata-rata popularitas tertinggi dan terendah?
3. **Durasi lagu:** Apakah lagu dengan durasi lebih panjang cenderung memiliki popularitas yang lebih rendah?

Analisis yang dilakukan bersifat deskriptif dan eksploratif. Proyek ini tidak bertujuan membuktikan hubungan sebab-akibat maupun membangun model pembelajaran mesin prediktif.

## 4. Metodologi

Alur pengerjaan mengikuti tahapan berikut.

### Task A — Pengumpulan dan Pemahaman Data

Berkas CSV dibaca dan diperiksa untuk mengetahui ukuran dataset, tipe variabel, identitas data, serta hubungan antarentitas. Notebook menjelaskan unit observasi dan memeriksa keunikan kandidat kunci data. Selain itu, dibuat kamus data, tiga pertanyaan analisis, dan diagram alur pengolahan data.

### Task B — Pemeriksaan Kualitas Data

Pemeriksaan dilakukan terhadap tujuh aspek kualitas data berikut.

- **Nilai hilang:** terdapat lima baris yang memiliki nilai hilang pada `track_name`, `track_artist`, dan `track_album_name`. Nilai-nilai tersebut muncul secara bersamaan dan tidak ditemukan baris lain yang dapat digunakan untuk memulihkan identitas lagu secara meyakinkan.
- **Data duplikat dan kemunculan berulang:** tidak ditemukan baris yang sepenuhnya identik. Kemunculan `track_id` yang berulang merupakan kondisi yang wajar karena satu lagu dapat masuk ke beberapa playlist. Pasangan lagu dan playlist yang berulang juga dapat memiliki subgenre playlist berbeda. Dugaan penerbitan ulang dengan ID lagu berbeda tetap dipertahankan karena nilai popularitasnya dapat berbeda.
- **Nilai tidak valid:** terdapat satu baris dengan `tempo = 0`. Baris tersebut merupakan skit atau sisipan audio berdurasi empat detik sehingga tempo tidak dapat diukur secara bermakna. Enam baris memiliki nilai loudness sedikit di atas 0 dB. Nilai tersebut ditinjau sebagai pengamatan tidak biasa dan tidak langsung dianggap sebagai kesalahan.
- **Konsistensi kategori:** enam label genre dan 24 label subgenre telah memiliki format yang konsisten pada data mentah.
- **Tipe data dan format tanggal:** `track_album_release_date` masih tersimpan sebagai teks dan memuat tanggal lengkap, format tahun-bulan, serta tahun saja. Variabel `key` dan `mode` berupa kode angka yang merepresentasikan kategori.
- **Pencilan:** metode IQR diterapkan pada `duration_ms`, `tempo`, dan `loudness`. Durasi yang tidak biasa ditinjau lebih lanjut dan dipertahankan apabila merepresentasikan intro, interlude, skit, atau versi lagu berdurasi panjang yang masih valid.
- **Nilai popularitas:** terdapat 2.703 baris (8,2%) dengan skor popularitas nol. Makna nilai nol tidak dapat dipastikan hanya dari dataset, sehingga pengamatan tersebut tetap dipertahankan dalam analisis utama.

Temuan dan keputusan penanganan dicatat dalam `output/quality_issue_log.csv`.

### Task C — Pembersihan dan Transformasi Data

#### Perbandingan strategi penanganan nilai hilang

Lima baris yang kehilangan informasi identitas lagu dihapus karena nilai teks yang hilang tidak dapat diperkirakan secara andal. Untuk membandingkan metode imputasi numerik tanpa mengubah dataset asli, notebook melakukan eksperimen nilai hilang terkontrol dengan tahapan berikut.

1. Membuat salinan dataset.
2. Mengosongkan secara acak 10% nilai pada variabel `danceability`.
3. Membandingkan imputasi menggunakan rata-rata, median, dan median berdasarkan subgenre.
4. Mengevaluasi hasil imputasi menggunakan *mean absolute error* (MAE) dan simpangan baku.

Eksperimen menggunakan nilai acak tetap (*random seed*) sebesar `42` agar hasil dapat direproduksi. Imputasi median berdasarkan subgenre menghasilkan MAE terendah, yaitu **0,1004**, dibandingkan **0,1157** untuk imputasi rata-rata dan **0,1152** untuk imputasi median keseluruhan. Eksperimen ini hanya digunakan untuk membandingkan metode imputasi numerik, bukan untuk mengisi lima nilai teks identitas lagu yang hilang.

#### Keputusan pembersihan dan standardisasi

Fungsi pembersihan yang digunakan dalam notebook menerapkan prosedur berikut.

- Menghapus lima baris dengan informasi identitas lagu yang hilang.
- Menghapus satu baris dengan `tempo = 0`.
- Menghapus spasi di awal dan akhir pada kolom teks terpilih.
- Menyeragamkan penulisan genre dan subgenre menjadi huruf kecil serta menghilangkan spasi yang tidak diperlukan.
- Mengubah `track_album_release_date` menjadi tipe data tanggal (*datetime*).
- Mengubah kode numerik pada variabel `mode` menjadi label `minor` dan `mayor`.
- Mempertahankan kemunculan lagu pada beberapa playlist, pasangan lagu–playlist dengan subgenre berbeda, serta dugaan penerbitan ulang; data tersebut tidak dihapus sebagai duplikat yang keliru.

Setelah pembersihan, jumlah baris berubah dari **32.833 menjadi 32.827**. Enam baris yang dihapus terdiri atas lima baris dengan identitas lagu yang hilang dan satu baris dengan tempo nol.

#### Pembentukan fitur dan transformasi

Notebook membentuk beberapa variabel turunan berikut.

- `duration_min`: durasi lagu dalam satuan menit.
- `release_year`: tahun yang diambil dari tanggal rilis.
- `release_decade`: dekade rilis yang diturunkan dari tahun rilis.
- `kelompok_durasi`: kelompok durasi lagu, yaitu `< 3 menit`, `3-4 menit`, `4-5 menit`, dan `> 5 menit`.

Pengelompokan dan agregasi juga digunakan untuk membentuk ringkasan pada tingkat lagu dan genre.

#### Integrasi data

Karena dataset sumber hanya terdiri atas satu tabel, dua tabel turunan yang saling berkaitan dibentuk.

- **Tabel informasi lagu:** berisi satu baris untuk setiap `track_id`, yang memuat metadata lagu, popularitas, dan karakteristik audio.
- **Tabel informasi playlist:** berisi satu baris untuk setiap `track_id`, yang memuat jumlah playlist, jumlah genre, dan genre playlist yang paling sering muncul (`genre_utama`).

Kedua tabel digabungkan menggunakan `track_id` dengan validasi penggabungan satu-ke-satu. Hasil integrasi berupa dataset tingkat lagu yang berisi **28.351 lagu unik dan 24 kolom**, serta tidak memiliki nilai hilang berdasarkan pemeriksaan setelah penggabungan.

Jika suatu lagu memiliki beberapa genre utama dengan frekuensi yang sama, operasi `mode()` dalam notebook memilih genre pertama berdasarkan urutan alfabet. Pilihan ini merupakan keputusan metodologis dan dicatat sebagai salah satu keterbatasan analisis.

#### Analisis sensitivitas

Dua keputusan prapemrosesan dibandingkan.

1. Menghitung observasi berdasarkan setiap baris playlist dibandingkan dengan menghitung setiap lagu unik satu kali.
2. Mempertahankan lagu dengan popularitas nol dibandingkan dengan mengeluarkannya dari analisis.

Hasil perbandingan menunjukkan bahwa penghitungan berdasarkan baris playlist menghasilkan rata-rata popularitas sekitar 2–4 poin lebih tinggi. Hal ini terjadi karena lagu yang muncul di beberapa playlist dihitung berulang kali. Penghapusan lagu dengan popularitas nol juga mengubah genre yang berada di posisi teratas dari pop menjadi latin, serta memperlemah korelasi Spearman antara durasi dan popularitas dari **−0,121 menjadi −0,083**.

Untuk analisis utama, proyek menggunakan satu baris per lagu unik dan tetap mempertahankan nilai popularitas nol karena notebook tidak membuktikan bahwa nilai tersebut merupakan data yang tidak valid.

### Task D — Validasi Data dan Reproduksibilitas

Notebook menerapkan **11 pemeriksaan validasi otomatis**. Setiap pemeriksaan menghasilkan status `PASS` atau `FAIL` agar hasilnya mudah ditafsirkan. Pemeriksaan mencakup keberadaan kolom wajib, tipe tanggal, rentang popularitas dan karakteristik audio, tempo dan durasi positif, kelengkapan identitas lagu, keunikan kunci baris, keunikan identitas pada tingkat lagu, konsistensi fitur durasi, kewajaran tahun rilis, serta jumlah baris hasil integrasi.

Hasil yang tercatat adalah **11 pemeriksaan berstatus PASS**.

Notebook juga membandingkan indikator kualitas data sebelum dan sesudah prapemrosesan.

| Indikator | Sebelum | Sesudah |
|---|---:|---:|
| Kelengkapan (% sel tidak kosong) | 99,998% | 100,000% |
| Keunikan (% baris unik berdasarkan kunci yang ditentukan) | 100,000% | 100,000% |
| Validitas (% baris yang memenuhi aturan rentang yang diperiksa) | 99,997% | 100,000% |
| Konsistensi genre | 100,000% | 100,000% |
| Tanggal rilis tersimpan sebagai datetime | 0,000% | 100,000% |

Alur kerja menggunakan alamat berkas relatif untuk membaca `spotify_songs.csv`, mempertahankan berkas mentah, menyimpan hasil pengolahan di folder `output/`, dan menetapkan *random seed* untuk eksperimen nilai hilang terkontrol. Notebook juga menjalankan ulang proses pengolahan dan memeriksa apakah tabel tingkat lagu yang dihasilkan sama dengan hasil sebelumnya.

### Task E — Analisis Data Eksploratif

Seluruh analisis utama dilakukan menggunakan dataset tingkat lagu (`df_songs`), sehingga setiap lagu hanya dihitung satu kali. Korelasi Spearman digunakan untuk menganalisis hubungan karena beberapa karakteristik audio memiliki distribusi yang menceng.

Notebook memuat empat visualisasi dan dua tabel ringkasan untuk mendukung interpretasi hasil.

## 5. Temuan Utama

### Temuan 1 — Karakteristik audio memiliki hubungan yang lemah dengan popularitas

Seluruh karakteristik audio yang diperiksa memiliki korelasi Spearman yang lemah terhadap popularitas lagu. Nilai korelasi absolut terbesar ditemukan pada `instrumentalness` (**r = −0,166**), diikuti `acousticness` (**r = 0,124**) dan `energy` (**r = −0,110**). Hasil ini menunjukkan bahwa tidak ada satu karakteristik audio yang memiliki hubungan kuat dengan popularitas pada dataset ini.

### Temuan 2 — Pop dan latin memiliki posisi teratas yang berdekatan, sedangkan EDM terendah

Genre pop memiliki rata-rata popularitas **43,7** dan median **47**, sedangkan latin memiliki rata-rata **43,5** dengan median yang sama, yaitu **47**. Selisih keduanya sangat kecil sehingga urutannya dapat berubah ketika keputusan prapemrosesan diubah. Genre EDM memiliki median popularitas terendah (**35**) dan rata-rata popularitas terendah (**32,7**) pada analisis utama. EDM tetap menjadi genre dengan posisi terendah pada skenario sensitivitas yang dilaporkan dalam notebook.

### Temuan 3 — Lagu berdurasi lebih panjang cenderung memiliki popularitas lebih rendah, tetapi hubungannya lemah

Rata-rata popularitas menurun pada setiap kelompok durasi: **42,2** untuk lagu berdurasi kurang dari tiga menit, **41,1** untuk lagu berdurasi tiga sampai empat menit, **36,9** untuk lagu berdurasi empat sampai lima menit, dan **31,2** untuk lagu berdurasi lebih dari lima menit. Korelasi Spearman antara durasi dan popularitas sebesar **−0,121**, yang menunjukkan hubungan negatif yang lemah, bukan hubungan yang kuat.

### Pengaruh prapemrosesan terhadap interpretasi

Analisis sensitivitas memperlihatkan pentingnya menentukan unit analisis secara tepat. Penghitungan berulang berdasarkan baris playlist meningkatkan rata-rata popularitas. Selain itu, penghapusan lagu dengan popularitas nol mengubah genre yang menempati posisi pertama antara pop dan latin. Oleh karena itu, interpretasi yang lebih hati-hati adalah bahwa **pop dan latin memiliki posisi popularitas rata-rata yang relatif berdekatan**, bukan menyatakan secara mutlak bahwa salah satunya merupakan genre paling populer.

## 6. Keterbatasan Analisis

Hasil analisis perlu dipahami dengan mempertimbangkan beberapa keterbatasan berikut.

- Skor popularitas merupakan gambaran pada saat dataset dikumpulkan. Notebook menyebutkan tanggal rilis data terakhir pada 29 Januari 2020, sehingga skor tersebut belum tentu mencerminkan popularitas Spotify saat ini.
- Label genre menggambarkan genre playlist, bukan selalu genre intrinsik dari setiap lagu.
- Sebanyak 1.686 lagu muncul pada lebih dari satu genre. Penentuan satu genre utama berdasarkan label yang paling sering muncul menyederhanakan struktur tersebut.
- Makna skor popularitas nol belum dapat dipastikan berdasarkan informasi yang tersedia pada dataset.
- Penerbitan ulang dengan `track_id` berbeda dipertahankan sebagai catatan terpisah. Notebook mengidentifikasi 1.036 kasus potensial berdasarkan kesamaan judul, artis, dan durasi.
- Dataset mencakup 471 playlist dan enam genre, sehingga hasilnya tidak dapat langsung digeneralisasi untuk seluruh lagu di Spotify.
- Korelasi hanya menunjukkan hubungan antarvariabel dan tidak membuktikan hubungan sebab-akibat.

## 7. Berkas Hasil Proyek

Notebook menghasilkan beberapa berkas pada folder `output/`.

| Berkas | Keterangan |
|---|---|
| `data_dictionary.csv` | Deskripsi dan nilai yang diharapkan untuk variabel dataset |
| `workflow_diagram.png` | Diagram alur pengolahan data |
| `quality_issue_log.csv` | Dokumentasi temuan masalah kualitas data dan keputusan penanganannya |
| `spotify_clean_rows.csv` | Dataset tingkat baris playlist setelah dibersihkan |
| `spotify_songs_level.csv` | Dataset hasil integrasi dengan satu baris untuk setiap lagu unik |
| `validation_results.csv` | Hasil pemeriksaan validasi otomatis |
| `perbandingan_kualitas.csv` | Perbandingan indikator kualitas data sebelum dan sesudah prapemrosesan |

Implementasi utama terdapat dalam notebook Jupyter. Berkas-berkas di atas dihasilkan ketika notebook dijalankan. Keberadaan setiap berkas pada repository yang dipublikasikan tetap perlu diperiksa sebelum pengumpulan.

## 8. Petunjuk Menjalankan Notebook

### Kebutuhan perangkat lunak

Notebook menggunakan tiga pustaka Python utama:

- Python
- pandas
- NumPy
- Matplotlib
- Jupyter Notebook atau JupyterLab untuk menjalankan notebook

Versi pustaka yang tercatat dalam lingkungan notebook adalah sebagai berikut.

| Pustaka | Versi yang tercatat |
|---|---:|
| pandas | 2.2.3 |
| NumPy | 2.4.6 |
| Matplotlib | 3.10.0 |

### Langkah menjalankan

1. Salin atau unduh repository proyek.
2. Letakkan berkas data asli `spotify_songs.csv` pada **folder yang sama dengan notebook**, sesuai alamat berkas relatif yang digunakan (`DATA_PATH = "spotify_songs.csv"`).
3. Pasang pustaka yang diperlukan melalui perintah berikut.

   ```bash
   pip install pandas==2.2.3 numpy==2.4.6 matplotlib==3.10.0
   ```

4. Jalankan Jupyter Notebook atau JupyterLab, kemudian buka notebook proyek.
5. Jalankan seluruh sel secara berurutan dari awal hingga akhir (*Run All*).
6. Periksa folder `output/` untuk memastikan berkas hasil pengolahan telah terbentuk.

Berkas CSV asli tidak boleh diubah. Dataset hasil pembersihan dan laporan disimpan oleh notebook ke dalam folder `output/`.

## 9. Publikasi Proyek

- **Repository GitHub:** https://github.com/naurafitriaramadhanii/Wafiq_028_Naura_037-FinalProject-TSDW
- **Notebook Kaggle:** `TODO: Tambahkan tautan publik Kaggle Notebook setelah dipublikasikan.`

Tautan Kaggle belum dicantumkan karena belum tersedia pada notebook maupun informasi proyek yang diberikan. Ganti penanda tersebut dengan tautan publik yang sebenarnya sebelum pengumpulan akhir.

## 10. Anggota Kelompok dan Kontribusi

Nama repository menunjukkan identitas `028` dan `037`. Namun, nama lengkap, NIM resmi, serta rincian kontribusi masing-masing anggota perlu dikonfirmasi oleh kelompok.

| Anggota | NIM | Kontribusi |
|---|---|---|
| Wafiq | 028 — konfirmasi NIM lengkap | Lengkapi dengan pekerjaan yang benar-benar dilakukan dan bukti commit GitHub |
| Naura Fitri Aramadhani | 037 — konfirmasi NIM lengkap | Lengkapi dengan pekerjaan yang benar-benar dilakukan dan bukti commit GitHub |

Pernyataan kontribusi harus menggambarkan pekerjaan substantif yang benar-benar dilakukan oleh setiap anggota. Rincian tersebut perlu disesuaikan dengan riwayat commit GitHub dan pemahaman masing-masing anggota terhadap keseluruhan alur kerja. Jumlah commit saja tidak cukup untuk menggambarkan kontribusi seseorang.

## 11. Penggunaan Kecerdasan Buatan

Kecerdasan buatan digunakan sebagai alat bantu dalam penyusunan dan penataan dokumentasi README ini. Metode, hasil numerik, dan temuan khusus proyek yang dijelaskan di dalamnya disesuaikan dengan isi notebook yang diberikan. Anggota kelompok tetap bertanggung jawab untuk meninjau dokumentasi, memeriksa repository dan publikasi Kaggle, serta memahami seluruh kode dan keputusan metodologis yang digunakan.

Penggunaan alat bantu kecerdasan buatan pada notebook atau bagian proyek lainnya juga perlu diungkapkan oleh anggota kelompok sesuai ketentuan mata kuliah.

## 12. Kesimpulan

Proyek ini menerapkan alur kerja pengolahan data secara menyeluruh pada dataset Spotify Genre, mulai dari pemeriksaan data mentah dan penilaian kualitas data hingga pembersihan, transformasi, integrasi, validasi, dan analisis eksploratif. Meskipun dataset sumber relatif lengkap, kemunculan lagu yang berulang pada beberapa playlist membuat penentuan unit analisis menjadi hal yang penting. Dataset tingkat lagu yang dihasilkan memberikan dasar yang lebih sesuai untuk analisis deskriptif. Hasil analisis juga menunjukkan bahwa keputusan prapemrosesan dapat memengaruhi interpretasi popularitas genre serta hubungan antara durasi dan popularitas lagu.
