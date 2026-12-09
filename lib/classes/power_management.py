import os
import subprocess
import sys
from contextlib import contextmanager
from typing import Iterator


@contextmanager
def prevent_sleep(enabled:bool=True, keep_display_awake:bool=False)->Iterator[None]:
    """Prevent macOS idle sleep for the duration of a conversion."""
    process = None
    if enabled and sys.platform == 'darwin':
        command = ['/usr/bin/caffeinate', '-i']
        if keep_display_awake:
            command.append('-d')
        command.extend(['-w', str(os.getpid())])
        try:
            process = subprocess.Popen(
                command,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print(f'Power management: caffeinate started (PID {process.pid})')
        except OSError as e:
            print(f'Power management: could not start caffeinate: {e}')
    try:
        yield
    finally:
        if process is not None:
            try:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()
                print('Power management: caffeinate stopped')
            except OSError as e:
                print(f'Power management: cleanup failed: {e}')
