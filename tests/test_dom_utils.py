import io

import pytest
from lxml import etree, html

from justext.core import html_to_dom, preprocessor


def test_remove_comments():
    dom = html.fromstring("<html><!-- comment --><body><h1>Header</h1><!-- comment --> text<p>footer</body></html>")

    expected = "<html><!-- comment --><body><h1>Header</h1><!-- comment --> text<p>footer</p></body></html>"
    returned = html.tostring(dom).decode("utf8")
    assert expected == returned

    dom = preprocessor(dom)

    expected = "<html><body><h1>Header</h1> text<p>footer</p></body></html>"
    returned = html.tostring(dom).decode("utf8")
    assert expected == returned


def test_remove_head_tag():
    html_string = (
        "<html><head><title>Title</title></head><body>"
        "<h1>Header</h1>"
        "<p><span>text</span></p>"
        "<p>footer <em>like</em> a boss</p>"
        "</body></html>"
    )

    dom = html.fromstring(html_string)
    returned = html.tostring(dom).decode("utf8")
    assert html_string == returned

    dom = preprocessor(dom)
    returned = html.tostring(dom).decode("utf8")
    expected = "<html><body><h1>Header</h1><p><span>text</span></p><p>footer <em>like</em> a boss</p></body></html>"
    assert expected == returned


def test_preprocess_simple_unicode_string():
    html_string = (
        "<html><head><title>Title</title></head><body>"
        "<h1>Header</h1>"
        "<p>pre<span>text</span>post<em>emph</em>popost</p>"
        "<p>footer <em>like</em> a boss</p>"
        "</body></html>"
    )

    dom = preprocessor(html_to_dom(html_string))
    returned = html.tostring(dom).decode("utf8")
    expected = (
        "<html><body>"
        "<h1>Header</h1>"
        "<p>pre<span>text</span>post<em>emph</em>popost</p>"
        "<p>footer <em>like</em> a boss</p>"
        "</body></html>"
    )
    assert expected == returned


def test_preprocess_simple_bytes_string():
    html_string = (
        b"<html><head><title>Title</title></head><body>"
        b"<h1>Header</h1>"
        b"<p>pre<span>text</span>post<em>emph</em>popost</p>"
        b"<p>footer <em>like</em> a boss</p>"
        b"  <!-- abcdefgh -->\n"
        b"</body></html>"
    )

    dom = preprocessor(html_to_dom(html_string))
    returned = html.tostring(dom).decode("utf8")
    expected = (
        "<html><body>"
        "<h1>Header</h1>"
        "<p>pre<span>text</span>post<em>emph</em>popost</p>"
        "<p>footer <em>like</em> a boss</p>"
        "  \n"
        "</body></html>"
    )
    assert expected == returned


def test_preprocess_simple_unicode_xhtml_string_with_declaration():
    html_string = (
        '<?xml version="1.0" encoding="windows-1250"?>'
        "<!DOCTYPE html>"
        '<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="sk" lang="sk">'
        "<head>"
        "<title>Hello World</title>"
        '<meta http-equiv="imagetoolbar" content="no" />'
        '<meta http-equiv="Content-Type" content="text/html; charset=windows-1250" />'
        "</head>"
        '<body id="index">'
        "</body>"
        "</html>"
    )

    dom = preprocessor(html_to_dom(html_string))
    returned = html.tostring(dom).decode("utf8")
    expected = '<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="sk" lang="sk"><body id="index"></body></html>'
    assert expected == returned


def test_preprocess_simple_bytes_xhtml_string_with_declaration():
    html_string = (
        b'<?xml version="1.0" encoding="windows-1250"?>'
        b"<!DOCTYPE html>"
        b'<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="sk" lang="sk">'
        b"<head>"
        b"<title>Hello World</title>"
        b'<meta http-equiv="imagetoolbar" content="no" />'
        b'<meta http-equiv="Content-Type" content="text/html; charset=windows-1250" />'
        b"</head>"
        b'<body id="index">'
        b"</body>"
        b"</html>"
    )

    dom = preprocessor(html_to_dom(html_string))
    returned = html.tostring(dom).decode("utf8")
    expected = '<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="sk" lang="sk"><body id="index"></body></html>'
    assert expected == returned


def test_lxml_do_not_hold_context_from_previous_parsing():
    """
    https://github.com/miso-belica/jusText/issues/17
    """
    html_to_dom("<justext></justext>")

    dom = html_to_dom("")

    assert dom.tag == "html"
    assert len(dom) == 0


def _preprocessed(html_string):
    return html.tostring(preprocessor(html.fromstring(html_string))).decode("utf8")


@pytest.mark.parametrize(
    "element",
    [
        "<script>run()</script>",
        "<style>p { color: red }</style>",
        "<!-- comment -->",
        "<noscript>enable <b>JavaScript</b></noscript>",
        "<svg><text>label</text></svg>",
        "<canvas>fallback</canvas>",
        "<audio>fallback</audio>",
        "<video>fallback</video>",
        "<template><p>text</p></template>",
        "<applet>fallback</applet>",
        "<button>Send</button>",
        "<input value='text'>",
        "<select><option>choice</option></select>",
        "<textarea>text</textarea>",
    ],
)
def test_element_is_removed_with_its_content_but_tail_stays(element):
    assert _preprocessed(f"<div><p>before</p>{element} tail</div>") == "<div><p>before</p> tail</div>"


