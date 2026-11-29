"""
Task C — Data Cleaning and Transformation (25%)

  C1. Missing-data treatment (+ controlled missingness experiment)
  C2. Cleaning and standardization (reusable pipeline clean_spotify)
  C3. Data transformation (8 jenis operasi)
  C4. Data integration (dua tabel turunan)
  C5. Sensitivity analysis

Input  : spotify_songs.csv
Output : spotify_songs_task_c_cleaned.csv, spotify_songs_transformed.csv,
         spotify_integrated.csv, spotify_track_summary.csv,
         spotify_playlist_summary.csv, cleaning_log_task_c.csv
"""

import re
import unicodedata

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import spearmanr, kruskal
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import KNNImputer, IterativeImputer
from sklearn.linear_model import BayesianRidge
from sklearn.preprocessing import StandardScaler, MinMaxScaler

try:
    from IPython.display import display
except ImportError:  # dijalankan sebagai script biasa
    display = print

pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", None)
pd.set_option("display.width", 200)


# =============================================================================
# C1. Missing-Data Treatment
# =============================================================================
raw = pd.read_csv("spotify_songs.csv")
ID_TEXT_COLS = ["track_name", "track_artist", "track_album_name"]
print("raw shape:", raw.shape)

# ---- Pola missingness ----
miss_rows = raw[raw[ID_TEXT_COLS].isna().any(axis=1)]
display(miss_rows[["track_id", "track_name", "track_artist", "track_album_name",
                   "playlist_name", "playlist_genre", "track_popularity"]])

print("Jumlah kolom identitas yang kosong per baris:",
      raw.loc[miss_rows.index, ID_TEXT_COLS].isna().sum(axis=1).tolist())

known = raw.dropna(subset=ID_TEXT_COLS)
print("track_id yang punya baris lengkap lain      :",
      miss_rows["track_id"].isin(known["track_id"]).sum(), "dari", len(miss_rows))
print("track_album_id yang punya baris lengkap lain:",
      miss_rows["track_album_id"].isin(known["track_album_id"]).sum(), "dari", len(miss_rows))

cmp = pd.DataFrame({
    "baris missing": [(miss_rows["track_popularity"] == 0).mean() * 100,
                      miss_rows["track_popularity"].mean(), len(miss_rows)],
    "baris lengkap": [(known["track_popularity"] == 0).mean() * 100,
                      known["track_popularity"].mean(), len(known)],
}, index=["% popularity = 0", "mean popularity", "jumlah baris"]).round(2)
display(cmp)


# ---- Perbandingan strategi pada track_artist ----
def strat_drop(d):
    """S1 - Listwise deletion pada baris yang artisnya kosong."""
    return d.dropna(subset=["track_artist"])


def strat_unknown(d):
    """S2 - Isi konstanta 'Unknown' + kolom penanda."""
    out = d.copy()
    out["artist_was_missing"] = out["track_artist"].isna()
    out["track_artist"] = out["track_artist"].fillna("Unknown")
    return out


def strat_mode(d):
    """S3 - Imputasi modus (artis paling sering muncul)."""
    out = d.copy()
    out["track_artist"] = out["track_artist"].fillna(d["track_artist"].mode().iloc[0])
    return out


top_artist = raw["track_artist"].mode().iloc[0]
top_before = raw.loc[raw["track_artist"] == top_artist, "track_popularity"]

rows = []
for name, fn in {"S1 Drop rows": strat_drop,
                 "S2 'Unknown' + flag": strat_unknown,
                 "S3 Mode imputation": strat_mode}.items():
    out = fn(raw)
    top_after = out.loc[out["track_artist"] == top_artist, "track_popularity"]
    rows.append({
        "Strategy": name,
        "Rows kept": len(out),
        "Rows lost": len(raw) - len(out),
        "False attributions": int(len(top_after) - len(top_before)) if name.startswith("S3") else 0,
        "Placeholder rows": int((out["track_artist"] == "Unknown").sum()),
        "Remaining NaN (artist)": int(out["track_artist"].isna().sum()),
        "Mean popularity (all)": round(out["track_popularity"].mean(), 4),
        f"Mean popularity of '{top_artist}'": round(top_after.mean(), 4),
        f"Rows of '{top_artist}'": len(top_after),
    })
display(pd.DataFrame(rows).set_index("Strategy").T)

# ---- Eksperimen missingness terkontrol (simulasi, data asli tidak diubah) ----
AUDIO_COLS = ["danceability", "energy", "loudness", "speechiness", "acousticness",
              "instrumentalness", "liveness", "valence", "tempo"]

# Level lagu (1 baris per track_id) agar salinan lagu yang sama di banyak
# playlist tidak bocor antara nilai "disembunyikan" dan nilai pembanding.
exp_base = (raw.dropna(subset=ID_TEXT_COLS)
               .drop_duplicates("track_id")
               .reset_index(drop=True))
TARGET = "loudness"
print("\nBasis eksperimen:", exp_base.shape)
print("\nKorelasi", TARGET, "dengan fitur audio lain:")
print(exp_base[AUDIO_COLS].corr()[TARGET].drop(TARGET).round(3).sort_values(ascending=False))
print("\nSkewness loudness:", round(exp_base[TARGET].skew(), 3))


