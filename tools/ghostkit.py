"""ghostkit: tiny SVG toolkit for the animated terminal-window profile.

* All text is converted to outlines (no font needed on GitHub).
* "Typing" is a cover rectangle that shrinks in steps() - pure CSS, works in <img>.
* Every window loops (cycle T seconds) so sections below the fold still play.
"""
import html
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONTS = Path(__file__).parent / "fonts"

# ---- palette (GitHub's own canvas colours so windows blend into the page) --
import os
THEME = os.environ.get("GHOST_THEME", "dark")
_P = {
    "dark": dict(BG="#0d1117", BAR="#161b22", LINE="#30363d", CARD="#151b23", CARD_LINE="#30363d",
                 TEXT="#e6edf3", SOFT="#c3cfdb", MUTED="#8b949e",
                 CYAN="#5ff4ff", PINK="#ff4f9a", ORANGE="#ff8a1f", YELLOW="#ffd21f", PURPLE="#a855f7",
                 GREEN="#35d07f", BLUE="#4d6bff", RED="#ff5a5f", USER="#ff5a9a", SYM="#b987ff",
                 TECHC="#7ee8c0", DOMC="#ffd9ad", EDGEW="#ffffff", TSHADOW="#05070a", GLOW_OP="0.55",
                 FRAME_OP="0.8", CHIP_A=0.16),
    "light": dict(BG="#ffffff", BAR="#f6f8fa", LINE="#d0d7de", CARD="#f6f8fa", CARD_LINE="#d0d7de",
                  TEXT="#1f2328", SOFT="#424a53", MUTED="#6e7781",
                  CYAN="#0a7ea4", PINK="#d1246b", ORANGE="#cf5b00", YELLOW="#b07d00", PURPLE="#7a3fe0",
                  GREEN="#12894f", BLUE="#2f55d4", RED="#d1242f", USER="#d1246b", SYM="#7a3fe0",
                  TECHC="#127a5a", DOMC="#8a4300", EDGEW="#57606a", TSHADOW="#d0d7de", GLOW_OP="0",
                  FRAME_OP="0.55", CHIP_A=0.10),
}
globals().update(_P[THEME])


def n(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


class Font:
    def __init__(self, name):
        self.f = TTFont(FONTS / name)
        self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm
        self.hm = self.f["hmtx"]

    def adv(self, ch, size):
        g = self.cmap.get(ord(ch))
        return self.hm[g][0] * size / self.upm if g else size * 0.5

    def width(self, text, size, track=0):
        return sum(self.adv(c, size) + track for c in text)

    def path(self, text, size, x, y, track=0):
        sc, out, cx = size / self.upm, [], x
        for ch in text:
            g = self.cmap.get(ord(ch))
            if g is None:
                cx += size * 0.5
                continue
            pen = SVGPathPen(self.gs, ntos=lambda v: n(v))
            self.gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, cx, y)))
            out.append(pen.getCommands())
            cx += self.hm[g][0] * sc + track
        return " ".join(c for c in out if c)


MONO, MONOB = Font("DejaVuSansMono.ttf"), Font("DejaVuSansMono-Bold.ttf")
FRED = Font("FredokaOne-Regular.ttf")
ITAL, ITALB = Font("Poppins-MediumItalic.ttf"), Font("Poppins-BoldItalic.ttf")
MONO_ADV = 1233 / 2048  # DejaVu Sans Mono advance (em)


def wrap(text, cols):
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > cols:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + ([cur] if cur else [])


