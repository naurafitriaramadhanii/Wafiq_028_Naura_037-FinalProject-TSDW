# by google colab
# **Task B — Data Quality Assessment (20%)

**Students must:**

- Quantify missing values and examine missingness patterns.
- Identify exact and potential duplicate records.
- Examine invalid values, inconsistent categories, and incorrect data types.
- Detect potential outliers using suitable techniques.
- Create a quality_issue_log.csv documenting problems, evidence, proposed treatments, and final decisions.
- Calculate at least four quantitative data quality indicators, where applicable.

**1. Quantify missing values and examine missingness patterns.**

# Count missing values in each column
missing_values = df.isnull().sum()

# Calculate percentage of missing values
missing_percentage = (missing_values / len(df)) * 100

# Create summary table
missing_summary = pd.DataFrame({
    'Missing Values': missing_values,
    'Percentage (%)': missing_percentage
})

print(missing_summary[missing_summary['Missing Values'] > 0])

**2. Identify exact and potential duplicate records**
  
# Count exact duplicate rows
exact_duplicates = df.duplicated().sum()

print("Exact Duplicate Records:", exact_duplicates)

# Count repeated track IDs
duplicate_track_id = df['track_id'].duplicated().sum()

print("Repeated Track IDs:", duplicate_track_id)

# Display examples
display(
    df[df['track_id'].duplicated(keep=False)]
    [['track_id', 'track_name', 'track_artist',
      'playlist_name']]
    .head(10)
)

# Check potential duplicates based on song identity
potential_duplicates = df.duplicated(
    subset=[
        'track_name',
        'track_artist',
        'track_album_name',
        'duration_ms'
    ]
).sum()

print("Potential Duplicate Records:", potential_duplicates)

# Check repeated tracks within the same playlist
duplicate_playlist = df.duplicated(
    subset=['track_id', 'playlist_id']
).sum()

print("Duplicate Track-Playlist Records:", duplicate_playlist)

**3. Examine invalid values, inconsistent categories, and incorrect data types.**

# 1. Check invalid numerical values

invalid_checks = {
    'track_popularity': (0, 100),
    'danceability': (0, 1),
    'energy': (0, 1),
    'key': (0, 11),
    'mode': (0, 1),
    'speechiness': (0, 1),
    'acousticness': (0, 1),
    'instrumentalness': (0, 1),
    'liveness': (0, 1),
    'valence': (0, 1),
    'tempo': (0, 239.44),
    'duration_ms': (4000, 517810)
}

for col, (lower, upper) in invalid_checks.items():
    invalid = df[
        (df[col] < lower) | (df[col] > upper)
    ]

    print(f'{col}: {len(invalid)} invalid values')

# 2. Check categorical values

categorical_cols = [
    'playlist_genre',
    'playlist_subgenre'
]

for col in categorical_cols:
    print(f'\nUnique values in {col}:')
    print(sorted(df[col].dropna().unique()))

    print(f'\nNumber of unique categories: {df[col].nunique()}')

# Check inconsistent text formatting

for col in categorical_cols:
    inconsistent = df[
        df[col].notna() &
        (
            (df[col] != df[col].str.strip()) |
            (df[col] != df[col].str.lower())
        )
    ]

    print(f'{col}: {len(inconsistent)} potentially inconsistent values')

# 3. Check data types

print("Current Data Types:")
print(df.dtypes)

# Expected data types
expected_types = {
    'track_id': 'object',
    'track_name': 'object',
    'track_artist': 'object',
    'track_popularity': 'int64',
    'track_album_id': 'object',
    'track_album_name': 'object',
    'track_album_release_date': 'object',
    'playlist_name': 'object',
    'playlist_id': 'object',
    'playlist_genre': 'object',
    'playlist_subgenre': 'object',
    'danceability': 'float64',
    'energy': 'float64',
    'key': 'int64',
    'loudness': 'float64',
    'mode': 'int64',
    'speechiness': 'float64',
    'acousticness': 'float64',
    'instrumentalness': 'float64',
    'liveness': 'float64',
    'valence': 'float64',
    'tempo': 'float64',
    'duration_ms': 'int64'
}

