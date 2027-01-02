
"""SKYTRACK RADAR backend.

Built with Python's standard library only. Compatible with Render Web Services.

Endpoints:
  GET /api/flights?lat=<latitude>&lon=<longitude>
  GET /api/track?icao24=<six hex characters>
  GET /api/aircraft/<icao24>
  GET /api/route?icao24=<icao24>&begin=<unix>&end=<unix>
  GET /health

OpenSky credentials may be supplied as Render environment variables
OPENSKY_CLIENT_ID and OPENSKY_CLIENT_SECRET, or in credentials.json next
to this file for local development. Never commit credentials.json publicly.
"""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode, urlsplit, parse_qs
from urllib.error import HTTPError, URLError
from threading import RLock
import json
import math
import os
import re
import time
import socket
import ssl


# ---------------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
PORT = int(os.environ.get("PORT", "8000"))
HOST = "0.0.0.0"  # Required by Render Web Services.

TOKEN_URL = (
    "https://auth.opensky-network.org/auth/realms/"
    "opensky-network/protocol/openid-connect/token"
)
FLIGHTS_URL = "https://opensky-network.org/api/states/all"
TRACK_URL = "https://opensky-network.org/api/tracks/all"
HISTORICAL_FLIGHTS_URL = "https://opensky-network.org/api/flights/aircraft"
ADSB_URL = "https://api.adsb.lol/v2/point"
AIRCRAFT_URL = "https://hexdb.io/api/v2/aircraft/"

# Keep provider traffic modest. Last-good live data is served during outages.
CACHE_SECONDS = 60
ADSB_CACHE_SECONDS = 300
ADSB_COOLDOWN_SECONDS = 300
LIVE_STALE_CACHE_SECONDS = 900
TRACK_CACHE_SECONDS = 60
AIRCRAFT_CACHE_SECONDS = 86400
ROUTE_CACHE_SECONDS = 3600

TOKEN_TIMEOUT_SECONDS = 30
OPENSKY_TIMEOUT_SECONDS = 18
ADSB_TIMEOUT_SECONDS = 15
EXTERNAL_TIMEOUT_SECONDS = 12

USER_AGENT = "SKYTRACK-RADAR/10.0 (+https://skytrack-radar.onrender.com)"
ICAO_PATTERN = re.compile(r"^[0-9a-f]{6}$")

# ---------------------------------------------------------------------------
# IN-MEMORY CACHES
# ---------------------------------------------------------------------------

_cache_lock = RLock()
access_token = None
token_expiry = 0.0

opensky_cache = {"time": 0.0, "data": None}
last_good_opensky = {"time": 0.0, "data": None}

adsb_cache = {}             # (rounded_lat, rounded_lon) -> {time, data}
adsb_cooldown_until = {}   # key -> unix timestamp
last_good_live = {"time": 0.0, "data": None}
track_cache = {}            # icao24 -> {time, data}
aircraft_cache = {}         # icao24 -> {time, data}
route_cache = {}            # (icao24, utc_day_start) -> {time, data}


# ---------------------------------------------------------------------------
# SMALL HELPERS
# ---------------------------------------------------------------------------

def _json_from_response(response):
    return json.loads(response.read().decode("utf-8"))


def _request_json(url, *, headers=None, data=None, timeout=EXTERNAL_TIMEOUT_SECONDS):
    request = Request(
        url,
        data=data,
        headers={"User-Agent": USER_AGENT, **(headers or {})},
        method="POST" if data is not None else "GET",
    )
    with urlopen(request, timeout=timeout) as response:
        return _json_from_response(response)


def _as_float(value):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError):
        return None


def _valid_icao(icao24):
    return bool(ICAO_PATTERN.fullmatch((icao24 or "").strip().lower()))


def _cache_entry(cache, key, max_age):
    entry = cache.get(key)
    if entry and time.time() - entry["time"] <= max_age:
        return entry["data"]
    return None


# ---------------------------------------------------------------------------
# OPENSKY AUTHENTICATION AND REQUESTS
# ---------------------------------------------------------------------------

