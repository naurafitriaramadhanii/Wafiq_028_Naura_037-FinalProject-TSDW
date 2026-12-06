# Final Report: Data Wrangling Spotify Songs

Laporan ini membahas proses *data wrangling* pada dataset lagu Spotify. Proses yang dilakukan meliputi pemahaman terhadap data, pemeriksaan kualitas data, pembersihan dan transformasi, validasi, hingga analisis eksploratif untuk menjawab tiga pertanyaan yang telah ditentukan.

Penjelasan kode dan hasil pengolahan secara lebih lengkap dapat dilihat pada empat notebook yang tersedia di folder `notebooks/`.

## 1. Ringkasan Eksekutif

Dataset yang digunakan terdiri dari **32.833 baris** dan **23 kolom**. Data tersebut mencakup **28.356 lagu unik** yang berasal dari **471 playlist**, **6 genre**, dan **24 subgenre**.

Secara umum, kondisi awal dataset sudah cukup baik. Sebanyak 99,998% sel telah terisi dan 99,997% baris memenuhi rentang nilai yang diperiksa. Dalam proses pembersihan, hanya **6 baris** yang dihapus, yaitu 5 baris yang tidak memiliki identitas lagu dan 1 baris dengan nilai tempo 0.

Hal yang paling perlu diperhatikan bukanlah banyaknya nilai yang salah, melainkan struktur datanya. Sebanyak 13,6% baris merupakan lagu yang tercatat lebih dari satu kali karena dimasukkan ke beberapa playlist. Oleh karena itu, untuk analisis utama digunakan tabel dengan **satu baris untuk setiap lagu**, yang menghasilkan 28.351 lagu.

Dari hasil analisis, terdapat tiga temuan utama:

1. Fitur audio tidak menunjukkan hubungan yang kuat dengan popularitas lagu. Korelasi paling besar ditemukan pada `instrumentalness`, yaitu sebesar -0,166, tetapi hubungan ini tetap tergolong lemah.
2. Genre Latin dan pop memiliki tingkat popularitas tertinggi, sedangkan EDM berada pada posisi terendah. Pola tersebut tetap terlihat pada seluruh skenario *preprocessing* yang diuji.
3. Lagu dengan durasi lebih panjang cenderung memiliki popularitas yang sedikit lebih rendah. Selisih rata-rata popularitas antara lagu berdurasi kurang dari 3 menit dan lebih dari 5 menit sekitar 11 poin. Namun, hubungan keduanya masih tergolong lemah, dengan korelasi -0,121.

## 2. Task A: Data Gathering and Understanding

*(Notebook: `01_data_understanding.ipynb`)*

**Sumber data**

Dataset yang digunakan adalah `spotify_songs.csv`, yang diperoleh dari Final Project Dataset Repository (Spotify Genre Data). Data tersebut berasal dari proyek TidyTuesday pada Januari 2020 dan dikumpulkan melalui Spotify API. File asli tetap dipertahankan tanpa perubahan. Seluruh proses pengolahan dilakukan pada salinan data di dalam memori.

| Aspek | Jumlah |
|---|---:|
| Jumlah file | 1 |
| Jumlah observasi (baris) | 32.833 |
| Jumlah variabel (kolom) | 23 |
| Jumlah lagu unik | 28.356 |
| Jumlah playlist unik | 471 |
| Jumlah album unik | 22.545 |

**Satuan observasi**

Satu baris pada dataset menunjukkan satu lagu yang tercatat dalam satu playlist dan berada di bawah satu subgenre. Dengan demikian, kombinasi `track_id`, `playlist_id`, dan `playlist_subgenre` digunakan sebagai kunci untuk mengidentifikasi setiap baris secara unik.

Penggunaan dua kolom saja, yaitu `track_id` dan `playlist_id`, belum cukup untuk membedakan seluruh baris. Hal ini karena terdapat playlist yang dikategorikan ke dalam lebih dari satu subgenre.

**Hubungan antarkolom**

Berdasarkan struktur dataset, hubungan antardata dapat dijelaskan sebagai berikut:

