# playwright-ai-test-generator

> A LangChain agent that turns a user story + URL into a runnable Playwright test.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-2EAD33?logo=playwright&logoColor=white)](https://playwright.dev/)
[![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white)](https://www.langchain.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Paste a Jira ticket → get a Playwright `.spec.ts` you can commit.

```bash
$ python -m generator \
    --story "User can sign up with email, verify via magic link, land on /dashboard" \
    --url   "https://example.com" \
    --out   tests/signup.spec.ts

> Scraping example.com ............ done (12 interactive elements)
> Planning test scenarios ........ done (3 scenarios)
> Generating Playwright spec ..... done
> Wrote tests/signup.spec.ts (87 lines)
```

## Why

QA teams spend 30–60% of automation time on the boilerplate part of writing tests — selectors, page objects, assertions. This agent does the boilerplate so engineers do the thinking. Pulled out of two production RAG agents I shipped at WTEC Energy (closed-source).

## How it works

```
┌──────────────────┐   ┌──────────────────┐   ┌──────────────────┐
│ 1. Scrape page   │ → │ 2. Plan scenarios│ → │ 3. Emit spec.ts  │
│   (Playwright)   │   │   (LangChain LLM)│   │   (template +    │
│   - DOM tree     │   │   - happy path   │   │    selectors)    │
│   - interactive  │   │   - edge cases   │   │                  │
│     elements     │   │   - error states │   │                  │
└──────────────────┘   └──────────────────┘   └──────────────────┘
```

Three steps:

1. **Scrape** — headless Playwright walks the target URL, extracts interactive elements (inputs, buttons, links, ARIA roles) with stable selectors.
2. **Plan** — LLM takes the user story + scraped DOM summary and produces a scenario plan (happy path + 2-3 edge cases). RAG-grounded in a small template library so output stays idiomatic.
3. **Emit** — Renders a Playwright TS spec using Page Object Model conventions. Output runs as-is or drops into an existing suite.

## Quickstart

```bash
git clone https://github.com/PeterTechDev/playwright-ai-test-generator
cd playwright-ai-test-generator

python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium

cp .env.example .env   # add your OPENAI_API_KEY (or ANTHROPIC_API_KEY)

python -m generator --story "User logs in with valid credentials and sees the dashboard" \
                    --url   "https://practicesoftwaretesting.com" \
                    --out   tests/login.spec.ts
```

See [`examples/`](examples/) for sample inputs/outputs.

## Configuration

| Env var             | Default            | What it does                         |
| ------------------- | ------------------ | ------------------------------------ |
| `OPENAI_API_KEY`    | —                  | LLM credentials (or use Anthropic)   |
| `ANTHROPIC_API_KEY` | —                  | Alternative provider                 |
| `MODEL`             | `gpt-4o-mini`      | LLM model id                         |
| `LLM_PROVIDER`      | `openai`           | `openai` or `anthropic`              |
| `MAX_SCENARIOS`     | `3`                | Scenario count per run               |
| `SCREENSHOT_ON_PLAN`| `false`            | Attach screenshot to scenario plan   |

## Output sample

Input story:
> *"User can search for a product, add it to cart, and see the cart count increment."*

Generated spec (excerpt):

```typescript
import { test, expect } from '@playwright/test';

test.describe('Product search and add-to-cart', () => {
  test('happy path: search, add, verify cart count', async ({ page }) => {
    await page.goto('https://practicesoftwaretesting.com');
    await page.getByRole('searchbox', { name: /search/i }).fill('hammer');
    await page.getByRole('button', { name: /search/i }).click();
    await expect(page.getByTestId('product-card').first()).toBeVisible();
    await page.getByTestId('product-card').first().getByRole('button', { name: /add to cart/i }).click();
    await expect(page.getByTestId('cart-count')).toHaveText('1');
  });

  test('edge case: empty search shows all products', async ({ page }) => { /* ... */ });
  test('edge case: search with no results shows empty state', async ({ page }) => { /* ... */ });
});
```

## Roadmap

- [x] Single-page scrape + scenario plan + spec emit
- [x] OpenAI + Anthropic provider switch
- [ ] Multi-page flow tracing (follow links inside happy path)
- [ ] Page Object Model emission as separate files
- [ ] Self-healing selectors (re-scrape on failure)
- [ ] Jira API source (paste ticket ID instead of story text)
- [ ] Cypress emitter (same agent, different template)

## Why this exists

I'm a Senior SDET. At WTEC Energy I shipped two production LangChain + RAG agents — one auto-generates unit tests, one enforces Jira task-structure standards. Both NDA-locked. This repo is the open-source distillation of that pattern, for the test-automation case.

If you're hiring for SDET / QA Engineer / AI-augmented QA roles — [let's talk](mailto:peterleite.dev@gmail.com).

## License

MIT — do what you want, attribution appreciated.
