"""stdin JSON {objects:[{id,type,...}]}. Nonzero exit blocks release."""
import sys,json,runpy,math
from resolve import *
def check(skill,data):
    plan=resolve(skill)
    rules={};methods={}
    for f in plan['files']:
        if f.startswith('rules/'):
            rules.update({r['id']:r for r in read(f) if r['id'] in plan['rules']})
        if f.endswith('/checks.py'):methods.update(runpy.run_path(str(local(f)))['METHODS'])
    out=[];items=data['objects']
    require(len({o['id'] for o in items})==len(items),'duplicate object id')
    require(all(o['type'] in {r['scope'] for r in rules.values()} for o in items),'object outside scope')
    for rid,r in rules.items():
        objs=[o for o in items if o['type']==r['scope']]
        if not objs:
            rationale=data.get('excluded',{}).get(rid)
            out.append([rid,None,'NOT_APPLICABLE' if isinstance(rationale,str) and rationale.strip() else 'UNKNOWN',rationale])
        for o in objs:
            try:
                args=[o[k] for k in r['fields']]
                require(all(x is not None and x!='' for x in args),'missing')
                op=r['method']
                if op not in ('eq','empty','false'):
                    require(all(type(x) in (int,float) and math.isfinite(x) and (x>=0 or op in ('logic','heat')) for x in args),'invalid magnitude')
                elif op=='false':require(type(args[0]) is bool,'boolean')
                elif op=='eq':require(all(isinstance(x,str) and x.strip() for x in args),'expected strings')
                ok=methods[op](*args)
                out.append([rid,o['id'],'PASS' if ok else 'FAIL',args])
            except (LookupError,TypeError,ValueError,ArithmeticError) as e:out.append([rid,o['id'],'UNKNOWN',str(e)])
    require(out and items,'no observations')
    return out
if __name__=='__main__':
    try:
        rows=check(sys.argv[1],json.load(sys.stdin))
        print(json.dumps(rows,ensure_ascii=False))
        sys.exit(int(any(x[2] in ('FAIL','UNKNOWN') for x in rows)))
    except Exception as e:sys.exit('BLOCKED '+str(e))
