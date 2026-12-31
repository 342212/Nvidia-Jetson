"""Exercise the exact standalone file without network access. Requires Playwright."""

from playwright.sync_api import sync_playwright
from pathlib import Path
from contracts import read, A
import json, os, shutil

w, o = map(lambda k: Path(os.environ[k]), ["W", "O"])
rows = read(A / "POWER_DOMAIN_REGISTER.csv")
html = (o / (os.environ["P"] + "-Power-Tree.html")).read_text()
errors = []
with sync_playwright() as x:
    b = x.chromium.launch(
        executable_path=shutil.which("chromium"),
        args=["--no-sandbox", "--disable-dev-shm-usage"],
    )
    p = b.new_page(viewport=dict(width=1420, height=936), offline=True)
    p.set_default_timeout(3500)
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: errors.append(r.url))
    p.set_content(html)
    assert p.locator(".node").count() == len(rows) == 41
    p.screenshot(path=w / "view.png")
    for r in rows:
        p.locator("#n-" + r["id"]).click()
        contents = p.locator("#detail").inner_text()
        assert all(
            n in contents
            for n in (
                r["id"],
                r["purpose"],
                r["trace"],
                r["open_dependency"],
                r["current"],
            )
        )
        assert (
            p.locator(".node[aria-pressed=true]").get_attribute("id") == "n-" + r["id"]
        )
    assert p.evaluate(
        """[...document.querySelectorAll('.node text')].every(t=>t.getBBox().x+t.getBBox().width<=196)"""
    )
    for word, id in [
        ("SUB-20", "PDSTART"),
        ("power authorization", "MODULE"),
        ("el013", "MV"),
        ("USB-C", "TYPEC"),
    ]:
        p.fill("#search", word)
        assert p.locator("#n-" + id + ".lit").count() == 1
    p.fill("#search", "xyz")
    assert p.is_visible("#zero")
    p.fill("#search", "MV")

    def highlighted(mode):
        p.select_option("#trace", mode)
        return set(p.locator(".lit").evaluate_all("els=>els.map(e=>e.id.slice(2))"))

    assert highlighted("up") == {"MV", "BUS", "PROTECT", "EXT"}
    assert highlighted("needs") == {"MV", "BUS", "PROTECT", "EXT", "CTRL", "MON", "AO"}
    p.locator("#n-USB").click()
    assert highlighted("down") == {"USB", "TYPEC", "TYPEA", "HUB"}
    assert "MODULE" in highlighted("needs")
    for name in ["OFF", "INPUT", "STANDBY", "START", "RUN", "SC7", "STOP", "FAULT", ""]:
        p.select_option("#state", name)
        assert p.locator(".node").count() == sum(
            not name or name in r["states"].split() for r in rows
        )
    p.click("#fit")
    assert p.evaluate(
        "canvas.scrollHeight<=canvas.clientHeight && canvas.scrollWidth<=canvas.clientWidth"
    )
    z = p.locator("#tree").bounding_box()["width"]
    p.click("#plus")
    assert p.locator("#tree").bounding_box()["width"] > z
    p.click("#minus")
    p.click("#home")
    assert abs(p.locator("#tree").bounding_box()["width"] - z) < 1
    p.set_viewport_size(dict(width=390, height=850))
    p.fill("#search", "TEMP")
    assert p.locator("#n-TEMP").get_attribute("aria-pressed") == "true"
    assert p.evaluate("document.documentElement.scrollWidth<=390")
    assert not errors, errors
    summary = dict(
        chromium=b.version,
        offline=True,
        requests_and_errors=errors,
        domains=len(rows),
        windows=8,
        checks="Node selection, evidence, label bounds, search by sheet, purpose and voltage record, empty results, prerequisite vs parent, both directions, fit, zoom, center, narrow viewport",
    )
    (o / "viewer-checks.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(summary)
    b.close()
