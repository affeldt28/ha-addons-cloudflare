"""Generate a Cloudflare Tunnel release entry from a Renovate version bump."""

import re
import subprocess
import sys
from pathlib import Path

MANIFEST = 'cloudflared/config.yaml'
CHANGELOG = Path('cloudflared/CHANGELOG.md')


def read(ref, path):
    return subprocess.check_output(['git', 'show', f'{ref}:{path}'], text=True)


def version(manifest):
    match = re.search(r'^version: (\d+\.\d+\.\d+-\d+)$', manifest, re.MULTILINE)
    if match is None:
        raise ValueError(f'Expected an upstream version with a packaging revision in {MANIFEST}')
    return match[1]


def update_changelog(changelog, old, new):
    heading = f'## {new}'
    if old == new or heading in changelog.splitlines():
        return changelog

    old_upstream = old.split('-')[0]
    new_upstream = new.split('-')[0]
    if old_upstream != new_upstream:
        note = f'Update cloudflared from {old_upstream} to {new_upstream}.'
    else:
        note = 'Update runtime dependencies and increment the packaging revision.'

    position = changelog.find('\n## ')
    if position == -1:
        return f'{changelog.rstrip()}\n\n{heading}\n\n- {note}\n'
    return f'{changelog[:position]}\n{heading}\n\n- {note}\n{changelog[position:]}'


def main(base, head):
    old = version(read(base, MANIFEST))
    new = version(read(head, MANIFEST))
    changelog = read(head, CHANGELOG.as_posix())
    CHANGELOG.write_text(update_changelog(changelog, old, new), encoding='utf-8')


if __name__ == '__main__':
    main(*sys.argv[1:])
