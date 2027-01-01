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

def grade(name):
    with LOCK:
        r=read_item(path_for(name))
        if r['k'] not in ['TV','CV'] or not r['end'] or name in RUNNING:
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
        if re.fullmatch(r'/De-Toan/M[0-9]{3}B?\.js',path):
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
            if r['person']!=person or not r['end'] or not r.get('result'):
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
