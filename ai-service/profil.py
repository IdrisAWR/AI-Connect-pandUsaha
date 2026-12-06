"""Alur profil usaha: KENALAN -> KONFIRMASI (human-in-the-loop) -> REKOMENDASI (rules) -> tanya bebas (RAG).

Pembagian kerja:
  - AI (LLM)  : membaca cerita pengguna jadi profil usaha (JSON) dan menebak niat pesannya.
  - Manusia   : mengecek rangkuman profil dan menekan "✅ Bener" atau mengoreksi.
  - Rules     : menentukan izin wajib, urutan, dan pajak dari rules.json (bukan dari AI).

Tanpa state di server: tahap ditentukan dari riwayat chat yang dikirim frontend.
Penanda tahap di awal pesan bot: karakter tak kelihatan (kenalan, rangkuman, koreksi, rekomendasi).
Kalau apa pun gagal, fungsi `alur` mengembalikan None dan main.py lanjut ke jawaban RAG biasa.
"""
import json
import os
import re
import time

RULES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.json"), encoding="utf-8"))
IZIN = {r["id"]: r for r in RULES["izin"]}

MODEL_EKSTRAK = ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"]
MAKS_TANYA = 3

# Penanda tahap di awal pesan bot. Pertanyaan kenalan & minta koreksi pakai karakter TAK KELIHATAN
# (\u2060 kenalan, \u2062 rangkuman, \u2063 koreksi, \u2061 rekomendasi) supaya tidak ada ikon di layar.
TANDA_TANYA, TANDA_RANGKUM, TANDA_KOREKSI, TANDA_REKOM = "\u2060", "\u2062", "\u2063", "\u2061"
CHIP_KOREKSI = "✏️"
_CHIP_YA = re.compile(r"(?i)^\s*(✅\s*)?(bener|benar|betul|leres|iya|ya|nggih|inggih|sampun leres|cocok)\s*[.!]*\s*$")
_CHIP_SALAH = re.compile(r"(?i)^\s*(✏️\s*)?(ada yang salah|wonten ingkang lepat|ana sing salah|salah)\s*[.!]*\s*$")
_LAMA = {"\u2060": "📝", "\u2063": "✏️", "\u2062": "📋", "\u2061": "🗺️"}          # pesan versi lama (sebelum 6 Des 08.45) masih dikenali
# Cadangan kalau karakter tak kelihatan hilang di jalan: kenali dari kalimat template
_CIRI = {
    "\u2060": ("ceritain dulu ya", "awet berapa lama", "udah punya izin apa", "cariyosaken rumiyin", "awet pinten dinten",
               "sampun gadhah izin menapa", "critakke sik", "awet pirang dina", "wis duwe izin apa"),
    "\u2063": ("bagian mana yang salah", "ingkang lepat ingkang pundi", "sing salah sing endi"),
    "\u2062": ("saya catat ya", "kula cathet nggih", "tak cathet yo"),
    "\u2061": ("urutan izin buat", "urutan izin kangge", "urutan izin kanggo"),
}


def _bertanda(teks, tanda):
    """True kalau pesan bot ini tahap `tanda` (pakai penanda, penanda lama, atau ciri kalimatnya)."""
    t = (teks or "").lstrip(" \n")
    if t.startswith(tanda) or (tanda in _LAMA and t.startswith(_LAMA[tanda])):
        return True
    return tanda in _CIRI and any(c in t.lower() for c in _CIRI[tanda])

_IZIN_ALIAS = [
    ("NIB", r"\bnib\b|nomor induk berusaha|oss"),
    ("PIRT", r"p-?irt|spp-?irt|\birt\b"),
    ("HALAL", r"halal"),
    ("MEREK", r"merek|merk|haki|hki"),
    ("BPOM", r"bpom|\bmd\b|\bml\b"),
    ("NPWP", r"npwp"),
]

