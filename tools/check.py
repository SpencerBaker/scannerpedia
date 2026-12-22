"""Check every scanner page and software page, then rebuild what is built from them: scanners.json, the two
tables in README.md and the list of scanners in each software page.

    python tools/check.py           check, then write scanners.json, the README tables and the lists
    python tools/check.py --check   check only: change nothing, fail if anything is wrong or out of date

Needs Python 3.11 or later, PyYAML and jsonschema (tools/requirements.txt).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

FORMAT_VERSION = 1
HEADINGS = ('## On a Mac', '## On Windows', '## Known problems')
SOFTWARE_HEADINGS = ('## What it is', '## Known problems', '## Scanners that use it')
# The scanner table in README.md, and the list of scanners in each software page.
TABLE_START = '<!-- scanners:start -->'
TABLE_END = '<!-- scanners:end -->'
# The software table in README.md.
SOFTWARE_START = '<!-- software:start -->'
SOFTWARE_END = '<!-- software:end -->'
SYSTEMS = (('mac', 'a Mac'), ('windows', 'Windows'))


class _Loader(yaml.SafeLoader):
    """YAML as written: a date stays text, so "2026-12-21" is checked as text."""


_Loader.yaml_implicit_resolvers = {
    first: [(tag, regexp) for tag, regexp in resolvers if tag != 'tag:yaml.org,2002:timestamp']
    for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def slug(text: str) -> str:
    """Lowercase, with every run of other characters turned into one hyphen."""
    return re.sub(r'[^a-z0-9]+', '-', str(text).lower()).strip('-')


def _where(path) -> str:
    parts = [str(p) for p in path]
    return ' > '.join(parts) if parts else 'the header'


def _plain(error) -> str:
    """A jsonschema error in plain words, naming the field."""
    field = _where(error.absolute_path)
    v, value, rule = error.validator, error.instance, error.validator_value
    if v == 'required':
        missing = [name for name in rule if isinstance(value, dict) and name not in value]
        return f'{field}: the required field "{missing[0] if missing else rule}" is missing.'
    if v == 'additionalProperties':
        known = error.schema.get('properties', {})
        extra = sorted(k for k in value if k not in known) if isinstance(value, dict) else []
        return (f'{field}: "{", ".join(extra)}" is not a field this file can have (check the spelling; '
                f'the fields allowed here are: {", ".join(known)}).')
    if v == 'type':
        hint = ' Put it in quotes.' if rule == 'string' else ''
        return f'field "{field}": {value!r} should be {_type_words(rule)}.{hint}'
    if v == 'maximum':
        return f'field "{field}": {value} is more than the largest allowed, {rule}.'
    if v == 'minimum':
        return f'field "{field}": {value} is less than the smallest allowed, {rule}.'
    if v == 'maxLength':
        return f'field "{field}": the text is {len(value)} characters long; the most allowed is {rule}.'
    if v == 'minLength':
        return f'field "{field}": the text is empty.'
    if v == 'pattern':
        path = list(error.absolute_path)
        if path[-1:] == ['date'] and 'tested' in path:
            return f'field "{field}": {value!r} must be a day (YYYY-MM-DD) or a month (YYYY-MM) that exists.'
        if '^https://' in rule:
            return f'field "{field}": {value!r} must be a link that starts with https://.'
        if rule.startswith('^software/'):
            return (f'field "{field}": {value!r} must be the path of a page under software/, such as '
                    'software/epson/epson-scan.md.')
        return f'field "{field}": {value!r} is not written the way this field needs (pattern {rule}).'
    if v == 'enum':
        return f'field "{field}": {value!r} is not one of the allowed values: {", ".join(map(str, rule))}.'
    if v in ('minItems', 'maxItems'):
        return f'field "{field}": the list has {len(value)} items; it needs {"at least" if v == "minItems" else "at most"} {rule}.'
    if v == 'uniqueItems':
        return f'field "{field}": the list has the same item twice.'
    if v == 'anyOf' and list(error.absolute_path)[-1:] == ['our_driver']:
        return f'field "{field}": must be no, or the name of a driver family such as epson-direct.'
    if v == 'anyOf' and not error.absolute_path:
        return f'{field}: it needs a "mac" block, a "windows" block or both, to say which system the software is for.'
    if v == 'const' and list(error.absolute_path) == ['built_in']:
        return f'field "{field}": must be yes. Leave the line out when there is something to install.'
    if v in ('anyOf', 'const'):
        return f'field "{field}": {value!r} is not an allowed value.'
    return f'field "{field}": {error.message}'


def _type_words(rule) -> str:
    words = {'string': 'text', 'integer': 'a whole number', 'number': 'a number', 'boolean': 'yes or no',
             'array': 'a list', 'object': 'a group of fields'}
    if isinstance(rule, list):
        return ' or '.join(words.get(r, r) for r in rule)
    return words.get(rule, rule)


def split_file(text: str):
    """(header text, body text), or raise ValueError in plain words."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != '---':
        raise ValueError('the file must start with a line of three hyphens (---), then the header.')
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == '---':
            return '\n'.join(lines[1:i]), '\n'.join(lines[i + 1:])
    raise ValueError('the header has no closing line of three hyphens (---).')


