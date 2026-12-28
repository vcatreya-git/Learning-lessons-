#!/usr/bin/env python3
"""Put the subject tabs (Tech, Finance, ...) on the library home page.

stamp.py runs this every time, so the tabs come back after any rebuild of the home page.
Never edit the tabs in index.html by hand. To run it alone: python3 -I tools/tabs.py index.html

Adding a tab: add one line to tools/tabs.json, for example
  {"id": "wellbeing", "name": "Well-being", "subjects": ["wellbeing"]}
"subjects" are the home page's own subject ids: the section <section class="tp" id="t-wellbeing">
is subject "wellbeing". Exactly one tab says "everything else": it takes the suggested reading
path and every subject no other tab names, so a new subject is never lost.
A tab with no lessons is left out, and with only one tab left no tabs are shown.
Links open straight on a tab: .../Learning-lessons-/#finance
"""
import html, json, os, re, sys

REST = 'everything else'
MARK = re.compile(r'<!--tabs-->.*?<!--/tabs-->', re.S)
SECTION = re.compile(r'<section class="(path|tp)" id="([\w-]+)".*?</section>', re.S)
TOC = re.compile(r'(<div id="toc">)(.*?)(</div><div class="empty")', re.S)

CSS = '''
.tabs{display:flex;gap:4px;background:#1D1F48;margin:0 -24px;padding:0 24px;overflow-x:auto;scrollbar-width:none}
.tabs::-webkit-scrollbar{display:none}
.tabs button{flex:none;white-space:nowrap;display:inline-flex;align-items:center;gap:8px;min-height:46px;padding:0 18px;border:0;border-top:3px solid transparent;border-radius:8px 8px 0 0;background:none;color:#C9CBE0;font-size:16px;font-weight:700;cursor:pointer}
.tabs button:hover{color:#fff;background:rgba(255,255,255,.08)}
.tabs button[aria-selected="true"]{background:var(--bg);color:var(--ink);border-top-color:#4BCD3E}
.tabs button:focus-visible{outline:2px solid #4BCD3E;outline-offset:-4px}
.tabs .c{flex:none;font-size:12px;line-height:1;padding:4px 8px;border-radius:999px;background:rgba(255,255,255,.14);color:#fff}
.tabs [aria-selected="true"] .c{background:#1E7A34}
@media (max-width:700px){.tabs{margin:0 -14px;padding:0 14px}}
'''

JS = '''(()=>{
const main=document.getElementById('top'),bar=document.getElementById('tabs'),tabs=[...bar.children],ids=tabs.map(t=>t.dataset.t),KEY='lib-tab';
const box=()=>document.getElementById('q'),searching=()=>{const q=box();return !!(q&&q.value.trim())};
const target=()=>{let h='';try{h=decodeURIComponent(location.hash.slice(1))}catch(e){}return h&&document.getElementById(h)};
const fromHash=()=>{const h=location.hash.slice(1);if(ids.includes(h))return h;const el=target(),p=el&&el.closest('.tabp');return p?p.id.slice(4):''};
let cur='';try{cur=localStorage.getItem(KEY)||''}catch(e){}
cur=fromHash()||(ids.includes(cur)?cur:ids[0]);
// A search looks through every tab, so no tab is selected while it runs
const draw=()=>{const s=searching(),note=document.getElementById('alltabs');
if(s)main.removeAttribute('data-tab');else main.setAttribute('data-tab',cur);
tabs.forEach(t=>{const on=t.dataset.t===cur;t.setAttribute('aria-selected',on&&!s);t.tabIndex=on?0:-1});if(note)note.hidden=!s};
const pick=id=>{cur=id;try{localStorage.setItem(KEY,id)}catch(e){}try{history.replaceState(null,'','#'+id)}catch(e){}
const q=box();if(q&&q.value){q.value='';q.dispatchEvent(new Event('input',{bubbles:true}))}draw();
const t=tabs[ids.indexOf(id)];if(t.scrollIntoView)t.scrollIntoView({block:'nearest',inline:'nearest'})};
const follow=()=>{const id=fromHash();if(id)cur=id;draw();const el=target();if(id&&el&&el.scrollIntoView)el.scrollIntoView()};
bar.addEventListener('click',e=>{const t=e.target.closest('button');if(t)pick(t.dataset.t)});
bar.addEventListener('keydown',e=>{const n=tabs.length,i=tabs.indexOf(document.activeElement);if(i<0)return;
const j={ArrowRight:(i+1)%n,ArrowLeft:(i+n-1)%n,Home:0,End:n-1}[e.key];if(j===undefined)return;e.preventDefault();pick(ids[j]);tabs[j].focus()});
['input','click','keydown'].forEach(k=>document.addEventListener(k,draw));
addEventListener('hashchange',follow);addEventListener('pageshow',draw);document.addEventListener('DOMContentLoaded',follow);
bar.hidden=false;draw()})()'''


