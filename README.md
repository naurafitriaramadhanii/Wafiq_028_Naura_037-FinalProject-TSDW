# Pengolahan Data dan Analisis Eksploratif Spotify Genre

**Proyek Akhir — Teknik Sampling dan Data Wrangling**  
**Program Studi Sarjana Sains Data, Institut Teknologi Sepuluh Nopember (ITS)**

## Deskripsi Proyek

Proyek ini membahas proses pengolahan dan analisis data menggunakan dataset Spotify Genre. Dalam proyek ini, kami mencoba mengolah data dari kondisi awal hingga menjadi dataset yang lebih rapi dan siap digunakan untuk analisis.

Proses yang dilakukan dimulai dari memahami isi dataset, mengecek kualitas data, membersihkan dan mengubah data, menggabungkan tabel, melakukan validasi, hingga membuat analisis data eksploratif atau *Exploratory Data Analysis* (EDA). Semua proses tersebut dikerjakan menggunakan Python melalui Jupyter Notebook.

**Catatan:** README ini dibuat berdasarkan pengerjaan pada notebook yang diberikan, khususnya Task A sampai Task E. Beberapa informasi, seperti link Kaggle Notebook yang sudah dipublikasikan, NIM lengkap anggota, dan pembagian kontribusi setiap anggota, masih perlu dilengkapi dan dikonfirmasi oleh kelompok.

## 1. Tujuan Proyek

Melalui proyek ini, kami memiliki beberapa tujuan, yaitu:

1. Memahami isi dataset Spotify, mulai dari jumlah data, jenis variabel, hingga hubungan antarvariabel.
2. Mengetahui permasalahan yang terdapat pada data, seperti missing value, data duplikat, nilai yang tidak sesuai, pencilan, dan kesalahan tipe data.
3. Membersihkan dan mengubah data agar lebih mudah digunakan untuk analisis.
4. Menggabungkan dua tabel turunan menjadi satu dataset dengan informasi pada tingkat lagu.
5. Membandingkan beberapa metode pengolahan data dan melihat pengaruhnya terhadap hasil analisis.
6. Membuat validasi otomatis untuk memastikan data sudah sesuai dengan aturan yang ditentukan.
7. Melakukan analisis untuk melihat hubungan antara popularitas lagu, karakteristik audio, genre playlist, dan durasi lagu.

## 2. Deskripsi Dataset

### Sumber Data

Dataset yang digunakan dalam proyek ini adalah **Spotify Genre Data** dengan nama file `spotify_songs.csv`. Dataset ini dipilih dari daftar dataset yang tersedia untuk pengerjaan proyek akhir.

Berdasarkan informasi pada notebook, dataset tersebut berasal dari proyek **TidyTuesday edisi Januari 2020**, yang mengumpulkan data menggunakan Spotify API.

Berikut informasi singkat mengenai dataset:

- Nama file: `spotify_songs.csv`
- Jumlah file sumber: 1
- Jumlah baris: **32.833**
- Jumlah kolom: **23**
- Jumlah lagu unik berdasarkan `track_id`: **28.356**
- Jumlah playlist unik berdasarkan `playlist_id`: **471**
- Jumlah album unik berdasarkan `track_album_id`: **22.545**

Selama proses pengerjaan, file dataset asli tetap disimpan dan tidak diubah secara langsung. Proses pembersihan maupun transformasi dilakukan pada salinan data agar data awal tetap bisa digunakan jika diperlukan.

### Unit Observasi

Satu baris pada dataset menunjukkan satu lagu yang terdapat dalam suatu playlist dengan subgenre playlist tertentu.

Artinya, satu lagu bisa muncul lebih dari satu kali karena lagu tersebut dapat dimasukkan ke beberapa playlist. Jadi, `track_id` saja belum cukup untuk membedakan setiap baris pada dataset.

Untuk membedakan setiap baris, digunakan kombinasi tiga variabel, yaitu `track_id`, `playlist_id`, dan `playlist_subgenre`.

Hal ini juga menjadi alasan mengapa kami membuat dataset khusus pada tingkat lagu. Dengan dataset tersebut, setiap lagu hanya dihitung satu kali sehingga hasil analisis tidak terlalu dipengaruhi oleh lagu yang muncul di banyak playlist.

