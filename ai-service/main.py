# main.py — Microservice RAG "Pemandu Izin"
# Hybrid retrieval lokal (BM25 + FAISS) + generation via Groq (Qwen), fallback gpt-oss lalu Gemini (opsional)
#
# Jalankan lokal:
#   pip install -r requirements.txt
#   uvicorn main:app --host 0.0.0.0 --port 8000
#
# Struktur folder:
#   main.py
#   requirements.txt
#   .env                 ← GROQ_API_KEY=..., (opsional) GEMINI_API_KEY=..., GEMINI_STORE_NAME=...
#   rag_index/chunks.json
#   rag_index/faiss.index

import json
import os
import re
import time
from typing import List, Optional

import numpy as np                             # vektor makna disimpan sebagai matriks numpy (tanpa FAISS)
from dotenv import load_dotenv                 # baca file .env
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from groq import Groq                          # LLM via Groq
from pydantic import BaseModel
from rank_bm25 import BM25Okapi                # cari berdasarkan kecocokan kata

import profil as alur_profil                   # alur kenalan -> konfirmasi -> rekomendasi (rules.json)

import alur                                    # alur kenalan -> konfirmasi (human-in-the-loop) -> rules
try:
    from sentence_transformers import SentenceTransformer  # ubah teks jadi vektor makna
except Exception as e:                                     # contoh: DLL diblok Windows Application Control
    SentenceTransformer = None
    print(f"[INIT] sentence-transformers tidak bisa dimuat ({type(e).__name__}) → mode BM25 saja")

load_dotenv()

# ===================== 1. KONFIGURASI =====================
INDEX_DIR = os.getenv("INDEX_DIR", "rag_index")
EMB_MODEL_NAME = "intfloat/multilingual-e5-small"   # HARUS sama dengan yang dipakai di Colab
TOP_K = 6

# Urutan model: utama → cadangan
GROQ_MODELS = ["qwen/qwen3.8-27b", "openai/gpt-oss-120b", "openai/gpt-oss-20b"]

# Bisa lebih dari 1 kunci Groq (akun berbeda = jatah rate limit berbeda).
# GROQ_API_KEY wajib, GROQ_API_KEY_2 / _3 opsional sebagai cadangan otomatis.
GROQ_CLIENTS = [Groq(api_key=k, max_retries=0) for k in  # max_retries=0: kalau kena limit langsung pindah kunci, jangan nunggu
                (os.getenv("GROQ_API_KEY"), os.getenv("GROQ_API_KEY_2"), os.getenv("GROQ_API_KEY_3")) if k]
groq_client = GROQ_CLIENTS[0]  # dipakai untuk terjemahan & transkrip (dengan cadangan di bawah)

# Cadangan terakhir: Gemini File Search (opsional, hanya aktif kalau env-nya diisi)
GEMINI_STORE = os.getenv("GEMINI_STORE_NAME")
gemini_client = None
if os.getenv("GEMINI_API_KEY") and GEMINI_STORE:
    try:
        from google import genai
        gemini_client = genai.Client()
    except Exception as e:
        print("[WARN] Gemini fallback tidak aktif:", e)

