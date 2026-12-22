import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import resolve


class ProjectInput(unittest.TestCase):
    def test_isolation(self):
        with patch.object(resolve, 'project_input', side_effect=AssertionError):
            self.assertNotIn('project_input', resolve.resolve('eda-master', stages=['routing']))
        with self.assertRaises(ValueError):
            resolve.resolve('skill-maintenance', project='Demo')

    def test_exact_match(self):
        with tempfile.TemporaryDirectory() as t, patch.object(resolve,'ROOT',Path(t).resolve()/'app'):
            d=resolve.ROOT.parent/'AI-easyeda-Projects'/'Demo-A'
            d.mkdir(parents=True)
            f=d/'baseline-v1.md'
            f.write_bytes(b'example')
            cfg=dict(project='Demo A', baseline=f.name, sha256=resolve.digest(f))
            (d/'project.json').write_text(json.dumps(cfg),encoding='utf8')
            self.assertEqual(resolve.project_input('Demo A')['path'],str(f))
            for invalid in ('Demo-A','../Demo A','', 'Unknown'):
                with self.assertRaises(ValueError):
                    resolve.project_input(invalid)
            f.write_bytes(b'changed')
            with self.assertRaises(ValueError):
                resolve.project_input('Demo A')
            cfg.update(baseline='../baseline-v1.md')
            (d/'project.json').write_text(json.dumps(cfg),encoding='utf8')
            with self.assertRaises(ValueError):
                resolve.project_input('Demo A')
