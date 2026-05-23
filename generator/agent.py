"""Two-stage LangChain agent: plan scenarios -> emit Playwright spec."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass

from langchain_core.messages import HumanMessage, SystemMessage

from .prompts import EMIT_SYSTEM, EMIT_USER, PLAN_SYSTEM, PLAN_USER
from .scraper import PageSnapshot


@dataclass
class GenerationResult:
    plan: dict
    spec: str


def _build_llm():
    provider = os.environ.get("LLM_PROVIDER", "openai").lower()
    model = os.environ.get("MODEL", "gpt-4o-mini")
    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=model, temperature=0)
    from langchain_openai import ChatOpenAI
    return ChatOpenAI(model=model, temperature=0)


def generate(*, story: str, snapshot: PageSnapshot, max_scenarios: int = 3) -> GenerationResult:
    """Plan scenarios from snapshot + story, then emit a Playwright spec."""
    llm = _build_llm()

    plan_response = llm.invoke([
        SystemMessage(content=PLAN_SYSTEM),
        HumanMessage(content=PLAN_USER.format(
            story=story,
            snapshot=snapshot.summary(),
            max_scenarios=max_scenarios,
        )),
    ])
    plan = _safe_json(plan_response.content)

    selectors_block = "\n".join(
        f"- {e.name or '(unnamed)'}: {e.selector}" for e in snapshot.elements
    )
    spec_response = llm.invoke([
        SystemMessage(content=EMIT_SYSTEM),
        HumanMessage(content=EMIT_USER.format(
            story=story,
            url=snapshot.url,
            plan_json=json.dumps(plan, indent=2),
            selectors=selectors_block,
        )),
    ])

    return GenerationResult(plan=plan, spec=_strip_fences(spec_response.content))


def _safe_json(text: str) -> dict:
    """Tolerant JSON parsing — LLMs wrap output in fences and emit invalid escapes (\\. in regex, etc)."""
    import re
    cleaned = _strip_fences(text)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Strip backslashes not followed by a valid JSON escape character.
        sanitized = re.sub(r'\\(?!["\\/bfnrtu])', '', cleaned)
        return json.loads(sanitized)


def _strip_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text[3:]
    if text.endswith("```"):
        text = text.rsplit("```", 1)[0]
    return text.strip()
