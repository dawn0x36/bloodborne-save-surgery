#!/usr/bin/env python3
# bb-flagtool.py v2 - Bloodborne save event-flag converter & patcher (self-anchoring)
# Knowledge base:
#   flag ID -> group=ID//1000, suffix=ID%1000 -> byte=suffix//8, bit=7-(suffix%8) (MSB-first)
#   save flag area = 125-byte banks, one per event-flag group, ascending group order
#   map-bank rel offsets (from area base) verified against 20 boss flags:
#     12101@21002 12111@21127 12201@21252 12301@21377 12401@21502 12411@21627
#     12421@21752 12501@21877 12601@22002 12701@22127 12801@22252 12901@22377
#     13201@22502 13301@22627 13401@22752 13501@22877 13601@23002
#   Anchoring: bank-fingerprint scan (known map-bank offsets + boss flag bits),
#   robust against save-layout drift that breaks the old FACE-chain formula.
import sys

MAP_BANKS = {
    12101: 21002, 12111: 21127, 12201: 21252, 12301: 21377, 12401: 21502,
    12411: 21627, 12421: 21752, 12501: 21877, 12601: 22002, 12701: 22127,
    12801: 22252, 12901: 22377, 13201: 22502, 13301: 22627, 13401: 22752,
    13501: 22877, 13601: 23002,
}
BOSS_FLAGS = {
    'cleric_beast': 12411700, 'father_gascoigne': 12411800, 'vicar_amelia': 12401800,
    'blood_starved_beast': 12301800, 'witch_of_hemwick': 12201800,
    'shadows_of_yharnam': 12701800, 'rom': 13201800, 'one_reborn': 12801800,
    'martyr_logarius': 12501800, 'amygdala': 13301800, 'celestial_emissary': 12421700,
    'ebrietas': 12421800, 'micolash': 12601850, 'mergos_wet_nurse': 12601800,
    'gehrman': 12101800, 'moon_presence': 12101850, 'ludwig': 13401800,
    'living_failures': 13501850, 'lady_maria': 13501800, 'orphan_of_kos': 13601800,
    'laurence': 13401850,
}
# fingerprint: (rel, mask) pairs with STRUCTURE signature: byte density of map banks
FINGERPRINT = [(21727, 0x80), (21602, 0x80), (21477, 0x80), (21352, 0x80),
               (21714, 0x08), (21839, 0x08), (21852, 0x80)]

def flag_math(fid):
    group, suffix = divmod(fid, 1000)
    byte, bit = divmod(suffix, 8)
    return group, suffix, byte, (1 << (7 - bit))

EARLY = [(21714,0x08),(21727,0x80),(21602,0x80),(21477,0x80),(21352,0x80),
         (21839,0x08),(21852,0x80),(22227,0x80)]           # cleric..shadows
LATE  = [(22602,0x80),(22102,0x80),(22108,0x3F),(21102,0x80),(21108,0x20),
         (22852,0x80),(22983,0x20),(22977,0x80),(23102,0x80),(22858,0x20),
         (22352,0x80),(21977,0x80),(22727,0x80)]           # rom..amygdala

def anchor(b):
    """vote anchor: early-boss bits reward, late-boss bits penalize; the true
    base maximizes (progress-dependent but always dominant over shifts)."""
    best, best_score = None, -10**9
    for base in range(0x8000, len(b) - 24000):
        score = 0
        for rel, mask in EARLY:
            if b[base + rel] & mask and b[base + rel] != 0xFF: score += 2
        for rel, mask in LATE:
            if b[base + rel] & mask and b[base + rel] != 0xFF: score -= 2
        if score > best_score:
            best, best_score = base, score
    return best
def flag_math(fid):
    group, suffix = divmod(fid, 1000)
    byte, bit = divmod(suffix, 8)
    return group, suffix, byte, (1 << (7 - bit))

