// world-atlas'tan ulke sinirlarini sade JSON'a cevirir: harita_veri.json
const topo = require('topojson-client');
const fs = require('fs');
const yuk = (f) => JSON.parse(fs.readFileSync(require.resolve('world-atlas/' + f)));
const SECILI = new Set(['792','008','756','076','858','300','100','642','688','499','807','383','070','191','705','380','250','276','040','348','203','616','804','268','051','031','364','368','760','422','818','440','428','233','643','348','040','056','528','826','724','620','032','152','600','068','604','862','170','328','740','254','218','234']);
const yuvar = (x) => Math.round(x * 100) / 100;
function ring(r) { return r.map(p => [yuvar(p[0]), yuvar(p[1])]); }
function oku(dosya, sadece) {
  const t = yuk(dosya);
  const fc = topo.feature(t, t.objects.countries);
  const out = {};
  for (const f of fc.features) {
    const id = String(f.id).padStart(3, '0');
    if (sadece && !sadece.has(id)) continue;
    const g = f.geometry; if (!g) continue;
    const polys = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
    out[id] = { ad: f.properties.name, p: polys.map(p => p.map(ring)) };
  }
  return out;
}
const kaba = oku('countries-110m.json', null);
const ince = oku('countries-50m.json', new Set(['792','008','756','076','858','300','100','642','688','499','807','383','070','191','705','380','250','276','040','348','203','616','804','268','051','031','364','368','760','422','818','440','428','233','056','528','826','724','620','032','152','600','068','604','862','170','328','740','254','218','234','600']));
fs.writeFileSync('harita_veri.json', JSON.stringify({ kaba, ince }));
console.log('ulke kaba', Object.keys(kaba).length, 'ince', Object.keys(ince).length, 'boyut', fs.statSync('harita_veri.json').size);
