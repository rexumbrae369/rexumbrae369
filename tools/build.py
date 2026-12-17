"""Build every SVG of the profile.  Run:  python3 tools/build.py
Edit CONTENT below (years, text, links) and rebuild - nothing else needed."""
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ghostkit import *  # noqa

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / THEME
PORTRAIT = Path(__file__).parent / "portrait.svg"

CONTENT = dict(
    year="3rd year",
    about=("Third-year B.Tech student in AI & Data Science at MMCOE, Pune. I build things, break things to "
           "understand them, and lead people while doing it. VP of the Cybersecurity Club, ACM Tech Team "
           "member and Event Manager. Looking for opportunities where infrastructure, security and smart "
           "systems meet."),
)


def save(win, name, aria):
    svg = win.render(aria)
    (OUT / name).write_text(svg, encoding="utf-8")
    print(f"{name:22s} {len(svg) / 1024:7.1f} KB")


# =========================================================================
def hero():
    W, H = 1200, 625
    w = Win("hero", W, H, "ghost@king: ~ -- whoami", "hero", T=26)
    px, py, ps = 32, 64, 529
    # portrait: embed the user's animated SVG, scaled into a rounded frame
    raw = PORTRAIT.read_text(encoding="utf-8")
    inner = raw[raw.index(">") + 1: raw.rindex("</svg>")]
    w.defs.append(f'<clipPath id="hero-pc"><rect x="{px}" y="{py}" width="{ps}" height="{ps}" rx="12"/></clipPath>')
    w.add(f'<g clip-path="url(#hero-pc)"><svg x="{px}" y="{py}" width="{ps}" height="{ps}" viewBox="0 0 1190 1188" preserveAspectRatio="none">{inner}</svg></g>')
    w.add(f'<rect x="{px}" y="{py}" width="{ps}" height="{ps}" rx="12" fill="none" stroke="{CYAN}" stroke-opacity=".45" stroke-width="1.5"/>')

    x0 = 604
    colw = W - 32 - x0
    t = w.prompt(x0, 92, "whoami", 0.5)
    # GHOST KING fitted to the column
    size = 100 * colw / FRED.width("GHOST KING", 100, 1)
    tsvg, _ = w.title(x0, 186, "GHOST KING", size, ORANGE, PINK)
    w.reveal(tsvg, t + 0.15, "pop", 0.6, "0% 100%")
    # aka line
    g2 = w.grad(PINK, ORANGE, vertical=False)
    aka = (f'<path d="{MONOB.path("aka", 19, x0, 238)}" fill="{MUTED}"/>'
           f'<path d="{ITALB.path("Pruthviraj Sabale", 38, x0 + 52, 240)}" fill="url(#{g2})"/>')
    w.reveal(aka, t + 0.9, "rise", 0.5)
    # chips
    cx, tt = x0, t + 1.3
    for label, col in (("AI & Data Science", PINK), ("Cybersecurity", CYAN), ("Infrastructure", GREEN)):
        svg, cw = w.chip(cx, 262, label, col, size=14)
        w.reveal(svg, tt, "pop", 0.4, "50% 50%")
        cx += cw + 10
        tt += 0.18
    # about
    t2 = w.prompt(x0, 352, "cat about.txt", tt + 0.3)
    y = 392
    for line in wrap(CONTENT["about"], 51):
        t2 = w.typed(x0, y, [(line, SOFT)], size=18, t0=t2 + 0.05, cps=46)
        y += 28
    # status line pinned to the portrait's bottom edge
    st = (f'<circle cx="{x0 + 6}" cy="{py + ps - 9}" r="5" fill="{GREEN}"/>'
          f'<path d="{MONO.path("online", 14, x0 + 20, py + ps - 4)}" fill="{SOFT}"/>'
          f'<path d="{MONO.path("uid=1000(ghost)", 14, W - 32 - MONO.width("uid=1000(ghost)", 14), py + ps - 4)}" fill="{MUTED}"/>'
          f'<path d="M{x0} {py + ps - 28}H{W - 32}" stroke="{LINE}"/>')
    w.add(st)
    w.cursor(x0 + 0, 0, 0, 0) if False else None
    save(w, "hero.svg", "Ghost King, aka Pruthviraj Sabale. AI and Data Science, Cybersecurity, Infrastructure. Third-year B.Tech student at MMCOE, Pune. Animated portrait decoding from ASCII into a photo.")


