import datetime
import math
import zoneinfo

import ephem
import requests

UTC = datetime.timezone.utc
WIB = datetime.timezone(datetime.timedelta(hours=7))
SIGN_KEYS = [
    "aries",
    "taurus",
    "gemini",
    "cancer",
    "leo",
    "virgo",
    "libra",
    "scorpio",
    "sagittarius",
    "capricorn",
    "aquarius",
    "pisces",
]
PLANETS = {
    "sun": (ephem.Sun, "Matahari"),
    "moon": (ephem.Moon, "Bulan"),
    "mercury": (ephem.Mercury, "Merkurius"),
    "venus": (ephem.Venus, "Venus"),
    "mars": (ephem.Mars, "Mars"),
    "jupiter": (ephem.Jupiter, "Jupiter"),
    "saturn": (ephem.Saturn, "Saturnus"),
    "uranus": (ephem.Uranus, "Uranus"),
    "neptune": (ephem.Neptune, "Neptunus"),
    "pluto": (ephem.Pluto, "Pluto"),
}
POINT_NAMES = {**{key: name for key, (_, name) in PLANETS.items()}, "asc": "Ascendant", "mc": "MC"}
NATAL_PLANETS = list(PLANETS)
TRANSIT_PLANETS = ["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn"]
RETROGRADE_PLANETS = ["mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"]
ASPECTS = [(0, "konjungsi", 8), (60, "sekstil", 5), (90, "kuadratur", 7), (120, "trigon", 7), (180, "oposisi", 8)]
MOON_ASPECT_TARGETS = ["sun", "mercury", "venus", "mars", "jupiter", "saturn"]
MONTH_SHORT = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
MINUTE = 1 / 1440
EVENTS_CACHE = {}
GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
GEOCODE_CACHE = {}
GEOCODE_CACHE_MAX = 500
DEFAULT_CITY = "Jakarta"


def to_ephem(moment):
    return ephem.Date(moment.astimezone(UTC).replace(tzinfo=None))


def from_ephem(value):
    return ephem.Date(value).datetime().replace(tzinfo=UTC)


def longitude(planet, moment):
    body = PLANETS[planet][0]()
    body.compute(moment)
    apparent = ephem.Equatorial(body.ra, body.dec, epoch=moment)
    return math.degrees(float(ephem.Ecliptic(apparent, epoch=moment).lon)) % 360