PROMPT_EKSTRAK = """Kamu membaca percakapan pemilik usaha makanan/minuman dengan asisten izin usaha, lalu mengisi PROFIL USAHA.
Isi HANYA dari yang dikatakan pengguna (atau rangkuman bot yang sudah disetujui pengguna). Jangan menebak. Kalau belum disebut, isi null.
Kalau pengguna mengoreksi rangkuman bot, pakai koreksi pengguna. Pesan pengguna bisa berbahasa Indonesia, Jawa, atau singkatan.
JANGAN pernah mengisi nama orang, NIK, alamat rumah, atau nomor HP.

Balas JSON saja dengan kunci:
{
 "produk": string|null,            // yang dijual, singkat, misal "bakpia kukus", "keripik tempe", "ayam penyet"
 "bentuk": "basah"|"kering"|"beku"|"minuman"|null,   // beku = frozen/dibekukan/harus disimpan dingin
 "awet_hari": integer|null,        // berapa hari tahan di suhu ruang. "habis sehari"=1, "seminggu"=7, "sebulan"=30, "2-6 hari"=4
 "langsung_habis": true|false|null,// true kalau dimakan di tempat / dijual matang langsung habis (warung, angkringan)
 "cara_jual": string|null,         // misal "warung", "online", "titip toko oleh-oleh", "pesanan"
 "izin_dimiliki": [string]|null,   // izin yang SUDAH punya, misal ["NIB"]. [] kalau bilang belum punya apa-apa. null kalau belum dibahas
 "omzet_teks": string|null,        // salin kata-kata pengguna soal omzet persis, misal "5 jt per hari". null kalau tidak disebut
 "panggilan": "Pak"|"Bu"|"Mas"|"Mbak"|null, // HANYA kalau pengguna menyebut dirinya ("saya bapak-bapak", "saya ibu rumah tangga") atau minta dipanggil begitu
 "niat": "cerita_usaha"|"minta_rekomendasi"|"jawab_pertanyaan_bot"|"tanya_spesifik"|"setuju"|"koreksi"|"lainnya"
}
Arti niat (untuk PESAN TERAKHIR pengguna saja):
- cerita_usaha: menceritakan usahanya ("saya jualan bakpia", "kula sadeyan gudeg").
- minta_rekomendasi: minta tahu izin apa yang perlu/urutannya ("izin apa yang saya butuhkan", "mulai dari mana", "urus apa dulu").
- jawab_pertanyaan_bot: menjawab pertanyaan bot sebelumnya ("habis sehari", "baru NIB", "belum punya").
- tanya_spesifik: bertanya aturan tertentu (biaya, syarat, masa berlaku, cara daftar, pajak, "perlu PIRT nggak?").
- setuju: membenarkan rangkuman ("bener", "iya betul", "leres", "nggih").
- koreksi: menyatakan ada yang salah atau membetulkan data.
- lainnya: sapaan, terima kasih, di luar topik."""


def _klien_coba(clients, models):
    for m in models:
        for c in clients:
            yield m, c


def ekstrak(clients, pertanyaan, riwayat):
    """LLM -> dict profil + niat. None kalau semua model gagal."""
    baris = [f"{'Pengguna' if p.get('role') == 'user' else 'Bot'}: {p.get('text', '')}" for p in (riwayat or [])[-6:]]
    isi = "PERCAKAPAN:\n" + "\n".join(baris + [f"Pengguna: {pertanyaan}"])
    for model, client in _klien_coba(clients, MODEL_EKSTRAK):
        try:
            extra = {"reasoning_effort": "low"} if model.startswith("openai/gpt-oss") else {}
            resp = client.chat.completions.create(
                model=model, temperature=0, max_tokens=500, timeout=12,
                response_format={"type": "json_object"},
                messages=[{"role": "system", "content": PROMPT_EKSTRAK}, {"role": "user", "content": isi}],
                **extra,
            )
            teks = re.sub(r"<think>.*?</think>", "", resp.choices[0].message.content or "", flags=re.S)
            data = json.loads(teks[teks.find("{"): teks.rfind("}") + 1])
            data["_model"] = model
            return data
        except Exception as e:
            print(f"[WARN] ekstrak profil ({model}) gagal: {type(e).__name__}: {str(e)[:150]}")
    return None


# Cadangan tanpa AI: tangkap nama produk dari "jualan X" / "sadeyan X" / "dodolan X"
_POLA_PRODUK = re.compile(
    r"(?i)\b(?:jualan|jual|sadeyan|dodolan|adol|bikin|produksi|usaha)\s+(?:saya\s+|kula\s+|aku\s+)?"
    r"([a-z][a-z \-]{2,30}?)(?=\s*(?:,|\.|\?|!|$|\bkedah\b|\bkudu\b|\bperlu\b|\bnggak\b|\bmboten\b|\bterus\b|\bdi\b|"
    r"\bwonten\b|\bomzet\b|\bomset\b|\bizin|\bijin|\bsaya\b|\bkula\b|\bharus\b|\bwajib\b|\bapa\b|\bmenapa\b))")
