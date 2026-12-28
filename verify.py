"""Reproduce the two scorecard rows, with no network or third-party dependencies."""
import csv
from collections import defaultdict
from datetime import date
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

def read(file):
    with Path(__file__).with_name(file).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def amount(value):
    return str(value.quantize(D('0.01'), rounding=ROUND_HALF_UP))

def ratio(numerator, denominator):
    return amount(numerator / denominator) if denominator else None

def summarize(rows):
    seen = set()
    totals = defaultdict(lambda: [D(0), D(0), D(0)])
    for row in rows:
        day = date.fromisoformat(row['date'])
        key = (day, row['platform'], row['account_id'], row['campaign_id'])
        if key in seen or row['currency'] != 'USD':
            raise ValueError(f'Check duplicate or currency at {key}')
        seen.add(key)
        for i, field in enumerate(('spend', 'purchases', 'purchase_value')):
            totals[row['platform']][i] += D(row[field])
    for platform, (spend, purchases, value) in sorted(totals.items()):
        yield dict(platform=platform, spend=amount(spend), purchases=str(purchases),
                   purchase_value=amount(value), cpa=ratio(spend, purchases),
                   roas=ratio(value, spend))

if __name__ == '__main__':
    rows = read('campaigns.csv')
    actual = list(summarize(rows))
    if actual != read('expected.csv'):
        raise SystemExit(f'Expected different totals. Calculated {actual}')
    for row in actual:
        print(row)
