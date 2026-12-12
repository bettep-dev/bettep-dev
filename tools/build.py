#!/usr/bin/env python3
"""Builds the profile SVGs (hero, project cards, isometric contribution graph)."""
import random, os, sys, html
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets')
BG = '#0d0f0b'; PANEL = '#12150f'; LINE = '#2a3122'
OLIVE = '#8fa463'; OLIVE_D = '#4c5a32'; PROMPT = '#a3be6c'; BLUE = '#7aa2f7'
FG = '#e6e8e1'; MUTED = '#8b917f'; DIM = '#5d6354'
MONO = "ui-monospace, 'JetBrains Mono', SFMono-Regular, Menlo, Consolas, monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif"
esc = html.escape

FONT = {  # 5x7 bitmap
 'B':["1111.","1...1","1...1","1111.","1...1","1...1","1111."],
 'E':["11111","1....","1....","1111.","1....","1....","11111"],
 'T':["11111","..1..","..1..","..1..","..1..","..1..","..1.."],
 'P':["1111.","1...1","1...1","1111.","1....","1....","1...."],
 'S':[".1111","1....","1....",".111.","....1","....1","1111."],
 'U':["1...1","1...1","1...1","1...1","1...1","1...1",".111."],
 'D':["1111.","1...1","1...1","1...1","1...1","1...1","1111."],
 'I':["11111","..1..","..1..","..1..","..1..","..1..","11111"],
 'O':[".111.","1...1","1...1","1...1","1...1","1...1",".111."],
 ' ':["....."]*7,
}

def pixel_text(txt, x, y, px, fill, gap=1):
    out = []; cx = x
    for ch in txt:
        g = FONT[ch]
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == '1':
                    out.append(f'M{cx+c*px} {y+r*px}h{px-gap}v{px-gap}h-{px-gap}z')
        cx += (5 + 1) * px
    return f'<path d="{"".join(out)}" fill="{fill}"/>', cx - x - px

def stars(w, h, n, seed):
    rnd = random.Random(seed); s = []
    for i in range(n):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h); r = rnd.choice([0.6, 0.8, 1.0, 1.3])
        d = rnd.uniform(2, 6); dl = rnd.uniform(0, 5)
        s.append(f'<circle class="tw" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#ffffff" style="animation-duration:{d:.1f}s;animation-delay:{dl:.1f}s"/>')
    return ''.join(s)

