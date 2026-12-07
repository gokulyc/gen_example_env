"""CodSpeed benchmarks for parsing and rendering .env files.

Run with ``just bench`` (``uv run pytest benchmarks --codspeed``). Without ``--codspeed``
each benchmark runs once as a plain test.
"""

import pytest

from gen_example_env.core import (
    Mode,
    generate_example,
    looks_secret,
    parse_env_lines,
    render_example,
)

# A realistic block of a .env file: comments, blank lines, exports, quoted values,
# inline comments, URLs with '#', secret-looking and plain keys.
BLOCK = """\
# Database
DB_HOST=localhost
DB_PORT=5432
DB_USER=app
DB_PASSWORD='p@ss word'
DATABASE_URL=postgres://app:secret@localhost:5432/app#primary

# Services
export DEBUG=true
export LOG_LEVEL=info  # verbose in dev
API_KEY="abc123" # from the dashboard
STRIPE_SECRET_KEY=sk_test_0123456789abcdef
GITHUB_TOKEN = ghp_0123456789abcdefghijklmnopqrstuvwxyz
REDIS_URL=redis://localhost:6379/0
FEATURE_FLAGS="new_ui,beta_search,dark_mode"
NOT AN ASSIGNMENT
EMPTY=
"""

SMALL = BLOCK
LARGE = BLOCK * 500  # ~9k lines, a very large .env file

SIZES = {"small": SMALL, "large": LARGE}
MODES = [mode.value for mode in Mode]


@pytest.mark.parametrize("size", SIZES)
@pytest.mark.parametrize("mode", MODES)
def test_generate_example(benchmark, size, mode):
    text = SIZES[size]
    result = benchmark(generate_example, text, mode=Mode(mode))
    assert result.count("\n") == len(text.splitlines())


@pytest.mark.parametrize("size", SIZES)
def test_parse_env_lines(benchmark, size):
    text = SIZES[size]
    lines = benchmark(parse_env_lines, text)
    assert len(lines) == len(text.splitlines())


@pytest.mark.parametrize("mode", MODES)
def test_render_example_large(benchmark, mode):
    lines = parse_env_lines(LARGE)
    result = benchmark(render_example, lines, mode=Mode(mode))
    assert result.count("\n") == len(lines)


def test_looks_secret_large(benchmark):
    assignments = [line for line in parse_env_lines(LARGE) if line.is_assignment]

    def count_secrets():
        return sum(1 for line in assignments if looks_secret(line))

    assert 0 < benchmark(count_secrets) < len(assignments)