def _read(rel: str, text: str, validator, folder: str, name_field: str,
          headings: tuple[str, ...]) -> tuple[dict | None, str, list[str]]:
    """(header, body, errors): what every page is checked for. The header is None when it cannot be read."""
    errors: list[str] = []
    try:
        head, body = split_file(text)
    except ValueError as exc:
        return None, '', [f'{rel}: {exc}']
    try:
        header = yaml.load(head, Loader=_Loader)
    except yaml.YAMLError as exc:
        mark = getattr(exc, 'problem_mark', None)
        line = f' near line {mark.line + 2}' if mark is not None else ''
        return None, '', [f'{rel}: the header is not valid YAML{line}: {getattr(exc, "problem", exc)}.']
    if not isinstance(header, dict):
        return None, '', [f'{rel}: the header must be a list of fields (name: value).']

    for error in sorted(validator.iter_errors(header), key=lambda e: [str(p) for p in e.absolute_path]):
        errors.append(f'{rel}: {_plain(error)}')

    maker, name = header.get('maker'), header.get(name_field)
    if isinstance(maker, str) and isinstance(name, str):
        expected = f'{folder}/{slug(maker)}/{slug(name)}.md'
        if rel != expected:
            errors.append(f'{rel}: the file is in the wrong place or has the wrong name: maker "{maker}" '
                          f'and {name_field} "{name}" belong in {expected}.')

    found = [line.rstrip() for line in body.splitlines() if line.startswith('## ')]
    if tuple(found) != headings:
        missing = [h for h in headings if h not in found]
        extra = [h for h in found if h not in headings]
        why = []
        if missing:
            why.append('missing ' + ', '.join(f'"{h}"' for h in missing))
        if extra:
            why.append('not allowed ' + ', '.join(f'"{h}"' for h in extra))
        if not why:
            why.append('they are out of order')
        wanted = ', '.join(f'"{h}"' for h in headings[:-1]) + f' and "{headings[-1]}"'
        errors.append(f'{rel}: the page needs exactly the headings {wanted}, in that order ({"; ".join(why)}).')
    return header, body, errors


def check_file(path: Path, root: Path, validator) -> tuple[dict | None, list[str]]:
    """One scanner page, on its own."""
    rel = path.relative_to(root).as_posix()
    try:
        text = path.read_text(encoding='utf-8')
    except UnicodeDecodeError as exc:
        return None, [f'{rel}: {exc}']
    header, _, errors = _read(rel, text, validator, 'scanners', 'model', HEADINGS)
    if header is None:
        return None, errors

    for key, _ in SYSTEMS:
        system = header.get(key)
        if not isinstance(system, dict):
            continue
        connector = system.get('connector')
        if isinstance(connector, str) and not (root / connector).exists():
            errors.append(f'{rel}: field "{key} > connector": {connector} does not exist in this repository.')
        family = system.get('our_driver')
        if isinstance(family, str) and not (root / 'drivers' / family).is_dir():
            errors.append(f'{rel}: field "{key} > our_driver": there is no folder drivers/{family}/ in this repository.')
        if 'built_in' in system and system.get('route') != 'built into the system':
            errors.append(f'{rel}: field "{key} > built_in": it is allowed only when "route" is "built into the '
                          'system". Software the user installs goes under "needs".')
    return (header if not errors else None), errors


def _title(header: dict) -> str:
    """The software's full name: the maker first, unless the name already starts with it."""
    maker, name = header['maker'], header['name']
    return name if f'{name} '.casefold().startswith(f'{maker} '.casefold()) else f'{maker} {name}'


