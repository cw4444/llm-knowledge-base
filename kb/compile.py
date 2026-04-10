import re
from pathlib import Path

from rich.console import Console

console = Console()

# Max chars per raw doc before we truncate to keep within context limits.
# ~20k chars ≈ ~5k tokens — sensible ceiling per document.
MAX_DOC_CHARS = 20_000

SYSTEM_PROMPT = """\
You are a knowledge base compiler. Your job is to read source documents and \
organise them into a clean, well-structured wiki made of Markdown files.

Rules for the wiki:
- Each article covers one concept, tool, person, or topic
- Use standard Markdown (no HTML)
- Cross-reference articles with [[wikilink]] style links, e.g. [[machine-learning]]
- Every article starts with YAML frontmatter: title, tags (list), related (list of slugs)
- wiki/index.md is the master index: one-line summaries + links to every article
- Every article ends with a ## Sources section citing the raw/ filenames it draws from
- If existing wiki files are provided, update them rather than starting from scratch

Output format — one block per file, nothing else outside the blocks:

=== FILE: wiki/index.md ===
[content]
=== END FILE ===

=== FILE: wiki/some-concept.md ===
[content]
=== END FILE ===
"""


def _read_dir(directory: Path, glob: str, truncate: bool = False) -> list[tuple[str, str]]:
    docs = []
    for f in sorted(directory.glob(glob)):
        if not f.is_file():
            continue
        try:
            content = f.read_text(encoding="utf-8", errors="replace")
            if truncate and len(content) > MAX_DOC_CHARS:
                content = content[:MAX_DOC_CHARS] + "\n\n[... truncated — document continues ...]"
            docs.append((f.name, content))
        except Exception as e:
            console.print(f"[yellow]Warning: could not read {f.name}: {e}[/yellow]")
    return docs


def _parse_file_blocks(response: str) -> list[tuple[str, str]]:
    """Extract === FILE: path === ... === END FILE === blocks from LLM output."""
    pattern = re.compile(
        r"===\s*FILE:\s*(.+?)\s*===\n(.*?)=== END FILE ===",
        re.DOTALL,
    )
    return [(m.group(1).strip(), m.group(2).strip()) for m in pattern.finditer(response)]


def compile_wiki(root: Path):
    from kb.llm import complete

    raw_dir = root / "raw"
    wiki_dir = root / "wiki"

    if not raw_dir.exists() or not any(raw_dir.iterdir()):
        raise SystemExit("raw/ is empty. Add documents first with `kb add <url or file>`.")

    raw_docs = _read_dir(raw_dir, "*.md", truncate=True)
    raw_docs += _read_dir(raw_dir, "*.txt", truncate=True)

    if not raw_docs:
        raise SystemExit("No readable documents found in raw/.")

    console.print(f"[bold]Compiling {len(raw_docs)} source document(s) into wiki...[/bold]")

    # Build the user message
    parts: list[str] = []

    existing_wiki = _read_dir(wiki_dir, "**/*.md") if wiki_dir.exists() else []
    if existing_wiki:
        parts.append("## Existing wiki (update, do not replace):\n")
        for name, content in existing_wiki:
            parts.append(f"--- wiki/{name} ---\n{content}\n")

    parts.append("## Source documents to incorporate:\n")
    for name, content in raw_docs:
        parts.append(f"--- raw/{name} ---\n{content}\n")

    user_message = "\n".join(parts)

    with console.status("[dim]Thinking...[/dim]", spinner="dots"):
        response = complete(
            messages=[{"role": "user", "content": user_message}],
            system=SYSTEM_PROMPT,
            root=root,
        )

    files = _parse_file_blocks(response)

    if not files:
        console.print("\n[red]Error:[/red] The model did not return any file blocks.")
        console.print("[dim]Raw response:[/dim]")
        console.print(response[:2000])
        raise SystemExit(1)

    wiki_dir.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for rel_path, content in files:
        out = root / rel_path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(content + "\n", encoding="utf-8")
        written.append(rel_path)

    console.print(f"\n[green]Wrote {len(written)} wiki file(s):[/green]")
    for p in written:
        console.print(f"  {p}")
