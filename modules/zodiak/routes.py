import datetime
from flask import Blueprint, render_template, jsonify, request
from .astro import (
    AREA_POINTS,
    WIB,
    big_three_text,
    chart_key,
    chart_summary,
    chart_text,
    event_lines,
    geocode,
    natal_chart,
    personal_ratings,
    sky_events,
    synastry,
    to_ephem,
    transit_text,
    transits_to_natal,
)
from .bank import get_personal_reading
from .data import (
    AlreadyExists,
    GENERAL_CHARACTERISTICS,
    ROOM_CODE_ATTEMPTS,
    ROOM_CODE_NAMESPACE,
    ROOM_CODE_PREFIX,
    ROOM_TTL_HOURS,
    ZODIAC_DATA,
    allocate_room_code,
    aspect_between,
    determine_zodiac_from_date,
    get_ai_compatibility_modes,
    get_ai_relationship_roast,
    get_ai_roast,
    get_cosmic_context,
    get_daily_horoscope,
    get_daily_youtube_track,
    normalise_quiz_room_code,
    purge_stale_rooms,
    room_document,
    rooms_connection,
    update_room,
    utc_moment,
)

zodiak_bp = Blueprint(
    "zodiak",
    __name__,
    template_folder="templates",
    static_folder="static",
    static_url_path="/zodiak-static",
)


@zodiak_bp.route("/zodiak")
def home():
    return render_template("zodiak/index.html")


@zodiak_bp.route("/zodiak/kecocokan")
def compatibility_page():
    return render_template("zodiak/kecocokan.html", today=datetime.date.today().isoformat())


@zodiak_bp.route("/zodiak/general")
def general_page():
    return render_template("zodiak/general.html")


@zodiak_bp.route("/zodiak/roasting")
def roasting_page():
    return render_template("zodiak/roasting.html")


@zodiak_bp.route("/zodiak/personal")
def personal_page():
    return render_template("zodiak/personal.html", today=datetime.date.today().isoformat())


def read_sign(value):
    if isinstance(value, str) and value.strip():
        return value.strip().lower()
    return None


@zodiak_bp.route("/api/zodiak/roast")
def get_roasting_data():
    refresh = request.args.get("roll") == "1"
    sign_key = read_sign(request.args.get("sign"))
    sign_b = read_sign(request.args.get("sign_b"))
    if not sign_key or sign_key not in ZODIAC_DATA:
        sign_key = "aries"
    z = ZODIAC_DATA[sign_key]
    roast_info = get_ai_roast(sign_key, refresh=refresh)
    relationship_roast = None
    if sign_b and sign_b in ZODIAC_DATA:
        relationship_roast = get_ai_relationship_roast(
            sign_key, sign_b, refresh=refresh
        )
    return jsonify(
        {
            "sign_key": sign_key,
            "name": z["name"],
            "element": z["element"],
            "date_range": z["date_range"],
            "roast": roast_info,
            "relationship_roast": relationship_roast,
        }
    )


