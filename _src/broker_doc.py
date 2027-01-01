"""Broker deck (Thomas approved 2027-01-01): one page per real estate brokerage lead, same page for everybody, only company, sender and date differ.
py _src/broker_doc.py [--only slug,slug]  reads _private/cf_broker_leads.csv, writes <slug>/index.html, assets/broker/page.css + page.js and _private/cf_broker_leads.json
(the lead map cf_track.py reads, so a Calendly booking finds its lead). Page text lives in broker_page.html, tokens {{CO}} {{DATE}} {{ISO}} {{BY}}.
Never touches a folder it did not build: an existing page without the marker <!--cf-broker--> stops the run.
CF_OUT (env) builds into another folder, for tests."""
import csv, html, json, os, re, sys
import apps_doc as A
HERE, ROOT, OUT = A.HERE, A.ROOT, A.OUT
ISO, DATE, MARK = '2027-01-01', '1 January 2027', '<!--cf-broker-->'


def main():
    only = set(sys.argv[sys.argv.index('--only') + 1].split(',')) if '--only' in sys.argv else None
    tpl = open(os.path.join(HERE, 'broker_page.html'), encoding='utf-8').read()
    assert 'Faulkner' not in tpl
    leads = list(csv.DictReader(open(os.path.join(ROOT, '_private', 'cf_broker_leads.csv'), encoding='utf-8-sig')))
    jobs, lmap, seen = [], {}, set()
    for r in leads:
        slug = re.fullmatch(r'https://crazeandfriends-cases\.com/([a-z0-9-]+)/', r['current_presentation_link']).group(1)
        co = ' '.join(r['company_in_message'].split())
        k, name, role, face = A.sender_of(r['sender'])
        assert co and slug not in seen, slug
        assert k != 'ryan', ('unknown sender', r['sender'])
        seen.add(slug)
        f = os.path.join(OUT, slug, 'index.html')
        if os.path.exists(os.path.dirname(f)) and not (os.path.exists(f) and MARK in open(f, encoding='utf-8').read()): sys.exit(f'{slug} exists and is not a broker page, nothing written')
        lmap[r['profileUrl'].rstrip('/').split('/in/')[1].lower()] = {'slug': slug, 'name': f"{r['firstName']} {r['lastName']}".strip(), 'first': r['cleanFirstName'], 'company': co, 'website': r['website'], 'sender': r['sender'], 'campaign': 'Brokers', 'profileUrl': r['profileUrl']}
        if only and slug not in only: continue
        by = (f'<div class="by"><div class="face" role="img" aria-label="{name}" style="{A.face_css(face, 52)}"></div>'
              f'<div><b>{name}</b><span>{role + ", " if role else ""}craze&amp;friends</span></div></div>')
        p = tpl.replace('{{CO}}', html.escape(co)).replace('{{DATE}}', DATE).replace('{{ISO}}', ISO).replace('{{BY}}', by)
        assert '{{' not in p
        jobs.append((f, p))
    for f, p in jobs:
        os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, 'w', encoding='utf-8', newline='\n').write(p)
    d = os.path.join(OUT, 'assets', 'broker'); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'page.js'), 'w', encoding='utf-8', newline='\n').write(A.JS + '\n' + A.TRACK + '\n')
    if OUT == ROOT: json.dump(lmap, open(os.path.join(ROOT, '_private', 'cf_broker_leads.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('built', len(jobs), 'of', len(leads))


if __name__ == '__main__': main()