# ---- Fungsi mask, metode imputasi, evaluasi ----
def make_mask(d, mechanism, rate=0.10, seed=0):
    """True = nilai loudness disembunyikan."""
    rng = np.random.default_rng(seed)
    if mechanism == "MCAR":
        p = np.full(len(d), rate)
    elif mechanism == "MAR":
        p = 2 * rate * d["energy"].rank(pct=True).to_numpy()
    else:
        raise ValueError(mechanism)
    return rng.random(len(d)) < p


def imp_mean(d):
    return d[TARGET].fillna(d[TARGET].mean())


def imp_median(d):
    return d[TARGET].fillna(d[TARGET].median())


def imp_group_median(d):
    return d[TARGET].fillna(d.groupby("playlist_subgenre")[TARGET].transform("median"))


def _multivariate(d, imputer):
    X = d[AUDIO_COLS]
    sc = StandardScaler().fit(X)
    Xi = imputer.fit_transform(sc.transform(X))
    j = AUDIO_COLS.index(TARGET)
    return pd.Series(Xi[:, j] * sc.scale_[j] + sc.mean_[j], index=d.index)


def imp_knn(d):
    return _multivariate(d, KNNImputer(n_neighbors=5, weights="distance"))


def imp_regression(d):
    return _multivariate(d, IterativeImputer(estimator=BayesianRidge(), max_iter=10, random_state=0))


METHODS = {
    "Mean": imp_mean,
    "Median": imp_median,
    "Group median (subgenre)": imp_group_median,
    "KNN (k=5)": imp_knn,
    "Regression (iterative)": imp_regression,
}


def evaluate(true, imputed, mask, energy):
    err = (imputed - true)[mask]
    return {
        "RMSE": float(np.sqrt((err ** 2).mean())),
        "MAE": float(err.abs().mean()),
        "Bias": float(err.mean()),
        "Std ratio": float(imputed.std() / true.std()),
        "|Δ corr(loudness, energy)|": float(abs(imputed.corr(energy) - true.corr(energy))),
    }


# ---- Eksperimen ----
results = []
N_REP = 10
for mech in ["MCAR", "MAR"]:
    for seed in range(N_REP):
        mask = make_mask(exp_base, mech, rate=0.10, seed=seed)
        d = exp_base.copy()
        d.loc[mask, TARGET] = np.nan
        for name, fn in METHODS.items():
            res = evaluate(exp_base[TARGET], fn(d), mask, exp_base["energy"])
            results.append({"Mechanism": mech, "Method": name, "seed": seed, **res})

results = pd.DataFrame(results)
print("\nRata-rata sel yang disembunyikan:",
      round(make_mask(exp_base, "MAR").mean() * 100, 2), "% (MAR),",
      round(make_mask(exp_base, "MCAR").mean() * 100, 2), "% (MCAR)")

summary = (results.groupby(["Mechanism", "Method"])
           .agg(RMSE=("RMSE", "mean"), RMSE_sd=("RMSE", "std"), MAE=("MAE", "mean"),
                Bias=("Bias", "mean"), Std_ratio=("Std ratio", "mean"),
                Corr_gap=("|Δ corr(loudness, energy)|", "mean"))
           .round(4))
display(summary)

# ---- Grafik ----
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
order = list(METHODS)

sns.barplot(data=results, x="RMSE", y="Method", hue="Mechanism", order=order, errorbar="sd", ax=axes[0])
axes[0].set_title("RMSE imputasi loudness (lebih kecil lebih baik)")

sns.barplot(data=results, x="Bias", y="Method", hue="Mechanism", order=order, errorbar="sd", ax=axes[1])
axes[1].axvline(0, color="black", linewidth=0.8)
axes[1].set_title("Bias rata-rata (dekat 0 lebih baik)")
axes[1].set_ylabel("")
plt.tight_layout()
plt.show()

# Pemilihan metode: RMSE rata-rata terkecil di kedua mekanisme
ranking = summary.groupby("Method")["RMSE"].mean().sort_values()
print("Peringkat metode (rata-rata RMSE MCAR & MAR):")
print(ranking.round(4))
print("\nMetode terpilih:", ranking.index[0])


# =============================================================================
# C2. Cleaning and Standardization
# =============================================================================
def quality_report(d):
    cols = [c for c in raw.columns if c in d.columns]
    dt = d["track_album_release_date"]
    if pd.api.types.is_datetime64_any_dtype(dt):
        unparsed = int(dt.isna().sum())
        partial = int((d["release_date_precision"] != "day").sum())
    else:
        s = dt.astype(str)
        unparsed = int(pd.to_datetime(s, format="mixed", errors="coerce").isna().sum())
        partial = int((s.str.len() < 10).sum())
    pl = d.groupby("playlist_id", observed=True)[["playlist_genre", "playlist_subgenre"]].nunique()
    text_ws = sum(
        int(d[c].dropna().astype(str).str.contains(r"\s{2,}|^\s|\s$", regex=True).sum())
        for c in ["track_name", "track_artist", "track_album_name", "playlist_name"]
    )
    return {
        "Rows": len(d),
        "Missing cells (original columns)": int(d[cols].isna().sum().sum()),
        "Exact duplicate rows": int(d[cols].duplicated().sum()),
        "Duplicate (track_id, playlist_id) rows": int(d.duplicated(["track_id", "playlist_id"]).sum()),
        "Playlists with >1 genre": int((pl["playlist_genre"] > 1).sum()),
        "Playlists with >1 subgenre": int((pl["playlist_subgenre"] > 1).sum()),
        "Rows with tempo = 0": int((d["tempo"] == 0).sum()),
        "Unparsed release dates": unparsed,
        "Partial release dates (year/month only)": partial,
        "Text cells with stray whitespace": text_ws,
        "dtype release date": str(dt.dtype),
        "dtype key / mode": f"{d['key'].dtype} / {d['mode'].dtype}",
    }