@zodiak_bp.route("/api/zodiak/zodiac/<sign>")
def get_zodiac(sign):
    sign_key = sign.lower()
    if sign_key not in ZODIAC_DATA:
        return jsonify({"error": "Zodiac sign not found"}), 404
    z = ZODIAC_DATA[sign_key]
    cosmic = get_cosmic_context()
    genz_readings = get_daily_horoscope(sign_key, cosmic)
    dynamic_ratings = genz_readings["ratings"]
    youtube_track = genz_readings.get("youtube_track") or get_daily_youtube_track(
        sign_key, cosmic
    )
    ruler_planet = z["ruler_planet"]
    planet_info = cosmic["planet_status"].get(ruler_planet, {})
    ruler_status = planet_info.get("label", "✅ Langsung")
    strengths = genz_readings.get("strengths") or z["strengths"]
    weaknesses = genz_readings.get("weaknesses") or z["weaknesses"]
    return jsonify(
        {
            "name": z["name"],
            "date_range": z["date_range"],
            "element": z["element"],
            "ruler": z["ruler"],
            "strengths": strengths,
            "weaknesses": weaknesses,
            "lucky_number": z["lucky_number"],
            "lucky_color": z["lucky_color"],
            "compatible_signs": z["compatible_signs"],
            "summary": genz_readings["summary"],
            "genz_readings": genz_readings,
            "youtube_track": youtube_track,
            "ratings": dynamic_ratings,
            "cosmic": {
                "date": cosmic["date"],
                "moon_phase": cosmic["moon_phase"],
                "moon_emoji": cosmic["moon_emoji"],
                "moon_illumination": cosmic["moon_illumination"],
                "ruler_status": ruler_status,
                "ruler_is_retrograde": planet_info.get("is_retrograde", False),
                "weather": cosmic["weather"],
                "events": event_lines(cosmic["events"], 6),
            },
        }
    )


@zodiak_bp.route("/api/zodiak/general/<sign>")
def get_general_details(sign):
    sign_key = sign.lower()
    if sign_key not in ZODIAC_DATA:
        return jsonify({"error": "Zodiac sign not found"}), 404
    z = ZODIAC_DATA[sign_key]
    char = GENERAL_CHARACTERISTICS.get(sign_key, GENERAL_CHARACTERISTICS["aries"])
    return jsonify(
        {
            "name": z["name"],
            "date_range": z["date_range"],
            "element": z["element"],
            "ruler": z["ruler"],
            "physical_traits": char["physical_traits"],
            "personality": char["personality"],
            "habits": char["habits"],
            "animal_soulmate": char["animal_soulmate"],
            "cosmic_pantry": char["cosmic_pantry"],
            "astro_decor": char["astro_decor"],
            "fun_fact": char["fun_fact"],
        }
    )


@zodiak_bp.route("/api/zodiak/sign")
def get_birth_sign():
    try:
        birth_date = datetime.date.fromisoformat(request.args.get("date", ""))
        birth_time = datetime.time.fromisoformat(request.args.get("time") or "12:00")
    except ValueError:
        return jsonify({"error": "Tanggal atau jam lahir tidak valid"}), 400
    return jsonify({"sign": determine_zodiac_from_date(birth_date, birth_time)})


MIN_BIRTH_YEAR = 1900
CITY_NOT_FOUND = "Kota lahir tidak ditemukan. Coba tulis nama kota atau kabupaten lain."
BAD_BIRTH = "Tanggal atau jam lahir tidak valid."


def read_birth(entry):
    if not isinstance(entry, dict):
        raise ValueError
    birth_date = datetime.date.fromisoformat(str(entry.get("date") or ""))
    if birth_date.year < MIN_BIRTH_YEAR or birth_date > datetime.date.today():
        raise ValueError
    time_text = str(entry.get("time") or "").strip()
    birth_time = datetime.time.fromisoformat(time_text) if time_text else None
    return birth_date, birth_time, str(entry.get("city") or "")


def build_chart(entry):
    birth_date, birth_time, city = read_birth(entry)
    place = geocode(city)
    return natal_chart(birth_date, birth_time, place) if place else None


