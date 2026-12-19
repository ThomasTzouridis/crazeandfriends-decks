# -*- coding: utf-8 -*-
"""craze&friends Apps decks. Hub job cf_apps (hourly), checkout ~/cf-decks. ONLY the campaigns in cf_apps.json
(the ten "Craze & Friends | <sender> | Apps" campaigns, Thomas 2026-12-19), no other campaign and no other deck is touched.
Every lead of those lists already carries his link in the HeyReach custom field URL (crazeandfriends-cases.com/<company>-<firstname>-<lastname>/).
This job makes that link real, with the new flowing design (_src/apps_doc.py):
  1. every lead gets his page at exactly the slug of his URL field, with the sender of his campaign. Company name as text, no logo yet.
  2. when a lead connects (message 1 with the link goes one day later), the company logo is fetched once with tools/logo.py
     (identity check, nothing usable = the name stays as text) and his page is rebuilt once with the logo and that day's date.
A page of a connected lead is final and never rebuilt. A slug that already exists and was not built here is never overwritten.
Shares the lock of cf_poll.py, both commit in the same checkout.
  python3 _src/auto/cf_apps.py            real run
  python3 _src/auto/cf_apps.py --dry      count what would be built, change nothing
  python3 _src/auto/cf_apps.py --local    build only (no lock, no git, no logos, no live check), for tests with CF_OUT
"""
import os, sys, re, json, time, subprocess, datetime, argparse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); ROOT = os.path.dirname(SRC)
sys.path.insert(0, HERE); sys.path.insert(0, SRC)
import cf_poll as P
import apps_doc as D
CFG = {int(k): v for k, v in json.load(open(os.path.join(HERE, 'cf_apps.json'), encoding='utf-8'))['campaigns'].items()}
STATE = os.path.join(ROOT, '_private', 'cf_apps_state.json')
LEADMAP = os.path.join(ROOT, '_private', 'cf_apps_leads.json')   # {linkedin id: lead}, read by cf_track.py so a Calendly booking from an Apps deck finds its lead
URL = re.compile(r'^https?://crazeandfriends-cases\.com/([a-z0-9][a-z0-9-]*)/?$')
LOGOS_PER_RUN = 25      # logo.py is a browser run plus one vision call per company; the rest waits for the next hourly run
say = P.say


def alert(text):
    P.alert('Apps decks: ' + text)


def field(item, name):
    return next((str(f.get('value') or '').strip() for f in (item.get('customFields') or []) if f.get('name') == name), '')


def lid_of(url):
    m = re.search(r'linkedin\.com/in/([^/?#]+)', url or '', re.I)
    return P.requote(m.group(1)) if m else ''


def fetch(key):
    """-> (leads {slug: lead}, problems [text]) from the lead lists, and the set of connected linkedin ids from the campaigns."""
    leads, bad, conn = {}, [], set()
    for cid, c in CFG.items():
        off = 0
        while True:
            items = P.hr('/list/GetLeadsFromList', key, {'listId': c['list'], 'offset': off, 'limit': 100}).get('items') or []
            for i in items:
                who = ('%s %s' % (i.get('firstName') or '', i.get('lastName') or '')).strip()
                m = URL.match(field(i, 'URL'))
                company = ' '.join((field(i, 'normalizedCompanyName') or i.get('companyName') or '').split())
                if not m or not company:
                    bad.append('%s (%s): %s' % (who, c['sender'], 'no deck URL in HeyReach' if not m else 'no company name')); continue
                slug = m.group(1); lid = lid_of(i.get('profileUrl'))
                if slug in leads and leads[slug]['lid'] != lid:
                    bad.append('%s (%s): link /%s/ is already used by %s' % (who, c['sender'], slug, leads[slug]['name'])); continue
                ads = field(i, 'metaAdsActive')
                leads[slug] = {'slug': slug, 'lid': lid, 'name': who, 'company': company, 'website': P.norm_domain(field(i, 'website')),
                               'meta_ads': ads.isdigit() and int(ads) > 0, 'sender': c['sender'], 'campaign': cid}
            if len(items) < 100: break
            off += 100
        off = 0
        while True:
            items = P.hr('/campaign/GetLeadsFromCampaign', key, {'campaignId': cid, 'offset': off, 'limit': 100}).get('items') or []
            for i in items:
                st = i.get('leadConnectionStatus') or 'None'
                if st not in P.NOT_CONNECTED and P.CONNECTED.search(st):
                    l = lid_of((i.get('linkedInUserProfile') or {}).get('profileUrl'))
                    if l: conn.add(l)
            if len(items) < 100: break
            off += 100
    return leads, bad, conn