before = quality_report(raw)
display(pd.Series(before, name="Before").to_frame())


# ---- 2A. Missing: baris tanpa identitas lagu ----
def drop_unidentifiable(d):
    """C1: baris tanpa identitas lagu (nama, artis, album kosong bersamaan) dibuang."""
    return d.dropna(subset=ID_TEXT_COLS)


clean = raw.copy()
n0 = len(clean)
clean = drop_unidentifiable(clean)
print(f"\nBaris: {n0} -> {len(clean)} (dihapus {n0 - len(clean)})")
print("Sisa missing:", int(clean.isna().sum().sum()))

# ---- 2B. Spasi teks ----
TEXT_COLS = ["track_name", "track_artist", "track_album_name", "playlist_name"]


def normalize_whitespace(d):
    """Hapus spasi di tepi dan ratakan spasi ganda pada kolom teks (isi/huruf tidak diubah)."""
    d = d.copy()
    for c in TEXT_COLS:
        d[c] = d[c].str.strip().str.replace(r"\s+", " ", regex=True)
    return d


_ws = normalize_whitespace(clean)
changed = {c: int((clean[c] != _ws[c]).sum()) for c in TEXT_COLS}
print("Sel teks yang berubah per kolom:", changed)
clean = _ws


# ---- 2C. Label playlist ----
def standardize_playlist_labels(d):
    """Satu playlist_id -> satu subgenre & satu genre.
    Subgenre dipilih dengan modus per playlist (seri dipecah dengan frekuensi
    subgenre global), lalu genre diturunkan dari subgenre (relasi
    subgenre -> genre sudah terbukti 1:1 di Task A)."""
    d = d.copy()
    for c in ["playlist_genre", "playlist_subgenre"]:
        d[c] = d[c].str.strip().str.lower()

    sub_to_genre = d.groupby("playlist_subgenre")["playlist_genre"].agg(lambda s: s.mode().iloc[0])
    g_freq = d["playlist_subgenre"].value_counts()

    cnt = d.groupby(["playlist_id", "playlist_subgenre"]).size().rename("n").reset_index()
    cnt["g"] = cnt["playlist_subgenre"].map(g_freq)
    best = (cnt.sort_values(["playlist_id", "n", "g", "playlist_subgenre"],
                            ascending=[True, False, False, True])
               .drop_duplicates("playlist_id")
               .set_index("playlist_id")["playlist_subgenre"])
    n_top = cnt.groupby("playlist_id")["n"].agg(lambda s: int((s == s.max()).sum()))
    tie_ids = n_top[n_top > 1].index

    new_sub = d["playlist_id"].map(best)
    new_gen = new_sub.map(sub_to_genre)
    d["flag_playlist_label_changed"] = (d["playlist_subgenre"] != new_sub) | (d["playlist_genre"] != new_gen)
    d["flag_playlist_label_tie"] = d["playlist_id"].isin(tie_ids)
    d["playlist_subgenre"], d["playlist_genre"] = new_sub, new_gen
    return d


pl_before = clean.groupby("playlist_id")[["playlist_genre", "playlist_subgenre"]].nunique()
bad_ids = pl_before[(pl_before > 1).any(axis=1)].index
print("\nPlaylist dengan label bentrok:", len(bad_ids))
display(clean[clean["playlist_id"].isin(bad_ids)]
        .groupby(["playlist_id", "playlist_name", "playlist_genre", "playlist_subgenre"])
        .size().rename("n_rows").reset_index())

clean = standardize_playlist_labels(clean)
print("\nBaris yang labelnya berubah :", int(clean["flag_playlist_label_changed"].sum()))
print("Playlist dengan seri (tie)  :", clean.loc[clean["flag_playlist_label_tie"], "playlist_id"].nunique())
display(clean[clean["playlist_id"].isin(bad_ids)]
        .groupby(["playlist_id", "playlist_genre", "playlist_subgenre"])
        .size().rename("n_rows").reset_index())

# ---- 2D. Duplikat ----
orig_cols = list(raw.columns)
key = ["track_id", "playlist_id"]

print("\nDuplikat pada (track_id, playlist_id)  :", int(clean.duplicated(key).sum()))
print("Duplikat persis pada 23 kolom asli     :", int(clean.duplicated(orig_cols).sum()))


def resolve_duplicates(d):
    """Hapus salinan baris untuk pasangan (track_id, playlist_id); tandai lagu 'kembar' beda track_id."""
    d = d.drop_duplicates(subset=["track_id", "playlist_id"], keep="first").copy()
    song_key = ["track_name", "track_artist", "track_album_name", "duration_ms"]
    d["flag_potential_duplicate_song"] = d.groupby(song_key)["track_id"].transform("nunique") > 1
    return d


n0 = len(clean)
clean = resolve_duplicates(clean)
print(f"\nBaris: {n0} -> {len(clean)} (dihapus {n0 - len(clean)})")
print("Sisa duplikat (track_id, playlist_id):", int(clean.duplicated(key).sum()))
print("Baris ter-flag potential duplicate song:", int(clean["flag_potential_duplicate_song"].sum()),
      "| track_id berbeda yang terlibat:",
      clean.loc[clean["flag_potential_duplicate_song"], "track_id"].nunique())

