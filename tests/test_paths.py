# -*- coding: utf-8 -*-

from __future__ import absolute_import
from __future__ import division, print_function, unicode_literals

import unittest
import pytest

from justext.core import PathInfo


class TestPathInfo(unittest.TestCase):
    def test_empty_path(self):
        path = PathInfo()

        assert path.dom == ""
        assert path.xpath == "/"

    def test_path_with_root_only(self):
        path = PathInfo().append("html")

        assert path.dom == "html"
        assert path.xpath == "/html[1]"

    def test_path_with_more_elements(self):
        path = PathInfo().append("html").append("body").append("header").append("h1")

        assert path.dom == "html.body.header.h1"
        assert path.xpath == "/html[1]/body[1]/header[1]/h1[1]"

    def test_contains_multiple_tags_with_the_same_name(self):
        path = PathInfo().append("html").append("body").append("div")

        assert path.dom == "html.body.div"
        assert path.xpath == "/html[1]/body[1]/div[1]"

        path.pop().append("div")

        assert path.dom == "html.body.div"
        assert path.xpath == "/html[1]/body[1]/div[2]"

    def test_more_elements_in_tag(self):
        path = PathInfo().append("html").append("body").append("div")

        assert path.dom == "html.body.div"
        assert path.xpath == "/html[1]/body[1]/div[1]"

        path.pop()

        assert path.dom == "html.body"
        assert path.xpath == "/html[1]/body[1]"

        path.append("span")

        assert path.dom == "html.body.span"
        assert path.xpath == "/html[1]/body[1]/span[1]"

        path.pop()

        assert path.dom == "html.body"
        assert path.xpath == "/html[1]/body[1]"

        path.append("pre")

        assert path.dom == "html.body.pre"
        assert path.xpath == "/html[1]/body[1]/pre[1]"

    def test_removing_element(self):
        path = PathInfo().append("html").append("body")
        path.append("div").append("a").pop()

        assert path.dom == "html.body.div"
        assert path.xpath == "/html[1]/body[1]/div[1]"

        path.pop()

        assert path.dom == "html.body"
        assert path.xpath == "/html[1]/body[1]"

    def test_pop_on_empty_path_raises_exception(self):
        path = PathInfo()
        with pytest.raises(IndexError):
            path.pop()