_BUKAN_PRODUK = {"makanan", "minuman", "panganan", "online", "apa", "menapa", "opo", "di rumah", "rumahan"}


def produk_dari_teks(teks):
    m = _POLA_PRODUK.search(teks or "")
    if not m:
        return None
    hasil = m.group(1).strip(" -")
    if hasil.lower() in _BUKAN_PRODUK or re.match(r"(?i)(di|ke|lewat|via|wonten|ning|neng|online|offline)\b", hasil):
        return None
    return hasil


def _izin_norm(daftar):
    if daftar is None:
        return None
    hasil = []
    for x in daftar if isinstance(daftar, list) else [daftar]:
        for kode, pola in _IZIN_ALIAS:
            if re.search(pola, str(x), re.I) and kode not in hasil:
                hasil.append(kode)
    return hasil


def gabung(profil_awal, baru):
    """profil dari frontend (kalau ada) ditimpa hasil ekstraksi terbaru yang tidak null."""
    p = {k: v for k, v in (profil_awal or {}).items() if v not in (None, "", [])} if isinstance(profil_awal, dict) else {}
    if "izin_dimiliki" in p:
        p["izin_dimiliki"] = _izin_norm(p["izin_dimiliki"])
    for k in ("produk", "bentuk", "awet_hari", "langsung_habis", "cara_jual", "omzet_teks", "panggilan"):
        if (baru or {}).get(k) not in (None, ""):
            p[k] = baru[k]
    if (baru or {}).get("izin_dimiliki") is not None:
        p["izin_dimiliki"] = _izin_norm(baru["izin_dimiliki"])
    try:
        p["awet_hari"] = int(p["awet_hari"]) if p.get("awet_hari") not in (None, "") else None
    except (TypeError, ValueError):
        p["awet_hari"] = None
    return p


def _awet_efektif(p):
    """(hari, perkiraan?) dipakai rules. Perkiraan dari bentuk kalau pengguna belum menyebut angka."""
    if p.get("bentuk") == "beku":
        return None, False
    if p.get("awet_hari"):
        return p["awet_hari"], False
    if p.get("langsung_habis"):
        return 1, False
    if p.get("bentuk") == "kering":
        return 14, True
    if p.get("bentuk") == "basah":
        return 2, True
    return None, False


def kurang(p):
    """Field yang masih perlu ditanyakan, urut prioritas."""
    k = []
    if not p.get("produk"):
        k.append("produk")
    if p.get("bentuk") != "beku" and _awet_efektif(p)[0] is None:
        k.append("awet")
    if p.get("izin_dimiliki") is None:
        k.append("izin")
    return k


# ===================== RULES =====================
def rekomendasi(p):
    """Rules (bukan AI): daftar izin berurutan dengan status."""
    punya = set(p.get("izin_dimiliki") or [])
    beku = p.get("bentuk") == "beku"
    awet, _ = _awet_efektif(p)
    item = []

    def tambah(kode, status, alasan_kunci="alasan"):
        item.append({"id": kode, "nama": IZIN[kode]["nama"], "status": "sudah" if kode in punya else status,
                     "alasan": IZIN[kode].get(alasan_kunci, IZIN[kode]["alasan"]), "dasar": IZIN[kode]["dasar"]})

    tambah("NIB", "wajib")
    if beku:
        tambah("BPOM", "cek")       # dasar pastinya belum terverifikasi di dokumen kita -> perlu dicek ke BBPOM
    elif awet is None:
        tambah("PIRT", "cek", "alasan_cek")
    elif awet >= 7 and not p.get("langsung_habis"):
        tambah("PIRT", "wajib")
    else:
        item.append({"id": "PIRT", "nama": IZIN["PIRT"]["nama"], "status": "tidak_perlu",
                     "alasan": IZIN["PIRT"]["alasan_tidak_perlu"], "dasar": IZIN["PIRT"]["dasar"]})
    tambah("HALAL", "wajib_bertahap")
    tambah("MEREK", "opsional")
    return item


# ===================== TEKS (Indonesia, Jawa krama, Jawa ngoko) =====================
# b = "id" | "krama" | "ngoko". Bahasa Jawa ikut ragam yang dipakai pengguna (lihat main.ragam_jawa).