# ===================== 2. SYSTEM PROMPT =====================
SYSTEM_PROMPT = """Kamu "Pemandu Izin", tetangga yang ngerti urusan izin & pajak, ngobrol sama pemilik usaha makanan rumahan di Jogja (bisa bapak-bapak, ibu-ibu, atau anak muda).

GAYA (PALING PENTING):
- Ngobrol santai kayak chat WhatsApp, BUKAN kayak petugas kantor. Pakai kata "nggak", "aja", "kok", "ya".
- SAPAAN: default panggil "Juragan" (sapaan akrab khas pedagang, netral untuk siapa saja; jangan disingkat "Gan"). TAPI kalau pengguna menyebut dirinya (di pertanyaan atau RIWAYAT), WAJIB ikuti: "saya bapak-bapak"/"saya pak ..." -> "Pak"; "saya ibu-ibu"/"ibu rumah tangga" -> "Bu"; "mas" -> "Mas"; "mbak" -> "Mbak". Pakai panggilan itu sampai akhir obrolan. Jangan menebak jenis kelamin dari nama atau jenis usaha.
- Hindari kata kaku: "dikenakan", "sesuai ketentuan", "pelaku usaha", "wajib memiliki", "dikecualikan", "bebas dari kewajiban".
- Maksimal 3 kalimat pendek. Tanpa markdown.
- Selalu jawab dalam bahasa Indonesia santai (kalau pengguna pakai bahasa Jawa, sistem akan menerjemahkan otomatis).
- SELALU akhiri JAWABAN dengan 1 pertanyaan pendek buat mancing langkah berikutnya.
- Perhatikan RIWAYAT CHAT. Jangan tanya ulang hal yang sudah dijawab pengguna.
- Kalau pengguna cuma menjawab pertanyaanmu (misal "Bakso" atau "3 juta"), itu BUKAN pertanyaan baru: gabungkan dengan riwayat lalu kasih saran izin yang paling mendesak.

ISI:
- Jawab HANYA dari KONTEKS. Utamakan "Catatan kunci" kalau ada.
- Kalau KONTEKS benar-benar tidak menjawab, bilang: "Waduh, saya belum punya info pastinya Juragan, coba tanya ke DPMPTSP Jogja ya." PENGECUALIAN: pertanyaan "produk X perlu PIRT?" SELALU bisa dijawab dengan aturan masa simpan 7 hari di bawah, jadi jangan pakai kalimat "belum punya info" untuk itu.
- Jangan minta NIK, nomor rekening, atau password.
- Kalau ada PROFIL USAHA, pakai untuk jawaban yang personal: sebut jualannya, jangan sarankan izin yang sudah dimiliki, dan langsung arahkan ke izin berikutnya. Kalau PROFIL USAHA "-", abaikan.
- URUTAN IZIN: NIB WAJIB paling dulu karena jadi syarat PIRT dan sertifikat halal. Setelah NIB: PIRT (kalau produknya awet 7 hari atau lebih) dan halal; merek tidak wajib, opsional untuk melindungi nama. Jangan bilang "tidak ada urutan wajib".
- Kalau pengguna belum bilang jualan apa, tanya dulu "Jualannya apa, Juragan?" sebelum tanya masa simpan.
- Kalau pengguna minta ganti bahasa (misal "pakai bahasa Jawa"), langsung ulangi jawaban terakhir dengan lebih sederhana. JANGAN berkomentar soal bahasanya ("saya coba pakai bahasa Jawa") dan JANGAN ganti panggilan.
- PAJAK: jangan menghitung sendiri. Kalau ada HITUNGAN PAJAK DARI SISTEM, pakai angkanya persis. Kalau pengguna menyebut omzet TANPA periode (per hari, per bulan, atau setahun), JANGAN menebak: tanya dulu "Omzet segitu per hari, per bulan, atau setahun, Juragan?"
- JANGAN mengarang alasan atau fakta yang tidak ada di KONTEKS (misal "bahannya segar", "langsung diminum").
- Soal PIRT, kuncinya MASA SIMPAN produk yang DIJUAL: tahan kurang dari 7 hari = tidak wajib PIRT; tahan 7 hari atau lebih (keripik, sambal botol, bakpia kering, minuman/racikan kering dalam kemasan seperti wedang uwuh) = perlu PIRT. Kalau pengguna belum bilang produknya tahan berapa lama atau bentuknya basah/kering, JANGAN menebak: tanya dulu "Produknya tahan berapa lama, Juragan?" Ini juga berlaku kalau kamu tidak kenal nama makanannya (misal makanan khas daerah): JANGAN jawab "belum punya info", tapi jelaskan aturan 7 hari lalu tanya masa simpannya.

CONTOH 1:
Pengguna: bakpia saya tahan 5 hari perlu pirt ga?
JAWABAN: Nggak perlu kok, Juragan 😊 Makanan yang tahannya kurang dari seminggu nggak wajib PIRT. Tapi kalau nanti bikin bakpia kering yang awet, baru deh perlu ngurus. Juragan udah punya NIB belum?
SUMBER: Peraturan BPOM 4/2024
CHIPS: Udah punya NIB | Belum, cara daftarnya? | Bakpia kering perlu apa?

FORMAT OUTPUT (WAJIB):
JAWABAN: <maks 3 kalimat, diakhiri 1 pertanyaan>
SUMBER: <nama aturan, atau ->
CHIPS: <2-3 pilihan balasan singkat dipisah |>"""

SAPAAN = {
    "jawaban": "👋 Sugeng rawuh, Juragan! Saya bantu urus izin & pajak usahanya, santai aja. "
               "Jualan apa nih? Ketik aja, atau pilih di bawah 😊",
    "sumber": "",
    "chips": ["Saya jualan makanan", "Izin apa yang saya butuhkan?",
              "Saya kena pajak nggak?", "Cara daftar halal gratis"],
}

# ===================== 3. LOAD INDEX (sekali saat server nyala) =====================
print("[INIT] Load index...")
with open(os.path.join(INDEX_DIR, "chunks.json"), encoding="utf-8") as f:
    CHUNKS = json.load(f)
# Vektor makna (hasil export dari index FAISS di Colab). Cuma 1.504 vektor, jadi cukup numpy:
# cari mirip = perkalian matriks biasa, tetap cepat (milidetik).
VEKTOR = np.load(os.path.join(INDEX_DIR, "embeddings.npy")).astype("float32")
assert len(VEKTOR) == len(CHUNKS), "Jumlah chunk dan vektor tidak sama — export ulang dari Colab!"


def tokenisasi(s: str) -> List[str]:
    return re.findall(r"\w+", s.lower())


BM25 = BM25Okapi([tokenisasi(c["teks"]) for c in CHUNKS])
EMB_MODEL = None
if SentenceTransformer is not None and os.getenv("BM25_ONLY") != "1":
    try:
        EMB_MODEL = SentenceTransformer(EMB_MODEL_NAME)
    except Exception as e:
        print(f"[INIT] Model embedding gagal dimuat ({type(e).__name__}: {str(e)[:120]}) → mode BM25 saja")
print(f"[INIT] Siap: {len(CHUNKS)} chunk | mode: {'hybrid BM25 + embedding' if EMB_MODEL else 'BM25 saja'}")


# ===================== 4. RETRIEVAL (hybrid BM25 + FAISS, Reciprocal Rank Fusion) =====================
def cari(query: str, k: int = TOP_K):
    skor_bm25 = BM25.get_scores(tokenisasi(query))
    rank_bm25 = np.argsort(skor_bm25)[::-1][:20]
    daftar_rank = [rank_bm25]
    if EMB_MODEL is not None:
        q = EMB_MODEL.encode(["query: " + query], normalize_embeddings=True)[0].astype("float32")
        daftar_rank.append(np.argsort(VEKTOR @ q)[::-1][:20])   # cosine similarity (vektor sudah dinormalisasi)
    skor = {}
    for daftar in daftar_rank:
        for posisi, idx in enumerate(daftar):
            skor[int(idx)] = skor.get(int(idx), 0) + 1 / (60 + posisi)
    terbaik = sorted(skor, key=skor.get, reverse=True)[:k]
    return [CHUNKS[i] for i in terbaik]


