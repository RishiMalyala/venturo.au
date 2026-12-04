import os, re, sys

R = "/scratch/xf70/rm1943/RishiPredicts/venturo_site/site_v4/research"
CSS = "/scratch/xf70/rm1943/RishiPredicts/venturo_site/site_v4/css/style.css"

SUBS = {
    "demand-prediction-intervals": {
        "title": "Prediction intervals for substation demand",
        "posts": [
            "forecasting-a-city-substation.html",
            "three-quantile-models.html",
            "mc-dropout-bands.html",
            "what-the-data-taught-me.html",
            "bands-go-wrong-on-one-side.html",
            "calibrating-the-95-percent-band.html",
        ],
    },
    "building-pv-forecasting": {
        "title": "Building-level solar PV forecasting",
        "posts": ["starting-with-building-pv.html", "solar-prediction-intervals.html"],
    },
    "gpi-dssm-history-length": {
        "title": "How much history does GPI-DSSM need?",
        "posts": ["how-much-history.html", "what-to-feed-the-model.html"],
    },
    "gpi-dssm-adv-weather": {
        "title": "GPI-DSSM-Adv Weather",
        "posts": ["cisp-weather-weighting.html", "correcting-last-week.html", "second-season-significance.html"],
    },
    "awe-rap": {
        "title": "AWE-RAP: analog retrieval forecaster",
        "posts": ["why-last-week-is-hard.html", "awe-rap-scorecard.html", "thirty-eight-rooftops.html"],
    },
}

NEW_H1 = {
    "what-to-feed-the-model.html": "What to feed the model",
    "second-season-significance.html": "A second season, eight seeds, a significance test",
}


def clean(s):
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip()


titles = {}
for slug, spec in SUBS.items():
    for base in spec["posts"]:
        p = os.path.join(R, base)
        if os.path.exists(p):
            h = re.search(r"<h1[^>]*>(.*?)</h1>", open(p).read(), re.S)
            titles[base] = clean(h.group(1)) if h else base
        else:
            titles[base] = NEW_H1[base]

problems = []
moved = 0
for slug, spec in SUBS.items():
    order = spec["posts"]
    sub = spec["title"]
    outdir = os.path.join(R, slug)
    if not os.path.isdir(outdir):
        os.makedirs(outdir)
    for i, base in enumerate(order):
        src = os.path.join(R, base)
        if not os.path.exists(src):
            print("skip (new post, not written yet): " + base)
            continue
        s = open(src).read()
        # 1) depth +1 for parent-relative links and root-relative-ish image paths
        s = s.replace('href="../', 'href="../../')
        s = s.replace('src="img/', 'src="../img/')
        # 2) nav: research hub link text + path
        s2 = re.sub(
            r'<a class="current" href="index\.html">\s*Research\s*</a>',
            '<a class="current" href="../index.html">Doctoral Research Notes &amp; Projects</a>',
            s,
        )
        if s2 == s:
            problems.append(base + ": research nav link not found")
        s = s2
        # 3) title suffix
        s = s.replace(" · Research notes · Venturo", " · Doctoral Research Notes &amp; Projects · Venturo")
        # 4) note-nav -> post-nav
        prev_base = order[i - 1] if i > 0 else None
        next_base = order[i + 1] if i + 1 < len(order) else None
        bits = []
        if prev_base:
            bits.append('<a class="post-nav__prev" href="' + prev_base + '">&lsaquo; ' + titles[prev_base] + "</a>")
        bits.append('<a class="post-nav__home" href="index.html">This sub-project</a>')
        if next_base:
            bits.append('<a class="post-nav__next" href="' + next_base + '">' + titles[next_base] + " &rsaquo;</a>")
        postnav = '<nav class="post-nav">' + "\n".join(bits) + "</nav>"
        s2 = re.sub(r'\n?[ \t]*<nav class="note-nav">.*?</nav>', "\n" + postnav, s, flags=re.S)
        if s2 == s:
            problems.append(base + ": note-nav block not found")
        s = s2
        # 5) breadcrumb right after article opens
        h1m = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
        bc = (
            '<nav class="breadcrumb"><a href="../../index.html">Home</a> &rsaquo; '
            '<a href="../index.html">Doctoral Research Notes &amp; Projects</a> &rsaquo; '
            '<a href="index.html">' + sub + "</a> &rsaquo; <span>" + clean(h1m.group(1)) + "</span></nav>"
        )
        s2 = s.replace('<article class="chapter">', '<article class="chapter">\n' + bc, 1)
        if s2 == s:
            problems.append(base + ": article.chapter not found")
        s = s2
        # 6) sanity: every local href/src still meaningful
        for m in re.finditer(r'(?:href|src)="([^"#]+)"', s):
            u = m.group(1)
            if u.startswith("http") or u.startswith("mailto:"):
                continue
            if not (u.startswith("../../") or u.startswith("../") or u.endswith(".html")):
                problems.append(base + ": odd local ref " + u)
        if "—" in s or "–" in s:
            problems.append(base + ": long dash present")
        open(os.path.join(outdir, base), "w").write(s)
        os.remove(src)
        moved += 1
        print("moved " + base + " -> " + slug + "/")

