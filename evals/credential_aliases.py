"""Private, ignored salted credential fingerprints; never serialize credentials themselves."""
from __future__ import annotations
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets


def stable_aliases(keys: list[str], path: Path) -> dict[str, str]:
    """Seed historical aliases once; preserve them when .env lines move afterward."""
    if path.exists():
        registry = json.loads(path.read_text())
    else:
        registry = {'salt': secrets.token_hex(32), 'aliases': {}}
    result = {}
    for key in keys:
        fingerprint = hmac.new(bytes.fromhex(registry['salt']), key.encode(), hashlib.sha256).hexdigest()
        if fingerprint not in registry['aliases']:
            maximum = max((int(a.split('_')[1]) for a in registry['aliases'].values()), default=0)
            registry['aliases'][fingerprint] = f'key_{maximum + 1}'
        result[key] = registry['aliases'][fingerprint]
    temporary = path.with_suffix(path.suffix + '.tmp')
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as output:
        json.dump(registry, output)
    temporary.replace(path)
    path.chmod(0o600)
    return result
