# -*- coding: utf-8 -*-

from __future__ import absolute_import
from __future__ import division, print_function, unicode_literals

import codecs
import pytest

from justext.core import JustextDecodeError, JustextError, decode_html, html_to_dom


def assert_strings_equal(s1, s2):
    assert type(s1) == type(s2)
    assert s1 == s2


def assert_strict_decode_error(html, codec, **kwargs):
    """The error is both a JustextError and the UnicodeDecodeError of the codec."""
    with pytest.raises(UnicodeDecodeError) as expected:
        html.decode(codec)

    with pytest.raises(JustextDecodeError) as raised:
        decode_html(html, errors='strict', **kwargs)

    assert raised.value.args == expected.value.args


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
    html = '<meta content=\'text/html; charset=iso-8859-2\' http-equiv="Content-Type"/> ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_4():
    html = '<meta charset=iso-8859-2/> ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_5():
    html = '<meta charset="iso-8859-2"/> ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_6():
    html = '<meta charset=iso-8859-2/> ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_7():
    html = '<meta charset=iso-8859-2> ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"))

    assert_strings_equal(html, decoded_html)


def test_meta_detection_8():
    html = '<meta charset=iso-8859-2> ľščťžäňôě'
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


def test_unknown_encoding_in_strict_mode():
    html = 'ľščťžäňôě'
    with pytest.raises(JustextError):
        decode_html(html.encode("iso-8859-2"), errors='strict')


def test_unknown_encoding_in_strict_mode_is_decode_error():
    assert_strict_decode_error(b"\xff", "ascii", default_encoding="ascii")


def test_unknown_encoding_with_default_error_handler():
    html = 'ľščťžäňôě'
    decoded = decode_html(html.encode("iso-8859-2"), default_encoding="iso-8859-2")
    assert decoded == html


def test_default_encoding():
    html = 'ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"), default_encoding="iso-8859-2")

    assert_strings_equal(html, decoded_html)


def test_given_encoding():
    html = 'ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"), encoding="iso-8859-2")

    assert_strings_equal(html, decoded_html)


def test_given_encoding_in_strict_mode():
    assert_strict_decode_error(b"\xff", "utf-8", encoding="utf-8")


def test_given_wrong_encoding():
    html = 'ľščťžäňôě'
    decoded_html = decode_html(html.encode("iso-8859-2"), encoding="ASCII")

    assert_strings_equal("\ufffd" * len(html), decoded_html)


def test_fake_encoding_in_meta():
    html = '<meta charset="iso-fake-2"/> ľščťžäňôě'

    with pytest.raises(JustextError):
        decode_html(html.encode("iso-8859-2"), errors='strict')


def test_meta_encoding_in_strict_mode():
    assert_strict_decode_error(b'<meta charset="utf-8"/> \xff', "utf-8")


def test_utf8_bom_is_not_part_of_the_text():
    html = '<p>ľščťžýáíéäňúô Ł€</p>'
    decoded_html = decode_html(codecs.BOM_UTF8 + html.encode("utf8"))

    assert_strings_equal(html, decoded_html)


def test_utf8_bom_wins_over_meta():
    html = '<meta charset="iso-8859-2"/> ľščťžäňôě'
    decoded_html = decode_html(codecs.BOM_UTF8 + html.encode("utf8"))

    assert_strings_equal(html, decoded_html)


def test_utf8_bom_in_strict_mode():
    assert_strict_decode_error(codecs.BOM_UTF8 + b"\xff", "utf-8-sig")


def test_utf16_bom_le():
    html = '<p>ľščťžýáíéäňúô Ł€</p>'
    decoded_html = decode_html(codecs.BOM_UTF16_LE + html.encode("utf-16-le"))

    assert_strings_equal(html, decoded_html)


def test_utf16_bom_in_strict_mode():
    # a lone high surrogate followed by a plain character
    html = codecs.BOM_UTF16_LE + b"\x00\xd8" + "a".encode("utf-16-le")
    assert_strict_decode_error(html, "utf-16")


def test_utf16_bom_be():
    html = '<p>ľščťžýáíéäňúô Ł€</p>'
    decoded_html = decode_html(codecs.BOM_UTF16_BE + html.encode("utf-16-be"))

    assert_strings_equal(html, decoded_html)


def test_utf32_bom_le():
    html = '<p>ľščťžýáíéäňúô Ł€</p>'
    decoded_html = decode_html(codecs.BOM_UTF32_LE + html.encode("utf-32-le"))

    assert_strings_equal(html, decoded_html)


def test_utf32_bom_in_strict_mode():
    # a code point above U+10FFFF
    html = codecs.BOM_UTF32_LE + b"\x00\x00\x11\x00"
    assert_strict_decode_error(html, "utf-32")


def test_utf32_bom_be():
    html = '<p>ľščťžýáíéäňúô Ł€</p>'
    decoded_html = decode_html(codecs.BOM_UTF32_BE + html.encode("utf-32-be"))

    assert_strings_equal(html, decoded_html)


def test_utf16_le_starting_with_nul_is_read_as_utf32():
    # BOM + U+0000 in UTF-16 LE has the same first 4 bytes as the
    # UTF-32 LE BOM, so it is decoded as UTF-32. That is the trade-off
    # for supporting UTF-32 at all.
    html_bytes = codecs.BOM_UTF16_LE + '\x00<p>abc</p>'.encode("utf-16-le")
    decoded_html = decode_html(html_bytes)

    assert_strings_equal(html_bytes.decode("utf-32", "replace"), decoded_html)


def test_given_encoding_wins_over_bom():
    decoded_html = decode_html(codecs.BOM_UTF8 + b"abc", encoding="iso-8859-1")

    assert_strings_equal("\xef\xbb\xbfabc", decoded_html)


def test_utf16_html_to_dom():
    html = '<html><body><p>ľščťž</p></body></html>'
    dom = html_to_dom(codecs.BOM_UTF16_LE + html.encode("utf-16-le"))

    assert_strings_equal("ľščťž", dom.text_content())


@pytest.mark.parametrize("html, codec, kwargs", [
    pytest.param("ľščťžäňôě".encode("iso-8859-2"), "utf-8", {}, id="fallback-default"),
    pytest.param(b"\xff", "ascii", {"default_encoding": "ascii"}, id="fallback-ascii"),
    pytest.param(b"\xff", "utf-8", {"encoding": "utf-8"}, id="given-encoding"),
    pytest.param(b'<meta charset="utf-8"/> \xff', "utf-8", {}, id="meta-charset"),
    pytest.param(b'<meta charset="iso-fake-2"/> ' + "ľščťžäňôě".encode("iso-8859-2"), "utf-8", {}, id="unknown-meta-charset"),
    pytest.param(codecs.BOM_UTF8 + b"\xff", "utf-8-sig", {}, id="utf8-bom"),
    # a lone high surrogate followed by a plain character
    pytest.param(codecs.BOM_UTF16_LE + b"\x00\xd8a\x00", "utf-16", {}, id="utf16-bom"),
    # a code point above U+10FFFF
    pytest.param(codecs.BOM_UTF32_LE + b"\x00\x00\x11\x00", "utf-32", {}, id="utf32-bom"),
])
def test_strict_mode_raises_decode_error(html, codec, kwargs):
    """The error is both a JustextError and the UnicodeDecodeError of the codec."""
    with pytest.raises(UnicodeDecodeError) as expected:
        html.decode(codec)

    with pytest.raises(JustextDecodeError) as raised:
        decode_html(html, errors="strict", **kwargs)

    assert raised.value.args == expected.value.args
