"""Rebuild the public KA catalogs from data packets. Never execute uploaded JS."""
import argparse
import base64
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'installer'))
from paper_index import FOLDERS

SUBJECTS = dict(M='Toán', V='Ngữ văn', A='Tiếng Anh', S='Lịch sử', D='Địa lí')
PAGES = ('De-goc.html', 'Kiem-tra.html')
HELD = ('installer/held-math.txt', 'installer/held-subjects.txt')
INDEX = 'ChatGPT/De-goc.txt'
LIST = 'Danh-muc-de.md'
PIN = re.compile(r'(raw\.githubusercontent\.com/trongnguyen13/ka-on-thi-2027/)([a-f0-9]{40})/')
PREFIX = b'window.KA_PAPER='
MATH = ['mc']*12 + ['tf']*4 + ['num']*6
LAYOUTS = {'A':['mc']*40, 'S':['mc']*24+['tf']*4, 'D':['mc']*18+['tf']*4+['num']*6}


def require(valid, message):
    if not valid:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj)==len(pairs), 'Trùng trường JSON')
    return obj


def packet(raw):
    require(0 < len(raw) <= 12_000_000, 'Tệp đề rỗng hoặc quá 12 MB')
    data = raw.rstrip(b' \r\n\t')
    require(data.startswith(PREFIX) and data.endswith(b';'), 'Cần đúng dạng window.KA_PAPER={...};')
    doc = json.loads(data[len(PREFIX):-1].decode('utf8'), object_pairs_hook=unique,
                     parse_constant=lambda n: require(False, 'Số không hợp lệ '+n))
    require(isinstance(doc, dict), 'Cần một đối tượng JSON')
    return doc


def check_question(q, subject):
    kind = q['type']
    key = q['key']
    require(isinstance(key,str) and isinstance(q['tags'],list)
            and all(isinstance(t,str) for t in q['tags']), 'Sai đáp án hoặc thẻ chủ đề')
    require(isinstance(q['body'],str) and isinstance(q['explain'],str), 'Sai nội dung hoặc giải thích')
    if kind == 'held':
        require(not any((key,q['body'],q['explain'],q['tags'],q.get('options'))),
                'Câu chờ duyệt phải ẩn nội dung và đáp án')
        return
    require(q['body'].strip() and q['explain'].strip(), 'Thiếu câu hỏi hoặc giải thích')
    if kind == 'mc':
        opts = q.get('options')
        if opts is not None or subject != 'M':
            require(isinstance(opts,list) and 2 <= len(opts) <= 5
                    and all(isinstance(o,str) and o.strip() for o in opts)
                    and len(set(opts)) == len(opts), 'Phương án không hợp lệ')
        letters = 'ABCDE'[:len(opts) if opts else 4]
        require(len(key)==1 and key in letters, 'Đáp án ngoài các phương án')
    elif kind == 'tf':
        require(re.fullmatch('[ĐS]{4}',key), 'Cần 4 ý Đ/S')
    elif kind == 'num':
        require(re.fullmatch(r'-?[0-9]+(?:\.[0-9]+)?',key), 'Sai đáp án số')
    elif kind == 'essay':
        require(not key and isinstance(q.get('reason'),str), 'Sai cấu trúc tự luận')
    else:
        raise ValueError('Sai dạng câu hỏi')
    if 'weight' in q:
        require(type(q['weight']) in (int,float) and 0 < q['weight'] <= 10, 'Sai trọng số')


