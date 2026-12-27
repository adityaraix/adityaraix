"""Builds every animated SVG used by the profile README.  Run: python3 assets/generate.py"""
import math, random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent
BG, PANEL, LINE, TEXT, DIM, FAINT, ACC = "#0b0f14", "#0f141b", "#222b36", "#d5dde5", "#7d8896", "#3a4654", "#8fd6c4"
CW = 0.6  # monospace advance, as a fraction of font size


def T(x, y, s, size=13, fill=TEXT, cls="", extra="", fit=True):
    w = f' textLength="{len(s)*size*CW:.1f}" lengthAdjust="spacingAndGlyphs"' if fit and len(s) > 1 else ""
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{w}{c} {extra}>{escape(s)}</text>'


def save(name, w, h, body, css="", frame=True):
    bg = f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{BG}" stroke="{LINE}"/>' if frame else ""
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f"<style>text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace;white-space:pre}}"
        f"{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{bg}{body}</svg>\n",
        encoding="utf-8")


def frames(n, total, render, prefix):
    """Flip-book: n groups shown one at a time. Frame 0 stays visible if motion is off."""
    css = (f".{prefix}{{opacity:0;animation:{prefix} {total}s steps(1,end) infinite}}.{prefix}0{{opacity:1}}"
           f"@keyframes {prefix}{{0%{{opacity:1}}{100/n:.4f}%,100%{{opacity:0}}}}")
    body = "".join(
        f'<g class="{prefix} {prefix}{i}" style="animation-delay:{i*total/n-total:.3f}s">{render(i/n*math.tau)}</g>'
        for i in range(n))
    return body, css


# ---------------------------------------------------------------- hero
def hero():
    W, H, fs = 880, 360, 12
    cols, rows = 118, 23
    ramp = "  ..··::-=+*"

    def field(p):
        out = []
        for r in range(rows):
            line = ""
            for c in range(cols):
                x, y = c / cols * 2 - 1, r / rows * 2 - 1
                if (x / .68) ** 2 + (y / .80) ** 2 < 1:  # quiet zone behind the name
                    line += " "
                    continue
                a = math.hypot(x + .9, y * .6)
                b = math.hypot(x - .9, y * .6)
                v = (math.sin(a * 11 - p) + math.sin(b * 11 - p) + math.sin(x * 4 + y * 5 + p)) / 3
                line += ramp[int(max(0, v) * (len(ramp) - 1) * 1.15) % len(ramp)]
            if line.strip():
                out.append(T(16, 26 + r * 14.4, line, fs, FAINT))
        return "".join(out)

    body, css = frames(16, 3.6, field, "f")
    art = [r"    _       _ _ _         ____        _ ",
           r"   / \   __| (_) |_ _   _|  _ \ __ _ (_)",
           r"  / _ \ / _` | | __| | | | |_) / _` | | |",
           r" / ___ \ (_| | | |_| |_| |  _ < (_| | | |",
           r"/_/   \_\__,_|_|\__|\__, |_| \_\__,_| |_|",
           r"                    |___/               "]
    art[2] = art[2][:-2]
    art[3] = art[3][:-2]
    art[4] = r"/_/   \_\__,_|_|\__|\__, |_| \_\__,_|_|"
    size = 16
    x0 = (W - 40 * size * CW) / 2
    for i, l in enumerate(art):
        body += T(x0, 98 + i * 19, l.rstrip(), size, TEXT)
    roles = ["software engineer", "full-stack developer", "applied AI tinkerer"]
    for i, role in enumerate(roles):
        s = f"> {role}"
        x = (W - len(s) * 15 * CW) / 2
        body += f'<g class="role r{i}" style="animation-delay:{i*3}s">{T(x, 250, s, 15, ACC)}<rect class="cur" x="{x+len(s)*9+4:.1f}" y="237" width="8" height="16" fill="{ACC}"/></g>'
    tag = "think deeply  ·  build intentionally  ·  keep iterating"
    body += f'<rect x="226" y="276" width="428" height="24" fill="{BG}"/>'
    body += T((W - len(tag) * 12 * CW) / 2, 292, tag, 12, DIM)
    css += (".role{opacity:0;animation:role 9s linear infinite}.r0{opacity:1}"
            "@keyframes role{0%{opacity:0}3%,30%{opacity:1}33.3%,100%{opacity:0}}"
            ".cur{animation:blink 1s steps(1,end) infinite}@keyframes blink{50%{opacity:0}}")
    save("hero.svg", W, H, body, css)


