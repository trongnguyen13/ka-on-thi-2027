"""Build the static tablet app from the same verified content as KA Desktop."""
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "output/ka-web"
sys.path.insert(0, str(ROOT / "installer"))
from paper_index import index, FOLDERS

def sha(data):
    return hashlib.sha256(data).hexdigest()

def replace(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f"Unexpected KA template near {old[:60]}")
    return s.replace(old, new)

def read(name):
    return (ROOT / name).read_text("utf8")

def page(name):
    s = read(name)
    head = '<meta name="theme-color" content="#103e42"><link rel="apple-touch-icon" href="apple-touch-icon.png"><link rel="manifest" href="app.webmanifest"><link rel="stylesheet" href="tablet.css"><script defer src="register.js"></script>'
    if name == 'De-goc.html':
        # Fetch as data, never run an unverified paper as a script.
        s = s[:s.index("const onlineOnly=")] + s[s.index("async function decodePacket"):]
        s = s[:s.index(" if(!onlineOnly)")] + """ return decodePacket(id, await KA.file(bankPath(id), p.sha))
}

""" + s[s.index("async function openPaper"):]
        head += '<script src="storage.js"></script>'
        s = replace(s, '<section id="history"', '''<label><input type="checkbox" id="stored" style="width:24px;height:24px;vertical-align:middle"> Chỉ xem đề đã tải</label>
<section id="history"''')
        s = replace(s, 'items=catalog.filter(p=>', '''items=catalog.filter(p=>(!$('stored').checked||isSaved(p))&&''')
        s = replace(s, "const target=location.hash", """const storedFiles = new Set();
function isSaved(p){return storedFiles.has(KA.key(bankPath(p.id),p.sha))}
async function checkFiles(){
 try{
  const keys=await (await KA.store()).keys();
  storedFiles.clear();keys.forEach(k=>storedFiles.add(k.url));paint()
 }catch{warn('Chưa kiểm tra được đề đã tải.')}
}
$('stored').checked=!navigator.onLine;
$('stored').onchange=()=>{page=0;paint()};
window.addEventListener('pageshow',checkFiles);
const target=location.hash""")
        s = replace(s, "return decodePacket(id, await KA.file(bankPath(id), p.sha))", """const data = await decodePacket(id, await KA.file(bankPath(id), p.sha));
 storedFiles.add(KA.key(bankPath(id),p.sha));
 return data""")
        s = replace(s, "'+summary(p)+(t?", "'+summary(p)+(isSaved(p)?' · Đã tải':'')+(t?")
        s = re.sub('<p class="muted" id="firstUse">.*?</p>', '<p class="muted">Mỗi đề đã mở được lưu để học khi mất mạng. <a href="./#offline">Tải thêm đề ngoại tuyến</a></p>', s)
        s = s.replace('Hãy kiểm tra mạng hoặc giải nén trọn bộ ngoại tuyến, giữ thư mục đề theo môn cạnh trang thi.', 'Hãy kiểm tra mạng và dung lượng trống, rồi tải lại môn này ở trang chủ.')
        s = s.replace("document.querySelector('header a')", "document.querySelector('header a:last-child')")
        s = replace(s, '<b>KA &nbsp; / &nbsp; Đề gốc</b>', '<a href="./">‹ Trang chủ</a><b>Đề gốc</b>')
    else:
        # The desktop-only update prompt and duplicate embedded original-paper room
        # are replaced by the service worker and a single standalone paper room.
        s = s[:s.index(" btn.onclick=async()=>{", s.index("function markAge()"))] + "})();\n</script></body></html>\n"
        s = re.sub(r'<button type="button" id="checkKA">.*?</details>', '<p>Bản web tự kiểm tra cập nhật khi có mạng. <a href="./#offline">Quản lý đề đã tải</a></p></details>', s, flags=re.S)
        s = re.sub(r' · <a href="https://github.com/[^"]+/releases/latest"[^>]*>Tải bản KA mới</a>', '', s)
        s = s.replace('ChatGPT Desktop','ChatGPT').replace('Nhấn Ctrl+C hoặc ⌘C','Chọn Sao chép')
        s = replace(s, 'id="kaConnect">Sao chép lời nhắn</button>', 'id="kaConnect">Sao chép lời nhắn</button> <a target="_blank" rel="noopener noreferrer" href="https://chatgpt.com/">Mở ChatGPT ↗</a>')
        if name == 'Kiem-tra.html':
            s = replace(s, "const local=location.protocol==='file:'", "const local=true")
            s = s[:s.index('async function api(path,data)')] + s[s.index('function initDB()'):]
            s = replace(s, "local?io(copy):api('save',copy)", "io(copy)")
            s = replace(s, "local?await io():await api('list',{})", "await io()")
            s = s.replace("if(location.search==='?goc')return;", "")
            s = replace(s, '<b>KA</b> Phòng kiểm tra · Lớp 12','<a href="./">‹ Trang chủ</a>　Phòng thi')
            s = s.replace('Kiem-tra.html?goc','De-goc.html').replace("if(local)download(r,'KA-'+r.id)",'')
            s = re.sub("Bản ngoại tuyến lưu trong trình duyệt.*?trên Mac\\.", "Bài làm lưu trên thiết bị. Hãy sao lưu trước khi đổi máy hoặc xóa dữ liệu.", s)
            s = s.replace('Hãy mở Mo-KA.cmd hoặc dùng trình duyệt cho phép lưu dữ liệu.', 'Hãy kiểm tra quyền lưu dữ liệu của trình duyệt.')
            s = replace(s,'if(logRequest)showLog();else home();', "home();if(logRequest)$('log').scrollIntoView();")
        else:
            s = replace(s, '<i class="logo">KA</i>', '<a href="./">‹ Trang chủ</a>　')
            s = replace(s, "openBook(books[db.lastBook]?db.lastBook:'v1')", """const requested=location.hash.slice(1);
openBook(Object.hasOwn(books,requested)?requested:books[db.lastBook]?db.lastBook:'v1')""")
    return replace(s, '</head>', head+'</head>')

