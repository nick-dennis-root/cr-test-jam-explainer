#!/usr/bin/env python3
"""Build the public snapshot from a locally downloaded Scenarios CSV."""
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

STATES = {'Ohio': 'OH', 'Illinois': 'IL', 'Virginia': 'VA', 'California': 'CA', 'Florida': 'FL', 'Connecticut': 'CT', 'New Jersey': 'NJ', 'Georgia': 'GA', 'Hawaii': 'HI', 'Alaska': 'AK'}
SENSITIVE = re.compile(r'@|https?://|(?i:password|token|signature|x-amz-|partner-testing|joinroot\.com)|\b\d{3}[-.]\d{3}[-.]\d{4}\b')


def snapshot(rows, timestamp):
    if len(rows) < 4 or len(rows[3]) < 9 or [rows[3][i].strip() for i in (0, 1, 4, 8)] != ['ID', 'Scenario', 'PT status', 'Notes']:
        raise ValueError('Scenarios headers changed; inspect the column mapping')
    scenarios = []
    for number, row in enumerate(rows, 1):
        if not row or not re.fullmatch(r'S-\d+', row[0].strip()):
            continue
        if len(row) < 9 or 'Expected:' not in row[8]:
            raise ValueError(f'Row {number}: missing expected result')
        expected = row[8].split('Expected:', 1)[1]
        for marker in ('Fixture/blocker:', '\nSetup:', '\nReadiness (', '\nSource at', '\nSource conflict:'):
            expected = expected.split(marker, 1)[0]
        expected = expected.strip()
        title, status = row[1].strip(), row[4].strip()
        if not expected or SENSITIVE.search(title + ' ' + expected + ' ' + status):
            raise ValueError(f'Row {number}: missing or potentially sensitive public text; inspect before publication')
        text = (title + ' ' + expected).lower()
        state_source = title + ' ' + expected + ' ' + row[8]
        states = [code for name, code in STATES.items() if re.search(r'\b' + re.escape(name) + r'\b', state_source, re.IGNORECASE) or re.search(r'\b' + code + r'\b', state_source)]
        plans = []
        plan_text = re.sub(r'\b(?:no|without)\s+(?:a\s+)?(?:monthly|paid-in-full|full-term|full term)(?:\s+option)?', '', text)
        if 'monthly' in plan_text:
            plans.append('Monthly')
        if 'full-term' in plan_text or 'full term' in plan_text or 'paid-in-full' in plan_text:
            plans.append('Full term')
        cases = []
        case_text = re.sub(r'\b(?:no|false|not a|without|never)\s+(?:false\s+|genuine\s+)?refund\b', '', text)
        for name, terms in [('Refund', ('refund',)), ('Due today', ('due today', 'charge', 'paid')), ('$0 due', ('$0', 'zero')), ('Overdue / unpaid', ('overdue', 'unpaid', 'previous policy charge')), ('Payment problem', ('decline', 'rejection', 'processing', 'partial bind'))]:
            if any(re.search(r'(?<!\w)' + re.escape(term) + r'(?!\w)', case_text) for term in terms):
                cases.append(name)
        scenarios.append({'id': row[0].strip(), 'title': title, 'status': status, 'expected': expected, 'row': number, 'states': states, 'plans': plans, 'cases': cases})
    if not scenarios:
        raise ValueError('No scenario rows found')
    return {'asOf': timestamp, 'scenarios': scenarios}


def main():
    if len(sys.argv) != 3:
        raise SystemExit('Usage: python3 scripts/snapshot.py <Scenarios.csv> <output.json>')
    with open(sys.argv[1], encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    captured_at = datetime.fromtimestamp(Path(sys.argv[1]).stat().st_mtime, ZoneInfo('America/Chicago'))
    result = snapshot(rows, captured_at.isoformat(timespec='seconds'))
    Path(sys.argv[2]).write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Wrote {len(result['scenarios'])} rows; inspect the output before publishing.")


if __name__ == '__main__':
    main()
