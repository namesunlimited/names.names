#!/usr/bin/env python3
"""Run: python3 build.py   -> writes the finished site into ./site
Names go in data/<country>/<category>.txt, one per line:  Name | meaning | origin
Pages with no data file show dummy names and stay noindex until you add real ones.
Optional content/<country>/<category>.meta: title / description / h1 lines (keywords).
Your own text goes in content/<country>/<category>.html (optional, shown under the list)
and content/<country>/index.html (optional, shown on the country hub)."""
import os, re, shutil, html

SITE = "Random Name List"
BASE = "https://random-name-list.netlify.app"
ADSENSE_ID = ""   # e.g. "ca-pub-1234567890123456" once AdSense approves you
GA_ID = ""        # e.g. "G-XXXXXXXXXX" for Google Analytics
MIN_INDEX = 25                # pages with fewer names get noindex until you fill them

BASIC = [("boy-names", "Boy Names"), ("girl-names", "Girl Names"), ("random-names", "Random Names")]
LAST = ("last-names", "Last Names")
COUNTRIES = {
    "united-states": ("United States", "American", [LAST, ("unisex-names", "Unisex Names")]),
    "united-kingdom": ("United Kingdom", "British", [LAST]),
    "canada": ("Canada", "Canadian", [LAST]),
    "australia": ("Australia", "Australian", [LAST, ("nicknames", "Nicknames")]),
    "india": ("India", "Indian", [LAST, ("hindu-names", "Hindu Names"), ("muslim-names", "Muslim Names"), ("sikh-names", "Sikh Names")]),
    "philippines": ("Philippines", "Filipino", [("nicknames", "Nicknames"), LAST]),
    "malaysia": ("Malaysia", "Malaysian", [("malay-names", "Malay Names"), ("chinese-names", "Chinese Names"), ("indian-names", "Indian Names")]),
    "singapore": ("Singapore", "Singaporean", [("chinese-names", "Chinese Names"), ("malay-names", "Malay Names"), ("indian-names", "Indian Names"), LAST]),
    # Tier 2: Europe
    "germany": ("Germany", "German", [LAST]),
    "france": ("France", "French", [LAST]),
    "italy": ("Italy", "Italian", [LAST]),
    "sweden": ("Sweden", "Swedish", [LAST]),
    "belgium": ("Belgium", "Belgian", [LAST]),
    "poland": ("Poland", "Polish", [LAST]),
    "czech-republic": ("Czech Republic", "Czech", [LAST]),
    # Tier 3: Asia, Middle East, Americas
    "china": ("China", "Chinese", [LAST]),
    "taiwan": ("Taiwan", "Taiwanese", [LAST]),
    "south-korea": ("South Korea", "Korean", [LAST]),
    "thailand": ("Thailand", "Thai", [("nicknames", "Nicknames"), LAST]),
    "vietnam": ("Vietnam", "Vietnamese", [LAST]),
    "turkey": ("Turkey", "Turkish", [LAST]),
    "saudi-arabia": ("Saudi Arabia", "Saudi", [LAST]),
    "egypt": ("Egypt", "Egyptian", [LAST]),
    "iran": ("Iran", "Iranian", [LAST]),
    "morocco": ("Morocco", "Moroccan", [LAST]),
    "uzbekistan": ("Uzbekistan", "Uzbek", [LAST]),
    "brazil": ("Brazil", "Brazilian", [LAST, ("nicknames", "Nicknames")]),
    "mexico": ("Mexico", "Mexican", [LAST]),
}

