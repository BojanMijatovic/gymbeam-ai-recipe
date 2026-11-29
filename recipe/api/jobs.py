"""Background jobs (docs/15_web_app.md §4): a run executes as a subprocess of the same CLI the terminal uses.

`recipe run --run <dir>` runs until it finishes or waits at a gate, writing the manifest as it goes; the UI reads
that manifest and the job's log (`runs/<id>/app.log`). One job at a time: a real run makes up to ~50 AI calls.
"""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import threading
from dataclasses import dataclass
from pathlib import Path

from recipe.replay import ENV as REPLAY_ENV
from recipe.settings import REPO_ROOT

# Demo mode replays the delivered run: its saved pages, and (through the stub) its recorded AI answers.
DEMO_SOURCE = "runs/20261128-2123_gymbeam-hr"


class JobBusy(RuntimeError):
    def __init__(self, run_id: str):
        super().__init__(f"a job is already running for {run_id}")
        self.run_id = run_id


@dataclass
class Job:
    run_id: str
    proc: subprocess.Popen[bytes]
    log: Path

    @property
    def running(self) -> bool:
        return self.proc.poll() is None

    @property
    def exit_code(self) -> int | None:
        return self.proc.poll()


class Jobs:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._jobs: dict[str, Job] = {}

    def get(self, run_id: str) -> Job | None:
        return self._jobs.get(run_id)

    def active(self) -> Job | None:
        return next((j for j in list(self._jobs.values()) if j.running), None)

    def start(self, run_dir: Path, *, auto_approve: bool, demo: bool) -> Job:
        with self._lock:
            busy = self.active()
            if busy:
                raise JobBusy(busy.run_id)
            cmd = [sys.executable, "-m", "recipe.cli", "run", "--run", str(run_dir)]
            if auto_approve:
                cmd.append("--auto-approve")
            env = {**os.environ, "PYTHONUNBUFFERED": "1"}
            env.pop(REPLAY_ENV, None)
            if demo:
                cmd += ["--provider", "stub"]
                env[REPLAY_ENV] = DEMO_SOURCE
            log = run_dir / "app.log"
            with log.open("ab") as fh:
                fh.write(f"\n$ recipe {' '.join(cmd[3:])}\n".encode())
                fh.flush()
                # A new session, so cancel can stop the whole group (the CLI and any `claude -p` it started).
                proc = subprocess.Popen(cmd, cwd=REPO_ROOT, env=env, stdout=fh, stderr=subprocess.STDOUT,
                                        start_new_session=True)
            job = Job(run_dir.name, proc, log)
            self._jobs[run_dir.name] = job
            return job

    def cancel(self, run_id: str) -> bool:
        job = self._jobs.get(run_id)
        if not job or not job.running:
            return False
        try:
            os.killpg(job.proc.pid, signal.SIGTERM)
            job.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(job.proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        return True
