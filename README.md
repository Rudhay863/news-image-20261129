# news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Rudhay863/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Rudhay863/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-image newspaper front page summing up the real world news of **Sunday 29 November 2026**: Taiwan's local elections and nuclear referendum, Spain's snap general election, Spain's Davis Cup final run, the Kunar school blast in Afghanistan, the magnitude 5.0 quake off California, and Israel's unity-government talks — plus the Macy's 100th parade and the Gukesh–Sindarov chess draw in the footer strip. Every story was verified against live reporting from 29 November 2026 (Taiwan CEC, Reuters, BBC, The Hindu).

`main.py` (Python 3.13, standard library only) draws the whole page — masthead, six story cards with hand-drawn icons, footer strip — with a small built-in 5×7 bitmap font and a pure-stdlib PNG encoder. No network, fully deterministic: two runs produce byte-identical output.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The image is written to `out/entry.png` (1024×1024, under 1 MiB). A preview of the generated image is committed as `entry.png`.

---

Referral: https://make.fun/r/xk7vph3j

<sub>Entered on [make.fun](https://make.fun/?ref=xk7vph3j&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>
