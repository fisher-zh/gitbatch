from click.testing import CliRunner

import gitbatch
from gitbatch.cli import cli


def test_package_imports():
    assert gitbatch.__version__ == "0.1.0"


def test_cli_runner_available():
    result = CliRunner().invoke(cli, ["--help"])

    assert result.exit_code == 0
    assert "Usage" in result.output
