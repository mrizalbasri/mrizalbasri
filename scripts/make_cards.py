"""Generate the pixel-art README cards from live GitHub data.

Needs the `gh` CLI with a token (GH_TOKEN in Actions). Run from the repo root:
    python scripts/make_cards.py
Writes: assets/about.svg, focus.svg, stats.svg, footer.svg, h-*.svg, projects/*.svg
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from pixel import (BG, BG2, CREAM, CYAN, GREEN, LINE, LINE_DARK, MUTED, ORANGE, ORANGE_LIGHT,  # noqa: E402
                   PINK, WALL, YELLOW, frame, mono, ptext, sprite, svg, text_width, wrap)

USERNAME = "mrizalbasri"
DISPLAY_NAME = "M. Rizal Basri"
TAGLINE = "Informatics student | IT Security | AI Engineer | Full-Stack Dev"
# Repos to draw as pixel cards in assets/projects/. Empty because GitHub already shows
# pinned repos under the README. Example: ["vaultpass", "Avenra"]
FEATURED = []
FOCUS = [
    ("FULL-STACK", "monitor", "Web apps with SvelteKit, Next.js, FastAPI, and Go, backed by PostgreSQL."),
    ("AI ENGINEERING", "robot", "AI agents, RAG, and explainable ML with LangGraph, PyTorch, and scikit-learn."),
    ("SECURITY", "shield", "Learning offensive and defensive security with Kali Linux and Wireshark."),
]
W = 900
LANG_COLORS = {"TypeScript": "#3178c6", "JavaScript": "#f1e05a", "Svelte": "#ff3e00", "Python": "#3572A5",
               "Go": "#00ADD8", "Vue": "#41b883", "CSS": "#563d7c", "HTML": "#e34c26", "Astro": "#ff5a03"}
QUERY = """query($login: String!, $cursor: String) {
  user(login: $login) {
    name bio websiteUrl
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions totalPullRequestContributions
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes { name description url isPrivate stargazerCount primaryLanguage { name color } }
    }
  }
}"""


def gh_graphql(cursor=None):
    args = ["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"login={USERNAME}"]
    if cursor:
        args += ["-f", f"cursor={cursor}"]
    res = json.loads(subprocess.run(args, check=True, capture_output=True, text=True, encoding="utf-8").stdout)
    if res.get("errors") or not res.get("data", {}).get("user"):
        raise SystemExit(f"GitHub query failed: {res.get('errors')}")
    return res["data"]["user"]


def fetch():
    user, repos, cursor = None, [], None
    while True:
        page = gh_graphql(cursor)
        user = user or page
        repos += page["repositories"]["nodes"]
        info = page["repositories"]["pageInfo"]
        if not info["hasNextPage"]:
            break
        cursor = info["endCursor"]
    return user, repos


def streaks(weeks):
    days = [d for w in weeks for d in w["contributionDays"]]
    best = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] > 0 else 0
        best = max(best, cur)
    # current streak: today may still be empty, so allow it
    current = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"] > 0:
            current += 1
        elif i > 0:
            break
    return best, current


def compact(n):
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M".replace(".0M", "M")
    if n >= 1000:
        return f"{n / 1000:.1f}K".replace(".0K", "K")
    return str(n)


def blink(color, x, y, w, h, dur="1s"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}">'
            f'<animate attributeName="opacity" values="1;1;0;0" dur="{dur}" repeatCount="indefinite"/></rect>')


def title(label, x, y, scale=3):
    return ptext("> " + label, x, y, scale, ORANGE)


# ---------------------------------------------------------------- icons
ICONS = {
    "monitor": [
        "cccccccccc", "caaaaaaaac", "cagggaaaac", "caaagggaac", "cagggaaaac",
        "caaaaaaaac", "cccccccccc", "....cc....", "..cccccc..", "..........",
    ],
    "robot": [
        "....pp....", "....cc....", ".cccccccc.", ".caaaaaac.", ".cagaagac.",
        ".caaaaaac.", ".cappppac.", ".cccccccc.", "c.cc..cc.c", "..cc..cc..",
    ],
    "shield": [
        "cccccccccc", "caaaaaaaac", "caaaggaaac", "caagaagaac", "caaggggaac",
        "caaggggaac", ".caaaaaac.", "..caaaac..", "...caac...", "....cc....",
    ],
    "commit": [
        "...a...", "...a...", "..ccc..", ".ccacc.", "..ccc..", "...a...", "...a...",
    ],
    "pr": [
        "c....c.", "c...cc.", "c..c.c.", "c....c.", "c....c.", "c....c.", "c....c.",
    ],
    "star": [
        "...c...", "...c...", "ccccccc", ".ccccc.", "..ccc..", ".cc.cc.", "c.....c",
    ],
    "flame": [
        "...c...", "..cc...", "..ccc..", ".ccacc.", ".caaac.", "ccaaacc", ".ccccc.",
    ],
    "lock": [
        "...cccc...", "..c....c..", "..c....c..", ".aaaaaaaa.", ".aaaaaaaa.",
        ".aaaccaaa.", ".aaaccaaa.", ".aaaacaaa.", ".aaaaaaaa.", "..........",
    ],
    "nodes": [
        "aa......aa", "aa......aa", ".c......c.", ".cccccccc.", "....cc....",
        "....aa....", "....aa....", "...c..c...", "..aa..aa..", "..aa..aa..",
    ],
    "people": [
        "..aa...cc.", ".aaaa.cccc", ".aaaa.cccc", "..aa...cc.", "..........",
        ".aaaa.cccc", "aaaaaacccc", "aaaaaacccc", "aaaaaacccc", "..........",
    ],
    "map": [
        "cccccccccc", "caaagaaaac", "caagggaaac", "cagggggaac", "caagggaggc",
        "caaagaggac", "caaaaaagac", "caggaaaaac", "caggaaaaac", "cccccccccc",
    ],
    "receipt": [
        ".cccccccc.", ".caaaaaac.", ".caggggac.", ".caaaaaac.", ".cagggaac.",
        ".caaaaaac.", ".caggggac.", ".caaaaaac.", ".caaaaaac.", ".c.c.c.c..",
    ],
    "heart": [
        ".cc...cc..", "cacc.ccac.", "caacccaac.", "caaaaaaac.", "caaaaaaac.",
        ".caaaaac..", "..caaac...", "...cac....", "....c.....", "..........",
    ],
}
PROJECT_ICON = {
    "vaultpass": ("lock", {"c": CREAM, "a": PINK}),
    "Avenra": ("nodes", {"c": CREAM, "a": CYAN}),
    "Betah": ("people", {"c": CYAN, "a": GREEN}),
    "Equora": ("map", {"c": CREAM, "a": "#2f6fa8", "g": GREEN}),
    "Tera": ("receipt", {"c": ORANGE, "a": CREAM, "g": "#8a6a4a"}),
    "Hygeia": ("heart", {"c": PINK, "a": "#ff9ec4"}),
    "Freesets": ("gift", {"c": YELLOW, "a": PINK}),
    "baby-ui": ("blocks", {"c": CYAN, "a": PINK, "g": GREEN}),
}
OPEN_SOURCE = ["cosmoart/Freesets", "kanakkholwal/baby-ui"]
ICONS["gift"] = [
    "..c....c..", "...c..c...", "cccccccccc", "caaaccaaac", "cccccccccc",
    ".caaccaac.", ".caaccaac.", ".caaccaac.", ".caaccaac.", ".cccccccc.",
]
ICONS["blocks"] = [
    "cccc..aaaa", "cccc..aaaa", "cccc..aaaa", "cccc..aaaa", "..........",
    "..........", "gggg..cccc", "gggg..cccc", "gggg..cccc", "gggg..cccc",
]


def icon(name, x, y, s, main, accent=CREAM, glow=GREEN):
    return sprite(ICONS[name], x, y, {"c": main, "a": accent, "g": glow, "p": PINK}, s)


# ---------------------------------------------------------------- avatar
def avatar(x, y, s):
    face = [
        "hhhhhhhhhhhhhh", "hhsshhsshhsshh", "hssssssssssssh", "hsseessssseesh",
        "hsseessssseesh", "hnssssssssssnh", "hssssmmmmssssh",
    ]
    rows = [
        "......pppppppppp......",
        "....ppddddddddddpp....",
        "...pdhhhhhhhhhhhhdp...",
        "..pdhhhllhhhhhhhhhdp..",
        "..pdhhllhhhhhhhhhhdp..",
        "..pphhhhhhhhhhhhhhpp..",
    ] + [".dpp" + f + "ppd." for f in face] + [
        "....." + "kssssssssssk" + ".....",
        "......kkkkkkkkkk......",
        "........kkkkkk........",
        "....vvvuuuuuuuuvvv....",
        "..vuuuuuouuuuouuuuuv..",
        ".vuuuuuuouuuuouuuuuuv.",
        ".uuuuuuuuuuuuuuuuuuuu.",
        "uuuuuuuuuuuuuuuuuuuuuu",
    ]
    pal = {"p": PINK, "d": "#c23a73", "h": "#2b1d14", "l": "#4a3222", "s": "#e0a47c", "k": "#c98a63",
           "e": "#1b1b22", "n": "#f08a8a", "m": "#a5523a", "u": "#6b4fd8", "v": "#5238b5", "o": CREAM}
    out = sprite(rows, x, y, pal, s)
    # blinking eyes: skin-coloured lids flash over the eyes
    for ex in (7, 14):
        out += (f'<rect x="{x + ex * s}" y="{y + 9 * s}" width="{2 * s}" height="{2 * s}" fill="#e0a47c" opacity="0">'
                f'<animate attributeName="opacity" values="0;0;1;0" keyTimes="0;0.92;0.96;1" dur="4s" repeatCount="indefinite"/></rect>')
    return out


# ---------------------------------------------------------------- cards
def about_card(user, repo_count, stars):
    h = 230
    b = [frame(0, 0, W, h, BG, LINE)]
    b.append(title("ABOUT", 32, 30))
    b.append(ptext(DISPLAY_NAME, 32, 72, 5, CREAM))
    nw = text_width(DISPLAY_NAME, 5)
    b.append(blink(ORANGE, 32 + nw + 10, 72, 15, 35))
    b.append(mono(TAGLINE, 32, 140, 17, ORANGE_LIGHT))
    site = (user.get("websiteUrl") or "").replace("https://", "").replace("http://", "").rstrip("/")
    info = " · ".join(x for x in [site, f"{user['followers']['totalCount']} followers",
                                   f"{repo_count} repositories", f"{stars} stars"] if x)
    b.append(mono(info, 32, 172, 14, MUTED))
    b.append(mono("$ status: building something cool_", 32, 200, 14, GREEN))
    # avatar in a cream frame
    ax, ay = W - 196, 30
    b.append(frame(ax, ay, 164, 170, CREAM, "#6b4b2a", p=4, bw=5))
    b.append(f'<rect x="{ax + 10}" y="{ay + 10}" width="144" height="150" fill="{WALL}"/>')
    b.append(f'<rect x="{ax + 10}" y="{ay + 130}" width="144" height="30" fill="#1d4a4c"/>')
    b.append(avatar(ax + 16, ay + 28, 6))
    return svg(W, h, "".join(b), f"About {DISPLAY_NAME}")


def focus_card():
    h = 220
    b = [frame(0, 0, W, h, BG, LINE), title("FOCUS", 32, 30)]
    pw, gap = 270, 15
    for i, (name, ic, desc) in enumerate(FOCUS):
        x = 32 + i * (pw + gap)
        b.append(frame(x, 72, pw, 124, BG2, LINE_DARK, p=3, bw=3))
        b.append(icon(ic, x + 16, 88, 3, ORANGE, BG, GREEN))
        b.append(ptext(name, x + 60, 96, 2, CREAM))
        for j, line in enumerate(wrap(desc, 30)[:4]):
            b.append(mono(line, x + 16, 140 + j * 18, 13, MUTED))
    return svg(W, h, "".join(b), "Focus areas")


def stats_card(cc, stars, best, current, languages, scope):
    h = 330
    b = [frame(0, 0, W, h, BG, LINE), title("STATS", 32, 30)]
    stats = [("commit", compact(cc["totalCommitContributions"]), "COMMITS", ORANGE),
             ("pr", compact(cc["totalPullRequestContributions"]), "PULL REQS", CYAN),
             ("star", compact(stars), "STARS", YELLOW),
             ("flame", f"{best}D", "BEST STREAK", PINK)]
    bw_, gap = 199, 12
    for i, (ic, val, label, col) in enumerate(stats):
        x = 32 + i * (bw_ + gap)
        b.append(frame(x, 70, bw_, 112, BG2, LINE_DARK, p=3, bw=3))
        b.append(icon(ic, x + 16, 86, 3, col, BG2))
        b.append(ptext(val, x + 16, 116, 5, CREAM))
        b.append(ptext(label, x + 16, 160, 2, MUTED))
    total = cc["contributionCalendar"]["totalContributions"]
    b.append(ptext(f"{total} CONTRIBUTIONS THIS YEAR", 32, 202, 2, ORANGE_LIGHT))
    b.append(ptext(f"CURRENT STREAK {current}D", W - 32 - text_width(f"CURRENT STREAK {current}D", 2), 202, 2, PINK))
    # language bar made of pixel blocks
    b.append(ptext("TOP LANGUAGES", 32, 236, 2, MUTED))
    total_n = sum(n for _, _, n in languages) or 1
    blocks, x0, bwid = 52, 32, 16
    cells = []
    for name, color, n in languages:
        cells += [color] * round(n / total_n * blocks)
    cells = (cells + [languages[-1][1]] * blocks)[:blocks] if languages else []
    for i, c in enumerate(cells):
        b.append(f'<rect x="{x0 + i * bwid}" y="256" width="{bwid - 2}" height="14" fill="{c}"/>')
    lx = 32
    for name, color, n in languages:
        b.append(f'<rect x="{lx}" y="286" width="10" height="10" fill="{color}"/>')
        label = f"{name} {round(n / total_n * 100)}%"
        b.append(mono(label, lx + 16, 296, 13, CREAM))
        lx += 16 + len(label) * 8 + 22
    upd = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    b.append(mono(f"updated {upd} UTC · {scope}", 32, 318, 11, MUTED))
    return svg(W, h, "".join(b), "GitHub stats")


def project_card(repo, owner=None):
    w, h = 440, 170
    name = repo["name"]
    ic, ipal = PROJECT_ICON.get(name, ("monitor", {"c": ORANGE, "a": BG2, "g": GREEN}))
    b = [frame(0, 0, w, h, BG, LINE)]
    b.append(frame(20, 20, 64, 64, BG2, LINE_DARK, p=3, bw=3))
    b.append(sprite(ICONS[ic], 27, 27, {"g": GREEN, "p": PINK, **ipal}, 5))
    b.append(ptext(name, 100, 24, 3, CREAM))
    if owner:
        b.append(mono(f"by {owner}", w - 18, 36, 11, MUTED, anchor="end"))
    desc = repo.get("description") or "No description yet."
    lines = wrap(desc, 40)
    if len(lines) > 4:
        lines = lines[:4]
        lines[-1] = lines[-1][:37].rstrip() + "..."
    for j, line in enumerate(lines):
        b.append(mono(line, 100, 68 + j * 18, 13, MUTED))
    b.append(icon("star", 20, 136, 2, YELLOW, BG))
    b.append(ptext(str(repo["stargazerCount"]), 40, 136, 2, CREAM))
    lang = repo.get("primaryLanguage") or {"name": "-", "color": MUTED}
    lw = len(lang["name"]) * 8
    b.append(f'<rect x="{w - 34 - lw}" y="137" width="12" height="12" fill="{lang["color"] or MUTED}"/>')
    b.append(mono(lang["name"], w - 18, 148, 13, CREAM, anchor="end"))
    return svg(w, h, "".join(b), f"{name}: {desc}")


def header(label):
    h = 46
    b = [title(label, 4, 10)]
    tw = text_width("> " + label, 3)
    for x in range(tw + 24, W - 24, 12):
        b.append(f'<rect x="{x}" y="20" width="6" height="4" fill="{LINE}"/>')
    b.append(blink(ORANGE, W - 16, 14, 12, 16))
    return svg(W, h, "".join(b), label.title())


def footer(site):
    h = 150
    b = [f'<rect x="0" y="0" width="{W}" height="{h}" fill="{WALL}"/>']
    for x in range(0, W, 30):  # bricks
        b.append(f'<rect x="{x}" y="0" width="2" height="104" fill="#12302f"/>')
    for y in range(0, 104, 24):
        b.append(f'<rect x="0" y="{y}" width="{W}" height="2" fill="#12302f"/>')
    colors = [PINK, YELLOW, CYAN, GREEN]
    b.append(f'<rect x="0" y="8" width="{W}" height="2" fill="#0b1f21"/>')
    for n, x in enumerate(range(15, W, 40)):
        b.append(f'<rect x="{x}" y="12" width="8" height="8" fill="{colors[n % 4]}">'
                 f'<animate attributeName="opacity" values="1;0.3;1" dur="{2 + n % 3}s" begin="{n * 0.3:.1f}s" repeatCount="indefinite"/></rect>')
    msg = "THANKS FOR VISITING!"
    b.append(f'<g>{ptext(msg, (W - text_width(msg, 4)) // 2, 40, 4, ORANGE)}'
             f'<animate attributeName="opacity" values="1;1;0.5;1;1" dur="5s" repeatCount="indefinite"/></g>')
    if site:
        b.append(mono(site, W // 2, 92, 15, CREAM, anchor="middle"))
    b.append(f'<rect x="0" y="104" width="{W}" height="{h - 104}" fill="#4a2f22"/>')
    b.append(f'<rect x="0" y="104" width="{W}" height="4" fill="#3a2419"/>')
    for x in range(0, W, 78):
        b.append(f'<rect x="{x}" y="108" width="3" height="{h - 108}" fill="#3a2419"/>')
    # walking cat, two leg frames
    pal = {"o": "#e8913a", "O": "#f6b066", "k": "#3a2416", "n": "#ff8fa8"}
    body = ["...........o.o", "o.........oooo", "o.oooooooooOkk", ".ooOOOOOOoooon", "..ooooooooooo."]
    legs_a = ["..o..o...o..o."]
    legs_b = [".o..o...o..o.."]
    s = 4
    cat = sprite(body, 0, 0, pal, s)
    fa = sprite(legs_a, 0, 5 * s, pal, s)
    fb = sprite(legs_b, 0, 5 * s, pal, s)
    b.append(f'<g><animateTransform attributeName="transform" type="translate" values="-70 80;{W + 10} 80" dur="16s" repeatCount="indefinite"/>'
             f'{cat}<g>{fa}<animate attributeName="opacity" values="1;0" dur="0.4s" calcMode="discrete" repeatCount="indefinite"/></g>'
             f'<g opacity="0">{fb}<animate attributeName="opacity" values="0;1" dur="0.4s" calcMode="discrete" repeatCount="indefinite"/></g></g>')
    return svg(W, h, "".join(b), "Thanks for visiting")


def main():
    user, repos = fetch()
    public = [r for r in repos if not r["isPrivate"]]
    stars = sum(r["stargazerCount"] for r in public)
    cc = user["contributionsCollection"]
    best, current = streaks(cc["contributionCalendar"]["weeks"])

    counts = {}
    for r in repos:
        lang = r.get("primaryLanguage")
        if lang and lang["name"] not in ("HTML", "Jupyter Notebook"):
            name, color, n = counts.get(lang["name"], (lang["name"], lang["color"] or MUTED, 0))
            counts[lang["name"]] = (name, color, n + 1)
    languages = sorted(counts.values(), key=lambda t: (-t[2], t[0]))[:6]
    include_private = os.environ.get("INCLUDE_PRIVATE") == "true"
    scope = "public + private repos, no forks" if include_private else "public repos, no forks"

    if FEATURED:
        os.makedirs("assets/projects", exist_ok=True)
    os.makedirs("assets/oss", exist_ok=True)
    files = {
        "assets/about.svg": about_card(user, len(public), stars),
        "assets/focus.svg": focus_card(),
        "assets/stats.svg": stats_card(cc, stars, best, current, languages, scope),
        "assets/footer.svg": footer((user.get("websiteUrl") or "").replace("https://", "").rstrip("/")),
    }
    for label in ("TECH STACK", "OPEN SOURCE", "ACTIVITY") + (("PROJECTS",) if FEATURED else ()):
        files[f"assets/h-{label.lower().replace(' ', '-')}.svg"] = header(label)
    by_name = {r["name"]: r for r in public}
    for name in FEATURED:
        if name in by_name:
            files[f"assets/projects/{name.lower()}.svg"] = project_card(by_name[name])
        else:
            print(f"warning: featured repo {name} not found or private", file=sys.stderr)
    for full in OPEN_SOURCE:
        out = subprocess.run(["gh", "api", f"repos/{full}"], check=True, capture_output=True,
                             text=True, encoding="utf-8").stdout
        d = json.loads(out)
        repo = {"name": d["name"], "description": d.get("description"), "stargazerCount": d["stargazers_count"],
                "primaryLanguage": {"name": d.get("language") or "-", "color": LANG_COLORS.get(d.get("language"), MUTED)}}
        files[f"assets/oss/{d['name'].lower()}.svg"] = project_card(repo, owner=d["owner"]["login"])
    for path, content in files.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    print(f"wrote {len(files)} cards · {stars} stars · best streak {best}d")


if __name__ == "__main__":
    main()