@zodiak_bp.route("/api/zodiak/personal", methods=["POST"])
def personal_reading():
    if not request.is_json:
        return jsonify({"error": "Kirim data dalam format JSON."}), 415
    try:
        chart = build_chart(request.get_json(silent=True))
    except ValueError:
        return jsonify({"error": BAD_BIRTH}), 400
    if chart is None:
        return jsonify({"error": CITY_NOT_FOUND}), 502
    now = datetime.datetime.now(datetime.timezone.utc)
    moment = to_ephem(now)
    transits = transits_to_natal(chart, moment)
    ratings = personal_ratings(chart, transits, moment)
    summary = chart_summary(chart)
    facts = {
        "big_three": big_three_text(summary),
        "chart_text": chart_text(summary),
        "transit_lines": [transit_text(item) for item in transits[:8]],
        "area_lines": {
            area: [transit_text(item) for item in transits if item["natal"] in points]
            for area, points in AREA_POINTS.items()
        },
        "sky_lines": event_lines(sky_events(now), 6),
        "ratings": ratings,
    }
    today = now.astimezone(WIB).date().isoformat()
    reading = get_personal_reading(facts, f"{chart_key(chart)}_{today}")
    return jsonify(
        {**summary, "transits": facts["transit_lines"], "sky": facts["sky_lines"], "ratings": ratings, "reading": reading}
    )


@zodiak_bp.route("/api/zodiak/synastry", methods=["POST"])
def synastry_reading():
    if not request.is_json:
        return jsonify({"error": "Kirim data dalam format JSON."}), 415
    payload = request.get_json(silent=True) or {}
    try:
        chart_a = build_chart(payload.get("a"))
        chart_b = build_chart(payload.get("b"))
    except (ValueError, AttributeError):
        return jsonify({"error": BAD_BIRTH}), 400
    if chart_a is None or chart_b is None:
        return jsonify({"error": CITY_NOT_FOUND}), 502
    result = synastry(chart_a, chart_b)
    scores = result["scores"]
    s1_key = chart_a["planets"]["sun"]["sign"]
    s2_key = chart_b["planets"]["sun"]["sign"]
    z1, z2 = ZODIAC_DATA[s1_key], ZODIAC_DATA[s2_key]
    metrics = {
        "love": scores["romance"],
        "friend": scores["friendship"],
        "work": scores["work"],
        "comm": scores["friendship"],
        "trust": scores["work"],
        "future": round(sum(scores.values()) / 3),
    }
    basis = "sinastri chart lahir: " + ("; ".join(result["aspects"]) or "tidak ada aspek ketat")
    modes_data = get_ai_compatibility_modes(
        s1_key, s2_key, z1["name"], z1["element"], z2["name"], z2["element"],
        build_modes(z1, z2, metrics), basis, chart_key=f"syn_{chart_key(chart_a)}_{chart_key(chart_b)}",
    )
    return jsonify(
        {
            "sign_one": z1["name"],
            "sign_two": z2["name"],
            "element_one": z1["element"],
            "element_two": z2["element"],
            "modes": modes_data,
            "synastry": result["aspects"],
        }
    )