def get_access_token():
    global access_token, token_expiry

    now = time.time()
    with _cache_lock:
        if access_token and now < token_expiry:
            return access_token

    client_id = os.environ.get("OPENSKY_CLIENT_ID")
    client_secret = os.environ.get("OPENSKY_CLIENT_SECRET")

    if not client_id or not client_secret:
        credentials_file = BASE_DIR / "credentials.json"
        if not credentials_file.is_file():
            raise RuntimeError(
                "OpenSky credentials are not configured. Set OPENSKY_CLIENT_ID "
                "and OPENSKY_CLIENT_SECRET in Render, or add credentials.json locally."
            )
        with credentials_file.open("r", encoding="utf-8") as file:
            credentials = json.load(file)
        client_id = credentials.get("clientId")
        client_secret = credentials.get("clientSecret")

    if not client_id or not client_secret:
        raise RuntimeError("OpenSky credentials file is missing clientId or clientSecret.")

    body = urlencode({
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
    }).encode("utf-8")

    print("[OpenSky] Requesting OAuth2 access token...", flush=True)
    started = time.monotonic()
    try:
        result = _request_json(
            TOKEN_URL,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data=body,
            timeout=TOKEN_TIMEOUT_SECONDS,
        )
    except Exception as error:
        elapsed = time.monotonic() - started
        print(
            f"[OpenSky] OAuth2 token request failed after {elapsed:.1f}s: "
            f"{type(error).__name__}: {error}",
            flush=True,
        )
        raise
    token = result.get("access_token")
    if not token:
        raise RuntimeError("OpenSky authentication response did not contain an access token.")

    expires_in = int(result.get("expires_in", 1800))
    with _cache_lock:
        access_token = token
        token_expiry = time.time() + max(60, expires_in - 90)

    print("[OpenSky] Authentication successful.", flush=True)
    return token


def opensky_request(url):
    """Request OpenSky JSON, refreshing the token once after HTTP 401."""
    global access_token, token_expiry

    for attempt in range(2):
        token = get_access_token()
        request = Request(
            url,
            headers={
                "Authorization": "Bearer " + token,
                "User-Agent": USER_AGENT,
            },
        )
        try:
            with urlopen(request, timeout=OPENSKY_TIMEOUT_SECONDS) as response:
                return _json_from_response(response)
        except HTTPError as error:
            body = error.read().decode("utf-8", errors="replace")[:500]
            if error.code == 401 and attempt == 0:
                with _cache_lock:
                    access_token = None
                    token_expiry = 0.0
                continue
            raise RuntimeError(f"OpenSky HTTP {error.code}: {body}") from error
        except (URLError, TimeoutError, OSError) as error:
            raise RuntimeError(f"OpenSky connection error: {error}") from error

    raise RuntimeError("OpenSky authentication retry failed.")


def get_opensky_flights():
    now = time.time()
    with _cache_lock:
        fresh = opensky_cache["data"]
        fresh_time = opensky_cache["time"]
        if fresh is not None and now - fresh_time <= CACHE_SECONDS:
            return fresh, "online (cached)"

    try:
        print("[OpenSky] Requesting global aircraft feed...", flush=True)
        data = opensky_request(FLIGHTS_URL)
        if not isinstance(data, dict):
            raise RuntimeError("OpenSky returned an unexpected response.")
        with _cache_lock:
            opensky_cache.update({"time": now, "data": data})
            last_good_opensky.update({"time": now, "data": data})
        return data, "online"
    except Exception as error:
        with _cache_lock:
            stale = last_good_opensky["data"]
            stale_age = now - last_good_opensky["time"]
        if stale is not None and stale_age <= LIVE_STALE_CACHE_SECONDS:
            print(f"[OpenSky] Feed failed; using last-good data ({int(stale_age)}s old): {error}", flush=True)
            return stale, f"stale cache ({int(stale_age)}s old); provider error: {error}"
        raise


# ---------------------------------------------------------------------------
# ADSB.LOL LIVE SOURCE
# ---------------------------------------------------------------------------

