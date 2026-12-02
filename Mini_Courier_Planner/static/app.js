const $ = s => document.querySelector(s);
const tb = id => $(id + ' tbody');
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const X = '<td><button class="x" title="Remove">×</button></td>';

function locOptions(sel) {
  return [...tb('#locTable').rows].map(r => r.cells[0].firstChild.value.trim()).filter(Boolean)
    .map(id => `<option ${id === sel ? 'selected' : ''}>${esc(id)}</option>`).join('');
}
function refreshSelects() {
  document.querySelectorAll('#warehouse, .loc-sel').forEach(s => { const v = s.value; s.innerHTML = locOptions(v); });
}
function addLoc(l = {id: '', name: ''}) {
  const r = tb('#locTable').insertRow();
  r.innerHTML = `<td><input value="${esc(l.id)}"></td><td><input value="${esc(l.name)}"></td>${X}`;
  r.cells[0].firstChild.addEventListener('change', refreshSelects);
}
function addRoad(r = {from: '', to: '', distance: 1}) {
  const row = tb('#roadTable').insertRow();
  row.innerHTML = `<td><select class="loc-sel">${locOptions(r.from)}</select></td><td><select class="loc-sel">${locOptions(r.to)}</select></td><td><input type="number" min="1" value="${r.distance}"></td>${X}`;
}
function addParcel(p = {parcel_id: '', customer_name: '', weight: 1, value: 0, priority: 1, deadline: '', destination: ''}) {
  const r = tb('#parcelTable').insertRow();
  r.innerHTML = `<td><input value="${esc(p.parcel_id)}"></td><td><input value="${esc(p.customer_name)}"></td>
  <td><input type="number" min="1" value="${p.weight}"></td><td><input type="number" min="0" value="${p.value}"></td>
  <td><input type="number" min="1" value="${p.priority}"></td><td><input type="date" value="${esc(p.deadline)}"></td>
  <td><select class="loc-sel">${locOptions(p.destination)}</select></td>${X}`;
}
document.addEventListener('click', e => {
  if (e.target.classList.contains('x')) { e.target.closest('tr').remove(); refreshSelects(); }
  const a = e.target.dataset.add;
  if (a === 'loc') addLoc(); if (a === 'road') addRoad(); if (a === 'parcel') addParcel();
});

function clearAll() { ['#locTable', '#roadTable', '#parcelTable'].forEach(t => tb(t).innerHTML = ''); }
async function loadSample() {
  const d = await (await fetch('/api/sample')).json();
  clearAll();
  $('#capacity').value = d.capacity;
  d.locations.forEach(addLoc); refreshSelects();
  $('#warehouse').value = d.warehouse;
  d.roads.forEach(addRoad); d.parcels.forEach(addParcel);
}
$('#loadSample').onclick = loadSample;

const vals = r => [...r.querySelectorAll('input,select')].map(i => i.value);
function collect() {
  return {
    capacity: $('#capacity').value, warehouse: $('#warehouse').value,
    locations: [...tb('#locTable').rows].map(r => { const [id, name] = vals(r); return {id, name: name || id}; }),
    roads: [...tb('#roadTable').rows].map(r => { const [from, to, distance] = vals(r); return {from, to, distance}; }),
    parcels: [...tb('#parcelTable').rows].map(r => {
      const [parcel_id, customer_name, weight, value, priority, deadline, destination] = vals(r);
      return {parcel_id, customer_name, weight, value, priority, deadline, destination};
    }),
  };
}

$('#run').onclick = async () => {
  const err = $('#error'), out = $('#results'); err.hidden = true;
  try {
    const res = await fetch('/api/plan', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(collect())});
    const d = await res.json();
    if (!res.ok) throw new Error(d.error);
    render(d); out.hidden = false; out.scrollIntoView({behavior: 'smooth'});
  } catch (e) { out.hidden = true; err.textContent = e.message; err.hidden = false; }
};

function drawMap(m, route) {
  const n = m.nodes.length, W = 600, H = 320, pos = {};
  m.nodes.forEach((v, i) => { const a = 2 * Math.PI * i / n - Math.PI / 2; pos[v.id] = [W / 2 + 220 * Math.cos(a), H / 2 + 125 * Math.sin(a)]; });
  const used = new Set(); for (let i = 0; i < route.length - 1; i++) used.add([route[i], route[i + 1]].sort().join('|'));
  let s = `<svg viewBox="0 0 ${W} ${H}">`;
  m.roads.forEach(r => { const [x1, y1] = pos[r.from], [x2, y2] = pos[r.to]; const u = used.has([r.from, r.to].sort().join('|'));
    s += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${u ? 'var(--accent)' : 'var(--line)'}" stroke-width="${u ? 3 : 2}"/><text x="${(x1 + x2) / 2}" y="${(y1 + y2) / 2 - 5}" font-size="11" fill="var(--muted)" text-anchor="middle">${r.distance} km</text>`; });
  m.nodes.forEach(v => { const [x, y] = pos[v.id], w = v.id === m.warehouse;
    s += `<circle cx="${x}" cy="${y}" r="15" fill="${w ? 'var(--ok)' : 'var(--accent)'}"/><text x="${x}" y="${y + 4}" font-size="11" fill="#fff" text-anchor="middle">${esc(v.id)}</text><text x="${x}" y="${y + 32}" font-size="12" fill="var(--ink)" text-anchor="middle">${esc(v.name)}</text>`; });
  return s + '</svg>';
}

function render(d) {
  const pct = Math.round(100 * d.total_weight / d.capacity), S = d.summary;
  const stat = (v, l) => `<div class="stat"><b>${v}</b><span>${l}</span></div>`;
  $('#results').innerHTML = `
  <div class="card"><h2>Summary</h2><div class="stats">${stat(S.received, 'Parcels received')}${stat(S.selected, 'Selected')}${stat(S.not_selected, 'Not selected')}
  ${stat(d.max_value, 'Total value')}${stat(S.destinations, 'Destinations')}${stat(d.total_distance + ' km', 'Route distance')}</div>
  <h3>Load: ${d.total_weight} / ${d.capacity} kg (${S.remaining} kg free)</h3><div class="bar"><i style="width:${pct}%"></i></div></div>
  <div class="card"><h2>1. Parcel prioritisation &amp; 2. selection</h2><div class="scroll"><table class="rt"><tr><th>#</th><th>ID</th><th>Customer</th><th>Priority</th><th>Deadline</th><th>kg</th><th>Value</th><th>Destination</th><th>Status</th></tr>
  ${d.sorted.map((p, i) => `<tr><td>${i + 1}</td><td>${esc(p.parcel_id)}</td><td>${esc(p.customer_name)}</td><td>${p.priority}</td><td>${esc(p.deadline)}</td><td>${p.weight}</td><td>${p.value}</td><td>${esc(p.destination_name)}</td>
  <td><span class="pill ${p.selected ? 'in' : 'out'}">${p.selected ? 'Loaded' : 'Left behind'}</span></td></tr>`).join('')}</table></div></div>
  <div class="card"><h2>3. Shortest paths from warehouse</h2><table class="rt">${d.paths.map(p => `<tr><td><b>${esc(p.destination)}</b></td><td>${p.path.map(esc).join(' → ')}</td><td>${p.distance} km</td></tr>`).join('')}</table></div>
  <div class="card"><h2>4. Final delivery route (${d.total_distance} km)</h2>
  <div class="route">${d.route_names.map((n, i) => (i ? '→ ' : '') + `<span>${esc(n)}</span>`).join(' ')}</div>${drawMap(d.map, d.route)}</div>`;
}
loadSample();
