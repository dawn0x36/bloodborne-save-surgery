# anchor-scan.py - locate the event-flag area base in a Bloodborne save
# (for saves where the FACE-chain formula has drifted: deep-progress characters)
#
# USAGE (IMPORTANT):
#   1. Edit pos_expect / neg_expect below to match THIS character's real progress:
#      - pos_expect: (rel, mask) pairs for bosses the character HAS killed
#      - neg_expect: (rel, mask) pairs for bosses NOT killed (negative anchors)
#      Use the boss flag ID table (references/format.md) to compute:
#        rel = bank(group) + suffix//8 , mask = 1 << (7 - suffix%8)
#      e.g. Gascoigne 12411800 -> group 12411 -> bank 21627, suffix 800 ->
#           byte 100 -> rel 21727, mask 0x80
#   2. python anchor-scan.py <savefile>
#   3. Feed the printed base to bb-flagtool.py via --base
#   The save's layout can drift again after gameplay; re-scan when in doubt.
import sys

# TEMPLATE - replace with this character's actual boss progress:
pos_expect = [
    (21727, 0x80),  # father_gascoigne 12411800
    (21602, 0x80),  # vicar_amelia 12401800
    (21477, 0x80),  # blood_starved_beast 12301800
    (21352, 0x80),  # witch_of_hemwick 12201800
    (21714, 0x08),  # cleric_beast 12411700
    (22227, 0x80),  # shadows_of_yharnam 12701800
    (22602, 0x80),  # rom 13201800
    (22352, 0x80),  # one_reborn 12801800
    (22102, 0x80),  # mergos_wet_nurse 12601800
    (21839, 0x08),  # celestial_emissary 12421700
    (21852, 0x80),  # ebrietas 12421800
    (22108, 0x3F),  # micolash 12601850
]
neg_expect = [
    (21977, 0x80),  # martyr_logarius
    (22852, 0x80),  # ludwig
    (22977, 0x80),  # lady_maria
    (23102, 0x80),  # orphan_of_kos
    (22727, 0x80),  # amygdala
]

def main():
    path = sys.argv[1]
    b = open(path, 'rb').read()
    best, best_score = None, None
    for base in range(0x8000, len(b) - 24000):
        score = 0
        for rel, mask in pos_expect:
            if base + rel >= len(b):
                score = -10**9; break
            if b[base + rel] & mask:
                score += 1
        if score == -10**9:
            continue
        for rel, mask in neg_expect:
            if base + rel < len(b) and (b[base + rel] & mask):
                score -= 2
        if best_score is None or score > best_score:
            best, best_score = base, score
    if best is not None:
        print(f'best flags base = 0x{best:X} (score {best_score}/{len(pos_expect)})')
        for rel, mask in pos_expect:
            print(f'  +{rel}: 0x{b[best+rel]:02X} (expect &0x{mask:02X})')
    else:
        print('no candidate found')

if __name__ == '__main__':
    main()
