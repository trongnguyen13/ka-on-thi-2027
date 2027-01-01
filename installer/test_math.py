"""KA THPT math smoke test. Run with Python, Playwright and Edge on Windows."""
import copy, json, sys, tempfile, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import KA


def exercise(page, url):
    page.goto(url + '#T09')
    page.wait_for_selector('#start')
    assert page.locator('.chosen').inner_text().startswith('Toán')
    assert page.input_value('#mathFocus')=='T09'
    page.select_option('#mathFocus','T17')
    assert page.evaluate("code==='T17'")
    page.fill('#name', 'TestMath')
    page.click('#ca')
    assert not page.locator('[data-sub=M]').count()
    page.click('#th')
    page.click('[data-sub=M]')
    page.select_option('#mathFocus','T17')
    page.click('#start')
    page.wait_for_selector('#q21')
    assert page.locator('article').count() == 22
    assert page.evaluate("active.questions.some(q=>q.source)")
    assert page.evaluate("active.questions.some(q=>q.tag==='T17')")
    assert not page.is_visible('#desktopKA')
    assert page.locator('#time').inner_text().startswith('01:2') or page.inner_text('#time') == '01:30:00'
    assert not page.locator('.explain').count()
    assert page.evaluate("active.deadline-active.start===5400000 && validMath(active)")
    # Answer the first MC, two of four true/false statements, and one short item.
    page.evaluate("""()=>{
        const correct=(i)=>active.questions[i].a;
        document.querySelector('#q0 input[value="'+correct(0)+'"]').click();
        for(let j=0;j<2;j++)
            document.querySelector('#q12 input[data-j="'+j+'"][value="'+correct(12)[j]+'"]').click();
        let n=document.querySelector('#q16 input');
        n.value=correct(16).replace('.',',');n.dispatchEvent(new Event('input'));
        return writer
    }""")
    data=page.evaluate('active')
    assert page.inner_text('#count')=='2/22 câu'
    page.reload()
    page.click('[data-test]')
    page.wait_for_selector('#q21')
    assert page.evaluate('active')==data
    page.click('#submit')
    page.click('#ok')
    page.wait_for_selector('#copy')
    r=page.evaluate('active')
    assert r['result']['total']==1 and not r['auto'] and r['end']
    assert page.locator('.explain').count()==22
    assert page.locator('article input:enabled').count()==0
    page.click('#exit')
    page.select_option('#fil','TM')
    assert page.locator('[data-test]').count()==1
    page.click('#start')
    page.wait_for_selector('#q21')
    assert page.evaluate('active.questions.every(q=>!q.reused)')
    page.evaluate("""()=>{for(let [i,q] of active.questions.entries()){
        let el=document.getElementById('q'+i);
        if(q.type==='mc')el.querySelector('input[value="'+q.a+'"]').click();
        if(q.type==='tf')for(let [j,a] of [...q.a].entries())el.querySelector('input[data-j="'+j+'"][value="'+a+'"]').click();
        if(q.type==='num'){let e=el.querySelector('input');e.value=q.a.replace('.',',');e.dispatchEvent(new Event('input'))}
    }return writer}""")
    assert page.inner_text('#count')=='22/22 câu'
    page.evaluate('Date.now=()=>active.deadline+1;clock()')
    page.wait_for_selector('#copy')
    assert page.evaluate("active.auto && active.end===active.deadline && active.result.total===10")
    page.reload()
    page.select_option('#fil','TM')
    assert page.locator('[data-test]').count()==2
    assert '+9 điểm' in page.inner_text('#log')
    page.fill('#name','Another')
    assert page.locator('[data-test]').count()==0
    page.fill('#name','TestMath')
    return page.evaluate("records()")


