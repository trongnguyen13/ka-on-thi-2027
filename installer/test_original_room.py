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
            for (const p of catalog) {
                paper = await loadPaper(p.id);
                r = {schema:29, code:p.id, answers:paper.qs.map(q => q.key)};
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
            r = null;
            paper = null;
            return [count, graded, completeCount, held];
        }""")
        assert counts == [5627, 5153, 38, 453], counts
        page.goto((ROOT / 'Kiem-tra.html').as_uri() + '?goc')
        page.wait_for_selector('#home h1')
        page.fill('#person', 'TEST')
        page.fill('#search', 'M072')
        page.click('[data-code="M072"]')
        page.wait_for_selector('#q1')
        assert not page.locator('#q0, #q15').count()
        assert '0/20' in page.inner_text('#progress')
        page.click('#q1 button[data-val="D"]')
        assert '1/20' in page.inner_text('#progress')
        page.wait_for_selector('#nav button.done[data-jump="1"]')
        page.reload()
        page.wait_for_selector('#home h1')
        page.fill('#search', 'M072')
        page.click('[data-code="M072"]')
        page.wait_for_selector('#q1 button[aria-pressed="true"]')
        assert not page.locator('article details').count()
        page.click('#finish')
        page.wait_for_selector('#q1 .result')
        assert '0,25 / 8,75' in page.inner_text('#exam h1')
        assert 'I.1, II.4' in page.inner_text('#exam .notice')
        page.click('#back')
        page.click('#logBtn')
        page.locator('#history button[data-record]').first.click()
        page.wait_for_selector('#q1 .result')
        assert '0,25 / 8,75' in page.inner_text('#exam h1')
        assert not errors, errors
        print('PASS offline grading, quarantine, review, history', counts)
        browser.close()


if __name__ == '__main__':
    main()
