'Allocate aggregate fictional requisition workload against team capacity using explicit input order and integer effort units.'
import argparse, json, re, math, unicodedata, hashlib, struct
from pathlib import Path
from collections import Counter, defaultdict
from decimal import Decimal

def require(ok, message='invalid input'):
    if not ok: raise ValueError(message)

def fields(x, keys):
    require(isinstance(x, dict) and set(x) == set(keys.split()), 'invalid fields')
    return x

def rows(x, limit=10000):
    require(isinstance(x, list) and len(x) <= limit, 'invalid list')
    return x

def integer(x, low=0, high=10**12):
    require(type(x) is int and low <= x <= high, 'invalid integer')
    return x

def label(x):
    require(isinstance(x, str) and 0 < len(x) <= 128 and not any(unicodedata.category(c).startswith('C') for c in x), 'invalid label')
    return x

def unique_pairs(pairs):
    out = {}
    for k,v in pairs:
        require(k not in out, 'duplicate JSON key')
        out[k] = v
    return out

def reject_constant(value):
    raise ValueError('nonfinite constant')

def parse_json(data):
    return json.loads(data, object_pairs_hook=unique_pairs, parse_constant=reject_constant)


def analyze(p):
    fields(p,'capacity requisitions'); capacity=integer(p['capacity']); remaining=capacity; seen=set(); allocation=[]
    for r in rows(p['requisitions']):
        fields(r,'id effort'); n=label(r['id']); require(n not in seen); seen.add(n); effort=integer(r['effort']); a=min(effort,remaining); remaining-=a; allocation.append({'id':n,'allocated':a,'unfilled':effort-a})
    return {'remaining':remaining,'allocated':capacity-remaining,'requisitions':allocation}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    args=parser.parse_args()
    try:
        require(args.input.is_file(), 'regular file required')
        with args.input.open('rb') as stream: data=stream.read(2_000_001)
        require(len(data)<=2_000_000, 'input too large')
        print(json.dumps(analyze(parse_json(data)), indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError):
        parser.exit(2, 'Invalid input\n')

if __name__=='__main__': main()