# =========================================================================
def neural_map():
    import math, random
    import neural as N
    W, H = 1200, 800
    w = Win("neural", W, H, "ghost@king: ~/neural-map -- timeline", "neural", T=30, tty="tty2")
    nodes, edges = N.build_graph()
    box = (30, 200, 1170, 745)
    pos = N.layout(nodes, edges, box, seed=8)
    rnd = random.Random(11)
    YC = {"2024": CYAN, "2025": PINK, "2026": PURPLE, "lab": YELLOW}

    # header
    t = w.prompt(40, 92, "./neural-map --timeline", 0.4)
    tsvg, tw = w.title(40, 150, "NEURAL MAP", 52, CYAN, PURPLE)
    w.reveal(tsvg, t + 0.1, "pop", 0.6, "0% 100%")
    lx, ly = 560, 82
    items = [("2024", CYAN), ("2025", PINK), ("2026 planned", PURPLE), ("labs", YELLOW), ("stack", TECHC), ("domains", ORANGE)]
    leg = ""
    for lab, col in items:
        leg += f'<circle cx="{lx + 6}" cy="{ly}" r="6" fill="{col}"/><path d="{MONO.path(lab, 14, lx + 20, ly + 5)}" fill="{SOFT}"/>'
        lx += 34 + MONO.width(lab, 14)
    w.reveal(leg, t + 0.4, "fade", 0.6)
    sub = MONO.path("projects  >  tech stack  >  domains  >  you", 14, 560, 118)
    w.reveal(f'<path d="{sub}" fill="{MUTED}"/>', t + 0.6, "fade", 0.6)

    # time axis
    x0, x1 = box[0], box[2]
    ax = f'<path d="M{x0 + 20} 772H{x1 - 10}" stroke="{LINE}" stroke-width="2"/><path d="M{x1 - 10} 772l-9 -5v10z" fill="{LINE}"/>'
    for yr, fx, col in (("2024", .09, CYAN), ("2025", .50, PINK), ("2026", .91, PURPLE)):
        cx = x0 + (x1 - x0) * fx
        ax += f'<circle cx="{cx:.0f}" cy="772" r="5" fill="{col}"/><path d="{MONOB.path(yr, 14, cx - MONOB.width(yr, 14) / 2, 792)}" fill="{col}"/>'
    w.add(ax)

    # edges ------------------------------------------------------------------
    order = {k: i for i, k in enumerate(["hub"] + list(N.DOMAINS) + list(N.PROJECTS) + N.TECH)}
    ecss, edraw, pulses = [], [], []
    for i, (a, b, kind) in enumerate(edges):
        (ax_, ay), (bx, by) = pos[a], pos[b]
        mx, my = (ax_ + bx) / 2, (ay + by) / 2
        L = math.hypot(bx - ax_, by - ay) + 1e-6
        off = (0.13 if i % 2 else -0.13) * L
        qx, qy = mx - (by - ay) / L * off, my + (bx - ax_) / L * off
        d = f"M{ax_:.1f} {ay:.1f}Q{qx:.1f} {qy:.1f} {bx:.1f} {by:.1f}"
        pk = a if nodes[a]["kind"] == "project" else (b if nodes[b]["kind"] == "project" else None)
        if kind in ("pt", "pd") and pk:
            col, op, sw = YC[nodes[pk]["year"]], (0.55 if kind == "pt" else 0.35), 1.6
        elif kind == "hubd":
            col, op, sw = EDGEW, 0.35, 1.8
        elif kind == "td":
            col, op, sw = ORANGE, 0.28, 1.2
        else:
            col, op, sw = TECHC, 0.25, 1.1
        delay = 0.4 + order[a] * 0.045
        edraw.append(f'<path class="eg" style="animation-delay:{delay:.2f}s" d="{d}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{sw}" stroke-linecap="round" pathLength="1"/>')
        if kind != "tt" or rnd.random() < 0.5:
            dur = 3.2 + rnd.random() * 4
            pcol = col if col != EDGEW else CYAN
            rev = rnd.random() < 0.5
            pulses.append(f'<circle class="pl" r="2.6" fill="{pcol}"><animateMotion dur="{dur:.1f}s" begin="{rnd.random() * 6 + 1.5:.1f}s" repeatCount="indefinite" '
                          f'path="{d}" keyPoints="{"1;0" if rev else "0;1"}" keyTimes="0;1" calcMode="linear"/></circle>')
    w.add("".join(edraw) + "".join(pulses))
    w.css.append("@keyframes eg{from{stroke-dasharray:1;stroke-dashoffset:1}to{stroke-dasharray:1;stroke-dashoffset:0}}"
                 ".eg{animation:eg 1.1s ease-out both}"
                 "@keyframes np{from{opacity:0;transform:scale(.2)}to{opacity:1;transform:scale(1)}}"
                 ".nd{transform-box:fill-box;transform-origin:center;animation:np .6s cubic-bezier(.2,1.5,.4,1) both}"
                 "@keyframes br{0%,100%{opacity:.25;transform:scale(1)}50%{opacity:.7;transform:scale(1.5)}}"
                 ".br{transform-box:fill-box;transform-origin:center;animation:br 3.2s ease-in-out infinite}"
                 "@keyframes sp{to{transform:rotate(360deg)}}"
                 ".sp{transform-box:fill-box;transform-origin:center;animation:sp 18s linear infinite}"
                 ".sp2{animation-direction:reverse;animation-duration:26s}")
    w.m_hide.append(".pl")

    # nodes + labels ----------------------------------------------------------
    taken = []  # label boxes

    nbox = {k: (pos[k][0] - 14, pos[k][1] - 14, pos[k][0] + 14, pos[k][1] + 14) for k in nodes}
    cur = [None]

    def free(bx0, by0, bx1, by1):
        for kk, (a0, b0, a1, b1) in nbox.items():
            if kk != cur[0] and bx0 < a1 and bx1 > a0 and by0 < b1 and by1 > b0:
                return False
        if bx0 < 14 or bx1 > W - 14 or by0 < 175 or by1 > 758:
            return False
        for (a0, b0, a1, b1) in taken:
            if bx0 < a1 + 4 and bx1 > a0 - 4 and by0 < b1 + 3 and by1 > b0 - 3:
                return False
        return True

    def place(x, y, r, tw, th):
        cands = [(x + r + 8, y - th / 2), (x - r - 8 - tw, y - th / 2), (x - tw / 2, y + r + 6), (x - tw / 2, y - r - 6 - th)]
        for cx0, cy0 in cands:
            if free(cx0, cy0, cx0 + tw, cy0 + th):
                taken.append((cx0, cy0, cx0 + tw, cy0 + th))
                return cx0, cy0
        cx0, cy0 = cands[0]
        taken.append((cx0, cy0, cx0 + tw, cy0 + th))
        return cx0, cy0

    node_svg, label_svg = [], []
    for k, nd in nodes.items():
        x, y = pos[k]
        i = order[k]
        cur[0] = k
        dly = f'style="animation-delay:{0.2 + i * 0.05:.2f}s"'
        kind = nd["kind"]
        if kind == "hub":
            rg = w.uid("rg")
            w.defs.append(f'<radialGradient id="{rg}"><stop offset="0" stop-color="{BG}"/><stop offset=".35" stop-color="{CYAN}"/><stop offset="1" stop-color="{PURPLE}"/></radialGradient>')
            node_svg.append(f'<g class="nd" {dly}><circle class="br" cx="{x:.1f}" cy="{y:.1f}" r="46" fill="{CYAN}" opacity=".25"/>'
                            f'<circle class="sp" cx="{x:.1f}" cy="{y:.1f}" r="42" fill="none" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="3 7"/>'
                            f'<circle class="sp sp2" cx="{x:.1f}" cy="{y:.1f}" r="54" fill="none" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="14 10"/>'
                            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="30" fill="url(#{rg})"/></g>')
            lab = "GHOST KING"
            label_svg.append(f'<g class="nd" {dly}><path d="{MONOB.path(lab, 13, x - MONOB.width(lab, 13) / 2, y + 76)}" fill="{TEXT}"/></g>')
            taken.append((x - 70, y - 60, x + 70, y + 84))
        elif kind == "domain":
            node_svg.append(f'<g class="nd" {dly}><circle class="br" cx="{x:.1f}" cy="{y:.1f}" r="22" fill="{ORANGE}" opacity=".25"/>'
                            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="15" fill="{BG}" stroke="{ORANGE}" stroke-width="2.5"/><circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{ORANGE}"/></g>')
            lab = nd["label"]
            tw_ = FRED.width(lab, 18)
            lx_, ly_ = place(x, y, 15, tw_, 20)
            label_svg.append(f'<g class="nd" {dly}><path d="{FRED.path(lab, 18, lx_, ly_ + 16)}" fill="{DOMC}"/></g>')
        elif kind == "project":
            col = YC[nd["year"]]
            planned = nd["year"] == "2026"
            r = 12 if nd["year"] != "lab" else 8
            ring = f' stroke-dasharray="3 3"' if planned else ""
            node_svg.append(f'<g class="nd" {dly}><circle class="br" cx="{x:.1f}" cy="{y:.1f}" r="{r + 10}" fill="{col}" opacity=".25"/>'
                            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" fill-opacity="{0.35 if planned else 0.95}" stroke="{col}" stroke-width="2.5"{ring}/></g>')
            lab = nd["label"]
            size = 21 if nd["year"] != "lab" else 15
            tw_ = FRED.width(lab, size, 0.5)
            note = nd.get("note", "")
            th = size + (18 if note else 0)
            tw2 = max(tw_, MONO.width(note, 12) if note else 0)
            lx_, ly_ = place(x, y, r + 8, tw2, th)
            g = f'<path d="{FRED.path(lab, size, lx_, ly_ + size * 0.82, 0.5)}" fill="{col}"/>'
            if note:
                g += f'<path d="{MONO.path(note, 12, lx_, ly_ + size + 13)}" fill="{MUTED}"/>'
            label_svg.append(f'<g class="nd" {dly}>{g}</g>')
        else:
            node_svg.append(f'<g class="nd" {dly}><circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{TECHC}"/><circle class="br" cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{TECHC}" opacity=".2" style="animation-delay:{rnd.random() * 3:.1f}s"/></g>')
            lab = nd["label"]
            tw_ = MONO.width(lab, 12.5)
            lx_, ly_ = place(x, y, 5, tw_, 15)
            label_svg.append(f'<g class="nd" {dly}><path d="{MONO.path(lab, 12.5, lx_, ly_ + 12)}" fill="{SOFT}"/></g>')
    w.add("".join(node_svg) + "".join(label_svg))
    save(w, "neural-map.svg", "Neural web of Ghost King's projects from 2024 to 2026: DDoS Detection, Sono Lumos Smart Cane, EduSense+, TaskForge, Indian InSite and QuantaNet, plus three labs, all connected to the technology stack and domains they use.")


# =========================================================================


def head(w, cmd, title, c1, c2):
    t = w.prompt(40, 92, cmd, 0.4)
    tsvg, _ = w.title(40, 150, title, 52, c1, c2)
    w.reveal(tsvg, t + 0.1, "pop", 0.6, "0% 100%")
    return t + 0.6


def wrapw(font, size, text, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if cur and font.width(trial, size) > maxw:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + ([cur] if cur else [])


def card(x, y, w_, h_, color=CARD_LINE, fill=CARD, r=14):
    return f'<rect x="{x}" y="{y}" width="{w_}" height="{h_}" rx="{r}" fill="{fill}" stroke="{color}" stroke-width="1.5"/>'


def education():
    w = Win("edu", 1200, 390, "ghost@king: ~/education", "edu", T=22, tty="tty3")
    t = head(w, "cat education.log", "EDUCATION", CYAN, BLUE)
    w.add(card(40, 184, 1120, 176))
    t = w.typed(72, 232, [("B.Tech in Artificial Intelligence & Data Science", TEXT)], size=24, t0=t, cps=38, font=MONOB, cover=CARD)
    t = w.typed(72, 268, [("MMCOE (SPPU), Pune", CYAN), ("  |  ", MUTED), ("2024 - 2028", SOFT), ("  |  ", MUTED), ("currently in " + CONTENT["year"], YELLOW)], size=19, t0=t + 0.1, cps=40, cover=CARD)
    # degree progress: 4 years
    w.add(f'<path d="{MONO.path("degree.progress", 14, 72, 318)}" fill="{MUTED}"/>')
    seg = ""
    for i in range(4):
        x = 250 + i * 190
        if i < 2:
            seg += f'<rect x="{x}" y="304" width="178" height="16" rx="8" fill="{GREEN}"/>'
        elif i == 2:
            seg += (f'<rect x="{x}" y="304" width="178" height="16" rx="8" fill="{CYAN}" fill-opacity=".15" stroke="{CYAN}" stroke-width="1.5"/>'
                    f'<rect class="grow" x="{x}" y="304" width="104" height="16" rx="8" fill="{CYAN}"/>')
        else:
            seg += f'<rect x="{x}" y="304" width="178" height="16" rx="8" fill="none" stroke="{LINE}" stroke-width="1.5" stroke-dasharray="4 5"/>'
        seg += f'<path d="{MONO.path("Y" + str(i + 1), 12, x + 4, 340)}" fill="{MUTED if i > 2 else SOFT}"/>'
    w.css.append("@keyframes gw{0%,100%{opacity:.65}50%{opacity:1}}.grow{animation:gw 2.4s ease-in-out infinite}")
    w.reveal(seg, t + 0.2, "fade", 0.6)
    # sticker
    sticker = (f'<g transform="translate(960 206) rotate(-5)"><rect x="3" y="4" width="170" height="54" rx="12" fill="#000" opacity=".45"/>'
               f'<rect width="170" height="54" rx="12" fill="{YELLOW}"/>'
               f'<path d="{FRED.path(CONTENT["year"].upper().replace("RD", "RD"), 28, 85 - FRED.width(CONTENT["year"].upper(), 28) / 2, 38)}" fill="#1b1340"/></g>')
    w.reveal(sticker, t + 0.4, "pop", 0.5)
    save(w, "education.svg", "Education: B.Tech in Artificial Intelligence and Data Science at MMCOE (SPPU), Pune, 2024 to 2028, currently in " + CONTENT["year"] + ".")


def skills():
    rows = [("hardware", "Server components, HDD, SSD, NIC, RAM, PSU, cabling", PINK),
            ("network", "TCP/IP, DNS, DHCP, LAN/WAN, switch & router basics", CYAN),
            ("os_cli", "Linux (Ubuntu/CentOS), Windows Server, bash scripting", GREEN),
            ("cloud", "Azure Fundamentals (AZ-900), Google Cloud Run, cloud infra", BLUE),
            ("code", "Python, SQL, C/C++, Node.js", ORANGE),
            ("security", "Cybersecurity principles, access controls, data protection", PURPLE),
            ("data_ai", "ML fundamentals, pandas, numpy, scikit-learn, YOLOv8, EasyOCR", YELLOW)]
    H = 200 + len(rows) * 50 + 20
    w = Win("skills", 1200, H, "ghost@king: ~/skills", "skills", T=24, tty="tty4")
    t = head(w, "ls -la skills/", "SKILLS", PINK, ORANGE)
    y = 214
    for name, desc, col in rows:
        svg, cw = w.chip(40, y - 25, name, col, size=15, h=36)
        w.reveal(svg, t, "pop", 0.35, "0% 50%")
        t = w.typed(246, y, [(desc, SOFT)], size=19, t0=t + 0.05, cps=48)
        y += 50
    w.cursor(246, y - 50, 19, t) if False else None
    save(w, "skills.svg", "Skills: server hardware, networking (TCP/IP, DNS, DHCP), Linux and Windows Server with bash, Azure fundamentals and Google Cloud Run, Python, SQL, C/C++ and Node.js, cybersecurity principles, ML fundamentals with pandas, numpy, scikit-learn, YOLOv8 and EasyOCR.")


def projects():
    items = [("Network Packet Analyzer", ["Python", "Scapy", "Wireshark"], "Real-time packet capture tool to analyze TCP/IP traffic and diagnose network anomalies.", CYAN),
             ("Hardware Inventory Tracker", ["Python", "CLI", "SQLite"], "CLI asset-management tool to log, track and report computer component inventory.", GREEN),
             ("AI-Based Server Log Anomaly Detector", ["Python", "scikit-learn", "pandas"], "ML classification to identify unusual patterns in server logs for datacenter monitoring and uptime.", PINK)]
    w = Win("proj", 1200, 486, "ghost@king: ~/projects", "proj", T=26, tty="tty5")
    t = head(w, "ls projects/", "PROJECTS", GREEN, CYAN)
    cw, gap = 352, 28
    for i, (name, tags, desc, col) in enumerate(items):
        x = 40 + i * (cw + gap)
        w.reveal(card(x, 186, cw, 262, col) + f'<rect x="{x}" y="186" width="{cw}" height="6" rx="3" fill="{col}"/>', t, "rise", 0.5)
        ty = 232
        for ln in wrapw(FRED, 23, name, cw - 44):
            w.reveal(f'<path d="{FRED.path(ln, 23, x + 22, ty)}" fill="{col}"/>', t + 0.2, "fade", 0.4)
            ty += 28
        cx = x + 22
        for tg in tags:
            svg, tw_ = w.chip(cx, ty - 8, tg, SOFT, size=12, h=26, fill_a=0.08)
            w.reveal(svg, t + 0.4, "fade", 0.4)
            cx += tw_ + 8
        dy = ty + 46
        tt = t + 0.6
        for ln in wrapw(MONO, 15, desc, cw - 44):
            tt = w.typed(x + 22, dy, [(ln, SOFT)], size=15, t0=tt, cps=44, cover=CARD)
            dy += 25
        t += 0.35
    save(w, "projects.svg", "Projects: Network Packet Analyzer (Python, Scapy, Wireshark), Hardware Inventory Tracker (Python, CLI, SQLite), AI-Based Server Log Anomaly Detector (Python, scikit-learn, pandas).")


def leadership():
    items = [("Vice President, Cybersecurity Club", "MMCOE, Pune  |  2025 - present", ORANGE,
              ["Led workshops on ethical hacking and network security", "Coordinated inter-college cybersecurity competitions"]),
             ("Tech Team Member, ACM Student Chapter", "MMCOE, Pune  |  2024 - present", CYAN,
              ["Built infrastructure for hackathons and club events", "Collaborated on cross-functional problem solving"]),
             ("Event Manager, MicDrop Club", "MMCOE, Pune  |  2024 - present", PINK,
              ["Planned and ran college events, logistics and timelines", "Coordinated stakeholders under real-time pressure"])]
    w = Win("lead", 1200, 200 + 3 * 150 + 10, "ghost@king: ~/leadership", "lead", T=26, tty="tty6")
    t = head(w, "git log --leadership", "LEADERSHIP", ORANGE, YELLOW)
    w.add(f'<path d="M70 196V{200 + 3 * 150 - 20}" stroke="{LINE}" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>')
    y = 214
    for role, meta, col, bullets in items:
        w.reveal(f'<circle cx="70" cy="{y - 8}" r="11" fill="{BG}" stroke="{col}" stroke-width="3"/><circle cx="70" cy="{y - 8}" r="4" fill="{col}"/>', t, "pop", 0.4)
        w.reveal(f'<path d="{FRED.path(role, 27, 104, y)}" fill="{col}"/>', t + 0.1, "rise", 0.45)
        w.reveal(f'<path d="{MONO.path(meta, 15, 104, y + 28)}" fill="{MUTED}"/>', t + 0.3, "fade", 0.4)
        tt = t + 0.5
        by = y + 62
        for b in bullets:
            tt = w.typed(104, by, [("> ", col), (b, SOFT)], size=18, t0=tt, cps=50)
            by += 28
        t = tt - 0.8
        y += 150
    save(w, "leadership.svg", "Leadership: Vice President of the Cybersecurity Club, Tech Team Member of the ACM Student Chapter, Event Manager of the MicDrop Club, all at MMCOE, Pune.")


def certifications():
    rows = [("CompTIA A+", "PURSUING", YELLOW), ("Microsoft Azure AZ-900", "IN PROGRESS", CYAN),
            ("Google IT Support Professional Certificate", "", GREEN), ("Cisco Networking Essentials", "", GREEN),
            ("NPTEL Data Structures & Algorithms", "", GREEN)]
    w = Win("cert", 1200, 200 + len(rows) * 58 + 20, "ghost@king: ~/certifications", "cert", T=24, tty="tty7")
    t = head(w, "cat certifications.txt", "CERTIFICATIONS", PURPLE, PINK)
    y = 222
    w.css.append("@keyframes cs{to{transform:rotate(360deg)}}.cs{transform-box:fill-box;transform-origin:center;animation:cs 1.6s linear infinite}")
    for name, status, col in rows:
        if status:
            icon = f'<circle cx="64" cy="{y - 7}" r="12" fill="none" stroke="{col}" stroke-opacity=".25" stroke-width="3"/><path class="cs" d="M64 {y - 19}a12 12 0 0 1 12 12" fill="none" stroke="{col}" stroke-width="3" stroke-linecap="round"/>'
        else:
            icon = f'<circle cx="64" cy="{y - 7}" r="12" fill="{col}" fill-opacity=".18" stroke="{col}" stroke-width="2"/><path d="M58 {y - 7}l5 5 9-10" fill="none" stroke="{col}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        w.reveal(icon, t, "pop", 0.35)
        t = w.typed(96, y, [(name, TEXT)], size=21, t0=t + 0.05, cps=44, font=MONOB)
        if status:
            svg, cw_ = w.chip(1160 - 150 - 10, y - 26, status, col, size=13, h=32)
            # right-align chip
            svg, cw_ = w.chip(1160 - cw_ - 0, y - 26, status, col, size=13, h=32)
            w.reveal(svg, t, "pop", 0.4)
        y += 58
    save(w, "certifications.svg", "Certifications: CompTIA A+ (pursuing), Microsoft Azure AZ-900 (in progress), Google IT Support Professional Certificate, Cisco Networking Essentials, NPTEL Data Structures and Algorithms.")


def strengths():
    items = ["Detail-oriented & process-driven", "Fast learner in tech environments", "Leadership & event coordination",
             "Strong communication & teamwork", "Problem-solving under pressure", "Adaptable to shift-based work"]
    cols = [PINK, CYAN, GREEN, ORANGE, PURPLE, YELLOW]
    w = Win("str", 1200, 200 + 3 * 88 + 20, "ghost@king: ~/strengths", "str", T=22, tty="tty8")
    t = head(w, "cat strengths.md", "STRENGTHS", GREEN, YELLOW)
    for i, (txt, col) in enumerate(zip(items, cols)):
        x, y = 40 + (i % 2) * 570, 188 + (i // 2) * 88
        svg = (card(x, y, 550, 70, col, fill=CARD) + f'<rect x="{x}" y="{y}" width="8" height="70" rx="4" fill="{col}"/>'
               f'<circle cx="{x + 40}" cy="{y + 35}" r="9" fill="{col}"/><circle cx="{x + 40}" cy="{y + 35}" r="15" fill="none" stroke="{col}" stroke-opacity=".4"/>'
               f'<path d="{FRED.path(txt, 24, x + 74, y + 44)}" fill="{TEXT}"/>')
        w.reveal(svg, t + i * 0.28, "rise", 0.45)
    save(w, "strengths.svg", "Strengths: detail-oriented and process-driven, fast learner in tech environments, leadership and event coordination, strong communication and teamwork, problem-solving under pressure, adaptable to shift-based work.")


MISSION_LINE = "I turn curiosity into code."
MISSION_HOOK = "Curiosity in. Code out. Smiles everywhere."
MISSION_BODY = ("I follow curiosity wherever it leads, then turn what I learn into code. I build, break and rebuild "
                "systems until I truly understand them, and I use that understanding to make things that help people "
                "- tools that save someone's time, ease someone's day, or simply make them smile. "
                "If the people around me are happier, the code did its job.")


def mission():
    qsize, hsize, size, lh = 56, 34, 24, 38
    lines = wrapw(ITAL, size, MISSION_BODY, 1000)
    card_h = 28 + 104 + 36 + 56 + len(lines) * lh + 22
    H = 184 + card_h + 28
    w = Win("miss", 1200, H, "ghost@king: ~/mission", "miss", T=28, tty="tty9")
    t = head(w, "cat mission.txt", "MISSION", PINK, PURPLE)
    g = w.grad(PINK, PURPLE, vertical=False)
    w.add(card(40, 184, 1120, card_h, PINK))
    # 1) the quoted headline
    tw = ITALB.width(MISSION_LINE, qsize)
    x = (1200 - tw) / 2
    w.reveal(f'<path d="{FRED.path(chr(8220), 100, 66, 290)}" fill="url(#{g})" opacity=".9"/>', t, "pop", 0.5, "0% 100%")
    w.reveal(f'<path d="{FRED.path(chr(8221), 100, 1134 - FRED.width(chr(8221), 100), 318)}" fill="url(#{g})" opacity=".9"/>', t + 0.2, "pop", 0.5, "100% 100%")
    w.reveal(f'<path d="{ITALB.path(MISSION_LINE, qsize, x, 284)}" fill="url(#{g})"/>', t + 0.4, "rise", 0.6)
    # divider
    w.reveal(f'<path d="M76 332H1124" stroke="{PINK}" stroke-opacity=".35" stroke-width="2" stroke-dasharray="2 8" stroke-linecap="round"/>', t + 0.9, "fade", 0.5)
    # 2) hook
    hx = (1200 - FRED.width(MISSION_HOOK, hsize, 1)) / 2
    w.reveal(f'<path d="{FRED.path(MISSION_HOOK, hsize, 76, 384, 1)}" fill="url(#{g})"/>', t + 1.2, "pop", 0.55, "0% 100%")
    # 3) body
    y, tt = 432, t + 1.8
    for ln in lines:
        w.reveal(f'<path d="{ITAL.path(ln, size, 76, y)}" fill="{TEXT}"/>', tt, "rise", 0.5)
        tt += 0.45
        y += lh
    save(w, "mission.svg", "Mission: " + MISSION_LINE + " " + MISSION_HOOK + " " + MISSION_BODY)


def retro_header():
    w = Win("retro", 1200, 200, "ghost@king: ~/retro-lab", "retro", T=20, tty="tty10")
    t = head(w, "ls ~/retro-lab", "RETRO LAB", GREEN, YELLOW)
    w.reveal(f'<path d="{MONO.path("the machines and pixels that got me here", 17, 44, 184)}" fill="{MUTED}"/>', t, "fade", 0.6)
    save(w, "retro-lab.svg", "Retro lab: the machines and pixels that got me here.")


def footer():
    w = Win("foot", 1200, 190, "ghost@king: ~", "foot", T=14, tty="tty0")
    t = w.prompt(40, 96, 'echo "thanks for stopping by"', 0.5, cps=20)
    w.reveal(f'<path d="{MONO.path("thanks for stopping by", 21, 40, 132)}" fill="{SOFT}"/>', t + 0.2, "fade", 0.4)
    t = w.prompt(40, 168, "", t + 0.8, cps=20, cursor_end=True)
    save(w, "footer.svg", "Terminal prompt: thanks for stopping by.")


if __name__ == "__main__" and "GHOST_THEME" not in __import__("os").environ:
    import subprocess, os
    for th in ("light", "dark"):
        print(f"--- {th} theme")
        subprocess.run([sys.executable, __file__, *sys.argv[1:]], env={**os.environ, "GHOST_THEME": th}, check=True)
elif __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    which = sys.argv[1:] or ["hero", "neural_map", "education", "skills", "projects", "leadership", "certifications", "strengths", "mission", "retro_header", "footer"]
    for name in which:
        globals()[name]()
