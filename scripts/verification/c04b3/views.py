"""Offline orthographic plates of measured CAD meshes. EGL depth testing, flat shading."""

from mesh import meshes, Path, os, np, json
import moderngl as gl
from PIL import Image
from hashlib import sha256

w, o = map(lambda a: Path(os.environ[a]), ("W", "O"))
assert (
    sha256((w / "module.json").read_bytes()).hexdigest()
    == "01e57756e47e12bd0fb283f0736d53463cb731a1d2d54382d00a3883b6dcb8df"
)
items = list(meshes())
pads = json.loads(next(o.glob("*-Registration.json")).read_text())["records"]
t = np.arange(33) * np.pi / 16
fan = np.stack([np.cos(t), np.sin(t), 0 * t], axis=1) * 0.25
disk = np.stack([fan[:-1], fan[1:], np.zeros((32, 3))], axis=1)
lands = np.concatenate([disk + [x, y, 0] for x, y in (p["B"] for p in pads.values())])
context = gl.create_standalone_context(backend="egl")
context.enable(gl.DEPTH_TEST)
prog = context.program(
    vertex_shader="""#version 330
in vec3 v; uniform vec3 origin; uniform vec3 scale; uniform mat3 rot;
out vec3 xyz;
void main(){xyz=rot*v; gl_Position=vec4((xyz-origin)*scale,1.0);}
""",
    fragment_shader="""#version 330
in vec3 xyz;out vec4 color;uniform vec3 paint;
void main(){vec3 n=normalize(cross(dFdx(xyz),dFdy(xyz)));
vec3 l=normalize(vec3(-.4,.7,.75));
float a=.56+.50*max(0.,dot(n,l))+.10*n.y;
float gloss=.19*pow(max(0.,dot(n,normalize(l+vec3(0,0,1)))),28.);
color=vec4(a*paint+gloss,1.);}
""",
)


def render(name, eye, draw, aspect):
    z = np.array(eye) / np.linalg.norm(eye)
    x = np.cross([0, 0, 1], z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    rot = np.array([x, y, z])
    W, H = 3800, round(3800 / aspect)
    framebuffer = context.simple_framebuffer((W, H))
    framebuffer.use()
    framebuffer.clear(1.0, 1.0, 1.0, 1.0)
    allpts = []
    for i, d, col in draw:
        v = items[i][0] if i >= 0 else lands.reshape(-1, 3)
        allpts.append((v + [0, 0, d]) @ rot.T)
    q = np.vstack(allpts)
    prog["rot"].write(rot.T.astype("f4").tobytes())
    prog["origin"].value = tuple((q.max(0) + q.min(0)) / 2)
    scale = 1.90 / max(np.ptp(q[:, 0]) / aspect, np.ptp(q[:, 1]))
    prog["scale"].value = (scale / aspect, scale, -0.005)
    for i, d, col in draw:
        a = items[i][0][items[i][1]] if i >= 0 else lands
        buf = context.buffer((a + [0, 0, d]).astype("f4").tobytes())
        vao = context.simple_vertex_array(prog, buf, "v")
        prog["paint"].value = tuple(int(col[n : n + 2], 16) / 255 for n in (0, 2, 4))
        vao.render()
        vao.release()
        buf.release()
    im = Image.frombytes("RGB", (W, H), framebuffer.read(components=3, alignment=1))
    im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize(
        (W // 2, H // 2), Image.Resampling.LANCZOS
    ).save(o / (name + ".png"))
    framebuffer.release()


colors = {0: "E69332", 2: "1D8E81", 3: "4B86BB", 5: "BECFD8", 11: "95ABBA"}
render(
    "isometric",
    [0.78, 1, -0.65],
    [(i, 0, colors.get(i, "8297A4")) for i in range(20)] + [(-1, 0, "ECBD78")],
    1.23,
)
render(
    "exploded",
    [0.44, -1, 0.56],
    [(-1, -7, "CC7338"), (0, 0, colors[0]), (3, 12, colors[3])],
    1.7,
)
render("balls", [0.23, -0.5, -1], [(0, 0, colors[0])], 1.96)
render("upper", [0.22, -0.55, 1], [(0, 0, colors[0])], 1.96)