def sign_index(lon):
    return int(lon // 30) % 12


def sign_of(lon):
    return SIGN_KEYS[sign_index(lon)]


def sign_name(key):
    return key.capitalize()


def format_degree(lon):
    minutes = round((lon % 360) * 60)
    sign = SIGN_KEYS[(minutes // 1800) % 12]
    inside = minutes % 1800
    return f"{inside // 60}°{inside % 60:02d}' {sign_name(sign)}"


def format_wib(moment):
    local = moment.astimezone(WIB)
    return f"{local.day} {MONTH_SHORT[local.month - 1]} {local.hour:02d}:{local.minute:02d} WIB"


def separation(a, b):
    return abs((a - b + 180) % 360 - 180)


def find_aspect(sep, orbs=None):
    for angle, name, orb in ASPECTS:
        limit = orbs if orbs is not None else orb
        if abs(sep - angle) <= limit:
            return angle, name, abs(sep - angle)
    return None


def daily_motion(planet, moment):
    return (longitude(planet, ephem.Date(moment + 0.5)) - longitude(planet, ephem.Date(moment - 0.5)) + 180) % 360 - 180


def is_retrograde(planet, moment):
    return planet not in ("sun", "moon") and daily_motion(planet, moment) < 0


def planet_aspects(moment, planets=TRANSIT_PLANETS):
    now = {p: longitude(p, moment) for p in planets}
    later = {p: longitude(p, ephem.Date(moment + ephem.hour)) for p in planets}
    found = []
    for i, first in enumerate(planets):
        for second in planets[i + 1:]:
            hit = find_aspect(separation(now[first], now[second]))
            if not hit:
                continue
            angle, name, orb = hit
            next_orb = abs(separation(later[first], later[second]) - angle)
            found.append({"a": first, "b": second, "aspect": name, "orb": round(orb, 2), "applying": next_orb < orb})
    return sorted(found, key=lambda item: item["orb"])


def bisect_time(test, low, high, precision):
    while high - low > precision:
        middle = (low + high) / 2
        if test(middle):
            high = middle
        else:
            low = middle
    return high


def find_ingresses(planet, start, end, step):
    found = []
    time = float(start)
    current = sign_index(longitude(planet, ephem.Date(time)))
    while time < end:
        following = min(time + step, float(end))
        nxt = sign_index(longitude(planet, ephem.Date(following)))
        if nxt != current:
            base = current
            exact = bisect_time(lambda t: sign_index(longitude(planet, ephem.Date(t))) != base, time, following, MINUTE)
            found.append({"planet": planet, "sign": SIGN_KEYS[nxt], "time": from_ephem(exact)})
            current = nxt
        time = following
    return found


def find_stations(planet, start, end):
    found = []
    time = float(start)
    before = daily_motion(planet, ephem.Date(time))
    while time < end:
        following = min(time + 1, float(end))
        after = daily_motion(planet, ephem.Date(following))
        if (before < 0) != (after < 0):
            going_back = before > 0
            exact = bisect_time(
                lambda t: (daily_motion(planet, ephem.Date(t)) < 0) == going_back, time, following, ephem.hour
            )
            found.append({"planet": planet, "kind": "retrograde" if going_back else "direct", "time": from_ephem(exact)})
        before = after
        time = following
    return found


def moon_sign_bounds(moment):
    sign = sign_index(longitude("moon", moment))
    start = float(moment)
    while sign_index(longitude("moon", ephem.Date(start - 0.25))) == sign:
        start -= 0.25
    begin = bisect_time(lambda t: sign_index(longitude("moon", ephem.Date(t))) == sign, start - 0.25, start, MINUTE)
    end = float(moment)
    while sign_index(longitude("moon", ephem.Date(end + 0.25))) == sign:
        end += 0.25
    finish = bisect_time(lambda t: sign_index(longitude("moon", ephem.Date(t))) != sign, end, end + 0.25, MINUTE)
    return begin, finish


def moon_elongation(planet, moment):
    return (longitude("moon", moment) - longitude(planet, moment)) % 360


def moon_exact_aspects(begin, finish):
    found = []
    targets = sorted({angle % 360 for angle, _, _ in ASPECTS} | {360 - angle for angle, _, _ in ASPECTS if angle % 180})
    for planet in MOON_ASPECT_TARGETS:
        time = begin
        previous = moon_elongation(planet, ephem.Date(time))
        while time < finish:
            following = min(time + ephem.hour, finish)
            current = moon_elongation(planet, ephem.Date(following))
            gain = (current - previous) % 360
            for target in targets:
                passed = (target - previous) % 360
                if 0 < passed <= gain:
                    found.append(time + (following - time) * passed / gain)
            previous = current
            time = following
    return sorted(found)


def moon_void(moment):
    begin, finish = moon_sign_bounds(moment)
    exacts = moon_exact_aspects(begin, finish)
    start = exacts[-1] if exacts else begin
    return {
        "start": from_ephem(start),
        "end": from_ephem(finish),
        "active": start <= float(moment) < finish,
        "sign": sign_of(longitude("moon", moment)),
    }


def aspect_text(item):
    motion = "mendekat" if item["applying"] else "menjauh"
    return f"{POINT_NAMES[item['a']]} {item['aspect']} {POINT_NAMES[item['b']]} (orb {item['orb']:.1f}°, {motion})"


def ingress_text(item):
    return f"{POINT_NAMES[item['planet']]} masuk {sign_name(item['sign'])} ({format_wib(item['time'])})"


def station_text(item):
    kind = "berbalik retrograde" if item["kind"] == "retrograde" else "kembali direct"
    return f"{POINT_NAMES[item['planet']]} stasioner, {kind} ({format_wib(item['time'])})"


def void_text(void, day_end):
    if void["active"]:
        return f"Bulan void-of-course sampai {format_wib(void['end'])}"
    if void["start"] < day_end:
        return f"Bulan void-of-course {format_wib(void['start'])} sampai {format_wib(void['end'])}"
    return None


def sky_events(now):
    day = now.astimezone(WIB).date()
    if day in EVENTS_CACHE:
        return EVENTS_CACHE[day]
    day_start = datetime.datetime.combine(day, datetime.time(0), tzinfo=WIB)
    start = to_ephem(day_start)
    noon = to_ephem(day_start + datetime.timedelta(hours=12))
    week_end = ephem.Date(start + 8)
    day_end = day_start + datetime.timedelta(days=1)
    ingresses = []
    for planet in NATAL_PLANETS:
        if planet == "moon":
            ingresses += find_ingresses("moon", start, ephem.Date(start + 2), 0.25)
        else:
            ingresses += find_ingresses(planet, start, week_end, 1)
    stations = []
    for planet in RETROGRADE_PLANETS:
        stations += find_stations(planet, ephem.Date(start - 3), week_end)
    void = moon_void(noon)
    events = {
        "positions": {planet: format_degree(longitude(planet, noon)) for planet in NATAL_PLANETS},
        "aspects": planet_aspects(noon),
        "ingresses": sorted(ingresses, key=lambda item: item["time"]),
        "stations": sorted(stations, key=lambda item: item["time"]),
        "void": void,
        "void_text": void_text(void, day_end),
        "day_end": day_end,
    }
    EVENTS_CACHE.clear()
    EVENTS_CACHE[day] = events
    return events


def event_lines(events, limit=None):
    lines = [aspect_text(item) for item in events["aspects"][:4]]
    lines += [ingress_text(item) for item in events["ingresses"] if item["time"] < events["day_end"]]
    lines += [station_text(item) for item in events["stations"]]
    if events["void_text"]:
        lines.append(events["void_text"])
    later = [ingress_text(item) for item in events["ingresses"] if item["time"] >= events["day_end"] and item["planet"] != "moon"]
    lines += later
    return lines[:limit] if limit else lines


def geocode(city):
    name = " ".join((city or "").split())[:60] or DEFAULT_CITY
    key = name.lower()
    if key in GEOCODE_CACHE:
        return GEOCODE_CACHE[key]
    place = None
    for params in ({"countryCode": "ID"}, {}):
        try:
            response = requests.get(
                GEOCODE_URL, params={"name": name, "count": 1, "language": "id", **params}, timeout=4
            )
        except requests.RequestException:
            return None
        if response.status_code != 200:
            return None
        results = response.json().get("results") or []
        if results:
            hit = results[0]
            label = ", ".join(part for part in (hit.get("name"), hit.get("admin1"), hit.get("country")) if part)
            place = {"name": label, "lat": hit["latitude"], "lon": hit["longitude"], "tz": hit.get("timezone") or "Asia/Jakarta"}
            break
    if place:
        if len(GEOCODE_CACHE) >= GEOCODE_CACHE_MAX:
            GEOCODE_CACHE.pop(next(iter(GEOCODE_CACHE)))
        GEOCODE_CACHE[key] = place
    return place


def birth_moment(date, time, tz):
    local = datetime.datetime.combine(date, time or datetime.time(12), tzinfo=zoneinfo.ZoneInfo(tz))
    return local.astimezone(UTC)


def obliquity(moment):
    return float(ephem.Equatorial(ephem.Ecliptic(ephem.degrees("90"), 0, epoch=moment)).dec)


def local_sidereal(moment, lat, lon):
    observer = ephem.Observer()
    observer.lat = str(lat)
    observer.lon = str(lon)
    observer.date = moment
    observer.pressure = 0
    return float(observer.sidereal_time())


def ecliptic_from_ra(ra, eps):
    return math.degrees(math.atan2(math.sin(ra), math.cos(ra) * math.cos(eps))) % 360


def ascendant(ramc, eps, lat):
    return math.degrees(math.atan2(math.cos(ramc), -(math.sin(ramc) * math.cos(eps) + math.tan(lat) * math.sin(eps)))) % 360


def semi_arc_shift(ra, eps, lat):
    lon = math.radians(ecliptic_from_ra(ra, eps))
    dec = math.asin(math.sin(eps) * math.sin(lon))
    return math.asin(max(-1.0, min(1.0, math.tan(lat) * math.tan(dec))))


def placidus_cusp(ramc, eps, lat, fraction, below):
    ra = ramc + (math.pi - fraction * math.pi / 2 if below else fraction * math.pi / 2)
    for _ in range(50):
        shift = semi_arc_shift(ra, eps, lat)
        if below:
            target = ramc + math.pi - fraction * (math.pi / 2 - shift)
        else:
            target = ramc + fraction * (math.pi / 2 + shift)
        if abs(target - ra) < 1e-9:
            break
        ra = target
    return ecliptic_from_ra(ra, eps)


def house_cusps(moment, lat, lon):
    ramc = local_sidereal(moment, lat, lon)
    eps = obliquity(moment)
    phi = math.radians(lat)
    asc = ascendant(ramc, eps, phi)
    mc = ecliptic_from_ra(ramc, eps)
    eleventh = placidus_cusp(ramc, eps, phi, 1 / 3, False)
    twelfth = placidus_cusp(ramc, eps, phi, 2 / 3, False)
    second = placidus_cusp(ramc, eps, phi, 2 / 3, True)
    third = placidus_cusp(ramc, eps, phi, 1 / 3, True)
    first_half = [asc, second, third, (mc + 180) % 360]
    second_half = [(asc + 180) % 360, (second + 180) % 360, (third + 180) % 360, mc]
    cusps = first_half[:4] + [(eleventh + 180) % 360, (twelfth + 180) % 360] + second_half + [eleventh, twelfth]
    return {"asc": asc, "mc": mc, "ramc": ramc, "eps": eps, "cusps": cusps}


def house_of(lon, cusps):
    for index in range(12):
        start = cusps[index]
        span = (cusps[(index + 1) % 12] - start) % 360
        if (lon - start) % 360 < span:
            return index + 1
    return 12


def natal_chart(date, time, place):
    moment = to_ephem(birth_moment(date, time, place["tz"]))
    planets = {}
    for planet in NATAL_PLANETS:
        lon = longitude(planet, moment)
        planets[planet] = {"lon": lon, "sign": sign_of(lon), "retrograde": is_retrograde(planet, moment)}
    chart = {"moment": moment, "place": place, "time_known": time is not None, "planets": planets}
    if time is not None:
        houses = house_cusps(moment, place["lat"], place["lon"])
        chart.update(houses)
        for info in planets.values():
            info["house"] = house_of(info["lon"], houses["cusps"])
    else:
        day_start = to_ephem(birth_moment(date, datetime.time(0), place["tz"]))
        day_end = to_ephem(birth_moment(date, datetime.time(23, 59), place["tz"]))
        first, last = sign_of(longitude("moon", day_start)), sign_of(longitude("moon", day_end))
        if first != last:
            chart["moon_range"] = [first, last]
    return chart


def chart_points(chart):
    points = {planet: info["lon"] for planet, info in chart["planets"].items()}
    if chart["time_known"]:
        points["asc"] = chart["asc"]
        points["mc"] = chart["mc"]
    return points


TRANSIT_ORBS = {"sun": 1, "mercury": 2, "venus": 2, "mars": 2, "jupiter": 3, "saturn": 3, "uranus": 3, "neptune": 3, "pluto": 3}
BENEFIC = {"sun", "venus", "jupiter", "mercury", "moon"}
EFFECT = {"trigon": 4, "sekstil": 3, "kuadratur": -4, "oposisi": -3}
AREA_POINTS = {"love": {"venus", "moon"}, "career": {"sun", "mc", "saturn", "jupiter"}, "health": {"mars", "asc"}}
AREA_HOUSES = {"love": {5, 7}, "career": {10}, "health": {1, 6}}


def transits_to_natal(chart, moment):
    points = chart_points(chart)
    found = []
    for planet, orb in TRANSIT_ORBS.items():
        now = longitude(planet, moment)
        tomorrow = longitude(planet, ephem.Date(moment + 1))
        for point, natal in points.items():
            hit = find_aspect(separation(now, natal), orb)
            if not hit:
                continue
            angle, name, distance = hit
            item = {
                "transit": planet,
                "natal": point,
                "aspect": name,
                "orb": round(distance, 2),
                "applying": abs(separation(tomorrow, natal) - angle) < distance,
            }
            if chart["time_known"]:
                item["house"] = house_of(now, chart["cusps"])
            found.append(item)
    return sorted(found, key=lambda item: item["orb"])


def aspect_effect(planet, aspect):
    if aspect == "konjungsi":
        return 3 if planet in BENEFIC else -3
    return EFFECT[aspect]


def personal_ratings(chart, transits, moment):
    scores = {area: 70 for area in AREA_POINTS}
    for item in transits:
        effect = aspect_effect(item["transit"], item["aspect"])
        for area, points in AREA_POINTS.items():
            if item["natal"] in points:
                scores[area] += 2 * effect
    if chart["time_known"]:
        for planet in TRANSIT_ORBS:
            house = house_of(longitude(planet, moment), chart["cusps"])
            for area, houses in AREA_HOUSES.items():
                if house in houses:
                    scores[area] += 2 if planet in BENEFIC else -2
    return {area: min(99, max(40, score)) for area, score in scores.items()}


def transit_text(item):
    motion = "mendekat" if item["applying"] else "menjauh"
    house = f", di rumah {item['house']}" if "house" in item else ""
    return f"{POINT_NAMES[item['transit']]} transit {item['aspect']} {POINT_NAMES[item['natal']]} natal (orb {item['orb']:.1f}°, {motion}{house})"


SYNASTRY_WEIGHTS = {
    "romance": {
        ("venus", "mars"): 4, ("sun", "moon"): 4, ("moon", "moon"): 3, ("venus", "venus"): 2, ("sun", "venus"): 3,
        ("moon", "venus"): 3, ("mars", "mars"): 1, ("asc", "sun"): 2, ("asc", "moon"): 2, ("asc", "venus"): 2,
        ("saturn", "venus"): 2, ("moon", "saturn"): 2,
    },
    "friendship": {
        ("sun", "sun"): 3, ("mercury", "mercury"): 4, ("mercury", "moon"): 3, ("mercury", "sun"): 2,
        ("jupiter", "sun"): 3, ("jupiter", "moon"): 3, ("jupiter", "mercury"): 2, ("moon", "moon"): 2,
    },
    "work": {
        ("saturn", "sun"): 4, ("mercury", "saturn"): 3, ("mercury", "sun"): 3, ("mars", "mars"): 3,
        ("jupiter", "sun"): 3, ("mars", "saturn"): 2, ("mercury", "mercury"): 2, ("sun", "sun"): 2,
    },
}
SYNASTRY_WEIGHTS = {
    mode: {tuple(sorted(pair)): weight for pair, weight in weights.items()} for mode, weights in SYNASTRY_WEIGHTS.items()
}
SYNASTRY_SIGN = {"konjungsi": 1.0, "sekstil": 1.0, "trigon": 1.0, "kuadratur": -1.0, "oposisi": -0.5}
LUMINARIES = {"sun", "moon", "asc"}


def synastry(chart_a, chart_b):
    points_a, points_b = chart_points(chart_a), chart_points(chart_b)
    scores = {mode: 65.0 for mode in SYNASTRY_WEIGHTS}
    aspects = []
    for key_a, lon_a in points_a.items():
        for key_b, lon_b in points_b.items():
            if "mc" in (key_a, key_b):
                continue
            orb = 6 if key_a in LUMINARIES or key_b in LUMINARIES else 4
            hit = find_aspect(separation(lon_a, lon_b), orb)
            if not hit:
                continue
            _, name, distance = hit
            pair = tuple(sorted((key_a, key_b)))
            weight = 0
            for mode, weights in SYNASTRY_WEIGHTS.items():
                if pair in weights:
                    sign = SYNASTRY_SIGN[name]
                    if name == "konjungsi" and "saturn" in pair:
                        sign = 1.0 if mode == "work" else -0.5
                    closeness = 1 - distance / (orb * 2)
                    scores[mode] += 2 * weights[pair] * sign * closeness
                    weight = max(weight, weights[pair])
            if weight:
                aspects.append((weight, distance, f"{POINT_NAMES[key_a]} (A) {name} {POINT_NAMES[key_b]} (B), orb {distance:.1f}°"))
    aspects.sort(key=lambda item: (-item[0], item[1]))
    return {
        "scores": {mode: min(99, max(40, round(score))) for mode, score in scores.items()},
        "aspects": [text for _, _, text in aspects[:6]],
    }


def chart_summary(chart):
    planets = chart["planets"]
    moon = sign_name(planets["moon"]["sign"])
    if chart.get("moon_range"):
        moon = " atau ".join(sign_name(sign) for sign in chart["moon_range"])
    known = chart["time_known"]
    return {
        "place": chart["place"]["name"],
        "time_known": known,
        "big_three": {
            "sun": sign_name(planets["sun"]["sign"]),
            "moon": moon,
            "asc": sign_name(sign_of(chart["asc"])) if known else None,
        },
        "angles": {"asc": format_degree(chart["asc"]), "mc": format_degree(chart["mc"])} if known else None,
        "planets": [
            {
                "key": key,
                "name": POINT_NAMES[key],
                "position": format_degree(info["lon"]),
                "house": info.get("house"),
                "retrograde": info["retrograde"],
            }
            for key, info in planets.items()
        ],
    }


def big_three_text(summary):
    big = summary["big_three"]
    rising = big["asc"] or "tidak diketahui karena jam lahir kosong"
    return f"Matahari di {big['sun']}, Bulan di {big['moon']}, Ascendant {rising}"


def chart_text(summary):
    lines = [big_three_text(summary)]
    for planet in summary["planets"]:
        house = f", rumah {planet['house']}" if planet["house"] else ""
        retro = " (retrograde)" if planet["retrograde"] else ""
        lines.append(f"- {planet['name']} {planet['position']}{house}{retro}")
    if summary["angles"]:
        lines.append(f"- Ascendant {summary['angles']['asc']}, MC {summary['angles']['mc']}")
    return "\n".join(lines)


def chart_key(chart):
    place = chart["place"]
    return f"{float(chart['moment']):.4f}_{place['lat']:.2f}_{place['lon']:.2f}_{int(chart['time_known'])}"
