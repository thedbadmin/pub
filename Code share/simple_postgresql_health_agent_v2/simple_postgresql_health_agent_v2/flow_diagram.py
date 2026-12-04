"""Live runtime flowchart of one chat request (neon dashboard style), rendered as HTML+SVG in a Streamlit placeholder."""
import copy
import html
import os
import time

# System lanes: label, colour (validated together on the dark panel surface), host shown in legend, icon
SYSTEMS = {
    'user':   ('You / Streamlit UI', '#338ced', lambda: 'localhost:8501', 'user'),
    'memory': ('Memory PostgreSQL',  '#e24d8b', lambda: f"{os.getenv('MEMORY_HOST')} / {os.getenv('MEMORY_DB')}", 'db'),
    'llm':    ('Ollama LLM',         '#d28e05', lambda: f"{os.getenv('OLLAMA_MODEL')}", 'chip'),
    'target': ('Target PostgreSQL',  '#00a888', lambda: f"{os.getenv('TARGET_HOST')} / {os.getenv('TARGET_DB')}", 'server'),
}

# key, system, flowchart shape, icon, title, short label (timing chart), what happens
NODES = [
    ('user',   'user',   'term', 'user',   'You send a message',        'Message',     'Chat input or "Run Health Check"'),
    ('save_q', 'memory', 'cyl',  'save',   'Save question',             'Save Q',      'INSERT INTO messages (role=user)'),
    ('load',   'memory', 'cyl',  'clock',  'Load current chat',         'Load chat',   'Last 16 messages of this chat'),
    ('search', 'memory', 'cyl',  'search', 'Search past chats',         'Search',      'Full-text search + reference chats'),
    ('plan',   'llm',    'proc', 'chip',   'LLM call 1 · pick tools',   'LLM plan',    'Returns JSON {"tools": [...]}'),
    ('decide', 'llm',    'dia',  None,     'Live tools needed?',        'Decide',      ''),
    ('tools',  'target', 'cyl',  'pulse',  'Run diagnostics',           'Diagnostics', 'Read-only SQL · results saved to memory'),
    ('answer', 'llm',    'proc', 'chip',   'LLM call 2 · write answer', 'LLM answer',  'Question + history + fresh data'),
    ('save_a', 'memory', 'cyl',  'save',   'Save answer',               'Save A',      'INSERT INTO messages (role=assistant)'),
    ('reply',  'user',   'term', 'chat',   'Answer shown in chat',      'Reply',       'Rendered with timings'),
]
NODE = {n[0]: n for n in NODES}

# Line icons on a 20x20 grid, drawn with the current stroke colour
ICON_PATHS = {
    'user':   '<circle cx="10" cy="6.5" r="3.8"/><path d="M2.5 18.5c0-4.3 3.4-7 7.5-7s7.5 2.7 7.5 7"/>',
    'db':     '<ellipse cx="10" cy="4.5" rx="7" ry="2.6"/><path d="M3 4.5v11c0 1.4 3.1 2.6 7 2.6s7-1.2 7-2.6v-11M3 10c0 1.4 3.1 2.6 7 2.6s7-1.2 7-2.6"/>',
    'save':   '<path d="M10 2.5v10M6 8.5l4 4 4-4"/><path d="M3 13.5v4h14v-4"/>',
    'clock':  '<circle cx="10" cy="10" r="7.5"/><path d="M10 5.5V10l3 2"/>',
    'search': '<circle cx="8.5" cy="8.5" r="5.5"/><path d="M12.6 12.6l5 5"/>',
    'chip':   '<rect x="5" y="5" width="10" height="10" rx="2"/><path d="M8 2v3M12 2v3M8 15v3M12 15v3M2 8h3M2 12h3M15 8h3M15 12h3"/><path d="M8.5 10h3"/>',
    'pulse':  '<path d="M1.5 10.5h4l2-5.5 4 11 2.2-5.5h4.8"/>',
    'server': '<rect x="3" y="3" width="14" height="6" rx="1.5"/><rect x="3" y="11" width="14" height="6" rx="1.5"/><path d="M6 6h.01M6 14h.01"/>',
    'chat':   '<path d="M3 3.5h14v10H8.5L4.5 17v-3.5H3z"/><path d="M6.5 7.5h7M6.5 10h4.5"/>',
}

