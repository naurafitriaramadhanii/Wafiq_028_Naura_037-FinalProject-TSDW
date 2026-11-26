# menggunakan google colab
# **Task A — Data Gathering and Understanding (10%)**
**Students must:**

- Load and inspect the selected dataset.
- Identify the unit of observation, variable types, identifiers, and relationships between tables.
- Report the number of observations, variables, and files.
- Create a data dictionary describing the variables and their expected values.
- Formulate three relevant analytical questions.
- Develop a workflow diagram illustrating the data preparation process.

import pandas as pd
import numpy as np
import os
from collections import Counter

df = pd.read_csv('spotify_songs.csv')
df.head()
df.shape
df.describe()

**2. Identify the Unit of Observation, Variable Types, Identifiers, and Relationships**
df.shape[0]
df['track_id'].nunique()
df['playlist_id'].nunique()
df['track_id'].value_counts().head(3)
top_track = df['track_id'].value_counts().index[0]
df[df['track_id'] == top_track][['track_id', 'track_name', 'track_artist', 'playlist_name', 'playlist_genre']]

numeric_cols = df.select_dtypes(include='number').columns.tolist()
numeric_cols

text_cols = df.select_dtypes(exclude='number').columns.tolist()
text_cols

**Klasifikasi variabel**

| Kelompok | Variabel | Skala |
|---|---|---|
| Identifier | `track_id`, `track_album_id`, `playlist_id` | Nominal (ID) |
| Atribut teks | `track_name`, `track_artist`, `track_album_name`, `playlist_name` | Nominal |
| Tanggal | `track_album_release_date` | Tanggal (tersimpan sebagai teks) |
| Kategorikal | `playlist_genre`, `playlist_subgenre`, `key`, `mode` | Nominal |
| Numerik diskret | `track_popularity` | Rasio |
| Numerik kontinu | `danceability`, `energy`, `loudness`, `speechiness`, `acousticness`, `instrumentalness`, `liveness`, `valence`, `tempo`, `duration_ms` | Rasio (`loudness` interval) |

`key` dan `mode` bertipe angka, tetapi sebenarnya kategori (kode nada dasar dan mayor/minor).

id_cols = ['track_id', 'track_album_id', 'playlist_id']
df[id_cols].nunique()

df.duplicated(['track_id', 'playlist_id']).sum()
  
df.groupby('track_id')['track_album_id'].nunique().max()
df.groupby('playlist_subgenre')['playlist_genre'].nunique().max()

df.groupby('track_id')['playlist_id'].nunique().max()
df.groupby('playlist_id')['track_id'].nunique().max() 

**3. Report the Number of Observations, Variables, and Files**
files = ['spotify_songs.csv']
print('Jumlah file       :', len(files))
print('Jumlah observasi  :', df.shape[0])
print('Jumlah variabel   :', df.shape[1])

**Ringkasan**

| Aspek | Jumlah |
|---|---|
| File | 1 (`spotify_songs.csv`) |
| Observasi | 32.833 baris |
| Variabel | 23 kolom |
