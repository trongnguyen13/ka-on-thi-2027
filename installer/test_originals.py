"""Check the published original math papers and both room catalogs."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def catalog(page):
    html = (ROOT / page).read_text('utf-8')
    data = html.split('const catalog=', 1)[1]
    return json.JSONDecoder().raw_decode(data)[0]


def main():
    papers = catalog('Kiem-tra.html')
    assert papers == catalog('De-goc.html')
    ids = {p['id'] for p in papers}
    assert len(papers) == len(ids) == 256
    assert ids == {f.stem for f in (ROOT / 'De-Toan').glob('*.js')}
    formats = {'mc': '[ABCD]', 'tf': '[ĐS]{4}', 'num': r'-?\d+(?:\.\d+)?'}
    held = json.loads((ROOT / 'installer/held-math.txt').read_text('utf-8'))
    assert len(held) == 223 and set(held) <= ids
    assert sum(map(len, held.values())) == 479
    types = Counter()
    keys = {}
    total = graded = full = 0
    for p in papers:
        name = p['id']
        assert re.fullmatch(r'M\d{3}B?', name)
        raw = (ROOT / 'De-Toan' / (name + '.js')).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == p['sha'], name
        prefix = b'window.KA_PAPER='
        assert raw.startswith(prefix) and raw.endswith(b';\n')
        data = json.loads(raw[len(prefix):-2])
        assert data['edition'] == p.get('edition', 29) in (29, 31)
        qs = data['qs']
        assert data['id'] == name and len(qs) == p['count'] == len(p['topics'])
        assert sum(bool(q['key']) for q in qs) == p['graded']
        assert sum(bool(q['explain']) for q in qs) == p['solutions']
        assert [q['code'] for q in qs if q['type'] == 'held'] == held.get(name, []), name
        assert p['held'] == len(held.get(name, []))
        assert p['solutions'] + p['held'] == p['count']
        if p['graded'] == len(qs) == 22:
            assert [q['type'] for q in qs] == ['mc']*12 + ['tf']*4 + ['num']*6
            full += 1
        used = set()
        for i, q in enumerate(qs):
            ref = (name, q['code'])
            assert ref not in keys, ref
            keys[ref] = q['key']
            total += 1
            types[q['type']] += 1
            if q['type'] == 'held':
                assert q == dict(code=q['code'], type='held', body='', key='', note='',
                                 reason='Chờ giáo viên duyệt', explain='', tags=[]), ref
                assert p['topics'][i] == []
                continue
            if ref == ('M146', 'III.21'):
                assert '6√391/25' in q['explain'] and '84√2/25' not in q['explain']
            if ref == ('M094', 'II.4'):
                assert 't ∈ ℝ' in q['body']
            if ref == ('M258', 'Tự luận.3'):
                assert '(J)' in q['body'] and '490 J' in q['explain']
            assert q['explain'].strip() and q['body'].strip(), ref
            assert bool(q.get('verified')) != bool(q.get('audited')), ref
            assert not q.get('note') and not q.get('accept') and not q.get('changed'), ref
            if q['type'] == 'essay':
                assert not q['key'] and q['verified'] and q['reason'], ref
            else:
                assert re.fullmatch(formats[q['type']], q['key']), ref
                graded += 1
            for n in re.findall(r'⟨(\d+)⟩', q['body'] + q['explain'] + q.get('sourceSolution', '')):
                assert int(n) < len(data['pics']), ref
                used.add(int(n))
        assert used == set(range(len(data['pics']))), name
    assert (total, graded, full) == (5627, 5127, 31)
    assert types == dict(mc=2973, tf=818, num=1336, essay=21, held=479)
    assert not keys['M242', 'II.3'] and not keys['M002', 'II.1']
    assert not keys['M072', 'II.3'] and not keys['M047', 'III.1']
    assert sum(bool(p.get('newHeld')) for p in papers) == 24
    assert keys['M178', 'III.5'] == '8.97'
    print(f'PASS {len(ids)} papers, {total} slots, {graded} graded, {full} complete THPT papers')
    print('Types', dict(types))


if __name__ == '__main__':
    main()
