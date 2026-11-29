"""The command line parses: every command's --help, where typer resolves the type of each option (a bad annotation
fails here), and the argument check of `recipe run`. No run is started."""

from __future__ import annotations

import pytest
from typer.testing import CliRunner

from recipe.cli import app

COMMANDS = [[], ["brief"], ["run"], ["approve"], ["status"], ["deliver"], ["add-fact"],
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
