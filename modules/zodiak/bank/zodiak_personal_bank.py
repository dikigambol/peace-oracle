from ..ai_client import ask_openrouter, check_ai_quota, get_openrouter_api_key, increment_ai_quota

PERSONAL_CACHE = {}
PERSONAL_CACHE_MAX = 500
READING_KEYS = ["summary", "love", "career", "health"]
READING_MAX_LENGTH = 900
AREA_LABELS = {"love": "asmara", "career": "karier", "health": "kesehatan"}
TONE_PHRASES = {
    "love": {
        "lancar": "Energi asmaramu lagi didukung, pas buat ngobrol dari hati atau bikin langkah kecil yang manis.",
        "tegang": "Asmara butuh kesabaran ekstra; tunda keputusan besar sampai emosi lebih tenang.",
        "netral": "Asmara relatif tenang, cocok buat merawat yang sudah ada tanpa drama.",
    },
    "career": {
        "lancar": "Kerjaan dan studi punya angin baik, dorong ide yang sudah matang.",
        "tegang": "Ada gesekan di urusan kerja; cek ulang detail dan jangan buru-buru tanda tangan.",
        "netral": "Ritme kerja stabil, selesaikan yang tertunda satu per satu.",
    },
    "health": {
        "lancar": "Badan dan mood lagi kooperatif, waktu bagus buat olahraga ringan atau mulai kebiasaan sehat.",
        "tegang": "Energi gampang terkuras; jaga tidur, minum cukup, dan kurangi memaksakan diri.",
        "netral": "Kondisi cukup seimbang, jaga rutinitas istirahat yang biasa.",
    },
}


def tone_of(score):
    if score >= 78:
        return "lancar"
    if score <= 62:
        return "tegang"
    return "netral"


def personal_fallback(facts):
    lines = facts["transit_lines"]
    lead = lines[0] if lines else "Tidak ada transit ketat ke chart lahirmu hari ini"
    reading = {
        "summary": f"{facts['big_three']}. Sorotan hari ini: {lead}.",
    }
    for area, label in AREA_LABELS.items():
        related = facts["area_lines"].get(area) or []
        detail = f" ({related[0]})" if related else ""
        reading[area] = f"{TONE_PHRASES[area][tone_of(facts['ratings'][area])]}{detail}"
    return reading


def clean_reading(parsed):
    if not isinstance(parsed, dict) or not all(isinstance(parsed.get(key), str) and parsed[key].strip() for key in READING_KEYS):
        return None
    return {key: " ".join(parsed[key].split())[:READING_MAX_LENGTH] for key in READING_KEYS}


def remember(cache_key, reading):
    if len(PERSONAL_CACHE) >= PERSONAL_CACHE_MAX:
        PERSONAL_CACHE.pop(next(iter(PERSONAL_CACHE)))
    PERSONAL_CACHE[cache_key] = reading


def get_personal_reading(facts, cache_key):
    if cache_key in PERSONAL_CACHE:
        return {**PERSONAL_CACHE[cache_key], "ai_notice": None, "is_ai_quota_exceeded": False}
    fallback = personal_fallback(facts)
    is_allowed, notice = check_ai_quota()
    if not is_allowed:
        return {**fallback, "ai_notice": notice, "is_ai_quota_exceeded": True}
    api_key = get_openrouter_api_key()
    if not api_key:
        return {**fallback, "ai_notice": None, "is_ai_quota_exceeded": False}
    ratings = facts["ratings"]
    prompt = f"""Kamu astrolog profesional yang membaca chart kelahiran pribadi, berbahasa Indonesia santai dan hangat ala anak muda.
Data chart (zodiak tropis, rumah Placidus):
{facts['chart_text']}
Transit hari ini ke chart lahir (orb dalam derajat):
{chr(10).join('- ' + line for line in facts['transit_lines']) or '- tidak ada transit ketat'}
Peristiwa langit hari ini:
{chr(10).join('- ' + line for line in facts['sky_lines']) or '- tidak ada'}
Skor energi pribadi hari ini (sudah dihitung, jangan diubah): asmara {ratings['love']}%, karier {ratings['career']}%, kesehatan {ratings['health']}%.
Aturan: pakai hanya fakta di atas, sebut transit nyata beserta planet dan rumahnya, sesuaikan nada tiap bagian dengan skornya, jangan menakut-nakuti, jangan meramal penyakit atau kematian.
Tulis JSON valid persis seperti ini, tiap bagian 2-3 kalimat:
{{"summary": "...", "love": "...", "career": "...", "health": "..."}}"""
    try:
        parsed = ask_openrouter(
            api_key,
            "Kamu astrolog yang membaca chart kelahiran dengan teliti dan jujur. Balas HANYA dengan JSON valid.",
            prompt,
            0.7,
            timeout=9,
        )
    except Exception:
        parsed = None
    reading = clean_reading(parsed)
    if reading is None:
        return {**fallback, "ai_notice": None, "is_ai_quota_exceeded": False}
    increment_ai_quota()
    remember(cache_key, reading)
    return {**reading, "ai_notice": None, "is_ai_quota_exceeded": False}
