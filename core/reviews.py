import datetime
import re
import time
import uuid

from flask import jsonify, render_template, request

from core.ai_quota import WIB, AiQuota
from core.core import env_int, get_device_id, get_fingerprint_id, get_firestore_client, transact

try:
    from google.cloud.firestore import FieldFilter
except ImportError:
    FieldFilter = None

REVIEWS_COLLECTION = "site_reviews"
STATS_COLLECTION = "site_review_stats"
STATS_DOC = "summary"
TEXT_MIN = 5
TEXT_MAX = 500
NAME_MAX = 40
PAGE_SIZE = 12
CACHE_SECONDS = 60

REVIEW_QUOTA = AiQuota(
    "review",
    env_int("REVIEW_LIMIT", 1),
    env_int("REVIEW_FINGERPRINT_LIMIT", 3),
    env_int("REVIEW_DAILY_BUDGET", 200),
)

FILTER_MESSAGE = "Ulasan tidak boleh berisi tautan atau kata kasar."
LIMIT_MESSAGE = "Kamu sudah memberi ulasan hari ini. Coba lagi besok ya."
OFFLINE_MESSAGE = "Ulasan sedang tidak tersedia. Coba lagi nanti ya."
RATING_MESSAGE = "Pilih bintang 1 sampai 5."
JSON_MESSAGE = "Kirim ulasan dalam format JSON."

MONTHS = ("Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des")

LINK_PATTERN = re.compile(
    r"https?://|www\.|\b(?:t|wa)\.me\b|\bbit\.ly\b|[\w.+-]+@[\w-]+\.[a-z]{2,}"
    r"|\b[\w-]+\.(?:com|net|org|id|co|io|xyz|me|site|link|top|info|biz)\b",
    re.IGNORECASE,
)
CONTROL_PATTERN = re.compile(r"[\x00-\x1f\x7f]")
LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s", "!": "i"})
SUFFIXES = ("nya", "mu", "lah", "kah", "kan", "in")


def squash(word):
    return re.sub(r"(.)\1+", r"\1", word)


BLOCKED_WORDS = frozenset(squash(word) for word in (
    "anjing", "anjeng", "anjg", "bangsat", "bajingan", "keparat", "kampret", "kontol", "memek", "ngentot",
    "entot", "ngewe", "jembut", "pepek", "peler", "tolol", "goblok", "goblog", "asu", "jancok", "jancuk",
    "dancok", "pelacur", "lonte", "perek", "bencong", "kimak", "pukimak", "puki", "taik",
    "fuck", "fucker", "fucking", "motherfucker", "shit", "bitch", "asshole", "bastard", "dick", "pussy",
    "cunt", "nigger", "nigga", "faggot", "slut", "whore",
))
BLOCKED_STEMS = tuple(squash(stem) for stem in ("fuck", "ngentot", "kontol", "memek", "bangsat", "bajingan", "jancok", "jancuk"))

_CACHE = {}


def clean_text(value):
    if not isinstance(value, str):
        return ""
    return " ".join(CONTROL_PATTERN.sub(" ", value).split())


def tokens(text):
    for raw in re.findall(r"[a-z0-9@$!]+", text.lower()):
        word = squash(raw.translate(LEET))
        yield word
        for suffix in SUFFIXES:
            if word.endswith(suffix) and len(word) > len(suffix) + 2:
                yield word[: -len(suffix)]


def has_blocked_word(text):
    return any(word in BLOCKED_WORDS or word.startswith(BLOCKED_STEMS) for word in tokens(text))


def has_link(text):
    return bool(LINK_PATTERN.search(text))


def review_problem(text, name):
    if len(text) < TEXT_MIN:
        return f"Ulasan minimal {TEXT_MIN} karakter."
    if len(text) > TEXT_MAX:
        return f"Ulasan maksimal {TEXT_MAX} karakter."
    if len(name) > NAME_MAX:
        return f"Nama maksimal {NAME_MAX} karakter."
    if any(has_link(value) or has_blocked_word(value) for value in (text, name)):
        return FILTER_MESSAGE
    return None


def parse_rating(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, str) and value.strip().isdigit():
        value = int(value.strip())
    if isinstance(value, int) and 1 <= value <= 5:
        return value
    return None


def review_date(created_at):
    try:
        moment = datetime.datetime.fromisoformat(created_at).astimezone(WIB)
    except (TypeError, ValueError):
        return ""
    return f"{moment.day} {MONTHS[moment.month - 1]} {moment.year}"