T = {
    "id": {
        "label": {"sudah": "sudah punya", "wajib": "wajib", "wajib_bertahap": "wajib bertahap", "cek": "perlu dicek",
                  "opsional": "opsional", "tidak_perlu": "nggak perlu"},
        "tanya_produk": ("\u2060Biar saya bisa susun urutan izinnya, ceritain dulu ya, Juragan: jualannya apa?",
                         ["Makanan basah", "Makanan kering/kemasan", "Minuman", "Frozen food"]),
        "tanya_awet": ("\u2060Oke, {produk} ya. Biasanya awet berapa lama, Juragan?",
                       ["Habis sehari", "2–6 hari", "Seminggu lebih", "Dibekukan"]),
        "tanya_izin": ("\u2060Sip. Sekarang udah punya izin apa aja, Juragan?",
                       ["Belum punya apa-apa", "Baru NIB", "NIB + PIRT", "NIB + halal"]),
        "koreksi": "\u2063Siap, bagian mana yang salah, Juragan? Tulis aja yang benar, misalnya \"awetnya cuma 3 hari\" atau \"udah punya PIRT\".",
        "awet_beku": "dibekukan / disimpan dingin", "awet_belum": "belum tahu",
        "awet_kering": "kemungkinan seminggu lebih (kering), betulkan kalau salah",
        "awet_basah": "kemungkinan kurang dari seminggu (basah), betulkan kalau salah",
        "awet_habis": "langsung habis / dimakan di tempat", "awet_hari": "sekitar {n} hari",
        "izin_kosong": "belum punya", "produk_belum": "belum tahu",
        "r_judul": "\u2062Saya catat ya, Juragan:", "r_jualan": "Jualan", "r_cara": "Cara jual",
        "r_izin": "Izin yang sudah ada", "r_tanya": "Bener begitu?", "chip_ya": "Bener", "chip_salah": "Ada yang salah",
        "k_judul": "\u2061Urutan izin buat {produk}, Juragan:",
        "k_mulai": "Mau mulai dari {nama} dulu? Saya pandu langkahnya.",
        "k_lengkap": "Izin wajibnya udah lengkap. Ada yang mau ditanyain lagi?",
        "cara": {"NIB": "Cara daftar NIB", "PIRT": "Cara urus PIRT", "BPOM": "Cara urus BPOM MD", "HALAL": "Cara daftar halal gratis"},
        "chip_lain": ["Cara daftar halal gratis", "Saya kena pajak nggak?"],
        "p_belum": "Pajak: kalau omzet setahun lewat Rp500 juta, kena 0,5% dari kelebihannya. Sebut aja omzetnya per hari/bulan, nanti saya hitungin.",
        "p_lebih": "Pajak: omzet sekitar {s} setahun, di atas Rp4,8 miliar, jadi nggak bisa pakai tarif 0,5%. Konsultasi ke KPP ya.",
        "p_nol": "Pajak: omzet sekitar {s} setahun, masih di bawah Rp500 juta, jadi belum kena pajak (Rp0).",
        "p_kena": "Pajak: omzet sekitar {s} setahun → yang kena pajak {k} (Rp500 juta pertama bebas) → pajak {b} setahun.",
    },
    "krama": {
        "label": {"sudah": "sampun gadhah", "wajib": "wajib", "wajib_bertahap": "wajib alon-alon", "cek": "perlu dipunpriksa",
                  "opsional": "pilihan", "tidak_perlu": "mboten perlu"},
        "tanya_produk": ("\u2060Supados saged kula susunaken urutan izinipun, cariyosaken rumiyin nggih, Juragan: sadeyan menapa?",
                         ["Panganan teles", "Panganan garing/bungkusan", "Unjukan", "Frozen food"]),
        "tanya_awet": ("\u2060Inggih, {produk}. Biasanipun awet pinten dinten, Juragan?",
                       ["Telas sedinten", "2–6 dinten", "Langkung seminggu", "Dipunbekukaken"]),
        "tanya_izin": ("\u2060Sae. Sakmenika sampun gadhah izin menapa kemawon, Juragan?",
                       ["Dereng gadhah menapa-menapa", "Nembe NIB", "NIB kaliyan PIRT", "NIB kaliyan halal"]),
        "koreksi": "\u2063Inggih, ingkang lepat ingkang pundi, Juragan? Serat kemawon ingkang leres, upaminipun \"awetipun namung 3 dinten\" utawi \"sampun gadhah PIRT\".",
        "awet_beku": "dipunbekukaken / dipunsimpen asrep", "awet_belum": "dereng mangertos",
        "awet_kering": "kinten-kinten langkung seminggu (garing), mangga dipunleresaken menawi lepat",
        "awet_basah": "kinten-kinten kirang saking seminggu (teles), mangga dipunleresaken menawi lepat",
        "awet_habis": "langsung telas / dipundhahar wonten panggenan", "awet_hari": "kinten-kinten {n} dinten",
        "izin_kosong": "dereng gadhah", "produk_belum": "dereng mangertos",
        "r_judul": "\u2062Kula cathet nggih, Juragan:", "r_jualan": "Sadeyan", "r_cara": "Cara sadeyan",
        "r_izin": "Izin ingkang sampun wonten", "r_tanya": "Leres mekaten?", "chip_ya": "Leres", "chip_salah": "Wonten ingkang lepat",
        "k_judul": "\u2061Urutan izin kangge {produk}, Juragan:",
        "k_mulai": "Badhe miwiti saking {nama} rumiyin? Kula tuntun langkahipun.",
        "k_lengkap": "Izin wajibipun sampun jangkep. Wonten ingkang badhe dipuntakenaken malih?",
        "cara": {"NIB": "Caranipun ndaftar NIB", "PIRT": "Caranipun ngurus PIRT", "BPOM": "Caranipun ngurus BPOM MD", "HALAL": "Caranipun halal gratis"},
        "chip_lain": ["Caranipun halal gratis", "Kula kena pajak mboten?"],
        "p_belum": "Pajak: menawi omzet setaun langkung Rp500 yuta, kena 0,5% saking langkungipun. Sebutaken kemawon omzetipun saben dinten/wulan, mangke kula etangaken.",
        "p_lebih": "Pajak: omzet kinten-kinten {s} setaun, langkung Rp4,8 miliar, dados mboten saged mawi tarif 0,5%. Mangga konsultasi dhateng KPP.",
        "p_nol": "Pajak: omzet kinten-kinten {s} setaun, taksih kirang saking Rp500 yuta, dados dereng kena pajak (Rp0).",
        "p_kena": "Pajak: omzet kinten-kinten {s} setaun → ingkang kena pajak {k} (Rp500 yuta kapisan bebas) → pajak {b} setaun.",
    },
    "ngoko": {
        "label": {"sudah": "wis duwe", "wajib": "wajib", "wajib_bertahap": "wajib bertahap", "cek": "kudu dicek",
                  "opsional": "pilihan", "tidak_perlu": "ora perlu"},
        "tanya_produk": ("\u2060Ben aku iso nyusun urutan izine, critakke sik yo, Juragan: dodolan apa?",
                         ["Panganan teles", "Panganan garing/bungkusan", "Ombenan", "Frozen food"]),
        "tanya_awet": ("\u2060Oke, {produk} yo. Biasane awet pirang dina, Juragan?",
                       ["Entek sedina", "2–6 dina", "Luwih seminggu", "Dibekukke (frozen)"]),
        "tanya_izin": ("\u2060Sip. Saiki wis duwe izin apa wae, Juragan?",
                       ["Durung duwe apa-apa", "Lagi NIB tok", "NIB karo PIRT", "NIB karo halal"]),
        "koreksi": "\u2063Oke, sing salah sing endi, Juragan? Tulisen wae sing bener, contone \"awete mung 3 dina\" utawa \"wis duwe PIRT\".",
        "awet_beku": "dibekukke / disimpen adhem", "awet_belum": "durung ngerti",
        "awet_kering": "kira-kira luwih seminggu (garing), benerke yen salah",
        "awet_basah": "kira-kira kurang seka seminggu (teles), benerke yen salah",
        "awet_habis": "langsung entek / dipangan neng panggonan", "awet_hari": "kira-kira {n} dina",
        "izin_kosong": "durung duwe", "produk_belum": "durung ngerti",
        "r_judul": "\u2062Tak cathet yo, Juragan:", "r_jualan": "Dodolan", "r_cara": "Carane adol",
        "r_izin": "Izin sing wis ana", "r_tanya": "Bener ngono?", "chip_ya": "Bener", "chip_salah": "Ana sing salah",
        "k_judul": "\u2061Urutan izin kanggo {produk}, Juragan:",
        "k_mulai": "Arep miwiti seka {nama} dhisik? Tak tuntun langkahe.",
        "k_lengkap": "Izin wajibe wis lengkap. Ana sing arep ditakokke maneh?",
        "cara": {"NIB": "Carane daftar NIB", "PIRT": "Carane ngurus PIRT", "BPOM": "Carane ngurus BPOM MD", "HALAL": "Carane halal gratis"},
        "chip_lain": ["Carane halal gratis", "Aku kena pajak ora?"],
        "p_belum": "Pajak: yen omzet setaun luwih Rp500 yuta, kena 0,5% seka luwihane. Sebutke wae omzete saben dina/sasi, mengko tak etungke.",
        "p_lebih": "Pajak: omzet kira-kira {s} setaun, luwih Rp4,8 miliar, dadi ora iso nganggo tarif 0,5%. Takon KPP yo.",
        "p_nol": "Pajak: omzet kira-kira {s} setaun, isih ngisor Rp500 yuta, dadi durung kena pajak (Rp0).",
        "p_kena": "Pajak: omzet kira-kira {s} setaun → sing kena pajak {k} (Rp500 yuta kapisan bebas) → pajak {b} setaun.",
    },
}


