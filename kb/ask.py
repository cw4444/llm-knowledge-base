from pathlib import Path

from rich.console import Console
from rich.markdown import Markdown

console = Console()

SYSTEM_PROMPT = """\
You are a research assistant with access to a personal knowledge base wiki.
Answer the user's question using the wiki content provided.
Be specific and cite which wiki articles support your answer (use the filename).
If the wiki does not contain enough information to answer well, say so clearly — \
do not invent facts.
Format your answer in Markdown.
"""

# If the total wiki content exceeds this, warn the user.
WARN_CHARS = 400_000


def _load_wiki(wiki_dir: Path) -> str:
    if not wiki_dir.exists():
        return ""
    parts = []
    for f in sorted(wiki_dir.glob("**/*.md")):
        rel = f.relative_to(wiki_dir.parent).as_posix()
        try:
            parts.append(f"--- {rel} ---\n{f.read_text(encoding='utf-8', errors='replace')}")
        except Exception:
            pass
    return "\n\n".join(parts)


def ask_question(question: str, root: Path):
    from kb.llm import stream as llm_stream

    wiki_content = _load_wiki(root / "wiki")

    if not wiki_content.strip():
        raise SystemExit(
            "Wiki is empty. Run `kb compile` first to build it from your sources."
        )

    if len(wiki_content) > WARN_CHARS:
        console.print(
            f"[yellow]Note:[/yellow] Wiki is large ({len(wiki_content):,} chars). "
            "The model will see all of it — large wikis may hit token limits."
        )

    user_content = (
        f"## Knowledge Base Wiki\n\n{wiki_content}\n\n"
        f"## Question\n\n{question}"
    )

    console.print(f"\n[bold]Q:[/bold] {question}\n")

    answer_parts: list[str] = []
    for token in llm_stream(
        messages=[{"role": "user", "content": user_content}],
        system=SYSTEM_PROMPT,
        root=root,
    ):
        print(token, end="", flush=True)
        answer_parts.append(token)

    print("\n")
