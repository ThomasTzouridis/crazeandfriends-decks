"""Apps deck (Thomas 2026-12-19): one flowing page per lead of the ten "Craze & Friends | <sender> | Apps" HeyReach campaigns, nothing else.
py _src/apps_doc.py <spec.json> ...  -> <slug>/index.html. Called for every lead by auto/cf_apps.py (hub job cf_apps). The other decks stay on build.py + template.html.
Order: why I reached out, the offer (35% more new users in 90 days, results only, 100% refund + $5,000), the steps, four cases (LoKation first), booking button + sender.
Voice: "I" in the personal parts, "we" in the offer and the steps. Every figure is from Thomas. No lead colour, plain ink.
Spec keys: slug, company, sender required. Optional: logo (png in assets/clients written by tools/logo.py, anything else = company name as text),
own_sender, date (YYYY-MM-DD), why (one sentence, checked facts only), meta_ads (True = active Meta ads seen).
Tracking: the same events as template.html (open, slide, book, leave, ping), the five sections count as slides 1 to 5.
CF_OUT (env) builds into another folder, for tests."""
import json, sys, os, html, datetime, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.environ.get('CF_OUT') or ROOT
# sender = the HeyReach sender of the lead's campaign. key = first name, lowercase, ascii -> (name, title, photo in assets/team). Unknown = Ryan. Same table and rules as build.py.
SENDERS = {
 'ognjen': ("Ognjen Varađanin", "CEO &amp; Marketing Strategist", 't1.jpg'), 'ryan': ("Ryan Ball", "Head of International Growth", 'ryan.jpg'),
 'jovana': ("Jovana Milojević", "Head of Brand Strategy", 't3.jpg'), 'djordje': ("Đorđe Radovanović", "Head of Product &amp; Experience", 't4.jpg'),
 'veljko': ("Veljko Sprečaković", "Head of Performance &amp; Growth", 't5.jpg'), 'ana': ("Ana Stanković", "Head of Client Partnerships", 't6.jpg'),
 'nemanja': ("Nemanja Stanojević", "Head of Research &amp; Development", 't7.jpg'), 'jelena': ("Jelena Novaković", "Head of Video &amp; Motion", 't8.jpg'),
 'minja': ("Minja Djordjevic", "Head of Design Production", 'minja-djordjevic.jpg'), 'iva': ("Iva Varađanin", "Sales Development Representative", 'iva-varadjanin.jpg'),
 'elias': ("Elias Rupp", "Head of Creatives", 'elias-rupp.jpg'), 'paraskevi': ("Paraskevi Tsatsopita", "Chief Human Resources Officer", 'paraskevi-tsatsopita.jpg'),
 'yuri': ("Yuri Melny", "Head of Marketing", 'yuri-melny.jpg'), 'jeff': ("Jeff Ihidov", "Chief Sales Of&zwnj;ficer", 'jeff-ihidov.jpg'),
 'olena': ("Olena Irkliienko", "Head of Videography", 'olena-irkliienko.jpg'), 'illia': ("Illia Plot", "Chief Operating Of&zwnj;ficer", 'illia-plot.jpg')}
SENDERS_OWN = dict(SENDERS)   # spec key "own_sender": true -> the sender's own photo even where an alias below maps him to Ognjen (Thomas 2026-11-16, Will Ellison deck shows Nemanja)
# Thomas 2026-11-14: decks of Veljko's, Djordje's, Nemanja's and Jelena's campaigns always show Ognjen. Paraskevi shows her name only, no title.
SENDERS['veljko'] = SENDERS['djordje'] = SENDERS['nemanja'] = SENDERS['jelena'] = SENDERS['ognjen']
SENDERS['paraskevi'] = (SENDERS['paraskevi'][0], '', SENDERS['paraskevi'][2])
SENDERS['olena'] = (SENDERS['olena'][0], '', SENDERS['olena'][2])   # Thomas 2026-11-14: name only




def sender_of(name, own=False):
    k = ((name or '').strip().split() or [''])[0].lower().replace('đ', 'dj')
    k = ''.join(c for c in unicodedata.normalize('NFKD', k) if not unicodedata.combining(c))
    k = k if k in SENDERS else 'ryan'
    n, r, f = (SENDERS_OWN if own else SENDERS)[k]
    if not os.path.exists(os.path.join(ROOT, 'assets', 'team', f)): sys.exit(f'sender photo missing: assets/team/{f}')
    return k, n, r, f