# ---------------------------------------------------------------- section rules
def rule(name, label):
    W, H = 880, 44
    head = f"── {label} "
    start = 4 + len(head) * 13 * CW + 8
    n = int((W - start - 6) / (12 * CW))

    def wave(p):
        chars = "_.-~^~-."
        s = "".join(chars[int((i * .45 - p / math.tau * 8)) % 8] if math.sin(i * .11 - p) > .1 else "·" for i in range(n))
        return T(start, 27, s, 12, FAINT)

    body, css = frames(16, 2.4, wave, "w")
    body += T(4, 27, head.rstrip(), 13, DIM)
    save(name, W, H, body, css, frame=False)


# ---------------------------------------------------------------- about, typed like a terminal
def about():
    W, H = 880, 250
    lines = [("$ cat about.txt", ACC),
             ("I like software that solves real problems.", TEXT),
             ("full-stack engineering  ·  backend architecture  ·  applied AI", DIM),
             ("from complete products to computer-vision experiments.", DIM),
             ("$ cat research.log", ACC),
             ("[accepted]  Hybrid CNN–LSTM for Deepfake Detection", TEXT),
             ("            AITC 2025  ·  Scopus-indexed publication", DIM)]
    body = "".join(f'<circle cx="{22+i*16}" cy="20" r="4" fill="{FAINT}"/>' for i in range(3))
    body += f'<path d="M0 38H{W}" stroke="{LINE}"/>'
    css, total = "", 14
    t = .3
    for i, (s, col) in enumerate(lines):
        y = 68 + i * 26 + (8 if i >= 4 else 0)
        dur = len(s) * .022
        a, b = t / total * 100, (t + dur) / total * 100
        t += dur + .25
        body += T(24, y, s, 14, col)
        body += f'<rect class="m m{i}" x="24" y="{y-15}" width="{W-48}" height="21" fill="{BG}"/>'
        css += (f".m{i}{{animation:m{i} {total}s steps({len(s)},end) infinite}}"
                f"@keyframes m{i}{{0%,{a:.2f}%{{transform:translateX(0)}}{b:.2f}%,96%{{transform:translateX({len(s)*14*CW:.0f}px)}}"
                f"96.01%,100%{{transform:translateX(0)}}}}")
    css += ".m{transform:translateX(832px)}"
    # masks slide right to reveal; clip them to the panel
    body = f'<clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12"/></clipPath><g clip-path="url(#c)">{body}</g>'
    save("about.svg", W, H, body, css)


# ---------------------------------------------------------------- project cards
def motif_chat(p):
    k = int(p / math.tau * 12)
    return ["  ((( ◉ )))  ", "  " + "".join("▁▂▃▅▇▅▃▂"[(i + k) % 8] for i in range(9)), "  [ ai ]" + "." * (k % 4)]


def motif_grid(p):
    k = int(p / math.tau * 12)
    return ["".join(" ■" if (c + r - k) % 6 == 0 else " □" for c in range(6)) for r in range(3)]


def motif_path(p):
    k = int(p / math.tau * 12)
    def mk(s, idx): return "".join("●" if i == idx else ch for i, ch in enumerate(s))
    return [mk("       ·──◇ ", k - 7), mk("   ·──╯     ", k - 3), mk("◇──╯         ", k)]


def motif_radar(p):
    k = int(p / math.tau * 12)
    s = "|/-\\"[k % 4]
    return [f" [{s}] watching ", " ▸ tool call  ", " ✓ approved   " if k % 12 > 5 else " ? approve?   "]


