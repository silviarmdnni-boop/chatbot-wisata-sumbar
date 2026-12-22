# Tahap 5: sistem pakar dan logika fuzzy rekomendasi wisata Sumatera Barat.
# Sistem pakar memakai aturan jika-maka dari anggaran, jumlah hari, dan minat.
# Fuzzy memberi skor kecocokan bertingkat, bukan hanya cocok atau tidak.

REKOMENDASI = {
    "wisata kota dekat dan murah": [
        "Pantai Padang", "Museum Adityawarman", "Masjid Raya Sumatera Barat"],
    "paket keliling sumbar": [
        "Jam Gadang", "Istana Pagaruyung", "Danau Maninjau", "Lembah Harau"],
    "wisata pantai padang pariaman": [
        "Pantai Air Manis", "Pantai Gandoriah", "Pulau Angso Duo"],
    "wisata budaya tanah datar": [
        "Istana Pagaruyung", "Desa Wisata Pariangan", "Istana Silindung Bulan"],
    "wisata kuliner padang bukittinggi": [
        "Rendang", "Sate Padang", "Nasi Kapau", "Teh Talua"],
    "wisata alam bukittinggi danau": [
        "Ngarai Sianok", "Danau Maninjau", "Lembah Harau"],
}


def rekomendasi_pakar(anggaran, jumlah_hari, minat):
    # Aturan pakar jika-maka, urut dari yang paling khusus.
    minat = minat.lower().strip()
    if anggaran <= 200000 and jumlah_hari == 1:
        return "wisata kota dekat dan murah"
    if jumlah_hari >= 3 and anggaran >= 1000000:
        return "paket keliling sumbar"
    if minat == "pantai":
        return "wisata pantai padang pariaman"
    if minat == "budaya":
        return "wisata budaya tanah datar"
    if minat == "kuliner":
        return "wisata kuliner padang bukittinggi"
    return "wisata alam bukittinggi danau"


def derajat_anggaran(anggaran):
    # Anggaran kecil bernilai rendah, anggaran besar bernilai tinggi.
    if anggaran <= 200000:
        return 30
    if anggaran <= 500000:
        return 60
    if anggaran <= 1000000:
        return 85
    return 100


def derajat_waktu(jumlah_hari):
    # Waktu liburan lebih lama membuat pilihan wisata makin leluasa.
    if jumlah_hari <= 1:
        return 40
    if jumlah_hari == 2:
        return 70
    return 100


def skor_fuzzy(anggaran, jumlah_hari, minat):
    # Skor kecocokan fuzzy dari anggaran, waktu, dan minat.
    # Minat yang jelas memberi nilai penuh, minat kosong memberi nilai tengah.
    nilai_anggaran = derajat_anggaran(anggaran)
    nilai_waktu = derajat_waktu(jumlah_hari)
    nilai_minat = 100 if minat.lower().strip() in (
        "alam", "budaya", "pantai", "kuliner") else 50
    skor = 0.4 * nilai_anggaran + 0.3 * nilai_waktu + 0.3 * nilai_minat
    if skor < 55:
        tingkat = "rendah"
    elif skor < 80:
        tingkat = "sedang"
    else:
        tingkat = "tinggi"
    return round(skor, 1), tingkat


def beri_rekomendasi(anggaran, jumlah_hari, minat):
    jenis = rekomendasi_pakar(anggaran, jumlah_hari, minat)
    skor, tingkat = skor_fuzzy(anggaran, jumlah_hari, minat)
    return {
        "jenis": jenis,
        "destinasi": REKOMENDASI[jenis],
        "skor_fuzzy": skor,
        "tingkat": tingkat,
    }