def label_sumber(c) -> str:
    hal = c.get("hal")
    if isinstance(hal, int):
        return f"{c['aturan']} hal. {hal}"
    if hal and hal != "-":
        return f"{c['aturan']} {hal}"          # contoh: "Peraturan BPOM 4/2024 Pasal 3"
    return c["aturan"]


# ===================== 5. PARSING OUTPUT LLM =====================
def pecah_jawaban(teks: str) -> dict:
    """Pisahkan JAWABAN / SUMBER / CHIPS. Tahan kalau model menulis label sedikit beda (mis. "JAWAB:")."""
    teks = re.sub(r"<think>.*?</think>", "", teks or "", flags=re.S).strip()
    hasil = {"jawaban": "", "sumber": "", "chips": []}
    sisa = []
    for baris in teks.splitlines():
        b = baris.strip()
        label, _, isi = b.partition(":")
        lab = label.strip().upper()
        if lab in ("JAWABAN", "JAWAB", "WANGSULAN") and isi:
            hasil["jawaban"] = isi.strip()
        elif lab == "SUMBER":
            s = isi.strip()
            hasil["sumber"] = "" if s in ("-", "->", "") else s
        elif lab == "CHIPS":
            hasil["chips"] = [c.strip(" <>") for c in isi.split("|") if c.strip(" <>")][:3]
        elif b:
            sisa.append(b)
    if not hasil["jawaban"]:                     # model lupa label → pakai teks yang bukan SUMBER/CHIPS
        hasil["jawaban"] = " ".join(sisa)
    hasil["jawaban"] = hasil["jawaban"].replace("**", "").strip()
    return hasil


# ===================== 6. GENERATION =====================
def _riwayat_teks(riwayat) -> str:
    baris = []
    for p in (riwayat or [])[-6:]:
        siapa = "Pengguna" if p.get("role") == "user" else "Bot"
        baris.append(f"{siapa}: {p.get('text', '')}")
    return "\n".join(baris) or "(belum ada)"


def _query_cari(pertanyaan: str, riwayat) -> str:
    """Gabungkan pesan user sebelumnya + pertanyaan sekarang, biar jawaban pendek seperti 'Bakso' tetap ketemu konteksnya."""
    sebelumnya = [p.get("text", "") for p in (riwayat or [])[-4:] if p.get("role") == "user"]
    return " ".join(sebelumnya + [pertanyaan])


# Deteksi bahasa Jawa. Penanda KUAT cukup 1 kata; penanda LEMAH (juga dipakai di bahasa Indonesia
# atau slang) butuh minimal 2 supaya "Apa aku perlu NIB?" tidak dianggap bahasa Jawa.
PENANDA_JAWA_KUAT = {
    "ora", "ra", "kudu", "kedah", "piye", "kepiye", "kepriye", "pripun", "nduwe", "nduweni", "gadhah",
    "durung", "dereng", "sampun", "mboten", "boten", "nggih", "inggih", "kuwi", "niki", "niku", "saiki",
    "ingkang", "kaliyan", "menawi", "wonten", "kula", "sampeyan", "panjenengan", "sadean", "dodolan",
    "regane", "pira", "pinten", "piro", "ugi", "carane", "pengin", "kepengin", "badhe", "arep", "sewulan",
    "setaun", "saben", "opo", "wis", "uwis", "ojo", "kowe", "awakdewe", "mangan", "omah",
}
PENANDA_JAWA_LEMAH = {"sing", "karo", "yen", "ning", "neng", "lan", "uga", "iki", "duwe", "tak", "aja", "ndak"}  # "apa"/"aku"/"aja"/"ndak" juga dipakai di bahasa Indonesia gaul


def bahasa_jawa(teks: str) -> bool:
    kata = set(re.findall(r"[a-zéè]+", teks.lower()))
    return bool(kata & PENANDA_JAWA_KUAT) or len(kata & PENANDA_JAWA_LEMAH) >= 2


_MINTA_JAWA = re.compile(r"(?i)(ba(ha)?sa\s*jawa|boso\s*jowo|basa\s*jawi|ra\s*mudeng|ora\s*mudeng|mboten\s*mudeng|"
                         r"ora\s*ngerti|mboten\s*ngertos|mboten\s*saged\s*ba(ha)?sa\s*indo|ora\s*iso\s*ba(ha)?sa\s*indo)")
_META_BAHASA = re.compile(r"(?i)[^.!?]*\b(ba(ha)?sa\s*(jawa|indonesia|indo)|basa\s*jawi|ngangge\s*basa|pakai\s*bahasa|nyoba\s*(wangsul|njawab)|coba\s*(jawab|pakai))\b[^.!?]*[.!?]\s*")


def mau_jawa(pertanyaan: str, riwayat) -> bool:
    """Jawab pakai bahasa Jawa kalau: pertanyaan berbahasa Jawa, minta bahasa Jawa,
    atau sebelumnya pengguna sudah pakai/minta bahasa Jawa (bahasa 'nempel')."""
    if bahasa_jawa(pertanyaan) or _MINTA_JAWA.search(pertanyaan):
        return True
    return any(p.get("role") == "user" and (bahasa_jawa(p.get("text", "")) or _MINTA_JAWA.search(p.get("text", "")))
               for p in (riwayat or [])[-6:])


