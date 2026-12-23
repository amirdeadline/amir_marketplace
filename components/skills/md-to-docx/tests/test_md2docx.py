from __future__ import annotations

import importlib.util
import json
import re
import struct
import subprocess
import sys
import zipfile
import zlib
from pathlib import Path

import pytest

docx = pytest.importorskip("docx", reason="python-docx is not installed")
if not hasattr(docx.document.Document, "add_comment"):
    pytest.skip("python-docx 1.2 or newer is required", allow_module_level=True)

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "md2docx.py"
spec = importlib.util.spec_from_file_location("md2docx", SCRIPT)
md2docx = importlib.util.module_from_spec(spec)
sys.modules["md2docx"] = md2docx
spec.loader.exec_module(md2docx)


def convert(tmp_path: Path, text: str, **options: object):
    source, output = tmp_path / "in.md", tmp_path / "out.docx"
    source.write_text(text, encoding="utf-8")
    converter = md2docx.Converter(source, **options)
    report = converter.convert()
    md2docx.save(converter, output)
    return docx.Document(str(output)), report


def body(document) -> list[tuple[str, str]]:
    return [(p.style.name, p.text) for p in document.paragraphs if p.text]


def part(tmp_path: Path, name: str) -> str:
    with zipfile.ZipFile(tmp_path / "out.docx") as archive:
        return archive.read(name).decode("utf-8")


def png(path: Path, width: int = 4, height: int = 2) -> None:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = b"".join(b"\0" + b"\0\0\0" * width for _ in range(height))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def test_blocks_keep_order_style_and_text(tmp_path: Path) -> None:
    document, report = convert(tmp_path, (
        "---\nkey: x\n---\n# Title\n\nsoft\nwrap **bold *both*** `a_b` snake_case_name 2 * 3 * 4\n\nSetext\n---\n\n"
        "- one\n  more\n  - two\n- [x] done\n\n> quoted\n> text\n\n```text\n# not a heading\n  keep\n```\n"))
    assert body(document) == [
        ("Heading 1", "Title"), ("Normal", "soft wrap bold both a_b snake_case_name 2 * 3 * 4"), ("Heading 2", "Setext"),
        ("List Bullet", "one more"), ("List Bullet 2", "two"), ("List Bullet", "\u2612 done"),
        ("Quote", "quoted text"), ("Normal", "# not a heading\n  keep")]
    runs = {run.text: run for run in document.paragraphs[1].runs}
    assert runs["bold "].bold and runs["both"].bold and runs["both"].italic
    assert runs["a_b"].font.name == "Consolas"
    assert document.core_properties.title == "Title"
    assert (report.headings, report.list_items, report.warnings) == (2, 3, [])


def test_each_ordered_list_has_its_own_numbering(tmp_path: Path) -> None:
    document, _ = convert(tmp_path, "1. a\n\n   more\n2. b\n   - x\n3. c\n\ntext\n\n1. d\n\nend\n\n5. e\n")
    numbers = [p._p.pPr.numPr.numId.val for p in document.paragraphs if p.style.name == "List Number"]
    assert numbers[0] == numbers[1] == numbers[2]
    assert len({numbers[0], numbers[3], numbers[4]}) == 3
    assert 'w:startOverride w:val="5"' in part(tmp_path, "word/numbering.xml")


def test_table_cells_alignment_and_escaped_pipe(tmp_path: Path) -> None:
    document, report = convert(tmp_path, "| a | b |\n|---|--:|\n| x \\| y | `c` |\n| only |\n")
    table = document.tables[0]
    assert [[c.text for c in row.cells] for row in table.rows] == [["a", "b"], ["x | y", "c"], ["only", ""]]
    assert table.cell(0, 0).paragraphs[0].runs[0].bold
    assert table.cell(1, 1).paragraphs[0].alignment == docx.enum.text.WD_ALIGN_PARAGRAPH.RIGHT
    assert any("does not have 2 cells" in w for w in report.warnings)


def test_links_and_section_references(tmp_path: Path) -> None:
    _, report = convert(tmp_path, (
        "# T\n\nsee section 2.1, section 2.1.5, version 2.1 and section 9\n\n## 2.1 Deep part\n\n"
        "[a](#21-deep-part) [b](https://example.com) [c][r] [d](other.md) [e](#nope)\n\n[r]: https://example.org\n"))
    xml = part(tmp_path, "word/document.xml")
    assert (report.section_links, report.external_links) == (2, 2)
    assert xml.count('w:anchor="_md_1"') == 2 and 'w:name="_md_1"' in xml
    assert len([w for w in report.warnings if "plain text" in w]) == 2


MARKED = ("# T <<NOTE: on heading>>\n\npara\n\n<<Comment>>first\n\nsecond<<Comment>>\n\n"
          "| a | b |\n|---|---|\n| x <<Screenshot: menu>> | y |\n\n"
          "<<Review|Ann Lee|Wrong value>>\n\n<<Reply|Writer|Fixed>>\n\n"
          "`<<NOTE: literal>>`\n\n```text\n<<NOTE: in code>>\n```\n")


