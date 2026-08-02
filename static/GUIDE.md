# 📚 Panduan Belajar NLP: Membangun Chatbot Sederhana Tanpa API

Selamat datang di modul pembelajaran NLP (Natural Language Processing) Day 2! 
Di sini kamu akan belajar membuat chatbot cerdas menggunakan Python **secara offline dan gratis tanpa API pihak ketiga**.

---

## 🎯 Konsep Dasar NLP yang Dipelajari

Komputer tidak mengerti teks atau kata-kata secara langsung. Komputer hanya mengerti **angka**. Oleh karena itu, kita menggunakan teknik NLP untuk mengubah teks menjadi representasi matematika.

### 1. Vectorization (Vektorisasi Teks)
Mengubah kalimat/kata menjadi sekumpulan angka (vektor).

### 2. TF-IDF (Term Frequency - Inverse Document Frequency)
TF-IDF menghitung seberapa penting suatu kata dalam sebuah kalimat dibandingkan dengan seluruh dokumen/dataset:
- **TF (Term Frequency)**: Berapa sering kata muncul dalam 1 kalimat.
- **IDF (Inverse Document Frequency)**: Seberapa unik kata tersebut di seluruh dataset. Kata umum seperti "yang", "di", "ke" akan mendapat bobot rendah, sedangkan kata kunci unik akan mendapat bobot tinggi.

### 3. Cosine Similarity (Tingkat Kemiripan Vektor)
Cosine Similarity mengukur sudut antara dua vektor teks di ruang multi-dimensi:
- Nilai **1.0**: Kedua kalimat memiliki arti/kata kunci yang identik.
- Nilai **0.0**: Kedua kalimat tidak memiliki keterkaitan sama sekali.

---

## 🛠️ Langkah-Langkah Persiapan & Memulai

### 1. Mengaktifkan Virtual Environment (`.venv`)
Buka terminal PowerShell kamu di folder project (`c:\py-project\Learn\Day 2`) lalu jalankan:

```powershell
.\.venv\Scripts\Activate.ps1
```

*(Jika ada masalah eksekusi di PowerShell, kamu bisa gunakan Command Prompt `cmd` dan jalankan `.\.venv\Scripts\activate.bat`)*

### 2. Memasang Library yang Dibutuhkan
Jalankan perintah berikut untuk menginstal `scikit-learn` dan `numpy`:

```bash
pip install -r requirements.txt
```

### 3. Menjalankan Chatbot

Kamu bisa menjalankan chatbot dalam **2 versi**:

#### 🅰️ Versi Web App Interaktif (Rekomendasi ⭐)
Jalankan server web Flask:

```bash
python app.py
```

Buka browser kamu (Chrome/Edge/Firefox) dan akses:  
👉 **`http://127.0.0.1:5000`**

Fitur di Versi Web:
- **Desain Ultra-Minimalis Monokrom (Hitam-Putih)**: Gaya bersih, tajam, dan elegan (tanpa *AI slop* / gradasi berlebihan).
- **Pengolah Markdown Teks & Spasi Paragraf**:
  - Mendukung penafsiran **Teks Tebal (`**bold**`)**, *Teks Miring (`*italic*`)*, dan `Inline Code`.
  - Memberikan jarak antar paragraf yang rapi dan nyaman dibaca.
- **Mode Tampilan Jawaban (Compact vs Full)**:
  - **Mode Compact**: Memotong jawaban panjang secara rapi dengan opsi tombol `Tampilkan Selengkapnya ▾` yang interaktif.
  - **Mode Full**: Menampilkan seluruh teks jawaban secara utuh.
- **Skor Kemiripan (Cosine Similarity Score)** dan **Tag Intent** ditampilkan pada tiap pesan secara real-time!
- Tombol saran pertanyaan cepat (*Quick Suggestions*).

#### 🅱️ Versi Terminal (CLI)
Jalankan script terminal sederhana:

```bash
python chatbot.py
```

---

## 🏋️‍♂️ Bagaimana Cara Melatih (Training) Chatbot Ini?

Pada chatbot berbasis **TF-IDF & Cosine Similarity** ini, proses *training* berlangsung secara **otomatis dan instan** setiap kali program dijalankan!

