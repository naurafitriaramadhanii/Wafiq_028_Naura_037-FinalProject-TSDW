import pandas as pd

def tambah_fitur(data):
    data = data.copy()
    data["duration_min"] = data["duration_ms"] / 60000                              # 1
    data["release_year"] = data["track_album_release_date"].dt.year               # 2
    data["release_decade"] = (data["release_year"] // 10) * 10                    # 2
    data["kelompok_durasi"] = pd.cut(data["duration_min"],                        # 3
                                     bins=[0, 3, 4, 5, 100],
                                     labels=["< 3 menit", "3-4 menit", "4-5 menit", "> 5 menit"])
    return data


kolom_lagu = ["track_id", "track_name", "track_artist", "track_album_name", "track_popularity",
              "danceability", "energy", "key", "loudness", "mode", "speechiness", "acousticness",
              "instrumentalness", "liveness", "valence", "tempo", "duration_ms", "duration_min",
              "release_year", "release_decade", "kelompok_durasi"]

def buat_tabel_lagu(data):
    # Tabel A: info lagu (sama di setiap baris lagu yang sama, cukup ambil yang pertama)
    tabel_a = data[kolom_lagu].drop_duplicates("track_id")

    # Tabel B: info playlist per lagu (grouping & aggregation)
    tabel_b = data.groupby("track_id").agg(
        jumlah_playlist=("playlist_id", "nunique"),
        jumlah_genre=("playlist_genre", "nunique"),
        genre_utama=("playlist_genre", lambda s: s.mode().iloc[0]),   # genre paling sering
    ).reset_index()

    # Gabungkan; validate memastikan relasinya satu-ke-satu
    return tabel_a.merge(tabel_b, on="track_id", how="inner", validate="one_to_one")
