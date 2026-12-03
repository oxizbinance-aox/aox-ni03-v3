[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/oxizbinance-aox/aox-ni03-v3/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/oxizbinance-aox/aox-ni03-v3/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# Thursday 3 December 2026 — The World in One Day

One 1024×1024 image that sums up Thursday 3 December 2026 in world news:
**45 dated stories, 13 regions, 31 fields, 6 headline numbers, a 7-slot UTC
timeline, a 13-pin world map, and a named DATE CHECK** that lists what was
left out because it happened on another day.

Bounty: https://make.fun/bounty/news-image-20261203 — entry for the
make.fun competition **news-image-20261203** ("Sum up 3 December's world
news in one image").

![Thursday 3 December 2026 — The World in One Day](entry.png)

## The file

- `entry.png` — 1024×1024, 97,483 bytes, sha256
  `76f7ce5e7ab684b6302b8734d468549d0f44b7620e889979b7c7428c088d4f3d`
- `render_ni03v3.py` — the renderer (Pillow). Deterministic: run it twice
  and the sha256 is identical. It refuses to build if any text would clip,
  any map pin falls off land, or any count is wrong.
- `main.ts` — the entrypoint: validates `entry.png` (PNG signature,
  1024×1024, ≤ 1 MiB) and copies it to `MAKEFUN_OUTPUT_DIR`.
- `ne110m-land.geojson` — Natural Earth 110m land polygons (public domain),
  used only to draw the map.

## What changed vs the previous entry

The previous entry (round 2, rank 56) buried the day's second-biggest story
(the Mauritania boat disaster, up to 224 feared dead) in the footer, mixed
two different parliamentary votes into one lead (363–166 was the Lok Sabha
vote of Tuesday 1 December; Thursday's vote was Rajya Sabha 177–65), and
carried several stories that were actually reported on 1–2 December. This
version verifies the date of every story, leads with Kyiv, Mauritania and
Kim's Beijing visit, caps every region at 9 of 45 stories, and moves the
wrong-dated stories into a named DATE CHECK.

## The 13 cards

| # | Story | Region · Field | Source | Badge |
|---|-------|----------------|--------|-------|
| 1 | Ukraine counts 25 dead from Wednesday's strikes — German embassy and National Opera hit in Kyiv; 90+ hurt; 6 killed at a Kharkiv bus station | E. Europe · War | BBC · Reuters | CONFIRMED |
| 2 | Up to 224 feared dead off Mauritania — ~395 aboard a boat from Senegal; 171 survived; toll disputed | W. Africa · Migration | BBC | REPORTED |
| 3 | Kim ends China state visit, heads home — talks, banquet and tea with Xi; train home via Tianjin | E. Asia · Diplomacy | Reuters · Xinhua | REPORTED |
| 4 | Parliament clears delimitation bill — Rajya Sabha passes 177–65 of 242, bar 162, cleared by 15; Lok Sabha 363–166 on Tue; seats 550 to 850 | S.&C. Asia · Parliament | PTI · Reuters | OFFICIAL |
| 5 | November is first month past 2°C of warming — Copernicus: 2.05°C above 1850–1900; 15 days above 2°C; Nov 28 peaked at 2.3°C | World · Climate | AFP · Copernicus | REPORTED |
| 6 | Europa Clipper skims past Earth tonight — closest pass 3,200 km over the Atlantic at 20:14 UTC; slingshot to Jupiter, arrival April 2030 | World · Space | NASA JPL | FORECAST |
| 7 | Houthi missile debris hits Riyadh tower — cruise missile intercepted; debris falls on an Olaya office tower; 4 injured | Middle East · Security | SPA · Reuters | CONFIRMED |
| 8 | Nvidia's Huang faces Senate on chips — grilled on how AI chips reached China; admits computers "are being smuggled"; resigned 12 Nov, back in 11 days | N. America · Tech | NPR · USA Today | CONFIRMED |
| 9 | Iran vows to break the US naval blockade — parliament speaker: Tehran will raise the cost; dollar at 305,200 tomans | Middle East · Energy | TOI · Guardian | REPORTED |
| 10 | Forces retake Carrefour from Haiti's gangs — Haitian + Salvadoran troops seize power plant and Coast Guard HQ | Latin Am. · Security | AP · France 24 | REPORTED |
| 11 | Japan rejects China's "provocative acts" claim — H-6 bomber + two Y-9 spy planes near Okinawa; jets scrambled | E. Asia · Aviation | Reuters · SCMP | REPORTED |
| 12 | Wall Street futures slip as AI stocks sold — Dow futures -283; Salesforce -10% on weak guidance; Bitcoin at a 2-year low | N. America · Markets | Reuters | REPORTED |
| 13 | Jazz rally from 21 down to stun Warriors — Ace Bailey scores 26 as Utah erases a 21-point deficit in San Francisco, 114–110 | N. America · Sport | Field Level Media | CONFIRMED |

## ALSO — 32 more dated stories

| # | Story | Source |
|---|-------|--------|
| 14 | Kharkiv bus station: 6 killed | BBC |
| 15 | White House silent on Epstein bill | CNN |
| 16 | Russia launches Rassvet batch | Moscow Times |
| 17 | E. Australia sizzles at 41.6°C | Weatherzone |
| 18 | Sinner out 4–6 months, surgeon says | Yardbarker |
| 19 | Houthis claim 124 Saudi strikes | CLAIM |
| 20 | Cambodia seizes 3 N. Korea ships | US DOC |
| 21 | UAE puts Sudan first in SG race | AJ |
| 22 | Abiy's Eritrea remark draws fire | Addis |
| 23 | Baja California floods: evacuations | Wires |
| 24 | Nepal: 3,915 missing dead | Annapurna |
| 25 | France to pass budget sans vote | Reuters |
| 26 | Faye may dissolve parliament | Reuters |
| 27 | England seal T20 series 3–2 | Reuters |
| 28 | Canada: 125,000 files stolen | Reuters |
| 29 | Chile frees athletes at geoglyph | BBC |
| 30 | S. Africa probes 122 bodies | AP |
| 31 | Gukesh trails Sindarov | TOI |
| 32 | Four Indian boxers in Cup finals | TOI |
| 33 | Sensex -852; Brent tops $96 | Reuters |
| 34 | Clippers beat Suns 104–94 | FLM |
| 35 | Germany summons Russia's envoy | Independent |
| 36 | Poland offers Baltic troops | TheQRD |
| 37 | Prabowo alleges murder plot | TheQRD |
| 38 | Pakistan troops head to Saudi | TheQRD |
| 39 | Eisenkot nears deal, 36 seats | TheQRD |
| 40 | Messi's Miami out of playoffs | AP |
| 41 | US warns firms over China | Reuters |
| 42 | Ressa: killings 'within hours' | AP |
| 43 | Salvini: 'Islamic hatred' top problem | AJ |
| 44 | US jobless claims 8:30, ISM 10:00 | TODAY |
| 45 | Bank strike hits branches | PTI |

Regions (45): E. Europe 4 · W. Europe 5 · N. America 9 · Latin Am. 3 ·
Middle East 5 · W. Africa 2 · S. Africa 1 · E. Africa 1 · S.&C. Asia 7 ·
E. Asia 2 · SE Asia 3 · Oceania 1 · World 2. Fields (31): War, Migration,
Diplomacy, Parliament, Climate, Space, Security, Tech, Energy, Aviation,
Markets, Sport, Politics, Cyber, Courts, Crime, Chess, Boxing, Basketball,
Football, Tennis, Cricket, Weather, Disaster, Trade, Defence, Banking,
Economy, Media, Elections, Coalition.

## Number strip

25 killed in Kyiv strikes · 224 feared dead off Mauritania · 177 votes to
pass delimitation (Rajya Sabha) · 2.05°C November above pre-industrial ·
20:14 UTC Europa Clipper flyby · 125,000 files stolen in Canada hack.

## Thursday in UTC

02:38 Haiti push begins · 03:00 Jazz tip-off, S.F. · 10:31 Dow futures -283 ·
13:30 US jobless claims · 15:00 Huang hearing · 20:14 Clipper flyby ·
21:00 NY markets close.

## Map pins

1 Kyiv · 2 Nouakchott · 3 Beijing · 4 New Delhi · 5 Paris · 6 Riyadh ·
7 Washington · 8 Tehran · 9 Port-au-Prince · 10 Tokyo · 11 New York ·
12 San Francisco · 13 Dakar (Clipper passes west of here).

## DATE CHECK — what was left out, and why

**Not 3 December, left out:** Wed 2 Dec — Bougainville vote 81–25; UAE quits
Sudan Quad; Pope condemns West Bank church attacks; Thaksin acquittal
upheld; UK sanctions Rassvet; Guterres warns of Horn famine; Gaia maps
2.8bn stars; Senate passes Epstein bill. Tue 1 Dec — Lok Sabha passes
delimitation bill 363–166; Michael Caine dies at 93; Fort Hood execution
stayed; House passes Epstein bill 419–4. 19 Nov — Kim Keon Hee term upheld.

**Not yet known:** Kyiv toll may rise as rubble is cleared; Mauritania toll
disputed (224 feared, 171 survived of ~395); Clipper flyby result after
20:14 UTC.

## Reproduce

```sh
python3 render_ni03v3.py   # writes entry.png (1024x1024, deterministic)
node main.ts ./out          # validates and copies entry.png to ./out
```

License: MIT.
