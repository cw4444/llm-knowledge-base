import typer
from pathlib import Path
from rich.console import Console
from rich.prompt import Prompt

from kb.config import (
    PROVIDERS,
    find_kb_root,
    load_project_config,
    save_project_config,
    load_keys,
    save_keys,
)

app = typer.Typer(
    name="kb",
    help="Personal knowledge base powered by LLMs.",
    no_args_is_help=True,
    add_completion=False,
)
console = Console()


# ---------------------------------------------------------------------------
# kb init
# ---------------------------------------------------------------------------

@app.command()
def init(
    path: Path = typer.Argument(None, help="Directory to initialise (default: current directory)"),
):
    """Initialise a new knowledge base in a directory."""
    target = (path or Path.cwd()).resolve()
    target.mkdir(parents=True, exist_ok=True)

    kb_dir = target / ".kb"
    if kb_dir.exists():
        console.print(f"[yellow]Already initialised at {target}[/yellow]")
        raise typer.Exit()

    kb_dir.mkdir()
    (target / "raw").mkdir(exist_ok=True)
    (target / "wiki").mkdir(exist_ok=True)
    save_project_config(target, {})

    console.print(f"\n[green]Done![/green] Knowledge base ready at: {target}\n")
    console.print("  [bold]kb key[/bold]               add your API key (do this first)")
    console.print("  [bold]kb add <url or file>[/bold]  ingest a document")
    console.print("  [bold]kb compile[/bold]            build your wiki")
    console.print("  [bold]kb ask \"question\"[/bold]    ask anything\n")


# ---------------------------------------------------------------------------
# kb key
# ---------------------------------------------------------------------------

@app.command()
def key(
    provider: str = typer.Option(
        None, "--provider", "-p",
        help="Provider to configure: anthropic, openai, xai",
    ),
):
    """Add or update an API key for a provider."""
    if provider and provider not in PROVIDERS:
        console.print(
            f"[red]Unknown provider '{provider}'.[/red] "
            f"Choose from: {', '.join(PROVIDERS)}"
        )
        raise typer.Exit(1)

    if not provider:
        console.print("\nWhich provider would you like to configure?\n")
        for i, (pid, info) in enumerate(PROVIDERS.items(), 1):
            console.print(f"  {i}. {info['name']}")
        choice = Prompt.ask("\nEnter number", choices=["1", "2", "3"])
        provider = list(PROVIDERS.keys())[int(choice) - 1]

    info = PROVIDERS[provider]
    api_key = Prompt.ask(f"\nPaste your {info['name']} API key", password=True)

    if not api_key.strip():
        console.print("[red]No key entered — nothing saved.[/red]")
        raise typer.Exit(1)

    keys = load_keys()
    keys[provider] = api_key.strip()
    save_keys(keys)

    root = find_kb_root()
    if root:
        config = load_project_config(root)
        config["provider"] = provider
        save_project_config(root, config)
        console.print(
            f"\n[green]{info['name']} key saved and set as default for this KB.[/green]\n"
        )
    else:
        console.print(f"\n[green]{info['name']} key saved globally.[/green]\n")


# ---------------------------------------------------------------------------
# kb add
# ---------------------------------------------------------------------------

@app.command()
def add(
    source: str = typer.Argument(..., help="URL or path to a file (.md, .txt, .pdf)"),
):
    """Add a web page or local file to the knowledge base."""
    root = _require_root()

    from kb.ingest import add_source

    console.print(f"[dim]Fetching:[/dim] {source}")
    out_path = add_source(source, root / "raw")
    rel = out_path.relative_to(root)
    console.print(f"[green]Saved:[/green] {rel}")
    console.print("\nRun [bold]kb compile[/bold] to update your wiki.")


# ---------------------------------------------------------------------------
# kb compile
# ---------------------------------------------------------------------------

@app.command()
def compile():
    """Compile raw documents into wiki articles using an LLM."""
    root = _require_root()

    from kb.compile import compile_wiki
    compile_wiki(root)


# ---------------------------------------------------------------------------
# kb ask
# ---------------------------------------------------------------------------

@app.command()
def ask(
    question: str = typer.Argument(..., help="Question to ask about your knowledge base"),
):
    """Ask a question about your knowledge base."""
    root = _require_root()

    from kb.ask import ask_question
    ask_question(question, root)


# ---------------------------------------------------------------------------
# kb status
# ---------------------------------------------------------------------------

@app.command()
def status():
    """Show the current knowledge base status."""
    root = _require_root()

    raw_dir = root / "raw"
    wiki_dir = root / "wiki"

    raw_files = list(raw_dir.glob("*")) if raw_dir.exists() else []
    wiki_files = list(wiki_dir.glob("**/*.md")) if wiki_dir.exists() else []

    config = load_project_config(root)
    provider = config.get("provider", "auto-detect")
    model = config.get("model", "default")

    console.print(f"\n[bold]Knowledge Base:[/bold] {root}")
    console.print(f"  Provider:       {provider}  (model: {model})")
    console.print(f"  Raw documents:  {len(raw_files)}")
    console.print(f"  Wiki articles:  {len(wiki_files)}\n")

    if wiki_files:
        console.print("[bold]Wiki files:[/bold]")
        for f in sorted(wiki_files):
            console.print(f"  {f.relative_to(root)}")
        console.print()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _require_root() -> Path:
    root = find_kb_root()
    if root is None:
        console.print(
            "[red]Not inside a knowledge base.[/red] "
            "Run [bold]kb init[/bold] to create one here."
        )
        raise typer.Exit(1)
    return root


if __name__ == "__main__":
    app()
