"""Generate parent-specific, ASCII case-insensitive XML element lookup tables."""
import argparse
import json
from pathlib import Path


def render(source, language):
    table = {}
    for parent, names in source.items():
        fields = {name.lower(): name for name in names}
        if len(fields) != len(names):
            raise ValueError(f'Duplicate XML spelling under {parent}')
        table[parent] = fields
    data = json.dumps(table, indent=2)
    if language == 'python':
        return '# Generated from elements.json.\nELEMENTS = ' + data
    if language == 'typescript':
        return ('// Generated from elements.json.\n'
                'export const elements: Record<string, Record<string, string>> = ' + data + ';')
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('language', choices=['python', 'typescript', 'rust'])
    args = parser.parse_args()
    print(render(json.loads(Path(__file__).with_name('elements.json').read_text()), args.language))