# ---- 2E. Tipe data ----
KEY_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def convert_types(d):
    d = d.copy()
    s = d["track_album_release_date"].astype(str)
    d["release_date_precision"] = np.select(
        [s.str.len() == 10, s.str.len() == 7, s.str.len() == 4],
        ["day", "month", "year"], default="unknown")
    d["track_album_release_date"] = pd.to_datetime(s, format="mixed", errors="coerce")

    d["key_name"] = d["key"].map(dict(enumerate(KEY_NAMES)))
    d["mode_name"] = d["mode"].map({0: "Minor", 1: "Major"})
    for c in ["playlist_genre", "playlist_subgenre", "key", "mode", "key_name",
              "mode_name", "release_date_precision"]:
        d[c] = d[c].astype("category")
    d["track_popularity"] = d["track_popularity"].astype("int64")
    return d


clean = convert_types(clean)
print()
print(clean["release_date_precision"].value_counts().to_string())
print("\nTanggal gagal diparse (NaT):", int(clean["track_album_release_date"].isna().sum()))
print("Rentang tanggal:", clean["track_album_release_date"].min().date(),
      "s/d", clean["track_album_release_date"].max().date())
display(clean[["track_album_release_date", "release_date_precision", "key", "key_name", "mode", "mode_name"]]
        .drop_duplicates("release_date_precision").head(3))
print(clean.dtypes[["track_album_release_date", "key", "mode", "playlist_genre",
                    "playlist_subgenre", "track_popularity"]])

# ---- 2F. Nilai invalid dan flag outlier ----
VALID_RANGES = {
    "track_popularity": (0, 100), "danceability": (0, 1), "energy": (0, 1),
    "key": (0, 11), "mode": (0, 1), "speechiness": (0, 1), "acousticness": (0, 1),
    "instrumentalness": (0, 1), "liveness": (0, 1), "valence": (0, 1),
    "loudness": (-60, 5), "tempo": (1e-9, 250), "duration_ms": (1000, 600000),
}


def check_ranges(d):
    out = {}
    for col, (lo, hi) in VALID_RANGES.items():
        v = d[col].astype(float)
        out[col] = int((~v.between(lo, hi)).sum())
    return pd.Series(out, name="violations")


print("\nPelanggaran rentang SEBELUM penanganan:")
display(check_ranges(clean)[lambda s: s > 0].to_frame())


def treat_invalid_values(d):
    d = d[d["tempo"] > 0].copy()
    d["flag_zero_popularity"] = d["track_popularity"] == 0
    d["flag_short_track"] = d["duration_ms"] < 60_000
    for col in ["loudness", "tempo", "duration_ms"]:
        q1, q3 = d[col].quantile([0.25, 0.75])
        iqr = q3 - q1
        d[f"flag_outlier_{col}"] = (d[col] < q1 - 1.5 * iqr) | (d[col] > q3 + 1.5 * iqr)
    return d


removed = clean[clean["tempo"] <= 0][["track_name", "track_artist", "tempo", "duration_ms"]]
display(removed)
clean = treat_invalid_values(clean)

print("Pelanggaran rentang SESUDAH penanganan:", int(check_ranges(clean).sum()))
flag_cols = [c for c in clean.columns if c.startswith("flag_")]
display(clean[flag_cols].sum().to_frame("rows flagged"))


# ---- Pipeline reusable, validasi, sebelum vs sesudah ----
def clean_spotify(raw_df):
    """Pipeline pembersihan lengkap, dapat dipakai ulang pada file
    spotify_songs.csv lain dengan skema sama."""
    d = drop_unidentifiable(raw_df)
    d = normalize_whitespace(d)
    d = standardize_playlist_labels(d)
    d = resolve_duplicates(d)
    d = convert_types(d)
    d = treat_invalid_values(d)
    return d.reset_index(drop=True)


# Uji reprodusibilitas: pipeline dari data mentah harus sama dengan langkah manual
clean = clean.reset_index(drop=True)
pd.testing.assert_frame_equal(clean, clean_spotify(raw))
print("\nOK: clean_spotify(raw) identik dengan hasil langkah demi langkah.")

# Validasi akhir
assert clean["track_id"].notna().all() and clean[ID_TEXT_COLS].notna().all().all()
assert not clean.duplicated(["track_id", "playlist_id"]).any()
assert (clean.groupby("playlist_id", observed=True)[["playlist_genre", "playlist_subgenre"]]
             .nunique() == 1).all().all()
assert check_ranges(clean).sum() == 0
print("Semua assertion validasi lolos. Shape:", clean.shape)

after = quality_report(clean)
comparison = pd.DataFrame({"Before": pd.Series(before), "After": pd.Series(after)}).astype(str)
display(comparison)