### Variabel dalam Dataset

Dataset Spotify Genre memiliki informasi mengenai lagu, artis, album, playlist, popularitas, serta karakteristik audio. Beberapa variabel yang digunakan dalam proyek ini antara lain:

| Variabel | Keterangan |
|---|---|
| `track_id` | ID unik setiap lagu di Spotify |
| `track_name` | Judul lagu |
| `track_artist` | Nama artis |
| `track_popularity` | Skor popularitas lagu dari 0 sampai 100 |
| `track_album_release_date` | Tanggal rilis album |
| `playlist_id` | ID playlist |
| `playlist_genre` | Genre playlist |
| `playlist_subgenre` | Subgenre playlist |
| `danceability` | Menggambarkan seberapa cocok lagu untuk aktivitas menari |
| `energy` | Menggambarkan tingkat energi atau intensitas lagu |
| `loudness` | Tingkat kekerasan suara rata-rata dalam dB |
| `speechiness` | Menggambarkan seberapa banyak unsur ujaran dalam audio |
| `acousticness` | Menunjukkan karakteristik akustik suatu lagu |
| `instrumentalness` | Menunjukkan kemungkinan lagu tidak memiliki vokal |
| `liveness` | Menunjukkan kemungkinan audio berasal dari rekaman langsung |
| `valence` | Menggambarkan suasana positif atau ceria pada lagu |
| `tempo` | Kecepatan lagu dalam BPM |
| `duration_ms` | Durasi lagu dalam milidetik |

Selain variabel di atas, masih terdapat beberapa variabel lain yang dijelaskan lebih lengkap dalam file `output/data_dictionary.csv`.

## 3. Pertanyaan Analisis

Dalam tahap EDA, kami menentukan tiga pertanyaan yang akan dijawab melalui analisis data.

1. **Karakteristik audio:** Karakteristik audio apa yang memiliki hubungan paling kuat dengan popularitas lagu?
2. **Genre playlist:** Genre playlist apa yang memiliki rata-rata popularitas paling tinggi dan paling rendah?
3. **Durasi lagu:** Apakah lagu yang memiliki durasi lebih panjang cenderung memiliki popularitas lebih rendah?

Analisis ini berfokus pada hubungan dan pola yang ditemukan dalam dataset. Jadi, hasilnya tidak digunakan untuk menyimpulkan hubungan sebab-akibat ataupun membuat model prediksi menggunakan machine learning.

## 4. Metodologi dan Proses Pengerjaan

Pengerjaan proyek dibagi menjadi beberapa tahap sesuai dengan task yang telah ditentukan.

### Task A — Pengumpulan dan Pemahaman Data

Pada tahap pertama, kami membaca dataset menggunakan Python dan melakukan pemeriksaan awal untuk mengetahui ukuran data, tipe setiap variabel, serta isi dari masing-masing kolom.

Kami juga memeriksa identitas data dan hubungan antarentitas untuk memahami bagaimana satu lagu dapat muncul pada beberapa playlist.

Selain itu, pada tahap ini dibuat beberapa hal berikut:

- Kamus data (*data dictionary*) untuk menjelaskan setiap variabel.
- Penjelasan mengenai unit observasi dan kandidat kunci data.
- Tiga pertanyaan yang akan dijawab melalui analisis.
- Diagram alur yang menggambarkan tahapan pengolahan data.

### Task B — Pemeriksaan Kualitas Data

Setelah memahami struktur dataset, kami melakukan pengecekan untuk mengetahui apakah terdapat masalah pada data. Pemeriksaan dilakukan berdasarkan tujuh aspek berikut.

**1. Missing Value**

Ditemukan lima baris yang memiliki nilai kosong pada kolom `track_name`, `track_artist`, dan `track_album_name`.

Ketiga kolom tersebut kosong secara bersamaan. Kami tidak menemukan informasi lain yang cukup untuk memastikan identitas lagu pada baris tersebut. Oleh karena itu, kelima baris tersebut diputuskan untuk dihapus pada tahap pembersihan.

