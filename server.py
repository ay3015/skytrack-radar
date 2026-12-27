

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode, urlsplit, parse_qs
from urllib.error import HTTPError
import json
import time
import re

import os
PORT = int(os.environ.get("PORT", 8000))
CREDENTIALS_FILE = Path(__file__).with_name("credentials.json")

TOKEN_URL = (
    "https://auth.opensky-network.org/auth/realms/"
    "opensky-network/protocol/openid-connect/token"
)

FLIGHTS_URL = "https://opensky-network.org/api/states/all"
TRACK_URL = "https://opensky-network.org/api/tracks/all"
HISTORICAL_FLIGHTS_URL = "https://opensky-network.org/api/flights/aircraft"
ADSB_URL = "https://api.adsb.lol/v2/point"

CACHE_SECONDS = 60
ADSB_CACHE_SECONDS = 300
TRACK_CACHE_SECONDS = 60
AIRCRAFT_CACHE_SECONDS = 86400
ROUTE_CACHE_SECONDS = 3600

access_token = None
token_expiry = 0

cached_data = None
cache_time = 0

adsb_cache = {}
adsb_cooldown_until = {}
track_cache = {}
aircraft_cache = {}
route_cache = {}


# ----------------------------------
# OPENSKY AUTHENTICATION
#

def get_access_token():
    global access_token, token_expiry

    if access_token and time.time() < token_expiry:
        return access_token

    client_id = os.environ.get("OPENSKY_CLIENT_ID")
    client_secret = os.environ.get("OPENSKY_CLIENT_SECRET")

    if not client_id or not client_secret:
        if not CREDENTIALS_FILE.exists():
            raise Exception("OpenSky credentials are missing.")

        with open(CREDENTIALS_FILE, "r", encoding="utf-8") as file:
            credentials = json.load(file)

        client_id = credentials["clientId"]
        client_secret = credentials["clientSecret"]

    body = urlencode({
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret
    }).encode("utf-8")

    request = Request(
        TOKEN_URL,
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST"
    )

    with urlopen(request, timeout=20) as response:
        result = json.loads(response.read().decode("utf-8"))

    access_token = result["access_token"]
    token_expiry = time.time() + result.get("expires_in", 1800) - 60

    print("OpenSky authentication successful!")
    return access_token
def opensky_request(url):
    global access_token

    token = get_access_token()

    request = Request(
        url,
        headers={
            "Authorization": "Bearer " + token,
            "User-Agent": "SKYTRACK-RADAR/9.5"
        }
    )

    try:
        with urlopen(request, timeout=40) as response:
            return json.loads(response.read().decode("utf-8"))

    except HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")

        if error.code == 401:
            access_token = None
            token = get_access_token()

            retry = Request(
                url,
                headers={
                    "Authorization": "Bearer " + token,
                    "User-Agent": "SKYTRACK-RADAR/9.5"
                }
            )

            try:
                with urlopen(retry, timeout=40) as response:
                    return json.loads(response.read().decode("utf-8"))

            except HTTPError as retry_error:
                retry_body = retry_error.read().decode(
                    "utf-8", errors="replace"
                )

                raise Exception(
                    f"OpenSky HTTP {retry_error.code}: {retry_body}"
                )

        raise Exception(f"OpenSky HTTP {error.code}: {body}")


# ----------------------------------
# ADSB.LOL LIVE SOURCE
# ----------------------------------