CSS = """
:root{--bg:#fbfaff;--ink:#1d1b2e;--mut:#6b6880;--line:#e8e5f5;--soft:#f3f1fc;--acc:#6d4aff;--grad:linear-gradient(135deg,#6d4aff 0%,#b04bff 50%,#ff5fa2 100%);--h:260}
@media(prefers-color-scheme:dark){:root{--bg:#12111c;--ink:#f1effc;--mut:#a9a6c4;--line:#2b2942;--soft:#1b1a2c;--acc:#a18bff}
.card{background:linear-gradient(160deg,hsl(var(--h) 38% 17%),var(--bg) 75%)!important}
.av{background:hsl(var(--h) 35% 22%)!important;color:hsl(var(--h) 85% 82%)!important}
#pick{background:hsl(var(--h) 35% 20%)!important;color:#fff!important}
.copy th{background:hsl(var(--h) 30% 20%)!important}}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:inherit;text-decoration:none}a:focus-visible,button:focus-visible,input:focus-visible,textarea:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.w{max-width:1000px;margin:0 auto;padding:0 20px}
header{position:relative;border-bottom:1px solid var(--line)}header::before{content:"";position:absolute;inset:0 0 auto 0;height:4px;background:var(--grad)}
header .w{display:flex;justify-content:space-between;align-items:center;height:66px}
.logo{display:flex;align-items:center;gap:10px;font-weight:800;font-size:19px;letter-spacing:-.02em}
.mark{width:32px;height:32px;border-radius:10px;background:var(--grad);color:#fff;display:grid;place-items:center;font-size:16px}
nav a{color:var(--mut);margin-left:20px;font-size:15px;font-weight:500}nav a:hover{color:var(--acc)}
.crumbs{color:var(--mut);font-size:14px;margin:26px 0 6px}.crumbs a:hover{color:var(--acc)}
h1{font-size:clamp(28px,5vw,42px);line-height:1.15;letter-spacing:-.03em;margin:6px 0 10px}
.lead{color:var(--mut);max-width:60ch;margin:0 0 26px}
.banner,.hero{position:relative;overflow:hidden;color:#fff;border-radius:24px;margin:26px 0 30px;padding:30px 32px;background:linear-gradient(135deg,hsl(var(--h) 70% 36%),hsl(calc(var(--h) + 30) 72% 43%))}
.hero{background:var(--grad);padding:54px 36px}
.banner::after,.hero::after{content:"";position:absolute;right:-70px;top:-70px;width:280px;height:280px;border-radius:50%;background:rgba(255,255,255,.13)}
.banner::before,.hero::before{content:"";position:absolute;right:90px;bottom:-90px;width:200px;height:200px;border-radius:50%;background:rgba(255,255,255,.09)}
.banner h1,.hero h1{color:#fff;margin:4px 0 10px;position:relative}.banner .lead,.hero .lead{color:rgba(255,255,255,.93);margin:0;position:relative}
.banner .crumbs{color:rgba(255,255,255,.85);margin:0 0 4px;position:relative}.banner .crumbs a:hover{color:#fff;text-decoration:underline}
.chips{display:flex;gap:10px;flex-wrap:wrap;margin-top:24px;position:relative}.chips span{background:rgba(255,255,255,.2);border:1px solid rgba(255,255,255,.35);padding:6px 14px;border-radius:999px;font-size:14px;font-weight:600}
.sec{font-size:24px;letter-spacing:-.02em;margin:34px 0 16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px;margin:0 0 40px}
.card{display:flex;flex-direction:column;gap:2px;border:1px solid var(--line);border-radius:18px;padding:18px;background:linear-gradient(160deg,hsl(var(--h) 90% 96%),var(--bg) 72%);transition:transform .15s,box-shadow .15s,border-color .15s}
.card:hover{transform:translateY(-3px);box-shadow:0 10px 26px hsl(var(--h) 70% 50%/.22);border-color:hsl(var(--h) 70% 58%)}
.ico{width:44px;height:44px;border-radius:14px;display:grid;place-items:center;font-style:normal;font-weight:800;font-size:21px;color:#fff;background:linear-gradient(135deg,hsl(var(--h) 75% 50%),hsl(calc(var(--h) + 40) 80% 56%));margin-bottom:10px}
.card b{font-size:17px}.card span{color:var(--mut);font-size:14px}
.tools{padding:12px 0;border-bottom:1px solid var(--line)}.opts{margin-top:12px}.lab{font-weight:600;font-size:14px;color:var(--mut)}.msg{color:var(--acc);font-size:14px;font-weight:600}
.cnt{display:flex;gap:6px;flex-wrap:wrap}.cnt button{border:1px solid var(--line);background:none;color:var(--mut);border-radius:999px;padding:5px 14px;font:inherit;font-size:14px;cursor:pointer}.cnt button:hover{border-color:var(--acc);color:var(--acc)}.cnt button[aria-pressed=true]{background:var(--grad);border-color:transparent;color:#fff}.btn.alt{padding:8px 16px;font-size:14px}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
input[type=search]{flex:1;min-width:200px;border:1px solid var(--line);background:var(--soft);color:var(--ink);border-radius:999px;padding:11px 18px;font:inherit}input[type=search]:focus{border-color:var(--acc)}
.btn{border:0;background:var(--grad);color:#fff;border-radius:999px;padding:11px 22px;font:inherit;font-weight:700;cursor:pointer;transition:filter .15s}.btn:hover{filter:brightness(1.08)}
.btn.alt{background:var(--soft);color:var(--ink);border:1px solid var(--line)}.btn.alt:hover{border-color:var(--acc);filter:none}
.az{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}.az button{border:1px solid var(--line);background:none;color:var(--mut);border-radius:10px;min-width:32px;height:32px;cursor:pointer;font:inherit;font-size:14px}.az button:hover{border-color:var(--acc);color:var(--acc)}
.az button[aria-pressed=true]{background:var(--grad);border-color:transparent;color:#fff}
#pick{display:none;margin:18px 0 0;padding:16px 18px;border-radius:16px;background:linear-gradient(135deg,hsl(var(--h) 90% 94%),hsl(calc(var(--h) + 40) 90% 92%));color:#1d1b2e;font-size:20px}#pick small{display:block;color:var(--mut);font-size:14px;font-weight:400}#pick li,#pick .av{display:inline-grid}
#count{color:var(--mut);font-size:14px;margin:18px 0 8px}
ul#list{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:0 28px}
#list li{display:flex;gap:12px;align-items:center;padding:10px 0;border-bottom:1px solid var(--line);cursor:pointer}
.av{flex:none;width:36px;height:36px;border-radius:50%;display:grid;place-items:center;font-weight:700;font-size:15px;background:hsl(var(--h) 85% 92%);color:hsl(var(--h) 60% 32%);transition:background .15s}
#list li:hover .av{background:hsl(var(--h) 75% 50%)!important;color:#fff!important}#list li:hover b{color:var(--acc)}
#list b{font-size:17px}#list small{display:block;color:var(--mut);font-size:14px;line-height:1.35}#list li[hidden]{display:none}
.more{display:block;margin:26px auto}.ad{margin:10px 0}
.copy{margin:40px 0}.copy h2{font-size:24px;letter-spacing:-.02em;border-left:5px solid hsl(var(--h) 75% 55%);padding-left:12px;margin:36px 0 12px}.copy p,.copy li{max-width:72ch}
.copy table{display:block;overflow-x:auto;max-width:100%;border-collapse:collapse;font-size:15px;margin:16px 0}.copy th,.copy td{border:1px solid var(--line);padding:8px 12px;text-align:left;vertical-align:top}.copy th{background:hsl(var(--h) 85% 94%)}.copy h3{font-size:19px;margin:22px 0 6px}
.copy a{color:var(--acc);text-decoration:underline}
footer{margin-top:60px;background:var(--soft);border-top:1px solid var(--line);padding:28px 0;color:var(--mut);font-size:14px}footer a{margin-left:18px}footer a:hover{color:var(--acc)}
.form label{display:block;margin:16px 0 6px;font-weight:600}.form input,.form textarea{width:100%;border:1px solid var(--line);background:var(--soft);color:var(--ink);border-radius:12px;padding:11px 14px;font:inherit}.form textarea{min-height:140px}.form .btn{margin-top:18px}
.empty{padding:30px;border:1px dashed var(--line);border-radius:14px;color:var(--mut);background:var(--soft)}
"""

