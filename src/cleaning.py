import pandas as pd

kolom_identitas = ["track_name", "track_artist", "track_album_name"]

def bersihkan_data(data_mentah):
    data = data_mentah.copy()

    # 1. Hapus baris tanpa identitas lagu (Q01)
    data = data.dropna(subset=["track_name", "track_artist", "track_album_name"])

    # 2. Hapus tempo 0: skit 4 detik, bukan lagu (Q06)
    data = data[data["tempo"] > 0]

    # 3. Rapikan teks: buang spasi di awal/akhir
    for kolom in ["track_name", "track_artist", "track_album_name", "playlist_name"]:
        data[kolom] = data[kolom].str.strip()

    # 4. Standardisasi kategori: huruf kecil & tanpa spasi (Q10)
    for kolom in ["playlist_genre", "playlist_subgenre"]:
        data[kolom] = data[kolom].str.strip().str.lower()

    # 5. Ubah tipe tanggal; tanggal "2012" dibaca sebagai 2012-01-01 (Q11, Q12)
    data["track_album_release_date"] = pd.to_datetime(data["track_album_release_date"], format="mixed")

    # 6. Ubah mode dari angka menjadi label (Q13)
    data["mode"] = data["mode"].map({0: "minor", 1: "mayor"})

    # 7. Duplikat: tidak ada yang dihapus. Kunci baris = lagu + playlist + subgenre (Q03, Q04, Q05)
    return data.reset_index(drop=True)
