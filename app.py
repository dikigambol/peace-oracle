import json
import os
import secrets
import sys

MINIMUM_PYTHON = (3, 12)

if sys.version_info < MINIMUM_PYTHON:
    raise RuntimeError(
        "Peace Oracle membutuhkan Python "
        f"{MINIMUM_PYTHON[0]}.{MINIMUM_PYTHON[1]} atau lebih baru, "
        f"terpasang {sys.version.split()[0]}."
    )

from dotenv import load_dotenv

load_dotenv()
from xml.sax.saxutils import escape

from flask import Flask, render_template, url_for
from core.core import init_app, site_url
from core.reviews import review_summary
from modules.zodiak.routes import zodiak_bp
from modules.shio.routes import shio_bp
from modules.weton.routes import weton_bp
from modules.tarot.routes import tarot_bp

app = Flask(__name__, template_folder="core/templates", static_folder="core/static")
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
app.config['MAX_CONTENT_LENGTH'] = 64 * 1024

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', secrets.token_hex(32))

app.register_blueprint(zodiak_bp)
app.register_blueprint(shio_bp)
app.register_blueprint(weton_bp)
app.register_blueprint(tarot_bp)
init_app(app)

@app.route("/")
def home():
    return render_template("home.html", review_summary=review_summary())

@app.route('/.well-known/<path:filename>')
def well_known_trap(filename):
    message = (
        "404 - Not written in the stars.\n\n"
        "The Peace Oracle checked the zodiac, the twelve earthly branches,\n"
        "the Javanese calendar, and a freshly shuffled tarot deck.\n"
        "None of them know this file.\n\n"
        "Scrape any deeper and you may draw The Tower, land on a Rebo Wekasan,\n"
        "and catch seven years of bad Feng Shui on your servers.\n\n"
        "Return to your base in peace ✌️"
    )
    return message, 404, {'Content-Type': 'text/plain; charset=utf-8'}

@app.route('/robots.txt')
def robots_txt():
    message = (
        "User-agent: *\n"
        "Disallow: /api/\n"
        "Disallow: /bad-karma\n"
        "Disallow: /negative-energy\n\n"
        "# Hello, bot. All four of our oracles can see you.\n"
        "# Read the pages all you like, but leave /api/ to the humans.\n"
        "# The stars have been consulted. Crawl in peace.\n\n"
        f"Sitemap: {site_url()}/sitemap.xml\n"
    )
    return message, 200, {'Content-Type': 'text/plain; charset=utf-8'}

APP_COLOR = "#0a0a1a"
APP_SHORTCUTS = (
    ("zodiak", "zodiak.home", "Zodiak"),
    ("shio", "shio.shio_index", "Shio"),
    ("weton", "weton.weton_index", "Weton"),
    ("tarot", "tarot.tarot_index", "Tarot"),
)

@app.route('/manifest.webmanifest')
def web_manifest():
    def icon(name, size, purpose="any"):
        return {
            "src": url_for('static', filename=f'images/{name}'),
            "sizes": f"{size}x{size}",
            "type": "image/png",
            "purpose": purpose,
        }

    manifest = {
        "id": "/",
        "name": "Peace Oracle",
        "short_name": "Peace Oracle",
        "description": "Ramalan zodiak, shio, weton, dan tarot dalam satu tempat.",
        "lang": "id",
        "dir": "ltr",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": APP_COLOR,
        "theme_color": APP_COLOR,
        "icons": [
            icon("icon-192.png", 192),
            icon("icon-512.png", 512),
            icon("icon-maskable-512.png", 512, "maskable"),
        ],
        "shortcuts": [
            {"name": label, "url": url_for(endpoint)}
            for key, endpoint, label in APP_SHORTCUTS
            if key in app.blueprints
        ],
    }
    return app.response_class(json.dumps(manifest, ensure_ascii=False), mimetype='application/manifest+json')

SITEMAP_EXCLUDED = ('/api/', '/.well-known/', '/robots.txt', '/sitemap.xml', '/manifest.webmanifest')

def sitemap_paths():
    for rule in app.url_map.iter_rules():
        if rule.arguments or 'GET' not in rule.methods or rule.endpoint.endswith('static'):
            continue
        if rule.rule.startswith(SITEMAP_EXCLUDED):
            continue
        yield rule.rule
    for blueprint in app.blueprints.values():
        extra_paths = getattr(blueprint, 'sitemap_paths', None)
        if extra_paths:
            yield from extra_paths()

@app.route('/sitemap.xml')
def sitemap_xml():
    base = site_url()
    entries = "".join(
        f"<url><loc>{escape(base + path)}</loc></url>"
        for path in sorted(set(sitemap_paths()))
    )
    body = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{entries}</urlset>'
    )
    return body, 200, {'Content-Type': 'application/xml; charset=utf-8'}

if __name__ == "__main__":
    raw_debug = os.getenv("FLASK_DEBUG", "false").strip().lower()
    is_debug = raw_debug in ("true", "1", "t", "yes")

    if os.getenv("FLASK_ENV", "").lower() == "production":
        is_debug = False

    default_host = "127.0.0.1" if is_debug else "0.0.0.0"
    host = os.getenv("FLASK_HOST", default_host)
    port = int(os.getenv("FLASK_PORT", 5000))

    app.run(host=host, port=port, debug=is_debug)