def build_modes(z1, z2, base_metrics):
    elem_one = z1["element"]
    elem_two = z2["element"]
    love_score = base_metrics["love"]
    if love_score >= 85:
        love_status = "Sangat Harmonis (Kosmik Selaras) ✨"
        love_summary = f"Kombinasi asmara antara {z1['name']} ({elem_one}) dan {z2['name']} ({elem_two}) membentuk perpaduan cinta yang luar biasa kuat dan penuh daya tarik emosional."
        love_strengths = [
            "Chemistry cinta meletup-letup dan romantis",
            "Saling memahami perasaan tanpa banyak bicara",
            "Dukungan emosional yang hangat dan menenangkan",
        ]
        love_challenges = [
            "Kecenderungan menyembunyikan masalah emosional kecil",
            "Menjaga ritme romansa agar tidak menjadi rutinitas",
        ]
    elif love_score >= 70:
        love_status = "Cinta Kuat & Komitmen Tinggi 💖"
        love_summary = f"Hubungan {z1['name']} dan {z2['name']} memiliki fondasi kesetiaan yang stabil. Perbedaan gaya mencintai justru saling melengkapi kelemahan masing-masing."
        love_strengths = [
            "Saling melengkapi bahasa cinta (love language)",
            "Kesetiaan tinggi dan komitmen jangka panjang",
            "Rasa aman saat bersama",
        ]
        love_challenges = [
            "Perbedaan cara merespon konflik emosional",
            "Butuh waktu untuk menyelaraskan ekspektasi",
        ]
    else:
        love_status = "Tantangan Kompromi Asmara ⚡"
        love_summary = f"Perpaduan elemen {elem_one} dan {elem_two} membutuhkan kesabaran ekstra dalam asmara. Butuh komunikasi terbuka untuk menyelaraskan keinginan ego."
        love_strengths = [
            "Memberikan pelajaran kedewasaan emosional",
            "Daya tarik perbedaan karakter yang kuat",
            "Menumbuhkan rasa toleransi tinggi",
        ]
        love_challenges = [
            "Kecerobohan emosi saat dipicu rasa cemburu",
            "Perbedaan ritme mengekspresikan kasih sayang",
        ]
    friend_score = base_metrics["friend"]
    if friend_score >= 85:
        friend_status = "Bestie Sejati (Frekuensi Selaras) 🤝"
        friend_summary = f"Sebagai sahabat, {z1['name']} dan {z2['name']} adalah kombinasi duo paling seru! Keduanya bisa ngobrolin apa saja dari spill the tea hingga topik filsafat tanpa takut di-judge."
        friend_strengths = [
            "Frekuensi humor dan nyambung obrolannya 100%",
            "Tempat curhat aman tanpa rasa canggung",
            "Selalu siap saling bantu di masa sulit",
        ]
        friend_challenges = [
            "Sering lupa waktu kalau udah ketemu dan ngobrol",
            "Keduanya sama-sama suka ceplas-ceplos",
        ]
    elif friend_score >= 70:
        friend_status = "Teman Asyik & Suportif 🥳"
        friend_summary = f"Pertemanan antara {z1['name']} dan {z2['name']} sangat menyenangkan untuk diajak nongkrong, berpetualang, atau nyobain hal-hal baru bersama."
        friend_strengths = [
            "Asyik diajak jalan-jalan atau nyobain kuliner baru",
            "Saling mendukung impian satu sama lain",
            "Bisa menjaga rahasia dengan baik",
        ]
        friend_challenges = [
            "Kadang butuh waktu sendiri jika mood sedang tidak bagus",
            "Jarang menyampaikan rasa tidak suka secara langsung",
        ]
    else:
        friend_status = "Teman Kasual (Perlu Saling Menghormati) ☕"
        friend_summary = f"Hubungan pertemanan ini paling pas berada di tingkat kasual. Menghormati batasan dan ruang pribadi adalah kunci agar hubungan pertemanan tetap awet."
        friend_strengths = [
            "Membawa sudut pandang baru yang tidak terpikirkan",
            "Menguji batas kepekaan sosial",
            "Menyenangkan saat mengerjakan proyek hobi tertentu",
        ]
        friend_challenges = [
            "Gaya bercanda kadang tidak sengaja menyinggung perasaan",
            "Perbedaan selera aktivitas waktu luang",
        ]
    work_score = base_metrics["work"]
    if work_score >= 85:
        work_status = "Dream Team Profesional (Sinergi Tinggi) 💼"
        work_summary = f"Di tempat kerja, {z1['name']} dan {z2['name']} adalah kombinasi Dream Team! Satu pihak mahir memikirkan ide & strategi, sementara pihak lainnya tangguh dalam eksekusi target."
        work_strengths = [
            "Sinergi eksekusi proyek sangat cepat dan efisien",
            "Pembagian tugas yang sangat alami dan saling melengkapi",
            "Fokus tinggi pada pencapaian target kerja",
        ]
        work_challenges = [
            "Keduanya bisa terlalu kompetitif jika tidak menetapkan tujuan bersama",
            "Cenderung lupa istirahat karena keasyikan kerja",
        ]
    elif work_score >= 70:
        work_status = "Rekan Kerja Efisien & Produktif 📈"
        work_summary = f"Kerja sama profesional antara {z1['name']} dan {z2['name']} berjalan lancar dan terorganisir. Mereka dapat mencapai deadline dengan hasil memuaskan."
        work_strengths = [
            "Komunikasi profesional yang jelas dan terarah",
            "Saling menghormati wewenang dan job description",
            "Dapat diandalkan dalam pemecahan masalah teknis",
        ]
        work_challenges = [
            "Perlu menyelaraskan ritme kerja saat tekanan deadline tinggi",
            "Kadang terlalu kaku dalam mengambil keputusan kompromi",
        ]
    else:
        work_status = "Perlu Pembagian Tugas Jelas 🛠️"
        work_summary = f"Dalam dunia kerja, {z1['name']} dan {z2['name']} membutuhkan struktur dan SOP yang sangat transparan agar tidak terjadi tumpang tindih wewenang."
        work_strengths = [
            "Saling menguji kelemahan konsep bisnis sebelum eksekusi",
            "Mendorong kehati-hatian dalam mengambil risiko",
            "Membuat analisis kerja menjadi lebih tajam",
        ]
        work_challenges = [
            "Potensi benturan ego saat mempertahankan ide masing-masing",
            "Perbedaan gaya manajemen waktu",
        ]
    modes_data = {
        "romance": {
            "label": "Pasangan (Asmara)",
            "icon": "fa-heart",
            "score": love_score,
            "status": love_status,
            "summary": love_summary,
            "strengths": love_strengths,
            "challenges": love_challenges,
            "metrics": {
                "love": base_metrics["love"],
                "comm": base_metrics["comm"],
                "trust": base_metrics["trust"],
                "future": base_metrics["future"],
            },
        },
        "friendship": {
            "label": "Sahabat (Bestie)",
            "icon": "fa-user-group",
            "score": friend_score,
            "status": friend_status,
            "summary": friend_summary,
            "strengths": friend_strengths,
            "challenges": friend_challenges,
            "metrics": {
                "love": base_metrics["comm"],
                "comm": base_metrics["comm"],
                "trust": base_metrics["trust"],
                "future": int((friend_score + base_metrics["comm"]) / 2),
            },
        },
        "work": {
            "label": "Rekan Kerja",
            "icon": "fa-briefcase",
            "score": work_score,
            "status": work_status,
            "summary": work_summary,
            "strengths": work_strengths,
            "challenges": work_challenges,
            "metrics": {
                "love": base_metrics["comm"],
                "comm": base_metrics["comm"],
                "trust": base_metrics["trust"],
                "future": int((work_score + base_metrics["trust"]) / 2),
            },
        },
    }
    return modes_data