- Satu album dapat berisi beberapa lagu, sehingga hubungan lagu dengan album bersifat banyak-ke-satu.
- Satu genre dapat memiliki beberapa subgenre, sehingga hubungan subgenre dengan genre juga bersifat banyak-ke-satu.
- Hubungan lagu dan playlist bersifat banyak-ke-banyak. Satu lagu dapat dimasukkan ke dalam beberapa playlist, sedangkan satu playlist dapat berisi hingga 100 lagu.
- Nilai popularitas dan fitur audio tercatat sama untuk lagu dengan `track_id` yang sama. Karena itu, penggunaan satu baris untuk setiap `track_id` tidak menghilangkan informasi terkait fitur lagu tersebut.

**Pertanyaan analisis**

Ada tiga pertanyaan yang menjadi fokus dalam analisis ini:

1. **Q1:** Fitur audio apa yang memiliki hubungan paling kuat dengan popularitas lagu?
2. **Q2:** Genre apa yang memiliki rata-rata popularitas tertinggi dan terendah?
3. **Q3:** Apakah lagu dengan durasi lebih panjang cenderung memiliki popularitas yang lebih rendah?

Selain memahami struktur data, notebook ini juga menghasilkan *data dictionary* (`output/data_dictionary.csv`) dan diagram alur kerja (`output/workflow_diagram.png`).

## 3. Task B: Data Quality Assessment

*(Notebook: `02_quality_assessment.ipynb`)*

Pada tahap ini, dataset diperiksa untuk mengetahui kondisi dan kemungkinan masalah yang terdapat di dalamnya. Belum ada perubahan atau penghapusan data yang dilakukan pada tahap pemeriksaan ini.

Pemeriksaan dilakukan terhadap tujuh aspek, yaitu *missing value*, duplikasi, nilai yang tidak valid, konsistensi kategori, tipe data, *outlier*, dan struktur data.

**Temuan utama**

| ID | Kategori | Temuan | Jumlah baris | Keputusan |
|---|---|---|---:|---|
| Q01 | Missing value | Identitas lagu (judul, artis, dan album) kosong secara bersamaan | 5 | Hapus baris |
| Q02 | Duplikat | Tidak ditemukan baris yang sama persis | 0 | Tidak perlu tindakan |
| Q03 | Struktur | Satu lagu muncul dalam beberapa baris | 4.477 | Dipertahankan; dibuat tabel satu baris per lagu |
| Q04 | Duplikat | Kombinasi lagu dan playlist muncul lebih dari sekali karena subgenre berbeda | 582 | Dipertahankan; gunakan kunci tiga kolom |
| Q05 | Duplikat potensial | Judul, artis, dan durasi sama, tetapi `track_id` berbeda karena kemungkinan rilis ulang | 1.036 | Dipertahankan |
| Q06 | Nilai tidak valid | Terdapat tempo 0 pada sebuah skit berdurasi 4 detik | 1 | Hapus baris |
| Q07 | Nilai tidak biasa | Nilai *loudness* sedikit lebih tinggi dari 0 dB | 6 | Dipertahankan |
| Q08 | Outlier | Durasi sangat jauh dari rentang umum berdasarkan metode IQR | 1.387 | Dipertahankan |
| Q09 | Nilai tidak biasa | Terdapat nilai popularitas 0 (8,2% dari seluruh baris) | — | Dipertahankan dan diuji pada C5 |
| Q10 | Kategori | Penulisan genre dan subgenre | 0 | Sudah konsisten; tetap distandardisasi |
| Q11 | Tipe data | Tanggal rilis masih tersimpan sebagai teks | Semua | Diubah ke datetime |
| Q12 | Format | Sebagian tanggal hanya mencantumkan tahun atau tahun-bulan (sekitar 6%) | — | Menggunakan `release_year` |
| Q13 | Tipe data | Kolom `key` dan `mode` masih tersimpan sebagai angka | Semua | `mode` diubah menjadi label |

Rincian seluruh temuan pemeriksaan disimpan dalam file `output/quality_issue_log.csv`.

**Catatan dari hasil pemeriksaan**