def get_adsb_flights(lat, lon):
    lat = round(float(lat), 2)
    lon = round(float(lon), 2)
    key = (lat, lon)
    now = time.time()

    with _cache_lock:
        cached = adsb_cache.get(key)
        if cached and now - cached["time"] <= ADSB_CACHE_SECONDS:
            return cached["data"], "online (cached)"
        cooldown = adsb_cooldown_until.get(key, 0)
        if now < cooldown:
            if cached:
                age = int(now - cached["time"])
                return cached["data"], f"cooldown; cached data ({age}s old)"
            raise RuntimeError("ADSB.lol is cooling down after rate limiting (HTTP 429).")

    url = f"{ADSB_URL}/{lat}/{lon}/250"
    try:
        data = _request_json(url, timeout=ADSB_TIMEOUT_SECONDS)
        aircraft = data.get("ac") or []
        if not isinstance(aircraft, list):
            raise RuntimeError("ADSB.lol returned an unexpected aircraft list.")
        with _cache_lock:
            adsb_cache[key] = {"time": now, "data": aircraft}
            adsb_cooldown_until.pop(key, None)
        return aircraft, "online"
    except HTTPError as error:
        if error.code == 429:
            with _cache_lock:
                adsb_cooldown_until[key] = time.time() + ADSB_COOLDOWN_SECONDS
                cached = adsb_cache.get(key)
            if cached:
                age = int(time.time() - cached["time"])
                return cached["data"], f"rate limited; cached data ({age}s old)"
        raise RuntimeError(f"ADSB.lol HTTP {error.code}") from error
    except (URLError, TimeoutError, OSError) as error:
        with _cache_lock:
            cached = adsb_cache.get(key)
        if cached:
            age = int(time.time() - cached["time"])
            return cached["data"], f"connection error; cached data ({age}s old)"
        raise RuntimeError(f"ADSB.lol connection error: {error}") from error


def normalize_adsb_aircraft(aircraft):
    """Convert ADSB.lol aircraft objects to OpenSky-compatible state vectors."""
    states = []
    now = int(time.time())

    for item in aircraft:
        hex_code = str(item.get("hex") or "").strip().lower()
        lat = _as_float(item.get("lat"))
        lon = _as_float(item.get("lon"))
        if not _valid_icao(hex_code) or lat is None or lon is None:
            continue
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            continue

        raw_altitude = item.get("alt_baro")
        on_ground = raw_altitude == "ground"
        altitude = _as_float(raw_altitude)
        if altitude is not None:
            altitude *= 0.3048  # feet -> metres

        speed = _as_float(item.get("gs"))
        if speed is not None:
            speed *= 0.514444  # knots -> metres/second

        heading = _as_float(item.get("track"))
        vertical_rate = _as_float(item.get("baro_rate"))
        if vertical_rate is not None:
            vertical_rate *= 0.00508  # feet/minute -> metres/second

        callsign = str(item.get("flight") or "").strip()
        state = [
            hex_code, callsign, "Unknown (ADSB.lol)", now, now,
            lon, lat, altitude, on_ground, speed, heading,
            vertical_rate, None, None, item.get("squawk"), False, 0,
            "ADSB.lol",
        ]
        states.append(state)

    return states


# ---------------------------------------------------------------------------
# COMBINED LIVE AIRCRAFT
# ---------------------------------------------------------------------------

def _merge_states(opensky_states, adsb_states):
    merged = {}
    for state in (opensky_states or []) + (adsb_states or []):
        if not isinstance(state, (list, tuple)) or len(state) < 7:
            continue
        icao24 = str(state[0] or "").strip().lower()
        if not _valid_icao(icao24):
            continue
        previous = merged.get(icao24)
        source = state[17] if len(state) > 17 else "OpenSky"
        previous_source = previous[17] if previous and len(previous) > 17 else "OpenSky"
        # Prefer regional ADSB.lol data when both providers report the same aircraft.
        if previous is None or source == "ADSB.lol" or previous_source != "ADSB.lol":
            merged[icao24] = list(state)
    return list(merged.values())


def _make_live_result(states, sources, stale=False, stale_age=None):
    opensky_count = sum(1 for state in states if len(state) <= 17 or state[17] != "ADSB.lol")
    adsb_count = len(states) - opensky_count
    result = {
        "time": int(time.time()),
        "states": states,
        "sources": sources,
        "source_counts": {
            "combined": len(states),
            "opensky": opensky_count,
            "adsb_lol": adsb_count,
        },
    }
    if stale:
        result["stale"] = True
        result["stale_age_seconds"] = stale_age
    return result


