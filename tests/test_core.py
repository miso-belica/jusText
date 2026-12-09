import pytest

import justext


def test_words_should_be_split_by_br_tag():
    paragraphs = justext.justext("abc<br/>def becoming abcdef", justext.get_stoplist("English"))

    assert [p.text for p in paragraphs] == ["abc def becoming abcdef"]


ARTICLE_PARAGRAPH = "<p>%s</p>" % ("The council voted on Tuesday to approve the new budget for the city. " * 3)


def test_footer_is_removed():
    html = (
        ARTICLE_PARAGRAPH * 2 + "<footer><p>We use cookies to make sure that"
        " we give you the best experience on our website. If you continue to use"
        " this site we will assume that you are happy with it.</p></footer>"
    )

    paragraphs = justext.justext(html, justext.get_stoplist("English"))

    assert [p.text for p in paragraphs if "cookies" in p.text] == []


def test_footer_with_quote_attribution_is_kept():
    html = (
        ARTICLE_PARAGRAPH + "<blockquote><p>We are going to invest in the"
        " future of all of our children.</p><footer>Mayor Jane Smith</footer>"
        "</blockquote>" + ARTICLE_PARAGRAPH
    )

    paragraphs = justext.justext(html, justext.get_stoplist("English"))

    assert "Mayor Jane Smith" in [p.text for p in paragraphs]


def test_nav_is_removed():
    html = (
        "<article><nav><h2>Contents</h2><ul><li><a href='#budget'>Budget</a>"
        "</li></ul></nav>" + ARTICLE_PARAGRAPH * 2 + "</article>"
    )

    paragraphs = justext.justext(html, justext.get_stoplist("English"))

    # the short heading of the table of contents used to be kept as good text
    assert "Contents" not in [p.text for p in paragraphs]


@pytest.mark.parametrize(
    "element",
    [
        "<noscript>please enable JavaScript</noscript>",
        "<svg><text>label</text><title>title</title></svg>",
        "<svg xmlns='http://www.w3.org/2000/svg'><text>label</text></svg>",
        "<menu><li>item</li></menu>",
        "<dialog>cookie consent</dialog>",
        "<canvas>fallback</canvas>",
        "<audio>fallback</audio>",
        "<video>fallback</video>",
        "<template>text</template>",
    ],
)
def test_non_content_element_is_removed(element):
    html = "<div>Actual article text.</div>" + element

    paragraphs = justext.justext(html, justext.get_stoplist("English"))

    assert [p.text for p in paragraphs] == ["Actual article text."]


def test_figcaption_is_not_glued_to_the_following_text():
    html = "<div><figure><figcaption>Photo of a cat</figcaption></figure>Actual article text.</div>"

    paragraphs = justext.justext(html, justext.get_stoplist("English"))

    assert [p.text for p in paragraphs] == ["Photo of a cat", "Actual article text."]


def test_max_good_distance_limits_the_neighbour_lookup():
    good = "<p>%s</p>" % ("Some very nice and long article sentence to be good. " * 4)
    html = good + "<p>tiny</p>" * 12 + good
    stoplist = justext.get_stoplist("English")

    near = justext.justext(html, stoplist, max_good_distance=100)
    far = justext.justext(html, stoplist, max_good_distance=5)

    # without the limit a single good paragraph pulls in the whole block
    assert all(not p.is_boilerplate for p in near)
    assert [p.is_boilerplate for p in far] == [False] + [True] * 12 + [False]


def test_list_between_good_paragraphs_is_kept_by_default():
    items = [f"Item number {n} of the list" for n in range(1, 51)]
    html = ARTICLE_PARAGRAPH + "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>" + ARTICLE_PARAGRAPH

    paragraphs = justext.justext(html, justext.get_stoplist("English"))

    assert [p.text for p in paragraphs if not p.is_boilerplate and p.text in items] == items


def _good_texts(html):
    return [p.text for p in justext.justext(html, justext.get_stoplist("English")) if not p.is_boilerplate]


