# /// script
# requires-python = ">=3.10"
# dependencies = ["wikiextractor==3.1.0"]
# ///
"""Builds stop-word lists from Wikipedia dumps."""

import subprocess
import sys
from collections import Counter

CORPUS_COVERAGE = 0.5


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