STATUS_TXT = {'pending': 'waiting', 'running': '● live', 'done': '✓', 'failed': '✗ failed', 'skipped': '– skipped'}

CSS = """
<style>
div[data-testid="stColumn"]:has(.st-key-flow_panel){position:sticky;top:3.75rem;align-self:flex-start;max-height:calc(100vh - 5rem);overflow-y:auto;scrollbar-width:thin}
.nx{--surface:#12122e;--card:rgba(255,255,255,.04);--line:rgba(160,160,255,.14);--tx:#ececf8;--tx2:#9d9dc0;--ok:#22c55e;--bad:#ef4444;
  color:var(--tx);background:radial-gradient(120% 80% at 100% 0%,#2a1650 0%,transparent 55%),radial-gradient(100% 70% at 0% 100%,#0d2a4a 0%,transparent 60%),var(--surface);
  border:1px solid rgba(168,85,247,.35);border-radius:18px;padding:16px 16px 18px;margin-bottom:1.25rem;box-shadow:0 0 30px rgba(168,85,247,.18),inset 0 0 40px rgba(56,189,248,.05);font-size:14px}
.nx *{box-sizing:border-box}
.nx-title{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px}
.nx-title b{font-size:1rem;letter-spacing:.08em;text-transform:uppercase;background:linear-gradient(90deg,#38bdf8,#d946ef);-webkit-background-clip:text;background-clip:text;color:transparent}
.nx-title span{font-size:.72rem;color:var(--tx2)}
.nx-q{font-size:.78rem;color:var(--tx2);margin-bottom:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.nx-q b{color:var(--tx);font-weight:600}
.nx-hero{display:grid;grid-template-columns:118px 1fr;gap:14px;align-items:center;margin-bottom:14px}
.nx-ring{width:118px;height:118px;border-radius:50%;
  background:conic-gradient(from 210deg,#38bdf8 0,#d946ef calc(var(--p)*1%),rgba(255,255,255,.07) 0);
  -webkit-mask:radial-gradient(circle,transparent 46px,#000 47px);mask:radial-gradient(circle,transparent 46px,#000 47px);filter:drop-shadow(0 0 8px rgba(217,70,239,.55))}
.nx-ringwrap{position:relative;width:118px;height:118px}
.nx-ringc{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.nx-ringc b{font-size:1.45rem;font-variant-numeric:tabular-nums;line-height:1.1}
.nx-ringc small{font-size:.62rem;color:var(--tx2);text-transform:uppercase;letter-spacing:.06em}
.nx-tiles{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}
.nx-tile{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:7px 10px;display:flex;gap:9px;align-items:center}
.nx-tile svg{flex:none;width:22px;height:22px;color:#a5b4fc;filter:drop-shadow(0 0 4px rgba(165,180,252,.6))}
.nx-tile small{display:block;font-size:.62rem;color:var(--tx2);text-transform:uppercase;letter-spacing:.06em}
.nx-tile b{font-size:1.02rem;font-variant-numeric:tabular-nums}
.nx-legend{display:grid;grid-template-columns:1fr 1fr;gap:6px 12px;font-size:.7rem;color:var(--tx2);margin:2px 0 8px}
.nx-legend span{display:flex;align-items:center;gap:7px;min-width:0}
.nx-legend span em{font-style:normal;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.nx-legend svg{flex:none;width:18px;height:18px;color:var(--c);filter:drop-shadow(0 0 4px var(--c))}
.nx-legend b{color:var(--tx);font-weight:600}
/* flowchart */
.nx-fc{width:100%;height:auto;display:block;margin-top:4px}
.nx-fc text{font-family:inherit}
.nx-fc .t1{font-size:13px;font-weight:600;fill:var(--tx)}
.nx-fc .t2{font-size:10.5px;fill:var(--tx2)}
.nx-fc .t3{font-size:10.5px;fill:#cfd0ff;font-family:ui-monospace,Consolas,monospace}
.nx-fc .tst{font-size:11px;font-weight:600;font-variant-numeric:tabular-nums;fill:var(--tx2)}
.nx-fc .el{font-size:10px;fill:var(--tx2)}
.nx-fc .shape{fill:#18183c;stroke-width:1.6}
.nx-fc .ic{fill:none;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.nx-fc .n.pending{opacity:.35}
.nx-fc .n.skipped{opacity:.4}
.nx-fc .n.skipped .shape{stroke-dasharray:5 4}
.nx-fc .n.done .tst{fill:var(--ok)}
.nx-fc .n.failed .shape{stroke:var(--bad)}
.nx-fc .n.failed .tst{fill:var(--bad)}
.nx-fc .n.running .tst{fill:var(--tx)}
.nx-fc .glow{fill:none;stroke-width:7;opacity:0}
.nx-fc .n.running .glow{animation:nxglow 1.3s ease-in-out infinite}
.nx-fc .n.done .glow{opacity:.07}
.nx-fc .n.failed .glow{stroke:var(--bad);opacity:.45}
@keyframes nxglow{0%,100%{opacity:.15}50%{opacity:.75}}
.nx-fc .e{fill:none;stroke:rgba(160,160,255,.22);stroke-width:1.6}
.nx-fc .e.passed{stroke-width:2}
.nx-fc .e.on{stroke-width:2.4;stroke-dasharray:7 5;animation:nxmarch .55s linear infinite}
.nx-fc .e.unused{stroke-dasharray:3 4;opacity:.5}
.nx-fc .el.on{fill:var(--tx);font-weight:600}
@keyframes nxmarch{to{stroke-dashoffset:-12}}
/* timing chart */
.nx-sec{margin-top:14px;padding-top:12px;border-top:1px solid var(--line)}
.nx-sec h4{margin:0 0 8px;font-size:.72rem;text-transform:uppercase;letter-spacing:.08em;color:var(--tx2);font-weight:600}
.nx-bar{display:grid;grid-template-columns:78px 1fr 58px;align-items:center;gap:8px;height:20px;margin-bottom:2px;font-size:.7rem;border-radius:4px}
.nx-bar:hover{background:rgba(255,255,255,.05)}
.nx-bar .lb{color:var(--tx2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.nx-bar .tr{height:100%;display:flex;align-items:center;background:repeating-linear-gradient(90deg,var(--line) 0 1px,transparent 1px 25%)}
.nx-bar .fl{height:10px;min-width:3px;border-radius:0 4px 4px 0;background:linear-gradient(90deg,color-mix(in srgb,var(--c) 45%,transparent),var(--c));box-shadow:0 0 8px color-mix(in srgb,var(--c) 70%,transparent)}
.nx-bar .v{text-align:right;font-variant-numeric:tabular-nums;color:var(--tx)}
.nx-empty{font-size:.74rem;color:var(--tx2)}
</style>
"""


