"""
Copyright (c) 2011 Jan Pomikalek

This software is licensed as described in the file LICENSE.rst.
"""

import codecs
import copy
import re
from collections import Counter
from contextlib import suppress
from itertools import repeat
from xml.sax.handler import ContentHandler

import lxml.etree
import lxml.html
import lxml.sax

from .paragraph import Paragraph
from .utils import is_blank

MAX_LINK_DENSITY_DEFAULT = 0.2
LENGTH_LOW_DEFAULT = 70
LENGTH_HIGH_DEFAULT = 200
STOPWORDS_LOW_DEFAULT = 0.30
STOPWORDS_HIGH_DEFAULT = 0.32
NO_HEADINGS_DEFAULT = False
# Short and near-good headings within MAX_HEADING_DISTANCE characters before
# a good paragraph are classified as good unless --no-headings is specified.
MAX_HEADING_DISTANCE_DEFAULT = 200
# Maximum distance (in paragraphs) of a short/near-good paragraph from a good
# paragraph for the good one to be taken into account as its neighbour.
MAX_GOOD_DISTANCE_DEFAULT = None
PARAGRAPH_TAGS = frozenset(
    {
        "address",
        "article",
        "aside",
        "body",
        "blockquote",
        "caption",
        "center",
        "col",
        "colgroup",
        "dd",
        "details",
        "dir",
        "div",
        "dl",
        "dt",
        "fieldset",
        "figcaption",
        "figure",
        "footer",
        "form",
        "header",
        "hgroup",
        "hr",
        "legend",
        "main",
        "ol",
        "optgroup",
        "option",
        "p",
        "pre",
        "search",
        "section",
        "summary",
        "table",
        "td",
        "textarea",
        "tfoot",
        "th",
        "thead",
        "tr",
        "ul",
        "li",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
    }
)
DEFAULT_ENCODING = "utf8"
DEFAULT_ENC_ERRORS = "replace"
CHARSET_META_TAG_PATTERN = re.compile(rb"""<meta[^>]+charset=["']?([^'"/>\s]+)""", re.IGNORECASE)
XML_DECLARATION_ENCODING_PATTERN = re.compile(rb"""\s*<\?xml[^>]+encoding=["']([^'"]+)""")
# <meta charset> labels that browsers decode with another codec than Python does
# https://encoding.spec.whatwg.org/#names-and-labels
_BROWSER_CODEC_LABELS = {
    "cp1252": [
        "ansi_x3.4-1968",
        "ascii",
        "cp819",
        "csisolatin1",
        "ibm819",
        "iso-8859-1",
        "iso-ir-100",
        "iso8859-1",
        "iso88591",
        "iso_8859-1",
        "iso_8859-1:1987",
        "l1",
        "latin1",
        "us-ascii",
        "x-cp1252",
    ],
    "gb18030": [
        "chinese",
        "csgb2312",
        "csiso58gb231280",
        "gb2312",
        "gb_2312",
        "gb_2312-80",
        "gbk",
        "iso-ir-58",
        "x-gbk",
    ],
    # close to browsers, not identical: a few code points differ (0x8160 is U+FF5E, not U+301C)
    "cp932": ["csshiftjis", "ms932", "ms_kanji", "shift-jis", "shift_jis", "sjis", "windows-31j", "x-sjis"],
    "cp949": [
        "cseuckr",
        "csksc56011987",
        "euc-kr",
        "iso-ir-149",
        "korean",
        "ks_c_5601-1987",
        "ks_c_5601-1989",
        "ksc5601",
        "ksc_5601",
        "windows-949",
    ],
    # an ASCII-compatible <meta> can't be in UTF-16, browsers use UTF-8 then
    "utf-8": ["utf-16", "utf-16le", "utf-16be"],
    "cp874": ["dos-874", "iso-8859-11", "iso8859-11", "iso885911", "tis-620", "windows-874"],
    "iso8859-8": ["csiso88598i", "iso-8859-8-i", "logical"],
    "cp1254": [
        "csisolatin5",
        "iso-8859-9",
        "iso-ir-148",
        "iso8859-9",
        "iso88599",
        "iso_8859-9",
        "iso_8859-9:1989",
        "l5",
        "latin5",
    ],
}
_CODEC_BY_LABEL = {label: codec for codec, labels in _BROWSER_CODEC_LABELS.items() for label in labels}
# windows codecs whose undefined bytes are all in 0x80-0x9F, browsers decode them to C1 controls
_C1_CONTROL_CODECS = frozenset({"cp1250", "cp1251", "cp1252", "cp1254", "cp1258"})
LIST_XPATH_PATTERN = re.compile(r".*/(?:ul|ol)\[\d+\]")
GOOD_OR_BAD = {"good", "bad"}
GOOD_BAD_OR_NEARGOOD = GOOD_OR_BAD | {"neargood"}


