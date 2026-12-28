#!/usr/bin/env python3
"""Membuat profile.svg: kamar pixel art beranimasi dari data GitHub.
Jalankan: python3 generate.py          (pakai data GitHub, butuh GH_USER)
          python3 generate.py --demo   (pakai data contoh)"""
import json, os, random, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from xml.sax.saxutils import escape

W, H = 360, 210
WIB = timezone(timedelta(hours=7))

# ───────────── 1. DATA GITHUB ─────────────
def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "pixel-profile"})
    if os.getenv("GH_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GH_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def fetch(user):
    name = api(f"/users/{user}").get("name") or user
    repos, page = [], 1
    while True:
        batch = api(f"/users/{user}/repos?type=owner&sort=pushed&per_page=100&page={page}")
        repos += batch
        if len(batch) < 100: break
        page += 1
    repos = [r for r in repos if not r["fork"] and r["name"].lower() != user.lower()]
    langs, commits = {}, []
    for r in repos:
        for k, v in api(f"/repos/{r['full_name']}/languages").items():
            langs[k] = langs.get(k, 0) + v
    for r in repos[:8]:
        try:
            for c in api(f"/repos/{r['full_name']}/commits?author={user}&per_page=3"):
                commits.append((c["commit"]["author"]["date"], r["name"],
                                c["commit"]["message"].split("\n")[0]))
        except urllib.error.HTTPError as e:
            if e.code != 409: raise          # 409 = repo masih kosong
    commits.sort(reverse=True)
    return name, sorted(langs, key=langs.get, reverse=True), commits[:3]

def demo():
    now = datetime.now(timezone.utc).isoformat()
    return ("Adhyaksa Nabil F", ["JavaScript", "Python", "HTML", "CSS", "C++", "PHP"],
            [(now, "web-katering", "tambah halaman checkout"),
             (now, "iot-sensor", "baca suhu dari DHT22"),
             (now, "portfolio", "perbaiki mode gelap")])

# ───────────── 2. PIXEL ENGINE ─────────────
F = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
 "25755 65656 34443 65556 74647 74644 34553 55755 72227 11152 55655 44447 57755 65555 25552 65644 25573 65655 34216 72222 55557 55552 55775 55255 55222 71247 75557 26227 71747 71717 55711 74717 74757 71244 75757 75717".split()))
F.update({" ": "00000", ".": "00002", ",": "00024", ":": "02020", "-": "00700",
          "_": "00007", "/": "11244", "+": "02720", "#": "57575", "$": "36236",
          ">": "42124", "(": "24442", ")": "21112", "!": "22202", "?": "61202",
          "'": "22000", "=": "07070", ";": "02024"})

