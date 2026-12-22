# Tahap 2: model intent chatbot wisata Sumatera Barat memakai PyTorch.
# Kalimat diubah menjadi bag of words, lalu jaringan saraf sederhana
# menebak intentnya, misalnya rute_wisata, kuliner, atau paket_wisata.

import re
from collections import Counter
from pathlib import Path

import torch
from torch import nn

FILE_MODEL = Path(__file__).parent / "model_intent_wisata.pt"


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


def tokenisasi(teks):
    # Pecah kalimat menjadi kata huruf kecil, contoh: "Rute ke Jam Gadang"
    # menjadi ["rute", "ke", "jam", "gadang"].
    return re.findall(r"[a-z0-9]+", normalisasi(teks))


def buat_vocab(daftar_kalimat):
    # Vocab adalah daftar kata yang dikenal model.
    hitung = Counter()
    for kalimat in daftar_kalimat:
        hitung.update(set(tokenisasi(kalimat)))
    kata = sorted(k for k, n in hitung.items() if n >= 2)
    return {k: i for i, k in enumerate(kata)}


def ubah_ke_vektor(teks, vocab):
    # Ubah kalimat menjadi deretan angka sesuai vocab.
    vektor = torch.zeros(len(vocab))
    for kata in tokenisasi(teks):
        if kata in vocab:
            vektor[vocab[kata]] += 1
    if vektor.sum() > 0:
        vektor = vektor / vektor.sum()
    return vektor


class ModelIntent(nn.Module):
    # Jaringan saraf: kata masuk, lapisan tersembunyi 128, intent keluar.
    def __init__(self, jumlah_kata, jumlah_intent):
        super().__init__()
        self.jaringan = nn.Sequential(
            nn.Linear(jumlah_kata, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, jumlah_intent),
        )

    def forward(self, x):
        return self.jaringan(x)


def latih_model_intent(daftar_kalimat, daftar_intent, daftar_grup,
                       jumlah_epoch=80):
    torch.manual_seed(42)
    vocab = buat_vocab(daftar_kalimat)
    label_intent = sorted(set(daftar_intent))
    nomor_label = {nama: i for i, nama in enumerate(label_intent)}

    # Pisah data latih dan uji per grup kalimat dasar.
    # Grup 17 sampai 20 data uji, grup 21 contoh tambahan ikut data latih.
    # Cara ini jujur karena variasi kalimat yang sama tidak bocor ke uji.
    indeks_latih, indeks_uji = [], []
    for i, grup in enumerate(daftar_grup):
        if 17 <= grup <= 20:
            indeks_uji.append(i)
        else:
            indeks_latih.append(i)

    def buat_tensor(daftar_indeks):
        x = torch.stack([ubah_ke_vektor(daftar_kalimat[i], vocab)
                         for i in daftar_indeks])
        y = torch.tensor([nomor_label[daftar_intent[i]]
                          for i in daftar_indeks])
        return x, y

    x_latih, y_latih = buat_tensor(indeks_latih)
    x_uji, y_uji = buat_tensor(indeks_uji)

    model = ModelIntent(len(vocab), len(label_intent))
    pengoptimal = torch.optim.Adam(model.parameters(), lr=0.01)
    fungsi_rugi = nn.CrossEntropyLoss()

    # Latih model berulang kali supaya tebakannya makin tepat.
    for epoch in range(jumlah_epoch):
        model.train()
        pengoptimal.zero_grad()
        rugi = fungsi_rugi(model(x_latih), y_latih)
        rugi.backward()
        pengoptimal.step()

    # Ukur akurasi pada data uji yang belum pernah dilihat model.
    model.eval()
    with torch.no_grad():
        prediksi = model(x_uji).argmax(dim=1)
        akurasi = (prediksi == y_uji).float().mean().item() * 100

    # Latih sebentar dengan semua data supaya model demo paling lengkap.
    x_semua, y_semua = buat_tensor(list(range(len(daftar_kalimat))))
    for epoch in range(30):
        model.train()
        pengoptimal.zero_grad()
        rugi = fungsi_rugi(model(x_semua), y_semua)
        rugi.backward()
        pengoptimal.step()

    torch.save({"bobot": model.state_dict(), "vocab": vocab,
                "label_intent": label_intent}, FILE_MODEL)
    return round(akurasi, 2), len(indeks_latih), len(indeks_uji), len(vocab)


class PengenalIntentPyTorch:
    # Memakai model yang sudah dilatih untuk menebak intent kalimat baru.
    def __init__(self):
        isi = torch.load(FILE_MODEL, weights_only=False)
        self.vocab = isi["vocab"]
        self.label_intent = isi["label_intent"]
        self.model = ModelIntent(len(self.vocab), len(self.label_intent))
        self.model.load_state_dict(isi["bobot"])
        self.model.eval()

    def prediksi(self, teks):
        teks = normalisasi(teks)
        vektor = ubah_ke_vektor(teks, self.vocab).unsqueeze(0)
        with torch.no_grad():
            peluang = torch.softmax(self.model(vektor), dim=1)[0]
        nomor = int(peluang.argmax())
        return self.label_intent[nomor], float(peluang[nomor])
