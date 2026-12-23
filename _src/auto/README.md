# craze&friends deck automation, the SOP (v2.2, the only version)

**Private repo, public links (HARD RULE, Thomas 2026-12-23):** the GitHub repo is always private, the deck links always open for anyone without a login. Needs GitHub Pro on `ThomasTzouridis`. Steps and current status per repo: `Desktop\Presentations\README.md`, section "Private repo, public links".

One personalized deck per lead, built from data, with exactly ONE Haiku call. Everything else is script.
Measured: Primal Pastures 21,597, Porter Road 19,379, The Stationery Studio 17,961 tokens. Average ~19.6k per deck.
Every claim on those three decks was checked by hand against the site and every live ad: 0 false claims.

## Run
```
cd _src/auto
py deck_auto.py <slug> "<Full Name>" "<Company>" <website url> <datadir>
```
- `<slug>` = the COMPANY deck (built once per company, the model call). It is never the link a lead gets.
- HARD RULE (Thomas 2026-11-14): the link a lead gets is ALWAYS `crazeandfriends-cases.com/<company>-<firstname>-<lastname>/` (`pslug` in the lead map,
  `/<pslug>/<lang>/` with a language). `cf_poll.py` assigns it (`assign_pslugs`: umlauts transliterated, titles, commas and brackets dropped, a clash gets -2),
  builds the person page from the company spec with the lead's own name on the cover and his HeyReach sender (`person_pages`, no model call)
  and writes it into the HeyReach custom field `URL` of every campaign lead and list lead (`sync_urls`) on every run. Never a company-only link.
- `<datadir>` holds `res.json` (resources.jsonl record), `meta.json` (meta.jsonl record), `google.json` (google.jsonl record)
  and `media/<domain>/meta_NN.jpg, google_NN.jpg`, all from the Mac: `ssh thomastzouridis@100.93.68.58`, `~/ads_ecom`.
- Output: `_src/specs/<slug>.json`, `../<slug>/index.html`, assets in `assets/shots|clients|ads`, token log `runs/<slug>/run.json`,
  fact sheet `runs/<slug>/facts.txt`. Then `git add` the deck + assets, commit, push (live in ~1 min on GitHub Pages).

## The steps (fixed order)
1. **Site.** Homepage plus up to 5 buyer pages (about, shipping, FAQ, reviews, rewards, subscribe). Whole text scanned, footer
   included, for offers, proof numbers, prices (shipping thresholds excluded), product names, customer quotes, FAQ questions,
   social links. Blocked (403, 429, 503 or a bot check page) -> same fetch on the Mac through the 500 Webshare proxies
   (`mac_fetch.py`). Still nothing -> the fact sheet says "SITE: COULD NOT BE LOADED" and no sentence about the site is allowed.
2. **Screenshot.** PC Playwright (`3DforScience/_src/tools/shot.py`), blocked -> Mac Playwright through a proxy (`mac_shot.py`,
   removes cookie, signup and chat overlays). No screenshot -> slide 2 uses the no picture layout (HARD RULE below).
3. **Logo.** `_src/tools/logo.py` (the shared tool, SOP Lead Logo): every header candidate rendered in a real browser, boxes stripped, ink-coloured for the white slide, guard refuses small, narrow or unreadable files, `build.py` refuses anything else. No usable logo means a dark text wordmark of the company name. Since 2026-11-16 one Claude Haiku vision call inside the tool (`logo.judge`) confirms that the picked candidate is this company's own logo; not confirmed, unsure or Claude unreachable means the name as text. The tool stamps the result into the png and `build.py` refuses any logo without that stamp, so no path can publish an unchecked logo. Text fallbacks only via `logo.write_text`. Before any text fallback the tool runs a second search round by itself. The nightly server job `deck_logo_proof` proves every live deck.
4. **Ads.** From our own Meta data by page ID (never an Ad Library keyword search, so no third party ads). Catalog ads
   (`{{product.*}}` placeholders) are counted but never quoted and kept out of the hook counts. Counted by script over all live
   ads: openers, offers (site offer vs ads), proof numbers from the site found in the ads, objections (shipping, how it arrives,
   price, returns, taste, subscription), formats, copy length, run time, CTAs and their landing pages ("ALREADY DONE"),
   creator ads, claim words, reused copy, ads running 60+ days.
