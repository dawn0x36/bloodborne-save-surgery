// bb-flags.js — read boss flags from a Bloodborne (decrypted/shadPS4-format) character save
// Layout knowledge from Noxde/Bloodborne-save-editor (constants.rs, offsets.rs, bosses.json)
const fs = require('fs');
const file = process.argv[2];
const bytes = fs.readFileSync(file);

// 1. find "FACE" after 0xF000 -> appearance; per offsets.rs
let face = -1;
for (let i = 0xF000; i + 4 <= bytes.length; i++) {
  if (bytes[i] === 0x46 && bytes[i+1] === 0x41 && bytes[i+2] === 0x43 && bytes[i+3] === 0x45) { face = i; break; }
}
if (face < 0) { console.log('FACE marker not found'); process.exit(1); }
const appearance = face + 4;
const inventory = appearance - 4 - 34028;
const username = inventory - 469;
const flags = username + 68545;
console.log(`${file}`);
console.log(`  username@0x${username.toString(16)}  flagsbase@0x${flags.toString(16)}  size=${bytes.length}`);

// name, defeatedFlagRelOffset, deadBitValue(from bosses.json)
const bosses = [
  ['Cleric Beast',        21714, 0x08],
  ['Father Gascoigne',    21727, 0x80],
  ['Vicar Amelia',        21602, 0x80],
  ['Blood-Starved Beast', 21477, 0x80],
  ['Darkbeast Paarl',     21464, 0x08],
  ['Witch of Hemwick',    21352, 0x80],
  ['Shadow of Yharnam',   22227, 0x80],
  ['Rom, Vacuous Spider', 22602, 0x80],
  ['One Reborn',          22352, 0x80],
  ['Martyr Logarius',     21977, 0x80],
  ['Amygdala',            22727, 0x80],
  ['Celestial Emissary',  21839, 0x08],
  ['Ebrietas',            21852, 0x80],
  ['Micolash',            22108, 0x3F],
  ["Mergo's Wet Nurse",   22102, 0x80],
  ['Ludwig',              22852, 0x80],
  ['Lady Maria',          22977, 0x80],
  ['Orphan of Kos',       23102, 0x80],
];
for (const [name, rel, deadBit] of bosses) {
  const off = flags + rel;
  const v = bytes[off];
  const state = (v & deadBit) ? 'DEAD ' : 'alive';
  console.log(`  ${state} 0x${v.toString(16).padStart(2,'0')} @+${rel}  ${name}`);
}
// Rom "mp" byte for reference
console.log(`  Rom mp byte @+2277 = 0x${bytes[flags+2277].toString(16)}`);
