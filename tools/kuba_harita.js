const topo = require('topojson-client');
const fs = require('fs');
const t = JSON.parse(fs.readFileSync(require.resolve('world-atlas/countries-50m.json')));
const fc = topo.feature(t, t.objects.countries);
const SEC = new Set(['192','840','044','332','214','388','484','084','340','320','630','558']);
const out = {};
for (const f of fc.features) {
  const id = String(f.id).padStart(3, '0');
  if (!SEC.has(id) || !f.geometry) continue;
  const g = f.geometry; const polys = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
  out[id] = { ad: f.properties.name, p: polys.map(p => p.map(r => r.map(q => [Math.round(q[0]*1000)/1000, Math.round(q[1]*1000)/1000]))) };
}
fs.writeFileSync('harita50.json', JSON.stringify(out));
console.log(Object.keys(out).length, fs.statSync('harita50.json').size);
