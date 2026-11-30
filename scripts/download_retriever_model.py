"""Download pinned official CPU embedding model files; no paid API or inference."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from urllib.request import urlopen

MODEL = 'minishlab/potion-base-8M'
REVISION = 'bf8b056651a2c21b8d2565580b8569da283cab23'


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=Path('/tmp/nordlight-potion-base-8M'))
    args = parser.parse_args()
    base = 'https://huggingface.co'
    with urlopen(f'{base}/api/models/{MODEL}/revision/{REVISION}', timeout=30) as response:
        info = json.load(response)
    if info['sha'] != REVISION:
        raise ValueError('Unexpected upstream model revision')
    selected = [x['rfilename'] for x in info['siblings'] if '/' not in x['rfilename']
                and (x['rfilename'].endswith(('.json', '.safetensors'))
                     or x['rfilename'] in ('README.md', 'LICENSE'))]
    args.output.mkdir(parents=True, exist_ok=True)
    for name in sorted(selected):
        with urlopen(f'{base}/{MODEL}/resolve/{REVISION}/{name}', timeout=60) as response:
            temporary = args.output / (name + '.tmp')
            with temporary.open('wb') as output:
                while block := response.read(1024 * 1024):
                    output.write(block)
            temporary.replace(args.output / name)
        print('Downloaded', name)
    (args.output / 'download_manifest.json').write_text(json.dumps(
        {'model': MODEL, 'revision': REVISION, 'files': sorted(selected)}, indent=2) + '\n')


if __name__ == '__main__':
    main()
