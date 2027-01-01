"""Exercise all practice formats locally with Playwright. No student files."""
import sys, json, tempfile, runpy
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1]).resolve()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge")
    page = browser.new_page(offline=True)
    errors = []
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((ROOT/'Hoc-va-tu-kiem.html').as_uri())
    page.evaluate("""()=>{
        openBook('anh');db.AN09s0=true;show(lessons.find(l=>l.id==='AN09'));
        if($('s0')||!$('score').textContent.includes('0/2'))throw Error('held check');
        $('reveal').click();$('s1').click();$('s2').click();
        if(!$('score').textContent.includes('2/2')||!db.AN09s0)throw Error('legacy');
        for(const l of lessons){
            show(l);
            if(!$('score').textContent.includes(l.id==='AN09'?'/2':'/3'))throw Error(l.id)
        }
    }""")
    page.goto((ROOT/'Kiem-tra.html').as_uri())
    assert not errors,errors
    page.evaluate("""()=>{
        for(const q of [{ref:pendingRefs[0]},{uid:pendingIds[0]},{uid:pendingGroups[0]+'1'}]){
            const old={questions:[q],k:'TS',answers:[''],end:1};
            if(!pendingReview(old)||grade(old)!==null||score(old)!=='Chờ duyệt')throw Error('legacy grade')
        }
        if(pendingReview({k:'TS',questions:[{q:'ok'}]}))throw Error('safe')
    }""")
    api=runpy.run_path(str(ROOT/'KA.py'))
    groups=page.evaluate("()=>[pendingRefs,pendingStems,pendingIds,pendingGroups]")
    assert groups==[api[x] for x in ('PENDING_REFS','PENDING_STEMS','PENDING_IDS','PENDING_GROUPS')]
    assert list(map(len,groups))==[337,0,21,39]
    with tempfile.TemporaryDirectory() as tmp:
        progress=api['progress']
        progress.__globals__['FOLDER']=Path(tmp)
        record=page.evaluate("""()=>{
            let questions=make('CS','',0,[]),answers=questions.map(q=>q.a);
            return {person:'test',k:'CS',start:1000000000000,end:1000000001000,questions,answers,
                    result:{points:questions.map(q=>q.max)}}
        }""")
        for i,ref in enumerate(['test',groups[0][0]]):
            record['questions'][0]['ref']=ref
            (Path(tmp)/(str(i)*32+'.json')).write_text(json.dumps(record),encoding='utf8')
        assert progress('test')['CS']['count']==1
        page.evaluate("""r=>{
            openTest(r);
            if(!$('backList')||$('submit')||!$('content').innerText.includes(r.questions[0].q.slice(0,15)))
                throw Error('review old attempt');
        }""",record)
    for k,n in dict(TS=28,TD=28,TV=7,TA=40,TM=22,CS=10,CD=15,CV=1,CA=20).items():
        print(k,page.evaluate("""([k,n])=>{
            const hist=[],seen=new Set();
            for(let j=0;j<40;j++){
                const qs=make(k,'',0,hist);
                const fail=(msg,q)=>{throw Error([k,j,msg,q?.uid,q?.ref,q?.q?.slice(0,90)].join(' '))};
                if(qs.length!==n||sum(qs.map(q=>q.max))!==types[k][2])fail('format');
                if(pendingReview({k,questions:qs}))fail('held',qs.find(q=>pendingReview({k,questions:[q]})));
                for(let q of qs){
                    if(!q.q.trim()||!q.why?.trim()||!q.uid)fail('empty',q);
                    seen.add(q.uid);
                    if(q.type==='mc'&&(q.o.length!==4||new Set(q.o.map(t=>t.trim())).size!==4||!/^[ABCD]$/.test(q.a)))fail('mc',q);
                    if(q.type==='tf'&&(q.o.length!==4||!/^[ĐS]{4}$/.test(q.a)))fail('tf',q);
                    if(q.type!=='write'&&points(q,String(q.a))!==q.max)fail('score',q);
                }
                hist.unshift({k,questions:qs,answers:qs.map(q=>String(q.a||'')),start:j,end:j+1});
                if(hist.length>8)hist.pop();
            }
            return seen.size
        }""",[k,n]),flush=True)
    assert not errors,errors
    browser.close()