### 1. Di Mana Proses "Training" Terjadi di Kode?
Proses pelatihannya terjadi pada 2 baris kode utama di [chatbot.py](file:///c:/py-project/Learn/Day%202/chatbot.py):

```python
# 1. Membuat objek model TF-IDF
vectorizer = TfidfVectorizer()

# 2. PROSES TRAINING (fit_transform):
# Model membaca seluruh kalimat di `patterns`, mempelajari semua kosakata (vocabulary), 
# serta mengkalkulasi bobot TF-IDF untuk setiap kata.
tfidf_matrix = vectorizer.fit_transform(all_patterns)
```

### 2. Cara Melatih Chatbot dengan Pengetahuan Baru:
Jika kamu ingin chatbot-mu bisa menjawab topik baru atau mengenali kalimat baru:

1. Buka file **[intents.json](file:///c:/py-project/Learn/Day%202/intents.json)**.
2. Tambahkan topik/intent baru atau tambahkan contoh kata di `patterns`:
   ```json
   {
     "tag": "pemrograman",
     "patterns": [
       "bahasa pemrosesan apa ini",
       "kamu dibuat pakai bahasa apa",
       "python itu apa"
     ],
     "responses": [
       "Saya dibuat menggunakan bahasa pemrograman Python dan modul scikit-learn!"
     ]
   }
   ```
3. **Jalankan ulang program**:
   ```bash
   python chatbot.py
   ```
4. Model akan secara otomatis **melatih ulang dirinya (fit_transform)** dengan data terbaru di `intents.json` tanpa perlu menyimpan file checkpoint model terpisah!

---

## 💡 Perbedaan dengan Training pada Machine Learning / Deep Learning
Jika di tingkat lanjut kamu menggunakan model Klasifikasi Intent (seperti Naive Bayes, Logistic Regression, atau Neural Network/PyTorch):
1. **Fit & Extract Feature**: Mengubah kalimat menjadi vektor angka.
2. **Train Model**: Algoritma belajar memprediksi label intent berdasarkan fitur angka.
3. **Save Model**: Model yang sudah terlatih disimpan ke file seperti `model.pkl` atau `model.h5`.
4. **Predict**: Program membaca file `model.pkl` untuk menebak intent masukan pengguna.

Namun untuk tahap dasar NLP ini, **TF-IDF Vector Matching** adalah cara paling cepat, efisien, dan efektif tanpa perlu proses *save/load weights* yang rumit!

---

## 🤖 Fitur Canggih: Gemini API Fallback & Auto-Learning Dataset

Chatbot ini kini dilengkapi dengan arsitektur **Hybrid AI**:

1. **Local TF-IDF Cache (Score $\ge 25\%$)**:
   - Pertanyaan yang sudah ada di dataset lokal akan dijawab super cepat (~5 ms) dari `intents.json`.
   - Ditandai dengan badge: `⚡ Lokal (Cached)`.

2. **Gemini API Fallback (Score $< 25\%$)**:
   - Jika pertanyaan tidak ada di dataset lokal, sistem otomatis memanggil **Gemini 2.5 Flash API**.

3. **Auto-Learning (Otodidak Simpan ke Dataset)**:
   - Jawaban dari Gemini API secara **otomatis disimpan permanen** ke dalam file `intents.json`.
   - Model TF-IDF langsung melatih ulang dirinya di latar belakang.
   - **Hasilnya**: Jika pertanyaan yang sama ditanyakan lagi nanti, chatbot akan langsung menjawab dari **⚡ Lokal (Cached)** tanpa memanggil Gemini API lagi!

---

## 📂 Struktur File Project (Diperbarui)

```text
Day 2/
├── .venv/               # Virtual Environment Python
├── intents.json         # Dataset pengetahuan & pola pertanyaan bot
├── chatbot.py           # Program utama (Setiap baris ber-komentar!)
├── requirements.txt     # Daftar library (scikit-learn, numpy)
└── GUIDE.md             # Panduan belajar ini
```

---

## 💡 Cara Kerja `chatbot.py` Ringkas

1. **Load Data**: Membaca dataset `intents.json`.
2. **Training Model**: `TfidfVectorizer` mempelajari semua pola pertanyaan (`patterns`) dan mengubahnya menjadi matriks angka.
3. **Menerima Input**: Saat kamu mengetik pesan, kalimatmu diubah menjadi vektor angka.
4. **Perhitungan Kemiripan**: `cosine_similarity` membandingkan vektor masukanmu dengan semua pola di dataset.
5. **Output**: Bot memilih intent dengan nilai kemiripan tertinggi (di atas threshold `0.2`) dan memberikan respons acak yang sesuai!

---

## 🧪 Latihan & Eksperimen Mandiri

Untuk memperdalam pemahamanmu:

1. **Tambah Intent Baru**: Buka [intents.json](file:///c:/py-project/Learn/Day%202/intents.json) dan tambahkan topik baru (misal: tentang hobi, makanan kesukaan, atau pemrograman Python).
2. **Ubah Threshold**: Di [chatbot.py](file:///c:/py-project/Learn/Day%202/chatbot.py), coba ubah nilai threshold `0.2` pada baris `if best_score < 0.2:` menjadi `0.5` atau `0.1` dan amati respon bot.
3. **Uji Kata-Kata Baru**: Coba ketik kalimat dengan kata-kata yang sedikit berbeda dari dataset (misal: *"Met pagi"* alih-alih *"Selamat pagi"*) dan perhatikan bagaimana TF-IDF tetap bisa mencocokkannya.

---

Selamat belajar! Jangan ragu untuk memberikan umpan balik dan mencoba mengembangkan fitur baru! 🚀
