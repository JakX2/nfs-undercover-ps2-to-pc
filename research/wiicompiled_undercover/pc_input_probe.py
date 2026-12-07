#!/usr/bin/env python3
"""Owner-local WiiKit symbol inventory for controller context research."""
import argparse
import csv
import re
from pathlib import Path

RULES = (
    (100, r'gameflow|flowmanager|flowstate|gamestate|gamemode'),
    (90, r'pause|unpause|resume(game|race)|start(race|game)|endrace'),
    (80, r'actionmap|inputaction|actionqueue|inputcontext|actioncontext'),
    (70, r'inputmanager|iomodule|gamedevice|joystick|pollinput|polldevice'),
    (60, r'freeroam|free.?drive|racestate|raceflow|frontend|femanager'),
)
TRANSITION = re.compile(r'set|change|enter|leave|exit|start|stop|pause|resume|switch|transition|update|poll', re.I)
NOISE = re.compile(r'alloc|destroy|destruct|operator new|operator delete|render|texture|sound|music|animation', re.I)


def candidates(path):
    result = {}
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t')
        if not {'addr', 'size', 'section', 'name', 'demangled'} <= set(reader.fieldnames or []):
            raise ValueError('unexpected WiiKit symbols.tsv header')
        for row in reader:
            if row['section'] != '.text':
                continue
            addr = int(row['addr'], 16)
            if not 0x80000000 <= addr < 0x81800000 or addr % 4 or int(row['size']) <= 0:
                continue
            name = row['demangled'] or row['name']
            if NOISE.search(name):
                continue
            score = max((weight for weight, pat in RULES if re.search(pat, name, re.I)), default=0)
            if not score:
                continue
            score += 15 if TRANSITION.search(name) else 0
            item = (score, addr, name)
            if addr not in result or (score, name) > (result[addr][0], result[addr][2]):
                result[addr] = item
    return sorted(result.values(), key=lambda item: (-item[0], item[1]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('symbols', type=Path)
    parser.add_argument('--limit', type=int, default=24)
    parser.add_argument('--addresses-only', action='store_true')
    args = parser.parse_args()
    if not 1 <= args.limit <= 32:
        parser.error('--limit must be 1..32')
    rows = candidates(args.symbols)[:args.limit]
    if not rows:
        parser.error('no named candidate functions; inspect original symbol map')
    if args.addresses_only:
        print(';'.join(f'{addr:08X}' for _, addr, _ in rows))
    else:
        for score, addr, name in rows:
            print(f'{addr:08X}\t{score}\t{name}')


if __name__ == '__main__':
    main()
