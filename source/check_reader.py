#!/usr/bin/env python3
"""Offline reader smoke test. Run python check_reader.py OUTPUT_DIRECTORY.

Requires Playwright and its Chromium browser, or set CHROMIUM_PATH to an
installed Chromium executable. Uses a fresh profile and never opens a printer.
"""

import argparse
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


# Expected first useful result. Keep these cases independent of app.js.
ROUTES = {
    "unconscious": "1.5",
    "chest pain": "4.10",
    "CO": "1.14",
    "hätä": "1.2",
    "myrkytys": "1.10",
    "animal CPR": "7.3",
    "4.3": "4.3",
    "ice rescue": "1.15",
    "CPR": "1.5",
    "seizure": "4.10",
    "elvytys": "1.5",
    "sezure": "4.10",
    "carbon monoxide": "1.14",
    "koiran elvytys": "7.3",
    "ei hengitä": "1.5",
    "häkä": "1.14",
    "rintakipu": "4.10",
    "kissan elvytys": "7.3",
    "§1.10": "1.10",
    "section 4.3": "4.3",
}


def check_search(page):
    field = page.locator("#q")
    first = page.locator("#res .hit").first
    emergency = page.locator('#res .urgent a[href="tel:112"]')
    for query, section in ROUTES.items():
        field.fill(query)
        target = "#s" + section.replace(".", "-")
        expect(first, f"First result for {query!r}").to_have_attribute("href", target)
        expect(first).to_be_visible()
        expect(page.locator(target + " h2 .num")).to_have_text(section)
        expect(emergency).to_be_in_viewport()
        expect(field).to_have_value(query)
        if query == "hätä":
            expect(page.locator('#res .hit[href="#s26-7"]')).to_be_visible()
    field.press("Enter")
    expect(page.locator("#res")).to_be_hidden()
    expect(page.locator("#s4-3 h2")).to_be_in_viewport()
    print(f"PASS  {len(ROUTES)} first results, visible emergency number and Enter navigation")


def check_checklist(page):
    items = page.locator("#lists [data-check-id]")
    keys = items.evaluate_all("items => items.map(e => e.dataset.checkId)")
    assert keys and all(keys) and len(keys) == len(set(keys)), "Checklist keys missing or repeated"
    checks = page.locator('#lists [role="checkbox"]')
    expect(checks).to_have_count(len(keys))
    assert checks.evaluate_all("""checks => checks.every(c =>
        c.getAttribute("aria-label") === c.parentElement.textContent.slice(1).trim()
        && c.getAttribute("aria-label") && c.tabIndex === 0)"""), "Unlabelled or unfocusable check"

    # Exercise a table cell and a list item. Neither neighbouring item may change.
    water = page.get_by_role("checkbox", name="Water, drinking and cooking", exact=True)
    food = page.get_by_role("checkbox", name="Food thermometer", exact=True)
    water.click()
    food.press("Space")
    page.reload()
    expect(water).to_be_checked()
    expect(food).to_be_checked()
    checked = page.locator('#lists [aria-checked="true"]')
    expect(checked).to_have_count(2)
    water.press("Enter")
    page.reload()
    expect(water).not_to_be_checked()
    expect(food).to_be_checked()
    expect(checked).to_have_count(1)
    print(f"PASS  {len(keys)} labelled checks with unique keys, click and keyboard persistence")


def check_mobile(page):
    page.set_viewport_size({"width": 320, "height": 720})
    theme, size = page.locator("#theme"), page.locator("#size")
    expect(theme).to_be_in_viewport(ratio=1)
    expect(size).to_be_in_viewport(ratio=1)
    theme.click()
    root = page.locator("html")
    expect(root).to_have_attribute("data-theme", "dark")
    before = root.evaluate("e => getComputedStyle(e).fontSize")
    size.click()
    expect(root).not_to_have_css("font-size", before)
    after = root.evaluate("e => getComputedStyle(e).fontSize")
    page.reload()
    expect(root).to_have_attribute("data-theme", "dark")
    expect(root).to_have_css("font-size", after)
    expect(theme).to_be_in_viewport(ratio=1)
    expect(size).to_be_in_viewport(ratio=1)
    print("PASS  Mobile theme and text size at 320px, including reload")


def check_print(page):
    # Click the actual print controls under screen CSS, then switch the live DOM
    # to print CSS. Check visible content rather than internal selection flags.
    page.evaluate("window.print = () => { window.printCalled = true; }")
    for mode in ("directory", "index", "cards"):
        if mode != "cards":
            page.locator(f'header a[href="#{mode}"]').click()
            expect(page.locator(f"#{mode} h1")).to_be_in_viewport()
        page.evaluate("window.printCalled = false")
        # Locator.click scrolls sticky controls towards the centre of the page
        # and changes the chapter being tested. Click at the visible position.
        button = page.locator("#print")
        expect(button).to_be_in_viewport(ratio=1)
        rect = button.bounding_box()
        page.mouse.click(rect["x"] + rect["width"] / 2, rect["y"] + rect["height"] / 2)
        if mode != "cards":
            expect(page.locator("#pc")).to_contain_text(mode.title())
        page.locator("#pk" if mode == "cards" else "#pc").click()
        page.wait_for_function("() => window.printCalled")
        page.emulate_media(media="print")
        visible = page.locator("section.ch:visible").evaluate_all("els => els.map(e => e.id)")
        if mode == "cards":
            assert visible == ["start", "lists"], f"Wrong chapters in handout: {visible}"
            expected = ["s1-2"] + [f"s1-{n}" for n in range(4, 16)] + ["s26-7"]
            actual = page.locator(".sec:visible").evaluate_all("els => els.map(e => e.id)")
            assert actual == expected, f"Wrong sections or order in handout: {actual}"
            expect(page.locator("#s1-2 .public-warning:visible")).to_contain_text("siren")
            expect(page.locator(".card h2:visible")).to_have_count(12)
            expect(page.locator("#s26-7 table:visible")).to_contain_text("Exact address")
            expect(page.locator("#s26-7 p:visible")).to_contain_text("private")
        else:
            assert visible == [mode], f"Wrong chapters for {mode}: {visible}"
            expect(page.locator(f"#{mode} h1")).to_be_visible()
            expect(page.locator(f'#{mode} a[href^="#s"]:visible').first).to_be_visible()
        page.emulate_media(media="screen")
        page.evaluate("window.dispatchEvent(new Event('afterprint'))")
        expect(page.locator("#firstaid h1")).to_be_visible()
        print(f"PASS  Browser print selection, {mode}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path)
    guide = (parser.parse_args().output_directory / "survival-guide.html").resolve(strict=True)
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
        page = browser.new_page(offline=True, color_scheme="light",
                                viewport={"width": 1280, "height": 820})
        page.set_default_timeout(5000)
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(guide.as_uri())
        check_search(page)
        check_checklist(page)
        check_print(page)
        check_mobile(page)
        browser.close()
    assert not errors, f"Uncaught browser errors: {errors}"


if __name__ == "__main__":
    main()
