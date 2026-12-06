#!/usr/bin/env python3
"""Summarize a complete UC_VI_TRACE_FILE capture; times are host CPU events."""
import argparse
import csv
import json
from collections import Counter


def analyze(path, start=0.0, end=float('inf')):
    fields = ['seq', 'ns', 'event', 'retrace', 'address', 'other', 'generation', 'latest', 'link', 'ok']
    with open(path, newline='', encoding='ascii') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != fields:
            raise ValueError('unexpected trace header')
        rows = []
        for row in reader:
            if None in row or any(row[k] is None for k in fields):
                raise ValueError('incomplete trace row')
            rows.append({k: row[k] if k == 'event' else int(row[k]) for k in fields})
    last_ns = -1
    last_requests = {}
    for i, row in enumerate(rows, 1):
        if row['seq'] != i or row['ns'] < last_ns:
            raise ValueError('trace has dropped or out-of-order events; capture again')
        last_ns = row['ns']
        if row['event'] == 'request':
            last_requests[row['retrace']] = row
    copies, selections, counts = {}, {}, Counter()
    prev_gen = prev_latest = 0
    examples = []
    for row in rows:
        event = row['event']
        if event == 'copy':
            copies[row['address']] = row['generation']
        elif event == 'select':
            # Renderer owns the map; all earlier copy records are already visible.
            selections[row['seq']] = (row, dict(copies))
        elif event == 'swap':
            selection = selections.pop(row['link'], None)
            if not row['ok']:
                continue
            gen, latest = row['generation'], row['latest']
            inside = start <= row['ns']/1e9 < end
            if inside:
                counts['successful_swaps'] += 1
                if not gen:
                    counts['empty'] += 1
                elif gen == prev_gen:
                    counts['repeats'] += 1
                    if latest == prev_latest:
                        counts['repeat_no_copy'] += 1
                    else:
                        counts['repeat_new_copy'] += 1
                        if selection:
                            sel, ready = selection
                            final = last_requests.get(sel['retrace'])
                            # Only infer a candidate from the final observed address
                            # write of the same retrace, not a transient halfword.
                            if (sel['other'] == sel['retrace'] and final
                                    and final['seq'] > sel['seq']
                                    and final['address'] != sel['address']
                                    and ready.get(final['address'], 0) > gen):
                                counts['repeat_late_ready_request'] += 1
                                if len(examples) < 10:
                                    examples.append(dict(retrace=sel['retrace'], selected=sel['address'],
                                        requested_later=final['address'], selected_generation=gen,
                                        ready_generation=ready[final['address']],
                                        select_to_final_request_ms=(final['ns']-sel['ns'])/1e6))
                else:
                    counts['changed'] += 1
            prev_gen, prev_latest = gen, latest
    return {'events': len(rows), 'counts': dict(counts), 'late_request_examples': examples,
            'note': 'Late-ready candidates are correlation, not proof of correct scanout timing. Full run may include menus.'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv')
    p.add_argument('--start-sec', type=float, default=0.0)
    p.add_argument('--end-sec', type=float, default=float('inf'))
    a = p.parse_args()
    print(json.dumps(analyze(a.csv, a.start_sec, a.end_sec), indent=2))
