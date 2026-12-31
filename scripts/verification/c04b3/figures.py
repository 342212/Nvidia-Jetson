"""Generate measured plan, section and interval figures for the private audit."""

from mesh import np, meshes, cut, os, Path, json
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, Rectangle
from PIL import Image

o = Path(os.environ["O"])
cad = list(meshes())
reg = json.loads(next(o.glob("*-Registration.json")).read_text())
motion = json.loads((o / "motion.json").read_text())["sweep"][:6]
orange = "#ce710f"
blue = "#296798"
green = "#128377"
ink = "#1d3345"
red = "#b33e30"
grid = "#d5e2e7"
plt.rcParams.update(
    {
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": grid,
        "text.color": ink,
        "xtick.color": ink,
        "ytick.color": ink,
        "axes.labelcolor": ink,
        "font.size": 10,
    }
)


def save(fig, name):
    fig.savefig(o / (name + ".png"), bbox_inches="tight", pad_inches=0.07, dpi=200)
    plt.close(fig)


def setup(w, h):
    f, a = plt.subplots(figsize=(w, h))
    a.set_axisbelow(True)
    a.grid(alpha=0.55, color=grid)
    return f, a


fig, ax = setup(13, 4.6)
for i, row in reg["records"].items():
    p = row["B"]
    ax.add_patch(
        Circle(
            p,
            0.25,
            fc=green if row["ball"] else "#e1e9ee",
            ec=green if row["ball"] else "#728896",
            lw=0.55,
        )
    )
    if row["reserved"]:
        ax.add_patch(Circle(p, 0.334, fill=False, ec=red, lw=0.65))
for x, y in reg["empty_B"]:
    ax.plot(x, y, marker="x", ms=4, color="#73828d", mew=0.85)
for i in ["L3", "A3", "C1", "J65", "A63", "L63"]:
    x, y = reg["records"][i]["B"]
    ax.annotate(
        i,
        (x, y),
        xytext=(x + (-0.8 if x < 30 else 1), y + (1.55 if y > 72 else -1.55)),
        ha="center",
        fontsize=9,
        arrowprops=dict(arrowstyle="-", color=ink, lw=0.6),
    )
ax.set(
    xlim=(6, 73),
    ylim=(61, 82),
    xlabel="B.X   /   mm",
    ylabel="B.Y   /   mm",
    aspect="equal",
)
save(fig, "land-map")


# Fill sections by an even–odd scan of cut triangles. Render scale does not enter the metrology.
def section(name, axis, at, xlim, ylim, indices):
    fig, a = setup(12, 12 * (ylim[1] - ylim[0]) / (xlim[1] - xlim[0]))
    width = 3200
    scale = width / (xlim[1] - xlim[0])
    height = round((ylim[1] - ylim[0]) * scale)
    for i, color in indices:
        seg = cut(cad[i], axis, at)
        pixels = (seg - [xlim[0], ylim[0]]) * scale
        buf = np.zeros((height, width + 1), dtype=np.uint8)
        for (x, y), (u, v) in pixels:
            if y == v:
                continue
            ys = np.arange(
                max(0, int(np.ceil(min(y, v)))), min(height, int(np.ceil(max(y, v))))
            )
            if len(ys):
                xs = np.clip(
                    np.rint(x + (ys - y) * (u - x) / (v - y)).astype(int), 0, width
                )
                buf[ys, xs] ^= 1
        mask = np.bitwise_xor.accumulate(buf, axis=1)[:, :width]
        img = np.zeros((height, width, 4), dtype=np.uint8)
        img[:, :, :3] = np.array(matplotlib.colors.to_rgb(color)) * 255
        img[:, :, 3] = mask * 140
        a.imshow(
            img,
            extent=[*xlim, *ylim],
            origin="lower",
            interpolation="bilinear",
            zorder=1,
        )
        a.add_collection(LineCollection(seg, colors=color, linewidths=0.48, zorder=3))
    if axis == 2:
        a.plot([39.5], [71.565], marker="+", ms=15, color=ink, mew=1.4, zorder=5)
        a.annotate(
            "J3  /  S",
            xy=(39.5, 71.56),
            xytext=(46, 84.2),
            arrowprops=dict(color=ink, arrowstyle="->"),
            ha="center",
        )
        a.set_ylabel("B.Y   /   mm")
    else:
        for h in (0, 8):
            a.axhline(h, ls="--", lw=0.8, color=ink)
        a.set_ylabel("B.Z   /   mm")
    a.set(
        xlim=xlim,
        ylim=ylim,
        xlabel=("B.X" if axis else "B.Y") + "   /   mm",
        aspect="equal",
    )
    save(fig, name)


section("alignment", 2, 4.503, (5, 74), (59, 85.5), [(0, orange), (3, blue)])
layers = [(2, green), (11, "#657487"), (3, blue), (0, orange)]
section("length", 1, 63.865, (6, 73), (-0.6, 10.1), layers)
section("width", 0, 10.97, (59, 84), (-0.35, 10.0), layers)

fig, (a, b) = plt.subplots(
    1, 2, figsize=(11, 3.5), gridspec_kw=dict(width_ratios=[1, 1.25])
)
for ax in [a, b]:
    ax.grid(color=grid, lw=0.7)
    ax.set_axisbelow(True)
a.axhline(0, lw=0.9, color=ink)
a.bar(
    range(6),
    [p["guide_to_pcb_mm"] for p in motion],
    color=[red, red] + [green] * 4,
    width=0.64,
)
a.set_xticks(range(6), ["%.2f" % p["d"] for p in motion])
a.set(
    xlabel="Facing-board separation   /   mm",
    ylabel="Signed guide gap   /   mm",
    ylim=(-0.155, 0.74),
)
a.tick_params(axis="x", labelsize=9)
for i, p in enumerate(motion):
    y = p["guide_to_pcb_mm"]
    a.text(i, y + (0.027 if y > 0 else -0.065), f"{y:+.3f}", fontsize=8, ha="center")
base = json.loads((o / "budget.json").read_text())["base"]
b.axvspan(*np.array(base["band"]) / 1000, color="#dcefe8")
for n, (title, pair, c) in enumerate(
    [
        ("Band", base["band"], green),
        ("Example", base["demand"], red),
        ("Recentered", np.array(base["demand"]) - base["nominal_bias"], orange),
    ]
):
    x = np.array(pair) / 1000
    b.plot(x, [2 - n] * 2, color=c, marker="|", ms=15, lw=4, mew=2)
    for v in x:
        b.text(v, 2 - n + 0.17, "%.2f" % v, ha="center", fontsize=9)
b.set_yticks(range(3), ["Recentered", "Example", "Band"])
b.set(
    xlim=(7.56, 8.61), ylim=(-0.35, 2.56), xlabel="Conditional support demand   /   mm"
)
fig.tight_layout()
save(fig, "intervals")