JS = """
const ul=document.getElementById('list'),orig=[...ul.children],q=document.getElementById('q'),c=document.getElementById('count'),p=document.getElementById('pick'),msg=document.getElementById('msg');
let a='',n=orig.length>100?100:Infinity,order=[...orig];
const btns=[...document.querySelectorAll('.cnt button')];
function mark(){btns.forEach(b=>{const v=b.dataset.n==='all'?Infinity:+b.dataset.n;b.setAttribute('aria-pressed',String(v===n))})}
function f(){const s=q.value.trim().toLowerCase();let t=0;
order.forEach(li=>{const ok=li.dataset.n.includes(s)&&(!a||li.dataset.n[0]===a);if(ok)t++;li.hidden=!(ok&&t<=n)});
c.textContent='Showing '+Math.min(t,n).toLocaleString()+' of '+t.toLocaleString()+' names';mark()}
q.oninput=f;
btns.forEach(b=>b.onclick=()=>{n=b.dataset.n==='all'?Infinity:+b.dataset.n;f()});
document.querySelectorAll('.az button').forEach(b=>b.onclick=()=>{const on=b.getAttribute('aria-pressed')==='true';
document.querySelectorAll('.az button').forEach(x=>x.setAttribute('aria-pressed','false'));
a=on?'':b.dataset.l;b.setAttribute('aria-pressed',String(!on));f()});
function put(){order.forEach(li=>ul.appendChild(li))}
document.getElementById('shuf').onclick=()=>{for(let i=order.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[order[i],order[j]]=[order[j],order[i]]}put();f()};
document.getElementById('srt').onclick=()=>{order=[...orig];put();f()};
function vis(){return order.filter(li=>!li.hidden).map(li=>li.querySelector('b').textContent)}
function say(t){msg.textContent=t;setTimeout(()=>msg.textContent='',2600)}
document.getElementById('cp').onclick=()=>{const v=vis(),txt=v.join('\\n'),done=()=>say('Copied '+v.length.toLocaleString()+' names');
(navigator.clipboard?navigator.clipboard.writeText(txt):Promise.reject()).then(done).catch(()=>{const t=document.createElement('textarea');t.value=txt;document.body.appendChild(t);t.select();document.execCommand('copy');t.remove();done()})};
document.getElementById('dl').onclick=()=>{const v=vis(),u=URL.createObjectURL(new Blob([v.join('\\n')],{type:'text/plain'})),l=document.createElement('a');
l.href=u;l.download='random-name-list'+location.pathname.replace(/\\//g,'-').replace(/-$/,'')+'.txt';document.body.appendChild(l);l.click();l.remove();URL.revokeObjectURL(u);say('Downloaded '+v.length.toLocaleString()+' names')};
document.getElementById('rnd').onclick=()=>{const li=orig[Math.floor(Math.random()*orig.length)];p.style.display='block';p.innerHTML=li.innerHTML};
orig.forEach(li=>li.onclick=()=>{navigator.clipboard&&navigator.clipboard.writeText(li.querySelector('b').textContent)});
f();
"""