def logo_tag(f, company, label=''):
    """-> (html, file or None). HARD GATE (Thomas 2026-11-16): only a png written by tools/logo.py after its identity check and untouched since.
    Anything else is not shown: the company name stands there as text."""
    name = f'<span class="cname">{html.escape(company)}</span>'
    p = os.path.join(ROOT, 'assets', 'clients', f) if f else None
    if not p or not os.path.exists(p): return name, None
    sys.path.insert(0, os.path.join(HERE, 'tools')); from logo import guard
    bad = guard(p, '#ffffff')
    if bad:
        print(f'  {label}: logo {f} not used ({bad}), company name as text'); return name, None
    from PIL import Image
    w, h = Image.open(p).size
    r = w / h
    lh = min(.8, (1.5 / r) ** .5)
    if lh * r > 3.6: lh = 3.6 / r
    return f'<img class="clogo" src="../assets/clients/{f}" alt="{html.escape(company)}" style="height:{lh:.3f}em;width:{lh*r:.3f}em">', p


# sender photos in the round frame: (face centre x, face centre y, share of the photo width shown). Whole head inside the circle for every sender (Thomas, 2026-12-19).
FACE = {'t1.jpg': (.53, .44, .96), 'ryan.jpg': (.48, .47, 1.0), 't3.jpg': (.45, .44, .96), 't4.jpg': (.50, .45, .96), 't5.jpg': (.49, .44, .96), 't6.jpg': (.52, .43, .96),
        't7.jpg': (.52, .42, .92), 't8.jpg': (.57, .43, .96), 'minja-djordjevic.jpg': (.50, .44, 1.0), 'iva-varadjanin.jpg': (.51, .38, .90), 'elias-rupp.jpg': (.49, .40, .90),
        'paraskevi-tsatsopita.jpg': (.52, .36, .66), 'yuri-melny.jpg': (.55, .30, .66), 'jeff-ihidov.jpg': (.50, .31, .63), 'olena-irkliienko.jpg': (.47, .31, .62), 'illia-plot.jpg': (.50, .38, .80)}


def face_css(f, d):
    cx, cy, s = FACE.get(f, (.5, .42, .9))
    w = d / s; h = w * 1.25
    x = min(0, max(d - w, d / 2 - cx * w)); y = min(0, max(d - h, d / 2 - cy * h))
    return f"background-image:url(../assets/team/{f});background-size:{w:.1f}px {h:.1f}px;background-position:{x:.1f}px {y:.1f}px"


# first case, the one both LinkedIn messages name (Thomas, 2026-12-19): image, url, name, sentence with {a} = linked name
LEAD_CASE = ('case-lokation.jpg', 'https://lokationre.com', 'LoKation', 'We helped {a} sign up <b>12,119</b> new users in 3 months.')
CASES = [  # image, url, name, period, figure
    ('case-ddg.jpg', 'https://www.ddgfashion.rs', 'DDG Fashion', '4 months', '€689K'),
    ('case-bishop.jpg', 'https://bishopbishoptokyo.com', 'Bishop &amp; Bishop', '3 months', '$423K'),
    ('case-whipped.jpg', 'https://whippedvelvet.com', 'Whipped Velvet', '3 months', '$592K')]