# Compare actual and expected data types
for col, expected in expected_types.items():
    actual = str(df[col].dtype)

    if actual == expected:
        status = 'Correct'
    else:
        status = 'Incorrect'

    print(f'{col}: {actual} - {status}')


**4. Detect potential outliers using suitable techniques.**

outlier_cols = [
    'track_popularity', 'danceability', 'energy', 'loudness', 'speechiness',
    'acousticness', 'instrumentalness', 'liveness', 'valence', 'tempo', 'duration_ms'
]

data = df
df = data
# METODE IQR
iqr_result = []

for col in outlier_cols:
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    n_out = ((df[col] < lower) | (df[col] > upper)).sum()
    iqr_result.append([col, lower, upper, n_out, n_out / len(df) * 100])

iqr_df = pd.DataFrame(
    iqr_result,
    columns=['Variable', 'Lower Bound', 'Upper Bound', 'IQR Outliers', 'IQR Outliers (%)']
).set_index('Variable')

iqr_df

# z score
z_scores = (df[outlier_cols] - df[outlier_cols].mean()) / df[outlier_cols].std()

z_df = (z_scores.abs() > 3).sum().to_frame('Z-score Outliers (|z|>3)')
z_df

#perbandingan dua metode
outlier_summary = iqr_df[['IQR Outliers', 'IQR Outliers (%)']].join(z_df)
outlier_summary.sort_values('IQR Outliers (%)', ascending=False)

import matplotlib.pyplot as plt
import seaborn as sns
fig, axes = plt.subplots(2, 3, figsize=(15, 8))

sns.boxplot(x=df['loudness'], ax=axes[0, 0])
sns.boxplot(x=df['tempo'], ax=axes[0, 1])
sns.boxplot(x=df['duration_ms'] / 60000, ax=axes[0, 2])
sns.boxplot(x=df['speechiness'], ax=axes[1, 0])
sns.boxplot(x=df['acousticness'], ax=axes[1, 1])
sns.boxplot(x=df['instrumentalness'], ax=axes[1, 2])

axes[0, 0].set_title('Loudness (dB)')
axes[0, 1].set_title('Tempo (BPM)')
axes[0, 2].set_title('Duration (minutes)')
axes[1, 0].set_title('Speechiness')
axes[1, 1].set_title('Acousticness')
axes[1, 2].set_title('Instrumentalness')

for ax in axes.flatten():
    ax.set_xlabel('')

plt.tight_layout()
plt.show()

df[df['tempo'] == 0][['track_name', 'track_artist', 'tempo', 'duration_ms']]

short_tracks = df[df['duration_ms'] < 60000]

print('Jumlah lagu < 1 menit:', len(short_tracks))
short_tracks[['track_name', 'track_artist', 'duration_ms']].sort_values('duration_ms').head(5)

df.nsmallest(5, 'loudness')[['track_name', 'track_artist', 'loudness', 'playlist_genre']]

**5. Create a quality_issue_log.csv documenting problems, evidence, proposed treatments, and final decisions.**
n = len(df)
missing_rows = df[['track_name', 'track_artist', 'track_album_name']].isnull().any(axis=1).sum()

exact_dup = df.duplicated().sum()
repeated_track = df['track_id'].duplicated().sum()
track_playlist_dup = df.duplicated(subset=['track_id', 'playlist_id']).sum()
song_dup_ids = df.drop_duplicates('track_id').duplicated(
    subset=['track_name', 'track_artist', 'track_album_name', 'duration_ms']
).sum()

# Playlist yang punya lebih dari satu genre / subgenre
playlist_check = df.groupby('playlist_id')[['playlist_genre', 'playlist_subgenre']].nunique()
multi_genre = (playlist_check['playlist_genre'] > 1).sum()
multi_subgenre = (playlist_check['playlist_subgenre'] > 1).sum()
inconsistent_ids = playlist_check[(playlist_check > 1).any(axis=1)].index
inconsistent_rows = df['playlist_id'].isin(inconsistent_ids).sum()