**2. Data Duplikat dan Kemunculan Berulang**

Dari hasil pemeriksaan, tidak ditemukan baris yang seluruh nilainya sama persis.

Namun, terdapat beberapa `track_id` yang muncul lebih dari satu kali. Hal ini sebenarnya wajar karena satu lagu bisa dimasukkan ke beberapa playlist.

Selain itu, pasangan lagu dan playlist juga bisa muncul dengan subgenre yang berbeda. Kemungkinan adanya lagu yang diterbitkan ulang dengan ID berbeda juga tetap dipertahankan karena informasi popularitasnya bisa saja berbeda.

**3. Nilai yang Tidak Sesuai**

Ditemukan satu baris dengan nilai `tempo = 0`. Setelah diperiksa, baris tersebut merupakan skit atau sisipan audio dengan durasi empat detik. Karena tempo tidak dapat diukur secara bermakna pada data tersebut, baris ini dihapus.

Selain itu, terdapat enam baris dengan nilai loudness sedikit di atas 0 dB. Nilai tersebut dianggap sebagai data yang tidak biasa, tetapi tidak langsung dihapus karena belum tentu merupakan kesalahan.

**4. Konsistensi Kategori**

Pemeriksaan dilakukan pada kolom genre dan subgenre. Hasilnya, enam label genre dan 24 label subgenre sudah memiliki penulisan yang konsisten pada dataset awal.

**5. Tipe Data dan Format Tanggal**

Kolom `track_album_release_date` masih menggunakan tipe data teks. Isinya juga memiliki beberapa format berbeda, mulai dari tanggal lengkap, tahun-bulan, hingga hanya tahun.

Selain itu, variabel `key` dan `mode` menggunakan angka sebagai kode kategori sehingga perlu diperhatikan saat proses transformasi data.

**6. Pencilan (Outlier)**

Pemeriksaan pencilan dilakukan menggunakan metode IQR pada variabel `duration_ms`, `tempo`, dan `loudness`.

Beberapa lagu memiliki durasi yang cukup jauh dari sebagian besar data lainnya. Namun, setelah ditinjau, durasi tersebut masih bisa berasal dari intro, interlude, skit, atau versi lagu yang memang lebih panjang. Oleh karena itu, data yang masih dianggap masuk akal tetap dipertahankan.

**7. Nilai Popularitas**

Ditemukan sebanyak 2.703 baris atau sekitar 8,2% yang memiliki nilai popularitas nol.

Kami tidak dapat memastikan apakah nilai tersebut menunjukkan lagu yang memang tidak populer atau kondisi lain dari data Spotify. Karena itu, nilai nol tetap dipertahankan dalam analisis utama.

Seluruh hasil pemeriksaan dan keputusan penanganannya dicatat dalam file `output/quality_issue_log.csv`.

### Task C — Pembersihan dan Transformasi Data

Pada tahap ini, kami mulai membersihkan data berdasarkan hasil pemeriksaan sebelumnya.

#### Perbandingan Metode Penanganan Missing Value

Sebelum menentukan metode imputasi, kami mencoba membandingkan beberapa cara untuk menangani missing value pada data numerik.

Percobaan dilakukan dengan membuat salinan dataset, kemudian mengosongkan 10% nilai pada variabel `danceability` secara acak.

Selanjutnya, nilai yang kosong diisi menggunakan tiga metode:

1. Imputasi menggunakan rata-rata (*mean*).
2. Imputasi menggunakan median keseluruhan data.
3. Imputasi menggunakan median berdasarkan subgenre.

Untuk melihat metode mana yang memberikan hasil paling mendekati nilai aslinya, kami menggunakan MAE (*Mean Absolute Error*) dan simpangan baku.

Percobaan ini menggunakan `random seed = 42` agar hasilnya tetap sama ketika notebook dijalankan kembali.

Hasil perbandingannya adalah:

| Metode Imputasi | MAE |
|---|---:|
| Mean | 0,1157 |
| Median keseluruhan | 0,1152 |
| Median berdasarkan subgenre | **0,1004** |

Dari hasil tersebut, imputasi berdasarkan median subgenre menghasilkan MAE paling rendah dibandingkan dua metode lainnya.