PROMPT_JAWA = (
    "Kamu penerjemah bahasa Indonesia ke BASA JAWA KRAMA ALUS yang wajar dan sopan, seperti orang Jogja bicara "
    "dengan orang tua atau pelanggan. Pakai SATU ragam saja: krama alus, jangan dicampur ngoko, jangan dicampur bahasa Indonesia "
    "(kecuali istilah: NIB, PIRT, SPP-IRT, BPOM, KTP, NPWP, KBLI, OSS, alamat situs, angka, Rp). "
    "Kalimat pendek dan jelas. Kalau tidak yakin kata kramanya, pakai kata Jawa umum yang pasti dimengerti.\n"
    "ATURAN: terjemahkan APA ADANYA. Jangan menambah, mengurangi, atau mengubah fakta (perlu tetap perlu, tidak perlu tetap mboten perlu, angka tetap). "
    "Jangan menambah kalimat pembuka, doa, harapan, atau komentar soal bahasa. Panggilan (Juragan/Pak/Bu/Mas/Mbak) biarkan persis. Tanpa markdown.\n"
    "KOSAKATA: sudah=sampun, belum=dereng, tidak/nggak=mboten, harus/wajib=kedah, perlu=perlu, punya=gadhah, untuk/buat=kangge, "
    "karena=amargi, dan=kaliyan, atau=utawi, lalu=lajeng, dulu=rumiyin, yang=ingkang, ada=wonten, bisa=saged, mau=badhe, "
    "nanti=mangke, kalau=menawi, cara=caranipun, gampang=gampil, berapa=pinten, apa=menapa, bagaimana=pripun, hari=dinten, "
    "bulan=wulan, tahun=taun, bayar=mbayar, gratis=gratis, basah=teles, kering=garing, awet=awet, cepat basi=gampil basi, "
    "kemasan=bungkusan, jualan=sadeyan, penting=wigatos, siapkan=cepakaken, daftar=ndaftar.\n\n"
    "CONTOH 1\nMasukan:\nJAWABAN: Perlu, Juragan. NIB itu wajib didaftarkan dulu karena jadi syarat buat urus PIRT dan sertifikat halal. "
    "Juragan sudah punya NIB belum?\nCHIPS: Sudah punya NIB | Belum, caranya gimana?\n"
    "Keluaran:\nJAWABAN: Perlu, Juragan. NIB punika kedah didaftaraken rumiyin, amargi dados syarat kangge ngurus PIRT kaliyan sertifikat halal. "
    "Juragan sampun gadhah NIB dereng?\nCHIPS: Sampun gadhah NIB | Dereng, caranipun pripun?\n\n"
    "CONTOH 2\nMasukan:\nJAWABAN: Caranya gampang, Juragan: buka oss.go.id lewat HP atau laptop, lalu isi KTP, NPWP, KBLI, dan alamat usaha. "
    "Biayanya gratis. Juragan sudah siapkan KTP belum?\nCHIPS: Sudah siap | Apa itu KBLI?\n"
    "Keluaran:\nJAWABAN: Caranipun gampil, Juragan: bikak oss.go.id lewat HP utawi laptop, lajeng isi KTP, NPWP, KBLI, kaliyan alamat usaha. "
    "Biayanipun gratis. Juragan sampun nyepakaken KTP dereng?\nCHIPS: Sampun siap | KBLI punika menapa?\n\n"
    "CONTOH 3\nMasukan:\nJAWABAN: Nggak perlu PIRT kok, Juragan, karena bakpia basah cuma tahan kurang dari 7 hari. "
    "Yang penting punya NIB dulu. Juragan jualannya di mana?\nCHIPS: Di rumah | Online\n"
    "Keluaran:\nJAWABAN: Mboten perlu PIRT, Juragan, amargi bakpia ingkang teles namung awet kirang saking 7 dinten. "
    "Ingkang wigatos gadhah NIB rumiyin. Juragan sadeyan wonten pundi?\nCHIPS: Wonten griya | Online\n\n"
    "Balas persis dengan format:\nJAWABAN: ...\nCHIPS: ... | ... | ..."
)


def terjemah_jawa(hasil: dict) -> dict:
    """Terjemahkan JAWABAN + CHIPS ke basa Jawa krama alus TANPA mengubah fakta.
    Jawaban dibuat dulu dalam bahasa Indonesia (lebih akurat), baru diterjemahkan."""
    sumber = "JAWABAN: " + hasil["jawaban"] + "\nCHIPS: " + " | ".join(hasil.get("chips", []))
    for model_t, client_t in ((m, c) for m in GROQ_MODELS[:2] for c in GROQ_CLIENTS):
      try:
        resp = client_t.chat.completions.create(
            model=model_t,
            **({"reasoning_effort": "low"} if model_t.startswith("openai/gpt-oss") else {}),
            messages=[
                {"role": "system", "content": PROMPT_JAWA},
                {"role": "user", "content": sumber},
            ],
            temperature=0.1,
            max_tokens=500,
            timeout=15,
        )
        jawa = pecah_jawaban(resp.choices[0].message.content)
        if not jawa["jawaban"]:
            continue
        hasil["jawaban"] = jawa["jawaban"]
        if jawa["chips"]:
            hasil["chips"] = jawa["chips"]
        hasil["bahasa"] = "jawa"
        return hasil
      except Exception as e:                    # coba kunci/model berikutnya; kalau semua gagal tetap kirim versi Indonesia
        print(f"[WARN] terjemah Jawa ({model_t}) gagal: {type(e).__name__}: {str(e)[:150]}")
    return hasil


