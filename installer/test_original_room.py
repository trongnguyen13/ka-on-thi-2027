"""Exercise the original-paper grader in a temporary browser profile."""
from pathlib import Path
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome', headless=True)
        page = browser.new_page(offline=True)
        errors = []
        page.on('pageerror', lambda exc: errors.append(str(exc)))
        page.on('dialog', lambda dlg: dlg.accept())
        page.goto((ROOT / 'De-goc.html').as_uri())
        page.wait_for_function('!!db')
        page.fill('#person', 'TEST')
        counts = page.evaluate("""async () => {
            let count = 0, graded = 0, completeCount = 0, held = 0;
            for (const p of catalog.filter(p => p.id.startsWith('M'))) {
                paper = await loadPaper(p.id);
                r = {schema:31, code:p.id, answers:paper.qs.map(q => q.key)};
                r.result = calculate();
                if (r.result.count !== p.graded || r.result.points !== r.result.possible ||
                    (full(p) && r.result.points !== 10)) throw Error(p.id);
                if (full(p)) completeCount++;
                if (r.result.excluded.length !== p.held || r.result.review.length) throw Error(p.id);
                if (answered() !== p.graded || available() !== p.count - p.held) throw Error(p.id);
                graded += r.result.count;
                paper.qs.forEach((q,i) => {
                    const fail = () => {throw Error(p.id + ' ' + q.code)};
                    if (q.type === 'held') {
                        r.answers[i] = 'A';
                        if (rating(q,'A') !== null || r.result.marks[i] !== null ||
                            !r.result.excluded.includes(q.code)) fail();
                        held++;
                        return;
                    }
                    if (!rich(q.body) || !review(q,i).includes('<details>')) fail();
                    if (q.key && rating(q,'').score !== 0) fail();
                    if (q.type === 'mc') {
                        const valid = q.accept || [q.key];
                        for (const x of 'ABCD') {
                            if (rating(q,x).score !== (valid.includes(x) ? .25 : 0)) fail();
                        }
                    }
                    if (q.type === 'tf') {
                        for (let n = 0; n <= 4; n++) {
                            const a = q.key.slice(0,n) + '----'.slice(n);
                            if (rating(q,a).score !== [0,.1,.25,.5,1][n]) fail();
                        }
                    }
                    if (q.type === 'num' && rating(q,q.key.replace('.',',')).score !== .5) fail();
                });
                const again = calculate();
                if (answered() !== p.graded || again.review.length || again.points !== r.result.points)
                    throw Error(p.id);
                count += paper.qs.length;
            }
            paper = await loadPaper('M242');
            r = {schema:28, code:'M242', start:100, end:200, answers:paper.qs.map(q=>q.key)};
            r.result = calculate();
            r.result.label = 'Điểm 10 / 10';
            r.result.possible = 10;
            r.result.review = ['T01'];
            render();
            if (!document.querySelector('#exam h1').textContent.includes('10 / 10') ||
                document.querySelector('#q14') || historyEntry(r).compareFull || !historyEntry(r).warning ||
                document.querySelector('#exam').textContent.includes('Em nên ôn lại')) throw Error('legacy');
            // A 3.0 attempt must only gain a warning when more items were withdrawn.
            if (hasNewExclusions({...r, schema:29})) throw Error('unchanged 3.0 paper');
            paper = await loadPaper('M072');
            r = {schema:29, code:'M072', start:100, end:200, answers:paper.qs.map(q=>q.key)};
            r.result = calculate();
            r.result.review = ['T01'];
            r.result.label = '8,75 / 8,75';
            render();
            if (!historyEntry(r).warning || historyEntry(r).compareFull ||
                document.querySelector('#q14') ||
                !document.querySelector('#exam h1').textContent.includes('8,75 / 8,75') ||
                document.querySelector('#exam').textContent.includes('Em nên ôn lại') ||
                hasNewExclusions({...r, schema:31})) throw Error('new exclusions');
            r = null;
            paper = null;
            return [count, graded, completeCount, held];
        }""")
        assert counts == [5627, 5127, 31, 479], counts
        stats = page.evaluate("""async () => {
            const sums = {auto:0, essay:0, held:0, images:0, full:0};
            let fifth = false;
            for (const p of additional) {
                paper = await loadPaper(p.id);
                r = {schema:31, code:p.id, answers:paper.qs.map(q => q.key)};
                r.result = calculate();
                let v = r.result;
                if (v.right !== p.graded || v.points !== v.possible ||
                    v.excluded.length !== p.held || available() !== p.count-p.held ||
                    answered() !== p.graded || full(p) !== (p.standard && p.held===0))
                    throw Error(p.id);
                if (full(p)) {
                    if (v.points !== 10) throw Error(p.id);
                    sums.full++;
                } else if (p.standard && v.possible>=10) throw Error(p.id);
                if (paper.passage) rich(paper.passage);
                sums.images += paper.pics.length;
                paper.qs.forEach((q,i) => {
                    function check(ok) {if (!ok) throw Error(p.id+' '+q.code)}
                    if (q.type==='held') {
                        check(v.marks[i]===null && rating(q,'A')===null && !q.key);
                        sums.held++;
                        return;
                    }
                    check(rich(q.body) && review(q,i).includes('<details>'));
                    if (q.type==='essay') {
                        check(v.marks[i]===null && rating(q,'test')===null);
                        sums.essay++;
                        return;
                    }
                    sums.auto++;
                    check(rating(q,'').score===0);
                    if (q.type==='tf') {
                        for (let n=0;n<=4;n++) {
                            const a=q.key.slice(0,n)+'----'.slice(n);
                            check(rating(q,a).score===[0,.1,.25,.5,1][n]);
                        }
                    }
                    if (q.type==='mc') {
                        const div=document.createElement('div');
                        div.innerHTML=choices(q,i);
                        check(div.querySelectorAll('button').length===q.options.length);
                        for (const [j,btn] of [...div.querySelectorAll('button')].entries()) {
                            const letter='ABCDE'[j];
                            check(btn.textContent===letter+'. '+q.options[j]);
                            if (j===4) fifth=true;
                            check(rating(q,letter).score===(letter===q.key ? (p.standard ? .25 : 1) : 0));
                        }
                    }
                    if (q.type==='num') {
                        check(rating(q,q.key.replace('.',',')).score===.25);
                        check(rating(q,'12/3').score===0);
                    }
                });
            }
            if (!fifth) throw Error('No E choice');
            paper=null; r=null;
            return sums;
        }""")
        assert (stats['auto'],stats['essay'],stats['held'],stats['full']) == (11254,287,1056,167)
        print('PASS four additional subjects', stats)
        page.goto((ROOT / 'Kiem-tra.html').as_uri() + '?goc')
        page.wait_for_selector('#home h1')
        page.fill('#person', 'TEST')
        page.fill('#search', 'M072')
        page.click('[data-code="M072"]')
        page.wait_for_selector('#q1')
        assert not page.locator('#q0, #q14, #q15').count()
        assert '0/19' in page.inner_text('#progress')
        page.click('#q1 button[data-val="D"]')
        assert '1/19' in page.inner_text('#progress')
        page.wait_for_selector('#nav button.done[data-jump="1"]')
        page.wait_for_selector('body[data-saved$="-2"]')
        page.reload()
        page.wait_for_selector('#home h1')
        page.fill('#search', 'M072')
        page.click('[data-code="M072"]')
        page.wait_for_selector('#q1 button[aria-pressed="true"]')
        assert not page.locator('article details').count()
        page.click('#finish')
        page.wait_for_selector('#q1 .result')
        assert '0,25 / 7,75' in page.inner_text('#exam h1')
        assert 'I.1, II.3, II.4' in page.inner_text('#exam .notice')
        page.click('#back')
        page.click('#logBtn')
        page.locator('#history button[data-record]').first.click()
        page.wait_for_selector('#q1 .result')
        assert '0,25 / 7,75' in page.inner_text('#exam h1')
        page.click('#back')
        page.set_viewport_size({'width':390,'height':844})
        page.select_option('#subject','V')
        page.select_option('#kind','held')
        assert page.locator('#list button:disabled').count()
        page.select_option('#kind','')
        page.fill('#search','V034')
        page.click('[data-code="V034"]')
        page.wait_for_selector('.passage img')
        page.wait_for_function("document.querySelector('.passage img').naturalWidth>0")
        assert page.evaluate('document.body.scrollWidth<=innerWidth')
        assert not page.locator('article details').count()
        page.locator('textarea').first.fill('Bài viết có dấu <và> & xuống dòng.')
        page.click('#back')
        page.reload()
        page.fill('#person','TEST')
        page.fill('#search','V034')
        page.click('[data-code="V034"]')
        assert page.locator('textarea').first.input_value().startswith('Bài viết có dấu <và> &')
        page.click('#finish')
        page.wait_for_selector('article details')
        assert 'Tự đối chiếu' in page.inner_text('#exam h1')
        assert page.locator('textarea[readonly]').count()==7
        page.click('#back')
        for item in ('A001','S001','D001'):
            page.select_option('#subject',item[0])
            page.fill('#search', item)
            page.click('[data-code="'+item+'"]')
            page.wait_for_selector('.choices.named')
            assert page.evaluate('document.body.scrollWidth<=innerWidth')
            assert not page.locator('article details').count()
            page.locator('.choices.named button').first.click()
            assert '1/' in page.inner_text('#progress')
            page.click('#finish')
            page.wait_for_selector('article details')
            page.click('#back')
            page.click('#logBtn')
            assert item in page.inner_text('#history') and 'V034' not in page.inner_text('#history')
            with page.expect_download() as download:
                page.click('#export')
            assert download.value.suggested_filename == 'KA-de-goc.json'
        assert not errors, errors
        print('PASS offline grading, quarantine, review, history', counts)
        browser.close()


if __name__ == '__main__':
    main()
