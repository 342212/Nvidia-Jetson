"""Offline browser checks against canonical records. Set CHROMIUM for an alternate executable."""

import math, os, shutil, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
from connector_geometry import inputs, records, read, dump, need, apply


def check_view(out):
    src = out / "mechanical/connector/geometry"
    pads = {p["pad_number"]: p for p in records(src / "pad_geometry.csv")}
    frames = read(src / "transformation_matrices.json")

    def pt(p):
        return tuple(int(p[a + "_local_nm"]) for a in "xy")

    def at(k):
        return pt(pads[k])

    shots = out / "inspection"
    shots.mkdir(exist_ok=True)
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM") or shutil.which("chromium")
        )
        page = browser.new_page(
            viewport={"width": 1720, "height": 1080},
            device_scale_factor=1.5,
            offline=True,
        )
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on(
            "console", lambda m: errors.append(m.text) if m.type == "error" else None
        )
        page.on(
            "request",
            lambda r: errors.append(r.url) if not r.url.startswith("file:") else None,
        )
        page.set_content(
            (out / "ORION-X64-Connector-Geometry.html").read_text(encoding="utf8")
        )
        page.set_default_timeout(4500)

        def snapshot(name):
            page.screenshot(path=shots / (name + ".png"), full_page=True)

        def lookup(k):
            page.fill("#find", k)
            page.press("#find", "Enter")

        def text(s):
            return page.inner_text("#" + s)

        def visible(s):
            return page.evaluate(
                "id=>getComputedStyle(document.getElementById(id)).display!='none'", s
            )

        def view():
            return page.get_attribute("#viewer", "viewBox")

        snapshot("01-overview")
        need(not errors, str(errors))
        expected = [
            [
                k,
                p["manufacturer_contact_id"],
                *(n / 1e6 for n in pt(p)),
                0.25,
                int(p["mask_opening_nm"]) / 2e6,
                0.25,
            ]
            for k, p in pads.items()
        ]
        actual = page.evaluate(
            """()=>[...$('hits').children].map((c,i)=>{
          let a=['cu','mask','paste'].map(id=>$(id).children[i]);
          if(a.some(o=>o.cx.baseVal.value!=c.cx.baseVal.value||o.cy.baseVal.value!=c.cy.baseVal.value))throw Error('center');
          return [c.dataset.k,$('mx').children[i].textContent,+c.getAttribute('cx'),+c.getAttribute('cy'),...a.map(o=>+o.getAttribute('r'))]})"""
        )
        need(
            actual == expected
            and page.locator("#nv text").all_text_contents() == list(pads),
            "Rendered IDs and diameters",
        )
        need(
            page.locator("#voids path").count() == 16
            and page.locator("#delta circle").count() == 243,
            "voids and deviations",
        )
        layers = page.locator("#layers input").evaluate_all(
            "items=>items.map(x=>x.id.slice(2))"
        )
        for k in layers:
            initial = visible(k)
            for state in (not initial, initial):
                page.locator("#t-" + k).click()
                need(visible(k) == state, "layer " + k)
        for i in [1, 2, 0]:
            page.select_option("#mode", index=i)
            need(visible("board") == bool(i) and visible("delta") == (i == 2), "mode")
        initial = view()
        page.click("#in")
        need(view() != initial and "grid 1 mm" in text("scale"), "zoom")
        page.mouse.move(400, 380)
        page.mouse.down()
        pre = view()
        page.mouse.move(510, 370, steps=5)
        page.mouse.up()
        need(view() != pre, "pan")
        page.click("#fit")
        need(view() == initial, "fit")
        lookup("M:L3")
        need("A3 " in text("detail"), "manufacturer search")
        page.locator('[data-k="A4"]').click()
        need("A4 " in text("detail"), "selection")
        lookup("A1")
        need("empty" in text("msg"), "empty probe")
        lookup("I30")
        need("No matching" in text("msg"), "unknown")
        lookup("C23")
        frame_ids = page.locator("#frame option").evaluate_all(
            "items=>items.map(o=>o.value)"
        )
        for key in frame_ids:
            page.select_option("#frame", value=key)
            ref = at("C23")
            if key != "H":
                ref = apply(
                    (
                        frames["H->U"]["forward"]
                        if key == "U"
                        else frames[key + "->H"]["inverse"]
                    ),
                    ref,
                )
            need(
                " / ".join(f"{n/1e6:.6f}" for n in ref) in text("detail"),
                "frame " + key,
            )
            lookup(",".join(str(n / 1e6) for n in ref))
            need("Nearest C23" in text("msg"), "frame search")
        page.click("#reset")
        page.locator("#near button").first.click()
        need("0.900000" in text("measurement"), "nearest")
        results = {}
        for k, l in [
            ("A3", "A4"),
            ("F32", "G33"),
            ("J1", "K3"),
            ("L3", "A63"),
            ("C1", "C2"),
            ("C12", "C13"),
            ("B3", "A3"),
        ]:
            page.click("#clear")
            lookup(k)
            page.click("#measure")
            lookup(l)
            x, y = at(k)
            u, v = at(l)
            dx, dy = (u - x) / 1e6, (v - y) / 1e6
            d = math.hypot(dx, dy)
            expected = [
                dx,
                dy,
                d,
                d - 0.5,
                d - sum(int(pads[i]["mask_opening_nm"]) for i in [k, l]) / 2e6,
                d - 0.5,
            ]
            values = list(
                map(float, page.locator("#measurement dd").all_text_contents())
            )
            need(values == [round(n, 6) for n in expected], f"{k} {l} {values}")
            results[k + "-" + l] = values
            if k == "C1":
                need("Shared board" in text("measurement"), "copper context")
            if k == "F32":
                page.select_option("#mode", index=2)
                page.check("#t-mx")
                snapshot("02-comparison")
                page.select_option("#mode", index=0)
        page.select_option("#frame", value="E")
        need(
            float(page.locator("#measurement dd").nth(1).inner_text()) == -dy,
            "signed board motion",
        )
        page.click("#in")
        snapshot("03-measure")
        for width in [1280, 830, 390]:
            page.set_viewport_size({"width": width, "height": 900})
            need(
                page.evaluate("document.documentElement.scrollWidth<=innerWidth"),
                "viewport " + str(width),
            )
        snapshot("04-phone")
        need(not errors, str(errors))
        dump(
            shots / "viewer_checks.json",
            dict(
                browser=browser.version,
                errors=errors,
                offline=True,
                contacts=len(actual),
                layers=layers,
                frames=frame_ids,
                measurements_mm=results,
            ),
        )
        browser.close()
        print(
            "PASS offline viewer",
            len(actual),
            "contacts",
            len(layers),
            "layers",
            len(results),
            "pairs",
        )


if __name__ == "__main__":
    check_view(inputs(__doc__, controlled=False).out)
