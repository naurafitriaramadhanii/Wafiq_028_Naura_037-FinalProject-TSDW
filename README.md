# Pengolahan Data dan Analisis Eksploratif Spotify

**Proyek Akhir Teknik Sampling dan Data Wrangling**  
Program Studi Sarjana Sains Data, Institut Teknologi Sepuluh Nopember (ITS)

## Deskripsi Proyek

Proyek ini berfokus pada **data wrangling** dan **Exploratory Data Analysis (EDA)** menggunakan dataset Spotify. Proses yang dilakukan meliputi pemahaman struktur data, pemeriksaan kualitas, pembersihan, transformasi, integrasi, dan validasi data.

Seluruh proses dikerjakan menggunakan **Python** melalui **Jupyter Notebook**. Output utamanya adalah dataset pada tingkat lagu yang sudah dibersihkan dan siap dianalisis.

## Tujuan

- Memahami struktur dataset dan hubungan antarvariabel.
- Mengidentifikasi masalah kualitas data, seperti *missing value*, duplikasi, nilai tidak valid, dan *outlier*.
- Melakukan pembersihan dan transformasi data.
- Mengintegrasikan data menjadi dataset dengan satu baris untuk setiap lagu.
- Membandingkan metode *preprocessing* dan melihat pengaruhnya terhadap hasil analisis.
- Memastikan hasil pengolahan data melalui validasi otomatis.
- Menganalisis hubungan popularitas lagu dengan fitur audio, genre playlist, dan durasi.

## Dataset

### Sumber Data

Dataset yang digunakan adalah `spotify_songs.csv` dari **Final Project Dataset Repository (Spotify Genre Data)**. Data tersebut berasal dari proyek TidyTuesday edisi Januari 2020 yang mengumpulkan data melalui Spotify API.

| Informasi | Jumlah |
|---|---:|
| File sumber | 1 |
| Baris awal | 32.833 |
| Kolom | 23 |
| Lagu unik (`track_id`) | 28.356 |
| Playlist unik (`playlist_id`) | 471 |
| Album unik (`track_album_id`) | 22.545 |

### Unit Observasi

Satu baris merepresentasikan **satu lagu dalam satu playlist dan satu subgenre**. Karena satu lagu dapat muncul di beberapa playlist, `track_id` tidak dapat dijadikan kunci unik untuk setiap baris.

Kunci unik pada data awal merupakan kombinasi `track_id`, `playlist_id`, dan `playlist_subgenre`. Untuk analisis tingkat lagu, data diringkas sehingga setiap `track_id` hanya memiliki satu baris.

### Variabel Utama

| Variabel | Keterangan |
|---|---|
| `track_id` | ID lagu |
| `track_name` | Judul lagu |
| `track_artist` | Nama artis |
| `track_popularity` | Skor popularitas (0–100) |
| `track_album_release_date` | Tanggal rilis album |
| `playlist_id` | ID playlist |
| `playlist_genre` | Genre playlist |
| `playlist_subgenre` | Subgenre playlist |
| `danceability` | Tingkat kecocokan lagu untuk menari |
| `energy` | Tingkat energi lagu |
| `loudness` | Tingkat kekerasan suara (dB) |
| `speechiness` | Kandungan unsur ujaran pada audio |
| `acousticness` | Karakteristik akustik lagu |
| `instrumentalness` | Kemungkinan lagu tidak memiliki vokal |
| `liveness` | Kemungkinan audio berasal dari rekaman langsung |
| `valence` | Tingkat suasana positif atau ceria |
| `tempo` | Kecepatan lagu (BPM) |
| `duration_ms` | Durasi lagu dalam milidetik |

Keterangan variabel lainnya tersedia pada `output/data_dictionary.csv`.

## Pertanyaan Analisis

Analisis diarahkan untuk menjawab tiga pertanyaan berikut:

1. **Karakteristik audio:** Fitur audio apa yang paling berhubungan dengan popularitas lagu?
2. **Genre playlist:** Genre apa yang memiliki rata-rata popularitas tertinggi dan terendah?
3. **Durasi lagu:** Apakah lagu berdurasi lebih panjang cenderung memiliki popularitas lebih rendah?

Analisis berfokus pada pola dan hubungan antarvariabel, bukan untuk menyimpulkan hubungan sebab-akibat atau membangun model prediksi *machine learning*.

## Metodologi

Proses pengerjaan dibagi menjadi lima task (A–E). Ringkasan tahapan yang dijelaskan pada dokumentasi sumber adalah sebagai berikut.

### Task A Data Gathering and Understanding

Tahap awal dilakukan untuk memahami sumber dan struktur dataset, meliputi:

- Membaca data menggunakan `pandas`.
- Memeriksa ukuran data, nama kolom, contoh observasi, dan tipe data.
- Mengidentifikasi unit observasi, relasi antarentitas, serta kunci unik.
- Menyusun *data dictionary* dan pertanyaan analisis.
- Membuat diagram alur pengerjaan.

**Hasil:** diketahui bahwa satu baris merupakan satu lagu pada satu playlist dan subgenre, dengan kunci gabungan `track_id`, `playlist_id`, dan `playlist_subgenre`.

### Task B Data Quality Assessment

Pemeriksaan dilakukan sebelum data diubah, dengan temuan utama:

