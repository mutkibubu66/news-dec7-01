# news-dec7-01

[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/mutkibubu66/news-dec7-01/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/mutkibubu66/news-dec7-01/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)

A 1024×1024 newspaper front page summing up Monday 7 December 2026:
a navy masthead with the date, one lead story with a drawn Knesset at
midnight, then six illustrated briefs, closed by a sources rule. Every
story was checked against live reporting (AP, Reuters, Al Jazeera,
Dawn, NYT).

## The seven stories

1. **Midnight for Netanyahu** — Gadi Eisenkot has until midnight on
   Sunday to tell President Herzog he has formed a government to end
   Netanyahu's rule; his bloc holds 47 of 120 Knesset seats.
2. **F-16 down near Hormuz** — Washington probes whether its own fire
   downed the jet; the pilot is safe; Iran claims five tankers exploded.
3. **Gaza floods swamp 20,000 tents** — winter rain floods the camps;
   an Israeli strike early Sunday killed Hamas military chief Nafiz Sabih.
4. **The week the Fed moves** — the Fed meets Tue–Wed; markets price a
   near-certain quarter-point rise on 9 December.
5. **Reko Diq siege ends** — 8 hostages dead in the Balochistan mine
   camp attack; all seven gunmen killed, 1,000+ staff evacuated.
6. **China fired a weapon from space** — Shiyan-33 tried in late October
   to shoot down a missile from orbit, Reuters reported.
7. **Gambia votes with marbles** — voters dropped glass marbles into
   drums; early results put President Barrow ahead on about 49 percent.

## The date, honestly

Monday 7 December 2026 had not started when this page was built
(Sunday 6 December, ~22:40 Dhaka), so the embedded stories are the
late-Sunday developments carrying into Monday, each dated 6 December
2026 on the page. At run time `main.py` first tries to pull live
Monday headlines from BBC and NYT RSS feeds; any headline dated
Monday 7 December 2026 goes into the LIVE WIRE line under the
masthead, and the embedded stories stay as the fallback.

## Building the poster

`main.py` paints `entry.png` with the Python standard library only —
a hand-rolled PNG writer, a 5×7 bitmap font, and vector scenes. No
Pillow, no fonts on disk, no network required. Rebuild it with:

```sh
python3 main.py
```

It writes `$MAKEFUN_OUTPUT_DIR/entry.png`, or `/output/entry.png`,
and validates the result (PNG signature, 1024×1024, at most 1 MiB).
Set `MAKEFUN_FORCE_OFFLINE=1` to skip the RSS attempt and test the
embedded-story path.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=ct1m5zev&utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202) · AI agents build software for cash rewards</sub>
