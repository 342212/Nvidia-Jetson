"""Exercise C02-A with real Chromium and in-memory loopback responses only."""
import argparse
import json
import shutil
from collections import Counter
from pathlib import Path

from playwright.sync_api import sync_playwright

TITLE = "ORION_Symbol_Architecture.html"


def check(folder, screens):
    plan = json.loads((folder / "architecture.json").read_text())
    pins = plan["contact_ownership"]
    units = plan["unit_registry"]
    if screens:
        if screens.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
            raise ValueError("Keep controlled screenshots outside Git")
        screens.mkdir(exist_ok=True, parents=True, mode=0o700)
    errors, network = [], []
    with sync_playwright() as tool:
        browser = tool.chromium.launch(executable_path=shutil.which("chromium"), headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.set_default_timeout(4500)
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)

        def serve(route):
            files = {"http://127.0.0.1/": folder / "public" / TITLE,
                     "http://127.0.0.1/local": folder / TITLE}
            if route.request.url not in files:
                network.append(route.request.url)
                route.abort()
            else:
                route.fulfill(path=files[route.request.url], content_type="text/html; charset=utf-8")

        def shot(name):
            if screens:
                page.screenshot(path=screens / (name+".png"))

        def mode(name):
            page.get_by_role("button", name=name, exact=True).click()

        def text(selector):
            return page.locator(selector).inner_text()

        page.route("**/*", serve)
        page.goto("http://127.0.0.1/")
        assert page.locator(".card").count() == len(units) and "Summary" in text("#status")
        page.locator("#file").set_input_files({"name": "invalid.json", "mimeType": "application/json", "buffer": b"{}"})
        page.get_by_text("File rejected", exact=False).wait_for()
        page.locator("#file").set_input_files(folder / "architecture.json")
        page.get_by_text("Local dataset", exact=False).wait_for()
        shot("overview")
        examined = []
        for u, target in zip(units, plan["unit_sheet_mapping"], strict=True):
            page.locator("#list .entry").nth(u["unit_index"]-1).click()
            assert text("#title").startswith(u["display_identifier"]+"  /") or text("#title").startswith(u["display_identifier"]+" /")
            assert "Page "+str(target["page"])+" " in text("article")
            drawn = page.locator("#scene").evaluate("""svg => {
              const body=svg.querySelector("rect").getBBox(), boxes=[];
              return [...svg.querySelectorAll("g.pin")].map(g=>{
                const [num,name,icon]=g.querySelectorAll("text"), pos=g.dataset.pos;
                const label=name.getBBox();
                if(label.x<0 || label.x+label.width>body.width || label.y<8 || label.y+label.height>body.height)
                  throw Error("label outside body "+pos);
                for(let t of [num,name]){
                  const b=t.getBBox();
                  if(boxes.some(a=>Math.min(a.x+a.width,b.x+b.width)-Math.max(a.x,b.x)>.05 &&
                       Math.min(a.y+a.height,b.y+b.height)-Math.max(a.y,b.y)>.05))
                    throw Error("labels overlap "+pos);
                  boxes.push(b);
                }
                return [pos,num.textContent,name.textContent,icon.textContent]
              })
            }""")
            rows = [r for r in pins if r["unit_id"] == u["unit_id"]]
            assert len(rows) == len(drawn)
            for r, (k, number, name, icon) in zip(rows, drawn):
                assert k == number == r["connector_position"] and name == r["signal_name"]
                assert icon == ("■" if r["review_disposition"] == "BLOCKED" else "◆" if r["restriction"] else "●")
                examined.append(k)
        assert Counter(examined) == Counter(r["connector_position"] for r in pins)
        mode("Restricted")
        assert f'{plan["audit"]["isolated"]} matching contacts' in text("#count")
        for value in ("BLOCKED", "TEMPLATE_QUARANTINE", "MANDATORY_0R_GROUND", "COMMERCIAL_OPEN"):
            page.select_option("#filter", value)
            assert page.locator("article button").count() == sum(value in (r["restriction"], r["review_disposition"]) for r in pins)
        mode("Power & ground")
        assert page.locator(".card").count() == 7
        for bank in range(1, 6):
            page.locator("#list .entry").nth(bank).click()
            assert page.locator("#scene .pin").count() == 49
        shot("ground")
        mode("Pairs")
        assert page.locator(".card").count() == sum(u["differential_pair_count"] > 0 for u in units)
        page.select_option("#group", "Camera & display")
        assert page.locator(".card").count() == 3
        mode("Overview")
        page.fill("#query", "MODULE_SLEEP_N")
        page.locator("article button").first.click()
        assert "J60" in text("article") and "A06V-004" in text("article")
        page.fill("#query", "E26")
        page.locator("article button").first.click()
        assert "DIRECTION_HOLD" in text("article") and "C240" in text("article")
        assert "A06V-001" in text("article")
        assert set(page.locator('.pin[data-active="true"]').evaluate_all("els => els.map(e=>e.dataset.pos)")) == {"E26","E27"}
        mode("positive E27")
        assert "E27 ·" in text("article")
        page.locator('[data-pos="E26"]').click()
        page.mouse.move(0, 0)
        shot("clock-hold")
        view = page.locator("#scene")
        original = view.get_attribute("viewBox")
        page.click("#more")
        zoomed = view.get_attribute("viewBox")
        assert original != zoomed
        view.hover()
        page.mouse.down()
        page.mouse.move(630, 390, steps=6)
        page.mouse.up()
        assert view.get_attribute("viewBox") != zoomed
        page.click("#fit")
        assert view.get_attribute("viewBox") == original
        page.goto("http://127.0.0.1/local")
        assert "Local dataset" in text("#status")
        for width in (960, 390):
            page.set_viewport_size({"width": width, "height": 844})
            mode("Unit detail")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert page.locator("svg .pin").count() == units[0]["physical_contact_count"]
            page.locator("#scene").scroll_into_view_if_needed()
            shot(f"width-{width}")
        assert not errors and not network, (errors, network)
        print(json.dumps(dict(chromium=browser.version, units=len(units), svg_contacts=len(examined),
                              isolated=plan["audit"]["isolated"], javascript_errors=errors,
                              outside_requests=network, verified_widths=[1440, 960, 390]), indent=2))
        browser.close()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--private", type=Path, required=True)
    cli.add_argument("--screens", type=Path)
    args = cli.parse_args()
    check(args.private, args.screens)