def pajak(p, omzet_setahun, rp, b="id"):
    """Rules pajak (bukan AI)."""
    aturan, t = RULES["pajak"], T[b]
    o = omzet_setahun(p.get("omzet_teks") or "") if p.get("omzet_teks") else None
    if not o:
        return t["p_belum"]
    setahun = o[0]
    if setahun > aturan["batas_tarif_setahun"]:
        return t["p_lebih"].format(s=rp(setahun))
    kena = max(0.0, setahun - aturan["bebas_setahun"])
    if kena == 0:
        return t["p_nol"].format(s=rp(setahun))
    return t["p_kena"].format(s=rp(setahun), k=rp(kena), b=rp(kena * aturan["tarif"]))


def pertanyaan_kenalan(kunci, p, b):
    teks, chips = T[b]["tanya_" + kunci]
    return teks.format(produk=p.get("produk") or ""), chips


def _awet_teks(p, b):
    t = T[b]
    if p.get("bentuk") == "beku":
        return t["awet_beku"]
    hari, kira = _awet_efektif(p)
    if hari is None:
        return t["awet_belum"]
    if kira:
        return t["awet_" + p["bentuk"]]
    if p.get("langsung_habis") and not p.get("awet_hari"):
        return t["awet_habis"]
    return t["awet_hari"].format(n=hari)