def describe(code, raw, previous, old_held):
    doc = packet(raw)
    subject = code[0]
    require(doc['id']==code, 'Mã trong tệp không khớp tên tệp')
    require(type(doc['edition']) is int and doc['edition']>0, 'Sai edition')
    qs = doc['qs']
    require(isinstance(qs,list) and qs, 'Không có câu hỏi')
    seen = set()
    for q in qs:
        label = q['code']
        require(isinstance(label,str) and label.strip() and label not in seen, f'Mã câu trống hoặc trùng {label}')
        seen.add(label)
        try:
            check_question(q, subject)
        except (KeyError,TypeError,ValueError) as err:
            raise ValueError(f'Câu {label} · {err}') from err
    groups = {}
    for q in qs:
        if not any(k in q for k in ('first','reading','group')):
            continue
        require(q['type']!='held' and isinstance(q.get('group'),str) and q['group'].strip(),
                'Thiếu nhóm ngữ liệu hoặc câu đang chờ duyệt')
        if 'reading' in q:
            require(q.get('first')==q['code'] and isinstance(q['reading'],str) and q['reading'].strip(),
                    'Sai ngữ liệu đầu nhóm')
            groups[q['code']] = q['group']
        require(groups.get(q.get('first'))==q['group'], 'Không tìm thấy ngữ liệu chung')
    pics = doc['pics']
    require(isinstance(pics,list), 'Thiếu danh sách hình')
    for kind,width,height,encoded in pics:
        require(kind in (0,1,2) and all(type(n) is int and n>0 for n in (width,height)),
                'Sai thông số hình')
        require(base64.b64decode(encoded,validate=True), 'Hình trống')
    text = json.dumps([qs,doc.get('passage','')],ensure_ascii=False)
    require(all(int(n)<len(pics) for n in re.findall('⟨([0-9]+)⟩',text)), 'Tham chiếu hình không tồn tại')
    title = doc.get('title',previous.get('title',f"Đề {SUBJECTS[subject]} {code}"))
    require(isinstance(title,str) and title.strip() and len(title.splitlines())==1, 'Tên đề không hợp lệ')
    minutes = doc.get('minutes',previous.get('minutes',{'M':90,'V':120}.get(subject,50)))
    require(type(minutes) is int and 1 <= minutes <= 360, 'Thời lượng không hợp lệ')
    digest = hashlib.sha256(raw).hexdigest()
    held = [q['code'] for q in qs if q['type']=='held']
    graded = sum(bool(q['key']) for q in qs)
    kinds = [q['type'] for q in qs]
    if subject=='M':
        row = dict(id=code,title=title,count=len(qs),graded=graded,
                   topics=[q['tags'] for q in qs], solutions=sum(bool(q['explain']) for q in qs),
                   sha=digest,held=len(held))
        if previous.get('newHeld') or (previous and set(held)-set(old_held)):
            row['newHeld'] = True
        if doc['edition']!=29:
            row['edition'] = doc['edition']
        if minutes!=90:
            row['minutes'] = minutes
        # A shorter exercise must never appear as a complete 10-point exam.
        if code!='M146' and (len(qs) not in (21,22) or (len(qs)==22 and not held and kinds!=MATH)):
            row.update(format='practice', standard=False)
    else:
        layout = LAYOUTS.get(subject,[])
        standard = len(kinds)==len(layout) and all(k in (t,'held') for k,t in zip(kinds,layout))
        if standard and subject=='A':
            standard = minutes==50 and all(q['type']=='held' or
                (len(q['options'])==4 and q.get('weight')==0.25) for q in qs)
        if standard:
            standard = all(q['type']=='held' or q.get('weight',0.5 if q['type']=='num' else 0.25)==0.25
                           for q in qs)
        fmt = 'writing' if subject=='V' else 'exam' if standard else 'practice'
        row = dict(id=code,edition=doc['edition'],title=title,minutes=minutes,format=fmt,
                   standard=standard,count=len(qs),graded=graded,held=len(held),sha=digest)
    return row,held


def section(source, field):
    prefix = 'const '+field+'='
    require(source.count(prefix)==1, 'Không tìm thấy đúng một '+prefix)
    start = source.index(prefix)+len(prefix)
    rows,end = json.JSONDecoder().raw_decode(source,start)
    return rows,start,end


def render_page(source, groups, revision):
    for field, rows in zip(('catalog','additional'),groups):
        _,start,end = section(source,field)
        data = json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
        source = source[:start]+data+source[end:]
    require(len(PIN.findall(source))==1,'Thiếu liên kết kho đề')
    source = PIN.sub(lambda m:m[1]+revision+'/',source)
    count = sum(r['count']==22 and r['graded']==22 and not r.get('format') and r['id']!='M146'
                for r in groups[0])
    return re.sub(r'\d+ đề THPT chấm đủ 10 điểm\. Các đề khác',f'{count} đề THPT chấm đủ 10 điểm. Các đề khác',source)


