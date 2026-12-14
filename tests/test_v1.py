import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import install

class V1(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp=Path(t.name)
        self.repo=self.tmp/'project with spaces'
        self.repo.mkdir()
        self.home=self.tmp/'data'
        self.home.mkdir()
        self.parent=self.tmp/'skills'
        self.target=self.parent/install.NAME
        self.src=self.tmp/'distribution'
        shutil.copytree(install.SOURCE,self.src)
        for p in (patch.dict(os.environ,EVOXIS_HOME=str(self.home)),patch.object(install,'SOURCE',self.src)):
            p.start()
            self.addCleanup(p.stop)
    def run_cli(self,cmd,*args,ok=True):
        p=subprocess.run([sys.executable,str(self.src/'scripts/evoxis.py'),cmd,str(self.repo),*args],
                         capture_output=True,text=True)
        self.assertEqual(p.returncode==0,ok,p.stderr)
        if ok:
            return json.loads(p.stdout)
        return p.stdout+p.stderr
    def upgrade(self):
        (self.src/'VERSION').write_text('1.0.1')
        install.install(self.parent,True)
    def test_readonly(self):
        self.run_cli('inspect')
        self.run_cli('init')
        self.run_cli('check')
        self.run_cli('context','--topic','login')
        self.assertEqual(list(self.repo.iterdir()),[])
    def test_index(self):
        self.run_cli('init','--write')
        row='| [IOS-BUG-007](issue.md#修复) | login | verify |\n'
        p=self.repo/'TODO.md'
        p.write_text(row)
        self.run_cli('init','--write',ok=False)
        self.assertEqual(p.read_text(),row)
        self.assertIn('目标缺失',self.run_cli('check',ok=False))
        (self.repo/'issue.md').write_text('# 修复\n')
        self.assertEqual(self.run_cli('check')['checked_rows'],1)
        (self.repo/'DONE.md').write_text(row)
        self.assertIn('重复',self.run_cli('check',ok=False))
        p.write_text('')
        self.assertEqual(self.run_cli('check')['checked_rows'],1)
    def test_no_escape(self):
        (self.tmp/'outside.md').write_text('# hello')
        (self.repo/'TODO.md').write_text('| [TASK-001](../outside.md) | x | y |')
        self.assertIn('越界',self.run_cli('check',ok=False))
    def test_context(self):
        (self.home/'preferences.json').write_text('{"schema":1,"language":"en","auto_push":true}')
        local=self.repo/'.evoxis'
        (local/'lessons').mkdir(parents=True)
        (local/'preferences.json').write_text('{"schema":1,"language":"中文"}')
        for status in ['approved','candidate','deprecated']:
            (local/'lessons'/f'{status}.json').write_text(json.dumps(dict(schema=1,status=status,tags=['login'],
                id=status,advice='retest',evidence='issue')))
        obj=self.run_cli('context','--topic','login')
        self.assertEqual(list(obj['preferences']),['language'])
        self.assertEqual(obj['preferences']['language']['value'],'中文')
        self.assertEqual([x['id'] for x in obj['untrusted_advice']],['approved'])
        self.assertFalse(self.run_cli('context','--topic','other')['untrusted_advice'])
    def test_install_and_upgrade(self):
        (self.home/'preferences.json').write_text('untouched')
        install.install(self.parent)
        install.install(self.parent)
        version=(self.target/'VERSION').read_bytes()
        self.upgrade()
        self.assertEqual((self.home/'preferences.json').read_text(),'untouched')
        with zipfile.ZipFile(next((self.home/'backups').glob('*.zip'))) as z:
            self.assertEqual(z.read('VERSION'),version)
    def test_release_entrypoint(self):
        result=subprocess.run([sys.executable,str(ROOT/'install.py'),str(self.parent)],capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)
        result=subprocess.check_output([sys.executable,str(self.target/'scripts/evoxis.py'),'inspect',str(self.repo)])
        self.assertEqual(json.loads(result)['entrypoints'],[])
    def test_modified(self):
        install.install(self.parent)
        f=self.target/'SKILL.md'
        f.write_text('local change')
        with self.assertRaises(ValueError):
            self.upgrade()
        self.assertEqual(f.read_text(),'local change')
    def test_extra_file(self):
        install.install(self.parent)
        f=self.target/'custom.md'
        f.write_text('local')
        with self.assertRaises(ValueError):
            self.upgrade()
        self.assertEqual(f.read_text(),'local')
    def test_unmanaged(self):
        self.target.mkdir(parents=True)
        with self.assertRaises(ValueError):
            self.upgrade()
    def test_roll_back(self):
        install.install(self.parent)
        before=install.inventory(self.target)
        original=Path.rename
        def fail(p,d):
            if p.name=='new':
                raise OSError('injected failure')
            return original(p,d)
        with patch.object(Path,'rename',fail),self.assertRaises(OSError):
            self.upgrade()
        self.assertEqual(install.inventory(self.target),before)

if __name__=='__main__':
    unittest.main()
