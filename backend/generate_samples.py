"""Generate the fictional demonstration PDFs from sample_content.py using PyMuPDF.

Run:  python generate_samples.py
"""
from __future__ import annotations

from pathlib import Path

from sample_content import DEMO_LABEL, DOCUMENTS

try:
    import pymupdf as fitz
except ImportError:  # pragma: no cover
    import fitz

PAGE_W, PAGE_H = 595, 842
MARGIN = 56
BODY_W = PAGE_W - 2 * MARGIN
NAVY, TEAL, AMBER = (0.063, 0.09, 0.165), (0.098, 0.78, 0.71), (0.96, 0.72, 0.38)


def _wrap_height(text: str, font: str, size: float, width: float) -> float:
    lines, line = 1, ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if fitz.get_text_length(trial, fontname=font, fontsize=size) > width and line:
            lines += 1
            line = word
        else:
            line = trial
    return lines * size * 1.4


def _write_block(page, y: float, text: str, font: str, size: float, color, indent: float = 0) -> float:
    height = _wrap_height(text, font, size, BODY_W - indent) + 4
    rect = fitz.Rect(MARGIN + indent, y, PAGE_W - MARGIN, y + height + size)
    rc = page.insert_textbox(rect, text, fontname=font, fontsize=size, color=color, lineheight=1.4)
    if rc < 0:
        raise RuntimeError(f"Text overflow while rendering: {text[:50]!r}")
    return y + height


def build_pdf(title: str, pages: list[str], out_path: Path) -> None:
    doc = fitz.open()
    total = len(pages)
    for index, content in enumerate(pages, start=1):
        page = doc.new_page(width=PAGE_W, height=PAGE_H)
        page.draw_rect(fitz.Rect(0, 0, PAGE_W, 34), color=None, fill=AMBER)
        page.insert_textbox(fitz.Rect(MARGIN, 10, PAGE_W - MARGIN, 32), DEMO_LABEL,
                            fontname="hebo", fontsize=8.5, color=NAVY, align=1)
        y = 58.0
        y = _write_block(page, y, f"LPU AcademicAssist - {title}", "hebo", 17, NAVY) + 10
        for block in [b.strip() for b in content.split("\n\n") if b.strip()]:
            for line in block.split("\n"):
                if line.startswith("# "):
                    y += 8
                    y = _write_block(page, y, line[2:], "hebo", 12.5, TEAL) + 5
                elif line.startswith("- "):
                    y = _write_block(page, y, "- " + line[2:], "helv", 10.5, NAVY, indent=14) + 3
                else:
                    y = _write_block(page, y, line, "helv", 10.5, NAVY) + 7
            if y > PAGE_H - 80:
                raise RuntimeError(f"{title}: page {index} overflows")
        page.draw_line((MARGIN, PAGE_H - 48), (PAGE_W - MARGIN, PAGE_H - 48), color=TEAL, width=0.8)
        page.insert_textbox(fitz.Rect(MARGIN, PAGE_H - 42, PAGE_W - MARGIN, PAGE_H - 24),
                            f"Page {index} of {total}", fontname="helv", fontsize=9, color=NAVY, align=2)
    doc.set_metadata({"title": f"{title} (DEMONSTRATION DATA)", "author": "LPU AcademicAssist AI demo"})
    doc.save(str(out_path))
    doc.close()


def generate_all(out_dir) -> list[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for spec in DOCUMENTS:
        path = out_dir / spec["filename"]
        build_pdf(spec["title"], spec["pages"], path)
        paths.append(path)
    return paths


if __name__ == "__main__":
    target = Path(__file__).parent / "documents"
    for p in generate_all(target):
        print("created", p)