def directory(rows):
    lines = ['# Danh mục đề gốc KA', '',
             f'{len(rows)} mã đề và bài luyện. Chọn mã để mở đề trên KA. Đồng hồ chỉ chạy khi em xác nhận làm bài.',
             '', 'Danh mục do GitHub Actions cập nhật từ các tệp đề. Câu chờ duyệt không tính điểm.']
    for prefix,subject in SUBJECTS.items():
        papers = [p for p in rows if p['id'][0]==prefix]
        lines.extend(['',f'## {subject} · {len(papers)} mã','',
                      '| Mã | Tên đề | Phút | Tổng số câu | Tự chấm | Chờ duyệt |','|---|---|---:|---:|---:|---:|'])
        for p in papers:
            code = p['id']
            title = re.sub(r'([\\|*_\[\]\x60])',r'\\\1',html.escape(p['title'],quote=False))
            lines.append(f"| [{code}](https://trongnguyen13.github.io/ka-on-thi-2027/De-goc.html#{code}) "
                         f"| {title} | {p.get('minutes',90)} | {p['count']} | {p['graded']} | {p['held']} |")
    return '\n'.join(lines)+'\n'


def generate(root, revision):
    require(re.fullmatch('[0-9a-f]{40}', revision),'Sai mã commit')
    sources = [(root/f).read_text('utf8') for f in PAGES]
    previous = {}
    for field in ('catalog','additional'):
        for old in section(sources[0],field)[0]:
            require(old['id'] not in previous, 'Trùng mã trong danh mục cũ')
            previous[old['id']] = old
    groups = [[],[]]
    held = [{},{}]
    prior = [json.loads((root/f).read_text('utf8')) for f in HELD]
    digests = {}
    for letter,folder in FOLDERS.items():
        base = root/('De-'+folder)
        files = sorted(base.glob('*.js'))
        require(files and not base.is_symlink(),f'Thiếu môn {folder}')
        group = int(letter!='M')
        for path in files:
            code = path.stem
            name = path.relative_to(root).as_posix()
            pattern = letter+'[0-9]{3}'+('B?' if letter=='M' else '')
            require(re.fullmatch(pattern,code) and not path.is_symlink()
                    and path.stat().st_size<=12_000_000, f'Sai tên, loại hoặc dung lượng tệp {name}')
            try:
                row,blocked = describe(code,path.read_bytes(),previous.get(code,{}),prior[group].get(code,[]))
            except (ValueError,KeyError,TypeError,AttributeError) as err:
                raise ValueError(f'{name} · {err}') from err
            groups[group].append(row)
            if blocked:
                held[group][code] = blocked
            digests[name] = row['sha']
    actual = {p.relative_to(root).as_posix() for p in root.glob('De-*/**/*') if p.is_file() and p.suffix.lower()=='.js'}
    require(set(digests)==actual, f'Tệp ngoài danh mục {sorted(actual-set(digests))}')
    rows = groups[0]+groups[1]
    removed = previous.keys()-{p['id'] for p in rows}
    require(not removed,f'Thiếu đề cũ {sorted(removed)}. Không tự xóa đề có thể có lịch sử.')
    # Pin the commit containing the data, not the bot commit and not an unrelated skill change.
    lines = ''.join(f'{digests[n]}  {n}\n' for n in sorted(digests))
    old_pin,_,old_lines = (root/INDEX).read_text('ascii').partition('\n')
    if lines==old_lines and re.fullmatch('[a-f0-9]{40}',old_pin):
        revision = old_pin
    output = {name:render_page(source,groups,revision) for name,source in zip(PAGES,sources)}
    output[INDEX] = revision+'\n'+lines
    output[LIST] = directory(rows)
    for name,table in zip(HELD,held):
        output[name] = json.dumps(table,ensure_ascii=False,indent=2)+'\n'
    return output


def sync(root, revision, write=False):
    generated = generate(root,revision)
    changed = []
    for name,text in generated.items():
        path = root/name
        require(not path.is_symlink(),f'Không ghi vào liên kết {name}')
        if not path.exists() or path.read_bytes()!=text.encode('utf8'):
            changed.append(name)
    if write:
        for name in changed:
            (root/name).write_bytes(generated[name].encode('utf8'))
    return changed


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    head = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    if args.write:
        dirty = subprocess.check_output(['git','status','--porcelain','--untracked-files=all',
                                         '--','De-*/*.js'],cwd=ROOT)
        require(not dirty,'Commit the paper files first so the pinned URL can resolve.')
    changes = sync(ROOT,head,args.write)
    print('Catalog files:',', '.join(changes) or 'up to date')
    if changes and not args.write:
        sys.exit('Run python pwa/catalog.py --write')