- Nilai tempo 0 dianggap sebagai kesalahan pengukuran karena ditemukan pada sebuah skit percakapan, bukan pada lagu. Sementara itu, nilai *loudness* di atas 0 dB masih memungkinkan terjadi, misalnya pada lagu yang melalui proses *mastering* dengan tingkat suara yang tinggi.
- Deteksi *outlier* pada durasi, tempo, dan *loudness* dilakukan menggunakan metode IQR. Metode ini tidak diterapkan pada `instrumentalness` karena 36,8% nilainya adalah 0.
- Nilai durasi yang tergolong *outlier* belum tentu merupakan kesalahan. Beberapa di antaranya merupakan intro, interlude, skit, atau versi lagu yang lebih panjang (*extended version*). Oleh sebab itu, data tersebut tetap dipertahankan.
- Makna nilai popularitas 0 belum dapat dipastikan hanya berdasarkan dataset ini. Ada kemungkinan nilai tersebut berkaitan dengan lagu lama atau lagu yang sudah tidak tersedia, tetapi dugaan tersebut tidak dapat dibuktikan. Karena itu, baris dengan popularitas 0 tetap digunakan dan pengaruhnya diperiksa kembali pada Task C5.

## 4. Task C: Data Cleaning and Transformation

*(Notebook: `03_cleaning_transformation.ipynb`)*

### C1. Missing Value

Ditemukan lima baris yang memiliki nilai kosong pada kolom identitas lagu. Karena informasi tersebut tidak dapat dilengkapi secara akurat tanpa sumber tambahan, mengisinya dengan perkiraan justru berisiko menghasilkan data yang tidak benar. Oleh karena itu, kelima baris tersebut dihapus.

Selain menangani *missing value* yang sudah ada, dilakukan juga eksperimen untuk membandingkan beberapa metode imputasi. Dalam eksperimen ini, sebanyak 10% nilai pada kolom `danceability` atau 3.204 nilai dibuat kosong secara acak dengan menggunakan *seed* 42. Pengosongan dilakukan dengan asumsi MCAR (*Missing Completely at Random*), kemudian nilai yang hilang diisi menggunakan tiga metode berikut.

| Metode | MAE | Std setelah imputasi |
|---|---:|---:|
| Mean | 0,1157 | 0,1380 |
| Median | 0,1152 | 0,1381 |
| **Median berdasarkan subgenre** | **0,1004** | **0,1398** |
| Data asli (pembanding) | — | 0,1451 |

Berdasarkan nilai MAE, metode median berdasarkan subgenre memberikan hasil paling baik dibandingkan dua metode lainnya. Metode ini juga menghasilkan standar deviasi yang paling mendekati data asli. Dengan demikian, median berdasarkan subgenre dipilih sebagai metode yang lebih sesuai apabila nantinya ditemukan nilai kosong pada kolom numerik yang memiliki karakteristik serupa.

### C2. Pembersihan dan Standardisasi

Seluruh proses pembersihan dimasukkan ke dalam fungsi `bersihkan_data` agar langkah-langkahnya lebih terstruktur dan dapat digunakan kembali. Proses yang dilakukan meliputi:

1. Menghapus baris yang tidak memiliki identitas lagu sesuai temuan Q01.
2. Menghapus baris dengan nilai tempo 0 sesuai temuan Q06.
3. Menghilangkan spasi berlebih pada bagian awal dan akhir kolom teks.
4. Menyeragamkan penulisan genre dan subgenre menjadi huruf kecil serta menghilangkan spasi yang tidak diperlukan sesuai temuan Q10.
5. Mengubah kolom tanggal rilis menjadi tipe `datetime` sesuai temuan Q11 dan Q12. Untuk tanggal yang hanya mencantumkan tahun, seperti `2012`, tanggal dibaca sebagai `2012-01-01`.
6. Mengubah nilai pada kolom `mode` dari angka menjadi label `minor` dan `mayor` sesuai temuan Q13.
7. Tidak menghapus baris yang terindikasi duplikat karena perbedaan baris tersebut masih berkaitan dengan playlist atau subgenre yang berbeda. Kunci setiap baris tetap menggunakan kombinasi lagu, playlist, dan subgenre.

Setelah seluruh langkah tersebut diterapkan, jumlah data berubah dari **32.833 menjadi 32.827 baris**. Artinya, terdapat enam baris yang dihapus selama proses pembersihan.

### C3. Transformasi Data

Setelah data dibersihkan, dilakukan penambahan fitur melalui fungsi `tambah_fitur`. Proses ini menghasilkan empat kolom baru sehingga jumlah keseluruhan kolom menjadi 27.