def fetch_logo(domain, company):
    """One try per company. -> file name in assets/clients or '' (the name stays as text)."""
    name = 'app-' + P.slugify(domain)
    try:
        r = subprocess.run([sys.executable, os.path.join(SRC, 'tools', 'logo.py'), name, company, 'https://' + domain, '--bg', '#ffffff',
                            '--out', os.path.join(ROOT, 'assets', 'clients'), '--json'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=400)
        line = next((x for x in reversed((r.stdout or '').splitlines()) if x.startswith('JSON ')), '')
        res = json.loads(line[5:]) if line else {}
        f = res.get('file') or ''
        if f and not res.get('text') and os.path.exists(os.path.join(ROOT, 'assets', 'clients', os.path.basename(f))): return os.path.basename(f), res.get('why') or ''
        return '', res.get('why') or (r.stderr or r.stdout or '')[-200:]
    except Exception as e:
        return '', 'logo run failed: %s' % e


def write(lead, logo, date):
    sp = {'slug': lead['slug'], 'company': lead['company'], 'sender': lead['sender'], 'meta_ads': lead['meta_ads'], 'date': date}
    if logo: sp['logo'] = logo
    d = os.path.join(D.OUT, lead['slug']); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8', newline='\n').write(D.page(sp))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--dry', action='store_true'); ap.add_argument('--local', action='store_true')
    a = ap.parse_args()
    real = not (a.dry or a.local)
    if real:
        if os.path.exists(P.LOCK) and time.time() - os.path.getmtime(P.LOCK) < 4 * 3600: say('locked, a deck run is active'); return
        os.makedirs(os.path.dirname(P.LOCK), exist_ok=True); open(P.LOCK, 'w').write(P.now() + ' cf_apps')
    try:
        if real: P.git('pull', '--rebase', '--autostash', '-q')
        key = P.hr('/management/organizations/api-keys/workspaces/%d' % P.WS, P.env('HEYREACH_API_KEY'), method='GET')['publicApi']
        leads, bad, conn = fetch(key)
        if real:
            m = {l['lid']: {'slug': l['slug'], 'name': l['name'], 'first': l['name'].split(' ')[0], 'company': l['company'], 'website': l['website'],
                            'sender': l['sender'].split(' ')[0], 'campaign': l['campaign']} for l in leads.values() if l['lid']}
            json.dump(m, open(LEADMAP + '.tmp', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(LEADMAP + '.tmp', LEADMAP)
        state = json.load(open(STATE, encoding='utf-8')) if os.path.exists(STATE) and not a.local else {}
        pages, logos, told = state.setdefault('pages', {}), state.setdefault('logos', {}), state.setdefault('told', [])
        today = datetime.date.today().isoformat()
        say('leads', len(leads), 'connected', sum(1 for l in leads.values() if l['lid'] in conn), 'problems', len(bad))
        want = []                                                  # companies of connected leads whose logo was never tried
        for l in leads.values():
            if l['lid'] in conn and l['website'] and l['website'] not in logos and l['website'] not in want and pages.get(l['slug'], {}).get('stage') != 'final': want.append(l['website'])
        skipped = []

        def save():
            json.dump(state, open(STATE + '.tmp', 'w', encoding='utf-8'), indent=1, ensure_ascii=False); os.replace(STATE + '.tmp', STATE)

        def build():
            """Every lead without a page gets one. A connected lead whose logo try is done gets his final page. -> (new slugs, how many final)"""
            new, nfinal = [], 0
            for slug, l in sorted(leads.items()):
                p = pages.get(slug); here = os.path.exists(os.path.join(D.OUT, slug, 'index.html'))
                if here and not p and not a.local:
                    if slug not in skipped: skipped.append(slug)   # an older deck lives at this address, never overwritten
                    continue
                ready = l['lid'] in conn and (not l['website'] or l['website'] in logos)
                if p and here and (p['stage'] == 'final' or not ready): continue
                if a.dry: new.append(slug); continue
                logo = (logos.get(l['website']) or {}).get('file') if ready else ''
                try: write(l, logo, today)
                except SystemExit as e: bad.append('%s: build failed, %s' % (slug, e)); continue
                pages[slug] = {'stage': 'final' if ready else 'pre', 'date': today, 'sender': l['sender'], 'logo': logo or ''}
                new.append(slug); nfinal += ready
            say('built', len(new), 'of them final (connected)', nfinal, 'left alone (older deck at the address)', len(skipped))
            return new, nfinal

        def publish(new, nfinal):
            if not new: return
            save()
            P.git('add', '--', ':(glob)assets/clients/app-*.png')        # only this job's logos, never _preview or another job's files
            for i in range(0, len(new), 200): P.git('add', '--', *new[i:i + 200])
            if not P.git('diff', '--cached', '--name-only').strip(): return
            P.git('commit', '-q', '-m', 'apps decks (auto): %d pages, %d with logo try and connect date' % (len(new), nfinal))
            if not P.push(): alert('git push failed, %d pages are built but not live' % len(new)); return
            probe, code = new[-1], 0
            for _ in range(12):
                time.sleep(30); code = P.live_code(probe)
                if code == 200: break
            if code != 200: alert('page /%s/ is not live 6 minutes after the push (HTTP %s)' % (probe, code))

        new, nfinal = build()                                      # first the pages, so no link 404s while logos are fetched
        if a.dry or a.local:
            say('logos to try', len(want))
            for b in bad[:20]: say('problem', b)
            return
        publish(new, nfinal)
        for dom in want[:LOGOS_PER_RUN]:
            co = next(l['company'] for l in leads.values() if l['website'] == dom)
            f, why = fetch_logo(dom, co)
            logos[dom] = {'file': f, 'why': why[:200], 'at': P.now()}; say('logo', dom, f or 'none', why[:80]); save()
        if want:
            say('logos waiting for the next run', max(0, len(want) - LOGOS_PER_RUN))
            publish(*build())
        news = [b for b in bad + ['/%s/ belongs to an older deck, the Apps lead keeps that page' % s for s in skipped] if b not in told]
        if news:
            alert('%d leads without their own page:\n' % len(news) + '\n'.join(news[:15])); told.extend(news); save()
    except Exception as e:
        if real: alert('run failed: %s' % str(e)[:300])
        raise
    finally:
        if real:
            try: os.remove(P.LOCK)
            except OSError: pass


if __name__ == '__main__':
    main()
