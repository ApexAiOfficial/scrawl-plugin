"""Publishing hygiene: nothing private, reserved example hosts only, and CI that stays on hosted runners."""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys

import pytest
from conftest import ROOT

#: Hosts a published file may link to: documentation, the project's own homes, and reserved example names.
LINK_HOSTS = {
    "github.com", "json.schemastore.org", "keepachangelog.com", "semver.org", "www.apache.org",
    "code.claude.com", "claude.com", "claude.ai", "developers.openai.com", "platform.openai.com",
    "learn.chatgpt.com", "chatgpt.com", "help.openai.com", "modelcontextprotocol.io", "agentskills.io",
    "apexaiofficial.com",
}
RESERVED = re.compile(r"^(?:[a-z0-9-]+\.)*(?:example|test|localhost)$|^127\.0\.0\.1$|^\[::1\]$")


def _published_files() -> list:
    try:
        listed = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
                                capture_output=True, text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):           # not a git checkout: every regular file
        return [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts]
    return [ROOT / name for name in listed if (ROOT / name).is_file()]


#: sha256 digests of the private names no published file may carry: the backend's package and distribution
#: names and its repository's name. Digests, so this file does not spell them either.
PRIVATE_NAMES = {
    "a4cf3fff09feea726ad2d2db0a7006898b7e356eff911f07e5422fd59b3d6e4b",
    "4f0b08d08dbea4d091d6106d6df82ac922d39614adeb649dd8a0613da3cb517f",
    "dbb09758b91e21a9fff3745487cba774025f3d0b10767990d9ca656730ff35c1",
    "b9d11124513d724f0baee07ea64e341695dd5df465b90e6dc26d6831359536ad",
}
#: sha256 digests of the private repositories (``owner/name``, lower case) no published file may link to.
PRIVATE_REPOSITORIES = {"8909a2c321356cd23594a458e6881cea7dd0c18437c0b4ccc80feae3b1ba5e8b"}


def _digest(name: str) -> str:
    return hashlib.sha256(name.encode()).hexdigest()


def _compound_names(text: str):
    """Every run of two or more words joined by ``-`` or ``_`` in ``text``, lower case."""

    for token in re.findall(r"[a-z0-9]+(?:[-_][a-z0-9]+)+", text.lower()):
        parts = re.split(r"([-_])", token)
        words, joins = parts[0::2], parts[1::2]
        for start in range(len(words) - 1):
            name = words[start]
            for end in range(start + 1, len(words)):
                name += joins[end - 1] + words[end]
                yield name


def _private_names(text: str) -> list:
    found = [name for name in _compound_names(text) if _digest(name) in PRIVATE_NAMES]
    for slug in re.findall(r"github\.com[/:]([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)", text):
        slug = slug.lower().removesuffix(".git")
        if _digest(slug) in PRIVATE_REPOSITORIES:
            found.append(slug)
    return found


FILES = [p for p in _published_files() if p.suffix in {".md", ".json", ".py", ".yml", ".yaml", ".svg", ""}
         and p.name not in ("mcp_tools.json", "LICENSE")]


@pytest.mark.parametrize("path", FILES, ids=lambda p: str(p.relative_to(ROOT)))
def test_nothing_private(path) -> None:
    text = path.read_text(encoding="utf-8")
    patterns = {
        "home directory": r"/home/[a-z]|/Users/[A-Za-z]|[A-Z]:\\Users\\",
        "internal decision id": r"\b(?:OD|ADR|BR)-\d|\bK\d{1,2}\b",
        "private address": r"\badmin@",
    }
    for label, pattern in patterns.items():
        match = re.search(pattern, text)
        assert not match, f"{path.relative_to(ROOT)}: {label}: {match.group(0)!r}"
    names = _private_names(text)
    assert not names, f"{path.relative_to(ROOT)}: a private backend or repository name ({len(names)} found)"


