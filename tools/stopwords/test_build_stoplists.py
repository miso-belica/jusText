from collections import Counter

from build_stoplists import pick_stopwords


def test_picks_most_frequent_words_until_half_of_text_is_covered():
    counts = Counter({"a": 5, "the": 3, "cat": 1, "dog": 1})

    assert pick_stopwords(counts) == ["a"]
