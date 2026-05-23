"""CLI entry point: `python -m generator --story ... --url ... --out ...`"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import click
from dotenv import load_dotenv

from .agent import generate
from .scraper import scrape


@click.command()
@click.option("--story", required=True, help="User story / acceptance criteria.")
@click.option("--url", required=True, help="Target URL to test.")
@click.option("--out", required=True, type=click.Path(path_type=Path), help="Output .spec.ts path.")
@click.option("--max-scenarios", default=None, type=int, help="Override MAX_SCENARIOS env.")
@click.option("--screenshot/--no-screenshot", default=None, help="Save planning screenshot.")
def main(story: str, url: str, out: Path, max_scenarios: int | None, screenshot: bool | None) -> None:
    load_dotenv()

    max_n = max_scenarios or int(os.environ.get("MAX_SCENARIOS", "3"))
    take_shot = screenshot if screenshot is not None else os.environ.get("SCREENSHOT_ON_PLAN", "false").lower() == "true"
    shot_path = "plan.png" if take_shot else None

    click.echo(f"Scraping {url} ...", nl=False)
    snapshot = scrape(url, screenshot_path=shot_path)
    click.echo(f" done ({len(snapshot.elements)} interactive elements)")

    click.echo("Planning + generating spec ...", nl=False)
    result = generate(story=story, snapshot=snapshot, max_scenarios=max_n)
    click.echo(f" done ({len(result.plan.get('scenarios', []))} scenarios)")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(result.spec, encoding="utf-8")
    click.echo(f"Wrote {out} ({result.spec.count(chr(10)) + 1} lines)")


if __name__ == "__main__":
    main()  # pragma: no cover
