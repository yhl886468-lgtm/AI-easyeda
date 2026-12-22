"""Explicit paths only. Restore existing files after digest check and pre-restore copy."""
from resolve import *
import datetime,shutil,tempfile
from pathlib import PurePosixPath
def directory():
    base=(ROOT/read('config/runtime.yaml')['backup']).resolve()
    require(base==ROOT.parent/'AI-easyeda-Backups','invalid backup root')
    b=base/'framework'
    require(b.resolve()==b,'redirected backup')
    return b
def allowed(f):
    p=local(f)
    require(p==ROOT/f and not Path(f).is_absolute() and p.relative_to(ROOT).as_posix()==f,'canonical relative paths only')
    require(f.split('/')[0] in 'skills scripts config optimization tests validators knowledge standards templates rules experience docs AGENTS.md README.md CHANGELOG.md manifest.yaml optimization-map.yaml'.split(),'not maintainable')
    return p
def backup(files):
    files=list(dict.fromkeys(files))
    require(files,'empty selection')
    source={f:allowed(f) for f in files}
    d=directory()/datetime.datetime.now().strftime('OPT-%Y%m%d-%H%M%S-%f')
    d.mkdir(parents=True)
    hashes={}
    for f,p in source.items():
        q=d/f;q.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,q)
        hashes[f]=digest(q)
        require(hashes[f]==digest(p),'backup failed')
    (d/'backup-info.json').write_text(json.dumps(hashes,indent=2),encoding='utf8')
    return d.name
def restore(key,apply=False):
    d=directory()/key
    require(d.parent==directory() and key.startswith('OPT-') and d.resolve()==d,'bad snapshot')
    meta=d/'backup-info.json'
    require(meta.resolve()==meta,'bad metadata')
    hashes=json.loads(meta.read_text(encoding='utf8'))
    changes={}
    for f,h in hashes.items():
        p=allowed(f);q=d/f
        require(q.resolve()==q and digest(q)==h,'corrupt backup')
        if digest(p)!=h:changes[f]=digest(p)
    if apply and changes:
        print('safety copy',backup(changes))
        for f,h in changes.items():
            p=allowed(f)
            require(digest(p)==h,'concurrent change')
            with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as t:t.write((d/f).read_bytes())
            require(digest(Path(t.name))==hashes[f],'bad copy')
            os.replace(t.name,p)
            require(digest(p)==hashes[f],'bad restore')
    return list(changes)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('action',choices=['backup','restore']);p.add_argument('paths',nargs='+');p.add_argument('--approved',action='store_true')
    args=p.parse_args()
    if args.action=='backup':print(backup(args.paths))
    else:
        require(len(args.paths)==1,'one snapshot')
        print(restore(args.paths[0],args.approved))
