import unittest
from check import check
from diff import compare
from resolve import *
class Regression(unittest.TestCase):
    def test_every_rule(self):
        cases={'eq':(['a','a'],['a','b']),'ge':([2,1],[1,2]),'empty':(['NC'],['a']),'false':([False],[True]),'pair':([1,1,.1],[1,2,.1]),'via':([1,3,1,.5],[1,1,1,.5]),'power':([2,2,.8,2],[2,2,.8,4]),'logic':([3,2,1,0],[1,2,1,0]),'heat':([20,1,10,50],[20,5,10,50])}
        count=0
        for f in (ROOT/'rules').glob('*/checks.yaml'):
            for r in read(f.relative_to(ROOT)):
                count+=1
                for values,state in zip((*cases[r['method']],[]),['PASS','FAIL','UNKNOWN']):
                    o=dict(id='sample',type=r['scope'],**dict(zip(r['fields'],values)))
                    rows=check(r['skills'][0],{'objects':[o]})
                    self.assertEqual(next(row[2] for row in rows if row[0]==r['id']),state,r['id'])
        self.assertEqual(count,23)
    def test_diff(self):
        def snap(**kwargs):return dict(document='demo',unit='mm',objects=[dict(id='A',**kwargs)])
        self.assertEqual(compare(snap(),snap()),[])
        for field,k in zip(['electrical','drawing','placement','routing','copper'],['schematic-design','schematic-layout','pcb-placement','pcb-routing','pcb-copper']):
            self.assertEqual(compare(snap(),snap(**{field:1}))[0]['candidate'],k)
    def test_missing(self):
        self.assertTrue(any(r[2]=='UNKNOWN' for r in check('pcb-routing',dict(objects=[dict(id='1',type='track',width=.2,minimum=.1)]))))
        with self.assertRaises(ValueError):check('schematic-layout',dict(objects=[dict(id='1',type='track')]))
    def test_scope(self):
        sys.path.insert(0,str(ROOT/'validators/schematic'))
        from scope import gate
        def snap(e=0,p=0,d=0):return dict(complete=True,unit='mm',document='demo',objects=[dict(id='x',electrical=e,placement=p,drawing=d)])
        plan={'allow':{'x':['drawing']}}
        self.assertEqual(gate('schematic-layout',snap(),snap(d=1),plan),[])
        self.assertEqual(gate('schematic-layout',snap(),snap(e=1),plan),[['x','electrical']])
        self.assertEqual(gate('pcb-routing',snap(),snap(p=1),{'allow':{}}),[['x','placement']])
        with self.assertRaises(ValueError):gate('schematic-review',snap(),snap(),plan)
        with self.assertRaises(KeyError):gate('pcb-placement',snap(),{},plan)
