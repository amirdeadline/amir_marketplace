"""Tests for scripts/datacheck.py, run as a subprocess the way an agent runs it."""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "datacheck.py"
HAS_YAML = importlib.util.find_spec("yaml") is not None


def run(*args: object) -> tuple[int, dict]:
    done = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, encoding="utf-8", timeout=60)
    assert done.stdout, done.stderr
    return done.returncode, json.loads(done.stdout)


def write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8", newline="")
    return path


def checks(result: dict) -> set[str]:
    return {item["check"] for item in result["findings"]["items"]}


# validate

def test_validate_accepts_clean_csv(tmp_path: Path) -> None:
    code, result = run("validate", write(tmp_path / "a.csv", 'id,note\n1,"two\nlines"\n2,x\n'))
    assert code == 0 and result["valid"] and result["rows"] == 2 and result["columns"] == 2


def test_unicode_line_separator_stays_inside_a_cell(tmp_path: Path) -> None:
    code, result = run("validate", write(tmp_path / "a.csv", "id,note\r\n1,a\u2028b\r\n2,c\r\n"))
    assert code == 0 and result["rows"] == 2


def test_validate_reports_line_of_wrong_field_count(tmp_path: Path) -> None:
    code, result = run("validate", write(tmp_path / "a.csv", "id,name\n1,a\n2,b,extra\n\n3\n"))
    found = [(i["check"], i["line"]) for i in result["findings"]["items"]]
    assert code == 1
    assert found == [("field-count", 3), ("blank-row", 4), ("field-count", 5)]


def test_validate_reports_bad_headers_and_unclosed_quote(tmp_path: Path) -> None:
    code, result = run("validate", write(tmp_path / "a.csv", 'id,id,\n1,2,"open\n'))
    assert code == 1
    assert checks(result) == {"duplicate-header", "empty-header", "parse"}


def test_validate_flags_type_outlier_and_can_hide_value(tmp_path: Path) -> None:
    path = write(tmp_path / "a.csv", "n\n" + "".join(f"{i}\n" for i in range(1, 20)) + "oops\n")
    code, result = run("validate", path)
    item = result["findings"]["items"][0]
    assert code == 1 and item["check"] == "type-outlier" and item["line"] == 21 and "oops" in item["message"]
    assert "oops" not in json.dumps(run("validate", path, "--no-values")[1])


def test_validate_output_is_bounded(tmp_path: Path) -> None:
    code, result = run("validate", write(tmp_path / "a.csv", "a,b\n" + "1\n" * 500), "--limit", 5)
    assert code == 1
    assert result["findings"]["count"] == 500 and len(result["findings"]["items"]) == 5 and result["findings"]["truncated"]


def test_validate_json_position_duplicate_key_and_nan(tmp_path: Path) -> None:
    code, result = run("validate", write(tmp_path / "a.json", '{\n "a": 1,\n}'))
    assert code == 1 and re.search(r"line [23] column \d+", result["findings"]["items"][0]["message"])
    code, result = run("validate", write(tmp_path / "b.json", '{"a": 1, "a": 2}'))
    assert code == 1 and checks(result) == {"duplicate-key"}
    code, result = run("validate", write(tmp_path / "c.json", '{"a": NaN}'))
    assert code == 1 and "NaN" in result["findings"]["items"][0]["message"]


@pytest.mark.skipif(not HAS_YAML, reason="PyYAML not installed")
def test_validate_yaml(tmp_path: Path) -> None:
    assert run("validate", write(tmp_path / "a.yaml", "a: 1\nb: [1, 2]\n"))[0] == 0
    code, result = run("validate", write(tmp_path / "b.yaml", "a: [1, 2\nb: 3\n"))
    assert code == 1 and "line 2" in result["findings"]["items"][0]["message"]


@pytest.mark.skipif(not HAS_YAML, reason="PyYAML not installed")
def test_yaml_alias_expansion_is_bounded(tmp_path: Path) -> None:
    text = "a0: &a0 [x, x, x, x, x, x, x, x, x, x]\n"
    text += "".join(f"a{i}: &a{i} [{', '.join([f'*a{i - 1}'] * 10)}]\n" for i in range(1, 9))
    code, result = run("schema", write(tmp_path / "a.yaml", text))
    assert code == 1 and "alias expansion" in result["error"]


