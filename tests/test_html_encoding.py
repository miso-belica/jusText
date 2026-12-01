# -*- coding: utf-8 -*-

from __future__ import absolute_import
from __future__ import division, print_function, unicode_literals

import codecs
import pytest

from justext.core import JustextDecodeError, JustextError, decode_html, html_to_dom


def assert_strings_equal(s1, s2):
    assert type(s1) is type(s2)
    assert s1 == s2


def test_unicode():
    html = "ľščťžýáíéäňúô Ł€"
    decoded_html = decode_html(html)

    assert_strings_equal(html, decoded_html)


def test_utf8_bytes():
    html = "ľščťžýáíéäňúô Ł€"
    decoded_html = decode_html(html.encode("utf8"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_1():
    html = '<meta http-equiv="Content-Type" content="text/html; charset=iso-8859-2"/> ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_2():
    html = '<meta content=text/html; charset=iso-8859-2 http-equiv="Content-Type"/> ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_3():
    html = "<meta content='text/html; charset=iso-8859-2' http-equiv=\"Content-Type\"/> ľščťžäňôě"
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_4():
    html = "<meta charset=iso-8859-2/> ľščťžäňôě"
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_5():
    html = '<meta charset="iso-8859-2"/> ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_6():
    html = "<meta charset=iso-8859-2/> ľščťžäňôě"
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_7():
    html = "<meta charset=iso-8859-2> ľščťžäňôě"
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_8():
    html = "<meta charset=iso-8859-2> ľščťžäňôě"
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_9():
    html = '<meta content=text/html; charset=iso-8859-2 http-equiv="Content-Type"/> ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_charset_outside_1():
    html = '<meta charset="iso-8859-2"/> charset="iso-fake-29" ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_charset_outside_2():
    html = '<meta content=text/html; charset=iso-8859-2 http-equiv="Content-Type"/> charset="iso-fake-29" ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_charset_outside_3():
    html = '<META HTTP-EQUIV="Content-Type" CONTENT="text/html; CHARSET=ISO-8859-2"> charset="iso-fake-29" ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_unknown_encoding_with_default_error_handler():
    html = "ľščťžäňôě"
    decoded = decode_html(html.encode("iso-8859-2"), default_encoding="iso-8859-2")
    assert decoded == html


def test_default_encoding():
    html = "ľščťžäňôě"
    decoded_html = decode_html(html.encode("iso-8859-2"), default_encoding="iso-8859-2")

    assert_strings_equal(html, decoded_html)


def test_given_encoding():
    html = "ľščťžäňôě"
    decoded_html = decode_html(html.encode("iso-8859-2"), encoding="iso-8859-2")

    assert_strings_equal(html, decoded_html)


def test_given_wrong_encoding():
    html = "ľščťžäňôě"
    decoded_html = decode_html(html.encode("iso-8859-2"), encoding="ASCII")

    assert_strings_equal("\ufffd" * len(html), decoded_html)


def test_utf8_bom_is_not_part_of_the_text():
    html = "<p>ľščťžýáíéäňúô Ł€</p>"
    decoded_html = decode_html(codecs.BOM_UTF8 + html.encode("utf8"))

    assert_strings_equal(html, decoded_html)


def test_utf8_bom_wins_over_meta():
    html = '<meta charset="iso-8859-2"/> ľščťžäňôě'
    decoded_html = decode_html(codecs.BOM_UTF8 + html.encode("utf8"))

    assert_strings_equal(html, decoded_html)


def test_utf16_bom_le():
    html = "<p>ľščťžýáíéäňúô Ł€</p>"
    decoded_html = decode_html(codecs.BOM_UTF16_LE + html.encode("utf-16-le"))

    assert_strings_equal(html, decoded_html)


def test_utf16_bom_be():
    html = "<p>ľščťžýáíéäňúô Ł€</p>"
    decoded_html = decode_html(codecs.BOM_UTF16_BE + html.encode("utf-16-be"))

    assert_strings_equal(html, decoded_html)


def test_utf32_bom_le():
    html = "<p>ľščťžýáíéäňúô Ł€</p>"
    decoded_html = decode_html(codecs.BOM_UTF32_LE + html.encode("utf-32-le"))

    assert_strings_equal(html, decoded_html)


def test_utf32_bom_be():
    html = "<p>ľščťžýáíéäňúô Ł€</p>"
    decoded_html = decode_html(codecs.BOM_UTF32_BE + html.encode("utf-32-be"))

    assert_strings_equal(html, decoded_html)


def test_utf16_le_starting_with_nul_is_read_as_utf32():
    # BOM + U+0000 in UTF-16 LE has the same first 4 bytes as the
    # UTF-32 LE BOM, so it is decoded as UTF-32. That is the trade-off
    # for supporting UTF-32 at all.
    html_bytes = codecs.BOM_UTF16_LE + "\x00<p>abc</p>".encode("utf-16-le")
    decoded_html = decode_html(html_bytes)

    assert_strings_equal(html_bytes.decode("utf-32", "replace"), decoded_html)


def test_given_encoding_wins_over_bom():
    decoded_html = decode_html(codecs.BOM_UTF8 + b"abc", encoding="iso-8859-1")

    assert_strings_equal("\xef\xbb\xbfabc", decoded_html)


def test_utf16_html_to_dom():
    html = "<html><body><p>ľščťž</p></body></html>"
    dom = html_to_dom(codecs.BOM_UTF16_LE + html.encode("utf-16-le"))

    assert_strings_equal("ľščťž", dom.text_content())


def test_xhtml_xml_declaration_encoding_html_to_dom():
    html = '<?xml version="1.0" encoding="iso-8859-2"?>\n<html><body><p>ľščťž</p></body></html>'
    dom = html_to_dom(html.encode("iso-8859-2"))

    assert_strings_equal("ľščťž", dom.text_content())


@pytest.mark.parametrize(
    "html, codec, kwargs",
    [
        pytest.param("ľščťžäňôě".encode("iso-8859-2"), "utf-8", {}, id="fallback-default"),
        pytest.param(b"\xff", "ascii", {"default_encoding": "ascii"}, id="fallback-ascii"),
        pytest.param(b"\xff", "utf-8", {"encoding": "utf-8"}, id="given-encoding"),
        pytest.param(b'<meta charset="utf-8"/> \xff', "utf-8", {}, id="meta-charset"),
        pytest.param(
            b'<meta charset="iso-fake-2"/> ' + "ľščťžäňôě".encode("iso-8859-2"), "utf-8", {}, id="unknown-meta-charset"
        ),
        pytest.param(codecs.BOM_UTF8 + b"\xff", "utf-8-sig", {}, id="utf8-bom"),
        # a lone high surrogate followed by a plain character
        pytest.param(codecs.BOM_UTF16_LE + b"\x00\xd8a\x00", "utf-16", {}, id="utf16-bom"),
        # a code point above U+10FFFF
        pytest.param(codecs.BOM_UTF32_LE + b"\x00\x00\x11\x00", "utf-32", {}, id="utf32-bom"),
    ],
)
def test_strict_mode_raises_decode_error(html, codec, kwargs):
    """The error is both a JustextError and the UnicodeDecodeError of the codec."""
    with pytest.raises(UnicodeDecodeError) as expected:
        html.decode(codec)

    with pytest.raises(JustextDecodeError) as raised:
        decode_html(html, errors="strict", **kwargs)

    assert isinstance(raised.value, JustextError)
    assert raised.value.args == expected.value.args


@pytest.mark.parametrize(
    "label, browser_encoding, text",
    [
        ("iso-8859-1", "cp1252", "“hi” €"),
        ("ISO-8859-1", "cp1252", "“hi” €"),
        ("gb2312", "gb18030", "镕 𠀀"),
        ("shift_jis", "cp932", "①"),
        ("euc-kr", "cp949", "똠"),
        ("utf-16", "utf-8", "ľščťž"),
        ("iso-8859-11", "cp874", "ไทย €"),
        ("logical", "iso8859-8", "שלום"),
        ("iso-8859-9", "cp1254", "“Merhaba” €"),
    ],
)
def test_meta_charset_label_is_decoded_like_browsers(label, browser_encoding, text):
    html = '<meta charset="%s"><p>%s</p>' % (label, text)
    decoded_html = decode_html(html.encode(browser_encoding))

    assert_strings_equal(html, decoded_html)


@pytest.mark.parametrize(
    "label, c1_controls",
    [
        ("iso-8859-1", "\x81\x8d\x8f\x90\x9d"),
        ("windows-1250", "\x81\x83\x88\x90\x98"),
        ("windows-1251", "\x98"),
        ("iso-8859-9", "\x81\x8d\x8e\x8f\x90\x9d\x9e"),
        ("windows-1258", "\x81\x8a\x8d\x8e\x8f\x90\x9a\x9d\x9e"),
    ],
)
def test_bytes_undefined_in_windows_codecs_are_decoded_like_browsers(label, c1_controls):
    html = '<meta charset="%s"><p>%s</p>' % (label, c1_controls)
    # latin-1 encodes each C1 control to the byte of the same value
    decoded_html = decode_html(html.encode("latin-1"), errors="strict")

    assert_strings_equal(html, decoded_html)