@zodiak_bp.route("/api/zodiak/compatibility/<sign_one>/<sign_two>")
def get_compatibility(sign_one, sign_two):
    s1_key = sign_one.lower()
    s2_key = sign_two.lower()
    if s1_key not in ZODIAC_DATA or s2_key not in ZODIAC_DATA:
        return jsonify({"error": "Zodiac sign not found"}), 404
    z1 = ZODIAC_DATA[s1_key]
    z2 = ZODIAC_DATA[s2_key]
    elem_one = z1["element"]
    elem_two = z2["element"]
    base_metrics = aspect_between(s1_key, s2_key)
    modes_data = build_modes(z1, z2, base_metrics)
    modes_data = get_ai_compatibility_modes(
        s1_key, s2_key, z1["name"], elem_one, z2["name"], elem_two, modes_data, base_metrics["name"]
    )
    return jsonify(
        {
            "sign_one": z1["name"],
            "sign_two": z2["name"],
            "element_one": elem_one,
            "element_two": elem_two,
            "modes": modes_data,
        }
    )


import json
from .bank import (
    PARTNER_QUIZ_QUESTIONS,
    calculate_quiz_match,
    get_ai_couple_quiz_analysis,
)


@zodiak_bp.route("/api/zodiak/quiz/questions")
def get_quiz_questions():
    return jsonify({"questions": PARTNER_QUIZ_QUESTIONS})