# Nilai mencurigakan dan outlier
zero_popularity = (df['track_popularity'] == 0).sum()
zero_tempo = (df['tempo'] == 0).sum()
short_duration = (df['duration_ms'] < 60000).sum()
instr_outliers = int(iqr_df.loc['instrumentalness', 'IQR Outliers'])
instr_pct = iqr_df.loc['instrumentalness', 'IQR Outliers (%)']

# Tipe data
partial_dates = (df['track_album_release_date'].str.len() < 10).sum()

def pct(x):
    return round(x / n * 100, 3)

log_rows = [
    ['Q01', 'track_name, track_artist, track_album_name', 'Missing values',
     f'{missing_rows} rows are empty in all three columns (all with track_popularity = 0)',
     missing_rows, pct(missing_rows),
     'Drop the rows (dropna) because the track cannot be identified or imputed',
     'Drop rows'],

    ['Q02', 'All columns', 'Exact duplicate rows',
     f'{exact_dup} fully identical rows',
     exact_dup, pct(exact_dup),
     'No treatment needed',
     'No action'],

    ['Q03', 'track_id', 'Repeated track IDs',
     f'{repeated_track} repeated IDs; the same track appears in several playlists',
     repeated_track, pct(repeated_track),
     'Keep in raw data; use drop_duplicates on track_id for track-level analysis',
     'Keep (not an error)'],

    ['Q04', 'track_id, playlist_id', 'Duplicate track-playlist records',
     f'{track_playlist_dup} repeated pairs; the copies differ only in playlist_genre / playlist_subgenre',
     track_playlist_dup, pct(track_playlist_dup),
     'drop_duplicates on (track_id, playlist_id), keep first',
     'Remove duplicates (executed in Task C)'],

    ['Q05', 'playlist_id, playlist_genre, playlist_subgenre', 'Inconsistent categories',
     f'{multi_genre} playlists have more than one genre and {multi_subgenre} have more than one subgenre',
     inconsistent_rows, pct(inconsistent_rows),
     'Assign one genre and subgenre per playlist using the most frequent value',
     'Standardize with the mode (executed in Task C)'],

    ['Q06', 'track_name, track_artist, track_album_name, duration_ms', 'Potential duplicate songs',
     f'{song_dup_ids} different track_ids describe the same song (same name, artist, album, duration)',
     song_dup_ids, pct(song_dup_ids),
     'Flag and review; may be re-releases of the same song',
     'Keep and flag (not removed automatically)'],

    ['Q07', 'track_popularity', 'Suspicious value (zero)',
     f'{zero_popularity} rows have popularity = 0, which may be a default value',
     zero_popularity, pct(zero_popularity),
     'Keep, then compare results with and without zero values',
     'Keep and test in sensitivity analysis (Task C5)'],

    ['Q08', 'tempo, duration_ms', 'Implausible value',
     f'{zero_tempo} track with tempo = 0 BPM and duration = 4000 ms (4 seconds)',
     zero_tempo, pct(zero_tempo),
     'Remove the record because both values are implausible for a song',
     'Drop row'],

    ['Q09', 'duration_ms', 'Outlier (very short tracks)',
     f'{short_duration} tracks are shorter than 1 minute',
     short_duration, pct(short_duration),
     'Keep; these are valid (intros, interludes, ambient tracks)',
     'Keep'],

    ['Q10', 'instrumentalness, speechiness, acousticness, liveness, loudness', 'Statistical outliers (skewed data)',
     f'IQR flags {instr_outliers} rows ({instr_pct:.2f}%) in instrumentalness alone; values stay within 0-1',
     instr_outliers, pct(instr_outliers),
     'Keep; use robust statistics (median, Spearman) instead of removing',
     'Keep'],

    ['Q11', 'track_album_release_date', 'Incorrect data type and mixed format',
     f'Stored as text; {partial_dates} dates are partial (YYYY or YYYY-MM)',
     partial_dates, pct(partial_dates),
     'Convert to datetime with pd.to_datetime(format="mixed")',
     'Convert (already done in Task A preprocessing)'],

    ['Q12', 'key, mode', 'Incorrect data type (semantic)',
     'Stored as integers but represent categories (pitch class, minor/major)',
     n, 100.0,
     'Treat as categorical in analysis; do not average',
     'Keep codes, treat as categorical'],
]