def hero():
    W, H = 1200, 420
    px = 14
    big, bw = pixel_text('BETTEP STUDIO', 0, 0, px, OLIVE)
    shadow, _ = pixel_text('BETTEP STUDIO', 0, 0, px, OLIVE_D)
    ox = 64; oy = 120
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Bettep Studio">
<style>
.tw{{animation:tw 4s ease-in-out infinite;opacity:.25}}
@keyframes tw{{0%,100%{{opacity:.15}}50%{{opacity:.85}}}}
.cur{{animation:bl 1.1s steps(1) infinite}}
@keyframes bl{{50%{{opacity:0}}}}
.m{{font-family:{MONO}}}
</style>
<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>
{stars(W, H, 90, 7)}
<text class="m" x="{ox}" y="70" font-size="20" fill="{FG}"><tspan fill="{PROMPT}">bettep</tspan><tspan fill="{MUTED}">@</tspan><tspan fill="{BLUE}">dev</tspan><tspan fill="{MUTED}">:~$</tspan> echo "Bettep" &amp;&amp; cat ~/studio.md</text>
<rect x="{ox}" y="94" width="{W-2*ox}" height="2" fill="{DIM}"/><rect x="{ox}" y="99" width="{W-2*ox}" height="1" fill="{DIM}"/>
<g transform="translate({ox+5},{oy+5})">{shadow}</g>
<g transform="translate({ox},{oy})">{big}</g>
<rect x="{ox}" y="{oy+7*px+26}" width="{W-2*ox}" height="2" fill="{DIM}"/><rect x="{ox}" y="{oy+7*px+31}" width="{W-2*ox}" height="1" fill="{DIM}"/>
<text class="m" x="{ox}" y="{oy+7*px+76}" font-size="20" fill="{MUTED}">[full-stack · since 2010]  <tspan fill="{FG}" font-weight="700">apps, agents &amp; the tooling in between.</tspan></text>
<text class="m" x="{ox}" y="{oy+7*px+122}" font-size="20" fill="{FG}"><tspan fill="{PROMPT}">bettep</tspan><tspan fill="{MUTED}">@</tspan><tspan fill="{BLUE}">dev</tspan><tspan fill="{MUTED}">:~$</tspan> <tspan fill="{DIM}">ls ~/projects</tspan></text>
<rect class="cur" x="{ox+478}" y="{oy+7*px+106}" width="11" height="21" fill="{PROMPT}"/>
</svg>'''
    open(os.path.join(OUT, 'hero.svg'), 'w').write(svg)

def card(slug, path, title, lines, stack, meta, tag, W=600):
    H = 250
    body = ''.join(f'<text x="32" y="{132+i*26}" font-family="{SANS}" font-size="17" fill="{MUTED}">{esc(l)}</text>' for i, l in enumerate(lines))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}">
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>
<text x="32" y="46" font-family="{MONO}" font-size="15" fill="{DIM}"><tspan fill="{PROMPT}">~</tspan>/{esc(path)}</text>
<text x="{W-32}" y="46" text-anchor="end" font-family="{MONO}" font-size="14" fill="{OLIVE}">[{esc(tag)}]</text>
<text x="32" y="94" font-family="{SANS}" font-size="30" font-weight="700" letter-spacing="-0.5" fill="{FG}">{esc(title)}</text>
{body}
<rect x="32" y="{H-58}" width="{W-64}" height="1" fill="{LINE}"/>
<text x="32" y="{H-28}" font-family="{MONO}" font-size="14" fill="{MUTED}">{esc(stack)}</text>
<text x="{W-32}" y="{H-28}" text-anchor="end" font-family="{MONO}" font-size="14" fill="{FG}">{esc(meta)}</text>
</svg>'''
    open(os.path.join(OUT, f'card-{slug}.svg'), 'w').write(svg)

def cards():
    card('glass-atrium', 'projects/glass-atrium', 'Glass Atrium',
         ['One orchestrator, a fleet of specialist agents, and no agent-to-agent handoffs.',
          'Every cost lands on a local monitor. Prompt patches ship only after they win a live trial.'],
         'shell · python · typescript', 'claude code harness · macOS · MIT', '2026', W=1200)
    card('sixmon', 'apps/sixmon', 'SixMon',
         ['Log feeds, sleep and diapers one-handed,', 'straight from the notification.'],
         'kotlin · android', 'google play', '2026')
    card('ambient-sound', 'apps/ambient-sound', 'Ambient Sound',
         ['Hear what is around you', 'with your earphones in.'],
         'kotlin · android', '5K+ installs · 4.2★', '2021')