MAX_QUIZ_NAME_LENGTH = 60


def clean_quiz_name(value):
    if not isinstance(value, str):
        return None
    name = " ".join(value.split())[:MAX_QUIZ_NAME_LENGTH]
    return name or None


def clean_quiz_sign(value):
    if not isinstance(value, str):
        return None
    sign = value.strip().lower()
    return sign if sign in ZODIAC_DATA else None


def clean_quiz_answers(value):
    if not isinstance(value, list) or len(value) != len(PARTNER_QUIZ_QUESTIONS):
        return None
    cleaned = []
    for index, picked in enumerate(value):
        try:
            choice = int(picked)
        except (TypeError, ValueError):
            return None
        if not 0 <= choice < len(PARTNER_QUIZ_QUESTIONS[index]["options"]):
            return None
        cleaned.append(choice)
    return cleaned


def zodiac_pair_score(host_sign, partner_sign):
    host_key = (host_sign or "").lower()
    partner_key = (partner_sign or "").lower()
    if host_key not in ZODIAC_DATA or partner_key not in ZODIAC_DATA:
        return 75
    return aspect_between(host_key, partner_key)["love"]


def load_json_field(row, field, default=None):
    val = row.get(field)
    if val is None:
        return default
    if isinstance(val, (dict, list)):
        return val
    try:
        return json.loads(val)
    except Exception:
        return default


def fetch_quiz_room(db, room_code):
    try:
        doc = room_document(db, room_code).get()
        if not doc.exists:
            return None
        data = doc.to_dict() or {}
        if data.get("status") != "completed":
            created_str = data.get("created_at")
            if created_str:
                created_dt = datetime.datetime.fromisoformat(created_str)
                if datetime.datetime.now(datetime.timezone.utc) - created_dt > datetime.timedelta(hours=ROOM_TTL_HOURS):
                    return None
        return data
    except Exception as e:
        print(f"[ZODIAK ROOM ERROR] Gagal fetch room {room_code}: {e}", flush=True)
        return None


def completed_room_response(row, room_code, message):
    return jsonify(
        {
            "status": "completed",
            "is_locked": True,
            "message": message,
            "room_code": room_code,
            "host_name": row["host_name"],
            "host_sign": row["host_sign"],
            "partner_name": row.get("partner_name"),
            "partner_sign": row.get("partner_sign"),
            "match_score": row.get("match_score", 0),
            "zodiac_score": zodiac_pair_score(row["host_sign"], row["partner_sign"]),
            "breakdown": load_json_field(row, "breakdown", load_json_field(row, "breakdown_json", [])),
            "ai_result": load_json_field(row, "ai_result", load_json_field(row, "ai_result_json")),
        }
    )


@zodiak_bp.route("/api/zodiak/quiz/create_room", methods=["POST"])
def create_quiz_room():
    data = request.get_json(silent=True) or {}
    host_name = clean_quiz_name(data.get("host_name"))
    host_sign = clean_quiz_sign(data.get("host_sign"))
    if not host_name or not host_sign:
        return jsonify({"error": "Nama dan Zodiak Host wajib diisi."}), 400
    db = rooms_connection()
    if not db:
        return jsonify({"error": "Database tidak terhubung."}), 500

    purge_stale_rooms(db)
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    room = {
        "host_name": host_name,
        "host_sign": host_sign,
        "host_answers": None,
        "partner_name": None,
        "partner_sign": None,
        "partner_answers": None,
        "status": "waiting",
        "match_score": 0,
        "breakdown": [],
        "ai_result": None,
        "created_at": now_iso,
        "updated_at": now_iso,
        "purge_at": utc_moment(ROOM_TTL_HOURS),
    }
    room_code = None
    for _ in range(ROOM_CODE_ATTEMPTS):
        try:
            candidate = ROOM_CODE_PREFIX + allocate_room_code(db, ROOM_CODE_NAMESPACE)
            room_document(db, candidate).create({"room_code": candidate, **room})
        except AlreadyExists:
            continue
        except Exception as e:
            print(f"[ZODIAK ERROR] Gagal create room di Firestore: {e}", flush=True)
            return jsonify({"error": "Gagal membuat room di database."}), 500
        room_code = candidate
        break
    if room_code is None:
        return jsonify({"error": "Gagal membuat room di database."}), 500

    share_url = f"{request.host_url}zodiak/kecocokan?room={room_code}"
    return jsonify(
        {
            "status": "success",
            "room_code": room_code,
            "share_url": share_url,
            "host_name": host_name,
            "host_sign": host_sign,
        }
    )