def get_adsb_flights(lat, lon):
    lat = round(float(lat), 2)
    lon = round(float(lon), 2)

    key = (lat, lon)
    now = time.time()

    cached = adsb_cache.get(key)

    if cached and now - cached["time"] < ADSB_CACHE_SECONDS:
        return cached["data"]

    cooldown = adsb_cooldown_until.get(key, 0)
    if now < cooldown:
        if cached:
            return cached["data"]
        raise Exception("ADSB.lol temporarily rate limited. Cooling down.")

    url = f"{ADSB_URL}/{lat}/{lon}/250"

    request = Request(
        url,
        headers={
            "User-Agent": "SKYTRACK-RADAR/9.9"
        }
    )

    try:
        with urlopen(request, timeout=25) as response:
            data = json.loads(response.read().decode("utf-8"))

        aircraft = data.get("ac") or []

        adsb_cache[key] = {
            "time": now,
            "data": aircraft
        }

        adsb_cooldown_until.pop(key, None)

        return aircraft

    except HTTPError as error:
        if error.code == 429:
            adsb_cooldown_until[key] = time.time() + 300
        raise

    except Exception:
        raise
    


def normalize_adsb_aircraft(aircraft):
    states = []
    now = int(time.time())

    for a in aircraft:
        hex_code = (a.get("hex") or "").strip().lower()

        lat = a.get("lat")
        lon = a.get("lon")

        if not re.fullmatch(r"[0-9a-f]{6}", hex_code):
            continue

        if lat is None or lon is None:
            continue

        try:
            lat = float(lat)
            lon = float(lon)
        except (ValueError, TypeError):
            continue

        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            continue

        altitude = a.get("alt_baro")

        try:
            altitude = float(altitude) * 0.3048
        except (ValueError, TypeError):
            altitude = None

        speed = a.get("gs")

        try:
            speed = float(speed) * 0.514444
        except (ValueError, TypeError):
            speed = None

        heading = a.get("track")

        try:
            heading = float(heading)
        except (ValueError, TypeError):
            heading = None

        vertical_rate = a.get("baro_rate")

        try:
            vertical_rate = float(vertical_rate) * 0.00508
        except (ValueError, TypeError):
            vertical_rate = None

        callsign = (a.get("flight") or "").strip()
        on_ground = a.get("alt_baro") == "ground"

        state = [
            hex_code,
            callsign,
            "Unknown (ADSB.lol)",
            now,
            now,
            lon,
            lat,
            altitude,
            on_ground,
            speed,
            heading,
            vertical_rate,
            None,
            None,
            a.get("squawk"),
            False,
            0,
            "ADSB.lol"
        ]

        states.append(state)

    return states


# ----------------------------------
# MERGE LIVE SOURCES
# ----------------------------------

def get_flights(lat=None, lon=None):
    global cached_data, cache_time

    states = []

    source_status = {
        "opensky": "not requested",
        "adsb_lol": "not requested"
    }

    # OpenSky global feed
    try:
        if cached_data and time.time() - cache_time < CACHE_SECONDS:
            opensky_data = cached_data
        else:
            print("Requesting global OpenSky aircraft...")
            opensky_data = opensky_request(FLIGHTS_URL)
            cached_data = opensky_data
            cache_time = time.time()

        states.extend(opensky_data.get("states") or [])
        source_status["opensky"] = "online"

        print(
            "OpenSky aircraft:",
            len(opensky_data.get("states") or [])
        )

    except Exception as error:
        source_status["opensky"] = "error: " + str(error)
        print("OpenSky live error:", str(error))

    # ADSB.lol regional feed
    if lat is not None and lon is not None:
        try:
            print(
                f"Requesting ADSB.lol aircraft around "
                f"{lat}, {lon}..."
            )

            adsb_aircraft = get_adsb_flights(lat, lon)
            adsb_states = normalize_adsb_aircraft(adsb_aircraft)

            states.extend(adsb_states)
            source_status["adsb_lol"] = "online"

            print("ADSB.lol aircraft:", len(adsb_states))

        except Exception as error:
            source_status["adsb_lol"] = "error: " + str(error)
            print("ADSB.lol live error:", str(error))

    # Merge by ICAO24. Prefer ADSB.lol when duplicated.
    merged = {}

    for state in states:
        if not state or len(state) < 7:
            continue

        hex_code = str(state[0]).strip().lower()

        if not hex_code:
            continue

        previous = merged.get(hex_code)

        if previous is None:
            merged[hex_code] = state
            continue

        current_source = (
            state[17] if len(state) > 17 else "OpenSky"
        )

        if current_source == "ADSB.lol":
            merged[hex_code] = state

    result_states = list(merged.values())

    return {
        "time": int(time.time()),
        "states": result_states,
        "sources": source_status,
        "source_counts": {
            "combined": len(result_states),
            "opensky": sum(
                1 for s in result_states
                if len(s) <= 17 or s[17] != "ADSB.lol"
            ),
            "adsb_lol": sum(
                1 for s in result_states
                if len(s) > 17 and s[17] == "ADSB.lol"
            )
        }
    }