def check_desktop(page,url):
    for k in KA.FORMATS:
        page.goto(url+'#'+k)
        page.wait_for_selector('[data-sub='+k[1]+'].chosen')
        assert page.evaluate('kind+subject')==k
        assert not page.evaluate('active')
    page.goto(url+'#CHATGPT')
    page.reload()
    assert page.locator('#desktopKA').evaluate('el=>el.open')
    assert page.text_content('#kaIntro')==(KA.ROOT/'ChatGPT/Bat-dau-KA.txt').read_text(encoding='utf-8').strip()
    page.click('#kaConnect')
    page.wait_for_function("document.getElementById('kaConnectStatus').textContent.length>0")
    page.click('#chatLog')
    assert not page.input_value('#name')
    assert page.is_disabled('#kaReport')
    page.goto(url+'#LOG')
    page.reload()
    assert not page.input_value('#name')
    page.fill('#name','TestMath')
    page.click('#kaReport')
    summary=page.input_value('#kaText')
    assert '10/10' in summary and '+9 điểm' in summary and '2 bài có điểm' in summary
    assert 'TestMath' not in summary and 'answers' not in summary
    page.click('#kaCopyScore')
    page.wait_for_function("document.getElementById('kaScoreStatus').textContent.length>0")
    page.select_option('#fil','TV')
    assert not page.locator('#kaText').count()
    page.click('#kaReport')
    assert 'Chưa có bài' in page.inner_text('#kaShare')
    page.select_option('#fil','TM')
    page.click('#kaReport')
    page.fill('#name','Another')
    assert not page.locator('#kaText').count()
    page.click('#kaReport')
    assert 'Chưa có bài' in page.inner_text('#kaShare')
    page.fill('#name','TestMath')
    page.select_option('#fil','*')
    page.evaluate("""()=>{
      let sample=structuredClone(records()[0]);
      sample.answers[0]='private input';
      sample.questions[0].skill='PRIVATE_KEY';
      sample.questions[0].q='private text';
      sample.questions[0].why='private answer';
      const text=kaSummary([sample]);
      if(text.toLowerCase().includes('private')||!text.includes('Cần thêm'))throw Error('privacy');
      sample.end=0;
      if(kaSummary([sample]))throw Error('draft');
      sample.k='TV';sample.end=2;sample.review=null;
      if(kaSummary([sample]))throw Error('ungraded')
    }""")
    print('PASS nine rooms, starter, history, filtering and safe summary',url.split(':')[0])


def check_progress(saved):
    import subprocess,os
    assert KA.progress('Another')==KA.progress('TestMath','TV')=={}
    record=copy.deepcopy(saved[0])
    record['person']='Another'
    record['id']='b'*32
    record['answers'][0]='DO-NOT-SHARE'
    (KA.FOLDER/(record['id']+'.json')).write_text(json.dumps(record),encoding='utf-8')
    assert KA.progress('Another')['TM']['count']==1
    assert KA.progress('TestMath')['TM']['count']==2
    home=KA.FOLDER/'profile'
    folder=home/'KA-2027/Bai-kiem-tra'
    folder.mkdir(parents=True)
    for r in [record,*saved]:
        (folder/(r['id']+'.json')).write_text(json.dumps(r),encoding='utf-8')
    (folder/('c'*32+'.json')).write_text('{bad',encoding='utf-8')
    cmd=[sys.executable,'-X','utf8','-B',str(KA.ROOT/'KA.py'),'--progress','TM']
    raw=subprocess.check_output(cmd,input=b'TestMath\n',env=dict(os.environ,HOME=str(home),USERPROFILE=str(home)))
    data=json.loads(raw)
    assert 'TestMath' not in str(raw) and 'DO-NOT-SHARE' not in str(raw) and 'answers' not in str(raw)
    assert [v['score'] for v in data['TM']['recent']]==[10,1]
    assert KA.progress('TestMath','TM')==data
    print('PASS private, profile-scoped Python CLI')