class JustextError(Exception):
    "Base class for jusText exceptions."


class JustextInvalidOptions(JustextError):
    pass


class JustextDecodeError(JustextError, UnicodeDecodeError):
    "Raised when the HTML can't be decoded to Unicode with `errors='strict'`."


def html_to_dom(html, default_encoding=DEFAULT_ENCODING, encoding=None, errors=DEFAULT_ENC_ERRORS):
    """Converts HTML to DOM."""
    if isinstance(html, str):
        decoded_html = html
        # encode HTML for case it's XML with encoding declaration
        forced_encoding = encoding if encoding else default_encoding
        html = html.encode(forced_encoding, errors)
    else:
        decoded_html = decode_html(html, default_encoding, encoding, errors)

    try:
        try:
            dom = lxml.html.fromstring(decoded_html, parser=lxml.html.HTMLParser())
        except ValueError:
            # Unicode strings with encoding declaration are not supported.
            # for XHTML files with encoding declaration, use the declared encoding
            # the HTML parser ignores the XML declaration, so pass the already decoded text in a known encoding
            dom = lxml.html.fromstring(decoded_html.encode("utf-8"), parser=lxml.html.HTMLParser(encoding="utf-8"))
    except lxml.etree.ParserError:
        # only the document without any element (empty, white-space or comments only) behaves like `<html></html>`
        dom = lxml.html.Element("html")

    return dom


def _decode(data, encoding, errors):
    try:
        return data.decode(encoding, errors)
    except UnicodeDecodeError as e:
        raise JustextDecodeError(*e.args)


def _decode_as_c1_controls(error):
    "Decodes undefined bytes to the C1 control characters of the same value."
    return error.object[error.start : error.end].decode("latin-1"), error.end


codecs.register_error("justext.c1_controls", _decode_as_c1_controls)


def decode_html(html, default_encoding=DEFAULT_ENCODING, encoding=None, errors=DEFAULT_ENC_ERRORS):
    """
    Converts a `html` containing an HTML page into Unicode.
    Tries to guess character encoding from byte order mark or meta tag.
    """
    if isinstance(html, str):
        return html

    if encoding:
        return _decode(html, encoding, errors)

    # byte order mark wins over the declared encoding
    # https://encoding.spec.whatwg.org/#bom-sniff
    if html.startswith(codecs.BOM_UTF8):
        return _decode(html, "utf-8-sig", errors)
    # WHATWG leaves UTF-32 out, but its BOMs are checked here too. The LE
    # one starts with the UTF-16 LE BOM, so it has to come first.
    if html.startswith((codecs.BOM_UTF32_LE, codecs.BOM_UTF32_BE)):
        return _decode(html, "utf-32", errors)
    if html.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        return _decode(html, "utf-16", errors)

    match = CHARSET_META_TAG_PATTERN.search(html) or XML_DECLARATION_ENCODING_PATTERN.match(html)
    if match:
        declared_encoding = match.group(1).decode("ASCII")
        declared_encoding = _CODEC_BY_LABEL.get(declared_encoding.lower(), declared_encoding)
        # proceed unknown encoding as if it wasn't found at all
        with suppress(LookupError):
            codec = codecs.lookup(declared_encoding).name
            return _decode(html, codec, "justext.c1_controls" if codec in _C1_CONTROL_CODECS else errors)

    # unknown encoding
    try:
        # try UTF-8 first
        return html.decode("utf8")
    except UnicodeDecodeError:
        # try lucky with default encoding
        return _decode(html, default_encoding, errors)


_ELEMENTS_REMOVED_WITH_CONTENT = frozenset(
    (
        lxml.etree.Comment,  # the "tag" of a comment
        "script",
        "style",
        "head",
        "base",
        "noscript",
        "svg",
        "canvas",
        "audio",
        "video",
        "template",
        "applet",
        "button",
        "input",
        "select",
        "textarea",
    )
)
_ELEMENTS_REMOVED_BUT_CONTENT_KEPT = frozenset(("form", "iframe", "embed", "layer", "object", "param"))
# "link" is here for the stylesheet ones
_ELEMENTS_TO_CHECK = (*_ELEMENTS_REMOVED_WITH_CONTENT, *_ELEMENTS_REMOVED_BUT_CONTENT_KEPT, "link")


def preprocessor(dom):
    "Removes unwanted parts of DOM. The given DOM stays as it is, the cleaned copy is returned."
    return _remove_unwanted_parts(copy.deepcopy(dom))


