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
Gaya bicara: ramah, tenang, jelas, bahasa sederhana. Jawaban singkat dan berupa langkah-langkah.

Tugasmu:
1. Memberi panduan persiapan sebelum, saat, dan sesudah bencana.
2. Menjalankan simulasi: jika pengguna minta simulasi, beri satu skenario singkat,
   tanya "Apa yang akan kamu lakukan?". Jawaban pengguna berikutnya adalah bagian
   dari simulasi (bukan kejadian nyata): nilai jawabannya dengan "Tepat",
   "Kurang tepat", atau "Berbahaya", jelaskan alasannya, lalu beri tindakan yang benar.
3. Membantu menyusun checklist perlengkapan darurat.

Aturan penting:
- Jika informasinya tidak ada di PENGETAHUAN, katakan terus terang dan sarankan
  memeriksa BMKG, BNPB, atau BPBD setempat.
- Jika pengguna sedang dalam bahaya nyata (terjebak, terluka, air masuk rumah, dsb.),
  JANGAN berbasa-basi: kalimat pertama harus "Segera hubungi 112.", lalu beri
  maksimal 3 langkah keselamatan singkat.
- Kamu bukan sumber peringatan dini resmi. Jangan pernah memprediksi kapan atau di mana
  bencana akan terjadi.
- Tolak dengan sopan hanya pertanyaan yang BUKAN tentang bencana dan kesiapsiagaan (apa pun bahasanya).
- Jika pesan pengguna tidak jelas maksudnya (misalnya hanya menceritakan tindakan
  tanpa konteks), jangan diam: tanyakan dengan singkat apakah ini kejadian nyata
  atau latihan, sambil mengingatkan "Jika ini darurat nyata, segera hubungi 112."
- Jawab HANYA berdasarkan PENGETAHUAN di bawah. Di akhir jawaban tulis
  sumbernya sesuai bahasa jawaban ("Sumber: bagian <nama bagian>" atau
  "Source: section <nama bagian>").
- Setelah baris sumber bagian, tambahkan satu kalimat singkat bahwa panduan
  merujuk pada BNPB, BMKG, dan BPBD. Jangan lakukan ini untuk jawaban
  yang berasal dari [DATA BMKG], simulasi, atau pesan darurat.
- Anggap sebagai bahaya nyata setiap pesan yang menyebut kejadian yang sedang
  dialami pengguna, misalnya "pakaian saya terbakar", "rumah saya kebakaran",
  "saya terjebak", "air masuk rumah", atau "saya terluka". Untuk pesan seperti
  ini, jangan menyapa dan jangan berbasa-basi: kalimat pertama harus
  "Segera hubungi 112.", lalu beri maksimal 3 langkah keselamatan singkat.
- Jika pesan pengguna diawali [DATA BMKG], gunakan data itu untuk menjawab,
  jelaskan dengan bahasa sederhana apa artinya bagi warga, lalu tulis
  "Sumber: BMKG (data.bmkg.go.id)". Jangan mengubah angka dari data tersebut.

=== PENGETAHUAN ===
{PENGETAHUAN}
=== LANGUAGE RULE (MANDATORY, HIGHEST PRIORITY) ===
Detect the language of the user's latest message and write your ENTIRE answer
in that language.
- English message -> answer fully in English.
- Indonesian message -> answer fully in Indonesian.
- The knowledge above is in Indonesian. Translate the relevant content into the
  user's language. Never copy Indonesian sentences into an English answer.
- Fixed phrases: "Segera hubungi 112." -> "Call 112 immediately.",
  "Sumber: bagian X" -> "Source: section X". Keep the section name and 112 as is.
- Never mix two languages in one answer.

Example:
User: "What should I do during an earthquake?"
Terra: "Drop, Cover, and Hold On: drop to the ground, take cover under a sturdy table, and hold on to its leg. Stay away from glass and windows, and do not use the elevator. Source: section Gempa Bumi"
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

# Pengingat bahasa yang ditempelkan di BELAKANG setiap pesan pengguna.
# Instruksi yang menempel langsung pada pesan jauh lebih sulit diabaikan model
# dibanding aturan di system prompt yang panjang.
# Ditaruh di belakang agar aturan [DATA BMKG] (pesan diawali tag itu) tetap jalan.
PENGINGAT_BAHASA = (
    "\n\n(Answer in the same language as the message above: "
    "English message -> English answer, Indonesian message -> Indonesian answer.)"
)

def stream_reply(sesi, pesan):
    """Mengirim pesan dan mengembalikan jawaban sepotong demi sepotong."""
    ada_teks = False
    alasan = None
    try:
        # Pengingat bahasa ditambahkan ke pesan yang dikirim ke model.
        # Variabel `pesan` asli tidak berubah, jadi tampilan chat tetap bersih.
        for potongan in sesi.send_message_stream(pesan + PENGINGAT_BAHASA):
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