def test_markers_become_threaded_comments(tmp_path: Path) -> None:
    document, report = convert(tmp_path, MARKED, author="Me")
    comments = [(c.author, c.initials, c.text) for c in document.comments]
    assert comments == [("Me", "M", "NOTE: on heading"), ("Me", "M", "first\n\nsecond"), ("Me", "M", "SCREENSHOT: menu"),
                        ("Ann Lee", "AL", "Wrong value"), ("Writer", "W", "Fixed")]
    assert report.markers == report.comments == 5
    text = "\n".join(t for _, t in body(document))
    assert "on heading" not in text and "<<NOTE: literal>>" in text and "<<NOTE: in code>>" in text
    ids = re.findall(r'paraId="(\w+)"', part(tmp_path, "word/comments.xml"))
    extended = part(tmp_path, "word/commentsExtended.xml")
    assert re.findall(r'paraId="(\w+)"', extended) == ids
    assert re.findall(r'paraIdParent="(\w+)"', extended) == [ids[3]]


def test_clean_drops_markers_and_reports_leftovers(tmp_path: Path) -> None:
    document, report = convert(tmp_path, MARKED + "\nTODO check this\n", clean=True)
    assert len(list(document.comments)) == 0 and report.markers == 5
    assert "Wrong value" not in part(tmp_path, "word/document.xml")
    assert [w for w in report.warnings if "TODO" in w]


def test_marker_before_any_text_is_kept(tmp_path: Path) -> None:
    document, _ = convert(tmp_path, "<<NOTE: early>>\n\ntext\n")
    assert [c.text for c in document.comments] == ["NOTE: early"]


def test_images(tmp_path: Path) -> None:
    png(tmp_path / "ok.png")
    png(tmp_path / "wide.png", 3000, 30)
    (tmp_path / "bad.png").write_text("no", encoding="utf-8")
    document, report = convert(tmp_path, (
        "![good](ok.png) ![w](wide.png)\n\n![x](gone.png) ![y](bad.png) ![z](https://example.com/z.png)\n"))
    section = document.sections[0]
    assert report.images == 2 and len(report.warnings) == 3
    assert document.inline_shapes[1].width <= section.page_width - section.left_margin - section.right_margin
    assert "[image: x]" in document.paragraphs[1].text


def test_unsupported_content_is_reported(tmp_path: Path) -> None:
    _, report = convert(tmp_path, "```mermaid\nflowchart LR\n```\n\n<div>x</div>\n\nnote[^1]\n")
    assert [w.split()[0] for w in report.warnings] == ["a", "HTML", "footnotes"]


def test_containers_and_unusual_headings(tmp_path: Path) -> None:
    document, report = convert(tmp_path, (
        "> # Quoted head\n>\n> ```text\n> <<NOTE: code>>\n> ```\n\ntwo line\nsetext\n---\n\n- ```text\n  in item\n  ```\n\n"
        "para\n\n    indented  code\n\ntext\n| a | b |\n|---|---|\n| 1 | 2 |\n\n[x](#two-line-setext) https://example.com/a.\n"
        "[https://example.com](https://example.com)\n"))
    assert body(document) == [
        ("Heading 1", "Quoted head"), ("Normal", "<<NOTE: code>>"), ("Heading 2", "two line setext"),
        ("Normal", "in item"), ("Normal", "para"), ("Normal", "indented  code"), ("Normal", "text"),
        ("Normal", "x https://example.com/a. https://example.com")]
    assert (report.tables, report.section_links, report.external_links, report.markers) == (1, 1, 2, 0)
    assert "<w:hyperlink" not in re.sub(r"<w:hyperlink.*?</w:hyperlink>", "", part(tmp_path, "word/document.xml"))


def test_html_comments_are_dropped_but_not_inside_code(tmp_path: Path) -> None:
    document, _ = convert(tmp_path, "a <!-- gone\n\nstill --> b `<!--` c `-->`\n")
    assert body(document) == [("Normal", "a  b <!-- c -->")]


def test_review_marker_with_pipes_inside_a_table_cell(tmp_path: Path) -> None:
    document, _ = convert(tmp_path, "| a | b |\n|---|---|\n| x <<Review|Ann|bad>> | y |\n")
    assert [c.text for c in document.tables[0].rows[1].cells] == ["x", "y"]
    assert [c.text for c in document.comments] == ["bad"]


def test_unclosed_fence_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(md2docx.ConversionError):
        convert(tmp_path, "```\ncode\n")


def run(*args: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8")


def test_cli(tmp_path: Path) -> None:
    source = tmp_path / "doc.md"
    source.write_text("# T\n\n<<NOTE: n>>\n", encoding="utf-8")
    result = run(source, "--json", "--toc")
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["comments"] == 1
    assert (tmp_path / "doc.docx").is_file()
    assert run(source).returncode == 2                    # refuses to overwrite
    assert run(source, "--force").returncode == 0
    assert run(source, "--clean").returncode == 0 and (tmp_path / "doc-clean.docx").is_file()
    assert run(tmp_path / "none.md").returncode == 2
    source.write_text("```\n", encoding="utf-8")
    assert run(source, "--force").returncode == 1
    assert not list(tmp_path.glob("*.building"))