# ----------------------------------
# RECORDED TRACKS
# ----------------------------------

def get_track(icao24):
    now = time.time()
    cached = track_cache.get(icao24)

    if cached and now - cached["time"] < TRACK_CACHE_SECONDS:
        return cached["data"]

    url = TRACK_URL + "?" + urlencode({
        "icao24": icao24,
        "time": 0
    })

    data = opensky_request(url)

    track_cache[icao24] = {
        "time": now,
        "data": data
    }

    return data


# ----------------------------------
# AIRCRAFT REGISTRY
# ----------------------------------

def get_aircraft(icao24):
    now = time.time()
    cached = aircraft_cache.get(icao24)

    if cached and now - cached["time"] < AIRCRAFT_CACHE_SECONDS:
        return cached["data"]

    url = "https://hexdb.io/api/v2/aircraft/" + icao24

    request = Request(
        url,
        headers={"User-Agent": "SKYTRACK-RADAR/9.5"}
    )

    try:
        with urlopen(request, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))

        result = {
            "found": True,
            "icao24": data.get("hex"),
            "registration": data.get("registration"),
            "manufacturer": data.get("manufacturer"),
            "aircraft_model": data.get("type"),
            "icao_type": data.get("icao_type_code"),
            "owner": data.get("registered_owner"),
            "operator_code": data.get("operator_flag_code"),
            "images": data.get("images")
        }

    except HTTPError as error:
        if error.code == 404:
            result = {
                "found": False,
                "icao24": icao24,
                "message": "Aircraft not found in database."
            }
        else:
            raise

    aircraft_cache[icao24] = {
        "time": now,
        "data": result
    }

    return result


# ----------------------------------
# HISTORICAL AIRPORT ROUTES
# ----------------------------------

def get_route(icao24, begin, end):
    now = time.time()

    # OpenSky historical flight records are processed daily.
    # Query the previous two COMPLETE UTC calendar days.
    # This prevents a query from spilling into a third day.
    utc_today_start = (int(now) // 86400) * 86400

    query_end = utc_today_start
    query_begin = query_end - (2 * 86400)

    # Cache this aircraft's result for one hour.
    cache_key = (icao24, utc_today_start)

    cached = route_cache.get(cache_key)

    if cached and now - cached["time"] < ROUTE_CACHE_SECONDS:
        return cached["data"]

    url = HISTORICAL_FLIGHTS_URL + "?" + urlencode({
        "icao24": icao24,
        "begin": query_begin,
        "end": query_end
    })

    try:
        records = opensky_request(url)

    except Exception as error:
        # No completed flights found is not a server failure.
        if "OpenSky HTTP 404" in str(error):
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
            "estimated": True
        })

    valid.sort(
        key=lambda item: item.get("lastSeen") or 0,
        reverse=True
    )

    result = {
        "icao24": icao24,
        "records": valid,
        "begin": query_begin,
        "end": query_end,
        "message": "Historical flights from the previous two complete UTC days."
    }

    route_cache[cache_key] = {
        "time": now,
        "data": result
    }

    return result


# ----------------------------------
# HTTP HANDLER
# ----------------------------------