5. **Point selection by fixed rules, not by the model.** About 20 checks get a score from the numbers: proof gap 90, conflicting
   proof numbers 85, site offer missing from ads 80, one opener carries the account 75, shipping unanswered 70, subscription never
   advertised 65, offer buried in long copy 65, price never in ads 60, how it arrives unanswered 60, claim words 60, same copy
   reused 60, no video 60, creator ads run as brand ads 55, every ad brand new 55, no proof number in the ads 55, catalog heavy 45,
   Shop now to homepage 45, free shipping only 40, copy long 40, all video 40, no offer in ads 35, winners not built on 35,
   fallbacks 20/15/10. The top 4 go to the model as "POINTS TO WRITE". Point 1 is also the highlighted line on slide 2.
   Same data -> same 4 points, every run.
6. **One Haiku call** (`PROMPT.md`): `claude -p --model claude-haiku-5-5 --tools "" --disable-slash-commands
   --setting-sources "" --system-prompt ...` (2,755 token floor, no agent, no tools, no images). The model only writes.
7. **Checks, never a second call.** Bold tags and dashes are fixed by script. Word counts and headline length are logged, not
   retried. A number not in the fact sheet, broken JSON or a missing field = the deck is not built (logged). NEVER two calls.
8. **Build.** `build.py` fills `template.html`. Then commit and push.

## Writing rules (in PROMPT.md, apply to every deck)
- Plain, neutral, human, like an email sentence. No bold in body copy, no dashes, no hype, no pricing of craze&friends.
- Slide 3: exactly 4 points, 30 to 42 words each (the column must look full), headline 3 to 5 words.
  Each point: the finding with its numbers, why it costs a sale, the exact next move.
- Slide 2: line 1 buyer truth (may be generic), line 2 starts with "So", line 3 restates point 1 (22 to 32 words), highlighted.
- Truth rules: never recommend what they already do; never claim the site lacks something (only what the ads lack, never
  "anywhere"); never "nothing is proven" when ads run 60+ days; never quote catalog ads; never claim spend, budget, volume or
  results; every number must be in the fact sheet.
- No social links found on the site -> the social line is set by script, never guessed from ad placements.

## HARD RULE slide 2 layout (Thomas 2026-10-11)
Picture found -> two columns, text left, picture right, exactly as always. No picture (or the file is missing) -> text only,
flush left with the title, 78cqw wide, 2.1cqw font, fewer lines (class `noshot`, set by build.py). No third variant, never a
placeholder image.

## Mac automation (live 2026-10-11)
`cf_poll.py` on the Mac (`~/cf-decks`, mac-hub job `cf_decks`, every 6 h): HeyReach campaigns in `CAMPAIGNS` (649994 to 649998 original, plus the IMPACT A 668531/668533 to 668536 and B 668537 to 668541 campaigns since 2026-10-20, lists in `LISTS`), leads with an accepted or
existing connection -> `_private/cf_leads.json` (LinkedIn id -> slug, company, website; gitignored, copy it to the Mac after any lead change)
-> `deck_auto.py` (runs fully local on the Mac: proxies, Playwright, Claude token from AIOS .env) -> commit + push. Message 1 goes out 1 day
after the accept, the build takes about 3 minutes.
- Fallback: `404.html` (`build_fallback.py`) is served by GitHub Pages for every slug that has no deck yet, so a link is never dead. Regenerate it
  after any lead map change, commit it.
- State: `_private/cf_poll_state.json` on the Mac. `failed` is never retried (one model call only). To rebuild one, delete its entry and run
  `python3 _src/auto/cf_poll.py --slug <slug> --force`. `--dry` lists who would be built.
- Failures DM Thomas on Slack (the mac-hub alert channel is archived).

## Open
- No rerun path at all yet for a hard check failure: plan is to cut an unsupported sentence and fill a missing field by script.

