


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
LIVE_STALE_CACHE_SECONDS = 900
TRACK_CACHE_SECONDS = 60
AIRCRAFT_CACHE_SECONDS = 86400
ROUTE_CACHE_SECONDS = 3600

access_token = None
token_expiry = 0
