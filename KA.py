"""KA 12. Run locally using Python 3.10+ with no external Python packages."""
import os, json, re, secrets, subprocess, tempfile, threading, shutil, webbrowser, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parent
FOLDER = Path.home() / 'KA-2027' / 'Bai-kiem-tra'
LOCK = threading.RLock()
RUNNING = set()
SESSION = secrets.token_urlsafe(32)
FORMATS = dict(TM=(22,10,90), TV=(7,10,120), TA=(40,10,50), TS=(28,10,50), TD=(28,10,50),
               CV=(1,25,180), CA=(20,15,180), CS=(10,10,180), CD=(15,15,180))

def path_for(name):
    if not re.fullmatch('[a-f0-9]{32}', name):
        raise ValueError
    return FOLDER / (name+'.json')

def read_item(path):
    return json.loads(path.read_text(encoding='utf-8'))

def check_review(r, v):
    if v['id']!=r['id'] or not isinstance(v['items'],list) or len(v['items'])!=len(r['questions']):
        raise ValueError
    if not isinstance(v['next'],str) or not v['next'].strip():
        raise ValueError
    for t,q,a in zip(v['items'],r['questions'],r['answers']):
        if type(t['point']) not in (float,int) or not 0 <= t['point'] <= q['max'] or (t['point'] and not a.strip()):
            raise ValueError
        if not all(isinstance(t[k],str) and t[k].strip() for k in ['comment','tip']):
            raise ValueError

def save(r):
    with LOCK:
        p=path_for(r['id'])
        n,total,mins=FORMATS[r['k']]
        if not isinstance(r['person'],str) or not r['person'].strip() or len(r['person'])>40:
            raise ValueError
        if not all(type(r[k]) is int for k in ['start','deadline','end','rev']) or r['deadline']-r.get('base',r['start'])!=mins*60000:
            raise ValueError
        if not r.get('base',r['start']) <= r['start'] < r['deadline'] or (r['k'][0]=='T' and r.get('base',r['start'])!=r['start']):
            raise ValueError
        if r['end'] and not r['start']<=r['end']<=r['deadline']:
            raise ValueError
        if len(r['questions'])!=n or len(r['answers'])!=n or not all(isinstance(s,str) for s in r['answers']):
            raise ValueError
        if sum(q['max'] for q in r['questions'])!=total:
            raise ValueError
        if r['k']=='TM':
            for i,q in enumerate(r['questions']):
                kind,points,pattern=(('mc',.25,'[ABCD]') if i<12 else
                                     ('tf',1,'[ĐS]{4}') if i<16 else ('num',.5,r'-?\d+(?:\.\d+)?'))
                if (q['type']!=kind or q['max']!=points or not isinstance(q['a'],str)
                    or not re.fullmatch(pattern,q['a']) or not re.fullmatch(r'T(?:0[1-9]|1\d)',q['tag'])
                    or q['skill']!=q['tag'] or (i<16 and (not isinstance(q['o'],list) or len(q['o'])!=4))):
                    raise ValueError
        if r.get('review'):
            if not r['end'] or not r['k'].endswith('V'):
                raise ValueError
            check_review(r,r['review'])
        prev=read_item(p) if p.exists() else None
        if r['rev'] != (prev['rev'] if prev else 0)+1:
            raise ValueError
        if prev:
            if any(r[k]!=prev[k] for k in ['person','start','deadline','questions','k','code']):
                raise ValueError
            if prev['end'] and (not r.get('review') or prev.get('review') or
                    any(r[k]!=prev[k] for k in ['end','answers','auto'])):
                raise ValueError
        temp=p.with_suffix('.tmp')
        with temp.open('w',encoding='utf-8') as f:
            json.dump(r,f,ensure_ascii=False,allow_nan=False)
            f.flush()
            os.fsync(f.fileno())
        temp.replace(p)
        return {'ok':True}

def codex_cmd():
    for name in ('codex.exe','codex'):
        loc=shutil.which(name)
        if loc and (os.name!='nt' or loc.endswith('.exe')):
            return [loc]
    js=Path(os.environ.get('APPDATA',''))/'npm/node_modules/@openai/codex/bin/codex.js'
    if js.is_file() and shutil.which('node'):
        return [shutil.which('node'),str(js)]
    raise RuntimeError

