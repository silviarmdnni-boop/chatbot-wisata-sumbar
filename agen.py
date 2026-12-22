# Tahap 7: agen berbasis tujuan chatbot wisata Sumatera Barat.
# Agen menerima pertanyaan, mengenali intent, lalu memilih modul AI
# yang tepat: PyTorch atau SVM, A*, pakar dan fuzzy, atau genetika.

import difflib
import re
from pathlib import Path

from openpyxl import load_workbook

from modul_astar_wisata import baca_peta, cari_rute, nama_rapi
from modul_genetika_wisata import optimasi_paket
from modul_pakar_fuzzy_wisata import beri_rekomendasi

FILE_DATA = Path(__file__).parent / "data_wisata_sumbar.xlsx"


def baca_sheet(nama_sheet):
    wb = load_workbook(FILE_DATA, read_only=True)
    baris = list(wb[nama_sheet].iter_rows(values_only=True))
    judul = baris[0]
    return [dict(zip(judul, isi)) for isi in baris[1:] if any(isi)]


class AgenWisata:
    def __init__(self):
        self.jawaban = {d["intent"]: d["jawaban"]
                        for d in baca_sheet("Jawaban")}
        self.destinasi = baca_sheet("Destinasi")
        self.kuliner = baca_sheet("Kuliner")
        self.koordinat, self.graf = baca_peta()
        self.pengenal, self.nama_model = self._muat_pengenal_intent()

    def _muat_pengenal_intent(self):
        # Utamakan PyTorch tahap 2, apabila modelnya belum dilatih
        # agen memakai SVM tahap 3 supaya web tetap bisa dibuka.
        try:
            from modul_intent_wisata import PengenalIntentPyTorch
            return PengenalIntentPyTorch(), "PyTorch"
        except Exception:
            pass
        try:
            from modul_svm_wisata import PengenalIntentSVM
            return PengenalIntentSVM(), "SVM"
        except Exception:
            return None, "aturan kata kunci"

    def kenali_intent(self, pertanyaan):
        teks = pertanyaan.lower().strip()
        if teks in ("halo", "hallo", "hai", "hi", "assalamualaikum",
                    "selamat pagi", "selamat siang", "selamat sore"):
            return "salam", 1.0
        if "rute" in teks or "jarak" in teks:
            return "rute_wisata", 1.0
        if "makanan" in teks or "kuliner" in teks:
            return "kuliner", 1.0
        if "paket" in teks:
            return "paket_wisata", 1.0
        if "rekomendasi" in teks:
            return "rekomendasi_wisata", 1.0
        if self.pengenal is not None:
            return self.pengenal.prediksi(pertanyaan)
        return "info_destinasi", 0.5

    def cari_node(self, teks):
        # Temukan nama lokasi pada pertanyaan, typo ringan tetap diterima.
        teks = teks.lower()
        alias = {"jam gadang": "Bukittinggi", "ngarai": "Ngarai_Sianok",
                 "istana": "Istana_Pagaruyung", "harau": "Lembah_Harau"}
        ditemukan = []
        for nama_alias, node in alias.items():
            if nama_alias in teks:
                ditemukan.append((teks.index(nama_alias), node))
        for node in self.koordinat:
            nama = node.lower().replace("_", " ")
            if nama in teks:
                ditemukan.append((teks.index(nama), node))
        hasil = []
        for _, node in sorted(ditemukan):
            if node not in hasil:
                hasil.append(node)
        return hasil

    def jawab_rute(self, pertanyaan):
        node = self.cari_node(pertanyaan)
        if len(node) < 2:
            return ("Rute Wisata\n\nSebutkan lokasi awal dan tujuan.\n"
                    "Contoh: Rute dari Padang ke Jam Gadang")
        awal, tujuan = node[0], node[1]
        rute_a, jarak_a, _ = cari_rute(
            self.koordinat, self.graf, awal, tujuan, "astar")
        rute_g, jarak_g, _ = cari_rute(
            self.koordinat, self.graf, awal, tujuan, "greedy")
        urutan_a = " -> ".join(nama_rapi(n) for n in rute_a)
        urutan_g = " -> ".join(nama_rapi(n) for n in rute_g)
        return (f"Rute {nama_rapi(awal)} ke {nama_rapi(tujuan)}\n\n"
                f"1. A*: {urutan_a}\n"
                f"Jarak A*: {jarak_a:.0f} km\n\n"
                f"2. Greedy: {urutan_g}\n"
                f"Jarak Greedy: {jarak_g:.0f} km\n\n"
                "Catatan: jarak adalah perkiraan jalan untuk latihan A*.")

    def baca_kebutuhan(self, pertanyaan):
        teks = pertanyaan.lower()
        angka = [int(a.replace(".", "")) for a in
                 re.findall(r"\d[\d.]*", teks)]
        anggaran = 500000
        hari = 2
        for nilai in angka:
            if nilai >= 10000:
                anggaran = nilai
            elif 1 <= nilai <= 14:
                hari = nilai
        minat = "alam"
        for pilihan in ("alam", "budaya", "pantai", "kuliner",
                        "sejarah", "keluarga"):
            if pilihan in teks:
                minat = pilihan
        return anggaran, hari, minat

    def jawab_rekomendasi(self, pertanyaan):
        anggaran, hari, minat = self.baca_kebutuhan(pertanyaan)
        hasil = beri_rekomendasi(anggaran, hari, minat)
        pilihan = "\n".join(f"{i}. {nama}" for i, nama in
                            enumerate(hasil["destinasi"], 1))
        return (f"Rekomendasi Wisata\n\n"
                f"Anggaran: Rp{anggaran:,}\n"
                f"Jumlah hari: {hari} hari\n"
                f"Minat: {minat}\n\n"
                f"Jenis wisata: {hasil['jenis']}\n"
                f"Skor fuzzy: {hasil['skor_fuzzy']} ({hasil['tingkat']})\n\n"
                f"Pilihan destinasi:\n{pilihan}")

    def jawab_paket(self, pertanyaan):
        anggaran, hari, minat = self.baca_kebutuhan(pertanyaan)
        hasil = optimasi_paket(anggaran, hari, minat)
        pilihan = "\n".join(
            f"{i}. {d['nama']} ({d['kota']}, {d['kategori']})"
            for i, d in enumerate(hasil["destinasi"], 1))
        return (f"Paket Wisata Hasil Algoritma Genetika\n\n"
                f"Anggaran: Rp{anggaran:,}\n"
                f"Jumlah hari: {hari} hari\n"
                f"Minat: {minat}\n"
                f"Total biaya simulasi: Rp{hasil['total_biaya']:,.0f}\n"
                f"Total durasi: {hasil['total_durasi']:.1f} jam\n"
                f"Fitness awal: {hasil['fitness_awal']}\n"
                f"Fitness akhir: {hasil['fitness_akhir']}\n\n"
                f"Destinasi terpilih:\n{pilihan}\n\n"
                "Catatan: biaya dan skor destinasi adalah data simulasi.")

    def jawab_destinasi(self, pertanyaan):
        teks = pertanyaan.lower()
        for data in self.destinasi:
            if str(data["nama"]).lower() in teks:
                return (f"Info Destinasi\n\n"
                        f"Nama: {data['nama']}\n"
                        f"Lokasi: {data['kota_kabupaten']}\n"
                        f"Kategori: {data['kategori']}\n"
                        f"Deskripsi: {data['deskripsi']}\n"
                        f"Tiket simulasi: Rp{data['tiket_simulasi_rp']:,}\n"
                        f"Jam buka simulasi: {data['jam_buka_simulasi']}\n\n"
                        "Catatan: harga dan jam resmi cek ke pengelola.")
        return self.jawaban.get("info_destinasi", "Sebutkan nama destinasi.")

    def jawab_kuliner(self):
        pilihan = "\n".join(
            f"{i}. {d['nama']}: {d['deskripsi']} ({d['daerah']})"
            for i, d in enumerate(self.kuliner[:8], 1))
        return f"Kuliner Khas Sumatera Barat\n\n{pilihan}"

    def jawab(self, pertanyaan):
        intent, peluang = self.kenali_intent(pertanyaan)
        modul = f"Intent {self.nama_model}"
        if intent == "rute_wisata" or intent == "jarak_tempuh":
            teks = self.jawab_rute(pertanyaan)
            modul = "A* dan Greedy"
        elif intent == "rekomendasi_wisata":
            teks = self.jawab_rekomendasi(pertanyaan)
            modul = "Sistem pakar dan fuzzy"
        elif intent == "paket_wisata":
            teks = self.jawab_paket(pertanyaan)
            modul = "Algoritma genetika"
        elif intent == "info_destinasi":
            teks = self.jawab_destinasi(pertanyaan)
        elif intent in ("kuliner", "oleh_oleh"):
            teks = self.jawab_kuliner()
        else:
            teks = self.jawaban.get(
                intent, "Maaf, saya belum memahami pertanyaan itu.")
        return {"jawaban": teks, "intent": intent,
                "peluang": round(float(peluang) * 100, 1), "modul": modul}
