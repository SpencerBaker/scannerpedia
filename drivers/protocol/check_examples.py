#!/usr/bin/env python3
"""Check the protocol's examples against its JSON Schemas, with Python's standard library only.

    python3 protocol/check_examples.py          (from drivers/)

Checks every example in ../PROTOCOL.md that follows a `<!-- schema: NAME -->` line, every file in
examples/ (each must pass) and every file in examples/invalid/ (each must fail). The schemas use JSON
Schema 2020-12; this script implements the keywords they use and refuses a schema with any other, so
nothing is skipped without notice. Exit code 0 when everything is as expected.
"""
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
KNOWN = {'$schema', '$id', '$defs', '$ref', 'title', 'description', 'default', 'type', 'const', 'enum',
         'properties', 'required', 'additionalProperties', 'items', 'minItems', 'maxItems', 'minimum', 'maximum',
         'exclusiveMinimum', 'minLength', 'anyOf', 'if', 'then', 'else'}
TYPES = {'object': dict, 'array': list, 'string': str, 'boolean': bool, 'null': type(None)}


def keywords(schema, where):
    if isinstance(schema, dict):
        unknown = set(schema) - KNOWN
        if unknown:
            raise SystemExit(f'{where}: keywords this checker does not implement: {sorted(unknown)}')
        for key, value in schema.items():
            if key in ('properties', '$defs'):
                for name, sub in value.items():
                    keywords(sub, f'{where}/{key}/{name}')
            elif key in ('items', 'additionalProperties', 'if', 'then', 'else'):
                keywords(value, f'{where}/{key}')
            elif key == 'anyOf':
                for i, sub in enumerate(value):
                    keywords(sub, f'{where}/anyOf/{i}')


def is_type(value, name):
    if name == 'integer':
        return isinstance(value, int) and not isinstance(value, bool)
    if name == 'number':
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, TYPES[name])


def equal(a, b):
    return type(a) is type(b) and a == b if isinstance(a, bool) or isinstance(b, bool) else a == b


def errors(value, schema, root, at='$'):
    """Every way value fails schema, as messages ('at' is a JSON path)."""
    if schema is True or schema == {}:
        return []
    if schema is False:
        return [f'{at}: not allowed']
    found = []
    if '$ref' in schema:
        target = root
        for part in schema['$ref'].lstrip('#/').split('/'):
            target = target[part]
        found += errors(value, target, root, at)
    if 'type' in schema:
        names = schema['type'] if isinstance(schema['type'], list) else [schema['type']]
        if not any(is_type(value, n) for n in names):
            return found + [f'{at}: expected {" or ".join(names)}, got {json.dumps(value)[:60]}']
    if 'const' in schema and not equal(value, schema['const']):
        found.append(f'{at}: must be {json.dumps(schema["const"])}')
    if 'enum' in schema and not any(equal(value, option) for option in schema['enum']):
        found.append(f'{at}: must be one of {json.dumps(schema["enum"])}')
    if is_type(value, 'number'):
        if 'minimum' in schema and value < schema['minimum']:
            found.append(f'{at}: below {schema["minimum"]}')
        if 'maximum' in schema and value > schema['maximum']:
            found.append(f'{at}: above {schema["maximum"]}')
        if 'exclusiveMinimum' in schema and value <= schema['exclusiveMinimum']:
            found.append(f'{at}: must be above {schema["exclusiveMinimum"]}')
    if isinstance(value, str) and len(value) < schema.get('minLength', 0):
        found.append(f'{at}: too short')
    if isinstance(value, list):
        if len(value) < schema.get('minItems', 0):
            found.append(f'{at}: fewer than {schema["minItems"]} items')
        if 'maxItems' in schema and len(value) > schema['maxItems']:
            found.append(f'{at}: more than {schema["maxItems"]} items')
        if 'items' in schema:
            for i, item in enumerate(value):
                found += errors(item, schema['items'], root, f'{at}[{i}]')
    if isinstance(value, dict):
        for name in schema.get('required', []):
            if name not in value:
                found.append(f'{at}: missing {name}')
        properties = schema.get('properties', {})
        for name, item in value.items():
            if name in properties:
                found += errors(item, properties[name], root, f'{at}.{name}')
            elif 'additionalProperties' in schema:
                found += errors(item, schema['additionalProperties'], root, f'{at}.{name}')
    if 'anyOf' in schema and all(errors(value, option, root, at) for option in schema['anyOf']):
        found.append(f'{at}: matches none of anyOf')
    if 'if' in schema:
        branch = 'then' if not errors(value, schema['if'], root, at) else 'else'
        if branch in schema:
            found += errors(value, schema[branch], root, at)
    return found


def main():
    schemas = {}
    for path in sorted(HERE.glob('*.schema.json')):
        schema = json.loads(path.read_text())
        keywords(schema, path.name)
        schemas[path.name] = schema
    cases = []
    protocol = (HERE.parent / 'PROTOCOL.md').read_text()
    for number, match in enumerate(re.finditer(r'<!-- schema: (\S+) -->\s*```json\n(.*?)```', protocol, re.S), 1):
        cases.append((f'PROTOCOL.md example {number}', match.group(1), json.loads(match.group(2)), True))
    for path in sorted((HERE / 'examples').glob('*.json')):
        example = json.loads(path.read_text())
        cases.append((f'examples/{path.name}', example['schema'], example['message'], True))
    for path in sorted((HERE / 'examples' / 'invalid').glob('*.json')):
        example = json.loads(path.read_text())
        cases.append((f'examples/invalid/{path.name}', example['schema'], example['message'], False))
    wrong = 0
    for name, schema_name, message, should_pass in cases:
        if schema_name not in schemas:
            print(f'FAIL {name}: no schema {schema_name}')
            wrong += 1
            continue
        found = errors(message, schemas[schema_name], schemas[schema_name])
        if bool(found) == should_pass:
            wrong += 1
            print(f'FAIL {name} ({schema_name}): ' + ('; '.join(found) if found else 'passed but must fail'))
        else:
            print(f'ok   {name} ({schema_name})' + ('' if should_pass else f', fails as it must: {found[0]}'))
    print(f'{len(cases) - wrong} of {len(cases)} as expected, {len(schemas)} schemas')
    return 1 if wrong else 0


if __name__ == '__main__':
    sys.exit(main())