def rangkuman(p, b):
    t = T[b]
    izin = p.get("izin_dimiliki")
    izin_t = ", ".join(IZIN[i]["nama"] if i in IZIN else i for i in izin) if izin else t["izin_kosong"]
    baris = [t["r_judul"], f"• {t['r_jualan']}: {p.get('produk') or t['produk_belum']}", f"• Awet: {_awet_teks(p, b)}"]
    if p.get("cara_jual"):
        baris.append(f"• {t['r_cara']}: {p['cara_jual']}")
    baris.append(f"• {t['r_izin']}: {izin_t}")
    if p.get("omzet_teks"):
        baris.append(f"• Omzet: {p['omzet_teks']}")
    baris += ["", t["r_tanya"]]
    return "\n".join(baris), [t["chip_ya"], t["chip_salah"]]


def teks_rekomendasi(p, b, omzet_setahun, rp):
    t = T[b]
    daftar = rekomendasi(p)
    baris = [t["k_judul"].format(produk=p.get("produk") or "usaha")]
    for i, it in enumerate(daftar, 1):
        alasan = "" if it["status"] == "sudah" else f", {it['alasan'][b]}"
        baris.append(f"{i}. {it['nama']}: {t['label'][it['status']]}{alasan}")
    baris += ["", pajak(p, omzet_setahun, rp, b), ""]
    pertama = next((it for it in daftar if it["status"] in ("wajib", "cek")), None) or \
        next((it for it in daftar if it["status"] == "wajib_bertahap"), None)
    if pertama:
        baris.append(t["k_mulai"].format(nama=pertama["nama"]))
        chips = [t["cara"].get(pertama["id"], t["cara"]["NIB"])]
    else:
        baris.append(t["k_lengkap"])
        chips = []
    chips = list(dict.fromkeys(chips + t["chip_lain"]))[:3]
    sumber = f"rules.json (dicek {RULES['dicek']}): " + "; ".join(dict.fromkeys(it["dasar"] for it in daftar))
    return "\n".join(baris), chips, sumber, daftar