Artinya, pada percobaan ini, penggunaan median berdasarkan kelompok subgenre memberikan hasil imputasi yang lebih mendekati nilai aslinya.

Perlu diperhatikan bahwa percobaan ini hanya digunakan untuk membandingkan metode imputasi numerik. Lima missing value pada identitas lagu tidak diisi menggunakan metode tersebut karena nilai teksnya tidak bisa diperkirakan dengan cukup meyakinkan.

#### Proses Pembersihan Data

Berdasarkan hasil pemeriksaan kualitas data, beberapa proses pembersihan yang dilakukan adalah:

- Menghapus lima baris yang kehilangan informasi identitas lagu.
- Menghapus satu baris yang memiliki nilai `tempo = 0`.
- Menghilangkan spasi berlebih di awal dan akhir pada beberapa kolom teks.
- Menyeragamkan penulisan genre dan subgenre menjadi huruf kecil.
- Mengubah kolom `track_album_release_date` menjadi tipe data tanggal (*datetime*).
- Mengubah kode pada variabel `mode` menjadi kategori `minor` dan `mayor`.
- Tetap mempertahankan lagu yang muncul pada beberapa playlist.
- Mempertahankan pasangan lagu dan playlist dengan subgenre berbeda.
- Tidak langsung menghapus data yang diduga merupakan penerbitan ulang lagu.

Setelah proses pembersihan selesai, jumlah baris berubah dari **32.833 menjadi 32.827 baris**.

Dengan demikian, terdapat enam baris yang dihapus, yaitu lima baris dengan identitas lagu yang kosong dan satu baris dengan nilai tempo nol.

#### Pembentukan Variabel Baru

Selain membersihkan data, kami juga membuat beberapa variabel baru agar data lebih mudah digunakan dalam analisis.

Variabel yang dibuat antara lain:

- `duration_min`: mengubah durasi lagu dari milidetik menjadi menit.
- `release_year`: mengambil informasi tahun dari tanggal rilis album.
- `release_decade`: mengelompokkan tahun rilis berdasarkan dekade.
- `kelompok_durasi`: mengelompokkan lagu berdasarkan durasinya menjadi `< 3 menit`, `3-4 menit`, `4-5 menit`, dan `> 5 menit`.

Variabel tambahan ini digunakan untuk membantu proses pengelompokan dan analisis data.

#### Penggabungan Data (Data Integration)

Dataset awal hanya memiliki satu tabel. Untuk memenuhi kebutuhan analisis, kami membentuk dua tabel turunan yang kemudian digabungkan.

Kedua tabel tersebut adalah:

**1. Tabel Informasi Lagu**

Tabel ini berisi satu baris untuk setiap `track_id`. Informasi di dalamnya meliputi identitas lagu, artis, album, popularitas, dan karakteristik audio.

**2. Tabel Informasi Playlist**

Tabel ini juga memiliki satu baris untuk setiap `track_id`, tetapi berisi informasi mengenai jumlah playlist, jumlah genre, dan genre yang paling sering muncul pada lagu tersebut.

Genre yang paling sering muncul disimpan dalam variabel `genre_utama`.

Setelah kedua tabel selesai dibuat, keduanya digabungkan menggunakan `track_id`. Proses penggabungan menggunakan validasi satu-ke-satu untuk memastikan tidak ada identitas lagu yang menyebabkan penggabungan menjadi tidak sesuai.

Hasil akhirnya berupa dataset tingkat lagu yang memiliki **28.351 lagu unik dan 24 kolom**.

Dari hasil pemeriksaan setelah penggabungan, tidak ditemukan missing value pada dataset tersebut.

Ada satu hal yang perlu diperhatikan ketika menentukan `genre_utama`. Jika suatu lagu memiliki beberapa genre dengan jumlah kemunculan yang sama, fungsi `mode()` akan memilih genre pertama berdasarkan urutan alfabet. Keputusan ini digunakan dalam pengolahan data dan menjadi salah satu keterbatasan analisis.

#### Analisis Sensitivitas

Pada tahap ini, kami mencoba membandingkan hasil analisis berdasarkan beberapa pilihan pengolahan data.