def evaluate(r):
    # Only send the submitted essay, its reference material and an opaque attempt ID.
    schema={'type':'object','required':['id','items','next'],'additionalProperties':False,
      'properties':{'id':{'type':'string'},'next':{'type':'string'},
      'items':{'type':'array','items':{'type':'object','additionalProperties':False,
      'required':['point','comment','tip'],'properties':{'point':{'type':'number'},
      'comment':{'type':'string'},'tip':{'type':'string'}}}}}}
    src=(ROOT/'Kiem-tra.html').read_text(encoding='utf-8')
    rubric=src.split("const rubric='",1)[1].split("';",1)[0]
    prompt=rubric+'\n'+json.dumps({k:r[k] for k in ['id','k','questions','answers']},ensure_ascii=False)
    with tempfile.TemporaryDirectory(prefix='ka-grade-') as tmp:
        schema_path=Path(tmp)/'format.json'
        result=Path(tmp)/'score.json'
        schema_path.write_text(json.dumps(schema),encoding='utf-8')
        args=codex_cmd()+['exec','--ignore-user-config','--ephemeral','--skip-git-repo-check',
               '--sandbox','read-only','--disable','shell_tool','--disable','multi_agent',
               '--disable','plugins','-c','web_search="disabled"','--output-schema',str(schema_path),
               '--output-last-message',str(result),'-']
        subprocess.run(args,input=prompt.encode('utf-8'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                       cwd=tmp,timeout=300,check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        v=read_item(result)
        check_review(r,v)
        return v

PENDING_REFS,PENDING_STEMS,PENDING_IDS,PENDING_GROUPS = [["Kho đề D001 · I.4","Kho đề D001 · I.5","Kho đề D001 · I.6","Kho đề D002 · I.12","Kho đề D002 · II.4","Kho đề D004 · II.3","Kho đề D005 · I.12","Kho đề D005 · I.14","Kho đề D005 · I.4","Kho đề D005 · II.3","Kho đề D006 · I.13","Kho đề D006 · I.7","Kho đề D006 · II.1","Kho đề D006 · II.3","Kho đề D007 · I.15","Kho đề D007 · I.2","Kho đề D009 · I.14","Kho đề D009 · I.6","Kho đề D009 · II.3","Kho đề D010 · I.10","Kho đề D010 · I.18","Kho đề D010 · I.7","Kho đề D011 · I.12","Kho đề D011 · I.4","Kho đề D011 · I.7","Kho đề D011 · II.1","Kho đề D012 · I.13","Kho đề D012 · I.15","Kho đề D012 · I.17","Kho đề D012 · I.5","Kho đề D012 · I.9","Kho đề D012 · II.3","Kho đề D013 · I.6","Kho đề D013 · II.3","Kho đề D013 · II.4","Kho đề D014 · I.6","Kho đề D014 · II.4","Kho đề D015 · I.1","Kho đề D015 · I.17","Kho đề D015 · II.1","Kho đề D017 · I.1","Kho đề D017 · I.11","Kho đề D017 · I.14","Kho đề D017 · I.16","Kho đề D017 · I.4","Kho đề D017 · I.6","Kho đề D017 · I.8","Kho đề D017 · I.9","Kho đề D017 · II.1","Kho đề D017 · II.2","Kho đề D018 · I.7","Kho đề D019 · I.15","Kho đề D019 · I.7","Kho đề D019 · I.8","Kho đề D019 · II.1","Kho đề D019 · II.3","Kho đề D020 · I.10","Kho đề D020 · I.11","Kho đề D020 · I.12","Kho đề D020 · I.15","Kho đề D020 · I.17","Kho đề D020 · I.18","Kho đề D020 · I.6","Kho đề D020 · II.3","Kho đề D021 · I.4","Kho đề D021 · I.8","Kho đề D021 · II.1","Kho đề D022 · I.14","Kho đề D022 · I.18","Kho đề D023 · I.11","Kho đề D023 · I.17","Kho đề D023 · II.2","Kho đề D024 · I.12","Kho đề D024 · I.14","Kho đề D024 · I.16","Kho đề D024 · I.9","Kho đề D024 · II.1","Kho đề D025 · I.11","Kho đề D025 · I.5","Kho đề D025 · II.3","Kho đề D028 · I.12","Kho đề D028 · I.3","Kho đề D028 · I.4","Kho đề D028 · II.1","Kho đề D028 · II.3","Kho đề D032 · I.13","Kho đề D033 · I.11","Kho đề D033 · I.15","Kho đề D033 · I.17","Kho đề D033 · II.3","Kho đề D033 · II.4","Kho đề D035 · I.7","Kho đề D035 · II.1","Kho đề D035 · II.4","Kho đề D038 · I.1","Kho đề D038 · I.16","Kho đề D038 · II.1","Kho đề D040 · I.11","Kho đề D040 · I.12","Kho đề D040 · I.5","Kho đề D040 · I.8","Kho đề D040 · II.1","Kho đề D040 · II.4","Kho đề D041 · I.7","Kho đề D041 · II.3","Kho đề D042 · I.18","Kho đề D043 · I.16","Kho đề D043 · I.3","Kho đề D043 · I.6","Kho đề D043 · II.1","Kho đề D043 · II.2","Kho đề D044 · I.18","Kho đề D044 · I.8","Kho đề D046 · I.10","Kho đề D046 · I.7","Kho đề D046 · II.1","Kho đề D046 · II.4","Kho đề D047 · I.12","Kho đề D047 · I.16","Kho đề D047 · I.7","Kho đề D048 · I.17","Kho đề D048 · I.6","Kho đề D048 · II.2","Kho đề D048 · II.4","Kho đề D049 · I.1","Kho đề D049 · I.7","Kho đề D049 · II.4","Kho đề D051 · I.15","Kho đề D051 · II.3","Kho đề D052 · I.1","Kho đề D052 · I.15","Kho đề D052 · I.17","Kho đề D052 · I.18","Kho đề D052 · I.3","Kho đề D052 · I.5","Kho đề D052 · II.3","Kho đề D053 · I.13","Kho đề D053 · I.17","Kho đề D053 · II.1","Kho đề D053 · II.2","Kho đề D055 · I.5","Kho đề D055 · I.7","Kho đề S002 · I.22","Kho đề S002 · II.2","Kho đề S003 · I.24","Kho đề S003 · I.6","Kho đề S004 · I.6","Kho đề S005 · I.15","Kho đề S005 · I.18","Kho đề S005 · II.3","Kho đề S006 · I.13","Kho đề S007 · II.1","Kho đề S009 · II.3","Kho đề S010 · I.12","Kho đề S013 · II.1","Kho đề S013 · II.4","Kho đề S014 · I.22","Kho đề S014 · II.1","Kho đề S014 · II.2","Kho đề S015 · II.4","Kho đề S017 · II.1","Kho đề S017 · II.2","Kho đề S017 · II.3","Kho đề S017 · II.4","Kho đề S019 · II.1","Kho đề S020 · I.3","Kho đề S021 · I.10","Kho đề S021 · I.12","Kho đề S021 · I.16","Kho đề S021 · I.24","Kho đề S021 · I.7","Kho đề S022 · I.2","Kho đề S023 · I.11","Kho đề S024 · I.16","Kho đề S024 · II.3","Kho đề S025 · II.1","Kho đề S025 · II.3","Kho đề S027 · I.15","Kho đề S028 · I.3","Kho đề S028 · I.6","Kho đề S030 · I.14","Kho đề S031 · I.16","Kho đề S031 · I.2","Kho đề S032 · I.7","Kho đề S032 · I.8","Kho đề S034 · I.1","Kho đề S034 · I.10","Kho đề S034 · I.12","Kho đề S034 · I.13","Kho đề S034 · I.15","Kho đề S034 · I.16","Kho đề S034 · I.17","Kho đề S034 · I.18","Kho đề S034 · I.19","Kho đề S034 · I.2","Kho đề S034 · I.3","Kho đề S034 · I.4","Kho đề S034 · I.5","Kho đề S034 · I.8","Kho đề S035 · I.19","Kho đề S035 · I.6","Kho đề S039 · I.4","Kho đề S039 · I.6","Kho đề S041 · II.3","Kho đề S042 · I.1","Kho đề S042 · I.10","Kho đề S042 · I.13","Kho đề S042 · I.16","Kho đề S042 · I.19","Kho đề S042 · I.22","Kho đề S042 · I.23","Kho đề S042 · I.24","Kho đề S042 · I.5","Kho đề S042 · I.6","Kho đề S042 · I.8","Kho đề S042 · I.9","Kho đề S042 · II.3","Kho đề S044 · I.24","Kho đề S046 · I.17","Kho đề S046 · I.22","Kho đề S046 · I.4","Kho đề S047 · I.3","Kho đề S047 · I.9","Kho đề S047 · II.1","Kho đề S047 · II.4","Kho đề S049 · I.7","Kho đề S052 · II.2","Kho đề S052 · II.4","Kho đề S053 · II.2","Kho đề S058 · I.18","Kho đề S059 · II.3","Kho đề S063 · II.2","Kho đề S064 · I.9","Kho đề S066 · I.15","Kho đề S066 · I.23","Kho đề S066 · I.24","Kho đề S066 · II.3","Kho đề S067 · I.12","Kho đề S067 · I.7","Kho đề S067 · I.8","Kho đề S069 · I.3","Kho đề S069 · II.3","Kho đề S070 · I.11","Kho đề S070 · I.5","Kho đề S071 · I.23","Kho đề S073 · I.2","Kho đề S074 · I.23","Kho đề S075 · I.1","Kho đề S076 · I.16","Kho đề S076 · I.19","Kho đề S077 · I.14","Kho đề S079 · I.12","Kho đề S079 · I.19","Kho đề S079 · I.20","Kho đề S079 · I.22","Kho đề S079 · II.2","Kho đề S079 · II.3","Kho đề S080 · II.2","Kho đề S085 · I.17","Kho đề S085 · I.2","Kho đề S085 · II.1","Kho đề S086 · I.23","Kho đề S087 · I.13","Kho đề S087 · I.22","Kho đề S088 · I.17","Kho đề S088 · II.1","Kho đề S088 · II.2","Kho đề S088 · II.3","Kho đề S090 · I.15","Kho đề S091 · I.13","Kho đề S093 · I.19","Kho đề S094 · I.22","Kho đề S095 · I.1","Kho đề S095 · I.18","Kho đề S095 · I.21","Kho đề S096 · II.4","Kho đề S100 · I.9","Kho đề S101 · I.13","Kho đề S101 · I.4","Kho đề S101 · I.7","Kho đề S102 · I.23","Kho đề S102 · II.3","Kho đề S103 · I.15","Kho đề S105 · I.11","Kho đề S105 · I.21","Kho đề S105 · I.23","Kho đề S107 · I.24","Kho đề S107 · I.6","Kho đề S108 · I.10","Kho đề S108 · I.14","Kho đề S108 · II.2","Kho đề S108 · II.3","Kho đề S112 · II.3","Kho đề S112 · II.4","Kho đề S113 · I.7","Kho đề S113 · I.8","Kho đề S113 · II.3","Kho đề S116 · II.2","Kho đề S116 · II.4","Kho đề S117 · II.3","Kho đề S119 · II.1","Kho đề S119 · II.3","Kho đề S121 · I.18","Kho đề S121 · II.1","Kho đề S124 · I.1","Kho đề S125 · II.2","Kho đề S126 · I.11","Kho đề S126 · I.5","Kho đề S127 · I.20","Kho đề S127 · II.2","Kho đề S129 · I.14","Kho đề S129 · I.19","Kho đề S131 · I.1","Kho đề S131 · I.21","Kho đề S131 · II.1","Kho đề S131 · II.2","Kho đề S133 · I.18","Kho đề S133 · I.22","Kho đề S133 · I.8","Kho đề S133 · II.1","Kho đề S134 · I.2","Kho đề S134 · II.3","Kho đề S135 · I.22","Kho đề S135 · II.1","Kho đề S137 · I.23","Kho đề S137 · I.7","Kho đề S138 · I.19","Kho đề S138 · I.5","Kho đề S141 · I.6","Kho đề S141 · I.8","Kho đề S145 · I.1","Kho đề S145 · I.14","Kho đề S148 · I.9","Kho đề S148 · II.2","Kho đề S150 · I.17","Kho đề S150 · I.7","Kho đề S151 · I.7"],[],["cagr/32","khoA/104","khoA/110","khoA/122","khoA/128","khoA/138","khoA/158","khoA/170","khoA/176","khoA/18","khoA/26","khoA/30","khoA/38","khoA/54","khoA/8","khoA/82","khoR/23 · Bài 1/10","khoR/24 · Bài 3/10","khoR/24 · Bài 3/12","khoR/24 · Bài 4/9","read/0/3"],["clause/5/","clause/7/","fill/0/","fill/1/","fill/10/","fill/15/","fill/18/","fill/20/","fill/24/","fill/28/","fill/7/","fill/9/","khoR/23 · Bài 2/","khoR/24 · Bài 2/","khoV/1/","khoV/11/","khoV/13/","khoV/14/","khoV/17/","khoV/18/","khoV/19/","khoV/20/","khoV/22/","khoV/23/","khoV/24/","khoV/25/","khoV/26/","khoV/27/","khoV/28/","khoV/29/","khoV/30/","khoV/33/","khoV/4/","khoV/41/","khoV/42/","khoV/43/","khoV/5/","khoV/8/","khoV/9/"]]
def pending_review(r):
    if r['k']=='TM':
        return False
    return any(q.get('ref') in PENDING_REFS or q.get('q') in PENDING_STEMS
               or q.get('uid') in PENDING_IDS or str(q.get('uid','')).startswith(tuple(PENDING_GROUPS))
               for q in r['questions'])

def grade(name):
    with LOCK:
        r=read_item(path_for(name))
        if pending_review(r) or r['k'] not in ['TV','CV'] or not r['end'] or name in RUNNING:
            raise ValueError
        if r.get('review'):
            return r
        RUNNING.add(name)
    try:
        r['review']=evaluate(r)
        pts=[x['point'] for x in r['review']['items']]
        r['result']=dict(points=pts,total=round(sum(pts),2),max=FORMATS[r['k']][1],feedback=r['review']['next'])
        r['rev']+=1
        save(r)
        return r
    finally:
        with LOCK:
            RUNNING.discard(name)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass
    def send(self,data,status=200,kind='application/json'):
        b=data.encode('utf-8') if isinstance(data,str) else json.dumps(data,ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Length',str(len(b)))
        self.end_headers()
        self.wfile.write(b)
    def origin(self):
        return '127.0.0.1:'+str(self.server.server_port)
    def do_GET(self):
        if self.headers.get('Host')!=self.origin():
            return self.send({},403)
        path=self.path.split('?',1)[0]
        if re.fullmatch(r'/De-(?:Toan/M|Van/V|Anh/A|Su/S|Dia/D)[0-9]{2,4}[A-Z0-9_-]*\.js',path):
            packet=ROOT / path[1:]
            if not packet.is_file():
                return self.send({},404)
            return self.send(packet.read_text(encoding='utf-8'),kind='application/javascript')
        if path not in ['/','/Kiem-tra.html','/Hoc-va-tu-kiem.html','/De-goc.html']:
            return self.send({},404)
        page=ROOT/('Kiem-tra.html' if path=='/' else path[1:])
        self.send(page.read_text(encoding='utf-8-sig').replace('__SESSION__',SESSION),kind='text/html')
    def do_POST(self):
        if (self.headers.get('Host')!=self.origin() or self.headers.get('Origin')!='http://'+self.origin()
                or self.headers.get('X-KA')!=SESSION or self.headers.get('Content-Type')!='application/json'):
            return self.send({},403)
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 0<size<4000000:
                raise ValueError
            r=json.loads(self.rfile.read(size))
            if self.path=='/list':
                with LOCK:
                    out=[read_item(p) for p in FOLDER.glob('*.json') if re.fullmatch('[a-f0-9]{32}',p.stem)]
            elif self.path=='/save':
                out=save(r)
            elif self.path=='/grade':
                out=grade(r['id'])
            else:
                return self.send({},404)
        except Exception:
            msg='Chưa nhận được phiếu chấm hợp lệ. Kiểm tra Codex CLI, tài khoản và mạng.' if self.path=='/grade' else 'Không thể lưu hoặc đọc lượt này. Kiểm tra bản sao và tab khác trước khi tải lại.'
            return self.send({'error':msg})
        self.send(out)

def run(room=""):
    FOLDER.mkdir(exist_ok=True,parents=True)
    try:
        server=ThreadingHTTPServer(('127.0.0.1',18727),Handler)
    except OSError:
        print('Cong 18727 dang ban. Neu KA da chay, dung cua so KA dang mo.')
        return
    url='http://127.0.0.1:18727/'
    print(url,'\nThu muc bai lam:',FOLDER,'\nGiu cua so nay mo khi lam bai. Ctrl+C de dung.')
    webbrowser.open(url+('#'+room if room else ''))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

# A read-only interface for the desktop tutor. Return no names, files, free text or answers.
TOPICS = set("Article Tense Relative Phrase Verb Form Part Prep Passive Link Compare Sound Stress "
             "Order Cloze Fact Infer Main Word Insert Ref Grammar Find Explain Connect Paragraph Essay "
             "Argument Evidence Counter Action Choice".split())
TOPICS.update(f'{prefix}{n:02}' for prefix,last in [('T',19),('SU',17),('DL',35),('AN',10),('VA',9)]
              for n in range(1,last+1))

def progress(person, only=None):
    if not person or len(person)>40 or (only and only not in FORMATS):
        raise ValueError('Invalid profile or exam')
    grouped={}
    for path in FOLDER.glob('*.json'):
        if path.is_symlink() or not re.fullmatch('[a-f0-9]{32}',path.stem):
            continue
        try:
            r=read_item(path)
            if r['person']!=person or not r['end'] or not r.get('result') or pending_review(r):
                continue
            k=r['k']
            if only and k!=only:
                continue
            n,maximum,_=FORMATS[k]
            if k.endswith('V') and not r.get('review'):
                continue
            if type(r['start']) is not int or not 0<r['start']<10**13:
                continue
            points=r['result']['points']
            if not all(isinstance(a,list) and len(a)==n for a in (points,r['questions'],r['answers'])):
                continue
            missed=[]
            for p,q,a in zip(points,r['questions'],r['answers']):
                if type(p) not in (float,int) or type(q['max']) not in (float,int) or not 0<=p<=q['max']<=maximum:
                    raise ValueError
                key=q.get('skill') or q.get('tag')
                if p<q['max'] and a.strip(' -') and key in TOPICS:
                    missed.append(key)
            if abs(sum(q['max'] for q in r['questions'])-maximum)>.001:
                continue
            grouped.setdefault(k,[]).append((r['start'],round(sum(points),2),missed))
        except (OSError,ValueError,TypeError,AttributeError,KeyError,OverflowError):
            continue
    result={}
    for k,rows in grouped.items():
        rows.sort(key=lambda t:t[0],reverse=True)
        topics={}
        for _,_,missed in rows[:5]:
            for key in missed:
                topics[key]=topics.get(key,0)+1
        result[k]={'max':FORMATS[k][1],'count':len(rows),
                   'recent':[{'day':time.strftime('%Y-%m-%d',time.localtime(start/1000)),'score':s}
                             for start,s,_ in rows[:5]],
                   'topics':sorted(topics,key=topics.get,reverse=True)[:3]}
    return result

def main(args):
    if not args:
        return run()
    if args[0]=='--progress' and len(args)<=2:
        # Read the selected code on stdin so it is not written into the command line.
        person=input().strip()
        print(json.dumps(progress(person,args[1] if len(args)==2 else None),allow_nan=False))
        return
    if len(args)==2 and args[0]=='--room' and args[1] in (*FORMATS,'LOG'):
        return run(args[1])
    raise SystemExit('KA.py [--progress [exam] | --room exam]')

if __name__=='__main__':
    import sys
    main(sys.argv[1:])
