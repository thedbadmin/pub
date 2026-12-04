"""Deep-space glass theme for the Streamlit app: page CSS, hero banner and quick-action cards."""
import html
import os

# Quick-action cards under the hero: key, material icon (inline SVG), title, subtitle, question sent to the agent
CARDS = [
    ('full',  'pulse',  'Full health check',      'All 8 live diagnostics on the target', 'Perform a full database health check'),
    ('locks', 'lock',   'Locks & slow queries',   'Blocking sessions, long runners',      'Are there any blocking locks or long running queries right now?'),
    ('hist',  'clock',  'Compare with history',   'What changed since earlier checks',    'Compare the latest health check results with previous checks and summarise what changed.'),
]

# Chips pinned under the chat input: label, material icon, question
CHIPS = [
    ('Connections', ':material/lan:',          'How many connections are in use compared to max_connections?'),
    ('Cache hit',   ':material/speed:',        'What is the cache hit ratio for each database?'),
    ('Replication', ':material/sync_alt:',     'What is the current replication status and lag?'),
    ('DB size',     ':material/database:',     'How large is each database?'),
]

_ICONS = {
    'pulse': '<path d="M2 12h4l2.5-6 5 12 2.5-6H22"/>',
    'lock':  '<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    'arrow': '<path d="M9.5 6l6 6-6 6"/>',
}


def _svg(name, size=24):
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{_ICONS[name]}</svg>')


