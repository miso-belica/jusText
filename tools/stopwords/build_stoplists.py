# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Builds stop-word lists from Wikipedia dumps."""

from collections import Counter

CORPUS_COVERAGE = 0.5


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
