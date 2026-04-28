import os
import sys
from datetime import datetime, timezone

import click
import questionary
from rich import box
from rich.columns import Columns
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule
from rich.table import Table
from rich.text import Text

from techzie import storage
from techzie.api import generate_ideas
from techzie.ingredients import (
    FORMATS,
    PILLAR_BLENDS,
    sample,
)
from techzie.prompts import build_prompt

console = Console()


# ─── helpers ──────────────────────────────────────────────────────────────────


def _require_init() -> None:
    if not storage.is_storage_initialized():
        console.print(
            "[bold red]Storage not initialized.[/] Run [bold]techzie-ideas init[/] first."
        )
        sys.exit(1)


def _short_id(idea_id: str) -> str:
    return idea_id[:8]


def _render_idea(idea: dict, index: int) -> None:
    """Print one idea card using Rich."""
    title = idea.get("title", "Untitled")
    idea_id = idea.get("idea_id", "")
    tone = idea.get("tone_mode", "")
    complexity = idea.get("complexity", "?")
    thesis = idea.get("thesis", "")
    thumbnail = idea.get("thumbnail", "")
    cold_open = idea.get("cold_open", "")
    audience_fit = idea.get("audience_fit", "")
    outline = idea.get("outline", {})

    header = Text()
    header.append(f"IDEA {index}", style="bold yellow")
    header.append(f"  ·  id: {_short_id(idea_id)}", style="dim")
    header.append(f"  ·  tone: {tone}", style="cyan")
    header.append(f"  ·  complexity: {complexity}/5", style="magenta")

    table = Table(show_header=False, box=box.SIMPLE, padding=(0, 1))
    table.add_column(style="bold dim", width=16)
    table.add_column()

    table.add_row("Title", f"[bold white]{title}[/]")
    table.add_row("Thumbnail", thumbnail)
    table.add_row("Thesis", f"[italic]{thesis}[/]")
    table.add_row("Cold open", cold_open)
    table.add_row("Audience fit", audience_fit)

    if outline:
        outline_text = (
            f"[dim]Hook:[/] {outline.get('hook', '')}\n"
            f"[dim]Conflict:[/] {outline.get('conflict', '')}\n"
            f"[dim]Resolution:[/] {outline.get('resolution', '')}\n"
            f"[dim]Next hook:[/] {outline.get('next_hook', '')}"
        )
        table.add_row("Outline", outline_text)

    panel = Panel(table, title=header, border_style="yellow", padding=(0, 1))
    console.print(panel)
    console.print()


def _render_ingredients(ing) -> None:
    table = Table(show_header=False, box=box.SIMPLE, padding=(0, 1))
    table.add_column(style="bold dim", width=18)
    table.add_column(style="green")
    table.add_row("Angle", ing.angle)
    table.add_row("Format", ing.format)
    table.add_row("Timeliness", ing.timeliness)
    table.add_row("Emotional hook", ing.emotional_hook)
    table.add_row("Pillar blend", ing.pillar_blend)
    table.add_row("Wildcards", ", ".join(ing.wildcards))
    table.add_row("Seed", str(ing.seed))
    console.print(Panel(table, title="[bold]Sampled Ingredients[/]", border_style="dim", padding=(0, 1)))
    console.print()


# ─── entry point ──────────────────────────────────────────────────────────────


@click.group()
def main():
    """techzie-ideas — YouTube idea generator for @techziechannel"""


# ─── init ─────────────────────────────────────────────────────────────────────


@main.command()
def init():
    """Create ~/.techzie/ with empty history, pinned, and rejected files."""
    storage.init_storage()
    console.print(f"[bold green]Initialized[/] storage at [cyan]{storage.TECHZIE_DIR}[/]")


# ─── generate ─────────────────────────────────────────────────────────────────