## Tracking sheet (the one source of truth, read this before touching it)
Google Sheet "Craze&Friends | Meetings & Tracking" (id 1ZJp5PxD40R43vZRSMHY7KCYsBsjU3l-V7-Ao8Qqxb2U), tab **Presentation Log**. One tab, one row per lead who CONNECTED BACK in the 5 HeyReach campaigns (649994 to 649998), keyed by LinkedIn id (column E). Leads who did not connect never get a row (no deck is built for them). Purpose (Thomas 2026-10-11): full log of every presentation (tokens, built, retried or failed) matched to the lead who connected back, so a lead without a working presentation or a URL mismatch shows at once; then the funnel per lead (reply, interested, meeting, show up, closed, deal value). Connection back rate = connected rows / total leads in the 5 campaigns (from HeyReach). Everything lives here; the old tabs Deck Log and Connection Control are gone. No cost column on purpose, decks run on the Claude subscription (tokens are tracked, dollars are not).
- **Auto columns A:AC**: rewritten by cf_poll.py every 6 h from HeyReach + build state: connection status, Connected Yes/No, first seen connected, message 1 due (accept + 24 h), HeyReach message status and Replied, campaign status, last action, deck URL HeyReach sends, deck slug, deck status, built at, attempts, last build result, model calls, tokens, build seconds, live HTTP check (200 = real deck, 404 = fallback page), **Check** (OK or the exact problem: NO URL FIELD, URL MISMATCH, DECK FAILED, NO DECK n min after connect, NOT IN LEAD MAP), note or error. Never edit these by hand.
- **Manual columns AD:AK** (never touched by the poller; Claude fills them from replies and meetings): Reply date, Reply summary, Interested, Meeting booked date, Showed up, Closed, Deal value, Notes.
- **Reading it**: filter Connected = Yes for who accepted; Check not OK = lead without a working presentation; Connected = Yes and Deck status = built is the "got the deck" group; Replied/Interested/Meeting/Showed up/Closed give the funnel per sender, campaign and company.

## Performance tab (cf_perf.py, mac-hub job `cf_perf`, daily 04:00)
- Automated columns are B:E ONLY, all-time totals straight from HeyReach `GetOverallStats`, overwritten every run (no per-day rows), real numbers in 0.0% format:
  B connection back = connectionsAccepted / connectionsSent; C reply = totalMessageReplies / totalMessageStarted; D interested = autoTaggedInterested / totalMessageStarted;
  E meeting booking = (inbox conversations tagged "meeting..." OR Presentation Log AT Calendly booking, per lead) / totalMessageStarted. cf_track tags every booked lead "Meeting booked" itself; a manual tag in the inbox also counts.
- Four sections, set by header cells in column A: "All Campaigns" (A1, rows 2 to 7, all campaigns of each sender), the "Lists Ecom Leads ..." header (A11, rows 12 to 17, only the campaigns whose leads are 90%+ from HeyReach list 1013263, matched by profile URL), "IMPACT A (5k refund)" (A20, rows 21 to 26, campaigns 668531/668533 to 668536) and "IMPACT B (no 5k)" (A29, rows 30 to 35, campaigns 668537 to 668541), the last two since 2026-10-20; the A/B meeting count only includes leads of those campaigns. Under each header, rows match by the sender's full name (exactly as in HeyReach) plus "Total" (those senders added up as raw counts, then divided). Row 10 repeats the row 1 column headers.
- Tab **Copy**: the same 4 rates in C:F per copy row, over the campaigns that send that copy. "Ecom + Presentation" = the 5 original ecom campaigns, "IMPACT A (5k refund)" and "IMPACT B (no 5k)" = the A/B campaigns of 2026-10-20. A new copy row needs one line in `copies` in `cf_perf.py` (phrase in column A -> campaigns). G onwards is manual. New sender: type the name in A.
- F onwards (show up, closing, deal value, LTV) is manual, never touched. Empty cell = denominator 0 (nobody messaged yet).
- Run by hand: `python3 _src/auto/cf_perf.py --dry` (print only) or without `--dry`.
- Row order is stable (new connections are appended). Do not sort the tab, use a filter view.

## Deck tracking + bookings, the full pathway (cf_track.py, mac-hub job `cf_track`, every 4 h since 2026-10-16 evening, 15 min and 2 h before that, live 2026-10-12)
Sheet: Craze&Friends | Meetings & Tracking, https://docs.google.com/spreadsheets/d/1ZJp5PxD40R43vZRSMHY7KCYsBsjU3l-V7-Ao8Qqxb2U