def test_yaml_without_pyyaml_gives_clear_message(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                                 capsys: pytest.CaptureFixture[str]) -> None:
    spec = importlib.util.spec_from_file_location("datacheck", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setitem(sys.modules, "yaml", None)
    code = module.main(["validate", str(write(tmp_path / "a.yaml", "a: 1\n"))])
    assert code == 2 and "PyYAML" in json.loads(capsys.readouterr().out)["error"]


# schema

def test_schema_csv_types(tmp_path: Path) -> None:
    text = "zip,qty,price,ok,day,at,mix,none\n00123,1,1.5,true,2024-01-31,2024-01-31T10:00:00Z,1,\n00456,,2,FALSE,2024-02-01,2024-02-01 11:00,x,\n"
    code, result = run("schema", write(tmp_path / "a.csv", text))
    types = {c["name"]: c["type"] for c in result["columns"]}
    assert code == 0
    assert types == {"zip": "string", "qty": "integer", "price": "number", "ok": "boolean", "day": "date",
                     "at": "datetime", "mix": "string", "none": "unknown"}
    assert {c["name"] for c in result["columns"] if c["nullable"]} == {"qty", "none"}


def test_schema_json_required_and_unions(tmp_path: Path) -> None:
    code, result = run("schema", write(tmp_path / "a.json", '[{"id": 1, "v": 1}, {"id": 2, "v": 2.5, "t": null}]'))
    items = result["schema"]["items"]
    assert code == 0 and result["schema"]["type"] == "array"
    assert items["required"] == ["id", "v"]
    assert items["properties"] == {"id": {"type": "integer"}, "v": {"type": "number"}, "t": {"type": "null"}}


def test_schema_refuses_ragged_csv(tmp_path: Path) -> None:
    code, result = run("schema", write(tmp_path / "a.csv", "a,b\n1\n"))
    assert code == 1 and "line 2" in result["error"]


# diff

def test_diff_csv_by_key_ignores_row_order(tmp_path: Path) -> None:
    old = write(tmp_path / "old.csv", "id,name\n1,a\n2,b\n3,c\n")
    assert run("diff", old, write(tmp_path / "same.csv", "id,name\n3,c\n1,a\n2,b\n"), "--key", "id")[0] == 0
    code, result = run("diff", old, write(tmp_path / "new.csv", "id,name,x\n1,a,\n2,B,\n4,d,\n"), "--key", "id")
    assert code == 1
    assert result["added"]["items"] == [["4"]] and result["removed"]["items"] == [["3"]]
    assert result["changed"]["items"] == [{"key": ["2"], "columns": {"name": ["b", "B"]}}]
    assert result["columns"] == {"added": ["x"], "removed": []}


def test_diff_csv_key_errors(tmp_path: Path) -> None:
    path = write(tmp_path / "a.csv", "id,name\n1,a\n1,b\n")
    assert run("diff", path, path)[0] == 2
    assert run("diff", path, path, "--key", "nope")[0] == 2
    code, result = run("diff", path, path, "--key", "id")
    assert code == 1 and "not unique" in result["error"]
    assert run("diff", path, path, "--key", "id,name")[0] == 0


def test_diff_json_structure(tmp_path: Path) -> None:
    old = write(tmp_path / "old.json", '{"a": 1, "b": {"c/d": [1, 2]}, "t": 1, "gone": 0}')
    new = write(tmp_path / "new.json", '{"b": {"c/d": [1, 3, 4]}, "a": 1.0, "t": true}')
    code, result = run("diff", old, new)
    changes = {(i["path"], i["change"]) for i in result["changes"]["items"]}
    assert code == 1
    assert changes == {("/b/c~1d/1", "changed"), ("/b/c~1d/2", "added"), ("/t", "type-changed"), ("/gone", "removed")}
    assert run("diff", old, old)[0] == 0


def test_diff_no_values_hides_data(tmp_path: Path) -> None:
    old = write(tmp_path / "old.csv", "id,name\nkey-one,alpha\n")
    new = write(tmp_path / "new.csv", "id,name\nkey-one,beta\n")
    text = json.dumps(run("diff", old, new, "--key", "id", "--no-values")[1])
    assert "name" in text and not any(word in text for word in ("key-one", "alpha", "beta"))


# summary

def test_summary_csv(tmp_path: Path) -> None:
    code, result = run("summary", write(tmp_path / "a.csv", "id,v\n1,10\n2,\n3,20\n4,20\n"))
    columns = {c["name"]: c for c in result["columns"]}
    assert code == 0 and result["rows"] == 4
    assert columns["v"] == {"name": "v", "nulls": 1, "unique": 2, "numeric": {"count": 3, "min": 10, "max": 20, "mean": 16.666667}}


def test_summary_json_records(tmp_path: Path) -> None:
    code, result = run("summary", write(tmp_path / "a.json", '[{"a": 1, "b": "x"}, {"a": null}, {"a": 3, "b": "x"}]'))
    columns = {c["name"]: c for c in result["columns"]}
    assert code == 0 and columns["a"]["nulls"] == 1 and columns["a"]["numeric"]["mean"] == 2
    assert columns["b"] == {"name": "b", "nulls": 1, "unique": 1}
    assert run("summary", write(tmp_path / "b.json", '{"a": 1}'))[0] == 1


# general

def test_missing_file_and_unknown_format_are_usage_errors(tmp_path: Path) -> None:
    assert run("validate", tmp_path / "none.csv")[0] == 2
    assert run("validate", write(tmp_path / "a.dat", "x"))[0] == 2


def test_utf16_without_bom_is_reported(tmp_path: Path) -> None:
    path = tmp_path / "wide.csv"
    path.write_bytes("a,b\n1,2\n".encode("utf-16-le"))
    code, result = run("summary", path, "--encoding", "utf-16")
    assert code == 1 and "utf-16" in result["error"]
    assert run("summary", path, "--encoding", "utf-16-le")[0] == 0


def test_wrong_encoding_is_reported(tmp_path: Path) -> None:
    path = tmp_path / "a.csv"
    path.write_bytes(b"name\ncaf\xe9\n")
    assert run("summary", path)[0] == 1
    assert run("summary", path, "--encoding", "latin-1")[0] == 0


def test_inputs_are_never_modified(tmp_path: Path) -> None:
    path = write(tmp_path / "a.csv", "id,v\n1,2\n")
    before = (path.read_bytes(), path.stat().st_mtime_ns)
    for command in (["validate", path], ["schema", path], ["summary", path], ["diff", path, path, "--key", "id"]):
        assert run(*command)[0] == 0
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before
    assert [p.name for p in tmp_path.iterdir()] == ["a.csv"]