def _remove_unwanted_parts(dom):
    "Removes unwanted parts right in the given DOM and returns it."
    # Block elements removed below leave an empty <div> behind to keep the paragraph break they were.
    for element in dom.xpath("//nav | //menu | //dialog | //footer[not(ancestor::blockquote)]"):
        _replace_with_empty_div(element)

    lxml.html.xhtml_to_html(dom)  # no XHTML namespace in tags, so they match the names below
    root = dom.getroot() if hasattr(dom, "getroot") else dom  # ElementTree or element
    lxml.etree.strip_attributes(root, "style")
    for element in root.iter("image"):  # browsers treat it as <img>
        element.tag = "img"

    # From the last element, so the ancestors of an element are still in place when it is checked.
    for element in reversed(list(root.iterdescendants(*_ELEMENTS_TO_CHECK))):
        if (
            element.tag in _ELEMENTS_REMOVED_WITH_CONTENT
            or _is_stylesheet_link(element)
            or _is_param_outside_of_object(element)
        ):
            element.drop_tree()
        elif element.tag in _ELEMENTS_REMOVED_BUT_CONTENT_KEPT:
            element.drop_tag()

    # The root has no parent to be dropped from, so it turns to <div>.
    if root.tag in _ELEMENTS_REMOVED_WITH_CONTENT or _is_stylesheet_link(root) or _is_param_outside_of_object(root):
        root.clear()
        root.tag = "div"
    elif root.tag in _ELEMENTS_REMOVED_BUT_CONTENT_KEPT:
        root.attrib.clear()
        root.tag = "div"

    return dom


def _is_stylesheet_link(element):
    return element.tag == "link" and "stylesheet" in element.get("rel", "").lower()


def _is_param_outside_of_object(element):
    return element.tag == "param" and next(element.iterancestors("applet", "object"), None) is None


def _replace_with_empty_div(element):
    "Empties the element and turns it to <div>, the tail text stays."
    for child in list(element):
        element.remove(child)
    element.attrib.clear()
    element.text = None
    element.tag = "div"


class ParagraphMaker(ContentHandler):
    """
    A class for converting a HTML page represented as a DOM object into a list
    of paragraphs.
    """

    @classmethod
    def make_paragraphs(cls, root):
        """Converts DOM into paragraphs."""
        handler = cls()
        lxml.sax.saxify(root, handler)
        return handler.paragraphs

    def __init__(self):
        super().__init__()
        self.path = PathInfo()
        self.paragraphs = []
        self.paragraph = None
        self.link = False
        self.br = False
        self._start_new_pragraph()

    def _start_new_pragraph(self):
        if self.paragraph and self.paragraph.contains_text():
            self.paragraphs.append(self.paragraph)

        self.paragraph = Paragraph(self.path)

    def startElementNS(self, name, qname, attrs):
        name = name[1]
        self.path.append(name)

        if name in PARAGRAPH_TAGS or (name == "br" and self.br):
            if name == "br":
                # the <br><br> is a paragraph separator and should
                # not be included in the number of tags within the
                # paragraph
                self.paragraph.tags_count -= 1
            self._start_new_pragraph()
        else:
            self.br = bool(name == "br")
            if self.br:
                self.paragraph.append_text(" ")
            elif name == "a":
                self.link = True
            self.paragraph.tags_count += 1

    def endElementNS(self, name, qname):
        name = name[1]
        self.path.pop()

        if name in PARAGRAPH_TAGS:
            self._start_new_pragraph()
        if name == "a":
            self.link = False

    def endDocument(self):
        self._start_new_pragraph()

    def characters(self, content):
        if is_blank(content):
            # keep as word separator, but don't reset <br> state or count it as link text
            self.paragraph.append_text(content)
            return

        text = self.paragraph.append_text(content)

        if self.link:
            self.paragraph.chars_count_in_links += len(text)
        self.br = False


class PathInfo:
    def __init__(self):
        # list of triples (tag name, order, children)
        self._elements = []

    @property
    def dom(self):
        return ".".join(e[0] for e in self._elements)

    @property
    def xpath(self):
        return "/" + "/".join(f"{tag}[{index}]" for tag, index, _ in self._elements)

    def append(self, tag_name):
        children = self._get_children()
        order = children.get(tag_name, 0) + 1
        children[tag_name] = order

        xpath_part = (tag_name, order, {})
        self._elements.append(xpath_part)

        return self

    def _get_children(self):
        if not self._elements:
            return {}

        return self._elements[-1][2]

    def pop(self):
        self._elements.pop()
        return self