def check_generator(page):
    print(page.evaluate("""()=>{
        let bank=mathBank(), keys=new Set(),h=[];
        for(let q of bank){
            if(keys.has(q.q)||!q.why||!q.ref)throw Error(q.q);
            keys.add(q.q);
            if(q.type==='mc'&&(q.o.length!==4||new Set(q.o).size!==4))throw Error(q.q);
            if(q.type==='num'&&(!Number.isFinite(numeric(q.a))||q.a.length>4))throw Error(q.q);
            if(q.type==='tf'&&(!/^[ĐS]{4}$/.test(q.a)||q.why.split('\\n').length!==4))throw Error(q.q)
        }
        if(mathAdded.length!==2292||new Set(mathAdded.map(q=>q.tag)).size!==19)throw Error('new math bank');
        for(let [type,n] of [['mc',1496],['tf',563],['num',1289]]){
            if(bank.filter(q=>q.type===type).length!==n)throw Error(type+' capacity');
        }
        for(let i=0;i<19;i++){
            let focus='T'+pad(i+1),qs=make('TM',focus,0,h);
            const families=qs.map(q=>q.family).filter(Boolean);
            if(new Set(families).size!==families.length)throw Error('shared data');
            if(qs.some(q=>q.reused)||!qs.some(q=>q.skill===focus))throw Error('coverage '+focus);
            let r={k:'TM',questions:qs,answers:qs.map(q=>q.a),start:i,end:i+1,deadline:i+5400000};
            if(!validMath(r)||sum(grade(r))!==10)throw Error('paper');
            let tf=qs[12];
            for(let j=0;j<=4;j++)if(points(tf,tf.a.slice(0,j))!==[0,.1,.25,.5,1][j])throw Error('tf');
            h.unshift(r);
        }
        let q={type:'num',a:'6.5',max:.5};
        if(points(q,'6,5')!==.5||points(q,'6.50')!==.5||points(q,'6,5%')!==0||points(q,'')!==0)throw Error('numeric');
        return {variants:bank.length, forms:h.length, questions:h.flatMap(r=>r.questions).length}
    }"""))


def main():
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        KA.FOLDER=Path(tmp)
        server=KA.ThreadingHTTPServer(('127.0.0.1',0), KA.Handler)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        url='http://127.0.0.1:'+str(server.server_port)+'/'
        edge=pw.chromium.launch(channel='msedge',headless=True)
        try:
            errors=[]
            page=edge.new_page(viewport={'width':1080,'height':820})
            page.set_default_timeout(15000)
            page.on('pageerror',lambda err:errors.append(str(err)))
            page.goto(url+'Hoc-va-tu-kiem.html')
            page.click('[href="Kiem-tra.html#TM"]')
            page.wait_for_selector('[data-sub=M].chosen')
            check_generator(page)
            saved=exercise(page,url)
            assert len(list(KA.FOLDER.glob('*.json')))==2
            for r in saved:
                assert json.loads((KA.FOLDER/(r['id']+'.json')).read_text(encoding='utf-8'))==r
            check_desktop(page,url)
            check_progress(saved)
            print('PASS Python save, resume, auto-submit, score and progress')
            page.set_viewport_size({'width':360,'height':800})
            local=(KA.ROOT/'Kiem-tra.html').as_uri()
            exercise(page,local)
            check_desktop(page,local)
            assert page.evaluate('document.documentElement.scrollWidth<=360')
            def restore(records):
                page.set_input_files('#restore',{'name':'math.json','mimeType':'application/json',
                                                'buffer':json.dumps(records).encode()})
                page.wait_for_function("document.getElementById('alert').textContent.length>0")
            bad=copy.deepcopy(saved[0])
            bad['questions'][0]['type']='num'
            restore(bad)
            assert 'Không nhập' in page.inner_text('#alert')
            page.reload()
            restore(saved)
            page.wait_for_function('records().length===4')
            page.click('[data-test="'+saved[0]['id']+'"]')
            page.wait_for_selector('#copy')
            assert page.evaluate('active.result.total')==10
            assert page.evaluate('document.documentElement.scrollWidth<=360')
            assert not errors,errors
            print('PASS offline, mobile, cross-mode restore and invalid backup rejection')
        finally:
            edge.close()
            server.shutdown()
            server.server_close()


if __name__=='__main__':
    main()
