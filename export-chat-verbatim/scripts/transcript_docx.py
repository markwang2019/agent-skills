#!/usr/bin/env python3
"""Build and check a verbatim transcript from a captured source ledger.

Python 3.10+, python-docx 1.2+, lxml. This script does not read a browser.
Image files are inserted without resizing their stored bytes.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import io
import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.image.image import Image
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.shared import Mm, Pt, RGBColor
from lxml import etree as ET

MANIFEST = "/customXml/verbatim-export.xml"
NAMESPACE = "urn:verbatim-chat-export:v1"
TEXT_STYLES = {
    "body": "VBody", "heading1": "VHeading1", "heading2": "VHeading2",
    "heading3": "VHeading3", "quote": "VQuote", "code": "VCode",
    "list": "VList", "caption": "VCaption",
}


def require(value, message):
    if not value:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def normalized_message(message):
    result = copy.deepcopy(message)
    for block in result["blocks"]:
        if block["type"] == "image":
            block.pop("path", None)
            block.pop("capture_ref", None)
    return result


def load_source(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    require(data.get("schema_version") == 1, "Expected schema_version 1")
    source = data["source"]
    for key in ("title", "locator", "captured_at", "first_id", "last_id"):
        require(isinstance(source.get(key), str) and source[key], f"Missing source.{key}")
    require(isinstance(source.get("complete"), bool), "source.complete must be boolean")
    messages = data["messages"]
    require(isinstance(messages, list) and messages, "No messages")
    ids = [item["id"] for item in messages]
    require(all(isinstance(x, str) and x for x in ids), "Message IDs must be strings")
    require(len(set(ids)) == len(ids), "Duplicate message IDs")
    require(ids[0] == source["first_id"] and ids[-1] == source["last_id"],
            "Source boundary mismatch")
    require(len(messages) == source["message_count"], "Source message count mismatch")
    for message in messages:
        require(message["role"] in ("user", "assistant", "other"), "Unknown role")
        require(message.get("blocks"), f"Empty message {message['id']}")
        for block in message["blocks"]:
            kind = block["type"]
            if kind == "text":
                validate_inline(block)
                require(block.get("style", "body") in TEXT_STYLES, "Unknown text style")
            elif kind == "table":
                rows = block["rows"]
                require(rows and rows[0], "Empty table")
                width = len(rows[0])
                require(all(len(row) == width for row in rows), "Ragged table")
                for row in rows:
                    for cell in row:
                        validate_inline(cell)
                count = block.get("header_rows", 0)
                require(isinstance(count, int) and 0 <= count <= len(rows), "Invalid headers")
                widths = block.get("column_weights", [1] * width)
                require(len(widths) == width and all(w > 0 for w in widths),
                        "Invalid column weights")
            elif kind == "image":
                require(isinstance(block.get("path"), str) and block["path"], "Missing image path")
                sha = block.get("sha256", "")
                require(len(sha) == 64 and all(c in "0123456789abcdef" for c in sha),
                        "Missing image SHA-256")
                require(isinstance(block.get("visible_text", ""), str), "Invalid image text")
                require(block.get("capture") in ("original-image", "component-screenshot",
                                                "message-screenshot", "page-screenshot"),
                        "Specify the observed image capture method")
                require(block.get("width_pt", 1) > 0, "Invalid image width")
            elif kind != "rule":
                raise ValueError(f"Unsupported block type {kind}")
    return data


def validate_inline(block):
    require(isinstance(block.get("text"), str), "Missing exact text")
    text = block["text"]
    require("\r" not in text, "Convert CRLF to LF explicitly before using this script")
    require(not any(ord(c) < 32 and c not in "\n\t" for c in text),
            "Unsupported XML control character in text")
    if "runs" in block:
        require(isinstance(block["runs"], list), "runs must be a list")
        require("".join(run["text"] for run in block["runs"]) == text, "Runs differ from text")
        for run in block["runs"]:
            for key in ("bold", "italic", "underline"):
                require(key not in run or isinstance(run[key], bool), f"Invalid {key}")
            require("href" not in run or isinstance(run["href"], str) and run["href"],
                    "Invalid hyperlink")


def read_record(doc):
    found = [p for p in doc.part.package.parts if str(p.partname) == MANIFEST]
    if not found:
        return None
    root = ET.fromstring(found[0].blob)
    require(root.tag == f"{{{NAMESPACE}}}export", "Wrong capture record namespace")
    return json.loads(root.text)


def write_record(doc, record):
    root = ET.Element(f"{{{NAMESPACE}}}export", nsmap={None: NAMESPACE})
    root.text = canonical(record)
    blob = ET.tostring(root, encoding="UTF-8", xml_declaration=True)
    parts = [p for p in doc.part.package.parts if str(p.partname) == MANIFEST]
    if parts:
        parts[0]._blob = blob
    else:
        part = Part(PackURI(MANIFEST), "application/xml", blob, doc.part.package)
        doc.part.relate_to(part, RT.CUSTOM_XML)


def xnode(tag, **attrs):
    element = OxmlElement("w:" + tag)
    for name, value in attrs.items():
        element.set(qn("w:" + name), str(value))
    return element


def setup_document(doc, layout):
    section = doc.sections[0]
    section.page_width = Mm(layout.get("page_width_mm", 210))
    section.page_height = Mm(layout.get("page_height_mm", 297))
    section.top_margin = Pt(layout.get("margin_top_pt", 36))
    section.bottom_margin = Pt(layout.get("margin_bottom_pt", 36))
    section.left_margin = Pt(layout.get("margin_left_pt", 47))
    section.right_margin = Pt(layout.get("margin_right_pt", 47))
    size = layout.get("font_size_pt", 10.5)
    styles = {name: (size, False) for name in TEXT_STYLES.values()}
    styles.update({"VUser": (size, False), "VHeading1": (13.5, True),
                   "VHeading2": (12, True), "VHeading3": (11, True),
                   "VCode": (9.5, False), "VCaption": (9.5, False)})
    for name, (points, bold) in styles.items():
        if name in doc.styles:
            continue
        style = doc.styles.add_style(name, 1)
        style.base_style = doc.styles["Normal"]
        style.font.name = layout.get("font_ascii", "Arial")
        style.font.size = Pt(points)
        style.font.bold = bold
        style.font.color.rgb = RGBColor.from_string("0D0D0D")
        fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
        fonts.set(qn("w:eastAsia"), layout.get("font_cjk", "Noto Sans CJK SC"))
        if name == "VCode":
            style.font.name = layout.get("font_mono", "Consolas")
        spacing = style.paragraph_format
        spacing.space_after = Pt(6)
        spacing.line_spacing = 1.15
        spacing.keep_with_next = name.startswith("VHeading")
        spacing.widow_control = True
        if name == "VQuote":
            spacing.left_indent = Pt(13)
        if name == "VList":
            spacing.left_indent = Pt(16)
            spacing.first_line_indent = Pt(-13)
    if not doc.settings.element.xpath("./w:doNotAutoCompressPictures"):
        doc.settings.element.append(xnode("doNotAutoCompressPictures"))


def add_inline(paragraph, block):
    runs = block.get("runs", [{"text": block["text"]}])
    for value in runs:
        run = paragraph.add_run(value["text"])
        for name in ("bold", "italic", "underline"):
            if name in value:
                setattr(run, name, value[name])
        if value.get("href"):
            relation = paragraph.part.relate_to(value["href"], RT.HYPERLINK, is_external=True)
            hyperlink = OxmlElement("w:hyperlink")
            hyperlink.set(qn("r:id"), relation)
            hyperlink.append(run._r)
            paragraph._p.append(hyperlink)


def available_box(doc):
    section = doc.sections[-1]
    return (section.page_width.pt - section.left_margin.pt - section.right_margin.pt,
            section.page_height.pt - section.top_margin.pt - section.bottom_margin.pt - 8)


def add_block(doc, block, role, root):
    kind = block["type"]
    if kind == "text":
        style = TEXT_STYLES[block.get("style", "body")]
        if role == "user" and block.get("style", "body") == "body":
            style = "VUser"
        paragraph = doc.add_paragraph(style=style)
        add_inline(paragraph, block)
        if block.get("page_break_before"):
            paragraph.paragraph_format.page_break_before = True
        if style == "VUser":
            width, _ = available_box(doc)
            paragraph.paragraph_format.left_indent = Pt(width * 0.23)
            paragraph._p.get_or_add_pPr().append(xnode("shd", val="clear", fill="E9F2FC"))
    elif kind == "table":
        rows = block["rows"]
        table = doc.add_table(rows=len(rows), cols=len(rows[0]))
        table.autofit = False
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        width, _ = available_box(doc)
        weights = block.get("column_weights", [1] * len(rows[0]))
        widths = [Pt(width * value / sum(weights)) for value in weights]
        for col, value in zip(table.columns, widths):
            col.width = value
        borders = xnode("tblBorders")
        for edge in ("top", "bottom", "insideH"):
            borders.append(xnode(edge, val="single", sz=4, color="DDDDDD"))
        table._tbl.tblPr.append(borders)
        for i, row in enumerate(table.rows):
            if i < block.get("header_rows", 0):
                row._tr.get_or_add_trPr().append(xnode("tblHeader"))
            for j, cell in enumerate(row.cells):
                cell.width = widths[j]
                paragraph = cell.paragraphs[0]
                paragraph.style = "VBody"
                add_inline(paragraph, rows[i][j])
    elif kind == "image":
        image = (root / block["path"]).resolve()
        payload = image.read_bytes()
        require(digest(payload) == block["sha256"], f"Source image changed {image.name}")
        dimensions = Image.from_blob(payload)
        require(dimensions.px_width and dimensions.px_height, "Invalid image dimensions")
        ratio = dimensions.px_width / dimensions.px_height
        max_width, max_height = available_box(doc)
        width = min(block.get("width_pt", max_width), max_width, max_height * ratio)
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.line_spacing = 1
        shape = paragraph.add_run().add_picture(io.BytesIO(payload), width=Pt(width))
        shape._inline.docPr.set("descr", block.get("visible_text", ""))
        shape._inline.docPr.set("name", image.name)
    else:
        paragraph = doc.add_paragraph()
        borders = xnode("pBdr")
        borders.append(xnode("bottom", val="single", sz=4, color="DDDDDD"))
        paragraph._p.get_or_add_pPr().append(borders)


def body_elements(doc):
    return [child for child in doc.element.body if child.tag != qn("w:sectPr")]


def logical_text(element):
    output = []
    for child in element.iter():
        if child.tag == qn("w:t"):
            output.append(child.text or "")
        elif child.tag == qn("w:tab"):
            output.append("\t")
        elif child.tag in (qn("w:br"), qn("w:cr")):
            require(child.get(qn("w:type"), "textWrapping") == "textWrapping",
                    "Unexpected page or column break inside text")
            output.append("\n")
    return "".join(output)


def actual_runs(element, doc):
    output = []
    for run in element.iter(qn("w:r")):
        text = logical_text(run)
        if not text:
            continue
        props = run.find(qn("w:rPr"))
        value = {"text": text}
        for key, tag in (("bold", "b"), ("italic", "i"), ("underline", "u")):
            flag = None if props is None else props.find(qn("w:" + tag))
            if flag is not None:
                token = flag.get(qn("w:val"), "1")
                value[key] = token not in ("0", "false", "off", "none")
        parent = run.getparent()
        if parent.tag == qn("w:hyperlink"):
            rid = parent.get(qn("r:id"))
            value["href"] = doc.part.rels[rid].target_ref
        output.append(value)
    return output


def check_inline(block, element, doc, location):
    actual = logical_text(element)
    expected = block["text"]
    if actual != expected:
        import difflib
        changes = []
        for operation, a, b, c, e in difflib.SequenceMatcher(
                None, expected, actual, autojunk=False).get_opcodes():
            if operation != "equal":
                changes.append(f"{operation} source={expected[a:b]!r} docx={actual[c:e]!r}")
            if len(changes) == 3:
                break
        raise ValueError(f"Text differs at {location}\n" + "\n".join(changes))
    # Compare only explicitly captured formatting. Word may merge adjacent equal runs.
    if "runs" in block:
        expected_runs = []
        actual_values = []
        for run in block["runs"]:
            expected_runs.extend([run] * len(run["text"]))
        for run in actual_runs(element, doc):
            actual_values.extend([run] * len(run["text"]))
        require(len(expected_runs) == len(actual_values), f"Run length differs at {location}")
        for index, (source, written) in enumerate(zip(expected_runs, actual_values)):
            require(source.get("href") == written.get("href"),
                    f"Hyperlink differs at {location}, character {index}")
            for key in ("bold", "italic", "underline"):
                if key in source:
                    require(source[key] == written.get(key, False),
                            f"{key} differs at {location}, character {index}")
    else:
        require(not any("href" in run for run in actual_runs(element, doc)),
                f"Unexpected hyperlink at {location}")


def check_block(doc, block, element, location):
    kind = block["type"]
    if kind == "text":
        require(element.tag == qn("w:p"), f"Expected paragraph at {location}")
        check_inline(block, element, doc, location)
    elif kind == "table":
        require(element.tag == qn("w:tbl"), f"Expected table at {location}")
        rows = element.findall(qn("w:tr"))
        require(len(rows) == len(block["rows"]), f"Row count differs at {location}")
        for i, (row, source_row) in enumerate(zip(rows, block["rows"])):
            cells = row.findall(qn("w:tc"))
            require(len(cells) == len(source_row), f"Cell count differs at {location}")
            for j, (cell, expected) in enumerate(zip(cells, source_row)):
                paragraphs = cell.findall(qn("w:p"))
                require(len(paragraphs) == 1, f"Unexpected cell structure at {location}")
                check_inline(expected, paragraphs[0], doc, f"{location} row {i + 1} cell {j + 1}")
    elif kind == "image":
        require(element.tag == qn("w:p") and not logical_text(element),
                f"Unexpected text around image at {location}")
        pictures = element.xpath(".//a:blip")
        require(len(pictures) == 1, f"Image count differs at {location}")
        rid = pictures[0].get(qn("r:embed"))
        payload = doc.part.related_parts[rid].blob
        require(digest(payload) == block["sha256"], f"Image bytes differ at {location}")
        props = element.xpath(".//wp:docPr")
        require(len(props) == 1 and props[0].get("descr", "") == block.get("visible_text", ""),
                f"Image text differs at {location}")
        size = Image.from_blob(payload)
        extent = element.xpath(".//wp:extent")[0]
        require(abs(int(extent.get("cx")) / int(extent.get("cy")) -
                    size.px_width / size.px_height) < 0.002, f"Image distorted at {location}")
    else:
        require(element.tag == qn("w:p") and not logical_text(element),
                f"Unexpected text in rule at {location}")
        require(element.xpath("./w:pPr/w:pBdr"), f"Missing separator at {location}")


def c14n(element):
    return ET.tostring(element, method="c14n")


def check_base(base, doc):
    old = body_elements(base)
    new = body_elements(doc)
    require(len(new) >= len(old), "Base body lost elements")
    for index, (a, b) in enumerate(zip(old, new)):
        require(c14n(a) == c14n(b), f"Base body changed at element {index}")
    old_section = base.element.body.find(qn("w:sectPr"))
    new_section = doc.element.body.find(qn("w:sectPr"))
    require(c14n(old_section) == c14n(new_section), "Base page layout changed")
    by_name = {str(part.partname): part for part in doc.part.package.parts}
    for part in base.part.package.parts:
        if str(part.partname).startswith("/word/media/"):
            require(str(part.partname) in by_name and
                    part.blob == by_name[str(part.partname)].blob, "Base image changed")
    for style in base.styles.element:
        sid = style.get(qn("w:styleId"))
        if sid is not None:
            matches = doc.styles.element.xpath("./w:style[@w:styleId='" + sid + "']")
            require(matches and c14n(style) == c14n(matches[0]), f"Base style changed {sid}")


def check(data, doc, base=None):
    record = read_record(doc)
    require(record is not None, "Missing export record. Use the manual review procedure")
    expected = [normalized_message(item) for item in data["messages"]]
    stored = [normalized_message(item) for item in record["snapshot"]["messages"]]
    require(expected == stored, "Captured source differs from embedded export record")
    elements = body_elements(doc)
    spans = record["messages"]
    require(len(spans) == len(expected), "Message range count differs")
    cursor = 0
    counts = {"messages": len(expected), "text_blocks": 0, "tables": 0, "images": 0}
    for message, span in zip(data["messages"], spans):
        require(span["id"] == message["id"] and span["start"] == cursor, "Message order differs")
        require(span["stop"] - span["start"] == len(message["blocks"]), "Block count differs")
        require(span["stop"] <= len(elements), "Message range is out of bounds")
        for index, block in enumerate(message["blocks"]):
            check_block(doc, block, elements[cursor],
                        f"{message['id']} block {index + 1}")
            cursor += 1
            key = {"text": "text_blocks", "table": "tables", "image": "images"}.get(block["type"])
            if key:
                counts[key] += 1
    require(cursor == len(elements), "Unexpected content outside captured messages")
    require(len(doc.inline_shapes) == counts["images"], "Unexpected drawing in captured content")
    require(not doc.element.body.xpath(".//wp:anchor"), "Unexpected floating drawing")
    if base is not None:
        check_base(base, doc)
    counts["source_complete"] = data["source"]["complete"]
    counts["page_visual_review"] = "required separately"
    return counts


def build(args, data):
    require(data["source"]["complete"] or args.allow_partial,
            "Source is incomplete. Complete acquisition or use --allow-partial and disclose gaps")
    output = args.docx.resolve()
    require(not output.exists(), "Choose a fresh output filename")
    source_path = args.snapshot.resolve()
    root = source_path.parent
    if args.base:
        require(args.base.resolve() != output, "Output must differ from base")
        doc = Document(args.base)
        record = read_record(doc)
        require(record is not None, "Base has no capture record. Use the manual append procedure")
        count = len(record["snapshot"]["messages"])
        prefix = data["messages"][:count]
        require([normalized_message(x) for x in prefix] ==
                [normalized_message(x) for x in record["snapshot"]["messages"]],
                "An earlier message changed. Locate changes before appending")
        previous = copy.deepcopy(record["snapshot"])
        check(previous, doc)
        spans = list(record["messages"])
        additions = data["messages"][count:]
    else:
        doc = Document()
        setup_document(doc, data.get("layout", {}))
        doc.core_properties.title = data["source"]["title"]
        record = {}
        spans = []
        additions = data["messages"]
    for message in additions:
        start = len(body_elements(doc))
        for block in message["blocks"]:
            add_block(doc, block, message["role"], root)
        spans.append({"id": message["id"], "start": start, "stop": len(body_elements(doc))})
    write_record(doc, {"schema_version": 1, "snapshot": data, "messages": spans})
    buffer = io.BytesIO()
    doc.save(buffer)
    saved = Document(io.BytesIO(buffer.getvalue()))
    base = Document(args.base) if args.base else None
    report = check(data, saved, base)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        stream.write(buffer.getvalue())
    report["docx_sha256"] = digest(buffer.getvalue())
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("build", "check"):
        sub = commands.add_parser(name)
        sub.add_argument("snapshot", type=Path)
        sub.add_argument("docx", type=Path)
        sub.add_argument("--base", type=Path)
        if name == "build":
            sub.add_argument("--allow-partial", action="store_true")
    args = parser.parse_args()
    data = load_source(args.snapshot)
    if args.command == "build":
        report = build(args, data)
    else:
        report = check(data, Document(args.docx), Document(args.base) if args.base else None)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, ET.XMLSyntaxError) as error:
        print(f"ERROR {error}", file=sys.stderr)
        sys.exit(1)