def contrib(levels, total, start):
    # isometric grid: weeks along x-axis, days along y-axis
    W, H = 1200, 520
    cw = 15.0  # cube footprint
    heights = {0: 2, 1: 10, 2: 22, 3: 38, 4: 58}
    tops = {0: '#1b2016', 1: '#3d4a2a', 2: '#5d7139', 3: '#86a24f', 4: '#b7d37a'}
    def shade(hexc, f):
        h = hexc.lstrip('#'); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
        return '#%02x%02x%02x' % (int(r*f), int(g*f), int(b*f))
    import datetime
    d0 = datetime.date.fromisoformat(start)
    first_wd = (d0.weekday() + 1) % 7  # sunday=0
    cells = []
    for i, lv in enumerate(levels):
        idx = i + first_wd; wk, wd = divmod(idx, 7); cells.append((wk, wd, int(lv)))
    ox, oy = 230, 170
    def iso(x, y):
        return ox + x * 17 - y * 10, oy + x * 5 + y * 6
    polys = []
    cells.sort(key=lambda c: (5 * c[0] + 6 * c[1], c[0]))
    for wk, wd, lv in cells:
        hgt = heights[lv]; t = tops[lv]
        gx, gy = wk * 1.0, wd * 1.0 * 1.0
        s = 0.86
        a = iso(gx, gy); b = iso(gx + s, gy); c = iso(gx + s, gy + s); d = iso(gx, gy + s)
        up = lambda p: (p[0], p[1] - hgt)
        A, B, C, D = map(up, (a, b, c, d))
        f = lambda pts: ' '.join(f'{x:.0f},{y:.0f}' for x, y in pts)
        polys.append(f'<polygon points="{f([D,C,c,d])}" fill="{shade(t,.62)}"/>')
        polys.append(f'<polygon points="{f([B,C,c,b])}" fill="{shade(t,.8)}"/>')
        polys.append(f'<polygon points="{f([A,B,C,D])}" fill="{t}"/>')
    legend = ''.join(f'<rect x="{W-200+i*24}" y="{H-46}" width="16" height="16" rx="3" fill="{tops[i]}"/>' for i in range(5))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{total} contributions in the last year">
<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>
<text x="48" y="58" font-family="{MONO}" font-size="18" fill="{FG}"><tspan fill="{PROMPT}">bettep</tspan><tspan fill="{MUTED}">@</tspan><tspan fill="{BLUE}">dev</tspan><tspan fill="{MUTED}">:~$</tspan> git log --since="1 year"</text>
<text x="48" y="104" font-family="{SANS}" font-size="40" font-weight="700" letter-spacing="-1" fill="{FG}">{total}</text>
<text x="48" y="132" font-family="{MONO}" font-size="15" fill="{MUTED}">contributions in the last year</text>
<g transform="translate(0,0)">{''.join(polys)}</g>
<text x="{W-224}" y="{H-33}" text-anchor="end" font-family="{MONO}" font-size="13" fill="{DIM}">less</text>{legend}
<text x="{W-72}" y="{H-33}" font-family="{MONO}" font-size="13" fill="{DIM}">more</text>
</svg>'''
    open(os.path.join(OUT, 'contributions.svg'), 'w').write(svg)

USER = os.environ.get('PROFILE_USER', 'bettep-dev')

def fetch():
    """Reads the public contribution calendar, the same one the profile shows."""
    import re, urllib.request, datetime
    req = urllib.request.Request(f'https://github.com/users/{USER}/contributions',
                                 headers={'User-Agent': 'profile-readme-builder'})
    page = urllib.request.urlopen(req, timeout=30).read().decode('utf-8')
    days = {}
    for tag in re.findall(r'<td[^>]*data-date="[^"]+"[^>]*>', page):
        d = re.search(r'data-date="([0-9-]+)"', tag); lv = re.search(r'data-level="([0-4])"', tag)
        if d and lv:
            days[d.group(1)] = lv.group(1)
    m = re.search(r'([0-9][0-9,]*)\s+contributions?\s+in the last year', page)
    if not days or not m:
        raise SystemExit('could not read the contribution calendar')
    dates = sorted(days)
    start = datetime.date.fromisoformat(dates[0]); end = datetime.date.fromisoformat(dates[-1])
    levels = ''.join(days.get((start + datetime.timedelta(i)).isoformat(), '0')
                     for i in range((end - start).days + 1))
    return levels, m.group(1), dates[0]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 3:
        hero(); cards(); contrib(sys.argv[1], sys.argv[2], sys.argv[3])
    elif len(sys.argv) > 1 and sys.argv[1] == 'contributions':
        contrib(*fetch())
    else:
        hero(); cards()