@main.command()
@click.option("--chaos", is_flag=True, help="Double wildcards, drop one constraint — for weird ideas.")
@click.option("--verbose", is_flag=True, help="Print the full prompt sent to Claude.")
def generate(chaos: bool, verbose: bool):
    """Generate 3 YouTube video ideas via interactive prompts."""
    _require_init()

    console.print()
    console.print(Rule("[bold yellow]techzie-ideas[/]", style="yellow"))
    console.print()

    if chaos:
        console.print(Panel(
            "[bold magenta]CHAOS MODE[/] — double wildcards, one constraint dropped",
            border_style="magenta",
            padding=(0, 2),
        ))
        console.print()

    # ── prompts ──────────────────────────────────────────────────────────────

    brain_dump = questionary.text(
        "What's on your mind tech-wise this week? Apple news, frustrations, things you've been using — type anything.",
        style=questionary.Style([("question", "bold cyan"), ("answer", "white")]),
    ).ask()

    if brain_dump is None:
        console.print("[dim]Cancelled.[/]")
        return

    energy = questionary.select(
        "Energy level?",
        choices=["chill", "focused", "pumped", "drained"],
    ).ask()

    production_budget = questionary.select(
        "Production budget?",
        choices=["quick (<1 day)", "standard week", "polished sponsor-tier"],
    ).ask()

    sponsor_context = questionary.select(
        "Sponsor context?",
        choices=["organic", "sponsored", "either"],
    ).ask()

    sponsor_brand = None
    sponsor_product = None
    if sponsor_context == "sponsored":
        sponsor_brand = questionary.text("Brand name?").ask()
        sponsor_product = questionary.text("One-line product description?").ask()

    avoid = questionary.text(
        "Anything you don't want to make right now? (press Enter to skip)",
        default="",
    ).ask()

    lock_choice = questionary.select(
        "Lock anything?",
        choices=[
            "let system choose",
            "lock pillar",
            "lock format",
        ],
    ).ask()

    locked_pillar = None
    locked_format = None

    if lock_choice == "lock pillar":
        locked_pillar = questionary.select(
            "Pick a pillar:",
            choices=PILLAR_BLENDS,
        ).ask()
    elif lock_choice == "lock format":
        locked_format = questionary.select(
            "Pick a format:",
            choices=FORMATS,
        ).ask()

    # ── sampling ─────────────────────────────────────────────────────────────

    seed_override = os.environ.get("TECHZIE_SEED")
    seed = int(seed_override) if seed_override else None

    ingredients = sample(
        seed=seed,
        locked_pillar=locked_pillar,
        locked_format=locked_format,
        chaos=chaos,
    )

    console.print()
    _render_ingredients(ingredients)

    user_inputs = {
        "brain_dump": brain_dump,
        "energy": energy,
        "production_budget": production_budget,
        "sponsor_context": sponsor_context,
        "sponsor_brand": sponsor_brand,
        "sponsor_product": sponsor_product,
        "avoid": avoid or None,
        "locked_pillar": locked_pillar,
        "locked_format": locked_format,
        "chaos": chaos,
    }

    recent_ideas = storage.last_n_ideas(20)
    rejected_summaries = storage.load_rejected_summaries()

    prompt = build_prompt(
        user_inputs=user_inputs,
        ingredients=ingredients,
        recent_ideas=recent_ideas,
        rejected_summaries=rejected_summaries,
    )

    if verbose:
        console.print(Rule("[dim]Full prompt[/]", style="dim"))
        console.print(prompt)
        console.print(Rule(style="dim"))
        console.print()

    # ── call Claude ──────────────────────────────────────────────────────────

    with console.status("[bold yellow]Generating ideas with Claude…[/]", spinner="dots"):
        try:
            ideas = generate_ideas(prompt)
        except Exception as exc:
            console.print(f"[bold red]Error:[/] {exc}")
            sys.exit(1)

    # ── save ─────────────────────────────────────────────────────────────────

    stamped_ideas = storage.save_session(
        user_inputs=user_inputs,
        ingredients_sampled=ingredients.to_dict(),
        ideas_generated=ideas,
        seed=ingredients.seed,
    )

    # ── display ──────────────────────────────────────────────────────────────

    console.print(Rule("[bold yellow]3 Ideas[/]", style="yellow"))
    console.print()

    for i, idea in enumerate(stamped_ideas, start=1):
        _render_idea(idea, i)

    console.print(
        "[dim]Use [bold]techzie-ideas pin <id>[/bold] or "
        "[bold]techzie-ideas reject <id>[/bold] with the 8-char id shown above.[/]"
    )
    console.print()


# ─── history ──────────────────────────────────────────────────────────────────


@main.command()
@click.option("--search", default=None, metavar="KEYWORD", help="Filter ideas by keyword.")
def history(search: str | None):
    """Show recent ideas with timestamps and idea IDs."""
    _require_init()

    if search:
        ideas = storage.search_history(search)
        header = f'Search results for "[bold]{search}[/]"'
    else:
        ideas = storage.last_n_ideas(20)
        header = "Last 20 ideas"

    if not ideas:
        console.print("[dim]No ideas found.[/]")
        return

    table = Table(
        title=header,
        box=box.ROUNDED,
        show_lines=True,
        border_style="dim",
    )
    table.add_column("ID", style="dim", width=10)
    table.add_column("Date", style="dim", width=12)
    table.add_column("Title", style="bold white", min_width=30)
    table.add_column("Thesis", style="italic", min_width=40)

    for idea in ideas:
        ts = idea.get("timestamp", "")
        date_str = ""
        if ts:
            try:
                dt = datetime.fromisoformat(ts)
                date_str = dt.strftime("%b %d %Y")
            except ValueError:
                date_str = ts[:10]

        table.add_row(
            _short_id(idea.get("idea_id", "")),
            date_str,
            idea.get("title", ""),
            idea.get("thesis", ""),
        )

    console.print()
    console.print(table)
    console.print()


# ─── pin ──────────────────────────────────────────────────────────────────────


@main.command()
@click.argument("idea_id")
def pin(idea_id: str):
    """Mark an idea as in-production. Future generations will avoid similar ideas."""
    _require_init()
    idea = storage.pin_idea(idea_id)
    if not idea:
        console.print(f"[bold red]No idea found[/] with ID starting with [cyan]{idea_id}[/]")
        sys.exit(1)
    console.print(
        f"[bold green]Pinned:[/] [white]{idea.get('title', '')}[/]\n"
        f"[dim]Future generations will treat this topic as in-production and avoid it.[/]"
    )


# ─── reject ───────────────────────────────────────────────────────────────────


@main.command()
@click.argument("idea_id")
def reject(idea_id: str):
    """Mark an idea as bad. Future generations use it as an anti-example."""
    _require_init()
    idea = storage.reject_idea(idea_id)
    if not idea:
        console.print(f"[bold red]No idea found[/] with ID starting with [cyan]{idea_id}[/]")
        sys.exit(1)
    console.print(
        f"[bold red]Rejected:[/] [white]{idea.get('title', '')}[/]\n"
        f"[dim]Future generations will use this as an explicit anti-example.[/]"
    )
