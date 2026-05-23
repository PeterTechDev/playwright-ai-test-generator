# Architecture

## Pipeline

```
                  ┌─────────────────────────┐
   user story ──▶ │                         │
                  │   1. SCRAPER            │
                  │   (Playwright headless) │
   target URL ──▶ │                         │
                  └────────────┬────────────┘
                               │ PageSnapshot
                               │ (URL, title, [InteractiveElement])
                               ▼
                  ┌─────────────────────────┐
                  │   2. PLANNER (LLM)      │
                  │   prompt: PLAN_SYSTEM   │
                  │   output: scenarios[]   │
                  └────────────┬────────────┘
                               │ {happy, edge[], ...}
                               ▼
                  ┌─────────────────────────┐
                  │   3. EMITTER (LLM)      │
                  │   prompt: EMIT_SYSTEM   │
                  │   output: spec.ts       │
                  └────────────┬────────────┘
                               │
                               ▼
                       tests/foo.spec.ts
```

## Key design choices

**Scraper extracts roles, not raw DOM.** Reduces token cost and steers the LLM toward Playwright's preferred role-based locators (`getByRole`, `getByTestId`).

**Two LLM calls, not one.** Separating *what to test* (planner) from *how to write it* (emitter) lets each prompt stay focused and improves output quality. Planner can use a cheaper model than emitter.

**Selectors passed verbatim.** Emitter is constrained to a selector list — the LLM cannot invent CSS paths or fragile XPath. This is the #1 trick that makes the output runnable.

**Provider-agnostic.** OpenAI or Anthropic via `LLM_PROVIDER` env var. Both work; Anthropic Claude 4 series tends to produce slightly cleaner TS.

## Limitations

- Single-page only. Multi-page flows (login → settings → save) need link-following — on the roadmap.
- Generated assertions are heuristic. Treat output as a 90% scaffold, not 100% test.
- No self-healing yet. If the page changes, re-run the generator.
