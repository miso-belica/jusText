from collections import Counter

from build_stoplists import count_words, pick_stopwords


def test_counts_whitespace_separated_words_across_lines():
    lines = ["the cat and\tthe dog\n", "\n", "  the end\n"]

    assert count_words(lines) == Counter({"the": 3, "cat": 1, "and": 1, "dog": 1, "end": 1})


def test_picks_most_frequent_words_until_half_of_text_is_covered():
    counts = Counter({"a": 5, "the": 3, "cat": 1, "dog": 1})

    assert pick_stopwords(counts) == ["a"]


def test_skips_numbers_and_punctuation_but_counts_them_in_the_text():
    counts = Counter({"the": 6, "1999": 4, "a": 4, ",": 3, "_": 1, "cat": 2})

    assert pick_stopwords(counts) == ["the", "a"]
