"""Standard-library tests for explicit external data paths after repository transfer."""
import os
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

MODULE=Path(__file__).resolve().parents[1]/'src/cyber_audit/common.py'

class PathTests(unittest.TestCase):
    def test_explicit_paths_override_legacy_layout(self):
        values={k:str(Path('external')/name) for k,name in [
            ('CYBER_AUDIT_DATA_DIR','dataset'),('CYBER_AUDIT_CACHE_DIR','processed'),
            ('CYBER_AUDIT_ARTIFACTS_DIR','artifacts')]}
        with patch.dict(os.environ,values):
            result=runpy.run_path(str(MODULE))
        for variable,constant in [('CYBER_AUDIT_DATA_DIR','DATA'),('CYBER_AUDIT_CACHE_DIR','CACHE'),('CYBER_AUDIT_ARTIFACTS_DIR','ARTIFACTS')]:
            self.assertEqual(result[constant],Path(values[variable]))
        self.assertEqual(result['REPORTS'],MODULE.parents[2]/'reports')

    def test_empty_overrides_preserve_default_paths(self):
        with patch.dict(os.environ,{key:'' for key in ['CYBER_AUDIT_DATA_DIR','CYBER_AUDIT_CACHE_DIR','CYBER_AUDIT_ARTIFACTS_DIR']}):
            result=runpy.run_path(str(MODULE))
        self.assertEqual(result['CACHE'],MODULE.parents[2]/'data/processed')
        self.assertEqual(result['ARTIFACTS'],MODULE.parents[2]/'artifacts')

if __name__=='__main__': unittest.main()