Ada dua hal yang dibandingkan:

1. Menghitung setiap baris playlist sebagai satu observasi atau menghitung setiap lagu unik hanya satu kali.
2. Mempertahankan lagu dengan popularitas nol atau menghapusnya dari analisis.

Hasilnya menunjukkan bahwa penghitungan berdasarkan baris playlist menghasilkan rata-rata popularitas yang lebih tinggi, dengan selisih sekitar 2–4 poin.

Hal tersebut terjadi karena lagu yang muncul pada beberapa playlist ikut dihitung berulang kali.

Selain itu, ketika lagu dengan popularitas nol dihapus, genre dengan posisi rata-rata popularitas tertinggi berubah dari pop menjadi latin.

Korelasi Spearman antara durasi dan popularitas juga berubah dari **−0,121 menjadi −0,083**.

Berdasarkan hasil tersebut, analisis utama menggunakan satu baris untuk setiap lagu unik dan tetap mempertahankan lagu dengan popularitas nol. Keputusan ini diambil karena belum ada bukti yang menunjukkan bahwa nilai popularitas nol merupakan data yang salah.

### Task D — Validasi Data dan Reproduksibilitas

Setelah proses pembersihan dan penggabungan selesai, kami melakukan validasi untuk memastikan hasil pengolahan sudah sesuai dengan aturan yang ditentukan.

Pada notebook terdapat **11 pemeriksaan otomatis**. Setiap pemeriksaan akan menghasilkan status `PASS` atau `FAIL` sehingga lebih mudah diketahui apakah data sudah memenuhi ketentuan.

Pemeriksaan tersebut mencakup:

1. Memastikan seluruh kolom yang dibutuhkan tersedia.
2. Memastikan tipe data tanggal sudah sesuai.
3. Memeriksa rentang nilai popularitas dan karakteristik audio.
4. Memastikan tempo dan durasi bernilai positif.
5. Memeriksa kelengkapan identitas lagu.
6. Memastikan kunci setiap baris tidak duplikat.
7. Memeriksa keunikan identitas lagu.
8. Memeriksa kesesuaian variabel turunan durasi.
9. Memeriksa kewajaran tahun rilis.
10. Memastikan jumlah baris hasil integrasi sesuai.
11. Memeriksa aturan validasi lainnya yang diterapkan pada hasil pengolahan.

Hasilnya menunjukkan bahwa seluruh **11 pemeriksaan mendapatkan status PASS**.

Kami juga membandingkan kondisi data sebelum dan sesudah proses pembersihan.

| Indikator | Sebelum | Sesudah |
|---|---:|---:|
| Kelengkapan (% sel tidak kosong) | 99,998% | 100,000% |
| Keunikan (% baris unik berdasarkan kunci yang ditentukan) | 100,000% | 100,000% |
| Validitas (% baris yang memenuhi aturan rentang yang diperiksa) | 99,997% | 100,000% |
| Konsistensi genre | 100,000% | 100,000% |
| Tanggal rilis tersimpan sebagai datetime | 0,000% | 100,000% |

Agar proses pengolahan bisa dijalankan kembali, notebook menggunakan alamat file relatif untuk membaca dataset, yaitu `spotify_songs.csv`.

File asli tetap dipertahankan, sedangkan hasil pengolahan disimpan pada folder `output/`. Kami juga menggunakan random seed pada percobaan imputasi agar hasilnya tidak berubah setiap kali notebook dijalankan.

Selain itu, notebook menjalankan kembali proses pengolahan untuk memastikan bahwa dataset tingkat lagu yang dihasilkan tetap sama dengan hasil sebelumnya.

### Task E — Analisis Data Eksploratif (EDA)

Pada tahap terakhir, kami melakukan analisis untuk menjawab tiga pertanyaan yang sudah ditentukan sebelumnya.

Analisis utama menggunakan dataset tingkat lagu (`df_songs`). Dengan begitu, setiap lagu hanya dihitung satu kali meskipun muncul pada beberapa playlist.

Untuk melihat hubungan antara karakteristik audio, durasi, dan popularitas, digunakan korelasi Spearman. Metode ini dipilih karena beberapa variabel karakteristik audio memiliki distribusi yang tidak simetris atau menceng.