def _marker_problem(text: str, start: str, end: str) -> str | None:
    if text.count(start) != 1 or text.count(end) != 1 or text.find(start) > text.find(end):
        return f'it needs one {start} line and, after it, one {end} line.'
    return None


def _between(text: str, start: str, end: str, built: str) -> str:
    before, rest = text.split(start, 1)
    return f'{before}{start}\n{built}\n{end}{rest.split(end, 1)[1]}'


def check_software_file(path: Path, root: Path, validator) -> tuple[dict | None, list[str]]:
    """One software page, on its own."""
    rel = path.relative_to(root).as_posix()
    try:
        text = path.read_text(encoding='utf-8')
    except UnicodeDecodeError as exc:
        return None, [f'{rel}: {exc}']
    header, body, errors = _read(rel, text, validator, 'software', 'name', SOFTWARE_HEADINGS)
    if header is None:
        return None, errors
    if isinstance(header.get('maker'), str) and isinstance(header.get('name'), str):
        titles = [line.rstrip() for line in body.splitlines() if line.startswith('# ')]
        if titles != [f'# {_title(header)}']:
            errors.append(f'{rel}: the page needs one title, "# {_title(header)}", above its headings.')
    problem = _marker_problem(text, TABLE_START, TABLE_END)
    if problem:
        errors.append(f'{rel}: {problem}')
    elif SOFTWARE_HEADINGS[-1] in body and body.index(TABLE_START) < body.index(SOFTWARE_HEADINGS[-1]):
        errors.append(f'{rel}: the {TABLE_START} and {TABLE_END} lines belong under "{SOFTWARE_HEADINGS[-1]}".')
    return (header if not errors else None), errors


def _pointers(header: dict):
    """Every pointer from a scanner page to a software page, as (system key, field, number, entry)."""
    for key, _ in SYSTEMS:
        for field in ('needs', 'built_in'):
            for i, entry in enumerate((header.get(key) or {}).get(field, [])):
                yield key, field, i, entry


def check_pointers(headers: dict[str, dict], software: dict[str, dict | None]) -> list[str]:
    """Every pointer leads to the right software page. A software page that has problems of its own is None."""
    errors: list[str] = []
    for rel, header in sorted(headers.items()):
        for key, field, i, entry in _pointers(header):
            page, where = entry['page'], f'{rel}: field "{key} > {field} > {i} > '
            if page not in software:
                errors.append(f'{where}page": {page} does not exist in this repository. Correct the path, or add the '
                              'page from TEMPLATE_SOFTWARE.md.')
                continue
            target = software[page]
            if target is None:
                continue
            if entry['name'] != target['name']:
                errors.append(f'{where}name": "{entry["name"]}" is not the name {page} gives, "{target["name"]}". '
                              'Write it exactly as that page does.')
            if key not in target:
                errors.append(f'{where}page": {page} has no "{key}" block, so it does not say the software is for '
                              f'{dict(SYSTEMS)[key]}. Point to other software, or add the block with its source.')
            if field == 'needs' and target.get('built_in'):
                errors.append(f'{where}page": {page} is built into the system ("built_in: yes"), so there is nothing '
                              'to install. Put it under "built_in" instead.')
            if field == 'built_in' and not target.get('built_in'):
                errors.append(f'{where}page": {page} is not marked "built_in: yes". Software the user installs goes '
                              'under "needs".')
    return errors


def check_software(software: dict[str, dict], used_by: dict[str, dict[str, list[dict]]]) -> list[str]:
    """Checks across software pages: one page per maker and name, and a scanner page that points to each."""
    errors: list[str] = []
    seen: dict[tuple[str, str], str] = {}
    for rel, header in sorted(software.items()):
        name = (header['maker'].casefold(), header['name'].casefold())
        if name in seen:
            errors.append(f'{rel}: maker and name "{header["maker"]} {header["name"]}" are already in {seen[name]}.')
        seen.setdefault(name, rel)
        if not any(used_by.get(rel, {}).values()):
            errors.append(f'{rel}: no scanner page points to this page. Point to it from the pages of the scanners it '
                          'runs ("page", under "needs" or "built_in"), or delete it.')
    return errors


