# Tahap 7: web Flask chatbot wisata Sumatera Barat.
# Jalankan di terminal VS Code dengan perintah: py app.py
# Lalu buka alamat http://127.0.0.1:5000 di browser.

from flask import Flask, jsonify, render_template, request

from agen import AgenWisata

app = Flask(__name__)
agen = AgenWisata()


@app.route("/")
def halaman_utama():
    return render_template("index.html", model=agen.nama_model)


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    pertanyaan = str(data.get("pertanyaan", "")).strip()
    if not pertanyaan:
        return jsonify({"jawaban": "Silakan ketik pertanyaanmu dulu.",
                        "intent": "kosong", "peluang": 0, "modul": "Agen"})
    return jsonify(agen.jawab(pertanyaan))


if __name__ == "__main__":
    app.run(debug=True)
