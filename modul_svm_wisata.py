# Tahap 3: SVM chatbot wisata Sumatera Barat.
# SVM dipakai untuk dua hal:
# 1. Pembanding model intent PyTorch pada data yang sama.
# 2. Prediksi keramaian destinasi normal atau ramai.

import pickle
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC

FILE_MODEL_INTENT = Path(__file__).parent / "model_svm_intent_wisata.pkl"
FILE_MODEL_KERAMAIAN = Path(__file__).parent / "model_svm_keramaian_wisata.pkl"


def normalisasi(teks):
    # Samakan typo yang sering terjadi supaya tidak salah intent.
    pengganti = {"hallo": "halo", "helo": "halo", "jama": "jam",
                 "hjan": "hujan", "sumatra": "sumatera", "makasih": "terima kasih"}
    kata = teks.lower().split()
    hasil = [pengganti.get(k.strip("?.,!"), k) for k in kata]
    teks = " ".join(hasil)
    if teks.strip() == "hi":
        teks = "hai"
    return teks


def latih_svm_intent(daftar_kalimat, daftar_intent, daftar_grup):
    # Pisah data sama persis dengan PyTorch tahap 2 supaya adil dibandingkan.
    # Grup 17 sampai 20 menjadi data uji, sisanya data latih.
    kalimat_latih, intent_latih = [], []
    kalimat_uji, intent_uji = [], []
    for kalimat, intent, grup in zip(daftar_kalimat, daftar_intent, daftar_grup):
        kalimat = normalisasi(kalimat)
        if 17 <= grup <= 20:
            kalimat_uji.append(kalimat)
            intent_uji.append(intent)
        else:
            kalimat_latih.append(kalimat)
            intent_latih.append(intent)

    # TF-IDF mengubah kalimat menjadi angka berdasarkan kata penting.
    # SVC linear mencari bidang pemisah terbaik antar intent.
    model = Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True)),
        ("svm", SVC(kernel="linear", probability=True)),
    ])
    model.fit(kalimat_latih, intent_latih)

    prediksi = model.predict(kalimat_uji)
    akurasi = accuracy_score(intent_uji, prediksi) * 100

    with open(FILE_MODEL_INTENT, "wb") as file:
        pickle.dump(model, file)
    return round(akurasi, 2), len(kalimat_latih), len(kalimat_uji)


def latih_svm_keramaian(daftar_fitur, daftar_label):
    # Fitur: hari, jam, bulan, hari_libur, cuaca_kode.
    # Label: normal atau ramai. Data ini simulasi dari sheet FIKTIF.
    fitur_latih, fitur_uji, label_latih, label_uji = train_test_split(
        daftar_fitur, daftar_label, test_size=0.2, random_state=42,
        stratify=daftar_label)

    model = SVC(kernel="rbf", probability=True)
    model.fit(fitur_latih, label_latih)

    prediksi = model.predict(fitur_uji)
    akurasi = accuracy_score(label_uji, prediksi) * 100

    with open(FILE_MODEL_KERAMAIAN, "wb") as file:
        pickle.dump(model, file)
    return round(akurasi, 2), len(fitur_latih), len(fitur_uji)


class PengenalIntentSVM:
    # Memakai model SVM intent yang sudah dilatih.
    def __init__(self):
        with open(FILE_MODEL_INTENT, "rb") as file:
            self.model = pickle.load(file)

    def prediksi(self, teks):
        teks = normalisasi(teks)
        peluang = self.model.predict_proba([teks])[0]
        nomor = int(peluang.argmax())
        return self.model.classes_[nomor], float(peluang[nomor])


class PrediksiKeramaianSVM:
    # Memakai model SVM keramaian yang sudah dilatih.
    def __init__(self):
        with open(FILE_MODEL_KERAMAIAN, "rb") as file:
            self.model = pickle.load(file)

    def prediksi(self, hari, jam, bulan, hari_libur, cuaca_kode):
        fitur = [[hari, jam, bulan, hari_libur, cuaca_kode]]
        peluang = self.model.predict_proba(fitur)[0]
        nomor = int(peluang.argmax())
        return self.model.classes_[nomor], float(peluang[nomor])
