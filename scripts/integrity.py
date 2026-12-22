"""Only during authorized framework maintenance, never during Design."""
from resolve import *
def inventory():
    m=read('manifest.yaml')
    fs={'manifest.yaml','scripts/resolve.py','scripts/integrity.py','scripts/backup.py','README.md','CHANGELOG.md',*m['common']}
    fs.update({'.gitignore','.gitattributes','AI-easyeda_建设需求规范_V1.4.md','optimization-map.yaml'})
    for a in m['skills'].values():fs.update([a['entry'],*a['files']])
    for folder in ['tests','scripts','docs','validators','optimization','experience','skills','templates','config','rules','standards','knowledge',m['official_bridge']['path']]:
        for p in (ROOT/folder).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.name!='integrity.json':fs.add(p.relative_to(ROOT).as_posix())
    return {f:digest(local(f)) for f in sorted(fs)}
if __name__=='__main__':
    p=ROOT/'config/integrity.json'
    now=inventory()
    if sys.argv[1:]==['--approved-refresh']:
        p.write_text(json.dumps(now,indent=2,ensure_ascii=False),encoding='utf8')
    else:
        prev=read('config/integrity.json')
        diff=[k for k in set(prev)|set(now) if prev.get(k)!=now.get(k)]
        require(not diff,str(diff[:20]))
    print('files',len(now))
