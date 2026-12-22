"""
check_executable.py
    Start the executable built by PyInstaller and check that the game opens.
    Author: Bryan-Sowanna Ing

Usage: python tests/check_executable.py path/to/executable
"""

import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TIMEOUT = 90  # Seconds


def stop(process: subprocess.Popen) -> None:
    """Stop the executable and the processes it started."""
    if sys.platform == "win32":
        command = ["taskkill", "/F", "/T", "/PID", str(process.pid)]
        subprocess.run(command, capture_output=True, check=False)
    elif process.poll() is None:
        os.killpg(process.pid, signal.SIGKILL)
    process.wait()


def main() -> None:
    """Wait for the high score, which the game saves once its window is ready."""
    executable = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        environment = {**os.environ, "SDL_AUDIODRIVER": "dummy"}
        for variable in ("LOCALAPPDATA", "XDG_DATA_HOME", "HOME"):
            # Changing HOME would hide the display settings of Linux
            if variable != "HOME" or sys.platform == "darwin":
                environment[variable] = folder

        process = subprocess.Popen(
            [executable], cwd=folder, env=environment, start_new_session=True
        )
        end = time.monotonic() + TIMEOUT
        found = False
        while not found and process.poll() is None and time.monotonic() < end:
            time.sleep(0.5)
            found = any(Path(folder).rglob("high_score.json"))
        time.sleep(2)  # Leave time for a late crash
        running = process.poll() is None
        stop(process)

    if not (found and running):
        sys.exit(f"The game did not start: window ready: {found}, running: {running}")
    print("The game starts")


if __name__ == "__main__":
    main()