@zodiak_bp.route("/api/zodiak/quiz/join_room", methods=["POST"])
def join_quiz_room():
    data = request.get_json(silent=True) or {}
    raw_code = str(data.get("room_code", "")).strip()
    room_code = normalise_quiz_room_code(raw_code)
    partner_name = clean_quiz_name(data.get("partner_name"))
    partner_sign = clean_quiz_sign(data.get("partner_sign"))
    if not raw_code or not partner_name or not partner_sign:
        return (
            jsonify({"error": "Kode room, nama, dan zodiak partner wajib diisi."}),
            400,
        )
    db = rooms_connection()
    if not db:
        return jsonify({"error": "Database tidak terhubung."}), 500
    row = fetch_quiz_room(db, room_code) if room_code else None
    if not row:
        return (
            jsonify({"error": "Room tidak ditemukan. Pastikan kode room benar."}),
            404,
        )
    if row.get("status") == "completed":
        return completed_room_response(
            row, room_code, "Room ini sudah selesai terisi dan dijawab oleh kedua pasangan."
        )
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()

    def join(current):
        if current is None or current.get("status") == "completed":
            return None, current
        fields = {"partner_name": partner_name, "partner_sign": partner_sign, "updated_at": now_iso}
        return fields, {**current, **fields}

    try:
        joined = update_room(db, room_code, join)
    except Exception as e:
        print(f"[ZODIAK ERROR] Gagal join room di Firestore: {e}", flush=True)
        return jsonify({"error": "Gagal bergabung ke room. Coba lagi."}), 500
    if joined and joined.get("status") == "completed":
        return completed_room_response(
            joined, room_code, "Room ini sudah selesai terisi dan dijawab oleh kedua pasangan."
        )
    return jsonify(
        {
            "status": "success",
            "room_code": room_code,
            "host_name": row["host_name"],
            "host_sign": row["host_sign"],
            "partner_name": partner_name,
            "partner_sign": partner_sign,
        }
    )


