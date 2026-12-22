"""Compare externally supplied full electrical snapshots after one sheet edit."""
import sys,json
from pathlib import Path
def unique(pairs):
    obj=dict(pairs)
    if len(obj)!=len(pairs):raise ValueError('duplicate key')
    return obj

def check(ok,where):
    if not ok:raise ValueError(where)

def text(x):return isinstance(x,str) and bool(x.strip())

def index(s):
    check(s['complete'] is True and text(s['document']) and text(s['page']),'incomplete')
    parts=s['components']
    check(isinstance(parts,dict) and parts,'components')
    nets={};facts={}
    for ref,c in parts.items():
        check(text(ref) and isinstance(c,dict),ref)
        check(all(text(c[k]) for k in ('model','value','footprint')) and isinstance(c['params'],dict),ref)
        pins=c['pins'];nc=c['nc']
        check(isinstance(pins,dict) and pins and isinstance(nc,list) and len(set(nc))==len(nc) and set(nc)<=pins.keys(),ref)
        for pin,net in pins.items():
            check(text(pin) and (net is None or text(net)),ref)
            if net is not None:nets.setdefault(net,set()).add((ref,pin))
        facts[ref]=json.dumps(dict(c,pins=sorted(pins),nc=sorted(nc)),sort_keys=True,allow_nan=False)
    return facts,nets

def compare(a,b):
    x,l=index(a);y,r=index(b)
    check(a['document']==b['document'] and a['page']==b['page'],'target mismatch')
    parts=sorted(k for k in x.keys()|y.keys() if x.get(k)!=y.get(k))
    changes={}
    for k in sorted(l.keys()|r.keys()):
        old=l.get(k,set());new=r.get(k,set())
        if old!=new:changes[k]=dict(removed=sorted(old-new),added=sorted(new-old))
    return dict(page=a['page'],status='FAIL' if parts or changes else 'PASS',components=parts,nets=changes)

if __name__=='__main__':
    try:
        a,b=[json.loads(Path(p).read_text(encoding='utf-8-sig'),object_pairs_hook=unique) for p in sys.argv[1:]]
        result=compare(a,b)
        print(json.dumps(result,ensure_ascii=False))
        sys.exit(int(result['status']!='PASS'))
    except (ValueError,KeyError,TypeError,OSError) as e:
        print(json.dumps(dict(status='UNKNOWN',reason=str(e))))
        sys.exit(2)
