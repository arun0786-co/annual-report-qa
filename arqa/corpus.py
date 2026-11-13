"""Reports: download, check, split into pages, cache."""

import hashlib
import json
import subprocess
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


@dataclass
class Page:
    number: int  # 1-based PDF page, which is what a PDF viewer jumps to
    text: str


@dataclass
class Report:
    id: str
    company: str
    aliases: list[str]
    fiscal_year: int  # year in which the fiscal year ends (31 March)
    url: str
    sha256: str
    pages: list[Page] = field(default_factory=list, repr=False)

    @property
    def pdf(self) -> Path:
        return DATA / f"{self.id}.pdf"

    @property
    def cache(self) -> Path:
        return DATA / f"{self.id}.pages.jsonl"


def load_config(path: Path = ROOT / "reports.toml") -> list[Report]:
    with open(path, "rb") as f:
        return [Report(**r) for r in tomllib.load(f)["report"]]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fetch(report: Report, log=print) -> None:
    """Download the PDF unless a copy with the right hash is already there."""
    DATA.mkdir(exist_ok=True)
    if report.pdf.exists() and sha256(report.pdf) == report.sha256:
        log(f"{report.id}: present")
        return
    # curl rather than urllib: some of these hosts fail Python's certificate store
    subprocess.run(["curl", "-sSfL", "--max-time", "900", "-o", str(report.pdf), report.url], check=True)
    got = sha256(report.pdf)
    if got != report.sha256:
        raise ValueError(f"{report.id}: hash {got} does not match reports.toml; the file may have been replaced")
    log(f"{report.id}: downloaded")


def extract_pages(pdf: Path) -> list[Page]:
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(str(pdf))
    try:
        return [Page(i + 1, doc[i].get_textpage().get_text_range()) for i in range(len(doc))]
    finally:
        doc.close()


def load_pages(report: Report) -> Report:
    """Fill report.pages from the cache, building it from the PDF the first time."""
    if not report.cache.exists() or report.cache.stat().st_mtime < report.pdf.stat().st_mtime:
        pages = extract_pages(report.pdf)
        with open(report.cache, "w") as f:
            for p in pages:
                f.write(json.dumps({"page": p.number, "text": p.text}) + "\n")
    with open(report.cache) as f:
        report.pages = [Page(d["page"], d["text"]) for d in map(json.loads, f)]
    return report


def load_corpus(ids=None) -> dict[str, Report]:
    reports = [r for r in load_config() if ids is None or r.id in ids]
    return {r.id: load_pages(r) for r in reports}
