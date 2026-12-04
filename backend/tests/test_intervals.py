import pytest
from apps.rfi.intervals import (check_range, format_chainage, is_covered, merge_ranges,
                                missing_ranges, overlaps, parse_chainage, subtract_ranges, union_length)


@pytest.mark.parametrize("value,metres", [("0+000", 0), ("10+500", 10500), ("12+300", 12300),
                                         (0, 0), (20000, 20000)])
def test_chainage(value, metres):
    assert parse_chainage(value) == metres
    assert parse_chainage(format_chainage(metres)) == metres


@pytest.mark.parametrize("value", ["10+50", "10+1000", "10.5", "-1+000", " 10+500",
                                  "10+abc", "10000", -1, 1.5, True, None, "", "1+001\n"])
def test_invalid_chainage(value):
    with pytest.raises(ValueError):
        parse_chainage(value)


@pytest.mark.parametrize("start,end", [(-1, 10), (0, 20001), (100, 100), (200, 100), (True, 200)])
def test_invalid_ranges(start, end):
    with pytest.raises(ValueError):
        check_range(start, end)


def test_adjacency_overlap_and_union():
    assert not overlaps((0, 100), (100, 200))
    assert overlaps((0, 101), (100, 200))
    assert merge_ranges([(100, 200), (0, 100), (50, 150)]) == [(0, 200)]
    assert union_length([(0, 100), (0, 100), (50, 200)]) == 200
    assert is_covered((0, 200), [(100, 200), (0, 100)])


@pytest.mark.parametrize("approved,missing", [
    ([], [(10000, 11000)]),
    ([(10000, 10500), (10700, 11000)], [(10500, 10700)]),
    ([(10100, 10200), (10300, 10900)], [(10000, 10100), (10200, 10300), (10900, 11000)]),
    ([(9000, 12000)], []),
])
def test_all_missing_ranges(approved, missing):
    assert missing_ranges((10000, 11000), approved) == missing


def test_subtraction_disconnected_sources():
    assert subtract_ranges([(0, 100), (200, 300)], [(50, 250)]) == [(0, 50), (250, 300)]