def blank_state():
    return {'nodes': {k: {'status': 'pending', 'secs': None, 'detail': ''} for k, *_ in NODES},
            'question': None, 'total': None, 'meta': {}}


class FlowDiagram:
    def __init__(self, placeholder, state=None):
        self.ph = placeholder
        self.state = blank_state()
        if state:  # tolerate snapshots saved by older versions
            st = copy.deepcopy(state)
            self.state['nodes'].update({k: v for k, v in st.get('nodes', {}).items() if k in NODE})
            self.state.update({k: st.get(k) for k in ('question', 'total')})
            self.state['meta'] = st.get('meta') or {}
        self._last = 0.0

    def set(self, key, render=True, **kw):
        self.state['nodes'][key].update(kw)
        if render:
            self.render()

    def throttled(self, key, **kw):
        """Update without redrawing more than ~4 times a second (for streaming)."""
        self.state['nodes'][key].update(kw)
        if time.perf_counter() - self._last > 0.25:
            self.render()

    def fail_running(self):
        for n in self.state['nodes'].values():
            if n['status'] == 'running':
                n['status'] = 'failed'
        self.render()

    def snapshot(self):
        return copy.deepcopy(self.state)

    def render(self):
        self._last = time.perf_counter()
        self.ph.markdown(to_html(self.state), unsafe_allow_html=True)