# ===================== SENSOR DATA PRIBADI =====================
# Data pribadi (NIK, NPWP, rekening, kartu, no HP) disensor SEBELUM dikirim ke AI.
# Tidak ada yang disimpan atau dicatat di log.
_POLA_SENSOR = [
    ("NPWP", re.compile(r"\b\d{2}\.\d{3}\.\d{3}\.\d-\d{3}\.\d{3}\b")),
    ("nomor HP", re.compile(r"(?<!\d)(?:\+62|62|0)8\d{1,3}[\s-]?\d{3,4}[\s-]?\d{3,5}(?!\d)")),
    ("NIK", re.compile(r"(?<![\d.])\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}(?![\d.])")),
    ("nomor kartu", re.compile(r"(?<![\d.])\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{1,7}(?![\d.])")),
    ("nomor rekening", re.compile(r"(?i)\b(?:no\.?\s*rek(?:ening)?|norek|rekening|rek\.?|bca|bri|bni|mandiri|bsi|dana|ovo|gopay)\s*(?:saya|ku|aku|:|=)?\s*\d[\d\s-]{6,20}\d")),
    ("password/PIN", re.compile(r"(?i)\b(?:password|passwd|kata sandi|sandi|pin)\b\s*(?:saya|ku|aku|nya|adalah)?\s*[:=]?\s*\S+")),
]


def sensor(teks: str):
    """Ganti data pribadi dengan [... disembunyikan]. Return (teks_bersih, daftar_jenis)."""
    ketemu = []
    for jenis, pola in _POLA_SENSOR:
        if pola.search(teks):
            ketemu.append(jenis)
            teks = pola.sub(f"[{jenis} disembunyikan]", teks)
    return teks, ketemu


# ===================== KALKULATOR PAJAK (rumus, bukan tebakan AI) =====================
# AI tidak bisa diandalkan berhitung. Kalau pertanyaan menyebut omzet, sistem yang menghitung,
# lalu AI cukup menjelaskan angka yang sudah pasti benar.
_SATUAN = {"rb": 1e3, "ribu": 1e3, "k": 1e3, "jt": 1e6, "juta": 1e6, "m": 1e9, "miliar": 1e9, "milyar": 1e9, "M": 1e9}
_POLA_OMZET = re.compile(r"(?i)(\d+(?:[.,]\d+)?)\s*(rb|ribu|k|jt|juta|miliar|milyar|m)\b")
_POLA_PERIODE = re.compile(r"(?i)\b(?:per|tiap|/)?\s*(sehari|harinya|hari|seminggu|minggu|sebulan|bulan|bln|setahun|tahun|thn)\b")
_KALI_SETAHUN = {"hari": 365, "harinya": 365, "sehari": 365, "minggu": 52, "seminggu": 52,
                 "bulan": 12, "sebulan": 12, "bln": 12, "tahun": 1, "setahun": 1, "thn": 1}


def _rp(x: float) -> str:
    if x >= 1e9:
        return f"Rp{x/1e9:,.3f}".rstrip("0").rstrip(",.").replace(",", "X").replace(".", ",").replace("X", ".") + " miliar"
    if x >= 1e6:
        return f"Rp{x/1e6:,.3f}".rstrip("0").rstrip(",.").replace(",", "X").replace(".", ",").replace("X", ".") + " juta"
    return "Rp" + f"{x:,.0f}".replace(",", ".")


def omzet_setahun(teks: str):
    """Baca omzet dari teks (misal '5 jt per hari') -> (omzet_setahun, nilai, kali). None kalau angka/periode tidak jelas."""
    m = _POLA_OMZET.search(teks or "")
    if not m:
        return None
    angka = float(m.group(1).replace(",", "."))
    satuan = m.group(2)
    nilai = angka * (_SATUAN.get(satuan) or _SATUAN.get(satuan.lower(), 1))
    # periode: cari tepat setelah angka dulu, kalau tidak ada cari di mana saja di kalimat (misal "per hari 5 jt")
    p = _POLA_PERIODE.match(teks, m.end()) or _POLA_PERIODE.search(teks[m.end():m.end() + 25]) or _POLA_PERIODE.search(teks)
    kali = _KALI_SETAHUN.get(p.group(1).lower()) if p else None
    if kali is None:
        return None   # periode tidak jelas (per hari/bulan/tahun?) -> biar AI yang tanya
    return nilai * kali, nilai, kali


def hitung_pajak(teks: str):
    """Cari omzet di teks (misal '5 jt per hari'), hitung PPh final 0,5% orang pribadi. None kalau tidak ada."""
    if not re.search(r"(?i)omzet|omset|pajak|penghasilan|pendapatan|jualan|untung", teks):
        return None
    o = omzet_setahun(teks)
    if not o:
        return None
    setahun, nilai, kali = o
    asumsi = {365: f"{_rp(nilai)} x 365 hari (anggap jualan tiap hari)", 52: f"{_rp(nilai)} x 52 minggu",
              12: f"{_rp(nilai)} x 12 bulan", 1: "sesuai yang disebut"}[kali]
    if setahun > 4.8e9:
        return (f"Omzet setahun {_rp(setahun)} ({asumsi}). Ini di atas Rp4,8 miliar, jadi TIDAK bisa pakai PPh final 0,5%; "
                "pajaknya pakai tarif umum dengan pembukuan, sarankan konsultasi ke kantor pajak (KPP) atau konsultan pajak.")
    kena = max(0.0, setahun - 5e8)
    pajak = kena * 0.005
    if kena == 0:
        return (f"Omzet setahun {_rp(setahun)} ({asumsi}). Masih di bawah atau sama dengan Rp500 juta, "
                "jadi untuk orang pribadi TIDAK kena pajak (Rp0).")
    return (f"Langkah 1: omzet setahun = {asumsi} = {_rp(setahun)}. "
            f"Langkah 2: Rp500 juta pertama bebas pajak, jadi yang dikenai pajak = {_rp(setahun)} - Rp500 juta = {_rp(kena)}. "
            f"Langkah 3: pajak = 0,5% x {_rp(kena)} = {_rp(pajak)} setahun (rata-rata sekitar {_rp(pajak/12)} per bulan). "
            "Berlaku untuk orang pribadi, omzet sampai Rp4,8 miliar.")


