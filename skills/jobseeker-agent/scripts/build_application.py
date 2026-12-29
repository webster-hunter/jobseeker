#!/usr/bin/env python3
"""Check an application against the career bank, then build .docx, .txt, .pdf and a claim check sheet.

Usage: python build_application.py content.json --bank career_bank.md --out output/
Exit codes: 0 built, 1 claim check failed, 2 bad input.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FACT = re.compile(r"^\s*(?:[-*+\u2022]\s*)?\[(F\d{3,})\]\s*(.+?)\s*$")
ESCAPE = re.compile(r"\\([\[\]()_*.;#~-])")  # Markdown exports escape these
STATUS = re.compile(r"\((confirmed|unverified)\b[^()]*\)\s*$", re.I)
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
WORDS = {w: str(n) for n, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve".split())}


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(2)


def load_bank(path):
    facts = {}
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        match = FACT.match(ESCAPE.sub(r"\1", line))
        if not match:
            continue
        fact_id, body = match.groups()
        if fact_id in facts:
            fail(f"{fact_id} appears twice in the bank (line {number}). IDs must be unique.")
        status = STATUS.search(body)
        facts[fact_id] = {
            # The source note is dropped so its digits cannot vouch for a claim.
            "text": body[:status.start()] if status else body,
            "status": status.group(1).lower() if status else "missing",
        }
    if not facts:
        fail(f"No facts found in {path}. Expected lines like '- [F001] ... (confirmed; source)'.")
    return facts


def numbers(text, spelled=False):
    found = {n.replace(",", "") for n in NUMBER.findall(text)}
    if spelled:
        found |= {WORDS[w] for w in re.findall(r"[a-z]+", text.lower()) if w in WORDS}
    return found


def claims(doc):
    """Yield (location, text, refs) for everything that says something about the user."""
    if doc.get("summary"):
        yield "summary", doc["summary"]["text"], doc["summary"].get("refs")
    for section in doc.get("sections", []):
        where = section["heading"]
        for item in section.get("items", []):
            yield where, item["text"], item.get("refs")
        for entry in section.get("entries", []):
            text = " ".join(entry.get(k, "") for k in ("title", "org", "location", "dates"))
            yield f"{where} heading", text, entry.get("refs")
            for bullet in entry.get("bullets", []):
                yield f"{where}: {entry['title']}", bullet["text"], bullet.get("refs")
    for i, para in enumerate(doc.get("paragraphs", []), 1):
        yield f"paragraph {i}", para["text"], para.get("refs")


def check(doc, facts):
    """Return (problems, unchecked labels, rows for the claim check sheet)."""
    problems, unchecked, rows = [], [], []
    for where, text, refs in claims(doc):
        label = f"[{where}] \"{text[:70]}\""
        if not refs:
            problems.append(f"{label}: no refs")
            continue
        if refs == ["none"]:
            unchecked.append(label)
            rows.append((where, text, "NO FACTS. This line must say nothing about the person's history."))
            continue
        source = ""
        for ref in refs:
            if ref not in facts:
                problems.append(f"{label}: {ref} is not in the bank")
            elif facts[ref]["status"] != "confirmed":
                problems.append(f"{label}: {ref} is {facts[ref]['status']}, not confirmed")
            else:
                source += " " + facts[ref]["text"]
        extra = numbers(text) - numbers(source, spelled=True)
        if source and extra:
            problems.append(f"{label}: number(s) {', '.join(sorted(extra))} not in the cited facts")
        rows.append((where, text, " / ".join(f"{r}: {facts[r]['text'].strip()}" for r in refs if r in facts)))
    return problems, unchecked, rows


def build_claim_sheet(doc, rows):
    def cell(value):
        return value.replace("|", "/").replace("\n", " ")
    lines = [
        f"# Claim check: {doc['file_name']}", "",
        "Each line of the document beside the career record facts it rests on. A line passes only if",
        "the facts fully support it: same role, same scale, same numbers, nothing added.", "",
        "| Row | Where | Line in the document | Facts it rests on |", "|---|---|---|---|",
    ]
    lines += [f"| {n} | {cell(where)} | {cell(text)} | {cell(source)} |"
              for n, (where, text, source) in enumerate(rows, 1)]
    return "\n".join(lines) + "\n"


def add_link(paragraph, label, url):
    from docx.opc.constants import RELATIONSHIP_TYPE
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), paragraph.part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True))
    run = paragraph.add_run(label)
    run.font.underline = True
    link.append(run._r)
    paragraph._p.append(link)


def build_docx(doc, path):
    from docx import Document
    from docx.enum.text import WD_TAB_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor

    letter = doc["type"] == "letter"
    out = Document()
    page = out.sections[0]
    page.page_width, page.page_height = Inches(8.5), Inches(11)
    margin = Inches(1 if letter else 0.8)
    page.left_margin = page.right_margin = page.top_margin = page.bottom_margin = margin
    width = page.page_width - 2 * margin

    normal = out.styles["Normal"]
    normal.font.name, normal.font.size = "Calibri", Pt(11)
    normal.paragraph_format.space_after = Pt(0)
    for name, size, before, after in (("Title", 20, 0, 2), ("Heading 1", 12, 11, 4)):
        style = out.styles[name]
        style.font.name, style.font.size, style.font.bold = "Calibri", Pt(size), True
        style.font.color.rgb = RGBColor(0, 0, 0)
        fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
        for attr in list(fonts.attrib):
            if "Theme" in attr:
                del fonts.attrib[attr]
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        borders = style.element.get_or_add_pPr().find(qn("w:pBdr"))
        if borders is not None:
            borders.getparent().remove(borders)
    out.core_properties.author = doc["name"]
    out.core_properties.title = doc["file_name"].replace("_", " ")

    out.add_paragraph(doc["name"], style="Title")
    header = out.add_paragraph(" | ".join(doc.get("contact", [])))
    for i, link in enumerate(doc.get("links", [])):
        if i or doc.get("contact"):
            header.add_run(" | ")
        add_link(header, link["label"], link["url"])

    if letter:
        header.paragraph_format.space_after = Pt(18)
        if doc.get("date"):
            out.add_paragraph(doc["date"]).paragraph_format.space_after = Pt(12)
        for line in doc.get("recipient", []):
            out.add_paragraph(line)
        out.add_paragraph(doc["salutation"]).paragraph_format.space_before = Pt(12)
        for para in doc["paragraphs"]:
            p = out.add_paragraph(para["text"])
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.line_spacing = 1.1
        out.add_paragraph(doc.get("closing", "Sincerely,")).paragraph_format.space_before = Pt(12)
        out.add_paragraph(doc["name"]).paragraph_format.space_before = Pt(12)
    else:
        if doc.get("summary"):
            out.add_paragraph(doc["summary"]["text"]).paragraph_format.space_before = Pt(8)
        for section in doc.get("sections", []):
            heading = out.add_paragraph(section["heading"], style="Heading 1")
            border = OxmlElement("w:pBdr")
            line = OxmlElement("w:bottom")
            for key, value in (("val", "single"), ("sz", "6"), ("space", "1"), ("color", "808080")):
                line.set(qn(f"w:{key}"), value)
            border.append(line)
            ppr = heading._p.get_or_add_pPr()
            ppr.insert_element_before(border, "w:shd", "w:tabs", "w:spacing", "w:ind", "w:jc", "w:rPr")
            for item in section.get("items", []):
                out.add_paragraph(item["text"]).paragraph_format.space_after = Pt(2)
            for n, entry in enumerate(section.get("entries", [])):
                p = out.add_paragraph()
                p.paragraph_format.space_before = Pt(7 if n else 0)
                p.paragraph_format.keep_with_next = bool(entry.get("bullets") or entry.get("org"))
                p.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
                p.add_run(entry["title"]).bold = True
                if entry.get("dates"):
                    p.add_run("\t" + entry["dates"])
                org = ", ".join(x for x in (entry.get("org"), entry.get("location")) if x)
                if org:
                    p = out.add_paragraph(org)
                    p.paragraph_format.keep_with_next = bool(entry.get("bullets"))
                for bullet in entry.get("bullets", []):
                    p = out.add_paragraph(bullet["text"], style="List Bullet")
                    p.paragraph_format.space_before = Pt(2)
    out.save(path)


def build_txt(doc):
    lines = [doc["name"], " | ".join(doc.get("contact", []))]
    lines += [f"{link['label']}: {link['url']}" for link in doc.get("links", [])]
    if doc["type"] == "letter":
        lines += ["", doc.get("date", ""), "", *doc.get("recipient", []), "", doc["salutation"]]
        for para in doc["paragraphs"]:
            lines += ["", para["text"]]
        lines += ["", doc.get("closing", "Sincerely,"), doc["name"]]
    else:
        if doc.get("summary"):
            lines += ["", doc["summary"]["text"]]
        for section in doc.get("sections", []):
            lines += ["", section["heading"].upper()]
            lines += [item["text"] for item in section.get("items", [])]
            for n, entry in enumerate(section.get("entries", [])):
                if n:
                    lines.append("")
                parts = (entry["title"], entry.get("org"), entry.get("location"), entry.get("dates"))
                lines.append(" | ".join(x for x in parts if x))
                lines += ["- " + b["text"] for b in entry.get("bullets", [])]
    return "\n".join(lines) + "\n"


def build_pdf(docx_path, out_dir):
    office = shutil.which("soffice") or shutil.which("libreoffice")
    if not office:
        return None
    with tempfile.TemporaryDirectory() as profile:
        try:
            subprocess.run(
                [office, f"-env:UserInstallation={Path(profile).as_uri()}", "--headless",
                 "--convert-to", "pdf", "--outdir", str(out_dir), str(docx_path)],
                check=True, capture_output=True, timeout=120)
        except (subprocess.SubprocessError, OSError):
            return None
    pdf = docx_path.with_suffix(".pdf")
    return pdf if pdf.exists() else None


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("content", type=Path)
    parser.add_argument("--bank", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("output"))
    args = parser.parse_args()

    for path in (args.content, args.bank):
        if not path.is_file():
            fail(f"File not found: {path}")
    try:
        doc = json.loads(args.content.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as error:
        fail(f"{args.content} is not valid JSON: {error}")
    if doc.get("type") not in ("resume", "cv", "letter"):
        fail('"type" must be resume, cv or letter')
    required = ["name", "file_name"] + (
        ["salutation", "paragraphs"] if doc["type"] == "letter" else ["sections"])
    missing = [key for key in required if not doc.get(key)]
    if missing:
        fail(f"Missing in {args.content}: {', '.join(missing)}")
    if not re.fullmatch(r"[\w.-]+", doc["file_name"]):
        fail('"file_name" may use only letters, digits, dot, dash and underscore')

    try:
        problems, unchecked, rows = check(doc, load_bank(args.bank))
    except (KeyError, TypeError, AttributeError) as error:
        fail(f"{args.content} does not match the example format ({error!r}). See the assets folder.")
    if problems:
        print("CLAIM CHECK FAILED. Nothing was built.\n")
        print("\n".join(f"  {p}" for p in problems))
        sys.exit(1)
    print("Claim check passed (IDs and numbers only; still read the wording against the bank).")
    for label in unchecked:
        print(f"  Not checked, refs none: {label}")

    try:
        import docx  # noqa: F401
    except ImportError:
        fail("python-docx is missing. Run: pip install python-docx")
    args.out.mkdir(parents=True, exist_ok=True)
    docx_path = args.out / f"{doc['file_name']}.docx"
    build_docx(doc, docx_path)
    txt_path = args.out / f"{doc['file_name']}.txt"
    txt_path.write_text(build_txt(doc), encoding="utf-8")
    sheet_path = args.out / f"{doc['file_name']}_claim_check.md"
    sheet_path.write_text(build_claim_sheet(doc, rows), encoding="utf-8")
    pdf = build_pdf(docx_path, args.out)
    print(f"Built {docx_path}\nBuilt {txt_path}\nBuilt {sheet_path} (review it before delivering)")
    print(f"Built {pdf}" if pdf else "No PDF made (LibreOffice unavailable). Export one from the .docx.")


if __name__ == "__main__":
    main()