def _e(s):
    return html.escape(str(s))


def _cut(s, n):
    s = ' · '.join(str(s).split('\n'))
    return s if len(s) <= n else s[:n - 1] + '…'


def icon(name, size=20, extra=''):
    return (f'<svg viewBox="0 0 20 20" width="{size}" height="{size}" fill="none" stroke="currentColor" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" {extra}>{ICON_PATHS[name]}</svg>')


# ---------- flowchart geometry ----------
VW, X0, NW = 440, 18, 300          # viewBox width, node left edge, node width
CX = X0 + NW / 2                   # main spine x
LANE = 402                         # x of the "No" bypass lane
HEIGHTS = {'term': 50, 'cyl': 66, 'proc': 56, 'dia': 70}
GAP = 34


def _layout():
    pos, y = {}, 8
    for key, _s, shape, *_ in NODES:
        h = HEIGHTS[shape]
        pos[key] = (y, h)
        y += h + GAP + (8 if key == 'decide' else 0)
    return pos, y - GAP + 8


def _shape(shape, x, y, w, h, cls):
    if shape == 'term':
        return f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}"/>'
    if shape == 'proc':
        return (f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/>'
                f'<path class="{cls}" style="fill:none" d="M{x + 9} {y}V{y + h}M{x + w - 9} {y}V{y + h}"/>')
    if shape == 'cyl':
        e = 7
        return (f'<path class="{cls}" d="M{x} {y + e}A{w / 2} {e} 0 0 1 {x + w} {y + e}V{y + h - e}'
                f'A{w / 2} {e} 0 0 1 {x} {y + h - e}Z"/>'
                f'<path class="{cls}" style="fill:none" d="M{x} {y + e}A{w / 2} {e} 0 0 0 {x + w} {y + e}"/>')
    # decision diamond
    cx, cy, hw = x + w / 2, y + h / 2, 105
    return f'<polygon class="{cls}" points="{cx},{y} {cx + hw},{cy} {cx},{y + h} {cx - hw},{cy}"/>'


def _node_svg(key, n, pos):
    _k, sysk, shape, ic, title, _short, what = NODE[key]
    color = SYSTEMS[sysk][1]
    y, h = pos[key]
    st = n['status']
    tip = f"{title} — {SYSTEMS[sysk][0]}" + (f"\n{n['detail']}" if n['detail'] else '') + (f"\n{n['secs']:.3f} s" if n['secs'] is not None else '')
    o = [f'<g class="n {st}" style="color:{color}"><title>{_e(tip)}</title>']
    o.append(_shape(shape, X0, y, NW, h, 'glow" stroke="' + color))
    o.append(_shape(shape, X0, y, NW, h, 'shape" stroke="' + color))
    if shape == 'dia':
        cy = y + h / 2
        o.append(f'<text class="t1" x="{CX}" y="{cy + 1}" text-anchor="middle">{_e(title)}</text>')
        sub = n['detail'] or 'decided by LLM call 1'
        o.append(f'<text class="t2" x="{CX}" y="{cy + 15}" text-anchor="middle">{_e(_cut(sub, 30))}</text>')
        o.append('</g>')
        return ''.join(o)
    top = y + (8 if shape == 'cyl' else 0)
    ih = h - (8 if shape == 'cyl' else 0)
    icx, icy = X0 + (34 if shape != 'term' else 30), top + ih / 2
    o.append(f'<circle cx="{icx}" cy="{icy}" r="15" fill="{color}" fill-opacity=".16" stroke="{color}" stroke-opacity=".6"/>')
    o.append(f'<g class="ic" stroke="{color}" transform="translate({icx - 9} {icy - 9}) scale(.9)">{ICON_PATHS[ic]}</g>')
    tx = icx + 24
    lines = [('t1', title, 34), ('t2', what, 46)]
    if n['detail']:
        lines.append(('t3', n['detail'], 40))
    step = 14
    ty = icy - (len(lines) - 1) * step / 2 + 4
    for i, (c, txt, lim) in enumerate(lines):
        o.append(f'<text class="{c}" x="{tx}" y="{ty + i * step}">{_e(_cut(txt, lim))}</text>')
    stat = STATUS_TXT[st] + (f" {n['secs']:.2f}s" if n['secs'] is not None and st in ('done', 'failed') else '')
    o.append(f'<text class="tst" x="{X0 + NW - (16 if shape != "term" else 22)}" y="{top + (14 if shape == "cyl" else 18)}" text-anchor="end">{_e(stat)}</text>')
    o.append('</g>')
    return ''.join(o)


