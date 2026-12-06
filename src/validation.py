import numpy as np
import pandas as pd

def hitung_outlier_iqr(data, kolom):
    q1, q3 = data[kolom].quantile([0.25, 0.75])
    iqr = q3 - q1
    return (data[kolom] < q1 - 1.5 * iqr) | (data[kolom] > q3 + 1.5 * iqr)


FITUR_0_1 = ["danceability", "energy", "speechiness", "acousticness", "instrumentalness", "liveness", "valence"]

def indikator_kualitas(data):
    lengkap = data.notna().sum().sum() / data.size * 100
    unik = (1 - data.duplicated(["track_id", "playlist_id", "playlist_subgenre"]).mean()) * 100
    valid = (data["track_popularity"].between(0, 100)
             & data[FITUR_0_1].apply(lambda s: s.between(0, 1)).all(axis=1)
             & (data["tempo"] > 0) & (data["duration_ms"] > 0)).mean() * 100
    konsisten = (data["playlist_genre"] == data["playlist_genre"].str.strip().str.lower()).mean() * 100
    tanggal_ok = pd.api.types.is_datetime64_any_dtype(data["track_album_release_date"]) * 100
    return pd.Series({
        "Completeness (% sel terisi)": round(lengkap, 4),
        "Uniqueness (% baris unik pada kunci)": round(unik, 4),
        "Validity (% baris sesuai rentang)": round(valid, 4),
        "Consistency (% genre rapi)": round(konsisten, 4),
        "Tanggal bertipe datetime (%)": tanggal_ok,
    })


def jalankan_validasi(clean, songs):
    cek = [
        ("Kolom wajib tersedia",
         {"track_id", "track_popularity", "playlist_genre", "duration_min", "release_year"}.issubset(clean.columns)),
        ("Tanggal rilis bertipe datetime",
         pd.api.types.is_datetime64_any_dtype(clean["track_album_release_date"])),
        ("Popularitas di rentang 0-100",
         clean["track_popularity"].between(0, 100).all()),
        ("Fitur audio di rentang 0-1",
         clean[FITUR_0_1].apply(lambda s: s.between(0, 1)).all().all()),
        ("Tempo dan durasi lebih dari 0",
         ((clean["tempo"] > 0) & (clean["duration_ms"] > 0)).all()),
        ("Identitas lagu tidak kosong",
         clean[["track_name", "track_artist", "track_album_name"]].notna().all().all()),
        ("Kunci lagu+playlist+subgenre unik",
         not clean.duplicated(["track_id", "playlist_id", "playlist_subgenre"]).any()),
        ("track_id unik di tabel per lagu",
         songs["track_id"].is_unique),
        ("duration_min konsisten dengan duration_ms",
         np.allclose(clean["duration_min"] * 60000, clean["duration_ms"])),
        ("Tahun rilis masuk akal (1900-2020)",
         clean["release_year"].between(1900, 2020).all()),
        ("Integrasi: jumlah baris = jumlah lagu unik",
         len(songs) == clean["track_id"].nunique()),
    ]
    return pd.DataFrame([(nama, "PASS" if lolos else "FAIL") for nama, lolos in cek],
                        columns=["Pengecekan", "Hasil"])
