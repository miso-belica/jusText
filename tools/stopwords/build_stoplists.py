# /// script
# requires-python = ">=3.10"
# dependencies = ["wikiextractor==3.1.0"]
# ///
"""Builds stop-word lists from Wikipedia dumps."""

import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

CORPUS_COVERAGE = 0.5
DUMPS_URL = "https://dumps.wikimedia.org"
USER_AGENT = "jusText-stoplist-builder (https://github.com/miso-belica/jusText)"


def download_dump(language_code, directory, base_url=DUMPS_URL):
    wiki = language_code.replace("-", "_") + "wiki"
    name = f"{wiki}-latest-pages-articles.xml.bz2"
    dump = Path(directory) / name
    if dump.exists():
        return dump
    dump.parent.mkdir(parents=True, exist_ok=True)

    # Wikimedia blocks requests without a descriptive User-Agent.
    request = Request(f"{base_url}/{wiki}/latest/{name}", headers={"User-Agent": USER_AGENT})
    partial = dump.with_name(name + ".part")
    with urlopen(request) as response, open(partial, "wb") as file:
        shutil.copyfileobj(response, file)
    partial.replace(dump)
    return dump


def extract_text(dump_path):
    command = [
        sys.executable, "-m", "wikiextractor.WikiExtractor", str(dump_path),
        "--text", "--no-templates", "--quiet", "--output", "-",
    ]
    with subprocess.Popen(command, stdout=subprocess.PIPE, encoding="utf-8") as process:
        yield from process.stdout
    if process.returncode:
        raise subprocess.CalledProcessError(process.returncode, command)


def count_words(lines):
    return Counter(word for line in lines for word in line.split())


def pick_stopwords(counts):
    total = counts.total()
    stopwords = []
    covered = 0
    for word, count in counts.most_common():
        if not any(c.isalpha() for c in word):
            continue
        stopwords.append(word)
        covered += count / total
        if covered >= CORPUS_COVERAGE:
            break
    return stopwords
