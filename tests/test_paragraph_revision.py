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
