import unittest,tempfile,subprocess,shutil
import backup,resolve as engine
from resolve import *
class Integration(unittest.TestCase):
    def test_all(self):
        m=read('manifest.yaml')
        self.assertEqual(len(m['skills']),22)
        for k,a in m['skills'].items():
            self.assertIn(k,resolve(k)['order'])
            if a['conditions']:self.assertTrue(resolve(k,True)['bridge'])
        self.assertEqual(list(resolve('pcb-layout')['order']),['pcb-placement','pcb-routing','pcb-copper','pcb-review','pcb-layout'])
        self.assertIn('eda-master',reverse('standards/pcb/routing.md'))
        self.assertNotIn('schematic-layout',reverse('standards/pcb/routing.md'))
    def test_project_routes(self):
        base=resolve('eda-master')
        self.assertEqual(list(base['order']), ['eda-master'])
        self.assertFalse(base['change_domains'])
        review=resolve('eda-master',stages=['board-review'])
        self.assertEqual(list(review['order']), ['pcb-review','eda-master'])
        self.assertNotIn('skills/pcb-routing/SKILL.md',review['files'])
        design=resolve('eda-master',True,stages=['routing'],domains=['power','analog','power'])
        self.assertEqual(list(design['order']),['power-design','analog-design','pcb-routing','eda-master'])
        self.assertTrue(design['bridge'])
        self.assertIn('VIA',design['rules'])
        self.assertIn('PWR',design['rules'])
        self.assertFalse(design['change_domains'])
        self.assertIn('eda-master',reverse('skills/rf-design/SKILL.md'))

    def test_project_boundaries(self):
        with self.assertRaises(ValueError): resolve('eda-master',stages=['skill-maintenance'])
        with self.assertRaises(ValueError): resolve('pcb-review',domains=['power'])
        with self.assertRaises(ValueError): resolve('eda-master',domains=['unknown'])
        result=resolve('eda-master',stages=['full'],domains=['digital','rf','thermal','emc'])
        self.assertEqual(list(result['order'])[-5:],['pcb-routing','pcb-copper','pcb-review','pcb-layout','eda-master'])
        self.assertLess(list(result['order']).index('schematic-review'),list(result['order']).index('pcb-placement'))

    def test_cross_directory(self):
        with tempfile.TemporaryDirectory() as t:
            result=subprocess.check_output([sys.executable,str(ROOT/'scripts/resolve.py'),'pcb-routing'],cwd=t)
            self.assertNotIn(b'bridge/',result)
    def test_backup_restore(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/'AI-easyeda';root.mkdir()
            old=engine.ROOT
            try:
                engine.ROOT=backup.ROOT=root
                (root/'config').mkdir()
                shutil.copyfile(old/'config/runtime.yaml',root/'config/runtime.yaml')
                p=root/'README.md';p.write_text('v1')
                k=backup.backup(['README.md']);p.write_text('v2')
                self.assertEqual(backup.restore(k),['README.md'])
                self.assertEqual(p.read_text(),'v2')
                backup.restore(k,True)
                self.assertEqual(p.read_text(),'v1')
                (backup.directory()/k/'README.md').write_text('tamper')
                with self.assertRaises(ValueError):backup.restore(k,True)
            finally:engine.ROOT=backup.ROOT=old
    def test_zip(self):
        import zipfile
        m=read('manifest.yaml')['official_bridge']
        z=ROOT.parent/'AI-easyeda-Backups'/'bridge'/(m['version']+'.zip')
        if not z.is_file():
            pins=read('config/integrity.json')
            files={k:v for k,v in pins.items() if k.startswith(m['path']+'/')}
            self.assertIn(m['path']+'/scripts/bridge-server.mjs',files)
            self.assertEqual({k:digest(local(k)) for k in files},files)
            return
        self.assertEqual(digest(z),m['sha256'])
        with zipfile.ZipFile(z) as f:
            for p in f.namelist():
                if not p.endswith('/'):self.assertEqual(f.read(p),local(m['path']+'/'+p.split('/',1)[1]).read_bytes(),p)