CSS = """
<style>
:root{--g1:#7c3aed;--g2:#4f46e5;--g3:#22d3ee;--glass:rgba(22,18,58,.55);--edge:rgba(167,139,250,.32);--tx:#ececf8;--tx2:#a5a3c9}
/* ---------- page background: deep space with stars ---------- */
[data-testid="stApp"]{background:
  radial-gradient(1.5px 1.5px at 12% 18%,#fff8 50%,transparent 51%),radial-gradient(1px 1px at 72% 12%,#fff9 50%,transparent 51%),
  radial-gradient(1.2px 1.2px at 40% 66%,#fff6 50%,transparent 51%),radial-gradient(1px 1px at 88% 52%,#fff7 50%,transparent 51%),
  radial-gradient(1.4px 1.4px at 22% 88%,#c4b5fd 50%,transparent 51%),radial-gradient(1px 1px at 60% 34%,#fff5 50%,transparent 51%),
  radial-gradient(60% 45% at 78% 0%,rgba(124,58,237,.35),transparent 70%),
  radial-gradient(50% 40% at 0% 100%,rgba(37,99,235,.28),transparent 70%),
  radial-gradient(40% 35% at 100% 100%,rgba(168,85,247,.22),transparent 70%),#07061a;background-attachment:fixed}
[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:2.2rem;max-width:1500px}
/* ---------- sidebar = glass nav rail ---------- */
[data-testid="stSidebar"]{background:linear-gradient(180deg,rgba(26,20,70,.82),rgba(10,8,32,.9));border-right:1px solid var(--edge);box-shadow:8px 0 40px rgba(124,58,237,.18);backdrop-filter:blur(14px)}
[data-testid="stSidebar"] .stButton button{width:100%;justify-content:flex-start}
.brand{display:flex;align-items:center;gap:12px;margin:-.5rem 0 1.2rem}
.brand .mini-orb{width:42px;height:42px;flex:none}
.brand b{display:block;font-size:1.05rem;letter-spacing:.32em;color:#fff}
.brand small{font-size:.6rem;letter-spacing:.28em;color:var(--tx2)}
.nav-h{font-size:.66rem;letter-spacing:.14em;text-transform:uppercase;color:var(--tx2);margin:1.1rem 0 .3rem}
/* ---------- generic glass surfaces ---------- */
.stButton button,[data-testid="stBaseButton-secondary"]{background:rgba(255,255,255,.05);border:1px solid var(--edge);border-radius:999px;color:var(--tx);backdrop-filter:blur(8px);transition:all .18s}
.stButton button:hover{border-color:#a78bfa;box-shadow:0 0 18px rgba(167,139,250,.45);color:#fff}
[data-testid="stExpander"] details,[data-testid="stExpander"]{background:var(--glass);border:1px solid var(--edge)!important;border-radius:16px;backdrop-filter:blur(10px)}
[data-testid="stMetric"]{background:rgba(255,255,255,.04);border:1px solid var(--edge);border-radius:14px;padding:10px 14px}
[data-testid="stSelectbox"] div[data-baseweb="select"]>div,[data-testid="stMultiSelect"] div[data-baseweb="select"]>div{background:rgba(255,255,255,.05);border-color:var(--edge);border-radius:12px}
/* ---------- hero ---------- */
.hero{position:relative;display:grid;grid-template-columns:minmax(220px,330px) 1fr;align-items:center;gap:8px 28px;padding:8px 26px 4px;border-radius:26px;overflow:hidden;
  background:radial-gradient(70% 90% at 22% 40%,rgba(99,102,241,.28),transparent 70%),linear-gradient(135deg,rgba(30,22,80,.55),rgba(8,8,28,.35));border:1px solid var(--edge);box-shadow:0 0 50px rgba(124,58,237,.18) inset}
.scene{position:relative;height:225px}
.orb{position:absolute;left:50%;top:14px;width:168px;height:168px;margin-left:-84px;border-radius:50%;
  background:radial-gradient(circle at 32% 28%,rgba(255,255,255,.85) 0,rgba(255,255,255,.15) 9%,transparent 22%),
  radial-gradient(circle at 70% 75%,rgba(34,211,238,.55),transparent 45%),radial-gradient(circle at 50% 50%,#6d28d9 0,#312e81 60%,#1e1b4b 100%);
  box-shadow:0 0 40px rgba(139,92,246,.8),0 0 90px rgba(59,130,246,.45),inset 0 0 40px rgba(196,181,253,.6);animation:float 6s ease-in-out infinite;overflow:hidden}
.orb:before{content:'';position:absolute;inset:-30%;background:conic-gradient(from 0deg,transparent 0 20%,rgba(56,189,248,.75) 28%,transparent 40% 55%,rgba(217,70,239,.7) 65%,transparent 78%);filter:blur(14px);animation:spin 9s linear infinite;mix-blend-mode:screen}
.orb:after{content:'';position:absolute;inset:0;border-radius:50%;border:1.5px solid rgba(255,255,255,.35)}
.ring{position:absolute;left:50%;top:94px;width:280px;height:60px;margin-left:-140px;border-radius:50%;border:1.5px solid rgba(167,139,250,.55);transform:rotate(-12deg);box-shadow:0 0 14px rgba(167,139,250,.5)}
.pad{position:absolute;left:50%;bottom:6px;width:250px;height:40px;margin-left:-125px;border-radius:50%;
  background:radial-gradient(closest-side,rgba(165,180,252,.9),rgba(99,102,241,.35) 60%,transparent);box-shadow:0 0 30px rgba(129,140,248,.8)}
.bub{position:absolute;border-radius:50%;background:radial-gradient(circle at 30% 30%,#fff,#a78bfa 40%,#4c1d95);box-shadow:0 0 12px #a78bfa;animation:float 5s ease-in-out infinite}
.hello{font-family:Georgia,'Times New Roman',serif;line-height:1.05}
.hello small{display:block;font-size:1.5rem;color:#d8d4ff}
.hello b{display:block;font-size:3rem;font-weight:500;color:#fff;text-shadow:0 0 24px rgba(167,139,250,.55)}
.hello b i{font-style:normal;color:#c4b5fd;font-size:1.4rem;vertical-align:super;margin-left:8px}
.sub{color:#cfcaf5;font-size:1.05rem;margin:8px 0 14px}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{display:inline-flex;align-items:center;gap:7px;font-size:.74rem;padding:5px 11px;border-radius:999px;background:rgba(255,255,255,.05);border:1px solid var(--edge);color:var(--tx2)}
.chip b{color:var(--tx);font-weight:600}
.chip i{width:7px;height:7px;border-radius:50%;background:var(--c);box-shadow:0 0 8px var(--c)}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
@keyframes spin{to{transform:rotate(360deg)}}
/* ---------- quick-action cards (HTML card + invisible button on top) ---------- */
[class*="st-key-qa_"]{position:relative}
[class*="st-key-qa_"] .stButton{position:absolute;inset:0;z-index:2}
[class*="st-key-qa_"] .stButton button{width:100%;height:100%;opacity:0;border-radius:20px}
.qcard{height:112px;border-radius:20px;padding:16px 18px;background:linear-gradient(150deg,rgba(76,29,149,.38),rgba(17,16,50,.6));border:1px solid var(--edge);
  box-shadow:0 0 22px rgba(124,58,237,.22);backdrop-filter:blur(10px);display:grid;grid-template-columns:1fr auto;transition:all .18s}
.qcard .ic{color:#c4b5fd;filter:drop-shadow(0 0 6px #a78bfa)}
.qcard .go{width:30px;height:30px;border-radius:50%;display:grid;place-items:center;border:1px solid var(--edge);color:#ddd6fe}
.qcard b{grid-column:1/3;font-size:1rem;color:#fff;margin-top:6px}
.qcard small{grid-column:1/3;color:var(--tx2);font-size:.8rem}
[class*="st-key-qa_"]:hover .qcard{border-color:#a78bfa;box-shadow:0 0 30px rgba(167,139,250,.55);transform:translateY(-2px)}
/* ---------- chat bubbles ---------- */
[data-testid="stChatMessage"]{background:linear-gradient(160deg,rgba(40,32,100,.5),rgba(14,12,40,.55));border:1px solid var(--edge);border-radius:22px;padding:14px 18px;width:90%;margin:8px auto 8px 0;
  box-shadow:0 0 24px rgba(99,102,241,.16);backdrop-filter:blur(10px)}
[data-testid="stChatMessage"]:has([aria-label="Chat message from user"]){flex-direction:row-reverse;width:84%;margin:8px 0 8px auto;
  background:linear-gradient(135deg,rgba(124,58,237,.55),rgba(79,70,229,.35));border-color:rgba(196,181,253,.45)}
[data-testid="stChatMessage"] [data-testid^="stChatMessageAvatar"]{border-radius:50%;width:40px;height:40px;color:#fff;border:none}
[data-testid="stChatMessage"]:has([aria-label="Chat message from assistant"]) [data-testid^="stChatMessageAvatar"]{background:radial-gradient(circle at 32% 28%,#fff9 0,transparent 25%),radial-gradient(circle at 70% 75%,#22d3eeaa,transparent 50%),radial-gradient(#6d28d9,#1e1b4b);box-shadow:0 0 16px rgba(139,92,246,.9)}
[data-testid="stChatMessage"]:has([aria-label="Chat message from user"]) [data-testid^="stChatMessageAvatar"]{background:linear-gradient(135deg,#a78bfa,#6366f1);box-shadow:0 0 14px rgba(167,139,250,.7)}
.msg-time{font-size:.68rem;color:var(--tx2);margin-top:4px;text-align:right}
/* ---------- thinking pill ---------- */
.think{display:inline-flex;align-items:center;gap:6px;padding:8px 16px;border-radius:999px;border:1px solid rgba(34,211,238,.45);background:rgba(34,211,238,.06);box-shadow:0 0 18px rgba(34,211,238,.25);color:var(--tx);font-size:.85rem}
.think i{width:7px;height:7px;border-radius:50%;background:#c4b5fd;animation:blink 1.2s infinite}
.think i:nth-child(2){animation-delay:.2s}.think i:nth-child(3){animation-delay:.4s;margin-right:6px}
.think small{color:var(--tx2);margin-left:6px}
@keyframes blink{0%,100%{opacity:.25;transform:translateY(0)}40%{opacity:1;transform:translateY(-3px)}}
/* ---------- bottom input bar ---------- */
[data-testid="stBottom"]>div,[data-testid="stBottomBlockContainer"]{background:transparent}
[data-testid="stBottom"]{background:linear-gradient(0deg,#07061a 55%,transparent)}
[data-testid="stChatInput"]{border-radius:999px!important;background:rgba(22,18,58,.8)!important;border:1px solid var(--edge)!important;box-shadow:0 0 28px rgba(124,58,237,.35);backdrop-filter:blur(12px)}
[data-testid="stChatInput"] textarea{color:var(--tx)}
[data-testid="stChatInput"]>div,[data-testid="stChatInput"] [data-baseweb]{border-radius:999px!important;background:transparent!important;border:none!important}
[data-testid="stChatInputSubmitButton"]{border-radius:999px!important;background:linear-gradient(135deg,#a78bfa,#6366f1 60%,#22d3ee)!important;color:#fff!important;box-shadow:0 0 16px rgba(167,139,250,.8);min-width:44px}
[class*="st-key-listen_"] button{font-size:.75rem;min-height:28px;padding:0 12px;margin-top:4px;border-color:rgba(34,211,238,.45);background:rgba(34,211,238,.07)}
[class*="st-key-listen_"] button:hover{box-shadow:0 0 16px rgba(34,211,238,.55);border-color:#22d3ee}
[data-testid="stAudio"]{color-scheme:dark;margin-top:6px;border-radius:999px;box-shadow:0 0 18px rgba(34,211,238,.3)}
[class*="st-key-chip_"] button{font-size:.8rem;padding:2px 14px;min-height:34px;width:100%}
</style>
"""