**1. Booking link.** Every Book a call button (template, 404 fallback, every deck incl. the Apps decks from apps_doc.py, every case page) = https://calendly.com/og_crazeandfriends/30min, and every HeyReach message that carries a booking link uses the same one (Thomas, 2026-12-19: everything through the Calendly API). From 2026-11-12 to 2026-12-19 the decks carried Ryan's Google appointment page, which has no booking API, so no deck booking of that period could be matched.
Never any other link. Each deck tags the link with `utm_source=cf-deck&utm_campaign=<slug>&utm_content=<session id>`, Book clicks are counted on `a[href*="calendly.com"]`. The leads of the Apps campaigns (cf_apps.json) reach cf_track through `_private/cf_apps_leads.json`, written hourly by cf_apps.py. Calendly PAT: `CALENDLY_CRAZEANDFRIENDS_PAT` in AIOS .env (PC + Mac); no `users:read` scope, so the user URI is fixed in the script.

**2. How a deck reports.** Every deck (template.html, 404.html, all `*/index.html`) carries one tracking `<script>` before `</body>`. It sends small
beacons (`navigator.sendBeacon`, text/plain, no CORS preflight) to mac-hub `https://macbook-air-von-thomas.tail94ea31.ts.net/webhook/cf-deck-track`
(Tailscale Funnel to hub.py :8787; unrouted on purpose, hub appends every POST to `~/Desktop/AIOS/automations/mac-hub/logs/events.jsonl`).
Events per visit (one random session id each):
- `open` on load (referrer, user agent, screen width, timezone, language, slide count, phone or desktop)
- `slide` whenever a new deepest slide is reached
- `video` when a video is played (which one)
- `book` when the Book a call button is clicked
- `ping` every 30 s while the tab is visible (time on deck so far), `leave` on tab hidden / pagehide

