import re
import shutil
from pathlib import Path
from urllib.parse import urlparse


def _slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    return text[:80].strip("-") or "document"


def _unique_path(path: Path) -> Path:
    """Return path, appending -1, -2, etc. if it already exists."""
    if not path.exists():
        return path
    stem, suffix = path.stem, path.suffix
    counter = 1
    while True:
        candidate = path.parent / f"{stem}-{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def _fetch_url(url: str) -> tuple[str, str]:
    """Fetch a URL and return (title, markdown_content)."""
    try:
        import trafilatura
    except ImportError:
        raise SystemExit("trafilatura not installed — run: pip install trafilatura")

    downloaded = trafilatura.fetch_url(url)
    if not downloaded:
        raise SystemExit(f"Could not fetch: {url}")

    metadata = trafilatura.extract_metadata(downloaded)
    title = (metadata.title if metadata else None) or urlparse(url).netloc

    content = trafilatura.extract(
        downloaded,
        output_format="markdown",
        include_links=True,
        include_images=False,
        favor_recall=True,
    )
    if not content:
        raise SystemExit(f"Could not extract readable content from: {url}")

    markdown = f"# {title}\n\n> Source: {url}\n\n{content}"
    return title, markdown


def _read_pdf(path: Path) -> str:
    """Extract text from a PDF and return as markdown."""
    try:
        from pypdf import PdfReader
    except ImportError:
        raise SystemExit("pypdf not installed — run: pip install pypdf")

    reader = PdfReader(path)
    pages = []
    for i, page in enumerate(reader.pages, 1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append(f"## Page {i}\n\n{text}")

    if not pages:
        raise SystemExit(f"Could not extract any text from: {path.name}")

    return f"# {path.stem}\n\n> Source: {path.name}\n\n" + "\n\n".join(pages)


def add_source(source: str, raw_dir: Path) -> Path:
    """Ingest a URL or local file into raw/. Returns the saved file path."""
    raw_dir.mkdir(parents=True, exist_ok=True)

    # --- URL ---
    if source.startswith("http://") or source.startswith("https://"):
        title, content = _fetch_url(source)
        out_path = _unique_path(raw_dir / f"{_slugify(title)}.md")
        out_path.write_text(content, encoding="utf-8")
        return out_path

    # --- Local file ---
    src = Path(source).resolve()
    if not src.exists():
        raise SystemExit(f"File not found: {source}")

    suffix = src.suffix.lower()

    if suffix == ".pdf":
        content = _read_pdf(src)
        out_path = _unique_path(raw_dir / f"{_slugify(src.stem)}.md")
        out_path.write_text(content, encoding="utf-8")
        return out_path

    if suffix in (".md", ".txt", ".markdown"):
        out_path = _unique_path(raw_dir / src.name)
        shutil.copy2(src, out_path)
        return out_path

    raise SystemExit(
        f"Unsupported file type: {src.suffix}\n"
        "Supported inputs: URLs, .md, .txt, .pdf"
    )
