"""Check every scanner file, then rebuild scanners.json and the scanner table in README.md.

    python tools/check.py           check, then write scanners.json and the README table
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
TABLE_START = '<!-- scanners:start -->'
TABLE_END = '<!-- scanners:end -->'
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
        return f'field "{field}": {value!r} is not written the way this field needs (pattern {rule}).'
    if v == 'enum':
        return f'field "{field}": {value!r} is not one of the allowed values: {", ".join(map(str, rule))}.'
    if v in ('minItems', 'maxItems'):
        return f'field "{field}": the list has {len(value)} items; it needs {"at least" if v == "minItems" else "at most"} {rule}.'
    if v == 'uniqueItems':
        return f'field "{field}": the list has the same item twice.'
    if v == 'anyOf' and list(error.absolute_path)[-1:] == ['our_driver']:
        return f'field "{field}": must be no, or the name of a driver family such as epson-direct.'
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


def check_file(path: Path, root: Path, validator) -> tuple[dict | None, list[str]]:
    rel = path.relative_to(root).as_posix()
    errors: list[str] = []
    try:
        head, body = split_file(path.read_text(encoding='utf-8'))
    except (ValueError, UnicodeDecodeError) as exc:
        return None, [f'{rel}: {exc}']
    try:
        header = yaml.load(head, Loader=_Loader)
    except yaml.YAMLError as exc:
        mark = getattr(exc, 'problem_mark', None)
        line = f' near line {mark.line + 2}' if mark is not None else ''
        return None, [f'{rel}: the header is not valid YAML{line}: {getattr(exc, "problem", exc)}.']
    if not isinstance(header, dict):
        return None, [f'{rel}: the header must be a list of fields (name: value).']

    for error in sorted(validator.iter_errors(header), key=lambda e: [str(p) for p in e.absolute_path]):
        errors.append(f'{rel}: {_plain(error)}')

    if isinstance(header.get('maker'), str) and isinstance(header.get('model'), str):
        expected = f'scanners/{slug(header["maker"])}/{slug(header["model"])}.md'
        if rel != expected:
            errors.append(f'{rel}: the file is in the wrong place or has the wrong name: maker "{header["maker"]}" '
                          f'and model "{header["model"]}" belong in {expected}.')

    found = [line.rstrip() for line in body.splitlines() if line.startswith('## ')]
    if tuple(found) != HEADINGS:
        missing = [h for h in HEADINGS if h not in found]
        extra = [h for h in found if h not in HEADINGS]
        why = []
        if missing:
            why.append('missing ' + ', '.join(f'"{h}"' for h in missing))
        if extra:
            why.append('not allowed ' + ', '.join(f'"{h}"' for h in extra))
        if not why:
            why.append('they are out of order')
        errors.append(f'{rel}: the page needs exactly the headings "## On a Mac", "## On Windows" and '
                      f'"## Known problems", in that order ({"; ".join(why)}).')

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
    return (header if not errors else None), errors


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
    names = [n['name'] for n in system.get('needs', [])[:1]]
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


def build(root: Path) -> tuple[list[str], str | None, str | None]:
    """(errors, scanners.json text, README text). The texts are None when there are errors."""
    validator = Draft202012Validator(json.loads((root / 'schema.json').read_text(encoding='utf-8')))
    errors: list[str] = []
    headers: dict[str, dict] = {}
    scanners = root / 'scanners'
    files = sorted(scanners.rglob('*')) if scanners.is_dir() else []
    for path in files:
        if path.is_dir() or path.name.startswith('.'):
            continue
        rel = path.relative_to(root).as_posix()
        if path.suffix != '.md':
            errors.append(f'{rel}: only .md scanner files belong under scanners/.')
            continue
        header, problems = check_file(path, root, validator)
        errors.extend(problems)
        if header is not None:
            headers[rel] = header
    if not errors:
        errors.extend(check_all(headers))
    readme_path = root / 'README.md'
    readme = readme_path.read_text(encoding='utf-8') if readme_path.exists() else ''
    if readme.count(TABLE_START) != 1 or readme.count(TABLE_END) != 1 or readme.find(TABLE_START) > readme.find(TABLE_END):
        errors.append(f'README.md: it needs one {TABLE_START} line and, after it, one {TABLE_END} line.')
    if errors:
        return errors, None, None

    entries = []
    for rel, header in headers.items():
        entry = dict(header)
        entry['file'] = rel
        entries.append(entry)
    entries.sort(key=lambda e: (e['maker'].casefold(), e['model'].casefold()))
    data = {'format': FORMAT_VERSION, 'scanners': entries}
    json_text = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + '\n'
    before, rest = readme.split(TABLE_START, 1)
    _, after = rest.split(TABLE_END, 1)
    readme_text = f'{before}{TABLE_START}\n{readme_table(entries)}\n{TABLE_END}{after}'
    return [], json_text, readme_text


def main(argv=None, root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--check', action='store_true', help='change nothing; fail if anything is wrong or out of date')
    args = parser.parse_args(argv)
    root = Path(root or Path(__file__).resolve().parents[1])

    errors, json_text, readme_text = build(root)
    if errors:
        print(f'{len(errors)} problem{"s" if len(errors) != 1 else ""} found:', file=sys.stderr)
        for error in errors:
            print(f'  {error}', file=sys.stderr)
        return 1

    targets = ((root / 'scanners.json', json_text), (root / 'README.md', readme_text))
    stale = [path for path, text in targets if not path.exists() or path.read_text(encoding='utf-8') != text]
    if args.check:
        for path in stale:
            print(f'{path.name} is out of date: run python tools/check.py and commit the result.', file=sys.stderr)
        if not stale:
            print('All scanner files are valid, and scanners.json and the README table are up to date.')
        return 1 if stale else 0
    for path, text in targets:
        if path in stale:
            path.write_text(text, encoding='utf-8', newline='\n')
            print(f'Wrote {path.name}.')
    print('All scanner files are valid.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
