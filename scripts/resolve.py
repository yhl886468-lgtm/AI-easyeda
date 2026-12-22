"""Exact dependency closure. No discovery or fallback."""
from pathlib import Path
import hashlib,json,sys,yaml,os
ROOT=Path(__file__).resolve().parents[1]
def require(ok,msg):
    if not ok: raise ValueError(msg)
def local(s):
    p=(ROOT/s).resolve()
    require(p.is_relative_to(ROOT) and p.is_file(),str(s))
    return p
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
class Unique(yaml.SafeLoader): pass
def mapping(loader,node):
    obj=loader.construct_mapping(node,deep=True)
    require(len(obj)==len(node.value),'duplicate key')
    return obj
Unique.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,mapping)
def read(p):
    if str(p)=='config/integrity.json':return json.loads(local(p).read_text(encoding='utf8'))
    return yaml.load(local(p).read_text(encoding='utf8'),Loader=Unique)
def project_selection(manifest, stages, domains):
    """Expand only the design stages and specialties selected by the coordinator."""
    routes = manifest['project_routes']
    selected = []
    for group, requested in [('domains', domains), ('stages', stages)]:
        table = routes[group]
        require(set(requested) <= table.keys(), 'unknown project '+group)
        for label, children in table.items():
            if label in requested:
                for child in children:
                    require(child != 'eda-master' and manifest['skills'][child]['mode']=='Design',
                            'not a project skill')
                    if child not in selected:
                        selected.append(child)
    return selected


def project_input(name):
    """Read one explicitly identified sibling profile, without directory discovery."""
    import re
    require(isinstance(name, str) and re.fullmatch(r'[\w-]+(?: [\w-]+)*', name),
            'invalid project name')
    key = name.replace(' ', '-')
    require(key.upper() not in {'CON','PRN','AUX','NUL'} and
            not re.fullmatch(r'(?:COM|LPT)[0-9]', key.upper()), 'reserved project name')
    folder = ROOT.parent/'AI-easyeda-Projects'/key
    require(folder.resolve()==folder and not folder.resolve().is_relative_to(ROOT),
            'invalid project directory')
    def checked_file(filename):
        path = folder/filename
        require(path.resolve()==path and path.is_file() and path.stat().st_nlink==1,
                'missing or redirected project file')
        return path
    def unique(pairs):
        require(len(dict(pairs))==len(pairs), 'duplicate project field')
        return dict(pairs)
    cfg=json.loads(checked_file('project.json').read_text(encoding='utf-8-sig'),
                   object_pairs_hook=unique)
    require(isinstance(cfg, dict) and set(cfg)=={'project','baseline','sha256'}
            and cfg['project']==name, 'project identity or fields')
    require(re.fullmatch(r'baseline-[a-zA-Z0-9_-]+[.]md', cfg['baseline']),
            'invalid baseline filename')
    baseline=checked_file(cfg['baseline'])
    require(digest(baseline)==cfg['sha256'], 'project baseline changed')
    return dict(project=name, path=str(baseline), sha256=cfg['sha256'])


def resolve(name,online=False,*,stages=(),domains=(),project=None):
    lock=read('config/integrity.json')
    seen={}
    def verify(f):
        if f not in seen:
            seen[f]=digest(local(f))
            require(seen[f]==lock.get(f),'changed '+f)
    for f in ['manifest.yaml','scripts/resolve.py']:verify(f)
    m=read('manifest.yaml')
    require(m['framework']['version'].startswith('1.') and yaml.__version__.startswith('6.') and sys.version_info>=(3,10),'runtime/version')
    skills=m['skills']
    master = name == 'eda-master'
    require(master or not (stages or domains), 'project options require eda-master')
    selected = project_selection(m, stages, domains) if master else []
    done={};active=set();rules={}
    def visit(k):
        require(k not in active,'cycle '+k)
        if k in done:return
        active.add(k)
        a=skills[k]
        require(a['entry']==f'skills/{k}/SKILL.md','invalid entry')
        for f in m['common']+[a['entry']]+a['files']:
            verify(f)
            if f.startswith('rules/'):
                for r in read(f):
                    if r['id'] not in a['rules']:continue
                    require(k in r['skills'] and r['standard'] in a['files'] and r['version'].startswith('1.'),'rule scope/version')
                    require(rules.setdefault(r['id'],r)==r,'rule conflict')
        require(set(a['rules'])<=rules.keys(),'missing rule')
        require(a['version'] in local(a['entry']).read_text(encoding='utf8').splitlines()[4],'version '+k)
        if online:
            require(a['conditions'].get('online')==['official_bridge'],'offline only')
            b=m['official_bridge'];base=b['path']+'/'
            for f in ['SKILL.md','package.json','scripts/bridge-server.mjs','node_modules/ws/package.json']:verify(base+f)
            require(read(base+'package.json')['version']==b['version'],'bridge version')
        children = selected if k == 'eda-master' else a['children']
        for child in children:visit(child)
        active.remove(k)
        done[k]=[a['version'],a['permission']]
    visit(name)
    result = dict(change_domains=skills[name].get('change_domains',[]),root=str(ROOT),framework=m['framework']['version'],order=done,mode=skills[name]['mode'],rules=list(rules),files=seen,bridge=m['official_bridge']['version'] if online else None)
    if master:
        result['selection'] = dict(stages=list(stages), domains=list(domains), children=selected)
        result['change_domains'] = []
    if project is not None:
        require(result['mode']=='Design', 'project data only for design')
        result['project_input']=project_input(project)
    return result


def reverse(f):
    m=read('manifest.yaml');s=m['skills']
    hit={k for k,a in s.items() if f in [*m['common'],*a['files'],a['entry'],'manifest.yaml','scripts/resolve.py'] or (f.startswith('bridge/') and a['conditions'])}
    if any(s[k]['mode']=='Design' for k in hit):
        hit.add('eda-master')
    while True:
        n=len(hit);hit.update(k for k,a in s.items() if hit.intersection(a['children']))
        if len(hit)==n:return sorted(hit)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('target');p.add_argument('--online',action='store_true');p.add_argument('--reverse',action='store_true')
    p.add_argument('--stage', action='append', default=[])
    p.add_argument('--domain', action='append', default=[])
    p.add_argument('--project', help='Exact name of an external project profile')
    args=p.parse_args()
    if args.reverse and (args.stage or args.domain or args.project is not None):
        p.error('project options cannot be used with --reverse')
    try:print(json.dumps(reverse(args.target) if args.reverse else resolve(args.target,args.online,stages=args.stage,domains=args.domain,project=args.project),ensure_ascii=False,indent=2))
    except Exception as e:sys.exit('BLOCKED '+str(e))