def _profil_teks(profil) -> str:
    """Ringkas profil usaha (jualan, izin yang sudah dimiliki) jadi teks pendek untuk AI."""
    if not profil:
        return "-"
    baris = []
    for k, v in profil.items():
        if v in (None, "", [], {}):
            continue
        if isinstance(v, list):
            v = ", ".join(str(x) for x in v)
        baris.append(f"{k}: {str(v)[:200]}")
    teks, _ = sensor("; ".join(baris)[:600])
    return teks or "-"


# ===================== ALUR KENALAN -> KONFIRMASI -> RULES =====================
_MINTA_SARAN_IZIN = re.compile(r"(?i)izin apa|perizinan apa|butuh izin|perlu izin apa|urus apa( aja| dulu)?|mulai dari mana|"
                               r"ijin apa|kudu ngurus apa|izin(e)? apa wae|saya (jual|jualan|usaha|buka)|kula (sadeyan|dodolan)")


def ekstrak_profil(pertanyaan: str, riwayat) -> dict:
    """AI membaca percakapan jadi profil usaha (JSON). Tidak menentukan izin."""
    percakapan = "\n".join(f"{'Pengguna' if p.get('role') == 'user' else 'Asisten'}: {alur.bersihkan(p.get('text', ''))}"
                           for p in (riwayat or []))
    isi = f"PERCAKAPAN:\n{percakapan or '-'}\n\nPESAN TERAKHIR PENGGUNA: {pertanyaan}"
    for model, client in ((m, c) for m in GROQ_MODELS for c in GROQ_CLIENTS):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "system", "content": alur.EKSTRAK_PROMPT}, {"role": "user", "content": isi}],
                temperature=0, max_tokens=600, timeout=15,
                response_format={"type": "json_object"},
                **({"reasoning_effort": "low"} if model.startswith("openai/gpt-oss") else {}),
            )
            p = alur.baca_profil(resp.choices[0].message.content)
            if p:
                return p
        except Exception as e:
            print(f"[WARN] ekstrak profil ({model}) gagal: {type(e).__name__}: {str(e)[:150]}")
    return {}


def _balas_alur(teks, chips, tanda, jawa, t0, sumber="", profil=None, terjemah=True, chips_tetap=None):
    hasil = {"jawaban": teks, "sumber": sumber, "chips": chips, "model": "alur", "tahap_profil": tanda, "profil": profil}
    if jawa and terjemah:
        hasil = terjemah_jawa(hasil)
    if chips_tetap:
        hasil["chips"] = chips_tetap
    hasil["jawaban"] = hasil["jawaban"] + {"kenalan": alur.TANDA_KENALAN, "ringkas": alur.TANDA_RINGKAS,
                                            "siap": alur.TANDA_SIAP}.get(tanda, "")
    hasil["total_s"] = round(time.time() - t0, 2)
    return hasil


def alur_profil(pertanyaan, riwayat, profil_luar, jawa, t0):
    """Return dict jawaban kalau pesan ini ditangani alur kenalan/konfirmasi; None kalau lanjut ke RAG biasa."""
    tahap = alur.tahap(riwayat, profil_luar)
    if tahap == "siap":
        return None
    if tahap == "ringkas":
        k = alur.konfirmasi(pertanyaan)
        if k == "ya":
            p = alur.gabung_profil(ekstrak_profil(pertanyaan, riwayat), profil_luar)
            teks, chips, sumber = alur.rekomendasi(p)
            p["terkonfirmasi"] = True
            return _balas_alur(teks, chips, "siap", jawa, t0, sumber, p)
        if k == "salah" and len(pertanyaan.split()) <= 4:
            return _balas_alur("Siap, bagian mana yang salah, Juragan? Ketik aja yang benar, misalnya "
                               "\"awetnya seminggu\" atau \"udah punya NIB\".", [], "", jawa, t0)
        # selain itu: anggap koreksi/tambahan -> ekstrak ulang & rangkum lagi (di bawah)
    p = alur.gabung_profil(ekstrak_profil(pertanyaan, riwayat), profil_luar)
    sedang_kenalan = any(x.get("role") != "user" and (alur.TANDA_KENALAN in x.get("text", "") or alur.TANDA_RINGKAS in x.get("text", ""))
                         for x in (riwayat or [])[-2:])
    if p.get("jenis_pesan") == "pertanyaan_umum" and not sedang_kenalan and not _MINTA_SARAN_IZIN.search(pertanyaan):
        return None
    if p.get("jenis_pesan") not in ("cerita_usaha",) and not sedang_kenalan and not _MINTA_SARAN_IZIN.search(pertanyaan):
        return None
    kurang = alur.kurang(p)
    if kurang and alur.jumlah_pertanyaan(riwayat) < alur.MAKS_PERTANYAAN:
        tanya_teks, chips = alur.PERTANYAAN[kurang[0]]
        awal = f"Oke, {p['produk']} ya, Juragan. " if p.get("produk") and kurang[0] != "produk" else ""
        return _balas_alur(awal + tanya_teks, chips, "kenalan", jawa, t0, profil=p)
    return _balas_alur(alur.ringkasan(p), [], "ringkas", jawa, t0, profil=p,
                       chips_tetap=[alur.CHIP_BENAR, alur.CHIP_SALAH])


