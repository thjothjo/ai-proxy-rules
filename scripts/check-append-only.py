"""Block generated rule publication if any committed line is lost or reordered.

Compare working-tree rules to this run's checked-out HEAD. Fail closed on missing
files, changed line endings, reordered duplicates, or subprocess failures.
This runs before git add/commit/push; it makes no network calls or writes.
"""
from pathlib import Path
import json
import subprocess


def git(*args):
    return subprocess.run(['git', *args], capture_output=True, check=True).stdout


def preserves(before, after):
    old = before.splitlines(keepends=True)
    index = 0
    for line in after.splitlines(keepends=True):
        if index < len(old) and old[index] == line:
            index += 1
    return index == len(old)


def main():
    paths = git('ls-tree', '-r', '-z', '--name-only', 'HEAD', '--', 'rules').split(b'\0')
    checked, blocked = 0, []
    for raw in paths:
        if not raw:
            continue
        path = raw.decode('utf-8')
        before = git('show', 'HEAD:' + path)
        target = Path(path)
        if not target.is_file() or target.is_symlink() or not preserves(before, target.read_bytes()):
            blocked.append(path)
        checked += 1
    local = 'scripts/generators/surge-local-rules.ts'
    if git('show', 'HEAD:' + local) != Path(local).read_bytes():
        blocked.append(local)
    if checked == 0:
        raise ValueError('no committed rule baseline; publication blocked')
    print(json.dumps({'pass': not blocked, 'checkedFiles': checked, 'blockedPaths': blocked,
                      'mode': 'no original line deletion/modification/reorder'}, ensure_ascii=False))
    return 1 if blocked else 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(json.dumps({'pass': False, 'errorType': type(error).__name__}))
        raise SystemExit(1)
