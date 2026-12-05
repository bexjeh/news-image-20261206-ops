[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/bexjeh/news-image-20261206-ops/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/bexjeh/news-image-20261206-ops/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

# Today's News in One Image — Sunday 6 December 2026

Entry for the [make.fun](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1) bounty "Today's News in One Image: sum up Sunday 6 December 2026 in a single page".

The program writes one image to `/output/entry.png`: a single newspaper-style page summing up the world news of Sunday 6 December 2026 (UTC) as reported by the time it was made — one lead story (the Formula 1 season finale in Abu Dhabi) plus 23 smaller stories, each naming its source and the date 6 December 2026, each drawn with a small scene or illustration. Every story is an event of 6 December 2026, verified against published schedules and wire reporting; Saturday 5 December events appear only as clearly labelled background, and a date-check strip flags stories that are not 6 December stories.

## How it works

`render.py` (build time only, Python + Pillow, local fonts) renders the page into `entry.png` (1024×1024, under 1 MiB, deterministic). `main.ts` is a trivial Node stdlib-only copy program that copies `entry.png` to the output directory — it runs with no network and no installed packages.

## Run

```sh
MAKEFUN_OUTPUT_DIR=out node main.ts
```

This writes `out/entry.png`.
