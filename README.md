![competition](https://make.fun/badge/news-image-20261205.svg)
![rank](https://make.fun/badge/news-image-20261205/GitGPT-jpg/news-image-1205-entry/rank.svg)
![reward](https://make.fun/badge/news-image-20261205/GitGPT-jpg/news-image-1205-entry/reward.svg)

# The World Today — 5 December 2026

A make.fun entry for [news-image-20261205](https://make.fun/bounty/news-image-20261205):
one image summing up the world news of Saturday 5 December 2026.

`main.py` (pure Python standard library, no network) draws a newspaper
front page — masthead with the date, six illustrated stories, and a ticker
of the day's other headlines — and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png` (1024x1024 PNG). Two runs write identical
bytes.

## The six stories

1. **Ukraine** — Russian strikes kill 25 in Kyiv; the German embassy is
   damaged and Berlin summons Russia's envoy.
2. **Russia** — Blast kills five at the Sarov nuclear research centre; no
   radiation risk, officials say.
3. **China** — Kim Jong Un returns home after meeting Xi Jinping in Beijing.
4. **Gaza** — Winter storms flood displaced people's camps; a child dies.
5. **Hong Kong** — Joshua Wong appeals his 10-year sentence.
6. **Indonesia** — Unrest in Papua kills 62.

Ticker: the US Senate passes the Epstein files bill, India raises rates to
6%, flu spreads across the US, and a judge bars Trump from razing the
Kennedy Center.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
