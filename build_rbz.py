#!/usr/bin/env python3
"""Build the RBZ Mercury staff app from the RPS portal.

  python3 build_rbz.py <rps-portal folder> <output folder>

Re-run after any RPS portal fix to carry it over. Backend details come from rbz.config.json.
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
HERE = Path(__file__).resolve().parent
BR = HERE / "brand" if (HERE / "brand").is_dir() else HERE
CFG = json.loads((HERE / "rbz.config.json").read_text())
OLD_REF = "rcnvbrpoheefipuaxlmx"

def sub(text, pairs, name):
    for a, b in pairs:
        if a not in text:
            print(f"  note: '{a[:50]}' not found in {name}")
        text = text.replace(a, b)
    return text

OUT.mkdir(parents=True, exist_ok=True)
for f in ["crm-extra.js", "collections.js", "sw.js"]:
    shutil.copy(SRC / f, OUT / f)
for d in ["supabase", "google-sheets"]:
    shutil.copytree(SRC / d, OUT / d, dirs_exist_ok=True)
shutil.copytree(BR / "fonts", OUT / "fonts", dirs_exist_ok=True)
for f in ["theme.css", "logo-rbz.svg", "rbz-edition.js"]:
    shutil.copy(BR / f, OUT / f)

# ---------- index.html ----------
h = (SRC / "index.html").read_text()
ref, key = CFG["supabase_ref"], CFG["supabase_publishable_key"]
h = h.replace(OLD_REF, ref)
h = re.sub(r'SUPA_KEY="[^"]*"', f'SUPA_KEY="{key}"', h, count=1)
h = sub(h, [
    ("<title>Employee Portal — Rock Papers Scissors</title>", "<title>RBZ Mercury Staff</title>"),
    ("placeholder=\"you@rockpapersscissors.in\"", f"placeholder=\"you@{CFG['email_domain']}\""),
    ("Every workday starts as a raw idea. Punch in, take on tasks from your crew, and close the day with a work report.",
     "Start your trip, visit your customers, collect on time. RBZ Mercury keeps the whole field team on one map."),
    ("<b>rock</b><em>·</em><span>papers</span><em>·</em><b>scissors</b>", "RBZ Mercury"),
    ("If that email belongs to an RPS employee", "If that email belongs to an RBZ Mercury employee"),
    ("Welcome to RPS.", "Welcome to RBZ Mercury."),
    ('company:"Rock Papers Scissors"', 'company:"RBZ Mercury EV Tech Pvt Ltd"'),
    ("/^RPS\\d{3,4}$/", "/^RBZ\\d{3,4}$/"),
    ("Employee ID must look like RPS012.", "Employee ID must look like RBZ012."),
    ("Confirm changes to your RPS employee profile", "Confirm changes to your RBZ Mercury employee profile"),
    ("on the RPS Employee Portal", "on the RBZ Mercury staff app"),
], "index.html")
h = h.replace('u.addr||"rockpapersscissors.in"', f'u.addr||"{CFG["website"]}"')
# headline on the sign-in screen
h = h.replace('<h1><b>raw</b> to<br><b class="red">reality.</b></h1>', '<h1>Every kilometre<br><b class="red">counts.</b></h1>')
h = h.replace('aria-label="Rock Papers Scissors: reload"', 'aria-label="RBZ Mercury: reload"')
# branding, edition and app icons
h = h.replace("</head>", '<link rel="stylesheet" href="theme.css">\n</head>', 1)
h = h.replace('<script src="crm-extra.js', '<script src="rbz-edition.js?v=1" defer></script>\n<script src="crm-extra.js', 1)
h = h.replace("#05060A", "#0E9F55")
(OUT / "index.html").write_text(h)

# ---------- small files ----------
(OUT / "CNAME").write_text(CFG["web_domain"] + "\n") if CFG.get("web_domain") else None
sw = (OUT / "sw.js").read_text()
sw = re.sub(r"rps-portal-v\d+|rps-v\d+", "rbz-staff-v1", sw)
(OUT / "sw.js").write_text(sw)
for f in ["crm-extra.js", "collections.js"]:
    t = (OUT / f).read_text().replace(OLD_REF, ref).replace("info@rockpapersscissors.in", CFG["notify_email"])
    (OUT / f).write_text(t)
(OUT / "manifest.webmanifest").write_text(json.dumps({
    "name": "RBZ Mercury Staff", "short_name": "RBZ Staff", "start_url": "./index.html?source=pwa",
    "display": "standalone", "background_color": "#F0F8F3", "theme_color": "#0E9F55",
    "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
              {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, indent=2))

# ---------- icons from the logo ----------
svg = BR / "logo-rbz.svg"
def png(size, path, pad=0):
    inner = size - 2 * pad
    subprocess.run(["rsvg-convert", "-w", str(inner), "-h", str(inner), str(svg), "-o", "/tmp/_rbz.png"], check=True)
    subprocess.run(["convert", "-size", f"{size}x{size}", "xc:" + ("#0E9F55" if pad else "none"), "/tmp/_rbz.png",
                    "-gravity", "center", "-composite", str(path)], check=True)
png(192, OUT / "icon-192.png"); png(512, OUT / "icon-512.png"); png(180, OUT / "apple-touch-icon.png")
png(512, OUT / "icon-maskable-512.png", pad=70)

# ---------- Android app ----------
A = OUT / "android-app"
shutil.copytree(SRC / "android-app", A, dirs_exist_ok=True, ignore=shutil.ignore_patterns("node_modules", "build", ".gradle"))
web = CFG["web_url"]
cap = json.loads((A / "capacitor.config.json").read_text())
cap.update({"appId": CFG["app_id"], "appName": "RBZ Mercury Staff"})
cap["server"] = {"url": web.rstrip("/") + "/index.html?source=app",
                 "allowNavigation": [re.sub(r"^https?://([^/]+).*", r"\1", web), "*.supabase.co"]}
cap["android"] = {"backgroundColor": "#F0F8F3"}
(A / "capacitor.config.json").write_text(json.dumps(cap, indent=2))
g = A / "android" / "app" / "build.gradle"
g.write_text(g.read_text().replace("in.rockpapersscissors.portal", CFG["app_id"]))
s = A / "android" / "app" / "src" / "main" / "res" / "values" / "strings.xml"
s.write_text(s.read_text().replace("Rock Papers Scissors", "RBZ Mercury Staff").replace("in.rockpapersscissors.portal", CFG["app_id"]))
# Java package folder for MainActivity
jroot = A / "android" / "app" / "src" / "main" / "java"
old = jroot / "in" / "rockpapersscissors" / "portal"
if old.exists():
    new = jroot.joinpath(*CFG["app_id"].split("."))
    new.mkdir(parents=True, exist_ok=True)
    for f in old.iterdir():
        f2 = new / f.name
        f2.write_text(f.read_text().replace("in.rockpapersscissors.portal", CFG["app_id"]))
    shutil.rmtree(jroot / "in" / "rockpapersscissors")
for p in (A / "android").rglob("*"):
    if p.is_file() and p.suffix in {".xml", ".gradle", ".json", ".java", ".kt", ".properties"}:
        t = p.read_text(errors="ignore")
        if "in.rockpapersscissors.portal" in t:
            p.write_text(t.replace("in.rockpapersscissors.portal", CFG["app_id"]))
# launcher icons in every density
res = A / "android" / "app" / "src" / "main" / "res"
for d in res.glob("mipmap-*"):
    for f in d.glob("ic_launcher*.png"):
        w = int(subprocess.run(["identify", "-format", "%w", str(f)], capture_output=True, text=True).stdout or 48)
        png(w, f, pad=int(w * 0.17) if "foreground" in f.name else 0)
for f in res.rglob("splash.png"):
    subprocess.run(["convert", str(f), "-fill", "#F0F8F3", "-colorize", "100", "/tmp/_bg.png"], check=True)
    wh = subprocess.run(["identify", "-format", "%w %h", "/tmp/_bg.png"], capture_output=True, text=True).stdout.split()
    m = int(min(map(int, wh)) * 0.35)
    subprocess.run(["rsvg-convert", "-w", str(m), "-h", str(m), str(svg), "-o", "/tmp/_l.png"], check=True)
    subprocess.run(["convert", "/tmp/_bg.png", "/tmp/_l.png", "-gravity", "center", "-composite", str(f)], check=True)

# ---------- CI ----------
wf = OUT / ".github" / "workflows"; wf.mkdir(parents=True, exist_ok=True)
y = (SRC / ".github" / "workflows" / "android-apk.yml").read_text()
y = y.replace("RockPapersScissors", "RBZMercuryStaff").replace("Rock Papers Scissors app", "RBZ Mercury Staff app").replace("rps.jks", "rbz.jks")
(wf / "android-apk.yml").write_text(y)
print("built", OUT)