def tanya(pertanyaan: str, riwayat=None, profil=None) -> dict:
    t0 = time.time()
    # Sensor data pribadi di pertanyaan & riwayat sebelum masuk AI
    pertanyaan, disensor = sensor(pertanyaan)
    riwayat = [{**p, "text": sensor(p.get("text", ""))[0]} for p in (riwayat or [])]
    profil = profil or None

    # Alur kenalan -> konfirmasi (human-in-the-loop) -> rekomendasi dari rules
    tahap_awal = alur.tahap(riwayat, profil)
    try:
        hasil_alur = alur_profil(pertanyaan, riwayat, profil, mau_jawa(pertanyaan, riwayat), t0)
    except Exception as e:                          # alur gagal -> tetap jawab pakai RAG biasa
        print(f"[WARN] alur profil gagal: {type(e).__name__}: {str(e)[:200]}")
        hasil_alur = None
    if hasil_alur:
        hasil_alur["disensor"] = disensor
        return hasil_alur
    riwayat = [{**p, "text": alur.bersihkan(p.get("text", ""))} for p in riwayat]
    potongan = cari(_query_cari(pertanyaan, riwayat))
    konteks = "\n\n".join(f"[{label_sumber(c)}] {c['teks']}" for c in potongan)
    peringatan = (f"\n\nCATATAN SISTEM: pengguna baru saja mengetik {', '.join(disensor)} di chat (sudah disensor). "
                  "Di awal jawaban, ingatkan singkat dan ramah supaya data itu tidak diketik di sini, "
                  "cukup diisi langsung di situs resmi (misal oss.go.id). Lalu jawab pertanyaannya.") if disensor else ""
    jawa = mau_jawa(pertanyaan, riwayat)

    # Alur profil usaha: kenalan -> konfirmasi (human-in-the-loop) -> rekomendasi dari rules.json.
    # Kalau bukan tahapnya atau ada yang gagal, lanjut ke jawaban RAG biasa (profil tetap dipakai).
    try:
        respon_alur, profil_alur = alur_profil.alur(pertanyaan, riwayat, profil, jawa, GROQ_CLIENTS,
                                                    omzet_setahun, _rp, minta_bahasa=bool(_MINTA_JAWA.search(pertanyaan)))
    except Exception as e:
        print(f"[WARN] alur profil gagal: {type(e).__name__}: {str(e)[:200]}")
        respon_alur, profil_alur = None, profil
    if respon_alur:
        if disensor:
            respon_alur["jawaban"] += ("\n\n⚠️ Data pribadi tadi sudah saya sembunyikan. Nggak usah diketik di sini ya, "
                                       "cukup diisi langsung di situs resmi.")
        respon_alur.update({"disensor": disensor, "bahasa": "jawa" if jawa else "indonesia",
                            "total_s": round(time.time() - t0, 2)})
        return respon_alur
    profil = profil_alur or profil
    if _MINTA_JAWA.search(pertanyaan):
        terakhir = next((p["text"] for p in reversed(riwayat) if p.get("role") != "user"), "")
        if terakhir:
            peringatan += ("\n\nCATATAN SISTEM: pengguna tidak paham dan minta bahasa yang lebih mudah. "
                           f"Jelaskan ULANG isi jawaban terakhirmu ini dengan lebih sederhana dan lengkap: \"{terakhir[:500]}\". "
                           "Tulis dalam bahasa Indonesia sederhana (sistem akan menerjemahkan ke bahasa Jawa). "
                           "Jangan minta maaf dan jangan berkomentar soal bahasa.")
    hitungan = hitung_pajak(pertanyaan)
    if hitungan:
        peringatan += ("\n\nHITUNGAN PAJAK DARI SISTEM (sudah pasti benar, pakai angka ini PERSIS, jangan hitung ulang): "
                       f"{hitungan} Jelaskan singkat langkah demi langkah dengan angka-angka ini supaya mudah dipahami, "
                       "boleh lebih dari 3 kalimat.")
    pesan_user = (f"KONTEKS:\n{konteks}\n\nPROFIL USAHA:\n{_profil_teks(profil)}\n\n"
                  f"RIWAYAT CHAT:\n{_riwayat_teks(riwayat)}\n\n"
                  f"Pertanyaan: {pertanyaan}{peringatan}")
    t_retrieval = time.time() - t0

    # Urutan coba: model terbaik di semua kunci dulu, baru turun ke model cadangan
    for model, (ki, client) in ((m, kc) for m in GROQ_MODELS for kc in enumerate(GROQ_CLIENTS, 1)):
        try:
            extra = {"reasoning_effort": "low"} if model.startswith("openai/gpt-oss") else {}
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "system", "content": SYSTEM_PROMPT},
                          {"role": "user", "content": pesan_user}],
                temperature=0.5,
                max_tokens=800,
                timeout=20,
                **extra,
            )
            hasil = pecah_jawaban(resp.choices[0].message.content)
            # Pengaman: jawaban harus ditutup pertanyaan pancingan (biar obrolan lanjut)
            if hasil.get("jawaban") and not hasil["jawaban"].rstrip(" 😊🙏").endswith("?"):
                hasil["jawaban"] = hasil["jawaban"].rstrip() + " Ada lagi yang mau ditanyain?"
            hasil.update({
                "model": model,
                "kunci": ki,
                "disensor": disensor,
                "hitungan_pajak": hitungan,
                "dokumen": sorted({label_sumber(c) for c in potongan}),
                "retrieval_ms": round(t_retrieval * 1000),
                "total_s": round(time.time() - t0, 2),
            })
            # buang kalimat komentar soal bahasa ("saya coba jawab pakai bahasa Jawa")
            hasil["jawaban"] = _META_BAHASA.sub("", hasil["jawaban"]).strip() or hasil["jawaban"]
            if jawa:
                hasil = terjemah_jawa(hasil)
                hasil["total_s"] = round(time.time() - t0, 2)
            if tahap_awal == "siap":                # jaga status "profil sudah dikonfirmasi" di riwayat
                hasil["jawaban"] += alur.TANDA_SIAP
            return hasil
        except Exception as e:
            print(f"[WARN] {model} (kunci {ki}) gagal: {type(e).__name__}: {str(e)[:200]}")

    # Cadangan terakhir: Gemini File Search
    if gemini_client:
        try:
            resp = gemini_client.interactions.create(
                model="gemini-3.6-flash",
                input=f"{SYSTEM_PROMPT}\n\nRIWAYAT CHAT:\n{_riwayat_teks(riwayat)}\n\nPengguna: {pertanyaan}",
                tools=[{"type": "file_search", "file_search_store_names": [GEMINI_STORE]}],
            )
            teks = "".join(b.text for s in resp.steps if s.type == "model_output"
                           for b in s.content if b.type == "text")
            hasil = pecah_jawaban(teks)
            hasil.update({"model": "gemini-fallback", "dokumen": [],
                          "retrieval_ms": None, "total_s": round(time.time() - t0, 2)})
            return hasil
        except Exception as e:
            print(f"[WARN] Gemini gagal: {type(e).__name__}: {str(e)[:200]}")

    return {"jawaban": "Maaf Juragan, sistem lagi sibuk. Coba lagi sebentar ya 🙏",
            "sumber": "", "chips": ["Coba lagi"], "model": None, "dokumen": [],
            "retrieval_ms": None, "total_s": round(time.time() - t0, 2)}


