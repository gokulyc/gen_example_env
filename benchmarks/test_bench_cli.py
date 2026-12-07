"""End-to-end CodSpeed benchmark of the CLI: argument parsing, file read, render, file write."""

from typer.testing import CliRunner

from gen_example_env.cli import app

ENV = """\
# Database
DB_HOST=localhost
DB_PORT=5432
DB_PASSWORD='p@ss word'

export DEBUG=true
API_KEY="abc123" # from the dashboard
REDIS_URL=redis://localhost:6379/0
"""


def test_cli_write_file(benchmark, tmp_path):
    env = tmp_path / ".env"
    env.write_text(ENV * 50, encoding="utf-8")
    out = tmp_path / ".env.example"
    runner = CliRunner()
    args = [str(env), "-o", str(out), "-m", "keep-safe", "--force"]

    result = benchmark(runner.invoke, app, args)
    assert result.exit_code == 0, result.output
    assert out.is_file()