def public_review(record):
    return {
        "rating": parse_rating(record.get("rating")) or 0,
        "text": clean_text(record.get("text")),
        "name": clean_text(record.get("name")),
        "date": review_date(record.get("created_at")),
    }


def summary(stats):
    count = int((stats or {}).get("count", 0))
    total = int((stats or {}).get("sum", 0))
    return {"average": round(total / count, 1) if count else 0, "count": count}


def empty_page():
    return {"items": [], "cursor": None}


def parse_cursor(value):
    if not isinstance(value, str) or not value:
        return None
    try:
        datetime.datetime.fromisoformat(value)
    except ValueError:
        return None
    return value


def load_page(before=None):
    db = get_firestore_client()
    if not db:
        return empty_page()
    try:
        query = db.collection(REVIEWS_COLLECTION)
        if before and FieldFilter:
            query = query.where(filter=FieldFilter("created_at", "<", before))
        records = [
            doc.to_dict() or {}
            for doc in query.order_by("created_at", direction="DESCENDING").limit(PAGE_SIZE + 1).stream()
        ]
    except Exception as e:
        print(f"[FIREBASE REVIEW ERROR] Gagal baca ulasan: {e}", flush=True)
        return empty_page()
    page = records[:PAGE_SIZE]
    cursor = page[-1].get("created_at") if len(records) > PAGE_SIZE else None
    return {"items": [public_review(record) for record in page], "cursor": cursor}


def load_summary():
    db = get_firestore_client()
    if not db:
        return summary({})
    try:
        snapshot = db.collection(STATS_COLLECTION).document(STATS_DOC).get()
    except Exception as e:
        print(f"[FIREBASE REVIEW ERROR] Gagal baca ringkasan ulasan: {e}", flush=True)
        return summary({})
    return summary(snapshot.to_dict() if snapshot.exists else {})


def cached(key, load):
    now = time.monotonic()
    entry = _CACHE.get(key)
    if entry and now - entry[0] < CACHE_SECONDS:
        return entry[1]
    value = load()
    _CACHE[key] = (now, value)
    return value


def review_summary():
    return cached("summary", load_summary)


def first_page():
    return cached("first_page", load_page)


def add_to_stats(current, rating):
    current = current or {}
    fields = {"count": int(current.get("count", 0)) + 1, "sum": int(current.get("sum", 0)) + rating}
    return fields, fields


def submit_review(payload, device_id, fingerprint_id):
    rating = parse_rating(payload.get("rating"))
    if rating is None:
        return {"error": RATING_MESSAGE}, 400
    text = clean_text(payload.get("text"))
    name = clean_text(payload.get("name"))
    problem = review_problem(text, name)
    if problem:
        return {"error": problem}, 400
    db = get_firestore_client()
    if not db:
        return {"error": OFFLINE_MESSAGE}, 503
    if not REVIEW_QUOTA.allows(device_id, fingerprint_id):
        return {"error": LIMIT_MESSAGE}, 429
    record = {
        "rating": rating,
        "text": text,
        "name": name,
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }
    try:
        db.collection(REVIEWS_COLLECTION).document(uuid.uuid4().hex).set(record)
        stats = transact(
            db.collection(STATS_COLLECTION).document(STATS_DOC),
            lambda current: add_to_stats(current, rating),
        )
    except Exception as e:
        print(f"[FIREBASE REVIEW ERROR] Gagal simpan ulasan: {e}", flush=True)
        return {"error": OFFLINE_MESSAGE}, 503
    REVIEW_QUOTA.record(device_id, fingerprint_id)
    _CACHE.clear()
    return {"review": public_review(record), **summary(stats)}, 201


def register_reviews(app):
    @app.route("/ulasan")
    def site_reviews_page():
        return render_template("reviews.html", review_summary=review_summary(), reviews=first_page())

    @app.route("/api/reviews", methods=["GET"])
    def list_site_reviews():
        return jsonify(load_page(parse_cursor(request.args.get("before"))))

    @app.route("/api/reviews", methods=["POST"])
    def submit_site_review():
        if not request.is_json:
            return jsonify({"error": JSON_MESSAGE}), 415
        payload = request.get_json(silent=True)
        body, status = submit_review(payload if isinstance(payload, dict) else {}, get_device_id(), get_fingerprint_id())
        return jsonify(body), status