@zodiak_bp.route("/api/zodiak/quiz/submit_answers", methods=["POST"])
def submit_quiz_answers():
    data = request.get_json(silent=True) or {}
    raw_code = str(data.get("room_code", "")).strip()
    room_code = normalise_quiz_room_code(raw_code)
    role = str(data.get("role", "host")).strip().lower()
    answers = clean_quiz_answers(data.get("answers"))
    if not raw_code or answers is None:
        return jsonify({"error": "Data jawaban 10 pertanyaan tidak lengkap."}), 400
    db = rooms_connection()
    if not db:
        return jsonify({"error": "Database tidak terhubung."}), 500
    row = fetch_quiz_room(db, room_code) if room_code else None
    if not row:
        return jsonify({"error": "Room tidak ditemukan."}), 404
    if row.get("status") == "completed":
        return completed_room_response(
            row, room_code, "Room ini sudah selesai dan jawabannya telah terkunci."
        )
    answer_key = "host_answers" if role == "host" else "partner_answers"
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()

    def answer(current):
        if current is None or current.get("status") == "completed":
            return None, current
        fields = {answer_key: answers, "updated_at": now_iso}
        return fields, {**current, **fields}

    try:
        row = update_room(db, room_code, answer)
    except Exception as e:
        print(f"[ZODIAK ERROR] Gagal simpan jawaban: {e}", flush=True)
        return jsonify({"error": "Gagal menyimpan jawaban."}), 500
    if not row:
        return jsonify({"error": "Room tidak ditemukan."}), 404
    if row.get("status") == "completed":
        return completed_room_response(
            row, room_code, "Room ini sudah selesai dan jawabannya telah terkunci."
        )
    host_answers = load_json_field(row, "host_answers")
    partner_answers = load_json_field(row, "partner_answers")

    is_both_completed = (
        host_answers is not None
        and isinstance(host_answers, list)
        and len(host_answers) >= 10
        and partner_answers is not None
        and isinstance(partner_answers, list)
        and len(partner_answers) >= 10
    )
    match_score = row.get("match_score", 0)
    breakdown = load_json_field(row, "breakdown", load_json_field(row, "breakdown_json", []))
    ai_result = load_json_field(row, "ai_result", load_json_field(row, "ai_result_json"))

    if is_both_completed:
        match_score, breakdown = calculate_quiz_match(host_answers, partner_answers)
        host_name = row["host_name"]
        host_sign = row["host_sign"]
        partner_name = row.get("partner_name") or "Partner"
        partner_sign = row.get("partner_sign") or "taurus"
        ai_result = get_ai_couple_quiz_analysis(
            host_name, host_sign, partner_name, partner_sign, match_score, breakdown
        )
        try:
            room_document(db, room_code).update({
                "status": "completed",
                "match_score": match_score,
                "breakdown": breakdown,
                "ai_result": ai_result,
                "purge_at": None,
                "updated_at": now_iso,
            })
        except Exception as e:
            print(f"[ZODIAK ERROR] Gagal simpan hasil: {e}", flush=True)
            return jsonify({"error": "Gagal menyimpan jawaban."}), 500

    zodiac_score = zodiac_pair_score(row["host_sign"], row.get("partner_sign") or "taurus")
    return jsonify(
        {
            "status": "completed" if is_both_completed else "waiting_other",
            "room_code": room_code,
            "host_name": row["host_name"],
            "host_sign": row["host_sign"],
            "partner_name": row.get("partner_name"),
            "partner_sign": row.get("partner_sign"),
            "has_host_answered": host_answers is not None,
            "has_partner_answered": partner_answers is not None,
            "match_score": match_score,
            "zodiac_score": zodiac_score,
            "breakdown": breakdown,
            "ai_result": ai_result,
        }
    )


@zodiak_bp.route("/api/zodiak/quiz/room/<room_code>")
def get_quiz_room_status(room_code):
    room_code = normalise_quiz_room_code(room_code)
    db = rooms_connection()
    if not db:
        return jsonify({"error": "Database tidak terhubung."}), 500
    row = fetch_quiz_room(db, room_code) if room_code else None
    if not row:
        return jsonify({"error": "Room tidak ditemukan."}), 404
    return jsonify(
        {
            "room_code": row["room_code"],
            "status": row["status"],
            "host_name": row["host_name"],
            "host_sign": row["host_sign"],
            "partner_name": row.get("partner_name"),
            "partner_sign": row.get("partner_sign"),
            "has_host_answered": load_json_field(row, "host_answers") is not None,
            "has_partner_answered": load_json_field(row, "partner_answers") is not None,
            "match_score": row.get("match_score", 0),
            "zodiac_score": zodiac_pair_score(row["host_sign"], row["partner_sign"]),
            "breakdown": load_json_field(row, "breakdown", load_json_field(row, "breakdown_json", [])),
            "ai_result": load_json_field(row, "ai_result", load_json_field(row, "ai_result_json")),
            "created_at": str(row.get("created_at")),
        }
    )

