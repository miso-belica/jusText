# jusText forks: what people change (deduplicated)

Scanned 2026-12-05. 95 forks, every branch fetched (1 fork, MarianaVera19987, is no longer readable).
334 commits are not in upstream by content. After removing upstream history that
upstream later rewrote, and your own commits that forks merely carry, they fall into
the groups below. Each group lists every fork with the same or a very similar change.

Status: **DONE** = upstream already has it, **GAP** = upstream still lacks it.

## 1. Already in upstream (no action)

| Change | Forks | Upstream equivalent |
|---|---|---|
| BOM / WHATWG charset decoding, UTF-32 BOM, `JustextDecodeError` in every branch | OsamaAnsar, Voyagerroc | 4.0.0 (#55, #56, #63) |
| CLI reads input as bytes, `--encoding`/`--enc-force` docs | mokshupadhyay, 3281831403 ("Feedback result" snapshot) | 5.0.0 (#84) |
| Stop-list may be any iterable | hellodengquan (round 01, #15) | 5.0.0 (#87) |
| Remove `<nav>`, `<footer>`, `<noscript>`, `<svg>`, `<menu>`, `<dialog>`, `<canvas>`, `<audio>`, `<video>`, `<template>`; `<figcaption>` boundary; BOM as white-space; copyright demotion; `max_good_distance`; Latin words out of non-Latin stop-lists | Voyagerroc, OsamaAnsar, w19930104q, 3281831403, mokshupadhyay (your commits, carried along) | 4.0.0 / 4.0.1 |
| **Words glued between inline elements** (`<b>Hello</b> <i>world</i>`) | mokshupadhyay, XenonMolecule (#0026), AroundtheGlobe (space after `<a>`/`<strong>`), PredictLeads (`text_node_separator` option) | 4.0.1 fixes the white-space case. See GAP 2.3 for the rest |
| Fast context-sensitive classification | prnake (`revise_paragraph_classification_fast`) | 4.0.0 (#43, linear time) |
| `lxml.html.clean` moved out of lxml >= 5.2 | XenonMolecule | `lxml[html_clean]` dependency |
| Bump lxml (dependabot) | FabioAyresInsper, Silentsoul04, garaud | lxml >= 4.4.2 |
| CodeQL actions v3 | hellodengquan, jacobyoby, OsamaAnsar, w19930104q, 3281831403 | in upstream |

## 2. Gaps worth porting (ranked)

### 2.1 Crashes on bad input (XenonMolecule, Helw150 commits)
Verified on upstream `main` today:
- `justext(b"", stoplist)` and whitespace-only input raise `lxml.etree.ParserError: Document is empty`.
- `<button><form>x</form></button>` raises `AssertionError` from `lxml_html_clean`.

Fork fix: return `[]` for empty/unparseable input; work around the `<form>`-in-`<button>` cleaner crash. Small, testable, real bug fixes.

### 2.2 `<strong>` treated like `<b>` (harveyaot, AroundtheGlobe)
Upstream only tracks `<b>` for headings-in-bold detection; `<strong>` is ignored. harveyaot also changes `bold` from a bool to a counter so nested `<b><b>` closes correctly. ~6 lines.

### 2.3 Glued words at other inline boundaries (XenonMolecule #0083, AroundtheGlobe, PredictLeads)
Still glued upstream: `<p><b>Hello</b><a>world</a></p>` → `Helloworld`. XenonMolecule fixes it at `<img>` and block `<address>` boundaries; AroundtheGlobe always adds a space after `<a>`/`<strong>`; PredictLeads makes the separator configurable (`text_node_separator=""`). The configurable option is the least risky for upstream since the default keeps current output.

### 2.4 Stop-lists
- **Croatian**, updated list (~9,900 words vs 2,463 now). Same file in two forks: zzl-ffzg (replaces `Croatian.txt`) and LavaScornedOven (adds `Croatian_corrected.txt`). From the Zagreb NLP group (FFZG).
- **Japanese**, new list, 109 words from WorldBrain/remove-stopwords: nittolese. Useless without 2.5, because Japanese has no spaces between words.

### 2.5 Chinese/Japanese mode (leogao2 / EleutherAI fork)
`zhja_mode=True`: counts stop-words by substring match and uses character count as the word count. EleutherAI used this for The Pile. Needs a design decision (option name, CJK stop-lists) before porting.

### 2.6 Configurable preprocessing (hellodengquan round 01/02)
Two independent attempts at the same idea: `justext.Preprocessor` / `CleaningPolicy` with per-rule switches (scripts, styles, comments, forms, embedded, head). Upstream already accepts a custom `preprocessor` callable, so this is a convenience API. Low priority.

### 2.7 Automatic stop-list language detection (w19930104q)
`stoplist_language="auto"` / `--stoplist-language=auto` + `justext.detect_language()`. Feature-sized; needs discussion.

## 3. Larger divergent forks (ideas, not direct ports)

- **XenonMolecule** (155 commits, own 4.x releases on PyPI-style fork): ML paragraph classifier (RandomForest / fastText, HF model), paragraph dedup, `<br>` → newline, `<pre>`/`<textarea>` whitespace kept, list markers for `<ol>`/`<ul>`, data tables rendered as Markdown, forum handlers (vBulletin, phpBB, XenForo, SMF, bbPress, StackExchange), mojibake/U+FFFD repair. Too opinionated to merge wholesale; 2.1 and 2.3 are the portable bits. `<br>`→newline and `<pre>` whitespace are candidate follow-ups.
- **idio** (2014-2015): `justitle()` title extraction, accept a pre-parsed lxml tree as well as raw HTML, expose heading size and `ParagraphMaker` for whitelisting. Accepting a parsed tree is the reusable idea.
- **LoreDema** (2019): `keep_tables_tags` keeps raw table HTML as a paragraph. Mutates the global `PARAGRAPH_TAGS` (a bug they then patched).
- **EleutherAI** forum tweak: marks every paragraph inside `<blockquote>` as bad. Too blunt for upstream.

## 4. Noise (ignore)
- Zahgon: functions stubbed out + a spec PDF (coding-exercise scaffold).
- jacobyoby: Claude Code commit-attribution hook/settings.
- harveyaot README edits, PredictLeads/XenonMolecule version bumps, `setup.py` tweaks.
- ~60 forks have no own commits, only old upstream history (`Stopwords in PY WIP`, `WIP` from 2015/2022).
