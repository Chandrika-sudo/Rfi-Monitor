import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { get_rows } from '../../api/resources';
import { useReference } from '../../context/ReferenceContext';
import { strip_statuses } from '../../utils/strip';
import QueryState from '../common/QueryState';
import ChainageStrip from './ChainageStrip';
import StripControls from './StripControls';
import StretchDetails from './StretchDetails';

export default function StripWorkspace({ package_row, initial }) {
  const { layers } = useReference();
  const [window, set_window] = useState(initial || [package_row.start, package_row.end]);
  const [selected, set_selected] = useState(null);
  const params = { package: package_row.id };
  const reservations = useQuery({ queryKey: ['strip', params], queryFn: () => get_rows('strip', params) });
  const rfis = useQuery({ queryKey: ['rfis', params], queryFn: () => get_rows('rfis', params) });
  return <div className="stack"><section className="panel">
    <div className="strip-legend">{Object.entries(strip_statuses).map(([key, value]) => <span key={key}><i style={{ backgroundColor: value.color }} />{value.label}</span>)}</div>
    <StripControls package_row={package_row} on_zoom={set_window} initial={initial} />
    <QueryState queries={[reservations, rfis]}><ChainageStrip package_row={package_row} layers={layers} reservations={reservations.data || []}
      rfis={rfis.data || []} left={window[0]} right={window[1]} on_select={set_selected} /></QueryState>
    <p className="strip-hint">Select a stretch to inspect its RFIs. Green approvals take precedence over active inspections and rejected history.</p>
  </section>{selected && <StretchDetails key={`${selected.layer}-${selected.start}-${selected.end}`} package_id={package_row.id} selected={selected} />}</div>;
}