def check_all(header_by_file: dict[str, dict]) -> list[str]:
    """Checks across files: one file per maker and model, ids and keys, groups."""
    errors: list[str] = []
    seen_model: dict[tuple[str, str], str] = {}
    seen_key: dict[str, str] = {}
    group_names: dict[str, tuple[str, str]] = {}
    id_owner: dict[str, list[str]] = {}
    for rel, header in sorted(header_by_file.items()):
        model = (str(header['maker']).casefold(), str(header['model']).casefold())
        if model in seen_model:
            errors.append(f'{rel}: maker and model "{header["maker"]} {header["model"]}" are already in {seen_model[model]}.')
        seen_model.setdefault(model, rel)
        if 'key' in header:
            if header['key'] in seen_key:
                errors.append(f'{rel}: field "key": "{header["key"]}" is already used by {seen_key[header["key"]]}.')
            seen_key.setdefault(header['key'], rel)
        group = header.get('group')
        if group:
            first = group_names.setdefault(group['key'], (group['name'], rel))
            if first[0] != group['name']:
                errors.append(f'{rel}: field "group > name": group "{group["key"]}" is called "{first[0]}" in '
                              f'{first[1]}; every file of a group needs the same name.')
        for usb_id in header.get('usb_ids', []):
            id_owner.setdefault(usb_id, []).append(rel)
    for usb_id, files in sorted(id_owner.items()):
        if len(files) < 2:
            continue
        groups = {(header_by_file[f].get('group') or {}).get('key') for f in files}
        if len(groups) != 1 or None in groups:
            errors.append(f'{", ".join(files)}: field "usb_ids": these files share the USB id {usb_id}. That is '
                          'allowed only when the maker gives several models one id; then give every one of '
                          'these files the same "group".')
    return errors


def _yes(value) -> str:
    return 'yes' if value else 'no'


def _system_cell(system) -> str:
    if not isinstance(system, dict) or 'route' not in system:
        return 'not known'
    route = system['route']
    if route == 'none known':
        return 'no route known'
    names = [n['name'] + (f' (made for {n["made_for"]})' if n.get('made_for') else '')
             for n in system.get('needs', [])[:1]]
    through = f' ({system["interface"]})' if system.get('interface') else ''
    return f'{route}{through}' + (f', {names[0]}' if names and route == "maker's driver" else '')


def _tested_cell(header) -> str:
    results = {label: {t.get('result') for t in (header.get(key) or {}).get('tested', [])}
               for key, label in (('mac', 'Mac'), ('windows', 'Windows'))}
    for word, wanted, counted in (('yes', 'works', {'works', 'partly'}), ('partly', 'partly', {'partly'}),
                                  ('fails', 'fails', {'fails'})):
        if any(wanted in found for found in results.values()):
            return f'{word}, ' + ' and '.join(label for label, found in results.items() if found & counted)
    return 'Not yet tested'


def _driver_cell(header) -> str:
    families = sorted({s.get('our_driver') for k, _ in SYSTEMS if isinstance(s := header.get(k), dict)
                       and isinstance(s.get('our_driver'), str)})
    return ', '.join(families) if families else 'no'


def readme_table(entries: list[dict]) -> str:
    rows = ['| Maker | Model | Mac | Windows | Film | Infrared | Our driver | Tested |',
            '|---|---|---|---|---|---|---|---|']
    for e in entries:
        film = e.get('film')
        film_cell = 'not known' if film is None else (', '.join(film) if film else 'no')
        infrared = e.get('infrared')
        rows.append('| ' + ' | '.join([
            e['maker'], f'[{e["model"]}]({e["file"]})', _system_cell(e.get('mac')), _system_cell(e.get('windows')),
            film_cell, 'not known' if infrared is None else _yes(infrared), _driver_cell(e), _tested_cell(e),
        ]).replace('\n', ' ') + ' |')
    return '\n'.join(rows)


def find_users(entries: list[dict]) -> dict[str, dict[str, list[dict]]]:
    """For each software page, the scanner entries that point to it on each system, in the order given."""
    users: dict[str, dict[str, list[dict]]] = {}
    for entry in entries:
        for key, _, _, pointer in _pointers(entry):
            listed = users.setdefault(pointer['page'], {}).setdefault(key, [])
            if entry not in listed:
                listed.append(entry)
    return users


def scanner_list(rel: str, users: dict[str, list[dict]]) -> str:
    """The "Scanners that use it" list of one software page."""
    up = '../' * rel.count('/')
    parts = []
    for key, label in SYSTEMS:
        if users.get(key):
            parts.append(f'On {label}:\n\n' + '\n'.join(
                f'- [{e["maker"]} {e["model"]}]({up}{e["file"]})' for e in users[key]))
    return '\n' + '\n\n'.join(parts) + '\n'


