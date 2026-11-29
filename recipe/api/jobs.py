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
import time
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


PID_FILE = "app.pid"  # the job's process, so a restarted server still knows the run is working


def alive(pid: int, run_dir: Path) -> bool:
    """True if `pid` is this run's `recipe run` process (a reused PID of another program does not count)."""
    try:
        os.kill(pid, 0)
    except (ProcessLookupError, PermissionError):
        return False
    proc_cmdline = Path(f"/proc/{pid}/cmdline")  # Linux: the whole command line (empty for a finished process)
    if proc_cmdline.exists():
        command = proc_cmdline.read_bytes().replace(b"\0", b" ").decode("utf-8", errors="replace")
    else:  # macOS: -ww, because ps cuts a long command line to the screen width otherwise
        command = subprocess.run(["ps", "-ww", "-p", str(pid), "-o", "command="], capture_output=True, text=True,
                                 check=False).stdout
    return "recipe.cli" in command and run_dir.name in command


class Jobs:
    def __init__(self, runs_dir: Path | None = None) -> None:
        self._lock = threading.Lock()
        self._jobs: dict[str, Job] = {}
        # Jobs a previous server started that are still working: the job runs in its own session, so it outlives
        # a server restart. Without this the UI would show the run as stopped and offer to start it twice.
        self._adopted: dict[str, tuple[int, Path]] = {}
        for pid_file in sorted(runs_dir.glob(f"*/{PID_FILE}")) if runs_dir else []:
            try:
                pid = int(pid_file.read_text(encoding="utf-8").strip())
            except ValueError:
                continue
            if alive(pid, pid_file.parent):
                self._adopted[pid_file.parent.name] = (pid, pid_file.parent)

    def get(self, run_id: str) -> Job | None:
        return self._jobs.get(run_id)

    def running(self, run_id: str) -> bool:
        job = self._jobs.get(run_id)
        if job:
            return job.running
        adopted = self._adopted.get(run_id)
        if adopted and alive(*adopted):
            return True
        self._adopted.pop(run_id, None)
        return False

    def active_id(self) -> str | None:
        return next((rid for rid in [*self._jobs, *self._adopted] if self.running(rid)), None)

    def start(self, run_dir: Path, *, auto_approve: bool, demo: bool, model: str | None = None) -> Job:
        with self._lock:
            busy = self.active_id()
            if busy:
                raise JobBusy(busy)
            cmd = [sys.executable, "-m", "recipe.cli", "run", "--run", str(run_dir)]
            if auto_approve:
                cmd.append("--auto-approve")
            if model and not demo:  # the CLI's --model (e.g. sonnet for smaller plans); the demo replays answers
                cmd += ["--model", model]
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
            (run_dir / PID_FILE).write_text(str(proc.pid), encoding="utf-8")
            job = Job(run_dir.name, proc, log)
            self._jobs[run_dir.name] = job
            self._adopted.pop(run_dir.name, None)
            return job

    def cancel(self, run_id: str) -> bool:
        """Stop the run's whole process group (the CLI and any `claude -p` it started)."""
        if not self.running(run_id):
            return False
        job = self._jobs.get(run_id)
        pid = job.proc.pid if job else self._adopted[run_id][0]
        try:
            os.killpg(pid, signal.SIGTERM)
            if job:
                job.proc.wait(timeout=10)
            else:
                for _ in range(100):
                    if not self.running(run_id):
                        break
                    time.sleep(0.1)
        except subprocess.TimeoutExpired:
            os.killpg(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        return True
