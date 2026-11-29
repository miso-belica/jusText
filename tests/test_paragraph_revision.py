import pytest

from justext.core import PathInfo, revise_paragraph_classification
from justext.paragraph import Paragraph


def paragraph(cf_class):
    result = Paragraph(PathInfo())
    result.heading = False
    result.cf_class = cf_class
    return result


def revised(*cf_classes):
    paragraphs = [paragraph(c) for c in cf_classes]
    revise_paragraph_classification(paragraphs)
    return [p.class_type for p in paragraphs]


def test_no_paragraphs_are_revised_to_no_paragraphs():
    assert revised() == []


def test_lone_good_paragraph_stays_good():
    assert revised("good") == ["good"]


@pytest.mark.parametrize("cf_class", ["short", "neargood", "bad"])
def test_lone_not_good_paragraph_becomes_bad(cf_class):
    # the document edges count as bad neighbours
    assert revised(cf_class) == ["bad"]


@pytest.mark.parametrize("cf_classes, expected", [
    (["good", "short", "good"], ["good", "good", "good"]),
    (["good", "short", "short", "good"], ["good", "good", "good", "good"]),
    (["bad", "short", "bad"], ["bad", "bad", "bad"]),
    (["good", "short", "bad"], ["good", "bad", "bad"]),
    (["bad", "short", "good"], ["bad", "bad", "good"]),
])
def test_short_paragraphs_take_class_from_good_or_bad_neighbours(cf_classes, expected):
    assert revised(*cf_classes) == expected


@pytest.mark.parametrize("cf_classes, expected", [
    (["good", "short", "neargood", "bad"], ["good", "good", "good", "bad"]),
    (["bad", "neargood", "short", "good"], ["bad", "good", "good", "good"]),
])
def test_neargood_on_bad_side_makes_short_paragraph_good(cf_classes, expected):
    assert revised(*cf_classes) == expected


@pytest.mark.parametrize("cf_classes, expected", [
    (["bad", "neargood", "bad"], ["bad", "bad", "bad"]),
    (["good", "neargood", "bad"], ["good", "good", "bad"]),
    (["bad", "neargood", "good"], ["bad", "good", "good"]),
])
def test_neargood_paragraph_is_good_unless_both_neighbours_are_bad(cf_classes, expected):
    assert revised(*cf_classes) == expected