def tutor_materials(emit):
    """Export text only. Never execute a skill or render its Markdown as HTML."""
    base = ROOT / '.agents/skills'
    names = {'ka-toan':'Toán','ka-van':'Ngữ văn','ka-anh':'Tiếng Anh',
             'ka-su':'Lịch sử','ka-dia':'Địa lí','ka-cand':'Luyện thi Bộ Công an',
             'ka-planner':'Lập kế hoạch ôn tập','ka-assistant':'Gia sư tổng hợp'}
    result = {}
    for folder in sorted(base.glob('ka-*')):
        if not folder.is_dir():
            continue
        key = folder.name
        if not re.fullmatch('ka-[a-z0-9-]+', key):
            raise ValueError(key)
        source = (folder/'SKILL.md').read_text('utf8').strip()
        front = re.match(r'---\nname: ([^\n]+)\ndescription: (.+?)\n---\n',source,re.S)
        if not front or front[1] != key:
            raise ValueError(f'Invalid skill metadata: {key}')
        material = [source]
        topics = {}
        for file in sorted((folder/'references').rglob('*.md')):
            text = file.read_text('utf8').strip()
            material.append(f'## {file.relative_to(folder).as_posix()}\n\n{text}')
            if file.name == 'kho-kien-thuc.md':
                for block in re.split(r'(?m)(?=^#{1,3} )', text):
                    lesson = re.match(r'### ([A-Z]{1,2}\d{2})\b([^\n]*)',block)
                    if lesson:
                        if lesson[1] in topics:
                            raise ValueError(f'Duplicate lesson {lesson[1]}')
                        topics[lesson[1]] = block[4:].strip()
        if key in ('ka-toan','ka-van','ka-anh','ka-su','ka-dia') and not topics:
            raise ValueError(f'No lesson data for {key}')
        emit(key+'.txt','\n\n'.join(material)+'\n')
        result[key] = dict(name=names.get(key,key),description=front[2],topics=topics)
    if missing := names.keys() - result.keys():
        raise ValueError(f'Missing skills: {missing}')
    chat = [f'## {f.relative_to(ROOT).as_posix()}\n\n{f.read_text("utf8").strip()}'
            for f in sorted((ROOT/'ChatGPT').rglob('*.txt'))]
    if not chat:
        raise ValueError('Missing ChatGPT materials')
    emit('KA-ChatGPT.txt','\n\n'.join(chat)+'\n')
    emit('tutors.js','window.tutors='+json.dumps(result,separators=(',',':'))+';\n')
    print(len(result),'skills,',sum(len(s['topics']) for s in result.values()),'lessons')