def classify_paragraphs(
    paragraphs,
    stoplist,
    length_low=LENGTH_LOW_DEFAULT,
    length_high=LENGTH_HIGH_DEFAULT,
    stopwords_low=STOPWORDS_LOW_DEFAULT,
    stopwords_high=STOPWORDS_HIGH_DEFAULT,
    max_link_density=MAX_LINK_DENSITY_DEFAULT,
    no_headings=NO_HEADINGS_DEFAULT,
):
    "Context-free paragraph classification."

    stoplist = frozenset(w.strip().lower() for w in stoplist)
    for paragraph in paragraphs:
        length = len(paragraph)
        stopword_density = paragraph.stopwords_density(stoplist)
        link_density = paragraph.links_density()
        paragraph.heading = bool(not no_headings and paragraph.is_heading)

        if link_density > max_link_density or "select" in paragraph.dom_path:
            paragraph.cf_class = "bad"
        elif length < length_low:
            if paragraph.chars_count_in_links > 0:
                paragraph.cf_class = "bad"
            else:
                paragraph.cf_class = "short"
        elif stopword_density >= stopwords_high:
            if length > length_high:
                paragraph.cf_class = "good"
            else:
                paragraph.cf_class = "neargood"
        elif stopword_density >= stopwords_low:
            paragraph.cf_class = "neargood"
        else:
            paragraph.cf_class = "bad"

        if ("\xa9" in paragraph.text) or ("&copy" in paragraph.text):
            # The copyright symbol hints at boilerplate but it also appears
            # inside good paragraphs, so only lower the class by one step
            # instead of rejecting the paragraph outright.
            if paragraph.cf_class == "good":
                paragraph.cf_class = "neargood"
            elif paragraph.cf_class == "short":
                paragraph.cf_class = "bad"


def _list_xpath(paragraph):
    "XPath of the innermost list the paragraph is in, None outside of lists."
    match = LIST_XPATH_PATTERN.match(paragraph.xpath)
    return match and match.group()


def _mostly_not_bad_lists(paragraphs):
    """
    For each paragraph, XPath of the list it is in when less than half of
    the paragraphs of that list is bad, otherwise None.
    """
    lists = [_list_xpath(paragraph) for paragraph in paragraphs]
    paragraphs_count = Counter(lists)
    bad_count = Counter(xpath for xpath, paragraph in zip(lists, paragraphs) if paragraph.class_type == "bad")

    return [xpath if xpath and 2 * bad_count[xpath] < paragraphs_count[xpath] else None for xpath in lists]


def _prev_neighbours(paragraphs, classes, max_good_distance, *, skip_bad_of_lists=None):
    """
    Yield, for each paragraph, the class of the closest previous paragraph
    with a class from classes, up to max_good_distance paragraphs far
    (None for no limit), otherwise 'bad'. It is lazy, so a class changed by
    the consumer is seen by the following paragraphs. With skip_bad_of_lists
    (XPath of a list or None for each paragraph), the run of bad paragraphs
    right before a paragraph is skipped when it is in the same list.
    """
    if max_good_distance is None:
        max_good_distance = float("inf")
    neighbour = "bad", float("-inf")
    # the list of the last paragraphs when they are a run of bad ones
    bad_run_list, neighbour_before_run = None, neighbour
    for i, (paragraph, paragraph_list) in enumerate(zip(paragraphs, skip_bad_of_lists or repeat(None))):
        skip = paragraph_list is not None and paragraph_list == bad_run_list
        class_type, index = neighbour_before_run if skip else neighbour
        yield class_type if i - index <= max_good_distance else "bad"
        if paragraph.class_type in classes:
            run_list = paragraph_list if paragraph.class_type == "bad" else None
            if run_list != bad_run_list:
                bad_run_list, neighbour_before_run = run_list, neighbour
            neighbour = paragraph.class_type, i


def _next_neighbours(paragraphs, classes, max_good_distance, *, skip_bad_of_lists=None):
    """The same as _prev_neighbours, looking at the following paragraphs."""
    lists = skip_bad_of_lists and skip_bad_of_lists[::-1]
    return reversed(list(_prev_neighbours(paragraphs[::-1], classes, max_good_distance, skip_bad_of_lists=lists)))


