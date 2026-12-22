"""Evaluate authorized field-level changes of matched snapshot objects."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'scripts'))
from resolve import resolve,require
def gate(skill,a,b,plan):
    allowed=set(resolve(skill)['change_domains'])
    require(a['document'] and a['document']==b['document'] and a['unit'] and a['unit']==b['unit'],'scope mismatch')
    def indexed(s):
        require(s.get('complete') is True and s['objects'],'incomplete')
        rows={o['id']:o for o in s['objects']}
        require(len(rows)==len(s['objects']) and all(rows),'ambiguous identity')
        for o in rows.values():
            require(len(o)>1 and not set(o)-{'id','electrical','drawing','placement','routing','copper'},'unclassified')
        return rows
    x,y=indexed(a),indexed(b)
    require(x.keys()==y.keys(),'identity set changed')
    permit=plan['allow']
    require(set(permit)<=x.keys() and all(isinstance(ds,list) and set(ds)<=allowed for ds in permit.values()),'outside permission')
    errors=[]
    for oid,o in x.items():
        require(o.keys()==y[oid].keys(),'field coverage changed')
        for f in o:
            if json.dumps(o[f],sort_keys=True)!=json.dumps(y[oid][f],sort_keys=True) and f not in permit.get(oid,[]):
                errors.append([oid,f])
    return errors
if __name__=='__main__':
    try:
        bad=gate(sys.argv[1],*[json.loads(Path(p).read_text(encoding='utf-8-sig')) for p in sys.argv[2:]])
        print(json.dumps({'unauthorized':bad}))
        sys.exit(int(bool(bad)))
    except Exception as e:sys.exit('BLOCKED '+str(e))