def motif_pinch(p):
    w = 2 + int((1 - math.cos(p)) / 2 * 8)
    pad = " " * ((10 - w) // 2)
    return [pad + "●" + "─" * w + "┐", pad + "│" + ("░" if w > 7 else " ") * w + "│", pad + "└" + "─" * w + "●"]


def motif_spine(p):
    return [" " * int(3 + 3 * math.sin(p + i * 1.4)) + "<=O=>" for i in range(4)]


def card(name, title, desc, stack, link, motif):
    W, H = 430, 250

    def draw(p):
        return "".join(T(24, 36 + i * 17, l, 14, ACC) for i, l in enumerate(motif(p)))

    body, css = frames(12, 2.4, draw, "c")
    body += T(W - 24 - len(link) * 11 * CW, 30, link, 11, DIM)
    body += T(24, 130, title, 18, TEXT, extra='font-weight="bold"')
    for i, l in enumerate(desc):
        body += T(24, 156 + i * 18, l, 12, DIM)
    body += f'<path d="M24 212H{W-24}" stroke="{LINE}" stroke-dasharray="2 4" class="dash"/>'
    body += T(24, 232, stack, 11, TEXT)
    css += ".dash{animation:d 1.2s linear infinite}@keyframes d{to{stroke-dashoffset:-12}}"
    save(f"card-{name}.svg", W, H, body, css)


# ---------------------------------------------------------------- stack as a system map
def stack():
    layers = [("languages", "TypeScript   JavaScript   Python   SQL"),
              ("frontend", "React   Next.js   Vite   Tailwind CSS"),
              ("backend", "Node.js   Express   NestJS   Fastify   FastAPI   Celery"),
              ("data", "PostgreSQL   MongoDB   Prisma"),
              ("intelligence", "TensorFlow   Scikit-learn   OpenCV   Computer Vision"),
              ("infra", "Docker   AWS   Nginx   Git")]
    W, row, top = 880, 46, 24
    H = top * 2 + row * len(layers)
    n, total = len(layers), 7.2
    body, css = "", ""
    for i, (k, v) in enumerate(layers):
        y = top + i * row
        d = f"animation-delay:{i*total/n:.2f}s"
        body += f'<rect class="hi" style="{d}" x="200" y="{y+6}" width="{W-222}" height="34" rx="6" fill="{PANEL}" stroke="{LINE}"/>'
        body += T(32, y + 28, k, 13, DIM)
        body += T(166, y + 28, "◆", 12, FAINT) + T(166, y + 28, "◆", 12, ACC, "hi", f'style="{d}"')
        if i < n - 1:
            body += f'<path d="M169.5 {y+34}V{y+row+14}" stroke="{FAINT}" stroke-dasharray="3 4" class="dash"/>'
        body += T(216, y + 28, v, 13, TEXT)
    css += (f".hi{{opacity:0;animation:hi {total}s ease-in-out infinite}}"
            f"@keyframes hi{{0%{{opacity:0}}5%,14%{{opacity:1}}24%,100%{{opacity:0}}}}"
            ".dash{animation:d .9s linear infinite}@keyframes d{to{stroke-dashoffset:-7}}")
    save("stack.svg", W, H, body, css)


# ---------------------------------------------------------------- link buttons + footer
def button(name, label):
    W, H = 200, 46
    s = f"[ {label} ↗ ]"
    body = T((W - len(s) * 14 * CW) / 2, 28, s, 14, TEXT)
    body += f'<rect class="run" x="1" y="1" width="{W-2}" height="{H-2}" rx="11" fill="none" stroke="{ACC}" pathLength="100" stroke-dasharray="14 86"/>'
    save(f"btn-{name}.svg", W, H, body, ".run{animation:r 3.5s linear infinite}@keyframes r{to{stroke-dashoffset:-100}}")


def footer():
    W, H = 880, 110

    def sea(p):
        out = []
        for r, ch in enumerate("·~≈"):
            s = "".join(ch if math.sin(i * .17 - p + r * 1.9) + math.sin(i * .05 + p) > .2 else " " for i in range(118))
            out.append(T(16, 62 + r * 15, s, 12, FAINT))
        return "".join(out)

    body, css = frames(20, 4, sea, "s")
    s = "got an idea worth building?  say hello."
    body += T((W - len(s) * 14 * CW) / 2, 34, s, 14, TEXT)
    save("footer.svg", W, H, body, css)


hero(); about(); stack(); footer()
for n, l in [("about", "01 / about"), ("work", "02 / selected work"), ("stack", "03 / stack")]:
    rule(f"rule-{n}.svg", l)
for n, l in [("portfolio", "portfolio"), ("linkedin", "linkedin"), ("email", "email me")]:
    button(n, l)
card("nexaai", "CIS", ["Customer Intelligence Suite: AI-assisted", "support tickets, calls, knowledge base and", "analytics in one workspace."], "FastAPI · Next.js · Celery", "private · ask me", motif_chat)
card("gatigrid", "GatiGrid", ["HRMS covering employee management,", "attendance, projects and workflows."], "NestJS · React · PostgreSQL", "private · ask me", motif_grid)
card("waypoint", "Waypoint", ["Personal learning and productivity system", "with optional AI integration."], "Fastify · Prisma · Next.js", "private · ask me", motif_path)
card("control", "Claude Control Center", ["Local dashboard for monitoring and", "managing Claude Code sessions."], "TypeScript · Node.js", "open repo ↗", motif_radar)
card("handfx", "handfx", ["Real-time hand tracking and gesture-based", "computer vision experiments."], "Python · OpenCV", "private · ask me", motif_pinch)
card("spine", "Architectural Spine", ["Portfolio website built around an", "interactive scrolling experience."], "React · TypeScript · Vite", "open repo ↗", motif_spine)