class Win:
    """A terminal window: chrome + animated children."""

    def __init__(self, name, W, H, title, label, T=22, tty="tty1"):
        self.name, self.W, self.H, self.T = name, W, H, T
        self.wtitle, self.label, self.tty = title, label, tty
        self.body, self.css, self.defs, self.k = [], [], [], 0
        self.m_hide, self.m_show = [], []  # reduced-motion: hide covers/cursors, show reveals

    # ---- helpers --------------------------------------------------------
    def uid(self, p):
        self.k += 1
        return f"{self.name}-{p}{self.k}"

    def pc(self, t):
        return f"{100 * t / self.T:.3f}"

    def add(self, s):
        self.body.append(s)

    def grad(self, c1, c2, vertical=True):
        i = self.uid("g")
        x2, y2 = ("0", "1") if vertical else ("1", "0")
        self.defs.append(f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
                         f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')
        return i

    def glow(self, sd=6):
        i = self.uid("f")
        self.defs.append(f'<filter id="{i}" x="-20%" y="-40%" width="140%" height="180%">'
                         f'<feGaussianBlur stdDeviation="{sd}"/></filter>')
        return i

    # ---- text -----------------------------------------------------------
    def segs_path(self, font, segs, size, x, y):
        """segs: [(text,color)] -> (svg, width)"""
        out, cx = [], x
        for text, color in segs:
            out.append(f'<path d="{font.path(text, size, cx, y)}" fill="{color}"/>')
            cx += font.width(text, size)
        return "".join(out), cx - x

    def static(self, x, y, segs, size=20, font=None):
        font = font or MONO
        svg, w = self.segs_path(font, segs, size, x, y)
        self.add(svg)
        return w

    def typed(self, x, y, segs, size=20, t0=0.5, cps=32, cover=BG, cursor_end=False, font=None):
        """Typewriter line. Returns end time."""
        font = font or MONO
        svg, w = self.segs_path(font, segs, size, x, y)
        chars = sum(len(t) for t, _ in segs)
        dur = max(0.25, chars / cps)
        t1 = t0 + dur
        cid = self.uid("t")
        p0, p1 = self.pc(t0), self.pc(t1)
        self.css.append(
            f"@keyframes {cid}{{0%{{transform:scaleX(1)}}{p0}%{{transform:scaleX(1);animation-timing-function:steps({chars},end)}}"
            f"{p1}%{{transform:scaleX(0)}}100%{{transform:scaleX(0)}}}}"
            f".{cid}{{transform-box:fill-box;transform-origin:100% 50%;animation:{cid} {self.T}s linear infinite}}")
        self.m_hide.append(f".{cid}")
        top, hh = y - size * 0.98, size * 1.4
        self.add(svg + f'<rect class="{cid}" x="{n(x - 1)}" y="{n(top)}" width="{n(w + 4)}" height="{n(hh)}" fill="{cover}"/>')
        # moving cursor while typing
        cu = self.uid("c")
        cw = size * MONO_ADV
        p1e = self.pc(t1 + 0.12)
        self.css.append(
            f"@keyframes {cu}{{0%,{self.pc(t0 - 0.02)}%{{opacity:0;transform:translateX(0)}}{p0}%{{opacity:1;transform:translateX(0);animation-timing-function:steps({chars},end)}}"
            f"{p1}%{{opacity:1;transform:translateX({n(w)}px)}}{p1e}%{{opacity:0;transform:translateX({n(w)}px)}}100%{{opacity:0}}}}"
            f".{cu}{{animation:{cu} {self.T}s linear infinite}}")
        self.m_hide.append(f".{cu}")
        self.add(f'<rect class="{cu}" x="{n(x)}" y="{n(y - size * 0.82)}" width="{n(cw)}" height="{n(size * 1.05)}" fill="{CYAN}" opacity="0"/>')
        if cursor_end:
            self.cursor(x + w + 3, y, size, t1)
        return t1

    def cursor(self, x, y, size, t0):
        cid = self.uid("b")
        p0 = self.pc(t0)
        self.css.append(
            f"@keyframes {cid}{{0%,{self.pc(t0 - 0.02)}%{{opacity:0}}{p0}%{{opacity:1}}"
            f"{self.pc(t0 + 0.5)}%{{opacity:0}}{self.pc(t0 + 1.0)}%{{opacity:1}}"
            f"{self.pc(t0 + 1.5)}%{{opacity:0}}{self.pc(t0 + 2.0)}%{{opacity:1}}"
            f"{self.pc(t0 + 2.5)}%{{opacity:0}}{self.pc(t0 + 3.0)}%{{opacity:1}}"
            f"{self.pc(t0 + 3.5)}%{{opacity:0}}{self.pc(t0 + 4.0)}%{{opacity:1}}"
            f"{self.pc(t0 + 4.5)}%{{opacity:0}}{self.pc(t0 + 5.0)}%{{opacity:1}}"
            f"{self.pc(t0 + 5.5)}%{{opacity:0}}{self.pc(t0 + 6.0)}%{{opacity:1}}"
            f"{self.pc(t0 + 6.5)}%{{opacity:0}}{self.pc(t0 + 7.0)}%{{opacity:1}}100%{{opacity:1}}}}"
            f".{cid}{{animation:{cid} {self.T}s steps(1,end) infinite}}")
        self.m_hide.append(f".{cid}")
        self.add(f'<rect class="{cid}" x="{n(x)}" y="{n(y - size * 0.82)}" width="{n(size * MONO_ADV)}" height="{n(size * 1.05)}" fill="{CYAN}" opacity="0"/>')

    def prompt(self, x, y, cmd, t0, size=21, cps=22, cursor_end=False):
        return self.typed(x, y, [("ghost@king", USER), (":~$ ", SYM), (cmd, TEXT)], size=size, t0=t0, cps=cps, cursor_end=cursor_end, font=MONOB)

    def reveal(self, svg, t0, kind="pop", dur=0.5, origin="50% 50%"):
        cid = self.uid("r")
        p0, p1 = self.pc(t0), self.pc(t0 + dur)
        if kind == "pop":
            a = f"0%,{p0}%{{opacity:0;transform:scale(.78);animation-timing-function:cubic-bezier(.2,1.5,.4,1)}}{p1}%{{opacity:1;transform:scale(1)}}100%{{opacity:1;transform:scale(1)}}"
        elif kind == "rise":
            a = f"0%,{p0}%{{opacity:0;transform:translateY(12px);animation-timing-function:ease-out}}{p1}%{{opacity:1;transform:translateY(0)}}100%{{opacity:1;transform:translateY(0)}}"
        else:
            a = f"0%,{p0}%{{opacity:0}}{p1}%{{opacity:1}}100%{{opacity:1}}"
        self.css.append(f"@keyframes {cid}{{{a}}}.{cid}{{transform-box:fill-box;transform-origin:{origin};animation:{cid} {self.T}s linear infinite}}")
        self.m_show.append(f".{cid}")
        self.add(f'<g class="{cid}">{svg}</g>')

    # ---- components -------------------------------------------------------
    def chip(self, x, y, text, color, size=15, h=34, font=None, fill_a=None):
        font = font or MONOB
        fill_a = CHIP_A if fill_a is None else fill_a
        w = font.width(text, size) + 30
        svg = (f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{h}" rx="{h / 2}" fill="{color}" fill-opacity="{fill_a}" stroke="{color}" stroke-width="1.5"/>'
               f'<path d="{font.path(text, size, x + 15, y + h / 2 + size * 0.36)}" fill="{color}"/>')
        return svg, w

    def title(self, x, y, text, size, c1, c2, font=None, track=1, glow=True):
        font = font or FRED
        d = font.path(text, size, x, y, track)
        gid = self.grad(c1, c2)
        out = ""
        if glow and float(GLOW_OP) > 0:
            f = self.glow(8)
            out += f'<path d="{d}" fill="{c1}" opacity="{GLOW_OP}" filter="url(#{f})"/>'
        out += (f'<path d="{d}" transform="translate(3 4)" fill="{TSHADOW}" stroke="{TSHADOW}" stroke-width="8" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="url(#{gid})" stroke="{BG}" stroke-width="5" stroke-linejoin="round" paint-order="stroke"/>'
                f'<path d="{d}" fill="url(#{gid})"/>')
        return out, font.width(text, size, track)

    # ---- output -------------------------------------------------------------
    def render(self, aria):
        W, H = self.W, self.H
        bg = self.grad(CYAN, PINK, vertical=False)
        bar_clip = self.uid("k")
        css = "".join(self.css) + (
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}"
            + (",".join(self.m_hide) + "{display:none}" if self.m_hide else "")
            + (",".join(self.m_show) + "{opacity:1;transform:none}" if self.m_show else "") + "}")
        d_title = MONO.path(self.wtitle, 15, W / 2 - MONO.width(self.wtitle, 15) / 2, 27)
        d_tty = MONO.path(self.tty, 13, W - 28 - MONO.width(self.tty, 13), 26)
        chrome = (
            f'<clipPath id="{bar_clip}"><rect x="0" y="0" width="{W}" height="{H}" rx="16"/></clipPath>'
            f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="16" fill="{BG}"/>'
            f'<g clip-path="url(#{bar_clip})"><rect x="0" y="0" width="{W}" height="44" fill="{BAR}"/>'
            f'<path d="M0 44.5H{W}" stroke="{LINE}"/></g>'
            f'<circle cx="28" cy="22" r="7" fill="#ff5f57"/><circle cx="52" cy="22" r="7" fill="#febc2e"/><circle cx="76" cy="22" r="7" fill="#28c840"/>'
            f'<path d="{d_title}" fill="{MUTED}"/><path d="{d_tty}" fill="{MUTED}" opacity=".7"/>')
        frame = f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="16" fill="none" stroke="url(#{bg})" stroke-width="1.5" opacity="{FRAME_OP}"/>'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{html.escape(aria, quote=True)}">'
                f'<style>{css}</style><defs>{"".join(self.defs)}</defs>{chrome}{"".join(self.body)}{frame}</svg>')
