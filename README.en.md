<p align="center">
  <img src="./docs/readme-cover.png" alt="WeChat Tech Review Writer" width="100%">
</p>

<p align="center">
  <a href="./CHANGELOG.md"><img alt="Release" src="https://img.shields.io/badge/release-v6.5.0-DC2626?style=flat-square"></a>
  <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-111827?style=flat-square"></a>
  <img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-374151?style=flat-square">
</p>

<p align="center">
  <a href="./README.md">中文</a> · <strong>English</strong>
</p>

> A zero-dependency Agent Skill for Chinese WeChat Official Account tech reviews: honest screenshot gates, deterministic Chinese de-AI linting, title/cover/body number reconciliation, 1.0x native-speed GIF compression, and clean-room MIT inline HTML export with two switchable pure-white themes.

![Dual Theme Comparison](./docs/theme_compare.png)

## Two Clean-Room MIT Themes

- **`mono-rgb` (default)**: strict pure grayscale (`R=G=B`), oversized watermark section numbers, 6–8 fine black underlines (`<u>...</u>`), balanced `1,600–2,200` CJK characters, zero reading-time banner, zero footer signature bloat.
- **`graphite-orange`**: light paper outer frame (`#F4F4F5`) + `677px` white sheet + `#27272A` charcoal headers + `#F97316` accent underlines for `2,500–3,500+` character deep multi-model benchmarks.

Zero AGPL code is copied anywhere in this repository.

## Quick Install

```text
Install this skill for me: https://github.com/zhengycsh/bananapai-gzh-writer
```

Or via `skills` CLI:

```bash
npx skills add zhengycsh/bananapai-gzh-writer
```

For web-only chat windows, paste [`dist/gzh-writer-lite.md`](./dist/gzh-writer-lite.md) before your notes.

## Quick Start

```bash
python scripts/zhuque_heuristic_check.py examples/sample_review.md --min-chars 2500 --max-chars 0
python scripts/check_title_sync.py --title "1400元账单打脸后我才懂：普通人根本用不着同时开5个AI会员，实测3步省下8成续费" --cover "1400元账单，只留1个" --body examples/sample_review.md
python scripts/md_to_gzh_html.py examples/sample_review.md -o out/sec.html --mode copy --theme mono-rgb
python scripts/validate_gzh_html.py out/sec.html --theme mono-rgb --sop-v4 --rgb-grayscale
python scripts/wrap_preview.py out/sec.html --title "Preview" -o out/preview.html
python -m unittest discover -s tests -v
```

## Boundaries & License

- Heuristic checks only flag explicit patterns (banned connectors, sentence-length variance, em-dashes, anchor density, numeric mismatches). They never guarantee detection bypass or replace human fact-checking.
- `gif_compress.py` requires `ffmpeg` on `PATH`; every other script uses Python 3.9+ stdlib only.
- MIT License · Copyright (c) 2026 zhengycsh. See [ATTRIBUTION.md](./ATTRIBUTION.md).