Kolom yang ditambahkan adalah:

- `duration_min`, yaitu durasi lagu yang sebelumnya menggunakan milidetik dan diubah menjadi menit.
- `release_year`, yaitu tahun rilis yang diambil dari informasi tanggal rilis.
- `release_decade`, yaitu pengelompokan tahun rilis berdasarkan dekade.
- `kelompok_durasi`, yaitu pengelompokan durasi lagu menjadi kurang dari 3 menit, 3–4 menit, 4–5 menit, dan lebih dari 5 menit. Pengelompokan ini digunakan untuk membantu analisis pada Q3.

### C4. Integrasi Data

Pada tahap integrasi, dibuat dua tabel turunan yang kemudian digabungkan dengan validasi `validate="one_to_one"`.

Kedua tabel tersebut memiliki fungsi yang berbeda:

- **Tabel A** berisi informasi utama setiap lagu dengan satu baris untuk satu lagu.
- **Tabel B** berisi informasi tambahan berupa jumlah playlist, jumlah genre, dan genre utama untuk setiap lagu. Genre utama ditentukan berdasarkan genre yang paling sering muncul pada lagu tersebut.

Hasil penggabungan kedua tabel menghasilkan `df_songs` dengan ukuran **28.351 baris dan 24 kolom**, tanpa nilai kosong.

Dari hasil tersebut, terdapat 1.686 lagu yang tercatat dalam lebih dari satu genre. Jika terdapat dua atau lebih genre dengan frekuensi kemunculan yang sama, fungsi `mode()` memilih genre yang berada lebih awal berdasarkan urutan abjad. Pengaruh dari keputusan ini relatif kecil terhadap hasil analisis.

### C5. Sensitivity Analysis

Pada tahap ini, dilakukan pengujian untuk melihat apakah keputusan *preprocessing* dapat memengaruhi hasil analisis. Pengujian difokuskan pada dua hal, yaitu cara menghitung rata-rata popularitas berdasarkan baris atau lagu dan keputusan untuk mempertahankan atau menghapus lagu dengan popularitas 0.

**Perbandingan rata-rata popularitas setiap genre**

| Genre | Per baris | Per lagu | Per lagu, tanpa popularitas 0 |
|---|---:|---:|---:|
| pop | 47,74 | 43,65 | 46,87 |
| latin | 47,04 | 43,51 | 47,22 |
| rap | 43,24 | 40,62 | 44,38 |
| rock | 41,74 | 39,85 | 43,75 |
| r&b | 41,22 | 36,88 | 41,24 |
| edm | 34,83 | 32,75 | 37,27 |

Dari perbandingan tersebut, terdapat beberapa hal yang perlu diperhatikan:

- **Perhitungan per baris dan per lagu:** rata-rata popularitas yang dihitung berdasarkan baris menghasilkan angka 2–4 poin lebih tinggi pada seluruh genre. Hal ini terjadi karena lagu yang masuk ke beberapa playlist ikut dihitung berulang kali. Meskipun urutan genre tidak berubah, hasil perhitungan per baris dapat memberikan gambaran popularitas yang lebih tinggi dari kondisi sebenarnya. Oleh karena itu, analisis utama menggunakan perhitungan **satu kali untuk setiap lagu**.
- **Menghapus lagu dengan popularitas 0:** ketika lagu dengan popularitas 0 tidak disertakan, rata-rata setiap genre meningkat sekitar 3–4,5 poin. Posisi pop dan Latin juga bertukar, dengan Latin memperoleh rata-rata 47,22 dan pop 46,87. Selain itu, korelasi antara durasi dan popularitas berubah dari -0,121 menjadi -0,083.
- **Kesimpulan pengujian:** posisi pop dan Latin sebagai dua genre dengan popularitas tertinggi sangat berdekatan. Sementara itu, EDM tetap menjadi genre dengan rata-rata popularitas terendah dalam seluruh skenario yang diuji. Dengan demikian, temuan mengenai EDM lebih konsisten terhadap perubahan keputusan *preprocessing*.

## 5. Task D: Data Validation and Reproducibility

*(Notebook: `04_validation_eda.ipynb`, bagian pertama)*

**Hasil validasi otomatis**