CSS = '''
:root{--paper:#F8F6F1;--desk:#E9E6DD;--ink:#1D211E;--soft:#5E645F;--rule:#D8D5CB;--brand:{BRAND};--cf:#F0E933;
--serif:"Newsreader",Georgia,serif;--sans:"Instrument Sans","Segoe UI",Arial,sans-serif;color-scheme:light}
*{box-sizing:border-box;margin:0}
body{font:400 17px/1.6 var(--sans);color:var(--ink);background:var(--desk);-webkit-font-smoothing:antialiased;padding:40px 16px 56px}
img{display:block;max-width:100%}a{color:inherit}
.sheet{max-width:860px;margin:0 auto;background:var(--paper);padding:56px 76px 44px;border:1px solid var(--rule);border-radius:3px}
h1,h2{font-family:var(--serif);font-weight:400;letter-spacing:-.015em;text-wrap:balance;overflow-wrap:anywhere}
h1{font-size:clamp(36px,5.2vw,52px);line-height:1.08}
h2{font-size:clamp(26px,3.4vw,32px);line-height:1.18}
.lab{font-size:13px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--brand);margin-bottom:10px}
p{max-width:40em}
.soft{color:var(--soft)}
section{margin-top:44px;padding-top:36px;border-top:1px solid var(--rule)}
section>p{margin-top:14px}

.top{display:flex;justify-content:space-between;align-items:center;gap:24px}
.top .logo{font-size:46px;line-height:1;display:flex;align-items:center;min-height:.8em}
.clogo{mix-blend-mode:multiply;max-width:none}
.cname{font-weight:600;font-size:24px;line-height:1.2;overflow-wrap:anywhere}
.top .cf{height:30px;flex:none}
.meta{color:var(--soft);font-size:15px;margin:52px 0 12px}
.why{font-family:var(--serif);font-size:clamp(20px,2.4vw,23px);line-height:1.5;margin-top:22px;max-width:32em}
.by{display:flex;align-items:center;gap:14px;margin-top:26px}
.by .face{width:52px;height:52px;border-radius:50%;flex:none;background-repeat:no-repeat}
.by b{font-weight:600;display:block;line-height:1.3}.by span{color:var(--soft);font-size:15px}

.terms{margin-top:24px;border-bottom:1px solid var(--rule)}
.terms>div{display:grid;grid-template-columns:130px 1fr 1.25fr;gap:24px;align-items:baseline;padding:16px 0;border-top:1px solid var(--rule)}
.terms dt{color:var(--soft);font-size:15px}
.terms .v{font-family:var(--serif);font-size:24px;line-height:1.2;color:var(--brand)}
.terms dd{overflow-wrap:anywhere}.terms dd:last-child{font-size:15.5px}
mark{background:linear-gradient(transparent 62%,var(--cf) 62%,var(--cf) 92%,transparent 92%);color:inherit}

.steps{list-style:none;padding:0;margin:26px 0 0 6px}
.steps li{position:relative;border-left:2px solid var(--brand);padding:0 0 22px 28px;display:grid;grid-template-columns:150px 1fr;gap:20px}
.steps li:last-child{padding-bottom:0;border-left-color:transparent}
.steps li:before{content:"";position:absolute;left:-7px;top:7px;width:12px;height:12px;border-radius:50%;background:var(--brand)}
.steps .when{font-family:var(--serif);font-size:20px;line-height:1.35;color:var(--brand)}
.steps h3{font-size:17px;font-weight:600}
.steps p{color:var(--soft);font-size:15.5px}
.steps .dur{color:var(--ink);font-size:14px;margin-top:2px}

.case{display:grid;grid-template-columns:132px 1fr;gap:24px;align-items:center;padding:18px 0;border-top:1px solid var(--rule)}
.cases{margin-top:22px}
.case img{width:132px;height:88px;object-fit:cover;border-radius:4px}
.case h3{font-family:var(--serif);font-weight:400;font-size:22px;line-height:1.3}
.case h3 b{font-weight:500;color:var(--brand)}
.case h3 a{text-decoration-thickness:1px;text-underline-offset:3px}
.case p{color:var(--soft);font-size:15px;margin-top:4px}
.ph{outline:1.5px dashed #B4541A;outline-offset:2px;border-radius:2px}
.sure{font-family:var(--serif);font-size:clamp(21px,2.6vw,25px);line-height:1.42;margin-top:14px;max-width:30em}

.btn{display:inline-block;background:var(--brand);color:#fff;text-decoration:none;font-weight:600;padding:13px 26px;border-radius:5px}
.btn:hover{filter:brightness(1.2)}a:focus-visible{outline:3px solid var(--brand);outline-offset:3px}
.act{display:flex;align-items:center;gap:22px;margin-top:26px;flex-wrap:wrap;color:var(--soft);font-size:15px}
.end{margin-top:44px;padding-top:20px;border-top:1px solid var(--rule);display:flex;justify-content:space-between;align-items:center;font-size:13px;color:var(--soft)}
.end img{height:20px}
@media(max-width:700px){
  body{padding:0;font-size:16px;background:var(--paper)}
  .sheet{padding:28px 22px 30px;border:0}
  .top .logo{font-size:36px}.top .cf{height:24px}
  .meta{margin-top:36px}
  section{margin-top:34px;padding-top:28px}
  .terms>div{grid-template-columns:1fr;gap:3px;padding:14px 0}
  .steps li{grid-template-columns:1fr;gap:2px;padding-left:22px}
  .case{grid-template-columns:84px 1fr;gap:16px;align-items:start}.case img{width:84px;height:64px}.case h3{font-size:19px}
  .act .btn{flex-basis:100%;text-align:center}
}
@media print{body{background:#fff;padding:0}.sheet{border:0;max-width:none}section{break-inside:avoid}}
'''

