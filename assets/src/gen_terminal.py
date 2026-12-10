"""Genera assets/terminal.svg: ventana de terminal con comandos que se escriben solos.
Uso: py -I gen_terminal.py <carpeta_fuentes> <salida.svg>"""
import base64, io, pathlib, sys
from html import escape
from fontTools import subset
from fontTools.ttLib import TTFont

fonts_dir, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])

PROMPT = "juan@github:~$ "
# (tipo, texto): "cmd" se escribe letra a letra; "out" aparece de golpe; "log" = hash + mensaje
LINES = [
    ("cmd", "whoami"),
    ("out", "Juan David Caro, desarrollador de software junior"),
    ("cmd", "cat sobre-mi.txt"),
    ("out", "Estudiante de Ingeniería de Sistemas y Computación, noveno semestre."),
    ("out", "Frontend con Angular, backend con Python y servidores con Docker."),
    ("cmd", "git log --oneline -3"),
    ("log", ("a1c9f2e", "Plataforma Moodle en producción con CI/CD y copias Borg")),
    ("log", ("7d40b18", "ERP web con Angular y Supabase, como freelance")),
    ("log", ("3e8c5aa", "API en FastAPI sobre un portal antiguo en ASP.NET")),
    ("end", ""),
]

FS, CW, LH = 17, 10.2, 28          # tamaño de letra, ancho de carácter (0,6 em), interlínea
W, PAD, TOP = 960, 32, 86
H = TOP + (len(LINES) - 1) * LH + 34
C = dict(bg="#1b1e23", bar="#24282e", border="#30363d", text="#d5dbe1",
         muted="#8b949e", prompt="#7fb0d8", hash="#d7b46a", cursor="#d5dbe1")

def font_face(file, weight, chars):
    opts = subset.Options(); opts.flavor = "woff"; opts.name_IDs = ["*"]
    f = TTFont(fonts_dir / file)
    s = subset.Subsetter(opts); s.populate(text=chars); s.subset(f)
    buf = io.BytesIO(); f.flavor = "woff"; f.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:JBM;font-weight:{weight};src:url(data:font/woff;base64,{b64}) format('woff')}}"

body, t = [], 0.5
for i, (kind, txt) in enumerate(LINES):
    y = TOP + i * LH
    parts = []
    if kind in ("cmd", "end"):
        parts.append(f'<tspan fill="{C["prompt"]}" font-weight="700">{escape(PROMPT)}</tspan>')
    if kind == "cmd":
        parts.append(f'<tspan fill="{C["text"]}">{escape(txt)}</tspan>')
    elif kind == "out":
        parts.append(f'<tspan fill="{C["text"]}">{escape(txt)}</tspan>')
    elif kind == "log":
        h, msg = txt
        parts.append(f'<tspan fill="{C["hash"]}">{h}</tspan><tspan fill="{C["text"]}"> {escape(msg)}</tspan>')
    line = [f'<g class="ln" style="animation-delay:{t:.2f}s">',
            f'<text x="{PAD}" y="{y}" xml:space="preserve">{"".join(parts)}</text>']
    if kind == "cmd":
        x0, n = PAD + len(PROMPT) * CW, len(txt)
        dur = n * 0.07
        line.append(f'<rect class="cv" x="{x0 - 1:.1f}" y="{y - 19}" width="{n * CW + 4:.1f}" height="26" fill="{C["bg"]}" '
                    f'style="--dx:{n * CW + 2:.1f}px;animation:type {dur:.2f}s steps({n}) {t + 0.25:.2f}s forwards"/>')
        t += 0.25 + dur + 0.35
    elif kind == "end":
        cx = PAD + len(PROMPT) * CW
        line.append(f'<rect class="cur" x="{cx:.1f}" y="{y - 15}" width="{CW:.1f}" height="19" fill="{C["cursor"]}"/>')
    else:
        t += 0.12
    if kind != "cmd" and i + 1 < len(LINES) and LINES[i + 1][0] == "cmd":
        t += 0.45
    line.append("</g>")
    body.append("".join(line))

all_text = PROMPT + "".join(x if isinstance(x, str) else "".join(x) for _, x in LINES) + "juan@github: ~"
faces = "\n".join([font_face("JetBrainsMono-Regular.ttf", 400, all_text),
                   font_face("JetBrainsMono-Bold.ttf", 700, all_text)])

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">Juan David Caro, desarrollador de software junior. Estudiante de Ingeniería de Sistemas y Computación. Frontend con Angular, backend con Python y servidores con Docker.</title>
<style>
{faces}
text{{font-family:JBM,ui-monospace,Consolas,monospace;font-size:{FS}px}}
.ln{{opacity:0;animation:show .01s linear forwards}}
.cv{{transform:translateX(0)}}
.cur{{animation:blink 1.1s steps(1) infinite}}
@keyframes show{{to{{opacity:1}}}}
@keyframes type{{to{{transform:translateX(var(--dx))}}}}
@keyframes blink{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.ln{{animation:none;opacity:1}}.cv{{display:none}}.cur{{animation:none}}}}
</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="{C["bg"]}" stroke="{C["border"]}"/>
<path d="M.5 40V10.5a10 10 0 0 1 10-10h{W - 21}a10 10 0 0 1 10 10V40z" fill="{C["bar"]}"/>
<path d="M.5 40.5H{W - .5}" stroke="{C["border"]}"/>
<circle cx="22" cy="20.5" r="6" fill="#3a3f46"/><circle cx="42" cy="20.5" r="6" fill="#3a3f46"/><circle cx="62" cy="20.5" r="6" fill="#3a3f46"/>
<text x="{W / 2}" y="26" text-anchor="middle" fill="{C["muted"]}" style="font-size:14px">juan@github: ~</text>
{chr(10).join(body)}
</svg>
'''
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(svg, encoding="utf-8")
print(out, out.stat().st_size, "bytes; animación total", round(t, 2), "s")
