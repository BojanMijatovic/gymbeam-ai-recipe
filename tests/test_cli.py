"""The command line parses: every command's --help, where typer resolves the type of each option (a bad annotation
fails here), and the argument check of `recipe run`. No run is started."""

from __future__ import annotations

import pytest
from typer.testing import CliRunner

from recipe.cli import app

COMMANDS = [[], ["brief"], ["run"], ["approve"], ["status"], ["deliver"], ["add-fact"], ["app"],
            ["learn"], ["learn", "propose"], ["learn", "apply"], ["learn", "revalidate"]]


@pytest.mark.parametrize("cmd", COMMANDS, ids=lambda c: " ".join(c) or "recipe")
def test_help(cmd):
    result = CliRunner().invoke(app, [*cmd, "--help"])
    assert result.exit_code == 0, result.output
    assert "Usage" in result.output


def test_run_needs_exactly_one_of_brief_or_run():
    for args in ([], ["--brief", "inputs/gymbeam-hr/brief.yaml", "--run", "runs/x"]):
        result = CliRunner().invoke(app, ["run", *args])
        assert result.exit_code == 1 and "exactly one of --brief" in result.output, args


def test_run_rejects_an_unknown_phase():
    result = CliRunner().invoke(app, ["run", "--run", "runs/x", "--from", "render"])
    assert result.exit_code == 1 and "--from must be one of" in result.output


def test_broken_relative_links_are_found(tmp_path):
    from tools.check import broken_links

    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "real.md").write_text("# Real\n", encoding="utf-8")
    page = tmp_path / "README.md"
    page.write_text("[ok](docs/real.md#part) ![img](docs/missing.png) [web](https://example.com) [anchor](#top)\n"
                    "```\n[in code](nowhere.md)\n```\n[gone](docs/gone.md)\n", encoding="utf-8")
    assert broken_links([page], tmp_path) == ["README.md: docs/missing.png", "README.md: docs/gone.md"]


def test_outside_git_the_link_check_reads_the_projects_docs_not_its_dependencies(tmp_path):
    """In the unpacked ZIP, after `pnpm install`, web/node_modules holds thousands of third-party READMEs."""
    from tools.check import markdown_files

    for name in ("README.md", "docs/a.md", "web/node_modules/pkg/README.md", ".venv/lib/x.md", "web/.next/y.md"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("# x\n", encoding="utf-8")
    assert sorted(str(p.relative_to(tmp_path)) for p in markdown_files(tmp_path)) == ["README.md", "docs/a.md"]


def test_gmail_blocked_file_types_are_found(tmp_path):
    """The ZIP goes by e-mail and Gmail refuses .js/.mjs (and more) even inside a ZIP (docs/15_web_app.md)."""
    from tools.package import blocked_files

    for name in ("web/next.config.ts", "web/page.tsx", "web/postcss.config.mjs", "web/out/app.js", "tool.EXE"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("x", encoding="utf-8")
    assert blocked_files(tmp_path.rglob("*"), tmp_path) == ["tool.EXE", "web/out/app.js", "web/postcss.config.mjs"]


def test_the_app_serves_health_and_no_ui_route_shadows_the_api():
    from fastapi.testclient import TestClient

    from recipe.api.app import create_app

    body = TestClient(create_app(), base_url="http://127.0.0.1").get("/api/health").json()
    assert {"provider", "claude_on_path", "nested_session", "ui_built", "demo_available", "active_run"} <= set(body)
    assert body["demo_available"] is True and body["active_run"] is None
