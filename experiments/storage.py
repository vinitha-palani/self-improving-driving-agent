"""Atomic completion records and immutable run identity."""
import hashlib
import json
import os
from pathlib import Path


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def atomic_json(path, value):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + '.tmp')
    with temporary.open('w') as f:
        json.dump(value, f, indent=2, allow_nan=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temporary, path)


def initialize_run(path, identity):
    path.mkdir(parents=True, exist_ok=True)
    manifest = path / 'run.json'
    if manifest.exists():
        if json.loads(manifest.read_text()) != identity:
            raise ValueError('Run configuration, manifest, or implementation changed; use a new output directory.')
    else:
        if any(path.iterdir()):
            raise ValueError('Output directory is not an initialized experiment.')
        atomic_json(manifest, identity)


def complete_episode(path):
    marker = path / 'complete.json'
    if not marker.exists():
        return False
    data = json.loads(marker.read_text())
    for name, expected in data['sha256'].items():
        if not (path / name).is_file() or digest(path / name) != expected:
            raise ValueError(f'Completed episode integrity failure: {path / name}')
    return True


def mark_complete(path):
    files = sorted(p for p in path.rglob('*') if p.is_file() and p.name != 'complete.json')
    atomic_json(path / 'complete.json', {'sha256': {str(p.relative_to(path)): digest(p) for p in files}})