def get_flights(lat=None, lon=None):
    sources = {"opensky": "not requested", "adsb_lol": "not requested"}
    opensky_states = []
    adsb_states = []

    try:
        data, status = get_opensky_flights()
        opensky_states = data.get("states") or []
        sources["opensky"] = status
        print(f"[OpenSky] {len(opensky_states)} aircraft.", flush=True)
    except Exception as error:
        sources["opensky"] = "error: " + str(error)
        print("[OpenSky] Live feed unavailable:", str(error), flush=True)

    if lat is not None and lon is not None:
        try:
            print(f"[ADSB.lol] Requesting aircraft near {lat:.2f}, {lon:.2f}...", flush=True)
            aircraft, status = get_adsb_flights(lat, lon)
            adsb_states = normalize_adsb_aircraft(aircraft)
            sources["adsb_lol"] = status
            print(f"[ADSB.lol] {len(adsb_states)} aircraft.", flush=True)
        except Exception as error:
            sources["adsb_lol"] = "error: " + str(error)
            print("[ADSB.lol] Live feed unavailable:", str(error), flush=True)

    states = _merge_states(opensky_states, adsb_states)
    result = _make_live_result(states, sources)

    if states:
        with _cache_lock:
            last_good_live.update({"time": time.time(), "data": result})
        return result

    # Do not turn a temporary provider outage into a hard 502 if recent live data exists.
    with _cache_lock:
        previous = last_good_live["data"]
        previous_time = last_good_live["time"]
    age = time.time() - previous_time
    if previous is not None and age <= LIVE_STALE_CACHE_SECONDS:
        fallback = dict(previous)
        fallback["sources"] = sources
        fallback["stale"] = True
        fallback["stale_age_seconds"] = int(age)
        print(f"[LIVE] Both providers unavailable; serving last-good combined snapshot ({int(age)}s old).", flush=True)
        return fallback

    return result


# ---------------------------------------------------------------------------
# RECORDED FLIGHT TRACKS
# ---------------------------------------------------------------------------

def get_track(icao24):
    now = time.time()
    with _cache_lock:
        cached = _cache_entry(track_cache, icao24, TRACK_CACHE_SECONDS)
        if cached is not None:
            return cached

    url = TRACK_URL + "?" + urlencode({"icao24": icao24, "time": 0})
    data = opensky_request(url)
    if not isinstance(data, dict):
        raise RuntimeError("OpenSky returned an unexpected track response.")
    with _cache_lock:
        track_cache[icao24] = {"time": now, "data": data}
    return data


# ---------------------------------------------------------------------------
# AIRCRAFT REGISTRY / INTELLIGENCE
# ---------------------------------------------------------------------------

def get_aircraft(icao24):
    now = time.time()
    with _cache_lock:
        cached = _cache_entry(aircraft_cache, icao24, AIRCRAFT_CACHE_SECONDS)
        if cached is not None:
            return cached

    try:
        data = _request_json(AIRCRAFT_URL + icao24, timeout=EXTERNAL_TIMEOUT_SECONDS)
        result = {
            "found": True,
            "icao24": data.get("hex"),
            "registration": data.get("registration"),
            "manufacturer": data.get("manufacturer"),
            "aircraft_model": data.get("type"),
            "icao_type": data.get("icao_type_code"),
            "owner": data.get("registered_owner"),
            "operator_code": data.get("operator_flag_code"),
            "images": data.get("images"),
        }
    except HTTPError as error:
        if error.code == 404:
            result = {
                "found": False,
                "icao24": icao24,
                "message": "Aircraft not found in database.",
            }
        else:
            raise RuntimeError(f"Aircraft registry HTTP {error.code}") from error

    with _cache_lock:
        aircraft_cache[icao24] = {"time": now, "data": result}
    return result


# ---------------------------------------------------------------------------
# HISTORICAL AIRPORT ROUTES
# ---------------------------------------------------------------------------

