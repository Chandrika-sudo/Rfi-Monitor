import { describe, expect, it } from 'vitest';
import { chainage, length_km, metres } from '../src/utils/format';
import { effective_segments, strip_position } from '../src/utils/strip';

describe('integer chainage', () => {
  it.each([['0+000', 0], ['10+500', 10500], ['20+000', 20000]])('parses %s', (value, expected) => {
    expect(metres(value)).toBe(expected);
    expect(chainage(expected)).toBe(value);
  });
  it.each(['10+50', '10+1000', '10.5', '-1+000', '10000', '', null])('rejects %s', (value) => {
    expect(metres(value)).toBeNull();
  });
  it('displays lengths without treating reversed endpoints as valid', () => {
    expect(length_km('10+000', '10+300')).toBe('0.300');
    expect(length_km('10+300', '10+000')).toBe('—');
  });
});

describe('effective chainage segments', () => {
  const package_row = { start: 0, end: 20000 };
  const layer = { id: 4 };
  const parent = { id: 1, layer: 4, start: 10000, end: 10500, status: 'PARTLY_APPROVED' };
  const approved = { rfi_id: 1, layer: 4, start: 10000, end: 10300, status: 'APPROVED' };
  it('splits a partly approved parent without inventing progress', () => {
    const rows = effective_segments(package_row, layer, [approved], [parent]);
    expect(rows.map(({ start, end, status }) => [start, end, status])).toEqual([
      [0, 10000, 'NOT_STARTED'], [10000, 10300, 'APPROVED'], [10300, 10500, 'REJECTED'], [10500, 20000, 'NOT_STARTED'],
    ]);
  });
  it('gives active corrections precedence over rejected history', () => {
    const pending = { rfi_id: 2, layer: 4, start: 10300, end: 10500, status: 'SUBMITTED' };
    const rows = effective_segments(package_row, layer, [approved, pending], [parent]);
    expect(rows.find((row) => row.start === 10300).status).toBe('UNDER_INSPECTION');
  });
  it('keeps approved ranges above rejected historical overlaps', () => {
    const rejected = { id: 3, layer: 4, start: 9900, end: 10400, status: 'REJECTED' };
    const rows = effective_segments(package_row, layer, [approved], [rejected]);
    expect(rows.find((row) => row.start === 10000).status).toBe('APPROVED');
  });
  it('renders middle partial approvals as two rejected ranges', () => {
    const rows = effective_segments(package_row, layer, [{ ...approved, start: 10100, end: 10400 }], [parent]);
    expect(rows.filter((row) => row.status === 'REJECTED').map(({ start, end }) => [start, end]))
      .toEqual([[10000, 10100], [10400, 10500]]);
  });
  it('ignores unrelated layers and drafts', () => {
    expect(effective_segments(package_row, layer, [], [{ ...parent, status: 'DRAFT' }]))
      .toEqual([{ start: 0, end: 20000, status: 'NOT_STARTED', layer: 4, rfi_id: null }]);
  });
  it('clips proportional widths to the zoom window', () => {
    expect(strip_position(10000, 10300, 10000, 10500)).toEqual({ x: 0, width: 540 });
    expect(strip_position(0, 10000, 10000, 10500)).toBeNull();
  });
});
