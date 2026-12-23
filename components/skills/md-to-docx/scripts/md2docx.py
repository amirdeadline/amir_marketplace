#!/usr/bin/env python3
"""Convert a Markdown file to Word (.docx).

Review markers such as <<NOTE: ...>> become Word comments, or are dropped with
--clean. References to numbered sections become links. Requires python-docx 1.2+.

Exit codes: 0 written, 1 conversion failed, 2 usage error or missing dependency.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import unquote

try:
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.opc.constants import RELATIONSHIP_TYPE
    from docx.opc.packuri import PackURI
    from docx.opc.part import Part
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt
    HAS_DOCX = hasattr(docx.document.Document, "add_comment")
except ImportError:
    HAS_DOCX = False

W14_PARA_ID = "{http://schemas.microsoft.com/office/word/2010/wordml}paraId"
W15 = "http://schemas.microsoft.com/office/word/2012/wordml"
COMMENTS_EX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.commentsExtended+xml"
COMMENTS_EX_REL = "http://schemas.microsoft.com/office/2011/relationships/commentsExtended"
CODE_FONT = "Consolas"
MAX_LIST_DEPTH = 3
LINK_COLOUR = "0B4F9E"
DIAGRAM_LANGUAGES = {"mermaid", "plantuml", "dot", "graphviz"}
LEFTOVER = re.compile(r"\b(?:VERIFY|TODO|TBD|FIXME|SCREENSHOT)\b|<<|>>")

FENCE = re.compile(r"^(\s*)(`{3,}|~{3,})\s*([^`\s]*)[^`]*$")
HEADING = re.compile(r"^ {0,3}(#{1,6})\s+(.*?)(?:\s+#+)?\s*$")
SETEXT = re.compile(r"^ {0,3}(=+|-+)\s*$")
RULE = re.compile(r"^ {0,3}([-*_])(?:\s*\1){2,}\s*$")
CONTAINER_PREFIX = re.compile(r"^(?:\s*(?:>|[-*+]\s|\d{1,9}[.)]\s))+")
LIST_ITEM = re.compile(r"^(\s*)([-*+]|(\d{1,9})[.)])(?:\s+(.*)|\s*)$")
DELIMITER = re.compile(r"^\s*\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?\s*$")
REF_DEFINITION = re.compile(r"^ {0,3}\[(?!\^)([^\]]+)\]:\s*<?([^\s>]+)>?.*$")
PIPE = re.compile(r"(?<!\\)\|")
SECTION_NUMBER = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+")
SECTION_REF = re.compile(r"\b(?:sections?|see|chapters?)\s+(\d+(?:\.\d+)*)(?![\d+]|\.[\dxX])", re.IGNORECASE)

# One marker per alternative. Code spans come first so documented markers stay text.
MARKER = re.compile(
    r"(?P<code>(?<!`)(`+)(?!`)[^\n]+?(?<!`)\2(?!`))"
    r"|(?P<html><!--.*?-->)"
    r"|<<Comment>>(?P<comment>.*?)<<Comment>>"
    r"|<<(?P<kind>NOTE|Screenshot):\s*(?P<body>.*?)>>"
    r"|<<(?P<thread>Review|Reply)\|(?P<author>[^|>]*)\|(?P<text>.*?)>>", re.DOTALL)
TOKEN = re.compile("\ue000(\\d+)\ue001")

DEST = r"\(\s*(<[^<>]*>|(?:[^\s()]|\([^\s()]*\))*)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)"
INLINE = re.compile(
    r"\\(?P<esc>[!-/:-@\[-`{-~])"
    r"|(?P<tick>`+)(?P<code>.+?)(?<!`)(?P=tick)(?!`)"
    r"|!\[(?P<alt>[^\]]*)\]" + DEST.replace("(<", "(?P<src><", 1) +
    r"|\[(?P<label>(?:[^\[\]]|!?\[[^\[\]]*\](?:\([^()]*\))?)+)\](?:" + DEST.replace("(<", "(?P<url><", 1) + r"|\[(?P<ref>[^\]]*)\])"
    r"|<(?P<auto>https?://[^>\s]+)>|(?<!\w)(?P<bare>https?://[^\s<>]*[^\s<>.,;:!?()\[\]'\"*_~])"
    r"|(?P<br><br\s*/?>|\n)"
    r"|\*\*\*(?P<both>\S(?:.*?\S)?)\*\*\*"
    r"|\*\*(?P<bold>\S(?:.*?\S)?)\*\*(?!\*)|(?<!\w)__(?P<bold2>\S(?:.*?\S)?)__(?!\w)"
    r"|\*(?P<ital>[^\s*](?:[^*]*[^\s*])?)\*|(?<!\w)_(?P<ital2>[^\s_](?:.*?[^\s_])?)_(?!\w)"
    r"|~~(?P<strike>\S(?:.*?\S)?)~~", re.DOTALL)


class ConversionError(Exception):
    """The document could not be converted; the message is for the user."""


@dataclass(frozen=True)
class Style:
    bold: bool = False
    italic: bool = False
    strike: bool = False
    code: bool = False

    def plus(self, **changes: bool) -> Style:
        return Style(**{**self.__dict__, **changes})


@dataclass(frozen=True)
class Marker:
    text: str
    author: str
    is_reply: bool = False


@dataclass
class Report:
    output: str = ""
    headings: int = 0
    tables: int = 0
    list_items: int = 0
    images: int = 0
    external_links: int = 0
    section_links: int = 0
    markers: int = 0
    comments: int = 0
    warnings: list[str] = field(default_factory=list)


@dataclass
class ListLevel:
    indent: int
    number_id: int | None


def slugify(text: str) -> str:
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"(?<!\w)_+(\S(?:.*?\S)?)_+(?!\w)", r"\1", re.sub(r"<[^>]+>", "", text))
    return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")


def element(tag: str, **attributes: object) -> Any:
    node = OxmlElement(tag)
    for name, value in attributes.items():
        node.set(qn("w:" + name), str(value))
    return node


# ------------------------------------------------------------ source preparation
def split_fences(text: str) -> list[tuple[bool, str]]:
    """Split into (is_code, text) segments so markers inside code stay untouched."""
    segments: list[tuple[bool, list[str]]] = [(False, [])]
    fence = ""
    for line in text.split("\n"):
        match = FENCE.match(CONTAINER_PREFIX.sub("", line))
        if fence:
            segments[-1][1].append(line)
            if match and match.group(2).startswith(fence) and not match.group(3):
                fence = ""
                segments.append((False, []))
        elif match:
            fence = match.group(2)
            segments.append((True, [line]))
        else:
            segments[-1][1].append(line)
    if fence:
        raise ConversionError("a code fence is never closed; fix the Markdown first")
    return [(is_code, "\n".join(lines)) for is_code, lines in segments if lines]


def prepare(text: str, clean: bool, author: str) -> tuple[list[str], list[Marker], int, dict[str, str]]:
    """Return body lines with marker tokens, the markers, the marker count and link definitions."""
    text = text.lstrip("\ufeff").replace("\r\n", "\n").translate({0xE000: None, 0xE001: None})
    text = re.sub(r"\A---[ \t]*\n.*?\n(?:---|\.\.\.)[ \t]*(?:\n|\Z)", "", text, flags=re.DOTALL)
    markers: list[Marker] = []
    count = 0
    definitions: dict[str, str] = {}

    def replace(match: re.Match[str]) -> str:
        nonlocal count
        if match["code"]:
            return match[0]
        if match["html"]:
            return ""
        count += 1
        if clean:
            return ""
        if match["thread"]:
            markers.append(Marker(match["text"].strip(), match["author"].strip() or author, match["thread"] == "Reply"))
        elif match["kind"]:
            markers.append(Marker(f"{match['kind'].upper()}: {match['body'].strip()}", author))
        else:
            markers.append(Marker(match["comment"].strip(), author))
        return f"\ue000{len(markers) - 1}\ue001"

    out: list[str] = []
    for is_code, segment in split_fences(text):
        if is_code:
            out += segment.split("\n")
            continue
        segment = MARKER.sub(replace, segment)
        for line in segment.split("\n"):
            definition = REF_DEFINITION.match(line)
            if definition:
                definitions[definition[1].casefold()] = definition[2]
            else:
                out.append(line)
    return out, markers, count, definitions


def split_row(line: str) -> list[str]:
    body = line.strip()
    body = body.removeprefix("|")
    cells = PIPE.split(body)
    if len(cells) > 1 and not cells[-1].strip():
        cells.pop()
    return [cell.strip().replace("\\|", "|") for cell in cells]


# --------------------------------------------------------------------- converter
class Converter:
    def __init__(self, source: Path, clean: bool = False, author: str = "Review", toc: bool = False) -> None:
        self.source, self.clean, self.author, self.toc = source, clean, author, toc
        self.report = Report()
        self.doc = docx.Document()
        self.lines, self.markers, self.report.markers, self.definitions = prepare(
            source.read_bytes().decode("utf-8"), clean, author)
        self.anchors: dict[str, str] = {}   # slug or section number -> bookmark
        self.titles: list[str] = []         # heading source text, in document order
        self.last_paragraph: Any = None
        self.pending: list[int] = []        # markers seen before the first paragraph
        self.para_ids: list[tuple[int, int | None]] = []
        self.thread: int | None = None
        self.levels: list[ListLevel] = []
        self.abstract_id: int | None = None

    def convert(self) -> Report:
        section = self.doc.sections[0]
        self.text_width = section.page_width - section.left_margin - section.right_margin
        self._register_headings(self._scan_titles())
        properties = self.doc.core_properties
        properties.author, properties.comments = "", ""
        properties.title = self.source.stem
        if self.toc:
            self._contents()
        self._blocks(self.lines)
        if self.pending:
            self._attach(self.doc.add_paragraph(), self.pending)
        self._write_threads()
        self._check()
        return self.report

    def _scan_titles(self) -> list[str]:
        """Run the block pass once on a throwaway document to learn the headings."""
        scout = Converter(self.source, self.clean, self.author)
        scout.text_width = self.text_width
        scout._blocks(scout.lines)
        return scout.titles

    def _register_headings(self, titles: list[str]) -> None:
        """Map heading slugs and section numbers to bookmarks, so links to later headings work."""
        used: dict[str, int] = {}
        for index, title in enumerate(titles):
            base = slug = slugify(title)
            while slug in used:
                used[base] += 1
                slug = f"{base}-{used[base]}"
            used[slug] = 0
            self.anchors[slug] = f"_md_{index}"
            number = SECTION_NUMBER.match(title)
            if number:
                self.anchors.setdefault(number[1], f"_md_{index}")

    # -- blocks
    def _blocks(self, lines: list[str], quote: bool = False) -> None:
        index = 0
        while index < len(lines):
            line = lines[index]
            tokens = TOKEN.findall(line)
            if not line.strip():
                index += 1
            elif tokens and not TOKEN.sub("", line).strip():
                self._attach(self.last_paragraph, [int(t) for t in tokens])
                index += 1
            elif FENCE.match(line):
                index = self._code(lines, index)
            elif HEADING.match(line):
                match = HEADING.match(line)
                self._heading(len(match[1]), match[2])
                index += 1
            elif RULE.match(line):
                self.levels = []
                index += 1
            elif self._is_table(lines, index):
                index = self._table(lines, index)
            elif line.lstrip().startswith(">"):
                index = self._quote(lines, index)
            elif LIST_ITEM.match(line):
                index = self._list_item(lines, index, quote)
            elif not self.levels and re.match(r" {4}|\t", line):
                index = self._indented_code(lines, index)
            else:
                index = self._paragraph(lines, index, quote)

    @staticmethod
    def _is_table(lines: list[str], index: int) -> bool:
        if index + 1 >= len(lines):
            return False
        header, delimiter = lines[index], lines[index + 1]
        return bool(PIPE.search(header) and PIPE.search(delimiter) and DELIMITER.match(delimiter)
                    and len(split_row(header)) == len(split_row(delimiter)))

    def _gather(self, lines: list[str], index: int) -> tuple[str, int]:
        """Join soft-wrapped lines from ``index``; return the text and the next index."""
        parts: list[str] = []
        while index < len(lines) and lines[index].strip():
            line = lines[index]
            starts_block = (FENCE.match(line) or HEADING.match(line) or RULE.match(line) or LIST_ITEM.match(line)
                            or line.lstrip().startswith(">") or not TOKEN.sub("", line).strip() or SETEXT.match(line)
                            or self._is_table(lines, index))
            if parts and starts_block:
                break
            hard_break = line.endswith("  ") or line.endswith("\\")
            text = line.strip()
            text = text[:-1].rstrip() if text.endswith("\\") else text
            parts.append(text + ("\n" if hard_break else " "))
            index += 1
        return "".join(parts).strip(), index

    def _heading(self, level: int, text: str) -> None:
        self.levels = []
        paragraph = self.doc.add_heading(level=level)
        self._inline(paragraph, text, link_sections=False)
        bookmark_id = self.report.headings
        self.titles.append(TOKEN.sub("", text).strip())
        self._wrap(paragraph, element("w:bookmarkStart", id=bookmark_id, name=f"_md_{bookmark_id}"),
                   element("w:bookmarkEnd", id=bookmark_id))
        self.report.headings += 1
        if level == 1 and self.doc.core_properties.title == self.source.stem:
            self.doc.core_properties.title = paragraph.text[:255]

    def _paragraph(self, lines: list[str], index: int, quote: bool) -> int:
        indent = len(lines[index]) - len(lines[index].lstrip())
        text, following = self._gather(lines, index)
        if following < len(lines) and SETEXT.match(lines[following]):
            self._heading(1 if "=" in lines[following] else 2, text)
            return following + 1
        if self.levels and indent > self.levels[0].indent:
            while len(self.levels) > 1 and indent <= self.levels[-1].indent:
                self.levels.pop()
            style = self._level_style("List Continue")
        else:
            self.levels = []
            style = "Quote" if quote else None
        self._inline(self.doc.add_paragraph(style=style), text)
        return max(following, index + 1)

    def _level_style(self, base: str) -> str:
        depth = min(len(self.levels), MAX_LIST_DEPTH)
        return base if depth == 1 else f"{base} {depth}"

    def _list_item(self, lines: list[str], index: int, quote: bool) -> int:
        match = LIST_ITEM.match(lines[index])
        indent, number = len(match[1].expandtabs(4)), match[3]
        while self.levels and indent < self.levels[-1].indent:
            self.levels.pop()
        is_sibling = bool(self.levels) and indent < self.levels[-1].indent + 2
        if is_sibling and (self.levels[-1].number_id is None) != (number is None):
            self.levels.pop()
            is_sibling = False
        if not is_sibling:
            depth = min(len(self.levels), MAX_LIST_DEPTH - 1)
            self.levels.append(ListLevel(indent, self._new_number(depth, int(number)) if number else None))
            if len(self.levels) > MAX_LIST_DEPTH:
                self._warn(f"lists nested deeper than {MAX_LIST_DEPTH} levels are shown at level {MAX_LIST_DEPTH}")
        opens_code = bool(match[4] and FENCE.match(match[4]))
        text, following = ("", 0) if opens_code else self._gather([match[4] or " ", *lines[index + 1:]], 0) if match[4] else ("", 1)
        text = re.sub(r"^\[([ xX])\]\s+", lambda m: ("\u2610 " if m[1] == " " else "\u2612 "), text)
        paragraph = self.doc.add_paragraph(style=self._level_style("List Number" if number else "List Bullet"))
        if number:
            properties = paragraph._p.get_or_add_pPr().get_or_add_numPr()
            properties.get_or_add_ilvl().val = min(len(self.levels), MAX_LIST_DEPTH) - 1
            properties.get_or_add_numId().val = self.levels[-1].number_id
        self._inline(paragraph, text)
        self.report.list_items += 1
        if opens_code:
            lines[index] = " " * (indent + 2) + match[4]  # read again as a code block inside this item
        return index + following

    def _new_number(self, depth: int, start: int) -> int:
        """Create a numbering instance, so every ordered list counts from its own start."""
        numbering = self.doc.part.numbering_part.element
        if self.abstract_id is None:
            existing = numbering.findall(qn("w:abstractNum"))
            self.abstract_id = max((int(a.get(qn("w:abstractNumId"))) for a in existing), default=-1) + 1
            abstract = element("w:abstractNum", abstractNumId=self.abstract_id)
            abstract.append(element("w:multiLevelType", val="multilevel"))
            for level, style in enumerate(("decimal", "lowerLetter", "lowerRoman")):
                node = element("w:lvl", ilvl=level)
                for tag, value in (("start", 1), ("numFmt", style), ("lvlText", f"%{level + 1}."), ("lvlJc", "left")):
                    node.append(element(f"w:{tag}", val=value))
                properties = element("w:pPr")
                properties.append(element("w:ind", left=360 * (level + 1), hanging=360))
                node.append(properties)
                abstract.append(node)
            existing[-1].addnext(abstract) if existing else numbering.insert(0, abstract)
        instance = numbering.add_num(self.abstract_id)
        instance.add_lvlOverride(ilvl=depth).add_startOverride(start)
        return instance.numId

    def _code(self, lines: list[str], index: int) -> int:
        opening = FENCE.match(lines[index])
        indent, fence, language = len(opening[1]), opening[2], opening[3]
        body: list[str] = []
        index += 1
        while index < len(lines):
            closing = FENCE.match(lines[index])
            if closing and closing[2].startswith(fence) and not closing[3]:
                break
            line = lines[index]
            body.append(line[min(indent, len(line) - len(line.lstrip())):])
            index += 1
        if indent == 0:
            self.levels = []
        if language.lower() in DIAGRAM_LANGUAGES:
            self._warn(f"a {language} diagram was written as source text, not as a picture")
        self._write_code(body)
        return index + 1

    def _indented_code(self, lines: list[str], index: int) -> int:
        body: list[str] = []
        while index < len(lines) and re.match(r" {4}|\t", lines[index]):
            body.append(re.sub(r"^(?: {4}|\t)", "", lines[index]))
            index += 1
        self._write_code(body)
        return index

    def _write_code(self, body: list[str]) -> None:
        paragraph = self.doc.add_paragraph()
        paragraph.paragraph_format.left_indent = Inches(0.25)
        run = paragraph.add_run(TOKEN.sub("", "\n".join(body)))
        run.font.name, run.font.size = CODE_FONT, Pt(9)
        self._placed(paragraph)
        self._attach(paragraph, [int(t) for t in TOKEN.findall("\n".join(body))])

    def _quote(self, lines: list[str], index: int) -> int:
        body: list[str] = []
        while index < len(lines) and lines[index].lstrip().startswith(">"):
            body.append(re.sub(r"^\s*> ?", "", lines[index]))
            index += 1
        alert = re.match(r"^\[!(\w+)\]\s*$", body[0])
        if alert:
            body[0] = f"**{alert[1].capitalize()}**\\"
        self.levels = []
        self._blocks(body, quote=True)
        self.levels = []
        return index

    def _table(self, lines: list[str], index: int) -> int:
        header, delimiter = split_row(lines[index]), split_row(lines[index + 1])
        rows = [header]
        index += 2
        while index < len(lines) and lines[index].strip() and PIPE.search(lines[index]):
            rows.append(split_row(lines[index]))
            index += 1
        if any(len(row) != len(header) for row in rows):
            self._warn(f"a table row does not have {len(header)} cells (header: {' | '.join(header)}); "
                       "extra cells are dropped, missing cells are empty")
        table = self.doc.add_table(rows=len(rows), cols=len(header), style="Table Grid")
        repeat = element("w:tblHeader", val="true")
        table.rows[0]._tr.get_or_add_trPr().append(repeat)
        for row_index, row in enumerate(rows):
            for column, cell in enumerate(table.rows[row_index].cells):
                paragraph = cell.paragraphs[0]
                paragraph.paragraph_format.space_after = Pt(2)
                rule = delimiter[column]
                if rule.endswith(":"):
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if rule.startswith(":") else WD_ALIGN_PARAGRAPH.RIGHT
                if column < len(row):
                    self._inline(paragraph, row[column], Style(bold=row_index == 0))
            if len(row) > len(header):
                self._attach(paragraph, [int(t) for cell in row[len(header):] for t in TOKEN.findall(cell)])
        self._placed(self.doc.add_paragraph())
        self.levels = []
        self.report.tables += 1
        return index

    def _contents(self) -> None:
        self.doc.add_paragraph("Contents", style="TOC Heading")
        paragraph = self.doc.add_paragraph()
        for kind, text in (("begin", ""), ("", 'TOC \\o "1-3" \\h \\z \\u'), ("separate", ""),
                           (None, "Right-click and choose Update Field to build the contents."), ("end", "")):
            run = paragraph.add_run(text if kind is None else "")
            if kind:
                run._r.append(element("w:fldChar", fldCharType=kind))
            elif kind == "":
                instruction = element("w:instrText")
                instruction.text = text
                run._r.append(instruction)
        paragraph.add_run().add_break(docx.enum.text.WD_BREAK.PAGE)

    # -- inline content
    def _inline(self, paragraph: Any, text: str, style: Style = Style(), link_sections: bool = True) -> None:
        tokens = [int(t) for t in TOKEN.findall(text)]
        self._spans(paragraph, paragraph._p, TOKEN.sub("", text).strip(), style, link_sections)
        self._placed(paragraph)
        self._attach(paragraph, tokens)

    def _placed(self, paragraph: Any) -> None:
        self.last_paragraph = paragraph
        if self.pending:
            pending, self.pending = self.pending, []
            self._attach(paragraph, pending)

    def _spans(self, paragraph: Any, parent: Any, text: str, style: Style, link_sections: bool) -> None:
        position = 0
        for match in INLINE.finditer(text):
            self._plain(paragraph, parent, text[position:match.start()], style, link_sections)
            position = match.end()
            groups = match.groupdict()
            nested = next(((groups[name], change) for name, change in (
                ("both", {"bold": True, "italic": True}), ("bold", {"bold": True}), ("bold2", {"bold": True}),
                ("ital", {"italic": True}), ("ital2", {"italic": True}), ("strike", {"strike": True}))
                if groups[name]), None)
            if groups["esc"]:
                self._run(paragraph, parent, groups["esc"], style)
            elif groups["code"]:
                code = groups["code"]
                code = code[1:-1] if code.startswith(" ") and code.endswith(" ") and code.strip() else code
                self._run(paragraph, parent, code, style.plus(code=True))
            elif groups["src"] is not None:
                self._image(paragraph, parent, groups["src"].strip("<>"), groups["alt"], style)
            elif groups["label"]:
                self._link(paragraph, parent, match, style, link_sections)
            elif groups["auto"] or groups["bare"]:
                url = groups["auto"] or groups["bare"]
                if parent is paragraph._p:
                    self._external(paragraph, parent, url, url, style)
                else:
                    self._run(paragraph, parent, url, style)
            elif groups["br"]:
                self._run(paragraph, parent, "\n", style)
            elif nested:
                self._spans(paragraph, parent, nested[0], style.plus(**nested[1]), link_sections)
        self._plain(paragraph, parent, text[position:], style, link_sections)

    def _plain(self, paragraph: Any, parent: Any, text: str, style: Style, link_sections: bool) -> None:
        """Write text, turning 'section 2.3' into a link when that section exists."""
        position = 0
        for match in SECTION_REF.finditer(text) if link_sections and parent is paragraph._p else ():
            bookmark = self.anchors.get(match[1])
            if bookmark:
                self._run(paragraph, parent, text[position:match.start(1)], style)
                self._run(paragraph, self._hyperlink(parent, anchor=bookmark), match[1], style)
                self.report.section_links += 1
                position = match.end(1)
        self._run(paragraph, parent, text[position:], style)

    def _run(self, paragraph: Any, parent: Any, text: str, style: Style) -> None:
        if not text:
            return
        run = paragraph.add_run(re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text))
        run.bold, run.italic, run.font.strike = style.bold or None, style.italic or None, style.strike or None
        if style.code:
            run.font.name = CODE_FONT
        if parent is not paragraph._p:
            run.font.underline = True
            run.font.color.rgb = docx.shared.RGBColor.from_string(LINK_COLOUR)
            parent.append(run._r)

    @staticmethod
    def _hyperlink(parent: Any, anchor: str = "", relationship: str = "") -> Any:
        node = OxmlElement("w:hyperlink")
        node.set(qn("w:anchor") if anchor else qn("r:id"), anchor or relationship)
        parent.append(node)
        return node

    def _external(self, paragraph: Any, parent: Any, url: str, label: str, style: Style) -> None:
        relationship = paragraph.part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
        self._spans(paragraph, self._hyperlink(parent, relationship=relationship), label, style, False)
        self.report.external_links += 1

    def _link(self, paragraph: Any, parent: Any, match: re.Match[str], style: Style, link_sections: bool) -> None:
        label = match["label"]
        if match["ref"] is not None:
            url = self.definitions.get((match["ref"] or label).casefold())
            if url is None:
                self._run(paragraph, parent, match[0], style)
                return
        else:
            url = match["url"].strip("<>")
        if re.match(r"^(?:https?|mailto):", url, re.IGNORECASE):
            self._external(paragraph, parent, url, label, style)
            return
        bookmark = self.anchors.get(url[1:]) if url.startswith("#") else None
        if bookmark:
            self._spans(paragraph, self._hyperlink(parent, anchor=bookmark), label, style, False)
            self.report.section_links += 1
            return
        self._warn(f"link has no target inside the Word file and became plain text: {url}")
        self._spans(paragraph, parent, label, style, link_sections)

    def _image(self, paragraph: Any, parent: Any, source: str, alt: str, style: Style) -> None:
        path = self.source.parent / unquote(source)
        reason = "remote images are not downloaded" if re.match(r"^\w{2,}:", source) else "file not found"
        if reason == "file not found" and path.is_file():
            run = paragraph.add_run()
            try:
                picture = run.add_picture(str(path))
            except Exception as exc:  # python-docx raises several unrelated types for unreadable images
                reason = f"unsupported image ({type(exc).__name__})"
                run._r.getparent().remove(run._r)
            else:
                if picture.width > self.text_width:
                    picture.height = int(picture.height * self.text_width / picture.width)
                    picture.width = self.text_width
                picture._inline.docPr.set("descr", alt)
                if parent is not paragraph._p:
                    parent.append(run._r)
                self.report.images += 1
                return
        self._warn(f"image left out, {reason}: {source}")
        self._run(paragraph, parent, f"[image: {alt or source}]", style.plus(italic=True))

    # -- comments
    @staticmethod
    def _wrap(paragraph: Any, start: Any, end: Any) -> None:
        properties = paragraph._p.pPr
        paragraph._p.insert(0 if properties is None else 1, start)
        paragraph._p.append(end)

    def _attach(self, paragraph: Any, tokens: list[int]) -> None:
        """Anchor markers to a paragraph as Word comments."""
        if paragraph is None:
            self.pending += tokens
            return
        for token in tokens:
            marker = self.markers[token]
            initials = "".join(word[0] for word in marker.author.split()[:2]).upper()
            comment = self.doc.comments.add_comment(marker.text, marker.author, initials)
            identifier = comment.comment_id
            self._wrap(paragraph, element("w:commentRangeStart", id=identifier),
                       element("w:commentRangeEnd", id=identifier))
            paragraph.add_run()._r.append(element("w:commentReference", id=identifier))
            para_id = 0x10000000 + len(self.para_ids)
            comment.paragraphs[-1]._p.set(W14_PARA_ID, f"{para_id:08X}")
            if marker.is_reply and self.thread is None:
                self._warn("a <<Reply>> has no <<Review>> before it and became a separate comment")
            self.para_ids.append((para_id, self.thread if marker.is_reply else None))
            self.thread = self.thread if marker.is_reply else para_id
            self.report.comments += 1

    def _write_threads(self) -> None:
        """python-docx has no reply support, so add the part that nests replies."""
        if not any(parent for _, parent in self.para_ids):
            return
        entries = "".join(
            f'<w15:commentEx w15:paraId="{para_id:08X}"'
            + (f' w15:paraIdParent="{parent:08X}"' if parent else "") + ' w15:done="0"/>'
            for para_id, parent in self.para_ids)
        xml = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
               f'<w15:commentsEx xmlns:w15="{W15}">{entries}</w15:commentsEx>')
        part = Part(PackURI("/word/commentsExtended.xml"), COMMENTS_EX_TYPE, xml.encode("utf-8"), self.doc.part.package)
        self.doc.part.relate_to(part, COMMENTS_EX_REL)

    # -- checks
    def _warn(self, message: str) -> None:
        if message not in self.report.warnings:
            self.report.warnings.append(message)

    def _check(self) -> None:
        expected = 0 if self.clean else self.report.markers
        if self.report.comments != expected:
            raise ConversionError(f"{expected} review markers but {self.report.comments} comments; nothing was written")
        prose = "\n".join(text for is_code, text in split_fences("\n".join(self.lines)) if not is_code)
        for line in prose.split("\n"):
            text = re.sub(r"`[^`]*`", "", TOKEN.sub("", line))
            if LEFTOVER.search(text) and (self.clean or "<<" in text or ">>" in text):
                self._warn(f"possible review text left in the body: {text.strip()[:80]}")
            if re.search(r"</?(?!br\b|https?:)[A-Za-z][\w-]*(?:\s[^>]*)?/?>", text):
                self._warn(f"HTML is written as plain text: {text.strip()[:80]}")
            if re.search(r"\[\^[^\]]+\]", text):
                self._warn(f"footnotes are not supported and stay as text: {text.strip()[:80]}")


def save(converter: Converter, output: Path) -> None:
    """Write beside the target, then replace it, so a failure leaves the old file intact."""
    temporary = output.with_name(output.name + ".building")
    try:
        converter.doc.save(str(temporary))
        os.replace(temporary, output)
    except OSError as exc:
        temporary.unlink(missing_ok=True)
        raise ConversionError(f"cannot write {output} ({exc.strerror}); close it in Word if it is open") from exc


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Convert a Markdown file to Word (.docx).",
                                     epilog="Exit codes: 0 written, 1 failed, 2 usage error or missing dependency.")
    parser.add_argument("markdown", type=Path, help="Markdown file (UTF-8)")
    parser.add_argument("-o", "--output", type=Path, help="output file (default: next to the Markdown file)")
    parser.add_argument("--clean", action="store_true", help="drop review markers instead of writing Word comments")
    parser.add_argument("--author", default="Review", help="comment author when a marker names none (default: Review)")
    parser.add_argument("--toc", action="store_true", help="add a contents field that Word fills in on Update Field")
    parser.add_argument("--force", action="store_true", help="replace the output file if it exists")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    args = parser.parse_args(argv)
    if not HAS_DOCX:
        print("python-docx 1.2 or newer is required: python -m pip install \"python-docx>=1.2\"", file=sys.stderr)
        return 2
    if not args.markdown.is_file():
        parser.error(f"file not found: {args.markdown}")
    suffix = "-clean.docx" if args.clean else ".docx"
    output = args.output or args.markdown.with_name(args.markdown.stem + suffix)
    if output.suffix.lower() != ".docx" or not output.parent.is_dir():
        parser.error(f"output must be a .docx file in an existing directory: {output}")
    if output.exists() and not args.force:
        parser.error(f"{output} exists; pass --force to replace it")
    try:
        converter = Converter(args.markdown, args.clean, args.author, args.toc)
        report = converter.convert()
        save(converter, output)
    except UnicodeDecodeError:
        print(f"error: {args.markdown} is not valid UTF-8", file=sys.stderr)
        return 1
    except ConversionError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    report.output = str(output)
    if args.json:
        print(json.dumps(report.__dict__, indent=2, ensure_ascii=False))
        return 0
    print(f"wrote {output}")
    print(", ".join(f"{name.replace('_', ' ')} {value}" for name, value in report.__dict__.items()
                    if isinstance(value, int)))
    for warning in report.warnings:
        print(f"warning: {warning}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
