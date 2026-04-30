"""survey-gen CLI."""

from __future__ import annotations

import json
from pathlib import Path

import click

from .generate import generate


@click.group()
def cli() -> None:
    """Survey generator with debiased wording."""


@cli.command()
@click.option("--goals", required=True, help="Comma-separated research goals")
@click.option("--audience", required=True)
@click.option("--max-q", type=int, default=12, show_default=True)
@click.option("--out", type=click.Path(path_type=Path), required=True)
def build(goals: str, audience: str, max_q: int, out: Path) -> None:
    qs = generate(
        research_goals=[g.strip() for g in goals.split(",") if g.strip()],
        target_audience=audience, max_questions=max_q,
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps([q.__dict__ for q in qs], indent=2), encoding="utf-8")
    click.echo(f"wrote {len(qs)} questions to {out}")


if __name__ == "__main__":
    cli()
