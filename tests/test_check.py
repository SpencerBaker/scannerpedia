"""Tests for tools/check.py. Every test works on a temporary copy of the repository, never the real files."""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))
import check  # noqa: E402

V600 = 'scanners/epson/perfection-v600-photo.md'


class CheckTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        for name in ('schema.json', 'README.md', 'scanners.json', 'TEMPLATE.md'):
            shutil.copy2(REPO / name, self.root / name)
        shutil.copytree(REPO / 'scanners', self.root / 'scanners')
        # The connector files the pages name (a page's connector path must exist).
        bridge = self.root / 'drivers/connectors/mac/ica_bridge.m'
        bridge.parent.mkdir(parents=True)
        shutil.copy2(REPO / 'drivers/connectors/mac/ica_bridge.m', bridge)

    def tearDown(self):
        self._tmp.cleanup()

    def run_check(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check.main(list(argv), root=self.root)
        return code, out.getvalue() + err.getvalue()

    def edit(self, rel, old, new):
        path = self.root / rel
        text = path.read_text(encoding='utf-8')
        self.assertIn(old, text, f'test setup: {old!r} not in {rel}')
        path.write_text(text.replace(old, new, 1), encoding='utf-8')

    def add_scanner(self, rel, header, body=None):
        body = body if body is not None else '## On a Mac\n\nx\n\n## On Windows\n\nx\n\n## Known problems\n\nx\n'
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('---\n' + header.strip() + '\n---\n\n' + body, encoding='utf-8')

    def assert_refused(self, *phrases):
        code, output = self.run_check('--check')
        self.assertEqual(code, 1, output)
        for phrase in phrases:
            self.assertIn(phrase, output)
        return output

    # The real tree

    def test_the_real_tree_passes(self):
        code, output = self.run_check('--check')
        self.assertEqual(code, 0, output)

    def test_the_template_is_a_valid_header(self):
        validator = Draft202012Validator(json.loads((REPO / 'schema.json').read_text(encoding='utf-8')))
        head, _ = check.split_file((REPO / 'TEMPLATE.md').read_text(encoding='utf-8'))
        errors = [check._plain(e) for e in validator.iter_errors(yaml.load(head, Loader=check._Loader))]
        self.assertEqual(errors, [])

    def test_the_schema_is_a_valid_draft_2020_12_schema(self):
        Draft202012Validator.check_schema(json.loads((REPO / 'schema.json').read_text(encoding='utf-8')))

    # Refusals

    def test_a_malformed_header_is_refused(self):
        self.edit(V600, 'maker: Epson\n', 'maker: [Epson\n')
        self.assert_refused(V600, 'not valid YAML')

    def test_a_missing_closing_line_is_refused(self):
        path = self.root / V600
        lines = path.read_text(encoding='utf-8').split('\n')
        second = [i for i, line in enumerate(lines) if line == '---'][1]
        path.write_text('\n'.join(lines[:second] + lines[second + 1:]), encoding='utf-8')
        self.assert_refused(V600, 'no closing line')

    def test_an_out_of_range_value_is_refused(self):
        self.edit(V600, 'optical_dpi: 6400', 'optical_dpi: 99999')
        self.assert_refused(V600, 'optical_dpi', 'more than the largest allowed, 12800')

    def test_an_out_of_range_value_inside_a_system_is_refused(self):
        self.edit(V600, 'timeouts: {cancel_seconds: 180}', 'timeouts: {cancel_seconds: 0}')
        self.assert_refused(V600, 'windows > timeouts > cancel_seconds', 'less than the smallest allowed')

    def test_an_unknown_field_is_refused(self):
        self.edit(V600, 'optical_dpi: 6400', 'optical_dpi: 6400\noptcal_dpi: 6400')
        self.assert_refused(V600, '"optcal_dpi" is not a field this file can have')

    def test_an_unknown_field_inside_a_tested_line_is_refused(self):
        self.edit(V600, 'source: the maintainers\' own scanner', 'source: the maintainers\' own scanner\n      tester: X')
        self.assert_refused(V600, 'mac > tested > 0', '"tester" is not a field')

    def test_app_tuning_fields_are_not_scanner_facts(self):
        self.edit(V600, '    check_first: no\n  tested', '    check_first: no\n    resolutions: [800]\n  tested')
        self.assert_refused(V600, 'mac > infrared', '"resolutions" is not a field')
        self.edit(V600, '    resolutions: [800]\n', '')
        self.edit(V600, '  our_driver: no\n  max_dpi: 6400\n  infrared:', '  our_driver: no\n  max_dpi: 6400\n'
                  '  colour_matrix: [1, 0, 0, 0, 1, 0, 0, 0, 1]\n  infrared:')
        self.assert_refused(V600, '"colour_matrix" is not a field')

    def test_a_missing_required_field_is_refused(self):
        self.edit(V600, 'kind: flatbed with a film unit\n', '')
        self.assert_refused(V600, 'required field "kind" is missing')

    def test_a_missing_heading_is_refused(self):
        self.edit(V600, '## Known problems', '## Problems')
        self.assert_refused(V600, 'missing "## Known problems"', 'not allowed "## Problems"')

    def test_headings_out_of_order_are_refused(self):
        path = self.root / V600
        text = path.read_text(encoding='utf-8')
        mac, win, known = (text.index(h) for h in ('## On a Mac', '## On Windows', '## Known problems'))
        path.write_text(text[:mac] + text[win:known] + text[mac:win] + text[known:], encoding='utf-8')
        self.assert_refused(V600, 'out of order')

    def test_a_link_that_is_not_https_is_refused(self):
        self.edit(V600, 'link: https://epson.com/Support', 'link: http://epson.com/Support')
        self.assert_refused(V600, 'mac > needs > 0 > link', 'must be a link that starts with https://')

    def test_a_missing_referenced_path_is_refused(self):
        self.edit(V600, 'connector: drivers/connectors/mac/ica_bridge.m', 'connector: drivers/connectors/mac/missing_bridge.m')
        self.assert_refused(V600, 'mac > connector', 'drivers/connectors/mac/missing_bridge.m does not exist')

    def test_a_referenced_path_that_exists_passes(self):
        bridge = self.root / 'drivers/connectors/mac/present_bridge.m'
        bridge.write_text('// placeholder\n', encoding='utf-8')
        self.edit(V600, 'connector: drivers/connectors/mac/ica_bridge.m', 'connector: drivers/connectors/mac/present_bridge.m')
        code, output = self.run_check()
        self.assertEqual(code, 0, output)
        self.assertIn('"connector": "drivers/connectors/mac/present_bridge.m"',
                      (self.root / 'scanners.json').read_text(encoding='utf-8'))

    def test_a_missing_driver_family_folder_is_refused(self):
        self.edit(V600, '  our_driver: no\n  max_dpi: 6400\n  timeouts', '  our_driver: epson-direct\n  max_dpi: 6400\n  timeouts')
        self.assert_refused(V600, 'windows > our_driver', 'no folder drivers/epson-direct/')

    def test_an_unquoted_version_is_refused_with_a_hint(self):
        self.edit(V600, 'confirmed_driver_versions: ["3.9"]', 'confirmed_driver_versions: [3.9]')
        self.assert_refused(V600, 'should be text', 'Put it in quotes')

    def test_a_bad_date_is_refused(self):
        self.edit(V600, 'date: 2026-11-25', 'date: 2026-13-25')
        self.assert_refused(V600, 'mac > tested > 0 > date')

    def test_a_month_only_date_passes_unquoted_and_stays_text(self):
        self.edit(V600, 'date: 2026-11-25', 'date: 2026-12')
        code, output = self.run_check()
        self.assertEqual(code, 0, output)
        self.assertIn('"date": "2026-12"', (self.root / 'scanners.json').read_text(encoding='utf-8'))

    def test_a_full_day_still_passes(self):
        self.edit(V600, 'date: 2026-11-25', 'date: 2026-12-31')
        code, output = self.run_check()
        self.assertEqual(code, 0, output)

    def test_a_bad_month_is_refused(self):
        original = (self.root / V600).read_text(encoding='utf-8')
        for bad in ('2026-13', '2026-1'):
            with self.subTest(bad):
                (self.root / V600).write_text(original, encoding='utf-8')
                self.edit(V600, 'date: 2026-11-25', f'date: {bad}')
                self.assert_refused(V600, 'mac > tested > 0 > date', f"'{bad}' must be a day")

    def test_a_file_in_the_wrong_place_is_refused(self):
        (self.root / V600).rename(self.root / 'scanners/epson/v600.md')
        self.assert_refused('scanners/epson/v600.md', 'belong in scanners/epson/perfection-v600-photo.md')

    def test_two_files_for_one_maker_and_model_are_refused(self):
        # The path rule keeps two files apart on disk; this catches the same maker and model in any case.
        errors = check.check_all({'a.md': {'maker': 'Epson', 'model': 'X'}, 'b.md': {'maker': 'EPSON', 'model': 'x'}})
        self.assertTrue(any('already in a.md' in e for e in errors), errors)

    def test_two_files_with_one_key_are_refused(self):
        self.add_scanner('scanners/acme/film-one.md', 'maker: Acme\nmodel: Film One\nkey: v600\nusb_ids: []\n'
                         'kind: film scanner\nsources: [x]')
        self.assert_refused('field "key": "v600" is already used')

    def test_a_shared_usb_id_without_a_group_is_refused(self):
        self.add_scanner('scanners/epson/perfection-v600-twin.md',
                         'maker: Epson\nmodel: Perfection V600 Twin\nusb_ids: ["04b8:013a"]\nkind: flatbed\nsources: [x]')
        self.assert_refused('share the USB id 04b8:013a', 'same "group"')

    def test_a_shared_usb_id_within_one_group_passes(self):
        self.edit(V600, 'kind: flatbed', 'group: {key: v600, name: Epson Perfection V600 / Twin}\nkind: flatbed')
        self.add_scanner('scanners/epson/perfection-v600-twin.md',
                         'maker: Epson\nmodel: Perfection V600 Twin\nusb_ids: ["04b8:013a"]\n'
                         'group: {key: v600, name: Epson Perfection V600 / Twin}\nkind: flatbed\nsources: [x]')
        self.assertEqual(self.run_check()[0], 0)
        code, output = self.run_check('--check')
        self.assertEqual(code, 0, output)

    def test_a_group_with_two_names_is_refused(self):
        self.edit(V600, 'kind: flatbed', 'group: {key: v600, name: One name}\nkind: flatbed')
        self.add_scanner('scanners/epson/perfection-v600-twin.md',
                         'maker: Epson\nmodel: Perfection V600 Twin\nusb_ids: ["04b8:013a"]\n'
                         'group: {key: v600, name: Another name}\nkind: flatbed\nsources: [x]')
        self.assert_refused('group > name', 'needs the same name')

    def test_an_invalid_file_writes_nothing(self):
        before = (self.root / 'scanners.json').read_bytes(), (self.root / 'README.md').read_bytes()
        self.edit(V600, 'optical_dpi: 6400', 'optical_dpi: 99999')
        code, _ = self.run_check()
        self.assertEqual(code, 1)
        self.assertEqual(((self.root / 'scanners.json').read_bytes(), (self.root / 'README.md').read_bytes()), before)

    # Output

    def test_output_is_identical_on_a_second_run(self):
        self.add_scanner('scanners/acme/film-one.md', 'maker: Acme\nmodel: Film One\nusb_ids: ["1234:abcd"]\n'
                         'kind: film scanner\nsources: [x]')
        self.assertEqual(self.run_check()[0], 0)
        first = (self.root / 'scanners.json').read_bytes(), (self.root / 'README.md').read_bytes()
        code, output = self.run_check()
        self.assertEqual(code, 0)
        self.assertNotIn('Wrote', output)
        self.assertEqual(((self.root / 'scanners.json').read_bytes(), (self.root / 'README.md').read_bytes()), first)

    def test_scanners_are_sorted_by_maker_and_model_with_a_format_version(self):
        self.add_scanner('scanners/acme/film-one.md', 'maker: Acme\nmodel: Film One\nusb_ids: []\n'
                         'kind: film scanner\nsources: [x]')
        self.run_check()
        data = json.loads((self.root / 'scanners.json').read_text(encoding='utf-8'))
        self.assertEqual(data['format'], check.FORMAT_VERSION)
        listed = [(s['maker'], s['model']) for s in data['scanners']]
        self.assertEqual(listed[0], ('Acme', 'Film One'))
        self.assertIn(('Epson', 'Perfection V600 Photo'), listed)
        self.assertEqual(listed, sorted(listed, key=lambda pair: (pair[0].casefold(), pair[1].casefold())))
        readme = (self.root / 'README.md').read_text(encoding='utf-8')
        self.assertIn('| Acme | [Film One](scanners/acme/film-one.md) | not known | not known | not known | '
                      'not known | no | Not yet tested |', readme)

    def cell_for(self, mac, windows):
        lines = lambda results: ''.join(
            f'    - {{result: {r}, what: x, through: x, system: x, date: 2026-12, source: contributor}}\n' for r in results)
        header = 'maker: Acme\nmodel: Film One\nusb_ids: []\nkind: film scanner\nsources: [x]\n'
        for key, results in (('mac', mac), ('windows', windows)):
            if results:
                header += f'{key}:\n  tested:\n{lines(results)}'
        self.add_scanner('scanners/acme/film-one.md', header)
        code, output = self.run_check()
        self.assertEqual(code, 0, output)
        readme = (self.root / 'README.md').read_text(encoding='utf-8')
        row = next(line for line in readme.splitlines() if line.startswith('| Acme |'))
        return row.split('|')[-2].strip()

    def test_a_page_with_only_fails_says_fails(self):
        self.assertEqual(self.cell_for(['fails'], ['fails']), 'fails, Mac and Windows')
        self.assertEqual(self.cell_for([], ['fails']), 'fails, Windows')

    def test_a_page_with_partly_and_no_works_says_partly(self):
        self.assertEqual(self.cell_for(['partly', 'fails'], ['fails']), 'partly, Mac')
        self.assertEqual(self.cell_for(['partly'], ['partly']), 'partly, Mac and Windows')

    def test_a_page_with_works_still_says_yes(self):
        self.assertEqual(self.cell_for(['fails'], ['works']), 'yes, Windows')
        self.assertEqual(self.cell_for(['partly'], ['works']), 'yes, Mac and Windows')

    def test_check_mode_fails_when_scanners_json_is_stale(self):
        self.edit('scanners.json', '"optical_dpi": 6400', '"optical_dpi": 4800')
        self.assert_refused('scanners.json is out of date')

    def test_check_mode_fails_when_the_readme_table_is_stale(self):
        self.edit('README.md', '| yes, Mac and Windows |', '| Not yet tested |')
        self.assert_refused('README.md is out of date')

    def test_check_mode_changes_nothing(self):
        self.edit('scanners.json', '"optical_dpi": 6400', '"optical_dpi": 4800')
        before = (self.root / 'scanners.json').read_bytes()
        self.run_check('--check')
        self.assertEqual((self.root / 'scanners.json').read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
