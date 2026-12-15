import unittest,json
from collect import normalize
from expand import fingerprint
class Tests(unittest.TestCase):
    def setUp(self):
        self.cards={i:{'is_extra_deck':str(i>=50).lower(),'is_placeholder':str(i==49).lower()} for i in range(1,81)}
        self.data={'main_deck':json.dumps(list(range(1,41))),'side_deck':'[]','extra_deck':'[51]'}
    def check(self,**kwargs):
        return normalize({**self.data,**kwargs},self.cards,{1001:1})
    def test_valid(self):self.assertEqual(len(self.check()[0]),40)
    def test_size(self):self.assertEqual(self.check(main_deck='[1]'),'size')
    def test_bad(self):self.assertEqual(self.check(extra_deck='['),'malformed')
    def test_no_assumption(self):self.assertEqual(self.check(side_deck=''),'malformed')
    def test_bad_id(self):self.assertEqual(self.check(side_deck='["test"]'),'bad_ids')
    def test_unknown(self):self.assertEqual(self.check(side_deck='[999]'),'unknown')
    def test_placeholder(self):self.assertEqual(self.check(side_deck='[49]'),'placeholder')
    def test_art(self):self.assertEqual(self.check(side_deck='[1001]')[2],[1])
    def test_combined(self):self.assertEqual(self.check(side_deck='[1,1001,1]'),'copies')
    def test_wrong_section(self):self.assertEqual(self.check(extra_deck='[3]'),'section')
    def test_long(self):self.assertEqual(self.check(side_deck=json.dumps(list(range(1,17)))),'size')
    def test_order(self):self.assertEqual(fingerprint(self.check()),fingerprint(self.check(main_deck=json.dumps(list(range(40,0,-1))))))
    def test_quantity(self):self.assertNotEqual(fingerprint(self.check()),fingerprint(self.check(side_deck='[1]')))
if __name__=='__main__':unittest.main()
