import re

from .utils import normalize_whitespace, normalize_words

HEADINGS_PATTERN = re.compile(r"\bh\d\b")


class Paragraph:
    """Object representing one block of text in HTML."""

    def __init__(self, path):
        self.dom_path = path.dom
        self.xpath = path.xpath
        self.text_nodes = []
        self._text = None
        self.chars_count_in_links = 0
        self.tags_count = 0
        self.class_type = ""  # short | neargood | good | bad

    @property
    def is_heading(self):
        return bool(HEADINGS_PATTERN.search(self.dom_path))

    @property
    def is_boilerplate(self):
        return self.class_type != "good"

    @property
    def text(self):
        if self._text is None:
            text = "".join(self.text_nodes)
            self._text = normalize_whitespace(text.strip())
        return self._text

    def __len__(self):
        return len(self.text)

    @property
    def words_count(self):
        return len(self.text.split())

    def contains_text(self):
        return bool(self.text_nodes)

    def append_text(self, text):
        text = normalize_whitespace(text)
        self.text_nodes.append(text)
        self._text = None
        return text

    def stopwords_count(self, stopwords):
        return sum(word in stopwords for word in normalize_words(self.text).split())

    def stopwords_density(self, stopwords):
        if self.words_count == 0:
            return 0

        return self.stopwords_count(stopwords) / self.words_count

    def links_density(self):
        text_length = len(self.text)
        if text_length == 0:
            return 0

        return self.chars_count_in_links / text_length
