"""The real AI provider (`claude -p`) against a fake `claude` program: the command line, the result, retries, repairs,
timeouts, refusals and the nested-session guard. The fake records each call and answers from a queue with the
envelope fields a real `claude -p --output-format json` call returns (spike 2026-11-27). PATH holds only the fake,
so a test can never reach the real CLI or a model.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from pydantic import BaseModel

from recipe.providers import claude_cli
from recipe.providers.base import ProviderError, TaskSpec
from recipe.providers.claude_cli import SLIM_FLAGS, ClaudeCliProvider, extract_structured

FAKE = '''#!{python}
"""Fake `claude`: records the call (arguments, stdin, working folder), then answers from answers.json."""
import json, os, sys, time
from pathlib import Path

here = Path(__file__).resolve().parent
with (here / "calls.jsonl").open("a", encoding="utf-8") as f:
    f.write(json.dumps({"argv": sys.argv[1:], "stdin": sys.stdin.read(), "cwd": os.getcwd()}) + "\\n")
n = len((here / "calls.jsonl").read_text(encoding="utf-8").splitlines())
answers = json.loads((here / "answers.json").read_text(encoding="utf-8"))
answer = answers[min(n, len(answers)) - 1]
time.sleep(answer.get("sleep", 0))
sys.stdout.write(answer["stdout"] if "stdout" in answer else json.dumps(answer["envelope"]))
sys.exit(answer.get("exit", 0))
'''

TASK = TaskSpec(task_id="research.extract_facts", prompt_version="1.1.0", model="claude-opus-5-5", effort="medium",
                system="You extract facts from a product page.")
ANSWER = {"country": "Njemačka", "quote": "proizveden je i laboratorijski testiran u Njemačkoj"}


class Answer(BaseModel):
    country: str
    quote: str


class Settings:
    def __init__(self, **llm):
        self.llm = {"timeout_s": 30, "retries": 2, "schema_repairs": 1, **llm}

    def get(self, *keys, default=None):
        return self.llm.get(keys[1], default) if keys[0] == "llm" else default


def envelope(structured: dict | None = None, **fields) -> dict:
    structured = ANSWER if structured is None else structured
    return {"type": "result", "subtype": "success", "is_error": False, "stop_reason": "end_turn",
            "result": json.dumps(structured, ensure_ascii=False), "structured_output": structured,
            "duration_ms": 2407, "duration_api_ms": 2366, "num_turns": 1, "total_cost_usd": 0.013404,
            "usage": {"input_tokens": 1429, "output_tokens": 40},
            "modelUsage": {"claude-opus-5-5": {"inputTokens": 1429, "outputTokens": 40}},
            "permission_denials": [], "session_id": "test", **fields}


class FakeClaude:
    def __init__(self, folder: Path):
        self.folder = folder

    def answer(self, *answers: dict) -> None:
        (self.folder / "answers.json").write_text(json.dumps(list(answers), ensure_ascii=False), encoding="utf-8")

    @property
    def calls(self) -> list[dict]:
        log = self.folder / "calls.jsonl"
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []


@pytest.fixture
def fake(tmp_path, monkeypatch) -> FakeClaude:
    folder = tmp_path / "bin"
    folder.mkdir()
    script = folder / "claude"
    script.write_text(FAKE.replace("{python}", sys.executable), encoding="utf-8")
    script.chmod(0o755)
    monkeypatch.setenv("PATH", str(folder))  # only the fake: the real CLI cannot be reached
    monkeypatch.delenv("CLAUDECODE", raising=False)
    monkeypatch.setattr(claude_cli.time, "sleep", lambda s: None)  # no back-off waits
    return FakeClaude(folder)


def opt(argv: list[str], name: str) -> str:
    return argv[argv.index(name) + 1]


def test_a_text_task_sends_the_prompt_on_stdin_without_tools(fake, tmp_path):
    fake.answer({"envelope": envelope()})
    result = ClaudeCliProvider(Settings()).run(TASK, "Prompt text", Answer, run_dir=tmp_path)

    assert result.parsed == Answer(**ANSWER)
    assert (result.model_resolved, result.cost_usd_estimate, result.duration_ms, result.attempts) == \
        ("claude-opus-5-5", 0.013404, 2407, 1)
    (call,) = fake.calls
    argv = call["argv"]
    assert argv[:3] == ["-p", "--output-format", "json"]
    assert (opt(argv, "--model"), opt(argv, "--effort")) == ("claude-opus-5-5", "medium")
    assert opt(argv, "--system-prompt") == TASK.system
    assert json.loads(opt(argv, "--json-schema")) == Answer.model_json_schema()
    assert opt(argv, "--tools") == ""  # a text task gets no tools
    assert all(f in argv for f in SLIM_FLAGS) and "--bare" not in argv  # --bare would ignore the subscription login
    assert call["stdin"] == "Prompt text"
    assert Path(call["cwd"]).resolve() == tmp_path.resolve()  # the run folder: the repository (.env) is out of view


def test_a_vision_task_may_read_only_the_run_folder(fake, tmp_path):
    image = tmp_path / "01.jpg"
    image.write_bytes(b"\xff\xd8")
    fake.answer({"envelope": envelope()})
    ClaudeCliProvider(Settings()).run(TASK, "Describe the post.", Answer, images=[image], run_dir=tmp_path)

    (call,) = fake.calls
    argv = call["argv"]
    assert (opt(argv, "--tools"), opt(argv, "--allowedTools"), opt(argv, "--permission-mode")) == \
        ("Read", "Read", "dontAsk")
    assert Path(opt(argv, "--add-dir")).resolve() == tmp_path.resolve()
    assert str(image.resolve()) in call["stdin"]


def test_an_answer_that_misses_the_schema_gets_one_repair_round(fake, tmp_path):
    fake.answer({"envelope": envelope({"country": "Njemačka"})}, {"envelope": envelope()})
    result = ClaudeCliProvider(Settings()).run(TASK, "Prompt", Answer, run_dir=tmp_path)

    assert result.parsed == Answer(**ANSWER) and result.attempts == 2
    first, second = fake.calls
    assert "<validation_error>" not in first["stdin"]
    assert "<validation_error>" in second["stdin"] and "quote" in second["stdin"]  # names the missing field


def test_a_second_schema_miss_is_an_error(fake, tmp_path):
    fake.answer({"envelope": envelope({"country": "Njemačka"})})
    with pytest.raises(ProviderError, match="schema validation"):
        ClaudeCliProvider(Settings()).run(TASK, "Prompt", Answer, run_dir=tmp_path)
    assert len(fake.calls) == 2


def test_cli_errors_are_retried_then_reported(fake, tmp_path):
    fake.answer({"envelope": envelope(is_error=True, subtype="error_during_execution", result="API Error: 529 overloaded")})
    with pytest.raises(ProviderError, match=r"failed after 3 attempts.*overloaded"):
        ClaudeCliProvider(Settings(retries=2)).run(TASK, "Prompt", Answer, run_dir=tmp_path)
    assert len(fake.calls) == 3


def test_output_that_is_not_json_is_retried(fake, tmp_path):
    fake.answer({"stdout": "Error: something went wrong", "exit": 1}, {"envelope": envelope()})
    assert ClaudeCliProvider(Settings()).run(TASK, "Prompt", Answer, run_dir=tmp_path).attempts == 2


def test_a_timeout_is_retried(fake, tmp_path):
    fake.answer({"sleep": 5, "envelope": envelope()}, {"envelope": envelope()})
    assert ClaudeCliProvider(Settings(timeout_s=1)).run(TASK, "Prompt", Answer, run_dir=tmp_path).attempts == 2


def test_a_refusal_is_reported_and_not_retried(fake, tmp_path):
    fake.answer({"envelope": envelope(stop_reason="refusal", structured_output=None, safety_stops=["policy"])})
    with pytest.raises(ProviderError, match="declined"):
        ClaudeCliProvider(Settings()).run(TASK, "Prompt", Answer, run_dir=tmp_path)
    assert len(fake.calls) == 1


def test_inside_a_claude_code_session_it_refuses_to_start(fake, monkeypatch):
    monkeypatch.setenv("CLAUDECODE", "1")
    with pytest.raises(ProviderError, match="nested sessions"):
        ClaudeCliProvider(Settings())
    assert fake.calls == []


def test_without_the_cli_it_says_so(tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", str(tmp_path))  # an empty folder
    monkeypatch.delenv("CLAUDECODE", raising=False)
    with pytest.raises(ProviderError, match="not found"):
        ClaudeCliProvider(Settings())


@pytest.mark.parametrize(("env", "expected"), [
    ({"structured_output": {"a": 1}, "result": '{"a": 2}'}, {"a": 1}),  # the dedicated field wins
    ({"result": '```json\n{"a": 3}\n```'}, {"a": 3}),  # JSON text in a fence
    ({"result": {"a": 4}}, {"a": 4}),
])
def test_the_structured_answer_is_found(env, expected):
    assert extract_structured(env) == expected


def test_no_structured_answer_is_an_error():
    with pytest.raises(ProviderError, match="No structured output"):
        extract_structured({"result": "Sorry, no JSON here."})
