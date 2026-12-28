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
        valid_ms=3000,
        run="current",
        mono_ns=10,
        utc="2026-12-27T00:00:00Z",
        host=dict(
            cpu_pct=dict(cpu=0, cpu0=0, cpu1=None),
            procs_running=1,
            procs_blocked=0,
            memory_bytes=None,
            psi=dict(io=None),
            disk_rates={"8:0": dict(read_bytes_s=0, write_bytes_s=1048576)},
        ),
        input="unavailable_or_invalid",
        input_reason="malformed",
        processes=[dict(pid=10, start_ticks=20, state="S", rss_bytes=0,
                        cpu_pct=None, io_rates=None, quality=dict(cpu="warmup",io="denied"))],
        decisions=[dict(pid=10, start_ticks=20, outcome="LEAVE", reason="invalid input")],
        omitted=0,
        quality={"psi.io":"denied","memory":"unavailable","cpu1":"warmup"},
        diagnostic=dict(
            state="observed_cycle",
            valid_ms=3000,
            cycles=[
                [dict(waiter=1, owner=2, mutex="a"), dict(waiter=2, owner=1, mutex="b")]
            ],
        ),
    )
    routes = {
        "status": frame,
        "history": [
            dict(run="current", mono_ns=10, cpu=0, ram=None, pressure=dict(io=None)),
            # A concurrently restarted collector's history must never mix with this frame.
            dict(run="next", mono_ns=11),
        ],
        "capabilities": dict(os="Linux", project_target="Ubuntu 26.10"),
        "audit": [dict(event="watchdog",details=dict(state="ready"))],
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
        assert page.locator("#ioNote").inner_text() == "denied"
        assert "cpu1" in page.locator("#detail").inner_text()
        assert "8:0" in page.locator("#detail").inner_text()
        page.locator("summary").click()
        page.evaluate("tick()")
        assert page.locator("details[open]").count() == 1
        page.locator("nav button").nth(0).click()
        assert "LEAVE" in page.locator("#detail").inner_text()
        assert "io denied" in page.locator("#detail").inner_text()
        frame["decisions"][0]["start_ticks"] += 1
        page.evaluate("tick()")
        assert "LEAVE" not in page.locator("#detail").inner_text()
        assert "Unavailable" in page.locator("#detail").inner_text()
        for width in (360, 768, 1440):
            page.set_viewport_size({"width":width, "height":900})
            page.evaluate("tick()")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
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
            frame["diagnostic"] = dict(state="no_observed_cycle", valid_ms=3000)
            page.locator("nav button").nth(1).click()
            page.evaluate("tick()")
            assert "No circular wait" in page.locator("#detail").inner_text()
            frame["diagnostic"] = dict(
                state="observed_cycle",
                valid_ms=3000,
                cycles=[
                    [
                        dict(waiter=1, owner=2, mutex="a"),
                        dict(waiter=2, owner=1, mutex="b"),
                    ]
                ],
            )
            page.evaluate("tick()")
            page.locator("#detail b").wait_for()
        frame["diagnostic"]["valid_ms"] = 500
        frame["valid_ms"] = 1000
        page.evaluate("tick()")
        page.locator("#detail b").wait_for(state="detached", timeout=900)
        assert "expired" in page.locator("#locks").inner_text()
        page.wait_for_function("document.querySelector('#health').textContent==='STALE'", timeout=1400)
        assert page.locator("#cpu").inner_text() == "—"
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
            "process identity, quality, responsive layout, HTTP 503, tabs, reconnect, sample and lock expiry, stop and heartbeat checks passed",
        )
        browser.close()


if __name__ == "__main__":
    main()