Hasil analisis kemudian ditampilkan dalam bentuk empat visualisasi dan dua tabel ringkasan agar pola yang ditemukan lebih mudah dipahami.

## 5. Hasil dan Temuan Analisis

Berdasarkan hasil EDA, terdapat tiga temuan utama yang diperoleh.

### Temuan 1 — Hubungan Karakteristik Audio dengan Popularitas Lagu

Dari hasil perhitungan korelasi Spearman, seluruh karakteristik audio yang diperiksa memiliki hubungan yang relatif lemah dengan popularitas lagu.

Variabel dengan nilai korelasi absolut paling besar adalah `instrumentalness`, yaitu **r = −0,166**.

Selanjutnya, terdapat `acousticness` dengan nilai **r = 0,124** dan `energy` dengan nilai **r = −0,110**.

Hasil tersebut menunjukkan bahwa karakteristik audio yang diperiksa belum memiliki hubungan yang kuat dengan popularitas lagu pada dataset ini.

Jadi, popularitas lagu tidak bisa dijelaskan hanya berdasarkan satu karakteristik audio saja.

### Temuan 2 — Perbandingan Popularitas Antargenre

Dari hasil analisis, genre pop memiliki rata-rata popularitas sebesar **43,7** dengan median **47**.

Sementara itu, genre latin memiliki rata-rata **43,5** dan median **47**.

Nilai keduanya sangat berdekatan sehingga belum bisa dikatakan bahwa salah satu genre memiliki popularitas yang jauh lebih tinggi dibandingkan genre lainnya.

Untuk genre dengan popularitas terendah, EDM memiliki rata-rata sebesar **32,7** dan median **35**.

Berdasarkan hasil tersebut, EDM menjadi genre dengan rata-rata dan median popularitas paling rendah pada analisis utama. Posisi EDM juga tetap berada di urutan terbawah pada skenario analisis sensitivitas yang dilakukan.

### Temuan 3 — Hubungan Durasi Lagu dengan Popularitas

Kami juga melihat apakah durasi lagu memiliki hubungan dengan popularitas.

Untuk mempermudah analisis, durasi lagu dibagi menjadi empat kelompok.

| Kelompok Durasi | Rata-rata Popularitas |
|---|---:|
| Kurang dari 3 menit | 42,2 |
| 3–4 menit | 41,1 |
| 4–5 menit | 36,9 |
| Lebih dari 5 menit | 31,2 |

Dari tabel tersebut, terlihat bahwa rata-rata popularitas cenderung menurun seiring bertambahnya durasi lagu.

Selain itu, hasil korelasi Spearman antara durasi dan popularitas adalah **−0,121**.

Nilai tersebut menunjukkan adanya hubungan negatif, tetapi kekuatannya masih tergolong lemah. Dengan kata lain, lagu yang lebih panjang cenderung memiliki popularitas lebih rendah pada dataset ini, tetapi hubungan tersebut tidak terlalu kuat.

### Pengaruh Pengolahan Data terhadap Hasil Analisis

Dari analisis sensitivitas yang dilakukan, kami menemukan bahwa keputusan saat mengolah data ternyata bisa memengaruhi hasil akhir.

Contohnya, jika setiap kemunculan lagu pada playlist dihitung sebagai satu observasi, rata-rata popularitas yang diperoleh menjadi lebih tinggi dibandingkan ketika setiap lagu hanya dihitung satu kali.

Selain itu, penghapusan lagu dengan popularitas nol juga membuat posisi genre dengan rata-rata popularitas tertinggi berubah dari pop menjadi latin.

Karena itu, hasil analisis perlu dibaca dengan memperhatikan cara data diolah.

Kesimpulan yang lebih tepat adalah bahwa **genre pop dan latin memiliki rata-rata popularitas yang hampir sama**, bukan langsung menyatakan bahwa salah satunya pasti menjadi genre paling populer.

## 6. Keterbatasan Analisis

Walaupun seluruh tahapan pengolahan data sudah dilakukan, masih terdapat beberapa hal yang perlu diperhatikan ketika membaca hasil analisis.