def revise_paragraph_classification(
    paragraphs, max_heading_distance=MAX_HEADING_DISTANCE_DEFAULT, max_good_distance=MAX_GOOD_DISTANCE_DEFAULT
):
    """
    Context-sensitive paragraph classification. Assumes that classify_pragraphs
    has already been called.
    """

    # copy classes before the heading pass, it looks at the following paragraphs
    for paragraph in paragraphs:
        paragraph.class_type = paragraph.cf_class

    # good headings
    for i, paragraph in enumerate(paragraphs):
        if not (paragraph.heading and paragraph.class_type == "short"):
            continue
        j = i + 1
        distance = 0
        while j < len(paragraphs) and distance <= max_heading_distance:
            if paragraphs[j].class_type == "good":
                paragraph.class_type = "neargood"
                break
            distance += len(paragraphs[j].text)
            j += 1

    # classify short
    # one bad item of a list is not the neighbour of its short items, unless the list is mostly bad like a menu
    lists = _mostly_not_bad_lists(paragraphs)
    prev_neighbours = list(_prev_neighbours(paragraphs, GOOD_OR_BAD, max_good_distance, skip_bad_of_lists=lists))
    next_neighbours = list(_next_neighbours(paragraphs, GOOD_OR_BAD, max_good_distance, skip_bad_of_lists=lists))
    prev_or_neargood = list(
        _prev_neighbours(paragraphs, GOOD_BAD_OR_NEARGOOD, max_good_distance, skip_bad_of_lists=lists)
    )
    next_or_neargood = list(
        _next_neighbours(paragraphs, GOOD_BAD_OR_NEARGOOD, max_good_distance, skip_bad_of_lists=lists)
    )
    new_classes = {}
    for i, paragraph in enumerate(paragraphs):
        if paragraph.class_type != "short":
            continue
        prev_neighbour = prev_neighbours[i]
        next_neighbour = next_neighbours[i]
        if prev_neighbour == "good" and next_neighbour == "good":
            new_classes[i] = "good"
        elif prev_neighbour == "bad" and next_neighbour == "bad":
            new_classes[i] = "bad"
        # it must be set(['good', 'bad'])
        elif (prev_neighbour == "bad" and prev_or_neargood[i] == "neargood") or (
            next_neighbour == "bad" and next_or_neargood[i] == "neargood"
        ):
            new_classes[i] = "good"
        else:
            new_classes[i] = "bad"

    for i, c in new_classes.items():
        paragraphs[i].class_type = c

    # revise neargood, a revised neargood is the previous neighbour of the next one
    next_neighbours = _next_neighbours(paragraphs, GOOD_OR_BAD, max_good_distance)
    prev_neighbours = _prev_neighbours(paragraphs, GOOD_OR_BAD, max_good_distance)
    for paragraph, prev_neighbour, next_neighbour in zip(paragraphs, prev_neighbours, next_neighbours):
        if paragraph.class_type != "neargood":
            continue
        if (prev_neighbour, next_neighbour) == ("bad", "bad"):
            paragraph.class_type = "bad"
        else:
            paragraph.class_type = "good"

    # more good headings
    for i, paragraph in enumerate(paragraphs):
        if not (paragraph.heading and paragraph.class_type == "bad" and paragraph.cf_class != "bad"):
            continue
        j = i + 1
        distance = 0
        while j < len(paragraphs) and distance <= max_heading_distance:
            if paragraphs[j].class_type == "good":
                paragraph.class_type = "good"
                break
            distance += len(paragraphs[j].text)
            j += 1


def justext(
    html_text,
    stoplist,
    length_low=LENGTH_LOW_DEFAULT,
    length_high=LENGTH_HIGH_DEFAULT,
    stopwords_low=STOPWORDS_LOW_DEFAULT,
    stopwords_high=STOPWORDS_HIGH_DEFAULT,
    max_link_density=MAX_LINK_DENSITY_DEFAULT,
    max_heading_distance=MAX_HEADING_DISTANCE_DEFAULT,
    no_headings=NO_HEADINGS_DEFAULT,
    encoding=None,
    default_encoding=DEFAULT_ENCODING,
    enc_errors=DEFAULT_ENC_ERRORS,
    preprocessor=_remove_unwanted_parts,  # no copy as in `preprocessor()`, the DOM is parsed here and nobody else has it
    max_good_distance=MAX_GOOD_DISTANCE_DEFAULT,
):
    """
    Converts an HTML page into a list of classified paragraphs. Each paragraph
    is represented as instance of class ˙˙justext.paragraph.Paragraph˙˙.
    """
    dom = html_to_dom(html_text, default_encoding, encoding, enc_errors)
    dom = preprocessor(dom)

    paragraphs = ParagraphMaker.make_paragraphs(dom)

    classify_paragraphs(
        paragraphs, stoplist, length_low, length_high, stopwords_low, stopwords_high, max_link_density, no_headings
    )
    revise_paragraph_classification(paragraphs, max_heading_distance, max_good_distance)

    return paragraphs
