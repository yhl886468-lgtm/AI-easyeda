import sys,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'validators/schematic'))
from page_diff import compare,unique
class Page(unittest.TestCase):
    def setUp(self):
        self.a=dict(complete=True,page='P1',document='test',components={'U1':dict(model='demo',value='x',footprint='demo',params={},pins={'1':'a','2':'b','3':None},nc=['3'])})
        self.b=copy.deepcopy(self.a)
    def test_reorder_and_swap(self):
        c=self.b['components']['U1']
        c['pins']={'2':'b','1':'a','3':None}
        self.assertEqual(compare(self.a,self.b)['status'],'PASS')
        c['pins'].update({'2':'a','1':'b'})
        self.assertEqual(len(compare(self.a,self.b)['nets']),2)
    def test_fields(self):
        for k,v in [('model','y'),('value','z'),('params',{'rating':'x'}),('nc',[])]:
            b=copy.deepcopy(self.a)
            b['components']['U1'][k]=v
            self.assertEqual(compare(self.a,b)['components'],['U1'])
    def test_unknown(self):
        for k,v in [('complete',False),('document','other'),('page','P2'),('components',{})]:
            with self.assertRaises(ValueError):compare(self.a,{**self.b,k:v})
        with self.assertRaises(ValueError):unique([('a',1),('a',2)])