def test_the_private_name_check_finds_what_it_must(monkeypatch) -> None:
    """The scanner finds a listed name inside a longer one and in a repository link (a public name
    stands in for the private ones), and the lists hold sha256 digests only."""

    assert all(re.fullmatch(r"[0-9a-f]{64}", d) for d in PRIVATE_NAMES | PRIVATE_REPOSITORIES)
    monkeypatch.setattr(sys.modules[__name__], "PRIVATE_NAMES", {_digest("scrawl-plugin")})
    monkeypatch.setattr(sys.modules[__name__], "PRIVATE_REPOSITORIES", {_digest("apexaiofficial/scrawl-plugin")})
    assert _private_names("the apexai-scrawl-plugin-v2 build") == ["scrawl-plugin"]
    assert _private_names("https://github.com/ApexAiOfficial/scrawl-plugin.git") == [
        "scrawl-plugin", "apexaiofficial/scrawl-plugin"]
    assert _private_names("the public scrawl-sdk and apex_scrapy_status") == []


@pytest.mark.parametrize("path", FILES, ids=lambda p: str(p.relative_to(ROOT)))
def test_only_reserved_or_documentation_hosts(path) -> None:
    text = path.read_text(encoding="utf-8")
    for netloc in re.findall(r"https?://([^/\s\"'`)<>\]]+(?:\])?)", text):
        host = re.sub(r":\d+$", "", netloc).lower()
        if "{" in host or "$" in host or host in ("www.w3.org",):        # placeholders; the SVG namespace
            continue
        assert host in LINK_HOSTS or RESERVED.match(host), f"{path.relative_to(ROOT)}: {netloc}"


def test_ci_runs_on_github_hosted_runners_only() -> None:
    for workflow in (ROOT / ".github" / "workflows").glob("*.yml"):
        text = workflow.read_text(encoding="utf-8")
        runners = re.findall(r"runs-on:\s*(.+)", text)
        assert runners and set(runners) == {"ubuntu-latest"}, f"{workflow.name}: {runners}"
        assert "permissions:\n  contents: read" in text, workflow.name


def test_no_secrets_or_local_state_are_tracked() -> None:
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for pattern in (".env", ".venv/", "__pycache__/", ".DS_Store"):
        assert pattern in ignored
    placeholder = re.compile(r"^(?:\$\{[^}]+\}|<[^>]+>|\.\.\.|…|\$[A-Z_]+|\"\$[A-Z_]+\")$")
    for path in FILES:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"\bsk_(?:live|test)_[A-Za-z0-9]{8,}", text), path
        for value in re.findall(r"Bearer ([^\s\"'`]+)", text):     # a literal token, not a placeholder
            literal = len(value) >= 12 and re.fullmatch(r"[A-Za-z0-9._~+/=-]+", value)
            assert not literal or placeholder.match(value), f"{path.name}: Bearer {value}"
        for value in re.findall(r"\bSCRAWL_(?:AI_)?API_KEY=([A-Za-z0-9._~+/=-]{8,})", text):
            assert value in ("probe-key", "scrawl-ci-probe-key"), f"{path.name}: SCRAWL_API_KEY={value}"
        for run in re.findall(r"[A-Za-z0-9_\-]{40,}", text):
            assert not re.fullmatch(r"(?=.*[A-Z])(?=.*[a-z])(?=.*\d)[A-Za-z0-9_\-]+", run) or "_" in run.strip("_"), (
                f"{path.name}: a long random-looking string")



@pytest.mark.parametrize("path", FILES, ids=lambda p: str(p.relative_to(ROOT)))
def test_the_cli_is_never_installed_from_an_unowned_package_name(path) -> None:
    """``scrawl`` on PyPI is an unrelated project and ``scrawl-sdk`` is not published there yet."""
    text = path.read_text(encoding="utf-8")
    match = re.search(r"\bpipx? install (?:-\S+ )*[\"']?scrawl(?:-sdk)?(?:[\"'\s`]|$)", text, re.M)
    assert not match, f"{path.relative_to(ROOT)}: {match.group(0)!r}"