print("moved " + str(moved) + " posts")
if problems:
    print("PROBLEMS:")
    for p in problems:
        print("  " + p)
else:
    print("no problems")

APPEND = """
/* ---------- Doctoral Research Notes & Projects (v4) ---------- */

.subproject-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
  margin: 32px 0 8px;
}
@media (min-width: 48em) { .subproject-grid { grid-template-columns: repeat(2, 1fr); } }

a.subproject-card {
  display: block;
  border: 1px solid var(--rule);
  border-radius: 4px;
  background: #F6F6F6;
  padding: 20px 22px;
  color: var(--ink);
}
a.subproject-card:hover { text-decoration: none; border-color: var(--meta); }
.subproject-card h2 { margin: 0 0 6px; font-size: 19px; color: var(--ink); }
.subproject-card:hover h2 { color: var(--link); }
.subproject-card__summary { margin: 0; font-size: 15px; color: var(--meta); }
.subproject-card__meta { margin: 10px 0 0; font-size: 13px; color: var(--meta); }

.breadcrumb { font-size: 14px; color: var(--meta); margin: 0 0 18px; }
.breadcrumb a { color: var(--meta); }
.breadcrumb a:hover { color: var(--link); }

.post-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 20px;
  justify-content: space-between;
  border-top: 1px solid var(--rule);
  margin-top: 40px;
  padding-top: 16px;
  font-size: 15px;
}
.post-nav .post-nav__home { color: var(--meta); }

ol.timeline { list-style: none; margin: 28px 0; padding: 0 0 0 20px; border-left: 2px solid var(--rule); }
ol.timeline li { margin: 0 0 22px; padding-left: 8px; font-size: 16px; }
ol.timeline li:last-child { margin-bottom: 0; }
ol.timeline time {
  display: inline-block;
  font-weight: 700;
  font-size: 15px;
  color: var(--ink);
  font-variant-numeric: tabular-nums;
  margin-right: 6px;
}

.other-subprojects {
  border-top: 1px solid var(--rule);
  margin-top: 48px;
  padding-top: 20px;
}
.other-subprojects ul { list-style: none; margin: 12px 0 0; padding: 0; }
.other-subprojects li { margin: 0 0 8px; }

section.home-projects { border-top: 1px solid var(--rule); margin-top: 8px; padding: 32px 0 0; }
.home-projects h2 { font-size: 22px; margin: 0 0 8px; }
.home-projects ul { list-style: none; margin: 0; padding: 0; }
.home-projects li { padding: 12px 0; border-bottom: 1px solid var(--rule); }
.home-projects li a { font-weight: 700; color: var(--ink); }
.home-projects li a:hover { color: var(--link); text-decoration: none; }
.home-projects p { margin: 2px 0 0; font-size: 15px; color: var(--meta); }
"""

css = open(CSS).read()
if "Doctoral Research Notes & Projects (v4)" not in css:
    open(CSS, "w").write(css.rstrip("\n") + "\n" + APPEND)
    print("css appended")
else:
    print("css already appended")
