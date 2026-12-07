import justext.paragraph
from justext.core import PathInfo
from justext.paragraph import Paragraph


def test_text_is_normalized_once_for_repeated_reads(monkeypatch):
    paragraph = Paragraph(PathInfo())
    paragraph.append_text("Hello   world")

    calls = []

    def counting_normalize_whitespace(text):
        calls.append(text)
        return text

    monkeypatch.setattr(justext.paragraph, "normalize_whitespace", counting_normalize_whitespace)

    for _ in range(3):
        assert paragraph.text == "Hello world"

    assert len(calls) == 1


def test_text_includes_text_appended_after_it_was_read():
    paragraph = Paragraph(PathInfo())
    paragraph.append_text("Hello")
    assert paragraph.text == "Hello"

    paragraph.append_text(" world")

    assert paragraph.text == "Hello world"