Proses validasi menghasilkan **11 dari 11 pemeriksaan dengan status PASS**. Pemeriksaan ini dilakukan untuk memastikan bahwa data hasil pengolahan sudah sesuai dengan ketentuan yang ditetapkan.

Aspek yang diperiksa meliputi keberadaan kolom wajib, tipe data datetime, rentang popularitas (0–100), rentang fitur audio (0–1), nilai tempo dan durasi yang lebih besar dari 0, kelengkapan identitas lagu, keunikan kunci data, keunikan `track_id` pada tabel per lagu, kesesuaian `duration_min` dengan `duration_ms`, rentang tahun rilis (1900–2020), serta konsistensi hasil integrasi.

Hasil pemeriksaan tersebut disimpan dalam `output/validation_results.csv`.

**Perbandingan kualitas data sebelum dan sesudah preprocessing**

| Indikator | Sebelum | Sesudah |
|---|---:|---:|
| Completeness (% sel terisi) | 99,998 | 100 |
| Uniqueness (% baris unik berdasarkan kunci) | 100 | 100 |
| Validity (% baris sesuai rentang) | 99,997 | 100 |
| Consistency (% penulisan genre yang konsisten) | 100 | 100 |
| Tanggal dengan tipe datetime (%) | 0 | 100 |

Perubahan nilai pada sebagian besar indikator memang tidak terlalu besar. Hal ini sejalan dengan kondisi dataset awal yang sebenarnya sudah cukup bersih. Namun, dampak *preprocessing* yang paling penting justru terletak pada perubahan unit analisis, yaitu dari satu baris per lagu dalam playlist menjadi satu baris per lagu. Perubahan tersebut tidak terlihat secara langsung pada indikator kualitas di atas, tetapi pengaruhnya dapat dilihat pada hasil *sensitivity analysis* di bagian C5.

**Reproducibility**

Agar proses pengolahan dapat dijalankan kembali dan menghasilkan keluaran yang konsisten, beberapa hal diterapkan:

- Notebook menggunakan *relative path* untuk membaca file sehingga tidak bergantung pada lokasi folder tertentu.
- File mentah tidak ditimpa selama proses pengolahan.
- Proses yang melibatkan pengacakan menggunakan `seed = 42` agar hasilnya dapat direproduksi.
- Tahapan pengolahan dibungkus dalam tiga fungsi, yaitu `bersihkan_data`, `tambah_fitur`, dan `buat_tabel_lagu`.
- Pengujian ulang dari file mentah menghasilkan tabel yang sama persis dengan `df_songs`.
- Daftar library yang dibutuhkan dicatat dalam `requirements.txt`.

## 6. Task E: Exploratory Data Analysis

*(Notebook: `04_validation_eda.ipynb`, bagian kedua)*

Seluruh analisis pada tahap ini menggunakan `df_songs`, yaitu dataset yang sudah disusun dengan satu baris untuk setiap lagu. Perhitungan korelasi menggunakan metode **Spearman** karena beberapa fitur audio memiliki distribusi yang tidak simetris.

Sebagai pedoman interpretasi, nilai korelasi dibaca berdasarkan kekuatan hubungannya: |r| kurang dari 0,1 menunjukkan hubungan sangat lemah; 0,1–0,3 lemah; 0,3–0,5 sedang; dan lebih dari 0,5 kuat.

### Q1. Fitur audio apa yang paling berhubungan dengan popularitas lagu?

| Fitur | Korelasi (r) |
|---|---:|
| instrumentalness | -0,166 |
| energy | -0,110 |
| liveness | -0,029 |
| tempo | -0,010 |
| speechiness | 0,001 |
| valence | 0,026 |
| loudness | 0,045 |
| danceability | 0,046 |
| acousticness | 0,124 |

**Jawaban dan pembahasan**

Berdasarkan hasil perhitungan, seluruh fitur audio memiliki hubungan yang lemah dengan popularitas lagu. Korelasi terbesar secara nilai absolut ditemukan pada `instrumentalness`, yaitu -0,166. Artinya, lagu dengan karakter instrumental yang lebih tinggi cenderung memiliki popularitas sedikit lebih rendah dalam dataset ini.

