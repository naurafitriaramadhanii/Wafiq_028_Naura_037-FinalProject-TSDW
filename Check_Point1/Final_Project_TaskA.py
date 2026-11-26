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

**4. Create a data dictionary describing the variables and their expected values.**
data_dictionary = {
    'track_id': ['String', 'Unique identifier of the track', 'Alphanumeric ID'],
    'track_name': ['String', 'Name of the song', 'Text'],
    'track_artist': ['String', 'Name of the artist', 'Text'],
    'track_popularity': ['Integer', 'Popularity score of the track', '0–100'],
    'track_album_id': ['String', 'Unique identifier of the album', 'Alphanumeric ID'],
    'track_album_name': ['String', 'Name of the album', 'Text'],
    'track_album_release_date': ['String', 'Album release date', 'YYYY-MM-DD or partial date'],
    'playlist_name': ['String', 'Name of the playlist', 'Text'],
    'playlist_id': ['String', 'Unique identifier of the playlist', 'Alphanumeric ID'],
    'playlist_genre': ['Categorical', 'Main music genre', 'EDM, Latin, Pop, R&B, Rap, Rock'],
    'playlist_subgenre': ['Categorical', 'Specific music genre', '24 different subgenres'],
    'danceability': ['Float', 'Suitability of a track for dancing', '0–1'],
    'energy': ['Float', 'Intensity and activity of a track', '0–1'],
    'key': ['Integer', 'Musical key of the track', '0–11'],
    'loudness': ['Float', 'Overall loudness in decibels', 'Approximately -46.448 to 1.275'],
    'mode': ['Integer', 'Musical modality', '0 = Minor, 1 = Major'],
    'speechiness': ['Float', 'Presence of spoken words', '0–1'],
    'acousticness': ['Float', 'Confidence that a track is acoustic', '0–1'],
    'instrumentalness': ['Float', 'Likelihood of no vocals', '0–1'],
    'liveness': ['Float', 'Likelihood of live performance', '0–1'],
    'valence': ['Float', 'Musical positivity or happiness', '0–1'],
    'tempo': ['Float', 'Estimated tempo in BPM', '0–239.44'],
    'duration_ms': ['Integer', 'Track duration in milliseconds', '4,000–517,810']
}

# Convert dictionary into DataFrame
dictionary_df = pd.DataFrame.from_dict(
    data_dictionary,
    orient='index',
    columns=['Data Type', 'Description', 'Expected Values']
)

dictionary_df.index.name = 'Variable'

# Display data dictionary
display(dictionary_df)

# Save as CSV
dictionary_df.to_csv('spotify_data_dictionary.csv')

**5. Formulate three relevant analytical questions**

#1. Relationship Between Audio Features and Song Popularity
import matplotlib.pyplot as plt
import seaborn as sns

# Convert duration from milliseconds to minutes
df['duration_minutes'] = df['duration_ms'] / 60000

# Calculate correlation
correlation = df[
    ['duration_minutes', 'track_popularity']
].corr()

print(correlation)

# Scatter plot
plt.figure(figsize=(9, 6))

sns.scatterplot(
    data=df,
    x='duration_minutes',
    y='track_popularity',
    alpha=0.4
)

plt.title('Song Duration vs Track Popularity')
plt.xlabel('Duration (Minutes)')
plt.ylabel('Track Popularity')

plt.show()

#2. Comparison Track Popularity by Genre and Sub-genre
  #Genre
# Calculate average popularity by genre
genre_popularity = df.groupby(
    'playlist_genre'
)['track_popularity'].mean().sort_values(ascending=False)

print(genre_popularity)

# Visualization
plt.figure(figsize=(10, 6))

sns.barplot(
    x=genre_popularity.index,
    y=genre_popularity.values
)

plt.title('Average Track Popularity by Genre')
plt.xlabel('Music Genre')
plt.ylabel('Average Popularity')
plt.xticks(rotation=45)

plt.show()

#Subgenre
subgenre_popularity = df.groupby(
    'playlist_subgenre'
)['track_popularity'].mean().sort_values(ascending=False)

plt.figure(figsize=(12, 7))

