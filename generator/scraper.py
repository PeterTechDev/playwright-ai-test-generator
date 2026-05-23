"""Headless Playwright scraper that extracts interactive elements with stable selectors."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from playwright.sync_api import sync_playwright


@dataclass
class InteractiveElement:
    role: str
    name: Optional[str]
    selector: str
    tag: str
    placeholder: Optional[str] = None
    test_id: Optional[str] = None


@dataclass
class PageSnapshot:
    url: str
    title: str
    elements: list[InteractiveElement] = field(default_factory=list)

    def summary(self) -> str:
        """Compact text representation for LLM prompt."""
        lines = [f"URL: {self.url}", f"Title: {self.title}", "Interactive elements:"]
        for e in self.elements:
            label = e.name or e.placeholder or e.test_id or "(unnamed)"
            lines.append(f"  - <{e.tag}> role={e.role} name=\"{label}\" selector={e.selector}")
        return "\n".join(lines)


def scrape(url: str, *, screenshot_path: Optional[str] = None) -> PageSnapshot:
    """Visit URL and extract interactive elements with stable selectors."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=30_000)
        try:
            page.wait_for_load_state("networkidle", timeout=10_000)
        except Exception:
            pass  # networkidle never fires on streaming apps — ignore
        page.wait_for_timeout(1500)  # let client routing + hydration settle
        title = page.title()

        if screenshot_path:
            page.screenshot(path=screenshot_path, full_page=True)

        roles_of_interest = ["button", "link", "textbox", "searchbox", "checkbox",
                             "combobox", "radio", "menuitem", "tab"]
        elements: list[InteractiveElement] = []

        for role in roles_of_interest:
            for handle in page.get_by_role(role).element_handles():
                try:
                    info = handle.evaluate(
                        """el => ({
                            tag: el.tagName.toLowerCase(),
                            name: (el.getAttribute('aria-label') || el.innerText || '').trim().slice(0, 80),
                            placeholder: el.getAttribute('placeholder'),
                            testId: el.getAttribute('data-testid') || el.getAttribute('data-test-id'),
                        })"""
                    )
                except Exception:
                    continue

                selector = _build_selector(role, info)
                elements.append(
                    InteractiveElement(
                        role=role,
                        name=info.get("name") or None,
                        selector=selector,
                        tag=info["tag"],
                        placeholder=info.get("placeholder"),
                        test_id=info.get("testId"),
                    )
                )

        browser.close()

    elements = _dedupe(elements)
    return PageSnapshot(url=url, title=title, elements=elements)


def _build_selector(role: str, info: dict) -> str:
    if info.get("testId"):
        return f"page.getByTestId('{info['testId']}')"
    if info.get("name"):
        return f"page.getByRole('{role}', {{ name: /{_escape(info['name'])}/i }})"
    if info.get("placeholder"):
        return f"page.getByPlaceholder('{info['placeholder']}')"
    return f"page.getByRole('{role}')"


def _escape(text: str) -> str:
    return text.replace("/", "\\/").replace(".", "\\.")[:40]


def _dedupe(elements: list[InteractiveElement]) -> list[InteractiveElement]:
    seen: set[str] = set()
    result: list[InteractiveElement] = []
    for e in elements:
        key = f"{e.role}::{e.name}::{e.selector}"
        if key not in seen:
            seen.add(key)
            result.append(e)
    return result
