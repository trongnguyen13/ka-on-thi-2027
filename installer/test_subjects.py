"""Check both catalogs, item layout, assets and quarantined questions."""
import base64
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = {'V': 'Van', 'A': 'Anh', 'S': 'Su', 'D': 'Dia'}


def catalog(file):
    html = (ROOT / file).read_text('utf8')
    papers = json.JSONDecoder().raw_decode(html.split('const additional=', 1)[1])[0]
    commit = re.search(r'raw\.githubusercontent\.com/trongnguyen13/ka-on-thi-2027/([a-f0-9]{40})/', html)[1]
    assert len(set(commit)) > 1
    return papers, commit


def main():
    papers, revision = catalog('De-goc.html')
    assert (papers, revision) == catalog('Kiem-tra.html')
    assert Counter(p['id'][0] for p in papers) == dict(V=50, A=172, S=152, D=42)
    held = json.loads((ROOT/'installer/held-subjects.txt').read_text('utf8'))
    ids = {p['id'] for p in papers}
    assert len(ids) == len(papers) and set(held) <= ids
    for code, folder in FOLDERS.items():
        files = (ROOT/('De-'+folder)).glob('*.js')
        assert {f.stem for f in files} == {pid for pid in ids if pid.startswith(code)}
    totals = Counter()
    for p in papers:
        pid = p['id']
        subject = pid[0]
        assert re.fullmatch('[VASD][0-9]{3}', pid)
        data = (ROOT/('De-'+FOLDERS[subject])/(pid+'.js')).read_bytes()
        assert hashlib.sha256(data).hexdigest() == p['sha'], pid
        prefix = b'window.KA_PAPER='
        assert data.startswith(prefix) and data.endswith(b';\n')
        doc = json.loads(data[len(prefix):-2])
        assert all(doc[k] == p[k] for k in ['title', 'id', 'minutes', 'edition'])
        assert p['edition'] == 32 and 15 <= p['minutes'] <= 120
        qs = doc['qs']
        assert len(qs) == p['count'] == len({q['code'] for q in qs})
        assert [q['code'] for q in qs if q['type']=='held'] == held.get(pid, []), pid
        assert len(held.get(pid, [])) == p['held']
        assert sum(bool(q['key']) for q in qs) == p['graded']
        assert p['standard'] == (subject in 'SD' or pid.startswith(('A2','A3')))
        layout = ['mc']*(24 if subject=='S' else 18) + ['tf']*4 + ['num']*6
        if p['standard']:
            if subject=='A':
                layout = ['mc']*40
                assert [q['code'] for q in qs]==[str(i) for i in range(1,41)]
                assert all(q['type']=='held' or (q['group'] and q['first'] and len(q['options'])==4) for q in qs)
                for q in qs:
                    if q['type']!='held':
                        start = qs[int(q['first'])-1]
                        assert start['reading'] and start['group']==q['group']
            assert p['count'] == (40 if subject=='A' else 28) and p['minutes'] == {'S024':45,'S143':60}.get(pid,50)
        if subject == 'V':
            assert p['count']==7 and bool(doc.get('passage')) == (p['held']<7)
        if pid.startswith('A1'):
            assert p['count']==30 and p['minutes']==15
        for i, q in enumerate(qs):
            t, a = q['type'], q['key']
            ref = pid, q['code']
            totals[t] += 1
            if t=='held':
                assert q == dict(type=t,code=q['code'],body='',key='',note='',explain='',
                                 tags=[],reason='Chờ giáo viên duyệt'), ref
                continue
            assert t in ('mc','num','tf','essay') and q['body'].strip() and q['explain'].strip(), ref
            assert not {'independent','sourceKey','source','record'} & set(q)
            if p['standard']:
                assert t == layout[i], ref
            if t=='mc':
                opts = q['options']
                assert 2<=len(opts)<=5 and len(set(opts))==len(opts) and all(opts), ref
                assert a in list('ABCDE'[:len(opts)]), ref
                assert q.get('weight',.25)==(1 if subject=='A' and not p['standard'] else .25)
            elif t=='tf':
                assert re.fullmatch('[ĐS]{4}', a), ref
                assert all('\n'+letter+') ' in q['body'] for letter in 'abcd'), ref
            elif t=='num':
                assert re.fullmatch(r'-?\d+(\.\d+)?',a) and q['weight']==.25, ref
            else:
                assert not a and subject in 'VA', ref
        text = json.dumps([qs,doc.get('passage','')], ensure_ascii=False)
        assert '{{img:' not in text and '[IMG]' not in text and '\ufffd' not in text
        assert {int(n) for n in re.findall('⟨([0-9]+)⟩',text)} == set(range(len(doc['pics']))),pid
        for kind,w,h,image in doc['pics']:
            raw = base64.b64decode(image,validate=True)
            assert kind==2 and raw.startswith(b'\x89PNG\r\n\x1a\n')
            assert (w,h)==struct.unpack('>II',raw[16:24])
    assert totals == dict(mc=10525, tf=501, num=228, essay=287, held=1056)
    assert sum(p['count']>p['held'] for p in papers)==388
    assert sum(p['standard'] and not p['held'] for p in papers)==167
    mock = [p for p in papers if p['id'].startswith(('A2','A3'))]
    assert len(mock)==156 and all(p['standard'] and p['graded']==40 and not p['held'] for p in mock)
    assert 'I.4' in held['V040'] and 'II.4' in held['S026']
    assert '128' in held['A101'] and 'III.6' in held['D018']
    print('PASS', len(ids), revision, dict(totals))


if __name__ == '__main__':
    main()
