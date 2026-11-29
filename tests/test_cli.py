import json, subprocess, tempfile,unittest,sys
from pathlib import Path
class TestCLI(unittest.TestCase):
    def test_cli_writes_report_and_reproduces_real_rf(self):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as x:
            proc=subprocess.run([sys.executable,'-m','weighting_audit.cli',str(root/'examples/kit_rf_original_3744.csv'),'--out',x],cwd=root,capture_output=True,text=True)
            self.assertEqual(proc.returncode,0,proc.stderr)
            self.assertIn('SIGN REVERSAL',proc.stdout)
            self.assertTrue((Path(x)/'per_cell.csv').exists())
            self.assertTrue((Path(x)/'record_counts.csv').exists())
            self.assertEqual(json.loads((Path(x)/'summary.json').read_text())['n_cells'],228)
    def test_cli_missing_input_gives_nonzero(self):
        root=Path(__file__).resolve().parents[1]
        # schema error, deterministic validation failure (not file-not-found traceback)
        with tempfile.TemporaryDirectory() as x:
            p=Path(x)/'bad.csv';p.write_text('cell,record_key,q_Ah\nA,1,2\n')
            proc=subprocess.run([sys.executable,'-m','weighting_audit.cli',str(p),'--out',x],cwd=root,capture_output=True,text=True)
            self.assertEqual(proc.returncode,2)
            self.assertIn('Missing required columns',proc.stderr)

class TestCLIStability(unittest.TestCase):
    def test_missing_file_has_readable_error(self):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as x:
            p=subprocess.run([sys.executable,'-m','weighting_audit.cli',str(Path(x)/'missing.csv'),
                              '--out',str(Path(x)/'results')],cwd=root,capture_output=True,text=True)
            self.assertEqual(p.returncode,2)
            self.assertIn('Audit failed:',p.stderr)
            self.assertNotIn('Traceback',p.stderr)
    def test_cli_version(self):
        root=Path(__file__).resolve().parents[1]
        p=subprocess.run([sys.executable,'-m','weighting_audit.cli','--version'],
                         cwd=root,capture_output=True,text=True)
        self.assertEqual(p.returncode,0)
        self.assertIn('0.1.2',p.stdout)
