"""Use a private Chromium context to exercise fetch failure and recovery on the real dashboard."""

from pathlib import Path
import argparse
import json

from playwright.sync_api import sync_playwright


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--browser", help="installed Chromium-family executable")
    args = cli.parse_args()
    page_html = (
        Path(__file__).resolve().parents[1] / "gp1_demo/dashboard.html"
    ).read_text(encoding="utf8")
    origin = "http://127.0.0.1:8765/"
    frame = dict(
        mode="OBSERVE_ONLY",
        state="ready",
        utc="2026-12-27T00:00:00Z",
        host=dict(
            cpu_pct=dict(cpu=0),
            procs_running=1,
            procs_blocked=0,
            memory_bytes=None,
            psi=dict(io=None),
            disk_rates={},
        ),
        input="unavailable_or_invalid",
        input_reason="malformed",
        processes=[],
        decisions=[],
        omitted=0,
        quality={},
        diagnostic=dict(
            state="observed_cycle",
            cycles=[
                [dict(waiter=1, owner=2, mutex="a"), dict(waiter=2, owner=1, mutex="b")]
            ],
        ),
    )
    routes = {
        "status": frame,
        "history": [],
        "capabilities": dict(os="Linux", project_target="Ubuntu 26.10"),
        "audit": [],
    }
    fault = None

    def intercept(route):
        if route.request.url == origin:
            return route.fulfill(status=200, body=page_html, content_type="text/html")
        key = route.request.url.removeprefix(origin + "api/")
        if key == fault:
            return route.fulfill(status=503, body="unavailable")
        if key not in routes:
            return route.abort()
        route.fulfill(
            status=200, body=json.dumps(routes[key]), content_type="application/json"
        )

    with sync_playwright() as app:
        browser = app.chromium.launch(headless=True, executable_path=args.browser)
        page = browser.new_page()
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("**/*", intercept)
        page.goto(origin)
        page.locator("#detail b").wait_for()
        assert page.locator("#cpu").inner_text() == "0.0%"
        assert page.locator("#input").inner_text().lower() == "malformed"
        page.locator("nav button").nth(2).click()
        assert "0.0%" in page.locator("#cpu").inner_text()
        assert "—" == page.locator("#io").inner_text()
        page.locator("nav button").nth(1).click()
        for channel in ("history", "status", "audit"):
            if channel == "audit":
                page.locator("nav button").nth(3).click()
            fault = channel
            page.evaluate("tick()")
            assert page.locator("#health").inner_text() == "OFFLINE"
            for tab in (0, 1, 2, 3, 4):
                page.locator("nav button").nth(tab).click()
                assert page.locator("#detail table").count() == 0
                assert page.locator("#detail pre").count() == 0
                assert "Cycle 1" not in page.locator("#detail").inner_text()
            assert page.locator("#cpu").inner_text() == "—"
            assert page.locator("#locks").inner_text() == "Unknown"
            fault = None
            frame["diagnostic"] = dict(state="no_observed_cycle")
            page.locator("nav button").nth(1).click()
            page.evaluate("tick()")
            assert "No circular wait" in page.locator("#detail").inner_text()
            frame["diagnostic"] = dict(
                state="observed_cycle",
                cycles=[
                    [
                        dict(waiter=1, owner=2, mutex="a"),
                        dict(waiter=2, owner=1, mutex="b"),
                    ]
                ],
            )
            page.evaluate("tick()")
            page.locator("#detail b").wait_for()
        for state in ("stale", "collector_stopped", "watchdog_missing"):
            frame["state"] = state
            page.evaluate("tick()")
            assert page.locator("#detail table").count() == 0
            assert (
                page.locator("#health").inner_text() == state.replace("_", " ").upper()
            )
        assert not errors, errors
        print(
            browser.version,
            "status/history/audit HTTP 503, tab switching, reconnect, stale, stop and heartbeat checks passed",
        )
        browser.close()


if __name__ == "__main__":
    main()