JS = '''(()=>{try{const f=d=>new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'long'}).format(d),
off=d=>{const w=d.getDay(),k=(d.getMonth()+1)*100+d.getDate();return w===0||w===6||k===1225||k===101},add=(d,n)=>{d=new Date(d);d.setDate(d.getDate()+n);return d};
let a=add(new Date(),3);while(a.getDay()!==1||off(a))a=add(a,1);let b=a,n=7;while(n){b=add(b,1);if(!off(b))n--}let c=add(b,1);while(c.getDay()!==1||off(c))c=add(c,1);
const w=document.querySelectorAll('.steps .when[data-t]'),s=[f(a),'By '+f(b),'Week of '+f(c)];w.forEach((e,i)=>e.textContent=s[i]);
const p=document.getElementById('dates');p.textContent=p.dataset.t.replace('{d}',f(a));p.hidden=false;document.querySelectorAll('.steps .dur').forEach(e=>e.hidden=false)}catch(e){}})();'''


# same events and endpoint as template.html, read by auto/cf_track.py. The five sections count as slides: 1 start, 2 offer, 3 steps, 4 cases, 5 next step.
TRACK = '''(()=>{const H='https://macbook-air-von-thomas.tail94ea31.ts.net/webhook/cf-deck-track',slug=(location.pathname.split('/').filter(Boolean)[0]||'').toLowerCase();
let q=new URLSearchParams(location.search),int=false;try{if(q.get('cfint')==='1')localStorage.cf_int='1';if(q.get('cfint')==='0')localStorage.removeItem('cf_int');int=localStorage.cf_int==='1'}catch(e){}
const sid=Math.random().toString(36).slice(2,10)+Date.now().toString(36);
document.querySelectorAll('a[href*="calendly.com"]').forEach(a=>{const u=new URL(a.href);u.searchParams.set('utm_source','cf-deck');u.searchParams.set('utm_campaign',slug);u.searchParams.set('utm_content',sid);a.href=u.toString()});
if(!slug||navigator.webdriver||int)return;
const send=(ev,x)=>{const b=JSON.stringify(Object.assign({slug,sid,ev,t:Date.now()},x||{}));try{if(navigator.sendBeacon&&navigator.sendBeacon(H,new Blob([b],{type:'text/plain'})))return}catch(e){}try{fetch(H,{method:'POST',body:b,keepalive:true,mode:'no-cors'})}catch(e){}};
const parts=[...document.querySelectorAll('.sheet>header,.sheet>section')],tot=parts.length,phone=innerWidth<700;
const idx=()=>{try{return Math.max(1,parts.filter(p=>p.getBoundingClientRect().top<innerHeight*.6).length)}catch(e){return 1}};
let max=0,act=0,last=Date.now();
send('open',{ref:document.referrer||'',ua:navigator.userAgent,w:innerWidth,tz:(Intl.DateTimeFormat().resolvedOptions().timeZone||''),lang:navigator.language||'',total:tot,phone});
setInterval(()=>{const n=Date.now();if(document.visibilityState==='visible')act+=n-last;last=n;const i=idx();if(i>max){max=i;if(i>1)send('slide',{max,total:tot})}},1000);
document.addEventListener('click',e=>{if(e.target.closest('a[href*="calendly.com"]'))send('book',{max})},true);
let gone=0;const bye=()=>{if(gone)return;gone=1;send('leave',{secs:Math.round(act/1000),max})};document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')bye();else gone=0});addEventListener('pagehide',bye);
setInterval(()=>{if(document.visibilityState==='visible')send('ping',{secs:Math.round(act/1000),max})},30000);
})();'''


def why_of(sp, co):
    if sp.get('why'): return html.escape(sp['why'])
    if sp.get('meta_ads'): return f'I reached out because {co} is running ads on Meta right now. Getting more revenue out of ads that already run is the work we do every day.'
    return f'I reached out because we help consumer apps win paying users through ads, and I think this could be a good fit for {co}.'


def page(sp):
    e = html.escape
    company = ' '.join(sp['company'].split()); co = e(company)
    logo, logo_file = logo_tag(sp.get('logo'), company, sp['slug'])
    sk, sn, sr, sf = sender_of(sp.get('sender'), sp.get('own_sender'))
    role = sr + ', ' if sr else ''
    brand = '#1D211E'  # one colour for every deck: plain ink, no lead colour (Thomas, 2026-12-19)
    d = sp.get('date') or datetime.date.today().isoformat(); y, m, dd = (int(x) for x in d.split('-'))
    date = f'{dd} {datetime.date(y, m, dd):%B} {y}'
    by = lambda px: f'<div class="by"><div class="face" role="img" aria-label="{sn}" style="{face_css(sf, px)}"></div><div><b>{sn}</b><span>{role}craze&amp;friends</span></div></div>'
    link = lambda u, n: f'<a href="{u}" target="_blank" rel="noopener">{n}</a>'
    row = lambda i, t: f'<div class="case"><img src="../assets/work/{i}" alt=""><div><h3>{t}</h3></div></div>\n'
    li, lu, ln, lt = LEAD_CASE
    cases = row(li, lt.format(a=link(lu, ln))) + ''.join(row(i, f'We generated <b>{fig}</b> in ad revenue for {link(u, n)} in {per}.') for i, u, n, per, fig in CASES)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>{co} × craze&amp;friends</title>