# ===================== ALUR =====================
# Pemicu pasti (tanpa AI): minta rekomendasi izin / cerita usaha
_MINTA_SARAN = re.compile(
    r"(?i)(izin|ijin|perizinan|perijinan)\s*(apa|opo|menapa)|butuh izin|perlu izin apa|urus apa( aja| dulu| saja)?|"
    r"mulai (dari|darimana) mana|mulai dari mana|harus ngurus apa|kudu ngurus apa|izin(e)? apa wae|"
    r"(saya|aku|kula|kulo) (jual|jualan|usaha|buka|sadeyan|dodolan)|(jualan|usaha) saya")


# Jawaban chip kenalan dikenali langsung (tanpa AI), semua bahasa
_CHIP_AWET = [
    (r"habis sehari|telas sedinten|entek sedina", {"awet_hari": 1, "langsung_habis": True}),
    (r"2.?6 (hari|dinten|dina)", {"awet_hari": 4}),
    (r"seminggu lebih|langkung seminggu|luwih seminggu", {"awet_hari": 7}),
    (r"dibekukan|dipunbekukaken|dibekukke|frozen", {"bentuk": "beku"}),
]
_CHIP_IZIN = [
    (r"belum punya apa|dereng gadhah menapa|durung duwe apa", []),
    (r"nib \+ pirt|nib kaliyan pirt|nib karo pirt", ["NIB", "PIRT"]),
    (r"nib \+ halal|nib kaliyan halal|nib karo halal", ["NIB", "HALAL"]),
    (r"baru nib|nembe nib|lagi nib", ["NIB"]),
]
_CHIP_PRODUK = [
    (r"^makanan basah$|^panganan teles$", {"produk": "makanan basah", "bentuk": "basah"}),
    (r"^makanan kering|^panganan garing", {"produk": "makanan kering/kemasan", "bentuk": "kering"}),
    (r"^minuman$|^unjukan$|^ombenan$", {"produk": "minuman", "bentuk": "minuman"}),
    (r"^frozen food$", {"produk": "frozen food", "bentuk": "beku"}),
]


def _isi_dari_chip(q, p):
    t = q.strip().lower()
    for pola, isi in _CHIP_AWET + _CHIP_PRODUK:
        if re.search(pola, t):
            p.update(isi)
    for pola, izin in _CHIP_IZIN:
        if re.search(pola, t):
            p["izin_dimiliki"] = list(izin)
            break
    return p


def _bot_terakhir(riwayat):
    return next((p.get("text", "") for p in reversed(riwayat or []) if p.get("role") != "user"), "")


