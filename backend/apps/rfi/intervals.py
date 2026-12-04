import re


def parse_chainage(value):
    if isinstance(value, bool):
        raise ValueError("Chainage must be integer metres or km+mmm.")
    if isinstance(value, int) and value >= 0:
        return value
    if isinstance(value, str) and re.fullmatch(r"\d+\+\d{3}", value):
        km, metres = value.split("+")
        return int(km) * 1000 + int(metres)
    raise ValueError("Chainage must be non-negative integer metres or km+mmm, for example 10+500.")


def format_chainage(value):
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError("Chainage must be non-negative integer metres.")
    return f"{value // 1000}+{value % 1000:03d}"


def check_range(start, end, bounds=(0, 20000)):
    if any(not isinstance(value, int) or isinstance(value, bool) for value in (start, end)):
        raise ValueError("Range endpoints must be integer metres.")
    if start >= end:
        raise ValueError("Start chainage must be smaller than end chainage.")
    if start < bounds[0] or end > bounds[1]:
        raise ValueError("Chainage is outside package boundaries.")


def overlaps(first, second):
    return first[0] < second[1] and second[0] < first[1]


def merge_ranges(ranges):
    merged = []
    for start, end in sorted(ranges):
        check_range(start, end, (0, 2147483647))
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def subtract_ranges(ranges, covered):
    result = []
    covered = merge_ranges(covered)
    for start, end in merge_ranges(ranges):
        cursor = start
        for left, right in covered:
            if right <= cursor:
                continue
            if left >= end:
                break
            if left > cursor:
                result.append((cursor, min(left, end)))
            cursor = max(cursor, right)
            if cursor >= end:
                break
        if cursor < end:
            result.append((cursor, end))
    return result


def missing_ranges(requested, approved):
    return subtract_ranges([requested], approved)


def is_covered(requested, approved):
    return not missing_ranges(requested, approved)


def union_length(ranges):
    return sum(end - start for start, end in merge_ranges(ranges))


def range_data(start, end):
    return {"start": start, "end": end, "start_display": format_chainage(start),
            "end_display": format_chainage(end)}
