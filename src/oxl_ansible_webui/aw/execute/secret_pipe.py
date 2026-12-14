# source: https://github.com/O-X-L/ansible-executor/blob/latest/src/oxl_ansible_executor/runner_execution.py

import os
from pathlib import Path
from threading import Thread

from aw.utils.util import get_random_str


def _write_secret_to_pipe(file: Path, secret: str):
    with open(file, 'w', encoding='utf-8') as f:
        f.write(secret)

    try:
        os.remove(file)

    except FileNotFoundError:
        pass


def create_secret_pipe(secret: str, run_dir: (Path, str)) -> Path:
    # read-once named-pipe to pass a secret to the ansible-process without persisting it on disk
    run_dir = Path(run_dir)
    file = run_dir / f'.{get_random_str(length=10)}'

    if file.exists():
        os.remove(file)

    os.mkfifo(file, mode=0o600)
    thread = Thread(
        target=_write_secret_to_pipe,
        kwargs={'file': file, 'secret': secret},
        daemon=True,
    )
    thread.start()
    return file


def cleanup_secret_pipe(file: (Path, str, None)):
    if file is None:
        return

    file = Path(file)
    try:
        if file.exists():
            os.remove(file)

    except OSError:
        pass
