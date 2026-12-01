import time

import pytest

from justext.core import PathInfo, revise_paragraph_classification
from justext.paragraph import Paragraph


def paragraph(cf_class, heading=False, text=""):
    result = Paragraph(PathInfo())
    result.heading = heading
    result.cf_class = cf_class
    result.append_text(text)
    return result


def revised(*paragraphs, **kwargs):
    """Revise the paragraphs, given as Paragraph or just their cf_class."""
    paragraphs = [paragraph(p) if isinstance(p, str) else p for p in paragraphs]
    revise_paragraph_classification(paragraphs, **kwargs)
    return [p.class_type for p in paragraphs]


def test_no_paragraphs_are_revised_to_no_paragraphs():
    assert revised() == []


def test_lone_good_paragraph_stays_good():
    assert revised("good") == ["good"]


@pytest.mark.parametrize("cf_class", ["short", "neargood", "bad"])
def test_lone_not_good_paragraph_becomes_bad(cf_class):
    # the document edges count as bad neighbours
    assert revised(cf_class) == ["bad"]


@pytest.mark.parametrize(
    "cf_classes, expected",
    [
        (["good", "short", "good"], ["good", "good", "good"]),
        (["good", "short", "short", "good"], ["good", "good", "good", "good"]),
        (["bad", "short", "bad"], ["bad", "bad", "bad"]),
        (["good", "short", "bad"], ["good", "bad", "bad"]),
        (["bad", "short", "good"], ["bad", "bad", "good"]),
    ],
)
def test_short_paragraphs_take_class_from_good_or_bad_neighbours(cf_classes, expected):
    assert revised(*cf_classes) == expected


@pytest.mark.parametrize(
    "cf_classes, expected",
    [
        (["good", "short", "neargood", "bad"], ["good", "good", "good", "bad"]),
        (["bad", "neargood", "short", "good"], ["bad", "good", "good", "good"]),
    ],
)
def test_neargood_on_bad_side_makes_short_paragraph_good(cf_classes, expected):
    assert revised(*cf_classes) == expected


@pytest.mark.parametrize(
    "cf_classes, expected",
    [
        (["bad", "neargood", "bad"], ["bad", "bad", "bad"]),
        (["good", "neargood", "bad"], ["good", "good", "bad"]),
        (["bad", "neargood", "good"], ["bad", "good", "good"]),
    ],
)
def test_neargood_paragraph_is_good_unless_both_neighbours_are_bad(cf_classes, expected):
    assert revised(*cf_classes) == expected


def test_revised_neargood_paragraph_is_neighbour_of_the_next_one():
    result = revised("good", "neargood", "neargood", "bad", max_good_distance=1)

    # the good paragraph is too far for the second neargood, the first one is not
    assert result == ["good", "good", "good", "bad"]


def test_zero_max_good_distance_finds_no_neighbour():
    assert revised("good", "short", "good", max_good_distance=0) == ["good", "bad", "good"]
    assert revised("short", "short", max_good_distance=0) == ["bad", "bad"]


def test_none_max_good_distance_has_no_limit():
    cf_classes = ["good"] + ["short"] * 150 + ["good"]

    assert revised(*cf_classes, max_good_distance=None) == ["good"] * len(cf_classes)


def test_neighbour_lookup_has_no_limit_by_default():
    cf_classes = ["good"] + ["short"] * 150 + ["good"]

    assert revised(*cf_classes) == ["good"] * len(cf_classes)


def test_neighbour_exactly_max_good_distance_away_is_found():
    cf_classes = ["good", "short", "short", "good"]

    assert revised(*cf_classes, max_good_distance=2) == ["good"] * 4
    assert revised(*cf_classes, max_good_distance=1) == ["good", "bad", "bad", "good"]


def test_short_heading_before_good_paragraph_is_good():
    assert revised(paragraph("short", heading=True), "good") == ["good", "good"]
    # the same paragraph without being a heading
    assert revised("short", "good") == ["bad", "good"]


def test_short_heading_before_good_paragraph_counts_as_neargood():
    short_heading = paragraph("short", heading=True)

    result = revised("good", "short", short_heading, "bad", "good")

    # so the short paragraph above has neargood on its bad side
    assert result == ["good", "good", "good", "bad", "good"]


def test_short_heading_between_bad_paragraphs_is_good_close_before_good_one():
    def bad_heading_good(**kwargs):
        heading = paragraph("short", heading=True)
        return revised(heading, paragraph("bad", text="x" * 10), "good", **kwargs)

    assert bad_heading_good() == ["good", "bad", "good"]
    assert bad_heading_good(max_heading_distance=5) == ["bad", "bad", "good"]


def test_bad_heading_before_good_paragraph_stays_bad():
    assert revised(paragraph("bad", heading=True), "good") == ["bad", "good"]


def test_long_run_of_short_paragraphs_is_revised_in_linear_time():
    cf_classes = ["good"] + ["short"] * 5_000 + ["good"]

    start = time.perf_counter()
    result = revised(*cf_classes, max_good_distance=len(cf_classes))
    elapsed = time.perf_counter() - start

    assert result == ["good"] * len(cf_classes)
    # the quadratic lookup takes seconds, the linear one milliseconds
    assert elapsed < 0.5