<link rel="icon" href="../assets/cf-mark.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=Instrument+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS.replace('{BRAND}', brand)}</style>
</head>
<body>
<main class="sheet">

<header>
  <div class="top"><div class="logo">{logo}</div><img class="cf" src="../assets/cf-logo.png" alt="craze&amp;friends"></div>
  <p class="meta"><time datetime="{d}">{date}</time></p>
  <h1>A growth plan for {co}</h1>
  <p class="why">{why_of(sp, co)}</p>
</header>

<section id="offer">
  <p class="lab">What we offer</p>
  <h2>35% more new users in 90 days, or you get paid.</h2>
  <p>We run your ads on Meta and Google as one system. Meta brings in new people, Google catches the ones already searching, retargeting and email bring them back.</p>
  <dl class="terms">
    <div><dt>The target</dt><dd class="v">+35% new users</dd><dd>{co} signs up 35% more new users per month within 90 days of the start date, measured against the baseline we capture on day one.</dd></div>
    <div><dt>How you pay</dt><dd class="v">For results only</dd><dd>You pay for reaching the target, not for the work.</dd></div>
    <div><dt>If we miss it</dt><dd class="v">100% refund +&nbsp;$5,000</dd><dd>Every fee paid to craze&amp;friends goes back, plus $5,000 transferred to {co}'s bank account, just for wasting your time.</dd></div>
  </dl>
  <p class="soft">The guarantee is part of the proposal, in writing.</p>
</section>

<section id="steps">
  <p class="lab">How it works</p>
  <h2>From the first call to day 90</h2>
  <p class="soft" id="dates" data-t="These are the dates if we speak on Monday, {{d}}." hidden></p>
  <ol class="steps">
    <li><div class="when" data-t>Step 1</div><div><h3>Call</h3><p>We go through where {co} stands today and you grant us access to the accounts.</p><p class="dur" hidden>30 minutes</p></div></li>
    <li><div class="when" data-t>Step 2</div><div><h3>Audit and assessment</h3><p>We audit what you are doing now and set out what we can achieve and what the first 90 days look like.</p><p class="dur" hidden>7 business days from access</p></div></li>
    <li><div class="when" data-t>Step 3</div><div><h3>Proposal</h3><p>Based on the audit: scope, deliverables, retainer, term and the guarantee in writing.</p><p class="dur" hidden>Presented on one call</p></div></li>
    <li><div class="when">Day 1</div><div><h3>Start</h3><p>We capture your new user numbers as the baseline and begin the work.</p></div></li>
    <li><div class="when">Day 90</div><div><h3>Result</h3><p>We measure against the baseline together. New users are up 35% or more, or every fee comes back plus $5,000.</p></div></li>
  </ol>
</section>

<section id="cases">
  <p class="lab">Results</p>
  <h2>What we did for four brands</h2>
  <div class="cases">
{cases}  </div>
</section>

<section id="next">
  <p class="lab">Next step</p>
  <p class="sure">I'm 100% sure we can do the same for you guys. If that's something that's interesting for you, you will find my booking link below.</p>
  <div class="act"><a class="btn" href="https://calendly.com/og_crazeandfriends/30min" target="_blank" rel="noopener">Book a call</a></div>
  {by(52)}
</section>

<footer class="end"><img src="../assets/cf-logo.png" alt="craze&amp;friends"><span><a href="https://crazeandfriends.com" target="_blank" rel="noopener">crazeandfriends.com</a> · <a href="https://www.linkedin.com/company/crazeandfriends" target="_blank" rel="noopener">LinkedIn</a></span></footer>
</main>
<script>{JS}</script>
<script>{TRACK}</script>
</body>
</html>
'''


if __name__ == '__main__':
    for path in sys.argv[1:]:
        sp = json.load(open(path, encoding='utf-8'))
        d = os.path.join(OUT, sp['slug']); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page(sp))
        print('built', sp['slug'])