def read_names(country, cat):
    path = os.path.join("data", country, cat + ".txt")
    out, seen = [], set()
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            parts = [x.strip() for x in line.split("|")]
            if parts[0] and not parts[0].startswith("#") and parts[0].lower() not in seen:
                seen.add(parts[0].lower())
                out.append((parts[0], parts[1] if len(parts) > 1 else "", parts[2] if len(parts) > 2 else ""))
    return sorted(out, key=lambda x: x[0].lower())

def fix_hue(h):
    """Skip the muddy brown and olive hues (30 to 125 degrees) so every banner looks fresh."""
    h %= 360
    return h + 110 if 30 <= h < 125 else h

CAT_ICON = {"boy-names": "👦", "girl-names": "👧", "random-names": "🎲", "last-names": "🏷️", "unisex-names": "🌈", "nicknames": "😄"}
CAT_HUE = {"boy-names": 0, "girl-names": 70, "random-names": 150, "last-names": 220, "unisex-names": 300, "nicknames": 40}
HEAD_SCRIPTS = ""
if ADSENSE_ID:
    HEAD_SCRIPTS += "<style>.ad{min-height:100px;margin:28px 0}</style>"
if ADSENSE_ID:
    HEAD_SCRIPTS += f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_ID}" crossorigin="anonymous"></script>'
