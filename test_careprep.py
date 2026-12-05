import copy
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from careprep import normalize, render, main

BASE = {'appointment':'2026-12-10','purpose':'Follow-up','events':[], 'questions':['First?', 'Second?']}

class CarePrepTests(unittest.TestCase):
    def test_sort_stable_without_mutation(self):
        data = copy.deepcopy(BASE)
        data['events'] = [{'date':'2026-12-03','note':'Later'}, {'date':'2026-12-01','note':'Earlier'}, {'date':'2026-12-01','note':'Same day'}]
        before = copy.deepcopy(data)
        self.assertEqual([e['note'] for e in normalize(data)['events']], ['Earlier','Same day','Later'])
        self.assertEqual(data, before)

    def test_question_order_and_empty_timeline(self):
        result = render(BASE)
        self.assertLess(result.index('First?'),result.index('Second?'))
        self.assertIn('(No events entered)',result)

    def test_validation(self):
        for change in [{'appointment':'2026-02-30'}, {'purpose':''}, {'questions':'oops'}, {'events':[{'date':'2026-12-01'}]}, {'unknown':'x'}, {'questions':['x']*31}]:
            with self.subTest(change=change), self.assertRaises(ValueError): normalize({**BASE,**change})

    def test_control_characters_rejected(self):
        with self.assertRaises(ValueError): render({**BASE,'purpose':'escape\x1b[31m'})

    def test_plain_text_preserves_markup(self):
        self.assertIn('<b>my words</b>',render({**BASE,'purpose':'<b>my words</b>'}))

    def test_cli_writes_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            src, dst = Path(directory)/'input.json', Path(directory)/'summary.txt'
            src.write_text(json.dumps(BASE))
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                self.assertEqual(main([str(src),str(dst)]),0)
                original = dst.read_text()
                self.assertEqual(main([str(src),str(dst)]),2)
            self.assertEqual(dst.read_text(),original)

    def test_invalid_json_leaves_no_output(self):
        with tempfile.TemporaryDirectory() as directory:
            src, dst = Path(directory)/'input.json', Path(directory)/'summary.txt'
            src.write_text('{private words')
            log = StringIO()
            with redirect_stderr(log): self.assertEqual(main([str(src),str(dst)]),2)
            self.assertFalse(dst.exists())
            self.assertNotIn('private words',log.getvalue())

if __name__ == '__main__': unittest.main()