def rect(x, y, w, h, c, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"{extra}/>'

def text(x, y, s, c, k=1):
    d = []
    for i, ch in enumerate(s.upper()):
        for row, bits in enumerate(F.get(ch, F["?"])):
            for col in range(3):
                if int(bits) & (4 >> col):
                    d.append(f"M{x+(i*4+col)*k} {y+row*k}h{k}v{k}h-{k}z")
    return f'<path fill="{c}" d="{"".join(d)}"/>'

def ell(cx, cy, rx, ry):
    return {(x, y) for x in range(int(cx-rx)-1, int(cx+rx)+2)
            for y in range(int(cy-ry)-1, int(cy+ry)+2)
            if ((x-cx)/(rx+.3))**2 + ((y-cy)/(ry+.3))**2 <= 1}

def box(x, y, w, h):
    return {(i, j) for i in range(x, x+w) for j in range(y, y+h)}

class Sprite:
    def __init__(self): self.p = {}
    def fill(self, pts, c, line=None):
        if line:  # garis tepi otomatis per lapisan
            for x, y in pts:
                for n in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                    if n not in pts: self.p[n] = line
        for q in pts: self.p[q] = c
    def dots(self, c, *pts): self.fill(set(pts), c)
    def svg(self, x=0, y=0):
        paths = {}
        for (px, py), c in sorted(self.p.items(), key=lambda t: (t[0][1], t[0][0])):
            paths.setdefault(c, []).append(f"M{x+px} {y+py}h1v1h-1z")
        return "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in paths.items())

# ───────────── 3. SPRITE ─────────────
INK = "#17141f"

def cat():
    s, L, w = Sprite(), "#5d6172", "#f4f2f0"
    s.fill(ell(29, 15, 14, 8), w, L)                       # badan
    leg = ell(37, 19, 8, 4); s.fill(leg, w, L)             # kaki belakang
    s.fill(ell(38, 19, 2, 1.6), "#1d1b22")                 # bercak di kaki
    s.fill(ell(28, 24, 17, 2.2), w, L)                     # ekor
    head = ell(12, 14, 9, 7.5)
    for x0, d in ((3, 1), (21, -1)):                       # telinga
        ear = {(x0+d*i, y) for y in range(1, 11) for i in range(0, y//2+2)}
        s.fill(ear, "#1d1b22", L)
        s.fill({(x0+d*i, y) for y in range(4, 10) for i in range(1, y//2)}, "#e9a7ae")
    s.fill(head, w, L)
    s.fill({(x, y) for x, y in head if y <= 11 and (x <= 9 - (y > 9) or x >= 15 + (y > 9))}, "#1d1b22")
    s.dots("#8a5560", (6,14),(7,15),(8,15),(9,14), (15,14),(16,15),(17,15),(18,14))
    s.dots("#ee8f9d", (11,16),(12,16),(13,16),(12,17))
    s.dots("#a9808a", (11,19),(12,18),(13,19))
    s.dots("#c9c9d2", (2,17),(3,17),(4,18),(2,20),(3,19),(20,18),(21,17),(22,17),(21,19),(22,20))
    s.fill(ell(10, 23, 8, 2.4), w, L)                      # kaki depan
    s.dots("#c3bfc4", (4,23),(4,24),(7,23),(7,24))
    return s

def person(man, frame):
    """Tampak depan. man: tinggi 54px, wanita: 47px."""
    s = Sprite()
    top = 0 if man else 0
    if man:
        skin, coat, coat2, leg_top = "#c08458", "#596b32", "#455427", 38
    else:
        skin, coat, coat2, leg_top = "#e2ad86", "#202747", "#141a33", 33
    lift = (1, 0) if frame == 0 else (0, 1)
    for i, x in enumerate((7, 13)):                        # kaki
        length = (13 if man else 11) - lift[i]
        s.fill(box(x, leg_top, 4, length), "#2b2c36" if man else "#17161f", INK)
        s.fill(box(x-1+i, leg_top+length, 5, 2), "#0e0d12", INK)
    if not man:                                            # rok panjang
        s.fill({(x, y) for y in range(32, 42) for x in range(6-(y-32)//4, 18+(y-32)//4)}, "#17161f", INK)
    ty = 20 if man else 18
    s.fill(box(4, ty+1, 16, leg_top-ty-1) | box(6, ty, 12, 1), coat, INK)
    for x in (1, 19):                                      # lengan + tangan
        s.fill(box(x, ty+2, 4, 13 if man else 11), coat, INK)
        s.fill(box(x+1, ty+(15 if man else 13), 2, 3), skin, INK)
        s.dots("#e8c45a" if man else "#aab0c8", (x+1, ty+(13 if man else 11)), (x+2, ty+(13 if man else 11)))
    shirt = {(x, y) for y in range(ty, ty+13) for x in range(8, 16) if abs(x-11.5) <= 4-(y-ty)/3.6}
    s.fill(shirt, "#8d929d" if man else "#efe9dc", coat2)
    s.dots("#d8dbe2" if man else "#4a4552", *[(x, y) for x, y in shirt if x in (9, 14) or (not man and x == 11)])
    if man:
        s.fill(box(10, ty, 4, 4), "#17141c")
        s.fill(box(10, ty-4, 4, 4), skin)
        s.fill(box(5, ty+4, 4, 4), "#e9d93c", "#2f6b2f")   # badge
        s.dots("#c0392b", (6, ty+5), (7, ty+6))
        s.fill(ell(11.5, 11, 6, 7.5), skin, INK)
        s.dots(skin, (4,11),(4,12),(19,11),(19,12))
        hair = ell(11.5, 4, 7, 3.6)
        for hx, hy in ((5,6),(6,3),(9,1.5),(12,1),(15,2),(18,4),(18,7),(8,6),(12,5.5),(5,8)):
            hair |= ell(hx, hy, 1.6, 1.6)
        s.fill(hair, "#1b1618", "#0a0809")
        s.dots("#4a3d40", (7,3),(11,1),(14,4),(9,5),(17,5),(5,7))
        s.dots("#1b1618", (7,9),(8,9),(9,9),(14,9),(15,9),(16,9))
        s.dots(INK, (8,11),(9,11),(14,11),(15,11))
        s.dots("#9a6140", (12,13),(11,14),(12,14))
        s.dots("#a9524c", (10,16),(11,16),(12,16),(13,16))
    else:
        veil = ell(11.5, 10, 8, 9.5) | ell(11.5, 19, 7, 5) | box(9, 22, 5, 5)
        s.fill(veil, "#94807d", INK)
        s.dots("#6f5f61", *[q for q in veil if (q[0]*7+q[1]*13) % 11 == 0])
        s.fill(ell(11.5, 11.5, 5, 6), skin, "#d8c9bd")
        for x in (7, 13):                                  # kacamata
            s.dots("#8a6a3c", (x+1,9),(x+2,9),(x+1,13),(x+2,13),(x,10),(x,11),(x,12),(x+3,10),(x+3,11),(x+3,12))
        s.dots("#8a6a3c", (11,10),(12,10))
        s.dots(INK, (8,11),(9,11),(14,11),(15,11))
        s.dots("#c4524a", (10,15),(11,15),(12,15),(13,15))
        s.fill(box(5, ty+6, 4, 4), "#f0eee6", INK)         # badge
        s.dots("#7a4fa8", (6,ty+7),(7,ty+7),(6,ty+8),(7,ty+8))
    return s

def seated(man):
    """Tampak belakang, sedang memakai komputer."""
    s = Sprite()
    coat = "#596b32" if man else "#202747"
    skin = "#c08458" if man else "#e2ad86"
    y = 0 if man else 4
    s.fill(box(6, y+17, 16, 39-y-17) | box(8, y+16, 12, 1), coat, INK)
    for x in (2, 22):
        s.fill(box(x, y+19, 4, 12), coat, INK)
        s.fill(box(x+1, y+16, 2, 3), skin, INK)
    if man:
        s.fill(box(12, 12, 4, 5), skin)
        hair = ell(13.5, 8, 7, 6.5)
        for hx, hy in ((7,8),(8,4),(11,2),(15,2),(19,4),(20,8),(18,12),(9,12),(14,13)):
            hair |= ell(hx, hy, 1.8, 1.8)
        s.fill(hair, "#1b1618", "#0a0809")
        s.dots("#4a3d40", (10,5),(15,4),(18,8),(12,10),(8,9),(16,11))
    else:
        veil = ell(13.5, y+8, 7.5, 8) | ell(13.5, y+15, 6.5, 4)
        s.fill(veil, "#94807d", INK)
        s.dots("#6f5f61", *[q for q in veil if (q[0]*7+q[1]*13) % 11 == 0])
    return s

# ───────────── 4. ANIMASI ─────────────
def timeline(seed):
    rng = random.Random(seed)
    scenes = ["man_pc", "woman_pc", "meet", "man_pass", "woman_pass", "both_pc"]
    rng.shuffle(scenes)
    t, out = 0, []
    for sc in scenes:
        t += rng.randint(5, 8)                             # jeda: monitor mengetik
        d = {"man_pass": 8, "woman_pass": 8, "meet": 12, "both_pc": 18}.get(sc, 15)
        out.append((sc, t, d, rng.choice([-30, 370])))
        t += d
    return out, t + 3

def show(iv, T, inner):
    pts = [(0, 0)]
    for a, b in sorted(iv):
        pts += [(a, 1), (b, 0)]
    vals = ";".join(str(v) for _, v in pts)
    keys = ";".join(f"{t/T:.5f}" for t, _ in pts)
    return (f'<g opacity="0">{inner}<animate attributeName="opacity" calcMode="discrete" '
            f'values="{vals}" keyTimes="{keys}" dur="{T}s" repeatCount="indefinite"/></g>')

def move(keys, T, inner):
    keys = sorted(keys, key=lambda k: k[0])
    pts = [(0, keys[0][1], keys[0][2])] + keys + [(T, keys[-1][1], keys[-1][2])]
    return (f'<g>{inner}<animateTransform attributeName="transform" type="translate" '
            f'values="{";".join(f"{x} {y}" for _, x, y in pts)}" '
            f'keyTimes="{";".join(f"{t/T:.5f}" for t, _, _ in pts)}" dur="{T}s" repeatCount="indefinite"/></g>')

def cycle(values, dur, attr="opacity", inner="", begin=0, mode="discrete"):
    return (f'<g opacity="0">{inner}<animate attributeName="{attr}" calcMode="{mode}" values="{values}" '
            f'dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></g>')

def walker(man, iv, keys, T):
    y = 120 if man else 130
    legs = (cycle("1;0", .5, inner=person(man, 0).svg()).replace('opacity="0">', 'opacity="1">', 1)
            + cycle("0;1", .5, inner=person(man, 1).svg()))
    return move([(t, x, y) for t, x in keys], T, show(iv, T, f'<g transform="scale(1.3333)">{legs}</g>'))

HEART = ["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"]
def hearts(cx, cy):
    out = ""
    for i, dx in enumerate((-8, 0, 8, -3)):
        h = "".join(rect(cx+dx+x, cy+y, 1, 1, "#ff5d7a") for y, r in enumerate(HEART)
                    for x, b in enumerate(r) if b == "1")
        out += (f'<g opacity="0">{h}<animateTransform attributeName="transform" type="translate" '
                f'values="0 8;{dx//2} -24" dur="2.4s" begin="{i*.6}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;1;1;0" dur="2.4s" begin="{i*.6}s" repeatCount="indefinite"/></g>')
    return out

def screen_apps(kind):
    """Layar 104x64 di (130,40) saat komputer dipakai (desain generik)."""
    X, Y = 130, 40
    o = rect(X, Y, 104, 64, "#101018")
    bar = lambda x, y, w, d: (f'<rect x="{x}" y="{y}" width="0" height="2" fill="#ff4d5a">'
                              f'<animate attributeName="width" values="0;{w}" dur="{d}s" repeatCount="indefinite"/></rect>')
    if kind == "video":
        o += text(X+3, Y+2, "video", "#fff") + rect(X+3, Y+9, 68, 42, "#77c3ee")
        o += rect(X+56, Y+13, 6, 6, "#ffe066")
        o += f'<path d="M{X+3} {Y+51}l20-20 14 14 12-10 22 16z" fill="#3f8f5a"/>'
        o += f'<path d="M{X+30} {Y+22}v14l12-7z" fill="#fff" opacity=".9"/>'
        o += rect(X+3, Y+54, 68, 2, "#44445a") + bar(X+3, Y+54, 68, 7)
        for i, c in enumerate(("#d9823b", "#8a63c7", "#3ba7a0")):
            o += rect(X+75, Y+9+i*15, 25, 10, c) + rect(X+75, Y+20+i*15, 18, 1, "#888")
    elif kind == "short":
        for i, c in enumerate(("#d9527a", "#4b7bd9", "#e0a23b")):
            v = ";".join("1" if j == i else "0" for j in range(3))
            inner = rect(X+32, Y+2, 40, 60, c) + rect(X+46, Y+22, 12, 12, "#ffd9b0") + rect(X+42, Y+34, 20, 20, "#2a2140")
            o += cycle(v, 4.5, inner=inner)
        for j in range(3): o += rect(X+66, Y+30+j*9, 4, 4, "#ff5d7a" if j == 0 else "#fff")
        o += rect(X+35, Y+55, 24, 2, "#fff") + rect(X+35, Y+59, 16, 1, "#fff")
    elif kind == "game":
        o += text(X+3, Y+3, "score 1337", "#7CFC9A") + rect(X, Y+52, 104, 12, "#4a7a3a")
        o += (f'<g>{rect(X+18, Y+42, 8, 10, "#ffcf4a")}<animateTransform attributeName="transform" type="translate" '
              f'values="0 0;0 -20;0 0;0 0" dur="1.6s" repeatCount="indefinite"/></g>')
        o += (f'<rect x="{X+96}" y="{Y+44}" width="6" height="8" fill="#e0574f"><animate attributeName="x" '
              f'values="{X+98};{X}" dur="1.6s" repeatCount="indefinite"/></rect>')
    else:
        o += text(X+3, Y+3, "lagi putar musik", "#fff")
        for i in range(16):
            o += (f'<rect x="{X+5+i*6}" width="4" y="{Y+40}" height="12" fill="#5ad1c5">'
                  f'<animate attributeName="height" values="6;{14+(i*7)%22};9;{8+(i*11)%24};6" dur="{1+(i%4)*.2}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="y" values="{Y+52};{Y+44-(i*7)%22};{Y+49};{Y+50-(i*11)%24};{Y+52}" dur="{1+(i%4)*.2}s" repeatCount="indefinite"/></rect>')
        o += bar(X+5, Y+58, 94, 9)
    return o

def code_screen(commits):
    X, Y = 130, 40
    lines = [("$ git log --oneline", "#8fb8ff")]
    for date, repo, msg in commits:
        d = datetime.fromisoformat(date.replace("Z", "+00:00")).astimezone(WIB)
        lines += [(f"{d:%d/%m} {repo}"[:25], "#f0c266"), (f"> {msg}"[:25], "#7CFC9A")]
    if not commits: lines.append(("belum ada commit publik", "#7CFC9A"))
    o, T = rect(X, Y, 104, 64, "#0c1a33"), 16
    for i, (s, c) in enumerate(lines):
        y, a, w = Y+3+i*8, .3+i*1.3, len(s)*4
        b = a + 1.1
        o += (f'<clipPath id="l{i}"><rect x="{X+2}" y="{y}" width="0" height="6"><animate attributeName="width" '
              f'values="0;0;{w};{w}" keyTimes="0;{a/T:.4f};{b/T:.4f};1" dur="{T}s" repeatCount="indefinite"/></rect></clipPath>'
              f'<g clip-path="url(#l{i})">{text(X+2, y, s, c)}</g>')
    return o + cycle("1;0", .8, inner=rect(X+2, Y+59, 3, 4, "#fff"))

# ───────────── 5. RUANGAN ─────────────
COLORS = {"JavaScript": ("JS", "#d9b92b"), "TypeScript": ("TS", "#3178c6"), "Python": ("PY", "#3d6fa5"),
          "HTML": ("HTML", "#d9542b"), "CSS": ("CSS", "#6b4ba8"), "C++": ("C++", "#d0487a"), "C": ("C", "#666f7a"),
          "C#": ("C#", "#2f8a3a"), "Java": ("JAVA", "#a8661f"), "PHP": ("PHP", "#636db0"), "Go": ("GO", "#1f9fb8"),
          "Kotlin": ("KT", "#8c52e0"), "Dart": ("DART", "#11877f"), "Shell": ("SH", "#4f9a3c"),
          "Jupyter Notebook": ("IPYN", "#c2621f"), "Ruby": ("RUBY", "#8c2a35"), "Rust": ("RS", "#9a7560"),
          "Swift": ("SWFT", "#d9573b"), "Vue": ("VUE", "#2f9468"), "SCSS": ("SCSS", "#b5527f")}

def shelf(langs):
    o = rect(264, 36, 88, 112, "#4a2f22") + rect(267, 39, 82, 106, "#2b1c17")
    shown = langs if len(langs) <= 30 else langs[:29]
    for i, lang in enumerate(shown):
        label, color = COLORS.get(lang, (lang[:4], f"hsl({sum(map(ord, lang))*37 % 360},45%,42%)"))
        row, col = divmod(i, 10)
        h = 31 - (i*5) % 4
        x, y = 268+col*8, 39+row*36 + 33-h
        o += f"<g><title>{escape(lang)}</title>" + rect(x, y, 7, h, color) + rect(x, y, 7, 1, "#ffffff55")
        for j, ch in enumerate(label[:4]):
            o += text(x+2, y+3+j*6, ch, "#fff")
        o += "</g>"
    if len(langs) > 30: o += text(340, 127, f"+{len(langs)-29}", "#fff")
    for r in range(3): o += rect(264, 72+r*36, 88, 3, "#6b4532")
    return o + text(286, 151, "bahasaku", "#c9b8a8")

def room(name, now):
    o = rect(0, 0, W, H, "#232844")
    o += "".join(rect(x, 0, 8, 160, "#272d4b") for x in range(0, W, 24))
    o += rect(0, 160, W, 50, "#4a332c")
    for i, y in enumerate(range(160, H, 10)):
        o += rect(0, y, W, 1, "#2f201c") + "".join(rect(x, y, 1, 10, "#35241f") for x in range((i*29) % 60, W, 60))
    day = 6 <= now.hour < 18                               # jendela ikut waktu WIB
    o += rect(14, 34, 72, 56, "#6b4532") + rect(18, 38, 64, 48, "#8fd0f5" if day else "#0d1030")
    o += rect(62, 45, 9, 9, "#ffd84d" if day else "#e8e6d0")
    if day:
        cloud = rect(20, 58, 16, 4, "#fff") + rect(24, 55, 8, 3, "#fff")
        o += (f'<g>{cloud}<animateTransform attributeName="transform" type="translate" values="0 0;30 0;0 0" '
              'dur="24s" repeatCount="indefinite"/></g>')
    else:
        for i, (x, y) in enumerate(((24,44),(36,66),(46,48),(74,70),(30,78),(58,76))):
            o += cycle("1;.2;1", 2+i*.4, inner=rect(x, y, 1, 1, "#fff"), mode="linear")
    o += rect(49, 38, 2, 48, "#6b4532") + rect(18, 61, 64, 2, "#6b4532") + rect(11, 90, 78, 4, "#7d533c")
    words = name.upper().split()                           # papan nama
    while len(" ".join(words)) > 22 and len(words) > 1:
        words = words[:-2] + [words[-2], words[-1][0]] if len(words[-1]) > 1 else words[:-1]
    label = " ".join(words)[:22]
    w = len(label)*8 + 10
    o += rect(180-w//2-2, 6, w+4, 22, INK) + rect(180-w//2, 8, w, 18, "#f3e7cf") + text(180-w//2+6, 12, label, INK, 2)
    o += f'<circle cx="332" cy="18" r="11" fill="#f3e7cf" stroke="{INK}" stroke-width="2"/>'
    for ln, d in ((8, 6), (5, 72)):
        o += (f'<path d="M332 18v-{ln}" stroke="{INK}" stroke-width="1.5"><animateTransform attributeName="transform" '
              f'type="rotate" values="0 332 18;360 332 18" dur="{d}s" repeatCount="indefinite"/></path>')
    pot = rect(32, 144, 24, 18, "#a85a38") + rect(30, 141, 28, 4, "#c06c45") + rect(43, 112, 3, 29, "#2f7d3c")
    for x, y, lw in ((32,116,11),(46,110,12),(30,128,13),(46,123,14),(37,106,9)):
        pot += rect(x, y, lw, 4, "#3fa34f")
    return o + pot

def build(name, langs, commits, seed):
    now = datetime.now(WIB)
    scenes, T = timeline(seed)
    o = room(name, now) + shelf(langs)
    # meja, monitor, lampu, kopi
    o += rect(124, 34, 116, 76, INK) + rect(127, 37, 110, 70, "#3c4152") + code_screen(commits)
    rng = random.Random(seed + "app")
    uses, iv = [], {"man_w": [], "wom_w": [], "man_s": [], "wom_s": [], "h_meet": [], "h_pc": []}
    keys = {"man_w": [], "wom_w": []}
    for sc, t, d, side in scenes:
        other = 370 if side < 0 else -30
        def walk(who, pts):
            keys[who] += [(t+a, x) for a, x in pts]
            iv[who].append((t+pts[0][0], t+pts[-1][0]))
        if sc in ("man_pc", "woman_pc"):
            p = "man" if sc == "man_pc" else "wom"
            walk(p+"_w", [(0, side), (4, 165)])
            iv[p+"_s"].append((t+4, t+d-4)); uses.append((t+4, t+d-4))
            walk(p+"_w", [(d-4, 165), (d, other)])
        elif sc == "both_pc":
            walk("wom_w", [(0, side), (4, 165)])
            iv["wom_s"].append((t+4, t+14)); uses.append((t+4, t+14))
            walk("wom_w", [(14, 165), (18, other)])
            walk("man_w", [(3, -30), (7, 124), (14, 124), (18, other)])
            iv["h_pc"].append((t+7, t+14))
        elif sc == "meet":
            walk("man_w", [(0, -30), (4, 144), (9, 144), (12, -30)])
            walk("wom_w", [(0, 370), (4, 182), (9, 182), (12, 370)])
            iv["h_meet"].append((t+4, t+9))
        else:
            walk("man_w" if sc == "man_pass" else "wom_w", [(0, side), (d, other)])
    for u in uses:
        kind = rng.choice(["video", "short", "game", "music"])
        o += show([u], T, screen_apps(kind))
    o += rect(170, 110, 24, 8, "#2b2e3a") + rect(160, 118, 44, 4, "#2b2e3a")
    o += rect(108, 122, 144, 6, "#8a5a3c") + rect(108, 128, 144, 3, "#5e3b29")
    o += rect(114, 131, 6, 37, "#5e3b29") + rect(240, 131, 6, 37, "#5e3b29")
    o += rect(160, 119, 44, 3, "#c9ccd8")                  # keyboard
    o += f'<path d="M108 100h16l8 22h-30z" fill="#ffe58a" opacity=".16"/>'
    o += rect(115, 100, 3, 22, "#777c8c") + rect(108, 94, 18, 7, "#f2c94c")
    o += rect(240, 112, 10, 10, "#f4efe6") + rect(250, 114, 3, 6, "#f4efe6") + rect(241, 112, 8, 2, "#5a3420")
    for i in range(3):
        o += (f'<path d="M{242+i*3} 108q-3-4 0-7t0-8" stroke="#dfe3ee" stroke-width="1.5" fill="none" opacity="0">'
              f'<animate attributeName="opacity" values="0;.8;0" dur="2.4s" begin="{i*.8}s" repeatCount="indefinite"/>'
              f'<animateTransform attributeName="transform" type="translate" values="0 3;{i-1} -8" dur="2.4s" begin="{i*.8}s" repeatCount="indefinite"/></path>')
    # orang duduk, lalu kursi, lalu orang berjalan
    o += show(iv["man_s"], T, f'<g transform="translate(163 104) scale(1.3333)">{seated(True).svg()}</g>') + show(iv["wom_s"], T, f'<g transform="translate(163 104) scale(1.3333)">{seated(False).svg()}</g>')
    o += rect(167, 143, 30, 15, INK) + rect(169, 145, 26, 11, "#4a5068") + rect(165, 156, 34, 4, "#2f3343")
    o += rect(180, 160, 4, 14, "#2f3343") + rect(169, 174, 26, 3, "#2f3343")
    o += rect(169, 177, 4, 3, INK) + rect(191, 177, 4, 3, INK)
    o += walker(True, iv["man_w"], keys["man_w"], T) + walker(False, iv["wom_w"], keys["wom_w"], T)
    o += show(iv["h_meet"], T, hearts(175, 120)) + show(iv["h_pc"], T, hearts(160, 112))
    # kucing tidur (selalu paling depan) + zzz
    o += f'<ellipse cx="53" cy="203" rx="30" ry="4" fill="#00000055"/>' + cat().svg(28, 177)
    for i in range(5):
        o += (f'<g opacity="0">{text(38+i*2, 170, "z", "#e8ecff", 1 + (i > 2))}<animateTransform attributeName="transform" type="translate" '
              f'values="0 4;14 -24" dur="4s" begin="{i*.8}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="0;1;0" dur="4s" begin="{i*.8}s" repeatCount="indefinite"/></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="1080" height="630" '
            f'shape-rendering="crispEdges" role="img"><title>Ruang kerja pixel {escape(name)}</title>{o}</svg>')

if __name__ == "__main__":
    if "--demo" in sys.argv:
        data = demo()
    else:
        data = fetch(os.environ["GH_USER"])     # kalau API gagal, SVG lama tetap dipakai
    seed = datetime.now(WIB).strftime("%Y-%m-%d")           # urutan adegan berganti tiap hari
    with open("profile.svg", "w", encoding="utf-8") as f:
        f.write(build(*data, seed))
    print("profile.svg dibuat;", len(data[1]), "bahasa,", len(data[2]), "commit")
