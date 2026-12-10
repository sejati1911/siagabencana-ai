# Siaga Bencana AI

Chatbot edukasi kesiapsiagaan bencana.

## Cara menjalankan
1. `python -m venv venv`
2. `venv\Scripts\activate`
3. `pip install -r requirements.txt`
4. Salin `.env.example` menjadi `.env`, isi dengan API key Gemini masing-masing
   (buat di aistudio.google.com)
5. `py app.py`, lalu buka http://127.0.0.1:5000

## Pembagian file
- Backend: `app.py`, `chatbot.py`, `bmkg.py`, `darurat.py` (Orang 1)
- Frontend: folder `static/` (Orang 2)
- Konten: `knowledge.md` (Orang 3)

## Struktur backend
- `chatbot.py`: persona, system prompt, koneksi Gemini (model gemini-3.5-flash-lite)
- `bmkg.py`: ambil data gempa terbaru dari BMKG (cache 5 menit)
- `app.py`: server Flask

## API untuk frontend
- `POST /api/chat`: kirim `{"session_id": "...", "message": "..."}`, jawaban berupa teks streaming
- `POST /api/reset`: kirim `{"session_id": "..."}` untuk memulai chat baru
- `GET /api/gempa`: data gempa terbaru (JSON: tanggal, jam, magnitudo, kedalaman,
  wilayah, potensi, dirasakan, sumber). Status 503 jika BMKG tidak bisa diakses.

`session_id` dibuat sekali per pengunjung dengan `crypto.randomUUID()`.
Wajib tampilkan label "Sumber: BMKG" di kartu gempa.