def anchor(b):
    """structural anchor: the map-bank window (21002..23150) is a sparse bitmap
    (density 0.5%-35%, no long FF runs). Scan base by windowed density."""
    W0, W1 = 21002, 23150
    step = 8
    n_samples = (W1 - W0) // step
    best, best_err = None, None
    for base in range(0x8000, len(b) - 24000):
        nz = 0; ff_run = 0; max_run = 0
        for rel in range(W0, W1, step):
            v = b[base + rel]
            if v:
                nz += 1
                if v == 0xFF:
                    ff_run += 1
                    if ff_run > 2: max_run = 99; break
                else:
                    ff_run = 0
        if max_run == 99:
            continue
        density = nz / n_samples
        if 0.005 <= density <= 0.35:
            err = abs(density - 0.15)
            if best_err is None or err < best_err:
                best, best_err = base, err
    return best
def flag_math(fid):
    group, suffix = divmod(fid, 1000)
    byte, bit = divmod(suffix, 8)
    return group, suffix, byte, (1 << (7 - bit))

def anchor(b):
    """two-stage: coarse sparse scan, then strict fingerprint validation"""
    samples = sorted(MAP_BANKS[g] + 100 for g in MAP_BANKS)
    candidates = []
    for base in range(0x8000, len(b) - 24000, 1):
        score = 0
        for rel in samples:
            v = b[base + rel]
            if v == 0xFF: score -= 4
            elif v: score += 2
            else: score += 1
        if score > 10:
            hits = sum(1 for rel, mask in FINGERPRINT
                       if (b[base + rel] & mask) and b[base + rel] != 0xFF)
            if hits >= 3:
                candidates.append((hits * 100 + score, base))
    if not candidates:
        return None
    candidates.sort(reverse=True)
    return candidates[0][1]

def resolve(fid, base):
    group, suffix, byte, mask = flag_math(fid)
    if group not in MAP_BANKS:
        return None
    return MAP_BANKS[group] + byte, mask

def main():
    if len(sys.argv) < 3:
        print('usage: bb-flagtool.py <savefile> <flagid|bossname> [--set|--clear|--info|--all]')
        sys.exit(0)
    path, key = sys.argv[1], sys.argv[2]
    op = sys.argv[3] if len(sys.argv) > 3 else '--info'
    b = bytearray(open(path, 'rb').read())
    import os
    manual = None
    for i, a in enumerate(sys.argv):
        if a == '--base' and i + 1 < len(sys.argv):
            manual = int(sys.argv[i+1], 0)
    base = manual if manual is not None else anchor(b)
    if base is None:
        sys.exit('flag-area anchor not found (fingerprint scan failed)')
    print(f'flag-area base: 0x{base:X}')
    if key == '--all' or key == 'all':
        for name, fid in sorted(BOSS_FLAGS.items(), key=lambda kv: kv[1]):
            r = resolve(fid, base)
            if not r:
                print(f'  {name:22} flag {fid} (global/unmapped)')
                continue
            rel, mask = r
            val = b[base + rel]
            print(f'  {name:22} {"DEAD " if val & mask else "alive"} 0x{val:02X} @+{rel}')
        return
    fid = int(key) if key.isdigit() else BOSS_FLAGS.get(key)
    if fid is None:
        sys.exit(f'unknown name: {key}')
    group, suffix, byte, mask = flag_math(fid)
    print(f'flag {fid}: group={group} suffix={suffix} byte={byte} mask=0x{mask:02X}')
    r = resolve(fid, base)
    if not r:
        print('  global group: bank position not mapped yet')
        return
    rel, _ = r
    addr = base + rel
    val = b[addr]
    print(f'  save +{rel} (0x{addr:X}) = 0x{val:02X} [{"SET" if val & mask else "clear"}]')
    if op == '--set':
        b[addr] = val | mask
        open(path, 'wb').write(b)
        print(f'  -> SET (now 0x{b[addr]:02X})')
    elif op == '--clear':
        b[addr] = val & (0xFF ^ mask)
        open(path, 'wb').write(b)
        print(f'  -> CLEARED (now 0x{b[addr]:02X})')

if __name__ == '__main__':
    main()
