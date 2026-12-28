#!/usr/bin/env python3
# VERSI 6: kucing keliling lantai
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
    repos = [r for r in repos if not r["fork"]]   # termasuk repo profil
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

N4 = ("1001", "1101", "1011", "1001", "1001")       # N butuh 4 kolom agar tidak mirip "n"

def glyph(ch):
    return N4 if ch == "N" else [format(int(b), "03b") for b in F.get(ch, F["?"])]

def tw(s):
    return sum(len(glyph(c)[0]) + 1 for c in s.upper())

def fit(s, width=100):
    while tw(s) > width: s = s[:-1]
    return s

def text(x, y, s, c, k=1):
    d, cx = [], 0
    for ch in s.upper():
        rows = glyph(ch)
        for row, bits in enumerate(rows):
            for col, bit in enumerate(bits):
                if bit == "1":
                    d.append(f"M{x+(cx+col)*k} {y+row*k}h{k}v{k}h-{k}z")
        cx += len(rows[0]) + 1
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
    tail = set()
    for x, y in ((38,22),(40,22),(42,21),(43,19),(44,17),(44,15),(43,13),(41,12)):
        tail |= ell(x, y, 1.5, 1.5)
    s.fill(tail, w, L)                                     # ekor melengkung ke atas
    s.fill(ell(28, 16, 12, 8.5), w, L)                     # badan
    s.fill(ell(34, 19, 7, 5), w, L)                        # kaki belakang
    s.fill(ell(36, 19, 2, 1.6), "#1d1b22")                 # bercak di kaki
    head = ell(12, 15, 9, 7.5)
    for x0, d in ((3, 1), (21, -1)):                       # telinga
        s.fill({(x0+d*i, y) for y in range(2, 12) for i in range(0, (y-1)//2+2)}, "#1d1b22", L)
        s.fill({(x0+d*i, y) for y in range(5, 11) for i in range(1, (y-1)//2)}, "#e9a7ae")
    s.fill(head, w, L)
    s.fill({(x, y) for x, y in head if y <= 12 and (x <= 9 - (y > 10) or x >= 15 + (y > 10))}, "#1d1b22")
    s.dots("#8a5560", (6,15),(7,16),(8,16),(9,15), (15,15),(16,16),(17,16),(18,15))
    s.dots("#ee8f9d", (11,17),(12,17),(13,17),(12,18))
    s.dots("#a9808a", (11,20),(12,19),(13,20))
    s.dots("#c9c9d2", (2,18),(3,18),(4,19),(2,21),(3,20),(20,19),(21,18),(22,18),(21,20),(22,21))
    for x in (8, 17):                                      # dua kaki depan kecil
        s.fill(ell(x, 23, 2.4, 1.4), w, L)
    return s

def person(man, frame):
    """Tampak depan. man: tinggi 54px, wanita: 47px."""
    s = Sprite()
    top = 0 if man else 0
    if man:
        skin, coat, coat2, leg_top = "#dea67b", "#596b32", "#455427", 38
    else:
        skin, coat, coat2, leg_top = "#f2caa8", "#202747", "#141a33", 33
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
        s.dots("#bd845f", (12,13),(11,14),(12,14))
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
    skin = "#dea67b" if man else "#f2caa8"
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
def timeline(seed, jumlah=45):
    """45 adegan acak (sekitar 15 menit), tidak ada urutan tetap."""
    rng = random.Random(seed)
    jenis = ["man_pc", "woman_pc", "meet", "man_pass", "woman_pass", "both_pc"]
    t, out, last = 0, [], None
    for _ in range(jumlah):
        sc = rng.choice([j for j in jenis if j != last]); last = sc
        t += rng.randint(2, 9) if out else rng.randint(1, 4)
        d = {"man_pass": 8, "woman_pass": 8, "meet": 12, "both_pc": 20}.get(sc) or rng.randint(15, 21)
        out.append((sc, t, d, rng.choice([-30, 370])))
        t += d
    return out, t + 3

def show(iv, T, inner):
    pts = [(0, 0)]
    for a, b in sorted(iv):
        pts += [(a, 1), (b, 0)]
    vals = ";".join(str(v) for _, v in pts)
    keys = ";".join(f"{t/T:.6f}" for t, _ in pts)
    return (f'<g opacity="0">{inner}<animate attributeName="opacity" calcMode="discrete" '
            f'values="{vals}" keyTimes="{keys}" dur="{T}s" repeatCount="indefinite"/></g>')

def move(keys, T, inner):
    keys = sorted(keys, key=lambda k: k[0])
    pts = [(0, keys[0][1], keys[0][2])] + keys + [(T, keys[-1][1], keys[-1][2])]
    pts = [(min(t, T), x, y) for t, x, y in pts]             # tidak boleh melewati akhir linimasa
    return (f'<g transform="translate({pts[0][1]} {pts[0][2]})">{inner}<animateTransform attributeName="transform" type="translate" '
            f'values="{";".join(f"{x} {y}" for _, x, y in pts)}" '
            f'keyTimes="{";".join(f"{t/T:.6f}" for t, _, _ in pts)}" dur="{T}s" repeatCount="indefinite"/></g>')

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
    else:
        o += text(X+3, Y+3, "lagi putar musik", "#fff")
        for i in range(16):
            o += (f'<rect x="{X+5+i*6}" width="4" y="{Y+40}" height="12" fill="#5ad1c5">'
                  f'<animate attributeName="height" values="6;{14+(i*7)%22};9;{8+(i*11)%24};6" dur="{1+(i%4)*.2}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="y" values="{Y+52};{Y+44-(i*7)%22};{Y+49};{Y+50-(i*11)%24};{Y+52}" dur="{1+(i%4)*.2}s" repeatCount="indefinite"/></rect>')
        o += bar(X+5, Y+58, 94, 9)
    return o

def game(iv, T):
    """Layar game. Pelari selalu melompati balok, kecuali di akhir sesi."""
    X, Y, P = 130, 40, 1.6
    obs, ply, over = [], [], []
    for a, b in iv:
        n = max(1, int((b - a - 2.8) // P))
        for i in range(n):
            t0 = round(a + i*P, 3)
            obs += [(t0, 98, 0), (round(a+(i+1)*P, 3), 0, 0)]             # balok melaju kanan ke kiri
            for f in (0, .55, .6, .66, .72, .775, .83, .89, .95, 1):
                h = 22*(1 - ((f-.775)/.225)**2) if f > .55 else 0
                ply.append((round(t0+f*P, 3), 0, round(-h, 1)))
        t0 = round(a + n*P, 3)
        hit = t0 + .735*P                                  # putaran terakhir: tidak lompat
        obs += [(t0, 98, 0), (hit, 26, 0), (b, 26, 0)]
        ply += [(t0, 0, 0), (hit, 0, 0), (hit+.25, -7, -12), (hit+.55, -13, 0), (b, -13, 0)]
        over.append((hit, b))
    runner = (rect(X+19, Y+42, 6, 6, "#ffcf4a") + rect(X+18, Y+45, 8, 4, "#ffcf4a") + rect(X+22, Y+43, 2, 2, INK)
              + rect(X+19, Y+49, 2, 3, "#e09a2a") + rect(X+23, Y+49, 2, 3, "#e09a2a"))
    o = rect(X, Y, 104, 64, "#101830") + text(X+3, Y+3, "ayo lompat!", "#7CFC9A") + rect(X, Y+52, 104, 12, "#4a7a3a")
    o += move(ply, T, f'<g id="runner">{runner}</g>') + move(obs, T, rect(X, Y+44, 6, 8, "#e0574f", ' id="block"'))
    return o + show(over, T, rect(X+31, Y+15, 42, 11, "#e0574f") + text(X+34, Y+18, "game over", "#fff"))

def code_screen(commits):
    X, Y = 130, 40
    lines = [("$ git log --oneline", "#8fb8ff")]
    for date, repo, msg in commits:
        d = datetime.fromisoformat(date.replace("Z", "+00:00")).astimezone(WIB)
        lines += [(fit(f"{d:%d/%m} {repo}"), "#f0c266"), (fit(f"> {msg}"), "#7CFC9A")]
    if not commits: lines.append(("belum ada commit publik", "#7CFC9A"))
    o, T = rect(X, Y, 104, 64, "#0c1a33"), 16
    for i, (s, c) in enumerate(lines):
        y, a, w = Y+3+i*8, .3+i*1.3, tw(s)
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
    if not langs:
        o += text(282, 54, "masih kosong", "#8d7a6c")
    return o

HARI = 48                                                  # detik untuk satu siang + malam
def siklus(attr, values, times="0;.35;.45;.55;.85;.95;1"):
    return (f'<animate attributeName="{attr}" values="{values}" keyTimes="{times}" '
            f'dur="{HARI}s" repeatCount="indefinite"/>')

def benda(isi, posisi, times):
    return (f'<g>{isi}<animateTransform attributeName="transform" type="translate" values="{posisi}" '
            f'keyTimes="{times}" dur="{HARI}s" repeatCount="indefinite"/></g>')

def room(name):
    o = rect(0, 0, W, H, "#343b60")
    o += "".join(rect(x, 0, 8, 160, "#3a4269") for x in range(0, W, 24))
    o += rect(0, 160, W, 50, "#6a4a3c")
    for i, y in enumerate(range(160, H, 10)):
        o += rect(0, y, W, 1, "#4c332b") + "".join(rect(x, y, 1, 10, "#543a30") for x in range((i*29) % 60, W, 60))
    sky = siklus("fill", "#8fd0f5;#8fd0f5;#f59a6a;#0d1030;#0d1030;#e9a6a0;#8fd0f5")
    o += rect(14, 34, 72, 56, "#6b4532") + f'<rect x="18" y="38" width="64" height="48" fill="#8fd0f5">{sky}</rect>'
    stars = "".join(rect(x, y, 1, 1, "#fff") for x, y in ((24,44),(36,66),(46,48),(74,70),(30,78),(58,76),(68,42)))
    o += f'<g opacity="0">{stars}{siklus("opacity", "0;0;0;1;1;0;0")}</g><clipPath id="win">{rect(18, 38, 64, 48, "#000")}</clipPath>'
    o += '<g clip-path="url(#win)">'
    o += benda(rect(-5, -5, 10, 10, "#ffd84d") + rect(-7, -3, 14, 6, "#ffd84d"),
               "30 58;62 46;70 80;74 100;20 100;22 78;30 58", "0;.35;.45;.52;.9;.95;1")
    moon = rect(-5, -5, 10, 10, "#ecead8") + rect(-2, -2, 3, 3, "#c9c7b8") + rect(2, 2, 2, 2, "#c9c7b8")
    o += benda(moon, "26 100;26 100;30 60;66 46;76 100;26 100", "0;.45;.56;.84;.93;1")
    cloud = rect(20, 58, 16, 4, "#fff") + rect(24, 55, 8, 3, "#fff")
    o += (f'<g>{siklus("opacity", "1;1;.6;0;0;.6;1")}<g>{cloud}<animateTransform attributeName="transform" '
          'type="translate" values="0 0;40 0;0 0" dur="24s" repeatCount="indefinite"/></g></g></g>')
    o += rect(49, 38, 2, 48, "#6b4532") + rect(18, 61, 64, 2, "#6b4532") + rect(11, 90, 78, 4, "#7d533c")
    words = name.upper().split()                           # papan nama
    while len(" ".join(words)) > 22 and len(words) > 1:
        words = words[:-2] + [words[-2], words[-1][0]] if len(words[-1]) > 1 else words[:-1]
    label = " ".join(words)[:22]
    w = tw(label)*2 + 8
    o += rect(180-w//2-2, 6, w+4, 22, INK) + rect(180-w//2, 8, w, 18, "#f3e7cf") + text(180-w//2+6, 12, label, INK, 2)
    o += f'<circle cx="332" cy="18" r="11" fill="#f3e7cf" stroke="{INK}" stroke-width="2"/>'
    for ln, d in ((8, 6), (5, 72)):
        o += (f'<path d="M332 18v-{ln}" stroke="{INK}" stroke-width="1.5"><animateTransform attributeName="transform" '
              f'type="rotate" values="0 332 18;360 332 18" dur="{d}s" repeatCount="indefinite"/></path>')
    pot = rect(32, 144, 24, 18, "#a85a38") + rect(30, 141, 28, 4, "#c06c45") + rect(43, 112, 3, 29, "#2f7d3c")
    for x, y, lw in ((32,116,11),(46,110,12),(30,128,13),(46,123,14),(37,106,9)):
        pot += rect(x, y, lw, 4, "#3fa34f")
    o += (f'<path d="M108 100h18l14 22h-46z" fill="#ffe58a" opacity=".04">'
          f'{siklus("opacity", ".04;.04;.25;.65;.65;.25;.04")}</path>')
    return o + f'<g transform="translate(94 162) scale(.65) translate(-44 -162)">{pot}</g>'

# ───────────── 6. HAMSTER & KUCING ─────────────
class Hewan:
    """Mencatat posisi dan pose hewan di sepanjang linimasa."""
    def __init__(self, x, y):
        self.t, self.x, self.y, self.arah = 0, x, y, 1
        self.keys, self.pose = [], {}
    def _catat(self, mode, d, x2, y2):
        a, b = round(self.t, 3), round(self.t + d, 3)
        self.pose.setdefault((mode, self.arah), []).append((a, b))
        self.keys += [(a, self.x, self.y), (b, x2, y2)]
        self.t, self.x, self.y = b, x2, y2
    def diam(self, d, mode="diam"):
        self._catat(mode, d, self.x, self.y)
    def jalan(self, x2, speed, y2=None):
        self.arah = 1 if x2 >= self.x else -1
        self._catat("jalan", max(abs(x2-self.x)/speed, .1), x2, self.y if y2 is None else y2)

def bergantian(a, b, dur):
    return "".join(f'<g>{g}<animate attributeName="opacity" calcMode="discrete" values="{v}" dur="{dur}s" '
                   f'repeatCount="indefinite"/></g>' for g, v in ((a, "1;0"), (b, "0;1")))

def tampilkan(h, T, sprite, lebar, dur):
    o = ""
    for (mode, arah), spans in h.pose.items():
        if mode == "tidur": continue
        g = sprite(0) if mode == "diam" else bergantian(sprite(0), sprite(1), dur)
        if arah < 0: g = f'<g transform="translate({lebar} 0) scale(-1 1)">{g}</g>'
        o += show(spans, T, g)
    return move(h.keys, T, o)

def hamster_sprite(frame):
    s, L, c = Sprite(), "#a87f52", "#f3d9a4"
    s.fill(ell(6, 6, 5.5, 3.6), c, L)
    s.fill(ell(10.5, 1.8, 1.3, 1.3), c, L); s.dots("#eba0a0", (10,2),(11,2))
    s.fill(ell(11, 5, 3.5, 3.2), c, L)
    s.fill(ell(8, 8, 4, 1), "#fdf1d6")
    s.dots(INK, (12,4),(12,5)); s.dots("#e8848c", (15,6))
    s.dots("#c99a78", *((3,10),(4,10),(11,10),(12,10)) if frame == 0 else ((5,10),(6,10),(9,10),(10,10)))
    return s.svg()

def kandang(seed, T):
    """Meja kecil, kandang bening, roda biru muda, dan hamster."""
    rng = random.Random(f"{seed}-hamster")
    h, CX, CY, putar, sudut = Hewan(24, 119), 64, 118, [(0, 0)], 0
    h.diam(2)
    aksi = "roda"                                          # roda muncul cepat di awal
    while h.t < T - 45:
        if aksi == "roda":
            h.jalan(CX-8, 14, 116)
            d = rng.randint(6, 10)
            putar += [(h.t, sudut), (round(h.t+d, 3), sudut + d*300)]
            sudut += d*300
            h.diam(d, "lari")
            h.arah = -1; h._catat("jalan", 2, rng.randint(18, 34), 119)
        elif aksi == "mondar":
            for x in (17, 37, rng.randint(20, 34)):
                h.jalan(x, 9); h.diam(.6)
        h.diam(rng.randint(8, 16))                         # lebih sering diam
        aksi = rng.choice(["diam", "diam", "roda", "mondar"])
    h.diam(2); h.jalan(24, 9); h.diam(T - h.t)

    o = rect(11, 132, 70, 4, "#9a6844") + rect(11, 136, 70, 2, "#6b4632")
    o += rect(15, 138, 4, 34, "#6b4632") + rect(73, 138, 4, 34, "#6b4632") + rect(19, 156, 54, 2, "#6b4632")
    o += rect(14, 104, 64, 28, "#cfefff", ' opacity=".16"') + rect(15, 129, 62, 3, "#d9b77c")
    o += "".join(rect(x, 129 + (x % 2), 2, 1, "#f0d8a4") for x in range(17, 75, 5))
    jari = "".join(f'<path d="M{CX} {CY}l{dx} {dy}" stroke="#8fd3f4" stroke-width="1"/>'
                   for dx, dy in ((0,-11),(0,11),(-11,0),(11,0),(8,8),(-8,-8),(8,-8),(-8,8)))
    nilai = [(t, a) for t, a in putar] + [(T, sudut)]
    o += (f'<path d="M{CX} {CY}l-7 12h14z" fill="none" stroke="#5fb4dd" stroke-width="1.5"/><g>{jari}'
          f'<animateTransform attributeName="transform" type="rotate" values="{";".join(f"{a} {CX} {CY}" for _, a in nilai)}" '
          f'keyTimes="{";".join(f"{t/T:.6f}" for t, _ in nilai)}" dur="{T}s" repeatCount="indefinite"/></g>')
    o += f'<circle cx="{CX}" cy="{CY}" r="11.5" fill="none" stroke="#8fd3f4" stroke-width="2.5" shape-rendering="auto"/>'
    o += tampilkan(h, T, hamster_sprite, 16, .3)
    # kaca depan dan tutup berlubang
    o += '<rect x="14" y="104" width="64" height="28" fill="none" stroke="#dff4ff" stroke-width="1" opacity=".8"/>'
    o += '<path d="M19 122l12-14M19 114l5-6" stroke="#fff" stroke-width="1" opacity=".45" fill="none"/>'
    o += rect(13, 101, 66, 4, "#7fc4e8") + "".join(rect(x, 102, 2, 1, "#2b5d7a") for x in range(20, 74, 7))
    return o

def kucing_jalan(frame):
    """Kucing berdiri/berjalan, menghadap kanan."""
    s, L, w = Sprite(), "#5d6172", "#f4f2f0"
    ekor = set()
    for x, y in ((6,11),(4,10),(3,8),(3,6),(3,4),(4,3)): ekor |= ell(x, y, 1.3, 1.3)
    s.fill(ekor, w, L)
    for x, naik in zip((7, 11, 20, 24), (0, 1, 1, 0) if frame == 0 else (1, 0, 0, 1)):
        s.fill(box(x, 15, 3, 7-naik), w, L)
    s.fill(ell(16, 13, 11, 4.8), w, L)
    s.fill(ell(10, 14, 2, 1.5), "#1d1b22")                 # bercak kaki belakang
    kepala = ell(28, 9, 6.5, 5.8)
    for x0 in (22, 30):                                    # telinga
        s.fill({(x0+i, y) for y in range(1, 6) for i in range(2 - (y-1)//2, 3 + (y-1)//2)}, "#1d1b22", L)
        s.dots("#e9a7ae", (x0+2, 3), (x0+2, 4))
    s.fill(kepala, w, L)
    s.fill({(x, y) for x, y in kepala if y <= 6 and (x <= 26 or x >= 31)}, "#1d1b22")
    s.dots(INK, (28,8),(28,9),(32,8),(32,9))
    s.dots("#ee8f9d", (34,11),(33,11))
    s.dots("#a9808a", (32,13),(33,12))
    return s.svg()

def kucing_duduk(lirik=0, tutup=False):
    """Kucing duduk menghadap depan. lirik: -1 kiri, 0 depan, 1 kanan."""
    s, L, w = Sprite(), "#5d6172", "#f4f2f0"
    ekor = set()
    for x, y in ((18,23),(20,22),(22,21),(23,19),(23,17)): ekor |= ell(x, y, 1.4, 1.4)
    s.fill(ekor, w, L)
    s.fill(ell(12, 18, 7, 6.5), w, L)
    s.fill(ell(16.5, 21, 2, 1.6), "#1d1b22")
    for x in (7, 13): s.fill(box(x, 19, 4, 6), w, L)
    d = lirik
    for x0, a in ((4+d, 1), (20+d, -1)):
        s.fill({(x0+a*i, y) for y in range(1, 8) for i in range(0, y//2+2)}, "#1d1b22", L)
        s.fill({(x0+a*i, y) for y in range(3, 7) for i in range(1, y//2+1)}, "#e9a7ae")
    kepala = ell(12+d, 9, 8, 6)
    s.fill(kepala, w, L)
    s.fill({(x, y) for x, y in kepala if y <= 7 and (x <= 8+d or x >= 16+d)}, "#1d1b22")
    for x in (8+d*2, 15+d*2):                              # mata
        if tutup: s.dots("#8a5560", (x, 10), (x+1, 10))
        else: s.dots(INK, (x, 9), (x+1, 9), (x, 10), (x+1, 10))
    s.dots("#ee8f9d", (11+d,12), (12+d,12), (13+d,12))
    s.dots("#a9808a", (11+d,14), (12+d,13), (13+d,14))
    return s.svg()

def urutan(frames, dur):
    """Memutar beberapa gambar bergantian."""
    n = len(frames)
    return "".join(f'<g opacity="{1 if i == 0 else 0}">{g}<animate attributeName="opacity" calcMode="discrete" '
                   f'values="{";".join("1" if j == i else "0" for j in range(n))}" dur="{dur}s" repeatCount="indefinite"/></g>'
                   for i, g in enumerate(frames))

def hidup_kucing(seed, T):
    """Kucing selalu tampil: jalan kanan-kiri, lihat sekitar, duduk, atau tidur."""
    rng = random.Random(f"{seed}-kucing")
    k = Hewan(34, 180)
    k.diam(rng.randint(3, 5), "tidur")
    k.diam(3, "lihat")
    aksi = "jalan"
    while k.t < T - 70:                                    # aksi terlama < 30 detik
        if aksi == "jalan":
            tujuan = rng.randint(170, 308) if k.x < 160 else rng.randint(2, 130)
            k.jalan(tujuan, 26)
            aksi = rng.choice(["lihat", "lihat", "diam", "jalan", "tidur"])
        else:
            lama = {"lihat": rng.randint(4, 7), "diam": rng.randint(3, 6), "tidur": rng.randint(10, 18)}[aksi]
            k.diam(lama, aksi)
            aksi = "jalan"
    k.jalan(34, 26)
    k.diam(T - k.t, "tidur")                               # kembali ke awal agar putarannya mulus

    zzz = "".join(
        f'<g opacity="0">{text(10+i*3, -7, "z", "#e8ecff", 1 + i)}<animateTransform attributeName="transform" type="translate" '
        f'values="0 4;12 -16" dur="5s" begin="{i*2.5}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;1;0" dur="5s" begin="{i*2.5}s" repeatCount="indefinite"/></g>' for i in range(2))
    pose = {
        "tidur": f'<g transform="translate(0 -1)">{cat().svg()}</g>' + zzz,
        "lihat": '<g transform="translate(6 -1)">' + urutan(
            [kucing_duduk(0), kucing_duduk(-1), kucing_duduk(0), kucing_duduk(1)], 3.2) + '</g>',
        "diam": '<g transform="translate(6 -1)">' + urutan(
            [kucing_duduk(0)]*7 + [kucing_duduk(0, True)], 3.2) + '</g>',
    }
    jalan = urutan([kucing_jalan(0), kucing_jalan(1)], .45)
    isi = ""
    for (mode, arah), spans in k.pose.items():
        if mode == "jalan":
            balik = ' transform="translate(38 2)' + (' scale(-1 1)"' if arah < 0 else '"')
            if arah > 0: balik = ' transform="translate(0 2)"'
            g = f'<g{balik}>{jalan}</g>'
        else:
            g = pose[mode]
        isi += show(spans, T, f'<g class="kc">{g}</g>')
    return move(k.keys, T, isi)

def build(name, langs, commits, seed):
    scenes, T = timeline(seed)
    o = room(name) + shelf(langs) + f'<g transform="translate(-9 0)">{kandang(seed, T)}</g>'
    o += rect(124, 34, 116, 76, INK) + rect(127, 37, 110, 70, "#3c4152") + code_screen(commits)
    rng = random.Random(f"{seed}-app")
    uses = {"video": [], "short": [], "game": [], "music": []}
    iv = {"man_w": [], "wom_w": [], "man_s": [], "wom_s": [], "h_meet": [], "h_pc": []}
    keys = {"man_w": [], "wom_w": []}
    def pakai(a, b): uses[rng.choice(list(uses))].append((a, b))
    for sc, t, d, side in scenes:
        other = 370 if side < 0 else -30
        def walk(who, pts):
            keys[who] += [(t+a, x) for a, x in pts]
            iv[who].append((t+pts[0][0], t+pts[-1][0]))
        if sc in ("man_pc", "woman_pc"):
            p = "man" if sc == "man_pc" else "wom"
            walk(p+"_w", [(0, side), (4, 165)])
            iv[p+"_s"].append((t+4, t+d-4)); pakai(t+4, t+d-4)
            walk(p+"_w", [(d-4, 165), (d, other)])
        elif sc == "both_pc":
            walk("wom_w", [(0, side), (4, 165)])
            iv["wom_s"].append((t+4, t+16)); pakai(t+4, t+16)
            walk("wom_w", [(16, 165), (20, other)])
            walk("man_w", [(3, -30), (7, 124), (16, 124), (20, other)])
            iv["h_pc"].append((t+7, t+16))
        elif sc == "meet":
            walk("man_w", [(0, -30), (4, 144), (9, 144), (12, -30)])
            walk("wom_w", [(0, 370), (4, 182), (9, 182), (12, 370)])
            iv["h_meet"].append((t+4, t+9))
        else:
            walk("man_w" if sc == "man_pass" else "wom_w", [(0, side), (d, other)])
    for kind, spans in uses.items():
        if spans:
            o += show(spans, T, game(spans, T) if kind == "game" else screen_apps(kind))
    o += rect(170, 110, 24, 8, "#2b2e3a") + rect(160, 118, 44, 4, "#2b2e3a")
    o += rect(108, 122, 144, 6, "#9a6844") + rect(108, 128, 144, 3, "#6b4632")
    o += rect(114, 131, 6, 37, "#6b4632") + rect(240, 131, 6, 37, "#6b4632")
    o += rect(160, 119, 44, 3, "#c9ccd8")
    o += f'<rect x="108" y="122" width="32" height="2" fill="#ffe58a" opacity="0">{siklus("opacity", "0;0;.3;.8;.8;.3;0")}</rect>'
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
    o += hidup_kucing(seed, T)
    # gelap malam (monitor dan jendela tetap terang) + cahaya lampu
    o += (f'<path fill="#070a24" fill-rule="evenodd" opacity="0" d="M0 0H{W}V{H}H0Z M130 40H234V104H130Z M18 38H82V86H18Z">'
          f'{siklus("opacity", "0;0;.15;.42;.42;.15;0")}</path>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="1080" height="630" '
            f'shape-rendering="crispEdges" role="img"><title>Ruang kerja pixel {escape(name)}</title>{o}</svg>')

if __name__ == "__main__":
    if "--demo" in sys.argv:
        data = demo()
    else:
        data = fetch(os.environ["GH_USER"])     # kalau API gagal, SVG lama tetap dipakai
    seed = os.urandom(8).hex()                              # acak baru setiap workflow jalan
    with open("profile.svg", "w", encoding="utf-8") as f:
        f.write(build(*data, seed))
    print("VERSI 6. profile.svg dibuat;", len(data[1]), "bahasa,", len(data[2]), "commit")
