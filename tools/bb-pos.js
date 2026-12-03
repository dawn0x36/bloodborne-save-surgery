// bb-pos.js — read loaded map + coordinates from a BB character save (Noxde layout)
const fs = require('fs');
const file = process.argv[2];
const b = fs.readFileSync(file);

const map = b.readUInt32LE(4);
// find LCED
let lced = -1;
for (let i = 0; i + 4 <= b.length; i++) {
  if (b[i] === 0x4C && b[i+1] === 0x43 && b[i+2] === 0x45 && b[i+3] === 0x44) { lced = i; break; }
}
let out = `${file}\n  loaded_map = ${map} (0x${map.toString(16)})`;
if (lced >= 0) {
  out += `\n  LCED @0x${lced.toString(16)}`;
  // find FF FF FF FF 00*8 pattern after LCED
  for (let i = lced; i + 24 < b.length; i++) {
    let ok = true;
    for (let j = 0; j < 12; j++) { const want = j < 4 ? 0xFF : 0x00; if (b[i+j] !== want) { ok = false; break; } }
    if (ok) {
      const x = b.readFloatLE(i + 12), y = b.readFloatLE(i + 16), z = b.readFloatLE(i + 20);
      out += `\n  coords @0x${i.toString(16)}: x=${x.toFixed(2)} y=${y.toFixed(2)} z=${z.toFixed(2)}`;
      break;
    }
  }
} else out += '\n  LCED not found';
console.log(out);