- Skor popularitas pada dataset merupakan data saat dataset dikumpulkan. Berdasarkan notebook, tanggal rilis data terakhir adalah 29 Januari 2020. Jadi, skor tersebut belum tentu sama dengan popularitas lagu di Spotify saat ini.
- Genre yang digunakan merupakan genre playlist, sehingga belum tentu sepenuhnya menggambarkan genre asli dari setiap lagu.
- Terdapat 1.686 lagu yang muncul pada lebih dari satu genre. Untuk mempermudah analisis, setiap lagu hanya diberikan satu genre utama berdasarkan genre yang paling sering muncul.
- Arti dari nilai popularitas nol belum dapat dipastikan hanya berdasarkan informasi yang tersedia pada dataset.
- Terdapat 1.036 kasus yang diduga merupakan penerbitan ulang lagu dengan `track_id` berbeda. Kasus tersebut ditemukan berdasarkan kesamaan judul, artis, dan durasi, tetapi tetap dipertahankan sebagai data terpisah.
- Dataset hanya mencakup 471 playlist dan enam genre, sehingga hasil analisis belum tentu menggambarkan seluruh lagu yang tersedia di Spotify.
- Korelasi yang digunakan hanya menunjukkan hubungan antarvariabel dan tidak dapat digunakan untuk membuktikan hubungan sebab-akibat.

## 7. File Hasil Pengolahan

Selama menjalankan notebook, beberapa file hasil pengolahan akan disimpan dalam folder `output/`.

Berikut daftar file yang dihasilkan:

| Nama File | Keterangan |
|---|---|
| `data_dictionary.csv` | Berisi penjelasan setiap variabel pada dataset |
| `workflow_diagram.png` | Diagram alur proses pengolahan data |
| `quality_issue_log.csv` | Berisi daftar masalah kualitas data dan keputusan penanganannya |
| `spotify_clean_rows.csv` | Dataset tingkat baris playlist yang sudah dibersihkan |
| `spotify_songs_level.csv` | Dataset hasil integrasi dengan satu baris untuk setiap lagu unik |
| `validation_results.csv` | Hasil dari seluruh pemeriksaan validasi otomatis |
| `perbandingan_kualitas.csv` | Perbandingan kualitas data sebelum dan sesudah pengolahan |

Seluruh file tersebut dihasilkan melalui notebook ketika proses dijalankan. Sebelum pengumpulan, pastikan semua file yang dibutuhkan sudah tersedia di repository proyek.

## 8. Cara Menjalankan Notebook

### Software dan Library yang Dibutuhkan

Untuk menjalankan proyek ini, diperlukan Python dan beberapa library berikut:

- Python
- pandas
- NumPy
- Matplotlib
- Jupyter Notebook atau JupyterLab

Versi library yang digunakan pada lingkungan pengerjaan notebook adalah:

| Library | Versi |
|---|---:|
| pandas | 2.2.3 |
| NumPy | 2.4.6 |
| Matplotlib | 3.10.0 |

### Langkah Menjalankan Program

Berikut langkah-langkah untuk menjalankan notebook:

1. Download atau clone repository proyek.
2. Pastikan file `spotify_songs.csv` berada dalam folder yang sama dengan notebook. Hal ini perlu diperhatikan karena notebook menggunakan alamat file relatif melalui `DATA_PATH = "spotify_songs.csv"`.
3. Install library yang dibutuhkan menggunakan perintah berikut:

   ```bash
   pip install pandas==2.2.3 numpy==2.4.6 matplotlib==3.10.0
   ```

4. Buka Jupyter Notebook atau JupyterLab.
5. Buka notebook proyek yang tersedia pada repository.
6. Jalankan seluruh sel secara berurutan dari bagian paling atas sampai paling bawah menggunakan fitur *Run All*.
7. Setelah selesai, periksa folder `output/` untuk memastikan seluruh file hasil pengolahan sudah terbentuk.

**Catatan:** Jangan mengubah file CSV asli secara langsung. Seluruh proses pembersihan dan penyimpanan hasil sudah dilakukan melalui notebook, sehingga file awal tetap bisa digunakan kembali.