def software_table(software: list[dict], users: dict[str, dict[str, list[dict]]]) -> str:
    rows = ['| Maker | Software | Mac | Windows | Built in | Scanner pages |', '|---|---|---|---|---|---|']
    for s in sorted(software, key=lambda s: (s['maker'].casefold(), s['name'].casefold())):
        cells = [s[key].get('interface', 'yes') if key in s else 'no' for key, _ in SYSTEMS]
        pages = {e['file'] for listed in users[s['file']].values() for e in listed}
        rows.append('| ' + ' | '.join([s['maker'], f'[{s["name"]}]({s["file"]})', *cells, _yes(s.get('built_in')),
                                       str(len(pages))]) + ' |')
    return '\n'.join(rows)


def _read_folder(root: Path, folder: str, what: str, check_one, validator) -> tuple[dict[str, dict | None], list[str]]:
    """Every page under a folder: its header, or None when the page has problems."""
    errors: list[str] = []
    headers: dict[str, dict | None] = {}
    top = root / folder
    for path in sorted(top.rglob('*')) if top.is_dir() else []:
        if path.is_dir() or path.name.startswith('.'):
            continue
        rel = path.relative_to(root).as_posix()
        if path.suffix != '.md':
            errors.append(f'{rel}: only .md {what} files belong under {folder}/.')
            continue
        headers[rel], problems = check_one(path, root, validator)
        errors.extend(problems)
    return headers, errors


def build(root: Path) -> tuple[list[str], dict[str, str]]:
    """(errors, the text of every built file by its path). There are no texts when there are errors."""
    def schema(name):
        return Draft202012Validator(json.loads((root / name).read_text(encoding='utf-8')))

    all_headers, errors = _read_folder(root, 'scanners', 'scanner', check_file, schema('schema.json'))
    software, problems = _read_folder(root, 'software', 'software', check_software_file, schema('software.schema.json'))
    errors.extend(problems)
    headers = {rel: header for rel, header in all_headers.items() if header is not None}
    errors.extend(check_pointers(headers, software))
    entries = sorted(({**header, 'file': rel} for rel, header in headers.items()),
                     key=lambda e: (e['maker'].casefold(), e['model'].casefold()))
    users = find_users(entries) if not errors else {}
    if not errors:
        errors.extend(check_all(headers))
        errors.extend(check_software(software, users))
    readme_path = root / 'README.md'
    readme = readme_path.read_text(encoding='utf-8') if readme_path.exists() else ''
    for start, end in ((TABLE_START, TABLE_END), (SOFTWARE_START, SOFTWARE_END)):
        problem = _marker_problem(readme, start, end)
        if problem:
            errors.append(f'README.md: {problem}')
    if errors:
        return errors, {}

    software_entries = [{**header, 'file': rel} for rel, header in sorted(software.items())]
    data = {'format': FORMAT_VERSION, 'scanners': entries, 'software': software_entries}
    readme = _between(readme, TABLE_START, TABLE_END, readme_table(entries))
    readme = _between(readme, SOFTWARE_START, SOFTWARE_END, software_table(software_entries, users))
    texts = {'scanners.json': json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + '\n',
             'README.md': readme}
    for rel in software:
        page = (root / rel).read_text(encoding='utf-8')
        texts[rel] = _between(page, TABLE_START, TABLE_END, scanner_list(rel, users[rel]))
    return [], texts


def main(argv=None, root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description='Check every scanner page and software page, then rebuild what is '
                                                 'built from them.')
    parser.add_argument('--check', action='store_true', help='change nothing; fail if anything is wrong or out of date')
    args = parser.parse_args(argv)
    root = Path(root or Path(__file__).resolve().parents[1])

    errors, texts = build(root)
    if errors:
        print(f'{len(errors)} problem{"s" if len(errors) != 1 else ""} found:', file=sys.stderr)
        for error in errors:
            print(f'  {error}', file=sys.stderr)
        return 1

    stale = [rel for rel, text in texts.items()
             if not (root / rel).exists() or (root / rel).read_text(encoding='utf-8') != text]
    if args.check:
        for rel in stale:
            print(f'{rel} is out of date: run python tools/check.py and commit the result.', file=sys.stderr)
        if not stale:
            print('All scanner and software pages are valid, and everything built from them is up to date.')
        return 1 if stale else 0
    for rel in stale:
        (root / rel).write_text(texts[rel], encoding='utf-8', newline='\n')
        print(f'Wrote {rel}.')
    print('All scanner and software pages are valid.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