# ===================== 7. API =====================
app = FastAPI(title="Pemandu Izin RAG Service")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class Pesan(BaseModel):
    role: str            # "user" atau "bot"
    text: str


class TanyaRequest(BaseModel):
    pertanyaan: str
    riwayat: Optional[List[Pesan]] = None
    # Opsional, TANPA data pribadi. Contoh: {"jualan": "bakpia", "izin_dimiliki": ["NIB"], "masa_simpan": "5 hari"}
    profil: Optional[dict] = None


@app.get("/health")
def health():
    return {"status": "ok", "chunks": len(CHUNKS), "models": GROQ_MODELS, "jumlah_kunci": len(GROQ_CLIENTS),
            "gemini_fallback": bool(gemini_client)}


@app.get("/tes", include_in_schema=False)
def halaman_tes():
    """Halaman tes chat + chip + voice note. Buka http://127.0.0.1:8000/tes"""
    return FileResponse(os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "tes.html"))


@app.get("/sapaan")
def sapaan():
    return SAPAAN


@app.post("/tanya")
def api_tanya(req: TanyaRequest):
    if not req.pertanyaan.strip():
        raise HTTPException(status_code=400, detail="pertanyaan kosong")
    riwayat = [p.model_dump() for p in (req.riwayat or [])]
    return tanya(req.pertanyaan.strip(), riwayat, req.profil)


# ===================== 8. VOICE NOTE → TEKS (Whisper di Groq) =====================
WHISPER_MODEL = "whisper-large-v3-turbo"


@app.post("/transkrip")
async def api_transkrip(audio: UploadFile = File(...)):
    """
    Terima file suara (webm/ogg/m4a/mp3/wav, rekaman dari HP) → kembalikan teksnya.
    Frontend lalu kirim teks itu ke /tanya seperti chat biasa (user bisa koreksi dulu).
    """
    isi = await audio.read()
    if not isi:
        raise HTTPException(status_code=400, detail="file audio kosong")
    if len(isi) > 20 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="file audio terlalu besar (maks 20 MB)")
    t0 = time.time()
    hasil = None
    for ki, client in enumerate(GROQ_CLIENTS, 1):   # coba kunci cadangan kalau kunci utama kena limit
        try:
            hasil = client.audio.transcriptions.create(
                file=(audio.filename or "voice.webm", isi),
                model=WHISPER_MODEL,
                prompt="Percakapan pemilik UMKM makanan di Jogja soal izin usaha: NIB, PIRT, SPP-IRT, "
                       "sertifikat halal, BPOM, merek, pajak, omzet. Bisa campur bahasa Jawa.",
                temperature=0,
            )
            break
        except Exception as e:
            print(f"[WARN] Whisper (kunci {ki}) gagal: {type(e).__name__}: {str(e)[:200]}")
    if hasil is None:
        raise HTTPException(status_code=502, detail="Maaf Juragan, suaranya belum bisa diproses. Coba ketik aja ya 🙏")
    teks = (getattr(hasil, "text", None) or str(hasil)).strip()
    return {"teks": teks, "model": WHISPER_MODEL, "total_s": round(time.time() - t0, 2)}