"""Derive the native updaters' index from the browser's pinned catalogs."""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / 'ChatGPT/De-goc.txt'
FOLDERS = dict(M='Toan', V='Van', A='Anh', S='Su', D='Dia')


def index(page):
    html = (ROOT / page).read_text('utf8')
    revision, = re.findall(r'raw\.githubusercontent\.com/trongnguyen13/ka-on-thi-2027/([a-f0-9]{40})/', html)
    rows = {}
    for field in ('catalog', 'additional'):
        for item in json.JSONDecoder().raw_decode(html.split('const '+field+'=', 1)[1])[0]:
            pid = item['id']
            assert re.fullmatch(r'M[0-9]{3}B?|[VASD][0-9]{3}', pid)
            name = f'De-{FOLDERS[pid[0]]}/{pid}.js'
            assert name not in rows
            rows[name] = item['sha']
    return revision, rows


def main():
    revision, rows = index('Kiem-tra.html')
    assert (revision, rows) == index('De-goc.html')
    assert set(rows) == {f.relative_to(ROOT).as_posix() for f in ROOT.glob('De-*/*.js')}
    for name, digest in rows.items():
        f = ROOT / name
        assert 0 < f.stat().st_size <= 12000000 and hashlib.sha256(f.read_bytes()).hexdigest() == digest, name
    data = (revision+'\n'+''.join(f'{rows[n]}  {n}\n' for n in sorted(rows))).encode('ascii')
    if sys.argv[1:] == ['--write']:
        INDEX.write_bytes(data)
    assert INDEX.read_bytes() == data, 'Refresh with python installer/paper_index.py --write'
    print('PASS offline index', len(rows), revision)


if __name__ == '__main__':
    main()
