
<!DOCTYPE html>
<html lang="en">
<head>
<link href="https://fonts.googleapis.com/css2?family=Bungee+Inline&family=Black+Ops+One&family=Share+Tech+Mono&display=swap" rel="stylesheet">
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>SKYTRACK RADAR 9.9</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css">
<link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css">
<style>
*{box-sizing:border-box}
body{margin:0;background:#080d12;color:#d9e7eb;font-family:'Share Tech Mono',monospace}
header{height:58px;background:#101820;border-bottom:1px solid #25434a;display:flex;align-items:center;justify-content:space-between;padding:0 18px}
.logo{font-family:'Bungee Inline',sans-serif;font-size:22px;letter-spacing:2px;color:#6be7eb}
.version{font-size:12px;color:#9bb4bb}
.status{font-size:12px;color:#6be7eb}
main{display:flex;height:calc(100vh - 58px)}
#map{flex:1;min-width:0;background:#111}
#map .leaflet-tile{filter:invert(100%) hue-rotate(180deg) brightness(.72) saturate(.65)}
aside{width:360px;max-width:42vw;overflow-y:auto;background:#0d151c;border-left:1px solid #25434a;padding:14px}
h2,h3{font-family:'Black Ops One',sans-serif;color:#70e7ed;letter-spacing:1px}
h2{font-size:15px;margin:8px 0}
h3{font-size:13px;margin:8px 0}
.small{font-size:11px;color:#91a8af;line-height:1.5}
.stat{display:flex;justify-content:space-between;gap:8px;padding:6px 0;border-bottom:1px solid #1d3038;font-size:11px}
.stat span:last-child{text-align:right;color:#d8e8e9}
button,select,input{background:#14232c;color:#8feaf0;border:1px solid #37606a;padding:8px;font:inherit;font-size:11px;cursor:pointer}
button:hover{background:#1d3a44}
input{width:100%;margin:7px 0}
button{margin:4px 3px 4px 0}
.flight-card{background:#111f28;border:1px solid #25434a;padding:9px;margin:6px 0;cursor:pointer;font-size:11px;line-height:1.6}
.flight-card:hover{border-color:#6be7eb;background:#172b35}
.tag{display:inline-block;padding:2px 5px;margin:3px 3px 0 0;border:1px solid #42616a;color:#a9c6ce;font-size:9px}
.source-opensky{color:#75e7a6;border-color:#397a59}
.source-adsb{color:#e7c879;border-color:#806b3b}
#intelligence{display:none;position:relative;border:1px solid #31515b;padding:10px;margin-top:10px}
.close{position:absolute;right:4px;top:4px}
#photoArea{min-height:90px;text-align:center;background:#081117;margin:8px 0}
.aircraft-photo{width:100%;max-height:190px;object-fit:contain}
.photo-empty,.model-fallback{padding:25px 8px;color:#8ba5ad;font-size:11px}
.plane-symbol{font-size:40px;color:#6be7eb}
.model-name{margin-top:8px}
.photo-caption{font-size:10px;color:#8da8ae;padding:5px}
.viewer-panel,.registry-panel,.scan-panel{border:1px solid #284750;padding:9px;margin:10px 0;background:#0a131a}
#aircraft3D{height:220px;width:100%;background:#080e12}
.viewer-label{font-size:10px;color:#6be7eb;margin-top:6px}
.viewer-controls{display:flex;gap:5px}
.viewer-controls button{flex:1}
.registry-status{font-size:10px;color:#78dce4;margin:7px 0}
.progress{height:5px;background:#1a3039;margin:8px 0}
#progressBar{height:100%;width:0;background:#62e4e9}
.airport{width:20px;height:20px;border-radius:50%;background:#e4c36f;color:#17202a;text-align:center;line-height:20px;font-weight:bold;box-shadow:0 0 12px #e4c36f}
.airport-sweep{height:180px;width:180px;border:1px solid #54d9d5;border-radius:50%;background:radial-gradient(circle,rgba(35,210,190,.12),rgba(20,150,150,.04) 60%,transparent 70%);position:relative;overflow:hidden;box-shadow:0 0 18px #218c8b55}
.airport-sweep:before{content:"";position:absolute;inset:0;border-radius:50%;background:conic-gradient(from 0deg,transparent 0deg,rgba(68,245,220,.35) 35deg,transparent 75deg);animation:sweep 3s linear infinite}
.airport-sweep:after{content:"";position:absolute;left:50%;top:50%;width:5px;height:5px;border-radius:50%;background:#8affed;transform:translate(-50%,-50%);box-shadow:0 0 10px #8affed}
@keyframes sweep{to{transform:rotate(360deg)}}
.airport-sweep-label{position:absolute;z-index:2;top:8px;left:0;right:0;text-align:center;font-size:10px;color:#9af9ed}
.scan-controls{display:flex;gap:5px;margin:7px 0}
.scan-controls select{flex:1}
.scan-list{max-height:220px;overflow:auto}
.cluster-small,.cluster-medium,.cluster-large{background:#16434b;border:1px solid #6be7eb;border-radius:50%;color:#bfffff;text-align:center;font-weight:bold;display:flex;align-items:center;justify-content:center}
.cluster-medium{background:#1a5961}
.cluster-large{background:#713f34;border-color:#e8a77b}
.aircraft-icon{width:40px;height:40px;transform-origin:center}
.leaflet-popup-content-wrapper,.leaflet-popup-tip{background:#101c24;color:#d8e7e9;border:1px solid #37606a}
.leaflet-popup-content{font-size:11px;line-height:1.6}
@media(max-width:760px){main{flex-direction:column}#map{height:55vh;flex:none}aside{width:100%;max-width:none;height:45vh;border-left:0;border-top:1px solid #25434a}}
</style>
</head>
<body>
<header>
 <div class="logo">SKYTRACK RADAR</div>
 <div class="version">RADAR SYSTEM 9.9</div>
 <div class="status" id="status">● CONNECTING</div>
</header>
<main>
 <div id="map"></div>
 <aside>
  <h2>FLIGHT RADAR</h2>
  <div class="stat"><span>LIVE AIRCRAFT</span><span id="aircraftCount">0</span></div>
  <div class="stat"><span>VISIBLE</span><span id="visibleCount">0</span></div>
  <div class="stat"><span>SELECTED</span><span id="selectedCode">NONE</span></div>
  <input id="search" placeholder="Search callsign, ICAO, airline...">
  <h3>LIVE DATA SOURCES</h3>
  <div class="source-panel">
   <div class="stat"><span>OPENSKY</span><span id="openskyCount">WAITING</span></div>
   <div class="stat"><span>ADSB.LOL</span><span id="adsbCount">WAITING</span></div>
   <div class="stat"><span>COMBINED FEED</span><span id="combinedCount">0</span></div>
   <div class="small" id="sourceStatus">Waiting for server response...</div>
  </div>
  <div class="scan-panel">
   <h3>AIRPORT SURVEILLANCE</h3>
   <div class="stat"><span>SELECTED AIRPORT</span><span id="scanAirport">NONE</span></div>
   <div class="stat"><span>SCAN RANGE</span><span id="scanRangeLabel">100 KM</span></div>
   <div class="stat"><span>DETECTED AIRCRAFT</span><span id="scanCount">0</span></div>
   <div class="scan-controls">
    <select id="scanRange" aria-label="Airport radar scan range">
     <option value="50000">50 KM RANGE</option>
     <option value="100000" selected>100 KM RANGE</option>
     <option value="200000">200 KM RANGE</option>
    </select>
    <button onclick="stopAirportScan()">STOP SCAN</button>
   </div>
   <div class="small" id="scanStatus">TAP A GOLD AIRPORT MARKER TO START SCANNING.</div>
   <div class="scan-list" id="scanList"></div>
  </div>
  <button onclick="refreshFlights()">REFRESH LIVE DATA</button>
  <button onclick="toggleRoutes()">TOGGLE ROUTES</button>
  <button onclick="map.setView([25,10],2)">WORLD VIEW</button>
  <h2 style="margin-top:22px">FLIGHT INTELLIGENCE</h2>
  <div id="intelligence">
   <button class="close" onclick="closeInfo()">X</button>
   <h3 id="flightTitle">FLIGHT DETAILS</h3>
   <div id="photoArea"><div class="photo-empty">SELECT AN AIRCRAFT TO SEARCH FOR ITS PHOTO</div></div>
   <div class="viewer-panel">
    <h3>INTERACTIVE 3D AIRCRAFT</h3>
    <div id="aircraft3D"></div>
    <div class="viewer-controls">
     <button onclick="reset3DView()">RESET VIEW</button>
     <button onclick="toggle3DAutoRotate()">AUTO ROTATE</button>
    </div>
    <div class="viewer-label" id="viewerLabel">SELECT AN AIRCRAFT TO LOAD 3D MODEL</div>
    <div class="small">DRAG TO ROTATE · SCROLL TO ZOOM</div>
   </div>
   <div id="flightDetails"></div>
   <div class="registry-panel">
    <h3>AIRCRAFT REGISTRY INTELLIGENCE</h3>
    <div id="registryStatus" class="registry-status">SELECT A LIVE AIRCRAFT TO LOOK UP ITS REGISTRY.</div>
    <div id="registryDetails"></div>
   </div>
   <h3 style="margin-top:14px">AIRPORT ROUTE INTELLIGENCE</h3>
   <div id="routeDetails" class="small">SELECT A LIVE AIRCRAFT TO CHECK FOR A HISTORICAL AIRPORT RECORD.</div>
   <div class="progress"><div id="progressBar"></div></div>
   <div class="small" id="progressText"></div>
   <button onclick="clearTrail()">CLEAR TRAIL</button>
  </div>
  <h2 style="margin-top:22px">DEMO FLIGHTS</h2>
  <div id="demoList"></div>
  <h2 style="margin-top:22px">LIVE AIRCRAFT</h2>
  <div id="liveList"></div>
  <p class="small">Live aircraft: combined OpenSky and ADSB.lol feeds. OpenSky recorded tracks and historical airport records are available when supported. Aircraft photos: Planespotters when available. 3D aircraft models are shown only for exact supported ICAO types. Demo flights are simulated. Airport radar displays live feed aircraft within the selected radius.</p>
 </aside>
</main>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js"></script>
<script src="https://unpkg.com/three@0.128.0/build/three.min.js"></script>
<script src="https://unpkg.com/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script src="https://unpkg.com/three@0.128.0/examples/js/loaders/GLTFLoader.js"></script>
<script>
const map=L.map('map',{preferCanvas:true}).setView([25,10],2);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'&copy; OpenStreetMap contributors',maxZoom:18}).addTo(map);
const routeLayer=L.layerGroup().addTo(map);
const demoLayer=L.layerGroup().addTo(map);
const trailLayer=L.layerGroup().addTo(map);
const flightPathLayer=L.layerGroup().addTo(map);
const airportScanLayer=L.layerGroup().addTo(map);
let activeAirportScan=null;
const liveLayer=L.markerClusterGroup({maxClusterRadius:55,disableClusteringAtZoom:7,showCoverageOnHover:false,iconCreateFunction:c=>{const n=c.getChildCount();const cls=n>=100?'cluster-large':n>=20?'cluster-medium':'cluster-small';const size=n>=100?52:n>=20?44:38;return L.divIcon({html:`<div>${n}</div>`,className:cls,iconSize:[size,size]});}}).addTo(map);
let liveStates=[];
let liveMarkers=new Map();
let selectedFlight=null;
let selectedTrail=[];
let routesVisible=true;
let photoRequestId=0,trackRequestId=0,routeRequestId=0,registryRequestId=0;
let lastSourceCounts={opensky:0,adsb_lol:0};
let refreshInProgress=false;
const MAX_TRAIL=100;

/* AIRLINE DATABASE */
const airlineDatabase={
 AIC:{name:'Air India',country:'India',iata:'AI'},IGO:{name:'IndiGo',country:'India',iata:'6E'},SEJ:{name:'SpiceJet',country:'India',iata:'SG'},AIX:{name:'Air India Express',country:'India',iata:'IX'},VTI:{name:'Vistara',country:'India',iata:'UK'},GOW:{name:'Go First',country:'India',iata:'G8'},AKJ:{name:'Akasa Air',country:'India',iata:'QP'},
 UAE:{name:'Emirates',country:'United Arab Emirates',iata:'EK'},ETD:{name:'Etihad Airways',country:'United Arab Emirates',iata:'EY'},FDB:{name:'flydubai',country:'United Arab Emirates',iata:'FZ'},ABY:{name:'Air Arabia',country:'United Arab Emirates',iata:'G9'},QTR:{name:'Qatar Airways',country:'Qatar',iata:'QR'},OMA:{name:'Oman Air',country:'Oman',iata:'WY'},OMS:{name:'SalamAir',country:'Oman',iata:'OV'},SVA:{name:'Saudia',country:'Saudi Arabia',iata:'SV'},FAD:{name:'flyadeal',country:'Saudi Arabia',iata:'F3'},KAC:{name:'Kuwait Airways',country:'Kuwait',iata:'KU'},JZR:{name:'Jazeera Airways',country:'Kuwait',iata:'J9'},GFA:{name:'Gulf Air',country:'Bahrain',iata:'GF'},MEA:{name:'Middle East Airlines',country:'Lebanon',iata:'ME'},RJA:{name:'Royal Jordanian',country:'Jordan',iata:'RJ'},ELY:{name:'El Al',country:'Israel',iata:'LY'},THY:{name:'Turkish Airlines',country:'Turkey',iata:'TK'},PGT:{name:'Pegasus Airlines',country:'Turkey',iata:'PC'},SXS:{name:'SunExpress',country:'Turkey',iata:'XQ'},
 BAW:{name:'British Airways',country:'United Kingdom',iata:'BA'},VIR:{name:'Virgin Atlantic',country:'United Kingdom',iata:'VS'},EZY:{name:'easyJet',country:'United Kingdom',iata:'U2'},RYR:{name:'Ryanair',country:'Ireland',iata:'FR'},WZZ:{name:'Wizz Air',country:'Hungary',iata:'W6'},DLH:{name:'Lufthansa',country:'Germany',iata:'LH'},CFG:{name:'Condor',country:'Germany',iata:'DE'},EWG:{name:'Eurowings',country:'Germany',iata:'EW'},AFR:{name:'Air France',country:'France',iata:'AF'},KLM:{name:'KLM',country:'Netherlands',iata:'KL'},SAS:{name:'Scandinavian Airlines',country:'Sweden/Denmark/Norway',iata:'SK'},FIN:{name:'Finnair',country:'Finland',iata:'AY'},AUA:{name:'Austrian Airlines',country:'Austria',iata:'OS'},SWR:{name:'Swiss International Air Lines',country:'Switzerland',iata:'LX'},IBE:{name:'Iberia',country:'Spain',iata:'IB'},VLG:{name:'Vueling',country:'Spain',iata:'VY'},TAP:{name:'TAP Air Portugal',country:'Portugal',iata:'TP'},AZA:{name:'ITA Airways',country:'Italy',iata:'AZ'},LOT:{name:'LOT Polish Airlines',country:'Poland',iata:'LO'},AEE:{name:'Aegean Airlines',country:'Greece',iata:'A3'},TAR:{name:'TAROM',country:'Romania',iata:'RO'},CSA:{name:'Czech Airlines',country:'Czechia',iata:'OK'},BEL:{name:'Brussels Airlines',country:'Belgium',iata:'SN'},
 ETH:{name:'Ethiopian Airlines',country:'Ethiopia',iata:'ET'},KQA:{name:'Kenya Airways',country:'Kenya',iata:'KQ'},SAA:{name:'South African Airways',country:'South Africa',iata:'SA'},RWD:{name:'RwandAir',country:'Rwanda',iata:'WB'},RAM:{name:'Royal Air Maroc',country:'Morocco',iata:'AT'},MSR:{name:'EgyptAir',country:'Egypt',iata:'MS'},NIA:{name:'Nile Air',country:'Egypt',iata:'NP'},
 SIA:{name:'Singapore Airlines',country:'Singapore',iata:'SQ'},SCO:{name:'Scoot',country:'Singapore',iata:'TR'},MAS:{name:'Malaysia Airlines',country:'Malaysia',iata:'MH'},AXM:{name:'AirAsia',country:'Malaysia',iata:'AK'},MXD:{name:'Batik Air Malaysia',country:'Malaysia',iata:'OD'},XAX:{name:'AirAsia X',country:'Malaysia',iata:'D7'},GIA:{name:'Garuda Indonesia',country:'Indonesia',iata:'GA'},BTK:{name:'Batik Air Indonesia',country:'Indonesia',iata:'ID'},THA:{name:'Thai Airways',country:'Thailand',iata:'TG'},AIQ:{name:'Thai AirAsia',country:'Thailand',iata:'FD'},VJC:{name:'VietJet Air',country:'Vietnam',iata:'VJ'},HVN:{name:'Vietnam Airlines',country:'Vietnam',iata:'VN'},PAL:{name:'Philippine Airlines',country:'Philippines',iata:'PR'},CEB:{name:'Cebu Pacific',country:'Philippines',iata:'5J'},CPA:{name:'Cathay Pacific',country:'Hong Kong',iata:'CX'},HKE:{name:'Hong Kong Express',country:'Hong Kong',iata:'UO'},CCA:{name:'Air China',country:'China',iata:'CA'},CSN:{name:'China Southern Airlines',country:'China',iata:'CZ'},CES:{name:'China Eastern Airlines',country:'China',iata:'MU'},CHH:{name:'Hainan Airlines',country:'China',iata:'HU'},CUA:{name:'China United Airlines',country:'China',iata:'KN'},
 JAL:{name:'Japan Airlines',country:'Japan',iata:'JL'},ANA:{name:'All Nippon Airways',country:'Japan',iata:'NH'},ADO:{name:'Air Do',country:'Japan',iata:'HD'},QFA:{name:'Qantas',country:'Australia',iata:'QF'},VOZ:{name:'Virgin Australia',country:'Australia',iata:'VA'},ANZ:{name:'Air New Zealand',country:'New Zealand',iata:'NZ'},
 UAL:{name:'United Airlines',country:'United States',iata:'UA'},DAL:{name:'Delta Air Lines',country:'United States',iata:'DL'},AAL:{name:'American Airlines',country:'United States',iata:'AA'},SWA:{name:'Southwest Airlines',country:'United States',iata:'WN'},JBU:{name:'JetBlue',country:'United States',iata:'B6'},ASA:{name:'Alaska Airlines',country:'United States',iata:'AS'},NKS:{name:'Spirit Airlines',country:'United States',iata:'NK'},FFT:{name:'Frontier Airlines',country:'United States',iata:'F9'},FDX:{name:'FedEx Express',country:'United States',iata:'FX'},UPS:{name:'UPS Airlines',country:'United States',iata:'5X'},ACA:{name:'Air Canada',country:'Canada',iata:'AC'},WJA:{name:'WestJet',country:'Canada',iata:'WS'},AMX:{name:'Aeromexico',country:'Mexico',iata:'AM'},CMP:{name:'Copa Airlines',country:'Panama',iata:'CM'},AVA:{name:'Avianca',country:'Colombia',iata:'AV'},LAN:{name:'LATAM Airlines',country:'Chile',iata:'LA'},AZU:{name:'Azul Brazilian Airlines',country:'Brazil',iata:'AD'},GLO:{name:'GOL Airlines',country:'Brazil',iata:'G3'},CUB:{name:'Cubana de Aviación',country:'Cuba',iata:'CU'},BBC:{name:'Biman Bangladesh Airlines',country:'Bangladesh',iata:'BG'},UBG:{name:'US-Bangla Airlines',country:'Bangladesh',iata:'BS'},PIA:{name:'Pakistan International Airlines',country:'Pakistan',iata:'PK'},SUL:{name:'SriLankan Airlines',country:'Sri Lanka',iata:'UL'},NVR:{name:'Nepal Airlines',country:'Nepal',iata:'RA'},BHU:{name:'Bhutan Airlines',country:'Bhutan',iata:'B3'}
};
function identifyAirline(callsign){const clean=(callsign||'').trim().toUpperCase();if(!clean)return {name:'Unknown airline',country:'Unknown',iata:'—',known:false,prefix:''};const prefix=clean.slice(0,3),entry=airlineDatabase[prefix];if(entry)return {...entry,known:true,prefix};return {name:'Unknown airline',country:'Unknown',iata:'—',known:false,prefix};}
const airports={
 // INDIA
 BLR:[13.1986,77.7066],
 BOM:[19.0896,72.8656],
 DEL:[28.5562,77.1000],
 MAA:[12.9822,80.1636],
 HYD:[17.2400,78.4280],
 CCU:[22.6547,88.4467],
 COK:[10.1510,76.3880],
 AMD:[23.0710,72.6260],
 PNQ:[18.5822,73.9197],

 // MIDDLE EAST
 DXB:[25.2532,55.3657],
 DOH:[25.2731,51.6081],

 // SOUTH-EAST ASIA
 SIN:[1.3644,103.9915],
 BKK:[13.6811,100.7470],
 KUL:[2.7456,101.7100],
 HKG:[22.3118,113.9149],

 // EAST ASIA
 NRT:[35.7686,140.3887],
 HND:[35.5497,139.7870],
 ICN:[37.4691,126.4510],

 // EUROPE
 LHR:[51.4700,-0.4543],
 CDG:[49.0097,2.5479],
 FRA:[50.0379,8.5622],
 AMS:[52.3105,4.7683],

 // NORTH AMERICA
 JFK:[40.6413,-73.7781],
 LAX:[33.9416,-118.4085],

 // OCEANIA
 SYD:[-33.9461,151.1770]
};
const airportNames={
 BLR:'BENGALURU · KEMPEGOWDA',
 BOM:'MUMBAI · CHHATRAPATI SHIVAJI',
 DEL:'DELHI · INDIRA GANDHI',
 MAA:'CHENNAI INTERNATIONAL',
 HYD:'HYDERABAD · RAJIV GANDHI',
 CCU:'KOLKATA · NETAJI SUBHAS CHANDRA BOSE',
 COK:'KOCHI · COCHIN INTERNATIONAL',
 AMD:'AHMEDABAD · SARDAR VALLABHBHAI PATEL',
 PNQ:'PUNE · LOHEGAON',
 DXB:'DUBAI INTERNATIONAL',
 DOH:'DOHA · HAMAD INTERNATIONAL',
 SIN:'SINGAPORE CHANGI',
 BKK:'BANGKOK · SUVARNABHUMI',
 KUL:'KUALA LUMPUR INTERNATIONAL',
 HKG:'HONG KONG INTERNATIONAL',
 NRT:'TOKYO · NARITA',
 HND:'TOKYO · HANEDA',
 ICN:'SEOUL · INCHEON',
 LHR:'LONDON HEATHROW',
 CDG:'PARIS · CHARLES DE GAULLE',
 FRA:'FRANKFURT INTERNATIONAL',
 AMS:'AMSTERDAM SCHIPHOL',
 JFK:'NEW YORK · JFK',
 LAX:'LOS ANGELES INTERNATIONAL',
 SYD:'SYDNEY KINGSFORD SMITH'
};
const demos = [
 {id:'SKY101',airline:'SKYTRACK AIR',from:'BLR',to:'BOM',aircraft:'Airbus A320',altitude:34000,speed:450,start:Date.now()-2100000,duration:6000000},
 {id:'SKY202',airline:'SKYTRACK AIR',from:'DEL',to:'DXB',aircraft:'Boeing 737',altitude:37000,speed:480,start:Date.now()-2700000,duration:10800000},
 {id:'SKY303',airline:'SKYTRACK AIR',from:'SIN',to:'LHR',aircraft:'Boeing 787',altitude:39000,speed:490,start:Date.now()-4800000,duration:48000000}
];

function planeIcon(heading=0){const svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><path d="M20 2 C18.8 2 18 3.5 17.7 6 L16.5 16 L4 23 L4 27 L17 23 L18 34 L13 37 L13 39 L20 37 L27 39 L27 37 L22 34 L23.5 23 L36 27 L36 23 L23.5 16 L22.3 6 C22 3.5 21.2 2 20 2 Z" fill="#70e7ed" stroke="#d5ffff" stroke-width="0.8" stroke-linejoin="round"/></svg>`;return L.divIcon({className:'',html:`<div class="aircraft-icon" style="transform:rotate(${Number(heading)||0}deg)">${svg}</div>`,iconSize:[40,40],iconAnchor:[20,20]});}
function airportIcon(){return L.divIcon({className:'',html:'<div class="airport">✦</div>',iconSize:[20,20],iconAnchor:[10,10]});}
function scannerIcon(code){return L.divIcon({className:'',html:`<div class="airport-sweep"><div class="airport-sweep-label">${code} RADAR</div></div>`,iconSize:[180,180],iconAnchor:[90,90]});}
function distanceKm(aLat,aLon,bLat,bLon){const rad=Math.PI/180,dLat=(bLat-aLat)*rad,dLon=(bLon-aLon)*rad;const h=Math.sin(dLat/2)**2+Math.cos(aLat*rad)*Math.cos(bLat*rad)*Math.sin(dLon/2)**2;return 6371*2*Math.atan2(Math.sqrt(h),Math.sqrt(1-h));}
function startAirportScan(code){const pos=airports[code];if(!pos)return;activeAirportScan={code,pos,range:Number(document.getElementById('scanRange').value)||100000};airportScanLayer.clearLayers();L.circle(pos,{radius:activeAirportScan.range,color:'#5debe2',weight:1.5,opacity:.8,fillColor:'#32cfc4',fillOpacity:.07,dashArray:'5 8'}).addTo(airportScanLayer);L.marker(pos,{icon:scannerIcon(code),interactive:false,zIndexOffset:1000}).addTo(airportScanLayer);document.getElementById('scanAirport').textContent=code;document.getElementById('scanRangeLabel').textContent=(activeAirportScan.range/1000)+' KM';document.getElementById('scanStatus').textContent='RADAR SWEEP ACTIVE · SCANNING LIVE FEED';map.once('moveend',()=>refreshFlights());map.flyTo(pos,7,{duration:1.2});updateAirportScan();}
function stopAirportScan(){activeAirportScan=null;airportScanLayer.clearLayers();document.getElementById('scanAirport').textContent='NONE';document.getElementById('scanCount').textContent='0';document.getElementById('scanStatus').textContent='TAP A GOLD AIRPORT MARKER TO START SCANNING.';document.getElementById('scanList').innerHTML='';}
function updateAirportScan(){if(!activeAirportScan)return;const {code,pos,range}=activeAirportScan;const detected=liveStates.map(aircraftData).filter(a=>a.lat!==null&&a.lon!==null&&Number.isFinite(a.lat)&&Number.isFinite(a.lon)&&distanceKm(pos[0],pos[1],a.lat,a.lon)<=range/1000).map(a=>({...a,distance:distanceKm(pos[0],pos[1],a.lat,a.lon)})).sort((a,b)=>a.distance-b.distance);document.getElementById('scanCount').textContent=detected.length.toLocaleString();document.getElementById('scanStatus').textContent=detected.length?'SWEEP ACTIVE · '+detected.length+' AIRCRAFT IN RANGE':'SWEEP ACTIVE · NO AIRCRAFT IN RANGE';const list=document.getElementById('scanList');list.innerHTML='';detected.slice(0,20).forEach(a=>{const card=document.createElement('div');card.className='flight-card';card.innerHTML=`<strong>${a.callsign}</strong><br>${a.distance.toFixed(1)} KM FROM ${code}<br>${sourceLabel(a.source)} · ${a.ground?'ON GROUND':'AIRBORNE'}`;card.onclick=()=>{selectLive(a);map.flyTo([a.lat,a.lon],7);const marker=liveMarkers.get(a.icao);if(marker)setTimeout(()=>marker.openPopup(),700);};list.appendChild(card);});}
function interpolate(a,b,p){return [a[0]+(b[0]-a[0])*p,a[1]+(b[1]-a[1])*p];}
function progressOf(f){return Math.max(0,Math.min(1,(Date.now()-f.start)/f.duration));}
function drawRoutes(){routeLayer.clearLayers();Object.entries(airports).forEach(([code,pos])=>{const marker=L.marker(pos,{icon:airportIcon()}).bindPopup('<b>'+code+' AIRPORT</b><br>'+airportNames[code]+'<br><span style="color:#72e5e9">TAP TO ACTIVATE AIRPORT RADAR</span>');marker.on('click',()=>startAirportScan(code));marker.addTo(routeLayer);});demos.forEach(f=>L.polyline([airports[f.from],airports[f.to]],{color:'#5dcbd0',weight:2,opacity:.55,dashArray:'7 9'}).addTo(routeLayer));}
drawRoutes();
const demoMarkers=new Map();
demos.forEach(f=>{const m=L.marker(airports[f.from],{icon:planeIcon()});m.on('click',()=>showDemo(f));demoMarkers.set(f.id,m);demoLayer.addLayer(m);});
function updateDemoPositions(){demos.forEach(f=>{const p=progressOf(f),pos=interpolate(airports[f.from],airports[f.to],p);const heading=Math.atan2(airports[f.to][1]-airports[f.from][1],airports[f.to][0]-airports[f.from][0])*180/Math.PI;demoMarkers.get(f.id).setLatLng(pos).setIcon(planeIcon(heading));if(selectedFlight?.type==='demo'&&selectedFlight.id===f.id){document.getElementById('progressBar').style.width=(p*100)+'%';document.getElementById('progressText').textContent=Math.round(p*100)+'% JOURNEY COMPLETED · DEMO';}});}
function renderDemoList(){const box=document.getElementById('demoList');box.innerHTML='';demos.forEach(f=>{const card=document.createElement('div');card.className='flight-card';card.innerHTML=`<strong>${f.id}</strong><br>${f.from} → ${f.to}<br>${f.aircraft}<br><span class="tag">DEMO · SIMULATED</span>`;card.onclick=()=>showDemo(f);box.appendChild(card);});}
function showPhotoPlaceholder(message){
 document.getElementById('photoArea').innerHTML=`<div class="photo-empty">${message}</div>`;
}
function showGenericAircraft(model){
 const area=document.getElementById('photoArea');
 area.innerHTML=`<div class="model-fallback"><div class="plane-symbol">✈</div><div class="model-name">${model}</div></div><div class="photo-caption">Generic unbranded aircraft representation · Model identification may be approximate.</div>`;
}
async function lookupAircraftModel(icao){
 try{
  const response=await fetch('https://hexdb.io/api/v1/aircraft/'+encodeURIComponent(icao));
  if(!response.ok)return null;
  const data=await response.json();
  const model=data.Type||data.type||data.ICAOTypeCode||data.icaoTypeCode||'';
  return model?String(model).trim():null;
 }catch(error){console.warn('Aircraft model lookup unavailable:',error);return null;}
}
function modelNameFromCode(code){
 if(!code)return null;
 const types={
  A318:'Airbus A318',A319:'Airbus A319',A320:'Airbus A320',A20N:'Airbus A320neo',
  A321:'Airbus A321',A21N:'Airbus A321neo',A332:'Airbus A330-200',A333:'Airbus A330-300',
  A359:'Airbus A350-900',A35K:'Airbus A350-1000',A388:'Airbus A380',
  B731:'Boeing 737-100',B732:'Boeing 737-200',B733:'Boeing 737-300',
  B734:'Boeing 737-400',B735:'Boeing 737-500',B736:'Boeing 737-600',
  B737:'Boeing 737-700',B738:'Boeing 737-800',B739:'Boeing 737-900',
  B38M:'Boeing 737 MAX 8',B39M:'Boeing 737 MAX 9',B744:'Boeing 747-400',
  B748:'Boeing 747-8',B752:'Boeing 757-200',B763:'Boeing 767-300',
  B772:'Boeing 777-200',B77W:'Boeing 777-300ER',B788:'Boeing 787-8',
  B789:'Boeing 787-9',B78X:'Boeing 787-10',E190:'Embraer E190',
  E195:'Embraer E195',CRJ9:'Bombardier CRJ-900',AT76:'ATR 72-600'
 };
 return types[code.toUpperCase()]||code.toUpperCase();
}

/* SKYTRACK 9.9 - REAL GLB AIRCRAFT MODELS */
let aircraftScene=null,aircraftCamera=null,aircraftRenderer=null;
let aircraftControls=null,aircraftModel=null;
let aircraftAutoRotate=false,aircraftLoader=null;
let currentModelRequest=0,aircraftModelIndex=null;
let aircraftModelIndexPromise=null,aircraftMixer=null,aircraftClock=null;

async function getAircraftModelIndex(){
 if(aircraftModelIndex)return aircraftModelIndex;
 if(aircraftModelIndexPromise)return aircraftModelIndexPromise;
 aircraftModelIndexPromise=(async()=>{
  const response=await fetch('https://aviation3d.jp/models.json');
  if(!response.ok)throw new Error('Aircraft model catalogue HTTP '+response.status);
  const data=await response.json();
  if(!Array.isArray(data.aircraft))throw new Error('Model catalogue format not recognised');
  aircraftModelIndex=data.aircraft;
  return aircraftModelIndex;
 })();
 try{return await aircraftModelIndexPromise;}
 finally{aircraftModelIndexPromise=null;}
}

function init3DViewer(){
 const container=document.getElementById('aircraft3D');
 if(aircraftRenderer||!container||!window.THREE)return;
 aircraftScene=new THREE.Scene();
 aircraftScene.background=new THREE.Color(0x080e12);
 aircraftCamera=new THREE.PerspectiveCamera(42,container.clientWidth/container.clientHeight,0.1,2000);
 aircraftCamera.position.set(24,15,27);
 aircraftRenderer=new THREE.WebGLRenderer({antialias:true,alpha:true});
 aircraftRenderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
 aircraftRenderer.setSize(container.clientWidth,container.clientHeight);
 aircraftRenderer.outputEncoding=THREE.sRGBEncoding;
 container.appendChild(aircraftRenderer.domElement);
 aircraftControls=new THREE.OrbitControls(aircraftCamera,aircraftRenderer.domElement);
 aircraftControls.enableDamping=true;
 aircraftControls.dampingFactor=.06;
 aircraftControls.minDistance=4;
 aircraftControls.maxDistance=180;
 aircraftControls.target.set(0,3,0);
 aircraftScene.add(new THREE.AmbientLight(0xffffff,1.35));
 const cyan=new THREE.PointLight(0x43eaff,2.2,150);
 cyan.position.set(25,35,25);
 aircraftScene.add(cyan);
 const white=new THREE.DirectionalLight(0xffffff,1.8);
 white.position.set(-35,45,-35);
 aircraftScene.add(white);
 const fill=new THREE.DirectionalLight(0x8dc9ff,.7);
 fill.position.set(20,10,-30);
 aircraftScene.add(fill);
 const grid=new THREE.GridHelper(120,60,0x28636a,0x17363b);
 aircraftScene.add(grid);
 aircraftModel=new THREE.Group();
 aircraftScene.add(aircraftModel);
 aircraftLoader=new THREE.GLTFLoader();
 aircraftClock=new THREE.Clock();
 function animate(){
  requestAnimationFrame(animate);
  const delta=aircraftClock.getDelta();
  if(aircraftMixer)aircraftMixer.update(delta);
  if(aircraftAutoRotate&&aircraftModel)aircraftModel.rotation.y+=.002;
  aircraftControls.update();
  aircraftRenderer.render(aircraftScene,aircraftCamera);
 }
 animate();
 new ResizeObserver(()=>{
  const w=container.clientWidth,h=container.clientHeight;
  if(!w||!h)return;
  aircraftCamera.aspect=w/h;
  aircraftCamera.updateProjectionMatrix();
  aircraftRenderer.setSize(w,h);
 }).observe(container);
}

function clear3DModel(){
 if(!aircraftModel)return;
 while(aircraftModel.children.length){
  const object=aircraftModel.children[0];
  aircraftModel.remove(object);
  object.traverse(obj=>{
   if(obj.isMesh){
    if(obj.geometry)obj.geometry.dispose();
    if(obj.material){
     const materials=Array.isArray(obj.material)?obj.material:[obj.material];
     materials.forEach(m=>{
      if(m.map)m.map.dispose();
      if(m.normalMap)m.normalMap.dispose();
      m.dispose();
     });
    }
   }
  });
 }
 aircraftMixer=null;
}
function show3DStatus(message){
 const label=document.getElementById('viewerLabel');
 if(label)label.textContent=message;
}
function fit3DModel(object){
 const box=new THREE.Box3().setFromObject(object);
 const size=box.getSize(new THREE.Vector3());
 const center=box.getCenter(new THREE.Vector3());
 const maxDim=Math.max(size.x,size.y,size.z);
 if(!Number.isFinite(maxDim)||maxDim<=0)throw new Error('Model dimensions are invalid');
 object.position.sub(center);
 object.scale.setScalar(18/maxDim);
 const fittedBox=new THREE.Box3().setFromObject(object);
 const fittedCenter=fittedBox.getCenter(new THREE.Vector3());
 object.position.sub(fittedCenter);
 object.position.y-=fittedBox.min.y;
 const fittedSize=fittedBox.getSize(new THREE.Vector3());
 const distance=Math.max(fittedSize.x,fittedSize.y,fittedSize.z)*1.65;
 aircraftCamera.position.set(distance*.95,distance*.62,distance*1.15);
 aircraftControls.target.set(0,fittedSize.y*.35,0);
 aircraftControls.minDistance=Math.max(3,distance*.25);
 aircraftControls.maxDistance=Math.max(40,distance*5);
 aircraftControls.update();
}
async function set3DAircraft(type,displayName=''){
 const requestId=++currentModelRequest;
 const code=String(type||'').trim().toUpperCase();
 if(!aircraftRenderer)init3DViewer();
 if(!aircraftRenderer){
  show3DStatus('3D VIEWER COULD NOT START · WEBGL UNAVAILABLE');
  return;
 }
 clear3DModel();
 if(!code){
  show3DStatus('AIRCRAFT TYPE UNKNOWN · EXACT MODEL NOT AVAILABLE');
  return;
 }
 show3DStatus('SEARCHING EXACT 3D MODEL · ICAO '+code+'...');
 try{
  const catalogue=await getAircraftModelIndex();
  if(requestId!==currentModelRequest)return;
  const match=catalogue.find(item=>String(item.icao||'').trim().toUpperCase()===code);
  if(!match||!match.glb){
   show3DStatus('NO EXACT 3D MODEL IN LIBRARY FOR '+code+' · NO SUBSTITUTE LOADED');
   return;
  }
  show3DStatus('LOADING '+(match.name||displayName||code)+'...');
  aircraftLoader.load(match.glb,gltf=>{
   if(requestId!==currentModelRequest)return;
   clear3DModel();
   const object=gltf.scene;
   aircraftModel.add(object);
   try{fit3DModel(object);}
   catch(error){
    clear3DModel();
    show3DStatus('MODEL COULD NOT BE DISPLAYED · '+error.message);
    return;
   }
   if(gltf.animations&&gltf.animations.length){
    aircraftMixer=new THREE.AnimationMixer(object);
    gltf.animations.forEach(clip=>aircraftMixer.clipAction(clip).play());
   }
   show3DStatus('EXACT ICAO MODEL: '+code+' · '+(match.name||displayName||'AIRCRAFT')+' · 3D MODEL BY 旅そら');
  },undefined,error=>{
   if(requestId!==currentModelRequest)return;
   clear3DModel();
   show3DStatus('3D MODEL DOWNLOAD FAILED FOR '+code+' · TRY AGAIN LATER');
   console.warn('3D aircraft model load:',error);
  });
 }catch(error){
  if(requestId!==currentModelRequest)return;
  show3DStatus('3D MODEL LIBRARY UNAVAILABLE · '+error.message);
  console.warn('3D model catalogue:',error);
 }
}
function reset3DView(){
 if(!aircraftCamera||!aircraftControls)return;
 if(aircraftModel&&aircraftModel.children.length){
  const box=new THREE.Box3().setFromObject(aircraftModel);
  const size=box.getSize(new THREE.Vector3());
  const distance=Math.max(size.x,size.y,size.z)*1.65;
  aircraftCamera.position.set(distance*.95,distance*.62,distance*1.15);
  aircraftControls.target.set(0,size.y*.35,0);
 }else{
  aircraftCamera.position.set(24,15,27);
  aircraftControls.target.set(0,3,0);
 }
 aircraftControls.update();
}
function toggle3DAutoRotate(){
 aircraftAutoRotate=!aircraftAutoRotate;
 show3DStatus(aircraftAutoRotate?'AUTO ROTATION ENABLED':'AUTO ROTATION DISABLED');
}

/* AIRCRAFT PHOTOS */
async function loadAircraftPhoto(icao,callsign){
 const requestId=++photoRequestId;
 showPhotoPlaceholder('SEARCHING FOR EXACT AIRCRAFT PHOTO...');
 if(!icao){showPhotoPlaceholder('NO AIRCRAFT IDENTIFIER AVAILABLE');return;}
 try{
  const response=await fetch(`https://api.planespotters.net/pub/photos/hex/${encodeURIComponent(icao)}`);
  if(response.ok){
   const data=await response.json();
   if(requestId!==photoRequestId)return;
   const photo=data.photos&&data.photos[0];
   const imageUrl=photo&&(photo.thumbnail_large?.src||photo.thumbnail?.src||photo.photo?.src);
   if(imageUrl&&/^https:\/\//i.test(imageUrl)){
    const area=document.getElementById('photoArea');
    area.innerHTML='';
    const img=document.createElement('img');
    img.className='aircraft-photo';
    img.alt='Aircraft '+(callsign||icao);
    img.referrerPolicy='no-referrer';
    img.src=imageUrl;
    img.onerror=()=>{if(requestId===photoRequestId)loadGenericFallback(icao,requestId);};
    area.appendChild(img);
    const caption=document.createElement('div');
    caption.className='photo-caption';
    caption.textContent=photo.photographer?'Photograph: '+photo.photographer:'Aircraft photograph · Planespotters.net';
    area.appendChild(caption);
    return;
   }
  }
 }catch(error){console.warn('Exact aircraft photo lookup:',error);}
 if(requestId===photoRequestId)await loadGenericFallback(icao,requestId);
}
async function loadGenericFallback(icao,requestId){
 showPhotoPlaceholder('EXACT PHOTO NOT FOUND · IDENTIFYING AIRCRAFT MODEL...');
 const code=await lookupAircraftModel(icao);
 if(requestId!==photoRequestId)return;
 if(!code){showPhotoPlaceholder('NO EXACT PHOTO OR VERIFIED AIRCRAFT MODEL FOUND');return;}
 showGenericAircraft(modelNameFromCode(code));
}

/* AIRCRAFT REGISTRY */
function setRegistryMessage(message){
 document.getElementById('registryStatus').textContent=message;
 document.getElementById('registryDetails').innerHTML='';
}
async function loadAircraftRegistry(icao){
 const requestId=++registryRequestId;
 setRegistryMessage('QUERYING AIRCRAFT REGISTRY...');
 if(!icao){setRegistryMessage('NO AIRCRAFT IDENTIFIER AVAILABLE.');return;}
 try{
  const response=await fetch('/api/aircraft/'+encodeURIComponent(icao));
  let data;
  try{data=await response.json();}
  catch(error){throw new Error('The registry server returned an unreadable response.');}
  if(requestId!==registryRequestId)return;
  if(!response.ok)throw new Error(data.details||data.error||('Registry request failed: HTTP '+response.status));
  if(!data.found){
   setRegistryMessage(data.message||'NO MATCH FOUND IN THE AIRCRAFT REGISTRY.');
   set3DAircraft('','');
   return;
  }
  document.getElementById('registryStatus').textContent='REGISTRY MATCH FOUND · HEXDB';
  const details=document.getElementById('registryDetails');
  details.innerHTML='';
  const addLine=(label,value)=>{
   const line=document.createElement('div');
   line.className='stat';
   const left=document.createElement('span'),right=document.createElement('span');
   left.textContent=label;
   right.textContent=value==null||String(value).trim()===''?'NOT AVAILABLE':String(value).trim();
   line.append(left,right);
   details.appendChild(line);
  };
  addLine('REGISTRATION',data.registration);
  addLine('MANUFACTURER',data.manufacturer);
  addLine('AIRCRAFT MODEL',data.aircraft_model);
  addLine('ICAO TYPE',data.icao_type);
  addLine('REGISTERED OWNER',data.owner);
  addLine('OPERATOR CODE',data.operator_code);
  addLine('ICAO24 HEX',data.icao24||icao.toUpperCase());
  set3DAircraft(data.icao_type||'',data.aircraft_model||'');
 }catch(error){
  if(requestId!==registryRequestId)return;
  setRegistryMessage('REGISTRY LOOKUP UNAVAILABLE · '+error.message);
  set3DAircraft('','');
  console.warn('Aircraft registry lookup:',error);
 }
}

/* RECORDED FLIGHT PATH */
function calculateDistance(points){
 let total=0;
 const rad=Math.PI/180;
 for(let i=1;i<points.length;i++){
  const lat1=points[i-1][0]*rad,lat2=points[i][0]*rad;
  const dLat=(points[i][0]-points[i-1][0])*rad;
  const dLon=(points[i][1]-points[i-1][1])*rad;
  const h=Math.sin(dLat/2)**2+Math.cos(lat1)*Math.cos(lat2)*Math.sin(dLon/2)**2;
  total+=6371*2*Math.atan2(Math.sqrt(h),Math.sqrt(1-h));
 }
 return total;
}
async function loadFlightTrack(icao){
 const requestId=++trackRequestId;
 flightPathLayer.clearLayers();
 document.getElementById('progressBar').style.width='0%';
 document.getElementById('progressText').textContent='REQUESTING OPENSKY RECORDED FLIGHT PATH...';
 try{
  const response=await fetch('/api/track?icao24='+encodeURIComponent(icao));
  const data=await response.json();
  if(requestId!==trackRequestId)return;
  if(!response.ok)throw new Error(data.error||'Track unavailable');
  if(!Array.isArray(data.path)||data.path.length<2)throw new Error('Not enough recorded positions');
  const points=data.path.filter(p=>Array.isArray(p)&&Number.isFinite(p[1])&&Number.isFinite(p[2])&&Math.abs(p[1])<=90&&Math.abs(p[2])<=180).map(p=>[p[1],p[2]]);
  if(points.length<2)throw new Error('Not enough valid track positions');
  const distance=calculateDistance(points);
  L.polyline(points,{color:'#6be7eb',weight:4,opacity:.95,lineCap:'round',lineJoin:'round'}).addTo(flightPathLayer);
  L.circleMarker(points[0],{radius:6,color:'#d5bd83',fillColor:'#d5bd83',fillOpacity:1,weight:2}).bindPopup('START OF RECORDED TRACK').addTo(flightPathLayer);
  L.circleMarker(points[points.length-1],{radius:7,color:'#72e5e9',fillColor:'#72e5e9',fillOpacity:1,weight:2}).bindPopup('END OF RECORDED TRACK').addTo(flightPathLayer);
  document.getElementById('progressBar').style.width='100%';
  document.getElementById('progressText').textContent='RECORDED DISTANCE: '+distance.toFixed(1)+' KM · '+points.length+' WAYPOINTS · OPENSKY';
 }catch(error){
  if(requestId!==trackRequestId)return;
  flightPathLayer.clearLayers();
  document.getElementById('progressBar').style.width='0%';
  document.getElementById('progressText').textContent='FLIGHT PATH UNAVAILABLE · '+error.message;
  console.warn('Flight track:',error);
 }
}
function airportCode(value){if(value===null||value===undefined||value==='')return 'UNKNOWN';return String(value).trim().toUpperCase();}
function formatRouteTime(value){const n=Number(value);if(!Number.isFinite(n)||n<=0)return 'TIME UNKNOWN';return new Date(n*1000).toLocaleString();}
async function loadHistoricalRoute(icao){
 const requestId=++routeRequestId;
 const box=document.getElementById('routeDetails');
 box.textContent='SEARCHING OPENSKY HISTORICAL AIRPORT RECORDS...';
 const end=Math.floor(Date.now()/1000),begin=end-(47*60*60);
 try{
  const response=await fetch('/api/route?icao24='+encodeURIComponent(icao)+'&begin='+begin+'&end='+end);
  const data=await response.json();
  if(requestId!==routeRequestId)return;
  if(!response.ok)throw new Error(data.error||'Route lookup failed');
  const records=Array.isArray(data.records)?data.records:(Array.isArray(data.flights)?data.flights:[]);
  const valid=records.filter(r=>r&&((r.departure&&r.arrival)||(r.departureAirportCandidates&&r.arrivalAirportCandidates)));
  if(!valid.length){
   box.textContent='NO HISTORICAL AIRPORT RECORD FOUND IN THE LAST 48 HOURS. THE LIVE RECORDED TRACK MAY STILL BE AVAILABLE ABOVE.';
   return;
  }
  valid.sort((a,b)=>(Number(b.lastSeen)||0)-(Number(a.lastSeen)||0));
  const record=valid[0];
  const departure=airportCode(record.departure||record.departureAirportCandidates?.[0]);
  const arrival=airportCode(record.arrival||record.arrivalAirportCandidates?.[0]);
  box.innerHTML='';
  const addLine=(label,value)=>{
   const line=document.createElement('div');
   line.className='stat';
   const left=document.createElement('span'),right=document.createElement('span');
   left.textContent=label;right.textContent=value;
   line.append(left,right);box.appendChild(line);
  };
  addLine('DEPARTURE AIRPORT',departure);
  addLine('ARRIVAL AIRPORT',arrival);
  addLine('RECORDED CALLSIGN',record.callsign||'UNKNOWN');
  addLine('FIRST SEEN',formatRouteTime(record.firstSeen));
  addLine('LAST SEEN',formatRouteTime(record.lastSeen));
  const note=document.createElement('div');
  note.className='small';
  note.textContent='HISTORICAL OPENSKY RECORD · NOT CONFIRMATION OF THE AIRCRAFT’S CURRENT DESTINATION.';
  box.appendChild(note);
 }catch(error){
  if(requestId!==routeRequestId)return;
  box.textContent='HISTORICAL AIRPORT LOOKUP UNAVAILABLE · '+error.message;
  console.warn('Historical route lookup:',error);
 }
}

/* DEMO FLIGHTS */
function showDemo(f){
 selectedFlight={type:'demo',id:f.id};
 selectedTrail=[];redrawTrail();
 photoRequestId++;trackRequestId++;routeRequestId++;registryRequestId++;
 currentModelRequest++;
 flightPathLayer.clearLayers();
 setRegistryMessage('DEMO FLIGHT · NO REAL AIRCRAFT REGISTRY RECORD.');
 showPhotoPlaceholder('DEMO FLIGHT · NO REAL AIRCRAFT PHOTO');
 document.getElementById('routeDetails').textContent='DEMO FLIGHTS USE SIMULATED ROUTES. NO HISTORICAL AIRPORT LOOKUP IS PERFORMED.';
 const p=progressOf(f),pos=interpolate(airports[f.from],airports[f.to],p);
 document.getElementById('intelligence').style.display='block';
 document.getElementById('flightTitle').textContent=f.id;
 document.getElementById('selectedCode').textContent=f.id;
 set3DAircraft('','');
 document.getElementById('flightDetails').innerHTML=`
 <div class="stat"><span>TYPE</span><span>DEMO FLIGHT</span></div>
 <div class="stat"><span>AIRLINE</span><span>${f.airline}</span></div>
 <div class="stat"><span>FROM</span><span>${f.from}</span></div>
 <div class="stat"><span>TO</span><span>${f.to}</span></div>
 <div class="stat"><span>AIRCRAFT</span><span>${f.aircraft}</span></div>
 <div class="stat"><span>ALTITUDE</span><span>${f.altitude.toLocaleString()} FT</span></div>
 <div class="stat"><span>SPEED</span><span>${f.speed} KTS</span></div>`;
 document.getElementById('progressBar').style.width=(p*100)+'%';
 document.getElementById('progressText').textContent=Math.round(p*100)+'% JOURNEY COMPLETED · SIMULATED';
 map.flyTo(pos,5);
}

/* LIVE AIRCRAFT DATA */
function aircraftData(s){
 const callsign=(s[1]||'').trim();
 const airline=identifyAirline(callsign);
 return {icao:s[0],callsign:callsign||'UNKNOWN',country:s[2]||'Unknown',source:s[17]||'OpenSky',lon:s[5],lat:s[6],altitude:s[7],ground:s[8],speed:s[9],heading:s[10],verticalRate:s[11],airline:airline.name,airlineCountry:airline.country,airlineIata:airline.iata,airlinePrefix:airline.prefix,airlineKnown:airline.known};
}
function sourceLabel(source){return String(source||'OpenSky').toLowerCase().includes('adsb')?'ADSB.LOL':'OPENSKY';}
function sourceClass(source){return sourceLabel(source)==='ADSB.LOL'?'source-adsb':'source-opensky';}
function updateSourcePanel(data){
 const counts=data.source_counts||data.sources||{};
 const open=Number(counts.opensky??counts.OpenSky??0);
 const adsb=Number(counts.adsb_lol??counts.adsb??counts['ADSB.lol']??0);
 lastSourceCounts={opensky:open,adsb_lol:adsb};
 document.getElementById('openskyCount').textContent=open.toLocaleString();
 document.getElementById('adsbCount').textContent=adsb.toLocaleString();
 document.getElementById('combinedCount').textContent=(data.states||[]).length.toLocaleString();
 document.getElementById('sourceStatus').textContent=(open>0?'OPENSKY CONNECTED':'OPENSKY NOT REPORTING')+' · '+(adsb>0?'ADSB.LOL CONNECTED':'ADSB.LOL NOT REPORTING');
}
function renderLive(){
 const bounds=map.getBounds();
 const q=document.getElementById('search').value.toLowerCase().trim();
 const visible=liveStates.map(aircraftData).filter(a=>a.lat!==null&&a.lon!==null&&Number.isFinite(a.lat)&&Number.isFinite(a.lon)&&bounds.contains([a.lat,a.lon]));
 const matching=visible.filter(a=>`${a.callsign} ${a.icao} ${a.country} ${a.airline} ${a.airlineCountry} ${a.airlineIata} ${a.source}`.toLowerCase().includes(q));
 const limited=matching.slice(0,1500);
 const keep=new Set(limited.map(a=>a.icao));
 for(const [icao,m] of liveMarkers){if(!keep.has(icao)){liveLayer.removeLayer(m);liveMarkers.delete(icao);}}
 limited.forEach(a=>{
  const pos=[a.lat,a.lon];
  const popup=`<b>${a.callsign}</b><br>Airline: ${a.airlineKnown?a.airline:'Unknown airline'}<br>Airline country: ${a.airlineCountry}<br>IATA: ${a.airlineIata}<br>ICAO callsign prefix: ${a.airlinePrefix||'—'}<br>Aircraft ICAO: ${a.icao}<br>State country: ${a.country}<br>Data source: <b>${sourceLabel(a.source)}</b><br>Altitude: ${a.altitude==null?'Unknown':Math.round(a.altitude)+' m'}<br>Speed: ${a.speed==null?'Unknown':Math.round(a.speed)+' m/s'}<br>Heading: ${a.heading==null?'Unknown':Math.round(a.heading)+'°'}<br><b>LIVE AIRCRAFT</b>`;
  let m=liveMarkers.get(a.icao);
  if(!m){
   m=L.marker(pos,{icon:planeIcon(a.heading||0)});
   m.on('click',()=>selectLive(a));
   m.bindPopup(popup);
   liveMarkers.set(a.icao,m);liveLayer.addLayer(m);
  }else{m.setLatLng(pos);m.setIcon(planeIcon(a.heading||0));m.setPopupContent(popup);}
 });
 document.getElementById('aircraftCount').textContent=liveStates.length.toLocaleString();
 document.getElementById('visibleCount').textContent=limited.length.toLocaleString();
 const list=document.getElementById('liveList');
 list.innerHTML='';
 matching.slice(0,40).forEach(a=>{
  const card=document.createElement('div');
  card.className='flight-card';
  card.innerHTML=`<strong>${a.callsign}</strong><br>${a.airlineKnown?a.airline:'Unknown airline'}<br>${a.airlineKnown?a.airlineCountry:a.country}<br>ICAO: ${a.icao}<br><span class="tag">${a.airlineKnown?'AIRLINE MATCH':'UNIDENTIFIED CALLSIGN'}</span><span class="tag ${sourceClass(a.source)}">${sourceLabel(a.source)}</span>`;
  card.onclick=()=>{selectLive(a);map.flyTo([a.lat,a.lon],6);const marker=liveMarkers.get(a.icao);if(marker)setTimeout(()=>marker.openPopup(),700);};
  list.appendChild(card);
 });
}
function selectLive(a){
 const changed=!selectedFlight||selectedFlight.type!=='live'||selectedFlight.id!==a.icao;
 selectedFlight={type:'live',id:a.icao};
 if(changed){
  selectedTrail=[];redrawTrail();flightPathLayer.clearLayers();
  loadAircraftPhoto(a.icao,a.callsign);
  show3DStatus('WAITING FOR AIRCRAFT REGISTRY · EXACT TYPE REQUIRED');
  loadAircraftRegistry(a.icao);
  if(sourceLabel(a.source)==='OPENSKY'){
   loadFlightTrack(a.icao);loadHistoricalRoute(a.icao);
  }else{
   trackRequestId++;routeRequestId++;
   document.getElementById('progressBar').style.width='0%';
   document.getElementById('progressText').textContent='RECORDED TRACK NOT REQUESTED · ADSB.LOL SOURCE';
   document.getElementById('routeDetails').textContent='HISTORICAL OPENSKY AIRPORT LOOKUP IS NOT REQUESTED FOR THIS ADSB.LOL-ONLY AIRCRAFT.';
  }
 }
 addTrailPoint(a);
 document.getElementById('intelligence').style.display='block';
 document.getElementById('flightTitle').textContent=a.callsign;
 document.getElementById('selectedCode').textContent=a.icao;
 document.getElementById('flightDetails').innerHTML=`
 <div class="stat"><span>TYPE</span><span>LIVE AIRCRAFT</span></div>
 <div class="stat"><span>DATA SOURCE</span><span>${sourceLabel(a.source)}</span></div>
 <div class="stat"><span>CALLSIGN</span><span>${a.callsign}</span></div>
 <div class="stat"><span>AIRLINE</span><span>${a.airlineKnown?a.airline:'UNKNOWN'}</span></div>
 <div class="stat"><span>AIRLINE COUNTRY</span><span>${a.airlineCountry}</span></div>
 <div class="stat"><span>IATA CODE</span><span>${a.airlineIata}</span></div>
 <div class="stat"><span>ICAO PREFIX</span><span>${a.airlinePrefix||'—'}</span></div>
 <div class="stat"><span>IDENTIFICATION</span><span>${a.airlineKnown?'PREFIX MATCH · ESTIMATED':'NOT IDENTIFIED'}</span></div>
 <div class="stat"><span>AIRCRAFT ICAO</span><span>${a.icao}</span></div>
 <div class="stat"><span>STATE COUNTRY</span><span>${a.country}</span></div>
 <div class="stat"><span>ALTITUDE</span><span>${a.altitude==null?'UNKNOWN':Math.round(a.altitude)+' M'}</span></div>
 <div class="stat"><span>SPEED</span><span>${a.speed==null?'UNKNOWN':Math.round(a.speed)+' M/S'}</span></div>
 <div class="stat"><span>HEADING</span><span>${a.heading==null?'UNKNOWN':Math.round(a.heading)+'°'}</span></div>
 <div class="stat"><span>VERTICAL RATE</span><span>${a.verticalRate==null?'UNKNOWN':a.verticalRate+' M/S'}</span></div>
 <div class="stat"><span>STATUS</span><span>${a.ground?'ON GROUND':'AIRBORNE'}</span></div>`;
}
function addTrailPoint(a){
 if(!selectedFlight||selectedFlight.type!=='live'||selectedFlight.id!==a.icao)return;
 const last=selectedTrail[selectedTrail.length-1];
 if(last&&last[0]===a.lat&&last[1]===a.lon)return;
 selectedTrail.push([a.lat,a.lon]);
 if(selectedTrail.length>MAX_TRAIL)selectedTrail.shift();
 redrawTrail();
}
function redrawTrail(){
 trailLayer.clearLayers();
 if(selectedTrail.length<2)return;
 L.polyline(selectedTrail,{color:'#6be7eb',weight:4,opacity:.95,lineCap:'round',lineJoin:'round'}).addTo(trailLayer);
 L.circleMarker(selectedTrail[0],{radius:4,color:'#d4b77c',fillColor:'#d4b77c',fillOpacity:1}).addTo(trailLayer);
 L.circleMarker(selectedTrail[selectedTrail.length-1],{radius:5,color:'#72e5e9',fillColor:'#72e5e9',fillOpacity:1}).addTo(trailLayer);
}
function clearTrail(){selectedTrail=[];redrawTrail();document.getElementById('progressText').textContent='TRAIL CLEARED · RECORDING CONTINUES';}
function closeInfo(){
 selectedFlight=null;selectedTrail=[];
 photoRequestId++;trackRequestId++;routeRequestId++;registryRequestId++;currentModelRequest++;
 flightPathLayer.clearLayers();redrawTrail();
 document.getElementById('intelligence').style.display='none';
 document.getElementById('selectedCode').textContent='NONE';
}
function toggleRoutes(){
 routesVisible=!routesVisible;
 if(routesVisible){map.addLayer(routeLayer);map.addLayer(demoLayer);}
 else{map.removeLayer(routeLayer);map.removeLayer(demoLayer);}
}

/* DUAL-SOURCE LIVE DATA */
async function refreshFlights(){
 if(refreshInProgress)return;
 refreshInProgress=true;
 document.getElementById('status').textContent='● CONNECTING TO LIVE SOURCES';
 document.getElementById('sourceStatus').textContent='Requesting OpenSky and ADSB.lol data...';
 try{
  const center=map.getCenter();
  const url='/api/flights?lat='+center.lat+'&lon='+center.lng;
  const response=await fetch(url);
  if(!response.ok)throw new Error('Server response '+response.status);
  const data=await response.json();
  if(data.error)throw new Error(data.error);
  liveStates=Array.isArray(data.states)?data.states:[];
  updateSourcePanel(data);
  renderLive();
  updateAirportScan();
  if(selectedFlight?.type==='live'){
   const state=liveStates.find(s=>s[0]===selectedFlight.id);
   if(state)selectLive(aircraftData(state));
  }
  const open=lastSourceCounts.opensky,adsb=lastSourceCounts.adsb_lol;
  document.getElementById('status').textContent=open>0&&adsb>0?'● BOTH SOURCES ONLINE':open>0?'● OPENSKY ONLINE':adsb>0?'● ADSB.LOL ONLINE':'● NO SOURCE DATA';
 }catch(error){
  document.getElementById('status').textContent='● LIVE DATA UNAVAILABLE';
  document.getElementById('sourceStatus').textContent='Feed request failed: '+error.message;
  console.error('Live data refresh:',error);
 }finally{refreshInProgress=false;}
}

/* STARTUP */
renderDemoList();
document.getElementById('search').addEventListener('input',renderLive);
document.getElementById('scanRange').addEventListener('change',()=>{if(activeAirportScan)startAirportScan(activeAirportScan.code);});
map.on('moveend',renderLive);
refreshFlights();
updateDemoPositions();
setInterval(updateDemoPositions,1000);
setInterval(refreshFlights,15*60*1000);
</script>
</body>
</html>