if GA_ID:
    HEAD_SCRIPTS += f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","{GA_ID}");</script>'

EXTRA = [
 ("about", "About", "Learn what this site is and how to use it.", f"""<h1>About {SITE}</h1><div class="copy"><p>{SITE} is a directory of names organized by country. Pick a country, then browse boy names, girl names, random full names, surnames and selected cultural categories such as nicknames or community-based names.</p><h2>What you will find</h2><ul><li>Name lists you can search, filter by letter and copy.</li><li>Short guides on how names work in each country, including name order, surnames and special letters.</li><li>Random full names for writers, game designers and people who need realistic test data.</li></ul><h2>A note on accuracy</h2><p>Names, spellings and meanings vary by region, language and family. The information here is meant for general reading and creative use. For legal or official purposes, please check the spelling with the relevant authority or family.</p><p>If you notice a mistake, please <a href="/contact/">contact us</a>.</p></div>"""),
 ("contact", "Contact", "Send a question, correction or suggestion.", f"""<h1>Contact</h1><div class="copy"><p>Have a question, a correction or a suggestion for a country or category? Send a message and it will be read.</p><form class="form" name="contact" method="POST" data-netlify="true" netlify-honeypot="bot-field"><input type="hidden" name="form-name" value="contact"><p hidden><label>Do not fill this out: <input name="bot-field"></label></p><label for="n">Name</label><input id="n" name="name" required><label for="e">Email</label><input id="e" name="email" type="email" required><label for="m">Message</label><textarea id="m" name="message" required></textarea><button class="btn" type="submit">Send message</button></form></div>"""),
 ("privacy-policy", "Privacy Policy", "How this site handles information, cookies and advertising.", f"""<h1>Privacy Policy</h1><div class="copy"><p>Last updated: December 1, 2026.</p><p>{SITE} does not require an account, and you can browse every page without giving any personal information.</p><h2>Information we collect</h2><p>If you send a message through the contact form, we receive the name, email address and message you enter, and we use them only to reply to you. Like most websites, our hosting provider may keep basic technical logs, such as IP address, browser type and pages visited.</p><h2>Cookies and advertising</h2><p>This site may use cookies and similar technologies for analytics and to show advertising. Third-party vendors, including Google, may use cookies to serve ads based on your earlier visits to this and other websites. You can manage personalized advertising in Google's Ads Settings or at www.aboutads.info.</p><h2>Analytics</h2><p>We may use analytics tools to understand which pages are useful, such as which countries and categories people visit most. This information is combined and is not used to identify you personally.</p><h2>Third-party links</h2><p>Our pages may link to other websites. We are not responsible for their content or privacy practices.</p><h2>Children</h2><p>This site is not directed at children under 13, and we do not knowingly collect their personal information.</p><h2>Changes</h2><p>We may update this policy from time to time. The date at the top shows when it last changed.</p><h2>Contact</h2><p>For questions about this policy, use the <a href="/contact/">contact page</a>.</p></div>"""),
 ("terms", "Terms of Use", "The terms for using this website.", f"""<h1>Terms of Use</h1><div class="copy"><p>Last updated: December 1, 2026.</p><p>By using {SITE}, you agree to these terms.</p><h2>Use of the content</h2><p>You may browse the name lists and use individual names for personal and creative projects, such as naming a character or choosing a name. Please do not copy large parts of the site or republish it as your own.</p><h2>No guarantee of accuracy</h2><p>Names, spellings and meanings can vary by region, language and family, and we cannot guarantee that every entry is complete or correct. The site is provided as is and is not a substitute for official records or professional advice.</p><h2>Random names</h2><p>Random full names are generated combinations. Any resemblance to a real person is a coincidence.</p><h2>Changes</h2><p>We may change the site or these terms at any time.</p><h2>Contact</h2><p>Questions can be sent through the <a href="/contact/">contact page</a>.</p></div>"""),
]