quality_issue_log = pd.DataFrame(
    log_rows,
    columns=['Issue_ID', 'Column', 'Problem', 'Evidence', 'Rows_Affected',
             'Percent_Affected', 'Proposed_Treatment', 'Final_Decision']
)

quality_issue_log.to_csv('quality_issue_log.csv', index=False)
quality_issue_log

pd.read_csv('quality_issue_log.csv').shape

**6. Calculate at least four quantitative data quality indicators, where applicable.**

# 1. Completeness: proporsi sel yang terisi
total_cells = df.shape[0] * df.shape[1]
completeness = (1 - df.isnull().sum().sum() / total_cells) * 100
completeness

# 2. Uniqueness: proporsi baris yang bukan duplikat track-playlist
uniqueness = (1 - df.duplicated(subset=['track_id', 'playlist_id']).sum() / len(df)) * 100
uniqueness

# 3. Validity: proporsi baris yang semua nilai numeriknya berada dalam rentang data dictionary
invalid_checks = {
    'track_popularity': (0, 100),
    'danceability': (0, 1),
    'energy': (0, 1),
    'key': (0, 11),
    'mode': (0, 1),
    'speechiness': (0, 1),
    'acousticness': (0, 1),
    'instrumentalness': (0, 1),
    'liveness': (0, 1),
    'valence': (0, 1),
    'tempo': (0, 239.44),
    'duration_ms': (4000, 517810)
}

valid_rows = pd.Series(True, index=df.index)
for col, (lower, upper) in invalid_checks.items():
    valid_rows = valid_rows & df[col].between(lower, upper)

validity = valid_rows.mean() * 100
validity

# 4. Consistency: proporsi baris yang playlist-nya hanya punya satu genre dan subgenre
consistency = (1 - df['playlist_id'].isin(inconsistent_ids).mean()) * 100
consistency

# 5. Plausibility: proporsi baris dengan tempo > 0 dan durasi minimal 1 menit
plausible_rows = (df['tempo'] > 0) & (df['duration_ms'] >= 60000)
plausibility = plausible_rows.mean() * 100
plausibility

# 6. Format consistency: proporsi tanggal rilis yang lengkap (YYYY-MM-DD)
format_consistency = (df['track_album_release_date'].str.len() == 10).mean() * 100
format_consistency

quality_indicators = pd.DataFrame({
    'Indicator': ['Completeness', 'Uniqueness', 'Validity', 'Consistency',
                  'Plausibility', 'Date Format Consistency'],
    'Definition': [
        'Filled cells / total cells',
        'Rows not duplicated on (track_id, playlist_id) / total rows',
        'Rows with all numeric values within valid range / total rows',
        'Rows of playlists with a single genre and subgenre / total rows',
        'Rows with tempo > 0 and duration >= 1 minute / total rows',
        'Release dates in full YYYY-MM-DD format / total rows'
    ],
    'Value (%)': [completeness, uniqueness, validity, consistency,
                  plausibility, format_consistency]
})

quality_indicators['Value (%)'] = quality_indicators['Value (%)'].round(3)
quality_indicators['Status'] = np.where(quality_indicators['Value (%)'] >= 99, 'Good', 'Needs attention')

quality_indicators

plt.figure(figsize=(9, 5))

sns.barplot(
    x=quality_indicators['Value (%)'],
    y=quality_indicators['Indicator']
)

plt.title('Data Quality Indicators')
plt.xlabel('Score (%)')
plt.ylabel('')
plt.xlim(90, 100.5)

plt.show()
  


**Interpretasi Hasil**
'''
Invalid Values: Untuk memeriksa nilai numerik berada dalam rentang yang valid sesuai data dictionary.
Inconsistent Categories: Untuk menemukan perbedaan penulisan kategori, seperti penggunaan huruf kapital dan spasi yang tidak konsisten.
Incorrect Data Types: Untuk memeriksa tipe data setiap kolom sesuai dengan karakteristik variabelnya, seperti numerik, teks, dan tanggal.
'''
