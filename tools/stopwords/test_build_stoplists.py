"""Run with:
uv run --no-project --with pytest --with-requirements tools/stopwords/build_stoplists.py pytest tools/stopwords -o addopts=""
"""

import bz2
import shutil
from collections import Counter

import pytest
from build_stoplists import count_words, download_dump, extract_text, main, pick_stopwords

DUMP = """<mediawiki xmlns="http://www.mediawiki.org/xml/export-0.10/" xml:lang="sk">
  <siteinfo>
    <sitename>Wikipédia</sitename>
    <dbname>skwiki</dbname>
    <base>https://sk.wikipedia.org/wiki/Hlavn%C3%A1_str%C3%A1nka</base>
    <namespaces>
      <namespace key="0" case="first-letter" />
      <namespace key="10" case="first-letter">Šablóna</namespace>
    </namespaces>
  </siteinfo>
  <page>
    <title>Bratislava</title>
    <ns>0</ns>
    <id>1</id>
    <revision>
      <id>1</id>
      <text xml:space="preserve">{{Infobox mesto}}
'''Bratislava''' je [[hlavné mesto]] [[Slovensko|Slovenska]].</text>
    </revision>
  </page>
</mediawiki>
"""


def test_writes_stoplist_named_after_language(tmp_path):
    dumps = tmp_path / "dumps"
    dumps.mkdir()
    (dumps / "skwiki-latest-pages-articles.xml.bz2").write_bytes(bz2.compress(DUMP.encode("utf-8")))

    main(["sk"], dumps_dir=dumps, stoplists_dir=tmp_path / "stoplists")

    stoplist = tmp_path / "stoplists" / "Slovak.txt"
    assert stoplist.read_bytes() == b"bratislava\nje\nhlavn\xc3\xa9\n"


def test_accepts_language_codes_with_dashes(tmp_path):
    dumps = tmp_path / "dumps"
    dumps.mkdir()
    (dumps / "zh_yuewiki-latest-pages-articles.xml.bz2").write_bytes(bz2.compress(DUMP.encode("utf-8")))

    main(["zh-yue"], dumps_dir=dumps, stoplists_dir=tmp_path / "stoplists")

    assert (tmp_path / "stoplists" / "Cantonese.txt").exists()


def test_downloads_latest_dump_of_language_into_directory(tmp_path):
    mirror = tmp_path / "mirror" / "skwiki" / "latest"
    mirror.mkdir(parents=True)
    (mirror / "skwiki-latest-pages-articles.xml.bz2").write_bytes(b"dump")

    dump = download_dump("sk", tmp_path / "dumps", base_url=(tmp_path / "mirror").as_uri())

    assert dump == tmp_path / "dumps" / "skwiki-latest-pages-articles.xml.bz2"
    assert dump.read_bytes() == b"dump"


def test_keeps_already_downloaded_dump(tmp_path):
    existing = tmp_path / "skwiki-latest-pages-articles.xml.bz2"
    existing.write_bytes(b"old dump")

    dump = download_dump("sk", tmp_path, base_url=(tmp_path / "missing-mirror").as_uri())

    assert dump == existing
    assert dump.read_bytes() == b"old dump"


def test_interrupted_download_leaves_no_dump_behind(tmp_path, monkeypatch):
    mirror = tmp_path / "mirror" / "skwiki" / "latest"
    mirror.mkdir(parents=True)
    (mirror / "skwiki-latest-pages-articles.xml.bz2").write_bytes(b"dump")

    def copy_half_then_fail(source, target):
        target.write(source.read(2))
        raise ConnectionResetError

    monkeypatch.setattr(shutil, "copyfileobj", copy_half_then_fail)

    with pytest.raises(ConnectionResetError):
        download_dump("sk", tmp_path / "dumps", base_url=(tmp_path / "mirror").as_uri())

    assert not (tmp_path / "dumps" / "skwiki-latest-pages-articles.xml.bz2").exists()


def test_extracts_plain_text_from_compressed_wikipedia_dump(tmp_path):
    dump = tmp_path / "skwiki-latest-pages-articles.xml.bz2"
    dump.write_bytes(bz2.compress(DUMP.encode("utf-8")))

    text = " ".join(extract_text(dump))

    assert text.split() == ["Bratislava", "je", "hlavné", "mesto", "Slovenska."]


def test_counts_whitespace_separated_words_across_lines():
    lines = ["the cat and\tthe dog\n", "\n", "  the end\n"]

    assert count_words(lines) == Counter({"the": 3, "cat": 1, "and": 1, "dog": 1, "end": 1})


def test_counts_words_case_insensitively_because_justext_compares_them_lowercased():
    lines = ["V meste v lete\n", "Leto VO MESTE\n"]

    assert count_words(lines) == Counter({"v": 2, "meste": 2, "lete": 1, "leto": 1, "vo": 1})


def test_picks_most_frequent_words_until_half_of_text_is_covered():
    counts = Counter({"a": 5, "the": 3, "cat": 1, "dog": 1})

    assert pick_stopwords(counts) == ["a"]


def test_skips_numbers_and_punctuation_but_counts_them_in_the_text():
    counts = Counter({"the": 6, "1999": 4, "a": 4, ",": 3, "_": 1, "cat": 2})

    assert pick_stopwords(counts) == ["the", "a"]
