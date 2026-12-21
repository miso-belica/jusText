# Changelog

## Unreleased

## 5.1.1 (2026-12-21)
- **BUG FIX:** `<form>` starts a new paragraph and can appear in its `dom_path` and `xpath` [#100](https://github.com/miso-belica/jusText/pull/100).

## 5.1.0 (2026-12-09)
- **FEATURE:** Paragraph classification is about 3 times faster, the paragraph text is normalized only once instead of on every access [#94](https://github.com/miso-belica/jusText/pull/94).
- **BUG FIX:** `<ol>`, `<hr>`, HTML5 block elements and removed elements start a new paragraph [#96](https://github.com/miso-belica/jusText/pull/96).
- **BUG FIX:** A document without any element (empty, white-space or comment only) no longer raises `ParserError`, `justext()` returns no paragraphs.
- **FEATURE:** jusText requires plain `lxml` instead of `lxml[html_clean]`, the `lxml_html_clean` package is no longer installed with it. The same elements are removed before paragraph extraction as before [#97](https://github.com/miso-belica/jusText/issues/97).
- **BUG FIX:** A document whose root element is removed and contains another removed element, e.g. `<canvas><script>…</script></canvas>`, no longer raises `AssertionError`, `justext()` returns no paragraphs.
- **BUG FIX:** `preprocessor()` no longer empties `<nav>`, `<menu>`, `<dialog>` and `<footer>` in the DOM it is given, it changes only the copy it returns.

## 5.0.0 (2026-12-05)
- **BUG FIX:** The command line tool reads its input as bytes and decodes similar to browsers [#84](https://github.com/miso-belica/jusText/pull/84).
- **BUG FIX:** The stoplist can be any iterable of words [#87](https://github.com/miso-belica/jusText/pull/87).
- **INCOMPATIBLE CHANGE:** Python 2 is officially not supported anymore and the code keeping it alive is removed.

## 4.0.1 (2026-12-03)
- **BUG FIX:** Words separated only by white-space between inline elements are no longer glued together, e.g. `<b>Hello</b> <i>world</i>` gives `Hello world` instead of `Helloworld`.
- **BUG FIX:** `<noscript>`, `<svg>`, `<menu>`, `<dialog>`, `<canvas>`, `<audio>`, `<video>` and `<template>` elements are removed before paragraph extraction.

## 4.0.0 (2026-12-01)
- **INCOMPATIBLE CHANGE:** Requires Python 3.8 or newer. pip on older Pythons keeps installing 3.0.2.
- **FEATURE:** Officially support Python 3.10 to 3.15. Python 3.9 and below still work but are no longer tested in CI.
- **BUG FIX:** Respect UTF-8 and UTF-16 byte order marks when decoding HTML [#55](https://github.com/miso-belica/jusText/pull/55).
- **BUG FIX:** BOM characters (U+FEFF, U+FFFE) inside the text are treated as white-space.
- **BUG FIX:** Respect UTF-32 byte order marks when decoding HTML [#63](https://github.com/miso-belica/jusText/pull/63). A UTF-16 LE document whose first character after the BOM is U+0000 starts with the same bytes, so it is now decoded as UTF-32.
- **BUG FIX:** `decode_html()` with `errors="strict"` raises `JustextDecodeError` (both `JustextError` and `UnicodeDecodeError`) in every branch, not only in the fallback [#56](https://github.com/miso-belica/jusText/issues/56).
- **BUG FIX:** `<footer>` elements are removed before paragraph extraction, except a `<footer>` inside `<blockquote>` holding a quote attribution.
- **BUG FIX:** `<nav>` elements are removed before paragraph extraction.
- **BUG FIX:** `<figcaption>` starts a new paragraph, so a caption is no longer glued to the text following the `<figure>` element.
- **BUG FIX:** A paragraph containing the copyright symbol is demoted by one class instead of being rejected outright.
- **FEATURE:** New parameter `max_good_distance` (CLI `--max-good-distance`) can limit how far, in paragraphs, the context-sensitive classification looks for a good neighbouring paragraph. There is no limit by default, so the whole document is searched as before.
- **BUG FIX:** Context-sensitive classification takes linear time, pages with tens of thousands of short paragraphs no longer take minutes [#43](https://github.com/miso-belica/jusText/issues/43).
- **INCOMPATIBLE CHANGE:** Removed `get_prev_neighbour()` and `get_next_neighbour()` from `justext.core`. They were internal helpers of `revise_paragraph_classification()`.
- **BUG FIX:** Removed Latin-script words (English words, Roman numerals, wiki markup) from the stop-lists of non-Latin-script languages. Serbian is left as is, since it is written in both scripts.
- **BUG FIX:** Decode `<meta charset>` like browsers do, e.g. `iso-8859-1` as `windows-1252`, and bytes undefined in `windows-125x` as C1 controls [#58](https://github.com/miso-belica/jusText/issues/58).
- **BUG FIX:** Respect the encoding from the XML declaration of XHTML pages, e.g. `<?xml version="1.0" encoding="iso-8859-2"?>` [#26](https://github.com/miso-belica/jusText/issues/26).
- **BUG FIX:** A *short* heading close before *good* text is *near-good* again during context-sensitive classification, so *short* blocks around it are kept as documented. Broken since 3.0.0.

## 3.0.2 (2025-02-25)
- **BUG FIX:** Handle urllib imports in Python 2 and 3 correctly [#51](https://github.com/miso-belica/jusText/pull/51).

## 3.0.1 (2024-05-09)
- **BUG FIX:** Fix issue with new version of lxml [#48](https://github.com/miso-belica/jusText/pull/48).

## 3.0.0 (2021-10-21)
- **INCOMPATIBLE CHANGE:** Dropped support for Python 3.4 and below.
- **BUG FIX:** Don't join words separated only by `<br>` tag.
- **BUG FIX:** List available stop-lists alphabetically.

## 2.2.0 (2016-03-06)
- **INCOMPATIBLE CHANGE:** Stop words are case insensitive.
- **INCOMPATIBLE CHANGE:** Dropped support for Python 3.2
- **BUG FIX:** Preserve new lines from original text in paragraphs.

## 2.1.1 (2014-05-27)
- **BUG FIX:** Function `decode_html` now respects parameter `errors` when falling to `default_encoding` [#9](https://github.com/miso-belica/jusText/issues/9).

## 2.1.0 (2014-01-25)
- **FEATURE:** Added XPath selector to the paragrahs. XPath selector is also available in detailed output as `xpath` attribute of `<p>` tag [#5](https://github.com/miso-belica/jusText/pull/5).

## 2.0.0 (2013-08-26)
- **FEATURE:** Added pluggable DOM preprocessor.
- **FEATURE:** Added support for Python 3.2+.
- **INCOMPATIBLE CHANGE:** Paragraphs are instances of
  `justext.paragraph.Paragraph`.
- **INCOMPATIBLE CHANGE:** Script 'justext' removed in favour of
  command `python -m justext`.
- **FEATURE:** It's possible to enter an URI as input document in CLI.
- **FEATURE:** It is possible to pass unicode string directly.

## 1.2.0 (2011-08-08)
- **FEATURE:** Character counts used instead of word counts where possible in
  order to make the algorithm work well in the language independent
  mode (without a stoplist) for languages where counting words is
  not easy (Japanese, Chinese, Thai, etc).
- **BUG FIX:** More robust parsing of meta tags containing the information about
  used charset.
- **BUG FIX:** Corrected decoding of HTML entities &#128; to &#159;

## 1.1.0 (2011-03-09)
- First public release.
