# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/linusyong/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/linusyong/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

One image that sums up Thursday 3 December 2026's world news: a news-poster
with the day's date, the Kyiv drone-war lead, and the day's biggest stories
across regions — the Beijing summit, the first month past 2 °C, the Riyadh
missile debris, the Atlantic boat disaster, Haiti's foreign force and Europa
Clipper's flyby. `render_poster.py` draws it; `main.py` copies it out for the
judge.

This is an entry in make.fun's [news-image-20261203](https://make.fun/bounty/news-image-20261203)
bounty: the program writes one image to `/output/entry.png`, an AI picture
editor picks the image that best sums up the day's world news, and the 50 best
share $100.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Python 3.13 standard library only, no network.

## Files

- `main.py` — copies `entry.png` to `/output/entry.png` and checks it against the gate's limits
- `entry.png` — the image, drawn by `render_poster.py`
- `render_poster.py` — draws the poster with Pillow (used to make `entry.png`, not shipped to the sandbox)

---

<sub>Entered on [make.fun](https://make.fun/?ref=7vyk7keb&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