# ---- Cleaning log dan simpan ----
cleaning_log = pd.DataFrame([
    ["C1/2A", "track_name, track_artist, track_album_name", "5 baris (4 track_id)", "dropna",
     "Ketiga kolom identitas kosong bersamaan, tidak bisa dipulihkan dari baris lain, popularity = 0. Imputasi akan memalsukan identitas."],
    ["2B", "track_name, track_artist, track_album_name, playlist_name", "sel dengan spasi berlebih",
     "strip + ratakan spasi ganda",
     "Mencegah satu entitas tercatat sebagai dua nilai; huruf dan isi tidak diubah."],
    ["2C", "playlist_genre, playlist_subgenre", "playlist dengan label bentrok",
     "satu label per playlist (modus subgenre; genre diturunkan dari subgenre) + flag_playlist_label_changed / _tie",
     "Mengikuti keputusan Task B (Q05). ASUMSI: label mayoritas = label sebenarnya. Seri dipecah dengan frekuensi global dan ditandai."],
    ["2D", "track_id, playlist_id", "salinan pasangan berulang", "drop_duplicates keep first",
     "Setelah label distandarkan, salinan identik di semua 23 kolom asli, jadi tidak ada informasi yang hilang."],
    ["2D", "track_name, track_artist, track_album_name, duration_ms", "track_id berbeda, lagu sama",
     "dipertahankan + flag_potential_duplicate_song",
     "Bisa rilis ulang/versi berbeda; tidak ada bukti cukup untuk menggabungkan."],
    ["2E", "track_album_release_date", "tanggal parsial (tahun / bulan saja)",
     "to_datetime + release_date_precision",
     "Teks -> datetime; tanggal parsial diisi hari/bulan ke-1 sehingga presisinya dicatat."],
    ["2E", "key, mode", "semua baris", "category + key_name, mode_name",
     "Kode kategori, bukan angka kontinu (Task B Q12); tidak boleh dirata-rata."],
    ["2F", "tempo, duration_ms", "tempo = 0 (1 baris)", "dihapus",
     "0 BPM + durasi 4 detik tidak masuk akal sebagai lagu (Task B Q08)."],
    ["2F", "track_popularity", "popularity = 0", "dipertahankan + flag_zero_popularity",
     "Bisa nilai default atau lagu benar-benar tidak populer; diuji pada C5."],
    ["2F", "duration_ms", "durasi < 1 menit", "dipertahankan + flag_short_track",
     "Intro/interlude/ambient valid (Task B Q09)."],
    ["2F", "loudness, tempo, duration_ms", "outlier IQR", "dipertahankan + flag_outlier_*",
     "Outlier bukan otomatis error (mis. suara alam loudness sangat rendah). Gunakan statistik robust."],
], columns=["step", "variable", "rows / scope", "action", "justification"])
display(cleaning_log)
cleaning_log.to_csv("cleaning_log_task_c.csv", index=False)

clean.to_csv("spotify_songs_task_c_cleaned.csv", index=False)
print("Tersimpan: spotify_songs_task_c_cleaned.csv", clean.shape)


# =============================================================================
# C3. Data Transformation
# =============================================================================
t = clean.copy()

# ---- Date/time ----
REF_DATE = t["track_album_release_date"].max()
prec = t["release_date_precision"].astype(str)

