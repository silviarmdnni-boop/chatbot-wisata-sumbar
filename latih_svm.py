# Tahap 3: melatih SVM intent dan SVM keramaian wisata Sumatera Barat.
# Jalankan di terminal VS Code dengan perintah: py latih_svm.py

from pathlib import Path

from openpyxl import load_workbook

from modul_svm_wisata import latih_svm_intent, latih_svm_keramaian

FILE_DATA = Path(__file__).parent / "data_wisata_sumbar.xlsx"
wb = load_workbook(FILE_DATA, read_only=True)

# Bagian 1: SVM intent, data sama dengan PyTorch tahap 2.
sheet = wb["Intent"]
daftar_kalimat, daftar_intent, daftar_grup = [], [], []
for teks, intent, grup in sheet.iter_rows(min_row=2, values_only=True):
    if teks and intent:
        daftar_kalimat.append(str(teks))
        daftar_intent.append(str(intent))
        daftar_grup.append(int(grup))

print("SVM intent wisata Sumatera Barat")
print("Jumlah kalimat:", len(daftar_kalimat))
print("Jumlah intent:", len(set(daftar_intent)))
print("Sedang melatih SVM intent, tunggu sebentar...")
akurasi, jumlah_latih, jumlah_uji = latih_svm_intent(
    daftar_kalimat, daftar_intent, daftar_grup)
print("SVM intent selesai dilatih.")
print("Data latih:", jumlah_latih, "kalimat")
print("Data uji:", jumlah_uji, "kalimat")
print(f"Akurasi data uji SVM intent: {akurasi:.2f} persen")
print("Pembanding PyTorch tahap 2: 74.86 persen")
print("File model tersimpan: model_svm_intent_wisata.pkl")
print()

# Bagian 2: SVM keramaian dari sheet simulasi.
sheet = wb["Keramaian_SVM_FIKTIF"]
daftar_fitur, daftar_label = [], []
for hari, jam, bulan, libur, cuaca, pengunjung, label in sheet.iter_rows(
        min_row=2, values_only=True):
    if label:
        daftar_fitur.append([hari, jam, bulan, libur, cuaca])
        daftar_label.append(str(label))

print("SVM keramaian wisata Sumatera Barat")
print("Jumlah data keramaian simulasi:", len(daftar_label))
print("Sedang melatih SVM keramaian, tunggu sebentar...")
akurasi, jumlah_latih, jumlah_uji = latih_svm_keramaian(
    daftar_fitur, daftar_label)
print("SVM keramaian selesai dilatih.")
print("Data latih:", jumlah_latih, "baris")
print("Data uji:", jumlah_uji, "baris")
print(f"Akurasi data uji SVM keramaian: {akurasi:.2f} persen")
print("Catatan: data keramaian adalah simulasi, bukan pengunjung asli.")
print("File model tersimpan: model_svm_keramaian_wisata.pkl")
print("Selanjutnya jalankan: py uji_svm.py")
