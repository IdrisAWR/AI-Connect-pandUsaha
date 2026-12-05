"""Alur profil usaha: KENALAN -> KONFIRMASI (human-in-the-loop) -> REKOMENDASI (rules) -> tanya bebas (RAG).

Pembagian kerja:
  - AI (LLM)  : membaca cerita pengguna jadi profil usaha (JSON) dan menebak niat pesannya.
  - Manusia   : mengecek rangkuman profil dan menekan "✅ Bener" atau mengoreksi.
  - Rules     : menentukan izin wajib, urutan, dan pajak dari rules.json (bukan dari AI).

Tanpa state di server: tahap ditentukan dari riwayat chat yang dikirim frontend.
Penanda tahap ada di awal pesan bot: 📝 pertanyaan kenalan, 📋 rangkuman, ✏️ minta koreksi, 🗺️ rekomendasi.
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

TANDA_TANYA, TANDA_RANGKUM, TANDA_KOREKSI, TANDA_REKOM = "📝", "📋", "✏️", "🗺️"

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
        tambah("BPOM", "wajib")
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


def pajak(p, omzet_setahun, rp):
    """Rules pajak. Return (teks_id, teks_jv)."""
    aturan = RULES["pajak"]
    o = omzet_setahun(p.get("omzet_teks") or "") if p.get("omzet_teks") else None
    if not o:
        return ("💰 Pajak: kalau omzet setahun lewat Rp500 juta, kena 0,5% dari kelebihannya. "
                "Sebut aja omzetnya per hari/bulan, nanti saya hitungin.",
                "💰 Pajak: menawi omzet setaun langkung Rp500 yuta, kena 0,5% saking langkungipun. "
                "Sebutaken kemawon omzetipun saben dinten/wulan, mangke kula etangaken.")
    setahun = o[0]
    if setahun > aturan["batas_tarif_setahun"]:
        return (f"💰 Pajak: omzet sekitar {rp(setahun)} setahun, di atas Rp4,8 miliar, jadi nggak bisa pakai tarif 0,5%. Konsultasi ke KPP ya.",
                f"💰 Pajak: omzet kinten-kinten {rp(setahun)} setaun, langkung Rp4,8 miliar, dados mboten saged mawi tarif 0,5%. Mangga konsultasi dhateng KPP.")
    kena = max(0.0, setahun - aturan["bebas_setahun"])
    if kena == 0:
        return (f"💰 Pajak: omzet sekitar {rp(setahun)} setahun, masih di bawah Rp500 juta, jadi belum kena pajak (Rp0).",
                f"💰 Pajak: omzet kinten-kinten {rp(setahun)} setaun, taksih kirang saking Rp500 yuta, dados dereng kena pajak (Rp0).")
    besar = kena * aturan["tarif"]
    return (f"💰 Pajak: omzet sekitar {rp(setahun)} setahun → yang kena pajak {rp(kena)} (Rp500 juta pertama bebas) → pajak {rp(besar)} setahun.",
            f"💰 Pajak: omzet kinten-kinten {rp(setahun)} setaun → ingkang kena pajak {rp(kena)} (Rp500 yuta kapisan bebas) → pajak {rp(besar)} setaun.")


# ===================== TEKS (Indonesia & krama) =====================
IKON = {"sudah": "✅", "wajib": "🔴", "wajib_bertahap": "🟡", "cek": "🟠", "opsional": "⚪", "tidak_perlu": "➖"}
LABEL = {
    "id": {"sudah": "sudah punya", "wajib": "wajib", "wajib_bertahap": "wajib bertahap", "cek": "perlu dicek",
           "opsional": "opsional", "tidak_perlu": "nggak perlu"},
    "jv": {"sudah": "sampun gadhah", "wajib": "wajib", "wajib_bertahap": "wajib alon-alon", "cek": "perlu dipunpriksa",
           "opsional": "pilihan", "tidak_perlu": "mboten perlu"},
}

TANYA = {
    "produk": {
        "id": ("📝 Biar saya bisa susun urutan izinnya, ceritain dulu ya, Juragan: jualannya apa?",
               ["Makanan basah", "Makanan kering/kemasan", "Minuman", "Frozen food"]),
        "jv": ("📝 Supados saged kula susunaken urutan izinipun, cariyosaken rumiyin nggih, Juragan: sadeyan menapa?",
               ["Panganan teles", "Panganan garing/bungkusan", "Unjukan", "Frozen food"]),
    },
    "awet": {
        "id": ("📝 Oke, {produk} ya 👍 Biasanya awet berapa lama, Juragan?",
               ["Habis sehari", "2–6 hari", "Seminggu lebih", "Dibekukan"]),
        "jv": ("📝 Inggih, {produk} 👍 Biasanipun awet pinten dinten, Juragan?",
               ["Telas sedinten", "2–6 dinten", "Langkung seminggu", "Dipunbekukaken"]),
    },
    "izin": {
        "id": ("📝 Sip. Sekarang udah punya izin apa aja, Juragan?",
               ["Belum punya apa-apa", "Baru NIB", "NIB + PIRT", "NIB + halal"]),
        "jv": ("📝 Sae. Sakmenika sampun gadhah izin menapa kemawon, Juragan?",
               ["Dereng gadhah menapa-menapa", "Nembe NIB", "NIB kaliyan PIRT", "NIB kaliyan halal"]),
    },
}

MINTA_KOREKSI = {
    "id": ("✏️ Siap, bagian mana yang salah, Juragan? Tulis aja yang benar, misalnya \"awetnya cuma 3 hari\" atau \"udah punya PIRT\".", []),
    "jv": ("✏️ Inggih, ingkang lepat ingkang pundi, Juragan? Serat kemawon ingkang leres, upaminipun \"awetipun namung 3 dinten\" utawi \"sampun gadhah PIRT\".", []),
}


def _awet_teks(p, b):
    if p.get("bentuk") == "beku":
        return "dibekukan / disimpan dingin" if b == "id" else "dipunbekukaken / dipunsimpen asrep"
    hari, kira = _awet_efektif(p)
    if hari is None:
        return "belum tahu" if b == "id" else "dereng mangertos"
    if kira:
        return ({"kering": "kemungkinan seminggu lebih (kering), betulkan kalau salah",
                 "basah": "kemungkinan kurang dari seminggu (basah), betulkan kalau salah"} if b == "id" else
                {"kering": "kinten-kinten langkung seminggu (garing), mangga dipunleresaken menawi lepat",
                 "basah": "kinten-kinten kirang saking seminggu (teles), mangga dipunleresaken menawi lepat"})[p["bentuk"]]
    if p.get("langsung_habis") and not p.get("awet_hari"):
        return "langsung habis / dimakan di tempat" if b == "id" else "langsung telas / dipundhahar wonten panggenan"
    return (f"sekitar {hari} hari" if b == "id" else f"kinten-kinten {hari} dinten")


def rangkuman(p, b):
    izin = p.get("izin_dimiliki")
    izin_t = (", ".join(IZIN[i]["nama"] if i in IZIN else i for i in izin) if izin else
              ("belum punya" if b == "id" else "dereng gadhah"))
    if b == "id":
        baris = ["📋 Saya catat ya, Juragan:", f"• Jualan: {p.get('produk') or 'belum tahu'}", f"• Awet: {_awet_teks(p, b)}"]
        if p.get("cara_jual"):
            baris.append(f"• Cara jual: {p['cara_jual']}")
        baris.append(f"• Izin yang sudah ada: {izin_t}")
        if p.get("omzet_teks"):
            baris.append(f"• Omzet: {p['omzet_teks']}")
        baris.append("Bener begitu?")
        return "\n".join(baris), ["✅ Bener", "✏️ Ada yang salah"]
    baris = ["📋 Kula cathet nggih, Juragan:", f"• Sadeyan: {p.get('produk') or 'dereng mangertos'}", f"• Awet: {_awet_teks(p, b)}"]
    if p.get("cara_jual"):
        baris.append(f"• Cara sadeyan: {p['cara_jual']}")
    baris.append(f"• Izin ingkang sampun wonten: {izin_t}")
    if p.get("omzet_teks"):
        baris.append(f"• Omzet: {p['omzet_teks']}")
    baris.append("Leres mekaten?")
    return "\n".join(baris), ["✅ Leres", "✏️ Wonten ingkang lepat"]


def teks_rekomendasi(p, b, omzet_setahun, rp):
    daftar = rekomendasi(p)
    produk = p.get("produk") or ("usaha" if b == "id" else "usaha")
    judul = (f"🗺️ Urutan izin buat {produk} Juragan:" if b == "id" else f"🗺️ Urutan izin kangge {produk} Juragan:")
    baris = [judul]
    for i, it in enumerate(daftar, 1):
        alasan = "" if it["status"] == "sudah" else f" — {it['alasan'][b]}"
        baris.append(f"{i}. {IKON[it['status']]} {it['nama']}: {LABEL[b][it['status']]}{alasan}")
    baris.append(pajak(p, omzet_setahun, rp)[0 if b == "id" else 1])
    pertama = next((it for it in daftar if it["status"] in ("wajib", "cek")), None) or \
        next((it for it in daftar if it["status"] == "wajib_bertahap"), None)
    if pertama:
        baris.append(f"Mau mulai dari {pertama['nama']} dulu? Saya pandu langkahnya." if b == "id" else
                     f"Badhe miwiti saking {pertama['nama']} rumiyin? Kula tuntun langkahipun.")
        cara = {"NIB": ("Cara daftar NIB", "Caranipun ndaftar NIB"), "PIRT": ("Cara urus PIRT", "Caranipun ngurus PIRT"),
                "BPOM": ("Cara urus BPOM MD", "Caranipun ngurus BPOM MD"), "HALAL": ("Cara daftar halal gratis", "Caranipun halal gratis")}
        chips = [cara.get(pertama["id"], ("Langkah berikutnya", "Langkah salajengipun"))[0 if b == "id" else 1]]
    else:
        baris.append("Izin wajibnya udah lengkap 👏 Ada yang mau ditanyain lagi?" if b == "id" else
                     "Izin wajibipun sampun jangkep 👏 Wonten ingkang badhe dipuntakenaken malih?")
        chips = []
    chips += (["Cara daftar halal gratis", "Saya kena pajak nggak?"] if b == "id" else
              ["Caranipun halal gratis", "Kula kena pajak mboten?"])
    chips = list(dict.fromkeys(chips))[:3]
    sumber = f"rules.json (dicek {RULES['dicek']}): " + "; ".join(dict.fromkeys(it["dasar"] for it in daftar))
    return "\n".join(baris), chips, sumber, daftar


# ===================== ALUR =====================
# Pemicu pasti (tanpa AI): minta rekomendasi izin / cerita usaha
_MINTA_SARAN = re.compile(
    r"(?i)(izin|ijin|perizinan|perijinan)\s*(apa|opo|menapa)|butuh izin|perlu izin apa|urus apa( aja| dulu| saja)?|"
    r"mulai (dari|darimana) mana|mulai dari mana|harus ngurus apa|kudu ngurus apa|izin(e)? apa wae|"
    r"(saya|aku|kula|kulo) (jual|jualan|usaha|buka|sadeyan|dodolan)|(jualan|usaha) saya")


def _bot_terakhir(riwayat):
    return next((p.get("text", "") for p in reversed(riwayat or []) if p.get("role") != "user"), "")


def alur(pertanyaan, riwayat, profil_awal, jawa, clients, omzet_setahun, rp, minta_bahasa=False):
    """Return (respons|None, profil). respons None = serahkan ke RAG, profil tetap dipakai buat personalisasi."""
    t0 = time.time()
    b = "jv" if jawa else "id"
    riwayat = riwayat or []
    bot_akhir = _bot_terakhir(riwayat).lstrip()
    sudah_rekom = any(p.get("role") != "user" and p.get("text", "").lstrip().startswith(TANDA_REKOM) for p in riwayat) \
        or bool((profil_awal or {}).get("terkonfirmasi"))
    n_tanya = sum(1 for p in riwayat if p.get("role") != "user" and p.get("text", "").lstrip().startswith(TANDA_TANYA))
    q = pertanyaan.strip()

    ex = ekstrak(clients, pertanyaan, riwayat)
    if ex is None:
        return None, gabung(profil_awal, {})
    p = gabung(profil_awal, ex)
    if not p.get("produk"):        # AI nggak nangkep produknya (misal kalimat krama) -> cari pakai pola kata
        for teks in [q] + [x.get("text", "") for x in reversed(riwayat) if x.get("role") == "user"]:
            if produk_dari_teks(teks):
                p["produk"] = produk_dari_teks(teks)
                break
    niat = ex.get("niat") or "lainnya"
    spesifik = re.search(r"(?i)\b(pirt|spp-?irt|halal|merek|merk|bpom|pajak|npwp|nib|oss|biaya|berapa|pinten|syarat|berlaku|"
                         r"cara|carane|caranipun|kena pajak|omzet|omset)\b", q)
    jawab_kenalan = bot_akhir.startswith(TANDA_TANYA) and "?" not in q and len(q.split()) <= 6
    if spesifik and not jawab_kenalan and not bot_akhir.startswith((TANDA_RANGKUM, TANDA_KOREKSI)) \
            and niat not in ("setuju", "koreksi") and not re.search(r"(?i)(izin|ijin|perizinan)\s*(apa|opo|menapa)", q):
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
    if minta_bahasa and bot_akhir[:2] and any(bot_akhir.startswith(t) for t in (TANDA_TANYA, TANDA_RANGKUM, TANDA_KOREKSI, TANDA_REKOM)):
        if bot_akhir.startswith(TANDA_RANGKUM):
            return keluar(*rangkuman(p, b), "konfirmasi")
        if bot_akhir.startswith(TANDA_KOREKSI):
            return keluar(*MINTA_KOREKSI[b], "koreksi")
        if bot_akhir.startswith(TANDA_REKOM):
            jaw, chips, sumber, daftar = teks_rekomendasi(p, b, omzet_setahun, rp)
            return keluar(jaw, chips, "rekomendasi", sumber, {"rekomendasi": daftar})
        sisa = kurang(p) or ["izin"]
        teks, chips = TANYA[sisa[0]][b]
        return keluar(teks.format(produk=p.get("produk") or ""), chips, "kenalan")

    # 1. Rangkuman sedang menunggu konfirmasi
    if bot_akhir.startswith(TANDA_RANGKUM):
        if q.startswith("✅") or niat == "setuju":
            p["terkonfirmasi"] = True
            jaw, chips, sumber, daftar = teks_rekomendasi(p, b, omzet_setahun, rp)
            return keluar(jaw, chips, "rekomendasi", sumber, {"rekomendasi": daftar})
        if q.startswith(TANDA_KOREKSI) and len(q) < 30:
            return keluar(*MINTA_KOREKSI[b], "koreksi")
        if niat == "koreksi" or niat == "jawab_pertanyaan_bot" or niat == "cerita_usaha":
            jaw, chips = rangkuman(p, b)
            return keluar(jaw, chips, "konfirmasi")
        return None, p    # pertanyaan lain -> RAG

    # 2. Baru minta koreksi -> pesan ini isinya koreksi
    if bot_akhir.startswith(TANDA_KOREKSI):
        jaw, chips = rangkuman(p, b)
        return keluar(jaw, chips, "konfirmasi")

    # 3. Kenalan (hanya kalau belum pernah direkomendasikan)
    if sudah_rekom:
        return None, p
    lagi_kenalan = bot_akhir.startswith(TANDA_TANYA) and niat not in ("tanya_spesifik", "lainnya")
    if niat in ("cerita_usaha", "minta_rekomendasi") or lagi_kenalan:
        sisa = kurang(p)
        if sisa and n_tanya < MAKS_TANYA:
            teks, chips = TANYA[sisa[0]][b]
            return keluar(teks.format(produk=p.get("produk") or ""), chips, "kenalan")
        jaw, chips = rangkuman(p, b)
        return keluar(jaw, chips, "konfirmasi")
    return None, p
