from stage_events import *
import unittest
class EventTests(unittest.TestCase):
 def test_import(self):
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        path=Path(tmp)
        ids=[r['card_id'] for r in read('cards_export.csv') if r['tcg_release_date'] and r['tcg_release_date']<'2024' and r['is_extra_deck']=='false' and r['is_placeholder']=='false' and r['card_id']!='6728559'][:40]
        def make():
            with (path/'input.csv').open('w',newline='') as f:
                w=csv.writer(f);w.writerow('source,permission_ref,deck_key,event_name,event_date,placement,format,region_checked,section_confirmed,section,card_id,quantity'.split(','))
                for i in range(5):
                    for n,cid in enumerate(ids):
                        w.writerow(['synthetic','unit-test',str(i),'Example','2025-10-27' if i!=2 else 'bad','Top 32','tcg','yes','yes','main',6728559 if i==3 and n==1 else cid,4 if i==4 else 1])
        make()
        self.assertEqual(stage(path/'input.csv',path/'out'),{'staged':1,'duplicate':1,'restriction':1,'bad_row':1,'invalid_date':1})
        with self.assertRaises(FileExistsError):stage(path/'input.csv',path/'out')
        with self.assertRaises(ValueError):stage(path/'input.csv',Path('docs'))
if __name__=='__main__':unittest.main()
