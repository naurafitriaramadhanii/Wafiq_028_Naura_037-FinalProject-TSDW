"""
Task A — Data Gathering and Understanding (10%)

Isi:
  1. Load and inspect the selected dataset
  2. Identify unit of observation, variable types, identifiers, relationships
  3. Report number of observations, variables, and files
  4. Create a data dictionary
  5. Formulate three analytical questions
  6. Workflow diagram + data preparation process

Input  : spotify_songs.csv
Output : spotify_data_dictionary.csv, spotify_data_workflow.png, spotify_songs_cleaned.csv
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.patches import FancyBboxPatch

try:
    from IPython.display import display
except ImportError:  # dijalankan sebagai script biasa
    display = print

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)


# =============================================================================
# 1. Load and inspect the selected dataset
# =============================================================================
df = pd.read_csv("spotify_songs.csv")

print(df.head())
print("\nShape:", df.shape)
print("\nColumns:", df.columns.tolist())
print()
df.info()
print()
print(df.describe())
print("\nMissing values per kolom:")
print(df.isna().sum())

# Temuan:
# Data berdimensi 32.833 baris x 23 kolom, dan tidak memiliki duplikat data.
# track_name, track_artist, track_album_name masing-masing punya 5 missing
# value (0,015%). Fitur audio berada di rentang wajar. Nilai ekstrem yang
# perlu dicek di Task B: loudness min -46,4 dB, tempo min 0, duration_ms
# min 4.000 ms.


# =============================================================================
# 2. Identify the Unit of Observation, Variable Types, Identifiers,
#    and Relationships
# =============================================================================
print("\nJumlah baris           :", df.shape[0])
print("track_id unik          :", df["track_id"].nunique())
print("playlist_id unik       :", df["playlist_id"].nunique())

print("\nTrack_id yang paling sering muncul:")
print(df["track_id"].value_counts().head(3))

top_track = df["track_id"].value_counts().index[0]
display(
    df[df["track_id"] == top_track][
        ["track_id", "track_name", "track_artist", "playlist_name", "playlist_genre"]
    ]
)

numeric_cols = df.select_dtypes(include="number").columns.tolist()
text_cols = df.select_dtypes(exclude="number").columns.tolist()
print("\nKolom numerik:", numeric_cols)
print("Kolom non-numerik:", text_cols)

# Klasifikasi variabel
# | Kelompok         | Variabel                                                                 | Skala                      |
# |------------------|--------------------------------------------------------------------------|----------------------------|
# | Identifier       | track_id, track_album_id, playlist_id                                     | Nominal (ID)               |
# | Atribut teks     | track_name, track_artist, track_album_name, playlist_name                 | Nominal                    |
# | Tanggal          | track_album_release_date                                                  | Tanggal (tersimpan teks)   |
# | Kategorikal      | playlist_genre, playlist_subgenre, key, mode                              | Nominal                    |
# | Numerik diskret  | track_popularity                                                          | Rasio                      |
# | Numerik kontinu  | danceability, energy, loudness, speechiness, acousticness,                | Rasio (loudness: interval) |
# |                  | instrumentalness, liveness, valence, tempo, duration_ms                   |                            |
#
# key dan mode bertipe angka, tetapi sebenarnya kategori (kode nada dasar
# dan mayor/minor).

id_cols = ["track_id", "track_album_id", "playlist_id"]
print("\nJumlah nilai unik per identifier:")
print(df[id_cols].nunique())

print("\nDuplikat (track_id, playlist_id):", df.duplicated(["track_id", "playlist_id"]).sum())

# --- Relasi ---
# Apakah satu lagu hanya punya satu album?
print("\nMaks. album per lagu       :", df.groupby("track_id")["track_album_id"].nunique().max())

# Apakah satu subgenre hanya masuk satu genre?
print("Maks. genre per subgenre   :", df.groupby("playlist_subgenre")["playlist_genre"].nunique().max())

# Berapa playlist per lagu, dan lagu per playlist? (many-to-many bila > 1)
print("Maks. playlist per lagu    :", df.groupby("track_id")["playlist_id"].nunique().max())
print("Maks. lagu per playlist    :", df.groupby("playlist_id")["track_id"].nunique().max())

# Temuan:
# Setiap baris = satu kemunculan lagu dalam sebuah playlist.
# Dataset: 32.833 baris, 28.356 lagu unik, 471 playlist.
#
# Relasi antar data:
#   - Lagu-album       : many-to-one (maks. 1)
#   - Subgenre-genre   : many-to-one (maks. 1)
#   - Lagu-playlist    : many-to-many (maks. 8 playlist per lagu, 100 lagu per playlist)
#
# track_id BUKAN primary key. Seharusnya (track_id, playlist_id) digabung
# jadi composite key. Analisis tingkat lagu harus drop duplikat track_id dulu.


# =============================================================================
# 3. Report the Number of Observations, Variables, and Files
# =============================================================================
files = ["spotify_songs.csv"]
print("\nJumlah file       :", len(files))
print("Jumlah observasi  :", df.shape[0])
print("Jumlah variabel   :", df.shape[1])

# Ringkasan:
# | Aspek     | Jumlah                |
# |-----------|-----------------------|
# | File      | 1 (spotify_songs.csv) |
# | Observasi | 32.833 baris          |
# | Variabel  | 23 kolom              |
#
# Tabel ini masih denormalisasi karena info lagu, album, dan playlist
# jadi satu.


# =============================================================================
# 4. Create a data dictionary describing the variables and expected values
# =============================================================================
data_dictionary = {
    "track_id": ["String", "Unique identifier of the track", "Alphanumeric ID"],
    "track_name": ["String", "Name of the song", "Text"],
    "track_artist": ["String", "Name of the artist", "Text"],
    "track_popularity": ["Integer", "Popularity score of the track", "0–100"],
    "track_album_id": ["String", "Unique identifier of the album", "Alphanumeric ID"],
    "track_album_name": ["String", "Name of the album", "Text"],
    "track_album_release_date": ["String", "Album release date", "YYYY-MM-DD or partial date"],
    "playlist_name": ["String", "Name of the playlist", "Text"],
    "playlist_id": ["String", "Unique identifier of the playlist", "Alphanumeric ID"],
    "playlist_genre": ["Categorical", "Main music genre", "EDM, Latin, Pop, R&B, Rap, Rock"],
    "playlist_subgenre": ["Categorical", "Specific music genre", "24 different subgenres"],
    "danceability": ["Float", "Suitability of a track for dancing", "0–1"],
    "energy": ["Float", "Intensity and activity of a track", "0–1"],
    "key": ["Integer", "Musical key of the track", "0–11"],
    "loudness": ["Float", "Overall loudness in decibels", "Approximately -46.448 to 1.275"],
    "mode": ["Integer", "Musical modality", "0 = Minor, 1 = Major"],
    "speechiness": ["Float", "Presence of spoken words", "0–1"],
    "acousticness": ["Float", "Confidence that a track is acoustic", "0–1"],
    "instrumentalness": ["Float", "Likelihood of no vocals", "0–1"],
    "liveness": ["Float", "Likelihood of live performance", "0–1"],
    "valence": ["Float", "Musical positivity or happiness", "0–1"],
    "tempo": ["Float", "Estimated tempo in BPM", "0–239.44"],
    "duration_ms": ["Integer", "Track duration in milliseconds", "4,000–517,810"],
}

# Convert dictionary into DataFrame
dictionary_df = pd.DataFrame.from_dict(
    data_dictionary,
    orient="index",
    columns=["Data Type", "Description", "Expected Values"],
)
dictionary_df.index.name = "Variable"

display(dictionary_df)
dictionary_df.to_csv("spotify_data_dictionary.csv")

# Temuan:
# Memuat 23 variabel (identifier, teks, tanggal, kategorikal, numerik).
# key dan mode berupa angka tetapi sebenarnya kategorikal. Rentang tempo
# dan duration_ms diambil dari min-max data, bukan dari domain.


# =============================================================================
# 5. Formulate three relevant analytical questions
# =============================================================================

# ---- Q1. Relationship between audio features and song popularity ----
# key & mode tidak dipakai karena sebenarnya kategorikal,
# duration dibahas di pertanyaan 3
audio_features = [
    "danceability", "energy", "loudness", "speechiness",
    "acousticness", "instrumentalness", "liveness", "valence", "tempo",
]

audio_corr = (
    df[audio_features + ["track_popularity"]]
    .corr()["track_popularity"]
    .drop("track_popularity")
    .sort_values(ascending=False)
)
print("\nKorelasi audio feature vs track_popularity:")
print(audio_corr)

plt.figure(figsize=(9, 6))
sns.barplot(x=audio_corr.values, y=audio_corr.index)
plt.title("Correlation of Audio Features with Track Popularity")
plt.xlabel("Pearson Correlation")
plt.ylabel("Audio Feature")
plt.axvline(0, color="black", linewidth=0.8)
plt.show()

# ---- Q2. Track popularity by genre and sub-genre ----
genre_popularity = (
    df.groupby("playlist_genre")["track_popularity"].mean().sort_values(ascending=False)
)
print("\nRata-rata popularitas per genre:")
print(genre_popularity)

plt.figure(figsize=(10, 6))
sns.barplot(x=genre_popularity.index, y=genre_popularity.values)
plt.title("Average Track Popularity by Genre")
plt.xlabel("Music Genre")
plt.ylabel("Average Popularity")
plt.xticks(rotation=45)
plt.show()

subgenre_popularity = (
    df.groupby("playlist_subgenre")["track_popularity"].mean().sort_values(ascending=False)
)

plt.figure(figsize=(12, 7))
sns.barplot(x=subgenre_popularity.values, y=subgenre_popularity.index)
plt.title("Average Track Popularity by Subgenre")
plt.xlabel("Average Popularity")
plt.ylabel("Subgenre")
plt.show()

# ---- Q3. Song duration vs track popularity ----
duration_minutes = df["duration_ms"] / 60000  # ms -> menit

correlation = pd.DataFrame(
    {"duration_minutes": duration_minutes, "track_popularity": df["track_popularity"]}
).corr()
print("\nKorelasi durasi vs popularitas:")
print(correlation)

plt.figure(figsize=(9, 6))
sns.scatterplot(x=duration_minutes, y=df["track_popularity"], alpha=0.4)
plt.title("Song Duration vs Track Popularity")
plt.xlabel("Duration (Minutes)")
plt.ylabel("Track Popularity")
plt.show()

# Summary:
# Q1: Semua fitur audio berkorelasi lemah dengan popularitas (|r| < 0,15).
#     Tertinggi acousticness (+0,085) dan instrumentalness (-0,150). Tidak
#     ada prediktor tunggal yang kuat, dan korelasi tidak berarti sebab-akibat.
# Q2: Pop (47,7) dan latin (47,0) tertinggi, EDM (34,8) terendah. Selisih
#     antar-subgenre lebih besar (post-teen pop 56,8 vs progressive electro
#     house 26,9), jadi variasi lebih terlihat di level subgenre.
# Q3: Durasi dan popularitas berkorelasi lemah negatif (-0,144). Lagu yang
#     lebih panjang sedikit kurang populer, tetapi sebarannya lebar.


# =============================================================================
# 6. Develop a workflow diagram illustrating the data preparation process
# =============================================================================
fig, ax = plt.subplots(figsize=(10, 12))
ax.set_xlim(0, 10)
ax.set_ylim(0, 14)
ax.axis("off")

steps = [
    ("1. Data Collection", "Import spotify_songs.csv"),
    ("2. Data Understanding", "Inspect rows, columns, and data types"),
    ("3. Data Quality Assessment", "Check missing values, duplicates, and invalid values"),
    ("4. Data Cleaning", "Handle missing values and check duplicates"),
    ("5. Data Transformation", "Convert duration and standardize data formats"),
    ("6. Data Validation", "Verify data types and expected value ranges"),
    ("7. Cleaned Dataset", "Dataset ready for Exploratory Data Analysis"),
]
positions = [12.5, 10.7, 8.9, 7.1, 5.3, 3.5, 1.7]

for i, (title, description) in enumerate(steps):
    y = positions[i]

    box = FancyBboxPatch(
        (1.5, y - 0.45), 7, 0.9,
        boxstyle="round,pad=0.15",
        edgecolor="black",
        facecolor="lightblue" if i < 6 else "lightgreen",
    )
    ax.add_patch(box)

    ax.text(5, y + 0.12, title, ha="center", va="center", fontsize=11, fontweight="bold")
    ax.text(5, y - 0.18, description, ha="center", va="center", fontsize=9)

    if i < len(steps) - 1:
        ax.annotate(
            "",
            xy=(5, positions[i + 1] + 0.5),
            xytext=(5, y - 0.5),
            arrowprops=dict(arrowstyle="->", lw=1.5, color="black"),
        )

plt.title("Spotify Dataset - Data Preparation Workflow", fontsize=14, fontweight="bold", pad=20)
plt.tight_layout()
plt.savefig("spotify_data_workflow.png", dpi=300, bbox_inches="tight")
plt.show()


# ---- Data preprocessing process (sesuai workflow) ----
# 1. Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# 2. Check duplicate rows
print("\nDuplicate Rows:", df.duplicated().sum())

# 3. Handle missing values
df_clean = df.dropna(subset=["track_name", "track_artist", "track_album_name"]).copy()

# 4. Convert duration into minutes
df_clean["duration_minutes"] = df_clean["duration_ms"] / 60000

# 5. Convert release date
df_clean["release_date"] = pd.to_datetime(
    df_clean["track_album_release_date"], format="mixed", errors="coerce"
)

# 6. Validate numerical values
print("\nData Validation:")
print(df_clean.describe())

# 7. Check remaining missing values
print("\nRemaining Missing Values:")
print(df_clean.isnull().sum())

# 8. Save cleaned dataset
df_clean.to_csv("spotify_songs_cleaned.csv", index=False)
print("\nData preparation completed!")

# Cek ulang hasil simpan
data = pd.read_csv("spotify_songs_cleaned.csv")
print(data.describe())
print(data.isnull().sum())