- **Missing value:** terdapat 5 baris tanpa identitas lagu (`track_name`, `track_artist`, dan `track_album_name`).
- **Duplikasi dan pengulangan:** tidak ditemukan baris yang identik sempurna. Sebanyak 4.477 `track_id` muncul lebih dari sekali karena lagu dapat masuk ke beberapa playlist.
- **Nilai tidak valid:** ditemukan 1 baris dengan `tempo = 0`, yaitu sebuah skit berdurasi 4 detik.
- **Konsistensi kategori:** enam genre dan 24 subgenre sudah menggunakan huruf kecil tanpa spasi berlebih.
- **Tipe data:** `track_album_release_date` masih berupa teks dengan format tanggal yang bervariasi.
- **Outlier:** diperiksa menggunakan metode IQR pada `duration_ms`, `tempo`, dan `loudness`.
- **Popularitas:** terdapat 2.703 baris (8,2%) dengan popularitas 0. Nilai ini dipertahankan karena belum dapat dipastikan sebagai kesalahan.

Temuan dan keputusan penanganan dicatat dalam `output/quality_issue_log.csv`.

### Task C Data Cleaning and Transformation

Tahap ini menerapkan keputusan berdasarkan hasil pemeriksaan kualitas data.

**1. Penanganan missing value dan perbandingan imputasi**

Lima baris tanpa identitas lagu dihapus. Eksperimen imputasi numerik dilakukan pada 10% nilai `danceability` yang dikosongkan secara acak dengan `random seed = 42`.

| Metode | MAE |
|---|---:|
| Mean | 0,1157 |
| Median | 0,1152 |
| Median per subgenre | **0,1004** |

Median per subgenre menghasilkan MAE paling rendah dan standar deviasi yang paling dekat dengan data asli.

**2. Pembersihan dan standardisasi**

Pembersihan dilakukan melalui fungsi `bersihkan_data()` agar proses dapat dijalankan kembali. Langkahnya meliputi:

- Menghapus 5 baris tanpa identitas lagu.
- Menghapus 1 baris dengan `tempo = 0`.
- Menghapus spasi berlebih dan menyeragamkan kategori.
- Mengubah `track_album_release_date` menjadi tipe `datetime`.
- Mengubah kode `mode` menjadi kategori minor dan mayor.
- Mempertahankan pengulangan lagu antarplaylist, nilai `loudness` di atas 0 dB, outlier yang masih masuk akal, dan popularitas 0.

Setelah proses ini, jumlah data menjadi **32.827 baris** dari 32.833 baris awal.

**3. Transformasi data**

Fungsi `tambah_fitur()` digunakan untuk membentuk variabel baru:

- `duration_min`: durasi lagu dalam menit.
- `release_year`: tahun rilis lagu.
- `release_decade`: kelompok dekade rilis.
- `kelompok_durasi`: kategori durasi lagu.

**4. Integrasi data**

Data dibagi menjadi dua tabel turunan:

- **Tabel informasi lagu:** memuat identitas lagu, artis, album, popularitas, dan fitur audio.
- **Tabel informasi playlist:** memuat jumlah playlist, jumlah genre, dan `genre_utama`.

Kedua tabel digabungkan menggunakan `track_id` dengan validasi relasi satu-ke-satu. Hasilnya adalah `df_songs` yang berisi **28.351 lagu unik dan 24 kolom**, tanpa missing value setelah penggabungan.

**5. Sensitivity analysis**

Tiga skenario dibandingkan untuk melihat pengaruh keputusan preprocessing:

1. Menggunakan setiap baris playlist sebagai observasi.
2. Menggunakan setiap lagu unik satu kali.
3. Menggunakan setiap lagu unik dengan menghapus lagu yang popularitasnya 0.

Hasilnya menunjukkan bahwa penghitungan per baris playlist menghasilkan rata-rata popularitas genre sekitar 2–4 poin lebih tinggi. Penghapusan popularitas 0 juga meningkatkan rata-rata sekitar 3–4,5 poin dan mengubah urutan genre teratas. Oleh karena itu, analisis utama menggunakan **satu baris per lagu** dan tetap mempertahankan popularitas 0.

### Task D Data Validation and Reproducibility

Tahap validasi dilakukan untuk memastikan hasil preprocessing sesuai aturan dan dapat direproduksi.

- **Validasi otomatis:** menjalankan 11 pemeriksaan dengan status `PASS` atau `FAIL`, termasuk pemeriksaan kolom, tipe data, rentang nilai, identitas lagu, kunci unik, dan hasil integrasi.
- **Perbandingan kualitas:** membandingkan *completeness*, *uniqueness*, *validity*, *consistency*, dan persentase tanggal bertipe `datetime` sebelum dan sesudah preprocessing.
- **Reproducibility:** menggunakan path relatif, mempertahankan file mentah, menyimpan hasil di folder `output/`, dan menggunakan seed 42 pada eksperimen acak.

> **Catatan:** Dokumentasi sumber yang diberikan terhenti pada penjelasan Task D bagian reproducibility. Detail lanjutan Task D dan hasil Task E tidak ditambahkan agar README ini tetap sesuai dengan informasi pada sumber.

## Tools

- **Python**
- **Jupyter Notebook**
- **Pandas**
- **NumPy**
- **Exploratory Data Analysis (EDA)**

## Output

Beberapa file output yang disebutkan dalam dokumentasi:

| File | Keterangan |
|---|---|
| `output/data_dictionary.csv` | Kamus variabel dataset |
| `output/quality_issue_log.csv` | Catatan temuan kualitas data dan keputusan penanganannya |
| `df_songs` | Dataset hasil integrasi pada tingkat lagu |

---

**Program Studi Sarjana Sains Data**  
**Institut Teknologi Sepuluh Nopember (ITS)**