def get_route(icao24, begin, end):
    """Return OpenSky completed-flight records for the previous two full UTC days.

    OpenSky processes this historical endpoint daily. The requested begin/end
    values are validated by the HTTP handler; the provider query intentionally
    uses the previous two completed UTC calendar days, matching the old backend.
    These are historical records, not a guaranteed live destination prediction.
    """
    now = time.time()
    utc_today_start = (int(now) // 86400) * 86400
    query_end = utc_today_start
    query_begin = query_end - (2 * 86400)
    cache_key = (icao24, utc_today_start)

    with _cache_lock:
        cached = _cache_entry(route_cache, cache_key, ROUTE_CACHE_SECONDS)
        if cached is not None:
            return cached

    url = HISTORICAL_FLIGHTS_URL + "?" + urlencode({
        "icao24": icao24,
        "begin": query_begin,
        "end": query_end,
    })

    try:
        records = opensky_request(url)
    except Exception as error:
        if "HTTP 404" in str(error):
            records = []
        else:
            raise

    if not isinstance(records, list):
        records = []

    valid = []
    for flight in records:
        departure = flight.get("estDepartureAirport")
        arrival = flight.get("estArrivalAirport")
        if not departure or not arrival:
            continue
        valid.append({
            "icao24": flight.get("icao24"),
            "callsign": (flight.get("callsign") or "").strip(),
            "firstSeen": flight.get("firstSeen"),
            "lastSeen": flight.get("lastSeen"),
            "departure": departure,
            "arrival": arrival,
            "source": "OpenSky historical flight record",
            "estimated": True,
        })

    valid.sort(key=lambda item: item.get("lastSeen") or 0, reverse=True)
    result = {
        "icao24": icao24,
        "records": valid,
        "begin": query_begin,
        "end": query_end,
        "message": "Historical flights from the previous two complete UTC days.",
    }
    with _cache_lock:
        route_cache[cache_key] = {"time": now, "data": result}
    return result


# ---------------------------------------------------------------------------
# HTTP HANDLER
# ---------------------------------------------------------------------------

class Handler(SimpleHTTPRequestHandler):
    # Serve index.html and other static assets from the same folder as server.py.
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def log_message(self, fmt, *args):
        # Keep Render logs useful without logging sensitive headers or credentials.
        print("[HTTP] " + (fmt % args), flush=True)

    def send_json(self, status, data):
        output = json.dumps(data, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(output)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(output)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            # Browser navigated away or timed out; do not try to send a second response.
            print("[HTTP] Client disconnected before response completed.", flush=True)

    def do_GET(self):
        parsed = urlsplit(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        # SAFE NETWORK DIAGNOSTIC: separately tests DNS, TCP, TLS, and OAuth2.
        # It never returns or logs the access token or client credentials.
        if path == "/api/opensky-diagnostic":
            started = time.monotonic()
            host = "auth.opensky-network.org"
            checks = {}
            try:
                dns_started = time.monotonic()
                addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
                checks["dns"] = {
                    "ok": bool(addresses),
                    "elapsed_seconds": round(time.monotonic() - dns_started, 2),
                    "address_count": len(addresses),
                }
            except Exception as error:
                checks["dns"] = {"ok": False, "error_type": type(error).__name__, "error": str(error)}

            if checks["dns"].get("ok"):
                tcp_started = time.monotonic()
                try:
                    raw_socket = socket.create_connection((host, 443), timeout=8)
                    checks["tcp"] = {"ok": True, "elapsed_seconds": round(time.monotonic() - tcp_started, 2)}
                    tls_started = time.monotonic()
                    try:
                        context = ssl.create_default_context()
                        with context.wrap_socket(raw_socket, server_hostname=host) as tls_socket:
                            checks["tls"] = {
                                "ok": True,
                                "elapsed_seconds": round(time.monotonic() - tls_started, 2),
                                "protocol": tls_socket.version(),
                            }
                    except Exception as error:
                        raw_socket.close()
                        checks["tls"] = {"ok": False, "error_type": type(error).__name__, "error": str(error)}
                except Exception as error:
                    checks["tcp"] = {"ok": False, "error_type": type(error).__name__, "error": str(error)}

            if checks.get("tls", {}).get("ok"):
                oauth_started = time.monotonic()
                try:
                    get_access_token()
                    checks["oauth2"] = {"ok": True, "elapsed_seconds": round(time.monotonic() - oauth_started, 2)}
                except Exception as error:
                    checks["oauth2"] = {
                        "ok": False,
                        "elapsed_seconds": round(time.monotonic() - oauth_started, 2),
                        "error_type": type(error).__name__,
                        "error": str(error),
                    }

            all_ok = all(checks.get(name, {}).get("ok", False) for name in ("dns", "tcp", "tls", "oauth2"))
            self.send_json(200 if all_ok else 502, {
                "ok": all_ok,
                "host": host,
                "checks": checks,
                "elapsed_seconds": round(time.monotonic() - started, 2),
            })
            return

        if path == "/health":
            self.send_json(200, {
                "ok": True,
                "service": "SKYTRACK RADAR",
                "version": "10.0",
                "time": int(time.time()),
            })
            return

        # LIVE AIRCRAFT FROM OPENSKY + REGIONAL ADSB.LOL
        if path == "/api/flights":
            try:
                lat_value = params.get("lat", [None])[0]
                lon_value = params.get("lon", [None])[0]
                if (lat_value is None) != (lon_value is None):
                    raise ValueError("Provide both lat and lon coordinates, or neither.")

                lat = lon = None
                if lat_value is not None:
                    lat = float(lat_value)
                    lon = float(lon_value)
                    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                        raise ValueError("Invalid map coordinates.")

                data = get_flights(lat, lon)
                if not data.get("states"):
                    self.send_json(503, {
                        "error": "Live aircraft feeds are temporarily unavailable and no recent cached snapshot exists.",
                        "sources": data.get("sources", {}),
                    })
                    return
                self.send_json(200, data)
            except (ValueError, TypeError) as error:
                self.send_json(400, {"error": str(error)})
            except Exception as error:
                print("[LIVE] Unexpected error:", repr(error), flush=True)
                self.send_json(502, {
                    "error": "Could not retrieve live aircraft data.",
                    "details": str(error),
                })
            return

        # RECORDED AIRCRAFT TRACK
        if path == "/api/track":
            icao24 = params.get("icao24", [""])[0].strip().lower()
            if not _valid_icao(icao24):
                self.send_json(400, {"error": "Invalid ICAO24 aircraft identifier"})
                return
            try:
                data = get_track(icao24)
                if not data or not data.get("path"):
                    self.send_json(404, {
                        "error": "No flight track currently available",
                        "icao24": icao24,
                        "path": [],
                    })
                else:
                    self.send_json(200, data)
            except Exception as error:
                print("[TRACK] OpenSky error:", str(error), flush=True)
                self.send_json(502, {
                    "error": "Could not retrieve aircraft track",
                    "details": str(error),
                })
            return

        # AIRCRAFT REGISTRY / INTELLIGENCE
        if path.startswith("/api/aircraft/"):
            icao24 = path.rsplit("/", 1)[-1].strip().lower()
            if not _valid_icao(icao24):
                self.send_json(400, {"error": "Invalid ICAO24 aircraft identifier"})
                return
            try:
                self.send_json(200, get_aircraft(icao24))
            except Exception as error:
                print("[AIRCRAFT] Registry error:", str(error), flush=True)
                self.send_json(502, {
                    "error": "Aircraft information unavailable",
                    "details": str(error),
                })
            return

        # HISTORICAL AIRPORT ROUTE
        if path == "/api/route":
            icao24 = params.get("icao24", [""])[0].strip().lower()
            if not _valid_icao(icao24):
                self.send_json(400, {"error": "Invalid ICAO24 aircraft identifier"})
                return
            try:
                end = int(params.get("end", [str(int(time.time()))])[0])
                begin = int(params.get("begin", [str(end - 47 * 3600)])[0])
                if begin >= end:
                    raise ValueError("Begin must be before end.")
                if end - begin > 172800:
                    raise ValueError("Maximum range is 48 hours.")
                if end > int(time.time()) + 60:
                    raise ValueError("End time cannot be in the future.")
                self.send_json(200, get_route(icao24, begin, end))
            except ValueError as error:
                self.send_json(400, {"error": str(error)})
            except Exception as error:
                print("[ROUTE] OpenSky error:", repr(error), flush=True)
                self.send_json(502, {
                    "error": "Could not retrieve historical route",
                    "details": str(error),
                })
            return

        # Everything else (/, index.html, CSS, JS, images, etc.) is static.
        super().do_GET()

    def do_HEAD(self):
        # Keep standard static HEAD support; API callers in this project use GET.
        super().do_HEAD()


# ---------------------------------------------------------------------------
# STARTUP
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 54, flush=True)
    print("              SKYTRACK RADAR 10.0", flush=True)
    print("=" * 54, flush=True)
    print("Primary live source : OpenSky", flush=True)
    print("Regional live source: ADSB.lol", flush=True)
    print("Recorded tracks     : /api/track", flush=True)
    print("Aircraft registry   : /api/aircraft/<icao24>", flush=True)
    print("Historical routes   : /api/route", flush=True)
    print("Health check        : /health", flush=True)
    print(f"Listening on        : {HOST}:{PORT}", flush=True)
    print("=" * 54, flush=True)

    server = ThreadingHTTPServer((HOST, PORT), Handler)
    server.daemon_threads = True
    server.allow_reuse_address = True
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        print("[SERVER] Shutdown requested.", flush=True)
    finally:
        server.server_close()
        print("[SERVER] Stopped.", flush=True)
