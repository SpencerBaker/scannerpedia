"""Tests for the Mac connector that need no scanner: which file it deletes after a scan, and which it must not
(drivers/connectors/mac/copies_test.m). On a Mac with the Xcode command line tools; skipped elsewhere."""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MAC = Path(__file__).resolve().parents[1] / 'drivers' / 'connectors' / 'mac'


@unittest.skipUnless(sys.platform == 'darwin' and shutil.which('xcrun'), 'needs a Mac with the Xcode command line tools')
class CopiesTest(unittest.TestCase):
    def test_only_a_proven_copy_of_the_scan_is_deleted(self):
        with tempfile.TemporaryDirectory() as tmp:
            program = Path(tmp) / 'copies_test'
            built = subprocess.run(['xcrun', 'clang', '-fobjc-arc', '-O1', '-Wall', '-Werror', '-mmacosx-version-min=11.0',
                                    '-framework', 'Foundation', '-framework', 'ImageCaptureCore',
                                    str(MAC / 'copies_test.m'), '-o', str(program)], capture_output=True, text=True)
            self.assertEqual(built.returncode, 0, built.stderr)
            ran = subprocess.run([str(program)], capture_output=True, text=True, timeout=120)
            self.assertEqual(ran.returncode, 0, ran.stdout)
            self.assertIn('0 failed', ran.stdout)


if __name__ == '__main__':
    unittest.main()