class Handler(SimpleHTTPRequestHandler):

    def send_json(self, status, data):
        output = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(output)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        self.wfile.write(output)

    def do_GET(self):
        parsed = urlsplit(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        # LIVE AIRCRAFT FROM BOTH SOURCES
        if path == "/api/flights":
            try:
                lat = params.get("lat", [None])[0]
                lon = params.get("lon", [None])[0]

                if lat is not None and lon is not None:
                    lat = float(lat)
                    lon = float(lon)

                    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                        raise ValueError("Invalid map coordinates.")

                data = get_flights(lat, lon)

                if not data["states"]:
                    self.send_json(502, {
                        "error": "Both live aircraft sources failed.",
                        "sources": data["sources"]
                    })
                    return

                self.send_json(200, data)

            except Exception as error:
                print("Live aircraft error:", str(error))
                self.send_json(502, {
                    "error": "Could not retrieve live aircraft data.",
                    "details": str(error)
                })

            return

        # RECORDED TRACK
        if path == "/api/track":
            icao24 = params.get("icao24", [""])[0].strip().lower()

            if not re.fullmatch(r"[0-9a-f]{6}", icao24):
                self.send_json(400, {
                    "error": "Invalid ICAO24 aircraft identifier"
                })
                return

            try:
                data = get_track(icao24)

                if not data or not data.get("path"):
                    self.send_json(404, {
                        "error": "No flight track currently available",
                        "icao24": icao24,
                        "path": []
                    })
                    return

                self.send_json(200, data)

            except Exception as error:
                print("OpenSky track error:", str(error))
                self.send_json(502, {
                    "error": "Could not retrieve aircraft track",
                    "details": str(error)
                })

            return

        # AIRCRAFT REGISTRY
        if path.startswith("/api/aircraft/"):
            icao24 = path.rsplit("/", 1)[-1].strip().lower()

            if not re.fullmatch(r"[0-9a-f]{6}", icao24):
                self.send_json(400, {
                    "error": "Invalid ICAO24 aircraft identifier"
                })
                return

            try:
                self.send_json(200, get_aircraft(icao24))

            except Exception as error:
                print("Aircraft lookup error:", str(error))
                self.send_json(502, {
                    "error": "Aircraft information unavailable",
                    "details": str(error)
                })

            return

        # HISTORICAL AIRPORT ROUTE
        if path == "/api/route":
            icao24 = params.get("icao24", [""])[0].strip().lower()

            if not re.fullmatch(r"[0-9a-f]{6}", icao24):
                self.send_json(400, {
                    "error": "Invalid ICAO24 aircraft identifier"
                })
                return

            try:
                end = int(params.get(
                    "end", [str(int(time.time()))]
                )[0])

                begin = int(params.get(
                    "begin", [str(end - 47 * 3600)]
                )[0])

                if begin >= end:
                    raise ValueError("Begin must be before end.")

                if end - begin > 172800:
                    raise ValueError("Maximum range is 48 hours.")

                if end > int(time.time()) + 60:
                    raise ValueError("End time cannot be in the future.")

                data = get_route(icao24, begin, end)
                self.send_json(200, data)

            except ValueError as error:
                self.send_json(400, {"error": str(error)})

            except Exception as error:
                print("OpenSky route error:", repr(error))
                self.send_json(502, {
                    "error": "Could not retrieve historical route",
                    "details": str(error)
                })

            return

        super().do_GET()


# ----------------------------------
# START SERVER
# ----------------------------------

print("----------------------------------")
print("       SKYTRACK RADAR 9.5")
print("----------------------------------")
print("Primary live source: OpenSky")
print("Secondary live source: ADSB.lol")
print("Live aircraft: /api/flights")
print("Flight tracks: /api/track")
print("Aircraft registry: /api/aircraft")
print("Historical routes: /api/route")
print("Server: http://127.0.0.1:8000")
print("Keep this window open.")
print("Press CTRL+C to stop.")
print("----------------------------------")

server = ThreadingHTTPServer(
    ("0.0.0.0", PORT),
    Handler
)

server.serve_forever()