sns.barplot(
    x=subgenre_popularity.values,
    y=subgenre_popularity.index
)

plt.title('Average Track Popularity by Subgenre')
plt.xlabel('Average Popularity')
plt.ylabel('Subgenre')

plt.show()

#3. Relationship between Song Duration vs Track Popularity
# Convert duration from milliseconds to minutes
df['duration_minutes'] = df['duration_ms'] / 60000

# Calculate correlation
correlation = df[
    ['duration_minutes', 'track_popularity']
].corr()

print(correlation)

# Scatter plot
plt.figure(figsize=(9, 6))

sns.scatterplot(
    data=df,
    x='duration_minutes',
    y='track_popularity',
    alpha=0.4
)

plt.title('Song Duration vs Track Popularity')
plt.xlabel('Duration (Minutes)')
plt.ylabel('Track Popularity')

plt.show()

**6. Develop a workflow diagram illustrating the data preparation process.**

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

# Create figure
fig, ax = plt.subplots(figsize=(10, 12))

ax.set_xlim(0, 10)
ax.set_ylim(0, 14)

# Hide axes
ax.axis('off')

# Workflow steps
steps = [
    ('1. Data Collection',
     'Import spotify_songs.csv'),

    ('2. Data Understanding',
     'Inspect rows, columns, and data types'),

    ('3. Data Quality Assessment',
     'Check missing values, duplicates, and invalid values'),

    ('4. Data Cleaning',
     'Handle missing values and check duplicates'),

    ('5. Data Transformation',
     'Convert duration and standardize data formats'),

    ('6. Data Validation',
     'Verify data types and expected value ranges'),

    ('7. Cleaned Dataset',
     'Dataset ready for Exploratory Data Analysis')
]

# Vertical positions
positions = [12.5, 10.7, 8.9, 7.1, 5.3, 3.5, 1.7]

for i, (title, description) in enumerate(steps):

    y = positions[i]

    # Create box
    box = FancyBboxPatch(
        (1.5, y - 0.45),
        7,
        0.9,
        boxstyle="round,pad=0.15",
        edgecolor='black',
        facecolor='lightblue' if i < 6 else 'lightgreen'
    )

    ax.add_patch(box)

    # Add title
    ax.text(
        5, y + 0.12,
        title,
        ha='center',
        va='center',
        fontsize=11,
        fontweight='bold'
    )

    # Add description
    ax.text(
        5, y - 0.18,
        description,
        ha='center',
        va='center',
        fontsize=9
    )

    # Add arrows
    if i < len(steps) - 1:
        ax.annotate(
            '',
            xy=(5, positions[i+1] + 0.5),
            xytext=(5, y - 0.5),
            arrowprops=dict(
                arrowstyle='->',
                lw=1.5,
                color='black'
            )
        )

plt.title(
    'Spotify Dataset - Data Preparation Workflow',
    fontsize=14,
    fontweight='bold',
    pad=20
)

plt.tight_layout()

plt.savefig(
    'spotify_data_workflow.png',
    dpi=300,
    bbox_inches='tight'
)

plt.show()

#Data Prepocession Process
# 1. Check missing values
print("Missing Values:")
print(df.isnull().sum())

# 2. Check duplicate rows
print("\nDuplicate Rows:", df.duplicated().sum())

# 3. Handle missing values
df_clean = df.dropna(
    subset=['track_name', 'track_artist', 'track_album_name']
).copy()

# 4. Convert duration into minutes
df_clean['duration_minutes'] = (
    df_clean['duration_ms'] / 60000
)

# 5. Convert release date
df_clean['release_date'] = pd.to_datetime(
    df_clean['track_album_release_date'],
    errors='coerce'
)

# 6. Validate numerical values
print("\nData Validation:")
print(df_clean.describe())

# 7. Check remaining missing values
print("\nRemaining Missing Values:")
print(df_clean.isnull().sum())

# 8. Save cleaned dataset
df_clean.to_csv(
    'spotify_songs_cleaned.csv',
    index=False
)

print("\nData preparation completed!")

print(data.isnull().sum())

#data sudah melakukan prepocession dan bersih
