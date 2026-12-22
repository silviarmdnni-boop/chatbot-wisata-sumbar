# Tahap 2: melatih model intent PyTorch dari data wisata Sumatera Barat.
# Jalankan di terminal VS Code dengan perintah: py latih_model.py

from pathlib import Path

from openpyxl import load_workbook

from modul_intent_wisata import latih_model_intent

FILE_DATA = Path(__file__).parent / "data_wisata_sumbar.xlsx"

# Baca sheet Intent dari Excel: teks, intent, grup_kalimat_dasar.
wb = load_workbook(FILE_DATA, read_only=True)
sheet = wb["Intent"]
daftar_kalimat, daftar_intent, daftar_grup = [], [], []
for teks, intent, grup in sheet.iter_rows(min_row=2, values_only=True):
    if teks and intent:
        daftar_kalimat.append(str(teks))
        daftar_intent.append(str(intent))
        daftar_grup.append(int(grup))

print("Data intent wisata Sumatera Barat")
print("Jumlah kalimat:", len(daftar_kalimat))
print("Jumlah intent:", len(set(daftar_intent)))
print("Sedang melatih model PyTorch, tunggu sebentar...")

akurasi, jumlah_latih, jumlah_uji, jumlah_kata = latih_model_intent(
    daftar_kalimat, daftar_intent, daftar_grup)

print("Model intent PyTorch selesai dilatih.")
print("Data latih:", jumlah_latih, "kalimat")
print("Data uji:", jumlah_uji, "kalimat")
print("Jumlah kata dikenal model:", jumlah_kata)
print(f"Akurasi data uji: {akurasi:.2f} persen dari {jumlah_uji} kalimat uji")
print("File model tersimpan: model_intent_wisata.pt")
print("Selanjutnya jalankan: py uji_model.py")
