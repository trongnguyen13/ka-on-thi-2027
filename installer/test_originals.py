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
    reviewed = Counter()
    audited = Counter()
    multi = set()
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
        assert data['edition'] == 28
        qs = data['qs']
        assert data['id'] == name and len(qs) == p['count'] == len(p['topics'])
        assert sum(bool(q['key']) for q in qs) == p['graded']
        assert sum(bool(q['explain']) for q in qs) == p['solutions']
        if p['graded'] == len(qs) == 22:
            assert [q['type'] for q in qs] == ['mc']*12 + ['tf']*4 + ['num']*6
            full += 1
        for q in qs:
            ref = (name, q['code'])
            assert ref not in keys and q['body'].strip(), ref
            keys[ref] = q['key']
            total += 1
            assert q['explain'].strip(), ref
            assert bool(q.get('verified')) != bool(q.get('audited')), ref
            if q.get('audited'):
                audited[q['type']] += 1
            if q['type'] == 'mc' and 'accept' in q:
                assert q['key'] in q['accept'] and len(set(q['accept'])) == 2, ref
                assert set(q['accept']) <= set('ABCD') and q['note'], ref
                multi.add(ref)
            if q.get('verified'):
                reviewed[q['type']] += 1
                assert q['explain'].strip(), ref
            if q['type'] == 'essay':
                assert not q['key'] and q['verified'] and q['reason'], ref
            else:
                assert re.fullmatch(formats[q['type']], q['key']), ref
                graded += 1
            for n in re.findall(r'⟨(\d+)⟩', q['body'] + q['explain'] + q.get('sourceSolution', '')):
                assert int(n) < len(data['pics']), ref
    assert (total, graded, full) == (5627, 5606, 250)
    assert audited == dict(mc=3042, tf=897, num=1466)
    assert len(multi) == 7 and ('M072', 'I.1') in multi
    assert keys['M016', 'III.2'] == '0.25'
    assert keys['M092', 'III.1'] == '5880'
    assert reviewed == dict(mc=30, tf=117, num=54, essay=21)
    assert keys['M178', 'III.5'] == '8.97'
    assert keys['M012', 'III.5'] == '11664'
    print(f'PASS {len(ids)} papers, {total} items, {graded} graded, {full} complete THPT papers')
    print('Audited', sum(audited.values()), dict(audited))
    print('Reviewed', sum(reviewed.values()), dict(reviewed))


if __name__ == '__main__':
    main()
