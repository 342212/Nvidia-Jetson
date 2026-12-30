"""Offline DOM exercise and CAD-derived orthographic captures. Never accesses the network."""

import sys, json, hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright

P = "ORION-X64-C04A-"


def render(out, browser_path, dest, mode):
    errors = []
    requests = []
    dest.mkdir(exist_ok=True)
    views = (
        "Isometric",
        "Top",
        "Bottom",
        "Front",
        "Side",
        "Connector",
        "Mount",
        "Lands",
    )
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=browser_path,
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
            ],
        )
        page = browser.new_page(viewport={"width": 1200, "height": 880}, offline=True)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: requests.append(r.url))
        document = (out / (P + "Viewer.html")).read_text()
        page.set_content(document)
        if errors:
            raise ValueError(errors)
        page.wait_for_function("!!window.renderPlate", timeout=8000)
        page.screenshot(path=str(dest / (P + "Controls.png")))
        page.set_viewport_size({"width": 945, "height": 530})
        result = dict(
            offline=True,
            browser=browser.version,
            method="HTML bytes, isolated Chromium page.set_content, SwiftShader",
            html_sha256=hashlib.sha256(document.encode()).hexdigest(),
            cases=[],
        )
        js = page.evaluate
        assert js(
            "root.module.children.length===19 && root.shells.children.length===10 && root.thermal.children[0].geometry.index.count>0 && Object.keys(pads).length===699"
        )
        for key in [
            "module",
            "axes",
            "marks",
            "pads",
            "shells",
            "limits",
            "plane",
            "thermal",
        ]:
            assert js(
                "k=>{let prev=root[k].visible; $(k).click();let ok=root[k].visible!==prev;$(k).click();return ok && root[k].visible===prev}",
                key,
            )
        for d in (7.85, 7.87, 8, 8.15, 8.53):
            page.select_option("#cases", value=str(d))
            v = js(
                """()=>[root.module.position.z+8,root.shells.position.z+8,root.thermal.position.z+8,moving.position.z,root.pads.position.z,root.plane.position.z,root.axes.position.z]"""
            )
            assert v == [d] * 4 + [0] * 3
            result["cases"].append(v)
        js(
            "$('measure').click();$('from').value='B center';$('to').value='PCB';$('explode').click()"
        )
        assert js("root.module.position.z+8===32.53 && $('answer').value==='8.5300 mm'")
        js(
            "$('explode').click();$('reset').click();$('from').value='A3';$('to').value='A4';draw()"
        )
        assert js("$('answer').value==='0.9000 mm' && root.module.position.z===0")
        js("$('from').value='J3';$('to').value='S';draw()")
        assert js("$('delta').textContent.includes('-0.005')")
        page.select_option("#projection", label="Perspective")
        assert js("camera.isPerspectiveCamera")
        page.mouse.move(425, 305)
        for key in ("left", "right"):
            before = js("[state.yaw,...state.target.toArray()]")
            page.mouse.down(button=key)
            page.mouse.move(455, 335)
            page.mouse.up(button=key)
            assert js("[state.yaw,...state.target.toArray()]") != before
            page.mouse.move(425, 305)
        page.mouse.wheel(0, 100)
        page.wait_for_function("state.scale!==154")
        js("$('fit').click()")
        assert js("state.scale===171")
        js("$('home').click()")
        assert js("camera.isOrthographicCamera && state.scale===154")
        for v in views + ("Stack",):
            assert js(
                "v=>{view(v);return $('viewname').textContent===v && renderer.info.render.triangles>0}",
                v,
            )
        assert not requests and not errors, (requests, errors)
        result.update(
            errors=errors,
            requests=requests,
            views=9,
            measurement=True,
            orbit_pan_zoom=True,
            presets=["module", "shells", "thermal", "notch", "pads", "plane", "axes"],
            visibility=True,
        )
        (dest / "browser.json").write_text(json.dumps(result, indent=2) + "\n")
        print("offline controls passed", flush=True)
        if mode != "test":
            page.goto("about:blank")
            page.set_content(document)
            page.set_viewport_size({"width": 2160, "height": 1440})
            for name in (views if mode == "all" else views[:1]):
                page.evaluate("(v)=>renderPlate(v)", name)
                page.locator("canvas").screenshot(path=str(dest / (P + name + ".png")))
                print(name, flush=True)
        assert not errors and not requests
        browser.close()


if __name__ == "__main__":
    render(
        Path(sys.argv[1]).resolve(),
        sys.argv[2],
        Path(sys.argv[3]).resolve(),
        sys.argv[4],
    )
