import json

import pytest

from ntm_mesh.cli import main


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        (["versions"], ["library:", "core:", "communication:"]),
        (["version-details", "communication"], ["الإصدار", "heartbeat"]),
        (["commands"], ["ntm-mesh versions", "ntm-mesh commands", "يعرض"]),
    ],
)
def test_cli_release_and_command_output(monkeypatch, capsys, command, expected):
    monkeypatch.setattr("sys.argv", ["ntm-mesh", *command])

    main()

    output = capsys.readouterr().out
    for text in expected:
        assert text in output


def test_cli_core_status_is_json(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["ntm-mesh", "core-status"])

    main()

    assert json.loads(capsys.readouterr().out) == {"running": False, "branches": {}}
