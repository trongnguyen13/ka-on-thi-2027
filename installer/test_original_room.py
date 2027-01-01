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
            let count = 0, graded = 0, completeCount = 0, multi = 0;
            for (const p of catalog) {
                paper = await loadPaper(p.id);
                r = {schema:28, code:p.id, answers:paper.qs.map(q => q.key)};
                r.result = calculate();
                if (r.result.count !== p.graded || r.result.points !== r.result.possible ||
                    (full(p) && r.result.points !== 10)) throw Error(p.id);
                if (full(p)) completeCount++;
                graded += r.result.count;
                paper.qs.forEach((q,i) => {
                    const fail = () => {throw Error(p.id + ' ' + q.code)};
                    if (!rich(q.body) || !review(q,i).includes('<details>')) fail();
                    if (q.key && rating(q,'').score !== 0) fail();
                    if (q.type === 'mc') {
                        const valid = q.accept || [q.key];
                        for (const x of 'ABCD') {
                            if (rating(q,x).score !== (valid.includes(x) ? .25 : 0)) fail();
                        }
                        if (q.accept) {
                            if (rating(q,'17.321').score || !review(q,i).includes(valid.join(' hoặc '))) fail();
                            multi++;
                        }
                    }
                    if (q.type === 'tf') {
                        for (let n = 0; n <= 4; n++) {
                            const a = q.key.slice(0,n) + '----'.slice(n);
                            if (rating(q,a).score !== [0,.1,.25,.5,1][n]) fail();
                        }
                    }
                    if (q.type === 'num' && rating(q,q.key.replace('.',',')).score !== .5) fail();
                    if (q.changed) {
                        r.schema = 27;
                        if (!review(q,i).includes('Điểm đã lưu')) fail();
                        r.schema = 28;
                    }
                    count++;
                });
            }
            r = null;
            paper = null;
            return [count, graded, completeCount, multi];
        }""")
        assert counts == [5627, 5606, 250, 7], counts
        page.goto((ROOT / 'Kiem-tra.html').as_uri() + '?goc')
        page.wait_for_selector('#home h1')
        page.fill('#person', 'TEST')
        page.fill('#search', 'M072')
        page.click('[data-code="M072"]')
        page.click('#q0 button[data-val="C"]')
        assert not page.locator('article details').count()
        page.click('#finish')
        page.wait_for_selector('#q0 .result')
        assert '0,25 / 10' in page.inner_text('#exam h1')
        assert 'C hoặc D' in page.inner_text('#q0 .result')
        page.click('#back')
        page.click('#logBtn')
        page.locator('#history button[data-record]').first.click()
        page.wait_for_selector('#q0 .result')
        assert '0,25 / 10' in page.inner_text('#exam h1')
        assert not errors, errors
        print('PASS offline grading, answer alternatives, review, history', counts)
        browser.close()


if __name__ == '__main__':
    main()
