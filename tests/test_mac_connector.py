"""Tests for the Mac connector that need no scanner: which file it deletes after a scan, and which it must not
(drivers/connectors/mac/copies_test.m), that it outlives the program that reads its answers, and which listed
scanner it takes for a name its driver changed. On a Mac with the Xcode command line tools; skipped elsewhere."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MAC = Path(__file__).resolve().parents[1] / 'drivers' / 'connectors' / 'mac'


@unittest.skipUnless(sys.platform == 'darwin' and shutil.which('xcrun'), 'needs a Mac with the Xcode command line tools')
class MacConnectorTest(unittest.TestCase):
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

    def test_a_reader_that_is_gone_does_not_end_the_connector(self):
        # Ended by SIGPIPE it could not cancel the scan or delete its copy. This request is refused before any
        # scanner is looked for, so all the connector does is write one line and return 1.
        with tempfile.TemporaryDirectory() as tmp:
            program = Path(tmp) / 'ica_bridge'
            built = subprocess.run(['xcrun', 'clang', '-fobjc-arc', '-O1', '-Wall', '-Werror', '-mmacosx-version-min=11.0',
                                    '-framework', 'Foundation', '-framework', 'ImageCaptureCore',
                                    str(MAC / 'ica_bridge.m'), '-o', str(program)], capture_output=True, text=True)
            self.assertEqual(built.returncode, 0, built.stderr)
            reader, writer = os.pipe()
            os.close(reader)
            try:
                ran = subprocess.run([str(program)], input=b'{"command": "no such command"}\n', stdout=writer, timeout=60)
            finally:
                os.close(writer)
            self.assertEqual(ran.returncode, 1)          # -13 when SIGPIPE ended it

    def test_a_renamed_scanner_is_found_only_when_exactly_one_name_fits(self):
        cases = [
            ('GT-X970', ['EPSON GT-X970'], 0),
            ('EPSON GT-X970', ['GT-X970'], 0),
            ('Perfection V600', ['HP LaserJet 400', 'EPSON Perfection V600'], 1),
            ('EPSON GT-X970', ['EPSON Perfection V600'], -1),
            ('EPSON GT-X970', ['EPSON GT-X9700'], -1),
            ('EPSON Perfection V600', ['EPSON Perfection V600 Photo'], -1),
            ('EPSON Scanner', ['Scanner'], -1),
            ('GT-X970', ['EPSON GT-X970', 'Office GT-X970'], -1),
            ('GT-X970', [], -1),
            ('01234567-89AB-CDEF-0123-456789ABCDEF', ['EPSON GT-X970'], -1),
            (None, ['EPSON GT-X970'], -1),
            ('GT-X970', [970], -1),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            program = Path(tmp) / 'ica_bridge'
            built = subprocess.run(['xcrun', 'clang', '-fobjc-arc', '-O1', '-Wall', '-Werror', '-mmacosx-version-min=11.0',
                                    '-framework', 'Foundation', '-framework', 'ImageCaptureCore',
                                    str(MAC / 'ica_bridge.m'), '-o', str(program)], capture_output=True, text=True)
            self.assertEqual(built.returncode, 0, built.stderr)
            for wanted, names, index in cases:
                with self.subTest(wanted=wanted, names=names):
                    request = json.dumps({'command': 'name_test', 'wanted': wanted, 'names': names}) + '\n'
                    ran = subprocess.run([str(program)], input=request, capture_output=True, text=True, timeout=60)
                    self.assertEqual(ran.returncode, 0, ran.stderr)
                    self.assertEqual(json.loads(ran.stdout), {'event': 'result', 'data': index})


if __name__ == '__main__':
    unittest.main()