def hero_html():
    status = [
        ('#a78bfa', 'Ollama', os.getenv('OLLAMA_MODEL') or '–'),
        ('#e24d8b', 'Memory', f"{os.getenv('MEMORY_HOST')} / {os.getenv('MEMORY_DB')}"),
        ('#00a888', 'Target', f"{os.getenv('TARGET_HOST')} / {os.getenv('TARGET_DB')}"),
    ]
    chips = ''.join(f'<span class="chip" style="--c:{c}"><i></i>{html.escape(k)} <b>{html.escape(v)}</b></span>' for c, k, v in status)
    bubbles = ''.join(f'<span class="bub" style="left:{x}%;top:{y}px;width:{s}px;height:{s}px;animation-delay:{d}s"></span>'
                      for x, y, s, d in [(12, 40, 16, 0), (80, 22, 22, 1.2), (86, 150, 14, 2), (6, 150, 11, .6)])
    return (f'<div class="hero"><div class="scene"><div class="pad"></div><div class="ring"></div><div class="orb"></div>{bubbles}</div>'
            '<div><div class="hello"><small>Hello,</small><b>DBA<i>✦</i></b></div>'
            '<div class="sub">How can I help with your PostgreSQL databases today?</div>'
            f'<div class="chips">{chips}</div></div></div>')


def card_html(icon, title, sub):
    return (f'<div class="qcard"><span class="ic">{_svg(icon, 26)}</span><span class="go">{_svg("arrow", 16)}</span>'
            f'<b>{html.escape(title)}</b><small>{html.escape(sub)}</small></div>')


BRAND = ('<div class="brand"><svg class="mini-orb" viewBox="0 0 42 42"><defs><radialGradient id="mo" cx="35%" cy="30%">'
         '<stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#a78bfa"/><stop offset=".7" stop-color="#4c1d95"/>'
         '<stop offset="1" stop-color="#1e1b4b"/></radialGradient></defs><circle cx="21" cy="21" r="18" fill="url(#mo)"/>'
         '<ellipse cx="21" cy="21" rx="20" ry="6" fill="none" stroke="#c4b5fd" stroke-opacity=".7" transform="rotate(-18 21 21)"/></svg>'
         '<div><b>PG&nbsp;HEALTH</b><small>YOUR DBA COMPANION</small></div></div>')
