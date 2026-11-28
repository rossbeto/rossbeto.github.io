"""`data/projects.yml`: the synced sources."""

from pathlib import Path

import pytest

from portfolio.projects.model import LocalSource
from portfolio.projects.sources import SourceError, bump_ref, load_sources

SHA = "0123456789abcdef0123456789abcdef01234567"
ENTRY = f"""sources:
  - slug: lab
    repo: me/lab
    ref: {SHA}  # pinned
    media: [docs/media/demo.gif]
    meta: {{summary: One line., stage: active, kind: lab, tags: [django]}}
"""


def _write(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "projects.yml"
    path.write_text(text)
    return path


def test_loads_a_source(tmp_path: Path) -> None:
    [source] = load_sources(_write(tmp_path, ENTRY))
    assert source.page == "projects/lab.md"
    assert source.asset("docs/media/demo.gif") == "assets/projects/lab/demo.gif"
    assert source.card == "docs/portfolio-card.md"


@pytest.mark.parametrize("text", ["sources: []\n", "", "# nothing yet\n"])
def test_empty_is_nothing_to_sync(tmp_path: Path, text: str) -> None:
    assert load_sources(_write(tmp_path, text)) == []


def test_no_file_is_nothing_to_sync(tmp_path: Path) -> None:
    assert load_sources(tmp_path / "missing.yml") == []


@pytest.mark.parametrize(
    ("text", "error"),
    [
        ("projects: []\n", "one key, `sources`"),
        ("- a\n", "one key"),
        (ENTRY.replace(SHA, "main"), r"(?s)sources\[0\].*ref"),
        (ENTRY.replace("docs/media/demo.gif", "../secret.gif"), "without '..'"),
        (ENTRY.replace("docs/media/demo.gif", "/etc/x"), "without '..'"),
        (ENTRY.replace("[docs/media/demo.gif]", "[a/demo.gif, b/demo.gif]"), "share a file name"),
        (ENTRY.replace("repo: me/lab", "repo: https://github.com/me/lab"), "repo"),
        (ENTRY + ENTRY.replace("sources:\n", ""), "duplicate slugs"),
    ],
)
def test_invalid_sources_are_refused(tmp_path: Path, text: str, error: str) -> None:
    with pytest.raises(SourceError, match=error):
        load_sources(_write(tmp_path, text))


def test_bump_keeps_comments(tmp_path: Path) -> None:
    path = _write(tmp_path, ENTRY)
    new = "f" * 40
    bump_ref(path, SHA, new)
    assert f"ref: {new}  # pinned" in path.read_text()
    with pytest.raises(SourceError, match="exactly once"):
        bump_ref(path, SHA, new)


LOCAL = """sources:
  - slug: lab
    mode: local
    repo: me/lab
    media: [media/demo.gif]
    meta: {summary: One line., stage: active, kind: lab, tags: [django]}
"""


def test_loads_a_local_source(tmp_path: Path) -> None:
    [source] = load_sources(_write(tmp_path, LOCAL))
    assert isinstance(source, LocalSource)
    assert source.origin == "data/projects/lab/portfolio-card.md"
    assert source.asset("media/demo.gif") == "assets/projects/lab/demo.gif"
    assert source.public is False


@pytest.mark.parametrize(
    ("text", "error"),
    [
        (LOCAL.replace("mode: local", "mode: ftp"), "ftp"),
        (LOCAL.replace("mode: local", f"mode: local\n    ref: {SHA}"), "ref"),
        (ENTRY.replace(f"ref: {SHA}  # pinned", "branch: main"), "branch"),
    ],
)
def test_modes_keep_their_own_fields(tmp_path: Path, text: str, error: str) -> None:
    with pytest.raises(SourceError, match=error):
        load_sources(_write(tmp_path, text))