Dua fitur lain yang juga menunjukkan hubungan relatif lebih besar adalah `acousticness` dengan korelasi positif 0,124 dan `energy` dengan korelasi negatif -0,110. Meskipun demikian, nilai korelasi tersebut masih tergolong lemah. Bahkan, fitur dengan hubungan paling besar sekalipun hanya berkaitan dengan sebagian kecil variasi peringkat popularitas. Oleh karena itu, popularitas lagu tidak cukup dijelaskan hanya dengan melihat satu fitur audio.

### Q2. Genre apa yang memiliki popularitas tertinggi dan terendah?

| Genre | Jumlah lagu | Rata-rata | Median | Popularitas 0 (%) |
|---|---:|---:|---:|---:|
| latin | 4.427 | 43,5 | 47 | 7,9 |
| pop | 4.544 | 43,7 | 47 | 6,9 |
| rap | 5.066 | 40,6 | 45 | 8,5 |
| rock | 4.301 | 39,9 | 44 | 8,9 |
| r&b | 4.635 | 36,9 | 39 | 10,6 |
| edm | 5.378 | 32,7 | 35 | 12,1 |

**Jawaban dan pembahasan**

Berdasarkan nilai rata-rata dan median, genre Latin dan pop berada di posisi teratas. Keduanya memiliki median popularitas yang sama, yaitu 47, dengan rata-rata yang juga sangat berdekatan. Karena selisihnya kecil, kedua genre tersebut lebih tepat dianggap memiliki tingkat popularitas yang relatif setara daripada menyatakan salah satunya unggul secara mutlak.

Sebaliknya, EDM memiliki tingkat popularitas paling rendah dengan median 35, kemudian diikuti oleh R&B dengan median 39. Hasil *boxplot* juga menunjukkan bahwa sebaran popularitas antargenre saling tumpang tindih cukup besar. Hal ini menunjukkan bahwa variasi popularitas lagu di dalam satu genre dapat lebih besar dibandingkan perbedaan popularitas antargenre.

Selain itu, EDM memiliki persentase lagu dengan popularitas 0 paling tinggi, yaitu 12,1%. Namun, hasil pada Task C5 menunjukkan bahwa EDM tetap berada di posisi terendah meskipun lagu dengan popularitas 0 dikeluarkan dari perhitungan.

### Q3. Apakah lagu dengan durasi lebih panjang cenderung memiliki popularitas lebih rendah?

| Kelompok durasi | Jumlah lagu | Rata-rata | Median |
|---|---:|---:|---:|
| Kurang dari 3 menit | 5.482 | 42,2 | 45 |
| 3–4 menit | 13.549 | 41,1 | 44 |
| 4–5 menit | 6.347 | 36,9 | 40 |
| Lebih dari 5 menit | 2.973 | 31,2 | 33 |

**Jawaban dan pembahasan**

Hasil analisis menunjukkan adanya kecenderungan bahwa lagu dengan durasi lebih panjang memiliki popularitas yang lebih rendah. Rata-rata popularitas turun sekitar 11 poin, dari 42,2 pada kelompok lagu berdurasi kurang dari 3 menit menjadi 31,2 pada kelompok lagu berdurasi lebih dari 5 menit. Meskipun demikian, hubungan antara durasi dan popularitas masih tergolong lemah, dengan nilai korelasi -0,121.

Salah satu hal yang mungkin berkaitan dengan pola tersebut adalah tahun rilis lagu. Dalam dataset ini, lagu dari periode yang lebih baru cenderung memiliki durasi lebih pendek. Sebagai contoh, rata-rata durasi lagu pada dekade 1980-an adalah 4,5 menit, sedangkan pada dekade 2010-an menjadi 3,6 menit. Kondisi ini memungkinkan adanya pengaruh tahun rilis terhadap hubungan durasi dan popularitas.

Namun, korelasi antara durasi dan popularitas tetap bernilai negatif pada setiap dekade. Dengan demikian, kecenderungan tersebut tidak sepenuhnya hanya disebabkan oleh perbedaan tahun rilis.

## 7. Pengaruh Preprocessing terhadap Hasil Analisis

Hasil *sensitivity analysis* menunjukkan bahwa keputusan dalam proses *preprocessing* dapat memengaruhi hasil analisis.

Pertama, perhitungan berdasarkan seluruh baris membuat rata-rata popularitas setiap genre terlihat 2–4 poin lebih tinggi dibandingkan perhitungan satu baris untuk setiap lagu. Hal ini terjadi karena lagu yang muncul di beberapa playlist dihitung lebih dari satu kali.

