"""Replay the standalone explorer offline using separately calculated expected values."""

import csv, tempfile, json, os, shutil, math
from pathlib import Path
from playwright.sync_api import sync_playwright
from independent import oracle, digest

root = Path(__file__).resolve().parents[3]
src = root / "engineering/power/budget"


def rows(name):
    with (src / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


o = Path(os.environ["O"])
folder = Path(tempfile.mkdtemp(prefix="explorer-", dir=os.environ["W"]))
loads = {r["id"]: r for r in rows("LOAD_REGISTER")}
events = rows("SIMULTANEITY_MATRIX")
targets = []
for c in rows("OPERATING_SCENARIOS"):
    for j, level in enumerate(["low", "mid", "high"]):
        for hot in [0, 1, 2, 3] if c["id"] in ["S12", "S13", "S19"] else [False]:
            r = {k: 0 for k in ("HV", "MV", "IO", "INPUT", "AO")}
            exp = 0
            for x in events:
                if x["scenario"] != c["id"] or x["ownership"] != "LOAD":
                    continue
                if hot == 1 and loads[x["id"]]["group"] == "PORT_C":
                    continue
                p = float(x[level + "_W"])
                r[x["rail"]] += p
                if x["location"] == "external":
                    exp += p
            t = 50 if hot or c["id"] == "S22" else 25
            params = dict(
                v=19 if hot else 24,
                eta=(0.82 if hot else 0.90) + (0.05 - 0.05 * j),
                wire=0.08 if hot else 0.04,
                rc=0.04 if hot else 0.03,
                k=1.5 if hot else 1.25,
                reserve=0.33 if hot else 0.25,
                temp=t,
            )
            if hot in (2, 3):
                lower = hot == 2
                t = 0 if lower else 50
                params = dict(
                    v=19 if lower else 28,
                    eta=(0.76 if lower else 0.94) + 0.05 - 0.05 * j,
                    wire=0.01 if lower else 0.12,
                    rc=0.01 if lower else 0.04,
                    k=1 if lower else 1.5,
                    reserve=0 if lower else 0.5,
                    temp=t,
                )
            z = oracle(r, **params)
            bank = c["feed"] == "STORAGE"
            p = z["bus_W"] if bank else z["adapter_W"]
            cur = z["current_A"]
            want = dict(
                power=p,
                contacts=z["contact_W"],
                bias=z["bias_W"],
                conversion=z["conversion_W"],
                bus=z["bus_W"],
                exported=exp,
                bridge=z["bus_W"] * [0.02, 0.05, 0.001, 0.100][hot],
                heat=p
                - exp
                - (
                    0 if bank else cur * cur * params["wire"] * (1 + 0.00393 * (t - 25))
                ),
            )
            if not bank:
                want.update(margin=z["margin_W"], rating=z["rating_W"], i=cur)
            targets.append([c["id"], j, hot, bank, want])
freeze = folder / "expected.json"
freeze.write_text(json.dumps(targets))
source = o / "ORION-X64-D01B-Power-Explorer.html"
errors = []
worst = 0
fields = 0
with sync_playwright() as pw:
    b = pw.chromium.launch(
        executable_path=shutil.which("chromium"),
        args=["--no-sandbox", "--disable-dev-shm-usage"],
    )
    p = b.new_page(offline=True, viewport={"width": 1380, "height": 1100})
    p.set_default_timeout(4000)
    p.on("request", lambda r: errors.append(r.url))
    p.on("pageerror", lambda er: errors.append(str(er)))
    p.set_content(source.read_text())
    assert not errors, errors
    p.screenshot(path=folder / "screen.png", full_page=True)
    for id, j, hot, bank, expected in targets:
        actual = p.evaluate(
            """([id,j,hot])=>{
   document.querySelector('#reset').click()
   let change=(k,v,ev='change')=>{let e=document.getElementById(k);e.value=v;e.dispatchEvent(new Event(ev))}
   change('scenario',id);change('tier',j)
   if(hot===1){
    for(let [k,v] of Object.entries({v:19,eta:82,wire:80,rc:40,k:1.5,reserve:33,time:50,temp:50}))change(k,v,'input')
    document.querySelector('#gPORT_C')?.click()
   }
   if(hot>=2){
    const inputs=Array.from(document.querySelectorAll('input[type=range]'))
    for (let e of inputs) change(e.id,hot===2?e.min:e.max,'input')
   }
   return window.result}""",
            [id, j, hot],
        )
        for k, x in expected.items():
            y = actual[k]
            delta = abs(x - y)
            fields += 1
            worst = max(delta, worst)
            assert delta <= 1e-7 + 1e-8 * abs(x), (id, j, hot, k, x, y)
        assert p.inner_text("#watts") == f"{expected['power']:.2f} W"
        assert p.is_disabled("#wire") == bank and ("unknown" in p.inner_text("#notice"))
        if bank:
            assert actual["margin"] is None and p.inner_text("#amps") == "N/A"
    p.click("#reset")
    p.select_option("#scenario", "S13")
    p.select_option("#tier", "2")
    assert "300" in p.inner_text("#notice")
    p.check("#gPORT_C")
    p.uncheck("#gPORT_C")
    s = p.evaluate("result.power")
    p.click("#restore")
    assert p.evaluate("result.power") > s
    p.set_viewport_size({"width": 390, "height": 800})
    assert p.evaluate("document.documentElement.scrollWidth<=390")
    assert not errors, errors
    report = dict(
        chromium=b.version,
        offline=True,
        requests_or_errors=errors,
        cases=len(targets),
        field_checks=fields,
        max_abs_error=worst,
        expectations=digest(freeze),
        viewer_sha256=digest(source),
    )
    b.close()
report["controls"] = (
    "Eight sliders including both endpoints, scenario and tier selectors, source disconnection, group shedding, restore, reset, stress warning and narrow viewport"
)
(folder / "explorer.json").write_text(json.dumps(report, indent=2))
print(folder, report)