def block(s):
    return '<!--tabs-->' + s + '<!--/tabs-->'


def config():
    here = os.path.dirname(os.path.abspath(__file__))
    tabs = json.load(open(os.path.join(here, 'tabs.json'), encoding='utf-8'))['tabs']
    ids = [t['id'] for t in tabs]
    assert all(re.fullmatch(r'[a-z][a-z0-9-]*', i) for i in ids) and len(set(ids)) == len(ids), 'tabs.json: bad or repeated tab id'
    assert sum(t['subjects'] == REST for t in tabs) == 1, 'tabs.json: exactly one tab must say "%s"' % REST
    named = [s for t in tabs if t['subjects'] != REST for s in t['subjects']]
    assert len(set(named)) == len(named), 'tabs.json: a subject is in two tabs'
    return tabs


def put(page, tabs=None):
    tabs = tabs or config()
    page = MARK.sub('', page)
    m = TOC.search(page)
    assert m, 'home page contents not found'
    parts = [(s.group(1), s.group(2), s.group(0)) for s in SECTION.finditer(m.group(2))]
    assert ''.join(p[2] for p in parts) == m.group(2).strip(), 'something on the home page is outside a section'
    owner = {'t-' + s: t['id'] for t in tabs if t['subjects'] != REST for s in t['subjects']}
    rest = next(t['id'] for t in tabs if t['subjects'] == REST)
    held = {t['id']: [] for t in tabs}
    for kind, sid, text in parts:
        held[rest if kind == 'path' else owner.get(sid, rest)].append(text)
    count = {i: sum(x.count('<li class="pk') for x in v) for i, v in held.items()}
    shown = [t for t in tabs if count[t['id']]]
    if len(shown) < 2:
        return page
    body = ''.join(block('<div class="tabp" role="tabpanel" id="tab-%s" aria-labelledby="tabb-%s">' % (t['id'], t['id']))
                   + ''.join(held[t['id']]) + block('</div>') for t in shown)
    page = page[:m.start(2)] + body + page[m.end(2):]
    hide = ''.join('.hm[data-tab="%s"] .tabp:not(#tab-%s){display:none}\n' % (t['id'], t['id']) for t in shown)
    bar = '<div class="tabs" id="tabs" role="tablist" aria-label="Subjects" hidden>' + ''.join(
        '<button type="button" role="tab" id="tabb-%s" data-t="%s" aria-controls="tab-%s">%s<span class="c" aria-label="%d %s">%d</span></button>'
        % (t['id'], t['id'], t['id'], html.escape(t['name']), count[t['id']], 'lesson' if count[t['id']] == 1 else 'lessons', count[t['id']])
        for t in shown) + '</div>'
    note = '<p class="cnt" id="alltabs" hidden>Searching every tab.</p>'
    for pat, new in ((r'</head>', block('<style>' + CSS + hide + '</style>') + '</head>'),
                     (r'</header>', '</header>' + block(bar + '<script>' + JS + '</script>')),
                     (r'<div id="toc">', block(note) + '<div id="toc">')):
        assert page.count(pat) == 1, 'home page: expected one ' + pat
        page = page.replace(pat, new)
    return page


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding='utf-8', newline='') as f:
        s = f.read()
    with open(sys.argv[1], 'w', encoding='utf-8', newline='') as f:
        f.write(put(s))
