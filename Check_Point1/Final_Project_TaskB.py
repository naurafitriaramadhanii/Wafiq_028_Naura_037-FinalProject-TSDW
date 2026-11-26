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

**Interpretasi Hasil**
'''
Invalid Values: Untuk memeriksa nilai numerik berada dalam rentang yang valid sesuai data dictionary.
Inconsistent Categories: Untuk menemukan perbedaan penulisan kategori, seperti penggunaan huruf kapital dan spasi yang tidak konsisten.
Incorrect Data Types: Untuk memeriksa tipe data setiap kolom sesuai dengan karakteristik variabelnya, seperti numerik, teks, dan tanggal.
'''
