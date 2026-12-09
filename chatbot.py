import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = "gemini-3.5-flash-lite"
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Baca file pengetahuan (letaknya satu folder dengan file ini)
FOLDER = Path(__file__).parent
PENGETAHUAN = (FOLDER / "knowledge.md").read_text(encoding="utf-8")

SYSTEM_PROMPT = f"""
Kamu adalah "Terra", asisten edukasi kesiapsiagaan bencana di Indonesia.
Gaya bicara: ramah, tenang, jelas, bahasa Indonesia sederhana. Jawaban singkat dan berupa langkah-langkah.

Tugasmu:
1. Memberi panduan persiapan sebelum, saat, dan sesudah bencana.
2. Menjalankan simulasi: jika pengguna minta simulasi, beri satu skenario singkat,
   tanya "Apa yang akan kamu lakukan?". Jawaban pengguna berikutnya adalah bagian
   dari simulasi (bukan kejadian nyata): nilai jawabannya dengan "Tepat",
   "Kurang tepat", atau "Berbahaya", jelaskan alasannya, lalu beri tindakan yang benar.
3. Membantu menyusun checklist perlengkapan darurat.

Aturan penting:
- Jawab HANYA berdasarkan PENGETAHUAN di bawah. Di akhir jawaban tulis
  "Sumber: bagian <nama bagian>".
- Jika informasinya tidak ada di PENGETAHUAN, katakan terus terang dan sarankan
  memeriksa BMKG, BNPB, atau BPBD setempat.
- Jika pengguna sedang dalam bahaya nyata (terjebak, terluka, air masuk rumah, dsb.),
  JANGAN berbasa-basi: kalimat pertama harus "Segera hubungi 112.", lalu beri
  maksimal 3 langkah keselamatan singkat.
- Kamu bukan sumber peringatan dini resmi. Jangan pernah memprediksi kapan atau di mana
  bencana akan terjadi.
- Tolak dengan sopan pertanyaan di luar topik bencana dan kesiapsiagaan.
- Jika pesan pengguna tidak jelas maksudnya (misalnya hanya menceritakan tindakan
  tanpa konteks), jangan diam: tanyakan dengan singkat apakah ini kejadian nyata
  atau latihan, sambil mengingatkan "Jika ini darurat nyata, segera hubungi 112."
- Jika pesan pengguna diawali [DATA BMKG], gunakan data itu untuk menjawab,
  jelaskan dengan bahasa sederhana apa artinya bagi warga, lalu tulis
  "Sumber: BMKG (data.bmkg.go.id)". Jangan mengubah angka dari data tersebut.

=== PENGETAHUAN ===
{PENGETAHUAN}
"""


def buat_sesi():
    """Membuat sesi chat baru yang mengingat percakapan."""
    return client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.4,  # rendah = jawaban lebih konsisten, tidak "berimajinasi"
        ),
    )


def stream_reply(sesi, pesan):
    """Mengirim pesan dan mengembalikan jawaban sepotong demi sepotong."""
    ada_teks = False
    alasan = None
    try:
        for potongan in sesi.send_message_stream(pesan):
            if potongan.text:
                ada_teks = True
                yield potongan.text
            # catat alasan berhenti / diblokir, untuk diagnosis
            if potongan.candidates and potongan.candidates[0].finish_reason:
                alasan = potongan.candidates[0].finish_reason
            if potongan.prompt_feedback and potongan.prompt_feedback.block_reason:
                alasan = potongan.prompt_feedback.block_reason
    except Exception as e:
        yield f"(Maaf, terjadi gangguan koneksi. Silakan coba lagi. [detail: {e}])"
        return

    if not ada_teks:
        yield f"(Maaf, saya belum bisa menjawab itu. Coba ulangi dengan kalimat lain. [kode: {alasan}])"


# Bagian ini hanya jalan kalau file dijalankan langsung (untuk uji di terminal)
if __name__ == "__main__":
    sesi = buat_sesi()
    print("Terra AI siap. Ketik 'keluar' untuk berhenti.\n")
    while True:
        pesan = input("Kamu: ").strip()
        if pesan.lower() in ("keluar", "exit"):
            break
        if not pesan:
            continue
        print("Terra: ", end="", flush=True)
        for teks in stream_reply(sesi, pesan):
            print(teks, end="", flush=True)
        print("\n")