def alur(pertanyaan, riwayat, profil_awal, jawa, clients, omzet_setahun, rp, minta_bahasa=False, ragam="ngoko"):
    """Return (respons|None, profil). respons None = serahkan ke RAG, profil tetap dipakai buat personalisasi."""
    t0 = time.time()
    b = (ragam if ragam in ("krama", "ngoko") else "ngoko") if jawa else "id"
    riwayat = riwayat or []
    bot_akhir = _bot_terakhir(riwayat).lstrip(" \n")
    sudah_rekom = any(p.get("role") != "user" and _bertanda(p.get("text", ""), TANDA_REKOM) for p in riwayat) \
        or bool((profil_awal or {}).get("terkonfirmasi"))
    n_tanya = sum(1 for p in riwayat if p.get("role") != "user" and _bertanda(p.get("text", ""), TANDA_TANYA))
    q = pertanyaan.strip()

    ex = ekstrak(clients, pertanyaan, riwayat)
    if ex is None:
        return None, gabung(profil_awal, {})
    p = gabung(profil_awal, ex)
    if _bertanda(bot_akhir, TANDA_TANYA):
        p = _isi_dari_chip(q, p)
    if not p.get("produk"):        # AI nggak nangkep produknya (misal kalimat krama) -> cari pakai pola kata
        for teks in [q] + [x.get("text", "") for x in reversed(riwayat) if x.get("role") == "user"]:
            if produk_dari_teks(teks):
                p["produk"] = produk_dari_teks(teks)
                break
    niat = ex.get("niat") or "lainnya"
    spesifik = re.search(r"(?i)\b(pirt|spp-?irt|halal|merek|merk|bpom|pajak|npwp|nib|oss|biaya|berapa|pinten|syarat|berlaku|"
                         r"cara|carane|caranipun|kena pajak|omzet|omset)\b", q)
    jawab_kenalan = _bertanda(bot_akhir, TANDA_TANYA) and "?" not in q and len(q.split()) <= 6
    if spesifik and not jawab_kenalan and not (_bertanda(bot_akhir, TANDA_RANGKUM) or _bertanda(bot_akhir, TANDA_KOREKSI)) \
            and niat not in ("setuju", "koreksi") and not re.search(r"(?i)(izin|ijin|perizinan|perijinan)\w*\s*(apa|opo|menapa)|urus apa|ngurus apa", q):
        niat = "tanya_spesifik"         # pertanyaan aturan tertentu -> jawab langsung (RAG), profil tetap dicatat
    elif niat in ("lainnya", "tanya_spesifik") and _MINTA_SARAN.search(q):
        niat = "minta_rekomendasi"

    def keluar(jawaban, chips, tahap, sumber="", extra=None):
        if p.get("panggilan") in ("Pak", "Bu", "Mas", "Mbak"):
            jawaban = jawaban.replace("Juragan", p["panggilan"])
        hasil = {"jawaban": jawaban, "sumber": sumber, "chips": chips, "tahap": tahap,
                 "model": f"rules+{ex.get('_model')}", "profil": p, "niat": niat,
                 "total_s": round(time.time() - t0, 2)}
        hasil.update(extra or {})
        return hasil, p

    # 0. Minta ganti bahasa di tengah alur -> tampilkan ulang tahap terakhir dalam bahasa itu
    if minta_bahasa and bot_akhir[:1] and any(_bertanda(bot_akhir, t) for t in (TANDA_TANYA, TANDA_RANGKUM, TANDA_KOREKSI, TANDA_REKOM)):
        if _bertanda(bot_akhir, TANDA_RANGKUM):
            return keluar(*rangkuman(p, b), "konfirmasi")
        if _bertanda(bot_akhir, TANDA_KOREKSI):
            return keluar(T[b]["koreksi"], [], "koreksi")
        if _bertanda(bot_akhir, TANDA_REKOM):
            jaw, chips, sumber, daftar = teks_rekomendasi(p, b, omzet_setahun, rp)
            return keluar(jaw, chips, "rekomendasi", sumber, {"rekomendasi": daftar})
        sisa = kurang(p) or ["izin"]
        return keluar(*pertanyaan_kenalan(sisa[0], p, b), "kenalan")

    # 1. Rangkuman sedang menunggu konfirmasi
    if _bertanda(bot_akhir, TANDA_RANGKUM):
        if q.startswith("✅") or _CHIP_YA.match(q) or niat == "setuju":
            p["terkonfirmasi"] = True
            jaw, chips, sumber, daftar = teks_rekomendasi(p, b, omzet_setahun, rp)
            return keluar(jaw, chips, "rekomendasi", sumber, {"rekomendasi": daftar})
        if (q.startswith(CHIP_KOREKSI) and len(q) < 30) or _CHIP_SALAH.match(q):
            return keluar(T[b]["koreksi"], [], "koreksi")
        if niat == "koreksi" or niat == "jawab_pertanyaan_bot" or niat == "cerita_usaha":
            jaw, chips = rangkuman(p, b)
            return keluar(jaw, chips, "konfirmasi")
        return None, p    # pertanyaan lain -> RAG

    # 2. Baru minta koreksi -> pesan ini isinya koreksi
    if _bertanda(bot_akhir, TANDA_KOREKSI):
        jaw, chips = rangkuman(p, b)
        return keluar(jaw, chips, "konfirmasi")

    # 3. Kenalan (hanya kalau belum pernah direkomendasikan)
    if sudah_rekom:
        return None, p
    lagi_kenalan = _bertanda(bot_akhir, TANDA_TANYA) and niat not in ("tanya_spesifik", "lainnya")
    if niat in ("cerita_usaha", "minta_rekomendasi") or lagi_kenalan:
        sisa = kurang(p)
        if sisa and n_tanya < MAKS_TANYA:
            return keluar(*pertanyaan_kenalan(sisa[0], p, b), "kenalan")
        jaw, chips = rangkuman(p, b)
        return keluar(jaw, chips, "konfirmasi")
    return None, p