**3. Who is NOT counted (us vs lead).**
- Our PC and Mac: on the tailnet the funnel resolves to a 100.x address and Chrome's Local Network Access blocks the beacon. Never counted.
- Any other device of ours / the senders: open any deck once with `?cfint=1` (e.g. https://crazeandfriends-cases.com/kiabi/?cfint=1). That browser
  is flagged in localStorage and never counted again on any deck. Undo with `?cfint=0`. A sender who opens a deck without this counts as a lead open.
- Bots and Playwright (`navigator.webdriver`).
- Link scanners (since 2026-10-14, `is_bot()` in cf_track.py). LinkedIn/Microsoft scans every link in a message within a minute of sending: a headless
  Chrome from Azure (Boydton, Dulles, Des Moines) with webdriver=false that loads slide 1 for ~2 s on a fast-forwarded clock (reports ~25 s and 13+
  pings) plus a second zero-width fetch. Every "open" in the log up to 2026-10-14 was one. Dropped when any of: ipinfo org is a data center /
  scanner company (Microsoft, Google, Amazon, LinkedIn, Cloudflare, mail security), pings > secs/30 + 1, window width 0, HeadlessChrome UA.
  Flag `bot` per session in the state file; such sessions never reach the Presentation Log or the open rate.
- Anything opened from Slovenia (we sit in Celje): cf_track.py drops every session whose IP country is SI (or, without IP location, timezone
  Europe/Ljubljana) from Presentation Log AL:AU and the open rate (NOT_COUNTED_CC, Thomas 2026-10-13). This catches every device of ours, cfint or not.

**4. Booking match (live 2026-10-12).** One Calendly link everywhere, no form question. Every booking becomes one Meetings row with THE LEAD in
column A, even when a colleague or business partner booked for them (Thomas: "if I forward it to my partner, my name should still be in as booked").
Evidence used: the deck tag (Book button carries `utm_source=cf-deck&utm_campaign=<slug>&utm_content=<session id>`, Calendly stores it on the
invitee), the tracked session behind that id (time, city from IP, browser timezone, phone/desktop), every campaign lead's facts from HeyReach
(name, emails, location; 6 campaigns incl. the paused healthcare one, cached 6 h in `_private/cf_hr_leads.json`), the HeyReach inbox (who got the
Calendly link or the deck link in a message, who mentioned a partner's name or email), Supabase ocean_leads (emails of 300k people and their
companies, so a colleague's work email resolves to the lead's company), and the invitee's timezone (country via zone.tab). Rules, first hit wins,
the reason lands in column M as a plain sentence:
0. internal: email domain actiscale/aementum/crazeandfriends or a team member's name -> row "INTERNAL: <name>".
1. deck tag: the deck's leads; booker is one of them by name or email -> that lead; one lead on the deck -> that lead ("booked by another person
   for this lead"); several leads (shared deck) -> the one who got the message, timezone tie-break; session opened from Serbia/Slovenia and the
   booker is no lead -> internal (the client clicking through).
2. email: booker email is a lead's email (HeyReach, then Supabase) -> lead. Work email domain = a lead's website (kiabi.fr = kiabi.com, free mail
   excluded), or Supabase knows the person and their company domain = a lead's website -> that lead, "booked by a colleague".
3. chat: booker name or email appears in a lead's HeyReach conversation -> that lead.
4. name: unique accent-free name match among all campaign leads (exact, or missing name part, or initial, or a typo) -> lead.
5. plain link: leads who were sent the Calendly link in HeyReach in the last 30 days, timezone fit, newest first -> best guess, marked CHECK.
6. timing: a deck opened or Book clicked within 2 h before the booking whose session timezone fits the booker -> best guess, CHECK.
7. nothing: row "<name> (no lead match)", CHECK; timezone Belgrade/Ljubljana -> INTERNAL instead.
**Every row fills itself (`enrich_row`, live 2026-10-16, Thomas: fully automatic, never ask).** On every run, every Meetings row (new and old, INTERNAL skipped) gets each empty cell of B email, C website, D LinkedIn, E company LinkedIn, F phone filled, filled cells are never touched. Sources in order: what Calendly put in the row (reminder number / phone question), the HeyReach lead profile (email, company page), the deck lead map (website), Supabase `ocean_leads` (email, domain, company LinkedIn, person_phone, company/imprint phone), then Prospeo `POST /enrich-person` with `enrich_mobile` (10 credits per revealed mobile, email + company website + company LinkedIn free with it, 0 on a miss, same person free again for 90 days). Prospeo is only asked while F is empty, waterfall lead LinkedIn URL -> work email -> first + last name + company website; a personal mobile wins, the company HQ line is the fallback, Supabase company phone last. Result cached per lead in the state file `phones`, a miss is retried after 30 days. Needs `PROSPEO_API_KEY`, `SUPABASE_PROJECT_REF`, `SUPABASE_DB_PASSWORD` in AIOS .env on the Mac. Talha Mahmood 2026-10-16: +923161115556 (HQ line, no personal mobile revealed), company page from HeyReach.
**Booked lead: sequence stop, tag, Supabase, Slack (live 2026-10-16).** For every active booking matched to a lead, cf_track runs three steps once, each retried every run until it worked (state `acted[lead] = {stop, tag, sb}`, a failure DMs Thomas): `StopLeadInCampaign` in the lead's campaign (HeyReach shows Paused / Finished, no follow-up goes out), `POST /lead/AddTags` "Meeting booked" on the lead (the HeyReach inbox shows it), and Supabase `ocean_leads.crazeandfriends_status = 'meeting booked'` with phone / email / domain gap-filled and `matched_sources` += "C&F Calendly booking <date>" (a lead the DB does not have yet is inserted, append-only, lead-database README §0). Every new non-internal booking posts one line to Slack #meeting-booked-notifier (same channel and `SLACK_USER_TOKEN` as the other clients' booking-tracker, once per invitee, state `slacked`). A new booking also runs cf_perf right away, so the Performance tab meeting rate never waits for 04:00. cf_perf counts meetings as the union of inbox tags containing "meeting" and Presentation Log AT (Calendly bookings), deduped per lead. Why: Talha Mahmood booked 2026-10-16 15:24 and was still InSequence with the tab at 0 meetings, because the tab counted tags only and nobody tags by hand.
**Runs clean or tells Thomas (self-check, live 2026-10-16 evening; Thomas: every 4 h, every run complete, no calendar task to check on it).** At the end of every run `issues_of` lists what is still undone: a booked lead with stop / tag / Supabase still open after the retry, a booking that matched no lead (needs the Lead override in Meetings N) or whose override matches nobody, a booking without its Slack post, a source that threw during enrich (Prospeo 429, Supabase down). A cell that stays empty because every source came back empty is not an issue. `report` DMs Thomas once per run at most: NEW the first time an issue is seen often enough (`ISSUE`: steps and match at once, Slack and enrich only when they survive two runs), STILL OPEN again after 24 h (7 days for an unmatched booking), resolved when an alerted issue is gone (state `issues`). A crash or a Calendly sync failure goes through `crashed`: traceback in the job log, one DM, at most once per 20 h while it keeps failing (`_private/cf_track_crash.json`); the mac-hub scheduler's own failure alerts go to an archived Slack channel, so this is the only bell. Every run writes the sheet's `Status` tab (last successful run, last run OK / FAILED, open issues, cadence). Outside the Mac: the mac-hub scheduler touches `logs/jobok/<job>` after every clean run and hub.py serves the age at `GET /jobok/<job>` (Tailscale Funnel https://macbook-air-von-thomas.tail94ea31.ts.net/jobok/cf_track); a cron on the Hetzner server reply-01 (`root@2.31.62.122`, `/opt/cf_watchdog/check.sh`, `40 */6 * * *`, token in `/opt/cf_watchdog/.env`, log `check.log`) checks it every 6 h and DMs Thomas when no clean run happened for 5 h or the Mac is unreachable. GitHub Actions would have been the natural home, but the PC's gh token has no `workflow` scope, so workflow files cannot be pushed from here. So: a bug on the Mac DMs within one run, a dead Mac DMs within 6 h, nothing to check by hand.
Reschedules keep the original row (key = root invitee, date in G updated), cancels get " (canceled)" in G. Column N "Lead override": type the lead's
name there and the Presentation Log uses that lead for AT; the row itself is never rewritten. A matched lead gets the lead's data in A:F (B = the
Calendly email when the lead booked themselves, else the lead's HeyReach email; E from Supabase), L = "Booked by <name>, <email>" when someone
else booked. Offline test harness with all rules: `%TEMP%\claude\...\scratchpad\test_match.py` (fake HeyReach/Supabase/sheet, no writes).

**5. What lands where (all automatic, every 4 h).**
- Presentation Log AL:AT, one value set per deck slug (column O), written to every row of that slug:
  Sessions from Slovenia (IP country SI, else timezone Europe/Ljubljana) are us in Celje and never count here or in the open rate (Thomas 2026-10-13);
  they stay in the state file only for the booking matcher.
  AL Deck opens, AM Deck sessions, AN First opened, AO Last opened, AP Deepest slide, AQ Time on deck (s), AR Videos played,
  AS Book clicks (clicks on Book a call), AT Meeting booked (Calendly) = date/time of an active booking. AD:AK stay manual and are never touched.
  AU Opened from = visitor locations per session (hub logs the public IP via X-Forwarded-For from the Funnel, ipinfo.io resolves City, CC,
  cached in the state file). Opens from Serbia (RS) are flagged "C&F?" because the client sits there and leads do not.
- **Meetings tracker since 2026-12-19 (Thomas): the sheet "Meetings" in Drive Customer Templates / Craze&Friends - ActiScale** (id 1QS_-bRNx0SKDnT8myCzGZ8ySejSxQSc8hco_6MZKswc, `MEET_SHEET` in cf_track.py), client template layout: A:F lead, G sender, H platform, I Conversation (chat doc), J Booked Date, K Event Date, L:Y manual (never written), AA key, AB booked by, AC matched by, AD lead override. The Meetings tab of the old sheet is frozen (its rows were copied over by `migrate_old`), Presentation Log and Performance stay in the old sheet. Column letters below (G, H, K to N) describe the old tab.
- Meetings tab: one row per booking, A:G the lead (name, email, website, LinkedIn, company LinkedIn, phone, event date + "(canceled)"), K = root
  invitee URI (key), L = Booked by (if not the lead), M = Matched by (the rule sentence, "CHECK" when it is a best guess), N = Lead override (manual).
  H Conversation = link to the chat doc `Chat Craze & Friends <lead>` in Drive "/Other/Chats" (messenger layout, `mac-hub/chat_doc.py` via `chat_docs`, SOP Meeting Chat Doc, `Desktop\SOPs\KPIs\Meeting Chat Doc.md`; `no thread found` when the inbox has no thread; a blank H is a bug), I:J (Outcome, $ Collected) stay manual. No tracker change ships without the chat doc. Header K1:N1 is kept current by the script.
- Performance tab column C "Presentation open rate per messaged lead": per sender and Total, all four sections (IMPACT A/B count only the leads whose Presentation Log campaign D is an A/B campaign). Messaged = Presentation Log J not empty/None;
  opened = that lead's deck has at least 1 open. Blank until someone is messaged. cf_perf.py owns B and D:F, cf_track owns C only.

**6. Moving parts.** Mac checkout ~/cf-decks, job wrapper `mac-hub/jobs/cf_track.py`, entry `cf_track` every 14400 s (timeout 1500) in
schedule_table.py (the wrapper does `git fetch` + `git merge --ff-only origin/main` first, so a pushed engine change is live within 4 h; plain `git pull` raced cf_decks' pull on FETCH_HEAD), state `_private/cf_track_state.json` (events byte offset + per session counts, v=2; slug totals are built at write time). Run by hand: `python3 _src/auto/cf_track.py`.
Test from the PC only with Playwright + `--host-resolver-rules=MAP macbook-air-von-thomas.tail94ea31.ts.net 185.40.234.37` and webdriver=false,
otherwise the tailnet block eats the beacons. New decks get the tracker from the template automatically.

**7. Limits.** Tracking is per person deck (column O = pslug); opens of the old company deck a lead was sent before 2026-11-14 are added to his row. Old/example decks are tracked but have no Log row.

## Sender on the last slide (2026-11-13)
The "Let's talk" slide shows the HeyReach sender of the lead's campaign: photo, name, title. Spec key `sender` (HeyReach `linkedInSenderFullName`, matched by first name), table `SENDERS` in `build.py` (16 senders, photos in `assets/team`). `cf_poll.py` passes the sender of the first connected lead of a slug to `deck_auto.py` (6th argument) and to the no ads data build. No or unknown sender = Ryan Ball, as on every deck built before. A new sender = one line in `SENDERS` plus a 475x594 photo in `assets/team`.

## Apps decks (cf_apps.py, hub job `cf_apps`, hourly, live 2026-12-19)
Only the ten running "Craze & Friends | <sender> | Apps" HeyReach campaigns (841536, 841544 to 841551, 841616), listed with list and sender in `cf_apps.json`. No other campaign is touched, and these ten are not in `cf_campaigns.json`, so `cf_poll.py` ignores them.
- Design: the flowing one page proposal, `_src/apps_doc.py` (why I reached out, offer 35% more new users in 90 days, steps, four cases with LoKation first, booking button + sender). The other decks stay on `build.py` + `template.html`.
- Address: every lead already has his link in the HeyReach field `URL`. The job builds the page at exactly that slug. A slug where an older deck already lives is never overwritten (Slack note instead).
- Two stages per lead: (1) page right away, company name as text; (2) once he is connected (message 1 with the link goes one day later) the logo is tried once per company with `tools/logo.py` (`app-<domain>.png`, nothing usable = name as text) and the page is rebuilt once with the connect date. After that it is final.
- Sender = the campaign's sender, same table and alias rule as `build.py` (Veljko, Đorđe, Nemanja, Jelena show Ognjen). "Running ads on Meta" in the opening line only when `metaAdsActive` > 0.
- State `_private/cf_apps_state.json`. Shares `_private/cf_poll.lock` with `cf_poll.py`. `--dry` counts, `--local` builds into `CF_OUT` without git.
- Tracking: the page sends the same events as the slide decks (5 sections = slides 1 to 5). Presentation Log rows for these leads are not wired yet (they are not in cf_poll's lead map).
