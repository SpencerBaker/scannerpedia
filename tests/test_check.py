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
TS3355 = 'scanners/canon/pixma-ts3355.md'
EPSON_SCAN = 'software/epson/epson-scan.md'
ICA = 'software/epson/ica-scanner-driver.md'
AIRSCAN = 'software/apple/airscan.md'
ICA_ENTRY = '    - name: ICA Scanner Driver\n      page: software/epson/ica-scanner-driver.md\n'


class CheckTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        for name in ('schema.json', 'software.schema.json', 'README.md', 'scanners.json', 'TEMPLATE.md', 'TEMPLATE_SOFTWARE.md'):
            shutil.copy2(REPO / name, self.root / name)
        shutil.copytree(REPO / 'scanners', self.root / 'scanners')
        shutil.copytree(REPO / 'software', self.root / 'software')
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

    def add_software(self, rel, header, title, headings=check.SOFTWARE_HEADINGS):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        body = '\n\n'.join([f'# {title}', *(f'{h}\n\nx' for h in headings), check.TABLE_START, check.TABLE_END])
        path.write_text('---\n' + header.strip() + '\n---\n\n' + body + '\n', encoding='utf-8')

    def add_acme_scanner(self, needs):
        """A scanner whose Mac block has this needs entry."""
        self.add_scanner('scanners/acme/film-one.md', 'maker: Acme\nmodel: Film One\nusb_ids: []\nkind: film scanner\n'
                         f"sources: [x]\nmac:\n  route: maker's driver\n  needs:\n    - {needs}")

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
        for schema, template in (('schema.json', 'TEMPLATE.md'), ('software.schema.json', 'TEMPLATE_SOFTWARE.md')):
            with self.subTest(template):
                validator = Draft202012Validator(json.loads((REPO / schema).read_text(encoding='utf-8')))
                head, _ = check.split_file((REPO / template).read_text(encoding='utf-8'))
                errors = [check._plain(e) for e in validator.iter_errors(yaml.load(head, Loader=check._Loader))]
                self.assertEqual(errors, [])

    def test_the_schema_is_a_valid_draft_2020_12_schema(self):
        for schema in ('schema.json', 'software.schema.json'):
            with self.subTest(schema):
                Draft202012Validator.check_schema(json.loads((REPO / schema).read_text(encoding='utf-8')))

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

    # Pointers from scanner pages to software pages

    def test_a_needs_entry_without_a_page_is_refused(self):
        self.edit(V600, ICA_ENTRY, '    - name: ICA Scanner Driver\n')
        self.assert_refused(V600, 'mac > needs > 0', 'required field "page" is missing')

    def test_a_page_that_does_not_exist_is_refused(self):
        self.edit(V600, 'page: software/epson/ica-scanner-driver.md', 'page: software/epson/no-such-driver.md')
        self.assert_refused(V600, 'mac > needs > 0 > page', 'software/epson/no-such-driver.md does not exist')

    def test_a_page_outside_the_software_folder_is_refused(self):
        self.edit(V600, 'page: software/epson/ica-scanner-driver.md', 'page: ../software/epson/ica-scanner-driver.md')
        self.assert_refused(V600, 'mac > needs > 0 > page', 'must be the path of a page under software/')

    def test_a_name_that_differs_from_the_software_page_is_refused(self):
        self.edit(V600, ICA_ENTRY, ICA_ENTRY.replace('ICA Scanner Driver', 'ICA scanner driver'))
        self.assert_refused(V600, 'mac > needs > 0 > name', '"ICA Scanner Driver"', 'Write it exactly')

    def test_software_without_a_block_for_the_system_is_refused(self):
        self.edit(V600, ICA_ENTRY, '    - name: Epson Scan\n      page: software/epson/epson-scan.md\n')
        self.assert_refused(V600, 'mac > needs > 0 > page', f'{EPSON_SCAN} has no "mac" block', 'a Mac')

    def test_a_built_in_page_under_needs_is_refused(self):
        self.edit(V600, ICA_ENTRY, f'    - name: AirScan\n      page: {AIRSCAN}\n')
        self.assert_refused(V600, 'mac > needs > 0 > page', 'is built into the system', 'Put it under "built_in"')

    def test_a_built_in_entry_for_software_to_install_is_refused(self):
        self.edit(TS3355, f'    - name: AirScan\n      page: {AIRSCAN}\n', ICA_ENTRY)
        self.assert_refused(TS3355, 'mac > built_in > 0 > page', 'is not marked "built_in: yes"')

    def test_built_in_on_another_route_is_refused(self):
        self.edit(TS3355, 'route: built into the system', "route: maker's driver")
        self.assert_refused(TS3355, 'mac > built_in', 'only when "route" is "built into the system"')

    def test_built_in_without_a_route_is_refused(self):
        self.edit(TS3355, '  route: built into the system\n', '')
        self.assert_refused(TS3355, 'mac > built_in', 'only when "route" is "built into the system"')

    # Software pages

    def test_a_software_page_in_the_wrong_folder_is_refused(self):
        (self.root / 'software/acme').mkdir()
        (self.root / ICA).rename(self.root / 'software/acme/ica-scanner-driver.md')
        self.assert_refused('software/acme/ica-scanner-driver.md', f'belong in {ICA}')

    def test_a_software_page_with_the_wrong_file_name_is_refused(self):
        (self.root / ICA).rename(self.root / 'software/epson/ica.md')
        self.assert_refused('software/epson/ica.md', f'belong in {ICA}')

    def test_a_software_page_with_wrong_headings_is_refused(self):
        self.edit(ICA, '## What it is', '## About')
        self.assert_refused(ICA, 'missing "## What it is"', 'not allowed "## About"')

    def test_a_software_page_with_the_wrong_title_is_refused(self):
        self.edit(ICA, '# Epson ICA Scanner Driver\n', '# ICA Scanner Driver\n')
        self.assert_refused(ICA, 'one title, "# Epson ICA Scanner Driver"')

    def test_a_software_page_for_no_system_is_refused(self):
        self.edit(ICA, 'mac:\n  interface: Image Capture\n', '')
        self.assert_refused(ICA, 'needs a "mac" block, a "windows" block or both')

    def test_built_in_no_on_a_software_page_is_refused(self):
        self.edit(ICA, 'name: ICA Scanner Driver\n', 'name: ICA Scanner Driver\nbuilt_in: no\n')
        self.assert_refused(ICA, 'field "built_in": must be yes')

    def test_a_software_page_without_its_list_markers_is_refused(self):
        self.edit(ICA, check.TABLE_END, '')
        self.assert_refused(ICA, f'needs one {check.TABLE_START} line')

    def test_a_software_page_nobody_points_to_is_refused(self):
        self.add_software('software/acme/lonely.md', 'maker: Acme\nname: Lonely\nmac: {}\nsources: [x]', 'Acme Lonely')
        self.assert_refused('software/acme/lonely.md', 'no scanner page points to this page')

    def test_two_software_pages_with_one_maker_and_name_are_refused(self):
        # The path rule keeps two files apart on disk; this catches the same maker and name in any case.
        used = {'mac': [{}]}
        errors = check.check_software({'a.md': {'maker': 'Epson', 'name': 'X'}, 'b.md': {'maker': 'EPSON', 'name': 'x'}},
                                      {'a.md': used, 'b.md': used})
        self.assertEqual(len(errors), 1, errors)
        self.assertIn('already in a.md', errors[0])

    def test_an_out_of_date_list_fails_the_check_and_a_plain_run_rewrites_it(self):
        good = (self.root / ICA).read_bytes()
        self.edit(ICA, '- [Epson Perfection V600 Photo](../../scanners/epson/perfection-v600-photo.md)\n', '')
        stale = (self.root / ICA).read_bytes()
        self.assert_refused(f'{ICA} is out of date')
        self.assertEqual((self.root / ICA).read_bytes(), stale)
        code, output = self.run_check()
        self.assertEqual(code, 0, output)
        self.assertIn(f'Wrote {ICA}.', output)
        self.assertEqual((self.root / ICA).read_bytes(), good)
        self.assertEqual(self.run_check('--check')[0], 0)

    def test_a_new_scanner_joins_the_list_and_the_software_table(self):
        self.add_software('software/acme/acme-scan.md', 'maker: Acme\nname: Acme Scan\nmac: {interface: TWAIN}\n'
                          'windows: {}\nsources: [x]', 'Acme Scan')
        self.add_acme_scanner('{name: Acme Scan, page: software/acme/acme-scan.md}')
        code, output = self.run_check()
        self.assertEqual(code, 0, output)
        self.assertIn('On a Mac:\n\n- [Acme Film One](../../scanners/acme/film-one.md)\n\n<!-- scanners:end -->',
                      (self.root / 'software/acme/acme-scan.md').read_text(encoding='utf-8'))
        self.assertIn('| Acme | [Acme Scan](software/acme/acme-scan.md) | TWAIN | yes | no | 1 |',
                      (self.root / 'README.md').read_text(encoding='utf-8'))

    def test_scanners_json_lists_the_software_sorted_by_file(self):
        self.run_check()
        data = json.loads((self.root / 'scanners.json').read_text(encoding='utf-8'))
        self.assertEqual(data['format'], 1)
        files = [s['file'] for s in data['software']]
        self.assertEqual(files, sorted(p.relative_to(self.root).as_posix() for p in (self.root / 'software').rglob('*.md')))
        epson_scan = data['software'][files.index(EPSON_SCAN)]
        self.assertEqual((epson_scan['maker'], epson_scan['name']), ('Epson', 'Epson Scan'))
        for scanner in data['scanners']:
            for key in ('mac', 'windows'):
                for field in ('needs', 'built_in'):
                    for entry in scanner.get(key, {}).get(field, []):
                        self.assertIn(entry['page'], files)

    def test_the_table_says_which_systems_the_software_is_made_for(self):
        self.edit(V600, '      page: software/epson/epson-scan.md\n',
                  '      page: software/epson/epson-scan.md\n      made_for: older Windows\n')
        code, output = self.run_check()
        self.assertEqual(code, 0, output)
        readme = (self.root / 'README.md').read_text(encoding='utf-8')
        row = next(line for line in readme.splitlines() if '[Perfection V600 Photo]' in line)
        self.assertEqual(row.split('|')[4].strip(), "maker's driver (TWAIN), Epson Scan (made for older Windows)")

    def test_check_mode_fails_when_the_software_table_is_stale(self):
        self.edit('README.md', '| TWAIN | no | 28 |', '| TWAIN | no | 27 |')
        self.assert_refused('README.md is out of date')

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
