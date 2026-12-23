from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "mdcheck.py"
spec = importlib.util.spec_from_file_location("mdcheck", SCRIPT)
mdcheck = importlib.util.module_from_spec(spec)
sys.modules["mdcheck"] = mdcheck
spec.loader.exec_module(mdcheck)


def found(tmp_path: Path, text: str, root: Path | None = None) -> list[tuple[int, str]]:
    path = tmp_path / "doc.md"
    path.write_bytes(text.encode("utf-8"))
    return [(f.line, f.check) for f in mdcheck.Checker(root).check(path)]


def test_clean_document_has_no_findings(tmp_path: Path) -> None:
    (tmp_path / "other.md").write_text("# Other\n\n## Part two\n", encoding="utf-8")
    (tmp_path / "my file.txt").write_text("x", encoding="utf-8")
    text = ("---\ntitle: x\n---\n# Title\n\n## Use `a_b` (now)\n\n[self](#use-a_b-now) [other](other.md#part-two)\n"
            "[space](my%20file.txt) [angle](<my file.txt> \"t\") [web](https://example.com/#x) [dir](.)\n\n"
            "| a | b |\n|---|:-:|\n| 1 | x \\| y |\n\nhard break  \nnext\n")
    assert found(tmp_path, text) == []


@pytest.mark.parametrize("text, expected", [
    ("[a](gone.md)\n", [(1, "broken-link")]),
    ("![a](gone.png)\n", [(1, "broken-link")]),
    ("[![i](gone.png)](gone.md)\n", [(1, "broken-link"), (1, "broken-link")]),
    ("[a][r]\n\n[r]: gone.md\n", [(3, "broken-link")]),
    ("[a](Z:/x/y.md)\n", [(1, "broken-link")]),
    ("# T\n\n[a](#nope)\n", [(3, "broken-anchor")]),
    ("# T\n\n### Deep\n", [(3, "heading-jump")]),
    ("# T\n\n## A\n\n## a\n", [(5, "duplicate-heading")]),
    ("Title\n=====\n\n### Deep\n", [(4, "heading-jump")]),
    ("# T\n\n```text\n[a](gone.md)\n", [(3, "unclosed-fence")]),
    ("````\n```\n````\n[a](gone.md)\n", [(4, "broken-link")]),
    ("| a | b |\n|---|---|\n| 1 |\n| 1 | 2 | 3 |\n", [(3, "table-columns"), (4, "table-columns")]),
    ("| a | b | c |\n|---|---|\n", [(1, "table-columns")]),
    ("| a | b |\n|---|---|\n| `x|y` | 2 |\n", [(3, "table-columns")]),
    ("text \n", [(1, "trailing-whitespace")]),
    ("text\t\n   \n", [(1, "trailing-whitespace"), (2, "trailing-whitespace")]),
])
def test_defects_are_reported(tmp_path: Path, text: str, expected: list[tuple[int, str]]) -> None:
    assert found(tmp_path, text) == expected


@pytest.mark.parametrize("text", [
    "`[a](gone.md)`\n",
    "```\n[a](gone.md) \n# x\n### y\n```\n",
    "<!-- [a](gone.md)\n### x\n-->\n",
    "- item\n\n  ```\n  [a](gone.md)\n  ```\n",
    "[a](/site/path)\n",
    "[t](#top) [m](mailto:someone@example.com)\n",
    "<a id=\"here\"></a>\n\n[a](#here)\n",
    "text\n\n---\n\ntext\n",
    "# T\r\n\r\n[a](#t)\r\n",
    "# A\n\n# A-1\n\n[x](#a-1)\n",
])
def test_valid_markdown_is_not_reported(tmp_path: Path, text: str) -> None:
    assert found(tmp_path, text) == []


def test_repeated_heading_gets_numbered_anchor(tmp_path: Path) -> None:
    assert found(tmp_path, "# T\n\n## A\n\n## A\n\n[x](#a-1) [y](#a-2)\n") == [
        (5, "duplicate-heading"), (7, "broken-anchor")]


def test_anchor_in_other_file_is_checked(tmp_path: Path) -> None:
    (tmp_path / "other.md").write_text("# Other\n", encoding="utf-8")
    assert found(tmp_path, "[a](other.md#other) [b](other.md#gone)\n") == [(1, "broken-anchor")]


def test_letter_case_mismatch_is_never_accepted(tmp_path: Path) -> None:
    (tmp_path / "Guide.md").write_text("# G\n", encoding="utf-8")
    [(line, check)] = found(tmp_path, "[a](guide.md)\n")
    assert line == 1 and check in ("link-case", "broken-link")  # depends on the file system


def test_root_resolves_leading_slash(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text("# A\n", encoding="utf-8")
    assert found(tmp_path, "[a](/a.md) [b](/b.md)\n", root=tmp_path) == [(1, "broken-link")]


def test_invalid_utf8_is_a_finding(tmp_path: Path) -> None:
    path = tmp_path / "bad.md"
    path.write_bytes(b"# \xff\xfe\n")
    assert [f.check for f in mdcheck.Checker().check(path)] == ["encoding"]


def run(*args: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8")


def test_cli_exit_codes_and_json(tmp_path: Path) -> None:
    good, bad = tmp_path / "good.md", tmp_path / "bad.md"
    good.write_text("# T\n", encoding="utf-8")
    bad.write_text("# T\n\n### X\n", encoding="utf-8")
    before = bad.read_bytes()
    assert run(good).returncode == 0
    result = run(tmp_path, "--json")
    report = json.loads(result.stdout)
    assert result.returncode == 1
    assert report["files_checked"] == 2
    assert [(f["line"], f["check"]) for f in report["findings"]] == [(3, "heading-jump")]
    assert run(tmp_path, "--ignore", "heading-jump").returncode == 0
    assert run(tmp_path / "none.md").returncode == 2
    assert run().returncode == 2
    assert bad.read_bytes() == before
