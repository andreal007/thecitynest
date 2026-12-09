// ── Interactive neighborhood map (Leaflet + OpenStreetMap, no API key) ──
// Text content is pre-rendered in the HTML; this script only adds the map.
let curCat = 'all';
const HOME = __HOME__;   // Rüdigerstrasse (street-level, not the exact building)
const POI = __POI__;
const CATCOLOR = __CATCOLOR__;
let map = null, layers = {}, markerIndex = {};

function initMap(){
  if (typeof L === 'undefined') return;   // Leaflet blocked (e.g. sandboxed preview)
  map = L.map('mapCanvas', { scrollWheelZoom:false, zoomSnap:0.5 })
         .setView([47.3620, 8.5190], 14);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  }).addTo(map);

  // Permanent City Nest marker, visible on every tab
  L.marker(HOME, { icon: L.divIcon({ className:'', html:'<div class="home-pin"></div>',
                                     iconSize:[18,18], iconAnchor:[9,9] }), zIndexOffset:1000 })
   .addTo(map)
   .bindTooltip('The City Nest', { permanent:true, direction:'top', offset:[0,-12], className:'home-tip' });

  for (const cat in POI){
    markerIndex[cat] = POI[cat].map(([name, lat, lon]) => ({
      name, lat, lon,
      marker: L.circleMarker([lat, lon], {
        radius:7, fillColor:CATCOLOR[cat], fillOpacity:0.95,
        color:'#fff', weight:1.5
      }).bindPopup(name)
    }));
    layers[cat] = L.layerGroup(markerIndex[cat].map(e => e.marker));
  }
}

function frameFor(cat){
  // Deterministic frame per tab: fit the visible markers plus the City Nest
  const pts = [HOME];
  for (const c in POI){
    if (cat === 'all' || cat === c) POI[c].forEach(([, la, lo]) => pts.push([la, lo]));
  }
  map.fitBounds(L.latLngBounds(pts), { padding:[36,36], maxZoom:15.5 });
}

function renderList(){
  const ul = document.getElementById('mapList');
  const rows = [];
  for (const cat in POI){
    if (curCat !== 'all' && curCat !== cat) continue;
    markerIndex[cat] ? markerIndex[cat].forEach((e,i) =>
      rows.push(`<li data-cat="${cat}" data-i-x="${i}"><span class="dot" style="background:${CATCOLOR[cat]}"></span>${e.name}</li>`)
    ) : POI[cat].forEach(([n],i) =>
      rows.push(`<li data-cat="${cat}" data-i-x="${i}"><span class="dot" style="background:${CATCOLOR[cat]}"></span>${n}</li>`));
  }
  ul.innerHTML = rows.join('');
  ul.querySelectorAll('li').forEach(li => li.addEventListener('click', () => {
    if (!map) return;
    const e = markerIndex[li.dataset.cat][li.dataset.iX];
    map.flyTo([e.lat, e.lon], 16.5, { duration: 0.8 });
    e.marker.openPopup();
  }));
}

function setMap(){
  document.querySelectorAll('.map-tabs button').forEach(b =>
    b.classList.toggle('active', b.dataset.cat === curCat));
  renderList();
  if (!map) return;
  for (const cat in layers){
    if (curCat === 'all' || curCat === cat) layers[cat].addTo(map);
    else map.removeLayer(layers[cat]);
  }
  frameFor(curCat);
}
initMap();
document.querySelectorAll('.map-tabs button').forEach(b =>
  b.addEventListener('click', () => { curCat = b.dataset.cat; setMap(); }));
setMap();

// Old shared links such as thecitynest.ch/#fr keep working
(function(){
  const h = location.hash.replace('#','');
  const dest = { en:'/en/', fr:'/fr/', es:'/es/', it:'/it/' };
  if (document.documentElement.lang === 'de' && dest[h]) location.replace(dest[h]);
})();

// scroll reveal
const io = new IntersectionObserver(es=>{
  es.forEach(e=>{ if(e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target);} });
},{threshold:0.12});
document.querySelectorAll('.reveal').forEach(el=>io.observe(el));
