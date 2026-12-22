"""Compare two explicitly supplied, complete object snapshots by stable ID."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'scripts'))
from resolve import read,resolve,require,reverse
GROUPS={'electrical':'schematic-design','drawing':'schematic-layout','placement':'pcb-placement','routing':'pcb-routing','copper':'pcb-copper'}
def compare(a,b):
    resolve('change-analysis')
    conf=read('optimization-map.yaml')
    require(a['unit']==b['unit'] and a['unit'] and a['document']==b['document'] and a['document'],'snapshot mismatch')
    def index(x):
        objs=x['objects']
        d={o['id']:o for o in objs}
        require(len(d)==len(objs) and all(d),'unstable id')
        return d
    x,y=index(a),index(b)
    out=[]
    for key in sorted(set(x)|set(y)):
        l=x.get(key,{});r=y.get(key,{})
        for field in sorted((set(l)|set(r))-{'id'}):
            if field in l and field in r and l[field]==r[field]:continue
            skill=GROUPS.get(field)
            target=conf['candidates'].get(skill,{})
            out.append(dict(id=key,domain=field,action='add' if field not in l else 'remove' if field not in r else 'change',before=l.get(field),after=r.get(field),candidate=skill,target=target,affected=reverse(target['file']) if target else [],cause='未判定，需对照证据和意图',approval='pending'))
    return out
if __name__=='__main__':
    a,b=[json.loads(Path(p).read_text(encoding='utf-8-sig')) for p in sys.argv[1:]]
    print(json.dumps(compare(a,b),ensure_ascii=False,indent=2))