def build():
    core = {}
    files = []
    def emit(name, data, precache=True):
        dest = OUT / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        raw = data.encode('utf8') if isinstance(data,str) else data
        dest.write_bytes(raw)
        files.append(name)
        if precache:
            core[name] = sha(raw)
    revision, papers = index('Kiem-tra.html')
    if (revision, papers) != index('De-goc.html'):
        raise ValueError("Catalog mismatch")
    actual = {p.relative_to(ROOT).as_posix() for p in ROOT.glob('De-*/*.js')}
    if actual != set(papers):
        raise ValueError(f'Update both catalogs for {sorted(actual ^ set(papers))}')
    html = read('De-goc.html')
    metadata = {item['id']:item for field in ('catalog','additional')
                for item in json.JSONDecoder().raw_decode(html.split('const '+field+'=',1)[1])[0]}
    packs = {key: [] for key in FOLDERS}
    for name, digest in sorted(papers.items()):
        data = (ROOT / name).read_bytes()
        if sha(data) != digest or not data.startswith(b'window.KA_PAPER=') or not data.endswith(b';\n'):
            raise ValueError(name)
        packet = json.loads(data[len(b'window.KA_PAPER='):-2])
        meta = metadata[Path(name).stem]
        if (packet['id'] != meta['id'] or len(packet['qs']) != meta['count']
                or packet['edition'] != meta.get('edition',29)):
            raise ValueError(f'Invalid paper metadata: {name}')
        packs[Path(name).stem[0]].append([name, digest, len(data)])
        emit(name, data, False)
    tutor_materials(emit)
    emit('packs.js', 'window.packs='+json.dumps(packs, separators=(',',':'))+';\n')
    for name in ['Hoc-va-tu-kiem.html','Kiem-tra.html','De-goc.html']:
        emit(name, page(name))
    stamp = os.environ.get('GITHUB_SHA','')[:10] or sha(json.dumps(core,sort_keys=True).encode())[:10]
    if not re.fullmatch('[a-f0-9]{10}',stamp):
        raise ValueError(stamp)
    emit('index.html',replace(read('pwa/index.html'),'__BUILD__',stamp))
    for name in ['style.css','tablet.css','register.js','storage.js','home.js','desk.svg','app.webmanifest','apple-touch-icon.png','ka-192.png','ka-512.png']:
        emit(name,(HERE/name).read_bytes())
    sw = (HERE/'sw.js').read_text('utf8').replace('/*ASSETS*/',json.dumps(core,sort_keys=True))
    emit('sw.js',sw.replace('/*VERSION*/',sha(sw.encode())[:16]),False)
    emit('.nojekyll',b'',False)
    if {f.relative_to(OUT).as_posix() for f in OUT.rglob('*') if f.is_file()} != set(files):
        raise ValueError("Unexpected files in web output. Move old output aside and rebuild.")
    print(len(files),'files,',len(papers),'verified papers. Site:', OUT)
    if '--zip' in sys.argv:
        with ZipFile(OUT.parent/'KA-iPad.zip','w',ZIP_DEFLATED) as archive:
            for name in files:
                archive.write(OUT/name,name)

if __name__ == '__main__':
    build()
