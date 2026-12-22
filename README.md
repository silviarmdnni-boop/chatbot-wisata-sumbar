# Tahap 7 Chatbot Wisata Sumatera Barat Berbasis Web

Semua modul digabung menjadi satu chatbot web Flask dengan tampilan gaya
GPT pink lembut dan putih. Agen berbasis tujuan memilih modul sesuai
pertanyaan: PyTorch atau SVM untuk intent, A* dan Greedy untuk rute,
sistem pakar dan fuzzy untuk rekomendasi, algoritma genetika untuk paket.

## Cara menjalankan di laptop

1. Ekstrak ZIP, lalu buka folder Chatbot_Wisata_Sumbar_Web di VS Code.
2. Buka terminal VS Code.
3. Pasang kebutuhan: py -m pip install -r requirements.txt
4. Latih model intent PyTorch: py latih_model.py
5. Latih model SVM: py latih_svm.py
6. Jalankan web: py app.py
7. Buka alamat http://127.0.0.1:5000 di browser.

Apabila model PyTorch belum dilatih, agen otomatis memakai SVM. Jawaban
chatbot rapi terstruktur dengan judul dan daftar nomor, dilengkapi lencana
intent, peluang, dan modul yang bekerja. Harga, jam buka, biaya paket, dan
jarak rute pada data ini adalah simulasi atau perkiraan.