def read_copy(country, cat):
    path = os.path.join("content", country, cat + ".html")
    return open(path, encoding="utf-8").read() if os.path.exists(path) else ""

def read_meta(country, cat):
    """Optional content/<country>/<cat>.meta with lines like:  title: ...  /  description: ...  /  h1: ..."""
    path = os.path.join("content", country, cat + ".meta")
    m = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if ":" in line:
                k, v = line.split(":", 1)
                m[k.strip().lower()] = v.strip()
    return m

def dummy_names():
    return [(f"{l}. Sample name {i}", "Dummy meaning", "Dummy origin") for l in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" for i in range(1, 5)]

def page(title, desc, path, body, noindex=False, hue=260):
    robots = '<meta name="robots" content="noindex,follow">' if noindex else ""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#6d4aff">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{BASE}{path}">{robots}<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%8C%8D%3C/text%3E%3C/svg%3E">{HEAD_SCRIPTS}<style>{CSS}</style></head><body style="--h:{hue}">
<header><div class="w"><a class="logo" href="/"><span class="mark">R</span>{SITE}</a><nav><a href="/">Countries</a></nav></div></header>
<main class="w">{body}</main>
<footer><div class="w">&copy; 2026 {SITE}<span style="float:right"><a href="/about/">About</a><a href="/contact/">Contact</a><a href="/privacy-policy/">Privacy Policy</a><a href="/terms/">Terms</a></span></div></footer></body></html>"""

def write(path, content):
    full = os.path.join("site", path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)

def main():
    shutil.rmtree("site", ignore_errors=True)
    urls = ["/"]
    cards = ""
    for idx, (slug, (name, demo, extra)) in enumerate(COUNTRIES.items()):
        hue = fix_hue(idx * 137 + 250)
        cats = BASIC + extra
        cards += f'<a class="card" style="--h:{hue}" href="/{slug}/"><i class="ico">{name[0]}</i><b>{name}</b><span>{demo} names</span></a>'
        # hub page
        cc = ""
        for cs, cl in cats:
            cnt = len(read_names(slug, cs))
            label = f"{cnt:,} names" if cnt else "Guide"
            cc += f'<a class="card" style="--h:{fix_hue(hue + CAT_HUE.get(cs, 20))}" href="/{slug}/{cs}/"><i class="ico">{CAT_ICON.get(cs, "🌟")}</i><b>{demo} {cl}</b><span>{label}</span></a>'
        body = (f'<section class="banner"><div class="crumbs"><a href="/">Home</a> / {name}</div><h1>{demo} Names</h1>'
                f'<p class="lead">Browse names from {name} by category.</p></section><div class="grid">{cc}</div>'
                f'<div class="copy">{read_copy(slug, "index")}</div>')
        hm = read_meta(slug, "index")
        write(f"/{slug}/", page(hm.get("title", f"{demo} Names: Boy, Girl and Random | {SITE}"), hm.get("description", f"Browse {demo} names from {name}: boy names, girl names, random names and more."), f"/{slug}/", body, hue=hue))
        urls.append(f"/{slug}/")
        # category pages
        for cs, cl in cats:
            names = read_names(slug, cs)
            guide = not names
            meta = read_meta(slug, cs)
            h1 = meta.get("h1", f"{demo} {cl}")
            letters = sorted({n[0][0].upper() for n in names if n[0][0].isalpha()})
            az = "".join(f'<button aria-pressed="false" data-l="{l.lower()}">{l}</button>' for l in letters)
            items = "".join(
                f'<li data-n="{html.escape(n.lower())}"><span class="av">{html.escape(n[0].upper())}</span><div><b>{html.escape(n)}</b>'
                f'<small>{html.escape(" · ".join(x for x in (mean, org) if x))}</small></div></li>'
                for n, mean, org in names)
            total = len(names)
            opts = [x for x in (10, 25, 50, 100, 250, 500, 1000) if x < total]
            chips = "".join(f'<button aria-pressed="false" data-n="{x}">{x:,}</button>' for x in opts) + f'<button aria-pressed="false" data-n="all">All ({total:,})</button>'
            listing = (f'<div class="tools"><div class="row"><input id="q" type="search" placeholder="Search {h1}" aria-label="Search names">'
                       f'<button class="btn" id="rnd">Random name</button></div>'
                       f'<div class="row opts"><span class="lab">How many names?</span><div class="cnt">{chips}</div></div>'
                       f'<div class="row opts"><button class="btn alt" id="shuf">&#128256; Shuffle</button><button class="btn alt" id="srt">A&ndash;Z order</button>'
                       f'<button class="btn alt" id="cp">&#128203; Copy</button><button class="btn alt" id="dl">&#11015; Download</button><span class="msg" id="msg" aria-live="polite"></span></div>'
                       f'<div class="az">{az}</div></div>'
                       f'<div id="pick"></div><div id="count"></div><ul id="list">{items}</ul><script>{JS}</script>') if names else \
                      ''
            body = (f'<section class="banner"><div class="crumbs"><a href="/">Home</a> / <a href="/{slug}/">{name}</a> / {cl}</div>'
                    f'<h1>{h1}</h1><p class="lead">{(f"A guide to {demo} {cl.lower()}: how they work, common examples and tips." if guide else f"{demo} {cl.lower()}. Choose how many names you want, then shuffle, copy or download them.")}</p></section>'
                    f'<div class="ad" aria-hidden="true"></div>{listing}<div class="ad" aria-hidden="true"></div>'
                    f'<div class="copy">{read_copy(slug, cs)}</div>')
            thin = (len(re.sub(r"<[^>]+>", " ", read_copy(slug, cs)).split()) < 150) if guide else len(names) < MIN_INDEX
            title = meta.get("title", f"{h1} with Meanings | {SITE}")
            desc = meta.get("description", f"{len(names):,} {h1.lower()} with meanings and origins. Search and filter the full list.")
            write(f"/{slug}/{cs}/", page(title, desc, f"/{slug}/{cs}/", body, noindex=thin, hue=fix_hue(hue + CAT_HUE.get(cs, 20))))
            if not thin:
                urls.append(f"/{slug}/{cs}/")
    for slug_, title_, desc_, body_ in EXTRA:
        write(f"/{slug_}/", page(f"{title_} | {SITE}", desc_, f"/{slug_}/", body_))
        urls.append(f"/{slug_}/")
    open("site/404.html", "w", encoding="utf-8").write(page(f"Page not found | {SITE}", "This page could not be found.", "/404.html", '<h1>Page not found</h1><p class="lead">The page you are looking for does not exist. Try the <a href="/" style="color:var(--acc)">list of countries</a>.</p>', noindex=True))
    home = (f'<section class="hero"><h1>Names from around the world</h1><p class="lead">Pick a country, then browse boy names, girl names, random names and more.</p>'
            f'<div class="chips"><span>🌍 {len(COUNTRIES)} countries</span><span>✨ Free to use</span><span>🔓 No sign-up</span></div></section>'
            f'<h2 class="sec">Choose a country</h2><div class="grid">{cards}</div><div class="copy">{read_copy("", "index")}</div>')
    hm = read_meta("", "index")
    write("/", page(hm.get("title", f"{SITE}: Names by Country"), hm.get("description", "Browse boy, girl and random names by country, with meanings and origins."), "/", home))
    open("site/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                        + "".join(f"<url><loc>{BASE}{u}</loc></url>" for u in urls) + "</urlset>")
    open("site/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    print(f"Built {len(urls)} indexable URLs. Pages under {MIN_INDEX} names are set to noindex.")

if __name__ == "__main__":
    main()
