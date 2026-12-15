import unittest
from audit import inspect
class TestQuotes(unittest.TestCase):
 def test_cases(self):
    r=inspect('{"needs":[{"id":"C1","text":"一","quote":"ABC "},{"id":"C2","text":"二","quote":"def"}]}','ABC: DEF')
    self.assertTrue(r['format_ok'])
    self.assertEqual([x['budget'] for x in r['items']],['1/2','1/2'])
    self.assertEqual([x['match'] for x in r['items']],[
        dict(exact=False,trim=True,casefold=False,both=True),
        dict(exact=False,trim=False,casefold=True,both=True)])
    self.assertEqual(r['items'][0]['raw']['quote'],'ABC ')
 def test_reject(self):
    for x in ('{}','[]','bad','{"needs":[]}','{"needs":[{"id":"C1","text":"a","quote":" "}]}','{"needs":[{"id":"C1","text":" ","quote":"Q"}]}','{"needs":[{"id":"C2","text":"a","quote":"Q"}]}'):
        self.assertFalse(inspect(x,'Q')['format_ok'])
 def test_missing_text(self):
    a=inspect('{"needs":[{"id":"C1","quote":"ABC"}]}','abc')
    self.assertIn('text',a['items'][0]['errors'])
 def test_no_repair(self):
    a=inspect('{"needs":[{"id":"C1","text":"a","quote":"A B"}]}','A  B')
    self.assertFalse(a['items'][0]['match']['both'])
 def test_v1_fenced_response(self):
    text='\x60\x60\x60json\n{"needs":[{"id":"C1","text":"a","quote":"An"}]}\n\x60\x60\x60'
    r=inspect(text,'An example')
    self.assertTrue(r['format_ok'])
    self.assertFalse(r['bare_json'])
    self.assertEqual(r['items'][0]['raw']['quote'],'An')
