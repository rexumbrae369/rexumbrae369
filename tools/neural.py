"""Neural-web project map: projects <-> tech stack <-> domains, laid out by a small force simulation."""
import math
import random
import numpy as np

# ---- data (everything below comes from the profile's own content) --------
HUB = "hub"
DOMAINS = {  # id: label
    "cyber": "Cybersecurity", "net": "Networking", "ai": "AI / ML", "emb": "Embedded",
    "data": "Data", "cloud": "Cloud", "dist": "Distributed", "infra": "Infrastructure",
}
# id: (label, year-key, short note)
PROJECTS = {
    "ddos": ("DDoS Detection", "2024", "Node.js + Cloud Run"),
    "cane": ("Sono Lumos Cane", "2024", "YOLOv8 + EasyOCR + Pi"),
    "edu": ("EduSense+", "2025", "emotion-aware learning"),
    "task": ("TaskForge", "2025", "ongoing - cyber defense"),
    "insite": ("Indian InSite", "2026", "planned - public data"),
    "quanta": ("QuantaNet", "2026", "planned - GPU/CPU mesh"),
    "pkt": ("Packet Analyzer", "lab", ""),
    "inv": ("Inventory Tracker", "lab", ""),
    "log": ("Log Anomaly AI", "lab", ""),
}
TECH = ["Python", "Node.js", "SQL", "C/C++", "Bash", "Linux", "Windows Server", "Azure", "Cloud Run",
        "TCP/IP", "DNS", "DHCP", "Wireshark", "Scapy", "SQLite", "scikit-learn", "pandas", "numpy",
        "YOLOv8", "EasyOCR", "FastAPI", "Raspberry Pi", "Server HW", "CLI"]
P2T = {
    "ddos": ["Node.js", "Cloud Run", "TCP/IP"],
    "cane": ["YOLOv8", "EasyOCR", "Raspberry Pi", "FastAPI", "Python"],
    "pkt": ["Python", "Scapy", "Wireshark", "TCP/IP"],
    "inv": ["Python", "CLI", "SQLite", "Server HW"],
    "log": ["Python", "scikit-learn", "pandas"],
}
P2D = {
    "ddos": ["cyber", "net", "cloud"], "cane": ["ai", "emb"], "edu": ["ai", "data"],
    "task": ["cyber", "ai", "net"], "insite": ["data", "ai"], "quanta": ["dist", "net", "infra"],
    "pkt": ["net", "cyber"], "inv": ["infra"], "log": ["ai", "infra"],
}
T2D = {
    "Python": ["ai"], "Node.js": ["cloud"], "SQL": ["data"], "C/C++": ["emb"], "Bash": ["infra"],
    "Linux": ["infra"], "Windows Server": ["infra"], "Azure": ["cloud"], "Cloud Run": ["cloud"],
    "TCP/IP": ["net"], "DNS": ["net"], "DHCP": ["net"], "Wireshark": ["net", "cyber"], "Scapy": ["net", "cyber"],
    "SQLite": ["data"], "scikit-learn": ["ai"], "pandas": ["data"], "numpy": ["data"], "YOLOv8": ["ai"],
    "EasyOCR": ["ai"], "FastAPI": ["cloud"], "Raspberry Pi": ["emb"], "Server HW": ["infra"], "CLI": ["infra"],
}
T2T = [("Python", "pandas"), ("Python", "numpy"), ("Python", "scikit-learn"), ("Python", "FastAPI"),
       ("Python", "SQL"), ("SQL", "SQLite"), ("Linux", "Bash"), ("Azure", "Windows Server"),
       ("TCP/IP", "DNS"), ("TCP/IP", "DHCP"), ("Raspberry Pi", "C/C++"), ("Linux", "Raspberry Pi"),
       ("numpy", "pandas"), ("Node.js", "Cloud Run"), ("Azure", "Cloud Run")]
YEAR_X = {"2024": 0.13, "2025": 0.45, "2026": 0.86, "lab": 0.5}


def build_graph():
    nodes = {HUB: dict(kind="hub", label="GHOST KING")}
    for d, l in DOMAINS.items():
        nodes[d] = dict(kind="domain", label=l)
    for p, (l, y, note) in PROJECTS.items():
        nodes[p] = dict(kind="project", label=l, year=y, note=note)
    for t in TECH:
        nodes[t] = dict(kind="tech", label=t)
    edges = []
    for d in DOMAINS:
        edges.append((HUB, d, "hubd"))
    for p, ds in P2D.items():
        edges += [(p, d, "pd") for d in ds]
    for p, ts in P2T.items():
        edges += [(p, t, "pt") for t in ts]
    for t, ds in T2D.items():
        edges += [(t, d, "td") for d in ds]
    edges += [(a, b, "tt") for a, b in T2T]
    return nodes, edges


FIXED = {  # fraction of the box (x, y): chronological columns, hub in the middle
    "hub": (0.50, 0.50),
    "ddos": (0.09, 0.27), "cane": (0.09, 0.73),
    "task": (0.40, 0.09), "edu": (0.60, 0.91),
    "insite": (0.91, 0.27), "quanta": (0.91, 0.73),
}


def layout(nodes, edges, box, seed=3, iters=1800):
    x0, y0, x1, y1 = box
    ids = list(nodes)
    idx = {k: i for i, k in enumerate(ids)}
    rnd = np.random.RandomState(seed)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pos = np.column_stack([rnd.normal(cx, 160, len(ids)), rnd.normal(cy, 110, len(ids))])
    fixed = {}
    for k, (fx, fy) in FIXED.items():
        fixed[idx[k]] = np.array([x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy])
        pos[idx[k]] = fixed[idx[k]]
    want = {"hubd": 150, "pd": 190, "pt": 120, "td": 120, "tt": 90}
    rad = np.array([{"hub": 60, "domain": 56, "project": 56, "tech": 40}[nodes[k]["kind"]] for k in ids])
    E = [(idx[a], idx[b], want[t]) for a, b, t in edges]
    for it in range(iters):
        cool = 1 - it / iters
        d = pos[:, None, :] - pos[None, :, :]
        dist = np.linalg.norm(d, axis=2) + 1e-6
        np.fill_diagonal(dist, 1e9)
        rep = (36000 / dist ** 2) * (1 + (dist < (rad[:, None] + rad[None, :])) * 6)
        disp = (d / dist[..., None] * rep[..., None]).sum(1)
        for a, b, L in E:
            v = pos[b] - pos[a]
            ln = np.linalg.norm(v) + 1e-6
            f = 0.5 * (ln - L)
            disp[a] += v / ln * f
            disp[b] -= v / ln * f
        for i, k in enumerate(ids):
            disp[i] += (np.array([cx, cy]) - pos[i]) * 0.02
        norm = np.linalg.norm(disp, axis=1, keepdims=True) + 1e-6
        pos += disp / norm * np.minimum(norm, 8 * cool + 0.5)
        for i, v in fixed.items():
            pos[i] = v
        pos[:, 0] = np.clip(pos[:, 0], x0 + 50, x1 - 50)
        pos[:, 1] = np.clip(pos[:, 1], y0 + 20, y1 - 20)
    return {k: tuple(pos[idx[k]]) for k in ids}