def test_short_list_items_around_bad_item_of_the_list_are_kept():
    html = (
        ARTICLE_PARAGRAPH + "<ul><li>Spider Mites</li>"
        "<li><a href='/looper'>Bougainvillea Looper Caterpillars</a></li>"
        "<li>Mealybugs</li><li>Aphids</li></ul>" + ARTICLE_PARAGRAPH
    )

    # the item with the link is bad, the short items used to take the class from it
    assert _good_texts(html)[1:-1] == ["Spider Mites", "Mealybugs", "Aphids"]


def test_short_list_items_before_bad_item_of_another_list_are_removed():
    html = (
        ARTICLE_PARAGRAPH + "<ul><li>Spider Mites</li><li>Mealybugs</li></ul>"
        "<ul><li><a href='/contact'>Contact</a></li><li><a href='/about'>About Us</a></li></ul>" + ARTICLE_PARAGRAPH
    )

    # only the bad items of the same list are skipped, the menu is still the bad neighbour
    assert _good_texts(html)[1:-1] == []


@pytest.mark.parametrize(
    "boilerplate",
    [
        "<ul><li>1</li><li><a href='/2'>2</a></li><li><a href='/3'>3</a></li><li><a href='/2'>Next</a></li></ul>",
        "<ul><li><a href='/'>Home</a></li><li><a href='/news'>News</a></li><li>Budget approved</li></ul>",
        "<ul><li>Share this:</li><li><a href='/f'>Facebook</a></li><li><a href='/t'>Twitter</a></li></ul>",
        # exactly half of the items is bad
        "<ul><li><a href='/contact'>Contact</a></li><li>Follow us</li></ul>",
    ],
)
def test_short_item_of_mostly_bad_list_is_removed(boilerplate):
    html = ARTICLE_PARAGRAPH + boilerplate + ARTICLE_PARAGRAPH

    # pagination, breadcrumbs, ... are mostly links, their short item is not an article text
    assert _good_texts(html)[1:-1] == []


def _texts(html):
    return [p.text for p in justext.justext(html, set(), 0, 0, 0, 0)]


@pytest.mark.parametrize(
    "tag",
    [
        "article",
        "section",
        "aside",
        "header",
        "main",
        "ol",
        "address",
        "figure",
        "details",
        "summary",
        "hgroup",
        "search",
        "dir",
    ],
)
def test_block_element_separates_text_around_it(tag):
    assert _texts(f"<div>Hello<{tag}>world</{tag}>again</div>") == ["Hello", "world", "again"]


def test_hr_separates_text_around_it():
    assert _texts("<div>Hello<hr>world</div>") == ["Hello", "world"]


@pytest.mark.parametrize("tag", ["nav", "menu", "footer", "dialog"])
def test_removed_element_separates_text_around_it(tag):
    assert _texts(f"<div>Hello<{tag}>menu text</{tag}>again</div>") == ["Hello", "again"]


def test_removed_footer_in_blockquote_is_not_a_removed_element():
    assert _texts("<blockquote>Hello<footer>Jane</footer>again</blockquote>") == ["Hello", "Jane", "again"]


@pytest.mark.parametrize(
    "html",
    [
        b"",
        b"   ",
        b"<!-- x -->",
        b"\xef\xbb\xbf",
        "",
        "   ",
        "<!-- x -->",
        '<?xml version="1.0" encoding="utf-8"?><!-- x -->',
        b'<?xml version="1.0" encoding="utf-8"?><!-- x -->',
    ],
)
def test_document_without_element_gives_empty_html(html):
    dom = justext.core.html_to_dom(html)

    assert dom.tag == "html"
    assert len(dom) == 0
    assert _texts(html) == []


def test_document_of_removed_element_with_removed_descendant_has_no_paragraphs():
    paragraphs = justext.justext("<canvas>fallback<script>run()</script></canvas>", justext.get_stoplist("English"))

    assert paragraphs == []