t["release_year"] = t["track_album_release_date"].dt.year
t["release_decade"] = (t["release_year"] // 10 * 10).astype(int)
t["release_month"] = t["track_album_release_date"].dt.month.where(prec != "year")
t["release_weekday"] = t["track_album_release_date"].dt.day_name().where(prec == "day")
t["track_age_years"] = ((REF_DATE - t["track_album_release_date"]).dt.days / 365.25).round(2)

print("\nTanggal acuan (rilis terbaru di data):", REF_DATE.date())
display(t[["track_album_release_date", "release_date_precision", "release_year", "release_decade",
           "release_month", "release_weekday", "track_age_years"]].sample(5, random_state=1))

tracks_u = t.drop_duplicates("track_id")
print("\nLagu per dekade (level lagu unik):")
print(tracks_u["release_decade"].value_counts().sort_index().to_string())
print("\nHari rilis (hanya presisi 'day'):")
print(tracks_u["release_weekday"].value_counts().to_string())

# ---- Feature construction ----
t["duration_minutes"] = (t["duration_ms"] / 60_000).round(3)

t["duration_category"] = pd.cut(
    t["duration_minutes"], bins=[0, 2.5, 4.5, np.inf],
    labels=["Short (<2.5m)", "Standard (2.5-4.5m)", "Long (>4.5m)"], ordered=True)

t["popularity_tier"] = pd.cut(
    t["track_popularity"], bins=[-1, 0, 30, 60, 100],
    labels=["Zero", "Low (1-30)", "Medium (31-60)", "High (61-100)"], ordered=True)

hi_e, hi_v = t["energy"] >= 0.5, t["valence"] >= 0.5
t["mood"] = np.select(
    [hi_e & hi_v, hi_e & ~hi_v, ~hi_e & hi_v],
    ["Energetic-Happy", "Energetic-Tense", "Calm-Happy"], default="Calm-Sad")

# Jumlah playlist yang memuat lagu ini
t["n_playlists_of_track"] = t.groupby("track_id")["playlist_id"].transform("nunique")

display(t[["track_name", "duration_minutes", "duration_category", "track_popularity",
           "popularity_tier", "mood", "n_playlists_of_track"]].head(5))
print(t["duration_category"].value_counts().sort_index().to_string(), "\n")
print(t["popularity_tier"].value_counts().sort_index().to_string(), "\n")
print(t["mood"].value_counts().to_string())


# ---- String normalization ----
def strip_accents(s):
    return "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))


def norm_text(s):
    s = strip_accents(str(s)).lower().strip()
    return re.sub(r"\s+", " ", s)


def base_title(s):
    """Judul inti: buang isi kurung/siku dan sufiks setelah ' - ' (remix, remaster, dst)."""
    s = norm_text(s)
    s = re.sub(r"[\(\[].*?[\)\]]", "", s)
    s = s.split(" - ")[0]
    return re.sub(r"\s+", " ", s).strip()


t["track_name_norm"] = t["track_name"].map(norm_text)
t["track_artist_norm"] = t["track_artist"].map(norm_text)
t["base_title"] = t["track_name"].map(base_title)
t["is_remix"] = t["track_name"].str.contains(r"remix|edit|mix\b", case=False, regex=True)
t["has_featuring"] = t["track_name"].str.contains(r"feat\.|ft\.|featuring|\(with ", case=False, regex=True)

# Kunci "lagu": judul inti + artis
t["song_key"] = t["base_title"] + " | " + t["track_artist_norm"]
versions = t.drop_duplicates("track_id").groupby("song_key")["track_id"].nunique()
print("\nSong key unik:", len(versions), "| track_id unik:", t["track_id"].nunique())
print("Song key dengan >1 versi (track_id):", int((versions > 1).sum()))
display(t[["track_name", "track_name_norm", "base_title", "is_remix", "has_featuring"]]
        .drop_duplicates("track_name").sample(6, random_state=3))
print("Remix:", round(t.drop_duplicates("track_id")["is_remix"].mean() * 100, 1), "% lagu | Featuring:",
      round(t.drop_duplicates("track_id")["has_featuring"].mean() * 100, 1), "% lagu")

# ---- Filtering dan subsetting ----
tracks = t.drop_duplicates("track_id").copy()
pop_p90 = tracks["track_popularity"].quantile(0.90)

subsets = {
    "Semua baris (track x playlist)": t,
    "Lagu unik": tracks,
    "Lagu populer (>= persentil 90)": tracks[tracks["track_popularity"] >= pop_p90],
    "Lagu rilis >= 2010": tracks[tracks["release_year"] >= 2010],
    "Popularity > 0 (tanpa flag nol)": tracks[~tracks["flag_zero_popularity"]],
    "Tanpa flag outlier & track pendek": tracks[~(tracks["flag_outlier_loudness"]
                                                  | tracks["flag_outlier_tempo"]
                                                  | tracks["flag_outlier_duration_ms"]
                                                  | tracks["flag_short_track"])],
}
display(pd.DataFrame({
    "rows": {k: len(v) for k, v in subsets.items()},
    "mean popularity": {k: round(v["track_popularity"].mean(), 2) for k, v in subsets.items()},
}))

# ---- Sorting dan ranking ----
artist_rank = (tracks.groupby("track_artist")
               .agg(n_tracks=("track_id", "size"), mean_popularity=("track_popularity", "mean"))
               .query("n_tracks >= 5")
               .sort_values(["mean_popularity", "n_tracks"], ascending=False)
               .head(10).round(2))
artist_rank["rank"] = range(1, len(artist_rank) + 1)
display(artist_rank)

tracks["rank_in_genre"] = (tracks.groupby("playlist_genre", observed=True)["track_popularity"]
                           .rank(method="first", ascending=False).astype(int))
display(tracks.sort_values(["playlist_genre", "rank_in_genre"])
        .groupby("playlist_genre", observed=True).head(2)
        [["playlist_genre", "rank_in_genre", "track_name", "track_artist", "track_popularity"]])

# ---- Pivot dan melt ----
decade_ok = tracks["release_decade"].value_counts()[lambda s: s >= 100].index
sub = t[t["release_decade"].isin(decade_ok)]
pivot = sub.pivot_table(index="release_decade", columns="playlist_genre",
                        values="track_popularity", aggfunc="mean", observed=True)
n_tracks = sub.pivot_table(index="release_decade", columns="playlist_genre",
                           values="track_id", aggfunc="nunique", observed=True)
pivot = pivot.where(n_tracks >= 20).round(1)

plt.figure(figsize=(8, 4))
sns.heatmap(pivot, annot=True, fmt=".1f", cmap="YlGnBu")
plt.title("Mean track popularity by release decade and genre")
plt.ylabel("Release decade")
plt.xlabel("")
plt.show()

audio = ["danceability", "energy", "speechiness", "acousticness", "liveness", "valence"]
long_df = t.melt(id_vars=["track_id", "playlist_genre"], value_vars=audio,
                 var_name="feature", value_name="value")
print("wide:", t[audio].shape, "-> long:", long_df.shape)
display(long_df.groupby(["playlist_genre", "feature"], observed=True)["value"]
        .mean().unstack("feature").round(3))

# ---- Encoding dan scaling ----
onehot = pd.get_dummies(t["playlist_genre"], prefix="genre", dtype=int)
t = pd.concat([t, onehot], axis=1)

t["duration_category_code"] = t["duration_category"].cat.codes
t["popularity_tier_code"] = t["popularity_tier"].cat.codes

z_cols = ["loudness", "tempo", "duration_minutes"]
t[[f"{c}_z" for c in z_cols]] = StandardScaler().fit_transform(t[z_cols])
t["popularity_minmax"] = MinMaxScaler().fit_transform(t[["track_popularity"]]).ravel()

print("\nKolom one-hot:", list(onehot.columns))
display(t[[f"{c}_z" for c in z_cols] + ["popularity_minmax"]].agg(["mean", "std", "min", "max"]).round(3))
display(t[["playlist_genre", *onehot.columns, "duration_category", "duration_category_code",
           "popularity_tier", "popularity_tier_code"]].head(4))

# ---- Output akhir C1-C3 ----
new_cols = [c for c in t.columns if c not in clean.columns]
print(f"\nKolom baru dari C3: {len(new_cols)}")
print(new_cols)
print("Shape tabel transformasi:", t.shape, "| baris sama dengan clean:", len(t) == len(clean))

t.to_csv("spotify_songs_transformed.csv", index=False)
print("Tersimpan: spotify_songs_transformed.csv")


# =============================================================================
# C4. Data Integration
# =============================================================================
# Dataset hanya satu tabel, jadi dibuat dua tabel turunan yang berelasi:
#   - track_summary    (level lagu)    : sifat lagu dan jangkauannya (n_playlists, n_genres)
#   - playlist_summary (level playlist): konteks playlist (ukuran, rata-rata popularitas,
#                                        porsi popularitas nol)
#
# Tujuan analitis: mengukur popularitas lagu RELATIF terhadap konteks playlist-nya
# dan menguji apakah jangkauan lintas-playlist berkaitan dengan popularitas.
# Relasi: tabel penghubung (track_id, playlist_id)
#         -> track_summary    (m:1 via track_id)
#         -> playlist_summary (m:1 via playlist_id).
AUDIO = ["danceability", "energy", "loudness", "speechiness", "acousticness",
         "instrumentalness", "liveness", "valence", "tempo"]

# Asumsi: atribut level-lagu konstan di semua kemunculan track_id
const_cols = ["track_name", "track_artist", "track_popularity", "track_album_id", "duration_ms"] + AUDIO
assert t.groupby("track_id")[const_cols].nunique().max().max() == 1

# Tabel turunan 1: level lagu
track_summary = (t.groupby("track_id", observed=True)
                 .agg(track_name=("track_name", "first"), track_artist=("track_artist", "first"),
                      track_popularity=("track_popularity", "first"),
                      release_year=("release_year", "first"),
                      duration_minutes=("duration_minutes", "first"),
                      n_playlists=("playlist_id", "nunique"), n_genres=("playlist_genre", "nunique"))
                 .reset_index())
track_summary["is_multi_playlist"] = track_summary["n_playlists"] > 1
track_summary["is_cross_genre"] = track_summary["n_genres"] > 1

# Tabel turunan 2: level playlist
playlist_summary = (t.groupby("playlist_id", observed=True)
                    .agg(playlist_name=("playlist_name", "first"),
                         playlist_genre=("playlist_genre", "first"),
                         playlist_subgenre=("playlist_subgenre", "first"),
                         n_tracks=("track_id", "nunique"),
                         playlist_mean_pop=("track_popularity", "mean"),
                         playlist_median_pop=("track_popularity", "median"),
                         playlist_zero_pop_share=("flag_zero_popularity", "mean"),
                         playlist_mean_energy=("energy", "mean"),
                         playlist_mean_dance=("danceability", "mean"))
                    .reset_index())

# Integrasi: tabel penghubung + dua tabel turunan
bridge = t[["track_id", "playlist_id"]]
integrated = (bridge
              .merge(track_summary, on="track_id", how="left", validate="m:1", indicator="_m1")
              .merge(playlist_summary, on="playlist_id", how="left", validate="m:1", indicator="_m2"))

# Validasi hasil merge
assert len(integrated) == len(t)                                                   # jumlah baris tidak berubah
assert (integrated["_m1"] == "both").all() and (integrated["_m2"] == "both").all()  # semua kunci cocok
integrated = integrated.drop(columns=["_m1", "_m2"])
assert integrated.isna().sum().sum() == 0                                          # tidak ada NaN baru
assert not integrated.duplicated(["track_id", "playlist_id"]).any()                # tidak ada duplikat baru
assert playlist_summary["n_tracks"].sum() == len(t)                                # rekonsiliasi agregat
assert track_summary["n_playlists"].sum() == len(t)
assert np.allclose(t.groupby("playlist_id")["track_popularity"].mean()
                   .reindex(playlist_summary["playlist_id"]).to_numpy(),
                   playlist_summary["playlist_mean_pop"])
print("\nValidasi lolos. Shape:", integrated.shape)

# Fitur hasil integrasi
integrated["pop_vs_playlist"] = integrated["track_popularity"] - integrated["playlist_mean_pop"]

# Analisis sesuai tujuan
print(track_summary.groupby("is_multi_playlist")["track_popularity"]
      .agg(["count", "mean", "median"]).round(2))
print("Spearman n_playlists vs popularitas:",
      round(spearmanr(track_summary["n_playlists"], track_summary["track_popularity"])[0], 3))
print(track_summary.groupby("is_cross_genre")["track_popularity"]
      .agg(["count", "mean", "median"]).round(2))


# Seberapa besar variasi popularitas dijelaskan oleh konteks (rasio varians antar-kelompok)
def explained(col):
    m = t.groupby(col, observed=True)["track_popularity"].transform("mean")
    return 1 - (t["track_popularity"] - m).var() / t["track_popularity"].var()


print({c: round(explained(c), 3) for c in ["playlist_genre", "playlist_subgenre", "playlist_id"]})

integrated.to_csv("spotify_integrated.csv", index=False)
track_summary.to_csv("spotify_track_summary.csv", index=False)
playlist_summary.to_csv("spotify_playlist_summary.csv", index=False)


# =============================================================================
# C5. Sensitivity Analysis
# =============================================================================
def scenario(d, drop_zero, drop_outlier):
    d = d.copy()
    if drop_zero:
        d = d[~d["flag_zero_popularity"]]
    if drop_outlier:
        d = d[~(d["flag_outlier_loudness"] | d["flag_outlier_tempo"]
                | d["flag_outlier_duration_ms"] | d["flag_short_track"])]
    return d


SCEN = {
    "S0 Baseline (simpan semua)": (False, False),
    "S1 Buang popularity=0": (True, False),
    "S2 Buang outlier/pendek": (False, True),
    "S3 Buang keduanya": (True, True),
}

rows, genre_tab, corr_tab = [], {}, {}
for name, (dz, do) in SCEN.items():
    d = scenario(t, dz, do)
    gp = d.drop_duplicates(["track_id", "playlist_genre"])  # lagu unik per genre
    gm = gp.groupby("playlist_genre", observed=True)["track_popularity"].mean()
    tr = d.drop_duplicates("track_id")                      # lagu unik
    corr_tab[name] = pd.Series({f: spearmanr(tr[f], tr["track_popularity"])[0]
                                for f in AUDIO + ["duration_minutes"]})
    H, p = kruskal(*[g["track_popularity"].values
                     for _, g in gp.groupby("playlist_genre", observed=True)])
    genre_tab[name] = gm
    rows.append({
        "Skenario": name, "Baris": len(d), "Lagu unik": tr["track_id"].nunique(),
        "Mean pop": round(tr["track_popularity"].mean(), 2),
        "Median pop": tr["track_popularity"].median(),
        "Genre tertinggi": gm.idxmax(), "Genre terendah": gm.idxmin(),
        "Gap tertinggi-terendah": round(gm.max() - gm.min(), 2),
        "Kruskal H": round(H, 1),
    })

summary_c5 = pd.DataFrame(rows).set_index("Skenario")
G = pd.DataFrame(genre_tab).round(2)
C = pd.DataFrame(corr_tab).round(3)
display(summary_c5.T)
display(G)
display(G.rank(ascending=False).astype(int))
display(C)

# Grafik
Gm = G.reset_index().melt(id_vars="playlist_genre", var_name="Skenario", value_name="Mean popularity")
plt.figure(figsize=(10, 5))
sns.barplot(data=Gm, x="playlist_genre", y="Mean popularity", hue="Skenario")
plt.title("Sensitivitas: rata-rata popularitas per genre menurut skenario preprocessing")
plt.xlabel("")
plt.legend(fontsize=8, loc="lower right")
plt.tight_layout()
plt.show()


# =============================================================================
# Kesimpulan Task C
# =============================================================================
# C1 Missing data: hanya 5 baris yang kosong (3 kolom identitas sekaligus,
#    popularitas 0), sehingga dibuang (drop). Pada track_artist, drop
#    dibandingkan dengan konstanta "Unknown" dan imputasi modus. Imputasi modus
#    memalsukan 5 atribusi ke artis lain dan menggeser rata-rata popularitas
#    artis itu dari 47,2 ke 45,8. Karena data asli nyaris tanpa missing,
#    dilakukan eksperimen missingness terkontrol pada loudness (MCAR dan MAR).
#    Regresi iteratif dan KNN paling akurat (RMSE ~2,0), sedangkan mean dan
#    median paling buruk (RMSE ~2,8).
#
# C2 Cleaning: 582 duplikat track-playlist dihapus, label genre/subgenre
#    playlist diseragamkan, spasi teks dirapikan, tanggal dikonversi ke
#    datetime (dengan penanda presisi), key/mode dijadikan kategori, dan 1
#    baris tempo = 0 dihapus. Anomali yang mungkin valid (popularitas 0,
#    outlier, lagu pendek) dipertahankan dengan flag. Seluruh proses dikemas
#    dalam clean_spotify() yang reprodusibel dan lolos assertion. Hasilnya
#    32.245 baris (turun 1,8%) dengan 0 missing dan 0 duplikat.
#
# C3 Transformasi: 8 jenis operasi (date/time, feature construction, string
#    normalization, filtering, sorting/ranking, pivot/melt, encoding, scaling)
#    yang menambah 28 kolom.
#
# C4 Integrasi: dua tabel turunan (level lagu dan level playlist) digabung
#    lewat tabel penghubung dan lolos validasi. Konteks playlist menjelaskan
#    ~40% variasi popularitas, jauh di atas genre (3%) dan subgenre (11,5%).
#    Lagu yang ada di banyak playlist jauh lebih populer (59,6 vs 37,1).
#
# C5 Sensitivitas: perlakuan popularitas = 0 menggeser rata-rata popularitas
#    ~4 poin, tetapi urutan genre dan arah korelasi tetap sama di semua
#    skenario. Kesimpulan analitis robust, sedangkan nilai tingkat (level)
#    bergantung pada keputusan preprocessing sehingga harus disebutkan.
#
# Hasil akhir: dataset siap analisis (spotify_songs_task_c_cleaned.csv,
# spotify_songs_transformed.csv, spotify_integrated.csv) dengan semua
# keputusan terdokumentasi di cleaning_log_task_c.csv.