@pytest.mark.parametrize("tag", ["iframe", "embed", "layer", "object"])
def test_element_is_removed_but_its_content_and_tail_stay(tag):
    returned = _preprocessed(f"<div><p>before</p><{tag}>content</{tag}> tail</div>")

    assert returned == "<div><p>before</p>content tail</div>"


def test_nested_elements_are_removed_but_their_content_stays():
    returned = _preprocessed(
        "<div><object>outer <object>inner <b>bold</b><iframe>frame</iframe></object></object></div>"
    )

    assert returned == "<div>outer inner <b>bold</b>frame</div>"


def test_param_of_object_is_removed():
    returned = _preprocessed("<div><object><param name='movie' value='a.swf'>fallback</object></div>")

    assert returned == "<div>fallback</div>"


def test_param_outside_of_object_is_removed_with_its_tail_kept():
    assert _preprocessed("<div>before<param name='movie' value='a.swf'>tail</div>") == "<div>beforetail</div>"


def test_stylesheet_link_and_base_are_removed_from_body():
    returned = _preprocessed(
        "<html><body>"
        "<base href='/base/'>"
        "<link rel='alternate StyleSheet' href='style.css'>"
        "<link rel='canonical' href='/page'>"
        "text"
        "</body></html>"
    )

    assert returned == '<html><body><link rel="canonical" href="/page">text</body></html>'


def test_style_attribute_is_removed():
    returned = _preprocessed("<div><p style='color: red' class='lead'>text</p></div>")

    assert returned == '<div><p class="lead">text</p></div>'


def test_image_is_renamed_to_img():
    dom = html.fromstring("<div><image src='photo.jpg'></image></div>")
    assert [element.tag for element in dom] == ["image"]

    assert html.tostring(preprocessor(dom)).decode("utf8") == '<div><img src="photo.jpg"></div>'


def test_xhtml_namespace_is_removed_from_tags():
    dom = etree.fromstring(
        "<html xmlns='http://www.w3.org/1999/xhtml'><body><p>text</p></body></html>", html.XHTMLParser()
    )
    assert dom.tag == "{http://www.w3.org/1999/xhtml}html"

    dom = preprocessor(dom)

    assert [element.tag for element in dom.iter()] == ["html", "body", "p"]


def test_elements_with_xhtml_namespace_are_removed():
    dom = etree.fromstring(
        "<html xmlns='http://www.w3.org/1999/xhtml'><body><script>run()</script><object><p>text</p></object></body></html>",
        html.XHTMLParser(),
    )

    dom = preprocessor(dom)

    assert [element.tag for element in dom.iter()] == ["html", "body", "p"]


def test_removed_root_element_is_emptied():
    dom = html.fromstring("<textarea class='big'>text</textarea>")
    assert dom.tag == "textarea"

    assert html.tostring(preprocessor(dom)).decode("utf8") == "<div></div>"


def test_removed_root_element_with_kept_content_becomes_div():
    dom = html.fromstring("<object data='movie.swf'><p>text</p></object>")
    assert dom.tag == "object"

    assert html.tostring(preprocessor(dom)).decode("utf8") == "<div><p>text</p></div>"


def test_preprocessor_returns_cleaned_copy_of_dom():
    dom = html.fromstring("<div><script>run()</script><p>text</p></div>")

    preprocessed = preprocessor(dom)

    assert html.tostring(preprocessed).decode("utf8") == "<div><p>text</p></div>"
    assert html.tostring(dom).decode("utf8") == "<div><script>run()</script><p>text</p></div>"


def test_preprocessor_accepts_element_tree():
    tree = html.parse(io.StringIO("<html><body><script>run()</script><p>text</p></body></html>"))

    preprocessed = preprocessor(tree)

    assert html.tostring(preprocessed.getroot()).decode("utf8") == "<html><body><p>text</p></body></html>"


def test_param_with_content_in_removed_root_object_keeps_its_content():
    dom = etree.fromstring(
        "<object xmlns='http://www.w3.org/1999/xhtml'><param>fallback</param></object>", html.XHTMLParser()
    )

    assert html.tostring(preprocessor(dom)).decode("utf8") == '<div xmlns="http://www.w3.org/1999/xhtml">fallback</div>'


@pytest.mark.parametrize("tag", ["nav", "menu", "dialog", "footer"])
def test_preprocessor_keeps_removed_block_element_in_given_dom(tag):
    html_string = f"<div><{tag}><a>link</a></{tag}><p>text</p></div>"
    dom = html.fromstring(html_string)

    preprocessed = preprocessor(dom)

    assert html.tostring(preprocessed).decode("utf8") == "<div><div></div><p>text</p></div>"
    assert html.tostring(dom).decode("utf8") == html_string


@pytest.mark.parametrize(
    "root",
    [
        "<param xmlns='http://www.w3.org/1999/xhtml'>fallback</param>",
        "<link xmlns='http://www.w3.org/1999/xhtml' rel='stylesheet'>text</link>",
    ],
)
def test_root_element_follows_the_rules_of_nested_elements(root):
    dom = etree.fromstring(root, html.XHTMLParser())

    assert html.tostring(preprocessor(dom)).decode("utf8") == '<div xmlns="http://www.w3.org/1999/xhtml"></div>'