## 9. Publikasi Proyek

Berikut merupakan tautan yang berkaitan dengan proyek ini.

- **Repository GitHub:** https://github.com/naurafitriaramadhanii/Wafiq_028_Naura_037-FinalProject-TSDW
- **Kaggle Notebook:** TODO — Tambahkan link Kaggle Notebook setelah notebook dipublikasikan.

Link Kaggle masih perlu ditambahkan karena belum tersedia pada informasi proyek yang diberikan. Pastikan link tersebut sudah bisa diakses secara publik sebelum pengumpulan akhir.

## 10. Anggota Kelompok dan Pembagian Tugas

Berdasarkan nama repository, terdapat dua identitas anggota kelompok, yaitu 028 dan 037.

Berikut informasi anggota yang perlu dikonfirmasi kembali:

| Anggota | NIM | Kontribusi |
|---|---|---|
| Wafiq | 028 — perlu konfirmasi NIM lengkap | Diisi berdasarkan pekerjaan yang benar-benar dilakukan |
| Naura Fitri Aramadhani | 037 — perlu konfirmasi NIM lengkap | Diisi berdasarkan pekerjaan yang benar-benar dilakukan |

Pembagian tugas perlu disesuaikan dengan pekerjaan masing-masing anggota selama proyek berlangsung. Untuk memastikan informasi yang ditulis sesuai, kontribusi bisa diperiksa kembali melalui riwayat commit GitHub dan hasil pengerjaan setiap anggota.

Pembagian tugas sebaiknya tidak hanya berdasarkan jumlah commit, tetapi juga berdasarkan pekerjaan yang benar-benar dikerjakan dan dipahami oleh masing-masing anggota.

## 11. Penggunaan Kecerdasan Buatan

Dalam penyusunan dokumentasi proyek ini, kecerdasan buatan digunakan sebagai alat bantu untuk merapikan dan menyusun penjelasan agar lebih mudah dibaca.

Sementara itu, penjelasan mengenai metode, angka hasil pengolahan, dan temuan analisis disesuaikan dengan hasil yang terdapat pada notebook.

Setiap anggota kelompok tetap perlu memeriksa kembali isi dokumentasi, memastikan hasil yang ditulis sesuai dengan program, serta memahami kode dan metode yang digunakan selama pengerjaan proyek.

Apabila terdapat penggunaan AI pada notebook atau bagian proyek lainnya, penggunaannya juga perlu dicantumkan sesuai dengan ketentuan mata kuliah.

## 12. Kesimpulan

Melalui proyek ini, kami telah melakukan beberapa tahapan pengolahan data menggunakan dataset Spotify Genre, mulai dari memahami data, memeriksa kualitas data, membersihkan dan mengubah data, menggabungkan tabel, melakukan validasi, hingga membuat analisis eksploratif.

Salah satu hal yang cukup penting selama pengerjaan adalah menentukan unit analisis yang tepat. Hal ini karena satu lagu bisa muncul berkali-kali pada playlist yang berbeda. Jika setiap kemunculan langsung dihitung sebagai lagu yang berbeda, hasil analisis bisa menjadi kurang sesuai.

Oleh karena itu, kami membuat dataset khusus pada tingkat lagu agar setiap lagu hanya dihitung satu kali dalam analisis utama.

Dari hasil EDA, ditemukan bahwa karakteristik audio memiliki hubungan yang relatif lemah dengan popularitas lagu. Selain itu, genre pop dan latin memiliki rata-rata popularitas yang hampir sama, sedangkan EDM memiliki rata-rata popularitas paling rendah. Kami juga menemukan bahwa lagu dengan durasi lebih panjang cenderung memiliki popularitas lebih rendah, meskipun hubungannya tergolong lemah.

Secara keseluruhan, proyek ini menunjukkan bahwa proses pengolahan data perlu dilakukan dengan hati-hati karena keputusan yang diambil selama pembersihan dan transformasi dapat memengaruhi hasil analisis. Dengan adanya validasi otomatis dan proses yang bisa dijalankan ulang, hasil pengolahan data juga menjadi lebih mudah diperiksa dan digunakan kembali.
