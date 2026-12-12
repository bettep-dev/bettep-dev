#!/usr/bin/env python3
"""Builds the profile cards: hero, projects, stack and an isometric contribution graph.

Every card shares one frame (border, corner radius, padding, header and footer rows)
so the images line up as one set on the profile page.

  python3 tools/build.py                       hero, project and stack cards
  python3 tools/build.py contributions         contribution card from the live calendar
  python3 tools/build.py LEVELS TOTAL START    everything, contribution card from given data
"""
import random, os, sys, html, datetime

OUT = os.path.join(os.path.dirname(__file__), '..', 'assets')
USER = os.environ.get('PROFILE_USER', 'bettep-dev')

# colours taken from bettep.org
BG = '#0d0d0c'; LINE = '#2b2b27'; RULE = '#b0aea5'
OLIVE = '#788c5d'; BLUE = '#6a9bcc'; ORANGE = '#d97757'
FG = '#faf9f5'; MUTED = '#b0aea5'; DIM = '#8a8880'
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif"
esc = html.escape

W = 1200           # full-width card
HALF = 600         # half-width card
PAD = 36           # inner padding on every side
HEAD = 66          # header row height (path + tag), rule under it

# ── frame ────────────────────────────────────────────────────────────────────
def frame(w, h, path, tag, body, label, footer=None, extra_style=''):
    foot = ''
    if footer:
        left, right = footer
        foot = (f'<rect x="{PAD}" y="{h-HEAD}" width="{w-2*PAD}" height="1" fill="{LINE}"/>'
                f'<g transform="translate(0,{h-PAD+1})">{left}{right}</g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
<style>.m{{font-family:{MONO}}}.s{{font-family:{SANS}}}{extra_style}</style>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{BG}" stroke="{LINE}" stroke-width="2"/>
<text class="m" x="{PAD}" y="{PAD+6}" font-size="15" fill="{DIM}"><tspan fill="{OLIVE}">~</tspan>/{esc(path)}</text>
<text class="m" x="{w-PAD}" y="{PAD+6}" text-anchor="end" font-size="14" fill="{OLIVE}">[{esc(tag)}]</text>
<rect x="{PAD}" y="{HEAD}" width="{w-2*PAD}" height="1" fill="{LINE}"/>
{body}
{foot}
</svg>'''

def foot_text(w, left, right, right_fill=FG):
    l = f'<text class="m" x="{PAD}" y="0" font-size="14" fill="{MUTED}">{esc(left)}</text>' if left else ''
    r = f'<text class="m" x="{w-PAD}" y="0" text-anchor="end" font-size="14" fill="{right_fill}">{esc(right)}</text>' if right else ''
    return l, r

def prompt(x, y, cmd, size=17):
    return (f'<text class="m" x="{x}" y="{y}" font-size="{size}" fill="{FG}">'
            f'<tspan fill="{OLIVE}">bettep</tspan><tspan fill="{MUTED}">@</tspan><tspan fill="{BLUE}">dev</tspan>'
            f'<tspan fill="{ORANGE}">:~</tspan>$ {esc(cmd)}</text>')

def save(name, svg):
    with open(os.path.join(OUT, name), 'w') as f:
        f.write(svg)

# ── ANSI Shadow logo, drawn the way bettep.org renders it ────────────────────
LOGO = [
"██████╗ ███████╗████████╗████████╗███████╗██████╗    ███████╗████████╗██╗   ██╗██████╗ ██╗ ██████╗ ",
"██╔══██╗██╔════╝╚══██╔══╝╚══██╔══╝██╔════╝██╔══██╗   ██╔════╝╚══██╔══╝██║   ██║██╔══██╗██║██╔═══██╗",
"██████╔╝█████╗     ██║      ██║   █████╗  ██████╔╝   ███████╗   ██║   ██║   ██║██║  ██║██║██║   ██║",
"██╔══██╗██╔══╝     ██║      ██║   ██╔══╝  ██╔═══╝    ╚════██║   ██║   ██║   ██║██║  ██║██║██║   ██║",
"██████╔╝███████╗   ██║      ██║   ███████╗██║        ███████║   ██║   ╚██████╔╝██████╔╝██║╚██████╔╝",
"╚═════╝ ╚══════╝   ╚═╝      ╚═╝   ╚══════╝╚═╝        ╚══════╝   ╚═╝    ╚═════╝ ╚═════╝ ╚═╝ ╚═════╝ ",
]

def logo(x0, y0, cw, ch, fill):
    a, b = 1/3, 2/3
    seg = {  # double-line box characters as polylines in a unit cell
        '═': [[(0, a), (1, a)], [(0, b), (1, b)]],
        '║': [[(a, 0), (a, 1)], [(b, 0), (b, 1)]],
        '╗': [[(0, a), (b, a), (b, 1)], [(0, b), (a, b), (a, 1)]],
        '╔': [[(1, a), (a, a), (a, 1)], [(1, b), (b, b), (b, 1)]],
        '╝': [[(0, b), (b, b), (b, 0)], [(0, a), (a, a), (a, 0)]],
        '╚': [[(1, b), (a, b), (a, 0)], [(1, a), (b, a), (b, 0)]],
    }
    blocks, lines = [], []
    for r, row in enumerate(LOGO):
        c = 0
        while c < len(row):
            ch_ = row[c]
            x, y = x0 + c * cw, y0 + r * ch
            if ch_ == '█':
                n = 1
                while c + n < len(row) and row[c + n] == '█':
                    n += 1
                blocks.append(f'M{x:.2f} {y:.2f}h{n*cw:.2f}v{ch:.2f}h{-n*cw:.2f}z')
                c += n
                continue
            for pl in seg.get(ch_, []):
                lines.append(' '.join(f'{"M" if i == 0 else "L"}{x+px*cw:.2f} {y+py*ch:.2f}'
                                      for i, (px, py) in enumerate(pl)))
            c += 1
    sw = ch * 0.085
    return (f'<path d="{"".join(blocks)}" fill="{fill}"/>'
            f'<path d="{" ".join(lines)}" fill="none" stroke="{fill}" stroke-width="{sw:.2f}" stroke-linecap="square"/>')

def double_rule(x, y, w):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="1.5" fill="{RULE}" opacity=".85"/>'
            f'<rect x="{x}" y="{y+4}" width="{w}" height="1.5" fill="{RULE}" opacity=".85"/>')

def stars(w, h, n, seed, top):
    rnd = random.Random(seed); s = []
    for _ in range(n):
        x, y = rnd.uniform(PAD, w - PAD), rnd.uniform(top, h - PAD)
        r = rnd.choice([0.6, 0.8, 1.0, 1.2]); d = rnd.uniform(3, 7); dl = rnd.uniform(0, 6)
        s.append(f'<circle class="tw" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#ffffff" style="animation-duration:{d:.1f}s;animation-delay:{dl:.1f}s"/>')
    return ''.join(s)

# ── cards ────────────────────────────────────────────────────────────────────
def hero():
    inner = W - 2 * PAD
    cols = len(LOGO[0])
    cw = (inner - 40) / cols             # logo spans the card with a little air
    chh = cw / 0.585                     # JetBrains Mono cell proportions
    y_prompt = HEAD + PAD + 18
    y_rule1 = y_prompt + 22
    y_logo = y_rule1 + 28
    y_rule2 = y_logo + 6 * chh + 24
    y_tag = y_rule2 + 46
    h = round(y_tag + PAD + 4)
    body = (stars(W, h, 70, 7, HEAD + 8)
            + prompt(PAD, y_prompt, 'echo "Bettep" && cat ~/studio.md')
            + double_rule(PAD, y_rule1, inner)
            + f'<g>{logo(PAD + 20, y_logo, cw, chh, OLIVE)}</g>'
            + double_rule(PAD, round(y_rule2, 1), inner)
            + f'<text class="m" x="{PAD}" y="{y_tag:.0f}" font-size="17" fill="{DIM}">[Full-Stack · since 2010]  '
              f'<tspan fill="{FG}" font-weight="700">apps, agents &amp; the tooling in between.</tspan></text>')
    style = '.tw{animation:tw 5s ease-in-out infinite;opacity:.2}@keyframes tw{0%,100%{opacity:.12}50%{opacity:.7}}'
    save('hero.svg', frame(W, h, 'studio', 'bettep.org', body,
                           'Bettep Studio. Full-stack since 2010: apps, agents and the tooling in between.',
                           extra_style=style))

def card(slug, path, title, lines, stack, meta, tag, w=HALF):
    h = 290
    y_title = HEAD + PAD + 22
    body = f'<text class="s" x="{PAD}" y="{y_title}" font-size="30" font-weight="700" letter-spacing="-0.5" fill="{FG}">{esc(title)}</text>'
    body += ''.join(f'<text class="s" x="{PAD}" y="{y_title+40+i*26}" font-size="17" fill="{MUTED}">{esc(l)}</text>'
                    for i, l in enumerate(lines))
    save(f'card-{slug}.svg', frame(w, h, path, tag, body, title, footer=foot_text(w, stack, meta)))

def cards():
    card('glass-atrium', 'projects/glass-atrium', 'Glass Atrium',
         ['One orchestrator, a fleet of specialist agents, and no agent-to-agent handoffs.',
          'Every cost lands on a local monitor. Prompt patches ship only after they win a live trial.'],
         'shell · python · typescript', 'claude code harness · macOS · MIT', '2026', w=W)
    card('sixmon', 'apps/sixmon', 'SixMon',
         ['Log feeds, sleep and diapers one-handed,', 'straight from the notification.'],
         'kotlin · android', 'google play', '2026')
    card('ambient-sound', 'apps/ambient-sound', 'Ambient Sound',
         ['Hear what is around you', 'with your earphones in.'],
         'kotlin · android', '5K+ installs · 4.2★', '2021')

def stack():
    groups = [('cloud', 'AWS'), ('data', 'MySQL · MSSQL · PostgreSQL'),
              ('lang', 'Kotlin · TypeScript · JavaScript'), ('web', 'Node.js · NestJS · Angular · React')]
    h = HEAD + PAD + 2 * 34 + PAD - 8
    colx = [PAD, W // 2 + 12]
    body = ''
    for i, (k, v) in enumerate(groups):
        x = colx[i % 2]; y = HEAD + PAD + 18 + (i // 2) * 34
        body += (f'<text class="m" x="{x}" y="{y}" font-size="16" fill="{DIM}">·  <tspan fill="{OLIVE}">{k}</tspan>'
                 f'<tspan x="{x+96}" fill="{FG}">{esc(v)}</tspan></text>')
    save('stack.svg', frame(W, h, 'skills.md', 'stack', body,
                            'Stack: AWS, MySQL, MSSQL, PostgreSQL, Kotlin, TypeScript, JavaScript, Node.js, NestJS, Angular, React'))

def contrib(levels, total, start):
    h = 660
    heights = {0: 2, 1: 10, 2: 22, 3: 38, 4: 58}
    tops = {0: '#1c1d19', 1: '#3a4530', 2: '#566744', 3: '#788c5d', 4: '#a9bf86'}
    def shade(hexc, f):
        hx = hexc.lstrip('#'); r, g, b = (int(hx[i:i+2], 16) for i in (0, 2, 4))
        return '#%02x%02x%02x' % (int(r*f), int(g*f), int(b*f))
    d0 = datetime.date.fromisoformat(start)
    first_wd = (d0.weekday() + 1) % 7  # sunday=0
    cells = []
    for i, lv in enumerate(levels):
        wk, wd = divmod(i + first_wd, 7); cells.append((wk, wd, int(lv)))
    weeks = max(c[0] for c in cells) + 1
    sx, sy = 17, 5            # one week step
    tx, ty = -10, 6           # one day step
    span = weeks * sx + 7 * -tx
    ox = (W - span) / 2 + 7 * -tx + 24
    oy = 250
    iso = lambda x, y: (ox + x * sx + y * tx, oy + x * sy + y * ty)
    cells.sort(key=lambda c: (sy * c[0] + ty * c[1], c[0]))
    polys = []
    s = 0.86
    f = lambda pts: ' '.join(f'{x:.0f},{y:.0f}' for x, y in pts)
    for wk, wd, lv in cells:
        hg = heights[lv]; t = tops[lv]
        a = iso(wk, wd); b = iso(wk + s, wd); c = iso(wk + s, wd + s); d = iso(wk, wd + s)
        A, B, C, D = ((p[0], p[1] - hg) for p in (a, b, c, d))
        polys.append(f'<polygon points="{f([D,C,c,d])}" fill="{shade(t,.62)}"/>'
                     f'<polygon points="{f([B,C,c,b])}" fill="{shade(t,.8)}"/>'
                     f'<polygon points="{f([A,B,C,D])}" fill="{t}"/>')
    y_p = HEAD + PAD + 18
    body = (prompt(PAD, y_p, 'git log --since="1 year"')
            + f'<text class="s" x="{PAD}" y="{y_p+56}" font-size="44" font-weight="700" letter-spacing="-1" fill="{FG}">{esc(total)}</text>'
            + f'<text class="m" x="{PAD}" y="{y_p+84}" font-size="15" fill="{MUTED}">contributions in the last year</text>'
            + f'<g>{"".join(polys)}</g>')
    legend = (f'<text class="m" x="{W-PAD-150}" y="0" text-anchor="end" font-size="14" fill="{DIM}">less</text>'
              + ''.join(f'<rect x="{W-PAD-140+i*22}" y="-13" width="15" height="15" rx="3" fill="{tops[i]}"/>' for i in range(5))
              + f'<text class="m" x="{W-PAD}" y="0" text-anchor="end" font-size="14" fill="{DIM}">more</text>')
    left = f'<text class="m" x="{PAD}" y="0" font-size="14" fill="{MUTED}">redrawn daily</text>'
    save('contributions.svg', frame(W, h, 'activity', 'last 12 months', body,
                                    f'{total} contributions in the last year', footer=(left, legend)))

def fetch():
    """Reads the public contribution calendar, the same one the profile shows."""
    import re, urllib.request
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
    if len(sys.argv) > 1 and sys.argv[1] == 'contributions':
        contrib(*fetch())
    else:
        hero(); cards(); stack()
        if len(sys.argv) > 3:
            contrib(sys.argv[1], sys.argv[2], sys.argv[3])
