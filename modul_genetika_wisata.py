# Tahap 6: algoritma genetika optimasi paket kunjungan wisata Sumatera Barat.
# Satu kromosom adalah deretan 0 dan 1 untuk 50 destinasi.
# Angka 1 artinya destinasi dipilih masuk paket, angka 0 tidak dipilih.
# Fitness makin tinggi apabila skor kepuasan tinggi, biaya sesuai anggaran,
# dan total durasi sesuai jumlah hari.

import random
from pathlib import Path

from openpyxl import load_workbook

FILE_DATA = Path(__file__).parent / "data_wisata_sumbar.xlsx"


def baca_destinasi():
    # Baca kandidat destinasi dari sheet Paket_GA_FIKTIF.
    wb = load_workbook(FILE_DATA, read_only=True)
    destinasi = []
    for jenis, nama, kota, kategori, biaya, durasi, skor in wb[
            "Paket_GA_FIKTIF"].iter_rows(min_row=2, values_only=True):
        if jenis == "destinasi":
            destinasi.append({
                "nama": str(nama), "kota": str(kota),
                "kategori": str(kategori), "biaya": float(biaya),
                "durasi": float(durasi), "skor": float(skor),
            })
    return destinasi


def hitung_fitness(kromosom, destinasi, anggaran, jumlah_hari, minat):
    total_biaya = 0
    total_durasi = 0
    total_skor = 0
    jumlah_pilih = 0
    for gen, data in zip(kromosom, destinasi):
        if gen == 1:
            jumlah_pilih += 1
            total_biaya += data["biaya"]
            total_durasi += data["durasi"]
            bonus = 20 if data["kategori"].lower() == minat.lower() else 0
            total_skor += data["skor"] + bonus

    if jumlah_pilih == 0:
        return -1000

    # Batas durasi dianggap 8 jam kunjungan per hari.
    batas_durasi = jumlah_hari * 8
    hukuman = 0
    if total_biaya > anggaran:
        hukuman += (total_biaya - anggaran) / 100
    if total_durasi > batas_durasi:
        hukuman += (total_durasi - batas_durasi) * 100
    return total_skor - hukuman


def optimasi_paket(anggaran, jumlah_hari, minat,
                   jumlah_populasi=60, jumlah_generasi=100):
    acak = random.Random(42)
    destinasi = baca_destinasi()
    jumlah_gen = len(destinasi)

    # Populasi awal: 60 paket acak, tiap destinasi peluang dipilih 15 persen.
    populasi = [[1 if acak.random() < 0.15 else 0
                 for _ in range(jumlah_gen)]
                for _ in range(jumlah_populasi)]

    def fitness(kromosom):
        return hitung_fitness(kromosom, destinasi, anggaran, jumlah_hari, minat)

    fitness_awal = sum(fitness(k) for k in populasi) / len(populasi)

    for generasi in range(jumlah_generasi):
        # Seleksi: urutkan paket dari fitness tertinggi.
        populasi.sort(key=fitness, reverse=True)
        # Elitisme: 5 paket terbaik langsung lanjut ke generasi berikutnya.
        generasi_baru = populasi[:5]

        while len(generasi_baru) < jumlah_populasi:
            # Pilih dua induk dari 20 paket terbaik.
            induk_a = acak.choice(populasi[:20])
            induk_b = acak.choice(populasi[:20])
            # Crossover: gabungkan separuh gen induk A dan separuh induk B.
            titik = acak.randint(1, jumlah_gen - 1)
            anak = induk_a[:titik] + induk_b[titik:]
            # Mutasi: tiap gen berpeluang 2 persen berubah 0 menjadi 1
            # atau 1 menjadi 0, supaya paket tidak monoton.
            anak = [1 - gen if acak.random() < 0.02 else gen for gen in anak]
            generasi_baru.append(anak)
        populasi = generasi_baru

    populasi.sort(key=fitness, reverse=True)
    terbaik = populasi[0]
    terpilih = [destinasi[i] for i, gen in enumerate(terbaik) if gen == 1]
    return {
        "destinasi": terpilih,
        "total_biaya": sum(d["biaya"] for d in terpilih),
        "total_durasi": sum(d["durasi"] for d in terpilih),
        "fitness_awal": round(fitness_awal, 1),
        "fitness_akhir": round(fitness(terbaik), 1),
    }
