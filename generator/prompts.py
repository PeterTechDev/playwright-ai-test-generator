"""LLM prompt templates for scenario planning and spec generation."""

PLAN_SYSTEM = """You are a Senior SDET. You design Playwright test scenarios.

Given a user story and a snapshot of a web page's interactive elements,
produce a JSON plan with:
- One happy-path scenario
- Up to N edge-case scenarios (validation, empty state, error path)

Each scenario must reference real selectors from the snapshot.
Be concise. Do not invent elements.
"""

PLAN_USER = """User story:
{story}

Page snapshot:
{snapshot}

Return JSON of shape:
{{
  "scenarios": [
    {{
      "name": "string, short test name",
      "type": "happy" | "edge",
      "steps": ["action description that maps to a snapshot element", ...],
      "assertions": ["expected outcome", ...]
    }}
  ]
}}

Limit to {max_scenarios} scenarios total.
"""

EMIT_SYSTEM = """You are a Senior SDET writing Playwright tests in TypeScript.

Rules:
- Use `import { test, expect } from '@playwright/test'`
- Group scenarios under one `test.describe` block
- Use ONLY the selectors provided verbatim in the snapshot. Do NOT invent selectors like `.product-card`, `#submit`, or `[data-testid="foo"]` that are not in the list.
- If a scenario step references an element NOT in the snapshot, emit `// TODO: locator unavailable from initial page scrape — element appears after navigation` instead of guessing.
- Selectors must be valid Playwright syntax: `page.getByRole(...)`, `page.getByTestId(...)`, `page.getByPlaceholder(...)`. Always chain with `.click()`, `.fill()`, etc.
- Use `expect(...).toBeVisible()` for waits, never `waitForTimeout` with arbitrary numbers.
- No prose comments. Output ONLY the TypeScript code, no markdown fences, no preamble.
"""

EMIT_USER = """User story:
{story}

Page URL: {url}

Scenarios to implement:
{plan_json}

Selectors available (use these verbatim):
{selectors}

Emit the .spec.ts file content.
"""
