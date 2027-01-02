"""Round trips in a disposable five-subject bank. No study records or real papers change."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import catalog as cat


def question(code='I.1', answer='A'):
    return dict(code=code,type='mc',body='Câu thử',options=['Một','Hai'],key=answer,
                explain='Lời giải thử',tags=['T01'])


def write_paper(root, pid, questions, **extra):
    doc = dict(id=pid,edition=31 if pid.startswith('M') else 32,qs=questions,pics=[],**extra)
    path = root / ('De-'+cat.FOLDERS[pid[0]]) / (pid+'.js')
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(cat.PREFIX+json.dumps(doc,ensure_ascii=False).encode('utf8')+b';\r\n')
    return path


class CatalogTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = self.root = Path(temp.name)
        for name in (*cat.HELD,cat.INDEX):
            (root/name).parent.mkdir(exist_ok=True)
            (root/name).write_text('{}\n',encoding='utf8')
        source = ('const catalog=[{"id":"M001","title":"Tên Toán cũ"}],topics=["Bài 1"];\n'
                  'const additional=[];\nhttps://raw.githubusercontent.com/trongnguyen13/ka-on-thi-2027/'
                  +'0'*40+'/')
        for page in cat.PAGES:
            (root/page).write_text(source,'utf8')
        for s in cat.SUBJECTS:
            write_paper(root,s+'001',[question()])
        cat.sync(root,'1'*40,True)

    def rows(self):
        first,second = [(self.root/page).read_text('utf8') for page in cat.PAGES]
        self.assertEqual(first,second)
        self.assertIn('topics=["Bài 1"]',first)
        return {p['id']:p for key in ('catalog','additional') for p in cat.section(first,key)[0]}

    def test_english_groups(self):
        root = self.root
        qs = [dict(question(str(i)),options=list('ABCD'),first='1',group='1–40',weight=.25)
              for i in range(1,41)]
        qs[0]['reading'] = 'Read ⟦this⟧.'
        write_paper(root,'A301',qs,minutes=50)
        cat.sync(root,'2'*40,True)
        self.assertTrue(self.rows()['A301']['standard'])
        qs[1]['weight'] = 1
        write_paper(root,'A301',qs,minutes=50)
        cat.sync(root,'3'*40,True)
        self.assertFalse(self.rows()['A301']['standard'])
        qs[1]['first'] = '2'
        write_paper(root,'A301',qs,minutes=50)
        with self.assertRaisesRegex(ValueError,'ngữ liệu'):
            cat.sync(root,'4'*40,True)

    def test_insert_edit_repin_and_noop(self):
        root = self.root
        self.assertEqual(self.rows()['M001']['title'],'Tên Toán cũ')
        self.assertFalse(cat.sync(root,'2'*40))
        path = write_paper(root,'A077',[question()],title='Đề | mới </script>',minutes=45)
        write_paper(root,'M099B',[question()])
        cat.sync(root,'2'*40,True)
        row = self.rows()['A077']
        self.assertEqual(row['minutes'],45)
        self.assertEqual(self.rows()['M099B']['title'],'Đề Toán M099B')
        self.assertNotIn('</script>',(root/cat.PAGES[0]).read_text('utf8'))
        self.assertIn('De-goc.html#A077',(root/cat.LIST).read_text('utf8'))
        self.assertEqual(row['sha'],hashlib.sha256(path.read_bytes()).hexdigest())
        write_paper(root,'A077',[question(answer='B')],title='Đề | mới </script>',minutes=45)
        cat.sync(root,'3'*40,True)
        self.assertNotEqual(row['sha'],self.rows()['A077']['sha'])
        changed = question()
        changed['tags'] = ['T02','Nền']
        held = dict(code='I.2',type='held',body='',key='',tags=[],explain='',reason='Chờ giáo viên duyệt')
        write_paper(root,'M001',[changed,held])
        cat.sync(root,'4'*40,True)
        math = self.rows()['M001']
        self.assertEqual((math['count'],math['held'],math['graded'],math['solutions']),(2,1,1,1))
        self.assertEqual(math['topics'],[['T02','Nền'],[]])
        self.assertEqual(json.loads((root/cat.HELD[0]).read_bytes()),{'M001':['I.2']})
        self.assertTrue((root/cat.INDEX).read_text('ascii').startswith('4'*40+'\n'))
        self.assertFalse(cat.sync(root,'5'*40))

    def test_reject_invalid_before_writing(self):
        root = self.root
        files = (*cat.PAGES,*cat.HELD,cat.LIST,cat.INDEX)
        before = {f:(root/f).read_bytes() for f in files}
        path = write_paper(root,'S002',[question(),question()])
        with self.assertRaisesRegex(ValueError,'S002'):
            cat.sync(root,'2'*40,True)
        path.write_bytes(cat.PREFIX+b'{}; alert(1);')
        with self.assertRaisesRegex(ValueError,'S002'):
            cat.sync(root,'2'*40,True)
        path.write_bytes((root/'De-Su/S001.js').read_bytes())
        with self.assertRaisesRegex(ValueError,'S002'):
            cat.sync(root,'2'*40,True)
        write_paper(root,'S002',[question(answer='E')])
        with self.assertRaisesRegex(ValueError,'S002'):
            cat.sync(root,'2'*40,True)
        self.assertEqual(before,{f:(root/f).read_bytes() for f in files})


if __name__ == '__main__':
    unittest.main()