def _edge(d, color, cls, label=None, lx=0, ly=0, lcls=''):
    marker = f'url(#nx-a-{color[1:]})' if cls in ('passed', 'on') else 'url(#nx-a-dim)'
    stroke = f' style="stroke:{color}"' if cls in ('passed', 'on') else ''
    o = f'<path class="e {cls}"{stroke} d="{d}" marker-end="{marker}"/>'
    if label:
        o += f'<text class="el {lcls}" x="{lx}" y="{ly}">{_e(label)}</text>'
    return o


def flowchart_svg(state):
    nodes = state['nodes']
    meta = state.get('meta') or {}
    pos, H = _layout()
    branch = meta.get('branch')

    def edge_cls(target, used=True):
        st = nodes[target]['status']
        if not used:
            return 'unused'
        return 'on' if st == 'running' else ('passed' if st in ('done', 'failed', 'skipped') else '')

    o = [f'<svg class="nx-fc" viewBox="0 0 {VW} {H}" xmlns="http://www.w3.org/2000/svg"><defs>']
    for c in {s[1] for s in SYSTEMS.values()} | {'#5b5b8a'}:
        mid = 'dim' if c == '#5b5b8a' else c[1:]
        o.append(f'<marker id="nx-a-{mid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                 f'<path d="M0 0L10 5L0 10z" fill="{c}"/></marker>')
    o.append('</defs>')

    # straight spine edges: (from, to, label)
    spine = [('user', 'save_q', 'question'), ('save_q', 'load', 'conversation id'), ('load', 'search', 'question text'),
             ('search', 'plan', 'prompt: system + history + question'), ('plan', 'decide', 'JSON tool list'),
             ('answer', 'save_a', 'answer text'), ('save_a', 'reply', 'answer')]
    for a, b, lab in spine:
        ya, ha = pos[a]
        yb, _ = pos[b]
        color = SYSTEMS[NODE[b][1]][1]
        cls = edge_cls(b)
        o.append(_edge(f'M{CX} {ya + ha}V{yb - 2}', color, cls, lab, CX + 9, (ya + ha + yb) / 2 + 4, 'on' if cls == 'on' else ''))

    # decision: Yes -> tools -> answer ; No -> bypass lane -> answer
    yd, hd = pos['decide']
    yt, ht = pos['tools']
    ya, ha = pos['answer']
    tcol, lcol = SYSTEMS['target'][1], SYSTEMS['llm'][1]
    yes_used = branch != 'no'
    no_used = branch != 'yes'
    n_tools = meta.get('tools')
    yes_lab = f'Yes · {n_tools} tool{"s" if n_tools != 1 else ""}' if branch == 'yes' else 'Yes'
    cls = edge_cls('tools', yes_used) if branch else ''
    o.append(_edge(f'M{CX} {yd + hd}V{yt - 2}', tcol, cls, yes_lab, CX + 9, (yd + hd + yt) / 2 + 4, 'on' if cls in ('on', 'passed') else ''))
    cls = edge_cls('answer', yes_used) if branch == 'yes' else ('unused' if branch == 'no' else '')
    o.append(_edge(f'M{CX} {yt + ht}V{ya - 2}', lcol, cls, 'diagnostic rows', CX + 9, (yt + ht + ya) / 2 + 4, 'on' if cls == 'on' else ''))
    cls = edge_cls('answer', no_used) if branch == 'no' else ('unused' if branch == 'yes' else '')
    dy = yd + hd / 2
    o.append(_edge(f'M{CX + 105} {dy}H{LANE}V{ya + ha / 2}H{X0 + NW + 2}', lcol, cls))
    o.append(f'<text class="el {"on" if branch == "no" else ""}" x="{CX + 118}" y="{dy - 7}">No</text>')
    o.append(f'<text class="el {"on" if branch == "no" else ""}" x="{LANE - 6}" y="{(dy + ya) / 2}" text-anchor="end">history only</text>')

    for key, *_ in NODES:
        o.append(_node_svg(key, nodes[key], pos))
    o.append('</svg>')
    return ''.join(o)


def to_html(state):
    nodes = state['nodes']
    meta = state.get('meta') or {}
    timed = {k: n['secs'] for k, n in nodes.items() if n['secs'] is not None}
    total = state.get('total')
    elapsed = total if total is not None else sum(timed.values())
    llm_secs = sum(timed.get(k, 0) for k in ('plan', 'answer'))
    llm_pct = round(100 * llm_secs / elapsed) if elapsed else 0
    steps = [k for k in nodes if k != 'decide']
    finished = sum(nodes[k]['status'] in ('done', 'failed', 'skipped') for k in steps)
    running = any(n['status'] == 'running' for n in nodes.values())

    o = ['<div class="nx">']
    state_txt = 'LIVE' if running else ('IDLE' if not state.get('question') else 'COMPLETE')
    o.append(f'<div class="nx-title"><b>Agent runtime</b><span>{"● " if running else ""}{state_txt}</span></div>')
    if state.get('question'):
        o.append(f'<div class="nx-q">Request: <b>{_e(state["question"])}</b></div>')
    else:
        o.append('<div class="nx-q">Waiting for a message. Send one to watch it travel through the flowchart.</div>')

    # hero: ring = share of elapsed time spent inside Ollama, centre = elapsed seconds
    o.append('<div class="nx-hero"><div class="nx-ringwrap">'
             f'<div class="nx-ring" style="--p:{llm_pct}"></div>'
             f'<div class="nx-ringc"><b>{elapsed:.2f}s</b><small>{"total" if total is not None else "elapsed"}</small>'
             f'<small style="margin-top:3px">LLM {llm_pct}%</small></div></div><div class="nx-tiles">')
    tiles = [('clock', 'Steps', f'{finished}/{len(steps)}'),
             ('pulse', 'Diagnostics', meta.get('tools', '–')),
             ('chip', 'LLM time', f'{llm_secs:.2f}s' if llm_secs else '–'),
             ('chat', 'Answer speed', f"{meta['tok_s']} tok/s" if meta.get('tok_s') else '–')]
    o += [f'<div class="nx-tile">{icon(i, 22)}<div><small>{_e(a)}</small><b>{_e(b)}</b></div></div>' for i, a, b in tiles]
    o.append('</div></div>')

    o.append('<div class="nx-legend">')
    for name, color, host, ic in SYSTEMS.values():
        o.append(f'<span style="--c:{color}">{icon(ic, 18)}<em><b>{_e(name)}</b><br>{_e(host())}</em></span>')
    o.append('</div>')

    o.append(flowchart_svg(state))

    # timing chart: one bar per finished hop, coloured by the system that did the work
    o.append('<div class="nx-sec"><h4>Time per hop (seconds)</h4>')
    bars = [(sysk, short, timed[k]) for k, sysk, _sh, _i, _t, short, _w in NODES if k in timed]
    if bars:
        peak = max(v for *_, v in bars) or 1
        for sysk, short, v in bars:
            color = SYSTEMS[sysk][1]
            tip = f'{short} · {v:.3f} s · {SYSTEMS[sysk][0]}'
            o.append(f'<div class="nx-bar" title="{_e(tip)}" style="--c:{color}"><span class="lb">{_e(short)}</span>'
                     f'<div class="tr"><div class="fl" style="width:{max(v / peak * 100, 1):.1f}%"></div></div>'
                     f'<span class="v">{v:.2f}s</span></div>')
    else:
        o.append('<div class="nx-empty">Bars appear as each hop finishes.</div>')
    o.append('</div></div>')
    return ''.join(o)