Kedua, keputusan untuk mengeluarkan lagu dengan popularitas 0 mengubah posisi genre pop dan Latin. Pada perhitungan awal, pop memiliki rata-rata sedikit lebih tinggi. Namun, setelah nilai popularitas 0 dikeluarkan, rata-rata Latin menjadi sedikit lebih tinggi daripada pop. Keputusan tersebut juga membuat hubungan antara durasi dan popularitas semakin lemah, dari -0,121 menjadi -0,083.

Berdasarkan hasil tersebut, kesimpulan bahwa pop merupakan genre yang paling populer perlu disampaikan dengan hati-hati. Kesimpulan yang lebih sesuai dengan hasil pengujian adalah bahwa **pop dan Latin memiliki tingkat popularitas yang relatif setara**, sedangkan EDM secara konsisten berada pada posisi terendah.

## 8. Keterbatasan dan Potensi Bias

Walaupun proses pemeriksaan dan pengolahan data telah dilakukan, masih terdapat beberapa keterbatasan yang perlu diperhatikan ketika membaca hasil analisis:

- **Popularitas hanya menggambarkan kondisi pada waktu tertentu.** Nilai popularitas merupakan *snapshot* ketika data diambil, dengan tanggal rilis terbaru pada 29 Januari 2020. Lagu yang lebih baru mungkin memiliki skor lebih tinggi sehingga hasil analisis berpotensi lebih mengarah pada lagu-lagu baru.
- **Genre yang digunakan berasal dari playlist.** Kategori genre pada dataset menunjukkan genre playlist, bukan selalu genre asli dari lagu tersebut. Untuk 1.686 lagu yang masuk ke lebih dari satu genre, genre utama ditentukan berdasarkan frekuensi kemunculannya.
- **Makna popularitas 0 belum dapat dipastikan.** Dataset tidak memberikan informasi yang cukup untuk memastikan alasan sebuah lagu memiliki nilai popularitas 0. Dugaan bahwa lagu tersebut merupakan lagu lama atau sudah tidak tersedia belum dapat dibuktikan.
- **Rilis ulang dihitung sebagai entitas berbeda.** Terdapat 1.036 lagu yang memiliki versi lain dengan ID berbeda. Akibatnya, lagu yang secara judul, artis, dan durasi sama dapat tercatat lebih dari satu kali dengan nilai popularitas yang berbeda.
- **Cakupan sampel terbatas.** Dataset hanya mencakup 471 playlist dan enam genre, sehingga hasilnya belum tentu mewakili seluruh lagu yang tersedia di Spotify.
- **Korelasi tidak menunjukkan hubungan sebab-akibat.** Hasil analisis hanya menggambarkan pola hubungan antara fitur audio, durasi, genre, dan popularitas. Hasil tersebut tidak dapat digunakan untuk menyimpulkan bahwa suatu fitur menjadi penyebab sebuah lagu populer atau tidak populer.

## 9. Struktur Repositori dan Cara Menjalankan

Berikut merupakan susunan file yang digunakan dalam proyek ini:

| File | Keterangan |
|---|---|
| `01_data_understanding.ipynb` | Pengerjaan Task A |
| `02_quality_assessment.ipynb` | Pengerjaan Task B |
| `03_cleaning_transformation.ipynb` | Pengerjaan Task C |
| `04_validation_eda.ipynb` | Pengerjaan Task D dan E |
| `requirements.txt` | Daftar library yang diperlukan |
| `final_report.md` | Laporan akhir proyek |

**Langkah menjalankan proyek**

1. Instal seluruh library yang dibutuhkan dengan perintah `pip install -r requirements.txt`.
2. Letakkan file `spotify_songs.csv` di folder yang sama dengan notebook.
3. Jalankan notebook secara berurutan, mulai dari `01` sampai `04`. File hasil pengolahan akan disimpan di folder `output/`.

Notebook `01` sampai `03` masing-masing membaca data mentah secara langsung. Sementara itu, notebook `04` membangun kembali dataset bersih dari data mentah. Dengan pengaturan tersebut, setiap notebook juga dapat dijalankan secara terpisah tanpa harus menjalankan notebook sebelumnya.
