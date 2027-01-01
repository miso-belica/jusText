import os
import pkgutil
import re
import sys
import unicodedata

# BOM (U+FEFF) and its byte-swapped counterpart (U+FFFE) are not matched by
# `\s` but they carry no visible content, so treat them as white-space.
MULTIPLE_WHITESPACE_PATTERN = re.compile(r"[\s﻿￾]+")
ONLY_WHITESPACE_PATTERN = re.compile(r"\A[\s﻿￾]*\Z")


def normalize_whitespace(text):
    """
    Translates multiple whitespace into single space character.
    If there is at least one new line character chunk is replaced
    by single LF (Unix new line) character.
    """
    return MULTIPLE_WHITESPACE_PATTERN.sub(_replace_whitespace, text)


def _replace_whitespace(match):
    """Normalize all spacing characters that aren't a newline to a space."""
    text = match.group()
    return "\n" if "\n" in text or "\r" in text else " "


def normalize_words(text):
    """
    Returns the text in the form used to compare its words with stop words. The
    same letter can be one precomposed character or a base with combining marks.
    """
    return unicodedata.normalize("NFC", text).lower()


def is_blank(string):
    """
    Returns `True` if string contains only white-space characters
    or is empty. Otherwise `False` is returned.
    """
    return not string or bool(ONLY_WHITESPACE_PATTERN.match(string))


def get_stoplists():
    """Returns a collection of built-in stop-lists."""
    path_to_stoplists = os.path.dirname(sys.modules["justext"].__file__)
    path_to_stoplists = os.path.join(path_to_stoplists, "stoplists")

    stoplist_names = []
    for filename in os.listdir(path_to_stoplists):
        name, extension = os.path.splitext(filename)
        if extension == ".txt":
            stoplist_names.append(name)

    return frozenset(stoplist_names)


def get_stoplist(language):
    """Returns an built-in stop-list for the language as a set of words."""
    file_path = os.path.join("stoplists", f"{language}.txt")
    try:
        stopwords = pkgutil.get_data("justext", file_path)
    except OSError:
        raise ValueError(
            f"Stoplist for language '{language}' is missing. "
            "Please use function 'get_stoplists' for complete list of stoplists "
            "and feel free to contribute by your own stoplist."
        )

    return frozenset(normalize_words(w.decode("utf8")) for w in stopwords.splitlines())
